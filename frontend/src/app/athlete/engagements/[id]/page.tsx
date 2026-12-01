import { EngagementView } from "../../../../features/engagements/EngagementPages";

export default async function Page({params}:{params:Promise<{id:string}>}) {
  return <EngagementView role="ATHLETE" id={(await params).id}/>;
}
