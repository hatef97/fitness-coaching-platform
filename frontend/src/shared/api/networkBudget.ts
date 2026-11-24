/** Availability budget only; server UTC time remains authorization truth. */
export async function withNetworkBudget<T>(operation: (signal: AbortSignal) => Promise<T>): Promise<T> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15_000);
  try { return await operation(controller.signal); }
  finally { clearTimeout(timeout); }
}
