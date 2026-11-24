from config.phone_demo import configure_phone_demo
from tests.test_phone_demo_configuration import demo_environment


def test_exact_local_demo_no_longer_requires_a_phone_allowlist_file(tmp_path):
    environment = demo_environment(tmp_path)
    environment.pop("FCP_PHONE_DEMO_NUMBERS_FILE")
    assert configure_phone_demo(environment).enabled
