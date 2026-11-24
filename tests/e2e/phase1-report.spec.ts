import { expect, test } from "@playwright/test";
import { strict as assert } from "node:assert";
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

test("standalone Persian report remains readable with candidate servers stopped, network and scripts disabled, and prints", async ({ browser }) => {
  test.setTimeout(120_000);
  assert.equal(process.env.FCP_REPORT_VERIFICATION, "1");
  // CP1-01's report belongs to the isolated phone candidate. Checking a stopped
  // historical email stack would not establish current-server independence.
  const names = ["gateway", "backend", "frontend", "mail-worker"].map(name => `fcp-p1001-phone-demo-${name}-1`);
  const inspected = JSON.parse(execFileSync("docker", ["inspect", ...names], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }));
  assert.ok(inspected.every((item: { State: { Running: boolean } }) => item.State.Running === false));
  const output = resolve(process.env.FCP_REPORT_OUTPUT || "../docs/verification/p1-018/offline-browser");
  mkdirSync(output, { recursive: true });
  const file = resolve("../docs/reports/phase-1-professor-report.html");
  const context = await browser.newContext({ offline: true, javaScriptEnabled: false });
  const page = await context.newPage();
  const networkRequests: string[] = [];
  page.on("request", request => { if (/^https?:/.test(request.url())) networkRequests.push(request.url()); });
  try {
    await page.goto(pathToFileURL(file).toString());
    await expect(page.locator("html")).toHaveAttribute("lang", "fa");
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    await expect(page.getByRole("heading", { level: 1 })).toContainText("مربیگری");
    await expect(page.locator("#limitations")).toContainText("EXT-01");
    await expect(page.locator("#limitations")).toContainText("EXT-02");
    await expect(page.locator("#requirements table tbody tr")).toHaveCount(44);
    await expect(page.locator("#database .catalog")).toHaveCount(18);
    const assets = await page.evaluate(async () => {
      await document.fonts.ready;
      return { images: Array.from(document.images).map(image => ({ loaded: image.complete && image.naturalWidth > 0,
        embedded: image.src.startsWith("data:image/"), alt: Boolean(image.alt) })),
        font: document.fonts.check('16px "Vazirmatn"'), fontFaces: Array.from(document.fonts).map(font => font.status),
        scripts: document.scripts.length };
    });
    assert.equal(assets.images.length, 18);
    assert.ok(assets.images.every(image => image.loaded && image.embedded && image.alt));
    assert.ok(assets.font && assets.fontFaces.every(status => status === "loaded"));
    assert.equal(assets.scripts, 0);
    const layouts = [];
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: width === 360 ? 800 : 1024 });
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      const summary = await page.evaluate(() => ({ viewport: innerWidth, documentWidth: document.documentElement.scrollWidth,
        headings: document.querySelectorAll("h2").length, images: document.images.length }));
      layouts.push(summary);
      await page.screenshot({ path: resolve(output, `report-${width}.png`), fullPage: false });
    }
    await page.emulateMedia({ media: "print" });
    await expect(page.locator("#demonstration")).toBeVisible();
    await expect(page.locator("#font-license")).toBeVisible();
    await page.pdf({ path: resolve(output, "phase-1-professor-report-print.pdf"), format: "A4", printBackground: true,
      displayHeaderFooter: true, headerTemplate: "<span></span>",
      footerTemplate: '<div style="font:8px sans-serif;text-align:center;width:100%"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
      margin: { top: "16mm", bottom: "18mm", left: "16mm", right: "16mm" } });
    assert.equal(networkRequests.length, 0);
    const bytes = readFileSync(resolve(output, "phase-1-professor-report-print.pdf"));
    assert.ok(bytes.subarray(0, 4).toString() === "%PDF" && bytes.length > 20_000);
    writeFileSync(resolve(output, "observations.json"), JSON.stringify({ candidate_application_containers_stopped: true,
      network_disabled: true, page_scripts_disabled: true, required_network_requests: networkRequests.length,
      assets, layouts, printed_pdf_bytes: bytes.length, observed_utc: new Date().toISOString() }, null, 2));
  } finally { await context.close(); }
});
