import { describe, expect, it } from "vitest";
import { canonicalPhone, PhoneNumberError } from "../src/features/auth/phone";

describe("Iranian phone identity", () => {
  it.each(["09123456789", "+989123456789", " ۰۹۱۲۳۴۵۶۷۸۹ ", "+٩٨٩١٢٣٤٥٦٧٨٩"])("normalizes %s", value => {
    expect(canonicalPhone(value)).toBe("+989123456789");
  });
  it.each(["", "0912345678", "091234567890", "+9809123456789", "00989123456789", "+449123456789",
    "02123456789", "0912 3456789", "0912-3456789", "09123456789\n", "\u202e09123456789", "09123456789x1"])("rejects %s", value => {
    expect(() => canonicalPhone(value)).toThrow(PhoneNumberError);
  });
});
