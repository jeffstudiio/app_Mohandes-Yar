// ─── تقویم هجری شمسی (جلالی) — پورت مینیمال الگوریتم استاندارد jalaali-js ───
// الگوریتم مرجع: Behrang Noruzi Niya (jalaali-js, MIT) — بدون وابستگی خارجی، کاملاً آفلاین.
// فقط برای «تنظیم تاریخ آزمون هدف» استفاده می‌شود؛ نمایش تاریخ روز از Intl خود مرورگر می‌آید.

const BREAKS = [
  -61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635, 2060, 2097, 2192,
  2262, 2324, 2394, 2456, 3178,
];

const MIN_JY = -61;
const MAX_JY = 3177; // BREAKS[19] - 1

function div(a: number, b: number): number {
  return ~~(a / b);
}
function mod(a: number, b: number): number {
  return a - ~~(a / b) * b;
}

/** سال‌های شروع چرخهٔ ۳۳سالهٔ کبیسه (الگوریتم Borkowski) */
function jalCalCore(jy: number): { gy: number; march: number; jump: number; n: number } {
  if (!Number.isFinite(jy) || jy < MIN_JY || jy > MAX_JY) {
    throw new RangeError(`Invalid Jalaali year ${jy}`);
  }
  const gy = jy + 621;
  let leapJ = -14;
  let jp: number = BREAKS[0];
  let jump = 0;
  // یافتن سال‌های محدودکنندهٔ چرخه برای سال جلالی jy
  for (let i = 1; i < BREAKS.length; i += 1) {
    const jm = BREAKS[i];
    jump = jm - jp;
    if (jy < jm) break;
    leapJ = leapJ + div(jump, 33) * 8 + div(mod(jump, 33), 4);
    jp = jm;
  }
  const n = jy - jp;
  // تعداد سال کبیسهٔ تقویم فارسی از AD 621 تا ابتدای سال jy
  leapJ = leapJ + div(n, 33) * 8 + div(mod(n, 33) + 3, 4);
  if (mod(jump, 33) === 4 && jump - n === 4) leapJ += 1;
  // همان شمارش برای تقویم گریگوری تا سال gy
  const leapG = div(gy, 4) - div((div(gy, 100) + 1) * 3, 4) - 150;
  // روز مارس (گریگوری) متناظر با ۱ فروردین
  const march = 20 + leapJ - leapG;
  return { gy, march, jump, n };
}

/** تعداد سال از آخرین سال کبیسه (۰ یعنی خودِ سال کبیسه است) */
function leapFromCycle(jump: number, n: number): number {
  let adjusted = n;
  if (jump - n < 6) {
    adjusted = n - jump + div(jump + 4, 33) * 33;
  }
  let leap = mod(mod(adjusted + 1, 33) - 1, 4);
  if (leap === -1) leap = 4;
  return leap;
}

function jalCal(jy: number): { leap: number; gy: number; march: number } {
  const { gy, march, jump, n } = jalCalCore(jy);
  return { leap: leapFromCycle(jump, n), gy, march };
}

function g2d(gy: number, gm: number, gd: number): number {
  let d =
    div((gy + div(gm - 8, 6) + 100100) * 1461, 4) +
    div(153 * mod(gm + 9, 12) + 2, 5) +
    gd -
    34840408;
  d = d - div(div(gy + 100100 + div(gm - 8, 6), 100) * 3, 4) + 752;
  return d;
}

function d2g(jdn: number): { gy: number; gm: number; gd: number } {
  let j = 4 * jdn + 139361631;
  j = j + div(div(4 * jdn + 183187720, 146097) * 3, 4) * 4 - 3908;
  const i = div(mod(j, 1461), 4) * 5 + 308;
  const gd = div(mod(i, 153), 5) + 1;
  const gm = mod(div(i, 153), 12) + 1;
  const gy = div(j, 1461) - 100100 + div(8 - gm, 6);
  return { gy, gm, gd };
}

function j2d(jy: number, jm: number, jd: number): number {
  const r = jalCal(jy);
  return g2d(r.gy, 3, r.march) + (jm - 1) * 31 - div(jm, 7) * (jm - 7) + jd - 1;
}

function d2j(jdn: number): { jy: number; jm: number; jd: number } {
  const gy = d2g(jdn).gy;
  let jy = gy - 621;
  const r = jalCal(jy);
  const jdn1f = g2d(gy, 3, r.march);
  let k = jdn - jdn1f;
  if (k >= 0) {
    if (k <= 185) {
      const jm = 1 + div(k, 31);
      const jd = mod(k, 31) + 1;
      return { jy, jm, jd };
    }
    k -= 186;
  } else {
    jy -= 1;
    k += 179;
    if (r.leap === 1) k += 1;
  }
  const jm = 7 + div(k, 30);
  const jd = mod(k, 30) + 1;
  return { jy, jm, jd };
}

export function toJalaali(gy: number, gm: number, gd: number): { jy: number; jm: number; jd: number } {
  return d2j(g2d(gy, gm, gd));
}

export function toGregorian(jy: number, jm: number, jd: number): { gy: number; gm: number; gd: number } {
  return d2g(j2d(jy, jm, jd));
}

export function isLeapJalaaliYear(jy: number): boolean {
  return jalCal(jy).leap === 0;
}

/** طول ماه‌های جلالی — ۱..۶: ۳۱ روز، ۷..۱۱: ۳۰ روز، ۱۲: ۲۹ یا ۳۰ */
export function jalaaliMonthLength(jy: number, jm: number): number {
  if (jm <= 6) return 31;
  if (jm <= 11) return 30;
  return isLeapJalaaliYear(jy) ? 30 : 29;
}

/** روز ایمن — مثلاً ۳۱ اسفند وجود ندارد؛ قبل از تبدیل به epoch کلمپ می‌شود */
export function safeJalaliDay(jy: number, jm: number, jd: number): number {
  return Math.min(jd, jalaaliMonthLength(jy, jm));
}

export const JALALI_MONTHS = [
  "فروردین",
  "اردیبهشت",
  "خرداد",
  "تیر",
  "مرداد",
  "شهریور",
  "مهر",
  "آبان",
  "آذر",
  "دی",
  "بهمن",
  "اسفند",
];

const pad2 = (n: number) => String(n).padStart(2, "0");

/** epoch ms یک تاریخ جلالی در ساعت ۰۹:۰۰ صبح تهران (+03:30) */
export function jalaliToEpoch(jy: number, jm: number, jd: number, hour = 9): number {
  const g = toGregorian(jy, jm, safeJalaliDay(jy, jm, jd));
  // ISO 8601 نیازمند روز و ماه دوریفمی است — روز ۱..۹ بدون صفر، Date.parse را NaN می‌کند
  return Date.parse(`${g.gy}-${pad2(g.gm)}-${pad2(g.gd)}T${pad2(hour)}:00:00+03:30`);
}

/** تبدیل epoch ms به تاریخ جلالی (به‌وقت تهران) */
export function epochToJalali(ms: number): { jy: number; jm: number; jd: number } {
  const d = new Date(ms);
  // تهران +03:30 — با offset دستی تا خروجی مستقل از تایم‌زون دستگاه باشد
  const tehran = new Date(ms + 3.5 * 3600000);
  void d;
  return toJalaali(tehran.getUTCFullYear(), tehran.getUTCMonth() + 1, tehran.getUTCDate());
}

/** «۱۵ آبان ۱۴۰۵» — برچسب فارسی تاریخ جلالی */
export function jalaliLabel(ms: number): string {
  const { jy, jm, jd } = epochToJalali(ms);
  const fa = (n: number) => n.toLocaleString("fa-IR", { useGrouping: false });
  return `${fa(jd)} ${JALALI_MONTHS[jm - 1]} ${fa(jy)}`;
}

/** نام روز هفتهٔ شمسی — getDay() تهران‌شده: ۰=یکشنبه … ۶=شنبه */
const WEEKDAYS_FA = ["یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه"];

/** «شنبه ۲۸ آذر ۱۴۰۵» — برچسب کامل تاریخ روز با ترتیب تضمین‌شده
 *  (Intl fa-IR در بعضی محیط‌ها ترتیب را وارونه می‌دهد؛ اینجا خودمان می‌چینیم — V3.1.2) */
export function jalaliFullLabel(ms: number): string {
  const wd = new Date(ms + 3.5 * 3600000).getUTCDay();
  const { jy, jm, jd } = epochToJalali(ms);
  const fa = (n: number) => n.toLocaleString("fa-IR", { useGrouping: false });
  return `${WEEKDAYS_FA[wd]} ${fa(jd)} ${JALALI_MONTHS[jm - 1]} ${fa(jy)}`;
}
