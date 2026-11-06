"use client";

import { fa, SUBJECTS, WEEK_DAYS } from "@/lib/preview-data";
import type { Tab } from "./phone-chrome";
import {
  Flame,
  Target,
  Play,
  BookOpenCheck,
  Timer,
  ChevronLeft,
  Layers,
  Ruler,
  Mountain,
  Droplets,
  Compass,
  FileText,
  HardHat,
  Frame,
} from "lucide-react";

const SUBJECT_ICON: Record<string, React.ElementType> = {
  ruler: Ruler,
  layers: Layers,
  frame: Frame,
  mountain: Mountain,
  droplets: Droplets,
  compass: Compass,
  fileText: FileText,
  hardHat: HardHat,
};

function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <h2 className="mb-2.5 mt-5 text-[14.5px] font-bold" style={{ color: "var(--foreground)" }}>
      {children}
    </h2>
  );
}

export default function HomeScreen({ go }: { go: (t: Tab) => void }) {
  const done = 12;
  const goal = 20;
  const pct = Math.round((done / goal) * 100);
  const weekAcc = Math.round(
    WEEK_DAYS.filter((d) => d.count).reduce((s, d) => s + d.acc, 0) /
      WEEK_DAYS.filter((d) => d.count).length
  );

  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      {/* greeting */}
      <div className="flex items-center justify-between pt-4">
        <div>
          <p className="text-[12px]" style={{ color: "var(--muted-foreground)" }}>
            جمعه، ۶ مهر ۱۴۰۵ 👋
          </p>
          <h1 className="text-[19px] font-extrabold" style={{ color: "var(--foreground)" }}>
            سلام، مهندس عزیز
          </h1>
        </div>
        <div
          className="flex h-11 w-11 items-center justify-center rounded-2xl text-[15px] font-extrabold"
          style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
          aria-label="پروفایل کاربر"
        >
          م‌ع
        </div>
      </div>

      {/* daily goal card */}
      <section
        aria-label="هدف امروز"
        className="mt-4 rounded-2xl p-4 text-white"
        style={{
          background:
            "linear-gradient(135deg, var(--primary-strong) 0%, var(--primary) 60%, #2d7fb8 100%)",
        }}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-[13px] font-bold">
            <Target size={17} />
            هدف امروز
          </div>
          <div className="flex items-center gap-1 rounded-full bg-white/15 px-2.5 py-1 text-[11px] font-bold">
            <Flame size={13} />
            زنجیره {fa(12)} روزه
          </div>
        </div>
        <div className="mt-3 flex items-end justify-between">
          <p className="text-[12.5px] leading-6 opacity-90">
            {done >= goal
              ? "آفرین! هدف امروز کامل شد 🎉"
              : `فقط ${fa(goal - done)} سوال تا حفظ رشته‌ات مونده. تا نیمه‌شب فرصت داری!`}
          </p>
          <p className="shrink-0 pl-3 text-[20px] font-extrabold" aria-hidden="true">
            {fa(done)}
            <span className="text-[12px] font-medium opacity-80">/{fa(goal)}</span>
          </p>
        </div>
        <div
          className="mt-3 h-2.5 overflow-hidden rounded-full bg-white/20"
          role="progressbar"
          aria-valuenow={pct}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={`پیشرفت هدف امروز: ${fa(pct)} درصد`}
        >
          <div
            className="h-full rounded-full bg-white transition-all duration-500"
            style={{ width: `${pct}%` }}
          />
        </div>
      </section>

      {/* continue studying */}
      <SectionTitle>ادامه مطالعه</SectionTitle>
      <button
        onClick={() => go("learn")}
        className="flex w-full items-center gap-3 rounded-2xl border p-4 text-right transition-colors hover:bg-[var(--surface)]"
        style={{ background: "var(--card)", borderColor: "var(--border)" }}
      >
        <div
          className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl"
          style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
        >
          <Layers size={24} />
        </div>
        <div className="min-w-0 flex-1">
          <p className="truncate text-[14px] font-bold" style={{ color: "var(--foreground)" }}>
            بتن آرمه — فصل ۳: طراحی خمشی
          </p>
          <div
            className="mt-2 h-1.5 overflow-hidden rounded-full"
            style={{ background: "var(--muted)" }}
          >
            <div
              className="h-full rounded-full"
              style={{ width: "45%", background: "var(--primary)" }}
            />
          </div>
          <p className="mt-1.5 text-[11px]" style={{ color: "var(--muted-foreground)" }}>
            {fa(45)}٪ کامل‌شده · {fa(182)} از {fa(405)} سوال
          </p>
        </div>
        <ChevronLeft size={18} style={{ color: "var(--muted-foreground)" }} />
      </button>

      {/* quick actions */}
      <SectionTitle>دسترسی سریع</SectionTitle>
      <div className="grid grid-cols-3 gap-2.5">
        {[
          { label: "آزمون سریع", icon: Timer, tab: "quiz" as Tab },
          { label: "مرور فاصله‌دار", icon: BookOpenCheck, tab: "learn" as Tab },
          { label: "درسنامه‌ها", icon: Play, tab: "learn" as Tab },
        ].map(({ label, icon: Icon, tab }) => (
          <button
            key={label}
            onClick={() => go(tab)}
            className="flex min-h-[76px] flex-col items-center justify-center gap-1.5 rounded-2xl border p-2 transition-colors hover:bg-[var(--surface)]"
            style={{ background: "var(--card)", borderColor: "var(--border)" }}
          >
            <Icon size={21} style={{ color: "var(--primary)" }} />
            <span className="text-[11px] font-bold" style={{ color: "var(--foreground)" }}>
              {label}
            </span>
          </button>
        ))}
      </div>

      {/* week stats */}
      <SectionTitle>نمای کلی هفته</SectionTitle>
      <div className="grid grid-cols-2 gap-2.5">
        <div className="rounded-2xl border p-3.5" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
          <p className="text-[11.5px]" style={{ color: "var(--muted-foreground)" }}>
            دقت این هفته
          </p>
          <p className="mt-1 text-[22px] font-extrabold" style={{ color: "var(--foreground)" }}>
            ٪{fa(weekAcc)}
          </p>
          <p className="text-[10.5px]" style={{ color: "var(--success)" }}>
            +{fa(5)}٪ نسبت به هفته قبل
          </p>
        </div>
        <div className="rounded-2xl border p-3.5" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
          <p className="text-[11.5px]" style={{ color: "var(--muted-foreground)" }}>
            سوالات پاسخ‌داده‌شده
          </p>
          <p className="mt-1 text-[22px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {fa(847)}
          </p>
          <p className="text-[10.5px]" style={{ color: "var(--muted-foreground)" }}>
            از {fa(2191)} سوال مجموع
          </p>
        </div>
      </div>

      {/* suggested subjects */}
      <SectionTitle>مباحث پیشنهادی</SectionTitle>
      <div className="space-y-2">
        {SUBJECTS.slice(0, 3).map((s) => {
          const Icon = SUBJECT_ICON[s.icon];
          return (
            <button
              key={s.id}
              onClick={() => go("learn")}
              className="flex min-h-[60px] w-full items-center gap-3 rounded-2xl border p-3 text-right transition-colors hover:bg-[var(--surface)]"
              style={{ background: "var(--card)", borderColor: "var(--border)" }}
            >
              <div
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
                style={{ background: "var(--muted)", color: "var(--primary)" }}
              >
                <Icon size={20} />
              </div>
              <div className="flex-1">
                <p className="text-[13.5px] font-bold" style={{ color: "var(--foreground)" }}>
                  {s.name}
                </p>
                <p className="text-[11px]" style={{ color: "var(--muted-foreground)" }}>
                  {fa(s.questions)} سوال موجود
                </p>
              </div>
              <span
                className="rounded-full px-2.5 py-1 text-[10.5px] font-bold"
                style={{
                  background: s.mastery > 50 ? "var(--success-soft)" : "var(--warning-soft)",
                  color: s.mastery > 50 ? "var(--success)" : "var(--warning)",
                }}
              >
                تسلط ٪{fa(s.mastery)}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
