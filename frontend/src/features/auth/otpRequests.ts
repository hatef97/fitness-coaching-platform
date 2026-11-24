import { prepareBrowser } from "../../shared/api/csrf";
import { withNetworkBudget } from "../../shared/api/networkBudget";

export type PublicRole = "ATHLETE" | "COACH";
export type PendingChallenge = { challenge_id: string; expires_in: number; message: string; demo_otp: string | null; demo_mode: true };

export class RequestFailure extends Error {
  constructor(public readonly status: number, message: string, public readonly code?: string) { super(message); }
}

export function requestRegistration(phone: string, role: PublicRole): Promise<PendingChallenge> {
  return requestOtp("registration", { phone, role });
}

export function requestLogin(phone: string): Promise<PendingChallenge> {
  return requestOtp("login", { phone });
}

async function requestOtp(purpose: "registration" | "login", payload: {phone: string; role?: PublicRole}): Promise<PendingChallenge> {
  return withNetworkBudget(async signal => {
    const csrf = await prepareBrowser(signal);
    const response = await fetch(`/api/v1/auth/${purpose}/request/`, {
      method: "POST", credentials: "same-origin", cache: "no-store",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf, Accept: "application/json" },
      body: JSON.stringify(payload), signal,
  });
  const result: unknown = await response.json();
  if (!response.ok) {
    let message = "درخواست انجام نشد. دوباره تلاش کنید.";
    if (typeof result === "object" && result !== null && "message" in result && typeof result.message === "string") {
      message = result.message;
      if ("field_errors" in result && typeof result.field_errors === "object" && result.field_errors !== null) {
        const errors = Object.values(result.field_errors).flat().filter((item): item is string => typeof item === "string");
        if (errors.length) message = errors.join(" ");
      }
    }
    throw new RequestFailure(response.status, message);
  }
  if (typeof result !== "object" || result === null || !("challenge_id" in result) ||
      typeof result.challenge_id !== "string" || !("message" in result) || typeof result.message !== "string" ||
      !("expires_in" in result) || result.expires_in !== 300 ||
      !("demo_mode" in result) || result.demo_mode !== true || !("demo_otp" in result) ||
      !(result.demo_otp === null || typeof result.demo_otp === "string" && /^[0-9]{8}$/.test(result.demo_otp))) {
    throw new Error("Invalid registration response");
  }
  return { challenge_id: result.challenge_id, message: result.message, expires_in: result.expires_in,
    demo_otp: result.demo_otp, demo_mode: true };
  });
}
