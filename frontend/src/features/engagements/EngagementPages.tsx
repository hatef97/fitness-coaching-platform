"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { OwnAccount } from "../auth/publicSession";
import { RequestFailure } from "../auth/otpRequests";
import { AuthorizedWorkspace } from "../ui/AuthorizedWorkspace";
import { formatToman } from "../coaching/money";
import { EngagementDetail, EngagementSummary, Section, TransitionAction, TransitionBody, transitionEngagement, readAssessment, readEngagement, readEngagements, stateLabel } from "./api";
import styles from "../coaching/coaching.module.css";

type Role="ATHLETE"|"COACH";
const home=(role:Role)=>role==="ATHLETE"?"/athlete/engagements":"/coach/engagements";
const failureText=(failure:unknown)=>failure instanceof RequestFailure?failure.message:"دریافت اطلاعات انجام نشد. دوباره تلاش کنید.";
const date=(value:string)=>new Date(value).toLocaleString("fa-IR");

export function EngagementList({role}:{role:Role}) {
  return <AuthorizedWorkspace title="همکاری‌های من" view="engagements" role={role}>{account=><List key={account.id} account={account} role={role}/>}</AuthorizedWorkspace>;
}

function List({account,role}:{account:OwnAccount;role:Role}) {
  const [items,setItems]=useState<EngagementSummary[]>([]);
  const [cursor,setCursor]=useState<string>();
  const [next,setNext]=useState<string|null>(null);
  const [loading,setLoading]=useState(true);
  const [error,setError]=useState("");
  const [reload,setReload]=useState(0);
  useEffect(()=>{
    let current=true;setLoading(true);setError("");
    readEngagements(account.id,role,cursor).then(value=>{if(current){setItems(value.items);setNext(value.next_cursor);}})
      .catch(failure=>{if(current)setError(failureText(failure));}).finally(()=>{if(current)setLoading(false);});
    return()=>{current=false;};
  },[account.id,role,cursor,reload]);
  return <>
    <button onClick={()=>setReload(value=>value+1)}>به‌روزرسانی وضعیت</button>
    {loading?<p role="status">در حال دریافت همکاری‌ها…</p>:error?<p role="alert" className={styles.error}>{error}</p>:
      items.length===0?<p className={styles.panel}>هنوز همکاری ثبت‌شده‌ای ندارید.</p>:<div className={styles.grid}>
        {items.map(item=><article key={item.id} className={styles.card}><h2>{item.package_title}</h2><p><bdi>{item.other_party.display_name}</bdi></p>
          <p>{stateLabel(item.effective_state)}</p><Link href={`${home(role)}/${item.id}`}>مشاهدهٔ جزئیات همکاری</Link></article>)}</div>}
    {next&&<button onClick={()=>setCursor(next)}>صفحهٔ بعد</button>}
    {cursor&&<button onClick={()=>setCursor(undefined)}>صفحهٔ نخست</button>}
  </>;
}

export function EngagementView({role,id}:{role:Role;id:string}) {
  return <AuthorizedWorkspace title="جزئیات همکاری" view="engagements" role={role}>{account=><Detail key={`${account.id}:${id}`} account={account} id={id}/>}</AuthorizedWorkspace>;
}

function Detail({account,id}:{account:OwnAccount;id:string}) {
  const [value,setValue]=useState<EngagementDetail|null>(null);
  const [sections,setSections]=useState<Section[]>([]);
  const [loading,setLoading]=useState(true);
  const [error,setError]=useState("");
  const [assessmentError,setAssessmentError]=useState("");
  const [reload,setReload]=useState(0);
  const [saving,setSaving]=useState(false);
  const [reason,setReason]=useState("");
  const [actionError,setActionError]=useState("");
  const [saved,setSaved]=useState(false);
  const [confirmCancel,setConfirmCancel]=useState(false);
  const mounted=useRef(true);
  const loadEpoch=useRef(0);
  const loadStarted=useRef(0);
  const retry=useRef<{action:TransitionAction;body:TransitionBody;key:string}|null>(null);
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false;};},[]);

  function refresh() {
    loadEpoch.current+=1; // Fence pending private reads before React effect cleanup.
    setValue(null);setSections([]);setConfirmCancel(false);setLoading(true);setReload(n=>n+1);
  }
  useEffect(()=>{
    const onFocus=()=>refresh();
    const onPageShow=(event:PageTransitionEvent)=>{if(event.persisted)refresh();};
    window.addEventListener("focus",onFocus);window.addEventListener("pageshow",onPageShow);
    return()=>{window.removeEventListener("focus",onFocus);window.removeEventListener("pageshow",onPageShow);};
  },[]);
  useEffect(()=>{
    let current=true;const epoch=++loadEpoch.current;loadStarted.current=performance.now();
    const live=()=>current&&loadEpoch.current===epoch;
    setLoading(true);setError("");setAssessmentError("");setSections([]);
    readEngagement(account.id,id).then(async detail=>{
      if(!live())return;setValue(detail);
      try{const assessment=await readAssessment(account.id,id);if(live())setSections(assessment.sections);}
      catch(failure){if(live())setAssessmentError(failureText(failure));}
    }).catch(failure=>{if(live()){setValue(null);setError(failureText(failure));}})
      .finally(()=>{if(live())setLoading(false);});
    return()=>{current=false;};
  },[account.id,id,reload]);
  useEffect(()=>{
    const cutoff=value?.effective_state==="REQUESTED"?value.response_due_at:
      value?.effective_state==="ACCEPTED"?value.payment_due_at:null;
    if(!cutoff||!value)return;
    // Server-relative, conservative display timer. Backend guards remain authoritative.
    const remaining=Date.parse(cutoff)-Date.parse(value.server_now)-(performance.now()-loadStarted.current);
    const timer=window.setTimeout(()=>refresh(),Math.max(0,remaining));
    return()=>window.clearTimeout(timer);
  },[value]);

  async function act(action:TransitionAction) {
    if(!value||saving||loading)return;
    const body:TransitionBody={expected_revision:value.revision};
    if(action==="reject"||action==="cancel"){body.reason_code="USER_REASON";if(reason.trim())body.reason_text=reason.trim();}
    const prior=retry.current;
    const command=prior?.action===action&&JSON.stringify(prior.body)===JSON.stringify(body)?prior:{action,body,key:crypto.randomUUID()};
    retry.current=command;setSaving(true);setActionError("");setSaved(false);
    try {
      await transitionEngagement(account.id,id,action,body,command.key);
      if(mounted.current){retry.current=null;setReason("");setSaved(true);refresh();}
    } catch(failure){if(mounted.current){setActionError(failureText(failure));refresh();}}
    finally{if(mounted.current)setSaving(false);}
  }
  if(loading)return <p role="status">در حال دریافت وضعیت همکاری…</p>;
  if(!value)return <section className={styles.panel}><p role="alert" className={styles.error}>{error}</p><button onClick={refresh}>دریافت دوبارهٔ وضعیت</button></section>;
  const terms=value.commercial_terms;
  return <>
    <section className={styles.panel}><p>{stateLabel(value.effective_state)}</p><h2>{terms.title}</h2>
      <p>طرف همکاری: <bdi>{value.other_party.display_name}</bdi></p><p>{formatToman(terms.price_toman)} تومان</p>
      <p className={styles.prewrap}>{terms.description}</p><p className={styles.prewrap}>{terms.collaboration_conditions}</p>
      <p>مدت قراردادی: {terms.duration_days.toLocaleString("fa-IR")} روزِ ۲۴ ساعته؛ تعداد اصلاح وعده‌داده‌شده: {terms.revision_count.toLocaleString("fa-IR")}</p>
      {value.effective_state==="REQUESTED"&&<p>مهلت پاسخ مربی: <bdi>{date(value.response_due_at)}</bdi></p>}
      {value.effective_state==="ACCEPTED"&&value.payment_due_at&&<p>مهلت تأیید پرداخت: <bdi>{date(value.payment_due_at)}</bdi></p>}
      {value.ends_at&&<p>پایان دوره: <bdi>{date(value.ends_at)}</bdi></p>}
      {value.closed_at&&<p>زمان بسته‌شدن: <bdi>{date(value.closed_at)}</bdi></p>}
      <p>شرایط این همکاری هنگام ارسال ثبت شده است؛ ویرایش بعدی بسته آن را تغییر نمی‌دهد.</p>
      <button disabled={saving} onClick={refresh}>به‌روزرسانی وضعیت</button>
      {actionError&&<p role="alert" className={styles.error}>{actionError}</p>}
      {saved&&<p role="status">وضعیت همکاری به‌روز شد.</p>}
      {value.available_actions.length>0&&<fieldset disabled={saving} aria-busy={saving} className={styles.form}>
        {value.available_actions.some(action=>action==="reject"||action==="cancel")&&<>
          <label htmlFor="engagement-reason">دلیل لغو یا رد (اختیاری)</label>
          <textarea id="engagement-reason" maxLength={2000} value={reason} onChange={event=>setReason(event.target.value)}/>
          <p>این اقدام به درخواست خود شما ثبت می‌شود. در توضیح اختیاری، اطلاعات پزشکی ننویسید.</p>
        </>}
        {value.available_actions.includes("accept")&&<button onClick={()=>void act("accept")}>پذیرش درخواست</button>}
        {value.available_actions.includes("reject")&&<button onClick={()=>void act("reject")}>رد درخواست</button>}
        {value.available_actions.includes("withdraw")&&<button onClick={()=>void act("withdraw")}>انصراف از درخواست</button>}
        {value.available_actions.includes("cancel")&&<>
          {!confirmCancel?<button onClick={()=>setConfirmCancel(true)}>لغو همکاری</button>:<div role="group" aria-label="تأیید لغو">
            <p>با لغو، همکاری بسته و دسترسی مربی به ارزیابی قطع می‌شود. صورتحساب در تاریخچه باقی می‌ماند.</p>
            <button onClick={()=>void act("cancel")}>تأیید لغو همکاری</button>
            <button onClick={()=>setConfirmCancel(false)}>بازگشت</button>
          </div>}
        </>}
        {saving&&<p role="status">در حال ثبت درخواست…</p>}
      </fieldset>}
    </section>
    {value.financial&&<section className={styles.panel}><h2>صورتحساب همکاری</h2>
      <p>مبلغ صورتحساب: {formatToman(value.commercial_terms.price_toman)} تومان</p>
      {value.financial.payment_status==="UNPAID"&&<p>پرداختی تأیید نشده است.</p>}
      <p>صورتحساب جزئی از تاریخچهٔ تجاری این همکاری است. پذیرش درخواست به‌معنای پرداخت یا شروع دوره نیست.</p>
    </section>}
    <section className={styles.panel}><h2>ارزیابی اولیهٔ مجاز</h2>
      {assessmentError?<p role="alert" className={styles.error}>{assessmentError}</p>:sections.length===0?<p>ارزیابی قابل‌نمایشی در دسترس نیست.</p>:
        sections.map(section=><AssessmentSummary key={section.id} section={section}/>)}
      <p className={styles.notice}>اطلاعات حساس اختیاری فقط پس از فعال‌شدن همکاری و رضایت جداگانه در دسترس قرار می‌گیرد.</p>
    </section>
  </>;
}

const labels:Record<string,string>={age_years:"سن اعلامی",height_cm:"قد (سانتی‌متر)",weight_kg:"وزن (کیلوگرم)",goal:"هدف",training_level:"سطح تمرین",
  experience_text:"سابقهٔ تمرین",training_location:"محل تمرین",equipment:"تجهیزات",available_days:"روزهای تمرین",activity_level:"سطح فعالیت",
  gender:"جنسیت",dietary_preferences:"ترجیحات غذایی",food_budget_toman:"بودجهٔ غذا (تومان)"};
const choices:Record<string,string>={BEGINNER:"تازه‌کار",INTERMEDIATE:"متوسط",ADVANCED:"پیشرفته",SEDENTARY:"کم‌تحرک",LIGHT:"سبک",MODERATE:"متوسط",HIGH:"زیاد"};
const weekdays=["شنبه","یکشنبه","دوشنبه","سه‌شنبه","چهارشنبه","پنجشنبه","جمعه"];
function display(field:string,value:unknown):string {
  if(Array.isArray(value))return field==="available_days"?value.map(day=>weekdays[Number(day)]??"").join("، "):value.filter(item=>typeof item==="string").join("، ");
  if(typeof value==="number")return value.toLocaleString("fa-IR");
  if(typeof value==="string")return choices[value]??value;
  return "";
}
function AssessmentSummary({section}:{section:Section}) {
  return <><dl>{Object.entries(section.payload).filter(([field])=>field in labels).map(([field,value])=><div key={field}>
    <dt>{labels[field]}</dt><dd className={styles.prewrap}><bdi>{display(field,value)}</bdi></dd></div>)}</dl>
    {section.consent&&<p>مخاطب رضایت: <bdi>{section.consent.recipient_display_name}</bdi>؛ ثبت رضایت: <bdi>{date(section.consent.granted_at)}</bdi></p>}</>;
}
