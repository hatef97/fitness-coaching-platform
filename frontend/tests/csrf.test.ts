import { expect, test } from "vitest";
import { decodeCsrfBootstrap } from "../src/shared/api/csrf";

test("accepts only a masked CSRF token contract", () => {
  expect(decodeCsrfBootstrap({ csrfToken: "a".repeat(64) })).toBe("a".repeat(64));
});

test.each([null, {}, { csrfToken: 42 }, { csrfToken: "short" }, { csrfToken: "<".repeat(64) }])(
  "rejects invalid bootstrap response %j without inventing browser readiness", (value) => {
    expect(() => decodeCsrfBootstrap(value)).toThrow("Invalid CSRF bootstrap response");
  },
);
