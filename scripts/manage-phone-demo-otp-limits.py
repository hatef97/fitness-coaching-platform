"""Host/Docker-operator-only inspection and explicitly confirmed request-counter reset."""
import argparse
import json
import os
import re
import subprocess
import sys


PROJECT = "fcp-p1001-phone-demo"
SERVICES = ("backend", "redis", "gateway")
ENDPOINT_OVERRIDES = ("DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_TLS_VERIFY", "DOCKER_CERT_PATH")


def local_docker():
    if any(os.environ.get(name) for name in ENDPOINT_OVERRIDES):
        raise ValueError("Endpoint overrides are not permitted for the local demo operator console.")
    environment = {key: value for key, value in os.environ.items() if key not in ENDPOINT_OVERRIDES}
    result = subprocess.run(["docker", "context", "inspect"], capture_output=True, text=True,
                            timeout=12, check=True, env=environment)
    contexts = json.loads(result.stdout)
    if not isinstance(contexts, list) or len(contexts) != 1:
        raise ValueError("Exactly one local Docker context must be resolved.")
    endpoint = contexts[0].get("Endpoints", {}).get("docker", {}).get("Host", "")
    if not isinstance(endpoint, str) or not (
            re.fullmatch(r"npipe:////\./pipe/[A-Za-z0-9_.-]+", endpoint) or
            re.fullmatch(r"unix:///[A-Za-z0-9_./-]+", endpoint)):
        raise ValueError("Only a local named-pipe or Unix-socket Docker transport is permitted.")
    # Pin the resolved transport for every connection; a changed selected context cannot redirect reset.
    return ["docker", "--host", endpoint], environment


def validate_deployment(containers):
    if len(containers) != len(SERVICES):
        raise ValueError("The exact local phone-demo services are required.")
    for service, item in zip(SERVICES, containers):
        labels = item.get("Config", {}).get("Labels", {})
        networks = item.get("NetworkSettings", {}).get("Networks", {})
        if (item.get("Name") != f"/{PROJECT}-{service}-1" or not item.get("State", {}).get("Running") or
                labels.get("com.docker.compose.project") != PROJECT or
                labels.get("com.docker.compose.service") != service or
                set(networks) != ({PROJECT + "_private", PROJECT + "_edge"} if service == "gateway" else {PROJECT + "_private"})):
            raise ValueError("Only the exact running isolated phone-demo deployment is permitted.")
        bindings = item.get("HostConfig", {}).get("PortBindings") or {}
        expected = {"8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": "8087"}]} if service == "gateway" else {}
        if bindings != expected:
            raise ValueError("Demo ingress must be loopback-only; Redis and backend must not publish ports.")


PROGRAM = r'''
import json,os,sys
try:
    import django
    django.setup()
    import redis
    from django.conf import settings
    from shared.demo_otp_limits import require_operator_target,operate_request_limits
    require_operator_target(os.environ,settings.DATABASES['default'],settings.REDIS_URL,
                            settings.FCP_LIMITER_PREFIX,settings.PHONE_DEMO)
    with redis.Redis.from_url(settings.REDIS_URL,socket_connect_timeout=2,socket_timeout=2) as client:
        result=operate_request_limits(client,settings.FCP_LIMITER_PREFIX,settings.PHONE_DEMO.request_limits,
            action=sys.argv[1],apply=sys.argv[2]=='1',confirmation=sys.argv[3] or None)
    print(json.dumps(result))
except Exception:
    print('Demo OTP operator action refused or security service unavailable; no broad reset attempted.',file=sys.stderr)
    raise SystemExit(2)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["inspect", "reset"])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true")
    group.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if (args.action == "inspect" and (args.dry_run or args.apply or args.confirm) or
            args.action == "reset" and not (args.dry_run or args.apply) or
            args.apply and args.confirm != "phone-demo-otp-requests" or args.confirm and not args.apply):
        parser.error("Use inspect, reset --dry-run, or reset --apply --confirm phone-demo-otp-requests.")
    try:
        command, environment = local_docker()
        inspected = subprocess.run([*command, "inspect", *[f"{PROJECT}-{service}-1" for service in SERVICES]],
                                   capture_output=True, text=True, timeout=12, check=True, env=environment)
        validate_deployment(json.loads(inspected.stdout))
        result = subprocess.run([*command, "exec", "-e", "FCP_PHONE_DEMO_LIMITER_CONSOLE=1",
            "-e", "PYTHONDONTWRITEBYTECODE=1", f"{PROJECT}-backend-1", "python", "-c", PROGRAM,
            args.action, "1" if args.apply else "0", args.confirm or ""],
            capture_output=True, text=True, timeout=15, check=True, env=environment)
        print(json.dumps(json.loads(result.stdout), ensure_ascii=False, indent=2))
    except (OSError, ValueError, subprocess.SubprocessError):
        print("Demo OTP operator action refused: verify exact running local deployment/configuration; no broad reset attempted.", file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
