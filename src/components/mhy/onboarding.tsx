"use client";

import { useEffect, useMemo, useState } from "react";
import type { Bootstrap } from "@/lib/mhy/server";
import { useMhy, groupDisciplines, type DisciplineGroup } from "@/lib/mhy/store";
import { faNum } from "@/lib/mhy/engines";
import { reshteBgSrc } from "@/lib/mhy/reshte";
import { Sparkles } from "lucide-react";
import type React from "react";

// ─── Onboarding — تک‌صفحه‌ای، دقیقاً مطابق فایل مرجع کاربر («نسخه کامل و مستقل اپلیکیشن.html») ───
// پس‌زمینه عکس واقعی مهندسی که با انتخاب هر رشته زنده عوض می‌شود · نام · حباب‌های رشته ·
// صلاحیت چندانتخابی (یک یا چند) · دکمه گرادیان طلایی «شروع و ورود به داشبورد».
// داده‌ها همیشه از bootstrap واقعی می‌آیند (بدون عدد هاردکد — §9.2).

const BG_FALLBACK = "civil";

/** short bubble label — exactly like the reference file (برق / مکانیک) */
const SHORT_LABEL: Record<string, string> = { ELEC: "برق", MECH: "مکانیک" };

function shortTitle(g: DisciplineGroup): string {
  return SHORT_LABEL[g.code] ?? g.title;
}

export default function Onboarding({
  bootstrap,
  bootLoading = false,
  onRetryBoot,
  onDone,
}: {
  bootstrap: Bootstrap | null;
  bootLoading?: boolean;
  onRetryBoot?: () => void;
  onDone: () => void;
}) {
  const { theme, completeOnboarding } = useMhy();

  const groups = useMemo(() => groupDisciplines(bootstrap?.disciplines, bootstrap?.disciplineStats), [bootstrap]);

  // رشته پیش‌فرض = عمران (مطابق فایل مرجع DEFAULT_STATE.discipline)
  const defaultGroup = useMemo(
    () => groups.find((g) => g.code === "CIVIL") ?? groups[0] ?? null,
    [groups]
  );

  const [groupCode, setGroupCode] = useState<string | null>(null);
  const [name, setName] = useState("");
  const [comps, setComps] = useState<string[]>([]);
  const [error, setError] = useState("");

  // resolve "system" theme exactly like the reference file's applyTheme()
  const [sysDark, setSysDark] = useState(false);
  useEffect(() => {
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const f = () => setSysDark(mq.matches);
    f();
    mq.addEventListener("change", f);
    return () => mq.removeEventListener("change", f);
  }, []);
  const dark = theme === "dark" || (theme === "system" && sysDark);

  const group = groups.find((g) => g.code === groupCode) ?? defaultGroup;
  const isSingle = !!group && group.items.length === 1;

  // گروه تک‌آزمون → صلاحیتِ همان یک آیتم خودکار انتخاب می‌شود
  useEffect(() => {
    if (group && group.items.length === 1) setComps([group.items[0].majorCode]);
    else setComps([]);
    setError("");
  }, [group?.code]); // eslint-disable-line react-hooks/exhaustive-deps

  const toggleComp = (code: string) => {
    setError("");
    setComps((c) => (c.includes(code) ? c.filter((x) => x !== code) : [...c, code]));
  };

  const finish = () => {
    if (!group) return;
    if (!comps.length) {
      setError("لطفاً حداقل یک صلاحیت آزمون انتخاب کنید.");
      return;
    }
    completeOnboarding({
      name: name.trim(),
      disciplineGroup: group.code,
      disciplineTitle: group.title,
      competencies: comps,
      activeCompetency: comps.length === 1 ? comps[0] : null,
      targetExam: null,
      targetExamDate: null,
    });
    onDone();
  };

  // ── palette — exact tokens of the reference file (dark & light) ──
  // V3.1: شفافیت بیشتر طبق درخواست کاربر — پس‌زمینهٔ عکس مهندسی از پشت شیشه دیده می‌شود
  const C = dark
    ? {
        textMain: "#FDF8F3",
        textMuted: "rgba(253,248,243,0.75)",
        gold: "#F3D266",
        emerald: "#4BD19E",
        emeraldSoft: "rgba(75,209,158,0.14)",
        cardBg: "rgba(255,255,255,0.09)",
        cardBorder: "rgba(255,255,255,0.20)",
        cardFlatBg: "rgba(255,255,255,0.06)",
        cardShadow: "0 14px 32px -14px rgba(0,0,0,0.45)",
        blur: "blur(22px) saturate(1.35)",
        overlay:
          "linear-gradient(180deg, rgba(15,23,21,0.50) 0%, rgba(15,23,21,0.68) 55%, rgba(15,23,21,0.86) 100%)",
        orbIdleBg: "rgba(255,255,255,0.15)",
        orbIdleColor: "#FFFFFF",
        orbIdleBorder: "rgba(255,255,255,0.32)",
        inputBg: "rgba(255,255,255,0.07)",
        inputBorder: "rgba(255,255,255,0.20)",
        errorBg: "rgba(244,63,94,0.20)",
        errorBorder: "rgba(251,113,133,0.40)",
        errorText: "#FDA4AF",
      }
    : {
        textMain: "#182722",
        textMuted: "#52665E",
        gold: "#B8722C",
        emerald: "#0E9F6E",
        emeraldSoft: "rgba(47,179,128,0.14)",
        cardBg: "rgba(255,255,255,0.56)",
        cardBorder: "rgba(24,52,42,0.14)",
        cardFlatBg: "rgba(255,255,255,0.42)",
        cardShadow: "0 10px 28px -12px rgba(24,39,34,0.18)",
        blur: "blur(14px) saturate(1.3)",
        overlay:
          "linear-gradient(180deg, rgba(245,246,244,0.55) 0%, rgba(245,246,244,0.72) 55%, rgba(245,246,244,0.88) 100%)",
        orbIdleBg: "rgba(255,255,255,0.34)",
        orbIdleColor: "#3D2E24",
        orbIdleBorder: "rgba(255,255,255,0.72)",
        inputBg: "rgba(255,255,255,0.46)",
        inputBorder: "rgba(24,52,42,0.16)",
        errorBg: "rgba(244,63,94,0.12)",
        errorBorder: "rgba(244,63,94,0.35)",
        errorText: "#BE123C",
      };

  const bgSrc = reshteBgSrc(group?.code) ?? reshteBgSrc(BG_FALLBACK);

  const card = (extra?: React.CSSProperties): React.CSSProperties => ({
    background: C.cardBg,
    border: `1px solid ${C.cardBorder}`,
    boxShadow: C.cardShadow,
    backdropFilter: C.blur,
    WebkitBackdropFilter: C.blur,
    ...extra,
  });

  return (
    <div className="relative flex h-full flex-col overflow-hidden" style={{ background: "#0F1715" }}>
      <style>{`
        @keyframes onbFadeUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
        .onb-anim { animation: onbFadeUp .34s cubic-bezier(.22,1,.36,1) both; }
        @keyframes onbBgIn { from { opacity: 0; transform: scale(1.015); } to { opacity: 1; transform: none; } }
        .onb-bg-in { animation: onbBgIn .45s ease both; }
        .onb-scroll::-webkit-scrollbar { display: none; }
        .onb-scroll { -ms-overflow-style: none; scrollbar-width: none; }
      `}</style>

      {/* ── پس‌زمینه عکس مهندسی — با انتخاب رشته زنده عوض می‌شود (طبق فایل مرجع) ── */}
      <div className="absolute inset-0 z-0 overflow-hidden" aria-hidden>
        {bgSrc && (
          <img
            key={group?.code ?? BG_FALLBACK}
            src={bgSrc}
            alt=""
            className="onb-bg-in h-full w-full object-cover"
            style={{ objectPosition: "center" }}
          />
        )}
        <div className="absolute inset-0" style={{ background: C.overlay }} />
      </div>

      {/* ── محتوا ── */}
      <div
        className="onb-scroll relative z-10 flex flex-1 flex-col justify-between gap-6 overflow-y-auto px-6 py-8"
        style={{ color: C.textMain }}
      >
        <div className="space-y-6">
          {/* Header */}
          <div className="onb-anim space-y-2 pt-2 text-center">
            <div
              className="inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-[11px]"
              style={{
                background: C.cardFlatBg,
                border: `1px solid ${C.cardBorder}`,
                color: C.gold,
                backdropFilter: C.blur,
                WebkitBackdropFilter: C.blur,
              }}
            >
              <Sparkles size={13} />
              <span>آزمون نظام مهندسی ۱۴۰۵</span>
            </div>
            <h1 className="text-xl font-medium tracking-tight">خوش آمدید، مهندس</h1>
            <p className="text-xs font-light leading-6" style={{ color: C.textMuted }}>
              برای شخصی‌سازی مباحث، آزمون‌ها و پس‌زمینه برنامه، مشخصات خود را وارد کنید.
            </p>
          </div>

          {/* Name Input */}
          <div className="onb-anim space-y-2 rounded-[24px] p-4" style={card()}>
            <label htmlFor="onb-name-input" className="block text-xs font-medium" style={{ color: C.textMain }}>
              نام و نام خانوادگی
            </label>
            <input
              id="onb-name-input"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="مثلاً: علی رضایی"
              aria-label="نام و نام خانوادگی"
              className="w-full rounded-2xl px-4 py-3 text-xs font-light outline-none"
              style={{
                background: C.inputBg,
                border: `1px solid ${C.inputBorder}`,
                color: C.textMain,
              }}
            />
          </div>

          {/* Discipline Bubbles */}
          <div className="onb-anim space-y-3 rounded-[24px] p-4" style={card()}>
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium" style={{ color: C.textMain }}>رشته مهندسی</span>
              <span className="text-[10px] font-light" style={{ color: C.gold }}>
                {group ? shortTitle(group) : "—"}
              </span>
            </div>
            <div className="flex flex-wrap justify-center gap-2">
              {groups.map((g) => {
                const active = group?.code === g.code;
                return (
                  <button
                    key={g.code}
                    type="button"
                    onClick={() => setGroupCode(g.code)}
                    aria-pressed={active}
                    className="tap-scale rounded-full px-4 py-2 text-xs"
                    style={
                      active
                        ? {
                            background: "rgba(255,255,255,0.94)",
                            color: "#2D221B",
                            fontWeight: 500,
                            boxShadow: "0 14px 34px -8px rgba(0,0,0,0.28)",
                            transform: "scale(1.06)",
                            border: "1px solid rgba(255,255,255,0.4)",
                          }
                        : {
                            background: C.orbIdleBg,
                            color: C.orbIdleColor,
                            fontWeight: 300,
                            border: `1px solid ${C.orbIdleBorder}`,
                            backdropFilter: "blur(16px)",
                            WebkitBackdropFilter: "blur(16px)",
                          }
                    }
                  >
                    {shortTitle(g)}
                  </button>
                );
              })}
              {!groups.length && (
                <div className="space-y-3 py-4 text-center">
                  {bootLoading ? (
                    <>
                      <div
                        className="mx-auto h-7 w-7 animate-spin rounded-full border-[3px] border-transparent"
                        style={{ borderTopColor: C.emerald, borderInlineStartColor: C.emerald }}
                        role="status"
                        aria-label="در حال بارگذاری"
                      />
                      <p className="text-xs font-light" style={{ color: C.textMuted }}>
                        در حال بارگذاری رشته‌ها…
                      </p>
                    </>
                  ) : (
                    <>
                      <p className="text-xs font-light leading-5" style={{ color: C.textMuted }}>
                        بارگذاری فهرست رشته‌ها ناموفق بود — اتصال را بررسی کنید
                      </p>
                      <button
                        type="button"
                        onClick={onRetryBoot}
                        className="tap-scale rounded-full px-5 py-2 text-xs"
                        style={{
                          background: C.emeraldSoft,
                          border: `1px solid ${C.emerald}66`,
                          color: C.emerald,
                          fontWeight: 500,
                        }}
                      >
                        تلاش دوباره
                      </button>
                    </>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* Competencies — یک یا چند انتخاب (مطابق فایل مرجع) */}
          {group && (
            <div className="onb-anim space-y-3 rounded-[24px] p-4" style={card()}>
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium" style={{ color: C.textMain }}>صلاحیت آزمون</span>
                <span className="text-[10px] font-light" style={{ color: C.textMuted }}>
                  {isSingle ? "تک‌آزمون" : "انتخاب یک یا چند مورد"}
                </span>
              </div>
              {isSingle ? (
                <div
                  className="rounded-2xl px-4 py-3 text-center text-xs font-medium"
                  style={{ border: `1px solid ${C.emerald}66`, background: C.emeraldSoft, color: C.emerald }}
                >
                  این رشته تنها دارای یک آزمون یکپارچه است
                </div>
              ) : (
                <div className="grid grid-cols-3 gap-2">
                  {group.items.map((c) => {
                    const active = comps.includes(c.majorCode);
                    return (
                      <button
                        key={c.majorCode}
                        type="button"
                        onClick={() => toggleComp(c.majorCode)}
                        aria-pressed={active}
                        className="tap-scale rounded-2xl py-2.5 text-xs"
                        style={
                          active
                            ? { border: `1px solid ${C.emerald}`, background: C.emeraldSoft, color: C.emerald, fontWeight: 500 }
                            : {
                                border: `1px solid ${C.cardBorder}`,
                                background: C.cardFlatBg,
                                color: C.textMuted,
                                fontWeight: 300,
                                backdropFilter: "blur(10px)",
                                WebkitBackdropFilter: "blur(10px)",
                              }
                        }
                      >
                        {c.competency}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          )}

          {error && (
            <div
              role="alert"
              className="rounded-2xl px-4 py-2.5 text-center text-xs"
              style={{ background: C.errorBg, border: `1px solid ${C.errorBorder}`, color: C.errorText }}
            >
              {error}
            </div>
          )}
        </div>

        {/* Submit — گرادیان طلایی مرجع */}
        <button
          type="button"
          onClick={finish}
          disabled={!group}
          className="tap-scale w-full rounded-2xl py-3.5 text-xs font-semibold"
          style={{
            background: "linear-gradient(90deg, #F3D266 0%, #EE9245 100%)",
            color: "#1A241E",
            boxShadow: "0 12px 30px -10px rgba(238,146,69,0.55)",
            opacity: !group ? 0.55 : 1,
          }}
        >
          شروع و ورود به داشبورد ←
        </button>

        {bootstrap && (
          <p className="num text-center text-[10px] font-light" style={{ color: C.textMuted }}>
            {faNum(bootstrap.stats.questions)} سؤال واقعی · {faNum(bootstrap.stats.official)} رسمی · بدون نیاز به اینترنت
          </p>
        )}
      </div>
    </div>
  );
}
