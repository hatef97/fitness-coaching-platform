import { CoachDirectory } from "../../../features/coaching/CoachDirectory";

export default async function CoachPage({ params }: { params: Promise<{ coachId: string }> }) {
  const { coachId } = await params;
  return <CoachDirectory coachId={coachId} />;
}
