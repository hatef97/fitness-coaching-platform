import { expect, test } from "vitest";
import { decodeRetryInfo } from "../src/features/auth/otpRequests";

test("keeps a server-authoritative long quota wait instead of inventing sixty seconds", () => {
  expect(decodeRetryInfo({ retry_after_seconds: 3600, retry_at: "2026-11-24T11:00:00Z",
    server_time: "2026-11-24T10:00:00Z", limit_reason: "REQUEST_QUOTA" }, "3600")).toEqual({
      seconds: 3600, retryAt: "2026-11-24T11:00:00Z", reason: "REQUEST_QUOTA" });
});

test("distinguishes cooldown and retains subsecond server boundary with a rounded header", () => {
  expect(decodeRetryInfo({ retry_after_seconds: 30, retry_at: "2026-11-24T10:00:30Z",
    server_time: "2026-11-24T10:00:00.125Z", limit_reason: "RESEND_COOLDOWN" }, "30")?.reason).toBe("RESEND_COOLDOWN");
});

test("accepts a duration-only Retry-After without inventing an absolute server timestamp", () => {
  expect(decodeRetryInfo({}, "900")).toEqual({ seconds: 900 });
});

test.each([null, {}, { retry_after_seconds: -1 }, { retry_after_seconds: 0 },
  { retry_after_seconds: "60" }, { retry_after_seconds: 90000 },
  { retry_after_seconds: 30, retry_at: "bad", server_time: "bad", limit_reason: "REQUEST_QUOTA" },
  { retry_after_seconds: 30, retry_at: "2026-11-24T11:00:00Z", server_time: "2026-11-24T10:00:00Z", limit_reason: "REQUEST_QUOTA" },
])("does not fabricate a sixty-second countdown from invalid or absent metadata %#", value => {
  expect(decodeRetryInfo(value, null)).toBeUndefined();
});

test.each(["0", "-1", "unlimited", "90000", "1.5", ""])('rejects unsafe header "%s"', header => {
  expect(decodeRetryInfo({}, header)).toBeUndefined();
});
