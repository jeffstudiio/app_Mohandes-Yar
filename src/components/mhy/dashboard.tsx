"use client";

import { useMemo } from "react";
import type React from "react";
import type { Bootstrap } from "@/lib/mhy/server";
import { useMhy, mabhasTitle, mabhasEdition, competencyOfCode, DEFAULT_EXAM_1405 } from "@/lib/mhy/store";
import {
  faNum,
  mabhasMastery,
  readinessPct,
  todayPlan,
  type QLite,
} from "@/lib/mhy/engines";
import {
  SectionHeader,
  ExamCountdown,
  ProgressRing,
  TrendChart,
  WeekStrip,
  Eyebrow,
  DisciplineGlyph,
  BrandHex,
  Skeleton,
  MabhasCover,
  Sparkline,
} from "./ui";
import type { PoolItem } from "./shell";
import {
  Play,
  Target,
  TrendingUp,
  TrendingDown,
  ChevronLeft,
  Bell,
  Zap,
  Search,
  BookMarked,
  ClipboardList,
  Flame,
  FileWarning,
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

export default function Dashboard({
  bootstrap,
  pool,
  nav,
}: {
  bootstrap: Bootstrap | null;
  pool: (QLite & { major?: string })[];
  nav: Nav;
}) {
  const { profile, answers, mistakes, lastStudy, attempts, wrongCounts } = useMhy();

  const majorOf: MajorOf = useMemo(() => {
    const map = new Map<number, string>();
    for (const q of pool) map.set(q.id, (q as PoolItem).major ?? "");
    return (qid) => map.get(qid) ?? null;
  }, [pool]);

  const mastery = useMemo(() => mabhasMastery(answers, (qid) => pool.find((q) => q.id === qid)?.mabhas ?? null), [answers, pool]);
  const readiness = readinessPct(mastery);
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
  const accuracyAll = useMemo(() => {
    const vals = Object.values(answers).filter((a) => a.correct !== null);
    if (!vals.length) return null;
    return Math.round((vals.filter((a) => a.correct).length / vals.length) * 100);
  }, [answers]);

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

  // ── 7-day accuracy trend — real answer timestamps ──
  const trend = useMemo(() => {
    const DAY = 86400000;
    const now = Date.now();
    const buckets: { start: number; c: number; n: number }[] = [];
    for (let i = 6; i >= 0; i--) buckets.push({ start: now - (i + 1) * DAY, c: 0, n: 0 });
    for (const a of Object.values(answers)) {
      if (a.correct === null) continue;
      const age = now - a.at;
      if (age > 7 * DAY) continue;
      const bi = Math.min(6, Math.floor((7 * DAY - age) / DAY));
      buckets[bi].n++;
      if (a.correct) buckets[bi].c++;
    }
    const series = buckets.map((b) => (b.n >= 2 ? Math.round((b.c / b.n) * 100) : -1));
    const valid = series.filter((v) => v >= 0);
    const lastValid = [...series].reverse().find((v) => v >= 0) ?? null;
    // delta: last 3 days vs previous 4 (only when both sides have data)
    const recent = buckets.slice(4).reduce((s, b) => ({ c: s.c + b.c, n: s.n + b.n }), { c: 0, n: 0 });
    const prior = buckets.slice(0, 4).reduce((s, b) => ({ c: s.c + b.c, n: s.n + b.n }), { c: 0, n: 0 });
    let delta: number | null = null;
    if (recent.n >= 3 && prior.n >= 3) {
      const r = Math.round((recent.c / recent.n) * 100);
      const p = Math.round((prior.c / prior.n) * 100);
      delta = r - p;
    }
    return { series: valid.length >= 2 ? series.map((v) => (v < 0 ? lastValid ?? 0 : v)) : [], last: lastValid, delta };
  }, [answers]);

  // ── 7-day activity histogram — for the «تمرین‌ها» sparkline ──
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

  // ── week adherence — real study days from answer timestamps (Jalali via Intl) ──
  const week = useMemo(() => {
    const DAY = 86400000;
    const now = Date.now();
    const fmtDay = new Intl.DateTimeFormat("fa-IR", { day: "numeric" });
    // single-letter weekday labels — RTL week starts Saturday
    const wdShort = ["ی", "د", "س", "چ", "پ", "ج", "ش"]; // getDay(): 0=Sunday … 6=Saturday
    const done = new Array<boolean>(7).fill(false);
    for (const a of Object.values(answers)) {
      if (a.choice === null) continue;
      const age = now - a.at;
      if (age > 7 * DAY) continue;
      const bi = Math.min(6, Math.floor((7 * DAY - age) / DAY));
      done[bi] = true;
    }
    const out: { label: string; dateLabel: string; done: boolean }[] = [];
    for (let i = 6; i >= 0; i--) {
      const d = new Date(now - i * DAY);
      out.push({ label: wdShort[d.getDay()], dateLabel: fmtDay.format(d), done: done[6 - i] });
    }
    return out;
  }, [answers]);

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

  const hour = new Date().getHours();
  const greeting = hour < 5 ? "شب‌زنده‌داری" : hour < 12 ? "صبح بخیر" : hour < 17 ? "بعدازظهر بخیر" : "شب بخیر";
  const dateLabel = useMemo(() => new Intl.DateTimeFormat("fa-IR", { weekday: "long", day: "numeric", month: "long" }).format(new Date()), []);
  const doneDays = week.filter((d) => d.done).length;

  const trendMax = trend.series.length ? Math.max(...trend.series) : 0;
  const trendMaxIdx = trend.series.indexOf(trendMax);

  /* ── HERO — ادامهٔ مطالعه (نسخهٔ تأییدشده: حلقه + نوار + دکمهٔ براق) ── */
  const heroMabhas = lastStudy?.mabhas ?? 9;
  const heroMs = mastery[heroMabhas];
  const heroPct = heroMs ? heroMs.mastery : Math.round(readiness * 0.68);
  const mabhasMeta = bootstrap?.mabhasIndex.find((x) => x.mabhas === heroMabhas);

  return (
    <div className="phone-scroll flex-1 overflow-y-auto pb-6 screen-in">
      {/* ═══ app-head — header of the approved V2: logo tile + title/sub + bell + discipline badge ═══ */}
      <header className="flex items-center gap-3 px-4 pb-2 pt-4" aria-label="سربرگ مهندس‌یار">
        <span
          className="flex h-[38px] w-[38px] shrink-0 items-center justify-center rounded-[13px]"
          style={{
            color: "var(--primary)",
            background: "var(--surface)",
            border: "1px solid var(--border-strong)",
            boxShadow: "0 0 18px var(--glow1)",
            backdropFilter: "blur(12px)",
            WebkitBackdropFilter: "blur(12px)",
          }}
          aria-hidden
        >
          <BrandHex size={22} gid="bhx-home" />
        </span>
        <div className="min-w-0 flex-1">
          <b className="block text-[15.5px] font-extrabold leading-5" style={{ color: "var(--foreground)" }}>
            مهندس‌یار
          </b>
          <span className="block truncate text-[10.5px] leading-4" style={{ color: "var(--faint)" }}>
            {greeting}
            {profile.name ? `، ${profile.name}` : ""} · {dateLabel}
          </span>
        </div>
        <button
          onClick={() => nav.go("practice")}
          aria-label={trapQids.length ? `${faNum(trapQids.length)} سؤال دام‌دار برای مرور` : "اعلان‌ها — موردی نیست"}
          className="press relative flex h-[38px] w-[38px] shrink-0 items-center justify-center rounded-[13px]"
          style={{ background: "var(--surface)", border: "1px solid var(--border)", color: "var(--muted-foreground)" }}
        >
          <Bell size={17} strokeWidth={1.9} />
          {trapQids.length > 0 && (
            <span
              aria-hidden
              className="absolute left-2 top-2 h-[7px] w-[7px] rounded-full"
              style={{ background: "var(--rose)", boxShadow: "0 0 0 3px var(--card), 0 0 10px var(--rose)" }}
            />
          )}
        </button>
        <span
          className="flex h-[38px] w-[38px] shrink-0 items-center justify-center rounded-[13px]"
          title={profile.disciplineTitle ?? undefined}
          style={{ color: "var(--primary)", background: "var(--surface)", border: "1px solid var(--border)" }}
          aria-label={profile.disciplineTitle ?? "رشته"}
        >
          <DisciplineGlyph code={profile.disciplineGroup ?? ""} size={19} />
        </span>
      </header>

      <div className="px-4">
        {/* ═══ HERO card — همان کارت قهرمانِ نسخهٔ تأییدشده ═══ */}
        <section
          className="gcard mt-1.5 overflow-hidden p-4"
          style={{ borderRadius: "1.4rem" }}
          aria-label="ادامهٔ مطالعه"
        >
          <div className="flex items-center justify-between">
            <Eyebrow tone="accent">ادامهٔ مطالعه</Eyebrow>
            <span className="num t-meta" style={{ color: "var(--faint)" }}>
              مبحث {faNum(heroMabhas)} · {mabhasEdition(heroMabhas) ?? "مقررات ملی"}
            </span>
          </div>
          <div className="mt-2 flex items-center gap-4">
            <div className="min-w-0 flex-1">
              <b className="block text-[15.5px] font-extrabold leading-6" style={{ color: "var(--foreground)" }}>
                {mabhasTitle(heroMabhas)}
              </b>
              <p className="t-caption mt-1 leading-5" style={{ color: "var(--muted-foreground)" }}>
                {lastStudy ? (lastStudy.kind === "lesson" ? "درسنامهٔ جامع" : "متن بندهای مقررات") : "پیشنهاد برنامهٔ امروز"}
                {mabhasMeta ? ` · ${faNum(mabhasMeta.bands)} بند` : ""}
              </p>
            </div>
            <ProgressRing pct={heroPct} size={88} strokeWidth={9} label="تسلط" />
          </div>
          <div className="mt-3" aria-hidden>
            <div className="h-[7px] overflow-hidden rounded-full" style={{ background: "var(--muted)", border: "1px solid var(--border)" }}>
              <div
                className="barfill h-full rounded-full"
                style={{ width: `${heroPct}%`, background: "linear-gradient(270deg, var(--primary-strong), var(--primary))", boxShadow: "0 0 10px var(--glow1)" }}
              />
            </div>
            <div className="mt-1.5 flex items-center justify-between">
              <span className="num t-meta" style={{ color: "var(--primary)", fontWeight: 700 }}>
                ٪{faNum(heroPct)} تسلط
              </span>
              <span className="t-meta" style={{ color: "var(--faint)" }}>
                {heroMs ? `${faNum(heroMs.attempts)} تمرین ثبت‌شده` : "هنوز تمرینی ثبت نشده"}
              </span>
            </div>
          </div>
          <div className="mt-3 flex items-center justify-between gap-3">
            <button
              onClick={() => (lastStudy ? nav.resumeStudy() : nav.startMabhasStudy(heroMabhas))}
              className="btn-sheen press flex h-[42px] items-center justify-center gap-1.5 rounded-2xl px-5 text-[13.5px] font-bold"
              style={{ background: "var(--grad-hero)", color: "var(--primary-foreground)", boxShadow: "0 12px 28px var(--glow1), inset 0 1px 0 rgba(255,255,255,.35)" }}
              aria-label="ادامه مبحث"
            >
              ادامه مبحث
              <ChevronLeft size={16} />
            </button>
            <span className="t-meta" style={{ color: "var(--faint)" }}>
              {mabhasMeta?.questions ? `${faNum(mabhasMeta.questions)} سؤال واقعی` : "کتاب مباحث"}
            </span>
          </div>
        </section>

        {/* ═══ شمارش زندهٔ آزمون — خواستهٔ صریح کاربر، به سبک شیشه‌ای V2 ═══ */}
        <div className="mt-3">
          <ExamCountdown
            target={profile.targetExamDate ?? DEFAULT_EXAM_1405.at}
            title={profile.targetExamDate ? profile.targetExam ?? DEFAULT_EXAM_1405.title : DEFAULT_EXAM_1405.title}
          />
        </div>

        {/* ═══ quick actions — ردیف سه‌تاییِ نسخهٔ تأییدشده ═══ */}
        <div className="mt-3 grid grid-cols-3 gap-2" aria-label="اقدامات سریع">
          <button
            onClick={() => nav.startQuickExam(10)}
            className="btn-sheen press flex min-h-[64px] flex-col items-center justify-center gap-1 rounded-[18px] text-[11.5px] font-extrabold"
            style={{ background: "var(--grad-hero)", color: "var(--primary-foreground)", boxShadow: "0 12px 28px var(--glow1)" }}
            aria-label="آزمون سریع ۱۰ سؤالی"
          >
            <Zap size={19} strokeWidth={2.1} />
            آزمون سریع
          </button>
          <button
            onClick={nav.openSearch}
            className="press flex min-h-[64px] flex-col items-center justify-center gap-1 rounded-[18px] border text-[11.5px] font-bold"
            style={{ background: "var(--card)", borderColor: "var(--border)", color: "var(--foreground)" }}
            aria-label="جست‌وجو در قوانین"
          >
            <Search size={19} strokeWidth={1.9} style={{ color: "var(--primary)" }} />
            جست‌وجو در قوانین
          </button>
          <button
            onClick={nav.openRoadmap}
            className="press flex min-h-[64px] flex-col items-center justify-center gap-1 rounded-[18px] border text-[11.5px] font-bold"
            style={{ background: "var(--card)", borderColor: "var(--border)", color: "var(--foreground)" }}
            aria-label="کتاب مباحث"
          >
            <BookMarked size={19} strokeWidth={1.9} style={{ color: "var(--primary)" }} />
            کتاب مباحث
          </button>
        </div>

        {/* ═══ ۳ کارت آمار کوچک با اسپارک‌لاین زنده — امضای نسخهٔ تأییدشده ═══ */}
        <div className="mt-2 grid grid-cols-3 gap-2" aria-label="آمار هفته">
          {[
            { label: "دقت پاسخ", icon: Target, v: accuracyAll === null ? "—" : `٪${faNum(accuracyAll)}`, spark: trend.series.length >= 2 ? trend.series : dailyCounts },
            { label: "روز پیوسته", icon: Flame, v: faNum(streak), spark: week.map((d) => (d.done ? 100 : 8)) },
            { label: "تمرین‌ها", icon: ClipboardList, v: faNum(answeredCount), spark: dailyCounts },
          ].map(({ label, icon: Icon, v, spark }) => (
            <div
              key={label}
              className="gcard overflow-hidden p-2.5"
              style={{ borderRadius: "1rem" }}
              aria-label={label}
            >
              <span className="flex items-center gap-1 t-meta" style={{ color: "var(--faint)" }}>
                <Icon size={11} style={{ color: "var(--primary)" }} aria-hidden />
                {label}
              </span>
              <b className="num mt-1 block text-[19px] font-extrabold leading-6" style={{ color: "var(--foreground)" }}>
                {v}
              </b>
              <span className="mt-1 block" aria-hidden>
                <Sparkline data={spark} width={104} height={24} ariaLabel="" />
              </span>
            </div>
          ))}
        </div>

        {/* ═══ پیوستگی هفته ═══ */}
        <section className="mt-5" aria-label="پیوستگی مطالعه هفته">
          <div className="flex items-center justify-between">
            <Eyebrow>پیوستگی هفته</Eyebrow>
            <span className="t-meta num" style={{ color: doneDays >= 5 ? "var(--primary)" : "var(--muted-foreground)" }}>
              {faNum(doneDays)} روز از ۷ روز
            </span>
          </div>
          <div className="mt-2.5">
            <WeekStrip days={week} selected={6} />
          </div>
        </section>

        {/* ═══ برنامهٔ امروز — کارت شیشه‌ای با آیتم‌های واقعی ═══ */}
        <section
          className="gcard mt-5 p-4"
          style={{ borderRadius: "1.3rem" }}
          aria-label="برنامه امروز"
        >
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

        {/* ═══ روند عملکرد ═══ */}
        {trend.series.length >= 2 && (
          <section className="mt-6" aria-label="روند عملکرد">
            <Eyebrow>عملکرد هفته اخیر</Eyebrow>
            <div className="gcard mt-2 p-3.5" style={{ borderRadius: "1.2rem" }}>
              <TrendChart
                data={trend.series}
                ariaLabel="روند دقت هفته اخیر"
                callout={{ index: trendMaxIdx, label: `٪${faNum(trendMax)}` }}
              />
              <p className="t-body-sm mt-1.5" style={{ color: "var(--foreground)" }}>
                {trend.delta !== null ? (
                  <>
                    {trend.delta >= 0 ? "این هفته دقتت بهتر شده" : "دقت هفته اخیر کمی افت کرده"} —{" "}
                    <b className="num" style={{ color: trend.delta >= 0 ? "var(--primary)" : "var(--danger)" }}>
                      {trend.delta >= 0 ? "+" : "−"}
                      {faNum(Math.abs(trend.delta))}٪
                    </b>{" "}
                    نسبت به روزهای قبل.
                  </>
                ) : (
                  <>
                    دقت روزهای اخیر{" "}
                    <b className="num" style={{ color: "var(--primary)" }}>
                      ٪{faNum(trend.last ?? 0)}
                    </b>{" "}
                    است؛ با ادامه برنامه امروز، روند کامل رسم می‌شود.
                  </>
                )}
              </p>
            </div>
          </section>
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

        {/* ═══ پیشرفت صلاحیت‌ها ═══ */}
        {competencyRows.length > 0 && (
          <section className="mt-6" aria-label="پیشرفت صلاحیت‌ها">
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
