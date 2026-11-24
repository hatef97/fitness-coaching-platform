// Local test driver only. Mount the locked package read-only; publish no
// endpoint capability to logs or the application/release artifacts.
const fs = require("node:fs");
const net = require("node:net");
const { webkit } = require("/opt/browser/node_modules/playwright");
let stage = "local loopback forwarding";

(async () => {
  const forwarders = [];
  const loopbackBindings = [];
  const loopbackForwardPorts = [8084, 8085, 8086, 8087];
  for (const port of loopbackForwardPorts) {
    for (const host of ["127.0.0.1", "::1"]) {
      const forwarder = net.createServer(client => {
        const upstream = net.connect({ host: "host.docker.internal", port });
        client.on("error", () => upstream.destroy());
        upstream.on("error", () => client.destroy());
        client.pipe(upstream); upstream.pipe(client);
      });
      try {
        await new Promise((resolve, reject) => { forwarder.once("error", reject); forwarder.listen(port, host, resolve); });
      } catch (error) {
        if (host === "::1" && ["EADDRNOTAVAIL", "EAFNOSUPPORT"].includes(error.code)) continue;
        throw error;
      }
      forwarders.push(forwarder);
      loopbackBindings.push({ host, port });
    }
  }
  stage = "WebKit startup";
  const server = await webkit.launchServer({ headless: true, host: "0.0.0.0", port: 9345 });
  const endpoint = new URL(server.wsEndpoint());
  endpoint.hostname = "127.0.0.1";
  stage = "private endpoint creation";
  fs.writeFileSync("/private-output/endpoint.json", JSON.stringify({ endpoint: endpoint.toString(),
    platform: process.platform, playwrightVersion: require("/opt/browser/node_modules/playwright/package.json").version,
    loopbackForwardPorts, loopbackBindings }), { flag: "wx", mode: 0o600 });
  console.log("Local Linux WebKit ready; endpoint retained only in the new private test directory.");
  process.on("SIGTERM", async () => { for (const forwarder of forwarders) forwarder.close(); await server.close(); process.exit(0); });
})().catch(error => {
  const code = typeof error.code === "string" && /^[A-Z0-9_]+$/.test(error.code) ? error.code : "STARTUP_FAILED";
  try { fs.writeFileSync("/private-output/startup-error.json", JSON.stringify({ stage, code }), { flag: "wx", mode: 0o600 }); } catch {}
  console.error(`Local Linux WebKit could not start at ${stage} (${code}); no private endpoint disclosed.`);
  process.exit(1);
});
