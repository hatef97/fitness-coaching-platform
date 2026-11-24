import { mkdir, writeFile, access, readFile, appendFile, stat } from "node:fs/promises";
import { randomBytes } from "node:crypto";
import { resolve } from "node:path";

const environment = process.argv[2];
const profiles = {
  development: { port: 8080, subnet: "172.29.187.0/24", gateway: "172.29.187.2" },
  demo: { port: 8081, subnet: "172.29.188.0/24", gateway: "172.29.188.2" },
  test: { port: 8082, subnet: "172.29.189.0/24", gateway: "172.29.189.2" },
  "gateway-tests": { port: 8083, subnet: "172.29.190.0/24", gateway: "172.29.190.2", runtimeEnvironment: "test" },
  "admin-tests": { port: 8084, subnet: "172.29.191.0/24", gateway: "172.29.191.2", runtimeEnvironment: "test" },
  "tls-tests": { port: 8085, subnet: "172.29.192.0/24", gateway: "172.29.192.2", runtimeEnvironment: "test" },
  "professor-demo": { port: 8086, subnet: "172.29.193.0/24", gateway: "172.29.193.2", runtimeEnvironment: "demo" },
  "phone-demo": { port: 8087, subnet: "172.29.194.0/24", gateway: "172.29.194.2", runtimeEnvironment: "demo" },
};
if (!Object.hasOwn(profiles, environment)) {
  throw new Error("Use: node scripts/prepare-local.mjs development|demo|test|gateway-tests|admin-tests|tls-tests|professor-demo|phone-demo");
}
const profile = profiles[environment];
const dynamicRange = profile.subnet.replace(".0/24", ".128/25");
const state = resolve(".local", environment).replaceAll("\\", "/");
await mkdir(resolve(state, "secrets"), { recursive: true });
for (const name of ["django_secret", "postgres_password", "database_password", "migration_password", "otp_pepper", "limiter_pepper", "otp_mail_key", "public_jwt_key"]) {
  const target = resolve(state, "secrets", name);
  try {
    if (!(await stat(target)).isFile()) throw new Error("Existing secret path must be a regular file; preserve it and inspect local configuration: " + target);
  }
  catch (error) {
    if (error.code !== "ENOENT") throw error;
    const value = name === "otp_mail_key"
      ? randomBytes(32).toString("base64").replaceAll("+", "-").replaceAll("/", "_")
      : randomBytes(48).toString("hex");
    await writeFile(target, value + "\n", { mode: 0o600, flag: "wx" });
  }
}
if (environment === "phone-demo") {
  const allowlist = resolve(state, "synthetic-phones.json");
  try {
    if (!(await stat(allowlist)).isFile()) throw new Error("Existing phone demo allowlist must be a regular file; preserve and inspect it.");
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
    const manifest = {
      purpose: "local-university-demo-synthetic-only",
      note: "Logical test identities only; no SMS sent or phone ownership/number reservation claimed.",
      synthetic_numbers: Array.from({ length: 256 }, (_, index) => "+98900" + String(index + 1).padStart(7, "0")),
    };
    await writeFile(allowlist, JSON.stringify(manifest, null, 2) + "\n", { mode: 0o600, flag: "wx" });
  }
}
const envPath = resolve(state, "compose.env");
try {
  await access(envPath);
  const existing = await readFile(envPath, "utf8");
  if (!/^FCP_IP_RANGE=/m.test(existing)) {
    if (!existing.split(/\r?\n/).includes("FCP_SUBNET=" + profile.subnet)) {
      throw new Error("Set FCP_IP_RANGE explicitly for the custom subnet before startup.");
    }
    await appendFile(envPath, "\nFCP_IP_RANGE=" + dynamicRange + "\n");
  }
  console.log("Existing local configuration preserved: " + envPath);
} catch (error) {
  if (error.code !== "ENOENT") throw error;
  // Only a genuinely absent configuration may be created; preserve other errors.
  const lines = [
    "COMPOSE_PROJECT_NAME=fcp-p1001-" + environment,
    "FCP_ENVIRONMENT=" + (profile.runtimeEnvironment || environment),
    'FCP_STATE_DIR="' + state + '"',
    "FCP_PORT=" + profile.port,
    "FCP_SUBNET=" + profile.subnet,
    "FCP_IP_RANGE=" + dynamicRange,
    "FCP_GATEWAY_IP=" + profile.gateway,
    "FCP_DATABASE_NAME=fcp_" + environment.replaceAll("-", "_"),
    ...(environment === "phone-demo" ? ["FCP_LOCAL_PROFILE=phone-demo", "FCP_PHONE_DEMO_ENABLED=1"] : []),
  ];
  await writeFile(envPath, lines.join("\n") + "\n", { mode: 0o600, flag: "wx" });
  console.log("Prepared local configuration: " + envPath + " (secret values are not printed)");
}
