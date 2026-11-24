export function decodeCsrfBootstrap(value: unknown): string {
  if (
    typeof value !== "object" || value === null ||
    !("csrfToken" in value) || typeof value.csrfToken !== "string" ||
    !/^[a-zA-Z0-9]{64}$/.test(value.csrfToken)
  ) {
    throw new Error("Invalid CSRF bootstrap response");
  }
  return value.csrfToken;
}

export async function prepareBrowser(signal?: AbortSignal): Promise<string> {
  const response = await fetch("/api/v1/auth/csrf/", {
    method: "GET", credentials: "same-origin", cache: "no-store",
    headers: { Accept: "application/json" },
    signal,
  });
  if (!response.ok) throw new Error("Browser preparation unavailable");
  return decodeCsrfBootstrap(await response.json());
}
