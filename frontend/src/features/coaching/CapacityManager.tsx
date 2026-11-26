"use client";

import { useEffect, useRef, useState } from "react";
import { OwnAccount } from "../auth/publicSession";
import { RequestFailure } from "../auth/otpRequests";
import { CoachWorkspace } from "./CoachProfessionalProfile";
import { Capacity, readOwnCapacity, saveOwnCapacity } from "./api";
import { normalizeDigits } from "./money";
import styles from "./coaching.module.css";
import authStyles from "../auth/auth.module.css";

export function CapacityManager() {
  return <CoachWorkspace title="ظرفیت همکاری" view="capacity">{account => <Editor key={account.id} account={account} />}</CoachWorkspace>;
}

function Editor({ account }: { account: OwnAccount }) {
  const [capacity, setCapacity] = useState<Capacity | null>(null);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [reload, setReload] = useState(0);
  const mounted = useRef(true);
  const retry = useRef<{ limit: number; revision: number; key: string } | null>(null);
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; }; }, []);
  useEffect(() => {
    let current = true;
    setLoading(true); setError("");
    readOwnCapacity(account.id).then(value => {
      if (current) { setCapacity(value); setDraft(String(value.limit)); retry.current = null; }
    }).catch(failure => { if (current) setError(failure instanceof RequestFailure ? failure.message : "دریافت ظرفیت انجام نشد."); })
      .finally(() => { if (current) setLoading(false); });
    return () => { current = false; };
  }, [account.id, reload]);

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!capacity || saving) return;
    setError(""); setSaved(false);
    const value = normalizeDigits(draft);
    if (!/^[0-9]{1,10}$/.test(value) || Number(value) > 2147483647) {
      setError("ظرفیت باید عدد صحیح نامنفی در محدودهٔ مجاز باشد."); return;
    }
    const limit = Number(value);
    const command = retry.current?.limit === limit ? retry.current : { limit, revision: capacity.revision, key: crypto.randomUUID() };
    retry.current = command; setSaving(true);
    try {
      const result = await saveOwnCapacity(account.id, limit, command.revision, command.key);
      if (mounted.current) { setCapacity(result); setDraft(String(result.limit)); retry.current = null; setSaved(true); }
    } catch (failure) { if (mounted.current) setError(failure instanceof RequestFailure ? failure.message : "ذخیره انجام نشد. دوباره تلاش کنید."); }
    finally { if (mounted.current) setSaving(false); }
  }
  return <section className={styles.panel}>
    <p>یک ظرفیت مشترک برای خدمات تمرینی و تغذیه‌ای دارید. همکاری پذیرفته‌شدهٔ در انتظار پرداخت و همکاری فعال، هرکدام یک جایگاه می‌گیرند؛ درخواستِ در انتظار پاسخ جایگاهی رزرو نمی‌کند.</p>
    {loading ? <p role="status">در حال دریافت ظرفیت…</p> : <>
      {error && <p role="alert" className={styles.error}>{error}</p>}
      {(error || !capacity) && <button disabled={saving} onClick={() => { setSaved(false); setReload(value => value + 1); }}>دریافت نسخهٔ تازهٔ ظرفیت</button>}
      {capacity && <>
        <p>ظرفیت رزروشده و فعال: {capacity.occupied.toLocaleString("fa-IR")}</p>
        <p>ظرفیت آزاد فعلی: {capacity.effective_available.toLocaleString("fa-IR")}</p>
        <form className={styles.form} onSubmit={submit} aria-busy={saving}><fieldset disabled={saving}>
          <label htmlFor="coach-capacity">ظرفیت کل همکاری</label>
          <input id="coach-capacity" inputMode="numeric" required value={draft} onChange={event => setDraft(event.target.value)} />
          <p>صفر یعنی پذیرش همکاری جدید متوقف است. ظرفیت کمتر از تعداد جایگاه‌های اشغال‌شده ذخیره نمی‌شود.</p>
          <button className={authStyles.primaryButton} type="submit">{saving ? "در حال ذخیره…" : "ذخیرهٔ ظرفیت"}</button>
        </fieldset></form>
      </>}
      {saved && <p role="status">ظرفیت ذخیره شد.</p>}
    </>}
  </section>;
}
