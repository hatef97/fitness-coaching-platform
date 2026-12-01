"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuthentication } from "../auth/AuthProvider";
import { OwnAccount } from "../auth/publicSession";
import { RequestFailure } from "../auth/otpRequests";
import { LogoutControl } from "../auth/LogoutControl";
import { AccountShell, AccountView } from "./PlatformShell";
import authStyles from "../auth/auth.module.css";

export function AuthorizedWorkspace({ title, view, role, children }: { title: string; view: AccountView;
  role: "ATHLETE" | "COACH"; children: (account: OwnAccount) => React.ReactNode }) {
  const { account, phase, restore } = useAuthentication();
  const [error, setError] = useState("");
  const [ready, setReady] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let current = true;
    setReady(false); setError("");
    restore().then(() => { if (current) setReady(true); })
      .catch(failure => { if (current) setError(failure instanceof RequestFailure && failure.status === 401
        ? `برای مدیریت این بخش، با حساب ${role === "COACH" ? "مربی" : "ورزشکار"} وارد شوید.` : "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید."); });
    return () => { current = false; };
  }, [restore, attempt, role]);
  return <AccountShell title={title} role={account?.role} name={account?.profile.display_name}
    complete={account?.profile_complete} view={view} actions={<LogoutControl className={authStyles.quietButton} />}>
    {ready && phase === "authenticated_complete" && account?.role === role ? children(account) :
      <section><p role={error || (ready && account?.role !== role) ? "alert" : "status"}>
        {error || (ready && account?.role !== role ? `این بخش برای حساب ${role === "COACH" ? "مربی" : "ورزشکار"} است.` : ready && !account?.profile_complete ? "ابتدا نام نمایشی حساب را تکمیل کنید." : "در حال بررسی نشست…")}</p>
        {(error || ready) && <Link href={!account || account.profile_complete ? "/sign-in" : "/complete-profile"}>ورود یا تکمیل حساب</Link>}
        {error && <button onClick={() => setAttempt(value => value + 1)}>تلاش دوباره</button>}</section>}
  </AccountShell>;
}
