<div align="center">
  <img src="./assets/icon.png" alt="شعار فرجة VIP" width="112" />
  <h1>فرجة VIP — Forja VIP</h1>
  <p><strong>تطبيق PC باش تفرّج وتحمّل الأفلام، المسلسلات، المسرحيات والوثائقيات المغربية من Forja.ma فابور، بلا إعلانات وبجودة كتصل حتى 1080p Full HD</strong></p>

  <p>
    <a href="./README.md">English</a> ·
    <a href="./README.ar.md">العربية</a> ·
    <strong>الدارجة المغربية</strong>
  </p>

  <p>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases/latest/download/ForjaVIP-Windows-x64.exe">
      <img src="https://img.shields.io/badge/تحميل_مباشر_لويندوز-ForjaVIP_Windows_x64.exe-b814f5?style=for-the-badge&logo=windows&logoColor=white" alt="تحميل مباشر لويندوز" />
    </a>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases">
      <img src="https://img.shields.io/badge/كل_الإصدارات-Releases-7c14e8?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Releases" />
    </a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/HLS.js-000000?style=for-the-badge&logo=javascript&logoColor=white" alt="HLS.js" />
    <img src="https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg" />
    <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  </p>
</div>

---

<div dir="rtl" align="right">

## شنو هو فرجة VIP؟

**فرجة VIP (Forja VIP)** هو تطبيق مستقل ديال الـ **PC** (**Windows** و**Linux**) صايبناه باش تقدر تقلّب، **تفرّج ديريكت وسط التطبيق**، ولا **تحمّل** المسلسلات والأفلام والمسرحيات والوثائقيات المغربية اللي كاينة فابور فـ **[Forja.ma](https://forja.ma)** (منصة الشركة الوطنية للإذاعة والتلفزة SNRT) وتخليها عندك فالـ **PC** تفرّج فيها وقتما بغيتي **بلا أنترنت**.

النسخة ديال Windows كتجي فملف `.exe` واحد مدمج معاه **FFmpeg** — ما خاصك تانسطالي لا Python لا FFmpeg لا والو، غير تيليشارجيه وكليكي عليه جوج مرات!

---

## كيفاش تخدمو؟ (3 خطوات ساهلة)

1. **تيليشارجي التطبيق:** كليكي على الزر الموف لفوق (**تحميل مباشر لويندوز**) ولا دخل لـ **[Releases](https://github.com/abderrahmane-abt/ForjaVIP/releases)** وتيليشارجي `ForjaVIP-Windows-x64.exe`.
2. **حلّ التطبيق:** كليكي جوج مرات على `ForjaVIP-Windows-x64.exe`.
   > **ملاحظة Windows SmartScreen:** أول مرة تحلو يقدر يطلع ليك ميساج حماية ديال Windows حيت التطبيق مفتوح المصدر ومجاني. كليكي غير على **More info (معلومات إضافية)** ومن بعد **Run anyway (تشغيل على أي حال)**.
3. **تفرّج ولا حمّل:**
   - قلّب على أي فيلم ولا مسلسل (حتى بالدارجة بحال `lalla mnana` ولا `kabor`، ولا لصّق رابط `forja.ma` ديريكت).
   - كليكي على **مشاهدة** باش تفرّج وسط المشغل السينمائي، ولا **تحميل** باش تحفظ الفيلم ولا الموسم كامل فملفات `.mp4` نقية.

---

## شنو فيه؟ (المميزات الرئيسية)

- **مشغل فيديو سينمائي مدمج (HLS.js + MP4 محلي):**
  - تفرّج فالحلقات، الأفلام، وحتى الإعلانات الرسمية (Trailers) ديريكت وسط التطبيق.
  - بدّل الجودة وقتما بغيتي (`Auto`, `1080p`, `720p`, `360p`, `180p`)، فعّل الترجمة، وزيد للحلقة الجاية بكليكة وحدة.
  - اختصارات الكلافيي: `Space` (إيقاف/تشغيل)، `Left`/`Right` (±10 ثواني)، `Up`/`Down` (الصوت)، `M` (كتم)، `F` (ملء الشاشة)، `Esc` (خروج).
- **ذاكرة المشاهدة الذكية، الإكمال التلقائي (+85%) ووضع بدون أنترنت (v2.2.1):**
  - **حفظ الأجزاء اللي تفرّجتي فيها فالـ PC (Watch Cache):** يلا فعّلتيه من الإعدادات، أي حلقة تفرّجتي فيها كتسجل محلياً (فيديو + صوت)؛ وملي تعاود تفرّج فيها السيمانة الجاية كتخدم دغيا من الـ PC بلا ما تعاود تيليشارجيها، وكيجبد من الأنترنت غير الأجزاء اللي باقي ما شفتيهاش.
  - **إكمال تلقائي ذكي ملي تفوت 85% (بلا ما ياكل الويفي وأنت كتفرّج):** يلا تفرّجتي فأكثر من 85% من الحلقة (مثلاً دوزتي الجينيريك ديال البداية والنهاية)، التطبيق كيتسناك حتى تسالي المشاهدة وتسد المشغل (كيستهلك **0 بايت** وأنت كتفرّج!) عاد كيجبد غير ديك الشوية اللي ناقصة باش تولّي الحلقة **جاهزة 100% بدون أنترنت**.
  - **وضع بدون أنترنت (Offline Mode) + دمج التحميلات:** زر سريع لفوق (وكيدخل ليه بوحدو يلا تقطع الويفي) كيورّيك كاع ملفات `.mp4` اللي حمّلتي + الحلقات المحفوظة تلقائياً فـ **المكتبة المحلية** وفـ **التحميلات**، مع زر **حفظ كـ MP4 بلا أنترنت (0 MB)**، زر **إكمال الباقي** للحلقات الجزئية، وإمكانية حذف كل حلقة بوحدها.
  - **تحديد مجلد الحفظ والمساحة القصوى:** كتختار فين يتحفظو فـ PC ديالك وكتحدد الحد الأقصى (مثلاً `10 GB` ولا `20 GB`) باش يحبس التسجيل بوحدو ملي يعمر، مع شريط الاستهلاك المباشر.
  - **وضع الويفي البطيء (Slow Wi-Fi Mode):** زر بكليكة وحدة وسط المشغل — كيبدا بجودة خفيفة دغيا، كيخزن مسبقاً 3 حتى 5 دقايق قدامك، كيجبد المقاطع الجاية بالتوازي، وكيجدد التوكين والكونيكسيون بوحدو بلا تقطيع.
- **مكتبة محلية بدون أنترنت (Offline Library):**
  - كيقرا مجلد التحميلات ديالك (`Show/Saison 01/...`) بوحدو، كيعرض الصور المصغّرة، وكيخدم ملفات `.mp4` والترجمة `.srt` بلا أنترنت.
- **محرك تحميل HLS سريع بلا تأخر فالصوت (Zero-Drift):**
  - تحميل متوازي سريع (2 حتى 16 اتصال) وبلا ما يحتاج `yt-dlp`.
  - دمج lossless لـ `.mp4` عبر FFmpeg (`-f hls -c copy -movflags +faststart`) بتطابق تام (`0.00 ms` انزياح).
  - تحميل موسم كامل دفعة وحدة، `Pause / Resume`، تنظيم تلقائي للمجلدات، وتحميل ودمج الترجمة (`AR`, `FR`, `EN`, `TZM`).
- **واجهة سهلة بـ 3 لغات + إعدادات آمنة للمبتدئين:**
  - العربية (افتراضية RTL)، الفرنسية، والإنجليزية، مع بحث ذكي بالدارجة وكاش محلي للأغلفة.
  - الإعدادات الأساسية باينة ومرتبة، والإعدادات المتقدمة مسدودة افتراضياً مع زر استعادة الإعدادات الموصى بها.

---

## هيكل المشروع

</div>

```text
ForjaVIP/
├── app.py                        # نقطة تشغيل تطبيق الـ PC
├── cli.py                        # أداة سطر الأوامر للتحميل السريع
├── build.py                      # بناء ملف .exe مستقل مدمج مع FFmpeg
├── Dockerfile                    # حاوية Docker لوضع الويب (Web Mode)
├── assets/                       # أيقونات التطبيق (icon.png, icon.ico)
├── docs/
│   ├── API_AND_DESIGN.md         # التوثيق المعماري ومرجع الـ API
│   └── HOSTING.md                # دليل الاستضافة على GitHub Pages وDocker
├── forja/
│   ├── api.py                    # Forja API، البحث الذكي بالدارجة وتوقيع الروابط
│   ├── downloader.py             # محرك تحميل HLS المتوازي بدون انزياح
│   ├── library.py                # المكتبة المحلية والصور المصغّرة
│   ├── server.py                 # الخادم المحلي ووكيل البث HLS
│   ├── stream_cache.py           # ذاكرة المشاهدة الذكية، الإكمال التلقائي (+85%) ووضع الويفي البطيء
│   ├── config.py                 # إدارة الإعدادات ومسار FFmpeg
│   └── logger.py                 # سجل التشخيص forja.log
├── web/                          # واجهة المشغل السينمائي (HTML/CSS/JS/HLS.js)
├── fallback/                     # إضافة Chrome احتياطية + جسر محلي
├── requirements.txt              # مكتبات التشغيل
├── requirements-build.txt        # مكتبات البناء والتغليف
└── LICENSE                       # رخصة MIT
```

<div dir="rtl" align="right">

---

## للمطورين (التشغيل من الكود المصدري)

</div>

```bash
git clone https://github.com/abderrahmane-abt/ForjaVIP.git
cd ForjaVIP
pip install -r requirements.txt

# تشغيل تطبيق الـ PC
python app.py

# استخدام أداة الطرفية (CLI)
python cli.py --search "lalla mnana"
python cli.py --slug dar-al-warata --episodes 1-3 --quality 720

# بناء ملف .exe مستقل مدمج مع FFmpeg
pip install -r requirements-build.txt
python build.py
```

<div dir="rtl" align="right">

- **التوثيق المعماري وAPI:** شوف [`docs/API_AND_DESIGN.md`](./docs/API_AND_DESIGN.md).
- **وضع الاستضافة على الويب (Web Mode):** جاهز لـ GitHub Pages + Docker VPS — شوف [`docs/HOSTING.md`](./docs/HOSTING.md).
- **خطة الطوارئ (Fallback):** مجلد [`fallback/`](./fallback) فيه إضافة Chrome احتياطية متوافقة مع `cli.py --url`.

---

## تنبيه قانوني والترخيص

منصة **Forja.ma** هي منصة عمومية مجانية تابعة للشركة الوطنية للإذاعة والتلفزة (SNRT). هاد التطبيق مصاوب للاستعمال الشخصي والمشاهدة بدون أنترنت للمحتوى العمومي المجاني فقط.

مرخّص تحت رخصة **MIT** — شوف [`LICENSE`](./LICENSE).

</div>
