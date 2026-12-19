"use client";

import { useMemo, useState } from "react";
import type React from "react";
import { useMhy } from "@/lib/mhy/store";
import { faNum } from "@/lib/mhy/engines";
import { BottomSheet } from "./ui";
import { BookOpen, PenLine, Flame, CalendarRange, Info } from "lucide-react";

// ─── شیت «فعالیت مطالعه و تمرین» — درخواست کاربر (V3.1) ───
// با لمس کارت «فعالیت هفته» داشبورد باز می‌شود؛ دو نمودار موجی (سینوسی/کسینوسی) از
// دادهٔ واقعی همین دستگاه: تمرین = پاسخ‌های سؤال‌ها، مطالعه = نشست‌های studyLog.
// تب «هفته»: نمودار + ردیف همهٔ ۷ روز · تب «ماه»: نمودار ۳۰ روزه + جمع ماه.

const DAY = 86400000;
const WD_LETTER = ["ی", "د", "س", "چ", "پ", "ج", "ش"]; // getDay(): 0=Sunday … 6=Saturday

/* مسیر موجی با درون‌یابی سینوسی/کسینوسی — بین هر دو نقطهٔ داده، y با (1−cosπt)/2 نرم می‌شود
   تا منحنی حالت موج (sinusoidal) داشته باشد، نه شکستگی خطی */
function wavePath(vals: number[], max: number, W: number, H: number, pad: number, xOf: (i: number) => number): string {
  const yOf = (v: number) => H - pad - (v / max) * (H - pad * 2 - 6);
  const n = vals.length;
  let d = `M ${xOf(0).toFixed(1)} ${yOf(vals[0]).toFixed(1)}`;
  for (let i = 1; i < n; i++) {
    const x0 = xOf(i - 1);
    const x1 = xOf(i);
    const y0 = yOf(vals[i - 1]);
    const y1 = yOf(vals[i]);
    const K = 14; // نمونه به‌ازای هر پاره‌خط → موج نرم کسینوسی
    for (let k = 1; k <= K; k++) {
      const t = k / K;
      const ease = (1 - Math.cos(Math.PI * t)) / 2;
      d += ` L ${(x0 + (x1 - x0) * t).toFixed(1)} ${(y0 + (y1 - y0) * ease).toFixed(1)}`;
    }
  }
  return d;
}

type Series = { key: string; values: number[]; color: string; label: string };

function WaveChart({ series, n, xLabels, height = 118 }: { series: Series[]; n: number; xLabels: string[]; height?: number }) {
  const W = 320;
  const H = height;
  const pad = 12;
  const yOf = (v: number, max: number) => H - pad - (v / max) * (H - pad * 2 - 6);
  // RTL — قدیمی‌ترین روز سمت راست، امروز سمت چپ (هم‌راستا با میله‌های داشبورد)
  const xOf = (i: number) => W - 6 - (i / (n - 1)) * (W - 12);
  return (
    <div>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="نمودار موجی فعالیت مطالعه و تمرین">
        <defs>
          {series.map((s) => (
            <linearGradient key={s.key} id={`wg-${s.key}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={s.color} stopOpacity="0.32" />
              <stop offset="100%" stopColor={s.color} stopOpacity="0.02" />
            </linearGradient>
          ))}
        </defs>
        {[1 / 3, 2 / 3].map((f) => (
          <line
            key={f}
            x1="4"
            x2={W - 4}
            y1={pad + (H - pad * 2 - 6) * (1 - f)}
            y2={pad + (H - pad * 2 - 6) * (1 - f)}
            stroke="var(--border)"
            strokeDasharray="3 6"
            strokeWidth="0.8"
          />
        ))}
        {series.map((s) => {
          const max = Math.max(1, ...s.values);
          const d = wavePath(s.values, max, W, H, pad, xOf);
          const area = `${d} L ${xOf(n - 1).toFixed(1)} ${H - pad} L ${xOf(0).toFixed(1)} ${H - pad} Z`;
          return (
            <g key={s.key}>
              <path d={area} fill={`url(#wg-${s.key})`} />
              <path d={d} fill="none" stroke={s.color} strokeWidth="2.2" strokeLinecap="round" />
              {s.values.map((v, i) => (
                <circle
                  key={i}
                  cx={xOf(i).toFixed(1)}
                  cy={yOf(v, max).toFixed(1)}
                  r={v > 0 ? 3 : 2}
                  fill={v > 0 ? s.color : "var(--card)"}
                  stroke={s.color}
                  strokeWidth="1.2"
                />
              ))}
            </g>
          );
        })}
      </svg>
      <div className="mt-0.5 flex justify-between px-0.5">
        {xLabels.map((l, i) => (
          <span key={i} className="num text-[8.5px] leading-3" style={{ color: "var(--faint)" }}>{l}</span>
        ))}
      </div>
    </div>
  );
}

function Chip({ icon: Icon, label, value, accent }: { icon: React.ElementType; label: string; value: string; accent?: string }) {
  return (
    <div className="gcard flex items-center gap-2.5 p-3" style={{ borderRadius: "1rem" }}>
      <span
        className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl"
        style={{ background: "var(--primary-soft)", color: accent ?? "var(--primary)" }}
        aria-hidden
      >
        <Icon size={15} />
      </span>
      <span className="min-w-0">
        <b className="num block text-[15px] font-extrabold leading-5" style={{ color: "var(--foreground)" }}>{value}</b>
        <span className="block truncate text-[9.5px] leading-3.5" style={{ color: "var(--muted-foreground)" }}>{label}</span>
      </span>
    </div>
  );
}

export function WeeklyActivitySheet({ onClose }: { onClose: () => void }) {
  const { answers, studyLog } = useMhy();
  const [tab, setTab] = useState<"week" | "month">("week");

  // ── دادهٔ واقعی: تمرین هر روز (پاسخ سؤال) و نشست مطالعه هر روز (studyLog) — ۳۰ باکت، ایندکس ۲۹ = امروز ──
  const { practice30, study30 } = useMemo(() => {
    const p = new Array(30).fill(0);
    const s = new Array(30).fill(0);
    const now0 = Date.now();
    for (const a of Object.values(answers)) {
      if (a.choice === null) continue;
      const i = 29 - Math.floor((now0 - a.at) / DAY);
      if (i >= 0 && i < 30) p[i]++;
    }
    for (const t of studyLog) {
      const i = 29 - Math.floor((now0 - t) / DAY);
      if (i >= 0 && i < 30) s[i]++;
    }
    return { practice30: p, study30: s };
  }, [answers, studyLog]);

  // دقت و پیوستگی — از پاسخ‌های واقعی ۳۰ روز اخیر
  const { correct, attempted, streak } = useMemo(() => {
    let c = 0;
    let t = 0;
    const days = new Set<number>();
    const now0 = Date.now();
    for (const a of Object.values(answers)) {
      if (a.choice === null) continue;
      if (now0 - a.at > 30 * DAY) continue;
      days.add(Math.floor(a.at / DAY));
      if (a.correct !== null) {
        t++;
        if (a.correct) c++;
      }
    }
    const today = Math.floor(Date.now() / DAY);
    let s = 0;
    let d = days.has(today) ? today : today - 1;
    while (days.has(d)) {
      s++;
      d--;
    }
    return { correct: c, attempted: t, streak: s };
  }, [answers]);

  // متادیتای ۳۰ روز (قدیمی → امروز) — برچسب کامل روز هفته + روز/ماه
  const daysMeta = useMemo(() => {
    const now0 = new Date();
    const out: { letter: string; weekday: string; dm: string; isToday: boolean }[] = [];
    for (let i = 29; i >= 0; i--) {
      const d = new Date(now0.getTime() - i * DAY);
      out.push({
        letter: WD_LETTER[d.getDay()],
        weekday: new Intl.DateTimeFormat("fa-IR", { weekday: "long" }).format(d),
        dm: new Intl.DateTimeFormat("fa-IR", { day: "numeric", month: "long" }).format(d),
        isToday: i === 0,
      });
    }
    return out;
  }, []);

  const weekP = practice30.slice(23);
  const weekS = study30.slice(23);
  const weekMeta = daysMeta.slice(23);
  const weekPractice = weekP.reduce((x, y) => x + y, 0);
  const weekStudy = weekS.reduce((x, y) => x + y, 0);
  const monthPractice = practice30.reduce((x, y) => x + y, 0);
  const monthStudy = study30.reduce((x, y) => x + y, 0);
  const activeDays = practice30.filter((v, i) => v + study30[i] > 0).length;
  const bestIdx = monthPractice === 0 ? -1 : practice30.indexOf(Math.max(...practice30));
  const accPct = attempted ? Math.round((correct / attempted) * 100) : null;
  const isEmpty = monthPractice === 0 && monthStudy === 0;

  const series = [
    { key: "practice", values: tab === "week" ? weekP : practice30, color: "var(--primary)", label: "تمرین" },
    { key: "study", values: tab === "week" ? weekS : study30, color: "var(--copper)", label: "مطالعه" },
  ];
  const xLabels = tab === "week" ? weekMeta.map((d) => d.letter) : daysMeta.filter((_, i) => i % 7 === 6).map((d) => (d.isToday ? "امروز" : d.dm));

  return (
    <BottomSheet open onClose={onClose} title="فعالیت مطالعه و تمرین" ariaLabel="گزارش کامل فعالیت هفته و ماه">
      {/* تب هفته / ماه */}
      <div className="grid grid-cols-2 gap-1 rounded-2xl p-1" style={{ background: "var(--muted)" }} role="tablist" aria-label="بازهٔ فعالیت">
        {(
          [
            ["week", "هفته"],
            ["month", "ماه"],
          ] as const
        ).map(([k, l]) => (
          <button
            key={k}
            type="button"
            role="tab"
            aria-selected={tab === k}
            onClick={() => setTab(k)}
            className="press rounded-xl py-2 text-[12px] font-extrabold"
            style={
              tab === k
                ? { background: "var(--card)", color: "var(--foreground)", boxShadow: "0 4px 14px -6px rgba(0,0,0,0.25)" }
                : { color: "var(--muted-foreground)" }
            }
          >
            {l}
          </button>
        ))}
      </div>

      {/* چیپ‌های خلاصه */}
      <div className="mt-3 grid grid-cols-2 gap-2">
        {tab === "week" ? (
          <>
            <Chip icon={PenLine} label="تمرین در ۷ روز اخیر" value={faNum(weekPractice)} />
            <Chip icon={BookOpen} label="نشست مطالعه در هفته" value={faNum(weekStudy)} />
            <Chip icon={Flame} label="روز پیوسته" value={faNum(streak)} accent="var(--warning)" />
            <Chip icon={PenLine} label="دقت پاسخ‌های هفته" value={accPct === null ? "—" : `٪${faNum(accPct)}`} />
          </>
        ) : (
          <>
            <Chip icon={PenLine} label="تمرین در ۳۰ روز اخیر" value={faNum(monthPractice)} />
            <Chip icon={BookOpen} label="نشست مطالعه در ماه" value={faNum(monthStudy)} />
            <Chip icon={CalendarRange} label="روزهای فعال ماه" value={faNum(activeDays)} />
            <Chip icon={Flame} label="روز پیوسته" value={faNum(streak)} accent="var(--warning)" />
          </>
        )}
      </div>

      {/* نمودار موجی سینوسی/کسینوسی */}
      <div className="gcard mt-3 p-3" style={{ borderRadius: "1.1rem" }}>
        <div className="mb-1 flex items-center justify-between">
          <p className="t-meta" style={{ color: "var(--muted-foreground)" }}>
            {tab === "week" ? "روند ۷ روز اخیر" : "روند ۳۰ روز اخیر"}
          </p>
          <span className="flex items-center gap-3">
            {series.map((s) => (
              <span key={s.key} className="flex items-center gap-1 text-[9.5px] font-bold" style={{ color: "var(--muted-foreground)" }}>
                <span className="h-2 w-2 rounded-full" style={{ background: s.color, boxShadow: `0 0 6px ${s.color}` }} aria-hidden />
                {s.label}
              </span>
            ))}
          </span>
        </div>
        <WaveChart series={series} n={tab === "week" ? 7 : 30} xLabels={xLabels} />
      </div>

      {isEmpty && (
        <p className="t-meta mt-2.5 flex items-center gap-1.5" style={{ color: "var(--muted-foreground)" }}>
          <Info size={13} style={{ color: "var(--primary)" }} aria-hidden />
          هنوز فعالیتی ثبت نشده — با مطالعه و تمرین، نمودارها زنده می‌شوند.
        </p>
      )}

      {/* هفته: ردیف همهٔ ۷ روز — درخواست صریح کاربر */}
      {tab === "week" && (
        <div className="gcard mt-3 divide-y p-1" style={{ borderRadius: "1.1rem", borderColor: "var(--border)" }} aria-label="فعالیت هر روز هفته">
          {weekMeta.map((d, i) => (
            <div key={i} className="flex items-center gap-2 px-2.5 py-2.5" aria-label={`${d.weekday}: ${faNum(weekS[i])} نشست مطالعه، ${faNum(weekP[i])} تمرین`}>
              <span className="w-[72px] shrink-0">
                <b className="block text-[11px] font-extrabold leading-4" style={{ color: d.isToday ? "var(--primary)" : "var(--foreground)" }}>
                  {d.weekday}
                </b>
                <span className="num block text-[9px] leading-3" style={{ color: "var(--faint)" }}>
                  {d.dm}{d.isToday ? " · امروز" : ""}
                </span>
              </span>
              <span className="flex min-w-0 flex-1 items-center justify-end gap-1.5">
                <span
                  className="num flex items-center gap-1 rounded-full px-2 py-1 text-[9.5px] font-bold"
                  style={{ background: weekS[i] > 0 ? "rgba(184,114,44,0.14)" : "var(--muted)", color: weekS[i] > 0 ? "var(--copper)" : "var(--faint)" }}
                >
                  <BookOpen size={10} aria-hidden /> {faNum(weekS[i])} نشست
                </span>
                <span
                  className="num flex items-center gap-1 rounded-full px-2 py-1 text-[9.5px] font-bold"
                  style={{ background: weekP[i] > 0 ? "var(--primary-soft)" : "var(--muted)", color: weekP[i] > 0 ? "var(--primary)" : "var(--faint)" }}
                >
                  <PenLine size={10} aria-hidden /> {faNum(weekP[i])} تمرین
                </span>
              </span>
            </div>
          ))}
        </div>
      )}

      {/* ماه: جمع‌بندی */}
      {tab === "month" && (
        <div className="gcard mt-3 p-3.5" style={{ borderRadius: "1.1rem" }}>
          <p className="t-meta" style={{ color: "var(--muted-foreground)" }}>
            در ۳۰ روز اخیر: <b className="num" style={{ color: "var(--foreground)" }}>{faNum(monthPractice)}</b> تمرین و{" "}
            <b className="num" style={{ color: "var(--foreground)" }}>{faNum(monthStudy)}</b> نشست مطالعه در{" "}
            <b className="num" style={{ color: "var(--foreground)" }}>{faNum(activeDays)}</b> روز فعال
            {bestIdx >= 0 && (
              <>
                {" "}— پرتلاش‌ترین روز: <b style={{ color: "var(--primary)" }}>{daysMeta[bestIdx].weekday} {daysMeta[bestIdx].dm}</b> با{" "}
                <b className="num" style={{ color: "var(--primary)" }}>{faNum(practice30[bestIdx])}</b> تمرین
              </>
            )}
          </p>
        </div>
      )}

      <p className="t-meta mt-3 leading-5" style={{ color: "var(--muted-foreground)" }}>
        داده‌ها از واقعیِ همین دستگاه می‌آید: هر پاسخ تمرین و هر نشست مطالعه (با فاصلهٔ دست‌کم ۱۰ دقیقه) یک نقطهٔ نمودار می‌سازد.
      </p>
    </BottomSheet>
  );
}
