const MAX_TOMAN = 922337203685477580n;

export const normalizeDigits = (value: string) => value.trim()
    .replace(/[۰-۹]/g, digit => String(digit.charCodeAt(0) - 0x06f0))
    .replace(/[٠-٩]/g, digit => String(digit.charCodeAt(0) - 0x0660))
    .replace(/^0+(?=\d)/, "");

export function canonicalToman(value: string): string {
  const normalized = normalizeDigits(value);
  if (!/^[0-9]{1,18}$/.test(normalized)) throw new Error("مبلغ را به تومان، به‌صورت عدد صحیح و بدون جداکننده وارد کنید.");
  const amount = BigInt(normalized);
  if (amount <= 0n || amount > MAX_TOMAN) throw new Error("مبلغ تومان باید مثبت و در محدودهٔ مجاز باشد.");
  return amount.toString();
}

export const tomanToIRR = (value: string) => (BigInt(canonicalToman(value)) * 10n).toString();
export const formatToman = (value: string) => new Intl.NumberFormat("fa-IR").format(BigInt(value));
