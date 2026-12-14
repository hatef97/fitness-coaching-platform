"""Static, offline report diagrams; no application or schema changes."""
from html import escape
import re


def figure(identifier, title, size, nodes, edges):
    """Explicit orthogonal routes keep labels and node boxes separate."""
    parts = [f'<figure class="diagram" id="{identifier}"><svg role="img" aria-label="{escape(title)}" '
             f'viewBox="0 0 {size[0]} {size[1]}" xmlns="http://www.w3.org/2000/svg" dir="ltr">',
             '<defs><marker id="arrow-'+identifier+'" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8" fill="#126052"/></marker></defs>']
    for path, label, x, y in edges:
        parts.append(f'<path d="{path}" fill="none" stroke="#126052" stroke-width="2" marker-end="url(#arrow-{identifier})"/>')
        if label:
            parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="15" fill="#183943" stroke="white" stroke-width="5" paint-order="stroke">{escape(label)}</text>')
    for x, y, width, lines in nodes:
        height = 32 + 24 * len(lines)
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="9" fill="#eef3ed" stroke="#126052"/>')
        for i, line in enumerate(lines):
            parts.append(f'<text x="{x+width/2}" y="{y+27+i*24}" text-anchor="middle" font-size="{17 if i == 0 else 15}" fill="#183943">{escape(line)}</text>')
    parts.append('</svg><figcaption>'+escape(title)+'</figcaption></figure>')
    return ''.join(parts)


def architecture():
    return figure('component-architecture', 'نمودار اجزای واقعی؛ پیکان جهت درخواست یا عملیات را نشان می‌دهد، نه زنجیرهٔ عبور همهٔ ترافیک', (850, 790), [
        (285, 10, 280, ['Browser', 'Persian RTL / memory-only JWT']),
        (285, 150, 280, ['Caddy', 'Loopback shared origin :8087']),
        (15, 320, 280, ['Next.js', 'Pages / static UI']),
        (435, 320, 390, ['Django / DRF / ASGI', 'Auth + domain + private file gateway']),
        (15, 505, 240, ['Redis', 'Abuse counters']),
        (305, 505, 240, ['PostgreSQL', 'App + ALL local Mock state']),
        (595, 505, 240, ['Private SILO', 'Encrypted S3 objects']),
        (15, 695, 370, ['Worker: run_phase2_work', 'Deadlines / retries / refund / cleanup']),
        (435, 695, 390, ['Operator commands', 'Matched backup / isolated restore']),
    ], [
        ('M425 90V150','HTTP',465,125),
        ('M330 230V270H155V320','UI routes',215,265),
        ('M520 230V270H630V320','/api/*, /admin/*',665,265),
        ('M500 400V450H135V505','Rate limits',205,445),
        ('M630 400V470H425V505','SQL',468,466),
        ('M760 400V505','Private file IO',760,454),
        ('M200 695V640H365V585','SQL',285,635),
        ('M300 695V655H675V585','S3 cleanup',530,650),
        ('M540 695V620H485V585','Read / new restore target',570,615),
        ('M760 695V585','S3 checkpoint IO',760,636),
    ])


def domain_erd(schema):
    # Every rendered relation must exist in the recorded SELECT-only catalog.
    def relation(parent, child, fk, cardinality):
        expected = f'FOREIGN KEY ({fk}) REFERENCES {parent}(id)'
        assert any(c['table'] == child and c['kind'] == 'f' and expected in c['definition'] for c in schema['constraints']), expected
        col = next(c for c in schema['columns'] if c['table'] == child and c['name'] == fk)
        unique = any(c['table'] == child and c['kind'] == 'u' and c['definition'] == f'UNIQUE ({fk})' for c in schema['constraints'])
        actual = ('0..1' if col['nullable'] else '1') + ' : ' + ('0..1' if unique else '0..N')
        assert cardinality == actual, (child, fk, cardinality, actual)
        return cardinality

    def edge(parent, child, fk, card, route, x, y):
        return (route, relation(parent, child, fk, card), x, y)

    core = [
        (20, 15, 320, ['accounts_user', 'PK id']),
        (470, 15, 320, ['accounts_coachprofile', 'PK id / FK, UK user_id']),
        (20, 200, 320, ['accounts_athleteprofile', 'PK id / FK, UK user_id']),
        (470, 200, 320, ['coaching_coachoffering', 'PK id / FK, UK coach_profile_id']),
        (20, 390, 320, ['engagements_engagement', 'FK athlete_profile_id', 'FK offering_id / package_id']),
        (470, 390, 320, ['coaching_servicepackage', 'PK id / FK offering_id']),
        (20, 590, 320, ['assessments_assessmentsection', 'PK id / FK engagement_id']),
        (470, 590, 320, ['assessments_consentgrant', 'FK section_id', 'FK recipient_offering_id']),
        (20, 780, 320, ['assessments_attachment', 'PK id / FK section_id']),
    ]
    e = edge
    core_edges = [
        e('accounts_user','accounts_coachprofile','user_id','1 : 0..1','M340 55H470',405,45),
        e('accounts_user','accounts_athleteprofile','user_id','1 : 0..1','M180 95V200',225,155),
        e('accounts_coachprofile','coaching_coachoffering','coach_profile_id','1 : 0..1','M630 95V200',675,155),
        e('accounts_athleteprofile','engagements_engagement','athlete_profile_id','1 : 0..N','M180 280V390',225,350),
        e('coaching_coachoffering','coaching_servicepackage','offering_id','1 : 0..N','M630 280V390',675,350),
        e('coaching_coachoffering','engagements_engagement','offering_id','1 : 0..N','M470 240H400V425H340',400,325),
        e('coaching_servicepackage','engagements_engagement','package_id','1 : 0..N','M470 460H340',405,450),
        e('engagements_engagement','assessments_assessmentsection','engagement_id','1 : 0..N','M180 494V590',225,550),
        e('assessments_assessmentsection','assessments_attachment','section_id','1 : 0..N','M180 670V780',225,733),
        e('assessments_assessmentsection','assessments_consentgrant','section_id','1 : 0..N','M340 630H470',405,620),
        e('coaching_coachoffering','assessments_consentgrant','recipient_offering_id','1 : 0..N','M790 240H825V645H790',790,552),
    ]
    finance = [
        (20, 15, 320, ['engagements_engagement', 'PK id']),
        (20, 200, 320, ['finance_invoice', 'PK id / FK, UK engagement_id', 'FK primary_charge_event_id (nullable)']),
        (470, 200, 320, ['finance_paymentattempt', 'PK id / FK invoice_id']),
        (470, 420, 320, ['finance_providerevent', 'PK id / FK invoice_id', 'FK attempt_id / charge_event_id']),
        (20, 655, 320, ['finance_ledgerposting', 'FK invoice_id / provider_event_id', 'FK source_charge_event_id']),
        (470, 655, 320, ['finance_refundobligation', 'FK invoice_id / charge_event_id', 'FK confirmed_event_id (nullable)']),
    ]
    finance_edges = [
        e('engagements_engagement','finance_invoice','engagement_id','1 : 0..1','M180 95V200',225,155),
        e('finance_invoice','finance_paymentattempt','invoice_id','1 : 0..N','M340 240H470',405,230),
        e('finance_paymentattempt','finance_providerevent','attempt_id','0..1 : 0..N','M630 280V420',696,355),
        e('finance_invoice','finance_providerevent','invoice_id','1 : 0..N','M340 275H390V455H470',405,380),
        e('finance_invoice','finance_ledgerposting','invoice_id','1 : 0..N','M150 304V655',205,565),
        e('finance_providerevent','finance_ledgerposting','source_charge_event_id','1 : 0..N','M470 490H290V655',350,480),
        e('finance_providerevent','finance_refundobligation','charge_event_id','1 : 0..1','M630 524V655',680,600),
        e('finance_invoice','finance_refundobligation','invoice_id','1 : 0..N','M340 300H365V590H510V655',400,582),
    ]
    return (figure('domain-erd-core','ERD دامنه: هویت، خدمت، همکاری و ارزیابی؛ جهت پیکان از والد به فرزندِ دارای FK', (850, 880), core, core_edges) +
            figure('domain-erd-finance','ERD مالی: روابط اصلی واقعی؛ هر برچسب نسبت والد : فرزند است', (850, 785), finance, finance_edges) +
            '<p>راهنما: PK کلید اصلی، FK کلید خارجی، UK یکتایی؛ 0..N یعنی صفر یا چند ردیف. اعداد از nullability و UNIQUE واقعی کاتالوگ گرفته شده‌اند. '
            'برای خوانایی همهٔ FKها در این دو نما رسم نشده‌اند: primary_charge_event_id و confirmed_event_id به finance_providerevent، '
            'provider_event_id به همان جدول و charge_event_id در ProviderEvent به خودش اشاره می‌کنند؛ کاتالوگ کامل مرجع همهٔ روابط است. '
            'finance_mocktransaction پشتیبان مستقل Mock با parent_charge_id به خودش مرتبط است؛ اتصال فرضی به PaymentAttempt رسم نشده است. '
            'هر AssessmentSection یک kind دارد؛ قید مرکب engagement_id + kind از چند بخش هم‌نوع جلوگیری می‌کند.</p>')


def lifecycle():
    return (figure('engagement-state-machine','چرخهٔ پیاده‌سازی‌شدهٔ خدمت؛ حالت‌های پایانی بازگشت ندارند و حالت مالی محسوب نمی‌شوند', (850, 870), [
        (20, 20, 300, ['REQUESTED', 'No capacity reservation']),
        (520, 20, 300, ['REJECTED', 'COACH_REJECTION']),
        (520, 190, 300, ['RESPONSE_EXPIRED', 'RESPONSE_DEADLINE']),
        (20, 260, 300, ['ACCEPTED', 'Capacity occupied / invoice frozen']),
        (520, 390, 300, ['PAYMENT_EXPIRED', 'PAYMENT_DEADLINE']),
        (20, 510, 300, ['ACTIVE', 'Backend-confirmed primary payment']),
        (520, 640, 300, ['UNFULFILLED', 'TERM_UNFULFILLED']),
        (20, 755, 300, ['CANCELLED', 'closure_reason identifies cause']),
    ], [
        ('M320 60H520','Coach rejects',420,48),
        ('M320 88H405V230H520','72h response deadline',437,165),
        ('M170 100V260','Coach accepts',240,190),
        ('M320 305H435V430H520','48h payment deadline',445,366),
        ('M170 340V510','Verified payment',245,445),
        ('M320 550H425V680H520','Term ends; no program',440,623),
        ('M170 590V755','Either party cancels',270,710),
        ('M20 70H5V795H20','',0,0),
        ('M20 310H12V770H20','',0,0),
    ]) + '<p>شاخهٔ کناری <bdi dir="ltr">REQUESTED → CANCELLED</bdi>: انصراف ورزشکار با <bdi>ATHLETE_WITHDRAWAL</bdi>. '
          'شاخهٔ <bdi dir="ltr">ACCEPTED → CANCELLED</bdi>: لغو یکی از طرفین؛ <bdi>ACTIVE</bdi> نیز همین امکان را دارد. '
          'در همهٔ حالت‌های باز، از دست‌رفتن صلاحیت/غیرفعال‌شدن یا کشف سن نامجاز به CANCELLED می‌رسد. '
          'پس‌گرفتن یا حذف رضایت اولیهٔ ضروری نیز با تأیید پیامد، بسته‌شدن canonical را اعمال می‌کند؛ '
          'پس‌گرفتن رضایت صرفاً حساس همکاری را نمی‌بندد. مهلت در برابری دقیق منقضی است؛ worker فقط آن را materialize می‌کند.</p>' + figure(
        'financial-reconciliation','گردش مالی جدا از وضعیت خدمت؛ صرف بسته‌شدن، تعهد بازپرداخت ایجاد نمی‌کند', (850, 610), [
            (20, 20, 360, ['Terminal service / late payment', 'Access and capacity already closed']),
            (20, 205, 360, ['No confirmed charge', 'No refund obligation']),
            (470, 205, 360, ['Confirmed refundable charge', 'Full durable RefundObligation']),
            (470, 395, 360, ['Worker / provider verification', 'Pending or retry until confirmation']),
            (20, 495, 360, ['Confirmed refund', 'Immutable LedgerPosting']),
        ], [
            ('M150 100V205','No verified funds',240,162),
            ('M380 60H650V205','Verified held / late / extra funds',610,125),
            ('M650 285V395','Refund remains pending',650,350),
            ('M470 450H420V535H380','Confirmed only',390,500),
        ]))
