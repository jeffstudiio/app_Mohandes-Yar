"use client";

import { useEffect, useState } from "react";
import { PhoneFrame, StatusBar, BottomTabs, type Tab } from "./phone-chrome";
import Onboarding from "./onboarding";
import HomeScreen from "./home";
import LearnScreen from "./learn";
import QuizScreen from "./quiz";
import ProgressScreen from "./progress";
import ProfileScreen from "./profile";
import { fa, TOTAL_QUESTIONS } from "@/lib/preview-data";
import {
  Moon,
  Sun,
  RotateCcw,
  Palette,
  Type,
  Contrast,
  Accessibility,
  ShieldCheck,
  Sparkles,
  BadgeCheck,
} from "lucide-react";

const FIXES = [
  {
    icon: Palette,
    title: "توکن‌های رنگ یکپارچه",
    desc: "۱۹ رنگ پراکنده iOS/Google/Material → یک خانواده آبی برند (#023c69)",
  },
  {
    icon: Type,
    title: "فونت وزیرمتن باندل‌شده",
    desc: "۴ وزن فارسی همراه APK — به‌جای اتکا به فونت سیستم",
  },
  {
    icon: Moon,
    title: "دارک‌مود کامل",
    desc: "نوار وضعیت هماهنگ با تم — رفع تداخل سفید هاردکد",
  },
  {
    icon: Accessibility,
    title: "دسترس‌پذیری AA",
    desc: "اهداف لمسی ۴۸dp، کنتراست ≥ 4.5:1 و aria-label برای همه عناصر",
  },
  {
    icon: Sparkles,
    title: "آنبوردینگ و فعال‌سازی",
    desc: "۳ گام خوش‌آمد + توکن — آنچه در نسخه ۱.۰.۰ وجود نداشت",
  },
  {
    icon: ShieldCheck,
    title: "بدون پیش‌خوان مدیریت",
    desc: "صفحات توسعه‌دهنده از دسترس کاربر نهایی حذف شد (یافته F3)",
  },
];

export default function PreviewShell() {
  const [dark, setDark] = useState(false);
  const [tab, setTab] = useState<Tab>("home");
  const [onboarded, setOnboarded] = useState(false);
  const [quizSubject, setQuizSubject] = useState<string | null>(null);
  const [quizKey, setQuizKey] = useState(0);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

  const go = (t: Tab) => setTab(t);

  const startSubjectQuiz = (name: string) => {
    setQuizSubject(name);
    setQuizKey((k) => k + 1);
    setTab("quiz");
  };

  return (
    <div
      className="flex min-h-screen w-full items-center justify-center gap-10 p-4 lg:p-8"
      style={{
        background: dark
          ? "radial-gradient(1200px 600px at 70% -10%, #12304f 0%, #0b1220 55%)"
          : "radial-gradient(1200px 600px at 70% -10%, #dce9f5 0%, #eef2f7 55%)",
      }}
    >
      {/* ─── side panel (desktop) ─── */}
      <aside className="hidden max-w-[420px] flex-col lg:flex" aria-label="درباره این پریویو">
        <div className="flex items-center gap-4">
          <img
            src="/app-icon.webp"
            alt="آیکون اپ مهندس‌یار"
            className="h-16 w-16 rounded-[1.1rem] shadow-lg"
            style={{ background: "var(--primary)" }}
          />
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-[24px] font-extrabold" style={{ color: dark ? "#e5edf6" : "#10202f" }}>
                مهندس‌یار
              </h1>
              <span
                className="flex items-center gap-1 rounded-full px-2.5 py-1 text-[10.5px] font-bold"
                style={{
                  background: dark ? "#1a3450" : "#e1eef8",
                  color: dark ? "#7cb7e6" : "#0a4e7a",
                }}
              >
                <BadgeCheck size={12} />
                پریویو بازطراحی
              </span>
            </div>
            <p className="mt-0.5 text-[12.5px]" style={{ color: dark ? "#9db2c9" : "#46607a" }}>
              شبیه‌ساز تعاملی بر اساس تحلیل APK نسخه ۱.۰.۰ · {fa(TOTAL_QUESTIONS)} سوال آفلاین
            </p>
          </div>
        </div>

        <p className="mt-6 text-[13px] leading-7" style={{ color: dark ? "#9db2c9" : "#46607a" }}>
          این نسخه، <b style={{ color: dark ? "#e5edf6" : "#10202f" }}>پیاده‌سازی عملی توصیه‌های گزارش UI/UX</b> است:
          سیستم طراحی توکن‌محور، فونت بومی، دارک‌مود و دسترس‌پذیری — همه در یک نمونه قابل کلیک.
        </p>

        <div className="mt-5 space-y-2.5">
          {FIXES.map((f) => (
            <div
              key={f.title}
              className="flex items-start gap-3 rounded-2xl border p-3.5"
              style={{
                background: dark ? "rgba(20,32,58,0.6)" : "rgba(255,255,255,0.75)",
                borderColor: dark ? "#24344f" : "#dde5ee",
              }}
            >
              <div
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl"
                style={{ background: dark ? "#1a3450" : "#e1eef8", color: dark ? "#7cb7e6" : "#0a4e7a" }}
              >
                <f.icon size={18} />
              </div>
              <div>
                <p className="text-[13px] font-bold" style={{ color: dark ? "#e5edf6" : "#10202f" }}>
                  {f.title}
                </p>
                <p className="mt-0.5 text-[11.5px] leading-5" style={{ color: dark ? "#9db2c9" : "#46607a" }}>
                  {f.desc}
                </p>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-5 flex flex-wrap gap-2.5">
          <button
            onClick={() => setDark(!dark)}
            className="flex min-h-[44px] items-center gap-2 rounded-xl px-4 text-[12.5px] font-bold"
            style={{
              background: dark ? "#e5edf6" : "#0a4e7a",
              color: dark ? "#06182b" : "#ffffff",
            }}
          >
            {dark ? <Sun size={16} /> : <Moon size={16} />}
            {dark ? "حالت روشن" : "حالت تیره"}
          </button>
          <button
            onClick={() => {
              setOnboarded(false);
              setTab("home");
            }}
            className="flex min-h-[44px] items-center gap-2 rounded-xl border px-4 text-[12.5px] font-bold"
            style={{
              borderColor: dark ? "#24344f" : "#dde5ee",
              color: dark ? "#e5edf6" : "#10202f",
              background: dark ? "rgba(20,32,58,0.6)" : "rgba(255,255,255,0.75)",
            }}
          >
            <RotateCcw size={16} />
            تکرار آنبوردینگ
          </button>
        </div>

        <p className="mt-4 text-[10.5px]" style={{ color: dark ? "#5b7290" : "#8aa0b5" }}>
          برای تجربه کامل، تب‌های پایین گوشی را کلیک کنید · آزمون واقعی با پاسخ و توضیح دارد
        </p>
      </aside>

      {/* ─── phone ─── */}
      <div className={dark ? "dark" : ""}>
        <PhoneFrame>
          <StatusBar />
          {!onboarded ? (
            <div className="flex-1 overflow-hidden pt-6">
              <Onboarding onDone={() => setOnboarded(true)} />
            </div>
          ) : (
            <>
              {tab === "home" && <HomeScreen go={go} />}
              {tab === "learn" && <LearnScreen onStartSubject={startSubjectQuiz} />}
              {tab === "quiz" && <QuizScreen key={quizKey} initialSubject={quizSubject} />}
              {tab === "progress" && <ProgressScreen />}
              {tab === "profile" && (
                <ProfileScreen
                  dark={dark}
                  onToggleDark={setDark}
                  onRestartOnboarding={() => setOnboarded(false)}
                />
              )}
              <BottomTabs active={tab} onChange={setTab} />
            </>
          )}
        </PhoneFrame>
      </div>
    </div>
  );
}
