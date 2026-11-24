"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { OwnAccount, readDashboard } from "./publicSession";
import { AuthProvider, useAuthentication } from "./AuthProvider";
import { RequestFailure } from "./otpRequests";
import { AccountDetails } from "./AccountDetails";
import { NameForm } from "./NameForm";
import { LogoutControl } from "./LogoutControl";
import styles from "./auth.module.css";
import { AccountShell } from "../ui/PlatformShell";

type View = "complete" | "profile" | "athlete" | "coach";
export function RestrictedAccount({ view = "complete" }: { view?: View }) {
  return <AuthProvider key={view}><AccountView view={view} /></AuthProvider>;
}

function AccountView({ view }: { view: View }) {
  const router = useRouter();
  const { account, phase, message, restore, acceptProfile, reject } = useAuthentication();
  const [ready, setReady] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    setReady(false); setError("");
    async function load() {
      const own = await restore();
      if (!active) return;
      if ((view === "athlete" || view === "coach") && !own.profile_complete) {
        router.replace("/complete-profile"); return;
      }
      const result = view === "athlete" || view === "coach" ? await readDashboard(view) : own;
      if (active) { acceptProfile(result); setReady(true); }
    }
    load().catch(failure => {
      if (!active) return;
      reject(failure);
      if (failure instanceof RequestFailure && failure.code === "PROFILE_INCOMPLETE") {
        router.replace("/complete-profile"); return;
      }
      if (active && failure instanceof RequestFailure && failure.status === 401 && failure.code !== "IDENTITY_CHANGED") {
        router.replace("/sign-in"); return;
      }
      if (active) { setReady(false); setError(failure instanceof RequestFailure ? failure.message : "سرویس موقتاً در دسترس نیست."); }
    });
    return () => { active = false; };
  }, [view, router, restore, acceptProfile, reject, attempt]);
  function saved(result: OwnAccount) {
    acceptProfile(result);
    if (view === "complete") router.replace(result.role === "ATHLETE" ? "/athlete/dashboard" : "/coach/dashboard");
  }
  const dashboard = view === "athlete" || view === "coach";
  return <AccountShell title={view === "complete" ? "تکمیل حساب" : view === "profile" ? "پروفایل من" : view === "athlete" ? "داشبورد ورزشکار" : "داشبورد مربی"}
    role={account?.role} name={account?.profile.display_name} complete={account?.profile_complete} view={view}
    actions={<LogoutControl className={styles.quietButton} />}>
    {(error || message) && <section className={styles.problemCard}><p role="alert">{error || message}</p><Link href="/sign-in">رفتن به صفحهٔ ورود</Link>
      {phase === "unavailable" && <div><button className={styles.quietButton} onClick={() => setAttempt(value => value + 1)}>تلاش دوباره</button></div>}</section>}
    {!ready && !error && !message && <section className={styles.loadingCard}><p role="status">در حال دریافت اطلاعات حساب…</p><span className={styles.skeleton} aria-hidden="true" /><span className={styles.skeleton} aria-hidden="true" /></section>}
    {ready && account && !error && <>
      <section className={styles.welcomeCard}><div><p className={styles.eyebrow}>{account.role === "ATHLETE" ? "فضای شخصی ورزشکار" : "فضای شخصی مربی"}</p>
        <h2>{account.profile_complete ? <><bdi>{account.profile.display_name}</bdi>، خوش آمدید.</> : "برای شروع، نام خود را ثبت کنید."}</h2>
        <p>{account.profile_complete ? "اطلاعات حساب شما اینجاست؛ هر زمان بخواهید می‌توانید نام نمایشی خود را به‌روز کنید." : "حساب شما هنوز تکمیل نشده است. با یک نام نمایشی، حساب را برای ورود به داشبورد آماده کنید."}</p></div>
        <span className={styles.statusPill}>{account.profile_complete ? "حساب تکمیل شده" : "در انتظار تکمیل نام"}</span></section>
      <div className={styles.contentGrid}><section className={styles.infoCard}><h2>اطلاعات حساب</h2><p className={styles.sectionIntro}>اطلاعات واقعی ثبت‌شده در حساب شما؛ شماره و نقش قابل ویرایش نیستند.</p><AccountDetails account={account} />
        {!dashboard && <div className={styles.nameEditor}><h3>{account.profile_complete ? "ویرایش نام نمایشی" : "نام شما در هم‌قدم"}</h3><NameForm account={account} onSaved={saved} /></div>}</section>
        <aside className={styles.actionCard}><h2>{dashboard ? "حساب، به سبک شما" : "همراهی از یک نام شروع می‌شود"}</h2>
          <p>{dashboard ? "نام نمایشی و اطلاعات حساب خود را مرور کنید. همهٔ تغییرات نام در پروفایل شما ذخیره می‌شوند." : "نامی انتخاب کنید که با آن شناخته شوید. نام فارسی، لاتین و ترکیبی پذیرفته می‌شود."}</p>
          {dashboard && <Link className={styles.primaryButton} href="/account/profile">ویرایش پروفایل</Link>}
          {view === "profile" && account.profile_complete && <Link className={styles.quietLink} href={account.role === "ATHLETE" ? "/athlete/dashboard" : "/coach/dashboard"}>بازگشت به داشبورد</Link>}
          {account.role === "COACH" && <p>ساخت حساب مربی به معنی تأیید صلاحیت حرفه‌ای نیست. وضعیت فعلی را در اطلاعات حساب می‌بینید.</p>}
        </aside></div>
      <footer className={styles.accountFooter}>اطلاعات این صفحه متعلق به حساب فعلی شماست.</footer>
    </>}
  </AccountShell>;
}
