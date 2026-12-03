import { requestAccountResource } from "../auth/publicSession";

export type InitialAssessment = { age_years: number; height_cm: string; weight_kg: string; goal: string;
  training_level: "BEGINNER" | "INTERMEDIATE" | "ADVANCED"; experience_text: string;
  training_location?: string; equipment?: string; available_days?: number[];
  activity_level?: "SEDENTARY" | "LIGHT" | "MODERATE" | "HIGH";
  gender?: string; dietary_preferences?: string; food_budget_toman?: number };
export type RequestSubmission = { package_id: string; package_revision: number; offering_revision: number;
  initial_assessment: InitialAssessment; consent: { confirmed: boolean; notice_version: number; scope: "INITIAL" } };
export type EngagementSummary = { id: string; other_party: { id: string; display_name: string };
  service_type: "TRAINING" | "NUTRITION"; package_title: string; effective_state: string; closure_reason: string | null;
  requested_at: string; response_due_at: string; payment_due_at: string | null; ends_at: string | null; server_now: string };
export type EngagementDetail = EngagementSummary & { revision: number; accepted_at: string | null; activated_at: string | null;
  closed_at: string | null; available_actions: string[]; financial: FinancialSummary | null;
  payment_attempt:PaymentAttemptReference|null;
  commercial_terms: { package_id: string; package_revision: number; title: string; description: string;
    collaboration_conditions: string; duration_days: number; price_irr: string; price_toman: string; currency: "IRR"; revision_count: number } };
export type FinancialSummary={invoice_id:string;invoice_amount_irr:string;currency:"IRR";payment_status:string;
  held_irr:string;refund_due_irr:string;refunded_irr:string;refund_status:string;confirmed_charge_count:number;server_now:string};
export type PaymentAttemptReference={id:string;state:"PENDING_VERIFICATION"|"FAILED"|"CANCELLED"|"CONFIRMED";awaiting_mock_action:boolean};
export type PaymentAttempt=PaymentAttemptReference&{invoice_id:string;mock_action_url:string;status_url:string;
  next_check_at:string|null;engagement:EngagementDetail;financial:FinancialSummary};
export type MockScenario="SUCCESS"|"FAILURE"|"CANCEL"|"PENDING";
export type FinancialEntry={id:string;charge_reference:string;kind:"CAPTURE_HOLD"|"CAPTURE_REFUND_DUE"|"HOLD_TO_REFUND_DUE"|"REFUND_CONFIRMED";
  amount_irr:string;currency:"IRR";occurred_at:string};
export type RefundEntry={charge_reference:string;amount_irr:string;currency:"IRR";status:"PENDING"|"CONFIRMED";confirmed_at:string|null};
export type FinancialPage<T>={items:T[];next_cursor:string|null;server_now:string};
export const readFinancialHistory=(accountId:string,id:string,cursor?:string)=>
  requestAccountResource<FinancialPage<FinancialEntry>>(`/api/v1/engagements/${encodeURIComponent(id)}/financial-history/${cursor?`?cursor=${encodeURIComponent(cursor)}`:""}`,accountId);
export const readRefundHistory=(accountId:string,id:string,cursor?:string)=>
  requestAccountResource<FinancialPage<RefundEntry>>(`/api/v1/engagements/${encodeURIComponent(id)}/refunds/${cursor?`?cursor=${encodeURIComponent(cursor)}`:""}`,accountId);
export const readFinancialSummary=(accountId:string,id:string)=>
  requestAccountResource<FinancialSummary|null>(`/api/v1/engagements/${encodeURIComponent(id)}/financial-summary/`,accountId);
export const createPaymentAttempt=(accountId:string,id:string,requestKey:string)=>
  requestAccountResource<PaymentAttempt>(`/api/v1/engagements/${encodeURIComponent(id)}/payment-attempts/`,accountId,{body:{},requestKey,method:"POST"});
export const readPaymentAttempt=(accountId:string,id:string)=>
  requestAccountResource<PaymentAttempt>(`/api/v1/payment-attempts/${encodeURIComponent(id)}/`,accountId);
export const chooseMockOutcome=(accountId:string,id:string,scenario:MockScenario,requestKey:string)=>
  requestAccountResource<PaymentAttempt>(`/api/v1/payment-attempts/${encodeURIComponent(id)}/mock-outcome/`,accountId,{body:{scenario},requestKey,method:"POST"});
export const verifyPaymentAttempt=(accountId:string,id:string,requestKey:string)=>
  requestAccountResource<PaymentAttempt>(`/api/v1/payment-attempts/${encodeURIComponent(id)}/verify/`,accountId,{body:{},requestKey,method:"POST"});
export type TransitionAction="accept"|"reject"|"withdraw"|"cancel";
export type TransitionBody={expected_revision:number;reason_code?:"USER_REASON";reason_text?:string};
export const transitionEngagement=(accountId:string,id:string,action:TransitionAction,body:TransitionBody,requestKey:string)=>
  requestAccountResource<EngagementDetail>(`/api/v1/engagements/${encodeURIComponent(id)}/${action}/`,accountId,{body,requestKey,method:"POST"});
export type Section = { id: string; kind: "INITIAL" | "SENSITIVE"; schema_version: number; shared_revision: number;
  current_revision?:string;
  attachments?:import("./fileApi").PrivateFile[];
  draft_payload?:Record<string,unknown>|null;draft_revision?:number;
  payload: Record<string, unknown>; consent: { id: string; purpose: string; recipient_display_name: string;
    notice_version: number; granted_at: string; access_until: string | null; revoked_at: string | null } | null };
export type InitialConsentWithdrawal={consent_id:string;expected_revision:number;acknowledge_closure:boolean};
export const withdrawInitialConsent=(accountId:string,id:string,body:InitialConsentWithdrawal,requestKey:string)=>
  requestAccountResource<{engagement:EngagementDetail;consent_id:string;revoked:boolean}>(
    `/api/v1/engagements/${encodeURIComponent(id)}/assessment/INITIAL/withdraw-consent/`,accountId,{body,requestKey,method:"POST"});
export const submitRequest = (accountId: string, body: RequestSubmission, requestKey: string) =>
  requestAccountResource<EngagementDetail>("/api/v1/athlete/engagements/", accountId, { body, requestKey, method: "POST" });
export const readEngagement = (accountId: string, id: string) =>
  requestAccountResource<EngagementDetail>(`/api/v1/engagements/${encodeURIComponent(id)}/`, accountId);
export const readEngagements = (accountId: string, role: "ATHLETE" | "COACH", cursor?: string) =>
  requestAccountResource<{ items: EngagementSummary[]; next_cursor: string | null }>(
    `/api/v1/${role === "ATHLETE" ? "athlete" : "coach"}/engagements/${cursor ? `?cursor=${encodeURIComponent(cursor)}` : ""}`, accountId);
export const readAssessment = (accountId: string, id: string) =>
  requestAccountResource<{ sections: Section[]; retention_due_at: string | null; server_now:string }>(
    `/api/v1/engagements/${encodeURIComponent(id)}/assessment/`, accountId);
export const saveAssessmentDraft=(accountId:string,id:string,kind:Section["kind"],payload:Record<string,unknown>,revision:number,requestKey:string)=>
  requestAccountResource<Section>(`/api/v1/engagements/${encodeURIComponent(id)}/assessment/${kind}/draft/`,accountId,
    {body:{schema_version:1,payload},revision,requestKey,method:"PUT"});
export const shareAssessment=(accountId:string,id:string,section:Section,requestKey:string,attachmentIds:string[]=[])=>
  requestAccountResource<Section>(`/api/v1/engagements/${encodeURIComponent(id)}/assessment/${section.kind}/share/`,accountId,
    {body:{draft_revision:section.draft_revision,expected_revision:section.shared_revision,attachment_ids:attachmentIds,
      consent:{confirmed:true,notice_version:1,scope:section.kind}},requestKey,method:"POST"});
export const withdrawSensitiveConsent=(accountId:string,id:string,section:Section,requestKey:string)=>
  requestAccountResource<{engagement:EngagementDetail;consent_id:string;revoked:boolean}>(
    `/api/v1/engagements/${encodeURIComponent(id)}/assessment/SENSITIVE/withdraw-consent/`,accountId,
    {body:{consent_id:section.consent?.id,expected_revision:section.shared_revision},requestKey,method:"POST"});

export type AssessmentDeletionScope={id:string;kind:Section['kind'];field_code:string|null;status:'PENDING'|'VERIFIED';
  cleanup_state:'PENDING'|'RUNNING'|'RETRY'|'DONE'|'BLOCKED';requested_at:string;physical_verified_at:string|null;
  effective_deletion_at:string|null;time_basis:'EXACT'|'CONSERVATIVE_LOWER_BOUND'|'UNKNOWN'};
export type AssessmentDeletionStatus={scopes:AssessmentDeletionScope[];retention_due_at:string|null;server_now:string};
export const readAssessmentDeletionStatus=(accountId:string,id:string)=>requestAccountResource<AssessmentDeletionStatus>(
  `/api/v1/engagements/${encodeURIComponent(id)}/deletion-status/`,accountId);
export function deleteAssessmentContent(accountId:string,id:string,section:Section,field:string|null,acknowledge:boolean,requestKey:string) {
  if(!section.current_revision)throw new Error('Current owner assessment required');
  const suffix=field?`fields/${encodeURIComponent(field)}/`:'';
  return requestAccountResource<{deletion_status:'PENDING'|'VERIFIED';scope:string;status_url:string;engagement:EngagementDetail}>(
    `/api/v1/engagements/${encodeURIComponent(id)}/assessment/${section.kind}/${suffix}`,accountId,
    {body:field?{expected_revision:section.current_revision}:{current_revision:section.current_revision,acknowledge_closure:acknowledge},requestKey,method:'DELETE'});
}
export const stateLabel = (state: string) => ({ REQUESTED: "در انتظار پاسخ مربی", ACCEPTED: "پذیرفته‌شده؛ در انتظار پرداخت",
  ACTIVE: "همکاری فعال", REJECTED: "درخواست رد شده", RESPONSE_EXPIRED: "مهلت پاسخ پایان یافته", PAYMENT_EXPIRED: "مهلت پرداخت پایان یافته",
  CANCELLED: "همکاری لغو شده", UNFULFILLED: "پایان دوره بدون انجام تعهد" }[state] ?? "وضعیت نامشخص؛ دوباره دریافت کنید");
