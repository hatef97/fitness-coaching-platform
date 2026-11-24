import type { Metadata } from "next";
import localFont from "next/font/local";
import "../styles/global.css";
import { AuthProvider } from "../features/auth/AuthProvider";

const vazirmatn = localFont({
  src: "../../public/fonts/Vazirmatn.woff2",
  variable: "--font-vazirmatn",
  display: "swap",
  weight: "100 900",
});

export const metadata: Metadata = {
  title: "سکوی مربیگری تناسب اندام",
  description: "همراهی ورزشکار و مربی در مسیر تندرستی",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="fa" dir="rtl" className={vazirmatn.variable}><body><AuthProvider>{children}</AuthProvider></body></html>;
}
