"use client";

import { useEffect, useMemo, useState } from "react";
import type React from "react";
import type { Bootstrap } from "@/lib/mhy/server";
import { useMhy, mabhasTitle, competencyOfCode, DEFAULT_EXAM_1405 } from "@/lib/mhy/store";
import { useExamRuntime } from "@/lib/mhy/exam-runtime";
import { faNum, mabhasMastery, todayPlan, type QLite } from "@/lib/mhy/engines";
import { SectionHeader, Eyebrow, ReshteAvatar, Skeleton, MabhasCover } from "./ui";
import type { PoolItem } from "./shell";
import {
  Play,
  ChevronLeft,
  BookOpen,
  PenLine,
  ClipboardList,
  Quote,
  RefreshCw,
  Newspaper,
  Flame,
  TrendingUp,
  TrendingDown,
  FileWarning,
  CalendarDays,
} from "lucide-react";

export type Nav = {
  go: (tab: "dashboard" | "study" | "practice" | "exam" | "shop" | "settings") => void;
  openSearch: () => void;
  startMabhasStudy: (m: number) => void;
  startMabhasPractice: (m: number) => void;
  startQuickExam: (n: number) => void;
  openOfficialExams: () => void;
  openComprehensive: () => void;
  openRoadmap: () => void;
  resumeStudy: () => void;
};

type MajorOf = (qid: number) => string | null;

/* جملات انگیزشی و مهندسی — محتوای محلی، چرخش روزانه + امکان دستی */
const QUOTES: string[] = [
  "پیشرفت، حاصل جمع تلاش‌های کوچکِ روزانه است — هر روز کمی بخوان.",
  "مهندس خوب مقررات را حفظ نمی‌کند؛ می‌فهمد.",
  "پیوستگی مهم‌تر از شدت است؛ یک سؤال در روز، یک گام به قبولی نزدیک‌تر.",
  "یادگیری بدون تمرین، نقشهٔ بدون اجراست.",
  "دقتِ مهندسی از مطالعهٔ منظم ساخته می‌شود، نه از شب‌امتحانی.",
  "ساختمان امن، نتیجهٔ تمرینِ امروزِ توست.",
  "آزمون، جای نمایش دانشی است که روزانه ساخته‌ای.",
  "نظم امروز، اعتبار فرداست.",
  "هر بند مقرراتی که امروز می‌خوانی، فردا امضای تو را قابل‌اعتمادتر می‌کند.",
  "موفقیت، ردیف‌شدنِ روزهای مطالعه است.",
];

export default function Dashboard({
  bootstrap,
  pool,
  nav,
}: {
  bootstrap: Bootstrap | null;
  pool: (QLite & { major?: string })[];
  nav: Nav;
}) {
  const { profile, answers, mistakes, lastStudy, wrongCounts } = useMhy();
  const examActive = useExamRuntime((s) => s.active);

  const majorOf: MajorOf = useMemo(() => {
    const map = new Map<number, string>();
    for (const q of pool) map.set(q.id, (q as PoolItem).major ?? "");
    return (qid) => map.get(qid) ?? null;
  }, [pool]);

  const mastery = useMemo(() => mabhasMastery(answers, (qid) => pool.find((q) => q.id === qid)?.mabhas ?? null), [answers, pool]);
  const plan = useMemo(() => todayPlan(mastery, mistakes, (m) => mabhasTitle(m), 20), [mastery, mistakes]);

  const ranked = Object.entries(mastery)
    .map(([m, v]) => ({ m: Number(m), ...v }))
    .filter((v) => v.attempts >= 3)
    .sort((a, b) => b.accPct - a.accPct);
  const strong = ranked[0];
  const weak = ranked[ranked.length - 1];

  const answeredCount = Object.values(answers).filter((a) => a.choice !== null).length;
  // سؤالات دام‌دار — بیش از یک‌بار پاسخ نادرست (شکاف ۶ بریف)
  const trapQids = useMemo(
    () => Object.entries(wrongCounts).filter(([, c]) => c >= 2).map(([q]) => Number(q)),
    [wrongCounts]
  );

  // ── per-competency progress — real accuracy + coverage from pool.major ──
  const competencyRows = useMemo(() => {
    const comps = profile.competencies ?? [];
    if (!comps.length) return [];
    const agg = new Map<string, { c: number; n: number }>();
    for (const [qidStr, a] of Object.entries(answers)) {
      if (a.correct === null) continue;
      const major = majorOf(Number(qidStr));
      if (!major) continue;
      const e = agg.get(major) ?? { c: 0, n: 0 };
      e.n++;
      if (a.correct) e.c++;
      agg.set(major, e);
    }
    return comps.map((code) => {
      const label = competencyOfCode(bootstrap?.disciplines, code);
      const a = agg.get(code);
      const acc = a && a.n ? Math.round((a.c / a.n) * 100) : null;
      const totalQ = bootstrap?.disciplineStats?.[code]?.total ?? 0;
      const coverage = a ? Math.min(100, Math.round((a.n / Math.max(totalQ, 1)) * 100)) : 0;
      return { code, label, acc, coverage, answered: a?.n ?? 0, totalQ };
    });
  }, [profile.competencies, answers, majorOf, bootstrap]);

  // ── 7-day activity histogram — real answer timestamps ──
  const dailyCounts = useMemo(() => {
    const DAY = 86400000;
    const now = Date.now();
    const buckets = new Array(7).fill(0);
    for (const a of Object.values(answers)) {
      if (a.choice === null) continue;
      const age = now - a.at;
      if (age > 7 * DAY) continue;
      buckets[Math.min(6, Math.floor((7 * DAY - age) / DAY))]++;
    }
    return buckets;
  }, [answers]);
  const dailyMax = Math.max(1, ...dailyCounts);
  const weekTotal = dailyCounts.reduce((s, v) => s + v, 0);

  // ── week labels — RTL week, oldest → today ──
  const week = useMemo(() => {
    const DAY = 86400000;
    const now = Date.now();
    // single-letter weekday labels — RTL week starts Saturday
    const wdShort = ["ی", "د", "س", "چ", "پ", "ج", "ش"]; // getDay(): 0=Sunday … 6=Saturday
    const out: { label: string; done: boolean }[] = [];
    for (let i = 6; i >= 0; i--) {
      const d = new Date(now - i * DAY);
      out.push({ label: wdShort[d.getDay()], done: dailyCounts[6 - i] > 0 });
    }
    return out;
  }, [dailyCounts]);

  // streak — consecutive active days ending today (today itself optional)
  const streak = useMemo(() => {
    const DAY = 86400000;
    const days = new Set<number>();
    for (const a of Object.values(answers)) if (a.choice !== null) days.add(Math.floor(a.at / DAY));
    const today = Math.floor(Date.now() / DAY);
    let s = 0;
    let d = days.has(today) ? today : today - 1;
    while (days.has(d)) {
      s++;
      d--;
    }
    return s;
  }, [answers]);

  const todayQs = plan.totalQuestions;
  const doneToday = Math.min(answeredCount, todayQs);

  const dateLabel = useMemo(() => new Intl.DateTimeFormat("fa-IR", { weekday: "long", day: "numeric", month: "long" }).format(new Date()), []);

  /* شمارش زنده تا آزمون — تیک هر ثانیه */
  const [nowTs, setNowTs] = useState<number | null>(null);
  useEffect(() => {
    setNowTs(Date.now());
    const t = setInterval(() => setNowTs(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);
  const targetTs = profile.targetExamDate ?? DEFAULT_EXAM_1405.at;
  const diff = Math.max(0, (nowTs ?? targetTs) - targetTs);
  const daysLeft = Math.floor(diff / 86400000);
  const hh = Math.floor((diff % 86400000) / 3600000);
  const mm = Math.floor((diff % 3600000) / 60000);
  const ss = Math.floor((diff % 60000) / 1000);
  const examTitle = profile.targetExam ?? DEFAULT_EXAM_1405.title;

  /* جملهٔ روز — چرخش روزانه + دکمهٔ بعدی */
  const [quoteIdx, setQuoteIdx] = useState(() => Math.floor(Date.now() / 86400000) % QUOTES.length);

  /* ادامهٔ تمرین — آخرین مبحثِ تمرین‌شده از واقعیِ پاسخ‌ها */
  const lastPracticeMabhas = useMemo(() => {
    let best: { at: number; m: number } | null = null;
    for (const [qidStr, a] of Object.entries(answers)) {
      if (a.choice === null) continue;
      const m = pool.find((q) => q.id === Number(qidStr))?.mabhas ?? null;
      if (m == null) continue;
      if (!best || a.at > best.at) best = { at: a.at, m };
    }
    return best?.m ?? null;
  }, [answers, pool]);

  const heroMabhas = lastStudy?.mabhas ?? 9;
  const mabhasMeta = bootstrap?.mabhasIndex.find((x) => x.mabhas === heroMabhas);

  const continueStudy = () => (lastStudy ? nav.resumeStudy() : nav.startMabhasStudy(heroMabhas));

  return (
    <div className="phone-scroll flex-1 overflow-y-auto pb-6 screen-in">
      {/* ═══ ① هدر اسکچ — دو کادر: نام و نام خانوادگی + تاریخ روز ═══ */}
      <header className="grid grid-cols-[1.55fr_1fr] gap-2 px-4 pb-1 pt-4" aria-label="نام و تاریخ">
        <div className="gcard flex items-center gap-2.5 p-2.5" style={{ borderRadius: "1.1rem" }} aria-label="نام کاربر">
          <ReshteAvatar code={profile.disciplineGroup ?? ""} size={40} radius={14} ring />
          <div className="min-w-0 flex-1">
            <span className="block text-[9.5px] leading-3.5" style={{ color: "var(--faint)" }}>نام و نام خانوادگی</span>
            <b className="block truncate text-[13.5px] font-extrabold leading-5" style={{ color: "var(--foreground)" }}>
              {profile.name?.trim() || "مهندس"}
            </b>
            <span className="block truncate text-[9.5px] leading-3.5" style={{ color: "var(--muted-foreground)" }}>
              {profile.disciplineTitle ?? "رشته ثبت نشده"}
            </span>
          </div>
        </div>
        <div className="gcard flex flex-col justify-center p-2.5" style={{ borderRadius: "1.1rem" }} aria-label="تاریخ روز">
          <span className="flex items-center gap-1 text-[9.5px] leading-3.5" style={{ color: "var(--faint)" }}>
            <CalendarDays size={10} aria-hidden /> تاریخ روز
          </span>
          <b className="num block text-[12px] font-extrabold leading-5" style={{ color: "var(--foreground)" }}>{dateLabel}</b>
          <span className="num block text-[9px] leading-3" style={{ color: "var(--faint)" }}>سال تحصیلی ۱۴۰۵</span>
        </div>
      </header>

      <div className="px-4">
        {/* ═══ ② جملات انگیزشی و مهندسی — نوار کامل ═══ */}
        <section
          className="gcard press mt-2 flex items-center gap-2.5 p-3"
          style={{ borderRadius: "1.1rem", background: "linear-gradient(270deg, var(--primary-soft), var(--card) 55%)" }}
          aria-label="جملات انگیزشی و مهندسی"
        >
          <span
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl"
            style={{ background: "var(--primary)", color: "var(--primary-foreground)", boxShadow: "0 0 14px var(--glow1)" }}
            aria-hidden
          >
            <Quote size={15} />
          </span>
          <p className="min-w-0 flex-1 text-[11.5px] font-bold leading-5" style={{ color: "var(--foreground)" }}>
            {QUOTES[quoteIdx % QUOTES.length]}
          </p>
          <button
            type="button"
            onClick={() => setQuoteIdx((i) => i + 1)}
            className="press flex h-8 w-8 shrink-0 items-center justify-center rounded-xl"
            style={{ background: "var(--surface)", border: "1px solid var(--border)", color: "var(--primary)" }}
            aria-label="جمله بعدی"
          >
            <RefreshCw size={13} />
          </button>
        </section>

        {/* ═══ ③ دو کارت کنارهم: شمارش آزمون + اخبار ═══ */}
        <div className="mt-2 grid grid-cols-2 gap-2">
          {/* مدت زمان مانده تا آزمون — زنده */}
          <button
            onClick={() => nav.go("settings")}
            className="gcard press flex flex-col justify-between p-3 text-right"
            style={{ borderRadius: "1.1rem", minHeight: 118 }}
            aria-label="مدت زمان مانده تا آزمون"
          >
            <span className="flex items-center gap-1 t-meta" style={{ color: "var(--faint)" }}>
              <Flame size={11} style={{ color: "var(--primary)" }} aria-hidden />
              مدت زمان مانده تا آزمون
            </span>
            <span className="flex items-baseline gap-1">
              <b className="num text-[27px] font-extrabold leading-8" style={{ color: "var(--primary)" }}>
                {nowTs === null ? "—" : faNum(daysLeft)}
              </b>
              <span className="text-[10.5px] font-bold" style={{ color: "var(--muted-foreground)" }}>روز</span>
            </span>
            <span className="flex items-center justify-between">
              <b className="num text-[11.5px] font-extrabold tabular-nums" style={{ color: "var(--foreground)" }}>
                {nowTs === null ? "در حال محاسبه…" : `${faNum(hh)}:${faNum(String(mm).padStart(2, "0"))}:${faNum(String(ss).padStart(2, "0"))}`}
              </b>
              <ChevronLeft size={13} style={{ color: "var(--faint)" }} aria-hidden />
            </span>
            <span className="truncate text-[9px]" style={{ color: "var(--faint)" }} title={examTitle}>{examTitle}</span>
          </button>

          {/* آخرین اخبار نظام مهندسی — واقعی از دادهٔ خود اپ */}
          <div className="gcard flex flex-col justify-between p-3" style={{ borderRadius: "1.1rem", minHeight: 118 }} aria-label="آخرین اخبار نظام مهندسی">
            <span className="flex items-center gap-1 t-meta" style={{ color: "var(--faint)" }}>
              <Newspaper size={11} style={{ color: "var(--primary)" }} aria-hidden />
              آخرین اخبار نظام مهندسی
            </span>
            <ul className="space-y-1">
              {bootstrap ? (
                <>
                  <li className="flex items-start gap-1.5 text-[10px] leading-4" style={{ color: "var(--foreground)" }}>
                    <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full" style={{ background: "var(--primary)" }} aria-hidden />
                    <span className="num">{faNum(bootstrap.stats.official)} سؤال رسمی با هویت جلسه در بانک است</span>
                  </li>
                  <li className="flex items-start gap-1.5 text-[10px] leading-4" style={{ color: "var(--foreground)" }}>
                    <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full" style={{ background: "var(--primary)" }} aria-hidden />
                    <span className="num">۲۳ مبحث · {faNum(bootstrap.stats.regulationBandTexts)} بند مقررات آمادهٔ مطالعه</span>
                  </li>
                </>
              ) : (
                <li className="text-[10px] leading-4" style={{ color: "var(--muted-foreground)" }}>در حال دریافت اطلاعیه‌ها…</li>
              )}
            </ul>
            <span className="text-[9px] leading-3.5" style={{ color: "var(--faint)" }}>
              اخبار رسمی سازمان نظام مهندسی به‌محض انتشار همین‌جا اطلاع‌رسانی می‌شود
            </span>
          </div>
        </div>

        {/* ═══ ④ فعالیت هفته — مقدار مطالعهٔ روزانه ═══ */}
        <section className="gcard mt-2 p-3.5" style={{ borderRadius: "1.2rem" }} aria-label="فعالیت هفته">
          <div className="flex items-center justify-between">
            <Eyebrow>فعالیت هفته</Eyebrow>
            <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
              {faNum(weekTotal)} تمرین در ۷ روز اخیر
            </span>
          </div>
          <div className="mt-3 flex items-end justify-between gap-1.5">
            {dailyCounts.map((c, i) => (
              <div key={i} className="flex min-w-0 flex-1 flex-col items-center gap-1" aria-label={`روز ${week[i]?.label}: ${faNum(c)} تمرین`}>
                <span className="num text-[9px] leading-3" style={{ color: c > 0 ? "var(--primary)" : "var(--faint)", fontWeight: c > 0 ? 700 : 400 }}>
                  {c > 0 ? faNum(c) : "–"}
                </span>
                <div
                  className="w-full rounded-t-md"
                  style={{
                    height: `${10 + (c / dailyMax) * 34}px`,
                    background: c > 0 ? "linear-gradient(180deg, var(--primary-strong), var(--primary))" : "var(--muted)",
                    boxShadow: c > 0 ? "0 0 8px var(--glow1)" : "none",
                    border: "1px solid var(--border)",
                    borderBottom: 0,
                    transition: "height 0.5s cubic-bezier(0.2,0.8,0.2,1)",
                  }}
                  aria-hidden
                />
                <span className="text-[9.5px] leading-3" style={{ color: week[i]?.done ? "var(--primary)" : "var(--faint)", fontWeight: week[i]?.done ? 700 : 400 }}>
                  {week[i]?.label}
                </span>
              </div>
            ))}
          </div>
          <div className="mt-2.5 flex items-center justify-between border-t pt-2" style={{ borderColor: "var(--border)" }}>
            <span className="flex items-center gap-1 t-caption" style={{ color: "var(--muted-foreground)" }}>
              <Flame size={12} style={{ color: "var(--warning)" }} aria-hidden />
              روز پیوسته: <b className="num" style={{ color: "var(--foreground)" }}>{faNum(streak)}</b>
            </span>
            <span className="t-caption" style={{ color: "var(--muted-foreground)" }}>
              هفتهٔ جاری
            </span>
          </div>
        </section>

        {/* ═══ ⑤ سه دکمهٔ ادامه: مطالعه / تمرین / آزمون ═══ */}
        <div className="mt-3 grid grid-cols-3 gap-2" aria-label="ادامه فعالیت‌ها">
          <button
            onClick={continueStudy}
            className="btn-sheen press flex min-h-[78px] flex-col items-center justify-center gap-1 rounded-[20px] px-1 text-[11.5px] font-extrabold"
            style={{ background: "var(--grad-hero)", color: "var(--primary-foreground)", boxShadow: "0 12px 28px var(--glow1)" }}
            aria-label={`ادامه مطالعه${lastStudy ? ` مبحث ${faNum(lastStudy.mabhas)}` : ""}`}
          >
            <BookOpen size={20} strokeWidth={2.1} aria-hidden />
            ادامه مطالعه
            <span className="num text-[9px] font-bold opacity-80">
              {lastStudy ? `مبحث ${faNum(lastStudy.mabhas)}` : "از مبحث ۹"}
            </span>
          </button>
          <button
            onClick={() => (lastPracticeMabhas != null ? nav.startMabhasPractice(lastPracticeMabhas) : nav.go("practice"))}
            className="press flex min-h-[78px] flex-col items-center justify-center gap-1 rounded-[20px] border px-1 text-[11.5px] font-extrabold"
            style={{ background: "var(--card)", borderColor: "var(--border)", color: "var(--foreground)" }}
            aria-label={`ادامه تمرین${lastPracticeMabhas != null ? ` مبحث ${faNum(lastPracticeMabhas)}` : ""}`}
          >
            <PenLine size={20} strokeWidth={2} style={{ color: "var(--primary)" }} aria-hidden />
            ادامه تمرین
            <span className="num truncate text-[9px] font-bold" style={{ color: "var(--faint)" }}>
              {lastPracticeMabhas != null ? `آخرین: مبحث ${faNum(lastPracticeMabhas)}` : "شروع تمرین"}
            </span>
          </button>
          <button
            onClick={() => nav.go("exam")}
            className="press relative flex min-h-[78px] flex-col items-center justify-center gap-1 rounded-[20px] border px-1 text-[11.5px] font-extrabold"
            style={{
              background: examActive ? "var(--warning-soft)" : "var(--card)",
              borderColor: examActive ? "var(--warning)" : "var(--border)",
              color: "var(--foreground)",
            }}
            aria-label={examActive ? "ادامه آزمون ناتمام" : "ادامه آزمون"}
          >
            <ClipboardList size={20} strokeWidth={2} style={{ color: examActive ? "var(--warning)" : "var(--primary)" }} aria-hidden />
            ادامه آزمون
            <span className="truncate text-[9px] font-bold" style={{ color: examActive ? "var(--warning)" : "var(--faint)" }}>
              {examActive ? "آزمون ناتمام داری" : "آزمون سریع"}
            </span>
            {examActive && <span aria-hidden className="absolute left-2.5 top-2.5 h-[7px] w-[7px] rounded-full" style={{ background: "var(--warning)", boxShadow: "0 0 0 3px var(--card)" }} />}
          </button>
        </div>

        {/* ═══ ⑥ مقدار پیشرفت در صلاحیت‌ها ═══ */}
        {competencyRows.length > 0 && (
          <section className="mt-4" aria-label="مقدار پیشرفت در صلاحیت‌ها">
            <Eyebrow>پیشرفت صلاحیت‌ها</Eyebrow>
            <div className="gcard mt-2 divide-y p-4" style={{ borderRadius: "1.2rem", borderColor: "var(--border)" }}>
              {competencyRows.map((r) => (
                <div key={r.code} className="py-3 first:pt-0 last:pb-0">
                  <div className="mb-2 flex items-center justify-between gap-2">
                    <p className="truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                      {r.label}
                    </p>
                    <span className="num t-caption shrink-0" style={{ color: r.acc !== null && r.acc >= 60 ? "var(--primary)" : "var(--muted-foreground)" }}>
                      {r.acc === null ? `${faNum(r.answered)}/${faNum(r.totalQ)}` : `دقت ٪${faNum(r.acc)}`}
                    </span>
                  </div>
                  <div className="h-1.5 overflow-hidden rounded-full" style={{ background: "var(--muted)" }}>
                    <div
                      className="h-full rounded-full"
                      style={{
                        width: `${r.coverage}%`,
                        background: "linear-gradient(270deg, var(--primary-strong), var(--primary))",
                        transition: "width 0.6s cubic-bezier(0.2,0.8,0.2,1)",
                      }}
                    />
                  </div>
                  <p className="t-meta mt-1.5" style={{ color: "var(--muted-foreground)" }}>
                    پوشش {faNum(r.coverage)}٪ از {faNum(r.totalQ)} سؤال این صلاحیت
                  </p>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* ═══ برنامهٔ امروز — کارت شیشه‌ای با آیتم‌های واقعی ═══ */}
        <section className="gcard mt-5 p-4" style={{ borderRadius: "1.3rem" }} aria-label="برنامه امروز">
          <div className="flex items-center gap-3">
            <span
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl"
              style={{ background: "var(--primary-soft)", color: "var(--primary)", boxShadow: "0 0 14px var(--glow1)" }}
              aria-hidden
            >
              <Flame size={17} />
            </span>
            <div className="min-w-0 flex-1">
              <b className="block text-[13.5px] font-extrabold" style={{ color: "var(--foreground)" }}>
                {doneToday >= todayQs ? "برنامهٔ امروز کامل شد" : "برنامهٔ امروز آماده است"}
              </b>
              <p className="num t-meta mt-0.5" style={{ color: "var(--muted-foreground)" }}>
                {faNum(todayQs)} سؤال هدف · {plan.items.length} گام
              </p>
            </div>
            <button
              onClick={() => {
                const first = plan.items[0];
                if (!first) return;
                if (first.kind === "study" && first.mabhas != null) nav.startMabhasStudy(first.mabhas);
                else if (first.kind === "practice") nav.startMabhasPractice(first.mabhas ?? 0);
                else if (first.kind === "review") nav.go("practice");
                else nav.go("exam");
              }}
              className="press shrink-0 rounded-full px-3.5 py-2 text-[11px] font-extrabold"
              style={{ background: "var(--primary-soft)", color: "var(--primary)", border: "1px solid var(--primary)" }}
              aria-label="شروع برنامه امروز"
            >
              شروع کن
            </button>
          </div>
          <div className="mt-1 divide-y" style={{ borderColor: "var(--border)" }}>
            {plan.items.map((it, i) => (
              <button
                key={i}
                onClick={() =>
                  it.kind === "study" && it.mabhas != null
                    ? nav.startMabhasStudy(it.mabhas)
                    : it.kind === "practice"
                      ? nav.startMabhasPractice(it.mabhas ?? 0)
                      : it.kind === "review"
                        ? nav.go("practice")
                        : nav.go("exam")
                }
                className="press flex min-h-[50px] w-full items-center gap-2.5 py-2.5 text-right"
              >
                <span
                  className="num flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-[10px] font-bold"
                  style={{
                    background: it.kind === "review" ? "var(--warning-soft)" : it.kind === "study" ? "var(--primary-soft)" : "var(--muted)",
                    color: it.kind === "review" ? "var(--warning)" : it.kind === "study" ? "var(--primary)" : "var(--muted-foreground)",
                  }}
                >
                  {faNum(i + 1)}
                </span>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                    {it.label}
                    {it.count ? ` · ${faNum(it.count)} سؤال` : ""}
                  </p>
                  <p className="t-meta truncate" style={{ color: "var(--muted-foreground)" }}>
                    {it.detail}
                  </p>
                </div>
                <ChevronLeft size={15} style={{ color: "var(--muted-foreground)" }} />
              </button>
            ))}
          </div>
        </section>

        {/* ═══ در حال خواندن — جلد واقعی مبحث ═══ */}
        <SectionHeader title="در حال خواندن" action="کتاب مباحث" onAction={nav.openRoadmap} />
        {lastStudy ? (
          <MabhasCover
            mabhas={lastStudy.mabhas}
            variant="hero"
            className="mt-1"
            onClick={nav.resumeStudy}
            ariaLabel={`ادامه مطالعه مبحث ${faNum(lastStudy.mabhas)} — ${mabhasTitle(lastStudy.mabhas)}`}
            badge={
              <span
                className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[10px] font-extrabold"
                style={{ background: "var(--primary)", color: "var(--primary-foreground)" }}
              >
                <Play size={11} />
                ادامه مطالعه
              </span>
            }
            title={mabhasTitle(lastStudy.mabhas)}
            meta={
              <>
                {lastStudy.kind === "lesson" ? "درسنامه جامع" : "متن بندها"}
                {" · مبحث "}
                {faNum(lastStudy.mabhas)}
                {mastery[lastStudy.mabhas] ? ` · ٪${faNum(mastery[lastStudy.mabhas].mastery)} تسلط` : ""}
              </>
            }
            progress={mastery[lastStudy.mabhas]?.mastery ?? null}
          />
        ) : (
          <MabhasCover
            mabhas={heroMabhas}
            variant="hero"
            className="mt-1"
            onClick={() => nav.startMabhasStudy(heroMabhas)}
            ariaLabel="شروع مطالعه مقررات"
            badge={
              <span
                className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[10px] font-extrabold"
                style={{ background: "rgba(255,255,255,0.9)", color: "#10141b" }}
              >
                <Play size={11} />
                شروع مطالعه
              </span>
            }
            title={mabhasTitle(heroMabhas)}
            meta={
              <>
                متن بندها · {faNum(mabhasMeta?.questions ?? 0)} سؤال واقعی
              </>
            }
          />
        )}

        {/* ═══ سؤالات دام‌دار ═══ */}
        {trapQids.length > 0 && (
          <section className="mt-5" aria-label="سؤالات دام‌دار">
            <button
              onClick={() => nav.go("practice")}
              className="gcard press flex w-full items-center gap-3 p-3.5 text-right"
              style={{ borderRadius: "1.2rem" }}
              aria-label="مرور سؤالات دام‌دار"
            >
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl" style={{ background: "var(--warning-soft)", color: "var(--warning)" }}>
                <FileWarning size={18} />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block text-[13px] font-extrabold" style={{ color: "var(--foreground)" }}>سؤالات دام‌دار</span>
                <span className="num t-caption" style={{ color: "var(--muted-foreground)" }}>
                  {faNum(trapQids.length)} سؤال بیش از یک‌بار پاسخ نادرست — برای تمرین دوباره بزنید
                </span>
              </span>
              <ChevronLeft size={16} style={{ color: "var(--muted-foreground)" }} />
            </button>
          </section>
        )}

        {/* ═══ قله‌ها و نقطهٔ ضعف — قوی‌ترین/ضعیف‌ترین مبحث ═══ */}
        {(strong || weak) && (
          <section className="mt-6 grid grid-cols-2 gap-2" aria-label="نقاط قوت و ضعف">
            {[
              strong ? { icon: TrendingUp, label: "قوی‌ترین", t: mabhasTitle(strong.m), v: `٪${faNum(strong.accPct)}`, c: "var(--primary)" } : null,
              weak && weak.m !== strong?.m ? { icon: TrendingDown, label: "نیازمند تمرین", t: mabhasTitle(weak.m), v: `٪${faNum(weak.accPct)}`, c: "var(--danger)" } : null,
            ]
              .filter(Boolean)
              .map((x) => {
                const it = x as { icon: React.ElementType; label: string; t: string; v: string; c: string };
                const Icon = it.icon;
                return (
                  <div key={it.label} className="gcard p-3" style={{ borderRadius: "1rem" }}>
                    <span className="flex items-center gap-1 t-meta" style={{ color: "var(--faint)" }}>
                      <Icon size={12} style={{ color: it.c }} aria-hidden />
                      {it.label}
                    </span>
                    <b className="mt-1.5 block truncate text-[12px] font-extrabold" style={{ color: "var(--foreground)" }} title={it.t}>
                      {it.t}
                    </b>
                    <span className="num t-meta mt-0.5 block" style={{ color: it.c }}>
                      {it.v} دقت
                    </span>
                  </div>
                );
              })}
          </section>
        )}

        {/* footer — library trust line */}
        <div className="construction mt-6" />
        <p className="t-meta mt-3 flex items-center justify-center gap-1.5" style={{ color: "var(--muted-foreground)" }}>
          کتابخانه: {bootstrap ? `${faNum(bootstrap.stats.questions)} سؤال · ${faNum(bootstrap.stats.official)} رسمی · ${faNum(bootstrap.stats.lessons)} درسنامه` : "در حال بارگذاری…"}
        </p>
        {!bootstrap && (
          <div className="mt-3 space-y-2">
            <Skeleton h={64} />
            <Skeleton h={120} />
          </div>
        )}
      </div>
    </div>
  );
}
