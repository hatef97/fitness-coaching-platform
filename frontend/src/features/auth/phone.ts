export class PhoneNumberError extends Error {}

export function canonicalPhone(value: string): string {
  const guidance = "شمارهٔ همراه ایران را با قالب ۰۹xxxxxxxxx یا ‎+۹۸۹xxxxxxxxx و بدون فاصلهٔ داخلی وارد کنید.";
  if (value.length > 32 || /[\p{Cc}\p{Cf}\p{Cs}\p{Zl}\p{Zp}]/u.test(value)) throw new PhoneNumberError(guidance);
  const phone = value.trim().replace(/[۰-۹٠-٩]/g, digit => String(
    digit.charCodeAt(0) >= 0x6f0 ? digit.charCodeAt(0) - 0x6f0 : digit.charCodeAt(0) - 0x660));
  if (/^09[0-9]{9}$/.test(phone)) return "+98" + phone.slice(1);
  if (/^\+989[0-9]{9}$/.test(phone)) return phone;
  throw new PhoneNumberError(guidance);
}
