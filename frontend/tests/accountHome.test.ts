import { expect, it } from "vitest";
import { accountHome } from "../src/features/auth/accountHome";

it.each([
  ["ATHLETE", true, "/athlete/dashboard"],
  ["COACH", true, "/coach/dashboard"],
  ["ATHLETE", false, "/complete-profile"],
  ["COACH", false, "/complete-profile"],
] as const)("routes %s with completion=%s", (role, profile_complete, destination) => {
  expect(accountHome({ role, profile_complete })).toBe(destination);
});
