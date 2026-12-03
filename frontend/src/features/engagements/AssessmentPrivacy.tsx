"use client";
import { useEffect,useRef,useState } from 'react';
import { RequestFailure } from '../auth/otpRequests';
import { Section,AssessmentDeletionStatus,readAssessmentDeletionStatus,deleteAssessmentContent } from './api';
import styles from '../coaching/coaching.module.css';
import authStyles from '../auth/auth.module.css';

const fieldNames:Record<string,string>={gender:'جنسیت',dietary_preferences:'ترجیحات غذایی',food_budget_toman:'بودجهٔ غذا',
  injuries:'آسیب‌های مرتبط',medical_limitations:'محدودیت‌های پزشکی مرتبط',food_allergies:'حساسیت‌های غذایی'};

export function AssessmentPrivacyActions({accountId,engagementId,section,open,beforeActivation,onChanged}:{accountId:string;
  engagementId:string;section:Section;open:boolean;beforeActivation:boolean;onChanged:()=>void}) {
  const [field,setField]=useState(''),[confirm,setConfirm]=useState<'field'|'section'|null>(null);
  const [acknowledge,setAcknowledge]=useState(false),[pending,setPending]=useState(false),[error,setError]=useState('');
  const mounted=useRef(true),retry=useRef<{signature:string;key:string}|null>(null);
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false;};},[]);
  const title=section.kind==='INITIAL'?'مدیریت حریم ارزیابی اولیه':'مدیریت حریم ارزیابی حساس';
  const essential=section.kind==='INITIAL'&&open;
  const fields=Object.keys(fieldNames).filter(key=>key in section.payload||key in (section.draft_payload??{}));
  async function remove() {
    if(pending||!confirm||(confirm==='field'&&!field)||(confirm==='section'&&essential&&!acknowledge))return;
    const selected=confirm==='field'?field:null;
    const signature=JSON.stringify({field:selected,revision:section.current_revision,acknowledge});
    const command=retry.current?.signature===signature?retry.current:{signature,key:crypto.randomUUID()};retry.current=command;
    setPending(true);setError('');
    try{
      await deleteAssessmentContent(accountId,engagementId,section,selected,acknowledge,command.key);
      if(mounted.current){retry.current=null;onChanged();}
    }catch(failure){if(mounted.current)setError(failure instanceof RequestFailure&&failure.code==='STALE_REVISION'
      ?'ارزیابی تغییر کرده است. ابتدا نسخهٔ فعلی را دوباره دریافت کنید.':failure instanceof RequestFailure?failure.message:'نتیجهٔ درخواست مشخص نیست؛ وضعیت حذف را بررسی کنید یا همین درخواست را دوباره بفرستید.');}
    finally{if(mounted.current)setPending(false);}
  }
  return <section className={styles.panel} aria-label={title}><h4>{title}</h4>
    <p>پس‌گرفتن رضایت با حذف فرق دارد. حذف، نسخه‌های تحت کنترل برنامه را پاک می‌کند؛ نسخه‌های قبلاً دریافت‌شده از دستگاه گیرنده قابل پس‌گرفتن نیستند.</p>
    {beforeActivation&&section.kind==='INITIAL'&&<p>ارزیابی اولیه تا فعال‌شدن ثابت است. برای تغییر یک فیلد می‌توانید آگاهانه درخواست را پس بگیرید یا لغو کنید و درخواست جدید بسازید. پس‌گرفتن درخواست به‌معنای حذف داده نیست؛ حذف کامل با تأیید پیامدها همچنان مجاز است.</p>}
    {error&&<p role='alert' className={styles.error}>{error}</p>}
    <fieldset disabled={pending||!section.current_revision} className={styles.form} aria-busy={pending}>
      {!beforeActivation&&fields.length>0&&<><label htmlFor={`delete-field-${section.id}`}>فیلد اختیاری برای حذف</label>
        <select id={`delete-field-${section.id}`} value={field} onChange={event=>{setField(event.target.value);setConfirm(null);}}>
          <option value=''>انتخاب کنید</option>{fields.map(key=><option value={key} key={key}>{fieldNames[key]}</option>)}</select>
        <button type='button' className={authStyles.quietButton} disabled={!field} onClick={()=>setConfirm('field')}>حذف فقط این فیلد</button></>}
      <button type='button' className={authStyles.quietButton} onClick={()=>setConfirm('section')}>حذف کامل این ارزیابی</button>
      {confirm==='field'&&<div role='group' aria-label='تأیید حذف فیلد اختیاری'>
        <p>فیلد «{fieldNames[field]}» از نسخه‌های ذخیره‌شده حذف می‌شود. بقیهٔ اطلاعات در پیش‌نویس خصوصی باقی می‌ماند؛ اشتراک فعلی این بخش قطع و فایل‌های آن خصوصی می‌شوند. همکاری لغو نمی‌شود؛ برای اشتراک تازه رضایت جداگانه لازم است.</p>
        <button type='button' className={authStyles.quietButton} onClick={()=>void remove()}>تأیید حذف فیلد</button></div>}
      {confirm==='section'&&<div role='group' aria-label='تأیید حذف کامل ارزیابی'><p>همهٔ نسخه‌های این بخش و فایل‌های مربوط به آن برای حذف ثبت می‌شوند؛ حذف برگشت‌پذیر نیست. تا تأیید نبودن فایل‌ها، حذف فیزیکی در انتظار باقی می‌ماند.</p>
        {essential?<><p>حذف ارزیابی اولیه، همکاری باز را می‌بندد، دسترسی مربی و ظرفیت را آزاد می‌کند و وجه تأییدشده را کامل برای بازپرداخت ثبت می‌کند؛ تکمیل بازپرداخت به تأیید درگاه نمایشی وابسته است.</p>
          <label className={styles.choice}><input type='checkbox' checked={acknowledge} onChange={event=>setAcknowledge(event.target.checked)}/>پیامد حذف ارزیابی اولیه و بستن همکاری را می‌پذیرم</label></>:
          <p>{section.kind==='INITIAL'?'این همکاری قبلاً بسته شده است؛ حذف محتوا تاریخچهٔ تجاری و مالی آن را تغییر نمی‌دهد.':'حذف بخش حساس، همکاری و وضعیت مالی آن را تغییر نمی‌دهد.'}</p>}
        <button type='button' className={authStyles.quietButton} disabled={essential&&!acknowledge} onClick={()=>void remove()}>
          {section.kind==='INITIAL'?'تأیید حذف ارزیابی اولیه':'تأیید حذف ارزیابی حساس'}</button></div>}
      {confirm&&<button type='button' className={authStyles.quietButton} onClick={()=>setConfirm(null)}>بازگشت از حذف ارزیابی</button>}
    </fieldset>
    {pending&&<p role='status'>در حال ثبت درخواست حذف…</p>}
    <button type='button' className={authStyles.quietButton} disabled={pending} onClick={onChanged}>دریافت دوبارهٔ ارزیابی برای حذف</button>
  </section>;
}

export function AssessmentDeletionProgress({accountId,engagementId}:{accountId:string;engagementId:string}) {
  const [value,setValue]=useState<AssessmentDeletionStatus|null>(null),[loading,setLoading]=useState(true),[error,setError]=useState('');
  const [version,setVersion]=useState(0);const epoch=useRef(0),pollDelay=useRef(5000);
  useEffect(()=>{
    const current=++epoch.current;let active=true;setLoading(true);setError('');
    void readAssessmentDeletionStatus(accountId,engagementId).then(result=>{if(active&&current===epoch.current)setValue(result);})
      .catch(failure=>{if(active&&current===epoch.current){setValue(null);setError(failure instanceof RequestFailure?failure.message:'دریافت وضعیت حذف انجام نشد. دوباره تلاش کنید.');}})
      .finally(()=>{if(active&&current===epoch.current)setLoading(false);});
    return()=>{active=false;epoch.current++;};
  },[accountId,engagementId,version]);
  useEffect(()=>{
    if(loading)return;
    if(!value?.scopes.some(scope=>scope.status==='PENDING'&&scope.cleanup_state!=='BLOCKED')){pollDelay.current=5000;return;}
    let timer:number|undefined;
    const visible=()=>{
      window.clearTimeout(timer);
      if(document.visibilityState==='visible')setVersion(v=>v+1);
    };
    if(document.visibilityState==='visible')timer=window.setTimeout(()=>{
      pollDelay.current=Math.min(30000,pollDelay.current*2);setVersion(v=>v+1);
    },pollDelay.current);
    document.addEventListener('visibilitychange',visible);
    return()=>{window.clearTimeout(timer);document.removeEventListener('visibilitychange',visible);};
  },[loading,value]);
  return <section className={styles.panel} aria-label='وضعیت حذف ارزیابی'><h3>وضعیت حذف ارزیابی</h3>
    {value?.retention_due_at&&<p>پایان نگهداری محتوای ارزیابی: <bdi>{new Date(value.retention_due_at).toLocaleString('fa-IR')}</bdi>؛ تاریخچهٔ ضروری همکاری و حذف باقی می‌ماند.</p>}
    {loading?<p role='status'>در حال دریافت وضعیت حذف…</p>:error?<p role='alert' className={styles.error}>{error}</p>:
      value&&(!value.scopes.length?<p>درخواست حذفی ثبت نشده است.</p>:<ul>{value.scopes.map(scope=><li key={scope.id}>
        <p>{scope.kind==='INITIAL'?'ارزیابی اولیه':'ارزیابی حساس'}{scope.field_code?`؛ ${fieldNames[scope.field_code]??'فیلد اختیاری'}`:''}</p>
        <p>{scope.status==='VERIFIED'?'حذف تأیید شده است.':'حذف فیزیکی در انتظار تأیید است.'}</p>
        {scope.cleanup_state==='BLOCKED'&&<p role='alert'>پاک‌سازی به بررسی اپراتور نیاز دارد؛ دسترسی همچنان قطع است.</p>}
        {scope.physical_verified_at&&<p>زمان تأیید: <bdi>{new Date(scope.physical_verified_at).toLocaleString('fa-IR')}</bdi></p>}
      </li>)}</ul>)}
    <button type='button' className={authStyles.quietButton} disabled={loading} onClick={()=>{pollDelay.current=5000;setVersion(v=>v+1);}}>دریافت دوبارهٔ وضعیت حذف</button>
  </section>;
}
