"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useAuthentication } from "../auth/AuthProvider";
import { OwnAccount } from "../auth/publicSession";
import { RequestFailure } from "../auth/otpRequests";
import { LogoutControl } from "../auth/LogoutControl";
import { AccountShell } from "../ui/PlatformShell";
import { CoachOwned, ProfileChanges, readOwnProfessionalProfile, saveOwnProfessionalProfile, specialtyLabel, Specialty } from "./api";
import styles from "./coaching.module.css";
import authStyles from "../auth/auth.module.css";

export function CoachProfessionalProfile() {
  return <CoachWorkspace title="معرفی حرفه‌ای من" view="professional">
    {account => <ProfileEditor key={account.id} account={account} />}
  </CoachWorkspace>;
}

export function CoachWorkspace({ title, view, children }: { title: string; view: "professional" | "packages" | "capacity";
  children: (account: OwnAccount) => React.ReactNode }) {
  const { account, phase, restore } = useAuthentication();
  const [error, setError] = useState("");
  const [ready, setReady] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    setReady(false); setError("");
    restore().then(() => { if (active) setReady(true); })
      .catch(failure => { if (active) setError(failure instanceof RequestFailure && failure.status === 401
        ? "برای مدیریت این بخش، با حساب مربی وارد شوید." : "سرویس موقتاً در دسترس نیست. دوباره تلاش کنید."); });
    return () => { active = false; };
  }, [restore, attempt]);
  return <AccountShell title={title} role={account?.role} name={account?.profile.display_name}
    complete={account?.profile_complete} view={view} actions={<LogoutControl className={authStyles.quietButton} />}>
    {ready && phase === "authenticated_complete" && account?.role === "COACH" ? children(account) :
      <section className={styles.panel}><p role={error || (ready && account?.role !== "COACH") ? "alert" : "status"}>
        {error || (ready && account?.role !== "COACH" ? "این بخش برای حساب مربی است." : ready && !account?.profile_complete ? "ابتدا نام نمایشی حساب را تکمیل کنید." : "در حال بررسی نشست…")}</p>
        {(error || ready) && <Link href={!account || account.profile_complete ? "/sign-in" : "/complete-profile"}>ورود یا تکمیل حساب</Link>}
        {error && <button onClick={() => setAttempt(value => value + 1)}>تلاش دوباره</button>}</section>}
  </AccountShell>;
}

function ProfileEditor({ account }: { account: OwnAccount }) {
  const [profile, setProfile] = useState<CoachOwned | null>(null);
  const [body, setBody] = useState<ProfileChanges>({ introduction: "", collaboration_conditions: "", specialties: [] });
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [reload, setReload] = useState(0);
  const active = useRef(true);
  const retry = useRef<{ serialized: string; key: string; revision: number } | null>(null);
  useEffect(() => {
    active.current = true;
    let currentLoad = true;
    setPending(true); setError("");
    readOwnProfessionalProfile(account.id).then(result => {
      if (!currentLoad) return;
      setProfile(result); setBody({ introduction: result.introduction, specialties: result.specialties,
        collaboration_conditions: result.collaboration_conditions }); retry.current = null;
    }).catch(failure => { if (currentLoad) setError(failure instanceof RequestFailure ? failure.message : "دریافت اطلاعات انجام نشد. دوباره تلاش کنید."); })
      .finally(() => { if (currentLoad) setPending(false); });
    return () => { currentLoad = false; active.current = false; };
  }, [account.id, reload]);
  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (pending || !profile) return;
    setPending(true); setError(""); setSaved(false);
    const serialized = JSON.stringify(body);
    const command = retry.current?.serialized === serialized ? retry.current :
      { serialized, key: crypto.randomUUID(), revision: profile.revision };
    retry.current = command;
    try {
      const result = await saveOwnProfessionalProfile(account.id, body, command.revision, command.key);
      if (active.current) { setProfile(result); setSaved(true); retry.current = null; }
    } catch (failure) {
      if (active.current) setError(failure instanceof RequestFailure ? failure.message : "ذخیره انجام نشد. دوباره تلاش کنید.");
    } finally { if (active.current) setPending(false); }
  }
  function toggle(value: Specialty) {
    setSaved(false); setBody(previous => ({ ...previous, specialties: previous.specialties.includes(value)
      ? previous.specialties.filter(item => item !== value) : [...previous.specialties, value] }));
  }
  return <section className={styles.panel}>
    <p className={styles.notice}>{profile?.eligibility === "DEMO_ELIGIBLE" ? "نمایش عمومی با صلاحیت نمایشی دمو؛ مدارک حرفه‌ای بررسی نشده‌اند." :
      "ویرایش این فرم صلاحیت حرفه‌ای یا مجوز نمایش عمومی ایجاد نمی‌کند."} نام نمایشی از پروفایل پایهٔ حساب خوانده می‌شود.</p>
    {error && <div><p role="alert" className={styles.error}>{error}</p><button disabled={pending} onClick={() => setReload(value => value + 1)}>دریافت نسخهٔ تازه و جایگزینی فرم</button></div>}
    {pending && !profile && <p role="status">در حال دریافت معرفی حرفه‌ای…</p>}
    {profile && <form className={styles.form} onSubmit={submit} aria-busy={pending}>
      <label htmlFor="professional-introduction">معرفی حرفه‌ای</label><textarea id="professional-introduction" dir="auto" required maxLength={2000}
        disabled={pending} value={body.introduction} onChange={event => { setSaved(false); setBody({ ...body, introduction: event.target.value }); }} />
      <fieldset disabled={pending}><legend>تخصص‌های مربیگری</legend>{(["TRAINING", "NUTRITION"] as const).map(value =>
        <label className={styles.choice} key={value}><input type="checkbox" checked={body.specialties.includes(value)} onChange={() => toggle(value)} />{specialtyLabel(value)}</label>)}</fieldset>
      <label htmlFor="collaboration-conditions">شرایط همکاری</label><textarea id="collaboration-conditions" dir="auto" required maxLength={2000}
        disabled={pending} value={body.collaboration_conditions} onChange={event => { setSaved(false); setBody({ ...body, collaboration_conditions: event.target.value }); }} />
      <p>شماره، ایمیل و اطلاعات تماس را در معرفی عمومی وارد نکنید.</p>
      <button className={authStyles.primaryButton} type="submit" disabled={pending}>{pending ? "در حال ذخیره…" : "ذخیرهٔ معرفی حرفه‌ای"}</button>
      {saved && <p role="status">معرفی حرفه‌ای ذخیره شد.</p>}
    </form>}
  </section>;
}
