<div align="center">
  <img src="./assets/icon.png" alt="شعار فرجة VIP" width="112" />
  <h1>فرجة VIP — Forja VIP</h1>
  <p><strong>تطبيق مكتبي متكامل لمشاهدة وتحميل الأفلام والمسلسلات والمسرحيات والوثائقيات المغربية المجانية من Forja.ma بجودة تصل إلى 1080p</strong></p>

  <p>
    <a href="./README.md">English</a> ·
    <strong>العربية</strong> ·
    <a href="./README.ma.md">الدارجة المغربية</a>
  </p>

  <p>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases/latest/download/ForjaVIP-Windows-x64.exe">
      <img src="https://img.shields.io/badge/تحميل_مباشر_لويندوز-ForjaVIP_Windows_x64.exe-b814f5?style=for-the-badge&logo=windows&logoColor=white" alt="تحميل مباشر لويندوز" />
    </a>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases">
      <img src="https://img.shields.io/badge/جميع_الإصدارات-Releases-7c14e8?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Releases" />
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

## نبذة عن التطبيق

**فرجة VIP (Forja VIP)** هو تطبيق سطح مكتب سريع ومستقل لنظامي **Windows** و**Linux** يتيح لك تصفح، **المشاهدة المباشرة داخل التطبيق**، إدارة **مكتبة محلية بدون إنترنت**، و**التحميل الجماعي** للأعمال المغربية المجانية المتاحة على منصة **[Forja.ma](https://forja.ma)** التابعة للشركة الوطنية للإذاعة والتلفزة (SNRT).

النسخة الجاهزة لنظام ويندوز تأتي في ملف `.exe` واحد مستقل مدمج معه **FFmpeg** — دون الحاجة لتثبيت Python أو أي أدوات إضافية.

---

## التشغيل السريع (نسخة ويندوز)

1. **التحميل:** اضغط على زر **تحميل مباشر لويندوز** أعلاه أو توجه إلى صفحة **[الإصدارات (Releases)](https://github.com/abderrahmane-abt/ForjaVIP/releases)** وحمّل `ForjaVIP-Windows-x64.exe`.
2. **التشغيل:** انقر نقراً مزدوجاً على `ForjaVIP-Windows-x64.exe`.
   > **ملاحظة حول Windows SmartScreen:** عند التشغيل لأول مرة قد تظهر رسالة حماية من ويندوز لأن التطبيق مفتوح المصدر وغير موقّع بشهادة تجارية. اضغط على **More info (معلومات إضافية)** ثم **Run anyway (تشغيل على أي حال)**.
3. **المشاهدة أو التحميل:**
   - ابحث عن أي مسلسل أو فيلم (يدعم البحث الذكي بالدارجة المغربية مثل `lalla mnana` أو `kabor`، أو لصق رابط `forja.ma` مباشرة).
   - اضغط **مشاهدة** للبث الفوري داخل المشغل السينمائي، أو **تحميل** لحفظ الحلقات والمواسم بصيغة `.mp4` عالية الجودة.

---

## المميزات الرئيسية

- **مشغل فيديو سينمائي مدمج (HLS.js + MP4):**
  - بث مباشر للحلقات، الأفلام، والإعلانات الرسمية داخل التطبيق.
  - تبديل الجودة أثناء المشاهدة (`Auto`, `1080p`, `720p`, `360p`, `180p`)، التحكم بالترجمة، وزر الحلقة التالية.
  - اختصارات لوحة المفاتيح: `Space` (تشغيل/إيقاف)، `Left`/`Right` (±10 ثوانٍ)، `Up`/`Down` (الصوت)، `M` (كتم)، `F` (ملء الشاشة)، `Esc` (إغلاق).
- **مكتبة محلية للمشاهدة بدون إنترنت (Offline Library):**
  - فحص تلقائي لمجلد التحميلات (`Show/Saison 01/...`) مع استخراج صور مصغّرة وتشغيل فوري لملفات `.mp4` وترجمات `.srt` بدون اتصال.
- **محرك تحميل HLS متعدد المسارات بدون انزياح في الصوت (Zero-Drift):**
  - تحميل متوازٍ سريع (من 2 إلى 16 اتصالاً) دون الحاجة إلى `yt-dlp`.
  - دمج بدون فقدان جودة إلى `.mp4` عبر FFmpeg (`-f hls -c copy -movflags +faststart`) بتطابق تام بين الصوت والصورة (`0.00 ms` انزياح).
  - تحميل مواسم كاملة دفعة واحدة، إيقاف واستئناف التحميل، استعادة تلقائية، تنظيم تلقائي للمجلدات، وتحويل الترجمات (`AR`, `FR`, `EN`, `TZM`).
- **ذاكرة المشاهدة الذكية، الإكمال التلقائي (+85%) ووضع عدم الاتصال (v2.2.1):**
  - **حفظ الأجزاء المشاهدة محلياً (Watch Cache):** خيار قابل للتفعيل يحفظ مقاطع الفيديو والصوت التي شاهدتها على القرص لتعمل لاحقاً فوراً من الجهاز دون إعادة تحميل.
  - **إكمال تلقائي ذكي عند تجاوز 85% (فقط عند التوقف عن المشاهدة):** إذا شاهدت أكثر من 85% من الحلقة (مثلاً تخطيت المقدمة والنهاية)، يتوقف التطبيق تماماً أثناء المشاهدة (**0 بايت/ث**) ثم يجلب الأجزاء الصغيرة المتبقية تلقائياً فور إغلاق المشغل لتصبح الحلقة **جاهزة 100% بدون إنترنت**.
  - **وضع عدم الاتصال الشامل (Offline Mode) + دمج التحميلات:** زر سريع في الشريط العلوي (مع انتقال تلقائي عند انقطاع الإنترنت) يعرض ملفات `.mp4` المحملة والحلقات المحفوظة تلقائياً، مع زر **حفظ كـ MP4 بدون إنترنت**، وزر **إكمال الباقي**، وحذف كل حلقة على حدة.
  - **مجلد مخصص وحد أقصى للتخزين:** اختيار مجلد الحفظ والحد الأقصى (مثل `10 GB`) لإيقاف الحفظ تلقائياً عند الامتلاء مع شريط استهلاك مباشر.
  - **وضع الإنترنت البطيء (Slow Wi-Fi Mode):** زر سريع داخل المشغل لبدء سريع، تخزين مسبق لـ 3–5 دقائق، تحميل متوازٍ للمقاطع القادمة، تجديد تلقائي لروابط البث `403` وإعادة اتصال تلقائية.
- **تصفح ذكي وواجهة متعددة اللغات:**
  - يدعم العربية (RTL)، الفرنسية، والإنجليزية مع تخزين محلي مؤقت للأغلفة لتسريع التصفح على الشبكات البطيئة.
- **إعدادات آمنة للمبتدئين:**
  - عرض الإعدادات الأساسية فقط بشكل افتراضي (مجلد التحميل، الجودة، لغة المحتوى)، مع قسم مغلق للإعدادات المتقدمة وزر لاستعادة الإعدادات الموصى بها.

---

## هيكل المشروع

</div>

```text
ForjaVIP/
├── app.py                        # نقطة تشغيل تطبيق سطح المكتب
├── cli.py                        # أداة سطر الأوامر للتحميل الجماعي
├── build.py                      # سكريبت بناء ملف تنفيذي مستقل مع FFmpeg
├── Dockerfile                    # حاوية Docker لوضع الاستضافة (Web Mode)
├── assets/                       # أيقونات التطبيق (icon.png, icon.ico)
├── docs/
│   ├── API_AND_DESIGN.md         # التوثيق المعماري ومرجع الواجهة البرمجية
│   └── HOSTING.md                # دليل النشر على GitHub Pages وDocker VPS
├── forja/
│   ├── api.py                    # واجهة Forja API، البحث الذكي، وتوقيع الروابط
│   ├── downloader.py             # محرك تحميل HLS المتوازي بدون انزياح
│   ├── library.py                # فاحص المكتبة المحلية واستخراج الصور المصغرة
│   ├── server.py                 # خادم HTTP/SSE المحلي ووكيل البث
│   ├── stream_cache.py           # ذاكرة المشاهدة الذكية والتخزين المسبق للإنترنت البطيء
│   ├── config.py                 # إدارة الإعدادات وتحديد مسار FFmpeg
│   └── logger.py                 # مسجّل التشخيص الدوّار
├── web/                          # واجهة المشغل السينمائي (HTML/CSS/JS/HLS.js)
├── fallback/                     # إضافة Chrome احتياطية + جسر محلي
├── requirements.txt              # مكتبات التشغيل
├── requirements-build.txt        # مكتبات البناء والتغليف
└── LICENSE                       # رخصة MIT
```

<div dir="rtl" align="right">

---

## التشغيل من الكود المصدري (للمطورين)

</div>

```bash
git clone https://github.com/abderrahmane-abt/ForjaVIP.git
cd ForjaVIP
pip install -r requirements.txt

# تشغيل تطبيق سطح المكتب
python app.py

# استخدام أداة سطر الأوامر (CLI)
python cli.py --search "lalla mnana"
python cli.py --slug dar-al-warata --episodes 1-3 --quality 720

# بناء ملف تنفيذي مستقل مع FFmpeg
pip install -r requirements-build.txt
python build.py
```

<div dir="rtl" align="right">

- **التوثيق المعماري وAPI:** راجع [`docs/API_AND_DESIGN.md`](./docs/API_AND_DESIGN.md).
- **وضع الاستضافة السحابية (Web Mode):** يدعم النشر عبر GitHub Pages وخادم Docker — راجع [`docs/HOSTING.md`](./docs/HOSTING.md).
- **خطة الطوارئ (Fallback):** يضم مجلد [`fallback/`](./fallback) إضافة متصفح Chrome احتياطية متوافقة مع `cli.py --url`.

---

## إخلاء المسؤولية والترخيص

منصة **Forja.ma** هي منصة بث عمومية مجانية تديرها الشركة الوطنية للإذاعة والتلفزة المغربية (SNRT). هذا التطبيق مخصص للاستخدام الشخصي والمشاهدة دون اتصال للمحتوى العمومي المجاني فقط.

مرخّص تحت رخصة **MIT** — انظر [`LICENSE`](./LICENSE).

</div>
