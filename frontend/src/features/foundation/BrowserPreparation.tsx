"use client";

import { useEffect, useRef, useState } from "react";
import { prepareBrowser } from "../../shared/api/csrf";
import styles from "./BrowserPreparation.module.css";

export function BrowserPreparation() {
  const csrfToken = useRef<string | null>(null);
  const [pending, setPending] = useState(false);
  const [ready, setReady] = useState(false);
  const [message, setMessage] = useState("");
  useEffect(() => { setReady(true); }, []);

  async function prepare() {
    if (!ready || pending) return;
    setPending(true);
    setMessage("در حال آماده‌سازی مرورگر…");
    try {
      csrfToken.current = await prepareBrowser();
      setMessage("مرورگر برای ادامه آماده است.");
    } catch {
      csrfToken.current = null;
      setMessage("آماده‌سازی انجام نشد. دوباره تلاش کنید.");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className={styles.preparation}>
      <button type="button" onClick={prepare} disabled={!ready || pending} aria-busy={!ready || pending}>
        آماده‌سازی مرورگر <span aria-hidden="true">←</span>
      </button>
      <p role="status" aria-live="polite" className={styles.feedback}>{message}</p>
    </div>
  );
}
