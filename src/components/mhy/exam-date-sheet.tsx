"use client";

import { useMemo, useState } from "react";
import type React from "react";
import { useMhy, DEFAULT_EXAM_1405 } from "@/lib/mhy/store";
import { faNum, daysUntil } from "@/lib/mhy/engines";
import { jalaliToEpoch, epochToJalali, jalaliLabel, jalaaliMonthLength, safeJalaliDay, JALALI_MONTHS } from "@/lib/mhy/jalali";
import { BottomSheet, Btn } from "./ui";
import { CalendarDays, RotateCcw, Check, PenLine } from "lucide-react";

// ─── تقویم شمسی برای «آزمون هدف» — مشترک بین داشبورد و تنظیمات ───
// شمارش روز مانده تا آزمون همین تاریخ را هدف می‌گیرد؛ بدون تاریخ سفارشی،
// هدف پیش‌فرض = آزمون رسمی ۱۴۰۵ (DEFAULT_EXAM_1405).

const YEAR_MIN = 1404;
const YEAR_MAX = 1410;

const YEARS: number[] = (() => {
  const ys: number[] = [];
  for (let y = YEAR_MIN; y <= YEAR_MAX; y++) ys.push(y);
  return ys;
})();

/* ═══ انتخابگر تاریخ شمسی — سه انتخابگر روز/ماه/سال ═══ */
export function JalaliDatePicker({
  jy,
  jm,
  jd,
  onJy,
  onJm,
  onJd,
  idPrefix,
}: {
  jy: number;
  jm: number;
  jd: number;
  onJy: (v: number) => void;
  onJm: (v: number) => void;
  onJd: (v: number) => void;
  idPrefix?: string;
}) {
  const daysInMonth = jalaaliMonthLength(jy, jm);
  const safeDay = Math.min(jd, daysInMonth);

  const selectStyle: React.CSSProperties = {
    background: "var(--surface)",
    border: "1px solid var(--border-strong)",
    color: "var(--foreground)",
    borderRadius: "0.9rem",
  };

  return (
    <div className="grid grid-cols-3 gap-2" dir="rtl">
      <select
        id={idPrefix ? `${idPrefix}-day` : undefined}
        value={safeDay}
        onChange={(e) => onJd(Number(e.target.value))}
        aria-label="روز شمسی"
        className="num h-12 px-2 text-center text-[13px] font-bold outline-none"
        style={selectStyle}
      >
        {Array.from({ length: daysInMonth }, (_, i) => i + 1).map((d) => (
          <option key={d} value={d}>{faNum(d)}</option>
        ))}
      </select>
      <select
        id={idPrefix ? `${idPrefix}-month` : undefined}
        value={jm}
        onChange={(e) => onJm(Number(e.target.value))}
        aria-label="ماه شمسی"
        className="h-12 px-2 text-center text-[13px] font-bold outline-none"
        style={selectStyle}
      >
        {JALALI_MONTHS.map((m, i) => (
          <option key={m} value={i + 1}>{m}</option>
        ))}
      </select>
      <select
        id={idPrefix ? `${idPrefix}-year` : undefined}
        value={jy}
        onChange={(e) => onJy(Number(e.target.value))}
        aria-label="سال شمسی"
        className="num h-12 px-2 text-center text-[13px] font-bold outline-none"
        style={selectStyle}
      >
        {YEARS.map((y) => (
          <option key={y} value={y}>{faNum(y)}</option>
        ))}
      </select>
    </div>
  );
}

/** پیش‌نمایش زندهٔ تاریخ انتخاب‌شده + روز مانده */
export function JalaliDatePreview({ jy, jm, jd }: { jy: number; jm: number; jd: number }) {
  const epoch = useMemo(() => jalaliToEpoch(jy, jm, safeJalaliDay(jy, jm, jd)), [jy, jm, jd]);
  const days = daysUntil(epoch);
  return (
    <div className="rounded-2xl p-3.5" style={{ background: "var(--primary-soft)", border: "1px solid var(--primary)" }}>
      <p className="num text-[12.5px] font-extrabold" style={{ color: "var(--foreground)" }}>
        {jalaliLabel(epoch)}
      </p>
      <p className="num t-caption mt-1" style={{ color: "var(--muted-foreground)" }}>
        {days >= 0 ? `${faNum(days)} روز مانده` : "این تاریخ گذشته است — تاریخ تازه‌ای انتخاب کنید"}
      </p>
    </div>
  );
}

/* ═══ شیت کامل تنظیم تاریخ آزمون (داشبورد) — mount-on-open: هر بار باز شدن،
   draft از پروفایل/پیش‌فرض مقداردهی اولیه می‌شود (بدون setState داخل effect) ═══ */
export function ExamDateSheet({ onClose }: { onClose: () => void }) {
  const { profile, updateProfile } = useMhy();

  const initJ = epochToJalali(profile.targetExamDate ?? DEFAULT_EXAM_1405.at);
  const [draftTitle, setDraftTitle] = useState(profile.targetExam ?? DEFAULT_EXAM_1405.title);
  const [useDefault, setUseDefault] = useState(profile.targetExamDate == null);
  const [jy, setJy] = useState(initJ.jy);
  const [jm, setJm] = useState(initJ.jm);
  const [jd, setJd] = useState(initJ.jd);

  const draftEpoch = useMemo(() => jalaliToEpoch(jy, jm, safeJalaliDay(jy, jm, jd)), [jy, jm, jd]);
  const draftDays = daysUntil(draftEpoch);

  // عنوان و تاریخ مستقل‌اند (V3.1.3): با تاریخ پیش‌فرض هم می‌توان متن را عوض کرد؛
  // خالی یا برابر متن پیش‌فرض → بازگشت به عنوان پیش‌فرض اپ
  const save = () => {
    const t = draftTitle.trim();
    if (useDefault) {
      updateProfile({
        targetExam: t && t !== DEFAULT_EXAM_1405.title ? t : null,
        targetExamDate: null,
      });
    } else {
      updateProfile({ targetExam: t || null, targetExamDate: draftEpoch });
    }
    onClose();
  };

  return (
    <BottomSheet
      open
      onClose={onClose}
      title="تاریخ آزمون هدف"
      ariaLabel="تنظیم تاریخ آزمون هدف با تقویم شمسی"
      footer={
        <Btn full onClick={save}>
          <Check size={15} />
          ذخیره تاریخ آزمون
        </Btn>
      }
    >
      {/* عنوان آزمون — همیشه قابل ویرایش (V3.1.3 — درخواست کاربر: متن پیش‌فرض قابل تغییر باشد) */}
      <div className="mb-3">
        <label className="t-caption mb-1.5 flex items-center gap-1.5 font-bold" style={{ color: "var(--muted-foreground)" }} htmlFor="exam-title-input">
          <PenLine size={14} aria-hidden />
          عنوان آزمون (اختیاری)
        </label>
        <input
          id="exam-title-input"
          type="text"
          value={draftTitle}
          onChange={(e) => setDraftTitle(e.target.value)}
          placeholder="مثلاً: آزمون نظارت آبان ۱۴۰۶"
          aria-label="عنوان آزمون هدف"
          maxLength={60}
          className="h-11 w-full rounded-xl px-3.5 text-[13px] outline-none"
          style={{ background: "var(--surface)", border: "1px solid var(--border-strong)", color: "var(--foreground)" }}
        />
        <p className="t-meta mt-1.5 leading-4">
          همین متن در کارت «مدت زمان مانده تا آزمون» داشبورد نشان داده می‌شود — خالی بگذارید تا عنوان پیش‌فرض اپ برسد.
        </p>
      </div>

      {/* هدف پیش‌فرض اپ — عنوان، زنده از ورودی بالا */}
      <button
        type="button"
        onClick={() => setUseDefault(true)}
        aria-pressed={useDefault}
        className="press gcard flex min-h-[58px] w-full items-center gap-3 rounded-2xl p-3.5 text-right"
        style={{ background: useDefault ? "var(--primary-soft)" : "var(--card)", borderColor: "transparent" }}
      >
        <RotateCcw size={17} style={{ color: "var(--primary)" }} aria-hidden />
        <span className="min-w-0 flex-1">
          <span className="block truncate text-[13px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {draftTitle.trim() || DEFAULT_EXAM_1405.title}
          </span>
          <span className="num t-caption" style={{ color: "var(--muted-foreground)" }}>
            تاریخ پیش‌فرض اپ · {jalaliLabel(DEFAULT_EXAM_1405.at)} · {faNum(Math.max(0, daysUntil(DEFAULT_EXAM_1405.at)))} روز مانده
          </span>
        </span>
        {useDefault && <Check size={17} style={{ color: "var(--primary)" }} strokeWidth={3} />}
      </button>

      {/* تاریخ سفارشی شمسی */}
      <button
        type="button"
        onClick={() => setUseDefault(false)}
        aria-pressed={!useDefault}
        className="press gcard mt-2 flex min-h-[42px] w-full items-center gap-3 rounded-2xl p-3.5 text-right"
        style={{ background: !useDefault ? "var(--primary-soft)" : "var(--card)", borderColor: "transparent" }}
      >
        <CalendarDays size={17} style={{ color: "var(--primary)" }} aria-hidden />
        <span className="block flex-1 text-[13px] font-extrabold" style={{ color: "var(--foreground)" }}>
          تاریخ سفارشی (تقویم شمسی)
        </span>
        {!useDefault && <Check size={17} style={{ color: "var(--primary)" }} strokeWidth={3} />}
      </button>

      {!useDefault && (
        <div className="mt-3 space-y-3">
          <div>
            <p className="t-caption mb-1.5 flex items-center gap-1.5 font-bold" style={{ color: "var(--muted-foreground)" }}>
              <CalendarDays size={14} aria-hidden />
              تاریخ شمسی
            </p>
            <JalaliDatePicker jy={jy} jm={jm} jd={jd} onJy={setJy} onJm={setJm} onJd={setJd} idPrefix="exam-sheet" />
          </div>

          <JalaliDatePreview jy={jy} jm={jm} jd={jd} />
        </div>
      )}

      <p className="t-meta mt-3 leading-5" style={{ color: "var(--muted-foreground)" }}>
        بعد از ذخیره، کارت شمارش معکوس داشبورد و فاز آمادگی برنامهٔ امروز دقیقاً روی همین تاریخ هدف می‌گیرند.
      </p>
    </BottomSheet>
  );
}
