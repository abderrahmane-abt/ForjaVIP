"""Forja.ma API client, Darija smart search, cast/trailer extraction, and HLS playlist parser."""

from __future__ import annotations

import re
import threading
import time
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .logger import get_logger

logger = get_logger("Forja.API")

BASE_URL = "https://forja.ma"
API_URL = "https://api.forja.ma"
SIGNER_URL = "https://vod.forja.ma/snrt"

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Origin": "https://forja.ma",
    "Referer": "https://forja.ma/",
    "Accept": "application/json, text/plain, */*",
}

# Common Moroccan Darija spelling variants to improve CMS search recall
DARIJA_REPLACEMENTS: Tuple[Tuple[str, str], ...] = (
    ("mnana", "mennana"),
    ("menana", "mennana"),
    ("kabor", "kabour"),
    ("kabbour", "kabour"),
    ("lala", "lalla"),
    ("werata", "warata"),
    ("weratha", "warata"),
    ("waratha", "warata"),
    ("l7aj", "lhaj"),
    ("el haj", "lhaj"),
    ("al haj", "lhaj"),
    ("ramdan", "ramadan"),
    ("bnat lala", "bnat lalla"),
    ("maktoub", "maktoub"),
    ("lmaktoub", "maktoub"),
)


def build_session(pool_maxsize: int = 20) -> requests.Session:
    """Create a requests.Session with retries and connection pooling."""
    session = requests.Session()
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET", "HEAD"),
    )
    adapter = HTTPAdapter(
        max_retries=retry,
        pool_connections=pool_maxsize,
        pool_maxsize=pool_maxsize,
    )
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update(DEFAULT_HEADERS)
    return session


def _normalize_image_url(url: Any) -> Optional[str]:
    if not isinstance(url, str):
        return None
    u = url.strip()
    if not u:
        return None
    if u.startswith("//"):
        return "https:" + u
    if u.startswith("/"):
        return "https://vod.prod.forja.ma" + u
    if u.startswith(("http://", "https://")):
        return u
    return None


def _is_real_image(url: Any) -> bool:
    u = _normalize_image_url(url)
    if not u:
        return False
    return "default_" not in u.lower() and "/pictures/default." not in u.lower()


def _pick_image(item: Dict[str, Any], keys: Tuple[str, ...]) -> Optional[str]:
    for key in keys:
        val = item.get(key)
        if _is_real_image(val):
            return _normalize_image_url(val)
    for key in keys:
        norm = _normalize_image_url(item.get(key))
        if norm:
            return norm
    return None


def _clean_text(val: Any) -> str:
    if not val:
        return ""
    if isinstance(val, dict):
        for k in ("fr", "ar", "en"):
            if isinstance(val.get(k), str) and val[k].strip():
                return val[k].strip()
        return ""
    return str(val).strip()


# Internal Forja CMS taxonomy container slugs that are NOT displayable genres
CMS_CONTAINER_SLUGS = {
    "directors",
    "actors",
    "tv-genre",
    "genre",
    "rubrique",
    "search-categories",
    "audio-languages",
    "production-company-names",
    "top",
    "all",
    "featured",
    "notifications",
    "ar",
    "fr",
}

CMS_CONTAINER_NAMES = {
    "directors",
    "casting",
    "tv_genre",
    "genre",
    "rubriques",
    "catégories de recherche",
    "audio_languages",
    "production",
    "top",
    "ar",
    "fr",
}

FALLBACK_MENU = {
    "fr": [
        {"id": 44, "slug": "series", "name": "Séries", "genres": []},
        {"id": 43, "slug": "films", "name": "Films", "genres": []},
        {"id": 638, "slug": "theatre", "name": "Théâtre", "genres": []},
        {"id": 78, "slug": "fnqxzgjwehxiksgbfujypbplresdjsiegtngcqwm", "name": "Documentaires", "genres": []},
        {"id": 59, "slug": "divertissement", "name": "Divertissement", "genres": []},
    ],
    "ar": [
        {"id": 44, "slug": "series", "name": "سلسلات", "genres": []},
        {"id": 43, "slug": "films", "name": "أفلام", "genres": []},
        {"id": 638, "slug": "theatre", "name": "مسرحيات", "genres": []},
        {"id": 78, "slug": "fnqxzgjwehxiksgbfujypbplresdjsiegtngcqwm", "name": "وثائقيات", "genres": []},
        {"id": 59, "slug": "divertissement", "name": "ترفيه", "genres": []},
    ],
}


def _extract_taxonomies(
    item: Dict[str, Any],
    title_name: str = "",
) -> Tuple[List[str], List[str], List[str], List[Dict[str, Any]]]:
    """Separate real display genres from directors, actor names, and rich cast entries with photos."""
    genres: List[str] = []
    directors: List[str] = []
    actors: List[str] = []
    cast: List[Dict[str, Any]] = []
    seen_cast_names = set()
    title_low = (title_name or "").strip().lower()

    for cat in item.get("categories") or []:
        if not isinstance(cat, dict):
            continue
        slug = (cat.get("slug") or "").strip().lower()
        name = _clean_text(cat.get("name"))
        if not name:
            continue
        name_low = name.lower()
        parent_slugs = {
            (p.get("slug") or "").strip().lower()
            for p in (cat.get("parents") or [])
            if isinstance(p, dict)
        }

        if slug in CMS_CONTAINER_SLUGS or name_low in CMS_CONTAINER_NAMES:
            continue

        if "directors" in parent_slugs:
            if name not in directors:
                directors.append(name)
            continue
        if "actors" in parent_slugs or "casting" in parent_slugs:
            if name not in actors:
                actors.append(name)
            if name_low not in seen_cast_names:
                seen_cast_names.add(name_low)
                cast.append(
                    {
                        "id": cat.get("id"),
                        "name": name,
                        "slug": cat.get("slug") or "",
                        "photo": _pick_image(cat, ("tile_image", "poster_image", "vertical_image")),
                    }
                )
            continue
        if parent_slugs & {"production-company-names", "audio-languages"}:
            continue

        if title_low and name_low == title_low:
            continue

        if name not in genres:
            genres.append(name)

    return genres[:4], directors[:3], actors[:10], cast[:16]


def _extract_year(item: Dict[str, Any]) -> str:
    meta = item.get("metadata")
    if isinstance(meta, dict):
        y = meta.get("production_years") or meta.get("year") or meta.get("release_year")
        if y:
            return str(y).strip()
    diff = item.get("original_diffusion_date")
    if isinstance(diff, str) and len(diff) >= 4:
        return diff[:4]
    return ""


def _parse_int(val: Any) -> Optional[int]:
    if val is None:
        return None
    try:
        return int(str(val).strip())
    except (ValueError, TypeError):
        m = re.search(r"\d+", str(val))
        return int(m.group(0)) if m else None


def normalize_url_path(url: str) -> str:
    """Normalize accidental double slashes in path (e.g. //vod/SNRT -> /vod/SNRT)."""
    return re.sub(r"(?<!:)//+", "/", url.strip())


def _extract_trailer(item: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
    """Extract normalized trailer HLS URL and numeric SNRT ID when present."""
    for key in ("trailer_stream_url", "trailer_url", "trailer_stream_url_2"):
        raw = item.get(key)
        if isinstance(raw, str) and raw.strip().startswith("http"):
            clean = normalize_url_path(raw)
            m = re.search(r"/SNRT/(\d+)/", clean)
            vid = m.group(1) if m else None
            return clean, vid
    return None, None


def append_query(url: str, query: str) -> str:
    """Attach a raw query string (e.g. BunnyCDN token params) to a URL."""
    if not query:
        return url
    q = query.lstrip("?")
    if "?" in url:
        if "token=" in url or "verify=" in url:
            return url
        return f"{url}&{q}"
    return f"{url}?{q}"


def extract_slug_from_input(raw_input: str) -> Optional[str]:
    """Extract a Forja content slug if the user pasted a forja.ma URL."""
    text = (raw_input or "").strip()
    if "forja.ma" not in text:
        return None
    m = re.search(r"forja\.ma/(?:(?:fr|ar|en)/)?content/([^/?#]+)", text)
    if m:
        return m.group(1).strip()
    return None


def parse_m3u8_attributes(attr_str: str) -> Dict[str, str]:
    """Parse HLS attribute list like BANDWIDTH=3440800,RESOLUTION=1920x1080,NAME=\"eng\"."""
    attrs: Dict[str, str] = {}
    for m in re.finditer(r'([A-Z0-9-]+)=("([^"]*)"|([^,]*))', attr_str):
        key = m.group(1)
        val = m.group(3) if m.group(3) is not None else (m.group(4) or "")
        attrs[key] = val.strip()
    return attrs


def parse_master_playlist(content: str, base_url: str, token_query: str = "") -> Dict[str, Any]:
    """Parse an HLS master (or media) playlist into structured variants, audio, and subtitles."""
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    variants: List[Dict[str, Any]] = []
    audio_tracks: List[Dict[str, Any]] = []
    subtitle_tracks: List[Dict[str, Any]] = []

    is_media_playlist = any(line.startswith("#EXTINF:") for line in lines)

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("#EXT-X-MEDIA:"):
            attrs = parse_m3u8_attributes(line[len("#EXT-X-MEDIA:") :])
            media_type = attrs.get("TYPE", "").upper()
            uri = attrs.get("URI", "")
            abs_uri = urljoin(base_url, uri) if uri else ""
            if abs_uri and token_query:
                abs_uri = append_query(abs_uri, token_query)
            entry = {
                "group_id": attrs.get("GROUP-ID", ""),
                "name": attrs.get("NAME", "") or attrs.get("LANGUAGE", "default"),
                "language": (attrs.get("LANGUAGE", "") or attrs.get("NAME", "")).lower(),
                "default": attrs.get("DEFAULT", "").upper() == "YES",
                "uri": abs_uri,
                "raw_uri": uri,
            }
            if media_type == "AUDIO" and abs_uri:
                audio_tracks.append(entry)
            elif media_type == "SUBTITLES" and abs_uri:
                subtitle_tracks.append(entry)
        elif line.startswith("#EXT-X-STREAM-INF:"):
            attrs = parse_m3u8_attributes(line[len("#EXT-X-STREAM-INF:") :])
            j = i + 1
            while j < len(lines) and lines[j].startswith("#"):
                j += 1
            if j < len(lines):
                raw_uri = lines[j]
                abs_uri = urljoin(base_url, raw_uri)
                if token_query:
                    abs_uri = append_query(abs_uri, token_query)
                res = attrs.get("RESOLUTION", "")
                width, height = 0, 0
                if "x" in res.lower():
                    parts = res.lower().split("x", 1)
                    width = _parse_int(parts[0]) or 0
                    height = _parse_int(parts[1]) or 0
                bandwidth = _parse_int(attrs.get("BANDWIDTH")) or 0
                label = f"{height}p" if height else (f"{bandwidth // 1000} kbps" if bandwidth else "Auto")
                if height >= 1080:
                    badge = "Full HD"
                elif height >= 720:
                    badge = "HD"
                elif height > 0:
                    badge = "SD"
                else:
                    badge = ""
                variants.append(
                    {
                        "label": label,
                        "badge": badge,
                        "resolution": res or label,
                        "width": width,
                        "height": height,
                        "bandwidth": bandwidth,
                        "codecs": attrs.get("CODECS", ""),
                        "audio_group": attrs.get("AUDIO", ""),
                        "subtitles_group": attrs.get("SUBTITLES", ""),
                        "uri": abs_uri,
                        "raw_uri": raw_uri,
                    }
                )
                i = j
        i += 1

    variants.sort(key=lambda v: (v["height"], v["bandwidth"]), reverse=True)

    if not variants and is_media_playlist:
        variants.append(
            {
                "label": "Original",
                "badge": "Direct",
                "resolution": "Original",
                "width": 0,
                "height": 0,
                "bandwidth": 0,
                "codecs": "",
                "audio_group": "",
                "subtitles_group": "",
                "uri": append_query(base_url, token_query) if token_query else base_url,
                "raw_uri": base_url,
            }
        )

    return {
        "variants": variants,
        "audio_tracks": audio_tracks,
        "subtitle_tracks": subtitle_tracks,
        "is_media_playlist": is_media_playlist,
    }


def parse_media_playlist(content: str, playlist_url: str, token_query: str = "") -> Dict[str, Any]:
    """Parse an HLS media playlist into ordered segment URLs, durations, init map, and key info."""
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    segments: List[Dict[str, Any]] = []
    init_map_url: Optional[str] = None
    encryption: Optional[Dict[str, str]] = None
    current_duration = 0.0
    total_duration = 0.0
    pending_discontinuity = False

    clean_base = playlist_url.split("?", 1)[0]

    for line in lines:
        if line.startswith("#EXT-X-DISCONTINUITY"):
            pending_discontinuity = True
        elif line.startswith("#EXT-X-MAP:"):
            attrs = parse_m3u8_attributes(line[len("#EXT-X-MAP:") :])
            uri = attrs.get("URI", "")
            if uri:
                init_map_url = append_query(urljoin(clean_base, uri), token_query)
        elif line.startswith("#EXT-X-KEY:"):
            attrs = parse_m3u8_attributes(line[len("#EXT-X-KEY:") :])
            method = attrs.get("METHOD", "NONE").upper()
            if method != "NONE":
                key_uri = attrs.get("URI", "")
                if key_uri:
                    key_uri = append_query(urljoin(clean_base, key_uri), token_query)
                encryption = {
                    "method": method,
                    "uri": key_uri,
                    "iv": attrs.get("IV", ""),
                }
        elif line.startswith("#EXTINF:"):
            dur_str = line[len("#EXTINF:") :].split(",", 1)[0].strip()
            try:
                current_duration = float(dur_str)
            except ValueError:
                current_duration = 0.0
        elif line.startswith("#"):
            continue
        else:
            abs_url = append_query(urljoin(clean_base, line), token_query)
            segments.append(
                {
                    "index": len(segments),
                    "url": abs_url,
                    "duration": current_duration,
                    "discontinuity": pending_discontinuity,
                }
            )
            total_duration += current_duration
            current_duration = 0.0
            pending_discontinuity = False

    return {
        "segments": segments,
        "total_duration": total_duration,
        "init_map_url": init_map_url,
        "encryption": encryption,
    }


class TTLCache:
    """Simple thread-safe in-memory TTL cache."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._store: Dict[str, Tuple[float, Any]] = {}

    def get(self, key: str) -> Any:
        with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            expires_at, value = entry
            if time.time() > expires_at:
                self._store.pop(key, None)
                return None
            return value

    def set(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        with self._lock:
            self._store[key] = (time.time() + ttl_seconds, value)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


class ForjaAPI:
    """High-level client for browsing, searching, and resolving streams on Forja.ma."""

    def __init__(self) -> None:
        self.session = build_session(pool_maxsize=24)
        self.cache = TTLCache()

    def _get_json(
        self,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        lang: str = "fr",
        timeout: Tuple[int, int] = (8, 25),
        base: str = BASE_URL,
    ) -> Any:
        url = f"{base}{path}" if path.startswith("/") else path
        req_params = dict(params or {})
        if lang and "lang" not in req_params:
            req_params["lang"] = lang
        headers = {"Accept-Language": lang or "fr"}
        t0 = time.monotonic()
        try:
            resp = self.session.get(url, params=req_params, headers=headers, timeout=timeout)
            resp.raise_for_status()
            dur = (time.monotonic() - t0) * 1000
            logger.debug(f"GET {path} ({lang}) -> {resp.status_code} ({dur:.0f}ms)")
            return resp.json()
        except Exception as primary_exc:
            if base == BASE_URL and path.startswith("/"):
                alt_url = f"{API_URL}{path}"
                logger.warning(f"Primary {url} failed ({primary_exc}); retrying via {alt_url}")
                resp = self.session.get(alt_url, params=req_params, headers=headers, timeout=timeout)
                resp.raise_for_status()
                return resp.json()
            logger.error(f"API request failed for {url}: {primary_exc}")
            raise

    @staticmethod
    def normalize_card(item: Dict[str, Any]) -> Dict[str, Any]:
        ctype = item.get("type") or "video"
        is_series = ctype == "playlist"
        name = _clean_text(item.get("name") or item.get("name_long") or item.get("name_short"))
        genres, _directors, _actors, _cast = _extract_taxonomies(item, title_name=name)
        trailer_url, trailer_vid = _extract_trailer(item)
        return {
            "id": item.get("id"),
            "slug": item.get("slug") or "",
            "name": name,
            "type": ctype,
            "is_series": is_series,
            "year": _extract_year(item),
            "duration": _parse_int(item.get("duration")) or 0,
            "description": _clean_text(item.get("description_short") or item.get("description")),
            "poster": _pick_image(
                item,
                (
                    "vertical_image",
                    "miniature_portrait_image",
                    "poster_image",
                    "tile_image",
                    "banner_image",
                ),
            ),
            "backdrop": _pick_image(
                item,
                (
                    "top_image",
                    "miniature_paysage_image",
                    "tile_image",
                    "poster_image",
                    "banner_image",
                ),
            ),
            "thumb": _pick_image(
                item,
                (
                    "tile_image",
                    "miniature_paysage_image",
                    "banner_image",
                    "poster_image",
                    "vertical_image",
                ),
            ),
            "trailer_url": trailer_url,
            "trailer_video_id": trailer_vid,
            "genres": genres,
        }

    def get_menu(self, lang: str = "fr") -> List[Dict[str, Any]]:
        cache_key = f"menu:{lang}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        menu: List[Dict[str, Any]] = []
        try:
            raw = self._get_json("/pages/menu", lang=lang)
            for cat in raw if isinstance(raw, list) else []:
                genres = []
                for g in cat.get("genres") or []:
                    genres.append(
                        {
                            "id": g.get("id"),
                            "slug": g.get("slug") or "",
                            "name": _clean_text(g.get("name")),
                        }
                    )
                menu.append(
                    {
                        "id": cat.get("id"),
                        "slug": cat.get("slug") or "",
                        "name": _clean_text(cat.get("name")),
                        "genres": genres,
                    }
                )
        except Exception:
            menu = []

        if menu:
            self.cache.set(cache_key, menu, ttl_seconds=600)
            return menu

        return list(FALLBACK_MENU.get(lang, FALLBACK_MENU["ar"]))

    def get_home(self, lang: str = "fr") -> Dict[str, Any]:
        cache_key = f"home:{lang}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        raw = self._get_json("/pages/home", params={"limit": 15}, lang=lang)
        featured = [
            self.normalize_card(it)
            for it in (raw.get("featured") or [])
            if isinstance(it, dict) and it.get("slug")
        ]

        shelves: List[Dict[str, Any]] = []

        # 1. Top Forja (Trending Now)
        try:
            top_forja = self._get_json("/pages/category/top-forja", params={"limit": 20}, lang=lang)
            tf_items = [
                self.normalize_card(it)
                for it in (top_forja.get("contents") or [])
                if isinstance(it, dict) and it.get("slug")
            ]
            if tf_items:
                shelves.append(
                    {
                        "slug": "top-forja",
                        "name": "الأكثر رواجاً" if lang == "ar" else "Tendances Forja",
                        "items": tf_items[:18],
                        "can_see_more": True,
                    }
                )
        except Exception:
            pass

        # 2. Top Populaire (All-time popular)
        try:
            top_pop = self._get_json("/pages/category/top-populaire", params={"limit": 20}, lang=lang)
            top_items = [
                self.normalize_card(it)
                for it in (top_pop.get("contents") or [])
                if isinstance(it, dict) and it.get("slug")
            ]
            if top_items:
                shelves.append(
                    {
                        "slug": "top-populaire",
                        "name": "الأكثر مشاهدة" if lang == "ar" else "Top Populaire",
                        "items": top_items[:18],
                        "can_see_more": True,
                    }
                )
        except Exception:
            pass

        # 3. Main homepage categories
        for cat in raw.get("categories") or []:
            if not isinstance(cat, dict):
                continue
            items = [
                self.normalize_card(it)
                for it in (cat.get("contents") or [])
                if isinstance(it, dict) and it.get("slug")
            ]
            if items:
                shelves.append(
                    {
                        "slug": cat.get("slug") or "",
                        "name": _clean_text(cat.get("name")),
                        "items": items,
                        "can_see_more": bool(cat.get("slug")),
                    }
                )

        result = {"featured": featured, "shelves": shelves}
        self.cache.set(cache_key, result, ttl_seconds=300)
        logger.info(f"Home feed loaded ({lang}): {len(featured)} featured, {len(shelves)} shelves")
        return result

    def get_category(self, slug: str, lang: str = "fr") -> Dict[str, Any]:
        cache_key = f"cat:{lang}:{slug}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        cat_info = self._get_json(f"/pages/category/{slug}", params={"limit": 50}, lang=lang)
        genres = [
            {
                "id": g.get("id"),
                "slug": g.get("slug") or "",
                "name": _clean_text(g.get("name")),
            }
            for g in (cat_info.get("genres") or [])
            if isinstance(g, dict) and g.get("slug")
        ]

        raw_items = list(cat_info.get("contents") or [])
        total_count = _parse_int(cat_info.get("contents_count")) or len(raw_items)

        if total_count > len(raw_items):
            try:
                more_resp = self._get_json(
                    f"/pages/category/{slug}/more",
                    params={"page": 1},
                    lang=lang,
                )
                more_data = more_resp.get("data") if isinstance(more_resp, dict) else more_resp
                if isinstance(more_data, list) and len(more_data) >= len(raw_items):
                    raw_items = more_data
            except Exception:
                pass

        seen = set()
        items: List[Dict[str, Any]] = []
        for it in raw_items:
            if not isinstance(it, dict) or not it.get("slug"):
                continue
            s = it["slug"]
            if s in seen:
                continue
            seen.add(s)
            items.append(self.normalize_card(it))

        result = {
            "id": cat_info.get("id"),
            "slug": cat_info.get("slug") or slug,
            "name": _clean_text(cat_info.get("name")) or slug,
            "total": len(items),
            "genres": genres,
            "items": items,
        }
        self.cache.set(cache_key, result, ttl_seconds=300)
        return result

    def _raw_search(
        self,
        query: str,
        page: int = 1,
        page_size: int = 24,
        lang: str = "fr",
    ) -> Tuple[List[Dict[str, Any]], int, int, int]:
        raw = self._get_json(
            "/pages/searchForja/",
            params={
                "filter": query,
                "page": page,
                "page_size": page_size,
                "origin": "home",
            },
            lang=lang,
        )
        contents = raw.get("contents") or {}
        items = [
            self.normalize_card(it)
            for it in (contents.get("data") or [])
            if isinstance(it, dict) and it.get("slug")
        ]
        total = _parse_int(contents.get("total")) if contents.get("total") is not None else len(items)
        cur_page = _parse_int(contents.get("page")) or page
        last_page = _parse_int(contents.get("lastPage")) or 1
        return items, total, cur_page, last_page

    def search(
        self,
        query: str,
        page: int = 1,
        page_size: int = 24,
        lang: str = "fr",
    ) -> Dict[str, Any]:
        clean_q = (query or "").strip()

        # 1. Direct Forja content URL paste
        direct_slug = extract_slug_from_input(clean_q)
        if direct_slug:
            try:
                detail = self.get_content(direct_slug, lang=lang)
                return {
                    "query": clean_q,
                    "corrected_query": None,
                    "direct_slug": direct_slug,
                    "total": 1,
                    "page": 1,
                    "last_page": 1,
                    "items": [detail["card"]],
                }
            except Exception:
                pass

        cache_key = f"search:{lang}:{clean_q}:{page}:{page_size}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        items, total, cur_page, last_page = self._raw_search(clean_q, page=page, page_size=page_size, lang=lang)
        corrected_query: Optional[str] = None

        # 2. Smart Darija transliteration fallback when initial search returns 0 results
        if not items and clean_q and page == 1:
            q_low = clean_q.lower()
            for old, new in DARIJA_REPLACEMENTS:
                if old in q_low and old != new:
                    alt_q = q_low.replace(old, new)
                    alt_items, alt_total, alt_page, alt_last = self._raw_search(
                        alt_q, page=1, page_size=page_size, lang=lang
                    )
                    if alt_items:
                        logger.info(f"Darija fuzzy search matched '{clean_q}' -> '{alt_q}' ({len(alt_items)} items)")
                        items, total, cur_page, last_page = alt_items, alt_total, alt_page, alt_last
                        corrected_query = alt_q
                        break

        # 3. Significant-word split fallback for multi-word typos (e.g. "lalla mnana" -> "lalla")
        if not items and clean_q and page == 1:
            words = [w for w in clean_q.split() if len(w) >= 3]
            if len(words) > 1:
                combined: List[Dict[str, Any]] = []
                seen_slugs = set()
                for w in words[:3]:
                    sub_items, _, _, _ = self._raw_search(w, page=1, page_size=12, lang=lang)
                    for it in sub_items:
                        if it["slug"] not in seen_slugs:
                            seen_slugs.add(it["slug"])
                            combined.append(it)
                if combined:
                    logger.info(f"Keyword split search matched '{clean_q}' -> {len(combined)} items")
                    items = combined[:page_size]
                    total = len(combined)
                    cur_page = 1
                    last_page = 1

        result = {
            "query": clean_q,
            "corrected_query": corrected_query,
            "direct_slug": None,
            "total": total,
            "page": cur_page,
            "last_page": last_page,
            "items": items,
        }
        self.cache.set(cache_key, result, ttl_seconds=120)
        return result

    def get_content(self, slug: str, lang: str = "fr") -> Dict[str, Any]:
        cache_key = f"content:{lang}:{slug}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        raw = self._get_json(f"/pages/content/{slug}", params={"limit": 200}, lang=lang)
        card = self.normalize_card(raw)
        description = _clean_text(
            raw.get("description_long") or raw.get("description") or raw.get("description_short")
        )
        metadata = raw.get("metadata") if isinstance(raw.get("metadata"), dict) else {}

        seasons: List[Dict[str, Any]] = []
        direct_videos: List[Dict[str, Any]] = []

        def format_episode(ep: Dict[str, Any], idx: int, season_num: int = 1) -> Dict[str, Any]:
            ep_meta = ep.get("metadata") if isinstance(ep.get("metadata"), dict) else {}
            ep_num = _parse_int(ep_meta.get("episode_number")) or (idx + 1)
            s_num = _parse_int(ep_meta.get("season_number")) or season_num
            return {
                "id": ep.get("id"),
                "slug": ep.get("slug") or "",
                "name": _clean_text(ep.get("name") or ep.get("name_long") or f"Episode {ep_num:02d}"),
                "description": _clean_text(ep.get("description_short") or ep.get("description")),
                "duration": _parse_int(ep.get("duration")) or 0,
                "season_number": s_num,
                "episode_number": ep_num,
                "pivot_index": _parse_int(ep.get("pivot_index")) if ep.get("pivot_index") is not None else idx,
                "stream_url": ep.get("stream_url") or "",
                "thumb": _pick_image(
                    ep,
                    ("tile_image", "miniature_paysage_image", "banner_image", "poster_image"),
                )
                or card["thumb"],
            }

        top_contents = raw.get("contents") or []
        if raw.get("type") == "video" and not top_contents:
            direct_videos.append(
                {
                    "id": raw.get("id"),
                    "slug": raw.get("slug") or slug,
                    "name": card["name"],
                    "description": description,
                    "duration": _parse_int(raw.get("duration")) or 0,
                    "season_number": 0,
                    "episode_number": 1,
                    "pivot_index": 0,
                    "stream_url": raw.get("stream_url") or "",
                    "thumb": card["backdrop"] or card["thumb"],
                }
            )
        else:
            for s_idx, item in enumerate(top_contents):
                if not isinstance(item, dict):
                    continue
                if item.get("type") == "playlist":
                    s_name = _clean_text(item.get("name")) or f"Saison {s_idx + 1}"
                    m_s = re.search(r"(?:S|Saison|Season|الموسم)\s*(\d+)", s_name, re.IGNORECASE)
                    s_num = int(m_s.group(1)) if m_s else (s_idx + 1)
                    eps_raw = item.get("contents") or []
                    eps = [
                        format_episode(ep, idx, s_num)
                        for idx, ep in enumerate(eps_raw)
                        if isinstance(ep, dict) and ep.get("id")
                    ]
                    eps.sort(key=lambda e: (e["episode_number"], e["pivot_index"]))
                    seasons.append(
                        {
                            "id": item.get("id"),
                            "name": s_name,
                            "season_number": s_num,
                            "episodes": eps,
                        }
                    )
                elif item.get("type") == "video" and item.get("id"):
                    direct_videos.append(format_episode(item, len(direct_videos), 1))

            seasons.sort(key=lambda s: s["season_number"])
            if direct_videos and not seasons:
                direct_videos.sort(key=lambda e: (e["episode_number"], e["pivot_index"]))
                seasons.append(
                    {
                        "id": raw.get("id"),
                        "name": "الحلقات" if lang == "ar" else "Épisodes",
                        "season_number": 1,
                        "episodes": direct_videos,
                    }
                )

        is_series = raw.get("type") == "playlist" or len(seasons) > 0
        movie_video = direct_videos[0] if (not is_series and direct_videos) else None

        similars = [
            self.normalize_card(s)
            for s in (raw.get("similars") or [])
            if isinstance(s, dict) and s.get("slug")
        ]
        genres, directors, actors, cast = _extract_taxonomies(raw, title_name=card["name"])
        trailer_url, trailer_vid = _extract_trailer(raw)

        result = {
            "id": raw.get("id"),
            "slug": raw.get("slug") or slug,
            "name": card["name"],
            "type": raw.get("type") or "video",
            "is_series": is_series,
            "year": card["year"],
            "duration": _parse_int(raw.get("duration")) or 0,
            "description": description,
            "poster": card["poster"],
            "backdrop": card["backdrop"],
            "thumb": card["thumb"],
            "trailer_url": trailer_url,
            "trailer_video_id": trailer_vid,
            "genres": genres,
            "directors": directors,
            "actors": actors,
            "cast": cast,
            "metadata": metadata,
            "movie": movie_video,
            "seasons": seasons,
            "total_episodes": sum(len(s["episodes"]) for s in seasons),
            "similars": similars[:12],
            "card": card,
        }
        self.cache.set(cache_key, result, ttl_seconds=300)
        logger.info(
            f"Loaded content '{card['name']}' ({slug}): {len(seasons)} seasons, "
            f"{result['total_episodes']} eps, {len(cast)} cast, trailer={bool(trailer_url)}"
        )
        return result

    def resolve_stream(
        self,
        video_id: int | str,
        stream_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Resolve raw HLS URL -> normalize double slashes -> sign via BunnyCDN signer -> parse variants/audio/subs."""
        raw_m3u8 = ""
        t0 = time.monotonic()

        proxy_url = (stream_url or "").strip()
        if not proxy_url or not proxy_url.startswith("http"):
            proxy_url = f"{API_URL}/pages/proxy/content/{video_id}/stream_url"
        else:
            proxy_url = proxy_url.split("?", 1)[0]

        if "proxy/content/" in proxy_url:
            resp = self.session.get(proxy_url, timeout=(8, 20))
            if resp.status_code == 200 and resp.text.strip().startswith("http"):
                raw_m3u8 = resp.text.strip()
        elif proxy_url.endswith(".m3u8") or ".m3u8?" in proxy_url:
            raw_m3u8 = proxy_url

        if not raw_m3u8:
            raw_m3u8 = f"https://vod.prod.forja.ma/vod/SNRT/{video_id}/playlist.m3u8"

        # CRITICAL: Normalize accidental double slashes BEFORE signing so BunnyCDN token_path matches!
        clean_base_m3u8 = normalize_url_path(raw_m3u8.split("?", 1)[0])
        existing_query = raw_m3u8.split("?", 1)[1] if "?" in raw_m3u8 else ""

        token_query = ""
        signed_url = clean_base_m3u8

        signer_resp = self.session.get(
            SIGNER_URL,
            params={"url": clean_base_m3u8},
            timeout=(8, 20),
        )
        if signer_resp.status_code == 200:
            tok = signer_resp.text.strip()
            if tok.startswith("http"):
                parsed = urlparse(tok)
                token_query = parsed.query
                signed_url = tok
            elif tok and ("=" in tok):
                token_query = tok.lstrip("?")
                signed_url = append_query(clean_base_m3u8, token_query)
        elif existing_query:
            token_query = existing_query
            signed_url = append_query(clean_base_m3u8, existing_query)

        master_resp = self.session.get(signed_url, timeout=(8, 20))
        if master_resp.status_code != 200 and signed_url != clean_base_m3u8:
            alt = self.session.get(clean_base_m3u8, timeout=(8, 20))
            if alt.status_code == 200 and "#EXTM3U" in alt.text:
                master_resp = alt
                token_query = ""
                signed_url = clean_base_m3u8

        if master_resp.status_code != 200 or "#EXTM3U" not in master_resp.text:
            logger.error(f"Stream resolution failed for video {video_id}: HTTP {master_resp.status_code}")
            raise RuntimeError(
                f"Failed to fetch HLS playlist (HTTP {master_resp.status_code}) for video {video_id}"
            )

        parsed_master = parse_master_playlist(
            master_resp.text,
            base_url=clean_base_m3u8,
            token_query=token_query,
        )
        dur = (time.monotonic() - t0) * 1000
        logger.info(
            f"Resolved stream video={video_id} ({len(parsed_master['variants'])} variants, "
            f"{len(parsed_master['subtitle_tracks'])} subs) in {dur:.0f}ms"
        )
        return {
            "video_id": str(video_id),
            "raw_url": clean_base_m3u8,
            "signed_url": signed_url,
            "token_query": token_query,
            "master_text": master_resp.text,
            "variants": parsed_master["variants"],
            "audio_tracks": parsed_master["audio_tracks"],
            "subtitle_tracks": parsed_master["subtitle_tracks"],
        }

    def fetch_media_playlist(self, playlist_url: str, token_query: str = "") -> Dict[str, Any]:
        url = append_query(playlist_url, token_query)
        resp = self.session.get(url, timeout=(8, 20))
        resp.raise_for_status()
        return parse_media_playlist(resp.text, playlist_url=url, token_query=token_query)
