import type { OwnAccount } from "./publicSession";

export function accountHome(account: Pick<OwnAccount, "role" | "profile_complete">): string {
  if (!account.profile_complete) return "/complete-profile";
  return account.role === "COACH" ? "/coach/dashboard" : "/athlete/dashboard";
}
