"use client";

import { useEffect, useMemo, useState } from "react";
import type { Bootstrap, MhyBand, LessonJson } from "@/lib/mhy/server";
import { api } from "@/lib/mhy/api";
import { useMhy, mabhasTitle, mabhasEdition, SPECIAL_BOOKS } from "@/lib/mhy/store";
import MabhasBookReader from "./mabhas-book-reader";
import { faNum, type QLite } from "@/lib/mhy/engines";
import { SectionHeader, ProgressBar, EmptyState, Btn, SearchField, LoadingBlock, ProgressRing, Eyebrow, CheckBadge, MabhasCover, BookCover, SnapRail, BidiText } from "./ui";
import {
  BookOpen,
  BookMarked,
  GraduationCap,
  CheckCheck,
  X,
  CheckCircle2,
  ChevronLeft,
  ChevronDown,
  LibraryBig,
} from "lucide-react";

type StudyView =
  | { kind: "root" }
  | { kind: "regulations" }
  | { kind: "regulation-reader"; mabhas: number; jumpBand?: string }
  | { kind: "lesson-reader"; mabhas: number }
  | { kind: "special-book"; bookId: string };

/** رنگ پیل کد کتاب‌های تخصصی — چرخهٔ سه‌رنگ مثل HTML مرجع (نارنجی/سبز/آبی) */
const SPECIAL_ACCENTS = ["#EE9245", "#2FB380", "#60A5FA"];

/* راهنماهای دارای کتابِ ساختاریافتهٔ کامل (V3.6.0) — ریدر مباحث با دادهٔ مستقل */
const GUIDE_BOOK_SRC: Record<string, string> = {
  "structural-calc-guide": "/data/guide-e1-structure.json",
  "masonry-wall": "/data/guide-e2-structure.json",
  "damper-guide": "/data/guide-e3-structure.json",
};

/** تعداد ردیف کتاب تخصصی در حالت خلاصه — بقیه با «مشاهده همه» باز می‌شوند (بند ۶ درخواست کاربر) */
const SPECIAL_PREVIEW = 4;

/** برچسب درصد مبحثی — زیر ۱۰٪ با یک رقم اعشار تا «٪۰» گمراه‌کننده نشود (کل بندها ~۹۵۰۰ است) */
const pctLabel = (pct: number) =>
  faNum(pct >= 10 || pct === 0 ? String(Math.round(pct)) : pct.toFixed(1)).replace(".", "٫");

export default function Study({
  bootstrap,
  initialView,
  onViewConsumed,
  nav,
}: {
  bootstrap: Bootstrap | null;
  pool: QLite[];
  initialView: StudyView | null;
  onViewConsumed: () => void;
  nav: { startMabhasPractice: (m: number) => void; go: (t: "dashboard" | "study" | "practice" | "exam" | "settings") => void; openSearch: () => void };
}) {
  const { studiedBands, studiedBandsByMabhas, recentStudies } = useMhy();
  const [view, setView] = useState<StudyView>(initialView ?? { kind: "root" });

  useEffect(() => {
    if (!initialView) return;
    const t = setTimeout(() => {
      setView(initialView);
      onViewConsumed();
    }, 0);
    return () => clearTimeout(t);
  }, [initialView]);

  const mabhasRegs = bootstrap?.mabhasWithRegulation ?? [];
  /** کتاب‌های مقررات — مستقل از بانک سؤالات (V3.6.1): قفسهٔ کتابخانه و پیشرفت بندها از این منبع می‌خوانند */
  const regBooks = bootstrap?.regulationBooks ?? [];
  const [lessons, setLessons] = useState<{ mabhas: number; title: string; topics: number }[]>([]);
  useEffect(() => {
    api.lessons().then((j) => setLessons(j.lessons)).catch(() => setLessons([]));
  }, []);
  const lessonSet = useMemo(() => new Set(lessons.map((l) => l.mabhas)), [lessons]);

  /* ── «مطالعه بندها» — پیشرفت واقعی از دادهٔ مطالعهٔ کاربر (بند ۴ درخواست V3.2.0) ──
     count = بندهای تیک‌خورده در خواننده‌ها · total = کل بندهای موجود در دیتابیس */
  const totalBands = bootstrap?.stats.regulationBandTexts ?? 0;
  const readCount = studiedBands.length;
  const readPct = totalBands ? Math.min(100, Math.round((readCount / totalBands) * 100)) : 0;
  const [clausesOpen, setClausesOpen] = useState(false);
  const [specialAll, setSpecialAll] = useState(false);
  /** پیشرفت هر مبحث — فقط مباحثی که دست‌کم یک بندشان مطالعه شده؛ درصد float تا زیر ۱۰٪ اعشار بماند */
  const bandProgress = useMemo(() => {
    const byM = studiedBandsByMabhas ?? {};
    const studied = new Set(studiedBands);
    return regBooks
      .map(({ mabhas, bands }) => {
        const done = (byM[mabhas] ?? []).filter((id) => studied.has(id)).length;
        return { mabhas, total: bands, done, pct: bands ? (done / bands) * 100 : 0 };
      })
      .filter((r) => r.done > 0)
      .sort((a, b) => b.pct - a.pct || b.done - a.done || a.mabhas - b.mabhas);
  }, [studiedBandsByMabhas, studiedBands, regBooks]);

  /** فهرست کامل کتاب‌های مقررات (بند ۵) — مباحث دیتابیس + مبحث ۲۴ «انطباق شهری ساختمان»
   *  (ابلاغ رسمی وزارت راه و شهرسازی ۱۴۰۴؛ متن کاملش هنوز در کتابخانه نیست → «در انتظار متن کامل») */
  const libraryBooks = useMemo(() => {
    const items = regBooks.map((rb) => ({ mabhas: rb.mabhas, bands: rb.bands, hasText: rb.bands > 0 }));
    if (!items.some((x) => x.mabhas === 24)) items.push({ mabhas: 24, bands: 0, hasText: false });
    return items.sort((a, b) => a.mabhas - b.mabhas);
  }, [regBooks]);

  if (view.kind === "regulation-reader") {
    // کتاب‌های ساختاریافتهٔ کامل (V3.3.0 مبحث ۲ + V3.4.0 مبحث‌های ۳ تا ۸ + V3.5.0 مبحث‌های ۹ تا ۱۷ + V3.6.0 مبحث‌های ۱۸ تا ۲۳):
    // نوار مسیر، فهرست آکاردئونی، پرش سریع فصل، تبصره‌ها، نکات آزمونی، جداول مرجع و تست‌های مرتبط
    if (view.mabhas >= 2 && view.mabhas <= 23) {
      return (
        <MabhasBookReader
          mabhas={view.mabhas}
          jumpBand={view.jumpBand}
          onBack={() => setView({ kind: "root" })}
          hasLesson={lessonSet.has(view.mabhas)}
          onOpenLesson={() => setView({ kind: "lesson-reader", mabhas: view.mabhas })}
        />
      );
    }
    return (
      <RegulationReader
        mabhas={view.mabhas}
        jumpBand={view.jumpBand}
        onBack={() => setView({ kind: "root" })}
        hasLesson={lessonSet.has(view.mabhas)}
        onOpenLesson={() => setView({ kind: "lesson-reader", mabhas: view.mabhas })}
      />
    );
  }
  if (view.kind === "lesson-reader") {
    return <LessonReader mabhas={view.mabhas} onBack={() => setView({ kind: "regulation-reader", mabhas: view.mabhas })} />;
  }
  if (view.kind === "special-book") {
    const b = SPECIAL_BOOKS.find((x) => x.id === view.bookId);
    // راهنماهای دارای کتابِ ساختاریافتهٔ کامل (V3.6.0) — همان تجربهٔ ریدر مباحث
    const guideSrc = GUIDE_BOOK_SRC[view.bookId];
    if (b && guideSrc) {
      return (
        <MabhasBookReader
          mabhas={0}
          src={guideSrc}
          title={b.title}
          onBack={() => setView({ kind: "root" })}
          hasLesson={false}
          onOpenLesson={() => {}}
        />
      );
    }
    return b ? <SpecialBookReader book={b} onBack={() => setView({ kind: "root" })} /> : null;
  }

  /* ── regulations — «مشاهده همه»: فهرست کامل ۲۴ مبحث با جلد واقعی (V3.2.0 — دسته‌بندی موضوعی حذف شد) ── */
  if (view.kind === "regulations") {
    return (
      <div className="phone-scroll flex-1 overflow-y-auto pb-8 screen-in">
        <SubHeader title="مباحث مقررات ملی ساختمان" onBack={() => setView({ kind: "root" })} />

        {/* library masthead — real content stats, not decoration */}
        <div className="px-5 pt-2">
          <Eyebrow tone="accent">کتابخانه مقررات</Eyebrow>
          <p className="num t-caption mt-1 leading-6" style={{ color: "var(--muted-foreground)" }}>
            {faNum(libraryBooks.length)} مبحث · {faNum(mabhasRegs.length)} مبحث با متن کامل بند ·{" "}
            {faNum(totalBands)} بند واقعی
          </p>
        </div>

        <section className="mt-4 px-4" aria-label="فهرست کامل مباحث">
          <div className="grid grid-cols-2 gap-x-3 gap-y-5">
            {libraryBooks.map((b) => (
              <MabhasCover
                key={b.mabhas}
                mabhas={b.mabhas}
                variant="rail"
                onClick={() => setView({ kind: "regulation-reader", mabhas: b.mabhas })}
                title={mabhasTitle(b.mabhas)}
                meta={b.hasText ? `متن کامل · ${faNum(b.bands)} بند` : "در انتظار متن کامل"}
                className="mx-auto"
              />
            ))}
          </div>
        </section>
      </div>
    );
  }

  /* ── root — کتابخانه (V3.2.0): جست‌وجو + مطالعه بندها + قفسهٔ ۶ کتابی + اخیر + تخصصی + پیشرفت ── */
  return (
    <div className="phone-scroll flex-1 overflow-y-auto pb-8 screen-in">
      {/* masthead — کتابخانه (بند ۱ و ۲ درخواست کاربر) */}
      <header
        className="blueprint-grid relative px-5 pb-3 pt-5"
        style={{ maskImage: "linear-gradient(180deg, black 62%, transparent 100%)", WebkitMaskImage: "linear-gradient(180deg, black 62%, transparent 100%)" }}
      >
        <Eyebrow tone="accent">کتابخانه</Eyebrow>
        <h1 className="t-title mt-1" style={{ color: "var(--foreground)" }}>
          مباحث مقررات ملی ساختمان
        </h1>
        <p className="num t-caption mt-0.5" style={{ color: "var(--muted-foreground)" }}>
          {faNum(libraryBooks.length)} مبحث · {faNum(totalBands)} بند واقعی
        </p>
      </header>

      {/* search — بند ۳ درخواست: باقی می‌ماند */}
      <div className="px-4">
        <button
          onClick={nav.openSearch}
          className="press flex min-h-[46px] w-full items-center gap-2.5 rounded-2xl px-4 text-right"
          style={{
            background: "var(--card)",
            border: "1px solid var(--border)",
            color: "var(--faint)",
            backdropFilter: "blur(14px)",
            WebkitBackdropFilter: "blur(14px)",
          }}
          aria-label="جست‌وجو در مباحث و قوانین"
        >
          <SearchIcon />
          <span className="num flex-1 text-[12px] font-medium">
            جست‌وجو در {faNum(libraryBooks.length)} مبحث و کل فصل‌ها…
          </span>
        </button>

        {/* کارت «مطالعه بندها» (بند ۴) — مثل کارت HTML مرجع؛ کلیک = پنل جزئیات همین‌جا باز می‌شود */}
        <div className="gcard mt-3 overflow-hidden" style={{ borderRadius: "1.1rem" }}>
          <button
            onClick={() => setClausesOpen((v) => !v)}
            aria-expanded={clausesOpen}
            aria-controls="clauses-panel"
            className="press w-full p-3.5 text-right"
            aria-label="مطالعه بندها — نمایش جزئیات پیشرفت"
          >
            <span className="flex items-center justify-between">
              <span className="flex items-center gap-1.5 text-[11px] font-bold" style={{ color: "var(--foreground)" }}>
                <span className="h-2 w-2 rounded-full" style={{ background: "var(--primary)" }} aria-hidden />
                مطالعه بندها
              </span>
              <ChevronDown
                size={15}
                aria-hidden
                style={{ color: "var(--muted-foreground)", transform: clausesOpen ? "rotate(180deg)" : "none", transition: "transform 0.25s ease" }}
              />
            </span>
            <span className="mt-3 flex items-baseline justify-between">
              <span className="num text-[19px] font-extrabold" style={{ color: "var(--primary)" }}>
                {faNum(readCount)}
              </span>
              <span className="num t-caption" style={{ color: "var(--muted-foreground)" }}>
                از {faNum(totalBands)} بند
              </span>
            </span>
            <span className="mt-2 block h-2 overflow-hidden rounded-full" style={{ background: "var(--muted)", border: "1px solid var(--border)" }} aria-hidden>
              <span className="barfill block h-full rounded-full" style={{ width: `${readPct}%`, background: "linear-gradient(90deg, var(--primary), var(--gold))", boxShadow: "0 0 10px var(--glow1)" }} />
            </span>
          </button>

          {clausesOpen && (
            <div id="clauses-panel" className="fade-in border-t px-3.5 pb-3.5 pt-3" style={{ borderColor: "var(--border)" }}>
              <div className="flex items-center justify-between">
                <b className="text-[11.5px] font-extrabold" style={{ color: "var(--primary)" }}>
                  جزئیات پیشرفت مطالعه بندها
                </b>
                <button
                  onClick={() => setClausesOpen(false)}
                  className="press flex items-center gap-1 t-meta"
                  style={{ color: "var(--muted-foreground)" }}
                  aria-label="بستن جزئیات پیشرفت مطالعه بندها"
                >
                  بستن
                  <X size={13} aria-hidden />
                </button>
              </div>
              <p className="num t-caption mt-1.5 leading-5" style={{ color: "var(--foreground)" }}>
                شما تاکنون <b style={{ color: "var(--primary)" }}>{faNum(readCount)} بند</b> از مجموع {faNum(totalBands)} بند را
                مطالعه کرده‌اید ({faNum(Math.max(0, totalBands - readCount))} بند باقی‌مانده).
              </p>
              {bandProgress.length ? (
                <div className="mt-2.5 space-y-2.5">
                  {bandProgress.map((r) => (
                    <div key={r.mabhas} className="space-y-1">
                      <div className="flex items-baseline justify-between gap-2">
                        <span className="min-w-0 truncate text-[10.5px] font-bold" style={{ color: "var(--foreground)" }} title={mabhasTitle(r.mabhas)}>
                          مبحث {faNum(r.mabhas)} — {mabhasTitle(r.mabhas)}
                        </span>
                        <span className="num shrink-0 text-[10.5px] font-extrabold" style={{ color: "var(--primary)" }}>
                          ٪{pctLabel(r.pct)}
                        </span>
                      </div>
                      <div className="h-1.5 overflow-hidden rounded-full" style={{ background: "var(--muted)" }} aria-hidden>
                        <div className="barfill h-full rounded-full" style={{ width: `${Math.max(r.pct > 0 ? 1.5 : 0, r.pct)}%`, background: "linear-gradient(90deg, var(--primary), var(--gold))" }} />
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="t-caption mt-2.5 leading-5" style={{ color: "var(--muted-foreground)" }}>
                  هنوز بندی مطالعه نشده است — یک مبحث را باز کنید و با زدن تیک کنار هر بند، پیشرفت شما همین‌جا ثبت می‌شود.
                </p>
              )}
            </div>
          )}
        </div>
      </div>

      {/* فهرست کامل کتاب‌های مقررات (بند ۵) — ابتدا ۶ کتاب در کنار هم، اسکرول افقی + «مشاهده همه» */}
      <SectionHeader title="کتاب‌های مقررات ملی ساختمان" action="مشاهده همه" onAction={() => setView({ kind: "regulations" })} />
      <section aria-label="قفسهٔ کتاب‌های مقررات ملی ساختمان">
        <div className="rail-scroll no-scrollbar rail-fade px-4" style={{ gap: 4 }} role="group" aria-label="کتاب‌های مقررات — اسکرول افقی">
          {libraryBooks.map((b) => (
            <div className="rail-item" key={b.mabhas}>
              <MabhasCover
                mabhas={b.mabhas}
                variant="mini"
                title={mabhasTitle(b.mabhas)}
                className="mx-auto"
                onClick={() => setView({ kind: "regulation-reader", mabhas: b.mabhas })}
                ariaLabel={`باز کردن مبحث ${faNum(b.mabhas)} — ${mabhasTitle(b.mabhas)}`}
              />
            </div>
          ))}
          {/* مشاهده همه — کل مباحث (۲۴) */}
          <div className="rail-item flex items-center">
            <button
              onClick={() => setView({ kind: "regulations" })}
              className="press flex h-[80px] w-[56px] flex-col items-center justify-center gap-1 rounded-lg border"
              style={{ background: "var(--surface)", borderColor: "var(--border)" }}
              aria-label={`مشاهده همهٔ ${faNum(libraryBooks.length)} مبحث`}
            >
              <LibraryBig size={16} style={{ color: "var(--primary)" }} />
              <span className="num text-[9px] font-bold" style={{ color: "var(--muted-foreground)" }}>
                همه ({faNum(libraryBooks.length)})
              </span>
            </button>
          </div>
        </div>
      </section>

      {/* مباحث اخیر — بازگشت یک‌ضربه‌ای */}
      {recentStudies.length > 1 && (
        <>
          <SectionHeader title="اخیراً مشاهده‌شده" />
          <SnapRail ariaLabel="مطالعات اخیر — مرور افقی دوطرفه" arrows>
            {recentStudies.map((r) => (
              <div className="rail-item" key={`${r.kind}-${r.mabhas}`}>
                <MabhasCover
                  mabhas={r.mabhas}
                  variant="mini"
                  onClick={() =>
                    setView(r.kind === "lesson" ? { kind: "lesson-reader", mabhas: r.mabhas } : { kind: "regulation-reader", mabhas: r.mabhas })
                  }
                  ariaLabel={`بازگشت به ${r.kind === "lesson" ? "درسنامه" : "متن بندهای"} مبحث ${faNum(r.mabhas)}`}
                />
                <p
                  className="mx-auto mt-1.5 w-[56px] truncate text-center text-[9.5px] font-bold leading-4"
                  style={{ color: "var(--foreground)" }}
                  title={mabhasTitle(r.mabhas)}
                >
                  {r.kind === "lesson" ? "درسنامه · " : ""}
                  {mabhasTitle(r.mabhas)}
                </p>
              </div>
            ))}
          </SnapRail>
        </>
      )}

      {/* کتاب‌های تخصصی (بند ۶) — لیست ردیفی مثل HTML مرجع + «مشاهده همه» برای لیست کامل */}
      <SectionHeader title="کتاب‌های تخصصی" />
      <section className="px-4" aria-label="فهرست کتاب‌های تخصصی">
        <div className="space-y-2">
          {(specialAll ? SPECIAL_BOOKS : SPECIAL_BOOKS.slice(0, SPECIAL_PREVIEW)).map((b, i) => {
            const accent = SPECIAL_ACCENTS[i % SPECIAL_ACCENTS.length];
            return (
              <button
                key={b.id}
                onClick={() => setView({ kind: "special-book", bookId: b.id })}
                className="press gcard flex w-full items-center justify-between gap-3 rounded-2xl p-3.5 text-right"
                aria-label={`باز کردن ${b.title}`}
              >
                <span className="min-w-0 flex-1">
                  <span className="block text-[12.5px] font-extrabold leading-5" style={{ color: "var(--foreground)" }}>
                    {b.title}
                  </span>
                  <span className="t-meta mt-1 block" style={{ color: "var(--muted-foreground)" }}>
                    {b.meta ?? "کتاب مرجع تخصصی"}
                  </span>
                </span>
                <span className="num shrink-0 rounded-lg px-2.5 py-1 text-[10px] font-bold" style={{ background: `${accent}22`, color: accent }}>
                  {b.code}
                </span>
              </button>
            );
          })}
        </div>
        {SPECIAL_BOOKS.length > SPECIAL_PREVIEW && (
          <button
            onClick={() => setSpecialAll((v) => !v)}
            aria-expanded={specialAll}
            className="press mt-2.5 flex min-h-[42px] w-full items-center justify-center gap-1.5 rounded-2xl text-[11.5px] font-bold"
            style={{ background: "var(--surface)", border: "1px solid var(--border)", color: "var(--primary)" }}
          >
            {specialAll ? "نمایش خلاصه" : `مشاهده همه (${faNum(SPECIAL_BOOKS.length)})`}
            <ChevronDown size={14} aria-hidden style={{ transform: specialAll ? "rotate(180deg)" : "none", transition: "transform 0.25s ease" }} />
          </button>
        )}
      </section>

      {/* پیشرفت کتابخانه (بند ۴ — حفظ شد) — از مجموع کل بندهای موجود */}
      <section className="mt-7 px-4" aria-label="پیشرفت مطالعه">
        <div className="construction mb-4" />
        <Eyebrow>پیشرفت کتابخانه</Eyebrow>
        <div className="mt-3 flex items-center gap-4">
          <ProgressRing pct={readPct} size={84} strokeWidth={8} label="بندها" />
          <div className="min-w-0 flex-1">
            <p className="num text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
              {faNum(readCount)} بند از {faNum(totalBands)} بند موجود
            </p>
            <p className="t-caption mt-1 leading-5" style={{ color: "var(--muted-foreground)" }}>
              با علامت‌گذاری هر بند در حالت مطالعه، پیشرفت اینجا ثبت می‌شود.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}

function SubHeader({ title, onBack }: { title: string; onBack: () => void }) {
  return (
    <div className="flex items-center gap-2 px-3 pt-4">
      <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
        <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
      </button>
      <h1 className="min-w-0 flex-1 truncate text-[16px] font-extrabold" style={{ color: "var(--foreground)" }}>
        {title}
      </h1>
    </div>
  );
}

/* ═══ Book Reader — هر مبحث مثل یک کتاب: فهرست، کلیات، فصل‌ها، بندها (user spec) ═══ */

type BookChapter = { key: string; num: string; title: string | null; bands: MhyBand[] };

/** فهرست-grade title guard — OCR sentence fragments must not pose as فصل titles.
 *  Real فصل titles are short noun phrases; junk like "این مهس ,باشن:" or a half sentence
 *  from a band body fails this check and the فصل falls back to its number only. */
function plausibleChapterTitle(t: string | null | undefined): boolean {
  if (!t) return false;
  const s = t.trim();
  if (s.length < 2 || s.length > 48) return false;
  return !/[:،,؛]/.test(s);
}

/** real chapter structure from the regulations' own band numbering: "3-4-2" → chapter "3-4".
 *  Data arrives pre-sorted in book order (scripts/fix_regulations_order.py), so the فصل
 *  heading band leads each chapter; its title is the فهرست candidate. */
function buildChapters(bands: MhyBand[]): BookChapter[] {
  const out: BookChapter[] = [];
  const byKey = new Map<string, BookChapter>();
  for (const b of bands) {
    const parts = (b.band || "").split("-");
    if (parts.length < 2) continue;
    const key = `${parts[0]}-${parts[1]}`;
    let ch = byKey.get(key);
    if (!ch) {
      ch = { key, num: parts[1], title: null, bands: [] };
      byKey.set(key, ch);
      out.push(ch);
    }
    ch.bands.push(b);
  }
  // فصل title — the heading band first, then the chapter's opening bands; no plausible
  // candidate → null and the فهرست shows «فصل N» alone (honest, never invented)
  for (const ch of out) {
    const heading = ch.bands.find((b) => b.band === ch.key);
    const candidates = [heading?.title, ...ch.bands.slice(0, 6).map((b) => b.title)];
    ch.title = candidates.find(plausibleChapterTitle) ?? null;
  }
  // the printed book numbers chapters sequentially — present them in book order, not scan order
  out.sort((a, b) => (parseInt(a.num, 10) || 999) - (parseInt(b.num, 10) || 999));
  return out;
}

const cleanChapterTitle = (t: string | null) => {
  if (!t) return null;
  const cut = t
    .replace(/^مبحث\s+[^:：]+[:：]?\s*/, "")
    .replace(/[\s\u200c]+\d{1,4}$/, "") // page-number artifact (also cleaned at data level)
    .trim();
  return (cut.length > 64 ? cut.slice(0, 62).trim() + "…" : cut) || null;
};

function RegulationReader({
  mabhas,
  jumpBand,
  onBack,
  hasLesson,
  onOpenLesson,
}: {
  mabhas: number;
  jumpBand?: string;
  onBack: () => void;
  hasLesson: boolean;
  onOpenLesson: () => void;
}) {
  const [data, setData] = useState<{ mabhas: number; bands: MhyBand[] } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [chapterNav, setChapterNav] = useState(false);
  const [flashId, setFlashId] = useState<number | null>(null);
  const { studiedBands, toggleStudiedBand, setLastStudy } = useMhy();

  useEffect(() => {
    api.regulations(mabhas)
      .then(setData)
      .catch(() => setError("متن کامل این مبحث در کتابخانه فعلی موجود نیست."));
    setLastStudy({ mabhas, bandId: null, kind: "regulation", at: Date.now() });
  }, [mabhas, setLastStudy]);

  const chapters = useMemo(() => buildChapters(data?.bands ?? []), [data]);

  // پرش ارجاع (شکاف ۷) — با رسیدن داده، به بند کدِ داده‌شده اسکرول + فلش
  useEffect(() => {
    if (!data || !jumpBand) return;
    const target = data.bands.find((b) => b.band === jumpBand);
    if (!target) return;
    const t1 = setTimeout(() => {
      document.getElementById(`band-${target.id}`)?.scrollIntoView({ behavior: "smooth", block: "start" });
      setFlashId(target.id);
      const t2 = setTimeout(() => setFlashId(null), 2400);
      return () => clearTimeout(t2);
    }, 180);
    return () => clearTimeout(t1);
  }, [data, jumpBand]);

  const bands = useMemo(
    () =>
      (data?.bands ?? []).filter(
        (b) => !query.trim() || (b.title ?? "").includes(query) || b.band.includes(query) || (b.text ?? "").includes(query)
      ),
    [data, query]
  );

  // continuous reading follows the book's chapter order (data order inside each chapter)
  const orderedBands = useMemo(() => {
    if (query.trim()) return bands;
    return chapters.flatMap((c) => c.bands);
  }, [chapters, bands, query]);

  const studiedInMabhas = useMemo(() => {
    const ids = new Set((data?.bands ?? []).map((b) => b.id));
    return studiedBands.filter((id) => ids.has(id)).length;
  }, [data, studiedBands]);
  const mabhasPct = data?.bands.length ? Math.round((studiedInMabhas / data.bands.length) * 100) : 0;

  const jumpTo = (id: string) => {
    setChapterNav(false);
    const t = setTimeout(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
      clearTimeout(t);
    }, 60);
  };

  if (error) {
    return (
      <div className="flex min-h-0 flex-1 flex-col screen-in">
        <SubHeader title={`مبحث ${faNum(mabhas)}`} onBack={onBack} />
        <div className="phone-scroll min-h-0 flex-1 overflow-y-auto">
          <div className="mx-auto w-full max-w-[420px]">
            <MabhasCover mabhas={mabhas} variant="hero" className="mx-5 mt-2" title={mabhasTitle(mabhas)} meta={mabhasEdition(mabhas) ?? undefined} />
          </div>
          <EmptyState
            icon={BookOpen}
            title="متن کامل این مبحث هنوز موجود نیست"
            desc="کلید فصل‌ها و بندهای این مبحث به‌محض افزودن متن رسمی، همین‌جا مثل یک کتاب نمایش داده می‌شود."
            action={hasLesson ? { label: "مطالعه درسنامه آموزشی این مبحث", onClick: onOpenLesson } : undefined}
          />
        </div>
      </div>
    );
  }
  if (!data) return <LoadingBlock label="بارگذاری کتاب…" />;

  return (
    <div className="flex min-h-0 flex-1 flex-col screen-in">
      {/* reader top bar */}
      <div className="flex items-center gap-1.5 border-b px-3 pb-2.5 pt-4" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
        </button>
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {mabhasTitle(mabhas)}
          </h1>
          <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
            مبحث {faNum(mabhas)} · {faNum(chapters.length)} فصل · {faNum(data.bands.length)} بند · ٪{faNum(mabhasPct)} مطالعه‌شده
          </p>
        </div>
        <button
          onClick={() => setChapterNav(true)}
          aria-label="فهرست کتاب"
          className="press flex h-10 w-10 items-center justify-center rounded-xl"
          style={{ color: "var(--primary)", background: "var(--primary-soft)" }}
        >
          <BookMarked size={18} />
        </button>
        <button
          onClick={() => setSearchOpen((v) => !v)}
          aria-label="جستجو در بندها"
          aria-expanded={searchOpen}
          className="press flex h-10 w-10 items-center justify-center rounded-xl"
          style={{ color: "var(--muted-foreground)" }}
        >
          {searchOpen ? <X size={18} /> : <SearchIcon />}
        </button>
      </div>

      {/* reading progress */}
      <div className="px-4 pt-2.5">
        <ProgressBar pct={mabhasPct} height={4} gradient />
      </div>

      {searchOpen && (
        <div className="fade-in px-4 pt-2.5">
          <SearchField value={query} onChange={setQuery} placeholder="جستجو در بندهای این مبحث…" ariaLabel="جستجو در بندها" autoFocus />
        </div>
      )}

      {/* reading surface — the book itself: cover, فهرست, فصل‌ها, بندها */}
      <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-5 py-4">
        <div className="mx-auto max-w-[560px]">
          {/* chapter opener — the content object itself (§21/§24) */}
          <MabhasCover
            mabhas={mabhas}
            variant="banner"
            className="mb-4"
            title={mabhasTitle(mabhas)}
            meta={`${faNum(chapters.length)} فصل · ${faNum(data.bands.length)} بند · ٪${faNum(mabhasPct)} مطالعه‌شده`}
            progress={mabhasPct}
          />

          {/* فهرست کتاب — every entry jumps to its place in the flow (user spec) */}
          {!query.trim() && (
            <section aria-label="فهرست کتاب" className="mb-6">
              <div className="construction mb-3" />
              <div className="mb-2 flex items-baseline justify-between">
                <Eyebrow tone="accent">فهرست کتاب</Eyebrow>
                <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>
                  مطالعه پیوسته: از پایین ادامه دهید
                </span>
              </div>
              <div className="divide-y rounded-2xl border" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
                {chapters.map((ch, ci) => {
                  const chStudied = ch.bands.filter((b) => studiedBands.includes(b.id)).length;
                  return (
                    <button
                      key={ch.key}
                      onClick={() => jumpTo(`chapter-${ch.key}`)}
                      className="press flex min-h-[52px] w-full items-center gap-3 px-3.5 py-2.5 text-right"
                      aria-label={`پرش به فصل ${faNum(ch.num)}`}
                    >
                      <span
                        className="num flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[11px] font-extrabold"
                        style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
                      >
                        {faNum(ch.num)}
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                          فصل {faNum(ch.num)}{cleanChapterTitle(ch.title) ? ` — ${cleanChapterTitle(ch.title)}` : ""}
                        </span>
                        <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                          {faNum(ch.bands.length)} بند{chStudied ? ` · ${faNum(chStudied)} مطالعه‌شده` : ""}
                        </span>
                      </span>
                      <ChevronLeft size={15} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                    </button>
                  );
                })}
                {hasLesson && (
                  <button
                    onClick={onOpenLesson}
                    className="press flex min-h-[52px] w-full items-center gap-3 px-3.5 py-2.5 text-right"
                    aria-label="درسنامه آموزشی این مبحث"
                  >
                    <span
                      className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg"
                      style={{ background: "var(--success-soft)", color: "var(--success)" }}
                    >
                      <GraduationCap size={16} />
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                        درسنامه آموزشی مبحث {faNum(mabhas)}
                      </span>
                      <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>
                        جمع‌بندی آموزشی — پیوست کتاب
                      </span>
                    </span>
                    <ChevronLeft size={15} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                  </button>
                )}
              </div>
            </section>
          )}

          {/* continuous flow — bands of the whole book with real chapter markers */}
          {orderedBands.map((b) => {
            const studied = studiedBands.includes(b.id);
            const parts = (b.band || "").split("-");
            const chKey = parts.length >= 2 ? `${parts[0]}-${parts[1]}` : null;
            const isFirstOfChapter = chKey ? chapters.find((c) => c.key === chKey)?.bands[0]?.id === b.id : false;
            const chapter = chKey ? chapters.find((c) => c.key === chKey) : null;
            return (
              <section
                key={b.id}
                id={`band-${b.id}`}
                aria-label={`بند ${b.band}`}
                className="rounded-2xl"
                style={{
                  transition: "opacity 0.25s ease, background 0.6s ease, box-shadow 0.6s ease",
                  background: flashId === b.id ? "var(--primary-soft)" : "transparent",
                  boxShadow: flashId === b.id ? "0 0 0 1.5px var(--primary)" : "none",
                  scrollMarginTop: "8px",
                }}
              >
                {isFirstOfChapter && chapter && !query.trim() ? (
                  <div id={`chapter-${chapter.key}`} className="mb-4 mt-7 scroll-mt-4 first:mt-0">
                    <div className="construction mb-3" />
                    <div className="flex items-baseline gap-2">
                      <span className="num text-[11px] font-extrabold tracking-[0.1em]" style={{ color: "var(--primary)" }}>
                        فصل {faNum(chapter.num)}
                      </span>
                      {cleanChapterTitle(chapter.title) && (
                        <h2 className="min-w-0 flex-1 truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                          {cleanChapterTitle(chapter.title)}
                        </h2>
                      )}
                    </div>
                  </div>
                ) : (
                  <div className="construction my-5" />
                )}
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="num inline-flex items-center rounded-md px-2 py-0.5 text-[11px] font-extrabold" style={{ background: studied ? "var(--success-soft)" : "var(--primary-soft)", color: studied ? "var(--success)" : "var(--primary)" }}>
                      بند {b.band}
                    </span>
                    {b.page ? (
                      <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                        ص {faNum(b.page)}
                      </span>
                    ) : null}
                  </div>
                  <button
                    onClick={() => {
                      // مبحث هم ثبت می‌شود — پایهٔ پیشرفت مبحثی کارت «مطالعه بندها» کتابخانه (V3.2.0)
                      toggleStudiedBand(b.id, mabhas);
                      if (!studied) setLastStudy({ mabhas, bandId: b.id, kind: "regulation", at: Date.now() });
                    }}
                    aria-pressed={studied}
                    aria-label={studied ? "حذف از مطالعه‌شده" : "علامت‌گذاری مطالعه‌شده"}
                    className="press flex h-9 w-9 shrink-0 items-center justify-center rounded-lg"
                    style={{
                      color: studied ? "var(--success)" : "var(--muted-foreground)",
                      background: studied ? "var(--success-soft)" : "transparent",
                    }}
                  >
                    {studied ? <CheckCircle2 size={19} /> : <CheckCheck size={19} />}
                  </button>
                </div>
                {b.title && (
                  <h3 className="mt-2.5 text-[14px] font-bold leading-7" style={{ color: "var(--foreground)" }}>
                    {b.title}
                  </h3>
                )}
                {b.text && (
                  <p className="reader-body mt-2" style={{ color: "var(--foreground)", opacity: studied ? 0.62 : 1 }}>
                    <BidiText text={b.text} />
                  </p>
                )}
              </section>
            );
          })}
          {bands.length === 0 && (
            <p className="py-10 text-center t-body-sm" style={{ color: "var(--muted-foreground)" }}>
              بندی با این عبارت پیدا نشد.
            </p>
          )}
        </div>
      </div>

      {/* فهرست sheet — grouped by real chapters (user spec) */}
      {chapterNav && (
        <div className="absolute inset-0 z-40 flex flex-col justify-end" role="dialog" aria-modal="true" aria-label="فهرست کتاب">
          <div className="fade-in absolute inset-0" style={{ background: "var(--scrim)" }} onClick={() => setChapterNav(false)} aria-hidden />
          <div className="sheet-up relative flex max-h-[75%] flex-col rounded-t-3xl border-t" style={{ background: "linear-gradient(var(--card), var(--card)), var(--background)", borderColor: "var(--border)" }}>
            <div className="flex items-center justify-between px-5 pb-2 pt-4">
              <h2 className="t-section">فهرست کتاب</h2>
              <button onClick={() => setChapterNav(false)} aria-label="بستن" className="press flex h-9 w-9 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
                <X size={18} />
              </button>
            </div>
            <p className="num px-5 t-caption" style={{ color: "var(--muted-foreground)" }}>
              {faNum(studiedInMabhas)} از {faNum(data.bands.length)} بند مطالعه‌شده · {faNum(chapters.length)} فصل
            </p>
            <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-4 py-3">
              {chapters.map((ch) => (
                <div key={ch.key} className="mb-2">
                  <button
                    onClick={() => jumpTo(`chapter-${ch.key}`)}
                    className="press flex min-h-[42px] w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-right"
                    style={{ background: "var(--surface)" }}
                    aria-label={`پرش به فصل ${faNum(ch.num)}`}
                  >
                    <span className="num text-[11px] font-extrabold" style={{ color: "var(--primary)" }}>
                      فصل {faNum(ch.num)}
                    </span>
                    <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>
                      {cleanChapterTitle(ch.title) ?? `${faNum(ch.bands.length)} بند`}
                    </span>
                    <ChevronLeft size={14} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                  </button>
                  <div className="mt-1 divide-y" style={{ borderColor: "var(--border)" }}>
                    {ch.bands.map((b) => {
                      const studied = studiedBands.includes(b.id);
                      return (
                        <button
                          key={b.id}
                          onClick={() => jumpTo(`band-${b.id}`)}
                          className="press flex min-h-[44px] w-full items-center gap-3 py-2 pl-2 pr-4 text-right"
                        >
                          <CheckBadge on={studied} />
                          <span className="num text-[12px] font-bold" style={{ color: "var(--foreground)" }}>
                            بند {b.band}
                          </span>
                          <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>
                            {b.title ?? b.text?.slice(0, 44) ?? ""}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))}
              {hasLesson && (
                <button
                  onClick={() => {
                    setChapterNav(false);
                    onOpenLesson();
                  }}
                  className="press mt-2 flex min-h-[48px] w-full items-center gap-2.5 rounded-xl px-3 py-2 text-right"
                  style={{ background: "var(--success-soft)" }}
                  aria-label="درسنامه آموزشی این مبحث"
                >
                  <GraduationCap size={16} style={{ color: "var(--success)" }} />
                  <span className="text-[13px] font-bold" style={{ color: "var(--success)" }}>
                    درسنامه آموزشی مبحث {faNum(mabhas)}
                  </span>
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function SearchIcon() {
  return (
    <svg viewBox="0 0 24 24" width={18} height={18} fill="none" aria-hidden>
      <circle cx="11" cy="11" r="7" stroke="currentColor" strokeWidth="1.9" />
      <path d="M20 20l-3.2-3.2" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" />
    </svg>
  );
}

/* ═══ Lesson Reader — real structured lesson JSON (§9) ═══ */
function LessonReader({ mabhas, onBack }: { mabhas: number; onBack: () => void }) {
  const [lesson, setLesson] = useState<{ mabhas: number; title: string; json: LessonJson | null } | null>(null);
  const [openTopic, setOpenTopic] = useState<string | null>(null);
  const { setLastStudy } = useMhy();

  useEffect(() => {
    api.lesson(mabhas)
      .then((j) => setLesson(j.lesson))
      .catch(() => setLesson(null));
    setLastStudy({ mabhas, bandId: null, kind: "lesson", at: Date.now() });
  }, [mabhas, setLastStudy]);

  if (!lesson) {
    return (
      <div className="flex min-h-0 flex-1 flex-col">
        <SubHeader title={`درسنامه مبحث ${faNum(mabhas)}`} onBack={onBack} />
        <div className="phone-scroll min-h-0 flex-1 overflow-y-auto">
          <EmptyState icon={GraduationCap} title="درسنامه موجود نیست" desc="درسنامه این مبحث در کتابخانه دستگاه یافت نشد." />
        </div>
      </div>
    );
  }
  const topics = lesson.json?.topics ?? [];
  return (
    <div className="flex min-h-0 flex-1 flex-col screen-in">
      <div className="flex items-center gap-1.5 border-b px-3 pb-2.5 pt-4" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
        </button>
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {lesson.title}
          </h1>
          <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
            {faNum(topics.length)} موضوع آموزشی
          </p>
        </div>
      </div>
      <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-4 py-3.5">
        <div className="mx-auto max-w-[560px]">
          {/* chapter opener — lesson as a chapter of a technical book (§23) */}
          <MabhasCover
            mabhas={mabhas}
            variant="banner"
            className="mb-5"
            title={lesson.title}
            meta={`${faNum(topics.length)} موضوع آموزشی · درسنامه جامع`}
          />
        </div>
        <div className="space-y-2.5">
          {topics.map((t) => {
            const open = openTopic === t.topic_id;
            return (
              <div key={t.topic_id} className="rounded-2xl border" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
                <button onClick={() => setOpenTopic(open ? null : t.topic_id)} className="press flex min-h-[52px] w-full items-center gap-2.5 p-3.5 text-right" aria-expanded={open}>
                  <span className="flex-1 text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                    {t.title}
                  </span>
                  <ChevronLeft size={16} style={{ color: "var(--muted-foreground)", transform: open ? "rotate(90deg)" : "none", transition: "transform 0.2s ease" }} />
                </button>
                {open && (
                  <div className="fade-in px-4 pb-4">
                    {t.content && <p className="reader-body" style={{ color: "var(--foreground)" }}>{t.content}</p>}
                    {t.key_points && t.key_points.length > 0 && (
                      <ul className="mt-2.5 space-y-1.5">
                        {t.key_points.map((k, i) => (
                          <li key={i} className="t-body-sm flex gap-2 leading-6" style={{ color: "var(--foreground)" }}>
                            <span style={{ color: "var(--primary)" }}>•</span>
                            {k}
                          </li>
                        ))}
                      </ul>
                    )}
                    {t.common_mistakes && t.common_mistakes.length > 0 && (
                      <div className="mt-3 rounded-xl p-3" style={{ background: "var(--danger-soft)" }}>
                        <p className="text-[11px] font-bold" style={{ color: "var(--danger)" }}>
                          اشتباهات رایج
                        </p>
                        <ul className="mt-1.5 space-y-1">
                          {t.common_mistakes.map((k, i) => (
                            <li key={i} className="text-[11px] leading-5" style={{ color: "var(--danger)" }}>
                              — {k}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {t.regulation_refs && t.regulation_refs.length > 0 && (
                      <p className="num t-caption mt-2.5" style={{ color: "var(--muted-foreground)" }}>
                        ارجاع مقررات:{" "}
                        {t.regulation_refs.map((r) => `مبحث ${faNum(r.mabhas)}${r.band ? ` بند ${r.band}` : ""}`).join(" · ")}
                      </p>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

/* ═══ Special Book Reader — E-series books with real chaptered content (فهرست + فصل + بند) ═══ */

/** chapter grouping for special books — their band codes are «chapter-band» (no mabhas prefix) */
function buildBookChapters(bands: MhyBand[]): BookChapter[] {
  const out: BookChapter[] = [];
  const byKey = new Map<string, BookChapter>();
  for (const b of bands) {
    const parts = (b.band || "").split("-");
    const key = parts[0] || "0";
    let ch = byKey.get(key);
    if (!ch) {
      ch = { key, num: key, title: null, bands: [] };
      byKey.set(key, ch);
      out.push(ch);
    }
    if (ch.title == null && b.title) ch.title = b.title;
    ch.bands.push(b);
  }
  out.sort((a, b) => (parseInt(a.num, 10) || 999) - (parseInt(b.num, 10) || 999));
  return out;
}

function SpecialBookReader({ book, onBack }: { book: (typeof SPECIAL_BOOKS)[number]; onBack: () => void }) {
  const [data, setData] = useState<{ bands: MhyBand[] } | null | "none">(null);
  const [query, setQuery] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [chapterNav, setChapterNav] = useState(false);
  const { studiedBands, toggleStudiedBand } = useMhy();

  useEffect(() => {
    api.specialBook(book.id)
      .then((j) => setData(j && j.bands.length ? j : "none"))
      .catch(() => setData("none"));
    // note: special books don't touch lastStudy — the «ادامه مطالعه» hero keeps
    // pointing at the last مبحث position, not at a shelf book
  }, [book.id]);

  const bands = data && data !== "none" ? data.bands : [];
  const chapters = useMemo(() => buildBookChapters(bands), [bands]);
  const filtered = useMemo(
    () => (query.trim() ? bands.filter((b) => (b.title ?? "").includes(query) || b.band.includes(query) || (b.text ?? "").includes(query)) : bands),
    [bands, query]
  );
  const orderedBands = useMemo(() => (query.trim() ? filtered : chapters.flatMap((c) => c.bands)), [chapters, filtered, query]);
  const studiedCount = useMemo(() => bands.filter((b) => studiedBands.includes(b.id)).length, [bands, studiedBands]);
  const pct = bands.length ? Math.round((studiedCount / bands.length) * 100) : 0;

  const jumpTo = (id: string) => {
    setChapterNav(false);
    const t = setTimeout(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
      clearTimeout(t);
    }, 60);
  };

  if (data === null) return <LoadingBlock label="بارگذاری کتاب…" />;

  if (data === "none") {
    return (
      <div className="flex min-h-0 flex-1 flex-col screen-in">
        <div className="flex items-center gap-1.5 border-b px-3 pb-2.5 pt-4" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
          <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
            <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
          </button>
          <div className="min-w-0 flex-1">
            <h1 className="truncate text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>{book.title}</h1>
            <p className="t-meta" style={{ color: "var(--muted-foreground)" }}>{book.meta ?? "کتاب تخصصی"}</p>
          </div>
        </div>
        <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-5 py-4">
          <div className="mx-auto max-w-[560px]">
            <BookCover book={book} variant="banner" title={book.title} meta={book.meta ?? undefined} />
            <p className="t-body mt-4 leading-8" style={{ color: "var(--foreground)" }}>{book.desc}</p>
            <div className="construction my-5" />
            <EmptyState
              icon={BookOpen}
              title="محتوای مطالعه این کتاب به‌زودی تکمیل می‌شود"
              desc="مثل مباحث مقررات ملی، متن این کتاب با فهرست، فصل‌ها و بندها به کتابخانه اضافه خواهد شد."
            />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col screen-in">
      {/* reader top bar — same anatomy as RegulationReader */}
      <div className="flex items-center gap-1.5 border-b px-3 pb-2.5 pt-4" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
        </button>
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>{book.title}</h1>
          <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
            {faNum(chapters.length)} فصل · {faNum(bands.length)} بند · ٪{faNum(pct)} مطالعه‌شده
          </p>
        </div>
        <button onClick={() => setChapterNav(true)} aria-label="فهرست کتاب" className="press flex h-10 w-10 items-center justify-center rounded-xl" style={{ color: "var(--primary)", background: "var(--primary-soft)" }}>
          <BookMarked size={18} />
        </button>
        <button onClick={() => setSearchOpen((v) => !v)} aria-label="جستجو در بندها" aria-expanded={searchOpen} className="press flex h-10 w-10 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          {searchOpen ? <X size={18} /> : <SearchIcon />}
        </button>
      </div>

      <div className="px-4 pt-2.5">
        <ProgressBar pct={pct} height={4} gradient />
      </div>
      {searchOpen && (
        <div className="fade-in px-4 pt-2.5">
          <SearchField value={query} onChange={setQuery} placeholder="جستجو در بندهای این کتاب…" ariaLabel="جستجو در بندهای کتاب" autoFocus />
        </div>
      )}

      <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-5 py-4">
        <div className="mx-auto max-w-[560px]">
          <BookCover book={book} variant="banner" title={book.title} meta={`${faNum(chapters.length)} فصل · ${faNum(bands.length)} بند`} />
          {!query.trim() && (
            <section aria-label="فهرست کتاب" className="mb-6 mt-5">
              <Eyebrow tone="accent">فهرست کتاب</Eyebrow>
              <div className="mt-2 divide-y rounded-2xl border" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
                {chapters.map((ch) => (
                  <button key={ch.key} onClick={() => jumpTo(`sband-${ch.bands[0]?.id}`)} className="press flex min-h-[48px] w-full items-center gap-3 px-3.5 py-2.5 text-right" aria-label={`پرش به فصل ${faNum(ch.num)}`}>
                    <span className="num flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[11px] font-extrabold" style={{ background: "var(--primary-soft)", color: "var(--primary)" }}>
                      {faNum(ch.num)}
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                        فصل {faNum(ch.num)}{cleanChapterTitle(ch.title) ? ` — ${cleanChapterTitle(ch.title)}` : ""}
                      </span>
                      <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>{faNum(ch.bands.length)} بند</span>
                    </span>
                    <ChevronLeft size={15} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                  </button>
                ))}
              </div>
            </section>
          )}

          {orderedBands.map((b) => {
            const studied = studiedBands.includes(b.id);
            const chKey = (b.band || "").split("-")[0];
            const chapter = chapters.find((c) => c.key === chKey);
            const isFirstOfChapter = chapter?.bands[0]?.id === b.id;
            return (
              <section key={b.id} id={`sband-${b.id}`} aria-label={`بند ${b.band}`}>
                {isFirstOfChapter && chapter && !query.trim() ? (
                  <div className="mb-4 mt-7 scroll-mt-4 first:mt-0">
                    <div className="construction mb-3" />
                    <div className="flex items-baseline gap-2">
                      <span className="num text-[11px] font-extrabold tracking-[0.1em]" style={{ color: "var(--primary)" }}>فصل {faNum(chapter.num)}</span>
                      {cleanChapterTitle(chapter.title) && (
                        <h2 className="min-w-0 flex-1 truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>{cleanChapterTitle(chapter.title)}</h2>
                      )}
                    </div>
                  </div>
                ) : (
                  <div className="construction my-5" />
                )}
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="num inline-flex items-center rounded-md px-2 py-0.5 text-[11px] font-extrabold" style={{ background: studied ? "var(--success-soft)" : "var(--primary-soft)", color: studied ? "var(--success)" : "var(--primary)" }}>
                      بند {faNum(b.band)}
                    </span>
                    {b.page ? (
                      <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>ص {faNum(b.page)}</span>
                    ) : null}
                  </div>
                  <button
                    onClick={() => toggleStudiedBand(b.id)}
                    aria-pressed={studied}
                    aria-label={studied ? "حذف از مطالعه‌شده" : "علامت‌گذاری مطالعه‌شده"}
                    className="press flex h-9 w-9 shrink-0 items-center justify-center rounded-lg"
                    style={{ color: studied ? "var(--success)" : "var(--muted-foreground)", background: studied ? "var(--success-soft)" : "transparent" }}
                  >
                    {studied ? <CheckCircle2 size={19} /> : <CheckCheck size={19} />}
                  </button>
                </div>
                {b.title && (
                  <h3 className="mt-2.5 text-[14px] font-bold leading-7" style={{ color: "var(--foreground)" }}>{b.title}</h3>
                )}
                {b.text && <p className="reader-body mt-2" style={{ color: "var(--foreground)", opacity: studied ? 0.62 : 1 }}>{b.text}</p>}
              </section>
            );
          })}
          {filtered.length === 0 && (
            <p className="py-10 text-center t-body-sm" style={{ color: "var(--muted-foreground)" }}>بندی با این عبارت پیدا نشد.</p>
          )}
        </div>
      </div>

      {/* فهرست sheet */}
      {chapterNav && (
        <div className="absolute inset-0 z-40 flex flex-col justify-end" role="dialog" aria-modal="true" aria-label="فهرست کتاب">
          <div className="fade-in absolute inset-0" style={{ background: "var(--scrim)" }} onClick={() => setChapterNav(false)} aria-hidden />
          <div className="sheet-up relative flex max-h-[75%] flex-col rounded-t-3xl border-t" style={{ background: "linear-gradient(var(--card), var(--card)), var(--background)", borderColor: "var(--border)" }}>
            <div className="flex items-center justify-between px-5 pb-2 pt-4">
              <h2 className="t-section">فهرست کتاب</h2>
              <button onClick={() => setChapterNav(false)} aria-label="بستن" className="press flex h-9 w-9 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
                <X size={18} />
              </button>
            </div>
            <p className="num px-5 t-caption" style={{ color: "var(--muted-foreground)" }}>
              {faNum(studiedCount)} از {faNum(bands.length)} بند مطالعه‌شده · {faNum(chapters.length)} فصل
            </p>
            <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-4 py-3">
              {chapters.map((ch) => (
                <div key={ch.key} className="mb-2">
                  <button onClick={() => jumpTo(`sband-${ch.bands[0]?.id}`)} className="press flex min-h-[42px] w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-right" style={{ background: "var(--surface)" }} aria-label={`پرش به فصل ${faNum(ch.num)}`}>
                    <span className="num text-[11px] font-extrabold" style={{ color: "var(--primary)" }}>فصل {faNum(ch.num)}</span>
                    <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>
                      {cleanChapterTitle(ch.title) ?? `${faNum(ch.bands.length)} بند`}
                    </span>
                    <ChevronLeft size={14} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                  </button>
                  <div className="mt-1 divide-y" style={{ borderColor: "var(--border)" }}>
                    {ch.bands.map((b) => {
                      const studied = studiedBands.includes(b.id);
                      return (
                        <button key={b.id} onClick={() => jumpTo(`sband-${b.id}`)} className="press flex min-h-[44px] w-full items-center gap-3 py-2 pl-2 pr-4 text-right">
                          <CheckBadge on={studied} />
                          <span className="num text-[12px] font-bold" style={{ color: "var(--foreground)" }}>بند {faNum(b.band)}</span>
                          <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>{b.title ?? b.text?.slice(0, 44) ?? ""}</span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
