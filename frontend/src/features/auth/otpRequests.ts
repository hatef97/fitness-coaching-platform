import { prepareBrowser } from "../../shared/api/csrf";
import { withNetworkBudget } from "../../shared/api/networkBudget";

export type PublicRole = "ATHLETE" | "COACH";
export type PendingChallenge = { challenge_id: string; expires_in: number; message: string; demo_otp: string | null; demo_mode: true; resend_after: number };
export type RetryInfo = { seconds: number; retryAt?: string; reason?: "RESEND_COOLDOWN" | "REQUEST_QUOTA" };

export function decodeRetryInfo(value: unknown, header: string | null): RetryInfo | undefined {
  const headerSeconds = header && /^\d{1,5}$/.test(header) ? Number(header) : undefined;
  const validHeader = headerSeconds !== undefined && headerSeconds >= 1 && headerSeconds <= 86400;
  if (typeof value === "object" && value !== null && "retry_after_seconds" in value &&
      typeof value.retry_after_seconds === "number" && Number.isInteger(value.retry_after_seconds) &&
      value.retry_after_seconds >= 1 && value.retry_after_seconds <= 86400 &&
      "retry_at" in value && typeof value.retry_at === "string" &&
      "server_time" in value && typeof value.server_time === "string" && "limit_reason" in value &&
      (value.limit_reason === "RESEND_COOLDOWN" || value.limit_reason === "REQUEST_QUOTA")) {
    const duration = Date.parse(value.retry_at) - Date.parse(value.server_time);
    if (Number.isFinite(duration) && duration > 0 && Math.ceil(duration / 1000) === value.retry_after_seconds &&
        (header === null || validHeader && headerSeconds === value.retry_after_seconds)) {
      return { seconds: value.retry_after_seconds, retryAt: value.retry_at, reason: value.limit_reason };
    }
  }
  // A duration-only header cannot establish the server's absolute retry time.
  return validHeader ? { seconds: headerSeconds } : undefined;
}

export class RequestFailure extends Error {
  constructor(public readonly status: number, message: string, public readonly code?: string,
    public readonly retry?: RetryInfo) { super(message); }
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
    const code = typeof result === "object" && result !== null && "code" in result && typeof result.code === "string" ? result.code : undefined;
    throw new RequestFailure(response.status, message, code,
      response.status === 429 ? decodeRetryInfo(result, response.headers.get("Retry-After")) : undefined);
  }
  if (typeof result !== "object" || result === null || !("challenge_id" in result) ||
      typeof result.challenge_id !== "string" || !("message" in result) || typeof result.message !== "string" ||
      !("expires_in" in result) || result.expires_in !== 300 ||
      !("demo_mode" in result) || result.demo_mode !== true || !("demo_otp" in result) ||
      !("resend_after" in result) || typeof result.resend_after !== "number" ||
      !Number.isInteger(result.resend_after) || result.resend_after < 10 || result.resend_after > 120 ||
      !(result.demo_otp === null || typeof result.demo_otp === "string" && /^[0-9]{8}$/.test(result.demo_otp))) {
    throw new Error("Invalid registration response");
  }
  return { challenge_id: result.challenge_id, message: result.message, expires_in: result.expires_in,
    demo_otp: result.demo_otp, demo_mode: true, resend_after: result.resend_after };
  });
}
