"use client";

import { useEffect, useRef, useState } from "react";
import { OwnAccount, updateDisplayName } from "./publicSession";
import { canonicalDisplayName, trimmedDisplayName, DisplayNameError } from "./displayName";
import { RequestFailure } from "./otpRequests";
import styles from "./auth.module.css";

export function NameForm({ account, onSaved }: { account: OwnAccount; onSaved: (account: OwnAccount) => void }) {
  const [name, setName] = useState(account.profile.display_name);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const active = useRef(true);
  useEffect(() => {
    active.current = true;
    return () => { active.current = false; };
  }, []);
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    setError(""); setSaved(false); setPending(true);
    try {
      const result = await updateDisplayName(canonicalDisplayName(name), account.id);
      if (!active.current) return;
      setName(result.profile.display_name); setSaved(true); onSaved(result);
    } catch (failure) {
      if (active.current) setError(failure instanceof RequestFailure || failure instanceof DisplayNameError
        ? failure.message : "ذخیره نام انجام نشد. دوباره تلاش کنید.");
    } finally { if (active.current) setPending(false); }
  }
  return <form className={styles.form} onSubmit={submit} aria-busy={pending}>
    <label htmlFor="display-name">نام نمایشی</label>
    <input className={styles.input} id="display-name" type="text" dir="auto" autoComplete="nickname" value={name}
      disabled={pending} onChange={event => { setName(event.target.value); setSaved(false); }}
      aria-describedby="name-count name-guidance name-error" aria-invalid={Boolean(error)} />
    <p id="name-count" role="status" className={styles.guidance}>{Array.from(trimmedDisplayName(name)).length.toLocaleString("fa-IR")} از ۸۰ نویسه</p>
    <p id="name-guidance" className={styles.guidance}>۲ تا ۸۰ نویسه، شامل دست‌کم یک حرف یا رقم. فاصلهٔ داخلی و نیم‌فاصله حفظ می‌شود.</p>
    <p id="name-error" role="alert" className={styles.error}>{error}</p>
    {saved && <p role="status" className={styles.saveMessage}>نام ذخیره شد.</p>}
    <button className={styles.primaryButton} type="submit" disabled={pending}>{pending ? "در حال ذخیره…" : "ذخیره نام"}</button>
  </form>;
}
