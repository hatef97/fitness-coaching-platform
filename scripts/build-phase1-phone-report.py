"""Build the CP1-01 offline report from public, executed phone-candidate evidence."""
import base64
from datetime import datetime, timezone
import hashlib
from html import escape
import importlib.util
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("phase1_report", ROOT / "scripts/build-phase1-report.py")
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)
read_bytes, read_json = report.read_bytes, report.read_json
code, pre, table, figure = report.code, report.pre, report.table, report.figure
CUMULATIVE = "docs/verification/cp1-01/cumulative/"
P19 = "docs/verification/p1-019/"


def section(identifier, title, body):
    return f'<section id="{identifier}"><h2>{escape(title)}</h2>{body}</section>'


def markdown(text):
    """Render this static runbook's prose/code/lists with all raw HTML escaped."""
    blocks = []
    fenced = None
    for line in text.splitlines():
        if line.startswith("```"):
            if fenced is None:
                fenced = []
            else:
                blocks.append(pre("\n".join(fenced)))
                fenced = None
        elif fenced is not None:
            fenced.append(line)
        elif line.startswith("#"):
            blocks.append('<h3 dir="auto">' + escape(line.lstrip("# ")) + "</h3>")
        elif line.strip():
            rendered = escape(line)
            rendered = re.sub(r"`([^`]+)`", r'<code dir="ltr">\1</code>', rendered)
            rendered = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", rendered)
            rendered = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'\1 (<code dir="ltr">\2</code>)', rendered)
            blocks.append('<p dir="auto">' + rendered + "</p>")
    if fenced is not None:
        raise ValueError("Runbook has an unclosed command block")
    return "\n".join(blocks)


def main():
    backend = report.junit("docs/verification/p1-017/cp1-final-application-regression.xml")
    host = report.junit(CUMULATIVE + "final-host.xml")
    unit_result = report.successful_record(CUMULATIVE + "final-frontend-unit.json")
    unit = int(re.search(r"Tests\s+(\d+)\s+passed", re.sub(r"\x1b\[[0-9;]*m", "", unit_result["stdout"]))[1])
    for name in ("python-dependency-audit.json", "frontend-dependency-audit.json"):
        report.successful_record(CUMULATIVE + name)
    for name in ("final-typecheck.json", "navigation-frontend-image-build.json", "current-phone-timing.json", "authenticated-surfaces-complete.json"):
        report.successful_record(P19 + name)
    schema = read_json(CUMULATIVE + "phone-schema.json")
    ledger = read_json("docs/releases/phase-1-acceptance.json")
    accounts = read_json("docs/demo/phase-1-phone-demo-accounts.json")
    identity = read_json(P19 + "runtime-source.json")
    human = read_json(CUMULATIVE + "human-review.json")
    timings = read_json(P19 + "phone-request-timing-observations.json")
    surfaces = [item for role in ("athlete", "coach")
                for item in read_json(P19 + f"authenticated-surfaces-complete/{role}.json")["observations"]]
    if human["status"] != "passed-human-review":
        raise ValueError("The owner human018gate has not passed")
    if identity["mismatches"] or identity["database"] != "fcp_phone_demo":
        raise ValueError("Runtime/source identity not established")
    for name in ("docs/specifications/phase-1-srs-v1.1.md", "docs/specifications/phase-1-amendment-01-phone-ui-proposal.md",
                 "docs/architecture/phase-1-delivered-architecture.md", "docs/architecture/phase-1-use-cases.md",
                 "docs/architecture/phase-1-activities.md", "docs/database/phase-1-physical-erd.md",
                 "docs/database/phase-1-planned-conceptual-erd.md", "docs/database/phase-1-migrations.md",
                 "docs/api/phase-1-contract.md", "docs/api/phase-1-openapi.json",
                 CUMULATIVE + "browser-privacy-incident.md", CUMULATIVE + "reviews.md",
                 CUMULATIVE + "independent-reproduction/README.md"):
        read_bytes(name)
    font = base64.b64encode(read_bytes("frontend/public/fonts/Vazirmatn.woff2")).decode("ascii")
    license_text = read_bytes("frontend/public/fonts/OFL.txt").decode("utf-8")
    generated = datetime.now(timezone.utc).isoformat()
    release = ledger["release_identifier"]
    blocks = [f'''<header class="cover"><p class="eyebrow">پروژهٔ کارشناسی مهندسی نرم‌افزار · فاز اول · هم‌قدم</p>
<h1>پلتفرم مربیگری تناسب اندام</h1><p class="subtitle">رابط بازطراحی‌شدهٔ فارسی و احراز هویت نمایشی با شمارهٔ همراه</p>
<p>{code(release)} · کاندیدای محلی ثبت‌نشده در Git</p>
<div class="notice"><strong>دامنهٔ فنی مصوب فاز اول تکمیل و تطبیق شده است؛ پذیرش دانشگاهی بی‌قید ادعا نمی‌شود.</strong> ۴۴ مجموعه شامل ۴۲ پذیرش فنی و دو مورد فنی با قید دانشگاهی است. مالک پروژه بررسی انسانی گزارش مبنای ۴۶صفحه‌ای را تأیید کرده است. EXT-01 و EXT-02 حل نشده‌اند. نمایش کد دانشگاهی اثبات مالکیت شماره نیست؛ ورود تلفنی محیط مستقر تا تصویب SMS واقعی در دسترس نیست.</div>
<div class="metrics"><div><strong>{backend}</strong>آزمون PostgreSQL و برنامه</div><div><strong>{host}</strong>آزمون میزبان؛ دارای هم‌پوشانی</div><div><strong>{unit}</strong>آزمون واحد رابط</div><div><strong>18</strong>جدول فیزیکی واقعی</div></div>
<p class="muted">زمان ساخت {code(generated)}؛ تاریخ و فرمان هر آزمون در رکورد خودش محفوظ است.</p></header>''']
    blocks.append('<nav aria-label="فهرست گزارش">' + "".join(f'<a href="#{key}">{label}</a>' for key, label in [
        ("scope", "دامنه"), ("requirements", "نیازمندی‌ها"), ("architecture", "معماری"), ("database", "داده"),
        ("verification", "آزمون‌ها"), ("screenshots", "تصاویر"), ("demonstration", "راه‌اندازی"), ("limitations", "محدودیت‌ها")]) + '</nav>')
    blocks.append(section("scope", "۱. هدف، دامنه و اصلاح مصوب", '''
<p>این فاز، ثبت‌نام و ورود ورزشکار و مربی، پروفایل پایه، تکمیل و ویرایش نام، داشبورد هر نقش، بازگردانی و خروج نشست و مدیریت مستقل با گذرواژه و TOTP و بازیابی کنترل‌شده را ارائه می‌کند. داده‌ها از Django و PostgreSQL واقعی می‌آیند؛ آمار و قابلیت مربیگری ساختگی وجود ندارد.</p>
<p>CP1-01 v1.0 اصلاح جدید و مصوب مالک پروژه است؛ نقص تصمیم قبلی یا بخشی از نیازمندی اولیه معرفی نمی‌شود. رابط با Next.js، React، TypeScript، CSS Modules و Vazirmatn بازطراحی شده و احراز عمومی ایمیلی با شمارهٔ همراه ایرانی جایگزین شده است. ۱۸ مجموعه‌سناریو اصلاح و ۲۶ مجموعه بازآزمایی می‌شوند؛ تمام ۴۴ شناسه ثابت‌اند. SRS v1.1 متن فعلی است و v1.0 و شواهد ایمیلی فقط سابقه‌اند.</p>
<p>نقشه و کشف مکانی در کل ترم خارج از دامنه است. همکاری، پرداخت، برنامهٔ تمرین/غذا، ارزیابی پزشکی، چت، رتبه‌بندی و بررسی مدارک مربی در این فاز پیاده نشده‌اند. نمودار Planned تعهد به پیاده‌سازی این موارد در فاز اول نیست.</p>'''))
    titles = report.TITLES.copy()
    for index, value in {1: "اعتبارسنجی و یکسان‌سازی شمارهٔ همراه ایرانی", 2: "یکتایی شماره و حفظ ایمیل‌های قبلی در PostgreSQL",
                         8: "کد واقعی نمایشی محلی؛ بدون ادعای مالکیت", 26: "محدودیت بازیابی شماره و ورود مجدد کاربران قدیمی"}.items():
        titles[index] = value
    rows = [[code(item["acceptance_id"]) + "<br>" + code(item["requirement_id"]), escape(titles[index]),
             escape(item["status_fa"])] for index, item in enumerate(ledger["scenarios"])]
    assert len(rows) == 44
    blocks.append(section("requirements", "۲. ردگیری ۴۴ مجموعه‌سناریو", '<p>هر ردیف یک مجموعه است، نه یک آزمون. تطبیق بندهای مصوب، شناسهٔ آزمون‌های واقعاً اجراشده و شواهد در phase-1-acceptance.json ثبت است: ۴۲ پذیرش فنی، دو مورد فنی با قید EXT-01/02، بدون شکست فنی باز. نتیجهٔ ایمیل قدیمی شاهد احراز شمارهٔ جدید نیست و تکمیل فنی به معنی پذیرش استاد نیست.</p>' + table(["شناسه", "موضوع", "وضعیت واقعی"], rows)))
    blocks.append(section("interfaces", "۳. صفحات و مسئولیت‌ها", table(["مسیر یا ماژول", "رفتار واقعی"], [
        [code('/register') + ' / ' + code('/sign-in'), "شماره، نقش عمومی ثبت‌نام، درخواست و بررسی کد واقعی؛ نمایش موقت فقط برای شمارهٔ مصنوعی مجاز"],
        [code('/complete-profile') + ' / ' + code('/account/profile'), "تکمیل/ویرایش نام، نمایش شماره و روش تأیید و عدم اثبات مالکیت؛ سایر فیلدها فقط‌خواندنی"],
        [code('/athlete/dashboard') + ' / ' + code('/coach/dashboard'), "دادهٔ حساب واقعی، ناوبری متناسب با نقش و وضعیت مربی تأییدنشده"],
        [code('/admin/login/') + ' / ' + code('/admin/security/'), "ورود مستقل گذرواژه/TOTP، ثبت کنترل‌شده و کد اضطراری؛ بدون مسیر تلفنی مدیر"],
        [code('/admin/api-docs/') + ' / ' + code('/api/v1/'), "Swagger پشت MFA و APIهای عمومی با CSRF و مجوز مستقل بک‌اند"],
        [code('accounts / public_auth / admin_security / security_audit'), "هویت و پروفایل، OTP و نشست، امنیت مدیر، ثبت رویداد محدود و بدون راز"]])))
    diagrams = [
        ("phase-1-architecture.svg", "معماری واقعی و مرز محلی نمایش دانشگاهی"),
        ("phase-1-use-cases.svg", "موارد کاربرد فاز اول؛ اپراتور نقش حساب عمومی نیست"),
        ("phase-1-public-activity.svg", "فعالیت شماره و کد نمایشی و پروفایل"),
        ("phase-1-admin-activity.svg", "ورود و بازیابی مستقل مدیر"),
    ]
    blocks.append(section("architecture", "۴. معماری و جریان‌ها", '''<p>مونولیت ماژولار Django با PostgreSQL مرجع قطعی داده و نشست، Redis برای محدودیت سوءاستفاده، Next.js برای رابط و Caddy برای مبدأ مشترک اجرا می‌شود. worker باقی‌مانده فقط نگهداری و outbox ایمیلی تاریخی را پردازش می‌کند؛ ارسال SMS انجام نمی‌دهد. کنترل مالکیت و نقش، مستقل از ظاهر رابط در بک‌اند اعمال می‌شود.</p>''' + "".join(figure("docs/architecture/diagrams/" + path, caption, True) for path, caption in diagrams)))
    database = '''<p>۱۸ جدول واقعی شامل ۳ جدول دامنه، ۶ جدول امنیت برنامه و ۹ جدول چارچوب/اتصال است. User سفارشی جزو دامنه است. این عدد تفسیر الزام ۱۲ جدول دانشگاه را حل نمی‌کند. accounts/0005 و public_auth/0003 افزایشی‌اند: شمارهٔ یکتا و nullable، ایمیل قدیمی nullable و یکتای غیرخالی، نوع هویت و زمان تأیید نمایشی جدا از مالکیت واقعی.</p>
<p>UUID، ایمیل، پروفایل، MFA مدیر و نشست‌های قدیمی بدون حذف یا حدس شماره حفظ می‌شوند. هیچ پایگاه قدیمی به ورود تلفنی قطع نشده است. یک محیط خالی جداگانه با مایگریشن کامل ساخته شد؛ آزمون populated/fresh و برگشت مایگریشن فقط در پایگاه آزمون علامت‌گذاری‌شده اجرا شده است. سرویس مجوز DDL یا تغییر/حذف audit ندارد.</p>'''
    database += figure("docs/architecture/diagrams/phase-1-physical-overview.svg", "ERD فیزیکی فعلی؛ کاتالوگ کامل در ادامه", True)
    database += figure("docs/architecture/diagrams/phase-1-conceptual-planned.svg", "ERD مفهومی Planned؛ قابلیت‌های آینده اجرا نشده‌اند", True)
    database += '<h3>کاتالوگ مشاهده‌شدهٔ PostgreSQL؛ بدون مقادیر داده</h3>'
    for item in schema["tables"]:
        fields = [[code(c["name"]), code(c["type"]), "بله" if c["nullable"] == "YES" else "خیر",
                   code(c["default"]) if c["default"] is not None else "بدون پیش‌فرض SQL"] for c in item["columns"]]
        database += '<article class="catalog"><h4>' + code(item["table"]) + '</h4>' + table(["ستون", "نوع", "NULL", "پیش‌فرض SQL"], fields)
        database += '<div class="constraints">' + "".join('<p>' + code(c["name"]) + '<br>' + code(c["definition"]) + '</p>' for c in item["constraints"]) + '</div></article>'
    blocks.append(section("database", "۵. پایگاه‌داده و مایگریشن", database))
    blocks.append(section("security", "۶. امنیت و محدودیت نمایش کد", '''
<p>ورودی 09xxxxxxxxx و +989xxxxxxxxx و ارقام فارسی/عربی پس از trim به E.164 تبدیل می‌شود؛ فاصلهٔ داخلی، separator، کشور دیگر، تلفن ثابت و نویسهٔ کنترل رد می‌شوند. PostgreSQL یکتایی شمارهٔ canonical را اعمال می‌کند. حساب تلفنی ایمیل جعلی ندارد؛ مدیر با ایمیل مستقل باقی می‌ماند.</p>
<p>کد واقعی هشت‌رقمی، پنج‌دقیقه‌ای و یک‌بارمصرف است، با سقف پنج خطا و cooldown شصت‌ثانیه. نرخ هر شماره/هدف ۵ درخواست در ۱۵ دقیقه و ۲۰ در روز، نرخ IP مشترک ۲۰ در ۱۵ دقیقه و ۱۰۰ در روز و بررسی کد ۳۰ در ۱۵ دقیقه است. پاسخ عمومی و decoy صلاحیت حساب را افشا نمی‌کنند. کد فقط در پاسخ گذرای چالش مصنوعی allowlist و زیر فرم است؛ شمارهٔ دلخواه کد دریافت نمی‌کند. محیط دقیق demo/phone-demo و پایگاه جدا و peer واقعی loopback یا edge ثابت کنترل می‌شوند؛ header جعلی کافی نیست. حالت مستقر/production با flag نمایشی رد می‌شود؛ ورود واقعی تلفنی تا تصویب SMS آماده نیست.</p>
<p>JWT دسترسی حداکثر ۳۰۰ ثانیه و فقط در حافظه است. PostgreSQL برای هر مجوز، حساب و نشست فعلی را کنترل می‌کند. refresh تصادفی فقط در کوکی HttpOnly، SameSite=Strict و Path محدود /api/v1/auth/session/ است؛ Q27 Option A بدون rotation، reuse detection یا تمدید لغزان و با عمر مطلق ۲۴ ساعت باقی است. در HTTPS، Secure و نام __Secure-fcp_refresh به‌کار می‌رود. CSRF برای همهٔ عملیات unsafe حفظ شده است.</p>
<p>D18 دو POST بررسی موفق را زیر همان Path قرار می‌دهد تا نشست قبلی معتبر همین مرورگر اتمی باطل و نشست جدید ساخته شود. access و refresh قبلی رد می‌شوند؛ دستگاه مستقل باقی است. کد ناموفق یا CSRF نامعتبر نشست قبلی را باطل نمی‌کند. پاسخ دیررس یا refresh/logout رقابتی نشست باطل‌شده را زنده نمی‌کند؛ پوشش زمان‌بندی‌ها محدود و مشخص است.</p>
<p>مدیر به گذرواژه، هویت و پرچم صحیح و عامل دوم نیاز دارد. TOTP رمز‌شده، replay محافظت‌شده و کد اضطراری HMAC و یک‌بارمصرف است؛ گذرواژه‌تنها امتیاز نمی‌دهد. reset گذرواژه MFA را حفظ ولی نشست‌ها را باطل می‌کند؛ reset MFA ثبت مجدد کنترل‌شده می‌خواهد. اختیار اپراتور فقط در ابزار one-shot، ورودی خصوصی و audit ثبت می‌شود؛ store آن در وب/worker نصب نمی‌شود.</p>
<div class="notice">یک خطای strict-locator در ابزار آزمون، کد موقت مصنوعی را در diagnostic نشان داد. مقدار منتشر نمی‌شود؛ چالش با resend عادی باطل و رد شدن کد قبلی با API واقعی تأیید شد، فایل‌ها پالایش شدند. کل بدنهٔ آزمون خصوصی اکنون خطا را پاک‌سازی و عمومی می‌کند؛ آزمون منفی CLI واقعی با sentinel غیرراز، نبود آن در stdout/JSON محافظت‌شده را بررسی کرده است. وقوع قبلی پنهان یا به «هیچ‌گاه رخ نداده» تبدیل نمی‌شود.</div>'''))
    browser_inputs = [
        ("درخواست/بررسی ثبت‌نام و ورود و تکمیل", CUMULATIVE + "request-profile-browser-corrected-runner.json"),
        ("ورود مجدد هر دو نقش و حالت پروفایل و D18", CUMULATIVE + "returning-login-complete-runner.json"),
        ("بازگردانی، پاسخ دیررس، مبدأ و نماهای واکنش‌گرا", CUMULATIVE + "restoration-foundation-final-runner.json"),
        ("خروج و race و نشست مستقل", CUMULATIVE + "logout-browser-runner.json"),
        ("چرخهٔ واقعی عمومی Chromium", CUMULATIVE + "public-demonstration-browser-runner.json"),
        ("Firefox", CUMULATIVE + "firefox-demonstration-runner.json"),
        ("Linux WebKit", CUMULATIVE + "linux-webkit-demonstration-runner.json"),
        ("بازیابی کنترل‌شده و ثبت تازهٔ مدیر", CUMULATIVE + "operator-recovery-browser-runner.json"),
        ("ورود TOTP و Swagger مدیر", CUMULATIVE + "admin-returning-browser-runner.json"),
        ("HTTPS محلی، Secure/CSRF/refresh/خروج", CUMULATIVE + "phone-tls-browser-runner.json"),
        ("هماهنگی تب‌ها و session replacement", "docs/verification/cp1-01/session-flows/session-coordination-browser-runner.json"),
        ("بازآفرینی مستقل: بازیابی مدیر", CUMULATIVE + "independent-reproduction/operator-recovery-runner.json"),
        ("بازآفرینی مستقل: ورود عامل دوم مدیر", CUMULATIVE + "independent-reproduction/admin-returning-runner.json"),
        ("بازآفرینی مستقل: هر دو نقش عمومی پس از ظرفیت طبیعی", CUMULATIVE + "independent-reproduction/public-final-runner.json"),
        ("صفحات احرازشده و حالت‌ها؛ چیدمان و دسترس‌پذیری", P19 + "authenticated-surfaces-complete-runner.json"),
        ("بازآزمایی پایه و صفحات ورودی بدون مصرف OTP", P19 + "non-otp-surface-regression-runner.json"),
    ]
    verification = table(["مجموعه", "نتیجه", "رکورد"], [["PostgreSQL/برنامه/امنیت", str(backend) + " موفق", code("cp1-final-application-regression.xml")],
        ["میزبان و اعتبارسنجی خالص", str(host) + " موفق؛ هم‌پوشان", code("final-host.xml")],
        ["واحد رابط", str(unit) + " موفق", code("final-frontend-unit.json")],
        ["ساخت و TypeScript پس از اصلاح حداقلی شکستن سطر", "موفق", code("p1-019/navigation-frontend-image-build.json / final-typecheck.json")],
        ["ماتریس زمانی فعلی شماره", code(f"{timings['cases']} cases / {timings['samples']} samples / {timings['min_seconds']*1000:.3f}-{timings['max_seconds']*1000:.3f} ms"), "API واقعی با PostgreSQL/Redis؛ همان شکل پاسخ در همهٔ حالت‌ها؛ مشاهدهٔ محدود، نه تضمین زمان ثابت"],
        ["ممیزی وابستگی Python و npm", "بدون آسیب‌پذیری شناخته‌شده در زمان اجرا", "تضمین آینده یا ممیزی کامل امنیت نیست"]])
    verification += table(["مرورگر", "نتیجه", "شاهد"], [[label, str(report.browser_count(name)) + " موفق", code(name)] for label, name in browser_inputs])
    verification += '''<p>شمارش‌ها هم‌پوشان‌اند و جمع آزمون یکتا ارائه نمی‌شود. خطاهای harness، شکست‌های پیش از اصلاح، HTTP 429 واقعی و اجرای ناتمام در رکوردها باقی‌اند. هیچ limiter پاک/ضعیف نشده؛ پس از ظرفیت طبیعی بازآزمایی شده است. وضعیت Docker با بررسی محدود بازیابی شد؛ kernel یک global OOM در VM دوگیگابایتی ثبت کرده، ولی علت دقیق timeout قطعی نیست. هیچ Engine/WSL restart یا reset داده انجام نشد.</p><p>مشاهدهٔ بصری خودکار/عامل جای بررسی انسانی P1-018 نیست؛ شواهد محلی TLS نیز استقرار یا CA عمومی را ثابت نمی‌کنند. آزمون‌های مهاجرت، هم‌زمانی، TOTP و اختیار اپراتور از طریق PostgreSQL واقعی و ابزارهای موجود اجرا شده‌اند.</p>'''
    verification += '''<p>ممیزی نهایی دو خلأ شواهد یافت: زمان‌بندی مسیر شماره و بررسی دسترس‌پذیری صفحات احرازشده. هر دو با اجرای واقعی تکمیل شدند. بررسی دوم دو سرریز کوچک در سربرگ و ناوبری حساب را در عرض مؤثر ۱۸۰ پیکسل پیدا کرد؛ فقط دو قاعدهٔ شکستن سطر اصلاح شد. ۹۶ مشاهده برای دو نقش، هشت حالت و عرض‌های ۳۶۰/۷۶۸/۱۴۴۰ در مقیاس ۱۰۰ و ۲۰۰درصد ثبت شد؛ کمترین کنتراست متن نمونه ۵٫۷۴ بود. مقیاس دوم، viewport نصف و تراکم پیکسل دوبرابر است؛ ادعای اجرای زوم منوی Chrome یا گواهی جامع WCAG نیست.</p><p>آزمون چیدمان ورزشکار از نشست مستقل ابزار خصوصی محلی برای حساب مصنوعیِ قبلاً تأییدشده با OTP در همین اجرا استفاده کرد؛ حساب یا نقش تازه نساخت و محدودیت‌ها را تغییر نداد. این fixture شاهد تازهٔ ورود OTP نیست. مسیر مربی از ثبت‌نام OTP واقعی استفاده کرد و شواهد احراز واقعی هر دو نقش جدا محفوظ‌اند. خطاهای اولیهٔ ابزار آزمون و اصلاح پاک‌سازی پاسخ معلق ثبت‌اند. هیچ endpoint یا قابلیت احراز تازه‌ای اضافه نشد.</p><p>مالک پروژه گزارش HTML و PDF مبنای ۴۶صفحه‌ای را از نظر فارسی/LTR، نمودار، تصویر، چاپ، راه‌اندازی، شواهد/محدودیت‌ها و نبود راز قابل استفادهٔ قابل مشاهده پذیرفته است. نسخهٔ نهایی فقط وضعیت و نتایج را به‌روز می‌کند؛ همان سبک و قلم و ۱۸ تصویر/نمودار مبنا حفظ و یکسانی آن‌ها خودکار کنترل می‌شود. تأیید انسانی تازه‌ای برای بایت‌های مشتق‌شده جعل نمی‌شود.</p>'''
    blocks.append(section("verification", "۷. نتایج واقعی و شکست‌های محفوظ", verification))
    shots = [
        ("screenshots/foundation/foundation-1440.png", "صفحهٔ اصلی بازطراحی‌شده در دسکتاپ"),
        ("screenshots/request-profile-corrected/registration-1440.png", "ثبت‌نام با شماره؛ پیش از درخواست کد"),
        ("screenshots/request-profile-corrected/login-360.png", "ورود واکنش‌گرا در ۳۶۰ پیکسل؛ بدون کد"),
        ("screenshots/public-demonstration/chromium/athlete-dashboard-1440.png", "داشبورد ورزشکار با اطلاعات واقعی"),
        ("screenshots/public-demonstration/chromium/coach-dashboard-1440.png", "داشبورد مربی و وضعیت تأییدنشده"),
        ("screenshots/public-demonstration/chromium/athlete-dashboard-360.png", "داشبورد ورزشکار در موبایل"),
        ("screenshots/public-demonstration/chromium/coach-dashboard-768.png", "داشبورد مربی در تبلت"),
        ("screenshots/public-demonstration/chromium/athlete-persisted-profile.png", "نام و پروفایل پایدار پس از ویرایش"),
        ("screenshots/restoration-corrected/coach-restored-360.png", "حساب مربی پس از بازگردانی کوکی"),
        ("screenshots/admin-report-detail/read-only-synthetic-admin.png", "نمای جزئیات فقط‌خواندنی مدیر مصنوعی پس از جست‌وجوی واقعی؛ بدون فیلد راز"),
        ("screenshots/admin-returning/permitted-swagger.png", "Swagger پس از گذرواژه و عامل دوم"),
        ("screenshots/local-tls/secure-restored-account.png", "بازگردانی واقعی در HTTPS آزمایشی"),
    ]
    blocks.append(section("screenshots", "۸. تصاویر واقعی برنامه", '<p>تصاویر از برنامهٔ یکپارچه و دادهٔ مصنوعی گرفته شده‌اند؛ mockup نیستند. هنگام نمایش کد واقعی، تصویر گرفته نشده است. UUID/شمارهٔ نمونه credential احراز هویت نیست؛ هیچ OTP یا توکن یا راز مدیر در این گالری قرار نمی‌گیرد.</p><div class="gallery">' + "".join(figure(CUMULATIVE + path, caption) for path, caption in shots) + '</div>'))
    runbook = read_bytes("docs/demo/phase-1-phone-professor-demonstration.md").decode("utf-8")
    public_rows = [[code(a["id"]), code(a["phone"]), escape(a["display_name"]), code(a["role"])] for a in accounts["public_accounts"]]
    demo = '<p>این گزارش تمام فرمان‌های لازم راهنمای فعلی را در خود دارد؛ لینک به سند بیرونی پیش‌نیاز خواندن نیست. توضیح مراحل فارسی است و متن راهنمای مهندسی و فرمان‌های دقیق در ادامه مستقل جاسازی شده است.</p>' + table(["UUID نمونه", "شمارهٔ مصنوعی", "نام پایدار", "نقش"], public_rows)
    demo += '<ol><li>پیش‌نیازهای Docker، Node و uv را آماده کنید؛ دریافت اولیهٔ وابستگی‌ها شبکه می‌خواهد.</li><li>فقط profile مستقل phone-demo را آماده و secrets موجود را حفظ کنید. آماده‌سازی مدیر جدید فایل مصنوعی تازه تولید می‌کند.</li><li>Compose را اعتبارسنجی و تصویرها را بسازید؛ سرویس داده را بالا آورده و مایگریشن افزایشی را اعمال کنید، سپس ابزار one-shot را فقط برای مدیر مصنوعی تازه اجرا کنید.</li><li>backend/frontend/worker/gateway را بالا بیاورید و http://localhost:8087 را باز کنید. فقط این gateway روی loopback منتشر است.</li><li>آزمون بازیابی، سپس ورود مدیر، سپس چرخهٔ عمومی را با سه فرمان جدا اجرا کنید. عامل دوم و دسترسی مدیر فقط خصوصی خوانده می‌شود.</li><li>در ورود عمومی شمارهٔ نمونه را وارد کنید، کد واقعی زیر همان فرم را بخوانید و ارسال کنید؛ نام/نقش/عدم مالکیت، ویرایش پایدار، reload و خروج را در هر دو نقش مشاهده کنید. برای ثبت‌نام از شمارهٔ مصنوعی مجازِ هنوز استفاده‌نشده استفاده کنید.</li><li>پایگاه قدیمی را cutover نکنید؛ کاربر ایمیلی بدون شماره پس از انقضای نشست نمی‌تواند از مسیر عمومی تلفنی دوباره وارد شود. برای هر کاربر واقعی/تأییدنشده تصمیم جدا لازم است.</li></ol>'
    demo += markdown(runbook)
    blocks.append(section("demonstration", "۹. راه‌اندازی و نمایش تکرارپذیر", demo))
    blocks.append(section("limitations", "۱۰. محدودیت‌ها و دروازه‌های باز", '''
<div class="notice"><p>EXT-01: تفسیر دانشگاه از الزام ۱۲ جدول روشن نیست. ۱۸ جدول واقعی یا نمودار Planned به معنی انطباق قطعی نیست.</p><p>EXT-02: تعارض تاریخ تحویل دانشگاه حل نشده؛ تاریخ قطعی یا تمدید مهلت اختراع نشده است.</p></div>
<p>کد نمایشی مالکیت شماره را ثابت نمی‌کند. کنترل محیط، دادهٔ مصنوعی، allowlist و loopback مرز اعتمادند. شمارهٔ واقعی یا محیط عمومی نباید از این مکانیزم استفاده کند؛ SMS واقعی و سیاست مالکیت نیازمند تصویب آینده‌اند. ابزار/میزبان/root خصوصی نیز در مرز اعتماد است.</p>
<p>قدیمی‌ها حفظ شده‌اند، نه به شماره حدسی متصل یا ادغام شده. ۳۳۳ حساب در هفت محیط با شمارش read-only در بررسی بازیابی حفظ بودند؛ دامنهٔ example.test به‌تنهایی برای اعلام مصنوعی بودن هر ردیف کافی نیست. فقط نمونه‌های دارای provenance مشخص‌اند؛ محیط‌های قبلی به ورود تلفنی قطع نشده‌اند.</p>
<p>شکست‌ها، نشت گذرای diagnostic و اصلاح آن، محدودیت‌های نرخ و فشار حافظه ثبت شده‌اند. اسکن مقادیر شناخته‌شده اثبات نبود هر راز یا OCR کامل نیست. raceها همهٔ interleavingهای ممکن را اثبات نمی‌کنند. یک خطای دیرهنگام می‌تواند کد اضطراری مدیر را مصرف ولی امتیاز ندهد؛ بازگردانی دستی آن مجاز نیست.</p>
<p>P1-018 با PASS صریح مالک برای نسخهٔ مبنا تکمیل شده است. تطبیق فنی P1-019، تمام ۴۴ شناسه و هشت تعهد تحویل را با manifest محلی شناسایی می‌کند. این پذیرش گزارش از پذیرش استاد/دانشگاه جداست؛ EXT-01/02 و پذیرش دانشگاهی بی‌قید باز مانده‌اند. فاز دوم آغاز نشده است. commit، branch، merge، tag، push، انتشار یا استقرار انجام نشده است. ظرفیت OTP پیش از دموی زنده باید بررسی شود؛ مصرف آزمون‌ها می‌تواند موقتاً پاسخ ۴۲۹ معتبر ایجاد کند و مجوز پاک‌کردن محدودیت‌ها نیست.</p>'''))
    blocks.append(section("provenance", "۱۱. هویت کاندیدا و منشأ شواهد", '<p>شناسهٔ محلی بالا Git tag نیست. رکوردها فرمان، تاریخ، محیط و manifest قبل/بعد کد عمومی را نگه می‌دارند. همسانی فایل‌های runtime با workspace و تصاویر واقعی در رکورد زیر ثبت است.</p>' + table(["سطح", "هویت واقعی"], [[code(k), code(v)] for k, v in identity["images"].items()]) + '<p>manifest ورودی همین گزارش در phase-1-report-inputs.json کنار HTML با SHA256 تولید می‌شود؛ خواندن آفلاین گزارش به آن وابسته نیست. هیچ فایل خصوصی .local، dump داده یا مقدار credential خوانده و جاسازی نمی‌شود. manifest عمومی نمونه فقط UUID و شمارهٔ مصنوعی و نام و مسیر غیرراز دسترسی خصوصی را معرفی می‌کند.</p>'))
    blocks.append(section("font-license", "۱۲. قلم و مجوز", '<p>قلم Vazirmatn و تمام تصاویر/نمودارها داخل HTML هستند. فایل خارجی، CDN یا JavaScript برای خواندن و چاپ لازم نیست.</p>' + pre(license_text)))
    css = '''@font-face{font-family:Vazirmatn;src:url(data:font/woff2;base64,FONT) format("woff2");font-weight:100 900}*{box-sizing:border-box}body{margin:0;background:#f1f5f2;color:#193b34;font:16px/1.95 Vazirmatn,Tahoma,sans-serif}main{max-width:1160px;margin:auto;padding:28px}h1,h2,h3,h4{line-height:1.6;color:#155e50}h1{font-size:2.5rem}h2{font-size:1.6rem;border-bottom:2px solid #deeadf;padding-bottom:12px}h3{font-size:1.12rem}section,.cover{background:white;border:1px solid #dce5dc;border-radius:14px;padding:30px;margin-bottom:24px}.cover{border-top:8px solid #176650}.eyebrow,.muted,small{color:#52665f}.subtitle{font-size:1.2rem}.notice{padding:16px;border-inline-start:5px solid #9c741c;background:#faf7e9;margin:20px 0}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.metrics div{padding:15px;background:#e9f2e9;text-align:center;border-radius:8px}.metrics strong{display:block;font-size:2rem}nav{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0}a{color:#155e50}code,pre{direction:ltr;unicode-bidi:isolate;font:0.82em/1.7 Consolas,monospace}code{overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;text-align:left;background:#eef3f1;padding:14px;border:1px solid #d9e4df;border-radius:8px}.table-wrap{width:100%;margin:18px 0}table{width:100%;table-layout:fixed;border-collapse:collapse;font-size:.85rem}th,td{padding:9px;border:1px solid #d5e0d9;text-align:start;vertical-align:top;overflow-wrap:anywhere}th{background:#e8f0eb}tr:nth-child(even){background:#f7faf8}figure{margin:20px 0;padding:12px;border:1px solid #d9e3dd;border-radius:8px;break-inside:avoid}figure img{display:block;width:100%;height:auto;max-height:1100px;object-fit:contain}figcaption{font-size:.88rem;font-weight:600;margin-top:12px}figure small{display:block;text-align:left;direction:ltr;overflow-wrap:anywhere;font-size:.65rem}.gallery{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}.gallery figure{margin:0}.gallery img{max-height:880px}.catalog{border-top:2px solid #d5e3d8;margin-top:24px}.constraints{direction:ltr;text-align:left;font-size:.8rem}p,li{overflow-wrap:anywhere}footer{text-align:center;color:#52665f;padding:20px}@media(max-width:700px){main{padding:12px}section,.cover{padding:17px}h1{font-size:1.8rem}h2{font-size:1.3rem}.gallery{grid-template-columns:1fr}.metrics{grid-template-columns:1fr 1fr}td,th{padding:6px;font-size:.73rem}pre{font-size:.68rem}}@page{size:A4;margin:16mm}@media print{body{background:white;color:#193b34;font-size:10pt;line-height:1.7}main{padding:0;max-width:none}nav{display:none}section,.cover{border:0;border-radius:0;padding:0;margin-bottom:12mm;break-before:page}.cover{break-before:auto;border-top:5px solid #176650;padding-top:10mm}h1{font-size:26pt}h2{font-size:17pt;break-after:avoid}h3,h4{break-after:avoid}p,li{orphans:3;widows:3}.gallery{display:block}.gallery figure{margin:7mm 0}.gallery img{max-height:180mm}figure img{max-height:200mm}figure{break-inside:avoid}table{font-size:8pt}th,td{padding:5px}thead{display:table-header-group}tr{break-inside:avoid}pre{font-size:7.3pt;break-inside:auto}.constraints{font-size:7.5pt}.metrics{grid-template-columns:repeat(4,1fr)}a{text-decoration:none;color:inherit}}'''.replace("FONT", font)
    html = '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>گزارش فاز اول مربیگری تناسب اندام — CP1-01</title><style>' + css + '</style></head><body><main>' + "\n".join(blocks) + '<footer>تحویل فنی محلی · تأیید انسانی نسخهٔ مبنا ثبت شد · EXT-01 / EXT-02 و پذیرش دانشگاهی باز است · فاز دوم آغاز نشده</footer></main></body></html>'
    output = ROOT / "docs/reports/phase-1-professor-report.html"
    output.write_text(html, encoding="utf-8")
    manifest = {"generated_utc": generated, "release_identifier": release,
                "report_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
                "files": [{"path": name, "sha256": digest} for name, digest in sorted(report.INPUTS.items())],
                "scope": "CP1-01 finaltechnicaldelivery; human018approvedoriginalpair; status/verification derivative with identicalstyle/18assets; EXT-01/02unresolved, no professoracceptance orPhase2"}
    output.with_name("phase-1-report-inputs.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": output.relative_to(ROOT).as_posix(), "bytes": output.stat().st_size,
                      "input_files": len(report.INPUTS), "images": 18, "requirements": len(rows),
                      "sha256": manifest["report_sha256"]}))


if __name__ == "__main__":
    main()
