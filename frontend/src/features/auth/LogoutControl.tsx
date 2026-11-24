"use client";

import { useRouter } from "next/navigation";
import { useAuthentication } from "./AuthProvider";

export function LogoutControl({ className }: { className?: string }) {
  const { phase, signOut } = useAuthentication();
  const router = useRouter();
  async function endSession() {
    try { await signOut(); router.replace("/sign-in"); }
    catch { /* Provider presents the failure without claiming server success. */ }
  }
  return <button className={className} type="button" onClick={endSession} disabled={phase === "signing_out"}>
    {phase === "signing_out" ? "در حال خروج…" : "خروج"}
  </button>;
}
