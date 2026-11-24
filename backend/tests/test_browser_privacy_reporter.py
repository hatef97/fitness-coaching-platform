"""Exercise the actual Playwright reporter with a nonsecret locator sentinel."""
import json
import os
from pathlib import Path
import re
import subprocess
import uuid


def test_private_browser_boundary_keeps_locator_dom_out_of_ordinary_reporters(tmp_path):
    root = Path(__file__).resolve().parents[2]
    environment = os.environ.copy()
    environment.update(FCP_PHONE_DEMO_E2E="1", FCP_BASE_URL="http://localhost:8087",
        PLAYWRIGHT_NO_COPY_PROMPT="1")
    environment.pop("FCP_CROSS_BROWSER", None)
    environment.pop("FCP_LINUX_WEBKIT_ENDPOINT_FILE", None)
    sentinel = "PRIVATE_REPORTER_SENTINEL"
    for protected in [False, True]:
        name = "privacy-probe-" + uuid.uuid4().hex + ".spec.ts"
        path = root / "tests/e2e" / name
        assert path.parent.resolve() == (root / "tests/e2e").resolve()
        imported = 'import { phoneTest as test } from "./private-phone-test";' if protected else 'import { test } from "@playwright/test";'
        code = imported + '\nimport { expect } from "@playwright/test";\n' + '''test("intentional nonsecret reporter privacy probe", async ({ page }) => {
  await page.setContent('<p role="status">message</p><aside data-private-otp><output data-demo-otp>PRIVATE_REPORTER_SENTINEL</output></aside>');
  await expect(page.getByRole("status")).toContainText("message");
});
'''
        with path.open("x", encoding="utf-8") as output:
            output.write(code)
        destination = tmp_path / ("protected.json" if protected else "unprotected.json")
        environment["PLAYWRIGHT_JSON_OUTPUT_NAME"] = str(destination)
        try:
            result = subprocess.run(["node", "node_modules/@playwright/test/cli.js", "test", re.escape(name),
                "--project", "chromium", "--workers=1", "--output", str(tmp_path / name)],
                cwd=root / "frontend", env=environment, capture_output=True, text=True, encoding="utf-8", timeout=30)
            assert result.returncode == 1, "The controlled negative probe must fail; no authentication is exercised"
            report = json.loads(destination.read_text(encoding="utf-8"))
            assert report["stats"]["unexpected"] == 1
            combined = result.stdout + result.stderr + json.dumps(report)
            if protected:
                assert sentinel not in combined, "Private locator content reached an ordinary reporter"
                assert "Private phone browser regression failed; action details omitted" in combined
            else:
                assert sentinel in combined, "Control must reproduce the real diagnostic exposure path"
        finally:
            path.unlink()  # Only the exclusive, newly created test source owned by this probe.
