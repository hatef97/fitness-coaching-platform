import { expect, test } from "vitest";
import { readFileSync } from "node:fs";
import { canonicalDisplayName } from "../src/features/auth/displayName";

const cases: { case: string; input: string; expected: string | null; code_points: number[] | null }[] =
  JSON.parse(readFileSync(new URL("../../backend/tests/fixtures/display-names.json", import.meta.url), "utf8"));

test.each(cases)("shared Unicode name policy: $case", item => {
  const input = item.code_points ? String.fromCodePoint(...item.code_points) : item.input;
  if (item.expected === null) expect(() => canonicalDisplayName(input)).toThrow();
  else expect(canonicalDisplayName(input)).toBe(item.expected);
});
