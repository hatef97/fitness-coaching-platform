"""Build the offline Persian report solely from identified local evidence/assets."""
import base64
from datetime import datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path, PureWindowsPath
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/reports"
INPUTS = {}


def read_bytes(name):
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT) or ".local" in path.relative_to(ROOT).parts:
        raise ValueError("Report inputs must be public repository artifacts.")
    data = path.read_bytes()
    INPUTS[path.relative_to(ROOT).as_posix()] = hashlib.sha256(data).hexdigest()
    return data


def read_json(name):
    return json.loads(read_bytes(name).decode("utf-8"))


def code(text):
    return '<code dir="ltr">' + escape(str(text)) + "</code>"


def pre(text):
    return '<pre dir="ltr">' + escape(text.strip()) + "</pre>"


def table(headers, rows):
    return '<div class="table-wrap"><table><thead><tr>' + "".join("<th>" + escape(h) + "</th>" for h in headers) + \
        "</tr></thead><tbody>" + "".join("<tr>" + "".join("<td>" + str(c) + "</td>" for c in row) + "</tr>" for row in rows) + "</tbody></table></div>"


def figure(name, caption, diagram=False):
    data = read_bytes(name)
    mime = "image/svg+xml" if name.endswith(".svg") else "image/png"
    if mime == "image/png" and not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("A screenshot input is not an actual PNG.")
    encoded = base64.b64encode(data).decode("ascii")
    return '<figure class="' + ("diagram" if diagram else "screenshot") + '"><img loading="eager" alt="' + escape(caption, quote=True) + '" src="data:' + mime + ';base64,' + encoded + '"><figcaption>' + escape(caption) + '</figcaption><small dir="ltr">' + escape(name) + "</small></figure>"


def junit(name):
    root = ET.fromstring(read_bytes(name))
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    totals = {key: sum(int(s.attrib.get(key, 0)) for s in suites) for key in ("tests", "failures", "errors", "skipped")}
    if totals["failures"] or totals["errors"] or totals["skipped"]:
        raise ValueError("Selected passing suite contains an unresolved non-pass: " + name)
    return totals["tests"]


def successful_record(name):
    result = read_json(name)
    if result.get("exit_code") != 0:
        raise ValueError("Required successful input did not pass: " + name)
    return result


def browser_count(name):
    record = read_json(name)
    stats = record["stats"]
    if stats["unexpected"] or stats["skipped"] or stats["flaky"]:
        raise ValueError("Selected final browser run contains a non-pass: " + name)
    return stats["expected"]


TITLES = [
    "هویت مشترک و جداسازی نقش‌ها", "یکسان‌سازی و اعتبارسنجی ایمیل", "یکتایی ایمیل در PostgreSQL",
    "ثبت‌نام معلق بدون ایجاد حساب", "ایجاد اتمی حساب و پروفایل", "حفاظت از حساب موجود هنگام ثبت‌نام",
    "رمز یک‌بارمصرف و کنترل سوءاستفاده", "پاسخ عمومی بدون افشای وجود حساب", "ایمیل محلی و مرز سرویس واقعی",
    "ورود کاربر موجود با حفظ هویت", "توکن دسترسی کوتاه‌عمر در حافظه", "بازگردانی نشست با کوکی HttpOnly",
    "اعتبارسنجی قطعی نشست و مجوز", "خروج و ابطال فوری نشست جاری", "تکمیل اجباری پروفایل",
    "خواندن پروفایل متعلق به خود", "ویرایش پایدار نام نمایشی", "نام فارسی و Unicode و خروجی امن",
    "داشبورد مستقل ورزشکار و مربی", "وضعیت تأیید مربی تحت کنترل سرور", "ایجاد کنترل‌شدهٔ مدیر",
    "ورود مدیر با گذرواژه و عامل دوم", "ثبت و بررسی رمزساز TOTP", "کد بازیابی اضطراری یک‌بارمصرف",
    "بازیابی مدیر با اختیار اپراتور", "ثبت امن رویدادهای حساس", "مرز بازیابی عمومی و فقدان ایمیل",
    "جداسازی احراز هویت عمومی و مدیریت", "مالکیت منابع و فیلدهای فقط‌خواندنی", "رد وضعیت نامعتبر و خطای وابستگی",
    "مونولیت ماژولار و اتصال واقعی لایه‌ها", "مبدأ مشترک و مرز اعتماد پراکسی", "رابط فارسی و راست‌به‌چپ واکنش‌گرا",
    "CSRF و کوکی و HTTPS", "پایگاه‌دادهٔ PostgreSQL و جداسازی آزمون", "مایگریشن و ERD واقعی و مفهومی",
    "حفاظت داده و اسرار و اعتبارسنجی", "راه‌اندازی تکرارپذیر زیرساخت", "OpenAPI و Swagger واقعی",
    "SRS و نمودارهای به‌روز", "شواهد واقعی آزمون", "نمایش تکرارپذیر استاد", "گزارش مستقل فارسی و آفلاین",
    "تطبیق نهایی پذیرش و شناسهٔ تحویل",
]


def main():
    OUTPUT.mkdir(exist_ok=True)
    backend = junit("docs/verification/p1-017/backend-full.xml")
    host = junit("docs/verification/p1-017/final-preparation-host-regression.xml")
    unit_record = successful_record("docs/verification/p1-017/frontend-unit.json")
    clean_unit = re.sub(r"\x1b\[[0-9;]*m", "", unit_record["stdout"])
    unit = int(re.search(r"Tests\s+(\d+)\s+passed", clean_unit)[1])
    build_record = successful_record("docs/verification/p1-017/frontend-production-build.json")
    successful_record("docs/verification/p1-017/frontend-typecheck-after-key-diagnosis.json")
    successful_record("docs/verification/p1-017/python-dependency-audit.json")
    successful_record("docs/verification/p1-017/frontend-dependency-audit.json")
    identity = read_json("docs/verification/p1-017/final-lock-image-identity.json")
    runtime = read_json("docs/verification/p1-017/final-runtime-source-and-isolation.json")
    if runtime["mismatches"] or runtime["matched_product_python_files"] != 93:
        raise ValueError("Runtime product identity is not established.")
    schema = read_json("docs/verification/p1-016/schema.json")
    successful_record("docs/verification/p1-017/final-professor-schema-command.json")
    successful_record("docs/verification/p1-017/final-professor-api-probe.json")
    successful_record("docs/verification/p1-017/fresh-professor-migrations.json")
    mappings = read_json("docs/verification/p1-017/final-acceptance-mapping-preservation.json")["approved_mappings"]
    if len(mappings) != 44:
        raise ValueError("Approved acceptance mappings are incomplete.")
    accounts = read_json("docs/demo/phase-1-synthetic-accounts.json")
    successful_record("docs/verification/p1-017/selected-accounts-after-runtime-recovery.json")
    checkpoint = read_json("docs/verification/p1-017/external-checkpoint-final.json")
    # Register the maintained semantic sources as provenance, without making
    # offline report content depend on fetching them later.
    for name in ["docs/specifications/phase-1-srs-v1.0.md", "docs/architecture/phase-1-delivered-architecture.md",
                 "docs/architecture/phase-1-use-cases.md", "docs/architecture/phase-1-activities.md",
                 "docs/database/phase-1-physical-erd.md", "docs/database/phase-1-planned-conceptual-erd.md",
                 "docs/database/phase-1-migrations.md", "docs/api/phase-1-contract.md", "docs/api/phase-1-openapi.json",
                 "docs/demo/phase-1-professor-demonstration.md", "docs/verification/p1-017/README.md",
                 "docs/verification/p1-017/reviews.md", "docs/verification/p1-017/independent-reproduction/README.md"]:
        read_bytes(name)
    font = base64.b64encode(read_bytes("frontend/public/fonts/Vazirmatn.woff2")).decode("ascii")
    license_text = read_bytes("frontend/public/fonts/OFL.txt").decode("utf-8")
    generated = datetime.now(timezone.utc).isoformat()
    release_id = "FCP-P1-CANDIDATE-20261123"
    final_acceptance_path = ROOT / "docs/releases/phase-1-acceptance.json"
    final_status = read_json("docs/releases/phase-1-acceptance.json") if final_acceptance_path.exists() else None
    sections = []
    sections.append(f'''<header class="cover"><p class="eyebrow">پروژهٔ کارشناسی مهندسی نرم‌افزار · فاز اول</p>
<h1>پلتفرم مربیگری تناسب اندام</h1><p class="subtitle">گزارش فنی، شواهد آزمون و راهنمای ارزیابی</p>
<p>{code(release_id)} · نسخهٔ محلی و ثبت‌نشده در Git</p>
<div class="notice"><strong>وضعیت فاز اول: پذیرش نهایی هنوز تکمیل نشده است.</strong><br>
پیاده‌سازی و شواهد فنی از تأیید دانشگاهی جدا هستند. تفسیر تعداد جدول‌ها {code('EXT-01')} و تاریخ قطعی تحویل {code('EXT-02')} حل نشده‌اند؛ تأیید استاد، استقرار یا پذیرش بدون قید ادعا نمی‌شود.</div>
<div class="metrics"><div><strong>{backend}</strong><span>آزمون بک‌اند و PostgreSQL</span></div><div><strong>{host}</strong><span>آزمون میزبان؛ دارای هم‌پوشانی</span></div><div><strong>{unit}</strong><span>آزمون واحد فرانت‌اند</span></div><div><strong>18</strong><span>جدول فیزیکی واقعی</span></div></div>
<p class="muted">زمان تولید گزارش: <bdi dir="ltr">{escape(generated)}</bdi>؛ زمان هر آزمون و زمینهٔ اجرای آن جداگانه ثبت شده است.</p></header>''')
    sections.append('''<nav aria-label="فهرست گزارش"><a href="#scope">دامنه</a><a href="#requirements">نیازمندی‌ها</a><a href="#architecture">معماری</a><a href="#database">داده و نمودارها</a><a href="#verification">آزمون‌ها</a><a href="#screenshots">تصاویر واقعی</a><a href="#demonstration">راه‌اندازی و دمو</a><a href="#limitations">محدودیت‌ها</a></nav>''')
    sections.append('''<section id="scope"><h2>۱. هدف، دامنه و مرجع تصمیم‌ها</h2>
<p>هدف این فاز، یک چرخهٔ واقعی و امن برای ثبت‌نام و ورود ورزشکار و مربی، اثبات دسترسی به ایمیل، تکمیل و ویرایش پروفایل پایه، داشبورد نقش، بازگردانی نشست و خروج است. مدیریت اولیه با حساب مستقل، گذرواژه و عامل دوم ارائه می‌شود و بازیابی مدیر فقط با اختیار صریح اپراتور و ثبت رویداد مجاز است.</p>
<p>سند فازبندی ترم بر دامنه و ترتیب چهار فاز مقدم است؛ سند تفصیلی، جزئیات دامنه را تأمین می‌کند. مشخصات مصوب با ۴۴ شناسهٔ ثابت حفظ شده است. انتخاب‌های فنی G1 تا G6، سیاست Q27 Option A و اصلاح محدود D18 مبنای پیاده‌سازی‌اند. SRS تحویلی نسخهٔ ۱٫۰، سابقهٔ مشخصات مصوب ۰٫۲ را حذف یا بازنویسی نمی‌کند.</p>
<p>فاز اول شامل نقشه یا جست‌وجوی مکانی، بسته و همکاری و پرداخت، ارزیابی پزشکی و فایل بدن، چت، رتبه‌بندی، تأیید مدارک مربی یا حساب دو‌نقشی نیست. نقشه و کشف مکانی برای کل ترم کنار گذاشته شده‌اند. مفاهیم آینده در ERD مفهومی، پیاده‌سازی فعلی محسوب نمی‌شوند.</p>
<p>پروفایل مربی پس از ثبت‌نام، صلاحیت حرفه‌ای تأییدشده ندارد. داشبوردها فقط اطلاعات واقعی حساب را نشان می‌دهند و آمار یا امکانات ساختگی مربیگری ندارند.</p></section>''')
    requirement_rows = []
    for index, (ac, requirement) in enumerate(mappings):
        if final_status:
            item = next(row for row in final_status["scenarios"] if row["acceptance_id"] == ac)
            status = item.get("status_fa", item["status"])
        else:
            status = "شواهد اجرایی موجود؛ تطبیق نهایی در P1-019" if index < 42 else "گزارش و دروازهٔ نهایی در حال تکمیل"
        requirement_rows.append([code(ac) + "<br>" + code(requirement), escape(TITLES[index]), escape(status)])
    sections.append('<section id="requirements"><h2>۲. ردگیری همهٔ نیازمندی‌ها</h2><p>هر ردیف یک مجموعه‌سناریو است؛ تعداد آزمون‌ها با تعداد نیازمندی‌ها برابر فرض نشده و جمع آزمون‌های هم‌پوشان به‌عنوان آزمون یکتا ارائه نمی‌شود. شواهد هر مجموعه در فهرست پذیرش و پروندهٔ سناریوهای P1-017 قابل بازبینی است. این جدول، خود به‌تنهایی نتیجهٔ آزمون یا تأیید دانشگاهی نیست.</p>' + table(["شناسهٔ پذیرش و نیازمندی", "موضوع", "وضعیت مستند"], requirement_rows) + '</section>')
    sections.append('<section id="interfaces"><h2>۳. صفحات و مسئولیت لایه‌ها</h2>' + table(["سطح", "صفحه یا ماژول", "رفتار واقعی"], [
        ["عمومی", code('/register') + ' / ' + code('/sign-in'), "ثبت‌نام یا ورود ایمیلی؛ مرحلهٔ دریافت و بررسی OTP در همان صفحه، پیام عمومی و راهنمای فارسی"],
        ["حساب", code('/complete-profile') + ' / ' + code('/account/profile'), "تکمیل نام و خواندن/ویرایش اطلاعات متعلق به کاربر؛ ایمیل و نقش فقط‌خواندنی"],
        ["داشبورد", code('/athlete/dashboard') + ' / ' + code('/coach/dashboard'), "دسترسی بر اساس نقش و تکمیل پروفایل با اطلاعات واقعی بک‌اند"],
        ["مدیریت", code('/admin/login/') + ' / ' + code('/admin/security/verify/') + ' / ' + code('/admin/security/enroll/'), "گذرواژه، عامل دوم و ثبت کنترل‌شدهٔ رمزساز؛ پیش از تأیید، امتیاز مدیریتی داده نمی‌شود"],
        ["مستندات", code('/admin/api-docs/') + ' / ' + code('/admin/api-schema/'), "Swagger و OpenAPI واقعی، پشت کنترل MFA و مجوز؛ مسیرهای عمومی توسعه در production حذف می‌شوند"],
        ["بک‌اند", code('accounts / public_auth / admin_security / security_audit'), "هویت و پروفایل، OTP و نشست عمومی، امنیت مدیر، رویدادهای امن با مرز ماژول مشخص"],
    ]) + '<p>فرانت‌اند Next.js/React/TypeScript مسئول نمایش، فرم و ناوبری است. Django/DRF اعتبارسنجی، قواعد، احراز هویت، مجوز و مالکیت منابع را مستقل از رابط اعمال می‌کند. نمایش یا پنهان‌سازی دکمه، مجوز بک‌اند ایجاد نمی‌کند.</p></section>')
    sections.append('<section id="architecture"><h2>۴. معماری و تصمیم‌های امنیتی</h2><p>مونولیت ماژولار با یک مبدأ مرورگر از طریق Caddy اجرا می‌شود. Next.js و Django فرایندهای جدا هستند، اما API و Admin و دارایی‌ها از همان مبدأ در دسترس‌اند. PostgreSQL مرجع قطعی نشست و داده است؛ Redis فقط کنترل سوءاستفاده را نگه می‌دارد. worker ایمیل همان تصویر بک‌اند را دارد و SMTP را بیرون از تراکنش درخواست انجام می‌دهد.</p>' + figure('docs/architecture/diagrams/phase-1-architecture.svg', 'معماری پیاده‌سازی‌شده و مرز اختیار اپراتور', True) + figure('docs/architecture/diagrams/phase-1-use-cases.svg', 'موارد کاربرد واقعی فاز اول؛ اپراتور، نقش عمومی ذخیره‌شده نیست', True) + figure('docs/architecture/diagrams/phase-1-public-activity.svg', 'فعالیت ثبت‌نام و ورود؛ حساب کامل از تکمیل مجدد نام عبور نمی‌کند', True) + figure('docs/architecture/diagrams/phase-1-admin-activity.svg', 'فعالیت بازیابی مدیر بدون ایجاد مسیر گذرواژه‌تنها', True) + '</section>')
    business = {"accounts_user", "accounts_athleteprofile", "accounts_coachprofile"}
    support = {"public_auth_otpchallenge", "public_auth_publicsession", "admin_security_admintotpdevice", "admin_security_enrollmentgrant", "admin_security_recoverycode", "security_audit_event"}
    classifications = [[code(t["table"]), "دامنهٔ کسب‌وکار" if t["table"] in business else "پشتیبانی امنیت برنامه" if t["table"] in support else "چارچوب و اتصال مجوزها"] for t in schema["tables"]]
    physical = '<section id="database"><h2>۵. پایگاه‌داده، مایگریشن و ERD</h2><p>مدل واقعی شامل ۳ جدول دامنه، ۶ جدول امنیت برنامه و ۹ جدول چارچوب/اتصال است؛ در مجموع ۱۸ جدول. User سفارشی، موجودیت دامنه است و جدول‌های اتصال مجوزها چارچوب محسوب می‌شوند. این شمارش، تفسیر دانشگاه از ۱۲ جدول را حل نمی‌کند و برای رسیدن ظاهری به عدد ۱۲، جدول ساختگی یا ادغام مصنوعی انجام نشده است.</p>'
    physical += figure('docs/architecture/diagrams/phase-1-physical-overview.svg', 'نمای ارتباط جدول‌های فیزیکی واقعی؛ فهرست کامل فیلدها و قیود در ادامه آمده است', True)
    physical += table(["جدول واقعی", "طبقه‌بندی"], classifications)
    physical += '<h3>مدل مفهومی ترم؛ جدا از schema فعلی</h3><p>بسته، همکاری، ارزیابی، فایل خصوصی، برنامه، گفتگو، پرداخت، دفترکل و امتیاز آینده، Planned هستند. سیاست‌ها و بعضی کاردینالیتی‌های بعدی Unresolved مانده‌اند. هیچ مایگریشن یا قابلیت فازهای بعدی از این نمودار نتیجه نمی‌شود. موجودیت مکان/نقشه در این مدل تعهدشده وجود ندارد.</p>'
    physical += figure('docs/architecture/diagrams/phase-1-conceptual-planned.svg', 'مدل مفهومی آینده؛ جعبه‌های Planned و رابطه‌های Unresolved پیاده‌سازی نشده‌اند', True)
    physical += '<h3>سابقهٔ مایگریشن و سازگاری</h3><p>حساب و قیود هویت در accounts/0001 تا 0004، دستگاه رمزساز و کد/مجوز در admin_security/0001 تا 0002، چالش و نشست در public_auth/0001 تا 0002 و audit در security_audit/0001 تا 0002 نسخه‌بندی شده‌اند؛ مایگریشن‌های auth/contenttypes/admin/sessions نیز اعمال می‌شوند. در دمو تازه، پیش از اجرا صفر جدول مشاهده شد و تاریخچهٔ کامل با موفقیت اعمال شد. در gateway آزمون نیز مایگریشن‌های افزایشی پس از پشتیبان خصوصی و با حفظ داده اجرا شدند. development/demo8081/test قدیمی، خودبه‌خود نسخهٔ کامل کاندیدا محسوب نمی‌شوند.</p><p>نوشتن schema با نقش جداگانهٔ migrator است. نقش سرویس نه DDL دارد و نه UPDATE/DELETE/TRUNCATE روی audit. UUID و پیش‌فرض‌های ORM با پیش‌فرض واقعی SQL یکسان فرض نمی‌شوند. الزام یک پروفایل متناسب با نقش، در سرویس ایجاد/مجوز اعمال می‌شود؛ CHECK بین چند جدول ادعا نشده است.</p>'
    physical += '<h3>کاتالوگ فیزیکی مستقل و آفلاین</h3><p>ستون‌ها، nullability و قیود زیر از introspection واقعی و تطبیق‌شده آمده‌اند؛ نام ستون راز، به معنی انتشار مقدار آن نیست. هیچ مقدار گذرواژه، رمزساز یا کد واقعی در این کاتالوگ وجود ندارد.</p>'
    for t in schema["tables"]:
        fields = []
        for c in t["columns"]:
            kind = c["type"] + (f"({c['maximum_length']})" if c["maximum_length"] is not None else "")
            fields.append([code(c["name"]), code(kind), "بله" if c["nullable"] == "YES" else "خیر"])
        physical += '<article class="catalog"><h4>' + code(t["table"]) + '</h4>' + table(["ستون", "نوع PostgreSQL", "پذیرش NULL"], fields)
        physical += '<div class="constraints">' + "".join('<p>' + code(c["name"]) + '<br>' + code(c["definition"]) + '</p>' for c in t["constraints"]) + '</div></article>'
    sections.append(physical + '</section>')
    sections.append('''<section id="security"><h2>۶. امنیت، نشست و بازیابی</h2>
<p>ایمیل ASCII با trim و lowercase کل نشانی یکسان‌سازی می‌شود؛ نقطه و plus حذف نمی‌شوند. OTP هشت‌رقمی، پنج‌دقیقه‌ای و یک‌بارمصرف است؛ حداکثر پنج خطا و cooldown شصت‌ثانیه‌ای دارد. محدودیت درخواست به ازای ایمیل/هدف، ۵ در ۱۵ دقیقه و ۲۰ در روز و به ازای IP مورد اعتماد، ۲۰ در ۱۵ دقیقه و ۱۰۰ در روز است. بررسی OTP نیز سقف مشترک ۳۰ در ۱۵ دقیقه دارد. اعداد از تصمیم فنی مصوب‌اند، نه آستانهٔ عملکردی ساخته‌شده برای آزمون.</p>
<p>پاسخ درخواست برای نشانی معتبر از نظر نحو، در حالت‌های واجد/فاقد صلاحیت، یکسان و ۲۰۲ است. SMTP داخل درخواست HTTP اجرا نمی‌شود. digest به متن چالش و هدف و نقش بسته است و دادهٔ موقت ایمیل رمز می‌شود؛ فقط بررسی موفق می‌تواند حساب و پروفایل و نشست را اتمی بسازد.</p>
<p>JWT دسترسی حداکثر ۳۰۰ ثانیه، فقط در حافظهٔ مرورگر و همراه Bearer است. هر درخواست مجاز، نشست و کاربر فعلی را در PostgreSQL بررسی می‌کند. refresh تصادفی ۲۵۶ بیتی، فقط در کوکی HttpOnly و به‌صورت digest در پایگاه‌داده است. نشست عمومی ۲۴ ساعت عمر مطلق دارد؛ <bdi dir="ltr">Q27 Option A</bdi> یعنی بدون چرخش refresh، تشخیص reuse یا تمدید لغزان. خطای storage/key مجوز ایجاد نمی‌کند.</p>
<p><bdi dir="ltr">D18</bdi> فقط دو POST بررسی ثبت‌نام/ورود را زیر <code dir="ltr">/api/v1/auth/session/</code> برده است. Path کوکی عریض نشده؛ احراز موفق فقط نشست قبلی معتبر همان مرورگر را اتمی باطل می‌کند. access و refresh آن نشست رد می‌شوند، دستگاه مستقل معتبر می‌ماند و OTP ناموفق یا CSRF نامعتبر نشست موجود را باطل نمی‌کند. پاسخ دیررس نمی‌تواند نشست باطل‌شده را زنده کند.</p>
<p>همهٔ عملیات unsafe عمومی، حتی درخواست و بررسی OTP و PATCH، CSRF جنگو دارند. کوکی refresh در همان prefix، HttpOnly، Strict و host-only است؛ در حالت HTTPS نام __Secure-fcp_refresh و Secure دارد. کوکی مدیر جدا و محدود به /admin/ است. خروج موفق، ابطال قطعی و حذف مطابق کوکی را قبل از ۲۰۴ انجام می‌دهد؛ کار از قبل مجازِ درحال‌اجرا به‌صورت گذشته‌نگر لغو نمی‌شود.</p>
<p>مدیر باید دسته و وضعیت و مجوز صحیح، گذرواژهٔ Argon2 و عامل دوم فعلی داشته باشد. TOTP با کتابخانهٔ django-otp، گام ۳۰ ثانیه، شش رقم، تحمل یک گام مجاور و جلوگیری از replay بررسی می‌شود. راز در حالت سکون رمز است؛ QR/راز تأییدشده دوباره نشان داده نمی‌شود. ده کد بازیابی فقط بار اول ارائه و سپس فقط HMAC آن‌ها نگه‌داری می‌شود. گذرواژه به‌اضافهٔ یک کد استفاده‌نشده، عامل دوم جایگزین است؛ گذرواژه‌تنها امتیاز نمی‌دهد.</p>
<p>reset گذرواژه فقط epoch نشست را زیاد و MFA را حفظ می‌کند. reset عامل دوم هر دو epoch را زیاد، دستگاه/کد/مجوز قبلی را بی‌اعتبار و ثبت دوباره با مجوز خصوصی ۱۵دقیقه‌ای را لازم می‌کند. اپراتور با credential پنهان، مجوز دقیق عملیات و تأیید هدف/عمل/دلیل احراز می‌شود؛ تغییر و audit موفق یک تراکنش دارند. web/worker به store اختیار اپراتور دسترسی ندارند.</p>
<p>نبود دسترسی به ایمیل عمومی، مسیر جایگزین SMS، ایمیل دوم، سؤال امنیتی، مدارک هویتی یا تغییر ایمیل توسط مدیر ایجاد نمی‌کند. نشست هنوز معتبر، اختیار عادی خودش را حفظ می‌کند. حساب عمومی و مدیر، دو مسیر احراز جدا هستند و از یکدیگر مجوز نمی‌گیرند.</p></section>''')
    browser_rows = []
    for label, name in [
        ("دموی عمومی Chromium", "professor-public-browser-runner.json"),
        ("دموی عمومی Firefox", "professor-public-firefox-runner.json"),
        ("دموی عمومی Linux WebKit", "professor-public-linux-webkit-runner.json"),
        ("بازیابی مدیر", "professor-admin-browser-runner.json"),
        ("ورود مجدد مدیر و Swagger", "professor-returning-admin-runner.json"),
        ("نشست و خروج HTTPS", "tls-logout-restoration-runner.json"),
        ("هماهنگی تب‌ها و پاسخ دیررس", "public-coordination-runner.json"),
        ("پروفایل، ورود و جایگزینی", "normal-profile-login-replacement-runner.json"),
        ("بررسی و بازگردانی gateway پس از اصلاح", "gateway-auth-green-corrected-runner.json"),
        ("صفحات فارسی و خطای اعتبارسنجی", "surface-review-runner.json"),
    ]:
        count = browser_count("docs/verification/p1-017/" + name)
        browser_rows.append([escape(label), str(count) + " مورد موفق", code(name)])
    sections.append('<section id="verification"><h2>۷. آزمون‌های اجراشده و حدود نتیجه</h2>' + table(["گروه", "نتیجهٔ واقعی", "زمینه"], [
        ["بک‌اند و PostgreSQL", str(backend) + " موفق؛ بدون fail/skip در این مجموعه", "پایگاه‌دادهٔ ایزولهٔ نشانه‌گذاری‌شده؛ قیود، رقابت، OTP، نشست، عامل دوم و اپراتور"],
        ["میزبان", str(host) + " موفق", "pure/configuration؛ بخشی با بک‌اند مشترک است"],
        ["واحد فرانت‌اند", str(unit) + " موفق", "corpus واقعی Unicode و اعتبارسنجی؛ مستقل از پایگاه‌داده"],
        ["ساخت و typecheck", "موفق", "ساخت بهینهٔ واقعی میزبان؛ Docker image با cache معتبر؛ شناسه‌ها جدا ثبت شده‌اند"],
        ["advisory وابستگی", "بدون آسیب‌پذیری شناخته‌شده در زمان اجرا", "خروجی واقعی Python/npm؛ تضمین وضعیت آینده نیست"],
        ["schema و API", "۱۸ جدول و ۱۱ عملیات؛ ۱۲ probe موفق", "OpenAPI runtime دقیقاً همسان با فایل تحویلی؛ ۹۳ فایل محصول همسان با host"],
        ["پراکسی واقعی", "۳۶ درخواست حالت/هدف؛ burst برابر ۲۰ قبول و ۱۰ محدود", "۶ تلاش با header جعلی محدود ماند؛ peer مستقل پذیرفته و دسترسی مستقیم بک‌اند رد شد"],
    ]) + table(["مجموعهٔ مرورگر", "نتیجه", "پروندهٔ واقعی"], browser_rows) + '''<p>این شمارش‌ها مستقل از هم‌پوشانی و تکرار نیستند؛ به‌عنوان جمع آزمون‌های یکتا ارائه نمی‌شوند. بررسی‌های مشاهده‌ای و بصری از آزمون خودکار جدا هستند. ساعت و فرمان و محیط هر اجرا در رکورد خودش وجود دارد.</p>
<h3>شکست‌ها و اصلاح‌های پنهان‌نشده</h3><p>بازآفرینی مستقلِ دستور ترکیبی قدیمی، ۳ مورد موفق و یک timeout داشت؛ فاصلهٔ ساعت واقعی حدود ۲۹٫۵ دقیقه مشاهده شد، اما علت یا مرحلهٔ اولیهٔ شکست ثابت نشد. بررسی محدود همان ورود مدیر بعداً موفق شد. ادعای ترتیب فایل‌ها اصلاح و فرمان‌ها جدا شدند؛ مسیر ترتیبی اصلاح‌شده با دادهٔ تازه، ۱ بازیابی + ۱ ورود مدیر + ۲ عمومی را موفق اجرا کرد. شکست اولیه به موفق تغییرنام داده نشده است.</p>
<p>بازبین‌ها خرابی UTF-8 نام‌ها در فهرست نمونه را یافتند؛ مقایسهٔ read-only با PostgreSQL قرمز شد و فقط سند اصلاح شد. fixture قدیمی gateway پروفایل متناظر نداشت و برای دادهٔ تازه اصلاح شد. سپس مسیر کلید JWT که دایرکتوری خالی بود، بررسی موفق را با ۵۰۳ و بدون اختیار متوقف می‌کرد؛ guard نوع فایل، تولید کلید مفقود با حفظ آثار قبلی و اتصال فایل مجزا مشکل را حل کرد و ۶ مورد مرتبط موفق شدند. namespace محدودیت‌ها پاک یا عوض نشد.</p>
<p>یک انتخاب HTTP ناخواسته پروندهٔ TLS را نیز شامل و skip کرده بود؛ همان سناریو در مجموعهٔ HTTPS واقعاً موفق شده و انتخاب دقیق شش‌موردی بعدی skip ندارد. یک خطای launch regex در batch ویندوز، اصلاً آزمونی اجرا نکرد. همهٔ این رکوردها حفظ شده‌اند؛ skip معادل pass نیست.</p></section>''')
    shots = [
        ("professor-public/chromium/athlete-dashboard-1440.png", "داشبورد واقعی ورزشکار پیش از ویرایش نام در سناریوی دمو"),
        ("professor-public/chromium/coach-dashboard-360.png", "نمای موبایل مربی با وضعیت صلاحیت تأییدنشده و ایمیل LTR"),
        ("professor-public/chromium/coach-persisted-profile.png", "پروفایل واقعی پس از ویرایش و reload؛ دادهٔ پایدار"),
        ("professor-public/chromium/athlete-signed-out.png", "حالت پس از خروج موفق و پاک شدن نمای خصوصی"),
        ("surface-review/register-360.png", "صفحهٔ واقعی ثبت‌نام در عرض ۳۶۰"),
        ("surface-review/sign-in-768.png", "ورود و راهنمای دسترسی به ایمیل در عرض ۷۶۸"),
        ("surface-review/register-persian-validation.png", "خطای واقعی فارسی برای نشانی نامعتبر؛ هیچ OTP در تصویر نیست"),
        ("professor-admin/chromium/password-reset-factor-required.png", "پس از reset گذرواژه، عامل دوم همچنان لازم است"),
        ("professor-admin/chromium/mfa-reset-enrollment-required.png", "پس از reset MFA، ثبت کنترل‌شدهٔ تازه لازم است"),
        ("professor-admin/chromium/recovered-read-only-1440.png", "مدیریت فقط‌خواندنی پس از بازیابی مجاز با دادهٔ مصنوعی"),
        ("professor-returning/permitted-swagger.png", "Swagger واقعی پس از گذر از عامل دوم و مجوز"),
        ("tls-regressions/secure-restored-account.png", "نشست واقعی بازگردانی‌شده در پروفایل HTTPS آزمایشی"),
    ]
    sections.append('<section id="screenshots"><h2>۸. تصاویر واقعی برنامه</h2><p>تصاویر از اجرای واقعی کاندیدا گرفته شده‌اند و mockup نیستند. وضعیت‌های دارای گذرواژه، QR، راز، grant یا کد بازیابی منتشر نشده‌اند. شناسه‌ها و داده‌ها مصنوعی و متعلق به محیط محلی‌اند. تصویر هر مرحله، وضعیت همان اجرای ثبت‌شده است؛ شناسه‌های تصادفی یا تعداد دادهٔ آزمون، در اجرای بعدی یکسان تضمین نمی‌شود.</p><div class="gallery">' + "".join(figure("docs/verification/p1-017/screenshots/" + name, caption) for name, caption in shots) + '</div></section>')
    public_rows = [[escape(x["display_name"]), code(x["email"]), "ورزشکار" if x["role"] == "ATHLETE" else "مربی", "OTP واقعی از Mailpit؛ گذرواژهٔ عمومی وجود ندارد"] for x in accounts["public_accounts"]]
    public_rows.append(["مدیر اختصاصی", code(accounts["administrator"]["email"]), "مدیر", "گذرواژه و عامل دوم فقط در پروندهٔ خصوصی محلی؛ مقدارها در گزارش نیستند"])
    demo = '<section id="demonstration"><h2>۹. راه‌اندازی و ارزیابی قدم‌به‌قدم</h2><p>این HTML برای خواندن، به اینترنت یا برنامه نیاز ندارد؛ خود برنامه برای اجرا به Docker، پایگاه‌داده و فرایندهایش نیاز دارد. بارگیری اولیهٔ وابستگی‌ها/تصاویر/مرورگر، شبکه می‌خواهد. محیط آزموده‌شده Docker Engine 20.10.17 و Compose 2.7.0، میزبان Node 22.22.0 و uv 0.13.7 دارد؛ runtimeهای کانتینر Python 3.14.10 و Node 24.22.3 هستند. lockهای تحویلی را به‌کار ببرید. مسیر workspace باید برای Docker Desktop قابل اشتراک باشد و پورت ۸۰۸۶ آزاد باشد.</p><h3>۹٫۱. آماده‌سازی از ریشهٔ مخزن</h3>'
    demo += pre(r'''uv sync --project backend --frozen
Push-Location frontend
npm.cmd ci
npx.cmd playwright install chromium
Pop-Location
node scripts/prepare-local.mjs professor-demo
uv run --project backend --frozen python tests/e2e/prepare-admin-fixture.py --environment professor-demo --with-recovery''')
    demo += '<p>فرمان آخر فقط UUID غیرمحرمانه چاپ می‌کند. همان UUID تازه را در نام فایل مرحلهٔ بعد بگذارید. secret و store موجود بازنویسی نمی‌شود. credentialهای مصنوعی جدید و دادهٔ اولیهٔ نمایش در .local/professor-demo خصوصی می‌مانند. فایل‌ها را در بستهٔ تحویل، تاریخچهٔ shell یا تصویر قرار ندهید؛ ACL میزبان باید محدود باشد. fixture یا grant مصرف‌شده قابل استفادهٔ مجدد نیست.</p><h3>۹٫۲. ساخت، مایگریشن و شروع</h3>'
    demo += pre(r'''docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml config --quiet
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml build backend operations mail-worker frontend
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml up -d postgres redis mailpit
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml -f infra/compose.migrate.yaml run --rm backend
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml up -d backend frontend mail-worker gateway
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml ps''')
    demo += '<p>پایان هر فرمان و سلامت سرویس‌ها را بررسی کنید و فقط در صورت موفقیت ادامه دهید. سپس http://localhost:8086، مسیر /admin/login/ و صندوق /_dev/mail/ را باز کنید. ساخت را پیش از صدور grant انجام دهید تا عمر ۱۵دقیقه‌ای آن صرف build نشود. هیچ down -v، flush یا حذف داده/volume لازم نیست. روی VM کوچک، کار سنگین را سری انجام دهید؛ توقف موقت فقط فرایندهای بلااستفادهٔ شناخته‌شده با ثبت نام و بازگردانی مجاز است، نه پاک کردن داده یا پروژهٔ دیگر.</p><h3>۹٫۳. ایجاد فقط حساب تازهٔ مصنوعی با اختیار واقعی</h3>'
    demo += pre(r'''$fixture='<UUID>-fixture.json'
$provisionScript=(Resolve-Path -LiteralPath 'tests/e2e/provision-admin-fixture.py').Path.Replace('\','/')
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml --profile operations run --rm --env FCP_DEMO_FIXTURES_ENABLED=1 --volume "${provisionScript}:/checks/provision-admin-fixture.py:ro" operations python /checks/provision-admin-fixture.py $fixture''')
    demo += '<p>این driver یک‌بارمصرف فقط target ایزولهٔ demo/fcp_professor_demo با flag صریح، یا test اصلی را می‌پذیرد؛ هیچ endpoint عمومی ایجاد نمی‌کند. تأیید credential و مجوز و تراکنش و audit همان فرمان واقعی است، با ورودی خصوصی مصنوعی برای راه‌اندازی دانشگاهی. این شیوه به معنی حضور یا تأیید انسان نیست. دستورهای عادی اپراتور از hidden input و تأیید دقیق هدف/عمل استفاده می‌کنند.</p><h3>۹٫۴. اجرای مراحل وابسته به‌صورت جدا</h3>'
    demo += pre(r'''$runStamp=Get-Date -Format 'yyyyMMdd-HHmmss'
$env:FCP_BASE_URL='http://localhost:8086'
$env:FCP_PROFESSOR_DEMO='1'
$env:FCP_ADMIN_FIXTURE=$fixture
$env:PLAYWRIGHT_NO_COPY_PROMPT='1'
$env:FCP_SCREENSHOT_DIRECTORY="../docs/verification/p1-017/screenshots/repeat-$runStamp"
Push-Location frontend
$env:PLAYWRIGHT_JSON_OUTPUT_NAME="../docs/verification/p1-017/repeat-$runStamp-recovery-runner.json"
uv run --project ../backend --frozen python ../scripts/record-verification.py "../docs/verification/p1-017/repeat-$runStamp-recovery.json" -- npm.cmd run e2e -- administrator-operator-recovery.spec.ts --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Recovery failed; inspect evidence.' }
$env:PLAYWRIGHT_JSON_OUTPUT_NAME="../docs/verification/p1-017/repeat-$runStamp-returning-runner.json"
uv run --project ../backend --frozen python ../scripts/record-verification.py "../docs/verification/p1-017/repeat-$runStamp-returning.json" -- npm.cmd run e2e -- professor-admin-returning.spec.ts --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Returning Admin failed; inspect evidence.' }
$env:PLAYWRIGHT_JSON_OUTPUT_NAME="../docs/verification/p1-017/repeat-$runStamp-public-runner.json"
uv run --project ../backend --frozen python ../scripts/record-verification.py "../docs/verification/p1-017/repeat-$runStamp-public.json" -- npm.cmd run e2e -- professor-public-demo.spec.ts --project chromium --workers=1
if ($LASTEXITCODE -ne 0) { Pop-Location; throw 'Public demo failed; inspect evidence.' }
Pop-Location''')
    demo += '<p>نام فایل در یک فرمان Playwright تضمین ترتیب نیست؛ این سه فرمان را یکی نکنید. ابتدا بازیابی، سپس ورود مدیر و سپس دو نقش عمومی اجرا می‌شوند. در پایان، فایل خصوصی UUID-demo-access.json فقط برای همان مدیر مصنوعی، گذرواژهٔ فعلی و نمایش اولیهٔ عامل دوم/کدها را نگه می‌دارد؛ این محتوا نباید وارد گزارش شود. هر public-demo.json نیز هویت نمونهٔ تازه را مشخص می‌کند. دادهٔ اجرای جدید، UUID و رازهای جدید دارد و نباید به literalهای قدیمی این گزارش متکی باشد.</p><h3>۹٫۵. حساب‌های مشاهده‌شده در اجرای مرجع</h3>'
    demo += table(["نام/نمونه", "ایمیل واقعیِ مصنوعی", "دسته", "روش ورود"], public_rows)
    demo += '<p>برای اجرای مرجع فعلی، نام فایل خصوصی مدیر: ' + code(accounts["administrator"]["private_access_file"]) + ' است. برای بازآفرینی تازه، فایل UUID جدید خودتان را استفاده کنید. این مسیر، مقدار گذرواژه یا عامل دوم نیست و فایل خصوصی همراه گزارش تحویل داده نمی‌شود.</p><h3>۹٫۶. بررسی تعاملی استاد</h3><ol><li>در /sign-in با ایمیل ورزشکار وارد شوید، OTP واقعی را از صندوق Mailpit بخوانید، نام/ایمیل/نقش را ببینید، نام را ویرایش و reload و سپس خروج کنید؛ همین چرخه را برای مربی با وضعیت تأییدنشده تکرار کنید.</li><li>حساب تازه در /register بسازید؛ پیش از تأیید OTP کاربر پایدار ایجاد نمی‌شود. پس از آن تکمیل نام لازم است. نام نامعتبر و فارسی/ZWNJ و عرض‌های ۳۶۰/۷۶۸/۱۴۴۰ را بررسی کنید. مسیر نقش دیگر نباید مجوز یا دادهٔ آن را بدهد.</li><li>در /admin/login/ از مقدار خصوصی همان مدیر مصنوعی استفاده کنید. گذرواژه‌تنها باید از فهرست حساب‌ها رد شود. رمزساز را با نمایش اولیهٔ نگه‌داری‌شده تنظیم و کد گام تازه وارد کنید یا یک کد بازیابی استفاده‌نشده به‌کار ببرید. سپس نمای فقط‌خواندنی و /admin/api-docs/ و خروج را ببینید.</li><li>برای بازیابی انسانی مدیر، store تازه با مجوز دقیق را انتخاب، target UUID را مستقل تأیید، credential و گذرواژه را فقط در hidden input وارد و عبارت دقیق تأیید را بخوانید. بعد از reset گذرواژه، MFA قبلی برقرار و نشست‌های قبلی باطل‌اند؛ پس از reset MFA ثبت تازه با grant لازم است. نتیجهٔ واقعی و audit را ببینید، نه فقط exit code.</li></ol>'
    demo += pre(r'''uv run --project backend --frozen python scripts/prepare-operator.py --operator professor-reset-owner --permission reset_admin_password --permission reset_admin_mfa --output .local/professor-demo/secrets/NEW-private-reset-operator.json
$env:FCP_OPERATOR_STORE_FILE=(Resolve-Path -LiteralPath '.local/professor-demo/secrets/NEW-private-reset-operator.json').Path.Replace('\','/')
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml -f infra/compose.operator-store.yaml --profile operations run --rm --interactive operations python manage.py reset_admin_password --operator professor-reset-owner --target <TARGET_UUID> --reason "authorized synthetic password recovery"
docker compose --env-file .local/professor-demo/compose.env -f infra/compose.yaml -f infra/compose.admin.yaml -f infra/compose.operator-store.yaml --profile operations run --rm --interactive operations python manage.py reset_admin_mfa --operator professor-reset-owner --target <TARGET_UUID> --reason "authorized synthetic MFA recovery" --grant-output /private-output/NEW-reset-grant.json''')
    demo += '<p>دستورهای این بخش، روش مشارکت انسانی‌اند و اجرای موفق با credential واردشدهٔ انسان در این پروژه ادعا نشده است؛ آزمون‌های خودکار با ورودی خصوصی مصنوعی، همان منطق واقعی را اجرا کرده‌اند. خروجی جدید و مجوزها را فقط در مسیر خصوصی نگه دارید؛ فایل موجود بازنویسی نمی‌شود. reset بعدی، فایل دسترسی اولیهٔ دمو را کهنه می‌کند و باید نمایش اولیهٔ جدید را جدا ثبت کنید. شکست دیرهنگام ذخیرهٔ نشست می‌تواند کد بازیابی را مصرف کند ولی امتیاز ندهد؛ کد مصرف‌شده را با ویرایش پایگاه‌داده برنگردانید. محدودیت‌ها را پاک یا کم نکنید و زمان سرور را برای دمو جلو نبرید.</p><h3>۹٫۷. تکرار آزمون‌ها</h3>'
    demo += pre(r'''node scripts/prepare-database-tests.mjs
uv run --project backend --frozen python scripts/record-verification.py docs/verification/p1-017/NEW-backend.json -- docker compose -f infra/compose.test.yaml -f infra/compose.p1003-test.yaml -f infra/compose.p1004-test.yaml -f infra/compose.p1017-test.yaml run --rm test_runner pytest apps/accounts/tests apps/admin_security/tests apps/public_auth/tests tests/test_bootstrap.py tests/test_security.py tests/test_database_safety.py tests/test_public_contract.py -q --tb=short -o cache_dir=/tmp/pytest-cache --junitxml=/evidence/NEW-backend.xml
uv run --project backend --frozen pytest backend/tests/test_public_contract.py backend/tests/test_security.py backend/tests/test_bootstrap.py backend/tests/test_database_safety.py backend/tests/test_infrastructure.py backend/tests/test_operations_configuration.py backend/tests/test_professor_demo.py backend/apps/accounts/tests/test_display_name.py -q
Push-Location frontend
npm.cmd test
npm.cmd run typecheck
npm.cmd run build
Pop-Location''')
    demo += '<p>آزمون PostgreSQL فقط با target و marker ایزوله مجاز است و نباید موازی روی همان پایگاه اجرا شود. اسم شواهد NEW را تغییر دهید و خروجی را بخوانید؛ مثال فرمان به معنی اجرا یا موفقیت نیست. source/lock/image و نتایج واقعی مرجع در این گزارش ثبت شده‌اند.</p></section>'
    sections.append(demo)
    sections.append('''<section id="limitations"><h2>۱۰. محدودیت‌ها، ریسک‌ها و کار باقی‌مانده</h2>
<div class="notice"><p><strong>EXT-01 حل نشده:</strong> معنای الزام ۱۲ جدول دانشگاه مشخص نشده است. ۱۸ جدول واقعی، یا یک نمودار Planned، مجوز ادعای انطباق دانشگاهی یا حذف الزام نیست.</p><p><strong>EXT-02 حل نشده:</strong> عبارت اوایل بهمن با پایان ۲۵ دی در جدول فازها ناسازگار است. برنامهٔ چاپ‌شدهٔ فاز اول هفتهٔ ۷ تا ۸ و ۱۶ تا ۲۹ آبان ۱۴۰۵ است؛ این تاریخ‌ها به‌صورت پنهانی جابه‌جا نشده و تاریخ قطعی تحویل یا اجرای کار محسوب نمی‌شوند.</p></div>
<p>آزمون‌های محلی، استقرار واقعی، SMTP اینترنتی یا اعتماد CA عمومی را ثابت نمی‌کنند. TLS آزمایشی از CA خصوصی و استثنای محدود همان context استفاده کرده، نه غیرفعال‌سازی کلی بررسی گواهی. نصب دوبارهٔ سیستم‌عامل پاک انجام نشده؛ ساخت و شروع تازهٔ کانتینر/داده روی میزبان مناسب موجود، واقعاً اجرا شده است.</p>
<p>مشاهدهٔ metadata کوکی در WebKit بومی ویندوز با Linux تفاوت داشت و diagnostic اضافهٔ پیمایش cross-site، موتور WebKit را می‌بست؛ موفقیت آن diagnostic ادعا نمی‌شود. جریان‌های اصلی عمومی و بازیابی در Linux WebKit با همان assertion امنیتی موفق بودند و اجرای cross-site واقعی در Chromium ثبت شده است.</p>
<p>منشأ فاصلهٔ ساعت اجرای مستقل ثابت نشده و رکورد شکست حفظ شده است. raceها زمان‌بندی‌های مشخص و محدود را می‌سنجند، نه همهٔ interleavingهای ممکن. SMTP پس از crash می‌تواند نامهٔ تکراری بفرستد، ولی OTP یک‌بارمصرف می‌ماند. از دست رفتن grant مصرف‌شده یا پاسخ اولیه، مجوز redisclosure یا ویرایش دستی داده نمی‌دهد.</p>
<p>میزبان/root، ACL فایل‌های خصوصی و تأیید اختیار اپراتور در مرز اعتمادند. اسکن متنِ مقدارهای شناخته‌شده و مرور تصاویر، اثبات جامع نبود هر راز یا OCR همهٔ تصاویر نیست. هیچ دادهٔ تولید یا ورزشکار واقعی برای این دمو استفاده نشده است. شواهد قدیمی و شکست‌ها حذف نشده‌اند.</p>
<p>گزارش و آزمون آفلاین آن از آزمون برنامه جدا است. تطبیق نهایی ۴۴ مجموعه، manifest و checkpoint نهایی در P1-019 باید با شواهد واقعی جمع‌بندی شود؛ حتی آماده بودن همهٔ اقلام فنی، تأیید استاد یا حل EXT-01/02 را ایجاد نمی‌کند. هیچ commit، branch، merge، tag، push، انتشار یا استقرار انجام نشده است.</p></section>''')
    provenance_rows = [[code(name), code(value["image_id"])] for name, value in identity["runtime_images"].items()]
    sections.append('<section id="provenance"><h2>۱۱. هویت نسخه و منشأ شواهد</h2><p>شناسهٔ این کاندیدا، شناسهٔ مستندات محلی است و Git tag نیست. checkpoint خارجی P1-017 واقعاً از تمام اعضا در برابر workspace بررسی شده و اسرار .local را ندارد. برنامه و گزارش از روی فایل‌های معرفی‌شده ساخته شده‌اند؛ آزمون‌های تکراری به‌عنوان یکتا جمع نشده‌اند.</p>' + table(["تصویر runtime", "شناسهٔ واقعی"], provenance_rows) + '<p>فایل checkpoint: ' + code(PureWindowsPath(checkpoint["archive"]).name) + '<br>SHA256: ' + code(checkpoint["sha256"]) + '</p>' + table(["lock", "SHA256"], [[code(n), code(v)] for n, v in identity["locks"].items()]) + '<p>فهرست hash ورودی‌های همین HTML در phase-1-report-inputs.json کنار آن تولید می‌شود. این گزارش برای خواندن به آن فایل یا سرور احتیاج ندارد؛ آن فایل برای بازبینی منشأ و ساخت دوباره است. پرونده‌های اصلی رکورد، XML و runner، تصاویر واقعی و source/schema در بستهٔ محلی همراه‌اند. محتوای خصوصی .local یا dump پایگاه داخل گزارش یا بسته نیست.</p></section>')
    sections.append('<section id="font-license"><h2>۱۲. قلم و مجوز</h2><p>قلم Vazirmatn محلی در خود این HTML جاسازی شده است. مجوز اصلی قلم بدون تغییر در ادامه حفظ شده و به CDN وابسته نیست.</p>' + pre(license_text) + '</section>')
    css = '''@font-face{font-family:Vazirmatn;src:url(data:font/woff2;base64,FONT_DATA) format("woff2");font-weight:100 900;font-display:swap}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f2f5f5;color:#182e39;font:16px/1.95 Vazirmatn,Tahoma,sans-serif}main{max-width:1160px;margin:auto;padding:28px}h1,h2,h3,h4{line-height:1.5;color:#103d4b}h1{font-size:2.65rem;margin:.2em 0}h2{font-size:1.65rem;border-block-end:2px solid #d9e7e7;padding-block-end:12px}h3{font-size:1.14rem;margin-block-start:30px}p{margin:1em 0}section,.cover{background:white;padding:32px;margin-block-end:24px;border:1px solid #dce6e6;border-radius:14px}.cover{border-block-start:8px solid #147f82}.eyebrow{color:#147f82;font-weight:700}.subtitle{font-size:1.25rem}.notice{padding:18px;border-inline-start:5px solid #aa7422;background:#fff8e9;border-radius:5px;margin-block:20px}.muted,small{color:#536a74;font-size:.83rem}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-block:26px}.metrics div{background:#edf6f6;border-radius:8px;padding:15px;text-align:center}.metrics strong{display:block;font-size:2rem;color:#116e72}.metrics span{font-size:.86rem}nav{display:flex;flex-wrap:wrap;gap:8px;padding:0 0 24px}nav a{background:#e2eeee;border-radius:20px;padding:6px 15px;text-decoration:none;color:#154c5b}a{color:#086b75}code,pre{font-family:ui-monospace,Consolas,monospace;direction:ltr;unicode-bidi:isolate;font-size:.83em}code{overflow-wrap:anywhere}pre{text-align:left;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.65;background:#edf3f5;border:1px solid #dbe5e8;border-radius:8px;padding:16px}.table-wrap{width:100%;margin-block:18px}table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:.88rem}th,td{border:1px solid #d7e1e4;padding:10px;vertical-align:top;overflow-wrap:anywhere;text-align:start}th{background:#e8f1f3;color:#103d4b}tbody tr:nth-child(even){background:#f7fafb}figure{margin:20px 0;padding:12px;border:1px solid #dce7e8;background:#fff;border-radius:9px;break-inside:avoid}figure img{display:block;width:100%;height:auto;object-fit:contain;max-height:1050px}figcaption{font-size:.9rem;font-weight:600;margin-block-start:12px}figure small{display:block;text-align:left;overflow-wrap:anywhere;line-height:1.5;margin-block-start:6px}.gallery{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}.gallery figure{margin:0}.gallery img{max-height:820px}.catalog{margin-block:24px;border-block-start:2px solid #dce7e8;padding-block-start:8px}.constraints{direction:ltr;text-align:left;line-height:1.5;font-size:.86rem}.constraints p{margin:.8em 0}ol{padding-inline-start:26px}li{margin-block:12px}footer{text-align:center;padding:24px;color:#536a74}@media(max-width:700px){main{padding:12px}section,.cover{padding:18px;border-radius:10px}h1{font-size:1.85rem}h2{font-size:1.35rem}.metrics{grid-template-columns:1fr 1fr}.gallery{grid-template-columns:1fr}th,td{padding:7px;font-size:.8rem}pre{padding:11px;font-size:.72rem}}@page{size:A4;margin:16mm}@media print{html{scroll-behavior:auto}body{background:white;color:#152e38;font-size:10pt;line-height:1.65}main{max-width:none;padding:0}nav{display:none}section,.cover{border:0;border-radius:0;padding:0;margin-block-end:14mm;break-before:page}.cover{break-before:auto;border-block-start:5px solid #147f82;padding-block-start:10mm}h1{font-size:26pt}h2{font-size:17pt;break-after:avoid}h3,h4{break-after:avoid}p,li{orphans:3;widows:3}.metrics{grid-template-columns:repeat(4,1fr)}.metrics strong{font-size:20pt}.gallery{display:block}.gallery figure{margin-block:8mm}figure img{max-height:205mm;width:100%}.gallery img{max-height:180mm}figure{break-inside:avoid;border:1px solid #cbd7da}table{font-size:8pt}th,td{padding:5px}thead{display:table-header-group}tr{break-inside:avoid}pre{font-size:7.5pt;white-space:pre-wrap;break-inside:auto}.constraints{font-size:8pt}.catalog{break-before:auto}a{color:inherit;text-decoration:none}.notice{background:#fff8e9;border:1px solid #c69a53}footer{font-size:8pt}}'''.replace("FONT_DATA", font)
    html = '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="گزارش مستقل و آفلاین فاز اول پلتفرم مربیگری تناسب اندام"><title>گزارش فاز اول پلتفرم مربیگری تناسب اندام</title><style>' + css + '</style></head><body><main>' + "\n".join(sections) + '<footer>نسخهٔ محلی برای بررسی · بدون ادعای پذیرش دانشگاهی · EXT-01 / EXT-02 حل نشده</footer></main></body></html>'
    report = OUTPUT / "phase-1-professor-report.html"
    report.write_text(html, encoding="utf-8")
    manifest = {"generated_utc": generated, "release_identifier": release_id, "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
        "files": [{"path": name, "sha256": digest} for name, digest in sorted(INPUTS.items())],
        "scope": "Public local evidence/assets only; private credentials excluded; no Git release or acceptance claim"}
    (OUTPUT / "phase-1-report-inputs.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"report": str(report.relative_to(ROOT)), "bytes": report.stat().st_size,
        "input_files": len(INPUTS), "backend_cases": backend, "host_cases_overlap": host, "frontend_unit_cases": unit,
        "report_sha256": manifest["report_sha256"]}))


if __name__ == "__main__":
    main()
