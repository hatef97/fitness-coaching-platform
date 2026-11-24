import Link from "next/link";
import type { ReactNode } from "react";
import styles from "./platform.module.css";

export function Brand({ inverse = false }: { inverse?: boolean }) {
  return <Link href="/" className={`${styles.brand} ${inverse ? styles.inverse : ""}`} aria-label="هم‌قدم، صفحهٔ نخست">
    <span className={styles.brandMark} aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="M8 23V13a5 5 0 0 1 10 0v6a4 4 0 0 0 8 0V9M5 23h6M23 9h6" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" /></svg></span>
    <span><strong>هم‌قدم</strong><small>مربیگری تناسب اندام</small></span>
  </Link>;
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
      <footer className={styles.panelFoot}>با اطلاعات واقعی خودتان، در حساب متعلق به خودتان.<br /><small>نمایش دانشگاهی فقط با شماره‌های نمونهٔ مجاز انجام می‌شود.</small></footer>
    </section>
  </main>;
}

export function AccountShell({ children, title, role, name, complete, view, actions }: {
  children: ReactNode; title: string; role?: "ATHLETE" | "COACH"; name?: string; complete?: boolean;
  view: "complete" | "profile" | "athlete" | "coach"; actions: ReactNode;
}) {
  const dashboard = role === "COACH" ? "/coach/dashboard" : "/athlete/dashboard";
  return <div className={styles.workspace}>
    <header className={styles.topbar}><Brand /><span className={styles.topbarNote}>حساب شخصی شما</span><div className={styles.topbarActions}>{actions}</div></header>
    <div className={styles.workspaceGrid}>
      <aside className={styles.sidebar} aria-label="ناوبری حساب">
        <div className={styles.identity}><span className={styles.avatar} aria-hidden="true">{Array.from(name?.trim() || "ه")[0]}</span><strong><bdi>{name || "به هم‌قدم خوش آمدید"}</bdi></strong><small>{role ? role === "ATHLETE" ? "حساب ورزشکار" : "حساب مربی" : "در حال دریافت حساب"}</small></div>
        <nav aria-label="بخش‌های حساب">{role && complete && <Link href={dashboard} aria-current={view === "athlete" || view === "coach" ? "page" : undefined}><span aria-hidden="true">◈</span> داشبورد من</Link>}
          <Link href={complete ? "/account/profile" : "/complete-profile"} aria-current={view === "profile" || view === "complete" ? "page" : undefined}><span aria-hidden="true">◎</span> {complete ? "پروفایل من" : "تکمیل حساب"}</Link></nav>
        <p className={styles.sidebarFoot}>یک قدم کوچک،<br />شروع یک همراهی بهتر.</p>
      </aside>
      <main className={styles.workspaceMain}><div className={styles.pageHeading}><p className={styles.eyebrow}>هم‌قدم / حساب شخصی</p><h1>{title}</h1></div>{children}</main>
    </div>
  </div>;
}
