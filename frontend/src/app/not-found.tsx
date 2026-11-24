import Link from "next/link";

export default function NotFound() {
  return (
    <main style={{ maxInlineSize: "40rem", marginInline: "auto", padding: "4rem 1.5rem" }}>
      <h1>این صفحه پیدا نشد</h1>
      <p>نشانی را بررسی کنید یا به صفحهٔ نخست بازگردید.</p>
      <Link href="/">بازگشت به خانه</Link>
    </main>
  );
}
