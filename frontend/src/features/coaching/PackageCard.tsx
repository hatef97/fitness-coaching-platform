import { ServicePackage, specialtyLabel } from "./api";
import { formatToman } from "./money";
import styles from "./coaching.module.css";
import Link from "next/link";

export function PackageCard({ item, onEdit, disabled = false }: { item: ServicePackage; onEdit?: () => void; disabled?: boolean }) {
  return <article className={styles.card} aria-labelledby={`package-heading-${item.id}`}>
    <h3 id={`package-heading-${item.id}`}><bdi>{item.title}</bdi></h3><p className={styles.tag}>{specialtyLabel(item.service_type)}</p>
    <p className={styles.prewrap}>{item.description}</p>
    <p><strong><bdi>{formatToman(item.price_toman)} تومان</bdi></strong></p>
    <p>مدت دوره: {item.duration_days.toLocaleString("fa-IR")} روز؛ هر روز ۲۴ ساعت</p>
    <p>تعداد اصلاح وعده‌داده‌شده: {item.revision_count.toLocaleString("fa-IR")}</p>
    {onEdit && <><p>{item.is_available ? "در دسترس برای درخواست‌های جدید" : "غیرفعال برای درخواست‌های جدید"}</p>
      <button type="button" onClick={onEdit} disabled={disabled}>ویرایش بستهٔ {item.title}</button></>}
    {!onEdit && item.is_available && <Link className={styles.link} href={`/athlete/engagements/new?coach_id=${encodeURIComponent(item.coach_id)}&package_id=${encodeURIComponent(item.id)}`}>درخواست این خدمت</Link>}
  </article>;
}
