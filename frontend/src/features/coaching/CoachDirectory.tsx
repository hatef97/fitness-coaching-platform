"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Brand } from "../ui/PlatformShell";
import { useAuthentication } from "../auth/AuthProvider";
import { accountHome } from "../auth/accountHome";
import { RequestFailure } from "../auth/otpRequests";
import { CoachCard, CoachPublic, readCoach, readCoaches, specialtyLabel } from "./api";
import styles from "./coaching.module.css";
import { PackageCard } from "./PackageCard";

export function CoachDirectory({ coachId }: { coachId?: string }) {
  const { account, phase, restore } = useAuthentication();
  const [cards, setCards] = useState<CoachCard[]>([]);
  const [detail, setDetail] = useState<CoachPublic | null>(null);
  const [nextCursor, setNextCursor] = useState<string | null>(null);
  const [cursor, setCursor] = useState<string | undefined>();
  const [attempt, setAttempt] = useState(0);
  const [pending, setPending] = useState(true);
  const [error, setError] = useState("");
  useEffect(() => { void restore().catch(() => undefined); }, [restore]);
  useEffect(() => {
    let active = true;
    setPending(true); setError(""); setDetail(null);
    async function load() {
      if (coachId) {
        const result = await readCoach(coachId);
        if (active) setDetail(result);
      } else {
        const result = await readCoaches(cursor);
        if (active) { setCards(result.items); setNextCursor(result.next_cursor); }
      }
    }
    load().catch(failure => { if (active) setError(failure instanceof RequestFailure ? failure.message : "دریافت اطلاعات انجام نشد. دوباره تلاش کنید."); })
      .finally(() => { if (active) setPending(false); });
    return () => { active = false; };
  }, [coachId, cursor, attempt]);
  return <div className={styles.page}>
    <header className={styles.header}><Brand /><nav aria-label="بخش‌های هم‌قدم">
      <Link href="/coaches">مربیان</Link>
      {account && phase === "authenticated_complete" ? <Link href={accountHome(account)}>حساب من</Link> :
        phase === "anonymous" && <Link href="/sign-in">ورود به حساب</Link>}</nav></header>
    <main><h1>{coachId ? "معرفی مربی" : "همراه مناسب خود را پیدا کنید"}</h1>
      <p className={styles.intro}>مربیگری آنلاین تمرینی و تغذیه‌ای در هم‌قدم. صلاحیت مربیان این نسخه، نمایشی است و به معنی بررسی مدارک حرفه‌ای نیست.</p>
      {pending ? <p role="status" aria-busy="true">در حال دریافت اطلاعات مربیان…</p> : error ? <div className={styles.panel}>
        <p role="alert" className={styles.error}>{error}</p><button onClick={() => setAttempt(value => value + 1)}>تلاش دوباره</button></div> : detail ?
        <article className={styles.panel}><h2><bdi>{detail.display_name}</bdi></h2>
          <p className={styles.provenance}>{detail.qualification_provenance?.label}</p>
          <div className={styles.tags}>{detail.specialties.map(value => <span className={styles.tag} key={value}>{specialtyLabel(value)}</span>)}</div>
          <h3>معرفی حرفه‌ای</h3><p className={styles.prewrap}>{detail.introduction || "معرفی حرفه‌ای هنوز ثبت نشده است."}</p>
          <h3>شرایط همکاری</h3><p className={styles.prewrap}>{detail.collaboration_conditions || "شرایط همکاری هنوز ثبت نشده است."}</p>
          <h3>بسته‌های خدمت</h3>{detail.packages.length === 0 ? <p>هنوز بستهٔ قابل خریدی ارائه نشده است.</p> : <>
            <p className={styles.notice}>بسته‌های این نمایش دانشگاهی مصنوعی‌اند؛ تحویل واقعی برنامه و اصلاحات در این مرحله فعال نیست.</p>
            <div className={styles.grid}>{detail.packages.map(item => <PackageCard key={item.id} item={item} />)}</div></>}
          <Link className={styles.link} href="/coaches">بازگشت به فهرست مربیان</Link></article> : <>
          {cards.length === 0 && <p className={styles.panel} role="status">در حال حاضر مربی مجاز دمو برای نمایش وجود ندارد.</p>}
          <div className={styles.grid}>{cards.map(card => <article className={styles.card} key={card.id}>
            <h2><bdi>{card.display_name}</bdi></h2><p className={styles.provenance}>{card.qualification_provenance?.label}</p>
            <div className={styles.tags}>{card.specialties.map(value => <span className={styles.tag} key={value}>{specialtyLabel(value)}</span>)}</div>
            <Link className={styles.link} href={`/coaches/${card.id}`}>مشاهدهٔ معرفی مربی</Link></article>)}</div>
          {nextCursor && <button onClick={() => setCursor(nextCursor)}>صفحهٔ بعد</button>}
          {cursor && <button onClick={() => setCursor(undefined)}>بازگشت به صفحهٔ نخست</button>}
        </>}
    </main></div>;
}
