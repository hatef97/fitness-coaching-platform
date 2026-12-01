"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { useAuthentication } from "../auth/AuthProvider";
import { accountHome } from "../auth/accountHome";
import styles from "./platform.module.css";

export function Brand({ inverse = false }: { inverse?: boolean }) {
  const { phase, account } = useAuthentication();
  const href = account && (phase === "authenticated_complete" || phase === "authenticated_incomplete")
    ? accountHome(account) : phase === "anonymous" ? "/" : null;
  const contents = <>
    <span className={styles.brandMark} aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="M8 23V13a5 5 0 0 1 10 0v6a4 4 0 0 0 8 0V9M5 23h6M23 9h6" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" /></svg></span>
    <span><strong>هم‌قدم</strong><small>مربیگری تناسب اندام</small></span>
  </>;
  const className = `${styles.brand} ${inverse ? styles.inverse : ""}`;
  return href ? <Link href={href} className={className} aria-label="هم‌قدم، صفحهٔ نخست">{contents}</Link>
    : <span className={className} aria-label="هم‌قدم، صفحهٔ نخست" aria-disabled="true">{contents}</span>;
}

export function AuthFrame({ children, mode }: { children: ReactNode; mode: "registration" | "login" }) {
  return <main className={styles.authLayout}>
    <aside className={styles.story} aria-label="هم‌قدم">
      <div className={styles.storyTop}><Brand inverse /><span className={styles.edition}>ورزشکار و مربی</span></div>
      <div className={styles.storyText}><p className={styles.eyebrow}>هر مسیر، یک شروع دارد</p>
        <h2>با هم،<br />یک قدم نزدیک‌تر.</h2><p>حسابی برای شما؛ نقطهٔ شروع همراهی آگاهانه در مسیر تندرستی.</p></div>
      <div className={styles.pathArt} aria-hidden="true"><div /><div /><div /><span>هم‌قدم</span><svg viewBox="0 0 300 220" fill="none"><path d="M28 172C85 172 64 58 135 58s40 115 116 115" stroke="currentColor" strokeWidth="3" strokeLinecap="round" /><circle cx="28" cy="172" r="8" fill="currentColor" /><circle cx="251" cy="173" r="11" fill="currentColor" /></svg></div>
      <div className={styles.storyFoot}><span className={styles.dot} /> حساب شخصی · اطلاعات متعلق به شما</div>
    </aside>
    <section className={styles.authPanel} aria-label={mode === "registration" ? "ساخت حساب" : "ورود به حساب"}>
      <div className={styles.panelTop}><span>به هم‌قدم خوش آمدید</span><Link href={mode === "registration" ? "/sign-in" : "/register"}>{mode === "registration" ? "ورود به حساب" : "ساخت حساب"}<span aria-hidden="true"> ↗</span></Link></div>
      <div className={styles.formArea}>{children}</div>
      <footer className={styles.panelFoot}>برای تست، از اطلاعات آزمایشی استفاده کنید.<br /><small>تست برای نسخه دمو؛ نمایش کد فقط در محیط محلی دمو فعال است.</small></footer>
    </section>
  </main>;
}

export type AccountView = "complete" | "profile" | "athlete" | "coach" | "professional" | "packages" | "capacity" | "engagements" | "request";

export function AccountShell({ children, title, role, name, complete, view, actions }: {
  children: ReactNode; title: string; role?: "ATHLETE" | "COACH"; name?: string; complete?: boolean;
  view: AccountView; actions: ReactNode;
}) {
  const dashboard = role && complete ? accountHome({ role, profile_complete: complete }) : "/complete-profile";
  return <div className={styles.workspace}>
    <header className={styles.topbar}><Brand /><span className={styles.topbarNote}>حساب شخصی شما</span><div className={styles.topbarActions}>{actions}</div></header>
    <div className={styles.workspaceGrid}>
      <aside className={styles.sidebar} aria-label="ناوبری حساب">
        <div className={styles.identity}><span className={styles.avatar} aria-hidden="true">{Array.from(name?.trim() || "ه")[0]}</span><strong><bdi>{name || "به هم‌قدم خوش آمدید"}</bdi></strong><small>{role ? role === "ATHLETE" ? "حساب ورزشکار" : "حساب مربی" : "در حال دریافت حساب"}</small></div>
        <nav aria-label="بخش‌های حساب">{role && complete && <Link href={dashboard} aria-current={view === "athlete" || view === "coach" ? "page" : undefined}><span aria-hidden="true">◈</span> داشبورد من</Link>}
          <Link href={complete ? "/account/profile" : "/complete-profile"} aria-current={view === "profile" || view === "complete" ? "page" : undefined}><span aria-hidden="true">◎</span> {complete ? "پروفایل من" : "تکمیل حساب"}</Link>
          <Link href="/coaches">مربیان هم‌قدم</Link>
          {role && complete && <Link href={role === "COACH" ? "/coach/engagements" : "/athlete/engagements"} aria-current={view === "engagements" ? "page" : undefined}>همکاری‌های من</Link>}
          {role === "COACH" && complete && <><Link href="/coach/professional-profile" aria-current={view === "professional" ? "page" : undefined}>معرفی حرفه‌ای من</Link>
            <Link href="/coach/packages" aria-current={view === "packages" ? "page" : undefined}>بسته‌های خدمت من</Link>
            <Link href="/coach/capacity" aria-current={view === "capacity" ? "page" : undefined}>ظرفیت همکاری</Link></>}</nav>
        <p className={styles.sidebarFoot}>یک قدم کوچک،<br />شروع یک همراهی بهتر.</p>
      </aside>
      <main className={styles.workspaceMain}><div className={styles.pageHeading}><p className={styles.eyebrow}>هم‌قدم / حساب شخصی</p><h1>{title}</h1></div>{children}</main>
    </div>
  </div>;
}
