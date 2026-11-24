from pathlib import Path
import ipaddress
import subprocess

import yaml


def test_prepared_environments_keep_gateway_outside_dynamic_pool_and_preserve_secrets(tmp_path):
    script = Path(__file__).parents[2] / "scripts" / "prepare-local.mjs"
    ports = set()
    for environment in ("development", "demo", "test", "gateway-tests", "admin-tests"):
        subprocess.run(["node", str(script), environment], cwd=tmp_path, check=True, capture_output=True)
        state = tmp_path / ".local" / environment
        values = dict(line.split("=", 1) for line in (state / "compose.env").read_text().splitlines() if "=" in line)
        pool = ipaddress.ip_network(values["FCP_IP_RANGE"])
        assert pool.subnet_of(ipaddress.ip_network(values["FCP_SUBNET"]))
        assert ipaddress.ip_address(values["FCP_GATEWAY_IP"]) not in pool
        ports.add(values["FCP_PORT"])
        original = {p.name: p.read_bytes() for p in (state / "secrets").iterdir()}
        subprocess.run(["node", str(script), environment], cwd=tmp_path, check=True, capture_output=True)
        assert {p.name: p.read_bytes() for p in (state / "secrets").iterdir()} == original
    assert len(ports) == 5


def test_only_the_gateway_publishes_a_loopback_port_and_private_data_is_isolated():
    config = yaml.safe_load((Path(__file__).parents[2] / "infra" / "compose.yaml").read_text())
    services = config["services"]
    assert set(services) == {"gateway", "backend", "frontend", "postgres", "redis", "mailpit", "mail-worker"}
    published = {name: service.get("ports") for name, service in services.items() if service.get("ports")}
    assert set(published) == {"gateway"}
    assert published["gateway"][0].startswith("127.0.0.1:")
    assert config["networks"]["private"]["internal"] is True
    for name in ("backend", "frontend", "postgres", "redis", "mailpit", "mail-worker"):
        assert services[name]["networks"] == ["private"]


def test_runtime_receives_only_necessary_mounted_secrets_and_no_migration_startup():
    config = yaml.safe_load((Path(__file__).parents[2] / "infra" / "compose.yaml").read_text())
    backend = config["services"]["backend"]
    assert set(backend["secrets"]) == {"django_secret", "database_password", "otp_pepper", "limiter_pepper", "otp_mail_key", "public_jwt_key"}
    assert set(config["services"]["mail-worker"]["secrets"]) == {"django_secret", "database_password", "otp_mail_key"}
    assert "POSTGRES_PASSWORD" not in config["services"]["postgres"]["environment"]
    assert "DATABASE_PASSWORD" not in backend["environment"]
    dockerfile = (Path(__file__).parents[1] / "Dockerfile").read_text()
    assert "manage.py migrate" not in dockerfile
