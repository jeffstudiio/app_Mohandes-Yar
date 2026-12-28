// ─── آرشیو آزمون‌های رسمی ورود به حرفه (V3.8.0) ───
// ساختار داده (دستور کاربر): سال → دوره → رشته → صلاحیت → سوالات
// منبع: db/official-exams.json ساخته‌شده از PDFهای رسمی (scripts/build_exam_archive.py)
// کلیدها عیناً از صفحهٔ «کلید سوالات» هر PDF استخراج و بصری وریفای شده‌اند؛
// مشخصات (تاریخ/تعداد/مدت) از جلد دفترچه؛ نمرهٔ منفی ۱/۳ طبق تذکرات رسمی دفترچه.
// تصاویر دفترچه (public/exams/<id>/pNN.jpg) lazy و فقط حین مطالعه بارگیری می‌شوند.
// V3.8.0: سؤالات تایپی (رونویسی vision از دفترچهٔ رسمی — scripts/ocr_exam_questions.py)
// در فایل جدا db/exam-questions/<id>.json با نگاشت سؤال→صفحهٔ دفترچه؛ lazy + کش آفلاین.
// V3.13.5: واکشی مقاوم چندمسیره + no-cache آرشیو — ریشه‌ای رفع «آرشیو خالی» روی
// WebView با کش کهنه یا هر هاست/مسیری غیر از مسیر بیلد (static-data.ts).

import { fetchStaticData, staticAssetPath } from "./static-data";

export type OfficialExam = {
  id: string;
  year: number;
  period: string;
  periodOrder: number;
  /** سری دفترچه چاپ‌شده روی کلید رسمی — مثلاً «A»؛ وقتی کلید سری ندارد null */
  series: string | null;
  discipline: string;
  /** کد گروه رشته — هم‌راستا با عکس‌های رشته‌ها (reshte.ts) */
  disciplineCode: string;
  qualification: string | null;
  qualificationCode: string | null;
  /** عنوان رسمی روی جلد دفترچه */
  officialTitle: string;
  /** تاریخ برگزاری جلالی — قالب 1404/03/16 (نمایش با faNum) */
  examDate: string;
  durationMin: number;
  questionCount: number;
  organizer: string;
  /** ضریب نمرهٔ منفی طبق تذکرات دفترچه — «1/3» */
  negativeMark: string;
  /** کلید رسمی: شماره سؤال (رشته) → گزینهٔ درست ۱..۴ — سؤالات حذف‌شده کلید ندارند */
  answers: Record<string, number>;
  /** سؤالات حذف‌شده در کلید رسمی — در تصحیح لحاظ نمی‌شوند */
  cancelled: number[];
  /** صفحات دفترچه (جلد + سؤالات) — مسیر نسبی؛ با examImagePath رندر شود */
  paperPages: string[];
  sourceFile: string;
};

export type OfficialArchive = {
  schemaVersion: number;
  generatedAt: string;
  note?: string;
  exams: OfficialExam[];
};

const EMPTY_ARCHIVE: OfficialArchive = { schemaVersion: 1, generatedAt: "", exams: [] };

let cacheP: Promise<OfficialArchive> | null = null;

/** آرشیو را یک‌بار می‌گیرد و کش می‌کند؛ آفلاین/خطا → آرشیو خالی (UI حالت خالی دارد).
 *  V3.13.5: no-cache — پاسخ 404/خالیِ کش‌شدهٔ WebView هرگز دوباره آرشیو را خالی نشان ندهد؛
 *  فایل کوچک است و revalidation روی GitHub Pages با 304 ارزان است. */
export function fetchOfficialArchive(): Promise<OfficialArchive> {
  if (!cacheP) {
    cacheP = fetchStaticData<OfficialArchive>("official-exams.json", { cache: "no-cache" })
      .then((a) => (Array.isArray(a?.exams) ? a : EMPTY_ARCHIVE))
      .catch(() => EMPTY_ARCHIVE);
  }
  return cacheP;
}

/** مسیر کامل تصویر دفترچه — از مسیر برندهٔ کشف‌شدهٔ static-data (V3.13.5) */
export function examImagePath(p: string): string {
  return staticAssetPath(p);
}

export type PeriodGroup = { period: string; periodOrder: number; exams: OfficialExam[] };
export type YearGroup = { year: number; periods: PeriodGroup[] };

/** درخت آرشیو: سال → دوره‌ها → آزمون‌ها (رشته/صلاحیت در UI از exam خوانده می‌شود) */
export function archiveTree(exams: OfficialExam[]): YearGroup[] {
  const years = new Map<number, Map<string, PeriodGroup>>();
  for (const e of exams) {
    const ym = years.get(e.year) ?? new Map<string, PeriodGroup>();
    const pg = ym.get(e.period) ?? { period: e.period, periodOrder: e.periodOrder, exams: [] };
    pg.exams.push(e);
    ym.set(e.period, pg);
    years.set(e.year, ym);
  }
  return [...years.entries()]
    .sort((a, b) => b[0] - a[0])
    .map(([year, ym]) => ({
      year,
      periods: [...ym.values()].sort((a, b) => a.periodOrder - b.periodOrder || a.period.localeCompare(b.period)),
    }));
}

/** ترتیب پایدار صلاحیت‌ها داخل هر رشته (دستور کاربر: تفکیک رشته و صلاحیت) */
const QUAL_ORDER = ["اجرا", "نظارت", "طراحی", "محاسبات", "گودبرداری", "بهسازی و بازسازی"];

export function qualOrderIndex(e: OfficialExam): number {
  const i = e.qualification ? QUAL_ORDER.indexOf(e.qualification) : -1;
  return i === -1 ? QUAL_ORDER.length : i;
}

/** گروه‌بندی آزمون‌ها بر اساس رشته — ترتیب رشته‌ها ثابت و شناخته‌شده */
export function groupByDiscipline(exams: OfficialExam[]): { code: string; title: string; exams: OfficialExam[] }[] {
  const ORDER = ["CIVIL", "ARCH", "ELEC", "MECH", "URBAN", "SURV", "TRAFFIC"];
  const map = new Map<string, OfficialExam[]>();
  for (const e of exams) {
    const arr = map.get(e.disciplineCode) ?? [];
    arr.push(e);
    map.set(e.disciplineCode, arr);
  }
  return [...map.entries()]
    .sort((a, b) => {
      const ia = ORDER.indexOf(a[0]);
      const ib = ORDER.indexOf(b[0]);
      return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
    })
    .map(([code, list]) => ({
      code,
      title: list[0]?.discipline ?? code,
      exams: list.sort((a, b) => qualOrderIndex(a) - qualOrderIndex(b)),
    }));
}

export type KeyScore = {
  correct: number;
  wrong: number;
  unanswered: number;
  cancelledCount: number;
  /** تعداد سؤالات مؤثر — کلید حذف‌شده‌ها خارج است */
  validTotal: number;
  /** درصد پاسخ درست روی سؤالات مؤثر (همان معیار مرز قبولی ۵۰٪ اپ) */
  pctCorrect: number;
  /** نمرهٔ خام رسمی: درست − (۱/۳ × نادرست) — طبق تذکرات دفترچه */
  rawScore: number;
  /** درصد با نمرهٔ منفی روی سؤالات مؤثر */
  pctNegative: number;
};

/** تصحیح بر اساس کلید رسمی — سؤالات حذف‌شده از هر دو صورت شمارش خارج می‌شوند */
export function keyScore(exam: OfficialExam, selections: Record<number, number>): KeyScore {
  let correct = 0, wrong = 0, unanswered = 0;
  const cancelledSet = new Set(exam.cancelled);
  for (let q = 1; q <= exam.questionCount; q++) {
    if (cancelledSet.has(q)) continue;
    const sel = selections[q];
    const key = exam.answers[String(q)];
    if (sel == null) unanswered++;
    else if (sel === key) correct++;
    else wrong++;
  }
  const validTotal = exam.questionCount - cancelledSet.size;
  const rawScore = correct - (1 / 3) * wrong;
  return {
    correct,
    wrong,
    unanswered,
    cancelledCount: cancelledSet.size,
    validTotal,
    pctCorrect: validTotal ? Math.round((correct / validTotal) * 100) : 0,
    rawScore,
    pctNegative: validTotal ? Math.max(0, Math.round((rawScore / validTotal) * 100)) : 0,
  };
}

export const keyAnswerOf = (exam: OfficialExam, q: number): number | null =>
  exam.answers[String(q)] ?? null;

/* ═══ V3.8.0 — سؤالات تایپی دفترچهٔ رسمی (رونویسی vision از اسکن) ═══ */

export type TypedQuestion = {
  /** شمارهٔ سؤال (ترتیب دفترچه = ترتیب کلید رسمی) */
  n: number;
  stem: string;
  /** متن گزینه‌ها — عین دفترچه، ارقام فارسی */
  opts: string[];
  /** سؤال شکل/نمودار/جدول‌دار — دکمهٔ «مشاهدهٔ شکل در دفترچهٔ اصلی» */
  fig?: boolean;
};

export type ExamQuestions = {
  schemaVersion: number;
  examId: string;
  generatedAt: string;
  method: string;
  questionCount: number;
  figures: number;
  questions: TypedQuestion[];
  /** شمارهٔ سؤال → ایندکس صفحات دفترچه در paperPages (برای هم‌گام‌سازی سؤال↔صفحه) */
  qPage: Record<string, number>;
  sourceFile: string;
};

const EMPTY_QUESTIONS: ExamQuestions | null = null;
type QCache = { live: Promise<ExamQuestions | null>; store: ExamQuestions | null };

/** کش ماژولی + کش localStorage (آفلاین/بازگشت سریع) — کلید mhy-examq-v1:<examId> */
const qCaches = new Map<string, QCache>();
const LS_PREFIX = "mhy-examq-v1:";

function lsGet(examId: string): ExamQuestions | null {
  try {
    const raw = typeof window !== "undefined" ? window.localStorage.getItem(LS_PREFIX + examId) : null;
    if (!raw) return null;
    const d = JSON.parse(raw) as ExamQuestions;
    return d?.examId === examId && Array.isArray(d.questions) && d.questions.length ? d : null;
  } catch {
    return null;
  }
}

function lsPut(examId: string, d: ExamQuestions) {
  try {
    if (typeof window === "undefined") return;
    window.localStorage.setItem(LS_PREFIX + examId, JSON.stringify(d));
  } catch {
    /* سهمیه پر — مهم نیست، دفعهٔ بعد از شبکه می‌آید */
  }
}

/** سؤالات تایپی یک آزمون — با کش آفلاین؛ خطا/نبود فایل → null (UI به حالت دفترچه برمی‌گردد) */
export function fetchExamQuestions(examId: string): Promise<ExamQuestions | null> {
  const cached = qCaches.get(examId);
  if (cached) return cached.live;
  const store = lsGet(examId);
  const entry: QCache = {
    store,
    live: fetchStaticData<ExamQuestions>(`exam-questions/${examId}.json`)
      .then((d) => {
        if (d?.examId !== examId || !Array.isArray(d.questions) || !d.questions.length) throw new Error("bad payload");
        entry.store = d;
        lsPut(examId, d);
        return d;
      })
      .catch(() => entry.store ?? EMPTY_QUESTIONS),
  };
  qCaches.set(examId, entry);
  return entry.live;
}
