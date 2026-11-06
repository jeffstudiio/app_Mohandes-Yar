"use client";

import { useState } from "react";
import { fa, TOTAL_QUESTIONS } from "@/lib/preview-data";
import { WifiOff, KeyRound, GraduationCap, ArrowLeft } from "lucide-react";

const SLIDES = [
  {
    icon: GraduationCap,
    title: "به مهندس‌یار خوش آمدید",
    body: "همراه شما در مسیر آمادگی برای آزمون نظام مهندسی — برنامه‌ریزی هوشمند، درسنامه‌های هدفمند و تمرین بی‌پایان.",
    bg: "var(--primary-soft)",
    fg: "var(--primary)",
  },
  {
    icon: WifiOff,
    title: "همه‌چیز آفلاین است",
    body: `${fa(TOTAL_QUESTIONS)} سوال واقعی، درسنامه‌ها و مرور فاصله‌دار — همه روی همین گوشی ذخیره می‌شوند و بدون اینترنت هم در دسترس هستند.`,
    bg: "var(--success-soft)",
    fg: "var(--success)",
  },
  {
    icon: KeyRound,
    title: "فعال‌سازی با توکن",
    body: "توکن خریداری‌شده را وارد کنید تا دسترسی کامل باز شود. توکن هر ۳۰ روز یک‌بار برای تمدید به اتصال نیاز دارد.",
    bg: "var(--warning-soft)",
    fg: "var(--warning)",
  },
];

export default function Onboarding({ onDone }: { onDone: () => void }) {
  const [step, setStep] = useState(0);
  const [token, setToken] = useState("");
  const [tokenError, setTokenError] = useState("");
  const slide = SLIDES[step];
  const Icon = slide.icon;
  const isLast = step === SLIDES.length - 1;

  const activate = () => {
    if (token.trim().length < 6) {
      setTokenError("توکن معتبر نیست.");
      return;
    }
    onDone();
  };

  return (
    <div
      className="flex h-full flex-col screen-in"
      style={{ background: "var(--card)" }}
    >
      <div className="flex justify-center gap-1.5 pt-5">
        {SLIDES.map((_, i) => (
          <div
            key={i}
            className="h-1.5 rounded-full transition-all"
            style={{
              width: i === step ? 22 : 7,
              background: i === step ? "var(--primary)" : "var(--border)",
            }}
            aria-hidden="true"
          />
        ))}
      </div>

      <div className="flex flex-1 flex-col items-center justify-center px-8 text-center">
        <div
          key={step}
          className="pop-in flex h-28 w-28 items-center justify-center rounded-[2rem]"
          style={{ background: slide.bg, color: slide.fg }}
        >
          <Icon size={56} strokeWidth={1.6} />
        </div>
        <h1
          className="mt-7 text-[22px] font-extrabold leading-snug"
          style={{ color: "var(--foreground)" }}
        >
          {slide.title}
        </h1>
        <p
          className="mt-3 text-[13.5px] leading-7"
          style={{ color: "var(--muted-foreground)" }}
        >
          {slide.body}
        </p>

        {isLast && (
          <div className="mt-6 w-full text-right">
            <label
              htmlFor="token"
              className="mb-1.5 block text-[12px] font-bold"
              style={{ color: "var(--foreground)" }}
            >
              توکن فعال‌سازی
            </label>
            <input
              id="token"
              dir="ltr"
              value={token}
              onChange={(e) => {
                setToken(e.target.value);
                setTokenError("");
              }}
              placeholder="MHYR-XXXX-XXXX"
              className="h-12 w-full rounded-xl border px-4 text-left text-[14px] outline-none transition-shadow focus:ring-2"
              style={{
                background: "var(--surface)",
                borderColor: tokenError ? "var(--danger)" : "var(--input)",
                color: "var(--foreground)",
              }}
            />
            {tokenError && (
              <p className="mt-1.5 text-[12px]" style={{ color: "var(--danger)" }} role="alert">
                {tokenError}
              </p>
            )}
            <p className="mt-2 text-[11px]" style={{ color: "var(--muted-foreground)" }}>
              برای این پریویو، هر مقدار ۶ نویسه‌ای پذیرفته می‌شود.
            </p>
          </div>
        )}
      </div>

      <div className="flex items-center justify-between gap-3 px-8 pb-9">
        <button
          onClick={isLast ? activate : () => setStep((s) => Math.min(s + 1, SLIDES.length - 1))}
          className="min-h-[48px] flex-1 rounded-2xl text-[15px] font-bold transition-transform active:scale-[0.98]"
          style={{
            background: "var(--primary)",
            color: "var(--primary-foreground)",
          }}
        >
          {isLast ? "شروع می‌کنم" : "بعدی"}
          {!isLast && <ArrowLeft size={16} className="mr-2 inline" />}
        </button>
        {!isLast && (
          <button
            onClick={onDone}
            className="min-h-[48px] rounded-2xl px-5 text-[14px] font-medium"
            style={{ color: "var(--muted-foreground)" }}
          >
            رد کردن
          </button>
        )}
      </div>
    </div>
  );
}
