"use client";

import { useEffect, useRef, useState } from "react";
import { OwnAccount } from "../auth/publicSession";
import { RequestFailure } from "../auth/otpRequests";
import { CoachWorkspace } from "./CoachProfessionalProfile";
import { PackageCard } from "./PackageCard";
import { PackageChanges, ServicePackage, Specialty, readOwnPackages, saveOwnPackage } from "./api";
import { canonicalToman, normalizeDigits } from "./money";
import styles from "./coaching.module.css";
import authStyles from "../auth/auth.module.css";

type Draft = { title: string; description: string; service_type: Specialty; duration: string; price: string; revisions: string; available: boolean };
const empty: Draft = { title: "", description: "", service_type: "TRAINING", duration: "30", price: "", revisions: "0", available: false };

function whole(value: string, minimum: number): number {
  const normalized = normalizeDigits(value);
  if (!/^[0-9]{1,10}$/.test(normalized) || Number(normalized) < minimum || Number(normalized) > 2147483647)
    throw new Error("مدت و تعداد اصلاحات باید عدد صحیح در محدودهٔ مجاز باشند.");
  return Number(normalized);
}

export function PackageManager() {
  return <CoachWorkspace title="بسته‌های خدمت من" view="packages">{account => <OwnedPackages key={account.id} account={account} />}</CoachWorkspace>;
}

function OwnedPackages({ account }: { account: OwnAccount }) {
  const [items, setItems] = useState<ServicePackage[]>([]);
  const [nextCursor, setNextCursor] = useState<string | null>(null);
  const [cursor, setCursor] = useState<string>();
  const [reload, setReload] = useState(0);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [loadError, setLoadError] = useState("");
  const [saved, setSaved] = useState(false);
  const [draft, setDraft] = useState<Draft>(empty);
  const [editing, setEditing] = useState<{ id: string; revision: number }>();
  const active = useRef(true);
  const retry = useRef<{ signature: string; key: string; editing?: { id: string; revision: number } } | null>(null);
  useEffect(() => { active.current = true; return () => { active.current = false; }; }, []);
  useEffect(() => {
    let current = true;
    setLoading(true); setLoadError("");
    readOwnPackages(account.id, cursor).then(result => {
      if (current) { setItems(result.items); setNextCursor(result.next_cursor); }
    }).catch(failure => { if (current) setLoadError(failure instanceof RequestFailure ? failure.message : "دریافت بسته‌ها انجام نشد. دوباره تلاش کنید."); })
      .finally(() => { if (current) setLoading(false); });
    return () => { current = false; };
  }, [account.id, cursor, reload]);

  function reset() { setEditing(undefined); setDraft(empty); retry.current = null; setSaved(false); }
  function edit(item: ServicePackage) {
    setEditing({ id: item.id, revision: item.revision }); retry.current = null; setSaved(false); setError("");
    setDraft({ title: item.title, description: item.description, service_type: item.service_type,
      duration: String(item.duration_days), price: item.price_toman, revisions: String(item.revision_count), available: item.is_available });
  }
  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (saving) return;
    setError(""); setSaved(false);
    let body: PackageChanges;
    try {
      body = { title: draft.title.trim(), description: draft.description.trim(), service_type: draft.service_type,
        duration_days: whole(draft.duration, 1), price_toman: canonicalToman(draft.price), revision_count: whole(draft.revisions, 0), is_available: draft.available };
    } catch (failure) { setError(failure instanceof Error ? failure.message : "اطلاعات بسته معتبر نیست."); return; }
    const signature = `${editing?.id ?? "new"}:${JSON.stringify(body)}`;
    const command = retry.current?.signature === signature ? retry.current : { signature, key: crypto.randomUUID(), editing };
    retry.current = command; setSaving(true);
    try {
      const result = await saveOwnPackage(account.id, body, command.key, command.editing);
      if (!active.current) return;
      retry.current = null;
      if (editing) edit(result); else reset();
      setSaved(true); setCursor(undefined); setReload(value => value + 1);
    } catch (failure) {
      if (active.current) setError(failure instanceof RequestFailure ? failure.message : "ذخیره انجام نشد. با همان اطلاعات دوباره تلاش کنید.");
    } finally { if (active.current) setSaving(false); }
  }
  return <>
    <section className={styles.panel}>
      <h2>{editing ? "ویرایش بستهٔ خدمت" : "ایجاد بستهٔ خدمت"}</h2>
      <p className={styles.notice}>بسته‌ها فقط هنگام مجازبودن مربی و فعال‌بودن بسته، عمومی می‌شوند. ویرایش شرایط روی همکاری‌های قبلی اثر ندارد؛ غیرفعال‌سازی برای درخواست‌های جدید است.</p>
      {error && <div><p role="alert" className={styles.error}>{error}</p><button disabled={saving} onClick={() => {
        reset(); setError(""); setCursor(undefined); setReload(value => value + 1);
      }}>دریافت نسخهٔ تازه و بازنشانی فرم</button></div>}
      <form className={styles.form} onSubmit={submit} aria-busy={saving}><fieldset disabled={saving}>
        <label htmlFor="package-title">نام بسته</label><input id="package-title" required maxLength={160} dir="auto" value={draft.title} onChange={event => setDraft({ ...draft, title: event.target.value })} />
        <label htmlFor="package-type">نوع خدمت</label><select id="package-type" value={draft.service_type} onChange={event => setDraft({ ...draft, service_type: event.target.value === "NUTRITION" ? "NUTRITION" : "TRAINING" })}>
          <option value="TRAINING">مربیگری آنلاین تمرینی</option><option value="NUTRITION">مربیگری آنلاین تغذیه‌ای</option></select>
        <label htmlFor="package-description">توضیح بسته</label><textarea id="package-description" dir="auto" required maxLength={2000} value={draft.description} onChange={event => setDraft({ ...draft, description: event.target.value })} />
        <label htmlFor="package-duration">مدت دوره (روزِ ۲۴ ساعته)</label><input id="package-duration" inputMode="numeric" required value={draft.duration} onChange={event => setDraft({ ...draft, duration: event.target.value })} />
        <label htmlFor="package-price">قیمت (تومان، عدد صحیح)</label><input id="package-price" inputMode="numeric" required maxLength={18} aria-describedby="package-price-help" value={draft.price} onChange={event => setDraft({ ...draft, price: event.target.value })} />
        <p id="package-price-help">مبلغ بدون جداکننده وارد شود. در این نسخه مبلغ نهایی همان قیمت بسته است.</p>
        <label htmlFor="package-revisions">تعداد اصلاح وعده‌داده‌شده</label><input id="package-revisions" inputMode="numeric" required value={draft.revisions} onChange={event => setDraft({ ...draft, revisions: event.target.value })} />
        <label className={styles.choice}><input type="checkbox" checked={draft.available} onChange={event => setDraft({ ...draft, available: event.target.checked })} />برای درخواست‌های جدید در دسترس باشد</label>
        <p>تحویل واقعی برنامه و گردش اصلاحات در این مرحله فعال نیست.</p>
        <div className={styles.actions}><button className={authStyles.primaryButton} type="submit">{saving ? "در حال ذخیره…" : "ذخیرهٔ بسته"}</button>
          {editing && <button type="button" onClick={reset}>ساخت بستهٔ تازه</button>}</div>
      </fieldset></form>
      {saved && <p role="status">بسته ذخیره شد.</p>}
    </section>
    <section><h2>بسته‌های ثبت‌شدهٔ من</h2>
      {loading ? <p role="status">در حال دریافت بسته‌ها…</p> : loadError ? <div className={styles.panel}>
        <p role="alert" className={styles.error}>{loadError}</p><button disabled={saving} onClick={() => setReload(value => value + 1)}>دریافت دوبارهٔ بسته‌ها</button>
      </div> : items.length === 0 ? <p className={styles.panel}>هنوز بسته‌ای ثبت نکرده‌اید.</p> :
        <div className={styles.grid}>{items.map(item => <PackageCard key={item.id} item={item} disabled={saving} onEdit={() => edit(item)} />)}</div>}
      {nextCursor && <button disabled={saving} onClick={() => setCursor(nextCursor)}>صفحهٔ بعد</button>}
      {cursor && <button disabled={saving} onClick={() => setCursor(undefined)}>صفحهٔ نخست</button>}
    </section>
  </>;
}
