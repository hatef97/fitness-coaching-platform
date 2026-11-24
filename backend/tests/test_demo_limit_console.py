import importlib.util
from pathlib import Path

import pytest

from django.core.exceptions import ImproperlyConfigured
from config.phone_demo import configure_phone_demo
from shared.demo_otp_limits import OperatorRefused, require_operator_target
from tests.test_phone_demo_configuration import demo_environment


def module():
    spec = importlib.util.spec_from_file_location("demo_limit_console", Path(__file__).resolve().parents[2] / "scripts/manage-phone-demo-otp-limits.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def deployment():
    project = "fcp-p1001-phone-demo"
    return [{"Name": f"/{project}-{service}-1", "State": {"Running": True},
        "Config": {"Labels": {"com.docker.compose.project": project, "com.docker.compose.service": service}},
        "NetworkSettings": {"Networks": {name: {} for name in ([project + "_private", project + "_edge"] if service == "gateway" else [project + "_private"])}},
        "HostConfig": {"PortBindings": {"8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": "8087"}]} if service == "gateway" else {}}}
        for service in ("backend", "redis", "gateway")]


def test_exact_host_deployment_is_required_and_no_alternate_target_flag_exists():
    module().validate_deployment(deployment())


@pytest.mark.parametrize("kind", ["project", "service", "stopped", "network", "published-redis", "public-ingress"])
def test_host_deployment_changes_fail_closed(kind):
    items = deployment()
    if kind == "project": items[0]["Config"]["Labels"]["com.docker.compose.project"] = "production"
    if kind == "service": items[0]["Config"]["Labels"]["com.docker.compose.service"] = "operations"
    if kind == "stopped": items[0]["State"]["Running"] = False
    if kind == "network": items[1]["NetworkSettings"]["Networks"]["other"] = {}
    if kind == "published-redis": items[1]["HostConfig"]["PortBindings"] = {"6379/tcp": [{"HostIp": "127.0.0.1", "HostPort": "6379"}]}
    if kind == "public-ingress": items[2]["HostConfig"]["PortBindings"]["8080/tcp"][0]["HostIp"] = "0.0.0.0"
    with pytest.raises(ValueError): module().validate_deployment(items)


@pytest.mark.parametrize("kind", ["console", "production", "database", "redis", "redis-db", "namespace"])
def test_remote_console_refuses_non_demo_targets_before_redis_access(tmp_path, kind):
    environment = demo_environment(tmp_path)
    environment["FCP_PHONE_DEMO_LIMITER_CONSOLE"] = "1"
    demo = configure_phone_demo(environment)
    database = {"NAME": "fcp_phone_demo", "HOST": "postgres", "USER": "fcp_app"}
    url, prefix = "redis://redis:6379/0", "fcp:demo:limits"
    if kind == "console": environment.pop("FCP_PHONE_DEMO_LIMITER_CONSOLE")
    if kind == "production": environment["FCP_ENVIRONMENT"] = "production"
    if kind == "database": database["NAME"] = "fcp_demo"
    if kind == "redis": url = "redis://other:6379/0"
    if kind == "redis-db": url = "redis://redis:6379/1"
    if kind == "namespace": prefix = "fcp:*"
    with pytest.raises((OperatorRefused, ImproperlyConfigured)):
        require_operator_target(environment, database, url, prefix, demo)


def test_exact_console_context_passes_guard_without_reading_or_resetting_data(tmp_path):
    environment = demo_environment(tmp_path)
    environment["FCP_PHONE_DEMO_LIMITER_CONSOLE"] = "1"
    require_operator_target(environment, {"NAME": "fcp_phone_demo", "HOST": "postgres", "USER": "fcp_app"},
                            "redis://redis:6379/0", "fcp:demo:limits", configure_phone_demo(environment))


@pytest.mark.parametrize("arguments", [["reset"], ["reset", "--apply"], ["reset", "--apply", "--confirm", "wrong"],
    ["inspect", "--apply"], ["reset", "--dry-run", "--confirm", "phone-demo-otp-requests"]])
def test_cli_refuses_ambiguous_or_unconfirmed_reset_before_docker(monkeypatch, arguments):
    import sys
    console = module()
    monkeypatch.setattr(sys, "argv", ["manage-phone-demo-otp-limits.py", *arguments])
    def forbidden(*args, **kwargs):
        raise AssertionError("Docker must not be called for invalid operator arguments")
    monkeypatch.setattr(console.subprocess, "run", forbidden)
    with pytest.raises(SystemExit) as result:
        console.main()
    assert result.value.code == 2


@pytest.mark.parametrize("name,value", [("DOCKER_HOST", "tcp://remote.example.test:2375"),
    ("DOCKER_CONTEXT", "remote-demo"), ("DOCKER_TLS_VERIFY", "1"), ("DOCKER_CERT_PATH", "nonsecret-fixture")])
def test_cli_rejects_endpoint_overrides_before_any_docker_operation(monkeypatch, name, value):
    import sys
    console = module()
    monkeypatch.setattr(sys, "argv", ["manage-phone-demo-otp-limits.py", "inspect"])
    monkeypatch.setenv(name, value)
    def forbidden(*args, **kwargs):
        raise AssertionError("Docker must not be called with endpoint overrides")
    monkeypatch.setattr(console.subprocess, "run", forbidden)
    with pytest.raises(SystemExit) as result:
        console.main()
    assert result.value.code == 2


@pytest.mark.parametrize("endpoint", ["ssh://remote.example.test", "tcp://remote.example.test:2376",
    "tcp://127.0.0.1:2375", "npipe:////remote/pipe/docker_engine", "unix://remote/socket"])
def test_resolved_remote_or_ambiguous_transport_is_rejected(monkeypatch, endpoint):
    import json
    import subprocess
    console = module()
    for name in console.ENDPOINT_OVERRIDES: monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(console.subprocess, "run", lambda *args, **kwargs: subprocess.CompletedProcess(
        args[0], 0, json.dumps([{"Endpoints": {"docker": {"Host": endpoint}}}]), ""))
    with pytest.raises(ValueError): console.local_docker()


@pytest.mark.parametrize("endpoint", ["npipe:////./pipe/docker_engine", "unix:///var/run/docker.sock"])
@pytest.mark.parametrize("arguments,apply", [(["inspect"], False), (["reset", "--dry-run"], False),
    (["reset", "--apply", "--confirm", "phone-demo-otp-requests"], True)])
def test_cli_pins_same_verified_local_transport_and_forwards_only_confirmed_action(monkeypatch, endpoint, arguments, apply):
    import json
    import subprocess
    import sys
    console = module()
    for name in console.ENDPOINT_OVERRIDES: monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(sys, "argv", ["manage-phone-demo-otp-limits.py", *arguments])
    calls = []
    def docker(command, **kwargs):
        calls.append(command)
        assert not any(name in kwargs["env"] for name in console.ENDPOINT_OVERRIDES)
        if command == ["docker", "context", "inspect"]:
            payload = [{"Endpoints": {"docker": {"Host": endpoint}}}]
        elif command[3] == "inspect":
            payload = deployment()
        else:
            assert command[3] == "exec"
            assert command[-2] == ("1" if apply else "0")
            assert command[-1] == ("phone-demo-otp-requests" if apply else "")
            payload = {"removed_buckets": int(apply)}
        return subprocess.CompletedProcess(command, 0, json.dumps(payload), "")
    monkeypatch.setattr(console.subprocess, "run", docker)
    console.main()
    assert len(calls) == 3
    assert calls[1][:3] == calls[2][:3] == ["docker", "--host", endpoint]
