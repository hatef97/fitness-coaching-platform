"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { PendingChallenge, PublicRole, requestRegistration, requestLogin, RequestFailure, RetryInfo } from "./otpRequests";
import styles from "./auth.module.css";
import { OTPVerification } from "./OTPVerification";
import { BrowserSessionCleanup } from "./BrowserSessionCleanup";
import { canonicalPhone, PhoneNumberError } from "./phone";
import { AuthFrame } from "../ui/PlatformShell";
import { demoDisclosureTitle, demoDisclosureExplanation } from "./demoCopy";

export function OTPRequestForm({ mode }: { mode: "registration" | "login" }) {
  const registering = mode === "registration";
  const actionLabel = registering ? "ثبت‌نام" : "ورود";
  const [phone, setPhone] = useState("");
  const [role, setRole] = useState<PublicRole>("ATHLETE");
  const [pending, setPending] = useState(false);
  const [ready, setReady] = useState(false);
  const [accepted, setAccepted] = useState<PendingChallenge | null>(null);
  const [error, setError] = useState("");
  const [phoneInvalid, setPhoneInvalid] = useState(false);
  const [expiresAt, setExpiresAt] = useState(0);
  const [expired, setExpired] = useState(false);
  const [nextRequestAt, setNextRequestAt] = useState(0);
  const [seconds, setSeconds] = useState(0);
  const [retry, setRetry] = useState<RetryInfo | null>(null);
  useEffect(() => {
    setReady(true);
    const update = () => {
      setSeconds(Math.max(0, Math.ceil((nextRequestAt - Date.now()) / 1000)));
      if (nextRequestAt > 0 && Date.now() >= nextRequestAt) {
        setNextRequestAt(0); setRetry(null); setError("");
      }
      if (expiresAt && Date.now() >= expiresAt) { setAccepted(null); setExpiresAt(0); setExpired(true); }
    };
    update();
    const timer = window.setInterval(update, 1000);
    return () => window.clearInterval(timer);
  }, [nextRequestAt, expiresAt]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!ready || pending || Date.now() < nextRequestAt) return;
    setPending(true);
    setError(""); setRetry(null); setPhoneInvalid(false); setAccepted(null); setExpiresAt(0); setExpired(false);
    try {
      const number = canonicalPhone(phone);
      const result = await (registering ? requestRegistration(number, role) : requestLogin(number));
      setAccepted(result);
      setExpiresAt(Date.now() + result.expires_in * 1000);
      setNextRequestAt(Date.now() + result.resend_after * 1000);
    } catch (failure) {
      setPhoneInvalid(failure instanceof PhoneNumberError || failure instanceof RequestFailure && failure.status === 400);
      setError(failure instanceof RequestFailure || failure instanceof PhoneNumberError ? failure.message : "ارتباط با سرویس برقرار نشد. دوباره تلاش کنید.");
      if (failure instanceof RequestFailure && failure.status === 429 && failure.retry) {
        setRetry(failure.retry);
        // The duration is relative to server time, independent of browser clock skew.
        setNextRequestAt(Date.now() + failure.retry.seconds * 1000);
        setError(failure.retry.reason === "RESEND_COOLDOWN" ? "برای ارسال دوبارهٔ کد کمی صبر کنید."
          : failure.retry.reason === "REQUEST_QUOTA" ? "سهمیهٔ درخواست کد در این بازه تکمیل شده است. تا زمان اعلام‌شده صبر کنید."
          : "تعداد درخواست‌ها بیش از حد مجاز است. تا پایان زمان انتظار صبر کنید.");
      }
    } finally { setPending(false); }
  }

  return (
    <AuthFrame mode={mode}>
      <div className={styles.steps} aria-label="مراحل ورود"><span aria-current={!accepted ? "step" : undefined}><b>۱</b> شمارهٔ همراه</span><i aria-hidden="true" /><span aria-current={accepted ? "step" : undefined}><b>۲</b> تأیید کد</span></div>
      <p className={styles.eyebrow}>{registering ? "یک شروع تازه" : "خوش برگشتید"}</p>
      <h1>{registering ? "حساب خودتان را بسازید" : "ورود به حساب شما"}</h1>
      <p className={styles.intro}>{registering ? "شمارهٔ همراه و نقش خود را وارد کنید. ساخت حساب پس از تأیید کد انجام می‌شود." : "با شمارهٔ همراه حساب خود، مسیرتان را ادامه دهید."}</p>
      <form className={styles.form} onSubmit={submit} aria-busy={!ready || pending}>
        <label htmlFor="phone">شمارهٔ همراه</label>
        <input className={styles.input} id="phone" type="tel" inputMode="tel" autoComplete="tel" dir="ltr" maxLength={32}
          required disabled={!ready || pending} value={phone} placeholder="09xxxxxxxxx"
          onChange={event => { setPhone(event.target.value); setAccepted(null); setExpiresAt(0); setPhoneInvalid(false); setError(""); }}
          aria-invalid={phoneInvalid} aria-describedby="phone-guidance request-error" />
        <p id="phone-guidance" className={styles.guidance}>شمارهٔ ایران با پیش‌شمارهٔ <bdi dir="ltr">09</bdi> یا <bdi dir="ltr">+989</bdi>؛ ارقام فارسی هم پذیرفته می‌شوند.</p>
        {registering && <fieldset className={styles.roles} disabled={!ready || pending}>
          <legend>نقش حساب</legend>
          <label><input type="radio" name="role" value="ATHLETE" checked={role === "ATHLETE"} onChange={() => { setRole("ATHLETE"); setAccepted(null); setExpiresAt(0); }} /><span><strong>ورزشکار</strong><small>برای مسیر شخصی من</small></span></label>
          <label><input type="radio" name="role" value="COACH" checked={role === "COACH"} onChange={() => { setRole("COACH"); setAccepted(null); setExpiresAt(0); }} /><span><strong>مربی</strong><small>حساب اختصاصی مربی</small></span></label>
        </fieldset>}
        <p id="request-error" role="alert" className={styles.error}>{error}</p>
        {retry && seconds > 0 && <p id="retry-details" role="status" aria-live="polite" className={styles.guidance}>
          زمان انتظار: {seconds.toLocaleString("fa-IR")} ثانیه.
          {retry.retryAt && <> زمان مجاز بعدی به وقت دستگاه شما: <time dateTime={retry.retryAt}>
            {new Date(retry.retryAt).toLocaleString("fa-IR", { hour: "2-digit", minute: "2-digit", second: "2-digit", year: "numeric", month: "2-digit", day: "2-digit" })}
          </time></>}
        </p>}
        <button className={styles.primaryButton} disabled={!ready || pending || seconds > 0} type="submit">
          {pending ? "در حال ارسال درخواست…" : seconds > 0 ? `ارسال دوباره پس از ${seconds.toLocaleString("fa-IR")} ثانیه` : accepted ? "ارسال دوبارهٔ کد" : `دریافت کد ${actionLabel}`}
        </button>
      </form>
      <p className={styles.requestStatus} role="status" aria-live="polite">{accepted?.message || ""}</p>
      {expired && <p role="alert" className={styles.error}>زمان نمایش کد تمام شد. یک کد تازه درخواست کنید.</p>}
      {accepted && <OTPVerification key={accepted.challenge_id} challengeId={accepted.challenge_id} mode={mode}
        demoCode={accepted.demo_otp} onVerified={() => { setAccepted(null); setExpiresAt(0); }} />}
      {!accepted && <aside className={styles.demoNotice}><strong>{demoDisclosureTitle}</strong><p>{demoDisclosureExplanation}</p></aside>}
      {!registering && <aside aria-label="راهنمای دسترسی به حساب" className={styles.recovery}>
        <p>ورود نسخهٔ دمو با هر شمارهٔ همراه معتبرِ ثبت‌شده انجام می‌شود. اگر هنوز حساب ندارید، ابتدا ثبت‌نام کنید. حساب‌های ایمیلی پیشین خودکار به شماره متصل نمی‌شوند. تغییر شماره، اتصال حساب یا بازیابی جایگزین در این نسخه ارائه نمی‌شود.</p>
        <p>نشست معتبر قبلی تا پایان اعتبار یا لغو آن قابل استفاده است؛ این محدودیت، تعهدات حریم خصوصی و حذف داده را از بین نمی‌برد.</p>
        <Link href="/account/profile">مشاهدهٔ حساب با نشست فعلی</Link>
      </aside>}
      <p className={styles.switchPage}>{registering ? "از قبل حساب دارید؟ " : "هنوز همراه ما نیستید؟ "}<Link href={registering ? "/sign-in" : "/register"}>{registering ? "وارد شوید" : "ساخت حساب جدید"}</Link></p>
      {!registering && <BrowserSessionCleanup />}
    </AuthFrame>
  );
}
