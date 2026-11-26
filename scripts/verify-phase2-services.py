"""Guarded real-service compatibility proof; never prints credentials/content."""
import argparse
import base64
from io import BytesIO
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import time
from uuid import uuid4

import psycopg
import redis
import urllib3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from minio import Minio, MinioAdmin
from minio.credentials import StaticProvider
from minio.error import S3Error
from PIL import Image
import pikepdf
from jsonschema import validate
from phase2_test_target import EXPECTED, require_target


def secret(name):
    return (Path("/run/secrets") / name).read_text().strip()


def object_client(access, password):
    return Minio("minio:9000", access_key=access, secret_key=password, secure=False,
                 http_client=urllib3.PoolManager(timeout=urllib3.Timeout(connect=3, read=10), retries=False))


def bootstrap():
    # This short-lived bootstrap process alone receives root storage secrets.
    pool = urllib3.PoolManager(timeout=urllib3.Timeout(connect=2, read=2), retries=False)
    for attempt in range(30):
        try:
            if pool.request("GET", "http://minio:9000/minio/health/live").status == 200:
                break
        except urllib3.exceptions.HTTPError:
            pass
        time.sleep(1)
    else:
        raise RuntimeError("MinIO readiness timeout")
    user, password = secret("minio_root_user"), secret("minio_root_password")
    root = object_client(user, password)
    bucket = EXPECTED["bucket"]
    if not root.bucket_exists(bucket):
        root.make_bucket(bucket)
    # No anonymous policy is installed. Only the owned namespace is permitted.
    policy = {"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": ["s3:GetBucketLocation", "s3:ListBucket", "s3:ListBucketVersions", "s3:ListBucketMultipartUploads"], "Resource": [f"arn:aws:s3:::{bucket}"]},
        {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:GetObjectVersion", "s3:DeleteObjectVersion", "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"], "Resource": [f"arn:aws:s3:::{bucket}/*"]},
    ]}
    admin = MinioAdmin(endpoint="minio:9000", credentials=StaticProvider(user, password), secure=False,
                       http_client=pool)
    admin.user_add(secret("minio_app_access"), secret("minio_app_secret"))
    admin.policy_add("phase2-private-only", policy=policy)
    admin.policy_set("phase2-private-only", user=secret("minio_app_access"))
    return {"bootstrap": "private bucket and separate restricted application identity configured"}


def verify_redis_compatibility(cache):
    # Read-only service-side identity before SET/DELETE. A local target marker
    # and the identity of a different PostgreSQL server do not establish Redis.
    marker = cache.acl_getuser("fcp_phase2_isolated_v1")
    if marker is None or "off" not in marker.get("flags", []):
        raise RuntimeError("Redis isolated marker mismatch")
    version = cache.info("server")["redis_version"]
    key = "fcp:phase2-test:compat:" + str(uuid4())
    if cache.set(key, "synthetic", nx=True, ex=60) is not True:
        raise RuntimeError("Redis probe could not reserve its own fixture key")
    try:
        assert cache.get(key) == b"synthetic"
    finally:
        cache.delete(key)  # Only the successfully reserved UUID key; no FLUSH.
    return version


def probe(*, foundations_only=False):
    # Guard and database marker are checked before any fixture mutation.
    conninfo = {"host": "postgres_test", "dbname": EXPECTED["database"], "user": "fcp_app", "password": secret("database_password"), "connect_timeout": 5}
    with psycopg.connect(**conninfo) as connection:
        row = connection.execute("SELECT current_database(), current_user, shobj_description(oid,'pg_database') FROM pg_database WHERE datname=current_database()").fetchone()
        if row != (EXPECTED["database"], "fcp_app", "fcp-phase2-isolated-v1"):
            raise RuntimeError("Database marker mismatch")
        assert connection.execute("SELECT has_schema_privilege(current_user,'public','CREATE')").fetchone() == (False,)
        connection.execute("CREATE TEMPORARY TABLE phase2_compatibility_probe (id integer PRIMARY KEY, value text NOT NULL) ON COMMIT DROP")
        connection.execute("INSERT INTO phase2_compatibility_probe VALUES (1,'synthetic'),(2,'synthetic')")
        assert connection.execute("SELECT count(*) FROM phase2_compatibility_probe").fetchone() == (2,)
        pg_version = connection.info.server_version
    with psycopg.connect(**{**conninfo, "user": "fcp_migrator", "password": secret("migration_password")}) as connection:
        assert connection.execute("SELECT has_schema_privilege(current_user,'public','CREATE')").fetchone() == (True,)
    cache = redis.Redis(host="redis_test", socket_timeout=3, socket_connect_timeout=3)
    redis_version = verify_redis_compatibility(cache)
    image = BytesIO()
    Image.new("RGB", (2, 2)).save(image, format="PNG")
    Image.open(BytesIO(image.getvalue())).load()
    pdf = pikepdf.Pdf.new()
    pdf.add_blank_page()
    output = BytesIO()
    pdf.save(output)
    assert len(pikepdf.Pdf.open(BytesIO(output.getvalue())).pages) == 1
    validate({"kind": "synthetic"}, {"type": "object", "required": ["kind"], "additionalProperties": False, "properties": {"kind": {"const": "synthetic"}}})
    encryption_key = base64.urlsafe_b64decode(secret("assessment_key") + "=")
    nonce = os.urandom(12)
    cipher = AESGCM(encryption_key).encrypt(nonce, b"non-identifying synthetic fixture", b"phase2-compatibility")
    versions = {name: importlib.metadata.version(name) for name in ("Django", "minio", "Pillow", "pikepdf", "jsonschema", "cryptography", "psycopg", "redis")}
    result = {"database": {"version": pg_version, "isolated_marker": True, "runtime_create_schema": False, "migrator_create_schema": True}, "redis": redis_version, "image_and_pdf_codecs": True, "json_schema_and_aead": True, "dependencies": versions}
    assert AESGCM(encryption_key).decrypt(nonce, cipher, b"phase2-compatibility") == b"non-identifying synthetic fixture"
    if foundations_only:
        return {**result, "storage": "not evaluated; separate P2-004 qualification required"}
    client = object_client(secret("minio_app_access"), secret("minio_app_secret"))
    bucket = EXPECTED["bucket"]
    object_key = "compatibility/" + str(uuid4()) + ".bin"
    client.put_object(bucket, object_key, BytesIO(cipher), len(cipher))
    response = client.get_object(bucket, object_key)
    try:
        actual = response.read()
    finally:
        response.close()
        response.release_conn()
    assert AESGCM(encryption_key).decrypt(nonce, actual, b"phase2-compatibility") == b"non-identifying synthetic fixture"
    anonymous = urllib3.PoolManager(timeout=urllib3.Timeout(connect=2, read=3), retries=False)
    assert anonymous.request("GET", f"http://minio:9000/{bucket}/{object_key}").status == 403
    try:
        client.make_bucket("phase2-forbidden-" + uuid4().hex)
    except S3Error as error:
        assert error.code == "AccessDenied"
    else:
        raise AssertionError("Application identity unexpectedly creates buckets")
    client.remove_object(bucket, object_key)
    assert list(client.list_objects(bucket, prefix=object_key, include_version=True)) == []
    return {**result, "private_minio_put_get": True, "anonymous_denied": True, "restricted_app_identity": True, "actual_object_versions_absent_after_delete": True}


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--bootstrap", action="store_true")
    mode.add_argument("--foundations", action="store_true")
    parser.add_argument("--check-target", action="store_true")
    parser.add_argument("--target-file", default="/run/phase2-target.json")
    args = parser.parse_args()
    require_target(args.target_file)
    if args.check_target:
        return {"target_guard": True}
    if not args.foundations:
        raise RuntimeError("Storage evaluation is suspended pending separate P2-004 authorization")
    return probe(foundations_only=True)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), sort_keys=True))
    except Exception as error:
        # Third-party exceptions can contain endpoints/credentials. Log no body.
        print(json.dumps({"error": type(error).__name__, "verification": "failed"}))
        sys.exit(1)
