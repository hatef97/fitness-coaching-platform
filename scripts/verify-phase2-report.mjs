// Offline artifact verification, never a product server or an approval action.
import { chromium } from "../frontend/node_modules/@playwright/test/index.mjs";
import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile, copyFile } from "node:fs/promises";
import { resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = resolve(fileURLToPath(new URL("..", import.meta.url)));
const report = resolve(root, "docs/reports/phase-2-professor-report.html");
const manifest = JSON.parse(await readFile(resolve(root, "docs/reports/phase-2-report-inputs.json"), "utf8"));
const digest = value => createHash("sha256").update(value).digest("hex");
const html = await readFile(report);
if (digest(html) !== manifest.report_sha256 || manifest.owner_report_approval || manifest.phase_complete)
  throw new Error("Report identity or human gate changed");
for (const item of manifest.files) {
  const path = resolve(root, item.path);
  if (!path.startsWith(root + "/") && !path.startsWith(root + "\\")) throw new Error("Input outside repository");
  if (digest(await readFile(path)) !== item.sha256) throw new Error("Public report input changed: " + item.path);
}
const stamp = new Date().toISOString().replaceAll(/[-:.]/g, "");
const directory = resolve(root, "docs/verification/p2-025/render-" + stamp);
await mkdir(directory, { recursive: false });
const receipt = { started: new Date().toISOString(), reportSha256: digest(html), inputFilesVerified: manifest.files.length,
  requiredExternalRequests: [], consoleErrors: [], observations: [], ownerApproval: false, phaseComplete: false };
const browser = await chromium.launch();
try {
  const context = await browser.newContext({ offline: true, viewport: { width: 1440, height: 1000 } });
  await context.route(/^https?:/, route => { receipt.requiredExternalRequests.push(route.request().url()); return route.abort(); });
  const page = await context.newPage();
  page.on("pageerror", error => receipt.consoleErrors.push(error.message));
  await page.goto(pathToFileURL(report).href);
  await page.evaluate(() => document.fonts.ready);
  const structure = await page.evaluate(() => ({ lang: document.documentElement.lang, dir: document.documentElement.dir,
    scripts: document.scripts.length, sections: document.querySelectorAll("main>section").length,
    embeddedImages: document.querySelectorAll('image[href^="data:image/"]').length,
    dataFont: [...document.fonts].some(font => font.family === "Vazirmatn" && font.status === "loaded"),
    externalAssets: [...document.querySelectorAll("img,link,script,image")].filter(node => {
      const value = node.getAttribute("src") ?? node.getAttribute("href"); return value && !value.startsWith("data:") && !value.startsWith("#");
    }).length,
    uniqueAcceptanceIds: new Set(document.body.innerText.match(/P2-AC-\d{3}/g)).size,
    uniqueRequirementIds: new Set(document.body.innerText.match(/P2-(?:FR|NFR|DEL)-\d{3}/g)).size,
    hasApiInstructions: ["/api/v1/", "/api/schema/?format=json", "Idempotency-Key", "CSRF"].every(text => document.body.innerText.includes(text)),
    hasReproductionCommands: ["prepare-database-tests.mjs", "pytest apps", "pytest backend/tests", "npm.cmd test", "npm.cmd run typecheck", "npm.cmd run build", "cumulative-backend-apps.json", "corrected-phase2-browser.json"].every(text => document.body.innerText.includes(text)),
    noEncodingPlaceholderRuns: !document.body.innerText.includes("????"),
  }));
  receipt.structure = structure;
  if (structure.lang !== "fa" || structure.dir !== "rtl" || structure.scripts || structure.sections !== 15 ||
      structure.embeddedImages !== 8 || !structure.dataFont || structure.externalAssets ||
      structure.uniqueAcceptanceIds !== 98 || structure.uniqueRequirementIds !== 98 || !structure.hasApiInstructions ||
      !structure.hasReproductionCommands || !structure.noEncodingPlaceholderRuns) throw new Error("Report structural contract failed");
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 1000 });
    const observation = await page.evaluate(() => ({ viewport: innerWidth,
      documentWidth: document.documentElement.scrollWidth, navLinks: document.querySelectorAll("nav a").length,
      title: document.querySelector("h1").innerText, fontReady: document.fonts.check('16px Vazirmatn') }));
    if (observation.documentWidth > width || !observation.fontReady || observation.navLinks !== 15) throw new Error("Responsive report overflow/font failure");
    receipt.observations.push(observation);
    await page.screenshot({ path: resolve(directory, "offline-" + width + ".png"), fullPage: false });
  }
  await page.setViewportSize({ width: 1100, height: 1000 });
  await page.evaluate(() => document.querySelectorAll("details").forEach(node => { node.open = true; }));
  await page.emulateMedia({ media: "print" });
  const pdf = resolve(directory, "phase-2-professor-report-print.pdf");
  await page.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true, displayHeaderFooter: true,
    headerTemplate: "<span></span>", footerTemplate: '<div style="font-size:9px;width:100%;text-align:center;color:#456571"><span class="pageNumber"></span> / <span class="totalPages"></span> — Hamghadam Phase 2 candidate</div>' });
  if (receipt.requiredExternalRequests.length || receipt.consoleErrors.length) throw new Error("Report required external assets or threw errors");
  if (digest(await readFile(report)) !== receipt.reportSha256) throw new Error("HTML changed during rendering");
  await copyFile(pdf, resolve(root, "docs/reports/phase-2-professor-report-print.pdf"));
  receipt.pdfSha256 = digest(await readFile(pdf));
  receipt.result = "Passed offline/structure/responsive/print generation; PDF content inspection and owner judgment are separate";
} finally {
  await browser.close();
  receipt.finished = new Date().toISOString();
  await writeFile(resolve(directory, "render-verification.json"), JSON.stringify(receipt, null, 2) + "\n", { flag: "wx" });
}
console.log(JSON.stringify({ directory, ...receipt }));
