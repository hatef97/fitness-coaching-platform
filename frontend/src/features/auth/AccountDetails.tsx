import { OwnAccount } from "./publicSession";
import styles from "./auth.module.css";

export function AccountDetails({ account }: { account: OwnAccount }) {
  return <>
    <dl className={styles.details}>
      <div><dt>نام نمایشی</dt><dd data-testid="own-name"><bdi style={{ whiteSpace: "pre-wrap" }}>{account.profile.display_name || "هنوز ثبت نشده"}</bdi></dd></div>
      {account.phone && <div><dt>شمارهٔ همراه</dt><dd dir="ltr" data-testid="own-phone">{account.phone}</dd></div>}
      {account.email && <div><dt>ایمیل حساب پیشین</dt><dd dir="ltr" data-testid="own-email">{account.email}</dd></div>}
      <div><dt>نقش حساب</dt><dd data-testid="own-role">{account.role === "ATHLETE" ? "ورزشکار" : "مربی"}</dd></div>
      <div><dt>روش تأیید</dt><dd>{account.verification_method === "DEMO_OTP" ? "کد نسخهٔ دمو" : "ایمیل حساب پیشین"}</dd></div>
      {account.phone && <div><dt>مالکیت شماره</dt><dd>تأیید نشده؛ فقط تست نسخهٔ دمو</dd></div>}
    </dl>
    {account.verification_method === "DEMO_OTP" && <p className={styles.proofNote}>کد نسخهٔ دمو با موفقیت بررسی شده است؛ این روش، مالکیت واقعی شمارهٔ همراه را اثبات نمی‌کند.</p>}
    {account.role === "COACH" && <p className={styles.proofNote}>{account.coach_verification_status === "VERIFIED"
      ? "صلاحیت مربی تأییدشده است." : "صلاحیت مربی هنوز تأیید نشده است."}</p>}
  </>;
}
