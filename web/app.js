/* Forja Desktop v2.0 — Unified Flagship Cinema App (Stream + Download + Offline Library + Web Mode) */

const API_BASE = (window.FORJA_API_BASE || "").replace(/\/+$/, "");

const I18N = {
  fr: {
    nav_home: "Accueil",
    nav_library: "Bibliothèque",
    nav_downloads: "Téléchargements",
    nav_settings: "Paramètres",
    nav_catalog: "Catalogue",
    open_folder: "Ouvrir le dossier",
    loading_catalog: "Chargement du catalogue Forja...",
    search_placeholder: "Rechercher un film, une série ou coller un lien forja.ma...",
    featured_tag: "À la une sur Forja",
    view_download: "Épisodes & Infos",
    watch_now: "Regarder",
    watch_movie: "Regarder le film",
    watch_first_ep: "Regarder Ép. 1",
    watch_trailer: "Bande-annonce",
    official_trailer: "Bande-annonce officielle",
    see_all: "Tout voir",
    series_badge: "Série",
    film_badge: "Film",
    all_genres: "Tous",
    filter_placeholder: "Filtrer cette liste...",
    filter_episodes_placeholder: "Filtrer les épisodes (ex: 12)...",
    search_results: "Résultats pour",
    fuzzy_showing: "Affichage des résultats pour",
    catalog_all: "Tout le catalogue",
    no_results: "Aucun résultat trouvé.",
    back: "Retour",
    episodes_label: "épisodes",
    quality: "Qualité",
    best_quality: "Meilleure (Auto)",
    subtitles: "Sous-titres",
    sub_none: "Aucun",
    sub_off: "Désactivés",
    sub_all: "Toutes les langues",
    download_movie: "Télécharger le film",
    download_episode: "Télécharger",
    download_selected: "Télécharger la sélection",
    selected_count: "sélectionné(s)",
    select_all: "Tout sélectionner",
    select_first10: "1–10",
    clear_selection: "Effacer",
    downloaded_badge: "Téléchargé",
    similars: "Titres similaires",
    cast_gallery: "Distribution & Acteurs",
    lib_title: "Bibliothèque hors ligne",
    lib_empty: "Aucune vidéo téléchargée pour le moment. Téléchargez des films ou épisodes pour les regarder sans connexion.",
    lib_offline_badge: "MP4 Hors ligne",
    lib_delete_confirm: "Supprimer définitivement cette vidéo de votre disque ?",
    lib_deleted: "Vidéo supprimée de la bibliothèque",
    lib_refresh: "Actualiser",
    dl_title: "Téléchargements",
    dl_active: "Actifs",
    dl_queued: "En attente",
    dl_completed: "Terminés",
    dl_speed: "Vitesse",
    dl_clear: "Nettoyer terminés",
    dl_empty: "Aucun téléchargement pour le moment. Parcourez le catalogue pour commencer !",
    filter_all: "Tous",
    filter_active: "En cours",
    filter_done: "Terminés",
    filter_failed: "Échecs",
    pause: "Pause",
    resume: "Reprendre",
    cancel: "Annuler",
    retry: "Réessayer",
    open_file: "Lire",
    open_external: "Externe",
    reveal_folder: "Dossier",
    remove: "Supprimer",
    settings_title: "Paramètres",
    settings_storage: "Dossier & Organisation",
    download_dir: "Dossier de téléchargement",
    download_dir_hint: "Où enregistrer les films et séries téléchargés",
    browse: "Parcourir...",
    organize_show: "Organiser par série / saison",
    organize_show_hint: "Crée des sous-dossiers Série/Saison 01 automatiquement",
    settings_video: "Vidéo & Sous-titres",
    default_quality: "Qualité par défaut",
    default_quality_hint: "Utilisée lors de l'ajout rapide à la file",
    default_subtitles: "Sous-titres par défaut",
    default_subtitles_hint: "Télécharge les sous-titres quand disponibles (AR, FR, EN, TZM...)",
    embed_subtitles: "Intégrer les sous-titres dans le MP4",
    embed_subtitles_hint: "Ajoute des pistes de sous-titres activables dans VLC / TV",
    save_sub_file: "Enregistrer aussi un fichier .srt",
    save_sub_file_hint: "Utile pour le lecteur intégré et les lecteurs TV externes",
    settings_perf: "Performance, Cache & Langue",
    segment_workers: "Connexions parallèles par vidéo",
    segment_workers_hint: "Plus rapide avec 6–12 connexions simultanées",
    max_concurrent: "Téléchargements simultanés",
    max_concurrent_hint: "Nombre d'épisodes téléchargés en même temps",
    use_image_proxy: "Cache local des affiches (Wi-Fi lent)",
    use_image_proxy_hint: "Enregistre les couvertures localement pour un chargement fiable et instantané",
    catalog_lang: "Langue du catalogue Forja",
    catalog_lang_hint: "Titres et descriptions en Français ou Arabe",
    clear_cache: "Vider le cache",
    clear_cache_hint: "Actualiser le catalogue et le cache d'images",
    settings_about: "À propos & Diagnostics",
    about_engine: "Moteur FFmpeg",
    about_engine_ok: "Prêt (remuxage MP4 sans perte)",
    about_engine_missing: "Non détecté",
    open_log_file: "Ouvrir forja.log",
    toast_queued: "Ajouté à la file de téléchargement",
    toast_web_starting: "Téléchargement lancé dans votre navigateur...",
    toast_batch_queued: "épisodes ajoutés à la file",
    toast_saved: "Paramètres enregistrés",
    toast_cache_cleared: "Cache vidé",
    toast_ffmpeg_missing: "FFmpeg introuvable — requis pour fusionner en MP4",
    toast_stream_error: "Erreur de lecture du flux HLS. Réessayez.",
    toast_quality_switched: "Qualité réglée sur",
    prev_page: "Précédent",
    next_page: "Suivant",
    page_label: "Page",
    director_label: "Réalisation",
    cast_label: "Casting",
    auto_adaptive: "Auto (Adaptatif)",
    local_mp4: "MP4 Local",
    next_episode: "Épisode suivant",
    settings_basic: "Paramètres essentiels",
    advanced_mode: "Paramètres avancés",
    advanced_mode_hint: "Réservé aux utilisateurs avancés (désactivé par défaut)",
    advanced_tag: "Avancé",
    advanced_warning: "Attention : modifier les paramètres avancés sans précaution peut ralentir vos téléchargements ou affecter la compatibilité vidéo. Ne modifiez ces options que si vous savez ce que vous faites.",
    reset_defaults: "Réinitialiser par défaut",
    reset_defaults_hint: "Restaurer les paramètres recommandés en toute sécurité",
    toast_reset_done: "Paramètres avancés réinitialisés",
    settings_watch_cache: "Cache de lecture & Wi-Fi lent",
    slow_wifi_mode: "Mode Wi-Fi lent (Anti-coupures)",
    slow_wifi_mode_hint: "Démarrage rapide, tampon profond 3–5 min, préchargement parallèle et reconnexion auto",
    stream_cache_enabled: "Enregistrer localement les vidéos regardées",
    stream_cache_enabled_hint: "Rejoue instantanément les parties déjà vues depuis le disque (même hors ligne) et charge le reste par Internet",
    stream_cache_dir: "Dossier du cache de lecture",
    stream_cache_dir_hint: "Emplacement où stocker les segments regardés",
    stream_cache_limit: "Limite maximale du cache",
    stream_cache_limit_hint: "Arrête d'enregistrer de nouveaux segments dès que cette taille est atteinte",
    stream_cache_policy: "Quand la limite du cache est atteinte",
    stream_cache_policy_hint: "Choisissez d'arrêter l'enregistrement ou de supprimer les plus anciens",
    policy_stop: "Arrêter l'enregistrement (garder les vidéos vues)",
    policy_auto_evict: "Supprimer les plus anciennes automatiquement (LRU)",
    clear_stream_cache: "Vider le cache de lecture",
    clear_stream_cache_hint: "Supprimer tous les segments regardés enregistrés sur le disque",
    cache_limit_reached: "Limite atteinte — enregistrement en pause",
    cache_videos_label: "vidéos",
    cache_segments_label: "segments",
    toast_stream_cache_cleared: "Cache de lecture vidé",
    toast_slow_wifi_on: "Mode Wi-Fi lent activé — tampon 3 min + préchargement actif",
    toast_slow_wifi_off: "Mode Wi-Fi lent désactivé",
    toast_playing_cached: "Lecture depuis le cache local",
    player_slow_wifi: "Wi-Fi lent",
    player_reconnecting: "Reconnexion...",
    cached_full_badge: "En cache",
    cached_part_badge: "Cache",
    cached_completing_badge: "Finalisation",
    cached_paused_watching: "En pause pendant la lecture",
    offline_mode_btn: "Hors ligne",
    offline_mode_active: "Mode hors ligne",
    offline_banner_msg: "Mode hors ligne — affichage de vos téléchargements MP4 et vidéos enregistrées automatiquement",
    go_online: "Reconnecter",
    lib_stat_ready: "Prêts hors ligne",
    lib_stat_autosaved: "Auto-enregistrés",
    lib_stat_partial: "Partiels",
    lib_stat_space: "Espace local",
    lib_filter_ready: "Prêts 100%",
    lib_filter_mp4: "MP4",
    lib_filter_autosaved: "Auto-enregistrés",
    lib_filter_partial: "Partiels",
    autosaved_badge: "Auto-enregistré 100%",
    export_mp4: "Exporter MP4",
    exporting_mp4: "Export...",
    finish_offline: "Compléter",
    toast_mp4_exported: "MP4 enregistré sans Internet",
    toast_completing_started: "Téléchargement des parties manquantes lancé...",
    toast_cache_video_deleted: "Vidéo supprimée du cache local",
    toast_offline_fallback: "Pas d'Internet — bascule automatique en mode hors ligne",
    dl_filter_autosaved: "Auto-enregistrés",
    dl_autosaved_tag: "Auto-enregistré (Cache)",
    stream_cache_auto_complete: "Compléter automatiquement à partir de 85%",
    stream_cache_auto_complete_hint: "Télécharge l'intro/outro manquantes uniquement quand vous ne regardez pas (0 Ko/s pendant la lecture)",
    stream_cache_auto_pct: "Seuil de complétion automatique",
    stream_cache_auto_pct_hint: "Pourcentage regardé à partir duquel les parties restantes sont complétées automatiquement",
  },
  ar: {
    nav_home: "الرئيسية",
    nav_library: "المكتبة المحلية",
    nav_downloads: "التحميلات",
    nav_settings: "الإعدادات",
    nav_catalog: "الأقسام",
    open_folder: "فتح مجلد التحميل",
    loading_catalog: "جاري تحميل مكتبة فرجة...",
    search_placeholder: "ابحث عن فيلم أو مسلسل أو الصق رابط forja.ma...",
    featured_tag: "مختارات فرجة",
    view_download: "الحلقات والتفاصيل",
    watch_now: "مشاهدة",
    watch_movie: "مشاهدة الفيلم",
    watch_first_ep: "مشاهدة الحلقة 1",
    watch_trailer: "الإعلان التشويقي",
    official_trailer: "الإعلان الرسمي",
    see_all: "عرض الكل",
    series_badge: "مسلسل",
    film_badge: "فيلم",
    all_genres: "الكل",
    filter_placeholder: "تصفية هذه القائمة...",
    filter_episodes_placeholder: "تصفية الحلقات (مثال: 12)...",
    search_results: "نتائج البحث عن",
    fuzzy_showing: "عرض النتائج المقاربة لـ",
    catalog_all: "جميع الأعمال",
    no_results: "لم يتم العثور على نتائج.",
    back: "رجوع",
    episodes_label: "حلقات",
    quality: "الجودة",
    best_quality: "أعلى جودة (تلقائي)",
    subtitles: "الترجمة",
    sub_none: "بدون ترجمة",
    sub_off: "إيقاف",
    sub_all: "جميع اللغات",
    download_movie: "تحميل الفيلم",
    download_episode: "تحميل",
    download_selected: "تحميل المحدد",
    selected_count: "محدد",
    select_all: "تحديد الكل",
    select_first10: "1–10",
    clear_selection: "إلغاء",
    downloaded_badge: "تم التحميل",
    similars: "أعمال مشابهة",
    cast_gallery: "طاقم التمثيل",
    lib_title: "المكتبة بدون إنترنت",
    lib_empty: "لا توجد فيديوهات محملة حالياً. قم بتحميل الأفلام أو الحلقات لمشاهدتها بدون إنترنت.",
    lib_offline_badge: "MP4 محلي",
    lib_delete_confirm: "هل تريد حذف هذا الفيديو نهائياً من جهازك؟",
    lib_deleted: "تم حذف الفيديو من المكتبة",
    lib_refresh: "تحديث",
    dl_title: "إدارة التحميلات",
    dl_active: "قيد التحميل",
    dl_queued: "في الانتظار",
    dl_completed: "مكتمل",
    dl_speed: "السرعة",
    dl_clear: "مسح المكتمل",
    dl_empty: "لا توجد تحميلات حالياً. تصفح المكتبة للبدء!",
    filter_all: "الكل",
    filter_active: "النشطة",
    filter_done: "المكتملة",
    filter_failed: "الفاشلة",
    pause: "إيقاف مؤقت",
    resume: "استئناف",
    cancel: "إلغاء",
    retry: "إعادة المحاولة",
    open_file: "تشغيل",
    open_external: "مشغل خارجي",
    reveal_folder: "المجلد",
    remove: "حذف",
    settings_title: "الإعدادات",
    settings_storage: "التخزين والتنظيم",
    download_dir: "مجلد التحميل",
    download_dir_hint: "مكان حفظ الأفلام والمسلسلات",
    browse: "اختيار مجلد...",
    organize_show: "تنظيم حسب المسلسل والموسم",
    organize_show_hint: "إنشاء مجلد لكل مسلسل وموسم تلقائياً",
    settings_video: "الفيديو والترجمة",
    default_quality: "الجودة الافتراضية",
    default_quality_hint: "تُستخدم عند التحميل السريع",
    default_subtitles: "لغة الترجمة الافتراضية",
    default_subtitles_hint: "تحميل الترجمة عند توفرها (العربية، الفرنسية، الأمازيغية...)",
    embed_subtitles: "دمج الترجمة داخل ملف MP4",
    embed_subtitles_hint: "إضافة مسارات ترجمة قابلة للتفعيل في VLC والتلفاز",
    save_sub_file: "حفظ ملف .srt منفصل أيضاً",
    save_sub_file_hint: "مفيد للمشغل الداخلي ومشغلات التلفاز الخارجية",
    settings_perf: "الأداء، التخزين المؤقت واللغة",
    segment_workers: "الاتصالات المتوازية لكل فيديو",
    segment_workers_hint: "تحميل أسرع باستخدام 6 إلى 12 اتصال متوازي",
    max_concurrent: "التحميلات المتزامنة",
    max_concurrent_hint: "عدد الحلقات التي تُحمَّل في نفس الوقت",
    use_image_proxy: "تخزين الأغلفة محلياً (للإنترنت البطيء)",
    use_image_proxy_hint: "يحفظ صور الأغلفة على الجهاز لتحميل أسرع ومضمون",
    catalog_lang: "لغة مكتبة فرجة",
    catalog_lang_hint: "عرض العناوين والوصف بالعربية أو الفرنسية",
    clear_cache: "مسح الذاكرة المؤقتة",
    clear_cache_hint: "تحديث بيانات مكتبة Forja.ma وصور الأغلفة",
    settings_about: "حول التطبيق والسجلات",
    about_engine: "محرك FFmpeg",
    about_engine_ok: "جاهز (دمج MP4 بدون فقدان جودة)",
    about_engine_missing: "غير موجود",
    open_log_file: "فتح سجل forja.log",
    toast_queued: "تمت الإضافة إلى قائمة التحميل",
    toast_web_starting: "بدأ التحميل في المتصفح...",
    toast_batch_queued: "حلقات أُضيفت إلى قائمة التحميل",
    toast_saved: "تم حفظ الإعدادات",
    toast_cache_cleared: "تم مسح الذاكرة المؤقتة",
    toast_ffmpeg_missing: "FFmpeg غير موجود — مطلوب لحفظ ملفات MP4",
    toast_stream_error: "تعذر تشغيل البث. يرجى المحاولة مجدداً.",
    toast_quality_switched: "تم تغيير الجودة إلى",
    prev_page: "السابق",
    next_page: "التالي",
    page_label: "صفحة",
    director_label: "إخراج",
    cast_label: "بطولة",
    auto_adaptive: "تلقائي",
    local_mp4: "ملف محلي",
    next_episode: "الحلقة التالية",
    settings_basic: "الإعدادات الأساسية",
    advanced_mode: "الإعدادات المتقدمة",
    advanced_mode_hint: "خيارات للمستخدمين المتقدمين فقط (معطلة افتراضياً لحمايتك)",
    advanced_tag: "متقدم",
    advanced_warning: "تنبيه للمستخدمين: تغيير الإعدادات المتقدمة بشكل غير صحيح قد يؤثر على سرعة التحميل أو توافق الفيديو. يُنصح بعدم تعديلها إلا إذا كنت تعرف ما تفعل.",
    reset_defaults: "استعادة الإعدادات الموصى بها",
    reset_defaults_hint: "إرجاع الخيارات المتقدمة إلى القيم الافتراضية الآمنة",
    toast_reset_done: "تمت استعادة الإعدادات الموصى بها",
    settings_watch_cache: "تخزين المشاهدة والإنترنت البطيء",
    slow_wifi_mode: "وضع الإنترنت البطيء (بدون تقطيع)",
    slow_wifi_mode_hint: "تشغيل سريع، تخزين مسبق لـ 3 إلى 5 دقائق، تحميل متوازي للمقاطع التالية وإعادة اتصال تلقائية",
    stream_cache_enabled: "حفظ الفيديوهات والمقاطع المُشاهدة محلياً",
    stream_cache_enabled_hint: "يعيد تشغيل الأجزاء التي شاهدتها سابقاً فوراً من جهازك (حتى بدون إنترنت) ويحمل الأجزاء الجديدة فقط من الإنترنت",
    stream_cache_dir: "مجلد حفظ ذاكرة المشاهدة",
    stream_cache_dir_hint: "المكان الذي تُحفظ فيه مقاطع الفيديوهات المُشاهدة",
    stream_cache_limit: "الحد الأقصى للتخزين",
    stream_cache_limit_hint: "يتوقف التطبيق عن حفظ مقاطع جديدة تلقائياً عند الوصول لهذا الحجم",
    stream_cache_policy: "عند امتلاء مساحة التخزين",
    stream_cache_policy_hint: "اختر إيقاف الحفظ أو حذف أقدم الفيديوهات تلقائياً",
    policy_stop: "إيقاف الحفظ الجديد (الاحتفاظ بما تم حفظه)",
    policy_auto_evict: "حذف أقدم الفيديوهات تلقائياً لإفساح المساحة",
    clear_stream_cache: "مسح ذاكرة المشاهدة",
    clear_stream_cache_hint: "حذف جميع مقاطع المشاهدة المحفوظة من القرص",
    cache_limit_reached: "تم بلوغ الحد الأقصى — توقف الحفظ الجديد",
    cache_videos_label: "فيديو",
    cache_segments_label: "مقطع",
    toast_stream_cache_cleared: "تم مسح ذاكرة المشاهدة بنجاح",
    toast_slow_wifi_on: "تم تفعيل وضع الإنترنت البطيء — تخزين مسبق 3 دقائق",
    toast_slow_wifi_off: "تم إيقاف وضع الإنترنت البطيء",
    toast_playing_cached: "تشغيل سريع من الذاكرة المحلية",
    player_slow_wifi: "واي فاي بطيء",
    player_reconnecting: "جاري إعادة الاتصال...",
    cached_full_badge: "محفوظ بالكامل",
    cached_part_badge: "محفوظ",
    cached_completing_badge: "جاري الإكمال",
    cached_paused_watching: "متوقف أثناء المشاهدة",
    offline_mode_btn: "بدون إنترنت",
    offline_mode_active: "وضع بدون إنترنت",
    offline_banner_msg: "وضع عدم الاتصال — يتم عرض الفيديوهات المحملة والمحفوظة تلقائياً فقط",
    go_online: "العودة للإنترنت",
    lib_stat_ready: "جاهز بدون إنترنت",
    lib_stat_autosaved: "محفوظ تلقائياً",
    lib_stat_partial: "جزئي",
    lib_stat_space: "المساحة المحلية",
    lib_filter_ready: "جاهز 100%",
    lib_filter_mp4: "ملفات MP4",
    lib_filter_autosaved: "محفوظ تلقائياً",
    lib_filter_partial: "جزئي",
    autosaved_badge: "محفوظ تلقائياً 100%",
    export_mp4: "حفظ كـ MP4",
    exporting_mp4: "جاري الحفظ...",
    finish_offline: "إكمال الباقي",
    toast_mp4_exported: "تم حفظ ملف MP4 محلياً بدون إنترنت",
    toast_completing_started: "بدأ تحميل الأجزاء المتبقية فقط...",
    toast_cache_video_deleted: "تم حذف الفيديو من ذاكرة المشاهدة",
    toast_offline_fallback: "لا يوجد اتصال — تم التبديل تلقائياً لوضع بدون إنترنت",
    dl_filter_autosaved: "المحفوظ تلقائياً",
    dl_autosaved_tag: "محفوظ تلقائياً (ذاكرة المشاهدة)",
    stream_cache_auto_complete: "إكمال الحلقات تلقائياً عند تجاوز 85%",
    stream_cache_auto_complete_hint: "يكمل تلقائياً المقدمة والنهاية المتبقية فقط عند التوقف عن المشاهدة (لا يستهلك الإنترنت أثناء المشاهدة)",
    stream_cache_auto_pct: "نسبة الإكمال التلقائي",
    stream_cache_auto_pct_hint: "النسبة التي يبدأ عندها التطبيق إكمال الأجزاء المتبقية تلقائياً",
  },
  en: {
    nav_home: "Home",
    nav_library: "Offline Library",
    nav_downloads: "Downloads",
    nav_settings: "Settings",
    nav_catalog: "Catalog",
    open_folder: "Open Folder",
    loading_catalog: "Loading Forja catalog...",
    search_placeholder: "Search movies, series, or paste a forja.ma URL...",
    featured_tag: "Featured on Forja",
    view_download: "Episodes & Info",
    watch_now: "Watch",
    watch_movie: "Watch Movie",
    watch_first_ep: "Watch Ep. 1",
    watch_trailer: "Watch Trailer",
    official_trailer: "Official Trailer",
    see_all: "See all",
    series_badge: "Series",
    film_badge: "Film",
    all_genres: "All",
    filter_placeholder: "Filter this list...",
    filter_episodes_placeholder: "Filter episodes (e.g. 12)...",
    search_results: "Search results for",
    fuzzy_showing: "Showing smart matches for",
    catalog_all: "Full Catalog",
    no_results: "No matching titles found.",
    back: "Back",
    episodes_label: "episodes",
    quality: "Quality",
    best_quality: "Best (Auto)",
    subtitles: "Subtitles",
    sub_none: "None",
    sub_off: "Off",
    sub_all: "All languages",
    download_movie: "Download Movie",
    download_episode: "Download",
    download_selected: "Download Selected",
    selected_count: "selected",
    select_all: "Select All",
    select_first10: "1–10",
    clear_selection: "Clear",
    downloaded_badge: "Downloaded",
    similars: "Similar Titles",
    cast_gallery: "Cast & Crew",
    lib_title: "Offline Library",
    lib_empty: "No downloaded videos yet. Download movies or episodes to watch anytime offline.",
    lib_offline_badge: "Offline MP4",
    lib_delete_confirm: "Permanently delete this video from your disk?",
    lib_deleted: "Video deleted from offline library",
    lib_refresh: "Refresh",
    dl_title: "Downloads",
    dl_active: "Active",
    dl_queued: "Queued",
    dl_completed: "Completed",
    dl_speed: "Speed",
    dl_clear: "Clear Finished",
    dl_empty: "No downloads yet. Browse the catalog to get started!",
    filter_all: "All",
    filter_active: "Active",
    filter_done: "Completed",
    filter_failed: "Failed",
    pause: "Pause",
    resume: "Resume",
    cancel: "Cancel",
    retry: "Retry",
    open_file: "Watch",
    open_external: "External",
    reveal_folder: "Folder",
    remove: "Remove",
    settings_title: "Settings",
    settings_storage: "Storage & Organization",
    download_dir: "Download Folder",
    download_dir_hint: "Where downloaded movies and series are saved",
    browse: "Browse...",
    organize_show: "Organize by show & season",
    organize_show_hint: "Automatically create Show/Season folders for series",
    settings_video: "Video & Subtitles",
    default_quality: "Default Quality",
    default_quality_hint: "Used for quick downloads and batch queues",
    default_subtitles: "Default Subtitles",
    default_subtitles_hint: "Download subtitles when available (AR, FR, EN, TZM...)",
    embed_subtitles: "Embed subtitles inside MP4",
    embed_subtitles_hint: "Soft subtitle tracks supported by VLC & modern TVs",
    save_sub_file: "Also save .srt sidecar file",
    save_sub_file_hint: "Helpful for the built-in player and external TV players",
    settings_perf: "Performance, Cache & Language",
    segment_workers: "Parallel segments per video",
    segment_workers_hint: "Faster downloads with 6–12 concurrent connections",
    max_concurrent: "Simultaneous downloads",
    max_concurrent_hint: "How many episodes download at the same time",
    use_image_proxy: "Local cover cache (slow Wi-Fi helper)",
    use_image_proxy_hint: "Caches posters locally on disk for reliable instant artwork loading",
    catalog_lang: "Forja Catalog Language",
    catalog_lang_hint: "Show titles and descriptions in French or Arabic",
    clear_cache: "Clear Cache",
    clear_cache_hint: "Refresh catalog data and cached poster images",
    settings_about: "About & Diagnostics",
    about_engine: "FFmpeg Engine",
    about_engine_ok: "Ready (lossless HLS-to-MP4 remux)",
    about_engine_missing: "Not detected",
    open_log_file: "Open forja.log",
    toast_queued: "Added to download queue",
    toast_web_starting: "Browser download started...",
    toast_batch_queued: "episodes added to download queue",
    toast_saved: "Settings saved",
    toast_cache_cleared: "Cache cleared",
    toast_ffmpeg_missing: "FFmpeg not found — required for MP4 remuxing",
    toast_stream_error: "Playback failed or stream expired. Please retry.",
    toast_quality_switched: "Stream quality set to",
    prev_page: "Previous",
    next_page: "Next",
    page_label: "Page",
    director_label: "Director",
    cast_label: "Cast",
    auto_adaptive: "Auto (Adaptive)",
    local_mp4: "Local MP4",
    next_episode: "Next Episode",
    settings_basic: "Essential Settings",
    advanced_mode: "Advanced Settings",
    advanced_mode_hint: "For power users only (locked off by default to prevent accidental changes)",
    advanced_tag: "Advanced",
    advanced_warning: "Warning: Changing advanced settings incorrectly may slow down downloads or affect video compatibility. Only adjust these if you know what you are doing.",
    reset_defaults: "Reset to Recommended",
    reset_defaults_hint: "Safely restore default performance and subtitle settings",
    toast_reset_done: "Advanced settings restored to defaults",
    settings_watch_cache: "Watch Cache & Slow Wi-Fi",
    slow_wifi_mode: "Slow Wi-Fi Mode (Anti-Buffering)",
    slow_wifi_mode_hint: "Fast-start quality, deep 3–5 min buffer cushion, parallel look-ahead prefetching & auto-reconnect",
    stream_cache_enabled: "Save watched videos locally (Watch Cache)",
    stream_cache_enabled_hint: "Replays previously watched parts instantly from disk (even offline) and only fetches unwatched parts from the internet",
    stream_cache_dir: "Watch Cache Folder",
    stream_cache_dir_hint: "Where cached watched video segments are saved",
    stream_cache_limit: "Storage Limit",
    stream_cache_limit_hint: "Stops saving new segments once this limit is reached",
    stream_cache_policy: "When storage limit is reached",
    stream_cache_policy_hint: "Choose whether to stop saving or auto-delete oldest watched videos",
    policy_stop: "Stop saving new parts (keep watched)",
    policy_auto_evict: "Auto-delete oldest watched videos (LRU)",
    clear_stream_cache: "Clear Watch Cache",
    clear_stream_cache_hint: "Delete all locally saved watched segments from disk",
    cache_limit_reached: "Limit reached — saving paused",
    cache_videos_label: "videos",
    cache_segments_label: "segments",
    toast_stream_cache_cleared: "Watch cache cleared",
    toast_slow_wifi_on: "Slow Wi-Fi Mode ON — 3 min buffer & prefetch active",
    toast_slow_wifi_off: "Slow Wi-Fi Mode OFF",
    toast_playing_cached: "Playing saved parts from Watch Cache",
    player_slow_wifi: "Slow Wi-Fi",
    player_reconnecting: "Reconnecting...",
    cached_full_badge: "Cached",
    cached_part_badge: "Cached",
    cached_completing_badge: "Completing",
    cached_paused_watching: "Paused while watching",
    offline_mode_btn: "Offline Mode",
    offline_mode_active: "Offline Mode",
    offline_banner_msg: "Offline Mode — showing your downloaded MP4s and auto-saved watch cache videos",
    go_online: "Go Online",
    lib_stat_ready: "Ready Offline",
    lib_stat_autosaved: "Auto-Saved",
    lib_stat_partial: "Partial",
    lib_stat_space: "Local Storage",
    lib_filter_ready: "Ready 100%",
    lib_filter_mp4: "MP4 Files",
    lib_filter_autosaved: "Auto-Saved",
    lib_filter_partial: "Partial",
    autosaved_badge: "Auto-Saved 100%",
    export_mp4: "Save as MP4",
    exporting_mp4: "Saving...",
    finish_offline: "Finish",
    toast_mp4_exported: "Saved as standalone MP4 (0 MB network)",
    toast_completing_started: "Fetching remaining missing segments...",
    toast_cache_video_deleted: "Video removed from Watch Cache",
    toast_offline_fallback: "No internet — switched automatically to Offline Mode",
    dl_filter_autosaved: "Auto-Saved",
    dl_autosaved_tag: "Auto-Saved (Watch Cache)",
    stream_cache_auto_complete: "Auto-complete videos above 85% watched",
    stream_cache_auto_complete_hint: "Fetches skipped intro/outro parts ONLY when you stop watching (0 bandwidth used during playback)",
    stream_cache_auto_pct: "Auto-complete threshold",
    stream_cache_auto_pct_hint: "Percentage watched at which remaining intro/outro segments are auto-fetched",
  },
};

const DEFAULT_MENU_FALLBACK = [
  { slug: "series", name: "Séries", genres: [] },
  { slug: "films", name: "Films", genres: [] },
  { slug: "theatre", name: "Théâtre", genres: [] },
  { slug: "fnqxzgjwehxiksgbfujypbplresdjsiegtngcqwm", name: "Documentaires", genres: [] },
  { slug: "divertissement", name: "Divertissement", genres: [] },
];

const EN_CATEGORY_NAMES = {
  series: "Series",
  films: "Movies",
  theatre: "Theatre",
  fnqxzgjwehxiksgbfujypbplresdjsiegtngcqwm: "Documentaries",
  divertissement: "Entertainment",
};

const AR_CATEGORY_NAMES = {
  series: "سلسلات",
  films: "أفلام",
  theatre: "مسرحيات",
  fnqxzgjwehxiksgbfujypbplresdjsiegtngcqwm: "وثائقيات",
  divertissement: "ترفيه",
};

const ICON_PLAY = `<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="6 4 20 12 6 20 6 4"/></svg>`;
const ICON_DL = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 3v12m0 0l-4.5-4.5M12 15l4.5-4.5M4 19h16"/></svg>`;
const ICON_SPEED = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>`;
const ICON_CLOCK = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>`;
const ICON_SIZE = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>`;
const ICON_SUB = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="6" y1="12" x2="12" y2="12"/><line x1="15" y1="12" x2="18" y2="12"/><line x1="6" y1="15" x2="10" y2="15"/><line x1="13" y1="15" x2="18" y2="15"/></svg>`;

const state = {
  config: {
    ui_lang: "ar",
    catalog_lang: "ar",
    default_quality: "best",
    subtitle_lang: "none",
    use_image_proxy: true,
    stream_cache_enabled: false,
    stream_cache_dir: "",
    stream_cache_max_gb: 10,
    stream_cache_policy: "stop",
    stream_cache_auto_complete: true,
    stream_cache_auto_complete_pct: 85,
    slow_wifi_mode: false,
  },
  health: { mode: "desktop", ffmpeg_available: true, version: "2.2.0", log_path: "" },
  streamCacheStats: null,
  detailCacheMap: {},
  offlineMode: false,
  menu: [],
  view: "home",
  navToken: 0,
  historyStack: [],
  currentSlug: "",
  currentGenreSlug: "",
  currentSearchQuery: "",
  currentSearchPage: 1,
  heroIndex: 0,
  heroTimer: null,
  heroItems: [],
  categoryData: null,
  categoryFilterText: "",
  detailData: null,
  detailSeasonIdx: 0,
  detailEpisodeFilter: "",
  detailSelectedEps: new Set(),
  detailQuality: "best",
  detailSubLang: "none",
  detailStreamInfo: null,
  downloads: [],
  dlSummary: { active: 0, queued: 0, paused: 0, completed: 0, failed: 0, total_speed_bps: 0 },
  dlFilter: "all",
  library: [],
  cachedLibrary: [],
  libFilter: "all",
  libraryFilter: "",
  advancedSettings: false,
  sidebarOpen: false,
  eventSource: null,
  // Player state
  playerOpen: false,
  hls: null,
  playerIdleTimer: null,
  playerRecoverTimer: null,
  playerRecoveryAttempts: 0,
  playerLastCacheTag: "",
  playerCurrentVideoId: "",
  playerPlaylist: [],
  playerPlaylistIdx: -1,
  playerMode: "hls", // "hls" | "offline"
};

function isWebMode() {
  return state.health.mode === "web" || Boolean(API_BASE);
}

function t(key) {
  const lang = state.config.ui_lang || "ar";
  return (I18N[lang] && I18N[lang][key]) || I18N.ar[key] || I18N.fr[key] || key;
}

function catalogLang() {
  return state.config.catalog_lang || (state.config.ui_lang === "fr" ? "fr" : "ar");
}

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function imgSrc(url) {
  if (!url) return "";
  if (url.startsWith("/api/") || url.startsWith("./") || url.startsWith("data:")) return url;
  if (!isWebMode() && state.config.use_image_proxy !== false) {
    return `${API_BASE}/api/image_proxy?url=${encodeURIComponent(url)}`;
  }
  return url;
}

function initialsFor(name) {
  const parts = String(name || "?").trim().split(/\s+/);
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
  return (parts[0] || "?").slice(0, 2).toUpperCase();
}

function logUI(level, message, extra = null) {
  if (isWebMode()) return;
  fetch(`${API_BASE}/api/log`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ level, message, extra }),
  }).catch(() => {});
}

function formatDuration(seconds) {
  const sec = Number(seconds || 0);
  if (!sec || sec <= 0) return "";
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  if (h > 0) return `${h}h ${String(m).padStart(2, "0")}m`;
  return `${m} min`;
}

function formatVideoTime(sec) {
  const s = Math.max(0, Math.floor(Number(sec || 0)));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rem = s % 60;
  if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
  return `${String(m).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
}

function formatBytes(bytes) {
  const b = Number(bytes || 0);
  if (b <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  let idx = 0;
  let val = b;
  while (val >= 1024 && idx < units.length - 1) {
    val /= 1024;
    idx++;
  }
  return `${val.toFixed(idx >= 2 ? 1 : 0)} ${units[idx]}`;
}

function formatSpeed(bps) {
  const b = Number(bps || 0);
  if (b <= 0) return "0 MB/s";
  if (b >= 1024 * 1024) return `${(b / (1024 * 1024)).toFixed(1)} MB/s`;
  return `${(b / 1024).toFixed(0)} KB/s`;
}

function formatEta(seconds) {
  if (seconds === null || seconds === undefined || seconds < 0) return "--:--";
  const s = Math.floor(seconds);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rem = s % 60;
  if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
  return `${String(m).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
}

async function api(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `HTTP ${res.status}`);
  }
  return data;
}

function resetScroll() {
  const main = document.getElementById("mainContent");
  if (main) main.scrollTop = 0;
}

function hideBatchDock() {
  const dock = document.getElementById("batchDock");
  if (dock) dock.classList.add("hidden");
}

function updateBatchDock() {
  const dock = document.getElementById("batchDock");
  if (!dock) return;
  const count = state.detailSelectedEps.size;
  if (state.view !== "detail" || !state.detailData || !state.detailData.is_series || count === 0) {
    dock.classList.add("hidden");
    return;
  }
  dock.classList.remove("hidden");
  document.getElementById("batchDockText").textContent = `${count} ${t("selected_count")}`;
  const qLabel = state.detailQuality === "best" ? t("best_quality") : `${state.detailQuality}p`;
  const sLabel = state.detailSubLang === "none" ? t("sub_none") : state.detailSubLang.toUpperCase();
  document.getElementById("batchDockMeta").textContent = `${qLabel} · ${sLabel}`;
  document.getElementById("batchDockBtnText").textContent = `${t("download_selected")} (${count})`;
}

/* Custom Dark Dropdown Component */
function closeAllDropdowns(exceptId = null) {
  document.querySelectorAll(".fselect.open").forEach((el) => {
    if (!exceptId || el.id !== exceptId) el.classList.remove("open");
  });
}

function fselectHtml(id, options, selectedValue) {
  const selected = options.find((o) => String(o.value) === String(selectedValue)) || options[0] || { value: "", label: "" };
  return `
    <div class="fselect" id="${esc(id)}" data-value="${esc(selected.value)}">
      <button type="button" class="fselect-trigger">
        <span class="fselect-label">${esc(selected.label)}</span>
        <svg class="fselect-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
          <polyline points="6 9 12 15 18 9"/>
        </svg>
      </button>
      <div class="fselect-menu">
        ${options
          .map(
            (o) => `
          <button type="button" class="fselect-option ${String(o.value) === String(selected.value) ? "selected" : ""}" data-opt-value="${esc(o.value)}">
            <span>${esc(o.label)}</span>
            ${String(o.value) === String(selected.value) ? '<span class="fselect-check">✓</span>' : ""}
          </button>
        `
          )
          .join("")}
      </div>
    </div>
  `;
}

function bindFSelect(id, onChange) {
  const root = document.getElementById(id);
  if (!root) return;
  const trigger = root.querySelector(".fselect-trigger");
  trigger.addEventListener("click", (e) => {
    e.stopPropagation();
    const isOpen = root.classList.contains("open");
    closeAllDropdowns();
    if (!isOpen) root.classList.add("open");
  });
  root.querySelectorAll(".fselect-option").forEach((opt) => {
    opt.addEventListener("click", (e) => {
      e.stopPropagation();
      const val = opt.dataset.optValue;
      const label = opt.querySelector("span").textContent;
      root.dataset.value = val;
      root.querySelector(".fselect-label").textContent = label;
      root.querySelectorAll(".fselect-option").forEach((o) => {
        const isSel = o.dataset.optValue === val;
        o.classList.toggle("selected", isSel);
        const oldCheck = o.querySelector(".fselect-check");
        if (oldCheck) oldCheck.remove();
        if (isSel) {
          const chk = document.createElement("span");
          chk.className = "fselect-check";
          chk.textContent = "✓";
          o.appendChild(chk);
        }
      });
      root.classList.remove("open");
      if (onChange) onChange(val);
    });
  });
}

function showToast(msg, type = "info") {
  const box = document.getElementById("toastContainer");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  box.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transition = "opacity 0.25s ease";
    setTimeout(() => el.remove(), 260);
  }, 3200);
}

/* --- Skeleton Loaders --- */

function showHomeSkeleton() {
  const cards = Array.from({ length: 6 }).map(() => `<div class="skel skel-card" style="flex:0 0 172px"></div>`).join("");
  document.getElementById("mainContent").innerHTML = `
    <div class="skel skel-hero"></div>
    <div class="skel skel-title"></div>
    <div class="shelf-row">${cards}</div>
    <div class="skel skel-title" style="margin-top:28px"></div>
    <div class="shelf-row">${cards}</div>
  `;
}

function showGridSkeleton() {
  const cards = Array.from({ length: 12 }).map(() => `<div class="skel skel-card"></div>`).join("");
  document.getElementById("mainContent").innerHTML = `
    <div class="skel skel-title" style="width:220px;height:28px;margin-bottom:22px"></div>
    <div class="poster-grid">${cards}</div>
  `;
}

function showDetailSkeleton() {
  document.getElementById("mainContent").innerHTML = `
    <div class="skel" style="height:280px;border-radius:20px;margin-bottom:24px"></div>
    <div class="skel" style="height:320px;border-radius:20px"></div>
  `;
}

/* --- Localization & Shell --- */

function applyLocalization() {
  const lang = state.config.ui_lang || "ar";
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });

  const searchInput = document.getElementById("globalSearchInput");
  if (searchInput) searchInput.placeholder = t("search_placeholder");

  document.querySelectorAll("#langSwitch .lang-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === lang);
  });
  updateOfflineModeUI();
}

function categoryIconSvg(slug) {
  const s = (slug || "").toLowerCase();
  if (s.includes("serie")) {
    return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M8 21h8M12 19v2"/></svg>`;
  }
  if (s.includes("film")) {
    return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 4v16M17 4v16M3 9h4M17 9h4M3 15h4M17 15h4"/></svg>`;
  }
  if (s.includes("theatre")) {
    return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 5h16v6a8 8 0 0 1-16 0V5z"/><path d="M9 10h.01M15 10h.01M9.5 14a3.5 3.5 0 0 0 5 0"/></svg>`;
  }
  if (s.includes("divert")) {
    return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>`;
  }
  return `<svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M10 8l6 4-6 4V8z"/></svg>`;
}

function displayCategoryName(cat) {
  const ui = state.config.ui_lang || "ar";
  if (ui === "en" && EN_CATEGORY_NAMES[cat.slug]) return EN_CATEGORY_NAMES[cat.slug];
  if (ui === "ar" && AR_CATEGORY_NAMES[cat.slug] && !cat.name) return AR_CATEGORY_NAMES[cat.slug];
  return cat.name || cat.slug;
}

function renderSidebarCategories() {
  const nav = document.getElementById("sidebarCategories");
  const list = state.menu && state.menu.length ? state.menu : DEFAULT_MENU_FALLBACK;
  nav.innerHTML = list
    .map(
      (cat) => `
      <button class="nav-item ${state.view === "category" && state.currentSlug === cat.slug ? "active" : ""}" data-cat-slug="${esc(cat.slug)}">
        ${categoryIconSvg(cat.slug)}
        <span>${esc(displayCategoryName(cat))}</span>
      </button>
    `
    )
    .join("");

  nav.querySelectorAll("[data-cat-slug]").forEach((btn) => {
    btn.addEventListener("click", () => {
      setSidebarOpen(false);
      openCategory(btn.dataset.catSlug);
    });
  });
}

function setSidebarOpen(open) {
  state.sidebarOpen = Boolean(open);
  const shell = document.getElementById("appShell");
  const backdrop = document.getElementById("sidebarBackdrop");
  if (shell) shell.classList.toggle("sidebar-open", state.sidebarOpen);
  if (backdrop) backdrop.classList.toggle("hidden", !state.sidebarOpen);
}

function toggleSidebar() {
  setSidebarOpen(!state.sidebarOpen);
}

function updateActiveNav() {
  document.querySelectorAll(".sidebar .nav-item").forEach((el) => {
    const navType = el.dataset.nav;
    const catSlug = el.dataset.catSlug;
    let isActive = false;
    if (navType) isActive = state.view === navType;
    if (catSlug) isActive = state.view === "category" && state.currentSlug === catSlug;
    el.classList.toggle("active", isActive);
  });
}

function updateDownloadIndicators() {
  const sum = state.dlSummary;
  const activeAutoComplete = (state.cachedLibrary || []).filter((x) => x.completing).length;
  const inFlight = (sum.active || 0) + (sum.queued || 0) + activeAutoComplete;
  const badge = document.getElementById("navDownloadsBadge");
  if (badge) {
    badge.textContent = String(inFlight);
    badge.classList.toggle("hidden", inFlight === 0);
  }
  const menuDot = document.getElementById("menuDlDot");
  if (menuDot) {
    menuDot.classList.toggle("hidden", inFlight === 0);
  }

  const pill = document.getElementById("liveDownloadPill");
  const pillText = document.getElementById("liveDownloadText");
  if (pill && pillText) {
    if (sum.active > 0) {
      pill.classList.remove("hidden");
      pillText.textContent = `${sum.active} · ${formatSpeed(sum.total_speed_bps)}`;
    } else if (activeAutoComplete > 0) {
      pill.classList.remove("hidden");
      pillText.textContent = `${t("cached_completing_badge")} (${activeAutoComplete})`;
    } else {
      pill.classList.add("hidden");
    }
  }
}

function updateLibraryBadge() {
  const badge = document.getElementById("navLibraryBadge");
  if (!badge) return;
  const count = (state.library ? state.library.length : 0) + (state.cachedLibrary ? state.cachedLibrary.length : 0);
  badge.textContent = String(count);
  badge.classList.toggle("hidden", count === 0);
}

function updateOfflineModeUI() {
  const btn = document.getElementById("offlineModeToggleBtn");
  const lbl = document.getElementById("offlineModeToggleText");
  const banner = document.getElementById("offlineModeBanner");
  if (btn) {
    btn.classList.toggle("hidden", isWebMode());
    btn.classList.toggle("active", state.offlineMode);
  }
  if (lbl) {
    lbl.textContent = state.offlineMode ? t("offline_mode_active") : t("offline_mode_btn");
  }
  if (banner) {
    banner.classList.toggle("hidden", !state.offlineMode || isWebMode());
  }
}

async function enterOfflineMode(autoTriggered = false) {
  if (isWebMode()) return;
  state.offlineMode = true;
  updateOfflineModeUI();
  if (autoTriggered) {
    showToast(t("toast_offline_fallback"), "info");
  }
  await openLibrary();
}

async function exitOfflineMode() {
  state.offlineMode = false;
  updateOfflineModeUI();
  await loadMenu();
  await openHome(false);
}

function isVideoCompleted(videoId) {
  const vid = String(videoId);
  return state.downloads.some((d) => String(d.video_id) === vid && d.status === "completed");
}

/* --- Poster Card Template --- */

function posterCardHtml(item) {
  const rawImg = item.poster || item.thumb || item.backdrop || "";
  const img = imgSrc(rawImg);
  const badgeLabel = item.is_series ? t("series_badge") : t("film_badge");
  return `
    <div class="poster-card" data-slug="${esc(item.slug)}" title="${esc(item.name)}">
      <div class="poster-thumb-wrap">
        ${
          img
            ? `<img class="poster-img" src="${esc(img)}" alt="${esc(item.name)}" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display='none';this.nextElementSibling.style.display='flex'" /><div class="poster-fallback" style="display:none">${esc(item.name)}</div>`
            : `<div class="poster-fallback">${esc(item.name)}</div>`
        }
        <div class="poster-hover-overlay">
          <div class="poster-hover-btn">
            ${ICON_PLAY}
          </div>
        </div>
        <span class="poster-badge ${item.is_series ? "series" : ""}">${esc(badgeLabel)}</span>
        ${item.year ? `<span class="poster-year">${esc(item.year)}</span>` : ""}
      </div>
      <div class="poster-info">
        <div class="poster-title" dir="auto">${esc(item.name)}</div>
      </div>
    </div>
  `;
}

function bindPosterClicks(container) {
  container.querySelectorAll(".poster-card[data-slug]").forEach((card) => {
    card.addEventListener("click", () => openDetail(card.dataset.slug));
  });
}

/* --- Home View --- */

function stopHeroAutoplay() {
  if (state.heroTimer) {
    clearInterval(state.heroTimer);
    state.heroTimer = null;
  }
}

async function openHome(pushHistory = true) {
  const token = ++state.navToken;
  stopHeroAutoplay();
  hideBatchDock();
  resetScroll();
  if (pushHistory && state.view !== "home") {
    state.historyStack.push({ view: state.view, slug: state.currentSlug, q: state.currentSearchQuery });
  }
  state.view = "home";
  updateActiveNav();
  showHomeSkeleton();

  try {
    const data = await api(`/api/home?lang=${encodeURIComponent(catalogLang())}`);
    if (token !== state.navToken) return;
    if (state.offlineMode) {
      state.offlineMode = false;
      updateOfflineModeUI();
    }
    state.heroItems = data.featured || [];
    state.heroIndex = 0;
    renderHome(data);
  } catch (err) {
    if (token !== state.navToken) return;
    logUI("error", "Home load failed", { error: err.message });
    if (!isWebMode()) {
      await enterOfflineMode(true);
      return;
    }
    document.getElementById("mainContent").innerHTML = `
      <div class="empty-state">
        <p>${esc(err.message)}</p>
        <button class="btn btn-primary" onclick="openHome(false)">${esc(t("retry"))}</button>
      </div>
    `;
  }
}

function renderHeroHtml(item, total, activeIdx) {
  if (!item) return "";
  const bg = imgSrc(item.backdrop || item.poster || item.thumb || "");
  return `
    <section class="hero" id="heroSection">
      ${bg ? `<img class="hero-bg" src="${esc(bg)}" alt="${esc(item.name)}" referrerpolicy="no-referrer" onerror="this.style.display='none'" />` : ""}
      <div class="hero-overlay"></div>
      <div class="hero-body">
        <div class="hero-tag">${esc(t("featured_tag"))}</div>
        <h1 class="hero-title" dir="auto">${esc(item.name)}</h1>
        <div class="hero-meta">
          <span class="meta-pill accent">${esc(item.is_series ? t("series_badge") : t("film_badge"))}</span>
          ${item.year ? `<span class="meta-pill">${esc(item.year)}</span>` : ""}
          ${(item.genres || []).slice(0, 3).map((g) => `<span class="meta-pill">${esc(g)}</span>`).join("")}
        </div>
        ${item.description ? `<p class="hero-desc" dir="auto">${esc(item.description)}</p>` : ""}
        <div class="hero-actions">
          <button class="btn btn-primary" id="heroOpenBtn">
            ${ICON_PLAY}
            <span>${esc(t("view_download"))}</span>
          </button>
          ${
            item.trailer_url
              ? `<button class="btn btn-secondary" id="heroTrailerBtn">
                  ${ICON_PLAY}
                  <span>${esc(t("watch_trailer"))}</span>
                </button>`
              : ""
          }
        </div>
      </div>
      ${
        total > 1
          ? `<div class="hero-controls">
              <button class="hero-arrow" id="heroPrevBtn" aria-label="Previous">‹</button>
              <div class="hero-dots">${Array.from({ length: total })
                .map((_, i) => `<button class="hero-dot ${i === activeIdx ? "active" : ""}" data-hero-idx="${i}"></button>`)
                .join("")}</div>
              <button class="hero-arrow" id="heroNextBtn" aria-label="Next">›</button>
            </div>`
          : ""
      }
    </section>
  `;
}

function switchHeroTo(index) {
  if (!state.heroItems.length) return;
  state.heroIndex = (index + state.heroItems.length) % state.heroItems.length;
  const mount = document.getElementById("heroMount");
  if (mount) {
    mount.innerHTML = renderHeroHtml(state.heroItems[state.heroIndex], state.heroItems.length, state.heroIndex);
    bindHeroEvents();
  }
}

function renderHome(data) {
  const main = document.getElementById("mainContent");
  const featured = data.featured || [];
  const shelves = data.shelves || [];

  main.innerHTML = `
    <div id="heroMount">${renderHeroHtml(featured[0], featured.length, 0)}</div>
    ${shelves
      .map(
        (shelf, idx) => `
      <section class="shelf">
        <div class="shelf-header">
          <h2 class="shelf-title">${esc(shelf.name)}</h2>
          <div class="shelf-actions">
            <button class="btn btn-circle" data-scroll-row="shelf-${idx}" data-dir="-1">‹</button>
            <button class="btn btn-circle" data-scroll-row="shelf-${idx}" data-dir="1">›</button>
            ${
              shelf.can_see_more
                ? `<button class="btn btn-secondary btn-sm" data-open-cat="${esc(shelf.slug)}">${esc(t("see_all"))}</button>`
                : ""
            }
          </div>
        </div>
        <div class="shelf-row" id="shelf-${idx}">
          ${shelf.items.map(posterCardHtml).join("")}
        </div>
      </section>
    `
      )
      .join("")}
  `;

  bindHeroEvents();
  bindPosterClicks(main);

  main.querySelectorAll("[data-open-cat]").forEach((btn) => {
    btn.addEventListener("click", () => openCategory(btn.dataset.openCat));
  });
  main.querySelectorAll("[data-scroll-row]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const row = document.getElementById(btn.dataset.scrollRow);
      if (!row) return;
      const dir = Number(btn.dataset.dir) * (document.documentElement.dir === "rtl" ? -1 : 1);
      row.scrollBy({ left: dir * 580, behavior: "smooth" });
    });
  });

  if (featured.length > 1) {
    state.heroTimer = setInterval(() => {
      if (state.view !== "home" || state.playerOpen) {
        if (state.view !== "home") stopHeroAutoplay();
        return;
      }
      switchHeroTo(state.heroIndex + 1);
    }, 7500);
  }
}

function bindHeroEvents() {
  const item = state.heroItems[state.heroIndex];
  const openBtn = document.getElementById("heroOpenBtn");
  if (openBtn && item) openBtn.addEventListener("click", () => openDetail(item.slug));
  const trailerBtn = document.getElementById("heroTrailerBtn");
  if (trailerBtn && item && item.trailer_url) {
    trailerBtn.addEventListener("click", () => {
      playHlsStream({
        videoId: item.trailer_video_id || "trailer",
        streamUrl: item.trailer_url,
        showTitle: item.name,
        epTitle: t("official_trailer"),
      });
    });
  }
  const prev = document.getElementById("heroPrevBtn");
  if (prev) prev.addEventListener("click", () => switchHeroTo(state.heroIndex - 1));
  const next = document.getElementById("heroNextBtn");
  if (next) next.addEventListener("click", () => switchHeroTo(state.heroIndex + 1));
  document.querySelectorAll("[data-hero-idx]").forEach((dot) => {
    dot.addEventListener("click", () => switchHeroTo(Number(dot.dataset.heroIdx)));
  });
}

/* --- Category View --- */

async function openCategory(slug, genreSlug = "", pushHistory = true) {
  const token = ++state.navToken;
  stopHeroAutoplay();
  hideBatchDock();
  resetScroll();
  if (pushHistory) {
    state.historyStack.push({ view: state.view, slug: state.currentSlug, q: state.currentSearchQuery });
  }
  state.view = "category";
  state.currentSlug = slug;
  state.currentGenreSlug = genreSlug || "";
  state.categoryFilterText = "";
  updateActiveNav();
  showGridSkeleton();

  const targetSlug = genreSlug || slug;
  try {
    const data = await api(`/api/category/${encodeURIComponent(targetSlug)}?lang=${encodeURIComponent(catalogLang())}`);
    if (token !== state.navToken) return;
    const menuEntry = state.menu.find((m) => m.slug === slug);
    const genres = (menuEntry && menuEntry.genres && menuEntry.genres.length) ? menuEntry.genres : (data.genres || []);
    state.categoryData = {
      ...data,
      parentSlug: slug,
      parentName: menuEntry ? displayCategoryName(menuEntry) : data.name,
      genres,
    };
    renderCategoryView();
  } catch (err) {
    document.getElementById("mainContent").innerHTML = `
      <div class="empty-state">
        <p>${esc(err.message)}</p>
        <button class="btn btn-primary" onclick="openCategory('${esc(slug)}', '${esc(genreSlug)}', false)">${esc(t("retry"))}</button>
      </div>
    `;
  }
}

function renderCategoryView() {
  const data = state.categoryData;
  if (!data) return;
  const main = document.getElementById("mainContent");
  const filterLower = state.categoryFilterText.trim().toLowerCase();
  const filtered = filterLower
    ? data.items.filter((it) => (it.name || "").toLowerCase().includes(filterLower) || (it.year || "").includes(filterLower))
    : data.items;

  main.innerHTML = `
    <div class="page-header">
      <div class="page-title-group">
        <h1 class="page-title">${esc(data.parentName)}</h1>
        <span class="count-pill">${filtered.length}</span>
      </div>
      <input
        type="text"
        id="catLocalFilter"
        class="local-filter"
        placeholder="${esc(t("filter_placeholder"))}"
        value="${esc(state.categoryFilterText)}"
      />
    </div>

    ${
      data.genres && data.genres.length
        ? `<div class="chips-bar">
            <button class="chip ${!state.currentGenreSlug ? "active" : ""}" data-genre="">${esc(t("all_genres"))}</button>
            ${data.genres
              .map(
                (g) =>
                  `<button class="chip ${state.currentGenreSlug === g.slug ? "active" : ""}" data-genre="${esc(g.slug)}">${esc(g.name)}</button>`
              )
              .join("")}
          </div>`
        : ""
    }

    ${
      filtered.length
        ? `<div class="poster-grid" id="catGrid">${filtered.map(posterCardHtml).join("")}</div>`
        : `<div class="empty-state"><p>${esc(t("no_results"))}</p></div>`
    }
  `;

  const grid = document.getElementById("catGrid");
  if (grid) bindPosterClicks(grid);

  main.querySelectorAll(".chip[data-genre]").forEach((btn) => {
    btn.addEventListener("click", () => openCategory(data.parentSlug, btn.dataset.genre, false));
  });

  const filterInput = document.getElementById("catLocalFilter");
  if (filterInput) {
    filterInput.addEventListener("input", (e) => {
      state.categoryFilterText = e.target.value;
      const pos = filterInput.selectionStart;
      renderCategoryView();
      const nextInput = document.getElementById("catLocalFilter");
      if (nextInput) {
        nextInput.focus();
        nextInput.setSelectionRange(pos, pos);
      }
    });
  }
}

/* --- Search View --- */

async function openSearch(query, page = 1) {
  const token = ++state.navToken;
  stopHeroAutoplay();
  hideBatchDock();
  resetScroll();
  state.view = "search";
  state.currentSearchQuery = query;
  state.currentSearchPage = page;
  updateActiveNav();
  showGridSkeleton();

  try {
    const data = await api(
      `/api/search?q=${encodeURIComponent(query)}&page=${page}&page_size=24&lang=${encodeURIComponent(catalogLang())}`
    );
    if (token !== state.navToken) return;
    if (data.direct_slug) {
      openDetail(data.direct_slug);
      return;
    }
    renderSearchView(data);
  } catch (err) {
    document.getElementById("mainContent").innerHTML = `<div class="empty-state"><p>${esc(err.message)}</p></div>`;
  }
}

function renderSearchView(data) {
  const main = document.getElementById("mainContent");
  const titleText = data.query ? `${t("search_results")} « ${data.query} »` : t("catalog_all");

  main.innerHTML = `
    <div class="page-header">
      <div class="page-title-group">
        <h1 class="page-title">${esc(titleText)}</h1>
        <span class="count-pill">${data.total}</span>
      </div>
    </div>

    ${
      data.corrected_query
        ? `<div class="fuzzy-hint">${esc(t("fuzzy_showing"))} <strong>« ${esc(data.corrected_query)} »</strong></div>`
        : ""
    }

    ${
      data.items && data.items.length
        ? `<div class="poster-grid" id="searchGrid">${data.items.map(posterCardHtml).join("")}</div>`
        : `<div class="empty-state"><p>${esc(t("no_results"))}</p></div>`
    }

    ${
      data.last_page > 1
        ? `<div class="pagination">
            <button class="btn btn-secondary btn-sm" id="searchPrevBtn" ${data.page <= 1 ? "disabled" : ""}>${esc(t("prev_page"))}</button>
            <span class="count-pill">${esc(t("page_label"))} ${data.page} / ${data.last_page}</span>
            <button class="btn btn-secondary btn-sm" id="searchNextBtn" ${data.page >= data.last_page ? "disabled" : ""}>${esc(t("next_page"))}</button>
          </div>`
        : ""
    }
  `;

  const grid = document.getElementById("searchGrid");
  if (grid) bindPosterClicks(grid);

  const prevBtn = document.getElementById("searchPrevBtn");
  if (prevBtn) prevBtn.addEventListener("click", () => openSearch(data.query, data.page - 1));
  const nextBtn = document.getElementById("searchNextBtn");
  if (nextBtn) nextBtn.addEventListener("click", () => openSearch(data.query, data.page + 1));
}

/* --- Detail View (Watch + Trailer + Cast Portrait Gallery + Batch Download) --- */

async function openDetail(slug, pushHistory = true) {
  const token = ++state.navToken;
  stopHeroAutoplay();
  hideBatchDock();
  resetScroll();
  if (pushHistory && state.view !== "detail") {
    state.historyStack.push({ view: state.view, slug: state.currentSlug, q: state.currentSearchQuery });
  }
  state.view = "detail";
  state.detailData = null;
  state.detailSeasonIdx = 0;
  state.detailEpisodeFilter = "";
  state.detailSelectedEps = new Set();
  state.detailQuality = state.config.default_quality || "best";
  state.detailSubLang = state.config.subtitle_lang || "none";
  state.detailStreamInfo = null;
  updateActiveNav();
  showDetailSkeleton();

  try {
    const detail = await api(`/api/content/${encodeURIComponent(slug)}?lang=${encodeURIComponent(catalogLang())}`);
    if (token !== state.navToken) return;
    state.detailData = detail;
    renderDetailView();

    const sampleVideo = detail.movie || (detail.seasons[0] && detail.seasons[0].episodes[0]);
    if (sampleVideo && sampleVideo.id) {
      inspectSampleStream(sampleVideo);
    }
  } catch (err) {
    document.getElementById("mainContent").innerHTML = `
      <div class="empty-state">
        <p>${esc(err.message)}</p>
        <button class="btn btn-secondary" onclick="goBack()">${esc(t("back"))}</button>
      </div>
    `;
  }
}

async function inspectSampleStream(video) {
  try {
    const info = await api(
      `/api/stream/${encodeURIComponent(video.id)}?stream_url=${encodeURIComponent(video.stream_url || "")}`
    );
    if (state.view !== "detail") return;
    state.detailStreamInfo = info;
    updateQualityAndSubSelectors();
  } catch (_e) {}
}

function getQualityOptions() {
  const info = state.detailStreamInfo;
  const opts = [{ value: "best", label: t("best_quality") }];
  if (info && info.variants && info.variants.length) {
    for (const v of info.variants) {
      const val = v.height ? String(v.height) : "best";
      const label = v.badge ? `${v.label} (${v.badge})` : v.label;
      opts.push({ value: val, label });
    }
  } else {
    for (const q of ["1080", "720", "360", "180"]) {
      opts.push({ value: q, label: `${q}p` });
    }
  }
  return opts;
}

function getSubtitleOptions() {
  const info = state.detailStreamInfo;
  const opts = [{ value: "none", label: t("sub_none") }];
  if (info && info.subtitle_tracks && info.subtitle_tracks.length) {
    for (const tr of info.subtitle_tracks) {
      const code = (tr.language || tr.name || "").toLowerCase();
      opts.push({ value: code, label: code.toUpperCase() });
    }
    opts.push({ value: "all", label: t("sub_all") });
  } else {
    for (const code of ["ar", "fr", "en", "tzm"]) {
      opts.push({ value: code, label: code.toUpperCase() });
    }
    opts.push({ value: "all", label: t("sub_all") });
  }
  return opts;
}

function updateQualityAndSubSelectors() {
  const qMount = document.getElementById("detailQualityMount");
  const sMount = document.getElementById("detailSubMount");
  const hint = document.getElementById("streamInspectBadge");
  if (qMount) {
    qMount.innerHTML = fselectHtml("detailQualitySelect", getQualityOptions(), state.detailQuality);
    bindFSelect("detailQualitySelect", (val) => {
      state.detailQuality = val;
      updateBatchDock();
    });
  }
  if (sMount) {
    sMount.innerHTML = fselectHtml("detailSubSelect", getSubtitleOptions(), state.detailSubLang);
    bindFSelect("detailSubSelect", (val) => {
      state.detailSubLang = val;
      updateBatchDock();
    });
  }
  if (hint && state.detailStreamInfo) {
    const vCount = (state.detailStreamInfo.variants || []).length;
    const sCount = (state.detailStreamInfo.subtitle_tracks || []).length;
    const topLabel = vCount ? state.detailStreamInfo.variants[0].label : "";
    const parts = [];
    if (topLabel) parts.push(`Max ${topLabel}`);
    if (sCount) parts.push(`${sCount} ${t("subtitles")}`);
    hint.textContent = parts.join(" · ");
    hint.classList.toggle("hidden", parts.length === 0);
  }
  updateBatchDock();
}

function buildSeasonPlaylist(detail, season) {
  return (season.episodes || []).map((ep) => ({
    videoId: ep.id,
    streamUrl: ep.stream_url || "",
    showTitle: detail.name,
    epTitle: `S${String(ep.season_number).padStart(2, "0")}E${String(ep.episode_number).padStart(2, "0")} · ${ep.name}`,
    rawTitle: ep.name,
    seasonNumber: ep.season_number || season.season_number || 1,
    episodeNumber: ep.episode_number || 0,
    slug: detail.slug || "",
    thumb: ep.thumb || detail.backdrop || detail.thumb || detail.poster || "",
    duration: ep.duration || 0,
    year: detail.year || "",
    isSeries: true,
  }));
}

function renderCachePillHtml(videoId) {
  const st = state.detailCacheMap && state.detailCacheMap[String(videoId)];
  if (!st || !st.cached_segments || st.percent <= 0) return "";
  if (st.completing) {
    const lbl = st.completing.status === "paused_watching" ? t("cached_paused_watching") : `${t("cached_completing_badge")} ${st.percent}%...`;
    return `<span class="ep-cache-pill completing">${esc(lbl)}</span>`;
  }
  const isFull = Boolean(st.offline_complete);
  const label = isFull ? `✓ ${t("cached_full_badge")}` : `${t("cached_part_badge")} ${st.percent}%`;
  return `<span class="ep-cache-pill ${isFull ? "full" : ""}">${esc(label)}</span>`;
}

async function refreshDetailCacheBadges() {
  if (isWebMode() || state.view !== "detail" || !state.detailData) return;
  const d = state.detailData;
  const ids = [];
  if (d.movie && d.movie.id) ids.push(String(d.movie.id));
  const curSeason = d.seasons && d.seasons[state.detailSeasonIdx];
  if (curSeason && curSeason.episodes) {
    curSeason.episodes.forEach((ep) => {
      if (ep.id) ids.push(String(ep.id));
    });
  }
  if (!ids.length) return;
  try {
    const res = await api(`/api/stream_cache/videos?ids=${encodeURIComponent(ids.join(","))}`);
    if (state.view !== "detail" || !state.detailData || state.detailData.slug !== d.slug) return;
    state.detailCacheMap = res.videos || {};
    document.querySelectorAll("[data-cache-slot]").forEach((slot) => {
      slot.innerHTML = renderCachePillHtml(slot.dataset.cacheSlot);
    });
  } catch (_e) {}
}

function renderDetailView() {
  const d = state.detailData;
  if (!d) return;
  const main = document.getElementById("mainContent");
  const currentSeason = d.seasons[state.detailSeasonIdx] || null;
  const firstSeasonEp = d.seasons[0] && d.seasons[0].episodes[0] ? d.seasons[0].episodes[0] : null;

  const epFilter = state.detailEpisodeFilter.trim().toLowerCase();
  const visibleEps = currentSeason
    ? currentSeason.episodes.filter((ep) => {
        if (!epFilter) return true;
        const code = `s${String(ep.season_number).padStart(2, "0")}e${String(ep.episode_number).padStart(2, "0")}`;
        return (ep.name || "").toLowerCase().includes(epFilter) || code.includes(epFilter) || String(ep.episode_number) === epFilter;
      })
    : [];

  const backdropSrc = imgSrc(d.backdrop || "");
  const posterSrc = imgSrc(d.poster || "");

  main.innerHTML = `
    <div class="detail-back">
      <button class="btn btn-ghost btn-sm" id="detailBackBtn">
        <svg class="back-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 12H5m0 0l6 6m-6-6l6-6"/></svg>
        <span>${esc(t("back"))}</span>
      </button>
    </div>

    <section class="detail-hero">
      ${backdropSrc ? `<img class="detail-backdrop" src="${esc(backdropSrc)}" alt="" referrerpolicy="no-referrer" onerror="this.style.display='none'" />` : ""}
      <div class="detail-backdrop-fade"></div>
      <div class="detail-hero-inner">
        ${posterSrc ? `<img class="detail-poster" src="${esc(posterSrc)}" alt="${esc(d.name)}" referrerpolicy="no-referrer" onerror="this.style.display='none'" />` : ""}
        <div class="detail-meta-col">
          <h1 class="detail-title" dir="auto">${esc(d.name)}</h1>
          <div class="meta-pills">
            <span class="meta-pill accent">${esc(d.is_series ? t("series_badge") : t("film_badge"))}</span>
            ${d.year ? `<span class="meta-pill">${esc(d.year)}</span>` : ""}
            ${d.duration ? `<span class="meta-pill">${esc(formatDuration(d.duration))}</span>` : ""}
            ${d.is_series ? `<span class="meta-pill">${d.total_episodes} ${esc(t("episodes_label"))}</span>` : ""}
            ${(d.genres || []).map((g) => `<span class="meta-pill">${esc(g)}</span>`).join("")}
            <span class="meta-pill accent hidden" id="streamInspectBadge"></span>
            ${!d.is_series && d.movie && isVideoCompleted(d.movie.id) ? `<span class="meta-pill green">✓ ${esc(t("downloaded_badge"))}</span>` : ""}
            ${!d.is_series && d.movie && !isWebMode() ? `<span data-cache-slot="${esc(d.movie.id)}">${renderCachePillHtml(d.movie.id)}</span>` : ""}
          </div>
          ${d.description ? `<p class="detail-desc" dir="auto">${esc(d.description)}</p>` : ""}
          ${
            d.directors && d.directors.length
              ? `<div class="detail-credits" dir="auto"><span><strong>${esc(t("director_label"))}:</strong> ${esc(d.directors.join(", "))}</span></div>`
              : ""
          }

          ${
            d.is_series
              ? `<div class="detail-quick-actions">
                  ${
                    firstSeasonEp
                      ? `<button class="btn btn-primary" id="watchFirstEpBtn">
                          ${ICON_PLAY}
                          <span>${esc(t("watch_first_ep"))}</span>
                        </button>`
                      : ""
                  }
                  ${
                    d.trailer_url
                      ? `<button class="btn btn-secondary" id="detailTrailerBtn">
                          ${ICON_PLAY}
                          <span>${esc(t("watch_trailer"))}</span>
                        </button>`
                      : ""
                  }
                </div>`
              : d.movie
                ? `<div class="detail-quick-actions">
                    <button class="btn btn-primary" id="watchMovieBtn">
                      ${ICON_PLAY}
                      <span>${esc(t("watch_movie"))}</span>
                    </button>
                    ${
                      d.trailer_url
                        ? `<button class="btn btn-secondary" id="detailTrailerBtn">
                            ${ICON_PLAY}
                            <span>${esc(t("watch_trailer"))}</span>
                          </button>`
                        : ""
                    }
                  </div>
                  <div class="dl-controls-panel">
                    <div class="control-group">
                      <label>${esc(t("quality"))}</label>
                      <div id="detailQualityMount">${fselectHtml("detailQualitySelect", getQualityOptions(), state.detailQuality)}</div>
                    </div>
                    ${
                      !isWebMode()
                        ? `<div class="control-group">
                            <label>${esc(t("subtitles"))}</label>
                            <div id="detailSubMount">${fselectHtml("detailSubSelect", getSubtitleOptions(), state.detailSubLang)}</div>
                          </div>`
                        : ""
                    }
                    <button class="btn btn-secondary" id="downloadMovieBtn">
                      ${ICON_DL}
                      <span>${esc(t("download_movie"))}</span>
                    </button>
                  </div>`
                : ""
          }
        </div>
      </div>
    </section>

    ${
      d.cast && d.cast.length
        ? `<section class="cast-section">
            <div class="shelf-header"><h2 class="shelf-title">${esc(t("cast_gallery"))}</h2></div>
            <div class="cast-row">
              ${d.cast
                .map((actor) => {
                  const photo = imgSrc(actor.photo || "");
                  return `
                    <div class="cast-card" title="${esc(actor.name)}">
                      <div class="cast-avatar">
                        ${
                          photo
                            ? `<img src="${esc(photo)}" alt="${esc(actor.name)}" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display='none';this.nextElementSibling.style.display='block'" /><span class="cast-initials" style="display:none">${esc(initialsFor(actor.name))}</span>`
                            : `<span class="cast-initials">${esc(initialsFor(actor.name))}</span>`
                        }
                      </div>
                      <div class="cast-name" dir="auto">${esc(actor.name)}</div>
                    </div>
                  `;
                })
                .join("")}
            </div>
          </section>`
        : ""
    }

    ${
      d.is_series && currentSeason
        ? `<section class="episodes-section">
            <div class="seasons-header">
              <div class="season-tabs">
                ${d.seasons
                  .map(
                    (s, idx) => `
                  <button class="season-tab ${idx === state.detailSeasonIdx ? "active" : ""}" data-season-idx="${idx}">
                    ${esc(s.name)} (${s.episodes.length})
                  </button>
                `
                  )
                  .join("")}
              </div>
              <input
                type="text"
                id="epFilterInput"
                class="local-filter"
                style="min-width:210px"
                placeholder="${esc(t("filter_episodes_placeholder"))}"
                value="${esc(state.detailEpisodeFilter)}"
              />
            </div>

            <div class="batch-toolbar">
              <div class="control-group">
                <label>${esc(t("quality"))}</label>
                <div id="detailQualityMount">${fselectHtml("detailQualitySelect", getQualityOptions(), state.detailQuality)}</div>
              </div>
              ${
                !isWebMode()
                  ? `<div class="control-group">
                      <label>${esc(t("subtitles"))}</label>
                      <div id="detailSubMount">${fselectHtml("detailSubSelect", getSubtitleOptions(), state.detailSubLang)}</div>
                    </div>
                    <button class="btn btn-secondary btn-sm" id="selectAllEpsBtn">${esc(t("select_all"))}</button>
                    ${currentSeason.episodes.length > 10 ? `<button class="btn btn-secondary btn-sm" id="selectFirst10Btn">${esc(t("select_first10"))}</button>` : ""}
                    <button class="btn btn-ghost btn-sm" id="clearEpsBtn">${esc(t("clear_selection"))}</button>`
                  : ""
              }
            </div>

            <div class="episode-list" id="episodeList">
              ${visibleEps
                .map((ep) => {
                  const key = `${currentSeason.season_number}:${ep.id}`;
                  const checked = state.detailSelectedEps.has(key);
                  const done = isVideoCompleted(ep.id);
                  const epThumb = imgSrc(ep.thumb || "");
                  return `
                    <div class="episode-row ${checked ? "selected" : ""}" data-ep-key="${esc(key)}">
                      ${!isWebMode() ? `<input type="checkbox" class="ep-checkbox" data-ep-check="${esc(key)}" ${checked ? "checked" : ""} />` : ""}
                      <div class="ep-thumb-wrap" data-ep-play="${esc(ep.id)}" title="${esc(t("watch_now"))}">
                        ${epThumb ? `<img class="ep-thumb" src="${esc(epThumb)}" alt="" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.opacity='0.1'" />` : `<div class="ep-thumb"></div>`}
                        <div class="ep-thumb-play">
                          <div class="ep-thumb-play-circle">${ICON_PLAY}</div>
                        </div>
                      </div>
                      <div class="ep-info">
                        <div class="ep-title" dir="auto">${esc(ep.name)}</div>
                        <div class="ep-sub">
                          <span>S${String(ep.season_number).padStart(2, "0")}E${String(ep.episode_number).padStart(2, "0")}</span>
                          ${ep.duration ? `<span>• ${esc(formatDuration(ep.duration))}</span>` : ""}
                          ${done ? `<span class="ep-done-pill">✓ ${esc(t("downloaded_badge"))}</span>` : ""}
                          ${!isWebMode() ? `<span data-cache-slot="${esc(ep.id)}">${renderCachePillHtml(ep.id)}</span>` : ""}
                        </div>
                      </div>
                      <div class="ep-actions">
                        <button class="btn btn-primary btn-sm" data-ep-play="${esc(ep.id)}">
                          ${ICON_PLAY}
                          <span>${esc(t("watch_now"))}</span>
                        </button>
                        <button class="btn btn-secondary btn-sm" data-ep-dl="${esc(ep.id)}">
                          ${ICON_DL}
                          <span>${esc(t("download_episode"))}</span>
                        </button>
                      </div>
                    </div>
                  `;
                })
                .join("")}
            </div>
          </section>`
        : ""
    }

    ${
      d.similars && d.similars.length
        ? `<section class="shelf">
            <div class="shelf-header"><h2 class="shelf-title">${esc(t("similars"))}</h2></div>
            <div class="shelf-row" id="similarsRow">${d.similars.map(posterCardHtml).join("")}</div>
          </section>`
        : ""
    }
  `;

  document.getElementById("detailBackBtn").addEventListener("click", goBack);
  bindFSelect("detailQualitySelect", (val) => {
    state.detailQuality = val;
    updateBatchDock();
  });
  bindFSelect("detailSubSelect", (val) => {
    state.detailSubLang = val;
    updateBatchDock();
  });

  const trailerBtn = document.getElementById("detailTrailerBtn");
  if (trailerBtn && d.trailer_url) {
    trailerBtn.addEventListener("click", () => {
      playHlsStream({
        videoId: d.trailer_video_id || "trailer",
        streamUrl: d.trailer_url,
        showTitle: d.name,
        epTitle: t("official_trailer"),
      });
    });
  }

  const watchMovieBtn = document.getElementById("watchMovieBtn");
  if (watchMovieBtn && d.movie) {
    watchMovieBtn.addEventListener("click", () => {
      playHlsStream({
        videoId: d.movie.id,
        streamUrl: d.movie.stream_url || "",
        showTitle: d.name,
        epTitle: d.year || t("film_badge"),
        rawTitle: d.name,
        slug: d.slug || "",
        thumb: d.backdrop || d.thumb || d.poster || "",
        duration: d.duration || 0,
        year: d.year || "",
        isSeries: false,
      });
    });
  }

  const watchFirstEpBtn = document.getElementById("watchFirstEpBtn");
  if (watchFirstEpBtn && firstSeasonEp) {
    watchFirstEpBtn.addEventListener("click", () => {
      const playlist = buildSeasonPlaylist(d, d.seasons[0]);
      playHlsStream({
        ...playlist[0],
        playlist,
        playlistIndex: 0,
      });
    });
  }

  const movieBtn = document.getElementById("downloadMovieBtn");
  if (movieBtn && d.movie) {
    movieBtn.addEventListener("click", () => enqueueMovie(d));
  }

  main.querySelectorAll("[data-season-idx]").forEach((tab) => {
    tab.addEventListener("click", () => {
      state.detailSeasonIdx = Number(tab.dataset.seasonIdx);
      state.detailEpisodeFilter = "";
      renderDetailView();
      updateQualityAndSubSelectors();
    });
  });

  if (currentSeason) {
    const epFilterInput = document.getElementById("epFilterInput");
    if (epFilterInput) {
      epFilterInput.addEventListener("input", (e) => {
        state.detailEpisodeFilter = e.target.value;
        const pos = epFilterInput.selectionStart;
        renderDetailView();
        updateQualityAndSubSelectors();
        const nextInp = document.getElementById("epFilterInput");
        if (nextInp) {
          nextInp.focus();
          nextInp.setSelectionRange(pos, pos);
        }
      });
    }

    main.querySelectorAll("[data-ep-check]").forEach((cb) => {
      cb.addEventListener("change", () => {
        const key = cb.dataset.epCheck;
        if (cb.checked) state.detailSelectedEps.add(key);
        else state.detailSelectedEps.delete(key);
        updateEpisodeSelectionUI();
      });
    });

    main.querySelectorAll(".episode-row[data-ep-key]").forEach((row) => {
      row.addEventListener("click", (e) => {
        if (isWebMode() || e.target.closest("button") || e.target.closest("input") || e.target.closest(".ep-thumb-wrap")) return;
        const cb = row.querySelector(".ep-checkbox");
        if (!cb) return;
        cb.checked = !cb.checked;
        cb.dispatchEvent(new Event("change"));
      });
    });

    const selAll = document.getElementById("selectAllEpsBtn");
    if (selAll) {
      selAll.addEventListener("click", () => {
        visibleEps.forEach((ep) => state.detailSelectedEps.add(`${currentSeason.season_number}:${ep.id}`));
        renderDetailView();
        updateQualityAndSubSelectors();
      });
    }

    const sel10 = document.getElementById("selectFirst10Btn");
    if (sel10) {
      sel10.addEventListener("click", () => {
        currentSeason.episodes.slice(0, 10).forEach((ep) => {
          state.detailSelectedEps.add(`${currentSeason.season_number}:${ep.id}`);
        });
        renderDetailView();
        updateQualityAndSubSelectors();
      });
    }

    const clrBtn = document.getElementById("clearEpsBtn");
    if (clrBtn) {
      clrBtn.addEventListener("click", () => {
        state.detailSelectedEps.clear();
        renderDetailView();
        updateQualityAndSubSelectors();
      });
    }

    main.querySelectorAll("[data-ep-play]").forEach((el) => {
      el.addEventListener("click", (e) => {
        e.stopPropagation();
        const epId = String(el.dataset.epPlay);
        const playlist = buildSeasonPlaylist(d, currentSeason);
        const idx = playlist.findIndex((p) => String(p.videoId) === epId);
        if (idx >= 0) {
          playHlsStream({ ...playlist[idx], playlist, playlistIndex: idx });
        }
      });
    });

    main.querySelectorAll("[data-ep-dl]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const epId = String(btn.dataset.epDl);
        const ep = currentSeason.episodes.find((item) => String(item.id) === epId);
        if (ep) enqueueSingleEpisode(d, ep);
      });
    });
  }

  const simRow = document.getElementById("similarsRow");
  if (simRow) bindPosterClicks(simRow);

  if (state.detailStreamInfo) updateQualityAndSubSelectors();
  updateBatchDock();
  refreshDetailCacheBadges();
}

function updateEpisodeSelectionUI() {
  document.querySelectorAll(".episode-row[data-ep-key]").forEach((row) => {
    row.classList.toggle("selected", state.detailSelectedEps.has(row.dataset.epKey));
  });
  updateBatchDock();
}

/* --- Enqueue & Direct Web Download --- */

function triggerBrowserDirectDownload(videoId, streamUrl, title) {
  const params = new URLSearchParams({
    video_id: String(videoId),
    stream_url: streamUrl || "",
    quality: state.detailQuality || "best",
    title: title || `forja_${videoId}`,
  });
  const link = document.createElement("a");
  link.href = `${API_BASE}/api/direct-download?${params.toString()}`;
  link.download = "";
  document.body.appendChild(link);
  link.click();
  link.remove();
  showToast(t("toast_web_starting"), "success");
}

async function enqueueMovie(detail) {
  if (isWebMode()) {
    triggerBrowserDirectDownload(detail.movie.id, detail.movie.stream_url, detail.name);
    return;
  }
  if (!state.health.ffmpeg_available) {
    showToast(t("toast_ffmpeg_missing"), "error");
    return;
  }
  try {
    await api("/api/downloads", {
      method: "POST",
      body: JSON.stringify({
        video_id: detail.movie.id,
        title: detail.name,
        year: detail.year,
        thumb: detail.backdrop || detail.thumb || detail.poster,
        slug: detail.slug,
        stream_url: detail.movie.stream_url,
        quality: state.detailQuality,
        subtitle_lang: state.detailSubLang,
      }),
    });
    showToast(`${t("toast_queued")}: ${detail.name}`, "success");
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function enqueueSingleEpisode(detail, ep) {
  if (isWebMode()) {
    const tag = `S${String(ep.season_number).padStart(2, "0")}E${String(ep.episode_number).padStart(2, "0")}`;
    triggerBrowserDirectDownload(ep.id, ep.stream_url, `${detail.name} - ${tag} - ${ep.name}`);
    return;
  }
  if (!state.health.ffmpeg_available) {
    showToast(t("toast_ffmpeg_missing"), "error");
    return;
  }
  try {
    await api("/api/downloads", {
      method: "POST",
      body: JSON.stringify({
        video_id: ep.id,
        title: ep.name,
        show_name: detail.name,
        season_number: ep.season_number,
        episode_number: ep.episode_number,
        year: detail.year,
        thumb: ep.thumb || detail.thumb || detail.poster,
        slug: detail.slug,
        stream_url: ep.stream_url,
        quality: state.detailQuality,
        subtitle_lang: state.detailSubLang,
      }),
    });
    showToast(`${t("toast_queued")}: ${ep.name}`, "success");
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function enqueueSelectedEpisodes(detail) {
  if (!state.health.ffmpeg_available) {
    showToast(t("toast_ffmpeg_missing"), "error");
    return;
  }
  const items = [];
  for (const season of detail.seasons) {
    for (const ep of season.episodes) {
      const key = `${season.season_number}:${ep.id}`;
      if (state.detailSelectedEps.has(key)) {
        items.push({
          video_id: ep.id,
          title: ep.name,
          show_name: detail.name,
          season_number: ep.season_number,
          episode_number: ep.episode_number,
          year: detail.year,
          thumb: ep.thumb || detail.thumb || detail.poster,
          slug: detail.slug,
          stream_url: ep.stream_url,
          quality: state.detailQuality,
          subtitle_lang: state.detailSubLang,
        });
      }
    }
  }
  if (!items.length) return;
  try {
    await api("/api/downloads", { method: "POST", body: JSON.stringify({ items }) });
    state.detailSelectedEps.clear();
    renderDetailView();
    showToast(`${items.length} ${t("toast_batch_queued")}`, "success");
  } catch (err) {
    showToast(err.message, "error");
  }
}

/* --- Unified Offline Media Library & Offline Mode Cinema Hub --- */

async function refreshLibrary(silent = false) {
  if (isWebMode()) return;
  try {
    const data = await api("/api/library");
    state.library = data.items || [];
    state.cachedLibrary = data.cached_items || [];
    if (data.cache_stats) state.streamCacheStats = data.cache_stats;
    updateLibraryBadge();
    updateDownloadIndicators();
    if (state.view === "library") renderLibraryView();
    if (state.view === "downloads") renderDownloadsView();
  } catch (err) {
    if (!silent) showToast(err.message, "error");
  }
}

async function openLibrary() {
  ++state.navToken;
  stopHeroAutoplay();
  hideBatchDock();
  resetScroll();
  state.view = "library";
  updateActiveNav();
  await refreshLibrary(false);
  renderLibraryView();
}

function buildOfflineCachedPlaylist(targetItem) {
  const show = (targetItem.show_name || "").trim();
  let peers = [];
  if (show) {
    peers = (state.cachedLibrary || [])
      .filter((x) => (x.show_name || "").trim() === show)
      .sort((a, b) => (a.season_number - b.season_number) || (a.episode_number - b.episode_number));
  }
  if (!peers.length) peers = [targetItem];
  return peers.map((it) => ({
    videoId: it.video_id,
    showTitle: it.show_name || it.raw_title || it.title,
    epTitle: it.show_name ? it.title : `${it.quality || "HLS"} · ${it.percent}%`,
    rawTitle: it.raw_title || it.title,
    seasonNumber: it.season_number || 0,
    episodeNumber: it.episode_number || 0,
    slug: it.slug || "",
    thumb: it.remote_thumb || "",
    duration: it.duration || 0,
    year: it.year || "",
    isSeries: Boolean(it.is_series),
    offlineOnly: Boolean(state.offlineMode || it.offline_complete),
    isWatchCache: true,
    cachedPercent: it.percent || 0,
  }));
}

async function exportCachedVideoToMp4(videoId, btnEl = null) {
  if (btnEl) {
    btnEl.disabled = true;
    btnEl.textContent = t("exporting_mp4");
  }
  try {
    const res = await api(`/api/stream_cache/export/${encodeURIComponent(videoId)}`, { method: "POST" });
    showToast(`${t("toast_mp4_exported")}: ${res.filename || ""}`, "success");
    await refreshLibrary(true);
  } catch (err) {
    showToast(err.message, "error");
    if (btnEl) {
      btnEl.disabled = false;
      btnEl.textContent = t("export_mp4");
    }
  }
}

async function triggerCompleteCachedVideo(videoId, btnEl = null) {
  if (btnEl) btnEl.disabled = true;
  try {
    await api(`/api/stream_cache/complete/${encodeURIComponent(videoId)}`, { method: "POST" });
    showToast(t("toast_completing_started"), "success");
    await refreshLibrary(true);
  } catch (err) {
    showToast(err.message, "error");
    if (btnEl) btnEl.disabled = false;
  }
}

async function deleteCachedVideo(videoId) {
  if (!confirm(t("lib_delete_confirm"))) return;
  try {
    await api(`/api/stream_cache/video/${encodeURIComponent(videoId)}`, { method: "DELETE" });
    showToast(t("toast_cache_video_deleted"), "success");
    await refreshLibrary(true);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function renderLibraryView() {
  const main = document.getElementById("mainContent");
  const mp4Items = state.library || [];
  const cachedItems = state.cachedLibrary || [];
  const cachedComplete = cachedItems.filter((x) => x.offline_complete);
  const cachedPartial = cachedItems.filter((x) => !x.offline_complete);
  const allItems = [...mp4Items, ...cachedItems].sort((a, b) => (b.modified || 0) - (a.modified || 0));

  const readyCount = mp4Items.length + cachedComplete.length;
  const totalBytes = allItems.reduce((acc, it) => acc + Number(it.size_bytes || 0), 0);

  const counts = {
    all: allItems.length,
    ready: readyCount,
    mp4: mp4Items.length,
    cached_complete: cachedComplete.length,
    cached_partial: cachedPartial.length,
  };

  let subset = allItems;
  if (state.libFilter === "ready") subset = allItems.filter((x) => x.source === "mp4" || x.offline_complete);
  else if (state.libFilter === "mp4") subset = mp4Items;
  else if (state.libFilter === "cached_complete") subset = cachedComplete;
  else if (state.libFilter === "cached_partial") subset = cachedPartial;

  const filterLow = state.libraryFilter.trim().toLowerCase();
  const filtered = filterLow
    ? subset.filter(
        (it) =>
          (it.title || "").toLowerCase().includes(filterLow) ||
          (it.show_name || "").toLowerCase().includes(filterLow) ||
          (it.filename || "").toLowerCase().includes(filterLow)
      )
    : subset;

  main.innerHTML = `
    <div class="page-header">
      <div class="page-title-group">
        <h1 class="page-title">${esc(state.offlineMode ? t("offline_mode_active") : t("lib_title"))}</h1>
        <span class="count-pill">${filtered.length}</span>
      </div>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <input
          type="text"
          id="libLocalFilter"
          class="local-filter"
          placeholder="${esc(t("filter_placeholder"))}"
          value="${esc(state.libraryFilter)}"
        />
        <button class="btn btn-secondary btn-sm" id="libRefreshBtn">${esc(t("lib_refresh"))}</button>
        <button class="btn btn-secondary btn-sm" id="libOpenDirBtn">${esc(t("open_folder"))}</button>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">${esc(t("lib_stat_ready"))}</div>
        <div class="stat-value green">${readyCount}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">${esc(t("lib_stat_autosaved"))}</div>
        <div class="stat-value accent">${cachedComplete.length}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">${esc(t("lib_stat_partial"))}</div>
        <div class="stat-value gold">${cachedPartial.length}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">${esc(t("lib_stat_space"))}</div>
        <div class="stat-value">${esc(formatBytes(totalBytes))}</div>
      </div>
    </div>

    <div class="chips-bar">
      <button class="chip ${state.libFilter === "all" ? "active" : ""}" data-lib-filter="all">${esc(t("filter_all"))} <span class="chip-count">${counts.all}</span></button>
      <button class="chip ${state.libFilter === "ready" ? "active" : ""}" data-lib-filter="ready">${esc(t("lib_filter_ready"))} <span class="chip-count">${counts.ready}</span></button>
      <button class="chip ${state.libFilter === "mp4" ? "active" : ""}" data-lib-filter="mp4">${esc(t("lib_filter_mp4"))} <span class="chip-count">${counts.mp4}</span></button>
      <button class="chip ${state.libFilter === "cached_complete" ? "active" : ""}" data-lib-filter="cached_complete">${esc(t("lib_filter_autosaved"))} <span class="chip-count">${counts.cached_complete}</span></button>
      <button class="chip ${state.libFilter === "cached_partial" ? "active" : ""}" data-lib-filter="cached_partial">${esc(t("lib_filter_partial"))} <span class="chip-count">${counts.cached_partial}</span></button>
    </div>

    ${
      filtered.length
        ? `<div class="library-grid">
            ${filtered
              .map((item) => {
                const isCache = item.source === "watch_cache";
                const thumb = imgSrc(item.thumb || "");
                const pct = isCache ? Number(item.percent || 0) : 100;
                const isComplete = !isCache || Boolean(item.offline_complete);
                const isCompleting = isCache && Boolean(item.completing);
                const badgeCls = !isCache ? "mp4" : isCompleting ? "completing" : isComplete ? "cached-full" : "cached-part";
                const badgeText = !isCache
                  ? t("lib_offline_badge")
                  : isCompleting
                    ? (item.completing.status === "paused_watching" ? t("cached_paused_watching") : `${t("cached_completing_badge")} ${pct}%`)
                    : isComplete
                      ? `✓ ${t("autosaved_badge")}`
                      : `${t("cached_part_badge")} ${pct}%`;

                return `
                  <div class="library-card">
                    <div class="lib-thumb-wrap" ${isCache ? `data-cache-play="${esc(item.video_id)}"` : `data-lib-play="${esc(item.id)}"`}>
                      <img class="lib-thumb-img" src="${esc(thumb)}" alt="${esc(item.title)}" referrerpolicy="no-referrer" loading="lazy" />
                      <div class="lib-thumb-overlay">
                        <div class="lib-play-circle">${ICON_PLAY}</div>
                      </div>
                      ${item.quality ? `<span class="lib-quality-badge">${esc(item.quality)}</span>` : ""}
                      <span class="lib-source-badge ${badgeCls}">${esc(badgeText)}</span>
                      <span class="lib-size-badge">${esc(item.size_mb)} MB</span>
                      ${
                        isCache
                          ? `<div class="lib-progress-bar"><div class="lib-progress-fill ${isComplete ? "complete" : ""}" style="width:${pct}%"></div></div>`
                          : ""
                      }
                    </div>
                    <div class="lib-body">
                      ${item.show_name ? `<div class="lib-show" dir="auto">${esc(item.show_name)}${item.season_label ? " · " + esc(item.season_label) : ""}</div>` : ""}
                      <div class="lib-title" dir="auto" title="${esc(item.title)}">${esc(item.title)}</div>
                      <div class="lib-meta">
                        ${
                          isCache
                            ? `<span class="meta-pill ${isComplete ? "green" : "accent"}">${esc(item.covered_video_segs || 0)}/${esc(item.total_video_segs || 0)} segs</span>`
                            : `<span class="meta-pill green">${esc(t("lib_offline_badge"))}</span>`
                        }
                        ${item.subtitles && item.subtitles.length ? `<span class="meta-pill accent">${item.subtitles.length} SRT</span>` : ""}
                        ${isCache && item.exported_mp4_path ? `<span class="meta-pill green">✓ MP4</span>` : ""}
                      </div>
                      <div class="lib-actions">
                        <button class="btn btn-primary btn-sm" ${isCache ? `data-cache-play="${esc(item.video_id)}"` : `data-lib-play="${esc(item.id)}"`}>
                          ${ICON_PLAY}
                          <span>${esc(t("watch_now"))}</span>
                        </button>
                        ${
                          isCache && isComplete && !item.exported_mp4_path
                            ? `<button class="btn btn-secondary btn-sm" data-cache-export="${esc(item.video_id)}">${esc(t("export_mp4"))}</button>`
                            : ""
                        }
                        ${
                          isCache && !isComplete && !isCompleting && !state.offlineMode
                            ? `<button class="btn btn-secondary btn-sm" data-cache-complete="${esc(item.video_id)}">${esc(t("finish_offline"))} (${100 - pct}%)</button>`
                            : ""
                        }
                        ${
                          !isCache
                            ? `<button class="btn btn-secondary btn-sm" data-lib-reveal="${esc(item.path)}" title="${esc(t("reveal_folder"))}">${esc(t("reveal_folder"))}</button>`
                            : ""
                        }
                        <button class="btn btn-ghost btn-sm" ${isCache ? `data-cache-delete="${esc(item.video_id)}"` : `data-lib-delete="${esc(item.id)}"`} title="${esc(t("remove"))}">&times;</button>
                      </div>
                    </div>
                  </div>
                `;
              })
              .join("")}
          </div>`
        : `<div class="empty-state">
            <div class="empty-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="2" y="4" width="20" height="16" rx="2"/><polygon points="10 9 16 12 10 15 10 9" fill="currentColor" stroke="none"/></svg>
            </div>
            <p>${esc(t("lib_empty"))}</p>
          </div>`
    }
  `;

  document.getElementById("libRefreshBtn").addEventListener("click", () => refreshLibrary(false));
  document.getElementById("libOpenDirBtn").addEventListener("click", () => {
    api("/api/open", { method: "POST", body: JSON.stringify({ path: state.config.download_dir }) });
  });

  main.querySelectorAll("[data-lib-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.libFilter = btn.dataset.libFilter;
      renderLibraryView();
    });
  });

  const filterInput = document.getElementById("libLocalFilter");
  if (filterInput) {
    filterInput.addEventListener("input", (e) => {
      state.libraryFilter = e.target.value;
      const pos = filterInput.selectionStart;
      renderLibraryView();
      const next = document.getElementById("libLocalFilter");
      if (next) {
        next.focus();
        next.setSelectionRange(pos, pos);
      }
    });
  }

  main.querySelectorAll("[data-lib-play]").forEach((el) => {
    el.addEventListener("click", () => {
      const item = state.library.find((x) => x.id === el.dataset.libPlay);
      if (item) playOfflineItem(item);
    });
  });

  main.querySelectorAll("[data-cache-play]").forEach((el) => {
    el.addEventListener("click", () => {
      const vid = String(el.dataset.cachePlay);
      const item = (state.cachedLibrary || []).find((x) => String(x.video_id) === vid);
      if (!item) return;
      const playlist = buildOfflineCachedPlaylist(item);
      const idx = Math.max(0, playlist.findIndex((p) => String(p.videoId) === vid));
      playHlsStream({ ...playlist[idx], playlist, playlistIndex: idx });
    });
  });

  main.querySelectorAll("[data-cache-export]").forEach((btn) => {
    btn.addEventListener("click", () => exportCachedVideoToMp4(btn.dataset.cacheExport, btn));
  });

  main.querySelectorAll("[data-cache-complete]").forEach((btn) => {
    btn.addEventListener("click", () => triggerCompleteCachedVideo(btn.dataset.cacheComplete, btn));
  });

  main.querySelectorAll("[data-cache-delete]").forEach((btn) => {
    btn.addEventListener("click", () => deleteCachedVideo(btn.dataset.cacheDelete));
  });

  main.querySelectorAll("[data-lib-reveal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      api("/api/open", { method: "POST", body: JSON.stringify({ path: btn.dataset.libReveal, reveal_folder: true }) });
    });
  });

  main.querySelectorAll("[data-lib-delete]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (!confirm(t("lib_delete_confirm"))) return;
      try {
        await api(`/api/library/${encodeURIComponent(btn.dataset.libDelete)}`, { method: "DELETE" });
        showToast(t("lib_deleted"), "success");
        await refreshLibrary(true);
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });
}

/* --- Downloads View (Zero Keyboard Emojis + In-App Playback) --- */

function openDownloads() {
  ++state.navToken;
  stopHeroAutoplay();
  hideBatchDock();
  resetScroll();
  state.view = "downloads";
  updateActiveNav();
  refreshLibrary(true);
  renderDownloadsView();
}

function downloadMetricsHtml(task, pct) {
  return `
    <span><strong>${pct.toFixed(1)}%</strong></span>
    ${task.status === "downloading" ? `<span class="metric-chip">${ICON_SPEED} ${esc(formatSpeed(task.speed_bps))}</span>` : ""}
    ${task.status === "downloading" ? `<span class="metric-chip">${ICON_CLOCK} ${esc(formatEta(task.eta_seconds))}</span>` : ""}
    ${
      task.status === "completed"
        ? `<span class="metric-chip">${ICON_SIZE} ${esc(formatBytes(task.file_size_bytes))}</span>`
        : task.bytes_downloaded > 0
          ? `<span class="metric-chip">${ICON_SIZE} ${esc(formatBytes(task.bytes_downloaded))}${task.estimated_total_bytes ? " / ~" + esc(formatBytes(task.estimated_total_bytes)) : ""}</span>`
          : ""
    }
    ${task.subtitle_paths && task.subtitle_paths.length ? `<span class="metric-chip">${ICON_SUB} ${task.subtitle_paths.length} SRT</span>` : ""}
  `;
}

function autoSavedCardHtml(item) {
  const fullTitle = item.show_name ? `${item.show_name} · ${item.title}` : item.title;
  const pct = Math.max(0, Math.min(100, Number(item.percent || 0)));
  const isCompleting = Boolean(item.completing);
  const thumb = imgSrc(item.thumb || "");
  const badgeClass = isCompleting ? "completing" : "autosaved";
  const badgeLabel = isCompleting
    ? (item.completing.status === "paused_watching" ? t("cached_paused_watching") : `${t("cached_completing_badge")} ${pct}%`)
    : `✓ ${t("dl_autosaved_tag")}`;

  return `
    <div class="dl-card autosaved-card" data-cache-card-id="${esc(item.video_id)}">
      ${thumb ? `<img class="dl-thumb" src="${esc(thumb)}" alt="" referrerpolicy="no-referrer" onerror="this.style.opacity='0.1'" />` : `<div class="dl-thumb"></div>`}
      <div class="dl-body">
        <div class="dl-top">
          <div class="dl-title" dir="auto" title="${esc(fullTitle)}">${esc(fullTitle)}</div>
          ${item.quality ? `<span class="meta-pill">${esc(item.quality)}</span>` : ""}
          <span class="status-badge ${badgeClass}">${esc(badgeLabel)}</span>
        </div>
        <div class="dl-path">${esc(state.config.stream_cache_dir || "")}</div>
        <div class="progress-track">
          <div class="progress-fill ${isCompleting ? "downloading" : "completed"}" style="width:${pct}%"></div>
        </div>
        <div class="dl-metrics">
          <span><strong>${pct}%</strong></span>
          <span class="metric-chip">${ICON_SIZE} ${esc(formatBytes(item.size_bytes))}</span>
          <span class="metric-chip">${esc(item.covered_video_segs || 0)}/${esc(item.total_video_segs || 0)} segs</span>
        </div>
      </div>
      <div class="dl-actions">
        <button class="btn btn-primary btn-sm" data-dl-cache-play="${esc(item.video_id)}">${esc(t("open_file"))}</button>
        ${
          item.offline_complete && !item.exported_mp4_path
            ? `<button class="btn btn-secondary btn-sm" data-dl-cache-export="${esc(item.video_id)}">${esc(t("export_mp4"))}</button>`
            : ""
        }
        <button class="btn btn-ghost btn-sm" data-dl-cache-del="${esc(item.video_id)}" title="${esc(t("remove"))}">&times;</button>
      </div>
    </div>
  `;
}

function renderDownloadsView() {
  const main = document.getElementById("mainContent");
  const sum = state.dlSummary;
  const cachedAll = state.cachedLibrary || [];
  const autoCompleting = cachedAll.filter((x) => Boolean(x.completing));
  const autoSavedReady = cachedAll.filter((x) => Boolean(x.offline_complete) && !x.completing);
  const autoSavedDisplay = [...autoCompleting, ...autoSavedReady];

  const counts = {
    all: state.downloads.length + autoSavedDisplay.length,
    active:
      state.downloads.filter((x) => ["queued", "resolving", "downloading", "remuxing", "paused"].includes(x.status)).length +
      autoCompleting.length,
    completed: state.downloads.filter((x) => x.status === "completed").length + autoSavedReady.length,
    autosaved: autoSavedDisplay.length,
    failed: state.downloads.filter((x) => ["failed", "cancelled"].includes(x.status)).length,
  };

  const filteredTasks = state.downloads.filter((task) => {
    if (state.dlFilter === "autosaved") return false;
    if (state.dlFilter === "active") return ["queued", "resolving", "downloading", "remuxing", "paused"].includes(task.status);
    if (state.dlFilter === "completed") return task.status === "completed";
    if (state.dlFilter === "failed") return ["failed", "cancelled"].includes(task.status);
    return true;
  });

  const filteredCached = autoSavedDisplay.filter((item) => {
    if (state.dlFilter === "failed") return false;
    if (state.dlFilter === "active") return Boolean(item.completing);
    if (state.dlFilter === "completed") return Boolean(item.offline_complete);
    return true; // "all" or "autosaved"
  });

  const totalShown = filteredTasks.length + filteredCached.length;

  main.innerHTML = `
    <div class="page-header">
      <div class="page-title-group">
        <h1 class="page-title">${esc(t("dl_title"))}</h1>
        <span class="count-pill">${counts.all}</span>
      </div>
      <div style="display:flex;gap:8px;">
        <button class="btn btn-secondary btn-sm" id="dlOpenDirBtn">${esc(t("open_folder"))}</button>
        <button class="btn btn-ghost btn-sm" id="dlClearBtn">${esc(t("dl_clear"))}</button>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">${esc(t("dl_active"))}</div>
        <div class="stat-value accent" id="statActive">${(sum.active || 0) + autoCompleting.length}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">${esc(t("dl_queued"))}</div>
        <div class="stat-value" id="statQueued">${sum.queued || 0}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">${esc(t("dl_completed"))}</div>
        <div class="stat-value green" id="statCompleted">${(sum.completed || 0) + autoSavedReady.length}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">${esc(t("dl_speed"))}</div>
        <div class="stat-value gold" id="statSpeed">${esc(formatSpeed(sum.total_speed_bps))}</div>
      </div>
    </div>

    <div class="chips-bar">
      <button class="chip ${state.dlFilter === "all" ? "active" : ""}" data-dl-filter="all">${esc(t("filter_all"))} <span class="chip-count">${counts.all}</span></button>
      <button class="chip ${state.dlFilter === "active" ? "active" : ""}" data-dl-filter="active">${esc(t("filter_active"))} <span class="chip-count">${counts.active}</span></button>
      <button class="chip ${state.dlFilter === "completed" ? "active" : ""}" data-dl-filter="completed">${esc(t("filter_done"))} <span class="chip-count">${counts.completed}</span></button>
      <button class="chip ${state.dlFilter === "autosaved" ? "active" : ""}" data-dl-filter="autosaved">${esc(t("dl_filter_autosaved"))} <span class="chip-count">${counts.autosaved}</span></button>
      <button class="chip ${state.dlFilter === "failed" ? "active" : ""}" data-dl-filter="failed">${esc(t("filter_failed"))} <span class="chip-count">${counts.failed}</span></button>
    </div>

    ${
      totalShown
        ? `<div class="dl-list">
            ${filteredTasks.map(downloadCardHtml).join("")}
            ${filteredCached.map(autoSavedCardHtml).join("")}
          </div>`
        : `<div class="empty-state">
            <div class="empty-icon">${ICON_DL}</div>
            <p>${esc(t("dl_empty"))}</p>
          </div>`
    }
  `;

  document.getElementById("dlOpenDirBtn").addEventListener("click", () => {
    api("/api/open", { method: "POST", body: JSON.stringify({ path: state.config.download_dir }) });
  });
  document.getElementById("dlClearBtn").addEventListener("click", async () => {
    await api("/api/downloads/clear", { method: "POST" });
  });

  main.querySelectorAll("[data-dl-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.dlFilter = btn.dataset.dlFilter;
      renderDownloadsView();
    });
  });

  bindDownloadCardActions(main);

  main.querySelectorAll("[data-dl-cache-play]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const vid = String(btn.dataset.dlCachePlay);
      const item = (state.cachedLibrary || []).find((x) => String(x.video_id) === vid);
      if (!item) return;
      const playlist = buildOfflineCachedPlaylist(item);
      const idx = Math.max(0, playlist.findIndex((p) => String(p.videoId) === vid));
      playHlsStream({ ...playlist[idx], playlist, playlistIndex: idx });
    });
  });
  main.querySelectorAll("[data-dl-cache-export]").forEach((btn) => {
    btn.addEventListener("click", () => exportCachedVideoToMp4(btn.dataset.dlCacheExport, btn));
  });
  main.querySelectorAll("[data-dl-cache-del]").forEach((btn) => {
    btn.addEventListener("click", () => deleteCachedVideo(btn.dataset.dlCacheDel));
  });
}

function downloadCardHtml(task) {
  const fullTitle = task.show_name
    ? `${task.show_name} · S${String(task.season_number).padStart(2, "0")}E${String(task.episode_number).padStart(2, "0")} — ${task.title}`
    : task.title;
  const pct = Math.max(0, Math.min(100, Number(task.progress || 0)));
  const thumb = imgSrc(task.thumb || "");

  let actionsHtml = "";
  if (["queued", "resolving", "downloading"].includes(task.status)) {
    actionsHtml = `
      <button class="btn btn-secondary btn-sm" data-task-action="pause" data-tid="${esc(task.id)}">${esc(t("pause"))}</button>
      <button class="btn btn-ghost btn-sm" data-task-action="cancel" data-tid="${esc(task.id)}">${esc(t("cancel"))}</button>
    `;
  } else if (task.status === "paused") {
    actionsHtml = `
      <button class="btn btn-primary btn-sm" data-task-action="resume" data-tid="${esc(task.id)}">${esc(t("resume"))}</button>
      <button class="btn btn-ghost btn-sm" data-task-action="cancel" data-tid="${esc(task.id)}">${esc(t("cancel"))}</button>
    `;
  } else if (task.status === "completed") {
    actionsHtml = `
      <button class="btn btn-primary btn-sm" data-play-local="${esc(task.output_path)}">${esc(t("open_file"))}</button>
      <button class="btn btn-secondary btn-sm" data-reveal-file="${esc(task.output_path)}">${esc(t("reveal_folder"))}</button>
      <button class="btn btn-ghost btn-sm" data-task-remove="${esc(task.id)}">&times;</button>
    `;
  } else if (["failed", "cancelled"].includes(task.status)) {
    actionsHtml = `
      <button class="btn btn-secondary btn-sm" data-task-action="retry" data-tid="${esc(task.id)}">${esc(t("retry"))}</button>
      <button class="btn btn-ghost btn-sm" data-task-remove="${esc(task.id)}">&times;</button>
    `;
  }

  return `
    <div class="dl-card" data-task-id="${esc(task.id)}">
      ${thumb ? `<img class="dl-thumb" src="${esc(thumb)}" alt="" referrerpolicy="no-referrer" onerror="this.style.opacity='0.1'" />` : `<div class="dl-thumb"></div>`}
      <div class="dl-body">
        <div class="dl-top">
          <div class="dl-title" dir="auto" title="${esc(fullTitle)}">${esc(fullTitle)}</div>
          ${task.selected_quality ? `<span class="meta-pill">${esc(task.selected_quality)}</span>` : ""}
          <span class="status-badge ${esc(task.status)}">${esc(task.phase_detail || task.status)}</span>
        </div>
        <div class="dl-path" title="${esc(task.output_path)}">${esc(task.output_path)}</div>
        <div class="progress-track">
          <div class="progress-fill ${esc(task.status)}" style="width:${pct}%"></div>
        </div>
        <div class="dl-metrics">${downloadMetricsHtml(task, pct)}</div>
        ${task.error ? `<div class="dl-error">${esc(task.error)}</div>` : ""}
      </div>
      <div class="dl-actions">${actionsHtml}</div>
    </div>
  `;
}

function bindDownloadCardActions(container) {
  container.querySelectorAll("[data-task-action]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/downloads/${btn.dataset.tid}/${btn.dataset.taskAction}`, { method: "POST" });
    });
  });
  container.querySelectorAll("[data-task-remove]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await api(`/api/downloads/${btn.dataset.taskRemove}`, { method: "DELETE" });
    });
  });
  container.querySelectorAll("[data-play-local]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const targetPath = btn.dataset.playLocal;
      await refreshLibrary(true);
      const match = state.library.find((x) => x.path.toLowerCase() === targetPath.toLowerCase());
      if (match) {
        playOfflineItem(match);
      } else {
        api("/api/open", { method: "POST", body: JSON.stringify({ path: targetPath, reveal_folder: false }) });
      }
    });
  });
  container.querySelectorAll("[data-reveal-file]").forEach((btn) => {
    btn.addEventListener("click", () => {
      api("/api/open", { method: "POST", body: JSON.stringify({ path: btn.dataset.revealFile, reveal_folder: true }) });
    });
  });
}

function updateDownloadStatsInPlace() {
  const sum = state.dlSummary;
  const cachedAll = state.cachedLibrary || [];
  const autoCompleting = cachedAll.filter((x) => Boolean(x.completing)).length;
  const autoSavedReady = cachedAll.filter((x) => Boolean(x.offline_complete) && !x.completing).length;
  const a = document.getElementById("statActive");
  const q = document.getElementById("statQueued");
  const c = document.getElementById("statCompleted");
  const s = document.getElementById("statSpeed");
  if (a) a.textContent = String((sum.active || 0) + autoCompleting);
  if (q) q.textContent = String(sum.queued || 0);
  if (c) c.textContent = String((sum.completed || 0) + autoSavedReady);
  if (s) s.textContent = formatSpeed(sum.total_speed_bps);
}

function updateDownloadCardInPlace(task) {
  const card = document.querySelector(`.dl-card[data-task-id="${CSS.escape(task.id)}"]`);
  if (!card) return false;
  const pct = Math.max(0, Math.min(100, Number(task.progress || 0)));
  const fill = card.querySelector(".progress-fill");
  if (fill) fill.style.width = `${pct}%`;
  const badge = card.querySelector(".status-badge");
  if (badge) badge.textContent = task.phase_detail || task.status;
  const metrics = card.querySelector(".dl-metrics");
  if (metrics) metrics.innerHTML = downloadMetricsHtml(task, pct);
  return true;
}

/* --- Settings View --- */

function renderStreamCacheUsageHtml(stats) {
  const s = stats || {
    used_bytes: 0,
    max_gb: Number(state.config.stream_cache_max_gb || 10),
    percent: 0,
    limit_reached: false,
    videos_cached: 0,
    segment_count: 0,
  };
  const usedLabel = s.used_bytes >= 1024 ** 3 ? `${(s.used_bytes / 1024 ** 3).toFixed(2)} GB` : formatBytes(s.used_bytes);
  const pct = Math.max(0, Math.min(100, Number(s.percent || 0)));
  return `
    <div class="cache-usage-top">
      <div class="cache-usage-numbers">
        <span>${esc(usedLabel)} / ${esc(s.max_gb)} GB (${pct.toFixed(1)}%)</span>
        ${s.limit_reached ? `<span class="cache-limit-pill">${esc(t("cache_limit_reached"))}</span>` : ""}
      </div>
      <div class="cache-usage-meta">${s.videos_cached || 0} ${esc(t("cache_videos_label"))} · ${s.segment_count || 0} ${esc(t("cache_segments_label"))}</div>
    </div>
    <div class="cache-usage-track">
      <div class="cache-usage-fill ${pct >= 90 ? "near-full" : ""}" style="width:${pct}%"></div>
    </div>
  `;
}

async function refreshStreamCacheStats() {
  if (isWebMode()) return;
  try {
    state.streamCacheStats = await api("/api/stream_cache/stats");
    const box = document.getElementById("streamCacheUsageBox");
    if (box) box.innerHTML = renderStreamCacheUsageHtml(state.streamCacheStats);
  } catch (_e) {}
}

function openSettings() {
  ++state.navToken;
  stopHeroAutoplay();
  hideBatchDock();
  resetScroll();
  state.view = "settings";
  state.advancedSettings = false;
  updateActiveNav();
  renderSettingsView();
  refreshStreamCacheStats();
}

function renderSettingsView() {
  const c = state.config;
  const adv = Boolean(state.advancedSettings);
  const main = document.getElementById("mainContent");
  const qualityOpts = [
    { value: "best", label: t("best_quality") },
    { value: "1080", label: "1080p Full HD" },
    { value: "720", label: "720p HD" },
    { value: "360", label: "360p SD" },
    { value: "180", label: "180p" },
  ];
  const subOpts = [
    { value: "none", label: t("sub_none") },
    { value: "ar", label: "العربية (AR)" },
    { value: "fr", label: "Français (FR)" },
    { value: "en", label: "English (EN)" },
    { value: "tzm", label: "Tamazight (TZM)" },
    { value: "all", label: t("sub_all") },
  ];
  const concOpts = [1, 2, 3, 4].map((n) => ({ value: String(n), label: String(n) }));
  const catLangOpts = [
    { value: "ar", label: "العربية" },
    { value: "fr", label: "Français" },
  ];
  const cacheLimitValues = [2, 5, 10, 20, 50, 100];
  const curLimitGb = Number(c.stream_cache_max_gb || 10);
  if (!cacheLimitValues.includes(curLimitGb) && curLimitGb >= 0.5) {
    cacheLimitValues.push(curLimitGb);
    cacheLimitValues.sort((a, b) => a - b);
  }
  const cacheLimitOpts = cacheLimitValues.map((gb) => ({ value: String(gb), label: `${gb} GB` }));
  const cachePolicyOpts = [
    { value: "stop", label: t("policy_stop") },
    { value: "auto_evict", label: t("policy_auto_evict") },
  ];
  const autoPctOpts = [75, 80, 85, 90, 95].map((p) => ({ value: String(p), label: `${p}%` }));

  main.innerHTML = `
    <div class="page-header">
      <div class="page-title-group">
        <h1 class="page-title">${esc(t("settings_title"))}</h1>
        <span class="count-pill">v${esc(state.health.version || "2.2.0")}</span>
      </div>
    </div>

    <div class="settings-grid">
      <!-- Advanced Settings Gate Toggle (Disabled by default for beginners) -->
      <div class="advanced-gate-bar">
        <div class="advanced-gate-left">
          <div class="advanced-gate-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            </svg>
          </div>
          <div class="setting-info">
            <div class="setting-title">${esc(t("advanced_mode"))}</div>
            <div class="setting-hint">${esc(t("advanced_mode_hint"))}</div>
          </div>
        </div>
        <input type="checkbox" id="cfgAdvancedToggle" class="toggle" ${adv ? "checked" : ""} />
      </div>

      ${
        adv
          ? `<div class="advanced-warning-banner">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1">
                <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                <line x1="12" y1="9" x2="12" y2="13"/>
                <line x1="12" y1="17" x2="12.01" y2="17"/>
              </svg>
              <span>${esc(t("advanced_warning"))}</span>
            </div>`
          : ""
      }

      <!-- Simple / Essential Settings (Always visible & beginner-safe) -->
      <div class="settings-card">
        <h3>${esc(t("settings_basic"))}</h3>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("download_dir"))}</div>
            <div class="setting-hint">${esc(t("download_dir_hint"))}</div>
          </div>
          <div class="path-picker">
            <input type="text" id="cfgDownloadDir" class="text-input" value="${esc(c.download_dir || "")}" />
            <button class="btn btn-secondary btn-sm" id="cfgBrowseBtn">${esc(t("browse"))}</button>
          </div>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("default_quality"))}</div>
            <div class="setting-hint">${esc(t("default_quality_hint"))}</div>
          </div>
          ${fselectHtml("cfgDefaultQuality", qualityOpts, c.default_quality || "best")}
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("catalog_lang"))}</div>
            <div class="setting-hint">${esc(t("catalog_lang_hint"))}</div>
          </div>
          ${fselectHtml("cfgCatalogLang", catLangOpts, c.catalog_lang || "ar")}
        </div>
      </div>

      <!-- Watch Cache & Slow Wi-Fi Card (Always visible & beginner-friendly) -->
      <div class="settings-card">
        <h3>${esc(t("settings_watch_cache"))}</h3>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("slow_wifi_mode"))}</div>
            <div class="setting-hint">${esc(t("slow_wifi_mode_hint"))}</div>
          </div>
          <input type="checkbox" id="cfgSlowWifiMode" class="toggle" ${c.slow_wifi_mode ? "checked" : ""} />
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("stream_cache_enabled"))}</div>
            <div class="setting-hint">${esc(t("stream_cache_enabled_hint"))}</div>
          </div>
          <input type="checkbox" id="cfgStreamCacheEnabled" class="toggle" ${c.stream_cache_enabled ? "checked" : ""} />
        </div>

        <div class="cache-subsettings ${c.stream_cache_enabled ? "" : "dimmed"}" id="cacheSubsettings">
          <div class="cache-usage-box" id="streamCacheUsageBox">
            ${renderStreamCacheUsageHtml(state.streamCacheStats)}
          </div>
          <div class="setting-row">
            <div class="setting-info">
              <div class="setting-title">${esc(t("stream_cache_auto_complete"))}</div>
              <div class="setting-hint">${esc(t("stream_cache_auto_complete_hint"))}</div>
            </div>
            <input type="checkbox" id="cfgStreamCacheAutoComplete" class="toggle" ${c.stream_cache_auto_complete !== false ? "checked" : ""} />
          </div>
          <div class="setting-row">
            <div class="setting-info">
              <div class="setting-title">${esc(t("stream_cache_dir"))}</div>
              <div class="setting-hint">${esc(t("stream_cache_dir_hint"))}</div>
            </div>
            <div class="path-picker">
              <input type="text" id="cfgStreamCacheDir" class="text-input" value="${esc(c.stream_cache_dir || "")}" />
              <button class="btn btn-secondary btn-sm" id="cfgBrowseCacheBtn">${esc(t("browse"))}</button>
              <button class="btn btn-ghost btn-sm" id="cfgOpenCacheDirBtn">${esc(t("reveal_folder"))}</button>
            </div>
          </div>
          <div class="setting-row">
            <div class="setting-info">
              <div class="setting-title">${esc(t("stream_cache_limit"))}</div>
              <div class="setting-hint">${esc(t("stream_cache_limit_hint"))}</div>
            </div>
            ${fselectHtml("cfgStreamCacheMaxGb", cacheLimitOpts, String(curLimitGb))}
          </div>
          <div class="setting-row">
            <div class="setting-info">
              <div class="setting-title">${esc(t("clear_stream_cache"))}</div>
              <div class="setting-hint">${esc(t("clear_stream_cache_hint"))}</div>
            </div>
            <button class="btn btn-secondary btn-sm" id="cfgClearStreamCacheBtn">${esc(t("clear_stream_cache"))}</button>
          </div>
        </div>
      </div>

      ${
        adv
          ? `
      <!-- Advanced Settings: Organization & Subtitles -->
      <div class="settings-card advanced-card">
        <h3><span>${esc(t("settings_video"))}</span> <span class="advanced-tag">${esc(t("advanced_tag"))}</span></h3>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("organize_show"))}</div>
            <div class="setting-hint">${esc(t("organize_show_hint"))}</div>
          </div>
          <input type="checkbox" id="cfgOrganizeShow" class="toggle" ${c.organize_by_show ? "checked" : ""} />
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("default_subtitles"))}</div>
            <div class="setting-hint">${esc(t("default_subtitles_hint"))}</div>
          </div>
          ${fselectHtml("cfgSubLang", subOpts, c.subtitle_lang || "none")}
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("embed_subtitles"))}</div>
            <div class="setting-hint">${esc(t("embed_subtitles_hint"))}</div>
          </div>
          <input type="checkbox" id="cfgEmbedSubs" class="toggle" ${c.embed_subtitles ? "checked" : ""} />
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("save_sub_file"))}</div>
            <div class="setting-hint">${esc(t("save_sub_file_hint"))}</div>
          </div>
          <input type="checkbox" id="cfgSaveSrt" class="toggle" ${c.save_subtitle_file ? "checked" : ""} />
        </div>
      </div>

      <!-- Advanced Settings: Performance, Cache & Diagnostics -->
      <div class="settings-card advanced-card">
        <h3><span>${esc(t("settings_perf"))}</span> <span class="advanced-tag">${esc(t("advanced_tag"))}</span></h3>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("stream_cache_policy"))}</div>
            <div class="setting-hint">${esc(t("stream_cache_policy_hint"))}</div>
          </div>
          ${fselectHtml("cfgStreamCachePolicy", cachePolicyOpts, c.stream_cache_policy || "stop")}
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("stream_cache_auto_pct"))}</div>
            <div class="setting-hint">${esc(t("stream_cache_auto_pct_hint"))}</div>
          </div>
          ${fselectHtml("cfgStreamCacheAutoPct", autoPctOpts, String(c.stream_cache_auto_complete_pct || 85))}
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("segment_workers"))} (<span id="workersVal">${c.segment_workers || 8}</span>)</div>
            <div class="setting-hint">${esc(t("segment_workers_hint"))}</div>
          </div>
          <input type="range" id="cfgWorkers" min="2" max="16" value="${c.segment_workers || 8}" />
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("max_concurrent"))}</div>
            <div class="setting-hint">${esc(t("max_concurrent_hint"))}</div>
          </div>
          ${fselectHtml("cfgMaxConc", concOpts, String(c.max_concurrent_downloads || 2))}
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("use_image_proxy"))}</div>
            <div class="setting-hint">${esc(t("use_image_proxy_hint"))}</div>
          </div>
          <input type="checkbox" id="cfgImageProxy" class="toggle" ${c.use_image_proxy !== false ? "checked" : ""} />
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("clear_cache"))}</div>
            <div class="setting-hint">${esc(t("clear_cache_hint"))}</div>
          </div>
          <button class="btn btn-secondary btn-sm" id="cfgClearCacheBtn">${esc(t("clear_cache"))}</button>
        </div>
        <div class="setting-row">
          <div class="setting-info">
            <div class="setting-title">${esc(t("reset_defaults"))}</div>
            <div class="setting-hint">${esc(t("reset_defaults_hint"))}</div>
          </div>
          <button class="btn btn-secondary btn-sm" id="cfgResetBtn">${esc(t("reset_defaults"))}</button>
        </div>
      </div>
      `
          : ""
      }

      <div class="settings-card">
        <h3>${esc(t("settings_about"))}</h3>
        <div class="about-banner">
          <div class="setting-info">
            <div class="setting-title">Forja Desktop v${esc(state.health.version || "2.2.0")}</div>
            <div class="setting-hint">${esc(t("about_engine"))}: ${esc(state.health.ffmpeg_available ? t("about_engine_ok") : t("about_engine_missing"))}</div>
            ${adv && state.health.log_path ? `<div class="setting-hint" style="margin-top:4px;word-break:break-all;">Log: ${esc(state.health.log_path)}</div>` : ""}
          </div>
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            ${adv ? `<button class="btn btn-secondary btn-sm" id="cfgOpenLogBtn">${esc(t("open_log_file"))}</button>` : ""}
            <div class="credit-badge" dir="ltr">
              <span>Made with</span>
              <span class="heart" aria-hidden="true">♥</span>
              <span>by <strong>Moorix101</strong></span>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;

  async function savePatch(patch, reloadCatalog = false) {
    try {
      state.config = await api("/api/config", { method: "POST", body: JSON.stringify(patch) });
      showToast(t("toast_saved"), "success");
      if (reloadCatalog) await loadMenu();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  document.getElementById("cfgAdvancedToggle").addEventListener("change", (e) => {
    state.advancedSettings = e.target.checked;
    renderSettingsView();
  });

  document.getElementById("cfgBrowseBtn").addEventListener("click", async () => {
    const res = await api("/api/dialog/folder", { method: "POST" });
    if (res.path) {
      state.config = res.config;
      document.getElementById("cfgDownloadDir").value = res.path;
      showToast(t("toast_saved"), "success");
      refreshLibrary(true);
    }
  });
  document.getElementById("cfgDownloadDir").addEventListener("change", (e) => {
    savePatch({ download_dir: e.target.value }).then(() => refreshLibrary(true));
  });
  bindFSelect("cfgDefaultQuality", (val) => savePatch({ default_quality: val }));
  bindFSelect("cfgCatalogLang", (val) => savePatch({ catalog_lang: val }, true));

  // Watch Cache & Slow Wi-Fi controls
  document.getElementById("cfgSlowWifiMode").addEventListener("change", (e) => {
    savePatch({ slow_wifi_mode: e.target.checked }).then(() => refreshStreamCacheStats());
  });
  document.getElementById("cfgStreamCacheEnabled").addEventListener("change", (e) => {
    const enabled = e.target.checked;
    const sub = document.getElementById("cacheSubsettings");
    if (sub) sub.classList.toggle("dimmed", !enabled);
    savePatch({ stream_cache_enabled: enabled }).then(() => refreshStreamCacheStats());
  });
  document.getElementById("cfgStreamCacheAutoComplete").addEventListener("change", (e) => {
    savePatch({ stream_cache_auto_complete: e.target.checked }).then(() => refreshStreamCacheStats());
  });
  document.getElementById("cfgBrowseCacheBtn").addEventListener("click", async () => {
    const res = await api("/api/dialog/cache_folder", { method: "POST" });
    if (res.path) {
      state.config = res.config;
      document.getElementById("cfgStreamCacheDir").value = res.path;
      if (res.stats) {
        state.streamCacheStats = res.stats;
        const box = document.getElementById("streamCacheUsageBox");
        if (box) box.innerHTML = renderStreamCacheUsageHtml(res.stats);
      }
      showToast(t("toast_saved"), "success");
    }
  });
  document.getElementById("cfgStreamCacheDir").addEventListener("change", (e) => {
    savePatch({ stream_cache_dir: e.target.value }).then(() => refreshStreamCacheStats());
  });
  document.getElementById("cfgOpenCacheDirBtn").addEventListener("click", () => {
    api("/api/open", { method: "POST", body: JSON.stringify({ path: state.config.stream_cache_dir }) });
  });
  bindFSelect("cfgStreamCacheMaxGb", (val) => {
    savePatch({ stream_cache_max_gb: Number(val) }).then(() => refreshStreamCacheStats());
  });
  document.getElementById("cfgClearStreamCacheBtn").addEventListener("click", async () => {
    try {
      const res = await api("/api/stream_cache/clear", { method: "POST" });
      if (res.stats) {
        state.streamCacheStats = res.stats;
        const box = document.getElementById("streamCacheUsageBox");
        if (box) box.innerHTML = renderStreamCacheUsageHtml(res.stats);
      }
      state.detailCacheMap = {};
      showToast(t("toast_stream_cache_cleared"), "success");
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  if (adv) {
    document.getElementById("cfgOrganizeShow").addEventListener("change", (e) => savePatch({ organize_by_show: e.target.checked }));
    bindFSelect("cfgSubLang", (val) => savePatch({ subtitle_lang: val }));
    document.getElementById("cfgEmbedSubs").addEventListener("change", (e) => savePatch({ embed_subtitles: e.target.checked }));
    document.getElementById("cfgSaveSrt").addEventListener("change", (e) => savePatch({ save_subtitle_file: e.target.checked }));
    bindFSelect("cfgStreamCachePolicy", (val) => {
      savePatch({ stream_cache_policy: val }).then(() => refreshStreamCacheStats());
    });
    bindFSelect("cfgStreamCacheAutoPct", (val) => {
      savePatch({ stream_cache_auto_complete_pct: Number(val) }).then(() => refreshStreamCacheStats());
    });
    document.getElementById("cfgImageProxy").addEventListener("change", (e) => savePatch({ use_image_proxy: e.target.checked }));
    const workersRange = document.getElementById("cfgWorkers");
    workersRange.addEventListener("input", () => { document.getElementById("workersVal").textContent = workersRange.value; });
    workersRange.addEventListener("change", () => savePatch({ segment_workers: Number(workersRange.value) }));
    bindFSelect("cfgMaxConc", (val) => savePatch({ max_concurrent_downloads: Number(val) }));
    document.getElementById("cfgClearCacheBtn").addEventListener("click", async () => {
      await api("/api/cache/clear", { method: "POST" });
      showToast(t("toast_cache_cleared"), "success");
    });
    document.getElementById("cfgResetBtn").addEventListener("click", async () => {
      try {
        state.config = await api("/api/config/reset", { method: "POST" });
        showToast(t("toast_reset_done"), "success");
        renderSettingsView();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
    const openLogBtn = document.getElementById("cfgOpenLogBtn");
    if (openLogBtn) {
      openLogBtn.addEventListener("click", async () => {
        await api("/api/log/open", { method: "POST", body: JSON.stringify({ reveal_folder: false }) });
      });
    }
  }
}

/* =====================================================================
   IN-APP CINEMA VIDEO PLAYER (HLS.js MULTI-QUALITY + OFFLINE MP4 + SUBS)
   ===================================================================== */

function resetPlayerIdle() {
  const modal = document.getElementById("playerModal");
  const video = document.getElementById("cinemaVideo");
  if (!modal) return;
  modal.classList.remove("idle");
  clearTimeout(state.playerIdleTimer);
  state.playerIdleTimer = setTimeout(() => {
    if (state.playerOpen && video && !video.paused) {
      modal.classList.add("idle");
      closePlayerMenus();
    }
  }, 3200);
}

function closePlayerMenus() {
  document.getElementById("playerQualityDropdown")?.classList.add("hidden");
  document.getElementById("playerSubDropdown")?.classList.add("hidden");
}

function updatePlayerPlayIcons() {
  const video = document.getElementById("cinemaVideo");
  const paused = !video || video.paused;
  document.getElementById("pIconPlay").classList.toggle("hidden", !paused);
  document.getElementById("pIconPause").classList.toggle("hidden", paused);
  document.getElementById("playerCenterPlay").classList.toggle("hidden", !paused);
}

function updatePlayerVolumeIcons() {
  const video = document.getElementById("cinemaVideo");
  const muted = !video || video.muted || video.volume === 0;
  document.getElementById("pIconVol").classList.toggle("hidden", muted);
  document.getElementById("pIconMuted").classList.toggle("hidden", !muted);
}

function notifyPlaybackState(playing, videoId = "") {
  if (isWebMode()) return;
  fetch(`${API_BASE}/api/stream_cache/playback_state`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ playing: Boolean(playing), video_id: String(videoId || "") }),
  }).catch(() => {});
}

function tearDownPlayerMedia() {
  const video = document.getElementById("cinemaVideo");
  clearTimeout(state.playerRecoverTimer);
  state.playerRecoverTimer = null;
  state.playerRecoveryAttempts = 0;
  state.playerLastCacheTag = "";
  if (state.hls) {
    state.hls.destroy();
    state.hls = null;
  }
  if (video) {
    video.pause();
    video.removeAttribute("src");
    video.querySelectorAll("track").forEach((tr) => tr.remove());
    video.load();
  }
}

function getBufferedAheadSeconds(video) {
  if (!video || !video.buffered || video.buffered.length === 0) return 0;
  const cur = video.currentTime || 0;
  for (let i = 0; i < video.buffered.length; i++) {
    const start = video.buffered.start(i);
    const end = video.buffered.end(i);
    if (cur >= start - 0.5 && cur <= end + 0.5) {
      return Math.max(0, Math.round(end - cur));
    }
  }
  return 0;
}

function updatePlayerSlowWifiButton() {
  const btn = document.getElementById("playerSlowWifiBtn");
  const lbl = document.getElementById("playerSlowWifiLabel");
  if (!btn) return;
  if (state.playerMode !== "hls") {
    btn.classList.add("hidden");
    return;
  }
  btn.classList.remove("hidden");
  const active = Boolean(state.config.slow_wifi_mode);
  btn.classList.toggle("active", active);
  if (lbl) lbl.textContent = `${t("player_slow_wifi")}${active ? " · ON" : ""}`;
}

function updatePlayerBufferPill(overrideText = null, overrideClass = null) {
  const pill = document.getElementById("playerCachePill");
  const video = document.getElementById("cinemaVideo");
  if (!pill) return;
  if (state.playerMode !== "hls") {
    pill.classList.add("hidden");
    return;
  }
  pill.classList.remove("hidden", "is-cache", "is-limit", "is-recovering");
  if (overrideText) {
    pill.textContent = overrideText;
    if (overrideClass) pill.classList.add(overrideClass);
    return;
  }
  const ahead = getBufferedAheadSeconds(video);
  const tag = String(state.playerLastCacheTag || "").toUpperCase();
  if (tag.startsWith("HIT-DISK") || tag.startsWith("HIT-RAM") || tag.startsWith("HIT-COALESCED")) {
    pill.textContent = `CACHE · ${ahead}s`;
    pill.classList.add("is-cache");
  } else if (tag === "MISS-LIMIT_REACHED") {
    pill.textContent = `CAP · ${ahead}s`;
    pill.classList.add("is-limit");
  } else {
    pill.textContent = `BUF · ${ahead}s`;
  }
}

function applySlowWifiRuntimeToHls() {
  if (!state.hls) return;
  const slow = Boolean(state.config.slow_wifi_mode);
  state.hls.config.maxBufferLength = slow ? 180 : 60;
  state.hls.config.maxMaxBufferLength = slow ? 300 : 120;
  state.hls.config.backBufferLength = slow ? 120 : 60;
  state.hls.config.maxBufferSize = slow ? 180 * 1000 * 1000 : 80 * 1000 * 1000;
  state.hls.config.abrBandWidthFactor = slow ? 0.65 : 0.85;
  state.hls.config.abrBandWidthUpFactor = slow ? 0.55 : 0.7;
}

function populateHlsQualityMenu() {
  const dd = document.getElementById("playerQualityDropdown");
  const btn = document.getElementById("playerQualityBtn");
  if (!dd || !btn) return;
  dd.innerHTML = "";

  if (!state.hls || !state.hls.levels || !state.hls.levels.length) {
    btn.textContent = "Auto";
    dd.innerHTML = `<button class="player-dropdown-opt active">${esc(t("auto_adaptive"))}</button>`;
    return;
  }

  const isAuto = state.hls.autoLevelEnabled || state.hls.currentLevel === -1;

  const autoOpt = document.createElement("button");
  autoOpt.className = `player-dropdown-opt ${isAuto ? "active" : ""}`;
  autoOpt.textContent = t("auto_adaptive");
  autoOpt.addEventListener("click", (e) => {
    e.stopPropagation();
    state.hls.currentLevel = -1;
    btn.textContent = "Auto";
    populateHlsQualityMenu();
    closePlayerMenus();
    showToast(`${t("toast_quality_switched")} Auto`, "info");
  });
  dd.appendChild(autoOpt);

  const sorted = state.hls.levels
    .map((lvl, idx) => ({ lvl, idx }))
    .sort((a, b) => (b.lvl.height || 0) - (a.lvl.height || 0));

  for (const { lvl, idx } of sorted) {
    const label = lvl.height ? `${lvl.height}p` : `${Math.round((lvl.bitrate || 0) / 1000)} kbps`;
    const active = !isAuto && state.hls.currentLevel === idx;
    const opt = document.createElement("button");
    opt.className = `player-dropdown-opt ${active ? "active" : ""}`;
    opt.textContent = label;
    opt.addEventListener("click", (e) => {
      e.stopPropagation();
      state.hls.currentLevel = idx;
      btn.textContent = label;
      populateHlsQualityMenu();
      closePlayerMenus();
      showToast(`${t("toast_quality_switched")} ${label}`, "info");
    });
    dd.appendChild(opt);
  }
}

function populateSubtitleMenu(tracks, activeIdx, onSelect) {
  const wrap = document.getElementById("playerSubMenuWrap");
  const dd = document.getElementById("playerSubDropdown");
  const btn = document.getElementById("playerSubBtn");
  if (!wrap || !dd || !btn) return;

  if (!tracks || !tracks.length) {
    wrap.classList.add("hidden");
    return;
  }
  wrap.classList.remove("hidden");
  dd.innerHTML = "";

  const offBtn = document.createElement("button");
  offBtn.className = `player-dropdown-opt ${activeIdx === -1 ? "active" : ""}`;
  offBtn.textContent = t("sub_off");
  offBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    onSelect(-1);
    btn.textContent = "CC";
    populateSubtitleMenu(tracks, -1, onSelect);
    closePlayerMenus();
  });
  dd.appendChild(offBtn);

  tracks.forEach((tr, idx) => {
    const label = (tr.name || tr.label || tr.lang || `Track ${idx + 1}`).toUpperCase();
    const opt = document.createElement("button");
    opt.className = `player-dropdown-opt ${activeIdx === idx ? "active" : ""}`;
    opt.textContent = label;
    opt.addEventListener("click", (e) => {
      e.stopPropagation();
      onSelect(idx);
      btn.textContent = `CC · ${label}`;
      populateSubtitleMenu(tracks, idx, onSelect);
      closePlayerMenus();
    });
    dd.appendChild(opt);
  });
}

function updateNextEpisodeButton() {
  const btn = document.getElementById("playerNextBtn");
  if (!btn) return;
  const hasNext =
    state.playerMode === "hls" &&
    state.playerPlaylist.length > 0 &&
    state.playerPlaylistIdx >= 0 &&
    state.playerPlaylistIdx + 1 < state.playerPlaylist.length;
  btn.classList.toggle("hidden", !hasNext);
  btn.title = t("next_episode");
}

function playNextInPlaylist() {
  if (state.playerPlaylistIdx + 1 < state.playerPlaylist.length) {
    const nextIdx = state.playerPlaylistIdx + 1;
    playHlsStream({
      ...state.playerPlaylist[nextIdx],
      playlist: state.playerPlaylist,
      playlistIndex: nextIdx,
    });
  }
}

async function playHlsStream({
  videoId,
  streamUrl = "",
  showTitle = "",
  epTitle = "",
  rawTitle = "",
  seasonNumber = 0,
  episodeNumber = 0,
  slug = "",
  thumb = "",
  duration = 0,
  year = "",
  isSeries = false,
  isWatchCache = false,
  offlineOnly = false,
  playlist = [],
  playlistIndex = -1,
}) {
  const modal = document.getElementById("playerModal");
  const video = document.getElementById("cinemaVideo");
  const spinner = document.getElementById("playerSpinner");

  tearDownPlayerMedia();
  state.playerOpen = true;
  state.playerMode = "hls";
  state.playerCurrentVideoId = String(videoId || "");
  state.playerPlaylist = playlist || [];
  state.playerPlaylistIdx = playlistIndex;

  const useOfflineSynth = Boolean(isWatchCache || offlineOnly || state.offlineMode);

  document.getElementById("playerShowTitle").textContent = showTitle || "Forja";
  document.getElementById("playerEpTitle").textContent = epTitle || "";
  document.getElementById("playerModePill").textContent = useOfflineSynth ? "OFFLINE" : "HLS";
  document.getElementById("playerQualityBtn").textContent = "Auto";
  document.getElementById("playerSubMenuWrap").classList.add("hidden");
  document.getElementById("scrubberFill").style.width = "0%";
  document.getElementById("scrubberBuffered").style.width = "0%";
  document.getElementById("scrubberThumb").style.left = "0%";
  document.getElementById("playerTimeCur").textContent = "00:00";
  document.getElementById("playerTimeDur").textContent = "00:00";
  updateNextEpisodeButton();
  updatePlayerSlowWifiButton();
  updatePlayerBufferPill();

  modal.classList.remove("hidden");
  spinner.classList.remove("hidden");
  resetPlayerIdle();

  // Immediately pause background >=85% auto-complete so 100% of Wi-Fi goes to active video playback!
  notifyPlaybackState(true, videoId);

  // Persist rich offline metadata + cache episode thumbnail on disk in background
  if (!isWebMode() && !isWatchCache && videoId && videoId !== "trailer") {
    fetch(`${API_BASE}/api/stream_cache/meta`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        video_id: String(videoId),
        title: rawTitle || epTitle || showTitle,
        show_name: isSeries ? showTitle : "",
        season_number: seasonNumber || 0,
        episode_number: episodeNumber || 0,
        slug: slug || "",
        thumb: thumb || "",
        duration: duration || 0,
        year: year || "",
        is_series: Boolean(isSeries),
        stream_url: streamUrl || "",
      }),
    }).catch(() => {});
  }

  // Check if this episode already has saved Watch Cache parts (and at what resolution)
  let preferredHeight = 0;
  let cachedPercent = 0;
  let isCompleteCached = false;
  if (!isWebMode() && videoId && videoId !== "trailer") {
    try {
      const stRes = await api(`/api/stream_cache/videos?ids=${encodeURIComponent(String(videoId))}`);
      const info = stRes.videos && stRes.videos[String(videoId)];
      if (info && info.cached_segments > 0) {
        preferredHeight = Number(info.preferred_height || 0);
        cachedPercent = Number(info.percent || 0);
        isCompleteCached = Boolean(info.offline_complete);
      }
    } catch (_e) {}
  }

  // Guard against user closing player while local status lookup was in flight
  if (!state.playerOpen) return;

  let masterUrl = "";
  if (useOfflineSynth || isCompleteCached) {
    // Play directly from synthesized local Watch Cache master (0ms, zero internet, glitch-free across ABR!)
    const allowGaps = !state.offlineMode && !offlineOnly && !isCompleteCached;
    masterUrl = `${API_BASE}/api/hls/offline_master?video_id=${encodeURIComponent(String(videoId))}&gaps=${allowGaps ? "1" : "0"}`;
    document.getElementById("playerModePill").textContent = isCompleteCached ? "OFFLINE" : "CACHE";
  } else {
    const qs = new URLSearchParams();
    if (videoId) qs.set("video_id", String(videoId));
    if (streamUrl) qs.set("stream_url", streamUrl);
    masterUrl = `${API_BASE}/api/hls/master?${qs.toString()}`;
  }

  const slow = Boolean(state.config.slow_wifi_mode);
  logUI("info", `Starting HLS playback: ${showTitle} - ${epTitle}`, {
    videoId,
    slow_wifi: slow,
    cached_pct: cachedPercent,
    preferred_height: preferredHeight,
  });

  if (window.Hls && window.Hls.isSupported()) {
    const hls = new window.Hls({
      enableWorker: true,
      lowLatencyMode: false,
      maxBufferLength: slow ? 180 : 60,
      maxMaxBufferLength: slow ? 300 : 120,
      maxBufferSize: slow ? 180 * 1000 * 1000 : 80 * 1000 * 1000,
      maxBufferHole: 0.8,
      backBufferLength: slow ? 120 : 60,
      startLevel: slow && !preferredHeight ? 0 : -1,
      abrEwmaDefaultEstimate: slow ? 250000 : 800000,
      abrBandWidthFactor: slow ? 0.65 : 0.85,
      abrBandWidthUpFactor: slow ? 0.55 : 0.7,
      manifestLoadingTimeOut: 25000,
      manifestLoadingMaxRetry: slow ? 8 : 5,
      manifestLoadingRetryDelay: 1200,
      levelLoadingTimeOut: 25000,
      levelLoadingMaxRetry: slow ? 8 : 5,
      levelLoadingRetryDelay: 1200,
      fragLoadingTimeOut: slow ? 45000 : 30000,
      fragLoadingMaxRetry: slow ? 15 : 10,
      fragLoadingRetryDelay: 1200,
      fragLoadingMaxRetryTimeout: 25000,
    });
    state.hls = hls;
    hls.loadSource(masterUrl);
    hls.attachMedia(video);

    hls.on(window.Hls.Events.MANIFEST_PARSED, () => {
      // If segments were previously watched & cached at a known resolution, match it for 100% disk hits!
      if (preferredHeight > 0 && hls.levels && hls.levels.length) {
        const matchIdx = hls.levels.findIndex((lvl) => Number(lvl.height) === preferredHeight);
        if (matchIdx >= 0) {
          hls.currentLevel = matchIdx;
          document.getElementById("playerQualityBtn").textContent = `${preferredHeight}p`;
          showToast(`${t("toast_playing_cached")} (${preferredHeight}p · ${cachedPercent}%)`, "success");
        }
      } else if (slow && hls.levels && hls.levels.length) {
        // On Slow Wi-Fi without cached parts, start at lowest level (fast start, minimal stalls)
        const sortedAsc = hls.levels
          .map((lvl, idx) => ({ h: lvl.height || 0, idx }))
          .sort((a, b) => a.h - b.h);
        if (sortedAsc.length) {
          hls.startLevel = sortedAsc[0].idx;
        }
      }
      populateHlsQualityMenu();
      video.play().catch(() => {});
    });

    hls.on(window.Hls.Events.FRAG_LOADED, (_ev, data) => {
      state.playerRecoveryAttempts = 0;
      let cacheHdr = "";
      try {
        const nd = data && data.networkDetails;
        if (nd && typeof nd.getResponseHeader === "function") {
          cacheHdr = nd.getResponseHeader("X-Forja-Cache") || "";
        }
      } catch (_e) {}
      if (cacheHdr) {
        state.playerLastCacheTag = cacheHdr;
      }
      updatePlayerBufferPill();
    });

    hls.on(window.Hls.Events.SUBTITLE_TRACKS_UPDATED, () => {
      const subTracks = hls.subtitleTracks || [];
      if (subTracks.length) {
        populateSubtitleMenu(subTracks, hls.subtitleTrack, (idx) => {
          hls.subtitleTrack = idx;
        });
      }
    });

    hls.on(window.Hls.Events.LEVEL_SWITCHED, (_ev, data) => {
      const lvl = hls.levels[data.level];
      const qBtn = document.getElementById("playerQualityBtn");
      if (lvl && qBtn) {
        const isAuto = hls.autoLevelEnabled || hls.currentLevel === -1;
        qBtn.textContent = isAuto ? `Auto (${lvl.height}p)` : `${lvl.height}p`;
      }
    });

    hls.on(window.Hls.Events.ERROR, (_ev, data) => {
      if (!data.fatal) return;
      logUI("warn", "HLS fatal error — attempting auto-recovery", {
        type: data.type,
        details: data.details,
        attempt: state.playerRecoveryAttempts + 1,
      });

      if (data.type === window.Hls.ErrorTypes.NETWORK_ERROR && state.playerRecoveryAttempts < 6) {
        state.playerRecoveryAttempts += 1;
        spinner.classList.remove("hidden");
        updatePlayerBufferPill(t("player_reconnecting"), "is-recovering");
        const delayMs = Math.min(8000, 1200 * state.playerRecoveryAttempts);
        clearTimeout(state.playerRecoverTimer);
        state.playerRecoverTimer = setTimeout(() => {
          if (state.hls === hls && state.playerOpen) {
            hls.startLoad();
          }
        }, delayMs);
        return;
      }

      if (data.type === window.Hls.ErrorTypes.MEDIA_ERROR && state.playerRecoveryAttempts < 3) {
        state.playerRecoveryAttempts += 1;
        hls.recoverMediaError();
        return;
      }

      spinner.classList.add("hidden");
      logUI("error", "HLS unrecoverable fatal error", { type: data.type, details: data.details });
      showToast(t("toast_stream_error"), "error");
    });
  } else if (video.canPlayType("application/vnd.apple.mpegurl")) {
    video.src = masterUrl;
    video.play().catch(() => {});
  } else {
    spinner.classList.add("hidden");
    showToast("HLS playback unsupported in this browser.", "error");
  }
}

function playOfflineItem(item) {
  const modal = document.getElementById("playerModal");
  const video = document.getElementById("cinemaVideo");
  const spinner = document.getElementById("playerSpinner");

  tearDownPlayerMedia();
  state.playerOpen = true;
  state.playerMode = "offline";
  state.playerPlaylist = [];
  state.playerPlaylistIdx = -1;

  document.getElementById("playerShowTitle").textContent = item.show_name || item.title;
  document.getElementById("playerEpTitle").textContent = item.show_name ? item.title : `${t("local_mp4")} · ${item.size_mb} MB`;
  document.getElementById("playerModePill").textContent = item.quality || "MP4";
  document.getElementById("playerQualityBtn").textContent = item.quality || t("local_mp4");
  document.getElementById("playerQualityDropdown").innerHTML = `<button class="player-dropdown-opt active">${esc(item.quality || t("local_mp4"))}</button>`;
  document.getElementById("scrubberFill").style.width = "0%";
  document.getElementById("scrubberBuffered").style.width = "0%";
  document.getElementById("scrubberThumb").style.left = "0%";
  updateNextEpisodeButton();
  updatePlayerSlowWifiButton();
  updatePlayerBufferPill();

  // Attach any sidecar .srt tracks served as WebVTT
  const subs = item.subtitles || [];
  subs.forEach((s) => {
    const tr = document.createElement("track");
    tr.kind = "subtitles";
    tr.label = s.label;
    tr.srclang = s.lang;
    tr.src = `${API_BASE}${s.url}`;
    video.appendChild(tr);
  });

  if (subs.length) {
    populateSubtitleMenu(subs, -1, (idx) => {
      for (let i = 0; i < video.textTracks.length; i++) {
        video.textTracks[i].mode = i === idx ? "showing" : "disabled";
      }
    });
  } else {
    document.getElementById("playerSubMenuWrap").classList.add("hidden");
  }

  modal.classList.remove("hidden");
  spinner.classList.remove("hidden");
  resetPlayerIdle();

  video.src = `${API_BASE}${item.video_url}`;
  video.play().catch(() => {});
  logUI("info", `Starting offline playback: ${item.title}`);
}

function closePlayer() {
  const closedVid = state.playerCurrentVideoId || "";
  state.playerOpen = false;
  clearTimeout(state.playerIdleTimer);
  closePlayerMenus();
  tearDownPlayerMedia();
  // Signal idle so any queued >=85% auto-complete jobs can finish intro/outro cleanly now!
  notifyPlaybackState(false, closedVid);
  if (document.fullscreenElement) {
    document.exitFullscreen().catch(() => {});
  }
  document.getElementById("playerModal").classList.add("hidden");
  if (!isWebMode()) {
    refreshLibrary(true);
    if (state.view === "detail") refreshDetailCacheBadges();
  }
}

function initCinemaPlayer() {
  const modal = document.getElementById("playerModal");
  const video = document.getElementById("cinemaVideo");
  const track = document.getElementById("scrubberTrack");
  const spinner = document.getElementById("playerSpinner");

  modal.addEventListener("mousemove", resetPlayerIdle);
  modal.addEventListener("click", () => closePlayerMenus());

  document.getElementById("playerCloseBtn").addEventListener("click", closePlayer);

  const slowWifiBtn = document.getElementById("playerSlowWifiBtn");
  if (slowWifiBtn) {
    slowWifiBtn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const nextVal = !Boolean(state.config.slow_wifi_mode);
      state.config.slow_wifi_mode = nextVal;
      updatePlayerSlowWifiButton();
      applySlowWifiRuntimeToHls();
      showToast(t(nextVal ? "toast_slow_wifi_on" : "toast_slow_wifi_off"), nextVal ? "success" : "info");
      if (!isWebMode()) {
        try {
          state.config = await api("/api/config", {
            method: "POST",
            body: JSON.stringify({ slow_wifi_mode: nextVal }),
          });
        } catch (_e) {}
      }
      resetPlayerIdle();
    });
  }
  document.getElementById("playerCenterPlay").addEventListener("click", () => {
    if (video.paused) video.play().catch(() => {});
    else video.pause();
  });

  video.addEventListener("click", () => {
    if (video.paused) video.play().catch(() => {});
    else video.pause();
    resetPlayerIdle();
  });

  video.addEventListener("dblclick", () => {
    if (!document.fullscreenElement) modal.requestFullscreen().catch(() => {});
    else document.exitFullscreen().catch(() => {});
  });

  document.getElementById("playerPlayPauseBtn").addEventListener("click", () => {
    if (video.paused) video.play().catch(() => {});
    else video.pause();
  });

  document.getElementById("playerRewBtn").addEventListener("click", () => {
    video.currentTime = Math.max(0, (video.currentTime || 0) - 10);
  });

  document.getElementById("playerFwdBtn").addEventListener("click", () => {
    video.currentTime = Math.min(video.duration || 0, (video.currentTime || 0) + 10);
  });

  document.getElementById("playerNextBtn").addEventListener("click", playNextInPlaylist);

  document.getElementById("playerMuteBtn").addEventListener("click", () => {
    video.muted = !video.muted;
    document.getElementById("playerVolume").value = video.muted ? "0" : String(video.volume);
    updatePlayerVolumeIcons();
  });

  document.getElementById("playerVolume").addEventListener("input", (e) => {
    const v = parseFloat(e.target.value);
    video.volume = v;
    video.muted = v === 0;
    updatePlayerVolumeIcons();
  });

  document.getElementById("playerQualityBtn").addEventListener("click", (e) => {
    e.stopPropagation();
    const dd = document.getElementById("playerQualityDropdown");
    const wasHidden = dd.classList.contains("hidden");
    closePlayerMenus();
    if (wasHidden) dd.classList.remove("hidden");
  });

  document.getElementById("playerSubBtn").addEventListener("click", (e) => {
    e.stopPropagation();
    const dd = document.getElementById("playerSubDropdown");
    const wasHidden = dd.classList.contains("hidden");
    closePlayerMenus();
    if (wasHidden) dd.classList.remove("hidden");
  });

  document.getElementById("playerFsBtn").addEventListener("click", () => {
    if (!document.fullscreenElement) modal.requestFullscreen().catch(() => {});
    else document.exitFullscreen().catch(() => {});
  });

  track.addEventListener("click", (e) => {
    const rect = track.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    if (video.duration) video.currentTime = ratio * video.duration;
  });

  video.addEventListener("waiting", () => spinner.classList.remove("hidden"));
  video.addEventListener("playing", () => {
    spinner.classList.add("hidden");
    updatePlayerPlayIcons();
    resetPlayerIdle();
  });
  video.addEventListener("canplay", () => spinner.classList.add("hidden"));
  video.addEventListener("pause", () => {
    updatePlayerPlayIcons();
    modal.classList.remove("idle");
  });
  video.addEventListener("ended", () => {
    updatePlayerPlayIcons();
    if (state.playerMode === "hls" && state.playerPlaylistIdx + 1 < state.playerPlaylist.length) {
      playNextInPlaylist();
    } else {
      notifyPlaybackState(false, state.playerCurrentVideoId || "");
    }
  });

  video.addEventListener("timeupdate", () => {
    const cur = video.currentTime || 0;
    const dur = video.duration || 0;
    document.getElementById("playerTimeCur").textContent = formatVideoTime(cur);
    document.getElementById("playerTimeDur").textContent = formatVideoTime(dur);
    const pct = dur > 0 ? (cur / dur) * 100 : 0;
    document.getElementById("scrubberFill").style.width = `${pct}%`;
    document.getElementById("scrubberThumb").style.left = `${pct}%`;
    if (state.playerMode === "hls") updatePlayerBufferPill();
  });

  video.addEventListener("progress", () => {
    if (video.buffered.length > 0 && video.duration > 0) {
      const end = video.buffered.end(video.buffered.length - 1);
      document.getElementById("scrubberBuffered").style.width = `${Math.min(100, (end / video.duration) * 100)}%`;
    }
    if (state.playerMode === "hls") updatePlayerBufferPill();
  });
}

/* --- Navigation Back --- */

function goBack() {
  const prev = state.historyStack.pop();
  if (!prev) {
    openHome(false);
    return;
  }
  if (prev.view === "category" && prev.slug) openCategory(prev.slug, "", false);
  else if (prev.view === "search") openSearch(prev.q || "", state.currentSearchPage);
  else if (prev.view === "downloads") openDownloads();
  else if (prev.view === "library") openLibrary();
  else openHome(false);
}

/* --- Real-time SSE Events (Desktop Mode) --- */

function connectEvents() {
  if (isWebMode()) return;
  if (state.eventSource) state.eventSource.close();
  const es = new EventSource(`${API_BASE}/api/events`);
  state.eventSource = es;

  es.addEventListener("init", (ev) => {
    const data = JSON.parse(ev.data);
    state.downloads = data.tasks || [];
    state.dlSummary = data.summary || state.dlSummary;
    updateDownloadIndicators();
    if (state.view === "downloads") renderDownloadsView();
  });

  es.addEventListener("task_update", (ev) => {
    const task = JSON.parse(ev.data);
    const idx = state.downloads.findIndex((t) => t.id === task.id);
    const prevStatus = idx >= 0 ? state.downloads[idx].status : null;
    if (idx >= 0) state.downloads[idx] = task;
    else state.downloads.unshift(task);

    if (prevStatus !== "completed" && task.status === "completed") {
      refreshLibrary(true);
    }

    if (state.view === "downloads") {
      if (prevStatus === task.status && updateDownloadCardInPlace(task)) return;
      renderDownloadsView();
    }
  });

  es.addEventListener("task_removed", (ev) => {
    const { id } = JSON.parse(ev.data);
    state.downloads = state.downloads.filter((t) => t.id !== id);
    if (state.view === "downloads") renderDownloadsView();
  });

  es.addEventListener("tasks_reset", (ev) => {
    state.downloads = JSON.parse(ev.data);
    if (state.view === "downloads") renderDownloadsView();
  });

  es.addEventListener("summary", (ev) => {
    state.dlSummary = JSON.parse(ev.data);
    updateDownloadIndicators();
    if (state.view === "downloads") updateDownloadStatsInPlace();
  });

  let cacheRefreshTimer = null;
  es.addEventListener("cache_update", (ev) => {
    try {
      const payload = JSON.parse(ev.data);
      if (payload.stats) {
        state.streamCacheStats = payload.stats;
        const box = document.getElementById("streamCacheUsageBox");
        if (box) box.innerHTML = renderStreamCacheUsageHtml(payload.stats);
      }
    } catch (_e) {}
    clearTimeout(cacheRefreshTimer);
    cacheRefreshTimer = setTimeout(() => {
      refreshLibrary(true);
      if (state.view === "detail") refreshDetailCacheBadges();
    }, 450);
  });

  es.onerror = () => {};
}

/* --- Bootstrap --- */

async function loadMenu() {
  try {
    const data = await api(`/api/menu?lang=${encodeURIComponent(catalogLang())}`);
    if (data.categories && data.categories.length) state.menu = data.categories;
    else if (!state.menu.length) state.menu = DEFAULT_MENU_FALLBACK;
  } catch (_e) {
    if (!state.menu.length) state.menu = DEFAULT_MENU_FALLBACK;
  }
  renderSidebarCategories();
}

async function switchLanguage(lang) {
  const patch = { ui_lang: lang };
  if (lang === "ar") patch.catalog_lang = "ar";
  else if (lang === "fr") patch.catalog_lang = "fr";
  if (isWebMode()) {
    state.config = { ...state.config, ...patch };
    try { localStorage.setItem("forja_lang", lang); } catch (_e) {}
  } else {
    state.config = await api("/api/config", { method: "POST", body: JSON.stringify(patch) });
  }
  applyLocalization();
  await loadMenu();
  if (state.view === "home") openHome(false);
  else if (state.view === "category") openCategory(state.currentSlug, state.currentGenreSlug, false);
  else if (state.view === "search") openSearch(state.currentSearchQuery, state.currentSearchPage);
  else if (state.view === "detail" && state.detailData) openDetail(state.detailData.slug, false);
  else if (state.view === "library") renderLibraryView();
  else if (state.view === "downloads") renderDownloadsView();
  else if (state.view === "settings") renderSettingsView();
}

async function init() {
  try {
    state.health = await api("/api/health");
  } catch (err) {
    showToast(err.message, "error");
  }

  if (isWebMode()) {
    const savedLang = (() => { try { return localStorage.getItem("forja_lang") || "ar"; } catch (_e) { return "ar"; } })();
    state.config = { ui_lang: savedLang, catalog_lang: savedLang === "fr" ? "fr" : "ar", default_quality: "best", subtitle_lang: "none", use_image_proxy: false };
    document.getElementById("brandSubLabel").textContent = "WEB";
    document.getElementById("navLibraryBtn").classList.add("hidden");
    document.getElementById("navDownloadsBtn").classList.add("hidden");
    document.getElementById("navSettingsBtn").classList.add("hidden");
    document.getElementById("openDownloadDirBtn").classList.add("hidden");
  } else {
    try {
      state.config = await api("/api/config");
    } catch (err) {
      showToast(err.message, "error");
    }
    if (!state.health.ffmpeg_available) {
      document.getElementById("ffmpegWarnBanner").classList.remove("hidden");
    }
  }

  applyLocalization();
  initCinemaPlayer();
  setSidebarOpen(false);

  document.getElementById("sidebarToggleBtn").addEventListener("click", toggleSidebar);
  document.getElementById("sidebarCloseBtn").addEventListener("click", () => setSidebarOpen(false));
  document.getElementById("sidebarBackdrop").addEventListener("click", () => setSidebarOpen(false));
  document.getElementById("topbarBrandBtn").addEventListener("click", () => {
    setSidebarOpen(false);
    openHome(true);
  });

  document.getElementById("dismissWarnBtn").addEventListener("click", () => {
    document.getElementById("ffmpegWarnBanner").classList.add("hidden");
  });

  const offlineToggleBtn = document.getElementById("offlineModeToggleBtn");
  if (offlineToggleBtn) {
    offlineToggleBtn.addEventListener("click", () => {
      if (state.offlineMode) exitOfflineMode();
      else enterOfflineMode(false);
    });
  }
  const offlineReconnectBtn = document.getElementById("offlineReconnectBtn");
  if (offlineReconnectBtn) {
    offlineReconnectBtn.addEventListener("click", () => exitOfflineMode());
  }

  document.getElementById("brandHome").addEventListener("click", () => {
    setSidebarOpen(false);
    openHome(true);
  });
  document.querySelector('[data-nav="home"]').addEventListener("click", () => {
    setSidebarOpen(false);
    openHome(true);
  });
  document.querySelector('[data-nav="library"]').addEventListener("click", () => {
    setSidebarOpen(false);
    openLibrary();
  });
  document.querySelector('[data-nav="downloads"]').addEventListener("click", () => {
    setSidebarOpen(false);
    openDownloads();
  });
  document.querySelector('[data-nav="settings"]').addEventListener("click", () => {
    setSidebarOpen(false);
    openSettings();
  });
  document.getElementById("liveDownloadPill").addEventListener("click", () => {
    setSidebarOpen(false);
    openDownloads();
  });
  document.getElementById("openDownloadDirBtn").addEventListener("click", () => {
    setSidebarOpen(false);
    api("/api/open", { method: "POST", body: JSON.stringify({ path: state.config.download_dir }) });
  });

  document.getElementById("batchDockClear").addEventListener("click", () => {
    state.detailSelectedEps.clear();
    renderDetailView();
    updateQualityAndSubSelectors();
  });
  document.getElementById("batchDockDownload").addEventListener("click", () => {
    if (state.detailData) enqueueSelectedEpisodes(state.detailData);
  });

  document.querySelectorAll("#langSwitch .lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchLanguage(btn.dataset.lang));
  });

  const searchInput = document.getElementById("globalSearchInput");
  const clearBtn = document.getElementById("searchClearBtn");
  let debounceTimer = null;

  searchInput.addEventListener("input", () => {
    const val = searchInput.value.trim();
    clearBtn.classList.toggle("hidden", !val);
    clearTimeout(debounceTimer);
    if (!val) {
      if (state.view === "search") openHome(false);
      return;
    }
    debounceTimer = setTimeout(() => openSearch(val, 1), 350);
  });

  searchInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      clearTimeout(debounceTimer);
      openSearch(searchInput.value.trim(), 1);
    }
  });

  clearBtn.addEventListener("click", () => {
    searchInput.value = "";
    clearBtn.classList.add("hidden");
    if (state.view === "search") openHome(false);
    searchInput.focus();
  });

  document.addEventListener("click", () => closeAllDropdowns());

  // Global keyboard shortcuts (Cinema Player + Quick Search + Back)
  document.addEventListener("keydown", (e) => {
    if (state.playerOpen) {
      const video = document.getElementById("cinemaVideo");
      const modal = document.getElementById("playerModal");
      if (e.key === "Escape") {
        closePlayer();
      } else if (e.key === " " || e.key === "k" || e.key === "K") {
        e.preventDefault();
        if (video.paused) video.play().catch(() => {});
        else video.pause();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        video.currentTime = Math.max(0, (video.currentTime || 0) - 10);
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        video.currentTime = Math.min(video.duration || 0, (video.currentTime || 0) + 10);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        video.volume = Math.min(1, video.volume + 0.1);
        document.getElementById("playerVolume").value = String(video.volume);
        updatePlayerVolumeIcons();
      } else if (e.key === "ArrowDown") {
        e.preventDefault();
        video.volume = Math.max(0, video.volume - 0.1);
        document.getElementById("playerVolume").value = String(video.volume);
        updatePlayerVolumeIcons();
      } else if (e.key === "m" || e.key === "M") {
        video.muted = !video.muted;
        document.getElementById("playerVolume").value = video.muted ? "0" : String(video.volume);
        updatePlayerVolumeIcons();
      } else if (e.key === "f" || e.key === "F") {
        if (!document.fullscreenElement) modal.requestFullscreen().catch(() => {});
        else document.exitFullscreen().catch(() => {});
      }
      return;
    }

    if (e.key === "Escape" && state.sidebarOpen) {
      setSidebarOpen(false);
      return;
    }

    if (e.key === "/" && document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "TEXTAREA") {
      e.preventDefault();
      searchInput.focus();
    } else if (e.key === "Escape" && state.view === "detail") {
      goBack();
    }
  });

  if (!isWebMode()) {
    connectEvents();
    refreshLibrary(true);
  }
  await loadMenu();
  await openHome(false);
}

document.addEventListener("DOMContentLoaded", init);
