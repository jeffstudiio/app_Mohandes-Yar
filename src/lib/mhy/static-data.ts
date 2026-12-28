// ─── واکشی مقاوم دادهٔ استاتیک (V3.13.5) ───
// مشکل واقعی گزارش کاربر («آرشیو رسمی خالی است»): فایل‌های data/*.json فقط از مسیر
// ${BASE}/data/... واکشی می‌شدند؛ اگر اپ روی هاست یا مسیری غیر از مسیر بیلد باز شود
// (پیش‌نمایش، دامنهٔ ریشه، WebView با کش کهنهٔ 404) درخواست 404 می‌شد و UI حالت خالی
// رندر می‌کرد. راه‌حل: امتحان چندمسیرهٔ نامزدها به‌ترتیب + کش مسیر برنده + امکان
// no-cache برای فایل‌هایی که باید همیشه تازه باشند (آرشیو رسمی).

const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

type PathMode = { kind: "base" } | { kind: "rel" } | { kind: "root" };

function urlOf(mode: PathMode, rel: string): string {
  if (mode.kind === "base") return `${BASE}/data/${rel}`;
  if (mode.kind === "rel") return `data/${rel}`; // نسبی به صفحهٔ فعلی — هر هاستی که data/ کنار اپ است
  return `/data/${rel}`; // اپ روی ریشهٔ دامنه
}

const ALL_MODES: PathMode[] = [{ kind: "base" }, { kind: "rel" }, { kind: "root" }];

/** مسیر برندهٔ قبلی — پس از اولین واکشی موفق، بقیهٔ فایل‌ها یک‌تلاشی می‌شوند */
let winning: PathMode | null = null;

function attempts(): PathMode[] {
  if (!winning) return ALL_MODES;
  const rest = ALL_MODES.filter((m) => m.kind !== winning!.kind);
  return [winning, ...rest];
}

/** واکشی JSON استاتیک با کشف خودکار مسیر درست — init (مثل cache) به هر تلاش پاس می‌شود */
export async function fetchStaticData<T>(rel: string, init?: RequestInit): Promise<T> {
  let lastErr: unknown = null;
  for (const mode of attempts()) {
    try {
      const r = await fetch(urlOf(mode, rel), init);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const j = (await r.json()) as T;
      if (winning?.kind !== mode.kind) winning = mode;
      return j;
    } catch (e) {
      lastErr = e;
    }
  }
  throw lastErr ?? new Error("static-data-unreachable");
}

/** مسیر کامل یک دارایی public (تصاویر دفترچه‌ها) بر اساس مسیر برندهٔ کشف‌شده.
 *  absPath با «/» شروع می‌شود مثل /exams/<id>/p04.jpg */
export function staticAssetPath(absPath: string): string {
  const mode = winning;
  if (mode?.kind === "root") return absPath;
  if (mode?.kind === "rel") return absPath.replace(/^\//, "");
  return `${BASE}${absPath}`;
}
