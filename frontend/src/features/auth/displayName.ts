const guidance = "نام نمایشی باید ۲ تا ۸۰ نویسه و شامل دست‌کم یک حرف یا رقم باشد؛ خط جدید، نویسهٔ کنترلی و تغییر جهت مجاز نیست.";
export class DisplayNameError extends Error {}

export function trimmedDisplayName(value: string): string {
  return value.replace(/^\p{White_Space}+|\p{White_Space}+$/gu, "");
}

export function canonicalDisplayName(value: string): string {
  if (/[\p{Cc}\p{Cs}\p{Zl}\p{Zp}\p{Bidi_Control}]/u.test(value)) throw new DisplayNameError(guidance);
  const name = trimmedDisplayName(value);
  const length = Array.from(name).length;
  if (length < 2 || length > 80 || !/[\p{L}\p{Nd}]/u.test(name)) throw new DisplayNameError(guidance);
  return name;
}
