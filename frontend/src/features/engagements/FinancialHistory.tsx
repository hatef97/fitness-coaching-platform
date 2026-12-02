"use client";

import { useEffect,useRef,useState } from "react";
import { RequestFailure } from "../auth/otpRequests";
import { formatToman } from "../coaching/money";
import { FinancialEntry,FinancialPage,FinancialSummary,RefundEntry,readFinancialHistory,readRefundHistory,readFinancialSummary } from "./api";
import styles from "../coaching/coaching.module.css";
import authStyles from "../auth/auth.module.css";

const labels:Record<FinancialEntry["kind"],string>={CAPTURE_HOLD:"نگهداری وجه امانی",CAPTURE_REFUND_DUE:"پرداخت قابل بازپرداخت",
  HOLD_TO_REFUND_DUE:"ثبت تعهد بازپرداخت کامل",REFUND_CONFIRMED:"بازگشت تأییدشدهٔ وجه"};
function amount(irr:string) {
  const value=BigInt(irr);
  // An independently observed mismatched provider amount must never be rounded.
  return value%10n===0n?`${formatToman((value/10n).toString())} تومان`:`${value.toLocaleString("fa-IR")} ریال`;
}
const date=(value:string)=>new Date(value).toLocaleString("fa-IR");
const financialSnapshot=(value:FinancialSummary)=>JSON.stringify([value.invoice_id,value.invoice_amount_irr,value.currency,
  value.payment_status,value.held_irr,value.refund_due_irr,value.refunded_irr,value.refund_status,value.confirmed_charge_count]);

export function FinancialHistory({accountId,engagementId,financial,onChanged}:{accountId:string;engagementId:string;
  financial:FinancialSummary;onChanged:()=>void}) {
  const [open,setOpen]=useState(false);
  return <div className={styles.form}>
    <button className={authStyles.quietButton} aria-expanded={open} onClick={()=>setOpen(value=>!value)}>
      {open?"بستن تاریخچهٔ مالی":"نمایش تاریخچهٔ مالی"}</button>
    {open&&<HistoryContent accountId={accountId} engagementId={engagementId} expectedFinancial={financialSnapshot(financial)} onChanged={onChanged}/>}
  </div>;
}

function PageControls({cursor,next,onChange,label}:{cursor?:string;next:string|null;onChange:(value:string|undefined)=>void;label:string}) {
  return <div className={styles.form}>
    {next&&<button className={authStyles.quietButton} onClick={()=>onChange(next)}>صفحهٔ بعدِ {label}</button>}
    {cursor&&<button className={authStyles.quietButton} onClick={()=>onChange(undefined)}>صفحهٔ نخستِ {label}</button>}
  </div>;
}

function HistoryContent({accountId,engagementId,expectedFinancial,onChanged}:{accountId:string;engagementId:string;
  expectedFinancial:string;onChanged:()=>void}) {
  const [ledgerCursor,setLedgerCursor]=useState<string>();
  const [refundCursor,setRefundCursor]=useState<string>();
  const [result,setResult]=useState<{ledger:FinancialPage<FinancialEntry>;refunds:FinancialPage<RefundEntry>}|null>(null);
  const [error,setError]=useState("");
  const [reload,setReload]=useState(0);
  const notify=useRef(onChanged);
  const previous=useRef<{page:string;signature:string}|null>(null);
  const pollDelay=useRef(5000);
  useEffect(()=>{notify.current=onChanged;},[onChanged]);
  useEffect(()=>{
    let current=true,pending=false;
    let timer:number|undefined;
    const page=JSON.stringify([accountId,engagementId,ledgerCursor,refundCursor]);
    if(previous.current?.page!==page)pollDelay.current=5000;
    const onVisibility=()=>{
      window.clearTimeout(timer);
      if(current&&pending&&document.visibilityState==="visible")setReload(value=>value+1);
    };
    document.addEventListener("visibilitychange",onVisibility);
    setResult(null);setError("");
    Promise.all([readFinancialHistory(accountId,engagementId,ledgerCursor),readRefundHistory(accountId,engagementId,refundCursor),
      readFinancialSummary(accountId,engagementId)])
      .then(([ledger,refunds,financial])=>{
        if(!current)return;
        if(!financial)throw new Error("Invoice financial state unavailable");
        // Off-page obligations and captures still determine whether to poll and
        // whether the aggregate must refresh. Never compare server_now clocks.
        const observedFinancial=financialSnapshot(financial);
        const signature=JSON.stringify([ledger.items,refunds.items,observedFinancial]);
        const changed=observedFinancial!==expectedFinancial||
          (previous.current?.page===page&&previous.current.signature!==signature);
        previous.current={page,signature};
        if(changed){notify.current();return;} // Refetch the aggregate, never install a stale financial header.
        setResult({ledger,refunds});pending=financial.refund_status==="PENDING"||financial.payment_status==="PENDING_VERIFICATION";
        if(pending&&document.visibilityState==="visible"){
          timer=window.setTimeout(()=>setReload(value=>value+1),pollDelay.current);
          pollDelay.current=Math.min(30000,pollDelay.current*2);
        }else if(!pending)pollDelay.current=5000;
      })
      .catch(failure=>{if(current)setError(failure instanceof RequestFailure?failure.message:"دریافت تاریخچه انجام نشد. دوباره تلاش کنید.");});
    return()=>{current=false;window.clearTimeout(timer);document.removeEventListener("visibilitychange",onVisibility);};
  },[accountId,engagementId,expectedFinancial,ledgerCursor,refundCursor,reload]);
  if(error)return <><p role="alert" className={styles.error}>{error}</p>
    <button className={authStyles.quietButton} onClick={()=>setReload(value=>value+1)}>دریافت دوبارهٔ تاریخچه</button></>;
  if(!result)return <p role="status">در حال دریافت تاریخچهٔ مالی…</p>;
  return <>
    <h3>رویدادهای قطعی دفترکل</h3>
    <p>این رویدادها وضعیت واقعی درگاه نمایشی را ثبت می‌کنند؛ ثبت تعهد به‌معنای بازگشت وجه نیست.</p>
    {result.ledger.items.length===0?<p>هنوز رویداد مالی تأییدشده‌ای ثبت نشده است.</p>:<ul>{result.ledger.items.map(row=><li key={row.id}>
      <p>{labels[row.kind]}</p><p>{amount(row.amount_irr)}؛ <bdi>{date(row.occurred_at)}</bdi></p>
    </li>)}</ul>}
    <PageControls cursor={ledgerCursor} next={result.ledger.next_cursor} onChange={setLedgerCursor} label="دفترکل"/>
    <h3>بازپرداخت‌ها</h3>
    {result.refunds.items.length===0?<p>تعهد بازپرداختی ثبت نشده است.</p>:<ul>{result.refunds.items.map(row=><li key={row.charge_reference}>
      <p>{row.status==="CONFIRMED"?"وضعیت بازپرداخت: تأیید شده":"وضعیت بازپرداخت: در انتظار تأیید"}</p>
      <p>{amount(row.amount_irr)}</p>{row.confirmed_at&&<p>تأیید درگاه: <bdi>{date(row.confirmed_at)}</bdi></p>}
    </li>)}</ul>}
    <PageControls cursor={refundCursor} next={result.refunds.next_cursor} onChange={setRefundCursor} label="بازپرداخت‌ها"/>
  </>;
}
