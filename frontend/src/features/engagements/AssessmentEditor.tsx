"use client";

import { useEffect,useRef,useState } from "react";
import { RequestFailure } from "../auth/otpRequests";
import { normalizeDigits } from "../coaching/money";
import { EngagementDetail,Section,saveAssessmentDraft,shareAssessment,withdrawSensitiveConsent } from "./api";
import styles from "../coaching/coaching.module.css";
import authStyles from "../auth/auth.module.css";
import { PrivateFiles } from "./PrivateFiles";

const labels:Record<string,string>={age_years:"سن اعلامی (سال)",height_cm:"قد (سانتی‌متر)",weight_kg:"وزن (کیلوگرم)",
  goal:"هدف",training_level:"سطح تمرین",experience_text:"سابقهٔ تمرین",training_location:"محل تمرین",equipment:"تجهیزات در دسترس",
  activity_level:"سطح فعالیت",gender:"جنسیت (اختیاری)",dietary_preferences:"ترجیحات غذایی (اختیاری)",food_budget_toman:"بودجهٔ غذا (تومان، اختیاری)",
  injuries:"آسیب‌های مرتبط (اختیاری)",medical_limitations:"محدودیت‌های پزشکی مرتبط (اختیاری)",food_allergies:"حساسیت‌های غذایی (اختیاری)"};
const weekdays=["شنبه","یکشنبه","دوشنبه","سه‌شنبه","چهارشنبه","پنجشنبه","جمعه"];
const choices:Record<string,[string,string][]>={training_level:[["BEGINNER","تازه‌کار"],["INTERMEDIATE","متوسط"],["ADVANCED","پیشرفته"]],
  activity_level:[["SEDENTARY","کم‌تحرک"],["LIGHT","سبک"],["MODERATE","متوسط"],["HIGH","زیاد"]]};

export function AssessmentEditor({accountId,engagement,section,onChanged}:{accountId:string;engagement:EngagementDetail;section:Section;onChanged:()=>void}) {
  const [current,setCurrent]=useState(section);
  const [draft,setDraft]=useState<Record<string,unknown>>(section.draft_payload??section.payload);
  const [saved,setSaved]=useState(section.draft_payload!=null);
  const [consent,setConsent]=useState(false);
  const [attachmentIds,setAttachmentIds]=useState<string[]>([]);
  const [confirmWithdrawal,setConfirmWithdrawal]=useState(false);
  const [pending,setPending]=useState(false);
  const [message,setMessage]=useState("");
  const [error,setError]=useState("");
  const mounted=useRef(true);
  const retry=useRef<{signature:string;key:string}|null>(null);
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false;};},[]);
  const kind=section.kind,initial=kind==="INITIAL";
  const fields=initial?["age_years","height_cm","weight_kg","goal","training_level","experience_text",
    ...(engagement.service_type==="TRAINING"?["training_location","equipment"]:["activity_level"]),
    "gender","dietary_preferences","food_budget_toman"]:["injuries","medical_limitations",...(engagement.service_type==="NUTRITION"?["food_allergies"]:[])];
  const prefix=`editor-${kind}`;

  function update(field:string,value:unknown) {
    setDraft(previous=>({...previous,[field]:value}));setConsent(false);setSaved(false);setMessage("");
  }
  function body() {
    const result:Record<string,unknown>={};
    for(const field of [...fields,...(initial&&engagement.service_type==="TRAINING"?["available_days"]:[])]) {
      let value=draft[field];
      if(value===undefined||value===""||(Array.isArray(value)&&value.length===0))continue;
      if(typeof value==="string")value=value.trim();
      if(value==="")continue;
      if(field==="age_years"||field==="food_budget_toman") {
        const text=normalizeDigits(String(value));
        if(!/^[0-9]+$/.test(text)||!Number.isSafeInteger(Number(text)))throw new Error("عدد صحیح نامنفی معتبر وارد کنید.");
        value=Number(text);
      }else if(field==="height_cm"||field==="weight_kg")value=normalizeDigits(String(value)).replace("٫",".");
      result[field]=value;
    }
    return result;
  }
  async function act(action:"save"|"share"|"withdraw") {
    if(pending||(action==="share"&&(!saved||!consent)))return;
    setPending(true);setError("");setMessage("");
    try {
      const payload=action==="save"?body():null;
      const signature=JSON.stringify({action,payload,draft_revision:current.draft_revision,shared_revision:current.shared_revision,consent_id:current.consent?.id,attachment_ids:attachmentIds});
      const command=retry.current?.signature===signature?retry.current:{signature,key:crypto.randomUUID()};retry.current=command;
      if(action==="save") {
        const result=await saveAssessmentDraft(accountId,engagement.id,kind,payload!,current.draft_revision??0,command.key);
        if(mounted.current){setCurrent(result);setDraft(result.draft_payload??result.payload);setSaved(result.draft_payload!=null);
          setConsent(false);setMessage("پیش‌نویس خصوصی ذخیره شد؛ هنوز با مربی به اشتراک گذاشته نشده است.");}
      }else if(action==="share") {
        await shareAssessment(accountId,engagement.id,current,command.key,attachmentIds);
        if(mounted.current)onChanged();
      }else {
        await withdrawSensitiveConsent(accountId,engagement.id,current,command.key);
        if(mounted.current)onChanged();
      }
      if(mounted.current)retry.current=null;
    }catch(failure){if(mounted.current)setError(failure instanceof RequestFailure?failure.message:failure instanceof Error?failure.message:"ثبت تغییر انجام نشد. دوباره تلاش کنید.");}
    finally{if(mounted.current)setPending(false);}
  }
  return <section className={styles.panel} aria-labelledby={`${prefix}-title`}>
    <h3 id={`${prefix}-title`}>{initial?"ویرایش ارزیابی اولیه":"ارزیابی حساس اختیاری"}</h3>
    <p>نسخهٔ مشترک ثبت‌شده: <bdi>{current.shared_revision.toLocaleString("fa-IR")}</bdi></p>
    <p>پیش‌نویس فقط متعلق به شماست. ذخیرهٔ آن رضایت قبلی یا محتوای فعلیِ مشترک را تغییر نمی‌دهد. برای اشتراک، نسخهٔ ذخیره‌شده را جداگانه تأیید کنید.</p>
    {!initial&&<p>همهٔ این اطلاعات اختیاری و فقط مرتبط با خدمت انتخابی هستند؛ خالی‌بودن آن‌ها همکاری را متوقف نمی‌کند. هم‌قدم جایگزین پزشک نیست. فقط دادهٔ مصنوعی وارد کنید.</p>}
    {error&&<p role="alert" className={styles.error}>{error}</p>}
    {message&&<p role="status">{message}</p>}
    <form className={styles.form} onSubmit={event=>{event.preventDefault();void act("save");}}><fieldset disabled={pending} aria-busy={pending}>
      <legend>پیش‌نویس خصوصی {initial?"اولیه":"حساس"}</legend>
      {fields.map(field=><div key={field}><label htmlFor={`${prefix}-${field}`}>{labels[field]}</label>
        {choices[field]?<select id={`${prefix}-${field}`} value={String(draft[field]??"")} onChange={event=>update(field,event.target.value)}>
          <option value="">انتخاب کنید</option>{choices[field].map(([value,label])=><option key={value} value={value}>{label}</option>)}</select>:
          <textarea id={`${prefix}-${field}`} maxLength={field==="gender"?80:field==="age_years"||field==="food_budget_toman"?16:field==="height_cm"||field==="weight_kg"?32:2000}
            value={Array.isArray(draft[field])?(draft[field] as unknown[]).join("، "):String(draft[field]??"")} onChange={event=>update(field,event.target.value)}/>}</div>)}
      {initial&&engagement.service_type==="TRAINING"&&<fieldset><legend>روزهای در دسترس تمرین</legend>{weekdays.map((day,index)=><label className={styles.choice} key={day}>
        <input type="checkbox" checked={Array.isArray(draft.available_days)&&draft.available_days.includes(index)}
          onChange={event=>{const selected=Array.isArray(draft.available_days)?draft.available_days:[];update("available_days",event.target.checked?[...selected,index]:selected.filter(value=>value!==index));}}/>{day}</label>)}</fieldset>}
      {initial&&<p>اعلام سن کمتر از ۱۸ سال، همکاری‌های باز را می‌بندد و وجه تأییدشده را برای بازپرداخت کامل ثبت می‌کند؛ حساب قبلی شما باقی می‌ماند. این اعلام، تأیید رسمی سن نیست.</p>}
      <button className={authStyles.quietButton} type="submit">ذخیرهٔ پیش‌نویس خصوصی</button>
    </fieldset></form>
    {!initial&&<PrivateFiles key={`${accountId}:${engagement.id}`} accountId={accountId} engagementId={engagement.id}
      draftRevision={saved?current.draft_revision:0} sharedSelection={attachmentIds}
      onSharedSelection={ids=>{setAttachmentIds(ids);setConsent(false);}}
      onChanged={()=>{setConsent(false);setAttachmentIds([]);}}/>}
    <fieldset disabled={pending} className={`${styles.form} ${styles.controlGroup}`}><legend>رضایت اشتراک همین نسخه</legend>
      <p>گیرنده: <bdi>{engagement.other_party.display_name}</bdi>؛ هدف: ادامهٔ مربیگری همین همکاری. دسترسی تا پایان همکاری یا پس‌گرفتن رضایت معتبر است. اشتراک تازه جای نسخهٔ قبلی را می‌گیرد.</p>
      <p>نسخه‌های قبلاً دریافت‌شده را نمی‌توان از دستگاه گیرنده پس گرفت یا پاک کرد. پس‌گرفتن رضایت، حذف محتوا نیست.</p>
      {!initial&&<p>فایل‌های انتخاب‌شده برای همین رضایت: {attachmentIds.length.toLocaleString('fa-IR')}؛ فایل انتخاب‌نشده در نسخهٔ تازه مشترک نمی‌شود.</p>}
      <label className={styles.choice}><input type="checkbox" checked={consent} disabled={!saved} onChange={event=>setConsent(event.target.checked)}/>با اشتراک همین نسخهٔ ذخیره‌شده با مربی مشخص‌شده موافقم</label>
      <button className={authStyles.primaryButton} disabled={!saved||!consent} onClick={()=>void act("share")}>اشتراک نسخهٔ تازه</button>
      {!initial&&current.consent&&!current.consent.revoked_at&&(!confirmWithdrawal?
        <button className={authStyles.quietButton} onClick={()=>setConfirmWithdrawal(true)}>پس‌گرفتن رضایت ارزیابی حساس</button>:
        <div role="group" aria-label="تأیید پس‌گرفتن رضایت حساس"><p>دسترسی مربی به این بخش قطع می‌شود؛ همکاری و وجه امانی تغییر نمی‌کند. محتوای متعلق به شما باقی می‌ماند.</p>
          <button className={authStyles.quietButton} onClick={()=>void act("withdraw")}>تأیید قطع اشتراک بخش حساس</button>
          <button className={authStyles.quietButton} onClick={()=>setConfirmWithdrawal(false)}>بازگشت</button></div>)}
      {pending&&<p role="status">در حال ثبت تغییر…</p>}
      <button className={authStyles.quietButton} onClick={onChanged}>دریافت دوبارهٔ ارزیابی</button>
    </fieldset>
  </section>;
}
