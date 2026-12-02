"use client";

import { useEffect, useRef, useState } from "react";
import { RequestFailure } from "../auth/otpRequests";
import { EngagementDetail, PaymentAttempt, MockScenario, createPaymentAttempt, readPaymentAttempt, chooseMockOutcome, verifyPaymentAttempt } from "./api";
import styles from "../coaching/coaching.module.css";
import authStyles from "../auth/auth.module.css";

export type PaymentRetry={action:"create"|"choose"|"verify";attemptId:string|null;scenario:MockScenario|null;key:string};
const failureText=(failure:unknown)=>failure instanceof RequestFailure?failure.message:"بررسی پرداخت انجام نشد. دوباره تلاش کنید.";

export function PaymentPanel({accountId,engagement,retry,onSettled}:{accountId:string;engagement:EngagementDetail;
  retry:{current:PaymentRetry|null};onSettled:(error?:string)=>void}) {
  const [attempt,setAttempt]=useState<PaymentAttempt|null>(null);
  const [loading,setLoading]=useState(true);
  const [error,setError]=useState("");
  const [saving,setSaving]=useState(false);
  const [reload,setReload]=useState(0);
  const [scenario,setScenario]=useState<MockScenario>(()=>retry.current?.action==="choose"?retry.current.scenario??"SUCCESS":"SUCCESS");
  const mounted=useRef(true);
  const attemptId=engagement.payment_attempt?.id;
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false;};},[]);
  useEffect(()=>{
    let current=true;setLoading(true);setError("");
    if(!attemptId){setAttempt(null);setLoading(false);return;}
    readPaymentAttempt(accountId,attemptId).then(result=>{
      if(!current)return;
      if(result.engagement.revision!==engagement.revision||result.engagement.effective_state!==engagement.effective_state){onSettled();return;}
      setAttempt(result);
    }).catch(failure=>{if(current)setError(failureText(failure));}).finally(()=>{if(current)setLoading(false);});
    return()=>{current=false;};
  },[accountId,attemptId,engagement.revision,engagement.effective_state,reload]);

  async function mutate(action:PaymentRetry["action"]) {
    if(saving||loading)return;
    const target=action==="create"?null:attempt?.id??null;
    if(action!=="create"&&!target)return;
    const selected=action==="choose"?scenario:null;
    const prior=retry.current;
    const command=prior?.action===action&&prior.attemptId===target&&prior.scenario===selected
      ?prior:{action,attemptId:target,scenario:selected,key:crypto.randomUUID()};
    retry.current=command;setSaving(true);setError("");
    try{
      if(action==="create")await createPaymentAttempt(accountId,engagement.id,command.key);
      else if(action==="choose")await chooseMockOutcome(accountId,target!,scenario,command.key);
      else await verifyPaymentAttempt(accountId,target!,command.key);
      if(mounted.current){retry.current=null;onSettled();}
    }catch(failure){if(mounted.current)onSettled(failureText(failure));}
    finally{if(mounted.current)setSaving(false);}
  }

  if(loading)return <p role="status">در حال دریافت وضعیت پرداخت…</p>;
  if(error)return <><p role="alert" className={styles.error}>{error}</p>
    <button className={authStyles.quietButton} onClick={()=>setReload(value=>value+1)}>دریافت دوبارهٔ وضعیت پرداخت</button></>;
  const accepted=engagement.effective_state==="ACCEPTED";
  const canCreate=accepted&&(!attempt||attempt.state==="FAILED"||attempt.state==="CANCELLED");
  return <div className={styles.form}>
    <p className={styles.notice}>این درگاه و وجه امانی کاملاً نمایشی‌اند و پول واقعی جابه‌جا نمی‌شود. اطلاعات کارت یا رمز بانکی وارد نکنید.</p>
    {attempt?.state==="FAILED"&&<p role="status">تلاش پرداخت ناموفق بود.</p>}
    {attempt?.state==="CANCELLED"&&<p role="status">این تلاش بدون پرداخت موفق پایان یافت.</p>}
    {canCreate&&<button className={authStyles.primaryButton} disabled={saving} onClick={()=>void mutate("create")}>
      {attempt?"تلاش تازهٔ پرداخت نمایشی":"شروع پرداخت نمایشی"}</button>}
    {accepted&&attempt?.awaiting_mock_action&&<fieldset disabled={saving} className={`${styles.form} ${styles.controlGroup}`}>
      <label htmlFor="mock-payment-scenario">نتیجهٔ درگاه نمایشی</label>
      <select id="mock-payment-scenario" value={scenario} onChange={event=>setScenario(event.target.value as MockScenario)}>
        <option value="SUCCESS">تأیید موفق نمایشی</option><option value="FAILURE">ناموفق نمایشی</option>
        <option value="CANCEL">انصراف درگاه نمایشی</option><option value="PENDING">در انتظار بررسی نمایشی</option>
      </select>
      <p>نتیجه در درگاه نمایشی ثبت و سپس در سرور بررسی می‌شود؛ انتخاب شما به‌تنهایی همکاری را فعال نمی‌کند.</p>
      <button className={authStyles.primaryButton} onClick={()=>void mutate("choose")}>اجرای سناریوی پرداخت نمایشی</button>
    </fieldset>}
    {attempt?.state==="PENDING_VERIFICATION"&&!attempt.awaiting_mock_action&&<>
      <p role="status">تا تعیین نتیجهٔ این تلاش، تلاش تازه‌ای ساخته نمی‌شود.</p>
      <button className={authStyles.quietButton} disabled={saving} onClick={()=>void mutate("verify")}>بررسی نتیجهٔ پرداخت</button>
    </>}
    {saving&&<p role="status">در حال بررسی درخواست پرداخت…</p>}
  </div>;
}
