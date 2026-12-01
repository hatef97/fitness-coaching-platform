import { RequestForm } from "../../../../features/engagements/RequestForm";

export default async function Page({searchParams}:{searchParams:Promise<{coach_id?:string;package_id?:string}>}) {
  const query=await searchParams;
  return <RequestForm coachId={typeof query.coach_id==="string"?query.coach_id:""} packageId={typeof query.package_id==="string"?query.package_id:""}/>;
}
