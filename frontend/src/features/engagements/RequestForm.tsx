"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { OwnAccount } from "../auth/publicSession";
import { RequestFailure } from "../auth/otpRequests";
import { AuthorizedWorkspace } from "../ui/AuthorizedWorkspace";
import { CoachPublic, readCoach } from "../coaching/api";
import { normalizeDigits } from "../coaching/money";
import { InitialAssessment, RequestSubmission, submitRequest } from "./api";
import { formatToman } from "../coaching/money";
import styles from "../coaching/coaching.module.css";
import authStyles from "../auth/auth.module.css";

const days=["شنبه","یکشنبه","دوشنبه","سه‌شنبه","چهارشنبه","پنجشنبه","جمعه"];
type Draft={age:string;height:string;weight:string;goal:string;level:InitialAssessment["training_level"];experience:string;
  location:string;equipment:string;days:number[];activity:NonNullable<InitialAssessment["activity_level"]>;gender:string;preferences:string;budget:string};
const empty:Draft={age:"",height:"",weight:"",goal:"",level:"BEGINNER",experience:"",location:"",equipment:"",days:[],activity:"MODERATE",gender:"",preferences:"",budget:""};

export function RequestForm({coachId,packageId}:{coachId:string;packageId:string}) {
  return <AuthorizedWorkspace title="درخواست همکاری" view="request" role="ATHLETE">{account=><Form key={`${account.id}:${coachId}:${packageId}`} account={account} coachId={coachId} packageId={packageId}/>}</AuthorizedWorkspace>;
}

function Form({account,coachId,packageId}:{account:OwnAccount;coachId:string;packageId:string}) {
  const router=useRouter();
  const [coach,setCoach]=useState<CoachPublic|null>(null);
  const [draft,setDraft]=useState<Draft>(empty);
  const [loading,setLoading]=useState(true);
  const [saving,setSaving]=useState(false);
  const [error,setError]=useState("");
  const [consent,setConsent]=useState(false);
  const [reload,setReload]=useState(0);
  const current=useRef(true);
  const retry=useRef<{signature:string;key:string}|null>(null);
  useEffect(()=>{current.current=true;return()=>{current.current=false;};},[]);
  useEffect(()=>{
    let active=true;setLoading(true);setError("");setConsent(false);
    if(!coachId||!packageId){setError("ابتدا یک مربی و بستهٔ در دسترس انتخاب کنید.");setLoading(false);return;}
    readCoach(coachId).then(value=>{if(active)setCoach(value);})
      .catch(failure=>{if(active){setCoach(null);setError(failure instanceof RequestFailure?failure.message:"دریافت شرایط خدمت انجام نشد.");}})
      .finally(()=>{if(active)setLoading(false);});
    return()=>{active=false;};
  },[coachId,packageId,reload]);
  const selected=coach?.packages.find(value=>value.id===packageId);
  function update<K extends keyof Draft>(field:K,value:Draft[K]){setDraft(previous=>({...previous,[field]:value}));setConsent(false);}
  async function submit(event:React.FormEvent){
    event.preventDefault();if(saving||!coach||!selected)return;setError("");
    const age=Number(normalizeDigits(draft.age));
    if(!/^[0-9]{1,10}$/.test(normalizeDigits(draft.age))||age>2147483647){setError("سن اعلامی را به سال و با عدد صحیح وارد کنید.");return;}
    const decimal=(text:string)=>normalizeDigits(text).replace("٫",".").trim();
    const height=decimal(draft.height),weight=decimal(draft.weight);
    if(![height,weight].every(value=>/^(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$/.test(value)&&value.length<=32&&Number.isFinite(Number(value))&&Number(value)>0)){
      setError("قد و وزن باید عدد مثبت معتبر باشند.");return;
    }
    if(selected.service_type==="TRAINING"&&draft.days.length===0){setError("حداقل یک روز در دسترس برای تمرین انتخاب کنید.");return;}
    if(!consent){setError("برای ارسال، رضایت اشتراک همین ارزیابی را تأیید کنید.");return;}
    const assessment:InitialAssessment={age_years:age,height_cm:height,weight_kg:weight,goal:draft.goal.trim(),
      training_level:draft.level,experience_text:draft.experience.trim()};
    if(selected.service_type==="TRAINING")Object.assign(assessment,{training_location:draft.location.trim(),equipment:draft.equipment.trim(),available_days:[...draft.days].sort()});
    else assessment.activity_level=draft.activity;
    if(draft.gender.trim())assessment.gender=draft.gender.trim();
    if(draft.preferences.trim())assessment.dietary_preferences=draft.preferences.trim();
    if(draft.budget.trim()){
      const value=normalizeDigits(draft.budget);
      if(!/^[0-9]+$/.test(value)||!Number.isSafeInteger(Number(value))){setError("بودجهٔ اختیاری باید عدد صحیح نامنفی و قابل پشتیبانی باشد.");return;}
      assessment.food_budget_toman=Number(value);
    }
    const body:RequestSubmission={package_id:selected.id,package_revision:selected.revision,offering_revision:coach.offering_revision,
      initial_assessment:assessment,consent:{confirmed:true,notice_version:1,scope:"INITIAL"}};
    const signature=JSON.stringify(body),command=retry.current?.signature===signature?retry.current:{signature,key:crypto.randomUUID()};
    retry.current=command;setSaving(true);
    try{const result=await submitRequest(account.id,body,command.key);if(current.current)router.push(`/athlete/engagements/${result.id}`);}
    catch(failure){if(current.current)setError(failure instanceof RequestFailure?failure.message:"ارسال انجام نشد. با همین اطلاعات دوباره تلاش کنید.");}
    finally{if(current.current)setSaving(false);}
  }
  if(loading)return <p role="status">در حال دریافت شرایط خدمت…</p>;
  if(!coach||!selected)return <section className={styles.panel}><p role="alert">{error||"این بسته اکنون برای درخواست در دسترس نیست."}</p><button onClick={()=>setReload(value=>value+1)}>دریافت دوبارهٔ شرایط</button></section>;
  return <section className={styles.panel}>
    <h2>{selected.title}</h2><p>مربی مقصد: <bdi>{coach.display_name}</bdi></p>
    <p className={styles.prewrap}>{selected.description}</p><p>{formatToman(selected.price_toman)} تومان</p>
    <p>مدت: {selected.duration_days.toLocaleString("fa-IR")} روزِ ۲۴ ساعته؛ اصلاح وعده‌داده‌شده: {selected.revision_count.toLocaleString("fa-IR")}</p>
    <p>دورهٔ همکاری پس از تأیید پرداخت نمایشی و فعال‌شدن آغاز می‌شود. مهلت پاسخ مربی پس از ارسال در جزئیات درخواست نمایش داده می‌شود.</p>
    <p className={styles.prewrap}>{coach.collaboration_conditions}</p>
    <p className={styles.notice}>این محیط نمایش دانشگاهی با اطلاعات مصنوعی است. پرداخت نمایشی است؛ تحویل واقعی برنامه و اصلاحات در مرحلهٔ بعد ارائه می‌شود. هم‌قدم جایگزین پزشک نیست.</p>
    {error&&<div><p role="alert" className={styles.error}>{error}</p><button disabled={saving} onClick={()=>setReload(value=>value+1)}>دریافت دوبارهٔ شرایط</button></div>}
    <form className={styles.form} onSubmit={submit} aria-busy={saving}><fieldset disabled={saving}><legend>ارزیابی اولیهٔ همین همکاری</legend>
      <label htmlFor="assessment-age">سن اعلامی (سال)</label><input id="assessment-age" required inputMode="numeric" value={draft.age} onChange={event=>update("age",event.target.value)}/>
      {draft.age&&Number(normalizeDigits(draft.age))<18&&<p role="status">همکاری فقط برای سن اعلامی ۱۸ سال یا بیشتر است. ثبت سن کمتر، همکاری‌های باز را می‌بندد؛ حساب قبلی شما باقی می‌ماند. این اعلام سن، تأیید رسمی هویت نیست.</p>}
      <label htmlFor="assessment-height">قد (سانتی‌متر)</label><input id="assessment-height" required inputMode="decimal" value={draft.height} onChange={event=>update("height",event.target.value)}/>
      <label htmlFor="assessment-weight">وزن (کیلوگرم)</label><input id="assessment-weight" required inputMode="decimal" value={draft.weight} onChange={event=>update("weight",event.target.value)}/>
      <label htmlFor="assessment-goal">هدف از همکاری</label><textarea id="assessment-goal" required maxLength={2000} value={draft.goal} onChange={event=>update("goal",event.target.value)}/>
      <label htmlFor="assessment-level">سطح تمرین</label><select id="assessment-level" value={draft.level} onChange={event=>update("level",event.target.value as Draft["level"])}>
        <option value="BEGINNER">تازه‌کار</option><option value="INTERMEDIATE">متوسط</option><option value="ADVANCED">پیشرفته</option></select>
      <label htmlFor="assessment-experience">سابقهٔ تمرین</label><textarea id="assessment-experience" required maxLength={2000} value={draft.experience} onChange={event=>update("experience",event.target.value)}/>
      {selected.service_type==="TRAINING"?<>
        <label htmlFor="assessment-location">محل تمرین</label><input id="assessment-location" required maxLength={2000} value={draft.location} onChange={event=>update("location",event.target.value)}/>
        <label htmlFor="assessment-equipment">تجهیزات در دسترس</label><input id="assessment-equipment" required maxLength={2000} value={draft.equipment} onChange={event=>update("equipment",event.target.value)}/>
        <fieldset><legend>روزهای در دسترس برای تمرین</legend>{days.map((day,index)=><label className={styles.choice} key={day}><input type="checkbox" checked={draft.days.includes(index)} onChange={event=>update("days",event.target.checked?[...draft.days,index]:draft.days.filter(value=>value!==index))}/>{day}</label>)}</fieldset>
      </>:<><label htmlFor="assessment-activity">سطح فعالیت روزانه</label><select id="assessment-activity" value={draft.activity} onChange={event=>update("activity",event.target.value as Draft["activity"])}>
        <option value="SEDENTARY">کم‌تحرک</option><option value="LIGHT">سبک</option><option value="MODERATE">متوسط</option><option value="HIGH">زیاد</option></select></>}
      <label htmlFor="assessment-gender">جنسیت (اختیاری)</label><input id="assessment-gender" maxLength={80} value={draft.gender} onChange={event=>update("gender",event.target.value)}/>
      <label htmlFor="assessment-preferences">ترجیحات غذایی (اختیاری)</label><textarea id="assessment-preferences" maxLength={2000} value={draft.preferences} onChange={event=>update("preferences",event.target.value)}/>
      <label htmlFor="assessment-budget">بودجهٔ غذا (تومان، اختیاری)</label><input id="assessment-budget" inputMode="numeric" value={draft.budget} onChange={event=>update("budget",event.target.value)}/>
      <div className={styles.notice}><h3>رضایت اشتراک ارزیابی اولیه</h3>
        <p>همین اطلاعات برای بررسی درخواست و ادامهٔ مربیگری با <bdi>{coach.display_name}</bdi> به اشتراک گذاشته می‌شود. دسترسی مربی فقط در وضعیت مجاز همکاری و تا پایان آن یا لغو رضایت ادامه دارد. پس‌گرفتن رضایت ضروری همکاری را می‌بندد و در صورت پرداخت، بازپرداخت کامل نمایشی را ایجاد می‌کند.</p>
        <p>اطلاعات حساس و فایل‌های پزشکی در این فرم جمع‌آوری نمی‌شوند. نسخه‌های دانلودشدهٔ قبلی را نمی‌توان از دستگاه دریافت‌کننده پاک کرد. پیش‌نویس این فرم فقط در حافظهٔ مرورگر است؛ پس از ارسال و تا فعال‌شدن، تغییر ارزیابی نیازمند درخواست تازه است.</p>
        <label className={styles.choice}><input type="checkbox" checked={consent} onChange={event=>setConsent(event.target.checked)}/>با اشتراک همین ارزیابی اولیه با مربی مشخص‌شده موافقم</label>
      </div><button className={authStyles.primaryButton} type="submit">{saving?"در حال ارسال…":"ارسال درخواست همکاری"}</button>
    </fieldset></form>
  </section>;
}
