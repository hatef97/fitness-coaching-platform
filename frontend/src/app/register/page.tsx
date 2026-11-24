import { OTPRequestForm } from "../../features/auth/OTPRequestForm";
import { PublicRouteGuard } from "../../features/auth/PublicRouteGuard";

export default function RegistrationPage() { return <PublicRouteGuard><OTPRequestForm mode="registration" /></PublicRouteGuard>; }
