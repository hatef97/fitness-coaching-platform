// Add Phase2 storage/encryption to the existing guarded phone demo. Never rotate
// originals, enable another phone-auth profile, or modify the Phase1 env file.
import { createHash, randomBytes } from "node:crypto";
import { lstat, readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const originalNames = ["django_secret", "database_password", "migration_password", "postgres_password",
  "otp_pepper", "limiter_pepper", "otp_mail_key", "public_jwt_key", "admin_mfa_key",
  "admin_enrollment_pepper", "admin_recovery_pepper", "operator_authorization_store.json"];
const addedNames = ["phase2_data_key", "phase2_backup_key", "phase2_storage_access", "phase2_storage_secret"];

async function regular(path) {
  const info = await lstat(path);
  if (!info.isFile() || info.isSymbolicLink() || info.size > 65536) throw new Error("Invalid private file");
  return readFile(path, "utf8");
}
const digest = text => createHash("sha256").update(text).digest("hex");

export async function preparePhonePhase2(root) {
  const phone = resolve(root, ".local/phone-demo");
  for (const path of [resolve(root, ".local"), phone, resolve(phone, "secrets"), resolve(root, ".local/phase2-test")]) {
    const info = await lstat(path);
    if (!info.isDirectory() || info.isSymbolicLink()) throw new Error("Existing local preparation required");
  }
  const source = await regular(resolve(phone, "compose.env"));
  const values = Object.fromEntries(source.split(/\r?\n/).filter(line => /^[A-Z_]+=/.test(line)).map(line => {
    const split = line.indexOf("="); return [line.slice(0, split), line.slice(split + 1).replace(/^"|"$/g, "")];
  }));
  for (const [key, value] of Object.entries({ COMPOSE_PROJECT_NAME: "fcp-p1001-phone-demo", FCP_ENVIRONMENT: "demo",
    FCP_LOCAL_PROFILE: "phone-demo", FCP_DATABASE_NAME: "fcp_phone_demo", FCP_PHONE_DEMO_ENABLED: "1",
    FCP_GATEWAY_IP: "172.29.194.2", FCP_PORT: "8087" })) {
    if (values[key] !== value) throw new Error("Exact original phone profile required");
  }
  if (values.FCP_STATE_DIR && resolve(values.FCP_STATE_DIR) !== phone) throw new Error("Foreign private state");
  const storage = JSON.parse(await regular(resolve(root, ".local/phase2-test/target.json")));
  const expected = { purpose: "phase2-isolated-synthetic-test", profile: "phase2-test", project: "fcp-p2-test",
    database: "fcp_phase2_test", bucket: "fcp-phase2-private" };
  if (Object.keys(storage).length !== Object.keys(expected).length ||
      Object.entries(expected).some(([key, value]) => storage[key] !== value)) throw new Error("Storage target mismatch");
  const baseHashes = {};
  for (const name of originalNames) {
    const text = await regular(resolve(phone, "secrets", name));
    if (text.trim().length < 32) throw new Error("Original key recovery required");
    // Operator permissions may legitimately change; this is not an encryption
    // key and preparation must not freeze the existing authorization register.
    if (name !== "operator_authorization_store.json") baseHashes[name] = digest(text);
  }
  const markerPath = resolve(phone, "phase2-extension.json");
  let initialized = null;
  try { initialized = JSON.parse(await regular(markerPath)); }
  catch (error) { if (error.code !== "ENOENT") throw error; }
  if (initialized && (initialized.purpose !== "guarded-phone-phase2-extension" || initialized.version !== 1 ||
      initialized.synthetic_only !== true || initialized.data_environment !== "fcp-phone-demo" ||
      initialized.bucket !== "fcp-phone-demo-private" ||
      JSON.stringify(initialized.original_hashes) !== JSON.stringify(baseHashes))) throw new Error("Original keys changed; recover them");
  const hashes = {};
  for (const name of addedNames) {
    const path = resolve(phone, "secrets", name);
    let text;
    try { text = await regular(path); }
    catch (error) {
      if (error.code !== "ENOENT" || initialized) throw error;
      text = (name.endsWith("_key") ? randomBytes(32).toString("base64url") : randomBytes(name.endsWith("_access") ? 10 : 24).toString("hex")) + "\n";
      await writeFile(path, text, { flag: "wx", mode: 0o600 });
    }
    if (text.trim().length < 20) throw new Error("Invalid existing extension key");
    if (name.endsWith("_key") && (!/^[A-Za-z0-9_-]{43}$/.test(text.trim()) ||
        Buffer.from(text.trim(), "base64url").length !== 32 ||
        Buffer.from(text.trim(), "base64url").toString("base64url") !== text.trim())) throw new Error("Invalid encryption key");
    hashes[name] = digest(text);
  }
  if (hashes.phase2_data_key === hashes.phase2_backup_key) throw new Error("Separate encryption keys required");
  if (initialized && JSON.stringify(initialized.extension_hashes) !== JSON.stringify(hashes)) throw new Error("Extension keys changed; recover them");
  const marker = { purpose: "guarded-phone-phase2-extension", version: 1, synthetic_only: true,
    data_environment: "fcp-phone-demo", bucket: "fcp-phone-demo-private", original_hashes: baseHashes, extension_hashes: hashes };
  if (!initialized) await writeFile(markerPath, JSON.stringify(marker, null, 2) + "\n", { flag: "wx", mode: 0o600 });
  const combined = source.trimEnd() + '\nFCP_STATE_DIR="' + phone.replaceAll("\\", "/") +
    '"\nFCP_P2_STORAGE_STATE_DIR="' + resolve(root, ".local/phase2-test").replaceAll("\\", "/") + '"\n';
  const combinedPath = resolve(phone, "phase2-compose.env");
  try { if (await regular(combinedPath) !== combined) throw new Error("Existing extension configuration differs"); }
  catch (error) {
    if (error.code !== "ENOENT") throw error;
    await writeFile(combinedPath, combined, { flag: "wx", mode: 0o600 });
  }
  return { purpose: marker.purpose, original_files_preserved: true, existing_keys_rotated: false };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try { console.log(JSON.stringify(await preparePhonePhase2(process.cwd()))); }
  catch { console.error("PHONE_PHASE2_PREPARATION_REFUSED: preserve existing files and recover original preparation; private values omitted."); process.exitCode = 1; }
}
