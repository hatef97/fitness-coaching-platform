"use client";
import { useEffect,useRef,useState } from "react";
import { RequestFailure } from "../auth/otpRequests";
import { onIdentityChange } from "../auth/publicSession";
import { downloadPrivateFile } from "./fileApi";
import styles from "../coaching/coaching.module.css";
import authStyles from "../auth/auth.module.css";

export function PrivateDownload({accountId,fileId}:{accountId:string;fileId:string}) {
  const [pending,setPending]=useState(false);const [error,setError]=useState("");
  const active=useRef(true);const url=useRef<string|null>(null);const epoch=useRef(0);
  useEffect(()=>{
    active.current=true;
    const clear=()=>{epoch.current++;if(url.current){URL.revokeObjectURL(url.current);url.current=null;}};
    const unsubscribe=onIdentityChange(clear);
    return()=>{active.current=false;clear();unsubscribe();};
  },[]);
  async function download() {
    if(pending)return;setPending(true);setError("");const current=++epoch.current;
    try{
      const blob=await downloadPrivateFile(accountId,fileId);
      if(!active.current||current!==epoch.current)return;
      const extension={"image/png":"png","image/jpeg":"jpg","application/pdf":"pdf"}[blob.type];
      const objectUrl=URL.createObjectURL(blob);url.current=objectUrl;
      const anchor=document.createElement("a");anchor.href=objectUrl;anchor.download=`assessment-${fileId}.${extension}`;
      document.body.append(anchor);anchor.click();anchor.remove();
      // Only a short-lived in-memory Blob, never a persisted access token/link.
      window.setTimeout(()=>{URL.revokeObjectURL(objectUrl);if(url.current===objectUrl)url.current=null;},0);
    }catch(failure){if(active.current&&current===epoch.current)setError(failure instanceof RequestFailure?failure.message:"دریافت فایل انجام نشد؛ وضعیت دسترسی را به‌روز کنید و دوباره تلاش کنید.");}
    finally{if(active.current&&current===epoch.current)setPending(false);}
  }
  return <div>{error&&<p role="alert" className={styles.error}>{error}</p>}
    <button type="button" disabled={pending} className={authStyles.quietButton} onClick={()=>void download()}>
      {pending?"در حال دریافت فایل…":"دریافت فایل خصوصی"}</button></div>;
}
