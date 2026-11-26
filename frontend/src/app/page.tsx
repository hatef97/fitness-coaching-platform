import styles from "../features/ui/landing.module.css";
import { Brand } from "../features/ui/PlatformShell";
import Link from "next/link";
import { PublicRouteGuard } from "../features/auth/PublicRouteGuard";

export default function Home() {
  return (
    <PublicRouteGuard><div className={styles.page}>
      <header className={styles.header}>
        <Brand /><nav aria-label="ورود به هم‌قدم"><Link href="/coaches">مربیان</Link><Link href="/sign-in">ورود</Link><Link className={styles.join} href="/register">ساخت حساب</Link></nav>
      </header>
      <main className={styles.hero}>
        <section aria-labelledby="welcome">
          <p className={styles.eyebrow}>مسیر تندرستی، با همراهی آگاهانه</p>
          <h1 id="welcome">قدم‌های کوچک،<br /><em>شروع‌های بزرگ.</em></h1>
          <p className={styles.intro}>هم‌قدم، فضای شخصی ورزشکار و مربی. حساب خود را بسازید و اطلاعاتتان را در یک جای روشن و ساده مدیریت کنید.</p>
          <div className={styles.actions}><Link className={styles.primary} href="/register">شروع همراهی <span aria-hidden="true">←</span></Link><Link href="/sign-in">از قبل حساب دارید؟ ورود</Link></div>
          <p className={styles.note}>برای تست نسخهٔ دمو، هر شمارهٔ همراه معتبر ایرانی پذیرفته می‌شود. کد را از روی صفحه وارد کنید؛ این روش، مالکیت واقعی شماره را تأیید نمی‌کند.</p>
        </section>
        <div className={styles.art} aria-hidden="true">
          <svg viewBox="0 0 360 390" fill="none"><circle cx="180" cy="184" r="134" stroke="currentColor" opacity=".25" /><circle cx="180" cy="184" r="100" stroke="currentColor" opacity=".3" /><path d="M80 268V143a48 48 0 0 1 96 0v78a44 44 0 0 0 88 0V106" stroke="currentColor" strokeWidth="18" strokeLinecap="round" /><path d="M61 268h38M245 106h38" stroke="currentColor" strokeWidth="9" strokeLinecap="round" /></svg>
          <p>حرکت · تعادل · تداوم</p>
        </div>
      </main>
      <footer className={styles.footer}><span>هم‌قدم، سکوی مربیگری تناسب اندام</span><span>نسخهٔ دمو · حساب شخصی ورزشکار و مربی</span></footer>
    </div></PublicRouteGuard>
  );
}
