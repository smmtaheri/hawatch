# SEO و HTML اولیهٔ عمومی

## هدف

Home، Hub مقصدهای اصلی در `/destinations`، فهرست مسیرهای فعال در `/routes`، تمام
Pointهای عمومی در `/points/<slug>` و تمام Routeهای فعال در `/routes/<slug>` باید
پیش از اجرای JavaScript یک HTML معنادار و قابل‌خزش داشته باشند. مسیر فهرست قدیمی
`/points` پیش از SPA با redirect دائمی یک‌مرحله‌ای به `/` می‌رود؛ `/routes` در
طراحی جدید یک Hub SSR برای لینک‌های مسیرهاست. canonical هر صفحه همیشه URL تمیز و بدون query است. URLهای queryدارِ
planner، مانند `?date=…&period=…`، با `noindex,follow` منتشر می‌شوند تا لینک‌ها
دنبال شوند اما نسخه‌های پارامتردار وارد نتایج گوگل نشوند.

## معماری

مسیر فعلی دریافت فایل‌ها نسخه‌دار است: `/static-assets/<frontend-hash>/`.
وابستگی‌های هر صفحه از manifest همان build در HTML preload می‌شوند و مقالهٔ
اولیه هم هنگام انتظار کد و هم انتظار داده حفظ می‌شود. قرارداد بارگذاری، پیام
رفرش دستی و نگه‌داری محدود نسخه‌های فایل در [بارگذاری صفحه](page-loading.md)
مرجع اجرای جاری‌اند.

Nginx gateway Home و صفحات detail را به Django می‌فرستد و indexهای حذف‌شده را
پیش از fallback به SPA redirect می‌کند. viewهای
`hawatch.modules.catalog.seo_pages` از دیتابیس runtime می‌خوانند و در HTML اولیه
موارد زیر را می‌سازند:

- `title`، `meta description`، `canonical` و `robots`؛
- یک `h1` و خلاصهٔ معنادار؛
- برای Point: منطقه، دسته‌بندی، ارتفاع و مسیرهای مرتبط؛ روستای `point-only`
  علاوه بر این از همان catalog نسخه‌دار به مقصد مستقل مرتبطش لینک SSR می‌گیرد؛
  صفحهٔ مقصد نیز لینک واقعی به روستا دارد؛
- برای Route: مبدأ، مقصد، مسافت/صعود و زنجیرهٔ نقاط مسیر.
- برای `/destinations`: فقط Pointهای مستقل با `kind: "primary"`،
  `importance: "primary"` و `seo_indexable: true`. Hub و API آن از دیتابیس
  runtime کشف می‌شوند و برای مقصد جدید به فهرست hardcode نیاز ندارند.
  HTML اولیه در برش‌های ۱۶تایی منتشر می‌شود: صفحهٔ اول `/destinations` و
  بخش‌های بعدی در `/destinations/page/<n>` هرکدام canonical و لینک‌های SSR خودشان
  را دارند. React در صفحهٔ اول با نزدیک‌شدن اسکرول به انتهای شبکه، برش بعدی را
  به‌صورت خودکار اضافه می‌کند؛ اگر JavaScript یا `IntersectionObserver` در دسترس
  نباشد، همان لینک «مقصدهای بیشتر» مسیر crawlable را حفظ می‌کند.
- برای `/routes`: Routeهای فعال در برش‌های ۱۶تایی با عنوان، مبدأ و مقصد به‌صورت
  لینک واقعی در HTML اولیه می‌آیند. صفحهٔ اول `/routes` و بخش‌های بعدی در
  `/routes/page/<n>` هرکدام canonical، structured data و لینک‌های قبلی/بعدی
  خودشان را دارند. React برش بعدی را هنگام نزدیک‌شدن اسکرول به انتهای شبکه
  خودکار اضافه می‌کند؛ اگر JavaScript یا `IntersectionObserver` در دسترس نباشد،
  همان لینک «مسیرهای بیشتر» مسیر crawlable را حفظ می‌کند. URL اصلی این Hub
  در sitemap می‌آید؛ خود Routeهای فعال لینک‌شده canonical مستقل دارند.
- اگر ForecastRecord واقعی در runtime وجود داشته باشد، نزدیک‌ترین دما و وضعیت نیز در fallback اولیهٔ همان صفحه می‌آید؛ در نبود داده هیچ مقدار حدسی نوشته نمی‌شود.

همان HTML برای crawler و کاربر عادی ارسال می‌شود؛ تشخیص bot یا user-agent وجود
ندارد. سپس bundle فعلی React از
`/static-assets/<frontend-hash>/assets/hawatch.js` اجرا می‌شود و تجربهٔ SPA
را ادامه می‌دهد. مقالهٔ اولیه هنگام انتظار کد و داده حفظ می‌شود؛ پس از دریافت
موفق داده فقط محتوای React باقی می‌ماند. Home در هر دو لایه دقیقاً یک `h1`
دارد. Vite نام entryهای `hawatch.css` و `hawatch.js` را داخل namespace نسخه‌دار
پایدار نگه می‌دارد؛ chunkهای داخلی نیز hash دارند. همهٔ این URLهای نسخه‌دار
یک سال immutable هستند. manifest همان نسخه مسیر فایل‌های preload هر صفحه را
به Django می‌دهد؛ فایل‌های چند انتشار اخیر نیز با سقف مشخص باقی می‌مانند.

این یک SSR کامل React نیست: Django فقط shell معنایی اولیه و head را render
می‌کند. مزیت آن این است که دادهٔ اولیه مستقیم از منبع حقیقت runtime می‌آید و
اضافه‌شدن یا ویرایش یک Point/Route از طریق catalog sync یا Admin، بدون hardcode
URL و بدون prerender مجدد، در HTML اولیه هم منعکس می‌شود.

## copy پویا و override اختیاری

`modules/catalog/seo.py` تنها سازندهٔ عمومی copy است. Point از نام خودش، ارتفاع و
منطقه استفاده می‌کند؛ نوع داخلی و جایگاه آن در Route به نام عمومی اضافه نمی‌شود.
عنوان، H1، جست‌وجو و کارت‌ها از همین نام استفاده می‌کنند و پیشوندهای تکراری مانند
«آب‌وهوای آب‌وهوای …» حذف می‌شوند. Route از عنوان، مبدأ/مقصد، مسافت و زمان
یک‌طرفهٔ ثبت‌شده استفاده می‌کند.

برای copy واقعاً curated، بلوک اختیاری زیر در همان row Point یا Route catalog و
همان فیلدها در Django Admin وجود دارد. همهٔ فیلدها اختیاری‌اند؛ خالی‌بودن یعنی
قالب عمومی پویا، نه متن تکراریِ backfill‌شده:

```json
"seo": {
  "title": "عنوان یکتا | هواچ",
  "description": "توضیح کوتاه و مبتنی بر دادهٔ مستند.",
  "content": "متن تکمیلی کوتاه با واقعیت قابل‌اتکا."
}
```

`content` فقط در صورت وجود به‌شکل accordion پایین HTML اولیه دیده می‌شود؛ متن
پنهان ویژهٔ موتور جست‌وجو نداریم. validator catalog نوع، طول، کلید ناشناخته،
title تکراری و تکرار غیرطبیعی keyword را رد می‌کند. زیر H1 در HTML و React فقط
یک subtitle کوتاه است. Home از `WebSite`، Hub مقصدها از
`CollectionPage`/`ItemList` و صفحه‌های detail از `BreadcrumbList` استفاده
می‌کنند؛ همهٔ schemaها فقط URLهای canonical و دادهٔ واقعی Catalog را بازتاب
می‌دهند.

قالب fallback نقطه چنین است: عنوان `آب‌وهوای {نام مقصد}؛ دما، باد و بارش |
هواچ`، توضیحی مبتنی بر نام/ارتفاع/منطقه و امکانات واقعی دما، باد، تندباد، بارش،
برف و وضعیت ساعتی، و H1 برابر `آب‌وهوای {نام کامل مقصد}`. مقدارهای `seo.title` و
`seo.description` دستی همچنان اولویت دارند؛ SSR و React همین مقادیر را مصرف می‌کنند.

`sync_catalog --apply` overrideهای catalog را اتمیک وارد می‌کند. Point/Route
جدید بدون URL hardcode یا prerender/build جدا، title/description/subtitle عمومی
و در صورت indexable بودن، URL detail در sitemap را خودکار می‌گیرد؛ migration فقط
برای ذخیرهٔ override لازم است.

## indexability نقاط فنی

`seo_indexable` در هر row از Catalog منبع سیاست discoverability است. مقدار
`false` نقطه را حذف یا غیرفعال نمی‌کند: WeatherPoint فعال همچنان در زنجیرهٔ
Route، جست‌وجوی داخلی، API و ingest/forecast باقی می‌ماند. فقط صفحهٔ مستقل آن
با status 200 و canonical تمیز، `noindex,follow` و `X-Robots-Tag` متناظر می‌گیرد
و از sitemap کنار گذاشته می‌شود. فهرست و لینک‌های داخل اپ همچنان همهٔ نقاط فعال
را نشان می‌دهند تا مسیر، جست‌وجو و timeline بدون تغییر کار کنند. View خود نقطه
از query عمومی جداست تا این URL همچنان برای timeline مسیر قابل بازشدن باشد.

Policy مرکزی برای point typeهای فنی (`parking`، `spring`، `pass`، `ridge`،
`trailhead` و `technical_point`) وقتی flag حذف شده باشد، noindex را پیش‌فرض
می‌کند. استثناهای واقعی مانند ایستگاه تله‌کابین، پناهگاه معروف یا مبدأی که
خودش مقصد مستقل است باید در Catalog صریحاً `seo_indexable: true` داشته باشند.
این resolution در seed و `sync_catalog` مشترک است و syncهای بعدی flag را
برنمی‌گردانند. Duplicate بررسی‌شده باید یک slug canonical داشته باشد؛ تا وقتی
هم‌هویتی با مختصات/منبع ثابت نشده، رکوردها حذف یا redirect نمی‌شوند.

Attribution متن کوچک منبع و زمان واقعی آخرین به‌روزرسانی در footer است. رندر
مشترک Python آن را از payload موجود Home یا پیش‌بینی Point/Route به context
ثابت `attribution` تبدیل می‌کند؛ قالب بین کلیدهای اختیاری صفحه‌ها lookup
جایگزین انجام نمی‌دهد. فهرست‌ها و صفحهٔ ۴۰۴ به forecast یا attribution وابسته
نیستند و زمان ساختگی نشان نمی‌دهند. این کار query یا تماس provider اضافه ندارد.

## Hub مقصدها و گراف لینک‌های ورودی

`/destinations` و `/routes` صفحه‌های SSR کم‌حجم برای مقصدهای مستقل و مسیرهای فعال
هستند؛ waypointهای فنی در مقصدها فهرست نمی‌شوند. هر برش حداکثر ۱۶ کارت دارد تا پاسخ اولیه و مصرف
حافظهٔ مرورگر محدود بماند. Home چهار کارت محبوب فعلی را حفظ می‌کند و فقط لینک
کوچک «مشاهدهٔ همهٔ مقصدها» را به Hub اضافه می‌کند. HTML اولیهٔ Home و تمام
برش‌های مقصدها نیز لینک واقعی «همهٔ مسیرها» به `/routes` دارد؛ این لینک به
JavaScript وابسته نیست و با ناوبری موجود React هم‌راستاست. Point و Routeهای مرتبط
همچنان از صفحات detail با `<a href>` واقعی به یکدیگر متصل‌اند.

URLهای `/destinations/page/<n>` و `/routes/page/<n>` برای crawl و refresh مستقیم
معتبرند و به همان برش canonical می‌شوند؛ فقط Hubهای ریشه در sitemap می‌آیند.
برش‌های بعدی با لینک‌های قبلی/بعدی به هم زنجیر شده‌اند، اما برای جلوگیری از
شلوغی UI شماره‌گذاری صفحه نمایش داده نمی‌شود. ترتیب و اندازهٔ برش در API و SSR
از ثابت مشترک `DESTINATIONS_PAGE_SIZE` می‌آید تا فهرست کلاینت و HTML اولیه از هم
جدا نشوند.

برای بررسی قابل‌خزش‌بودن گراف، این گیت اختیاری را اجرا کنید:

```bash
python manage.py validate_catalog --all --database --check-links --strict
```

این بررسی مقصدها را مالک لینک Hub، Routeهای فعال را فرزندان مقصد، و Pointهای
indexable غیرمقصد را اعضای یک Route واقعی در نظر می‌گیرد. شهر، روستا یا محلهٔ
indexable و بدون Route باید در همان catalog یک مقصد اصلیِ مرتبط داشته باشد تا
صفحهٔ مقصد و صفحهٔ نقطهٔ دسترسی هر دو لینک SSR واقعی داشته باشند. warningهای orphan
راهنمای اصلاح Catalog هستند؛ Point فنی/noindex عمداً از این گیت کنار گذاشته
می‌شود و از Route، جست‌وجو یا API حذف نمی‌گردد.

Sitemap فقط Home، `/destinations`، `/routes`، Pointهای فعال و indexable و Routeهای
فعال را دارد. `lastmod` مقصدها فقط از timestamp Catalog (با لحاظ مقصدهای بازنشسته)
می‌آید؛ برای Point/Route جدیدترین timestamp تغییر Catalog یا forecast موفق
ذخیره‌شده استفاده می‌شود. Home و Hub مسیرها فعلاً `lastmod` ندارند؛ برای فهرست
مسیرها timestamp جامعِ تغییر عضویت/حذف نداریم و تاریخ ساختگی ثبت نمی‌کنیم.

## رفتار URL

| وضعیت | status | robots | canonical |
| --- | --- | --- | --- |
| URL تمیز Home/Hub/Point/Route | 200 | `index,follow` | همان URL تمیز |
| `/points`، `/points/` | 301 | — | `/` |
| `/routes`، `/routes/` و `/routes/page/<n>` | 200 | `index,follow` | همان URL تمیز |
| همان URL با query | 200 | `noindex,follow` | همان URL بدون query |
| slug نامعتبر Point/Route | 404 | `noindex,follow` | ندارد |

`X-Robots-Tag` نیز با meta robots هم‌راستاست. HTML کانونیکالِ بدون query در
Home و فهرست‌ها با `public, max-age=60, s-maxage=300, stale-while-revalidate=60`
برمی‌گردد. مقصد و مسیر به‌دلیل داشتن JSON اولیهٔ هوا،
`public, max-age=0, s-maxage=60, must-revalidate` دارند؛ نزدیک نیمه‌شب تهران
این ۶۰ ثانیه کوتاه می‌شود و stale-while-revalidate مجاز نیست. نسخه‌های queryدار
یا پاسخ خطا با `no-cache` برمی‌گردند. تغییرات کاتالوگ پس از پایان این پنجره یا
revalidation دیده می‌شوند؛ کش queryدار نباید HTML کانونیکال را آلوده کند.
در Route تمیز، تاریخ/بازه/سرعت/ساعت پیش‌فرض فقط در state React قرار می‌گیرند و
به URL نوشته نمی‌شوند؛ با اولین تغییر واقعی کاربر query به URL اضافه و صفحه
`noindex,follow` می‌شود. canonical در هر دو حالت بدون query می‌ماند و React با
تغییر navigation، meta robots را دوباره محاسبه می‌کند.

`place_type` و توضیح‌های داخلی گراف فقط برای منطق کاتالوگ و انتخاب آیکن‌اند و در
نام، عنوان، هدر، جست‌وجو یا HTML عمومی نمایش داده نمی‌شوند. برچسب‌های نقش Route
نیز به نام مکان چسبانده نمی‌شوند. صفحهٔ Point فقط به Routeهایی لینک می‌دهد که
نقطه واقعاً عضو زنجیره یا مبدأ/مقصد آن Route فعال باشد. برای Point اصلیِ یک
مقصد، تطبیق دقیق `target_label` با نام
کانونیکال مقصد نیز مجاز است تا مقصدهایی مثل دریاچهٔ گهر که endpoint فیزیکیِ
جداگانه دارند از مسیرهای واقعی خود جدا نشوند؛ رابطهٔ محتواییِ حدسی ساخته نمی‌شود.

## تنظیم CDN و cache

اگر CDN یا reverse proxy بیرونی جلوی gateway قرار دارد، این قواعد را اعمال کنید:

- برای `/`، `/destinations`، `/routes`، `/points/*` و `/routes/*` هدر origin را
  رعایت کنید؛ HTML کانونیکال فقط کش کوتاه بالا دارد. نسخه‌های queryدار را
  bypass کنید یا با cache key مستقل و revalidation پاسخ دهید؛ query و URL تمیز
  نباید یک ورودی cache داشته باشند چون robots آن‌ها متفاوت است.
- redirectهای دقیق `/points` و `/points/` را در CDN به‌صورت یک 301 مستقیم به
  `https://hawatch.ir/` عبور دهید و `/routes` را به gateway/Django SSR بسپارید.
- `/admin/*` و `/api/*` خصوصی/پویا هستند و نباید در cache عمومی ذخیره شوند؛ هدر
  `Cache-Control: private, no-store` را برای Admin حفظ کنید.
- فایل‌های `/static-assets/<frontend-hash>/*` و
  `/static-public/<public-hash>/*` با `public, max-age=31536000, immutable`
  کش می‌شوند. برای URLهای بدون نسخهٔ `/assets/hawatch.css` و
  `/assets/hawatch.js` همان no-store مبدأ را نگه دارید؛ HTML عمومی فعلی از
  مسیرهای نسخه‌دار استفاده می‌کند و به purge عمومی assets نیاز ندارد.
- `/robots.txt` و `/api/v1/seo/robots.txt` را اصلاً cache نکنید. هدر
  `Cache-Control: no-store, no-cache, must-revalidate, max-age=0` مبدأ باید
  عبور کند؛ قانون cache خودکار برای پسوند `.txt` نباید آن را override کند.
- `/sitemap.xml` فایل عمومیِ ازپیش‌تولیدشده است؛ هدر
  `public, max-age=60, s-maxage=300` را رعایت کنید و خطاهای آن را cache نکنید.
  CDN فقط نسخهٔ موفق را حداکثر پنج دقیقه نگه دارد؛ قانون مستقل برای همین URL
  تعریف شود، نه همهٔ XMLها یا APIها. تنظیم پنل CDN خودکار انجام نمی‌شود.

gateway فعلی cache داخلی ندارد و هدرهای cache Django را عبور می‌دهد؛ این قواعد
برای CDN بیرونیِ production است و به deploy یا تغییر catalog وابسته نیست.

## انتشار پایدار sitemap

سرویس مستقل `sitemap-publisher` هر پنج دقیقه XML را از snapshot سازگار DB
می‌سازد؛ یک aggregation برای آخرین forecastها جایگزین subquery به‌ازای هر مسیر
شده است. عضویت URLها و سیاست `lastmod` تغییر نکرده‌اند. پس از commit تغییر
catalog/forecast، Redis فقط علامت بازسازی زودتر می‌دهد (بررسی هر ۱۵ ثانیه، فاصلهٔ
تلاش‌ها حداقل ۳۰ ثانیه). Redis منبع حقیقت یا تنها محل XML نیست؛ قطع یا eviction
آن مانع بازسازی دوره‌ای نمی‌شود و تغییرهای bulk نیز حداکثر پنج دقیقه بعد دیده می‌شوند.

فایل معتبر پس از کنترل namespace، URLهای canonical، تکرار و محدودیت حجم/تعداد،
با rename اتمیک در volume پایدار `hawatch_seo_public` جایگزین می‌شود. قفل تک‌نویسنده،
timeout هر query (پیش‌فرض ۵ ثانیه) و نگهداری نسخهٔ معتبر قبلی از انتشار ناقص
جلوگیری می‌کنند. شکست DB، Redis یا builder فایل سالم قبلی را حذف نمی‌کند.
Nginx هر دو `/sitemap.xml` و `/api/v1/seo/sitemap.xml` را از همان فایل می‌دهد؛
خواندن HTTP هیچ query یا بازسازی‌ای آغاز نمی‌کند. GET، HEAD، ETag و 304 پشتیبانی
می‌شوند. نبود فایل، سریعاً 503 با `no-store` و `Retry-After: 60` می‌دهد.

با تنظیمات پیش‌فرض، تغییر catalog معمولاً زودتر و حداکثر حدود ۱۰ دقیقه پس از
commit از CDN دیده می‌شود (۵ دقیقه بازسازی + ۵ دقیقه cache؛ به شرط سلامت publisher).
`robots.txt`، HTML/SSR، canonical، noindex، pagination و کش آب‌وهوا مستقل و بدون
تغییر باقی می‌مانند. استیج همچنان خصوصی/noindex و sitemap آن مسدود است.

## بررسی محلی پس از build

برای HTML اولیه از gateway Compose استفاده کنید، نه Vite dev server؛ Vite dev
server صرفاً برای توسعهٔ SPA است:

```bash
curl -fsS http://localhost/points/tochal | sed -n '1,80p'
curl -i http://localhost/points
curl -i http://localhost/points/
curl -fsS http://localhost/routes | sed -n '1,80p'
curl -fsS http://localhost/routes/ | sed -n '1,80p'
curl -fsS http://localhost/api/v1/seo/sitemap.xml | sed -n '1,100p'
curl -fsS 'http://localhost/routes/tochal-darband?date=2026-09-04&period=morning' | sed -n '1,80p'
curl -i http://localhost/points/not-a-real-point
```

در deploy کد، imageهای `api` و `web` باید طبق روند عادی build شوند؛ تغییر
catalog به‌تنهایی به build یا restart نیاز ندارد. پس از `sync_catalog --apply`
یک Point یا Route جدید بلافاصله HTML اولیهٔ اختصاصی خود را از همین renderer
می‌گیرد.

## منابع لازم برای رندر و شکست درخواست‌ها

`Disallow: /api/` و `Disallow: /admin/` حفظ شده‌اند. فقط endpointهای عمومی
مصرف‌شده برای رندر/تعامل صفحه، استثنا دارند: فهرست points/destinations/routes،
catalog-index، search/suggestions و endpointهای forecast، forecast/day و
forecast/week نقاط و مسیرها.
پایان هر الگو با `$` بسته است؛ برای query یک قاعدهٔ مستقل `?*$` وجود دارد.
slugها wildcard هستند تا همهٔ نقاط و مسیرهای فعلی و آینده پوشش داشته باشند؛
allow عمومی `/api/v1/points/` یا `/api/v1/routes/` بدون end anchor وجود ندارد.
حساب، login/logout/CSRF، analytics، health/status، metrics و سایر APIها همچنان
مسدودند. Allow حق دسترسی forecast را عوض نمی‌کند؛ سیاست anonymous/session/plan
همچنان در خود API اجرا می‌شود.

مطابق [مشخصات robots گوگل](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec)،
قاعدهٔ خاص‌تر بر مسدودی کلی اولویت دارد و `$` انتهای URL را مشخص می‌کند.
منابع لازم برای رندر نباید مسدود باشند؛ توضیح در
[راهنمای JavaScript SEO گوگل](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)
آمده است.

قبل از `createRoot`، مقالهٔ معنایی SSR در حافظهٔ همان document ثبت می‌شود.
Point و Route هنگام انتظار یا خطای نخستین درخواست هوا، آن مقاله را در
PageShell نمایش می‌دهند؛ عنوان، توضیح، ارتفاع/اطلاعات مسیر، پیش‌بینی واقعیِ
موجود و لینک‌های SSR از بین نمی‌روند. بعد از دریافت موفق داده، fallback حذف
می‌شود تا محتوا و H1 تکراری نباشد. snapshot فقط به همان pathname و query تعلق
دارد و هنگام navigation به نقطه/مسیر یا انتخاب دیگری نمایش داده نمی‌شود.
هیچ HTML دریافتی از API به این snapshot وارد نمی‌شود؛ محتوای escaped قالب
Django استفاده می‌شود. Vite بدون مقالهٔ SSR همان loading/error قبلی را دارد.

درخواست حساب مستقلاً مدیریت می‌شود و خطای آن به وضعیت هوا منتقل نمی‌شود.
آنالیتیکس fire-and-forget است و خطای شبکه یا حتی exception هم‌زمانِ ساخت URL،
شناسه و fetch نیز نباید React را از کار بیندازد. مسدودی این دو منبع ممکن است
همچنان در فهرست منابع Search Console دیده شود، ولی رندر هوا به آن‌ها وابسته نیست.
canonical، noindex صفحات پارامتردار، sitemap، SSR بدون JavaScript و مرز اشتراک
در این اصلاح تغییر نکرده‌اند. استثناهای production، سیاست مسدودی Stage را باز نمی‌کنند.

بررسی محلی این اصلاح: ۳۴ آزمون robots/template، ۴۲ آزمون صفحات و build موفق.
Chromium در عرض‌های ۳۹۰/۱۴۴۰ و روشن/تاریک، HTML تولیدشده توسط قالب واقعی Django
را برای Point و Route اجرا کرد: با مسدودی همهٔ APIها، مقاله، H1 یکتا، canonical،
robots و لینک‌های SSR حفظ شدند؛ با آزادشدن فقط forecast و retry، هوا نمایش داده
شد و fallback حذف شد، در حالی که account و analytics همچنان مسدود بودند.
۸ حالت مرورگر بدون overflow افقی صفحه یا خطای runtime بررسی شدند. دادهٔ API و
محتوای نمونه کنترل‌شده بود؛ این بررسی سایت زنده یا خود Live Test گوگل نیست.


## یکسان‌بودن robots.txt و پاک‌سازی کش CDN

منبع واحد production تابع `api.v1.views.robots_txt` است. Nginx مسیر دقیق
`/robots.txt` را به `/api/v1/seo/robots.txt` همان سرویس `api:8000` می‌فرستد؛
فایل جداگانه‌ای در frontend ندارد. استیج در gateway مستقل خودش `Disallow: /`
دارد و نباید به‌عنوان origin دامنهٔ اصلی تنظیم شود. API خصوصی همچنان با
`Disallow: /api/` مسدود است و فقط Allowهای محدودِ منابع نمایش عمومی باقی می‌مانند.

Django روی هر دو آدرس robots هدر `no-store, no-cache, must-revalidate, max-age=0`
و `Expires: 0` می‌دهد. `X-Hawatch-Robots-Version` شانزده رقم اول SHA-256 متن
است؛ پاسخ یکسان باید نسخهٔ یکسان داشته باشد. Nginx نیز روی مسیر ریشه cache را
خاموش و همین Cache-Control را حتی در پاسخ خطا اعمال می‌کند. متن robots تغییر
نکرده است؛ فقط سیاست cache و مشاهده‌پذیری اصلاح شده‌اند. هدر جدید نمی‌تواند
ورودی‌ای را که قبلاً در edge ذخیره شده، از راه دور حذف کند.

### اقدام اپراتور پس از deploy

در پنل CDN، دامنهٔ `hawatch.ir` را انتخاب کنید:

1. در تنظیمات cache / قوانین صفحه، برای مسیر دقیق `/robots.txt` و
   `/api/v1/seo/robots.txt` یک استثنای **عدم کش / Bypass cache** با اولویت بالاتر
   از SMART، کش پسوند txt و هر قانون «کش همه‌چیز» بسازید. برای همهٔ user-agentها،
   نسخهٔ موبایل/دسکتاپ، HTTP/HTTPS و تمام queryها اعمال شود. پاسخ خطا و
   stale-on-error همین دو مسیر هم cache نشود. اگر پنل دو مسیر را جدا می‌خواهد،
   دو قانون تعریف کنید.
2. در originها / load balancing بررسی کنید تمام originهای دامنه به gateway
   production روی پورت ۸۰ همان سرور فعلی برسند؛ origin قدیمی، پورت وب ۵۱۷۳ یا
   استیج ۵۰۵۰ نباید برای این دامنه فعال باشد. اگر چند origin واقعی دارید، همین
   نسخهٔ API و gateway باید روی همه منتشر شده باشد.
3. در پاک‌سازی کش (Purge)، **پاک‌سازی URL مشخص در همهٔ edgeها و همهٔ variantها**
   را انتخاب کنید و این دو URL را پاک کنید:

   ```text
   https://hawatch.ir/robots.txt
   https://hawatch.ir/api/v1/seo/robots.txt
   ```

   اگر HTTP یا `www.hawatch.ir` ورودی کش مستقل دارد، همین دو مسیر را برای
   `http://hawatch.ir`، `https://www.hawatch.ir` و `http://www.hawatch.ir` هم پاک کنید.
   اگر query در cache key است، گزینهٔ تمام queryها/variantهای همان مسیر لازم است؛
   پاک‌کردن فقط URL بدون query کافی نیست. نیازی به purge تمام سایت یا assets نیست.
4. با GET واقعی، نه فقط HEAD، پاسخ را بررسی کنید. فایل باید ۲۰۰ و text/plain،
   شامل Allowهای forecast و Disallow API خصوصی، دارای no-store و نسخهٔ یکسان باشد.
   `wcdn-status: Hit` بعد از قانون Bypass و purge نباید ادامه یابد؛ نام وضعیت
   bypass در پنل‌های مختلف متفاوت است.

   ```bash
   curl -sS -D /tmp/hawatch-robots.headers https://hawatch.ir/robots.txt -o /tmp/hawatch-robots.txt
   cat /tmp/hawatch-robots.headers
   wc -c /tmp/hawatch-robots.txt
   sha256sum /tmp/hawatch-robots.txt
   curl -sS -A Google-InspectionTool -D /tmp/hawatch-robots-google.headers https://hawatch.ir/robots.txt -o /tmp/hawatch-robots-google.txt
   cat /tmp/hawatch-robots-google.headers
   sha256sum /tmp/hawatch-robots-google.txt
   ```

اگر اختلاف ادامه داشت، نام CDN، تنظیم rule و اولویتش، فهرست IP/port originها،
و خروجی دو GET بالا را بدهید؛ token، cookie و credential ارسال نکنید. برای رویداد
مشخص، گزارش درخواست‌های `/robots.txt` حوالی همان زمان با timezone، HTTP status،
حجم پاسخ، edge ID، cache hit/miss و origin انتخاب‌شده لازم است. نام دقیق منوها
بدون دسترسی به پنل یا دانستن سرویس قابل تأیید نیست.

### شواهد بررسی ۲ اکتبر ۲۰۲۶، پیش از این انتشار

- سرور `202.133.89.120` یک API با یک Gunicorn worker داشت؛ checkout production
  روی `dea1176` بود و Nginx فعال همان proxy فوق را داشت، بدون cache داخلی.
- GET مستقیم gateway و API، با تکرار، ۷۰۱ بایت با SHA-256
  `013e92fff35f964d1f7ecd992afb160bc0069cb6505a40343e3df7c0a766c507` دادند.
- لاگ origin در ۱۸:۰۱:۰۵ تهران (۱۴:۳۱:۰۵ UTC) پاسخ ۲۰۰/۷۰۱ برای robots ثبت کرد؛
  در بازهٔ ۱۷:۵۵ تا ۱۸:۱۰ تهران، robots دیگری روی این API/gateway ثبت نشد.
  بنابراین دانلود گزارش‌شدهٔ ۱۸:۰۴ به این origin نرسیده است؛ منشأ دقیقِ نسخهٔ
  ۹۷بایتی بدون لاگ CDN و تاریخچهٔ originهای پنل قطعی نیست.
- لبه‌های WCDN شمارهٔ `9112545` (NL) و `10382347` (AU) هنگام بررسی همین نسخهٔ
  ۷۰۱بایتی را می‌دادند. تبدیل Miss به Hit با همان request ID ثابت کرد پاسخ
  robots واقعاً در CDN با سیاست SMART cache می‌شد و Cache-Control نداشت.
- محتمل‌ترین منشأ تفاوت تاریخی، ورودی قدیمی در یک edge/cache variant است؛
  originهای اضافیِ تنظیم‌شده در پنل را بدون دسترسی به پنل نمی‌توان رد کرد.
- کش داخلی گوگل جدا از CDN است و معمولاً تا ۲۴ ساعت نگهداری می‌شود؛ پاک‌سازی
  CDN الزاماً فوراً robots ذخیره‌شدهٔ گوگل را تغییر نمی‌دهد.
  [مرجع رسمی کش robots گوگل](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec#caching).
- فقط خواندن وضعیت و درخواست GET روی production انجام شد؛ deploy، restart،
  تغییر تنظیمات سرور و purge توسط این بررسی انجام نشده است.


تست اصلاح: ۴۱ آزمون Django شامل Allowهای عمومی، مسدودماندن API خصوصی،
یکسان‌بودن پاسخ user-agentها و تغییر هدر نسخه با تغییر متن موفق شدند.
`nginx -t` روی پیکربندی production موفق بود. تست عملی محلی با مبدأ کنترل‌شده
که عمداً `public, max-age=3600` می‌داد، در ۸ حالت (URL معمولی/query، سه
user-agent و خطای 503 مبدأ) فقط یک Cache-Control منع کش و Expires صفر داد؛
متن پاسخ بدون تغییر عبور کرد. مبدأ تست و کانتینر موقت پس از بررسی متوقف شدند.
