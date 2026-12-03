"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useAuthentication } from "./AuthProvider";
import { accountHome } from "./accountHome";
import { onIdentityChange } from "./publicSession";
import styles from "./auth.module.css";

/** Reuses cookie/memory restoration; a public page never assumes a guest. */
export function PublicRouteGuard({ children }: { children: React.ReactNode }) {
  const { phase, message, restore } = useAuthentication();
  const router = useRouter();
  const pathname = usePathname();
  const [checkedPath, setCheckedPath] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    let sequence = 0;
    async function check() {
      const current = ++sequence;
      setCheckedPath(null);
      try {
        const account = await restore();
        if (active && current === sequence) router.replace(accountHome(account));
      } catch {
        if (active && current === sequence) setCheckedPath(pathname);
      }
    }
    void check();
    const resumed = (event: PageTransitionEvent) => { if (event.persisted) void check(); };
    window.addEventListener("pageshow", resumed);
    const unsubscribe = onIdentityChange(source => {
      // A peer's logout intent is a revocation signal, not permission to adopt
      // a cookie from an overlapping authentication response. Explicit new
      // navigation/retry can restore later; obsolete checks cannot do so.
      if (source === "peer-logout") {
        sequence++;
        setCheckedPath(pathname);
        return;
      }
      // A local 401 is this check's terminal guest result, never a retry signal.
      if (source !== "peer") return;
      setCheckedPath(null);
      // Let the provider invalidate the old identity before starting a new read.
      queueMicrotask(() => { if (active) void check(); });
    });
    return () => { active = false; unsubscribe(); window.removeEventListener("pageshow", resumed); };
  }, [pathname, router, restore, attempt]);

  if (checkedPath === pathname && phase === "anonymous") return <>{children}</>;
  return <main className={styles.loadingCard} aria-busy={phase === "bootstrapping"}>
    {phase === "unavailable" ? <><p role="alert">{message}</p><button className={styles.quietButton}
      onClick={() => setAttempt(value => value + 1)}>تلاش دوباره</button></>
      : <p role="status">در حال بررسی نشست شما…</p>}
  </main>;
}
