"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { AnswerState, ExamAttempt } from "./engines";
import { faNum } from "./engines";
import type { MhyDiscipline, DisciplineStat } from "./content-core";

// ─── Client state — persisted progress (offline-first §39) ───

export type Profile = {
  onboarded: boolean;
  /** parent discipline code, e.g. CIVIL (§9.1 — parent, never a combined code) */
  disciplineGroup: string | null;
  /** parent discipline title, e.g. عمران */
  disciplineTitle: string | null;
  /** selected competencies — REAL major codes from the DB, multi-select (§9.3/§9.4) */
  competencies: string[];
  /** برچسب فارسی همان صلاحیت‌ها از صفحهٔ ورود — هم‌راستا با competencies (V3.1.1)؛
      نمایش زیرعنوان داشبورد («رشته · صلاحیت») — خالی/ناهم‌راستا → fallback به برچسب دیتابیس */
  competencyLabels?: string[];
  /** active focus: which selected competency is currently in focus (may be null = همه) */
  activeCompetency: string | null;
  /** @deprecated legacy scalar competency — kept only for v0 → v1 migration */
  competency?: string | null;
  /** @deprecated legacy combined code — kept only for v0 → v1 migration */
  disciplineCode?: string | null;
  targetExam: string | null; // session name
  targetExamDate: number | null; // epoch ms — user-provided, never hard-coded
  name: string;
};

export type StudyPosition = { mabhas: number; bandId: number | null; kind: "regulation" | "lesson"; at: number };

/** نیمه‌تمامِ آزمون — در همان لحظهٔ انتخاب ذخیره می‌شود تا قطع‌شدن اپ/بستن برگه، آزمون را نابود نکند (شکاف ۲ بریف)
 *  OFFICIAL_KEY = آزمون رسمی «با دفترچهٔ اصلی» بر پایهٔ کلید رسمی (qids = شمارهٔ سؤال‌های دفترچه، نه id بانک) */
export type ExamDraft = {
  qids: number[];
  mode: "OFFICIAL" | "QUICK" | "CUSTOM" | "COMPREHENSIVE" | "OFFICIAL_KEY";
  title: string;
  durationMin: number;
  startedAt: number;
  selections: Record<number, number>;
  marked: number[];
  idx: number;
  savedAt: number;
  /** فقط برای OFFICIAL_KEY — شناسهٔ آزمون رسمی در آرشیو */
  keyExamId?: string;
};

type MhyState = {
  /** تم ۳حالته (شکاف ۹ بریف): روشن / تیره / هم‌گام با سیستم — resolve در shell */
  theme: "light" | "dark" | "system";
  profile: Profile;
  answers: Record<number, AnswerState>;
  bookmarks: number[];
  notes: Record<number, string>;
  mistakes: number[]; // qids answered wrong (chronological, unique)
  attempts: ExamAttempt[];
  lastStudy: StudyPosition | null;
  studiedBands: number[];
  officialSessionsSeen: string[];
  reported: number[]; // question ids flagged for issue report
  license: { token: string | null; activatedAt: number | null };
  examDraft: ExamDraft | null;
  /** تعداد دفعات پاسخ نادرست به هر سؤال — پایهٔ «سؤالات دام‌دار» (بیش از یک‌بار غلط) */
  wrongCounts: Record<number, number>;
  /** درخواست پرش به تمرین یک مبحث (از کارنامه/دام‌دارها) — shell مصرف می‌کند */
  pendingPracticeMabhas: number | null;
  /** درخواست پرش به یک بند در کتابخانه (از کارت منبع رانر) — shell مصرف می‌کند */
  pendingBandJump: { mabhas: number; band: string | null } | null;
  /** مورخِ مطالعات اخیر (حداکثر ۸، یکتا به‌ازای مبحث+نوع) — ردیف «اخیراً مشاهده‌شده» */
  recentStudies: StudyPosition[];
  /** epoch نشست‌های مطالعه (هر ثبت فقط وقتی از نشست قبلی ≥۱۰ دقیقه گذشته باشد، سقف ۵۰۰) —
      دادهٔ واقعی نمودار «مطالعه» در شیت فعالیت هفته/ماه */
  studyLog: number[];
  /** نگاشت مبحث ← بندهای مطالعه‌شده (V3.2.0) — پایهٔ پیشرفت مبحثیِ کارت «مطالعه بندها» کتابخانه؛
   *  مکمل studiedBands (فهرست سراسری idها) — در لحظهٔ تیک بند، مبحث هم ثبت می‌شود */
  studiedBandsByMabhas: Record<number, number[]>;

  setTheme: (t: "light" | "dark" | "system") => void;
  completeOnboarding: (p: Partial<Profile>) => void;
  updateProfile: (p: Partial<Profile>) => void;
  recordAnswer: (qid: number, choice: number | null, correct: boolean | null) => void;
  toggleBookmark: (qid: number) => void;
  setNote: (qid: number, note: string) => void;
  addAttempt: (a: ExamAttempt) => void;
  setLastStudy: (p: StudyPosition) => void;
  requestBandJump: (j: { mabhas: number; band: string | null } | null) => void;
  toggleStudiedBand: (bandId: number, mabhas?: number) => void;
  markSessionSeen: (s: string) => void;
  reportQuestion: (qid: number) => void;
  activateLicense: (token: string) => void;
  setExamDraft: (d: ExamDraft | null) => void;
  requestPracticeMabhas: (m: number | null) => void;
  resetAll: () => void;
};

export const emptyProfile: Profile = {
  onboarded: false,
  disciplineGroup: null,
  disciplineTitle: null,
  competencies: [],
  competencyLabels: [],
  activeCompetency: null,
  targetExam: null,
  targetExamDate: null,
  name: "",
};

export const useMhy = create<MhyState>()(
  persist(
    (set) => ({
      theme: "light",
      profile: emptyProfile,
      answers: {},
      bookmarks: [],
      notes: {},
      mistakes: [],
      attempts: [],
      lastStudy: null,
      studiedBands: [],
      officialSessionsSeen: [],
      reported: [],
      license: { token: null, activatedAt: null },
      examDraft: null,
      wrongCounts: {},
      pendingPracticeMabhas: null,
      pendingBandJump: null,
      recentStudies: [],
      studyLog: [],
      studiedBandsByMabhas: {},

      setTheme: (t) => set({ theme: t }),
      completeOnboarding: (p) => set((st) => ({ profile: { ...st.profile, ...p, onboarded: true } })),
      updateProfile: (p) => set((st) => ({ profile: { ...st.profile, ...p } })),
      recordAnswer: (qid, choice, correct) =>
        set((st) => ({
          answers: { ...st.answers, [qid]: { choice, correct, at: Date.now() } },
          mistakes:
            correct === false && !st.mistakes.includes(qid) ? [qid, ...st.mistakes].slice(0, 500) : st.mistakes,
          wrongCounts:
            correct === false ? { ...st.wrongCounts, [qid]: (st.wrongCounts[qid] ?? 0) + 1 } : st.wrongCounts,
        })),
      toggleBookmark: (qid) =>
        set((st) => ({
          bookmarks: st.bookmarks.includes(qid) ? st.bookmarks.filter((x) => x !== qid) : [qid, ...st.bookmarks],
        })),
      setNote: (qid, note) => set((st) => ({ notes: { ...st.notes, [qid]: note } })),
      addAttempt: (a) => set((st) => ({ attempts: [a, ...st.attempts].slice(0, 60) })),
      setLastStudy: (p) =>
        set((st) => {
          // نشست مطالعه — فقط وقتی از آخرین ثبت بیش از ۱۰ دقیقه گذشته باشد (جلوگیری از اسپمِ اسکرول)
          const lastTs = st.studyLog.length ? st.studyLog[st.studyLog.length - 1] : 0;
          const studyLog = p.at - lastTs >= 10 * 60 * 1000 ? [...st.studyLog, p.at].slice(-500) : st.studyLog;
          return {
            lastStudy: p,
            studyLog,
            // ردیف «اخیراً مشاهده‌شده» — یکتا به‌ازای مبحث+نوع، بدون bandId (شکاف ۸ بریف)
            recentStudies: [
              { mabhas: p.mabhas, bandId: null, kind: p.kind, at: p.at },
              ...st.recentStudies.filter((r) => !(r.mabhas === p.mabhas && r.kind === p.kind)),
            ].slice(0, 8),
          };
        }),
      requestBandJump: (j) => set({ pendingBandJump: j }),
      toggleStudiedBand: (bandId, mabhas) =>
        set((st) => {
          const on = st.studiedBands.includes(bandId);
          const studiedBands = on
            ? st.studiedBands.filter((x) => x !== bandId)
            : [bandId, ...st.studiedBands];
          // ثبت مبحثی (V3.2.0) — فقط وقتی مبحث شناخته است؛ دادهٔ قدیم بدون مبحث همچنان در studiedBands می‌ماند
          let studiedBandsByMabhas = st.studiedBandsByMabhas ?? {};
          if (mabhas != null) {
            const cur = studiedBandsByMabhas[mabhas] ?? [];
            studiedBandsByMabhas = {
              ...studiedBandsByMabhas,
              [mabhas]: on ? cur.filter((x) => x !== bandId) : [...new Set([bandId, ...cur])],
            };
          }
          return { studiedBands, studiedBandsByMabhas };
        }),
      markSessionSeen: (s) =>
        set((st) => ({
          officialSessionsSeen: st.officialSessionsSeen.includes(s) ? st.officialSessionsSeen : [...st.officialSessionsSeen, s],
        })),
      reportQuestion: (qid) =>
        set((st) => ({ reported: st.reported.includes(qid) ? st.reported : [...st.reported, qid] })),
      activateLicense: (token) => set({ license: { token, activatedAt: Date.now() } }),
      setExamDraft: (d) => set({ examDraft: d }),
      requestPracticeMabhas: (m) => set({ pendingPracticeMabhas: m }),
      resetAll: () =>
        set((st) => ({
          profile: { ...emptyProfile },
          answers: {},
          bookmarks: [],
          notes: {},
          mistakes: [],
          attempts: [],
          lastStudy: null,
          studiedBands: [],
          officialSessionsSeen: [],
          reported: [],
          wrongCounts: {},
          studyLog: [],
          studiedBandsByMabhas: {},
        })),
    }),
    {
      name: "mhy-v2-state",
      version: 4,
      // ── v0 → v1 migration: scalar competency → multi-select competencies (§9.3/§32.6) ──
      migrate: (persisted, version) => {
        const p = (persisted ?? {}) as Record<string, unknown>;
        const profile = (p.profile ?? {}) as Record<string, unknown>;
        if (version < 1) {
          const legacyCode = (profile.disciplineCode as string | null) ?? null;
          const legacyCompetency = (profile.competency as string | null) ?? null;
          let group = (profile.disciplineGroup as string | null) ?? null;
          let groupTitle = (profile.disciplineTitle as string | null) ?? null;
          let competencies = (profile.competencies as string[] | undefined) ?? [];
          if (legacyCode) {
            group = group ?? legacyCode.split("-")[0];
            competencies = competencies.length ? competencies : [legacyCode];
            // old title looked like "عمران-نظارت" / "عمران — نظارت" → keep only the parent
            if (groupTitle && !groupTitle.includes("—")) {
              groupTitle = groupTitle.split("-")[0]?.trim() ?? groupTitle;
              groupTitle = groupTitle.split("—")[0]?.trim() ?? groupTitle;
            }
          }
          profile.disciplineGroup = group;
          profile.disciplineTitle = groupTitle;
          profile.competencies = competencies;
          profile.activeCompetency = legacyCompetency;
          profile.onboarded = Boolean(profile.onboarded);
          p.profile = profile;
        }
        if (version < 2) {
          // v1 → v2: exam autosave draft (شکاف ۲ — بازیابی آزمون ناتمام)
          if (p.examDraft === undefined) p.examDraft = null;
          if (p.wrongCounts === undefined) p.wrongCounts = {};
        }
        if (version < 3) {
          // v2 → v3: نگاشت مبحث بندهای مطالعه‌شده (کارت «مطالعه بندها» کتابخانه)
          if (p.studiedBandsByMabhas === undefined) p.studiedBandsByMabhas = {};
        }
        if (version < 4) {
          // v3 → v4 (V3.6.1): پاک‌سازی بانک سؤالات آزمون — همهٔ دادهٔ آزمونِ آزمایشی حذف شد و
          // سؤال‌های جدید جایگزین می‌شوند؛ رفرنس‌های محلیِ دستگاه به سؤال‌های قدیمی (qidها و
          // نام جلسه‌های رسمی) dangling می‌شدند → یک‌بارِ همیشه، دادهٔ مرتبط با سؤال صفر می‌شود.
          // حفظ: profile/theme/license و کل دادهٔ مطالعهٔ کتابخانه (بندها/مطالعه/فعالیت).
          p.answers = {};
          p.bookmarks = [];
          p.notes = {};
          p.mistakes = [];
          p.attempts = [];
          p.examDraft = null;
          p.wrongCounts = {};
          p.reported = [];
          p.officialSessionsSeen = [];
        }
        return p as MhyState;
      },
    }
  )
);

// ─── The real mabhas metadata of مقررات ملی ساختمان (titles only — no content fabrication) ───
export const MABHAS_TITLES: Record<number, string> = {
  1: "کلیات مباحث مقررات ملی ساختمان",
  2: "نظامات اداری",
  3: "حفاظت ساختمان‌ها در مقابل حریق",
  4: "الزامات عمومی ساختمان",
  5: "مصالح و فرآورده‌های ساختمانی",
  6: "بارهای وارد بر ساختمان‌ها",
  7: "ژئوتکنیک و مهندسی پی",
  8: "طرح و اجرای ساختمان‌های با مصالح بنایی",
  9: "طرح و اجرای ساختمان‌های بتن آرمه",
  10: "طرح و اجرای ساختمان‌های فولادی",
  11: "طرح و اجرای صنعتی ساختمان‌ها",
  12: "ایمنی، بهداشت کار و محیط زیست در حین اجرا",
  13: "تاسیسات برقی ساختمان‌ها",
  14: "تاسیسات مکانیکی ساختمان‌ها",
  15: "آسانسورها و پلکان برقی",
  16: "تأسیسات بهداشتی",
  17: "سامانه گاز طبیعی در ساختمان",
  18: "عایق‌بندی و تنظیم صدا",
  19: "مدیریت انرژی در ساختمان‌ها",
  20: "علائم و تابلوها",
  21: "پدافند غیرعامل",
  22: "مراقبت و نگهداری از ساختمان‌ها",
  23: "مقررات ترافیکی ساختمان‌ها",
  /** مبحث ۲۴ «انطباق شهری ساختمان» — اولین ویرایش، ابلاغ رسمی وزارت راه و شهرسازی (۱۴۰۴).
   *  متن کاملش هنوز در دیتابیس نیست؛ در کتابخانه با وضعیت «در انتظار متن کامل» دیده می‌شود. */
  24: "انطباق شهری ساختمان",
};

/** Official edition (ویرایش) of each مبحث مقررات ملی ساختمان — user-provided authoritative list. */
export const MABHAS_EDITIONS: Record<number, number> = {
  1: 1392,
  2: 1384,
  3: 1395,
  4: 1396,
  5: 1396,
  6: 1398,
  7: 1400,
  8: 1398,
  9: 1399,
  10: 1401,
  11: 1400,
  12: 1403,
  13: 1395,
  14: 1396,
  15: 1392,
  16: 1396,
  17: 1403,
  18: 1396,
  19: 1404,
  20: 1396,
  21: 1395,
  22: 1392,
  23: 1401,
  24: 1404,
};

export const mabhasTitle = (m: number | null | undefined) =>
  m == null ? "عمومی" : MABHAS_TITLES[m] ?? `مبحث ${m}`;

/** «ویرایش ۱۳۹۶» — null when the مبحث has no edition on record */
export const mabhasEdition = (m: number | null | undefined): string | null => {
  const e = m == null ? undefined : MABHAS_EDITIONS[m];
  return e == null ? null : `ویرایش ${faNum(e)}`;
};

// ─── کتاب‌های تخصصی — real book list provided by the user (study library, shelf 2) ───
// Reading content for these books arrives in a later phase; titles/meta are exactly
// what the user supplied, covers are subject-true generated assets (public/special-books).
export type SpecialBook = {
  id: string;
  title: string;
  /** برچسب کوتاه پیل کنار هر ردیف — مثل طراحی HTML تأییدشده (۲۸۰۰، نشریه ۵۵، ...) */
  code: string;
  meta: string | null;
  desc: string;
  cover: string;
};

export const SPECIAL_BOOKS: SpecialBook[] = [
  {
    id: "std2800",
    title: "آیین‌نامه طراحی ساختمان‌ها در برابر زلزله استاندارد ۲۸۰۰",
    code: "۲۸۰۰",
    meta: "مختص رشته عمران · ویرایش پنجم",
    desc: "مرجع طراحی لرزه‌ای ساختمان‌ها و از منابع کلیدی درس محاسبات آزمون‌های ورود به حرفه رشته عمران.",
    cover: "/special-books/book-01.webp",
  },
  {
    id: "structural-calc-guide",
    title: "پیش‌نویس راهنمای محاسبات و طراحی سازه‌ای",
    code: "راهنمای سازه",
    meta: "پیش‌نویس راهنما · ۱۴۰۴",
    desc: "راهنمای گام‌به‌گام محاسبات و طراحی سازه‌ای بر پایه استاندارد ۲۸۰۰ و مبحث نهم — نامنظمی‌ها، نیروی قائم، خرپشته و کنترل‌های طراحی.",
    cover: "/special-books/book-08.webp",
  },
  {
    id: "damper-guide",
    title: "پیش‌نویس راهنمای طراحی میراگرها و جداگرهای لرزه‌ای",
    code: "میراگر",
    meta: "پیش‌نویس راهنما · ۱۴۰۴",
    desc: "طراحی سیستم‌های کنترل لرزه‌ای: میراگرهای تسلیمی، اصطکاکی و سیال ویسکوز، جداگرهای لرزه‌ای و مراحل تحلیل و پذیرش.",
    cover: "/special-books/book-09.webp",
  },
  {
    id: "ethics",
    title: "اصول اخلاق حرفه‌ای و نظامنامه رفتار حرفه‌ای اخلاقی در مهندسی ساختمان",
    code: "اخلاق حرفه‌ای",
    meta: null,
    desc: "مبانی و موازین رفتار حرفه‌ای مهندسان؛ منبع مطالعاتی اخلاق حرفه‌ای در آزمون‌های ورود به حرفه.",
    cover: "/special-books/book-02.webp",
  },
  {
    id: "accessibility",
    title: "ضوابط و مقررات شهرسازی و معماری برای افراد دارای معلولیت",
    code: "بدون مانع",
    meta: null,
    desc: "ضوابط طراحی بدون مانع در شهرسازی و معماری؛ موضوع پرتکرار در آزمون‌های نظارت و طراحی معماری.",
    cover: "/special-books/book-03.webp",
  },
  {
    id: "masonry-wall",
    title: "دستورالعمل طراحی و اجرای دیوارهای بنایی محوطه",
    code: "دیوار بنایی",
    meta: "ویرایش سوم · پاییز ۱۴۰۴",
    desc: "دستورالعمل اجرایی طراحی، اجرا و کنترل کیفیت دیوارهای بنایی محوطه در پروژه‌های ساختمانی.",
    cover: "/special-books/book-04.webp",
  },
  {
    id: "n55-guide",
    title: "راهنمای جامع و سریع نشریه ۵۵",
    code: "نشریه ۵۵",
    meta: null,
    desc: "جمع‌بندی کاربردی ضوابط نشریه ۵۵ برای مرور سریع و منظم پیش از آزمون.",
    cover: "/special-books/book-05.webp",
  },
  {
    id: "welding",
    title: "خلاصه راهنمای جوش و اتصالات جوشی در ساختمان‌های فولادی",
    code: "جوش و اتصالات",
    meta: "ویژه آزمون‌های نظام مهندسی",
    desc: "موضوعات پرتکرار جوش و اتصالات جوشی ساختمان‌های فولادی، خلاصه‌شده برای آمادگی آزمون.",
    cover: "/special-books/book-06.webp",
  },
  {
    id: "nezam-law",
    title: "قانون نظام مهندسی و کنترل ساختمان و آیین‌نامه‌های اجرایی آن",
    code: "قانون نظام مهندسی",
    meta: null,
    desc: "متن قانون، مقررات انتظامی و آیین‌نامه‌های اجرایی نظام مهندسی و کنترل ساختمان.",
    cover: "/special-books/book-07.webp",
  },
];

// ─── Countdown target — آزمون نظام مهندسی ۱۴۰۵ ───
// Official announcement: exam is held in آبان ۱۴۰۵ (exact day not yet published).
// This constant is the app-wide default countdown target; the user's own
// targetExamDate (settings) overrides it. Update `at` the moment the official
// day is announced — nothing else needs to change.
export const DEFAULT_EXAM_1405 = {
  title: "آزمون نظام مهندسی ۱۴۰۵",
  /** پنجشنبه ۱۵ آبان ۱۴۰۵، ساعت ۰۹:۰۰ تهران (epoch ms) */
  at: Date.parse("2026-11-06T09:00:00+03:30"),
};

// ─── Discipline grouping — derived from REAL DB disciplines (§9.1/§32.2/§32.3) ───
// majorCodes like CIVIL-SUPERVISION group under parent CIVIL; the competency label
// is the suffix of the real title (عمران-نظارت → نظارت). Nothing is invented.

export type DisciplineItem = {
  majorCode: string; // real DB code, e.g. CIVIL-SUPERVISION
  competency: string; // real Persian label from the DB title, e.g. نظارت
  total: number;
  official: number;
  authored: number;
};

export type DisciplineGroup = {
  code: string; // CIVIL
  title: string; // عمران
  items: DisciplineItem[];
  counts: { total: number; official: number; authored: number };
};

const GROUP_FALLBACK_TITLE: Record<string, string> = {
  CIVIL: "عمران",
  ARCH: "معماری",
  ELEC: "تاسیسات برقی",
  MECH: "تاسیسات مکانیکی",
  URBAN: "شهرسازی",
  SURV: "نقشه‌برداری",
  TRAFFIC: "ترافیک",
};

function competencyLabel(majorCode: string, title: string): string {
  // real titles: "عمران-نظارت" | "عمران — نظارت" | "ترافیک" (single)
  const dash = title.includes("—") ? "—" : "-";
  if (title.includes(dash)) {
    const parts = title.split(dash);
    return (parts[1] ?? parts[0]).trim();
  }
  return title.trim();
}

export function groupDisciplines(
  disciplines: MhyDiscipline[] | undefined,
  stats: Record<string, DisciplineStat> | undefined
): DisciplineGroup[] {
  if (!disciplines?.length) return [];
  const map = new Map<string, DisciplineGroup>();
  for (const d of disciplines) {
    const code = d.majorCode.split("-")[0];
    const st = stats?.[d.majorCode] ?? { total: 0, official: 0, authored: 0 };
    const g = map.get(code) ?? {
      code,
      title: GROUP_FALLBACK_TITLE[code] ?? competencyLabel(d.majorCode, d.title),
      items: [],
      counts: { total: 0, official: 0, authored: 0 },
    };
    g.items.push({ majorCode: d.majorCode, competency: competencyLabel(d.majorCode, d.title), ...st });
    g.counts.total += st.total;
    g.counts.official += st.official;
    g.counts.authored += st.authored;
    map.set(code, g);
  }
  // keep groups sorted by real question volume (desc) — data-driven order
  return [...map.values()].sort((a, b) => b.counts.total - a.counts.total);
}

export function competencyOfCode(disciplines: MhyDiscipline[] | undefined, code: string): string {
  const d = disciplines?.find((x) => x.majorCode === code);
  return d ? competencyLabel(code, d.title) : code;
}
