import { RequestFailure } from "../auth/otpRequests";
import { requestAccountResource } from "../auth/publicSession";
import { withNetworkBudget } from "../../shared/api/networkBudget";

export type Specialty = "TRAINING" | "NUTRITION";
export type CoachCard = { id: string; display_name: string; specialties: Specialty[];
  qualification_provenance: { kind: string; label: string } | null; available_service_types: Specialty[] };
export type CoachPublic = CoachCard & { introduction: string; collaboration_conditions: string;
  offering_revision: number; packages: ServicePackage[] };
export type CoachOwned = Omit<CoachPublic, "id"> & { id: string | null; revision: number;
  eligibility: "UNVERIFIED" | "DEMO_ELIGIBLE" | "REVOKED" };
export type ProfileChanges = Pick<CoachPublic, "introduction" | "specialties" | "collaboration_conditions">;
export type ServicePackage = { id: string; coach_id: string; service_type: Specialty; title: string; description: string;
  duration_days: number; price_irr: string; price_toman: string; currency: "IRR"; revision_count: number;
  revision: number; is_available: boolean; created_at?: string; updated_at?: string };
export type PackageChanges = Pick<ServicePackage, "service_type" | "title" | "description" | "duration_days" | "price_toman" | "revision_count" | "is_available">;
export const specialtyLabel = (value: Specialty) => value === "TRAINING" ? "مربیگری آنلاین تمرینی" : "مربیگری آنلاین تغذیه‌ای";

async function readPublic<T>(path: string): Promise<T> {
  return withNetworkBudget(async signal => {
    const response = await fetch(path, { cache: "no-store", credentials: "same-origin", signal,
      headers: { Accept: "application/json" } });
    if (!response.ok) throw new RequestFailure(response.status,
      response.status === 404 ? "این مربی اکنون در فهرست عمومی در دسترس نیست." : "دریافت اطلاعات انجام نشد. دوباره تلاش کنید.");
    return response.json();
  });
}
export const readCoaches = (cursor?: string) => readPublic<{ items: CoachCard[]; next_cursor: string | null }>(
  `/api/v1/coaches/${cursor ? `?cursor=${encodeURIComponent(cursor)}` : ""}`);
export const readCoach = (id: string) => readPublic<CoachPublic>(`/api/v1/coaches/${encodeURIComponent(id)}/`);
export const readOwnProfessionalProfile = (accountId: string) => requestAccountResource<CoachOwned>(
  "/api/v1/coach/professional-profile/", accountId);
export const saveOwnProfessionalProfile = (accountId: string, body: ProfileChanges, revision: number, requestKey: string) =>
  requestAccountResource<CoachOwned>("/api/v1/coach/professional-profile/", accountId, { body, revision, requestKey });
export const readOwnPackages = (accountId: string, cursor?: string) => requestAccountResource<{ items: ServicePackage[]; next_cursor: string | null }>(
  `/api/v1/coach/packages/${cursor ? `?cursor=${encodeURIComponent(cursor)}` : ""}`, accountId);
export const saveOwnPackage = (accountId: string, body: PackageChanges, requestKey: string,
  editing?: { id: string; revision: number }) => requestAccountResource<ServicePackage>(
  `/api/v1/coach/packages/${editing ? `${encodeURIComponent(editing.id)}/` : ""}`, accountId,
  { body, requestKey, method: editing ? "PATCH" : "POST", revision: editing?.revision });

export type Capacity = { limit: number; occupied: number; effective_available: number; revision: number; server_now: string };
export const readOwnCapacity = (accountId: string) => requestAccountResource<Capacity>("/api/v1/coach/capacity/", accountId);
export const saveOwnCapacity = (accountId: string, limit: number, revision: number, requestKey: string) =>
  requestAccountResource<Capacity>("/api/v1/coach/capacity/", accountId, { body: { limit }, revision, requestKey });
