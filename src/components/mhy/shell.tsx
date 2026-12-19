"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import type { Bootstrap } from "@/lib/mhy/server";
import { api } from "@/lib/mhy/api";
import { useMhy } from "@/lib/mhy/store";
import { useExamRuntime } from "@/lib/mhy/exam-runtime";
import { faNum } from "@/lib/mhy/engines";
import type { QLite } from "@/lib/mhy/engines";
import Onboarding from "./onboarding";
import Dashboard, { type Nav } from "./dashboard";
import Study from "./study";
import Practice from "./practice";
import Exam from "./exam";
import Settings from "./settings";
import SearchOverlay from "./search-overlay";
import { MhyGlyph } from "./ui";
import {
  LayoutDashboard,
  BookOpen,
  PenLine,
  ClipboardList,
  Settings as SettingsIcon,
} from "lucide-react";

const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? "";
const STATIC = process.env.NEXT_PUBLIC_DATA_MODE === "static";

type Tab = "dashboard" | "study" | "practice" | "exam" | "settings";

const TABS: { id: Tab; label: string; icon: React.ElementType }[] = [
  { id: "dashboard", label: "داشبورد", icon: LayoutDashboard },
  { id: "study", label: "مطالعه", icon: BookOpen },
  { id: "practice", label: "تمرین", icon: PenLine },
  { id: "exam", label: "آزمون", icon: ClipboardList },
  { id: "settings", label: "تنظیمات", icon: SettingsIcon },
];

type StudyView =
  | { kind: "root" }
  | { kind: "regulations" }
  | { kind: "regulation-reader"; mabhas: number; jumpBand?: string }
  | { kind: "lesson-reader"; mabhas: number };

export type PoolItem = QLite & { major: string };

export default function MhyShell() {
  const { theme, setTheme, profile } = useMhy();
  const examActive = useExamRuntime((s) => s.active);

  // تم ۳حالته — «سیستم» با matchMedia زنده رصد می‌شود (شکاف ۹ بریف)
  const [systemDark, setSystemDark] = useState(false);
  useEffect(() => {
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const update = () => setSystemDark(mq.matches);
    update();
    mq.addEventListener?.("change", update);
    return () => mq.removeEventListener?.("change", update);
  }, []);
  const resolvedTheme = theme === "system" ? (systemDark ? "dark" : "light") : theme;

  // پایداری داده آفلاین در APK — درخواست ماندگاری حافظه از مرزوبین (gap G بریف)
  useEffect(() => {
    navigator.storage?.persist?.().catch(() => {});
  }, []);
  const [tab, setTab] = useState<Tab>("dashboard");
  const [bootstrap, setBootstrap] = useState<Bootstrap | null>(null);
  // بارگذاری bootstrap با تلاش مجدد خودکار — اگر سرور لحظهٔ باز شدن اپ در دسترس نبود
  // (ری‌استارت سندباکس/شبکهٔ موبایل)، صفحهٔ شروع تا ابد «در حال بارگذاری» گیر نمی‌کند:
  // بعد از اولین خطا، کارت «تلاش دوباره» نمایش داده می‌شود و بک‌آف در پس‌زمینه ادامه دارد
  const [bootLoading, setBootLoading] = useState(true);
  const [bootAttempt, setBootAttempt] = useState(0);
  const manualBootRef = useRef(false);
  const bootFullRef = useRef(false); // bootstrap کامل (سنگین) رسیده است؟
  const [pool, setPool] = useState<PoolItem[]>([]);
  const [searchOpen, setSearchOpen] = useState(false);
  const [studyView, setStudyView] = useState<StudyView | null>(null);
  const [practicePreset, setPracticePreset] = useState<number | null>(null);
  const [examPreset, setExamPreset] = useState<"official" | "quick" | "comprehensive" | null>(null);
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    let alive = true;
    const manual = manualBootRef.current;
    const delay = manual || bootAttempt === 0 ? 0 : Math.min(2000 * bootAttempt, 6000);
    const t = setTimeout(() => {
      // مرحلهٔ ۱ — bootstrap سریع: در حالت static متادیتای سبک disciplines.json (~۷KB)
      // → حباب‌های رشته/صلاحیت حتی روی شبکهٔ ضعیف فوری رندر می‌شوند
      api
        .bootstrapFast()
        .then((b) => {
          if (!alive) return;
          manualBootRef.current = false;
          setBootstrap(b);
          setBootLoading(false);
        })
        .catch(() => {
          if (!alive) return;
          manualBootRef.current = false;
          setBootstrap(null);
          setBootLoading(false);
          setBootAttempt((a) => (a < 8 ? a + 1 : a)); // بک‌آف خودکار تا ۸ تلاش، دکمهٔ دستی همیشه فعال
          return;
        })
        .then(() => {
          // مرحلهٔ ۲ — پس‌زمینه: ارتقا به bootstrap کامل (آمار صحیح + جلسات + ایندکس مباحث).
          // ناموفق بودنش بی‌صدا است — دادهٔ سبک از قبل صفحه را زنده نگه داشته.
          if (!STATIC || !alive || bootFullRef.current) return;
          api
            .bootstrap()
            .then((full) => {
              if (!alive) return;
              bootFullRef.current = true;
              setBootstrap(full);
            })
            .catch(() => {});
        });
    }, delay);
    return () => {
      alive = false;
      clearTimeout(t);
    };
  }, [bootAttempt]);

  const retryBoot = () => {
    manualBootRef.current = true; // تلاش دستی → فوری، بدون تأخیر بک‌آف
    setBootLoading(true);
    setBootAttempt((a) => a + 1);
  };

  // competency-scoped pool (§9.4) — real major codes of all selected competencies, merged
  useEffect(() => {
    let cancelled = false;
    const majors = profile.competencies ?? [];
    const params: Record<string, string> = { limit: "1500" };
    api
      .questionsForMajors(majors, params)
      .then((j) => {
        if (cancelled) return;
        setPool(
          (j.items ?? []).map((q) => ({
            id: q.id,
            mabhas: q.mabhas,
            difficulty: q.difficulty,
            sourceType: q.sourceType,
            topic: q.topic,
            status: q.status,
            major: q.major,
          }))
        );
      })
      .catch(() => !cancelled && setPool([]));
    return () => {
      cancelled = true;
    };
  }, [profile.competencies]);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", resolvedTheme === "dark");
  }, [resolvedTheme]);

  // درخواست پرش به تمرین یک مبحث (از کارنامه/سؤالات دام‌دار) — shell مصرف و پاک می‌کند
  const pendingPractice = useMhy((s) => s.pendingPracticeMabhas);
  useEffect(() => {
    if (pendingPractice == null) return;
    const t = setTimeout(() => {
      setPracticePreset(pendingPractice);
      useMhy.getState().requestPracticeMabhas(null);
      setTab("practice");
    }, 0);
    return () => clearTimeout(t);
  }, [pendingPractice]);

  // پرش ارجاع → کتابخانه (شکاف ۷ بریف): دکمهٔ کارت منبع رانر، همین‌جا مصرف می‌شود
  const pendingJump = useMhy((s) => s.pendingBandJump);
  useEffect(() => {
    if (!pendingJump) return;
    const t = setTimeout(() => {
      setStudyView({ kind: "regulation-reader", mabhas: pendingJump.mabhas, jumpBand: pendingJump.band ?? undefined });
      useMhy.getState().requestBandJump(null);
      setTab("study");
    }, 0);
    return () => clearTimeout(t);
  }, [pendingJump]);

  const nav: Nav = useMemo(
    () => ({
      go: (t) => setTab(t),
      openSearch: () => setSearchOpen(true),
      startMabhasStudy: (m) => {
        setStudyView({ kind: "regulation-reader", mabhas: m });
        setTab("study");
      },
      startMabhasPractice: (m) => {
        setPracticePreset(m);
        setTab("practice");
      },
      startQuickExam: () => {
        setExamPreset("quick");
        setTab("exam");
      },
      openOfficialExams: () => {
        setExamPreset("official");
        setTab("exam");
      },
      openComprehensive: () => {
        setExamPreset("comprehensive");
        setTab("exam");
      },
      openRoadmap: () => {
        setStudyView({ kind: "root" });
        setTab("study");
      },
      resumeStudy: () => {
        setStudyView(null);
        setTab("study");
      },
    }),
    []
  );

  const dark = theme === "dark";
  const comps = profile.competencies ?? [];

  const tabContent = (t: Tab) => {
    switch (t) {
      case "dashboard":
        return <Dashboard bootstrap={bootstrap} pool={pool} nav={nav} />;
      case "study":
        return (
          <Study
            bootstrap={bootstrap}
            pool={pool}
            initialView={studyView}
            onViewConsumed={() => setStudyView(null)}
            nav={{ startMabhasPractice: nav.startMabhasPractice, go: (t2) => setTab(t2), openSearch: nav.openSearch }}
          />
        );
      case "practice":
        return (
          <Practice
            bootstrap={bootstrap}
            majors={comps}
            presetMabhas={practicePreset}
            onPresetConsumed={() => setPracticePreset(null)}
          />
        );
      case "exam":
        return (
          <Exam
            bootstrap={bootstrap}
            majors={comps}
            presetKind={examPreset}
            onPresetConsumed={() => setExamPreset(null)}
          />
        );
      case "settings":
        return <Settings bootstrap={bootstrap} />;
    }
  };

  return (
    <div
      className="relative isolate flex min-h-screen w-full items-center justify-center gap-10 p-4 max-lg:p-0 lg:p-8"
      style={{ background: "var(--appbg)" }}
    >
      {/* ═══ V2 ambient backdrop — cinematic drifting glows + masked grid + noise.
          فقط صحنهٔ دسکتاپ؛ روی موبایل مخفی (کلاس max-lg در CSS) ═══ */}
      <div aria-hidden className="amb-glow g1 max-lg:hidden" />
      <div aria-hidden className="amb-glow g2 max-lg:hidden" />
      <div aria-hidden className="amb-glow g3 max-lg:hidden" />
      <div aria-hidden className="gridbg max-lg:hidden" />
      <div aria-hidden className="noise-veil max-lg:hidden" />

      {/* desktop side panel — product identity + trust stats (glass) */}
      <aside className="relative z-10 hidden max-w-[400px] flex-col lg:flex" aria-label="درباره مهندس‌یار V3">
        <div className="flex items-center gap-3">
          <img src={`${BASE}/app-icon.webp`} alt="آیکون مهندس‌یار" className="h-14 w-14 rounded-[1rem] shadow-lg" style={{ background: "var(--primary)" }} />
          <div>
            <h1 className="text-[20px] font-extrabold" style={{ color: dark ? "#e9edf3" : "#131a17" }}>
              مهندس‌یار
            </h1>
            <p className="text-[12px]" style={{ color: dark ? "#929fad" : "#5c6b63" }}>
              V3 — دفتر فنی آمادگی آزمون نظام مهندسی
            </p>
          </div>
        </div>
        <div className="mt-5 grid grid-cols-2 gap-2.5" aria-label="آمار کتابخانه محتوا">
          {[
            [bootstrap ? faNum(bootstrap.stats.questions) : "—", "سؤال واقعی"],
            [bootstrap ? faNum(bootstrap.stats.official) : "—", "رسمی با هویت جلسه"],
            [bootstrap ? faNum(bootstrap.stats.regulationBandTexts) : "—", "بند مقررات با متن"],
            [bootstrap ? faNum(bootstrap.stats.lessons) : "—", "درسنامه جامع"],
          ].map(([v, l]) => (
            <div
              key={l}
              className="gcard rounded-2xl border-0 p-3.5"
              style={{ borderRadius: "1rem" }}
            >
              <p className="t-kpi num grad-txt" style={{ fontSize: 19 }}>
                {v}
              </p>
              <p className="t-meta mt-0.5" style={{ color: "var(--muted-foreground)" }}>
                {l}
              </p>
            </div>
          ))}
        </div>
        <p className="mt-5 t-body-sm leading-7" style={{ color: dark ? "#929fad" : "#5c6b63" }}>
          این نسخه، معماری کامل دستور V3 را روی <b style={{ color: dark ? "#e9edf3" : "#131a17" }}>محتوای واقعی APK</b> پیاده می‌کند:
          چهار فضای کاری (داشبورد، مطالعه، تمرین، آزمون) + تنظیمات، انتخاب چند صلاحیت، نقشه راه و برنامه امروز پویا،
          موتور آزمون رسمی/جامع با زمان‌سنج مبتنی بر زمان واقعی، هویت منبع هر سؤال (رسمی/تألیفی + جلسه + شماره)،
          مرورگر مقررات با متن واقعی بندها، اشتباهات و نشانک‌ها، جستجوی سراسری و دارک‌مود کامل.
        </p>
        <p className="mt-4 t-meta leading-5" style={{ color: dark ? "#5d6b78" : "#93a39a" }}>
          {bootstrap && bootstrap.stats.reviewRequired > 0
            ? `${bootstrap.stats.reviewRequired} محتوا در داده اصلی پرچم «نیازمند بازبینی» دارد و بدون پنهان‌کاری با برچسب نمایش داده می‌شود.`
            : ""}
        </p>
      </aside>

      {/* phone — full-bleed on real mobile, glass-framed on desktop */}
      <div className={`${dark ? "dark " : ""}relative z-10 w-full max-w-full lg:w-auto`}>
        <div
          className="phone-bezel frame-h relative w-full overflow-hidden max-lg:rounded-none max-lg:border-0 lg:w-[400px] lg:max-w-full lg:rounded-[3.4rem] lg:border-[11px]"
          style={{
            borderColor: "rgba(6,12,10,0.9)",
            background: "var(--phbez)",
            boxShadow: "var(--shadow-float), inset 0 0 0 1.2px var(--border-strong)",
          }}
          role="region"
          aria-label="اپ مهندس‌یار"
        >
          <div className="absolute left-1/2 top-0 z-30 hidden h-6 w-32 -translate-x-1/2 rounded-b-2xl lg:block" style={{ background: "#060a08" }} aria-hidden />
          <div className="app-screen flex h-full flex-col">
            {/* status bar (desktop frame chrome only) */}
            <div className="hidden items-center justify-between px-6 pb-1 pt-3 text-[11px] font-medium select-none lg:flex" style={{ background: "var(--statusbar)", color: "#c9e8d8" }}>
              <span className="num">۲۱:۴۵</span>
              <span className="opacity-80">MHY V3 · GLASS</span>
            </div>

            {!profile.onboarded ? (
              <div className="flex-1 overflow-hidden max-lg:pt-[env(safe-area-inset-top)]">
                <Onboarding
                  bootstrap={bootstrap}
                  bootLoading={bootLoading}
                  onRetryBoot={retryBoot}
                  onDone={() => setTab("dashboard")}
                />
              </div>
            ) : (
              <>
                {/* attention bar — isolated exam surface (شکاف ۳ بریف) */}
                {examActive && (
                  <div aria-hidden style={{ height: 3, background: "linear-gradient(90deg, var(--warning), var(--danger), var(--warning))", flexShrink: 0 }} />
                )}
                {/* tab content — fast meaningful transition (§4/§22) */}
                <div className="relative flex-1 overflow-hidden">
                  <AnimatePresence mode="wait" initial={false}>
                    <motion.div
                      key={tab}
                      className="absolute inset-0 flex flex-col"
                      initial={reduceMotion ? false : { opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={reduceMotion ? undefined : { opacity: 0, y: -6 }}
                      transition={{ duration: 0.22, ease: [0.2, 0.8, 0.2, 1] }}
                    >
                      {tabContent(tab)}
                    </motion.div>
                  </AnimatePresence>
                </div>

                {/* floating glass bottom tab bar — V2 signature (hidden during exam isolation) */}
                {!examActive && (
                  <nav
                    aria-label="ناوبری اصلی"
                    className="bnav mx-3 mb-3 shrink-0"
                    style={{ marginBottom: "max(0.75rem, env(safe-area-inset-bottom))" }}
                  >
                  <div className="flex items-stretch justify-around px-1 py-1.5">
                    {TABS.map(({ id, label, icon: Icon }) => {
                      const active = id === tab;
                      return (
                        <button
                          key={id}
                          onClick={() => setTab(id)}
                          aria-label={label}
                          aria-current={active ? "page" : undefined}
                          className="press relative flex min-h-[54px] min-w-[56px] flex-col items-center justify-center gap-0.5 rounded-xl px-2"
                          style={{ color: active ? "var(--primary)" : "var(--muted-foreground)" }}
                        >
                          {active && (
                            <motion.span
                              layoutId="nav-pill"
                              className="absolute inset-0 rounded-xl"
                              style={{ background: "var(--primary-soft)", boxShadow: "0 0 18px var(--glow1)" }}
                              transition={{ type: "spring", stiffness: 500, damping: 38 }}
                              aria-hidden
                            />
                          )}
                          <span className="relative" aria-hidden>
                            <Icon size={21} strokeWidth={active ? 2.4 : 1.9} />
                            {active && (
                              <motion.span
                                layoutId="nav-dot"
                                className="absolute -bottom-1 left-1/2 h-1.5 w-1.5 -translate-x-1/2 rounded-full"
                                style={{ background: "var(--primary)", boxShadow: "0 0 10px var(--glow1)" }}
                                transition={{ type: "spring", stiffness: 500, damping: 38 }}
                              />
                            )}
                          </span>
                          <span className="relative text-[10px] leading-none" style={{ fontWeight: active ? 800 : 500 }}>
                            {label}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                  </nav>
                )}
              </>
            )}

            <SearchOverlay
              open={searchOpen}
              onClose={() => setSearchOpen(false)}
              onOpenRegulation={(m) => {
                setSearchOpen(false);
                setStudyView({ kind: "regulation-reader", mabhas: m });
                setTab("study");
              }}
              onOpenQuestionPractice={() => {
                setSearchOpen(false);
                setTab("practice");
              }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
