import { describe, expect, it } from "vitest";
import { canonicalToman, tomanToIRR } from "../src/features/coaching/money";

describe("integer toman contract", () => {
  it("converts Persian digits and known amounts exactly beyond Number precision", () => {
    expect(canonicalToman("۱۰۰۰۰۰")).toBe("100000");
    expect(tomanToIRR("100000")).toBe("1000000");
    expect(tomanToIRR("9007199254740993")).toBe("90071992547409930");
    expect(tomanToIRR("922337203685477580")).toBe("9223372036854775800");
  });
  it.each(["0", "-1", "1.5", "1e5", "922337203685477581"])("rejects unsupported input %s", value => {
    expect(() => canonicalToman(value)).toThrow();
  });
});
