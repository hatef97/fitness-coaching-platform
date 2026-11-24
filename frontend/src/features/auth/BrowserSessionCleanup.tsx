"use client";

import { useState } from "react";
import { closeCurrentBrowserSession } from "./publicSession";
import { RequestFailure } from "./otpRequests";
import styles from "./auth.module.css";

export function BrowserSessionCleanup() {
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState("");
  async function closePreviousSession() {
    if (pending) return;
    setPending(true); setMessage("");
    try {
      await closeCurrentBrowserSession();
      // Discard any in-memory OTP challenge when closing this browser context.
      window.location.replace("/sign-in");
    } catch (failure) {
      setMessage(`خروج از نشست در سرور تأیید نشد. ${failure instanceof RequestFailure ? failure.message : "سرویس موقتاً در دسترس نیست."}`);
    } finally { setPending(false); }
  }
  return <aside aria-label="بستن نشست قبلی" className={styles.recovery}>
    <p>اگر ورود قبلی نیمه‌کاره مانده است، می‌توانید نشست قبلی این مرورگر را ببندید و دوباره وارد شوید.</p>
    <button className={styles.quietButton} type="button" onClick={closePreviousSession} disabled={pending}>
      {pending ? "در حال خروج…" : "خروج از نشست قبلی"}
    </button>
    {message && <p role="alert" className={styles.error}>{message}</p>}
  </aside>;
}
