import { OTPRequestForm } from "../../features/auth/OTPRequestForm";
import { PublicRouteGuard } from "../../features/auth/PublicRouteGuard";

export default function SignInPage() { return <PublicRouteGuard><OTPRequestForm mode="login" /></PublicRouteGuard>; }
