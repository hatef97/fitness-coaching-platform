import { pathToFileURL } from "node:url";
import { mkdir, writeFile, readFile, lstat, readdir } from "node:fs/promises";
import { randomBytes } from "node:crypto";
import { resolve } from "node:path";

async function regularDirectory(path) {
  await mkdir(path, { recursive: true, mode: 0o700 });
  const info = await lstat(path);
  if (!info.isDirectory() || info.isSymbolicLink()) throw new Error("Refusing linked or non-directory Phase2 state");
}

async function existingFile(path) {
  try {
    const info = await lstat(path);
    if (!info.isFile() || info.isSymbolicLink()) throw new Error("Refusing linked or non-regular Phase2 state file");
    return await readFile(path, "utf8");
  } catch (error) {
    if (error.code === "ENOENT") return null;
    throw error;
  }
}

export async function preparePhase2({ root, profile }) {
  const targets = {
    "phase2-test": { project: "fcp-p2-test", database: "fcp_phase2_test", bucket: "fcp-phase2-private" },
    "silo-evaluation": { project: "fcp-silo-evaluation", database: "fcp_silo_evaluation", bucket: "fcp-silo-evaluation-private" },
  };
  if (!Object.hasOwn(targets, profile)) throw new Error("Use the isolated phase2-test or silo-evaluation profile only");
  const local = resolve(root, ".local");
  const state = resolve(local, profile);
  const target = { purpose: "phase2-isolated-synthetic-test", profile, ...targets[profile] };
  await regularDirectory(local);
  await regularDirectory(state);
  const markerPath = resolve(state, "target.json");
  const marker = await existingFile(markerPath);
  if (marker === null && (await readdir(state)).length !== 0) throw new Error("Refusing unmarked existing Phase2 state");
  if (marker !== null && JSON.stringify(JSON.parse(marker)) !== JSON.stringify(target)) {
    throw new Error("Phase2 target marker mismatch; existing state preserved");
  }
  const env = [
    "COMPOSE_PROJECT_NAME=" + target.project,
    "FCP_PHASE2_PROFILE=" + profile,
    "FCP_DATABASE_NAME=" + target.database,
    "FCP_MINIO_BUCKET=" + target.bucket,
    'FCP_STATE_DIR="' + state.replaceAll("\\", "/") + '"',
  ].join("\n") + "\n";
  const envPath = resolve(state, "compose.env");
  const previousEnv = await existingFile(envPath);
  if (previousEnv !== null && previousEnv.replaceAll("\r\n", "\n") !== env) throw new Error("Phase2 configuration mismatch; existing state preserved");
  if (marker !== null && previousEnv === null) throw new Error("Existing Phase2 state is incomplete; restore its original configuration");
  const secrets = resolve(state, "secrets");
  if (marker === null) await regularDirectory(secrets);
  else {
    const info = await lstat(secrets);
    if (!info.isDirectory() || info.isSymbolicLink()) throw new Error("Existing Phase2 secrets are incomplete or linked");
  }
  const names = ["postgres_password", "database_password", "migration_password", "minio_root_user", "minio_root_password", "minio_app_access", "minio_app_secret", "django_secret", "assessment_key", "backup_key", "privacy_journal_key"];
  // Validate an initialized target in full before any write. Missing keys are
  // recovery failures, never permission to create replacements over live data.
  if (marker !== null) {
    for (const name of names) {
      const value = await existingFile(resolve(secrets, name));
      const minimum = ["minio_root_user", "minio_app_access"].includes(name) ? 20 : 32;
      if (value === null || value.trim().length < minimum) throw new Error("Existing Phase2 secrets are incomplete; restore original missing credentials/keys");
    }
    return { ...target, state };
  }
  for (const name of names) {
    const path = resolve(secrets, name);
    const current = await existingFile(path);
    if (current !== null) {
      const minimum = ["minio_root_user", "minio_app_access"].includes(name) ? 20 : 32;
      if (current.trim().length < minimum) throw new Error("Invalid existing Phase2 secret; refusing replacement");
      continue;
    }
    const value = ["minio_root_user", "minio_app_access"].includes(name)
      ? randomBytes(10).toString("hex")
      : ["minio_root_password", "minio_app_secret"].includes(name)
        ? randomBytes(20).toString("hex")
        : name.endsWith("_key") ? randomBytes(32).toString("base64url") : randomBytes(32).toString("hex");
    await writeFile(path, value + "\n", { flag: "wx", mode: 0o600 });
  }
  if (previousEnv === null) await writeFile(envPath, env, { flag: "wx", mode: 0o600 });
  await writeFile(markerPath, JSON.stringify(target, null, 2) + "\n", { flag: "wx", mode: 0o600 });
  return { ...target, state };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const result = await preparePhase2({ root: process.cwd(), profile: process.argv[2] });
  console.log("Prepared " + result.project + "; existing credentials preserved; no secret values printed.");
}
