import { EngagementView } from "../../../../features/engagements/EngagementPages";

export default async function Page({params}:{params:Promise<{id:string}>}) {
  return <EngagementView role="COACH" id={(await params).id}/>;
}
