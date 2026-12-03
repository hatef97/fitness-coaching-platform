"use client";

import { useEffect,useRef,useState } from "react";
import { RequestFailure } from "../auth/otpRequests";
import { readPrivateFiles,uploadPrivateFile,deletePrivateFile,FileList,PrivateFile } from "./fileApi";
import styles from "../coaching/coaching.module.css";
import authStyles from "../auth/auth.module.css";
import { PrivateDownload } from "./PrivateDownload";

const fileStates:Record<PrivateFile["state"],string>={STAGED:"در حال تعیین وضعیت بارگذاری",READY:"آماده و خصوصی",SHARED:"نسخهٔ مشترک",
  SUPERSEDED:"نسخهٔ پیشین؛ دسترسی لغو شده",DELETE_PENDING:"در انتظار تأیید حذف فیزیکی",DELETED:"حذف فیزیکی تأییدشده",FAILED:"نیازمند بررسی پاک‌سازی"};
const sizes=(value:number)=>value<1024?`${value.toLocaleString("fa-IR")} بایت`:
  value<1024*1024?`${(value/1024).toLocaleString("fa-IR",{maximumFractionDigits:1})} KiB`:
  `${(value/1024/1024).toLocaleString("fa-IR",{maximumFractionDigits:2})} MiB`;

export function PrivateFiles({accountId,engagementId,draftRevision,onChanged,sharedSelection=[],onSharedSelection}:{accountId:string;engagementId:string;
  draftRevision?:number;onChanged?:()=>void;sharedSelection?:string[];onSharedSelection?:(ids:string[])=>void}) {
  const [value,setValue]=useState<FileList|null>(null);
  const [loading,setLoading]=useState(true),[pending,setPending]=useState(false);
  const [error,setError]=useState(""),[message,setMessage]=useState("");
  const [loadError,setLoadError]=useState("");
  const [selected,setSelected]=useState<File|null>(null),[confirm,setConfirm]=useState<string|null>(null);
  const [uncertainUpload,setUncertainUpload]=useState(false);
  const [reload,setReload]=useState(0);
  const input=useRef<HTMLInputElement>(null),epoch=useRef(0),mounted=useRef(false);
  const uploadRetry=useRef<{file:File;revision:number;key:string}|null>(null);
  const deleteRetry=useRef<{id:string;revision:number;key:string}|null>(null);
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false;epoch.current++;};},[]);
  useEffect(()=>{
    let current=true;const turn=++epoch.current;setLoading(true);setLoadError("");
    readPrivateFiles(accountId,engagementId).then(result=>{if(current&&epoch.current===turn)setValue(result);})
      .catch(failure=>{if(current&&epoch.current===turn){setValue(null);setLoadError(failure instanceof RequestFailure?failure.message:"دریافت فایل‌ها انجام نشد.");}})
      .finally(()=>{if(current&&epoch.current===turn)setLoading(false);});
    return()=>{current=false;};
  },[accountId,engagementId,reload]);

  function refresh(){epoch.current++;setReload(n=>n+1);}
  async function upload() {
    if(!selected||!draftRevision||pending)return;
    if(!["image/jpeg","image/png","application/pdf"].includes(selected.type)||selected.size>10*1024*1024||selected.size===0) {
      setError("فایل معتبر JPEG، PNG یا PDF تا ۱۰ MiB انتخاب کنید.");return;
    }
    const prior=uploadRetry.current;
    const command=prior?.file===selected&&prior.revision===draftRevision?prior:{file:selected,revision:draftRevision,key:crypto.randomUUID()};
    uploadRetry.current=command;setPending(true);setError("");setMessage("");epoch.current++;
    try {
      const result=await uploadPrivateFile(accountId,engagementId,draftRevision,selected,command.key);
      if(mounted.current) {
        uploadRetry.current=null;setUncertainUpload(false);setSelected(null);if(input.current)input.current.value="";
        setMessage(result.state==="READY"?"فایل خصوصی آماده است؛ بارگذاری به‌معنای اشتراک نیست.":"نتیجهٔ نهایی بارگذاری هنوز مشخص نیست؛ وضعیت و سهمیه را دوباره دریافت کنید.");
        onChanged?.();refresh();
      }
    }catch(failure){if(mounted.current){setUncertainUpload(!(failure instanceof RequestFailure)||failure.status>=500);
      setError(failure instanceof RequestFailure?failure.message:"نتیجهٔ بارگذاری مشخص نیست؛ برای بررسی با همین فایل دوباره تلاش کنید.");refresh();}}
    finally{if(mounted.current)setPending(false);}
  }
  async function remove(file:PrivateFile) {
    if(pending)return;
    const prior=deleteRetry.current;
    const command=prior?.id===file.id&&prior.revision===file.revision?prior:{id:file.id,revision:file.revision,key:crypto.randomUUID()};
    deleteRetry.current=command;setPending(true);setError("");setMessage("");epoch.current++;
    try {
      const result=await deletePrivateFile(accountId,file,command.key);
      if(mounted.current) {
        deleteRetry.current=null;setConfirm(null);
        setMessage(result.deletion_status==="COMPLETE"?"حذف فیزیکی فایل تأیید شد.":"دسترسی لغو شد؛ حذف فیزیکی هنوز تأیید نشده است.");
        onChanged?.();refresh();
      }
    }catch(failure){if(mounted.current){setError(failure instanceof RequestFailure?failure.message:"نتیجهٔ حذف مشخص نیست؛ وضعیت را دوباره دریافت کنید.");refresh();}}
    finally{if(mounted.current)setPending(false);}
  }
  const matchingRetry=uncertainUpload&&uploadRetry.current?.file===selected&&uploadRetry.current?.revision===draftRevision;
  return <section className={styles.panel} aria-labelledby="private-assessment-files-title">
    <h3 id="private-assessment-files-title">فایل‌های خصوصی ارزیابی</h3>
    <p>فقط داده و فایل نمونهٔ مصنوعی مرتبط با همین خدمت وارد کنید. بارگذاری به‌معنای اشتراک با مربی نیست. حذف فایل اختیاری، همکاری را لغو نمی‌کند.</p>
    <p>JPEG، PNG و PDF؛ هر فایل تا ۱۰ MiB، حداکثر ۱۰ فایل نگهداری‌شده و مجموع ۵۰ MiB. سهمیهٔ فایل‌های در انتظار پاک‌سازی تا تأیید حذف آزاد نمی‌شود.</p>
    <p>تصویر باید ثابت و حداکثر ۱۲ مگاپیکسل باشد. PDF رمزدار یا دارای عمل تعاملی پذیرفته نمی‌شود.</p>
    <p>هر دریافت تازه، مجوز فعلی را بررسی می‌کند؛ پاسخِ از قبل مجاز ممکن است پس از قطع اشتراک کامل شود. نسخهٔ قبلاً دریافت‌شده را نمی‌توان از دستگاه گیرنده پاک کرد.</p>
    {(error||loadError)&&<p role="alert" className={styles.error}>{[error,loadError].filter(Boolean).join(" ")}</p>}{message&&<p role="status">{message}</p>}
    {loading?<p role="status">در حال دریافت فایل‌های خصوصی…</p>:value&&<>
      <p>نگهداری‌شده: {value.quota.retained_count.toLocaleString("fa-IR")} از ۱۰؛ حجم: <bdi>{sizes(value.quota.retained_bytes)}</bdi></p>
      {value.items.length===0?<p>فایل خصوصی ندارید.</p>:<ul>{value.items.map((file,index)=><li key={file.id} className={styles.panel}>
        <p>فایل {Number(index+1).toLocaleString("fa-IR")}؛ <bdi>{file.media_type}</bdi>؛ {file.size_bytes!==null&&<bdi>{sizes(file.size_bytes)}</bdi>}</p>
        <p>{fileStates[file.state]}</p>
        {['READY','SHARED'].includes(file.state)&&<PrivateDownload key={`${file.id}:${file.revision}`} accountId={accountId} fileId={file.id}/>}
        {onSharedSelection&&['READY','SHARED'].includes(file.state)&&<label className={styles.choice}>
          <input type="checkbox" disabled={!draftRevision||pending} checked={sharedSelection.includes(file.id)}
            onChange={event=>onSharedSelection(event.target.checked?[...sharedSelection,file.id]:sharedSelection.filter(id=>id!==file.id))}/>
          اشتراک فایل {Number(index+1).toLocaleString('fa-IR')} با مربی در نسخهٔ تازه</label>}
        {file.state!=="DELETE_PENDING"&&<div className={styles.actions}>{confirm!==file.id?
          <button className={authStyles.quietButton} disabled={pending} onClick={()=>setConfirm(file.id)}>حذف فایل خصوصی</button>:
          <><p>دسترسی به این فایل قطع و حذف آن از فضای خصوصی درخواست می‌شود. این عمل قابل بازگشت نیست.</p>
            <button className={authStyles.quietButton} disabled={pending} onClick={()=>void remove(file)}>تأیید حذف فایل</button>
            <button className={authStyles.quietButton} disabled={pending} onClick={()=>setConfirm(null)}>بازگشت از حذف</button></>}</div>}
      </li>)}</ul>}
    </>}
    {draftRevision!==undefined&&<fieldset className={styles.form} disabled={pending||loading||!draftRevision} aria-busy={pending}>
      <legend>بارگذاری خصوصی در پیش‌نویس ذخیره‌شده</legend>
      <label htmlFor="private-assessment-file">فایل خصوصی JPEG، PNG یا PDF</label>
      <input ref={input} id="private-assessment-file" type="file" hidden accept="image/jpeg,image/png,application/pdf"
        onChange={event=>{setSelected(event.target.files?.[0]??null);uploadRetry.current=null;setUncertainUpload(false);setError("");}}/>
      <button type="button" className={authStyles.quietButton} onClick={()=>input.current?.click()}>انتخاب فایل خصوصی</button>
      {selected&&<p>حجم فایل انتخاب‌شده: <bdi>{sizes(selected.size)}</bdi></p>}
      <button className={authStyles.primaryButton} disabled={!selected||!draftRevision||!value||(value.quota.retained_count>=10&&!matchingRetry)}
        onClick={()=>void upload()}>بارگذاری فایل خصوصی</button>
    </fieldset>}
    {draftRevision===0&&<p>ابتدا پیش‌نویس حساس را ذخیره کنید؛ همهٔ فیلدهای حساس می‌توانند خالی باشند.</p>}
    {pending&&<p role="status">در حال ثبت عملیات فایل…</p>}
    <button className={authStyles.quietButton} disabled={pending} onClick={refresh}>دریافت دوبارهٔ فایل‌ها</button>
  </section>;
}
