"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { normalizeCode, verifyRegistration, verifyLogin } from "./publicSession";
import { RequestFailure } from "./otpRequests";
import styles from "./auth.module.css";

export function OTPVerification({ challengeId, mode, demoCode, onVerified }: {
  challengeId: string; mode: "registration" | "login"; demoCode: string | null; onVerified: () => void;
}) {
  const router = useRouter();
  const [code, setCode] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    setPending(true); setError("");
    try {
      const account = await (mode === "registration" ? verifyRegistration(challengeId, code) : verifyLogin(challengeId, code));
      setCode("");
      onVerified();
      router.replace(!account.profile_complete ? "/complete-profile" : account.role === "ATHLETE" ? "/athlete/dashboard" : "/coach/dashboard");
    } catch (failure) {
      setError(failure instanceof RequestFailure ? failure.message : "ارتباط برقرار نشد. دوباره تلاش کنید.");
      setCode("");
    } finally { setPending(false); }
  }
  return <section className={styles.verification} aria-label="تأیید کد"><form className={styles.form} onSubmit={submit} aria-busy={pending}>
    <label htmlFor="verification-code">کد تأیید</label>
    <input className={`${styles.input} ${styles.codeInput}`} id="verification-code" type="text" inputMode="numeric" autoComplete="one-time-code"
      dir="ltr" required minLength={8} maxLength={8} value={code} disabled={pending}
      onChange={event => setCode(normalizeCode(event.target.value))} aria-describedby="code-guidance verify-error" />
    <p id="code-guidance" className={styles.guidance}>کد هشت‌رقمی را وارد کنید. اعتبار آن پنج دقیقه است؛ ارقام فارسی و عربی هم پذیرفته می‌شوند.</p>
    <p role="alert" id="verify-error" className={styles.error}>{error}</p>
    <button className={styles.primaryButton} type="submit" disabled={pending}>{pending ? "در حال تأیید…" : mode === "registration" ? "تأیید و ساخت حساب" : "تأیید و ورود"}</button>
  </form><aside className={styles.demoNotice} data-private-otp>
    <strong>نمایش دانشگاهی؛ تأیید مالکیت شماره نیست</strong>
    {demoCode ? <><p>کد واقعی این درخواست، فقط برای شمارهٔ نمونهٔ مجاز:</p><output className={styles.demoCode} data-demo-otp aria-label="کد نمایشی" dir="ltr">{demoCode}</output></>
      : <p>اگر شماره در فهرست نمونه‌های مجاز باشد، کد در این بخش نمایش داده می‌شود.</p>}
    <small>این کد را در تصویر، گزارش یا فایل ذخیره نکنید.</small>
  </aside></section>;
}
