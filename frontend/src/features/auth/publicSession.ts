import { prepareBrowser } from "../../shared/api/csrf";
import { withNetworkBudget } from "../../shared/api/networkBudget";
import { RequestFailure } from "./otpRequests";

export type OwnAccount = {
  id: string; email: string | null; phone: string | null; role: "ATHLETE" | "COACH"; profile: { display_name: string };
  identity_kind: "EMAIL" | "PHONE_DEMO"; verification_method: "LEGACY_EMAIL" | "DEMO_OTP"; phone_verified: boolean;
  email_verified: boolean; profile_complete: boolean; coach_verification_status?: "UNVERIFIED" | "VERIFIED";
};

// Module values survive client navigation, never a full reload. Cookie-only
// restoration rebuilds memory. No token/challenge enters persistent storage.
let accessToken: string | null = null;
let accountId: string | null = null;
let sessionId: string | null = null;
type SessionBinding = { accountId: string; sessionId: string };
// A failed account logout retains only its intended identity, never credentials
// or profile data. Retrying must not silently target a switched browser cookie.
let pendingLogoutBinding: SessionBinding | null = null;
let refreshPromise: Promise<OwnAccount> | null = null;
let generation = 0;
let channel: BroadcastChannel | null = null;
type IdentityChangeSource = "local" | "peer" | "peer-logout";
const listeners = new Set<(source: IdentityChangeSource) => void>();

function identityChanged(source: IdentityChangeSource = "local") {
  generation++;
  accessToken = null;
  accountId = null;
  sessionId = null;
  // A new identity may restore immediately. The old operation still checks its
  // captured generation, and its finalizer must not clear this new slot.
  refreshPromise = null;
  listeners.forEach(listener => listener(source));
}

function identityChannel() {
  if (!channel && typeof window !== "undefined" && "BroadcastChannel" in window) {
    channel = new BroadcastChannel("fcp-public-identity");
    channel.onmessage = event => {
      if (event.data === "identity-changed") identityChanged("peer");
      if (event.data === "logout-intent" || event.data === "signed-out") identityChanged("peer-logout");
    };
  }
  return channel;
}

export function onIdentityChange(listener: (source: IdentityChangeSource) => void): () => void {
  identityChannel();
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

function requireGeneration(expected: number) {
  if (generation !== expected) throw new RequestFailure(401, "هویت نشست تغییر کرده است. دوباره وارد شوید.", "IDENTITY_CHANGED");
}

export function normalizeCode(value: string): string {
  return value.replace(/[۰-۹٠-٩]/g, digit => String(
    digit.charCodeAt(0) >= 0x6f0 ? digit.charCodeAt(0) - 0x6f0 : digit.charCodeAt(0) - 0x660));
}

async function readResponse(response: Response) {
  const body = await response.json();
  if (!response.ok) throw new RequestFailure(response.status,
    typeof body.message === "string" ? body.message : "درخواست انجام نشد. دوباره تلاش کنید.",
    typeof body.code === "string" ? body.code : undefined);
  return body;
}

function accessSessionId(token: string, subjectId: string): string {
  // Unverified client metadata is only a fail-closed request/session binding.
  // Django still verifies signature, all claims and live authorization state.
  // It never supplies role/completion truth or grants client-side permission.
  try {
    const encoded = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    const claims = JSON.parse(atob(encoded.padEnd(Math.ceil(encoded.length / 4) * 4, "=")));
    if (claims.sub !== subjectId || claims.type !== "access" || typeof claims.sid !== "string" ||
        !/^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i.test(claims.sid)) throw new Error();
    return claims.sid.toLowerCase();
  } catch { throw new Error("Invalid access response"); }
}

export function verifyRegistration(challengeId: string, code: string): Promise<OwnAccount> {
  return verifyPublic("registration", challengeId, code);
}

export function verifyLogin(challengeId: string, code: string): Promise<OwnAccount> {
  return verifyPublic("login", challengeId, code);
}

async function verifyPublic(purpose: "registration" | "login", challengeId: string, code: string): Promise<OwnAccount> {
  identityChannel();
  const expected = generation;
  try { return await withNetworkBudget(async signal => {
    const verify = async () => {
      requireGeneration(expected);
      const csrf = await prepareBrowser(signal);
      requireGeneration(expected);
      const response = await fetch(`/api/v1/auth/session/${purpose}/verify/`, {
        method: "POST", credentials: "same-origin", cache: "no-store",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf, Accept: "application/json" },
        body: JSON.stringify({ challenge_id: challengeId, code: normalizeCode(code) }), signal,
      });
      const result = await readResponse(response);
      requireGeneration(expected);
      if (typeof result.access_token !== "string" || typeof result.account?.id !== "string" ||
          !["ATHLETE", "COACH"].includes(result.account.role) || typeof result.account.profile_complete !== "boolean")
        throw new Error("Invalid verification response");
      const verifiedSessionId = accessSessionId(result.access_token, result.account.id);
      identityChanged();
      accessToken = result.access_token;
      accountId = result.account.id;
      sessionId = verifiedSessionId;
      pendingLogoutBinding = null;
      identityChannel()?.postMessage("identity-changed");
      // Authentication rotated Django's CSRF secret. Every unsafe API operation
      // obtains fresh proof before its mutation; safe completion reads need none.
      return result.account as OwnAccount;
    };
    // Order browser-cookie mutations across same-origin tabs where supported.
    // PostgreSQL remains authoritative even for clients that bypass this lock.
    if (typeof navigator !== "undefined" && navigator.locks)
      return navigator.locks.request("fcp-public-session-change", { signal }, verify);
    return verify();
  }); } catch (failure) {
    // Known pre-auth rejection leaves the current session untouched. Transport
    // loss or a service error may follow a committed authentication, so discard
    // uncertain cached identity without claiming server logout or undoing work.
    const rejectedBeforeAuthentication = failure instanceof RequestFailure && [400, 403, 429].includes(failure.status);
    if (generation === expected && !rejectedBeforeAuthentication) {
      identityChanged();
      identityChannel()?.postMessage("identity-changed");
    }
    throw failure;
  }
}

async function refreshCapability(expected: number, previousAccountId: string | null, signal: AbortSignal,
  previousSessionId: string | null = null): Promise<{ account: OwnAccount; accessToken: string; sessionId: string }> {
  let result;
  for (let attempt = 0; attempt < 2; attempt++) {
    const csrf = await prepareBrowser(signal);
    requireGeneration(expected);
    try {
      result = await readResponse(await fetch("/api/v1/auth/session/refresh/", {
        method: "POST", credentials: "same-origin", cache: "no-store", signal,
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf, Accept: "application/json" },
        body: "{}",
      }));
      break;
    } catch (failure) {
      requireGeneration(expected);
      if (failure instanceof RequestFailure && failure.code === "CSRF_FAILED" && attempt === 0) continue;
      if (failure instanceof RequestFailure && failure.status === 401) identityChanged();
      throw failure;
    }
  }
  requireGeneration(expected);
  if (typeof result.access_token !== "string" || result.token_type !== "Bearer" ||
      !Number.isInteger(result.expires_in) || result.expires_in <= 0 || result.expires_in > 300)
    throw new Error("Invalid refresh response");
  const account = await readResponse(await fetch("/api/v1/me/", {
    credentials: "same-origin", cache: "no-store", signal,
    headers: { Authorization: `Bearer ${result.access_token}`, Accept: "application/json" },
  }));
  requireGeneration(expected);
  if (typeof account.id !== "string" || !["ATHLETE", "COACH"].includes(account.role) ||
      typeof account.profile_complete !== "boolean") throw new Error("Invalid account response");
  const restoredSessionId = accessSessionId(result.access_token, account.id);
  if ((previousAccountId && previousAccountId !== account.id) ||
      (previousSessionId && previousSessionId !== restoredSessionId)) {
    identityChanged();
    throw new RequestFailure(401, "هویت نشست تغییر کرده است. دوباره وارد شوید.", "IDENTITY_CHANGED");
  }
  return { account: account as OwnAccount, accessToken: result.access_token, sessionId: restoredSessionId };
}

async function restoreSession(): Promise<OwnAccount> {
  if (refreshPromise) return refreshPromise;
  const expected = generation;
  const previousAccountId = accountId;
  const previousSessionId = sessionId;
  const restore = () => withNetworkBudget(async signal => {
    const result = await refreshCapability(expected, previousAccountId, signal, previousSessionId);
    requireGeneration(expected);
    accessToken = result.accessToken;
    accountId = result.account.id;
    sessionId = result.sessionId;
    pendingLogoutBinding = null;
    return result.account;
  });
  const attempt = restore();
  refreshPromise = attempt;
  try { return await attempt; }
  finally { if (refreshPromise === attempt) refreshPromise = null; }
}

export async function readOwnAccount(): Promise<OwnAccount> {
  identityChannel();
  if (!accessToken) return restoreSession();
  return authorizedRequest("/api/v1/me/");
}

async function authorizedRequest(path: string, init: RequestInit = {}, expectedAccountId?: string, binary=false) {
  const expected = generation;
  const previousAccountId = expectedAccountId ?? accountId;
  if (!accessToken) await restoreSession();
  return withNetworkBudget(async signal => {
    for (let attempt = 0; attempt < 2; attempt++) {
      requireGeneration(expected);
      if (previousAccountId && previousAccountId !== accountId)
        throw new RequestFailure(401, "هویت نشست تغییر کرده است. دوباره وارد شوید.", "IDENTITY_CHANGED");
      const usedToken = accessToken;
      try {
        const response = await fetch(path, {
          ...init, credentials: "same-origin", cache: "no-store", signal,
          headers: { ...init.headers, Authorization: `Bearer ${usedToken}`, Accept: binary?"*/*":"application/json" },
        });
        const result = binary&&response.ok?await response.blob():await readResponse(response);
        requireGeneration(expected);
        return result;
      } catch (failure) {
        requireGeneration(expected);
        if (failure instanceof RequestFailure && failure.code === "ACCESS_TOKEN_EXPIRED" && attempt === 0) {
          // Another request may already have refreshed this token. Otherwise
          // every overlapping caller joins the same per-tab refresh promise.
          if (accessToken === usedToken) await restoreSession();
          continue;
        }
        if (failure instanceof RequestFailure && failure.status === 401) identityChanged();
        throw failure;
      }
    }
    throw new Error("Access retry exhausted");
  });
}

/** Download bytes with the same account/generation/refresh guards as JSON. */
export async function requestAccountFile(path:string,expectedAccountId:string):Promise<Blob> {
  if(!/^\/api\/v1\/assessment-files\/[0-9a-f-]{36}\/content\/\?grant=[A-Za-z0-9_%:.+~-]+$/.test(path))
    throw new Error("Same-origin signed application file path required");
  const result:Blob=await authorizedRequest(path,{},expectedAccountId,true);
  if(result.size>10*1024*1024||!["image/png","image/jpeg","application/pdf"].includes(result.type))
    throw new Error("Invalid private file response");
  return result;
}

export async function updateDisplayName(displayName: string, expectedAccountId: string): Promise<OwnAccount> {
  const expected = generation;
  const csrf = await withNetworkBudget(signal => prepareBrowser(signal));
  requireGeneration(expected);
  return authorizedRequest("/api/v1/me/profile/", {
    method: "PATCH", headers: { "X-CSRFToken": csrf, "Content-Type": "application/json" },
    body: JSON.stringify({ display_name: displayName }),
  }, expectedAccountId);
}

export async function readDashboard(role: "athlete" | "coach"): Promise<OwnAccount> {
  const result = await authorizedRequest(`/api/v1/dashboards/${role}/`);
  return result.account;
}

/** Existing memory-only session, generation and refresh safeguards for new owned APIs. */
export async function requestAccountResource<T>(path: string, expectedAccountId: string,
  mutation?: { body: unknown; revision?: number; requestKey: string; method?: "PATCH" | "POST" | "PUT" | "DELETE" }): Promise<T> {
  if (!path.startsWith("/api/v1/")) throw new Error("Same-origin API path required");
  const expected = generation;
  if (!mutation) return authorizedRequest(path, {}, expectedAccountId);
  const csrf = await withNetworkBudget(signal => prepareBrowser(signal));
  requireGeneration(expected);
  const multipart=typeof FormData!=="undefined"&&mutation.body instanceof FormData?mutation.body:null;
  return authorizedRequest(path, { method: mutation.method ?? "PATCH", headers: {
    "X-CSRFToken": csrf, ...(!multipart?{"Content-Type":"application/json"}:{}),
    ...(mutation.revision !== undefined ? { "If-Match": `"${mutation.revision}"` } : {}),
    "Idempotency-Key": mutation.requestKey,
  }, body: multipart??JSON.stringify(mutation.body) }, expectedAccountId);
}

export async function logoutPublicSession(expectedAccountId?: string): Promise<void> {
  const binding = accountId && sessionId ? { accountId, sessionId } : pendingLogoutBinding;
  if (expectedAccountId && binding?.accountId !== expectedAccountId)
    throw new RequestFailure(401, "هویت نشست تغییر کرده است. دوباره وارد شوید.", "IDENTITY_CHANGED");
  return endBrowserSession(binding, false);
}

export async function closeCurrentBrowserSession(): Promise<void> {
  // This separate public control explicitly closes the current browser context,
  // including a known ended cookie whose response was lost. It is not an
  // implicit retry of a previously bound account logout.
  pendingLogoutBinding = null;
  return endBrowserSession(null, true);
}

async function endBrowserSession(binding: SessionBinding | null, cookieOnly: boolean): Promise<void> {
  identityChannel();
  if (binding && ((accountId && binding.accountId !== accountId) || (sessionId && binding.sessionId !== sessionId)))
    throw new RequestFailure(401, "هویت نشست تغییر کرده است. دوباره وارد شوید.", "IDENTITY_CHANGED");
  let proof = cookieOnly ? null : accessToken;
  pendingLogoutBinding = binding;
  // Clear local capability before waiting for a lock or a network response.
  // This notification claims only a local identity change, not server revocation.
  identityChanged();
  const expected = generation;
  identityChannel()?.postMessage("logout-intent");
  return withNetworkBudget(async signal => {
    const end = async () => {
      requireGeneration(expected);
      if (!proof && binding) {
        proof = (await refreshCapability(expected, binding.accountId, signal, binding.sessionId)).accessToken;
      }
      let csrfRetried = false;
      let accessRetried = false;
      for (let attempt = 0; attempt < 3; attempt++) {
        requireGeneration(expected);
        const csrf = await prepareBrowser(signal);
        requireGeneration(expected);
        const headers: Record<string, string> = { "Content-Type": "application/json", "X-CSRFToken": csrf, Accept: "application/json" };
        if (proof) headers.Authorization = `Bearer ${proof}`;
        const response = await fetch("/api/v1/auth/session/logout/", {
          method: "POST", credentials: "same-origin", cache: "no-store", signal, headers, body: "{}",
        });
        requireGeneration(expected);
        if (response.status === 204) {
          pendingLogoutBinding = null;
          identityChannel()?.postMessage("signed-out");
          return;
        }
        try { await readResponse(response); }
        catch (failure) {
          if (failure instanceof RequestFailure && failure.code === "CSRF_FAILED" && !csrfRetried) {
            csrfRetried = true;
            continue;
          }
          if (failure instanceof RequestFailure && failure.code === "ACCESS_TOKEN_EXPIRED" && !accessRetried && binding) {
            accessRetried = true;
            // Renew only a temporary proof for this known account. Logout never
            // installs refreshed capability or restores private UI state.
            proof = (await refreshCapability(expected, binding.accountId, signal, binding.sessionId)).accessToken;
            continue;
          }
          throw failure;
        }
        throw new Error("Unexpected logout response");
      }
      throw new Error("Logout retry exhausted");
    };
    if (typeof navigator !== "undefined" && navigator.locks)
      return navigator.locks.request("fcp-public-session-change", { signal }, end);
    return end();
  });
}
