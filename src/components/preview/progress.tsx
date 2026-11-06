"use client";

import {
  fa,
  WEEK_DAYS,
  ACCURACY_TREND,
  BADGES,
} from "@/lib/preview-data";
import { Flame, Target, CheckCircle2, TrendingUp } from "lucide-react";

export default function ProgressScreen() {
  const maxCount = Math.max(...WEEK_DAYS.map((d) => d.count), 20);
  const totalWeek = WEEK_DAYS.reduce((s, d) => s + d.count, 0);
  const activeDays = WEEK_DAYS.filter((d) => d.count > 0).length;

  const trendPoints = ACCURACY_TREND.map((p, i) => {
    const x = 12 + (i * 152) / (ACCURACY_TREND.length - 1);
    const y = 88 - ((p.value - 50) * 68) / 45;
    return { x, y, ...p };
  });
  const path = trendPoints
    .map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`)
    .join(" ");

  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      <h1 className="pt-4 text-[19px] font-extrabold" style={{ color: "var(--foreground)" }}>
        پیشرفت من
      </h1>
      <p className="mt-0.5 text-[12px]" style={{ color: "var(--muted-foreground)" }}>
        نمای کلی عملکرد شما
      </p>

      {/* overview cards */}
      <div className="mt-4 grid grid-cols-2 gap-2.5">
        <div
          className="rounded-2xl p-4"
          style={{ background: "var(--primary-soft)" }}
        >
          <div className="flex items-center gap-1.5 text-[11.5px] font-bold" style={{ color: "var(--primary)" }}>
            <Target size={14} />
            هدف روزانه
          </div>
          <p className="mt-2 text-[21px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {fa(12)}<span className="text-[12px] font-medium" style={{ color: "var(--muted-foreground)" }}>/{fa(20)} سوال</span>
          </p>
          <div className="mt-2 h-1.5 overflow-hidden rounded-full" style={{ background: "var(--card)" }}>
            <div className="h-full rounded-full" style={{ width: "60%", background: "var(--primary)" }} />
          </div>
        </div>
        <div
          className="rounded-2xl p-4"
          style={{ background: "var(--success-soft)" }}
        >
          <div className="flex items-center gap-1.5 text-[11.5px] font-bold" style={{ color: "var(--success)" }}>
            <Flame size={14} />
            زنجیره فعال
          </div>
          <p className="mt-2 text-[21px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {fa(12)} <span className="text-[12px] font-medium" style={{ color: "var(--muted-foreground)" }}>روز</span>
          </p>
          <p className="mt-2 text-[10.5px]" style={{ color: "var(--muted-foreground)" }}>
            رکورد شما: {fa(21)} روز
          </p>
        </div>
      </div>

      <div className="mt-2.5 grid grid-cols-3 gap-2.5">
        {[
          { label: "سوال این هفته", value: fa(totalWeek) },
          { label: "روز فعال", value: `${fa(activeDays)}/${fa(7)}` },
          { label: "دقت امروز", value: "٪" + fa(84) },
        ].map((s) => (
          <div
            key={s.label}
            className="rounded-2xl border p-3 text-center"
            style={{ background: "var(--card)", borderColor: "var(--border)" }}
          >
            <p className="text-[16.5px] font-extrabold" style={{ color: "var(--foreground)" }}>
              {s.value}
            </p>
            <p className="mt-0.5 text-[9.5px] leading-3.5" style={{ color: "var(--muted-foreground)" }}>
              {s.label}
            </p>
          </div>
        ))}
      </div>

      {/* weekly bar chart */}
      <h2 className="mb-1 mt-6 text-[14.5px] font-bold" style={{ color: "var(--foreground)" }}>
        این هفته
      </h2>
      <p className="mb-3 text-[11px]" style={{ color: "var(--muted-foreground)" }}>
        {fa(totalWeek)} سوال پاسخ دادی؛ ادامه بده! +{fa(31)}٪ نسبت به هفته قبل
      </p>
      <div
        className="rounded-2xl border p-4"
        style={{ background: "var(--card)", borderColor: "var(--border)" }}
      >
        <div className="flex h-36 items-end justify-between gap-2">
          {WEEK_DAYS.map((d, i) => {
            const h = d.count === 0 ? 5 : Math.max((d.count / maxCount) * 100, 12);
            const isToday = i === 5;
            return (
              <div key={d.day} className="flex h-full flex-1 flex-col items-center justify-end gap-1.5">
                <span
                  className="text-[9.5px] font-bold"
                  style={{ color: d.count ? "var(--foreground)" : "var(--muted-foreground)" }}
                >
                  {d.count ? fa(d.count) : ""}
                </span>
                <div
                  className="bar-grow w-full max-w-[26px] rounded-t-lg transition-all"
                  style={{
                    height: `${h}%`,
                    background: isToday
                      ? "var(--primary)"
                      : d.count
                        ? "color-mix(in srgb, var(--primary) 45%, transparent)"
                        : "var(--muted)",
                    animationDelay: `${i * 60}ms`,
                  }}
                  role="img"
                  aria-label={`${d.day}: ${fa(d.count)} سوال`}
                />
                <span
                  className="text-[9px]"
                  style={{ color: isToday ? "var(--primary)" : "var(--muted-foreground)", fontWeight: isToday ? 700 : 400 }}
                >
                  {d.day.replace("سه‌شنبه", "سه‌ش").replace("چهارشنبه", "چهارش").replace("پنجشنبه", "پنج‌ش")}
                </span>
              </div>
            );
          })}
        </div>
      </div>

      {/* accuracy trend */}
      <h2 className="mb-3 mt-6 flex items-center gap-1.5 text-[14.5px] font-bold" style={{ color: "var(--foreground)" }}>
        <TrendingUp size={16} style={{ color: "var(--success)" }} />
        روند دقت
      </h2>
      <div
        className="rounded-2xl border p-4"
        style={{ background: "var(--card)", borderColor: "var(--border)" }}
      >
        <svg viewBox="0 0 176 100" className="w-full" role="img" aria-label="نمودار روند دقت هفتگی">
          <defs>
            <linearGradient id="trendFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="var(--primary)" stopOpacity="0.25" />
              <stop offset="100%" stopColor="var(--primary)" stopOpacity="0" />
            </linearGradient>
          </defs>
          {[30, 55, 80].map((y) => (
            <line key={y} x1="8" y1={y} x2="168" y2={y} stroke="var(--border)" strokeWidth="0.7" strokeDasharray="3 3" />
          ))}
          <path d={`${path} L${trendPoints[trendPoints.length - 1].x},95 L${trendPoints[0].x},95 Z`} fill="url(#trendFill)" />
          <path d={path} fill="none" stroke="var(--primary)" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
          {trendPoints.map((p, i) => (
            <g key={i}>
              <circle
                cx={p.x}
                cy={p.y}
                r={i === trendPoints.length - 1 ? 3.6 : 2.4}
                fill="var(--card)"
                stroke="var(--primary)"
                strokeWidth="2"
              />
            </g>
          ))}
        </svg>
        <div className="mt-1.5 flex justify-between text-[9px]" style={{ color: "var(--muted-foreground)" }}>
          {ACCURACY_TREND.map((p) => (
            <span key={p.week}>{p.week.replace("هفته ", "")}</span>
          ))}
        </div>
        <div className="mt-2 flex items-center gap-1.5 text-[11px]" style={{ color: "var(--success)" }}>
          <CheckCircle2 size={13} />
          دقت شما در ۷ هفته {fa(23)}٪ رشد کرده است
        </div>
      </div>

      {/* badges */}
      <h2 className="mb-3 mt-6 text-[14.5px] font-bold" style={{ color: "var(--foreground)" }}>
        نشان‌ها
      </h2>
      <div className="grid grid-cols-3 gap-2.5">
        {BADGES.map((b) => (
          <div
            key={b.id}
            className="flex flex-col items-center gap-1.5 rounded-2xl border p-3 text-center"
            style={{
              background: b.earned ? "var(--card)" : "var(--surface)",
              borderColor: "var(--border)",
              opacity: b.earned ? 1 : 0.55,
            }}
            title={b.earned ? b.label : `${b.label} — قفل`}
          >
            <span className={`text-[24px] ${b.earned ? "" : "grayscale"}`} aria-hidden="true">
              {b.emoji}
            </span>
            <span
              className="text-[9.5px] leading-3.5"
              style={{ color: b.earned ? "var(--foreground)" : "var(--muted-foreground)" }}
            >
              {b.label}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
