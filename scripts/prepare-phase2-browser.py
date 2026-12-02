"""Controlled synthetic browser fixture; real existing refresh-session authority.

Writes credentials only to a new ignored private fixture file, never stdout.
Does not enable phone authentication, access live data, or select storage.
"""
import json
import os
import base64
import secrets
from pathlib import Path
import sys
from uuid import uuid4

import psycopg
from phase2_test_target import EXPECTED, require_target


def main():
    if len(sys.argv)>2 or (len(sys.argv)==2 and sys.argv[1] not in {'--admin-proof','--collect-admin-static'}):
        raise ValueError('Unknown isolated browser fixture operation')
    mode=sys.argv[1] if len(sys.argv)==2 else None
    require_target("/run/phase2-target.json")
    password = Path("/run/secrets/database_password").read_text().strip()
    with psycopg.connect(host="postgres_test", dbname=EXPECTED["database"], user="fcp_app", password=password, connect_timeout=5) as conn:
        actual = conn.execute("SELECT current_database(),current_user,shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()").fetchone()
        if actual != (EXPECTED["database"], "fcp_app", "fcp-phase2-isolated-v1"):
            raise RuntimeError("Browser fixture database identity mismatch")
    os.environ.update(DJANGO_SETTINGS_MODULE="config.settings.phase2_browser" if mode=='--admin-proof' else "config.settings.local", FCP_ENVIRONMENT="test",
        DATABASE_HOST="postgres_test", DATABASE_NAME=EXPECTED["database"], DATABASE_USER="fcp_app",
        DATABASE_PASSWORD_FILE="/run/secrets/database_password", DJANGO_SECRET_KEY_FILE="/run/secrets/django_secret",
        PUBLIC_JWT_KEY_FILE="/run/secrets/browser_jwt_key", DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1",
        DJANGO_CSRF_TRUSTED_ORIGINS="http://localhost:8089", FCP_TRUSTED_PROXY_IPS="172.29.196.2",
        FCP_DATA_ENVIRONMENT_ID='fcp-p2-test',FCP_PHONE_DEMO_ENABLED='0',
        FCP_ASSESSMENT_KEY_FILE='/run/secrets/assessment_key',FCP_BACKUP_KEY_FILE='/run/secrets/backup_key',
        ADMIN_MFA_KEY_FILE='/run/secrets/browser_admin_mfa_key')
    sys.path.insert(0, "/app")
    import django
    django.setup()
    if mode=='--collect-admin-static':
        from django.conf import settings
        from django.core.management import call_command
        settings.STATIC_ROOT=Path('/private/static')
        call_command('collectstatic',interactive=False,verbosity=0)
        if not (settings.STATIC_ROOT/'admin/css/base.css').is_file():raise RuntimeError('Admin static collection incomplete')
        return {'admin_static_collected':True,'credentials':'not created or printed'}
    from django.db import transaction
    from apps.accounts.services import create_public_account
    from apps.public_auth.sessions import create_session
    from apps.coaching.models import CoachOffering, ServicePackage
    from apps.coaching.services import provision_demo_coach
    from apps.admin_security.operators import VerifiedOperator
    records = {}
    # These are legacy test identities, created only in the named fixture DB.
    # No real email verification or phone ownership claim is made by the fixture.
    with transaction.atomic():
        for key, role in (("coach", "COACH"), ("athlete", "ATHLETE"), ("package_coach", "COACH"),
                ("request_coach", "COACH"), ("request_athlete", "ATHLETE")):
            user = create_public_account(f"phase2-browser-{uuid4().hex}@example.test", role)
            user.display_name = "مربی نمایشی هم‌قدم" if role == "COACH" else "ورزشکار نمایشی هم‌قدم"
            user.save(update_fields=["display_name"])
            issued = create_session(user)
            records[key] = {"user_id": str(user.pk), "refresh": issued.refresh}
            if role == "COACH":
                CoachOffering.objects.create(coach_profile=user.coach_profile, introduction="معرفی مصنوعی برای نمایش دانشگاهی",
                    collaboration_conditions="شرایط همکاری نمایشی", specialties=["TRAINING", "NUTRITION"])
    for key in ("coach", "package_coach", "request_coach"):
        result = provision_demo_coach(user_id=records[key]["user_id"],
            operator=VerifiedOperator("controlled-browser-fixture", "provision_demo_coach"), request_key=uuid4())
        records[key]["offering_id"] = str(result.resource_id)
    with transaction.atomic():
        offering=CoachOffering.objects.get(pk=records['request_coach']['offering_id'])
        offering.capacity_limit=2
        offering.save(update_fields=['capacity_limit'])
        package=ServicePackage.objects.create(offering=offering,title='بستهٔ تمرینی مصنوعی برای آزمون درخواست',
            description='شرایط مصنوعی برای آزمون یکپارچهٔ دانشگاهی',service_type='TRAINING',
            duration_days=30,price_irr=1000000,revision_count=2,is_available=True)
        records['request_coach']['package_id']=str(package.pk)
        nutrition=ServicePackage.objects.create(offering=offering,title='بستهٔ تغذیهٔ مصنوعی برای آزمون درخواست',
            description='شرایط مصنوعی تغذیه برای نمایش دانشگاهی',service_type='NUTRITION',
            duration_days=14,price_irr=2000000,revision_count=1,is_available=True)
        records['request_coach']['nutrition_package_id']=str(nutrition.pk)
    if mode=='--admin-proof':
        prepare_admin_proof(records)
    destination = Path("/private") / ("fixture-" + uuid4().hex + ".json")
    with destination.open("x", encoding="utf-8") as output:
        os.chmod(destination, 0o600)
        json.dump({"purpose": "phase2-isolated-browser-synthetic", "environment": "phase2-test",
            "base_url": "http://localhost:8089", **records}, output)
    return {"fixture_file": destination.name, "credentials": "written only to private ignored file"}


def prepare_admin_proof(records):
    """Already-enrolled synthetic identity; no application enrollment bypass route.

    Financial sample uses actual owning services and Mock facts, never paid/state
    flags or invented ledger rows. Existing accounts, keys and factors are untouched.
    """
    from django.contrib.auth.models import Permission
    from django.db import transaction
    from apps.accounts.models import User
    from apps.admin_security.models import AdminTOTPDevice
    from apps.public_auth.models import PublicSession
    from apps.engagements.services import submit_request
    from apps.engagements.transitions import accept_request,close_by_party
    from apps.finance.checkout import create_attempt,select_mock_outcome
    from shared.secrets import decrypt_admin_secret
    with transaction.atomic():
        password=secrets.token_urlsafe(32)
        administrator=User.objects.create_user('phase2-admin-'+uuid4().hex+'@example.test',password=password,
            account_category='ADMINISTRATOR',is_staff=True,is_superuser=False,display_name='مدیر نمایشی هم‌قدم')
        for app,codename in [('accounts','view_user'),('engagements','view_commercial_engagement'),
                ('finance','view_financial_records'),('engagements','view_phase2_operational_audit')]:
            administrator.user_permissions.add(Permission.objects.get(content_type__app_label=app,codename=codename))
        device=AdminTOTPDevice.generate(administrator);device.confirmed=True;device.save(update_fields=['confirmed'])
        records['administrator']={'user_id':str(administrator.pk),'email':administrator.email,'password':password,
            'totp_secret':base64.b32encode(decrypt_admin_secret(device.secret_ciphertext)).decode('ascii')}
    athlete=User.objects.get(pk=records['request_athlete']['user_id']);coach=User.objects.get(pk=records['request_coach']['user_id'])
    athlete_session=PublicSession.objects.get(user=athlete);coach_session=PublicSession.objects.get(user=coach)
    from apps.coaching.models import ServicePackage
    package=ServicePackage.objects.select_related('offering').get(pk=records['request_coach']['package_id'])
    submitted=submit_request(user=athlete,session_id=athlete_session.pk,request_key=uuid4(),data={
        'package_id':package.pk,'package_revision':package.revision,'offering_revision':package.offering.revision,
        'initial_assessment':{'age_years':25,'height_cm':'175.5','weight_kg':'72','goal':'ارزیابی مصنوعی خصوصی برای آزمون مدیریت',
            'training_level':'BEGINNER','experience_text':'سابقهٔ کاملاً مصنوعی','training_location':'خانهٔ نمایشی',
            'equipment':['زیرانداز مصنوعی'],'available_days':[0]},
        'consent':{'confirmed':True,'notice_version':1,'scope':'INITIAL'}})
    engagement_id=submitted['id']
    accept_request(user=coach,session_id=coach_session.pk,request_key=uuid4(),engagement_id=engagement_id,expected_revision=0)
    attempt,_=create_attempt(user=athlete,session_id=athlete_session.pk,request_key=uuid4(),engagement_id=engagement_id)
    paid,_=select_mock_outcome(user=athlete,session_id=athlete_session.pk,request_key=uuid4(),attempt_id=attempt['id'],scenario='SUCCESS')
    close_by_party(user=athlete,session_id=athlete_session.pk,request_key=uuid4(),engagement_id=engagement_id,
        expected_revision=paid['engagement']['revision'],action='cancel',reason_code='USER_REASON',reason_text='جزئیات مصنوعی محرمانهٔ لغو')
    records['admin_proof']={'engagement_id':engagement_id,'invoice_id':attempt['invoice_id'],'attempt_id':attempt['id']}


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except Exception as error:
        print(json.dumps({"error": type(error).__name__, "fixture": "failed"}))
        sys.exit(1)
