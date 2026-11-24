import { mkdir, writeFile, access } from "node:fs/promises";
import { randomBytes } from "node:crypto";
import { resolve } from "node:path";

const directory = resolve(".local/database-tests/secrets");
await mkdir(directory, { recursive: true });
for (const name of ["bootstrap_password", "database_password", "runtime_password", "migration_password", "django_secret"]) {
  const file = resolve(directory, name);
  try { await access(file); }
  catch (error) {
    if (error.code !== "ENOENT") throw error;
    await writeFile(file, randomBytes(48).toString("hex") + "\n", { mode: 0o600, flag: "wx" });
  }
}
console.log("Dedicated database-test secrets prepared; existing values preserved; no secrets printed.");
