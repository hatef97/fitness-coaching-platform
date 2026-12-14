"""Build the offline academic candidate from actual, public evidence only."""
import base64
from datetime import datetime, timezone
import hashlib
from html import escape
import json
import re
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
from phase2_report_diagrams import architecture, domain_erd, lifecycle


ROOT = Path(__file__).resolve().parents[1]
INPUTS = {}


def read(path):
    source = ROOT / path
    if not source.resolve().is_relative_to(ROOT) or '.local' in source.parts:
        raise ValueError('Public repository input required')
    value = source.read_bytes()
    INPUTS[path] = hashlib.sha256(value).hexdigest()
    return value


def record(path):
    return json.loads(read(path))


def p(text):
    return '<p>' + mixed_text(text) + '</p>'


def mixed_text(text):
    # Isolate Latin identifiers without changing their selectable/copyable text.
    chunks = re.split(r'([A-Za-z][A-Za-z0-9_./:+?=\-]*(?:[ \t]+[A-Za-z0-9_./:+?=\-]+)*)', str(text))
    return ''.join('<bdi dir="ltr">'+escape(value)+'</bdi>' if i % 2 else escape(value)
                   for i, value in enumerate(chunks))


def code(text):
    return '<code dir="ltr">' + escape(str(text)) + '</code>'


def pre(text):
    return '<pre dir="ltr">' + escape(text) + '</pre>'


def table(headers, rows):
    return '<div class="table-scroll"><table><thead><tr>' + ''.join('<th scope="col">' + escape(h) + '</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + mixed_text(cell) + '</td>' for cell in row) + '</tr>' for row in rows) + '</tbody></table></div>'


def section(identifier, title, body):
    return '<section id="' + identifier + '"><h2>' + escape(title) + '</h2>' + body + '</section>'



def screenshot(path, caption, width, height, start=0, extent=None):
    data = base64.b64encode(read(path)).decode('ascii')
    extent = height if extent is None else extent
    return f'<figure class="screenshot {"phone" if width < 500 else "desktop"}"><svg role="img" aria-label="{escape(caption)}" viewBox="0 {start} {width} {extent}" xmlns="http://www.w3.org/2000/svg"><image width="{width}" height="{height}" href="data:image/png;base64,{data}"/></svg><figcaption>{escape(caption)}<br><small>تصویر واقعی؛ قابِ نمایش از اصل تصویر، بدون بازسازی یا تغییر پیکسل‌ها. منبع: <bdi class="source-full">{escape(path)}</bdi><bdi class="source-short">{escape(Path(path).name)}</bdi></small></figcaption></figure>'


def main():
    baseline = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    ledger = record('docs/verification/p2-024/acceptance-case-index.json')
    if ledger['closure']['total_passed'] != 95 or len(ledger['rows']) != 98:
        raise ValueError('Reviewed acceptance source differs')
    for number in (96, 97, 98):
        if ledger['rows'][number - 1]['status'].startswith('Passed'):
            raise ValueError('Human/final/release gate cannot be inferred')
    counts = []
    for file, expected, title in [('cumulative-backend-apps.xml', 899, 'آزمون‌های برنامهٔ Django با PostgreSQL، Redis و SILO واقعی'), ('cumulative-host.xml', 158, 'آزمون‌های ابزارها و پیکربندی میزبان Windows')]:
        suite = ET.fromstring(read('docs/verification/p2-023/' + file))
        cases = list(suite.iter('testcase'))
        if len(cases) != expected or any(case.find(tag) is not None for case in cases for tag in ('failure', 'error', 'skipped')):
            raise ValueError('Actual executed cumulative test source differs')
        counts.append((title, expected, 'موفق؛ اجرای واقعی P2-023'))
    for file, expected, title in [('corrected-phase2-browser.report.json', 20, 'مرورگر یکپارچهٔ فاز دوم، محیط جداگانهٔ 8089'), ('final-phase1-browser.report.json', 23, 'رگرسیون واقعی احراز هویت و رابط فاز اول'), ('../p2-024/primary-cumulative-phone-journey-green.report.json', 1, 'مسیر کامل اصلی فاز دوم با ورود واقعی OTP، پورت 8087')]:
        stats = record('docs/verification/p2-023/' + file)['stats']
        if stats['expected'] != expected or stats['unexpected'] or stats['skipped']:
            raise ValueError('Browser result is not a complete pass')
        counts.append((title, expected, 'موفق؛ بدون شکست یا skip'))
    for file in ['final-delivery-host-tests.json', 'final-frontend-typecheck.json', 'primary-cumulative-phone-journey-green.json']:
        if record('docs/verification/p2-024/' + file)['exit_code']:
            raise ValueError('Current delivery verification failed')
    counts.extend([('آزمون واحد frontend', 89, 'موفق؛ اجرای اصلاح‌شدهٔ P2-023'), ('آزمون هدفمند نهایی ابزارهای تحویل', 12, 'موفق؛ P2-024، با هم‌پوشانی با مجموعه‌های قبلی'), ('TypeScript و build تولیدی Linux', 'موفق', 'receipt واقعی؛ backend و frontend runtime نیز ساخته شدند')])
    runtime = record('docs/verification/p2-024/current-runtime-and-openapi.json')
    schema = record('docs/verification/p2-024/current-schema-catalog.json')
    for path in ['docs/specifications/phase-2-srs-delivered.md', 'docs/architecture/phase-2-delivered-architecture.md', 'docs/database/phase-2-physical-erd.md', 'docs/api/phase-2-delivered-contract.md', 'docs/api/phase-2-openapi.json', 'docs/demo/phase-2-professor-demonstration.md', 'docs/setup/phase-2-backup-operations.md', 'docs/setup/phase-2-restore-operations.md', 'docs/verification/p2-022/README.md', 'docs/verification/p2-023/README.md', 'docs/verification/p2-024/README.md', 'docs/verification/p2-024/spec-review.md', 'docs/verification/p2-024/standards-review.md', 'docs/adr/0009-cp2-01-academic-operational-boundaries.md', 'docs/adr/0010-proposed-silo-academic-storage.md', '.scratch/phase-2/coverage.md']:
        read(path)
    font = base64.b64encode(read('frontend/public/fonts/Vazirmatn.woff2')).decode('ascii')
    font_license = '\n'.join(line.rstrip() for line in read('frontend/public/fonts/OFL.txt').decode('utf-8').splitlines())
    for path in ['backend/apps/engagements/models.py', 'backend/apps/engagements/policy.py', 'backend/apps/engagements/transitions.py', 'backend/apps/engagements/services.py', 'GLOSSARY.md', 'docs/PROJECT_RULES.md']:
        read(path)
    timestamp = datetime.now(timezone.utc).isoformat()
    blocks = ['''<header class="cover"><p class="eyebrow">هم‌قدم · پروژهٔ دانشگاهی · تحویل تجمعی فاز دوم</p><h1>پلتفرم مربیگری<br>تناسب اندام</h1><p class="lead">از انتخاب مربی تا همکاری، پرداخت نمایشی و مدیریت خصوصی ارزیابی</p><p class="version" dir="ltr">v0.2.0-candidate · Phase 2</p><div class="notice"><strong>نسخهٔ آمادهٔ بازبینی مالک؛ انتشار نهایی انجام نشده است.</strong><p>۹۵ مجموعهٔ پذیرش فنی و مستندی تأیید شده‌اند. سه دروازهٔ بازبینی گزارش، تطبیق نهایی و مجوز انتشار باز هستند. تأیید استاد یا پایان قطعی فاز دوم ادعا نمی‌شود.</p></div><p>داده‌ها، حساب‌ها و فایل‌های نمایش کاملاً مصنوعی‌اند؛ این سامانهٔ محلی جایگزین توصیهٔ پزشکی یا محصول تجاری نیست.</p></header>''']
    titles = [('overview','هدف و دامنه'), ('features','قابلیت‌ها و نقش‌ها'), ('journeys','مسیرهای واقعی کاربر'), ('architecture','معماری و مرزهای امنیت'), ('api','API'), ('database','پایگاه داده و مدل دامنه'), ('lifecycle','چرخهٔ همکاری و مالی'), ('privacy','رضایت، فایل و چرخهٔ داده'), ('verification','شواهد واقعی آزمون و بازبینی'), ('setup','نصب و اجرای استاد'), ('demo','سناریوی نمایش'), ('operations','پشتیبان‌گیری و بازیابی'), ('acceptance','تطبیق ۹۸ مجموعهٔ پذیرش'), ('limits','محدودیت‌ها و مراحل بعد'), ('provenance','هویت منابع و مجوزها')]
    blocks[0] = blocks[0].replace('</header>', '<dl class="academic-meta"><dt>مقطع و پروژه</dt><dd>کارشناسی مهندسی نرم‌افزار · پلتفرم مربیگری تناسب اندام</dd><dt>اطلاعات جلدِ تأییدنشده</dt><dd>نام دانشجو، نام استاد، دانشگاه، دانشکده/گروه و نیمسال تحصیلی در مستندات مرجع موجود ثبت و تأیید نشده‌اند.</dd></dl><p class="metadata-note">نام یا نیمسال حدس زده نشده است. سال ۱۴۰۵ در جدول زمان‌بندی مرجع آمده، اما به‌تنهایی تعیین‌کنندهٔ نیمسال نیست.</p></header>')
    blocks.append('<nav aria-label="فهرست گزارش"><h2>راهنمای مطالعه</h2>' + ''.join('<a href="#' + identifier + '"><bdi>' + str(index+1) + '</bdi> · ' + escape(title) + '</a>' for index, (identifier, title) in enumerate(titles)) + '</nav>')
    blocks.append(section('overview','هدف و دامنه',p('هدف این تحویل دانشگاهی، محصول محلیِ قابل‌نصب با frontend و backend واقعی، تجربهٔ فارسی راست‌به‌چپ، کد قابل نگهداری و شواهد قابل بازتولید است. فاز اول و retrospective آن حفظ شده‌اند؛ آخرین انتشار پایدار v0.1.3 است. این گزارش فاز دوم را به‌صورت تجمعی توضیح می‌دهد و برای فهم آن نیازی به گفت‌وگوی توسعه نیست.') + p('قرارداد شامل ۷۴ نیازمندی کارکردی، ۱۶ نیازمندی غیرکارکردی و امنیتی، ۸ نیازمندی تحویل، ۹۸ مجموعهٔ پذیرش، ۷۲ داستان کاربر، ۱۷ تصمیم Q01–Q17 و ۲۸ تیکت با ۳۱ یال وابستگی است. CP2-01 v0.2.1 و اصلاحات C07 سازوکارهای عملیاتی را برای نمایش دانشگاهی ساده کرده‌اند؛ رفتار محصول، صحت مالی و محرمانگی پایه حفظ شده است.') + p('فقط مربیگری آنلاین تمرینی و تغذیه‌ای در دامنه است. تحویل واقعی برنامه و اصلاحات، آزادسازی وجه برای مربی، تسویه و کمیسیون، بررسی مدارک، چت و امتیازدهی متعلق به فاز سوم‌اند؛ استقرار نهایی و دفاع نهایی در فاز چهارم‌اند. نقشه، فروش مکمل، خدمت حضوری، سبد خرید، اشتراک، تمدید خودکار و پرداخت واقعی اضافه نشده‌اند.')))
    blocks.append(section('features','قابلیت‌ها و نقش‌ها',table(['نقش','قابلیت تحویل‌شده','مرز دسترسی'],[
        ('مهمان','فهرست مربیان مجاز، معرفی و بسته‌های واقعی','شماره/ایمیل خصوصی، سابقه یا رتبهٔ ساختگی نمایش داده نمی‌شود'),
        ('ورزشکار','درخواست، ارزیابی و رضایت، پرداخت Mock، لغو، تاریخچه، مدیریت فایل/حذف','مالکیت، سن اعلامی ۱۸+، وضعیت، مهلت و رضایت روی backend کنترل می‌شوند'),
        ('مربی','پروفایل حرفه‌ای و بسته‌های خودش، ظرفیت، پاسخ و همکاری‌های مجاز','فقط ارزیابی اولیهٔ لازم پیش از پذیرش؛ حساس فقط با همکاری فعال و رضایت جاری'),
        ('Administrator','ورود مستقل امن و مشاهدهٔ صریحاً مجاز اطلاعات تجاری/مالی/ممیزی','بدون دسترسی پزشکی، تغییر دلخواه وضعیت، ویرایش ledger یا refund اختیاری'),
        ('اپراتور محلی','صلاحیت‌دهی صریح حساب مصنوعی و نگهداری کنترل‌شده','ثبت‌نام خودکار مربی را تأیید نمی‌کند؛ دسترسی زیرساختی با مجوز برنامه متفاوت است')]) + p('صفحات اصلی: /coaches، معرفی مربی، درخواست بسته، /athlete/engagements، /coach/engagements، جزئیات همکاری، /coach/professional-profile، /coach/packages و /coach/capacity. صفحات ورود، تکمیل پروفایل، داشبورد و /admin/ فاز اول باقی‌اند. رابط از دادهٔ واقعی backend با وضعیت بارگذاری، خالی، خطا، عدم مجوز و عملیات pending استفاده می‌کند.')))
    shots='docs/verification/p2-024/screenshots/'
    primary=shots+'primary-1796325810050/'
    body=screenshot(shots+'public-current/profile-and-package.png','معرفی واقعی مربی مصنوعی، منشأ صلاحیت و بستهٔ قابل انتخاب؛ بدون افشای اطلاعات تماس',1280,1273)
    management=screenshot(primary+'coach-real-package-management.png','مدیریت بستهٔ مالک؛ پیام ذخیرهٔ واقعی و بستهٔ ثبت‌شده در پایین صفحه',1280,1706,1050,656)
    body+='<div class="screenshot-pair">'+screenshot(primary+'initial-commercial-consent-mobile.png','شرایط تجاری و ارزیابی اولیهٔ همان همکاری در نمایش موبایل',390,3543,0,950)
    body+=screenshot(primary+'initial-commercial-consent-mobile.png','رضایت صریح به اشتراک ارزیابی با گیرندهٔ مشخص؛ پایان فرم واقعی',390,3543,2760,783)+'</div>'
    body+=screenshot(primary+'coach-real-initial-review-and-invoice.png','مربی درخواست پذیرفته‌شده، شرایط ثابت و صورتحساب را مشاهده می‌کند',1280,2288,0,1250)
    body+='<div class="landscape-pair">'+management+screenshot(primary+'coach-current-consented-assessment.png','فقط اطلاعات و فایل نسخهٔ فعلیِ صریحاً به‌اشتراک‌گذاشته‌شده نزد مربی',1280,2657,1650,1007)+'</div>'
    body+='<div class="screenshot-pair">'+screenshot(primary+'real-encrypted-private-file-and-consent-mobile.png','بخش پایانی مدیریت واقعی فایل خصوصی؛ نسخهٔ مشترک و سهمیهٔ نگهداری‌شده',390,9777,8750,1027)
    body+=screenshot(primary+'real-terminal-history-and-confirmed-refund-mobile.png','تاریخچهٔ مالی واقعیِ همکاری بسته‌شده؛ ثبت تعهد با بازپرداخت تأییدشده تفاوت دارد',390,5532,900,1250)+'</div>'
    blocks.append(section('journeys','مسیرهای واقعی کاربر',p('این تصاویر از Django و Next.js در حال اجرا گرفته شده‌اند؛ mockup نیستند. مسیر اصلی با دو مرورگر مستقل و ورود واقعی OTP، انتخاب بسته، درخواست، پذیرش، پرداخت تأییدشده، بارگذاری و دریافت فایل SILO، پس‌گرفتن رضایت، رد لینک قبلی با همان session معتبر، حذف فیزیکی و refund تأییدشده اجرا شده است. برای خواناییِ چاپ، قاب‌هایی از اصل تصویر نمایش داده می‌شود و اصل PNG داخل همین HTML تعبیه شده است. تمام متن ارزیابی و فایل‌ها مصنوعی‌اند.')+'<div class="screenshot-gallery">'+body+'</div>'))
    blocks.append(section('architecture','معماری و مرزهای امنیت',architecture() + p('Django/DRF و Next.js/TypeScript در Modular Monolith حفظ شده‌اند. coaching، engagements، assessments و finance چهار app افزوده‌اند. PostgreSQL منبع پایدار حقیقت است؛ Redis برای محدودیت سوءاستفاده استفاده می‌شود. کلیدها فایل محلی جداگانه‌اند؛ microservice، سامانهٔ احراز هویت دوم، Celery و journal مستقل پیچیده ساخته نشده‌اند.') + p('رابط حافظه‌ای JWT، refresh cookie با HttpOnly، CSRF، ابطال session، حفاظت cross-tab و پاسخ ناهمگام قدیمی و ورود مستقل Administrator حفظ شده‌اند. اصلاح P2-023 مانع بازیابی خودکار session از پاسخ دیررس login پس از اعلام logout در تب دیگر می‌شود. دسترسی شناسه‌ای مستقیم از کنترل نقش/مالکیت/وضعیت/رضایت عبور نمی‌کند. اپراتور زیرساخت همچنان مورد اعتماد است؛ ناتوانی رمزنگاری‌شدهٔ او ادعا نمی‌شود.')))
    api_body = p('API واقعی زیر /api/v1/ و همان shared origin است. schema تولیدشدهٔ این نسخه ۴۶ path دارد: docs/api/phase-2-openapi.json. برای ارزیابی محلی، http://localhost:8087/api/docs/ و /api/schema/?format=json در حالت nonproduction قابل مشاهده‌اند؛ production مرز مستندات امن Administrator را حفظ می‌کند. قرارداد جزئیات request/response در docs/api/phase-2-delivered-contract.md و schema است.')
    api_body += table(['Method و مسیر زیر /api/v1/','کارکرد و مجوز'],[
        ('GET coaches/ و coaches/{id}/','خواندن عمومی مربی مجاز و بسته؛ بدون اطلاعات تماس خصوصی'),
        ('GET/PATCH coach/professional-profile/، GET/POST coach/packages/','فقط مربی مالک؛ تغییر بسته با revision و snapshotهای قبلی ثابت'),
        ('GET/PATCH coach/capacity/','فقط مربی مالک؛ کمتر از occupancy فعلی رد می‌شود'),
        ('GET/POST athlete/engagements/ و GET coach/engagements/','فقط نقش/مالک مجاز؛ ارسال با ارزیابی اولیه، package و consent'),
        ('POST engagements/{id}/accept|reject|withdraw|cancel/','عملیات صریح حالت؛ مجوز، revision، deadline و idempotency'),
        ('POST engagements/{id}/payment-attempts/ و payment-attempts/{id}/verify/','Mock و backend verification؛ بدون امکان ساخت effect ledger دلخواه'),
        ('GET engagements/{id}/financial-history/ و refunds/','تاریخچهٔ تجاری مجاز؛ وضعیت pending با confirmed متفاوت'),
        ('PUT assessment/{kind}/draft/ و POST assessment/{kind}/share/ در engagement','پیش‌نویس مالک و رضایت نسخهٔ فعلی؛ کنترل state/retention'),
        ('POST engagements/{id}/assessment-files/ و POST assessment-files/{id}/access-grant/','آپلود اعتبارسنجی‌شده و قابلیت خواندن کوتاه‌عمر پس از مجوز'),
        ('GET/HEAD assessment-files/{id}/content/ و DELETE assessment-files/{id}/','لینک امضاشدهٔ برنامه به‌علاوهٔ session/مجوز جاری؛ حذف با وضعیت واقعی')])
    api_body += p('در جدول برای کوتاهی بخشی از prefix یا شاخه‌های موازی جمع شده‌اند؛ route کامل هر عملیات در schema است. Bearer access token فقط در حافظه و refresh در cookie محدود HttpOnly نگهداری می‌شود. تغییرات browser به CSRF و commandهای دامنه به UUID Idempotency-Key و revision لازم وابسته‌اند. نمونهٔ credential/token زنده در گزارش وجود ندارد. پاسخ‌های 400validation،401authentication،403permission/consent،404foreign/missing،409state/revision،410retention،413size،429quota و503unavailable/readiness معنی متفاوت دارند؛ retry کور برای mutation انجام نمی‌شود. وضعیت امانی، refund و حذف فقط backend-authoritative است؛ Admin/operation generic CRUD برای تغییرشان ارائه نشده است.')
    blocks.append(section('api','رابط API و ارزیابی backend',api_body))
    names=sorted({row['table'] for row in schema['columns']})
    inventory=[]
    for name in names:
        count=sum(row['table']==name for row in schema['columns'])
        added=name.startswith(('coaching_','engagements_','assessments_','finance_'))
        inventory.append((name,count,'فاز دوم' if added else 'حفظ‌شده از فاز اول'))
    blocks.append(section('database','پایگاه داده و مدل دامنه',p('کاتالوگ واقعی فقط با SELECT خوانده شده است: ۳۲ جدول، ۳۰۵ ستون، ۲۰۶ constraint، ۱۵۰ index و ۳۰ trigger غیرداخلی. ۱۸ جدول قبلی حفظ و ۱۴ جدول افزوده شده‌اند؛ از نظر مسئولیت، ۱۴ دامنه‌ای، ۹ پشتیبان امنیت و ۹ framework هستند. این شمارش، حداقل دانشگاهی یا تأیید استاد نیست. سند phase-2-physical-erd.md هر ستون، کلید، رابطه، constraint، index و trigger مشاهده‌شده را با منبع ثبت می‌کند.')+domain_erd(schema)+'<div class="inventory">'+table(['جدول واقعی','تعداد ستون','منشأ'],inventory)+'</div>'+p('migrationها افزایشی و با نقش migration اجرا می‌شوند؛ web role مالک schema یا مجاز به ویرایش ledger نیست. constraint یکتایی tuple باز، کنترل ظرفیت، guardهای SQL و تراکنش PostgreSQL در کنار command gate از هم‌زمانی ناسازگار جلوگیری می‌کنند. محتوای پزشکی در ستون‌های JSONB رمز‌شده است، نه در audit/ledger تغییرناپذیر.')))
    blocks.append(section('lifecycle','چرخهٔ همکاری و صحت مالی',lifecycle()+table(['قاعده','رفتار قابل مشاهده'],[
        ('ظرفیت و تکرار','فقط یک همکاری باز به‌ازای ورزشکار+مربی+نوع خدمت؛ پذیرفتهٔ بی‌پرداخت و فعال ظرفیت می‌گیرند؛ درخواست منتظر پاسخ رزرو ندارد'),
        ('مهلت','۷۲ ساعت پاسخ و ۴۸ ساعت تأیید پرداخت؛ در برابری دقیق مهلت مجوز منقضی است؛ تأخیر worker آن را تمدید نمی‌کند'),
        ('شروع و پایان','شروع پس از تأیید backend؛ روز دقیقاً۲۴ساعت؛ پایان بدون برنامهٔ واقعی ناموفق و تمام‌مبلغ قابل refund؛ وضعیت بسته باز نمی‌شود'),
        ('ارز و snapshot','ذخیرهٔ integer IRR؛ ورودی/نمایش تومان صحیح ×۱۰؛ صورتحساب برابر قیمت snapshot؛ ویرایش بسته قرارداد قبلی را عوض نمی‌کند'),
        ('پرداخت نامعلوم/دیررس','pending-verification بدون تلاش جدید؛ نتیجهٔ قطعی هویت/مبلغ/ارز/صورتحساب بررسی می‌شود؛ پرداخت دیررس همکاری بسته را فعال نمی‌کند'),
        ('تکرار و race','ترتیب تراکنش‌های backend معتبر است؛ callback تکراری اثر دوباره ندارد؛ پرداخت اضافیِ واقعاً تأییدشده ثبت و مسترد می‌شود'),
        ('refund و escrow','تعهد پایدار تا تأیید واقعی Mock pending است؛ بستن، ابطال دسترسی و آزادسازی ظرفیت منتظر refund نمی‌ماند؛ وجه برای مربی آزاد نمی‌شود')]) + p('Mock Payment Adapter یک سرویس محلی با state مستقلِ commit‌شده در PostgreSQL است؛ پول واقعی جابه‌جا نمی‌شود. finance_ledgerposting دارای guard تغییرناپذیری در سطح پایگاه داده است. تغییر UI/Admin به‌تنهایی معیار immutability نیست؛ آزمون نقش runtime، constraint و concurrency در شواهد فاز ثبت شده‌اند.')))
    blocks.append(section('privacy','رضایت، فایل و چرخهٔ داده',p('ارزیابی اولیه شامل سن اعلامی، قد/وزن، هدف و تجربه و فیلدهای متناسب با خدمت است؛ جنسیت، ترجیحات غذا و بودجه اختیاری‌اند. آسیب، محدودیت پزشکی، آلرژی و ضمیمهٔ حساس اختیاری و متناسب‌اند. نبودن آن‌ها پرداخت یا activation را متوقف نمی‌کند. مشارکت فقط برای سن اعلامی۱۸+ است؛ هویت یا سن رسمی تأیید نشده و حساب‌های فاز اول حذف نمی‌شوند.')+p('پیش‌نویس خصوصی است. پس از درخواست تا activation ارزیابی اولیه ثابت می‌ماند؛ اصلاح آن نیازمند انصراف/لغو و درخواست جدید است. حذف تک‌فیلد اختیاری INITIAL تنها پس از activation یا بسته‌شدن مجاز است؛ حذف کل بخش با تأیید پیامدها همچنان ممکن است. در همکاری فعال، نسخهٔ تازه فقط با رضایت تازه برای گیرنده و هدف مشخص مشترک می‌شود؛ نسخهٔ قبلی/فایل وابسته دیگر به مربی نشان داده نمی‌شود. انتقال خودکار بین همکاری‌ها وجود ندارد.')+p('پس‌گرفتن رضایت حساس فوراً دسترسی آن بخش و لینک‌های پیشین را برای درخواست جدید قطع می‌کند و همکاری ادامه دارد. پس‌گرفتن رضایت اولیهٔ ضروری همکاری را با آزادسازی ظرفیت و refund کامل می‌بندد. پس‌گرفتن رضایت با حذف محتوا متفاوت است. در پایان همکاری، دسترسی مربی فوراً تمام می‌شود؛ مالک تا۳۰روز محتوا را می‌بیند/حذف می‌کند و پس از آن حذف خودکار اعمال می‌شود.')+p('فقط JPEG، PNG و PDF؛ Magic Bytes و محتوای واقعی، پردازش امن تصویر و حذف EXIF، حداکثر۱۰MiB برای هر فایل،۱۰ فایل نگهداری‌شده و۵۰MiB مجموع. رزرو سهمیه اتمی است و تا تأیید cleanup آزاد نمی‌شود. spool موقت پیش از auth در tmpfs با حدود سخت مجاز است؛ پردازش/نوشتن محافظت‌شده پس از احراز هویت، CSRF و مجوز انجام می‌شود.')+p('فایل رمز‌شده در bucket خصوصی است. لینک کوتاه‌عمرِ امضاشده متعلق به برنامه است، نه URL مستقیم MinIO/SILO. هر درخواست جدید، حتی با لینک پیشین، مجوز فعلی را بررسی می‌کند. پاسخ ازپیش‌مجاز ممکن است پس از ابطال تمام شود؛ بایت ارسال‌شده یا نسخهٔ دانلودشده از دستگاه گیرنده پس‌گرفتنی نیست. حذف تا مشاهدهٔ واقعی نبودن همهٔ نسخه‌های تحت کنترل برنامه، pending می‌ماند؛ خطا با تعهد پایدار و retry آشکار است.')))
    verification_recipe = p('برای بازتولید، فقط targetهای synthetic مجزا را آماده کنید؛ نتایج جدید باید در evidence تازه ثبت شوند. اجرای cumulative در 2026-12-03 روی baseline5e8122fd24a3f8f27282d4d0df48d76aab70f390 به‌علاوهٔ اصلاح frontend ثبت شد و در commit3de1347bd3cb4456346102cbce83d85496ccc3a2 تثبیت شد. backend در P2-024 فقط metadata OpenAPI عوض کرد؛ آزمون هدفمند و build فعلی این تفاوت را پوشش می‌دهند.')
    verification_recipe += pre("# From repository root; after locked installs and private SILO setup above.\nnode scripts/prepare-database-tests.mjs\n$env:FCP_STORAGE_STATE_DIR=(Resolve-Path '.local/phase2-test').Path\n$FcpEvidence=Join-Path (Get-Location) ('.local/phase2-test/verification-'+(Get-Date -Format 'yyyyMMdd-HHmmss'))\nNew-Item -ItemType Directory -Path $FcpEvidence\n$env:FCP_PHASE2_EVIDENCE_DIR=$FcpEvidence\n$FcpTestArgs=@('-f','infra/compose.test.yaml','-f','infra/compose.p1003-test.yaml','-f','infra/compose.p1004-test.yaml','-f','infra/compose.phase2-core-test.yaml','-f','infra/compose.phase2-storage-tests.yaml','-f','infra/compose.phase2-maintenance-tests.yaml')\ndocker compose @FcpTestArgs config --quiet\ndocker compose @FcpTestArgs up -d postgres_test redis_test mailpit_test\n# Wait for healthy; serialize against any other pytest using the same target.\ndocker compose @FcpTestArgs run --rm --no-deps test_runner pytest apps --tb=short -q -o cache_dir=/tmp/pytest-cache --junitxml=/evidence/backend.xml\nbackend/.venv/Scripts/python.exe -m pytest backend/tests --tb=short -q\nPush-Location frontend\nnpm.cmd test\nnpm.cmd run typecheck\nnpm.cmd run build\nPop-Location")
    verification_recipe += p('انتظار، exit صفر و شمار واقعی runner است؛ پس از افزودن تست تحویل، تعداد میزبان ممکن است بیشتر شود. receiptهای دقیق در docs/verification/p2-023/: cumulative-backend-apps.json و .xml برای899، cumulative-host.json برای158، corrected-frontend-unit.json برای89، corrected-frontend-typecheck.json و corrected-ui-production-build.json برای type/build هستند. این محیط PostgreSQL، Redis، Mailpit تست و SILO واقعی دارد؛ SQLite و mock storage جایگزین نیست. source و hashes در final-source-manifest.json همان پوشه ثبت‌اند.')
    verification_recipe += pre("# Phase1 current phone-browser regression; prepared guarded8087, available real quotas.\n$env:FCP_PHONE_DEMO_E2E='1'\n$env:FCP_BASE_URL='http://localhost:8087'\n$env:FCP_SCREENSHOT_DIRECTORY='../.local/phase2-test/fresh-phase1-screenshots'\n$env:PLAYWRIGHT_JSON_OUTPUT_NAME='../.local/phase2-test/fresh-phase1-browser.json'\nPush-Location frontend\nnode node_modules/@playwright/test/cli.js test 'any-demo-phone.spec.ts|auth-navigation.spec.ts|public-session-coordination.spec.ts|phone-demo-surfaces.spec.ts|phone-demo-entry-continuity.spec.ts' --workers=1\nPop-Location")
    verification_recipe += p('مرجع23/23 در docs/verification/p2-023/final-phase1-browser.json و .report.json با آغاز2026-12-03T18:07:33Z است. مرجع20/20 در corrected-phase2-browser.json و .report.json همان پوشه با آغاز17:56:28Z است. برای مجموعهٔ مکمل، ابتدا recipe کامل docs/setup/phase-2-admin-browser.md را برای target8089، migration و fixture تازه اجرا کنید؛ --admin-proof نام fixture خصوصی می‌دهد. FCP_PHASE2_BROWSER_FIXTURE و FCP_PHASE2_ADMIN_FIXTURE را به همان فایل و FCP_BASE_URL را به http://localhost:8089 تعیین کنید؛ در frontend فرمان node node_modules/@playwright/test/cli.js test "phase2-.*spec.ts" --workers=1 اجرا می‌شود. worker8089 را در پنجرهٔ کنترل‌شدهٔ تست موقتاً متوقف و در finally به وضعیت قبلی بازگردانید؛ چند تست pending را پیش از worker می‌سنجند. OTP flag این target خاموش است؛ fixture/token چاپ نشود. مسیر اصلی1/1 با OTP واقعی در docs/verification/p2-024/primary-cumulative-phone-journey-green.json از19:23:28Z تا19:23:49Z ثبت است. receiptهای021/022 مرز عملیاتی حذف/restore را جداگانه مشخص می‌کنند.')
    blocks.append(section('verification','شواهد واقعی آزمون و بازبینی',table(['مرز آزمون','تعداد/نتیجه','زمینه'],counts)+verification_recipe+p('اعداد مجموعه‌های هم‌پوشان جمع نمی‌شوند. ۸۹۹ تست backend با PostgreSQL/Redis/SILO واقعی و migration تازه، ۱۲ هشدار موجود JUnit record_property و بدون شکست/skip ثبت شدند. ۸۹ unit frontend و build/typecheck اصلاح‌شده پاس شدند. مسیر اصلیِ فاز دوم با OTP واقعی مکمل۲۰ مسیر browser محیط عملیاتی است، نه جایگزین آن‌ها.')+p('P2-022 پس از اصلاح بازیابی lifecycleهای قدیمی، ۱۹۶ تست هدفمند،۶ آزمون میزبان و۷ regression مرتبط با epoch/deadline/rollback اجرا کرد. restore واقعیِ snapshot تأمین‌مالی‌شده با۱۰ object، دو closure، پنج علت ابطال، حفظ مالکیت مجاز، retry مالی با همان کلید و503 پیش از readiness ثبت شد. checkpoint عملیاتیِ P2-024 با۹ object نیز state مبدأ و تمام Mock را ثابت/هماهنگ نگه داشت. نتایج هدفمند با cumulative هم‌پوشانی دارند.')+p('بازبینی مستقل هر تیکت دو محور Standards و Spec دارد. در P2-024 یک یافتهٔ Medium دربارهٔ بررسی‌نشدن سلامت frontend بازگردانده‌شده اصلاح و دوباره از روی source بررسی شد؛ اجرای واقعی تکراری نیز healthy را ثابت کرد. Spec هیچ یافتهٔ قابل‌اقدامی نداشت. بازبینان مدعی اجرای مستقل تست نبودند. تلاش‌های review که به سقف مصرف provider رسیدند، review موفق محسوب نشده‌اند.')+p('شکست‌ها حفظ شده‌اند: fixture قدیمی صفحهٔ ورود با ناوبری فاز اول ناسازگار بود؛ race واقعی logout در frontend اصلاح شد. یک اجرای گسترده به quota واقعی۳۰ تلاش verification در۱۵دقیقه برخورد؛ بدون reset یا تغییر peer/clock تا آزادشدن طبیعی صبر شد و اجرای نهایی۲۳/۲۳ موفق بود. ساخت بدون network به DNS دانلود قفل‌شده برخورد و ساخت عادی شبکه‌دار موفق شد. شکست اولیهٔ Compose worker و دو assertion آزمایش مسیر اصلی نیز همراه علت و green بعدی باقی‌اند. هیچ شکست قبلی به‌عنوان موفق بازنویسی نشده است.')+p('آزمون دسترسی غیرمجاز/IDOR/CSRF، مرز دقیق مهلت، پذیرش هم‌زمان، پرداخت/لغو، callback تکراری، refund pending، رضایت/نسخه، لینک قدیمی، حذف pending و restore fail-closed در case-index و receiptهای تیکت‌ها نگاشت شده‌اند. آزمون‌های accessibility شامل viewportهای۳۶۰/۷۶۸/۱۴۴۰، بزرگ‌نمایی۲۰۰٪، focus صفحه‌کلید، reduced-motion و کنتراست نمونه‌ای‌اند؛ گواهی جامع دسترس‌پذیری نیستند.')))
    setup=p('Windows PowerShell را در ریشهٔ repository باز کنید. Docker Desktop باید Linux containers و اشتراک workspace داشته باشد. Node، uv/Python3.14 و اینترنت اولیه برای imageها/lockfileها لازم‌اند. runtimeها Python3.14.10 و Node24.22.3 و سرویس‌های PostgreSQL17.12/Redis8.10.3 با Compose قفل شده‌اند. HTML/PDF بدون اینترنت خوانده می‌شود؛ اجرای برنامه به Docker و داده‌های محلی نیاز دارد. روی VM دوگیگابایتی build/testهای سنگین را هم‌زمان اجرا نکنید.')
    setup+=pre('''uv sync --project backend --frozen
Push-Location frontend
npm.cmd ci
npx.cmd playwright install chromium
Pop-Location
node scripts/prepare-local.mjs phone-demo
uv run --project backend --frozen python tests/e2e/prepare-admin-fixture.py --environment phone-demo --with-recovery
$FcpFixtureName = (Get-ChildItem -LiteralPath '.local/phone-demo/admin-output' -Filter '*-fixture.json' | Sort-Object LastWriteTime -Descending | Select-Object -First 1).Name
node scripts/prepare-phase2.mjs phase2-test
node scripts/prepare-phase2-browser.mjs
docker build --target test -t fcp-phase2-backend-test backend
$FcpStorageArgs = @('--env-file', '.local/phase2-test/compose.env', '-f', 'infra/compose.phase2-test.yaml', '-f', 'infra/compose.phase2-storage.yaml')
docker compose @FcpStorageArgs config --quiet
docker compose @FcpStorageArgs up -d postgres_test redis_test
docker compose @FcpStorageArgs run --rm --no-deps silo_init
docker compose @FcpStorageArgs up -d --no-deps silo
docker compose @FcpStorageArgs ps silo
# Continue only when healthy.
docker compose @FcpStorageArgs run --rm --no-deps silo_bootstrap
node scripts/prepare-phone-phase2.mjs''')
    setup+=p('فایل‌ها و کلیدهای موجود را حفظ کنید؛ نبودن کلید initialized مجوز ساخت جایگزین نیست. هر فرمان ناموفق باید بررسی شود. مرحلهٔ fixture Administrator فقط برای نصب تازه است؛ برای resume حساب موجود را بازنشانی نکنید. فایل‌های .local خصوصی‌اند و نباید در Git، گزارش یا ZIP قرار گیرند.')
    setup+=pre('''$FcpPhoneArgs = @('--env-file', '.local/phone-demo/phase2-compose.env', '-f', 'infra/compose.yaml', '-f', 'infra/compose.phone-demo.yaml', '-f', 'infra/compose.admin.yaml', '-f', 'infra/compose.phone-admin.yaml', '-f', 'infra/compose.phase2-phone-demo.yaml')
docker compose @FcpPhoneArgs config --quiet
docker build --target runtime -t fcp-phase2-academic-backend backend
docker build --target runtime -t fcp-phase2-academic-frontend frontend
docker compose @FcpPhoneArgs run --rm --no-deps phone_storage_setup
docker compose @FcpPhoneArgs up -d postgres redis mailpit
docker compose --env-file .local/phone-demo/compose.env -f infra/compose.yaml -f infra/compose.phone-demo.yaml -f infra/compose.migrate.yaml run --rm backend
# New installation only: provision the prepared synthetic Administrator.
$FcpProvisionScript = (Resolve-Path -LiteralPath 'tests/e2e/provision-admin-fixture.py').Path.Replace('\\','/')
docker compose @FcpPhoneArgs run --rm --volume "${FcpProvisionScript}:/checks/provision-admin-fixture.py:ro" operations python /checks/provision-admin-fixture.py $FcpFixtureName
docker compose @FcpPhoneArgs up -d --no-deps backend frontend
docker compose @FcpPhoneArgs up -d --no-deps gateway
docker compose @FcpPhoneArgs up -d --no-deps phone_phase2_worker
docker compose @FcpPhoneArgs ps''')
    setup+=p('http://localhost:8087 را باز کنید. برای resume نصب آماده، فقط چهار فرمان پایانی up/ps کافی است. فقط gateway روی loopback منتشر می‌شود؛ storage عمومی نیست. رمزها/OTP/Admin factor را چاپ نکنید. برای quota429 زمان واقعی را صبر کنید، Redis را پاک نکنید. Compose2.7 گاهی پس از ساخت جزئی container خطای dependency می‌دهد؛ پیش از هر recovery، نام پروژه/service و سلامت سرویس موجود را بررسی کنید، نه حذف volume. نصب تازهٔ SILO روی دو volume جدید با artifact دقیقِ موجود در cache و عملیات استاندارد S3 واقعاً اجرا شده است؛ fresh registry pull یا signature/attestation تأیید نشده است.')
    blocks.append(section('setup','نصب و اجرای استاد',setup))
    blocks.append(section('demo','سناریوی نمایش گام‌به‌گام',table(['گام','عمل استاد/دانشجو','نتیجهٔ مورد انتظار'],[
        ('۱','در مرورگر مربی با شمارهٔ مصنوعی، ثبت‌نام و ورود صریح OTP؛ نام با «مربی مصنوعی» آغاز شود','پروفایل واقعی؛ هنوز صلاحیت عمومی خودکار ندارد'),
        ('۲','اپراتور فقط مربی مصنوعی مشخص را با دستور زیر provision کند','منشأ نمایشی صلاحیت معلوم؛ بدون ادعای بررسی مدرک'),
        ('۳','پروفایل، ظرفیت۲ و بستهٔ تمرینی۳۰روز/۱۰۰۰۰۰تومان/۲اصلاح وعده‌شده بسازد','بستهٔ واقعی عمومی؛ تحویل/اصلاح فعلاً عملیاتی نیست'),
        ('۴','در مرورگر مستقل ورزشکار، از /coaches بسته را برگزیند؛ لینک ورود و OTP واقعی، ارزیابی و consent','درخواست با snapshot تجاری و اولیهٔ ثابت'),
        ('۵','مربی اولیه را ببیند و بپذیرد؛ ورزشکار Mock SUCCESS را انتخاب و backend تأیید کند','invoice و escrow واقعی نمایشی؛ همکاری ACTIVE'),
        ('۶','ارزیابی حساس و PNG مصنوعی را با consent تازه مشترک کند؛ مربی دانلود کند','فقط نسخه و فایل مجاز فعلی قابل خواندن'),
        ('۷','رضایت حساس را پس بگیرد، فایل را حذف و وضعیت cleanup را ببیند','همکاری ادامه دارد؛ لینک قبلی در درخواست تازه رد؛ حذف pending/verified صادقانه'),
        ('۸','همکاری را لغو و summary و تاریخچهٔ refund را پس از worker باز کند','بسته‌شدن فوری و آزادسازی ظرفیت؛ refund فقط پس از تأیید provider کامل'),
        ('۹','logout/reload/login و /admin/login/ مستقل را نشان دهد','حفظ session/role فاز اول و Admin فقط read-only غیرپزشکی')])+pre('''# Select an actual number from private synthetic-phones.json; never a real person.
docker compose @FcpPhoneArgs run --rm --no-deps operations python /probe/provision-phase2-phone-coach.py --phone +989000000165 --confirm-synthetic
# Reproduce the actual automated cumulative journey:
$env:FCP_PHONE_DEMO_E2E='1'
$env:FCP_BASE_URL='http://localhost:8087'
$env:PLAYWRIGHT_NO_COPY_PROMPT='1'
Push-Location frontend
node node_modules/@playwright/test/cli.js test phone-phase2-professor-demo.spec.ts --workers=1
Pop-Location''')+p('عدد نمونه فقط هویت مصنوعی مشاهده‌شده در این نصب است؛ در نصب تازه شمارهٔ مصنوعی منتخب خودش را جایگزین کنید. نمایش OTP مالکیت شماره را ثابت نمی‌کند و SMS ارسال نمی‌شود. history با refresh ممکن است بسته شود؛ پس از تأیید summary دوباره بازش کنید. مسیر تست، پرداخت و storage واقعیِ محلی را استفاده می‌کند و cookie احراز هویت تزریق نمی‌کند. نمایش operational8089 با session مصنوعیِ صریحِ اپراتور جداست و شاهد phone auth محسوب نمی‌شود.')))
    blocks.append(section('operations','پشتیبان‌گیری و بازیابی متناسب با نمایش دانشگاهی',p('ابزارهای عملیاتی فقط target علامت‌گذاری‌شدهٔ phase2-test را می‌پذیرند و به پایگاه phone-demo یا دادهٔ قبلی اشاره نمی‌کنند. worker سبک run_phase2_work deadline، reconciliation، refund، retention و cleanup را با pending work پایدار انجام می‌دهد؛ worker دوم هم‌زمان مجاز نیست. به‌جای زیرساخت enterprise، فرمان محلی و Task Scheduler با راهنمای مستند استفاده می‌شود.')+pre('''$FcpPython='backend/.venv/Scripts/python.exe'
& $FcpPython scripts/phase2-backups.py initialize --state .local/phase2-test --directory .local/phase2-test/checkpoints
& $FcpPython scripts/phase2-backups.py backup --state .local/phase2-test --directory .local/phase2-test/checkpoints --target-environment fcp-p2-restore
& $FcpPython scripts/phase2-backups.py age-out --state .local/phase2-test --directory .local/phase2-test/checkpoints
powershell -NoProfile -File scripts/register-phase2-backup-schedule.ps1 -State .local/phase2-test -Directory .local/phase2-test/checkpoints''')+p('ابتدا محیط عملیاتی جداگانه، roleها، migration، storage و fixtures را طبق docs/setup/phase-2-admin-browser.md و راهنمای backup آماده کنید؛ این فرمان‌ها پس از آن اجرا می‌شوند. initialize مقصد تازه و اختصاصی می‌خواهد؛ روی پوشهٔ نامرتبط یا key گمشده ادامه ندهید. snapshot همهٔ app و ALL-Mock و نسل‌های رمز‌شدهٔ فایل را با هم می‌گیرد؛ archive نیز AES-GCM رمز می‌شود. کلیدها و dump خام در گزارش نیستند.')+p('حداکثر expiry برابر کمینهٔ creation+7days و effective-deletion+7days برای محتوای حذف‌شدهٔ باقی/احتمالاً باقی در backup است. cleanup معلق مهلت را از نو آغاز نمی‌کند؛ backup جدید باید حذف مؤثر را لحاظ کند. retention مؤثر۳۰روز پس از closure است. scheduler محلی روزانه backup و هر دقیقه age-out دارد؛ اجرا و LastTaskResult باید بررسی شود. خاموشی سیستم مانع حذف فیزیکی است و restore artifact منقضی را حتی در آن حالت رد می‌کند.')+p('restore فقط به target تازه و UNREADY انجام می‌شود. app و تمام Mock به checkpoint منتخب برمی‌گردند و فعالیت مصنوعی پس از آن عمداً کنار گذاشته می‌شود؛ حفظ رخدادهای مالی بعد از checkpoint یا بازیابی تجاری ادعا نمی‌شود. manifest سادهٔ current با هویت محیط/checkpoint و HMAC و مشاهدهٔ زنده، closure، eligibility loss، نسخهٔ superseded، consent withdrawal و deletion را اعمال می‌کند؛ state قدیمی چرخهٔ همکاری نیز نباید خصوصی را دوباره باز کند. current state نامعلوم/نامعتبر یا رکورد لازمِ غایب، دسترسی خصوصی را503 نگه می‌دارد. متن پزشکی در manifest/audit ذخیره نمی‌شود. مراحل دقیق و فرمان restore در docs/setup/phase-2-restore-operations.md همراه receiptهای واقعی و محدودیت‌هاست؛ بدون آن preflight فرمانی روی داده اجرا نکنید.')))
    acceptance_rows=[]
    for row in ledger['rows']:
        number=int(row['acceptance'][-3:]);state='پاس فنی P2-023' if number not in (85,89,90,92,93,95,96,97,98) else ('پاس مستندی/نمایش P2-024' if number<96 else {96:'منتظر مالک در P2-026',97:'منتظر تطبیق P2-027 پس از026',98:'منتظر مجوز و checkpoint P2-028'}[number])
        acceptance_rows.append((row['requirement'],row['acceptance'],state,row['final_owner']))
    blocks.append(section('acceptance','تطبیق ۹۸ مجموعهٔ پذیرش',p('نیازمندی‌ها و سناریوهای اصلی در specification/checklist مصوب تغییر نکرده‌اند. case-index جاری هر۹۸ شناسه، سناریوی مصوب، provenance، test node و verifier نهایی را نگه می‌دارد. جدول زیر وضعیت current را خلاصه می‌کند؛ اجرای یک تست به‌تنهایی همهٔ clauses یک AC را پاس نمی‌کند. ۷۲ داستان و ۱۷ تصمیم در coverage و reconciliation به همین منابع متصل‌اند.')+table(['نیازمندی','پذیرش','وضعیت فعلی','مسئول نهایی'],acceptance_rows)+p('P2-001 تا P2-024 کامل‌اند. P2-025 ساخت و اعتبارسنجی این جفت گزارش است؛ پس از آن اجرای خودکار در P2-026 متوقف می‌شود. انسان باید همین HTML/PDF با hash مشخص را بررسی کند. AC096 با تولید فایل یا review کد خودکار پاس نمی‌شود.027 و028 هنوز اجرا نشده‌اند.')))
    blocks.append(section('limits','محدودیت‌ها، قیدهای دانشگاهی و گام بعد',table(['مورد','وضعیت صریح'],[
        ('EXT-01','تفسیر دانشگاهی شمار جدول‌ها با مالک/استاد؛۳۲ جدول مشاهده‌شده هدف مصنوعی یا تأیید استاد نیست'),
        ('EXT-02','زمان‌بندی و تحویل دانشگاهی تحت کنترل مالک؛ deadline جدید اختراع نشده'),
        ('EXT-03','SILO مشتق از MinIO و S3-compatible است، توزیع رسمی MinIO نیست؛ استاد باید این تفاوت را تأیید کند'),
        ('انتشار','v0.2.0 قصد انتشار است، نه tag موجود؛ release/merge/push/deploy مجوز جداگانه می‌خواهد'),
        ('امنیت','احراز هویت، مالکیت، consent و صحت مالی بررسی شده؛ penetration test، بازتولید آسیب‌پذیری یا ممیزی جامع dependency انجام نشده'),
        ('storage provenance','manifest دقیق و cache/platform identity ثبت شده؛ fresh pull/signature/attestation و reproducible binary build تأیید نشده'),
        ('بازیابی','rollback کنترل‌شدهٔ مصنوعی، current privacy fail-closed؛ نه disaster recovery تجاری و نه ادعای regulatory compliance'),
        ('پس از مشاهدهٔ مالک','دروازه026 باید دقیقاً این artifactها را بپذیرد/اصلاح بخواهد؛ سپس027 و مجوز جداگانه028')])) )
    blocks.append(section('provenance','هویت منابع، مجوزها و قابلیت بازتولید',p('هویت Git هنگام تولید گزارش (تغییرات گزارش هنوز commit نشده): '+baseline)+p('زمان تولید UTC: '+timestamp)+pre(json.dumps(runtime['runtime_images'],indent=2))+p('SILO RELEASE.2026-11-12T00-00-00Z-distroless؛ manifest چندسکویی sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. Linux/amd64 image/config ID: sha256:b66fc699ae680f7fe8a0b5ec374a16fedfc9141da92d07ca845f0e0a8827c09a. این دو identity جایگزین یکدیگر نیستند. minio Python SDK7.2.20 حفظ شده است.')+p('SILO با AGPL-3.0-or-later و noticeهای MinIO/PGSTY معرفی شده و حساب خصوصی/activation پولی لازم ندارد. نصب از سرویس جداگانه به‌معنای تغییر خودکار license هم‌قدم نیست. اگر image/binary/offline package توزیع شود، license، attribution و Corresponding Source/build/install material و شروط applicable section6/13 باید همراه سازوکار معتبر تأمین شود. این repository بستهٔ باینری آفلاین توزیع نمی‌کند؛ URL source به‌تنهایی گواهی compliance یک بستهٔ آفلاین نیست. source منتخب: github.com/pgsty/silo در commit44e848fedf8cec3d8c0da4b1aa8422390a2b7a8b و tag مشخص‌شده در ADR0010.')+p('این HTML همهٔ تصویرها، SVG، CSS و فونت لازم را در خود دارد؛ script و CDN ندارد. PDF از همین HTML با Chromium تولید می‌شود. manifest ورودی‌ها و SHA256 دقیق هر دو خروجی کنار فایل‌ها ثبت می‌شود؛ تغییر بعدی باید به‌عنوان جفت جدید بازبینی شود. نه کلید، نه dump، نه OTP و نه لینک قابل‌استفادهٔ خصوصی در این مدارک قرار می‌گیرد.')+'<details><summary>مجوز فونت تعبیه‌شدهٔ Vazirmatn (SIL Open Font License)</summary>'+pre(font_license)+'</details>'))
    css='''@font-face{font-family:Vazirmatn;src:url(data:font/woff2;base64,FONT) format('woff2');font-display:block}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f3f5ef;color:#183943;font:16px/1.95 Vazirmatn,Tahoma,sans-serif}main{max-width:1080px;margin:auto;padding:28px}h1{font-size:54px;line-height:1.4;margin:14px 0}h2{font-size:27px;color:#125e50;border-bottom:2px solid #dce9df;padding-bottom:14px}h3{color:#125e50}.cover{padding:55px 40px;background:white;border-top:10px solid #126352;border-radius:20px;margin-bottom:28px}.eyebrow{color:#126352;font-size:17px}.lead{font-size:24px}.version{color:#456571}.notice{background:#eef2e7;border-right:5px solid #126352;padding:18px;border-radius:8px}nav,section{background:white;border:1px solid #d8e3d8;border-radius:16px;padding:28px;margin-bottom:24px}nav a{display:inline-block;padding:7px 12px;color:#125e50}p{margin:16px 0;overflow-wrap:anywhere}pre,code,bdi{direction:ltr;unicode-bidi:isolate}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2ec;color:#183943;padding:18px;border-radius:8px;text-align:left;font:12px/1.8 Consolas,monospace}code{font-size:.85em}.table-scroll{max-width:100%;overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:13px;table-layout:fixed}td,th{text-align:right;vertical-align:top;border:1px solid #dce5dc;padding:10px;overflow-wrap:anywhere}th{background:#e9f0e8}tr:nth-child(even){background:#f8faf6}figure{margin:22px auto;max-width:100%;break-inside:avoid}svg{display:block;width:100%;height:auto}figure.phone{max-width:330px}figure.desktop{max-width:900px}figure.diagram{max-width:650px}figcaption{font-size:13px;color:#456571;padding:10px 3px}small{font-size:10px;overflow-wrap:anywhere}details{margin-top:20px}footer{padding:24px;text-align:center;font-size:13px}a:focus-visible,summary:focus-visible{outline:3px solid #126352;outline-offset:3px}@media(max-width:600px){body{font-size:15px}main{padding:12px}section,nav,.cover{padding:18px}h1{font-size:36px}h2{font-size:23px}table{min-width:550px}.table-scroll{overflow:auto}}.screenshot-pair{display:flex;flex-wrap:wrap;justify-content:center;gap:20px}.screenshot-pair figure{max-width:330px}.source-short{display:none}@media(max-width:600px){figure.diagram{overflow-x:auto}figure.diagram svg{min-width:640px}}nav a{font-variant-numeric:tabular-nums}.academic-meta{display:grid;grid-template-columns:150px 1fr;gap:8px}.academic-meta dt{font-weight:bold}.academic-meta dd{margin:0}.metadata-note{font-size:.85em}.screenshot-gallery{display:flex;flex-wrap:wrap;justify-content:center;align-items:flex-start;gap:20px}.screenshot-gallery figure{flex:0 1 100%;margin:12px auto}.screenshot-gallery figure.phone{flex-basis:330px}figcaption bdi{display:block;font:10px/1.5 Consolas,monospace}.diagram{direction:ltr}.diagram figcaption{direction:rtl}.diagram text{font-family:Vazirmatn,sans-serif}@page{size:A4;margin:16mm 14mm 18mm}@media print{html{scroll-behavior:auto}body{background:white;font-size:10pt;line-height:1.8}main{max-width:none;padding:0}section,nav,.cover{border:0;border-radius:0;padding:0;margin:0 0 8mm}section{break-before:auto}section>h2{margin-top:8mm}h1{font-size:36pt}h2{font-size:20pt;break-after:avoid}h3{break-after:avoid}p{orphans:3;widows:3}.inventory{break-inside:avoid}.inventory th,.inventory td{padding:1mm 2mm}.inventory table{line-height:1.55}.landscape-pair{break-inside:avoid}.screenshot-gallery .landscape-pair figure.desktop{max-width:165mm}.screenshot-gallery .landscape-pair figure{margin:0 auto 4mm}.landscape-pair figcaption{line-height:1.5;padding:4px 2px}.source-full{display:none}.source-short{display:block}nav{break-inside:avoid}nav a{display:block;font-size:10pt;padding:1mm 0}nav h2{margin-bottom:3mm}.screenshot-gallery{display:block}.screenshot-pair{display:flex;gap:8mm;justify-content:center;align-items:flex-start;break-inside:avoid;flex-wrap:nowrap}.screenshot-pair figure{width:66mm;flex:none}.screenshot-gallery figure{margin:0 0 7mm;break-inside:avoid}.screenshot-gallery figure.desktop{column-span:all}.screenshot-gallery figure.phone{max-width:66mm}.screenshot-gallery figcaption small{font-size:6.5pt}.academic-meta{font-size:10pt;grid-template-columns:36mm 1fr}.cover{padding-top:18mm;min-height:230mm;border-top:7px solid #126352;break-after:page}pre{font-size:8pt;break-inside:auto}table{font-size:8pt;min-width:0}th,td{padding:2mm}thead{display:table-header-group}tr{break-inside:avoid}.table-scroll{overflow:visible}figure.phone{max-width:66mm}figure.desktop{max-width:174mm}figure.diagram{max-width:174mm;overflow:visible}figure.diagram svg{min-width:0}figcaption{font-size:8pt}figure{break-inside:avoid}details>pre{display:block}details{display:block}footer{font-size:8pt}}'''.replace('FONT',font)
    html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>هم‌قدم — گزارش تجمعی فاز دوم — آمادهٔ بازبینی مالک</title><style>'+css+'</style></head><body><main>'+''.join(blocks)+'</main><footer>هم‌قدم · نسخهٔ دانشگاهی محلی · توقف برای بازبینی مالک در P2-026 · انتشار نهایی انجام نشده</footer></body></html>'
    out=ROOT/'docs/reports/phase-2-professor-report.html'
    out.write_text(html,encoding='utf-8',newline='\n')
    manifest={'baseline_commit':baseline,'generated_utc':timestamp,'phase_complete':False,'owner_report_approval':False,'acceptance_passed':95,'acceptance_pending':3,'files':[{'path':path,'sha256':value} for path,value in sorted(INPUTS.items())],'report_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
    (ROOT/'docs/reports/phase-2-report-inputs.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'public_input_files':len(INPUTS),'report_bytes':out.stat().st_size,'acceptance_rows':98,'owner_approval':False}))


if __name__ == '__main__':
    main()
