import test from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, readdir, rm, readFile, writeFile, unlink } from "node:fs/promises";
import { tmpdir } from "node:os";
import { resolve, dirname, basename } from "node:path";
import { preparePhase2 } from "../../scripts/prepare-phase2.mjs";

test("SILO evaluation provisions a separate project and preserves the Phase2 target", async () => {
  const root = await mkdtemp(resolve(tmpdir(), "fcp-phase2-"));
  try {
    const original = await preparePhase2({ root, profile: "phase2-test" });
    const originalMarker = await readFile(resolve(original.state, "target.json"), "utf8");
    const candidate = await preparePhase2({ root, profile: "silo-evaluation" });
    assert.equal(candidate.project, "fcp-silo-evaluation");
    assert.notEqual(candidate.state, original.state);
    assert.equal(await readFile(resolve(original.state, "target.json"), "utf8"), originalMarker);
  } finally {
    assert.equal(dirname(root), resolve(tmpdir()));
    assert.ok(basename(root).startsWith("fcp-phase2-"));
    await rm(root, { recursive: true });
  }
});

test("an unsupported profile is rejected before creating any local state", async () => {
  const root = await mkdtemp(resolve(tmpdir(), "fcp-phase2-"));
  try {
    await assert.rejects(preparePhase2({ root, profile: "phone-demo" }), /phase2-test/);
    assert.deepEqual(await readdir(root), []);
  } finally {
    assert.equal(dirname(root), resolve(tmpdir()));
    assert.ok(basename(root).startsWith("fcp-phase2-"));
    await rm(root, { recursive: true });
  }
});

test("preparation creates a dedicated marker and preserves existing credentials on repeat", async () => {
  const root = await mkdtemp(resolve(tmpdir(), "fcp-phase2-"));
  try {
    const prepared = await preparePhase2({ root, profile: "phase2-test" });
    assert.equal(prepared.project, "fcp-p2-test");
    assert.equal(prepared.database, "fcp_phase2_test");
    const marker = JSON.parse(await readFile(resolve(prepared.state, "target.json"), "utf8"));
    assert.equal(marker.purpose, "phase2-isolated-synthetic-test");
    const password = await readFile(resolve(prepared.state, "secrets", "database_password"), "utf8");
    assert.equal((await readFile(resolve(prepared.state, "secrets", "minio_app_access"), "utf8")).trim().length, 20);
    assert.equal((await readFile(resolve(prepared.state, "secrets", "minio_app_secret"), "utf8")).trim().length, 40);
    await preparePhase2({ root, profile: "phase2-test" });
    assert.ok((await readFile(resolve(prepared.state, "secrets", "database_password"), "utf8")) === password, "Existing credentials changed");
    assert.deepEqual((await readdir(resolve(root, ".local"))).sort(), ["phase2-test"]);
  } finally {
    assert.equal(dirname(root), resolve(tmpdir()));
    assert.ok(basename(root).startsWith("fcp-phase2-"));
    await rm(root, { recursive: true });
  }
});

test("a mismatched target marker cannot be adopted or overwrite credentials", async () => {
  const root = await mkdtemp(resolve(tmpdir(), "fcp-phase2-"));
  try {
    const prepared = await preparePhase2({ root, profile: "phase2-test" });
    const passwordPath = resolve(prepared.state, "secrets", "database_password");
    const password = await readFile(passwordPath, "utf8");
    await writeFile(resolve(prepared.state, "target.json"), JSON.stringify({ purpose: "existing-demo" }));
    await assert.rejects(preparePhase2({ root, profile: "phase2-test" }), /marker mismatch/);
    assert.ok((await readFile(passwordPath, "utf8")) === password, "Existing credentials changed");
  } finally {
    assert.equal(dirname(root), resolve(tmpdir()));
    assert.ok(basename(root).startsWith("fcp-phase2-"));
    await rm(root, { recursive: true });
  }
});

test("an initialized target with a missing encryption key fails without regenerating secrets", async () => {
  const root = await mkdtemp(resolve(tmpdir(), "fcp-phase2-"));
  try {
    const prepared = await preparePhase2({ root, profile: "phase2-test" });
    const keyPath = resolve(prepared.state, "secrets", "assessment_key");
    await unlink(keyPath);
    await assert.rejects(preparePhase2({ root, profile: "phase2-test" }), /incomplete|missing/i);
    await assert.rejects(readFile(keyPath), { code: "ENOENT" });
  } finally {
    assert.equal(dirname(root), resolve(tmpdir()));
    assert.ok(basename(root).startsWith("fcp-phase2-"));
    await rm(root, { recursive: true });
  }
});
