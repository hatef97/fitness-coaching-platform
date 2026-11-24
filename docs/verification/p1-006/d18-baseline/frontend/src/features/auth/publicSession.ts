import { prepareBrowser } from "../../shared/api/csrf";
import { RequestFailure } from "./otpRequests";

export type OwnAccount = {
  id: string; email: string; role: "ATHLETE" | "COACH"; profile: { display_name: string };
  email_verified: boolean; profile_complete: boolean; coach_verification_status?: "UNVERIFIED" | "VERIFIED";
};

// A module value survives client navigation, never a full reload. P1-009 supplies
// cookie restoration. No token or pending challenge enters persistent storage.
let accessToken: string | null = null;

export function normalizeCode(value: string): string {
  return value.replace(/[۰-۹٠-٩]/g, digit => String(
    digit.charCodeAt(0) >= 0x6f0 ? digit.charCodeAt(0) - 0x6f0 : digit.charCodeAt(0) - 0x660));
}

async function readResponse(response: Response) {
  const body = await response.json();
  if (!response.ok) throw new RequestFailure(response.status,
    typeof body.message === "string" ? body.message : "درخواست انجام نشد. دوباره تلاش کنید.");
  return body;
}

export async function verifyRegistration(challengeId: string, code: string): Promise<void> {
  const csrf = await prepareBrowser();
  const response = await fetch("/api/v1/auth/registration/verify/", {
    method: "POST", credentials: "same-origin", cache: "no-store",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrf, Accept: "application/json" },
    body: JSON.stringify({ challenge_id: challengeId, code: normalizeCode(code) }),
  });
  const result = await readResponse(response);
  if (typeof result.access_token !== "string" || typeof result.account?.id !== "string")
    throw new Error("Invalid verification response");
  accessToken = result.access_token;
  // Authentication rotated Django's CSRF secret. Every unsafe API operation
  // obtains fresh proof before its mutation; safe completion reads need none.
}

export async function readOwnAccount(): Promise<OwnAccount> {
  if (!accessToken) throw new RequestFailure(401, "برای ادامه دوباره وارد شوید.");
  return readResponse(await fetch("/api/v1/me/", {
    credentials: "same-origin", cache: "no-store",
    headers: { Authorization: `Bearer ${accessToken}`, Accept: "application/json" },
  }));
}
