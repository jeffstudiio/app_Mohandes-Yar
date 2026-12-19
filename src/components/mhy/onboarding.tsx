"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useMhy } from "@/lib/mhy/store";
import { reshteBgSrc } from "@/lib/mhy/reshte";
import { Sparkles } from "lucide-react";
import type React from "react";

// ─── صفحهٔ ورود مهندس‌یار — تک‌صفحه‌ای (V3.1.1 مطابق دستور کاربر) ───
// • بج: «ویژه آزمون نظام مهندسی» (جملهٔ «آزمون نظام مهندسی ۱۴۰۵» حذف شد)
// • عنوان: «مشخصات خود را وارد کنید»
// • رشته‌ها در دو ردیف ثابت: ردیف ۱ [عمران، معماری، مکانیک، برق] — ردیف ۲ [شهرسازی، نقشه‌برداری، ترافیک]
// • صلاحیت‌ها: عمران = اجرا/نظارت/محاسبات — معماری/مکانیک/برق = اجرا/نظارت/طراحی —
//   شهرسازی/نقشه‌برداری/ترافیک = تک‌صلاحیت «آزمون یکپارچه»
// • دکمهٔ «ورود» — صفحهٔ ورود در هر بار باز شدن اپ ظاهر می‌شود و مشخصات قبلی پیش‌پر می‌شود
// پس‌زمینه عکس واقعی مهندسی که با انتخاب هر رشته زنده عوض می‌شود (طبق فایل مرجع).

type OnbComp = { label: string; major: string };
type OnbGroup = { code: string; title: string; row: 1 | 2; single?: boolean; comps: OnbComp[] };

// جدول صلاحیت‌ها — دقیقاً مطابق دستور کاربر؛ major ها کد واقعی دیتابیس هستند (§9.2).
// مکانیک/برق در دیتابیس فعلی یک کد واقعی دارند (MECH-DESIGN / ELEC-DESIGN) → هر سه صلاحیت
// به همان بانک سؤال واقعی می‌رود؛ اگر بعداً کد اجرا/نظارت به دیتابیس اضافه شود فقط همین جدول عوض می‌شود.
const ONB_GROUPS: OnbGroup[] = [
  {
    code: "CIVIL",
    title: "عمران",
    row: 1,
    comps: [
      { label: "اجرا", major: "CIVIL-EXECUTION" },
      { label: "نظارت", major: "CIVIL-SUPERVISION" },
      { label: "محاسبات", major: "CIVIL-DESIGN" },
    ],
  },
  {
    code: "ARCH",
    title: "معماری",
    row: 1,
    comps: [
      { label: "اجرا", major: "ARCH-EXECUTION" },
      { label: "نظارت", major: "ARCH-SUPERVISION" },
      { label: "طراحی", major: "ARCH-DESIGN" },
    ],
  },
  {
    code: "MECH",
    title: "مکانیک",
    row: 1,
    comps: [
      { label: "اجرا", major: "MECH-DESIGN" },
      { label: "نظارت", major: "MECH-DESIGN" },
      { label: "طراحی", major: "MECH-DESIGN" },
    ],
  },
  {
    code: "ELEC",
    title: "برق",
    row: 1,
    comps: [
      { label: "اجرا", major: "ELEC-DESIGN" },
      { label: "نظارت", major: "ELEC-DESIGN" },
      { label: "طراحی", major: "ELEC-DESIGN" },
    ],
  },
  { code: "URBAN", title: "شهرسازی", row: 2, single: true, comps: [{ label: "آزمون یکپارچه", major: "URBAN-DESIGN" }] },
  { code: "SURV", title: "نقشه‌برداری", row: 2, single: true, comps: [{ label: "آزمون یکپارچه", major: "SURV-DESIGN" }] },
  { code: "TRAFFIC", title: "ترافیک", row: 2, single: true, comps: [{ label: "آزمون یکپارچه", major: "TRAFFIC" }] },
];

const BG_FALLBACK = "civil";

/** برچسب صلاحیت‌های پروفایل‌های قدیمی (بدون competencyLabels) — وارون جدول بالا */
function labelsOfProfile(groupCode: string | null | undefined, majors: string[] | undefined): string[] {
  const g = ONB_GROUPS.find((x) => x.code === groupCode);
  if (!g || !majors?.length) return [];
  if (g.single) return [g.comps[0].label];
  return majors
    .map((m) => g.comps.find((c) => c.major === m)?.label ?? "")
    .filter(Boolean);
}

export default function Onboarding({ onDone }: { onDone: () => void }) {
  const { theme, completeOnboarding, profile } = useMhy();

  const [groupCode, setGroupCode] = useState<string | null>(null);
  const [name, setName] = useState("");
  // برچسب صلاحیت‌های انتخابی به ترتیب انتخاب — major ها از جدول ONB_GROUPS مشتق می‌شوند
  const [selected, setSelected] = useState<string[]>([]);
  const [error, setError] = useState("");

  // صفحهٔ ورود در هر باز شدن اپ ظاهر می‌شود — مشخصات کاربر قبلی پیش‌پر می‌شود (V3.1.1)
  // یک‌بار پس از اولین profile آفلاین‌شده اعمال می‌شود — rehydrate ذخیرهٔ persist ممکن است
  // بعد از mount تمام شود، پس به‌جای effect بدون dependency به خود profile وابسته است
  const prefilledRef = useRef(false);
  useEffect(() => {
    if (prefilledRef.current || !profile.onboarded) return;
    prefilledRef.current = true;
    if (profile.disciplineGroup) setGroupCode(profile.disciplineGroup);
    if (profile.name) setName(profile.name);
    const labels = profile.competencyLabels?.length
      ? profile.competencyLabels
      : labelsOfProfile(profile.disciplineGroup, profile.competencies);
    if (labels.length) setSelected(labels);
  }, [profile]);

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

  const group = ONB_GROUPS.find((g) => g.code === groupCode) ?? ONB_GROUPS[0];
  const isSingle = !!group.single;

  // صلاحیت‌های نهایی — گروه تک‌آزمون خودکار انتخاب می‌شود؛ بقیه از انتخاب کاربر
  // (major یکتا به ترتیب انتخاب — مکانیک/برق چون هر سه صلاحیت به یک بانک می‌روند dedup می‌شوند)
  const picked = useMemo(() => {
    if (group.single) return { majors: [group.comps[0].major], labels: [group.comps[0].label] };
    const majors: string[] = [];
    const labels: string[] = [];
    for (const l of selected) {
      const c = group.comps.find((x) => x.label === l);
      if (!c || majors.includes(c.major)) continue;
      majors.push(c.major);
      labels.push(c.label);
    }
    return { majors, labels };
  }, [group, selected]);

  const pickGroup = (code: string) => {
    setError("");
    if (code === groupCode) return;
    setGroupCode(code);
    setSelected([]); // رشتهٔ تازه → انتخاب صلاحیت از نو
  };

  const toggleComp = (label: string) => {
    setError("");
    setSelected((s) => (s.includes(label) ? s.filter((x) => x !== label) : [...s, label]));
  };

  const finish = () => {
    if (!picked.majors.length) {
      setError("لطفاً حداقل یک صلاحیت آزمون انتخاب کنید.");
      return;
    }
    completeOnboarding({
      name: name.trim(),
      disciplineGroup: group.code,
      disciplineTitle: group.title,
      competencies: picked.majors,
      competencyLabels: picked.labels,
      activeCompetency: picked.majors.length === 1 ? picked.majors[0] : null,
      // تنظیمات آزمون قبلی حفظ می‌شود — «ورود» روزانه نباید تاریخ آزمون را پاک کند (V3.1.1)
      targetExam: profile.targetExam ?? null,
      targetExamDate: profile.targetExamDate ?? null,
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

  const bgSrc = reshteBgSrc(group.code) ?? reshteBgSrc(BG_FALLBACK);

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
            key={group.code}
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
          {/* Header — بج و عنوان جدید (دستور کاربر V3.1.1) */}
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
              <span>ویژه آزمون نظام مهندسی</span>
            </div>
            <h1 className="text-xl font-medium tracking-tight">مشخصات خود را وارد کنید</h1>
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

          {/* Discipline Bubbles — دو ردیف ثابت (دستور کاربر V3.1.1):
              ردیف ۱: عمران · معماری · مکانیک · برق — ردیف ۲: شهرسازی · نقشه‌برداری · ترافیک */}
          <div className="onb-anim space-y-3 rounded-[24px] p-4" style={card()}>
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium" style={{ color: C.textMain }}>رشته مهندسی</span>
              <span className="text-[10px] font-light" style={{ color: C.gold }}>
                {group.title}
              </span>
            </div>
            <div className="space-y-2">
              {([1, 2] as const).map((row) => (
                <div key={row} className={row === 1 ? "grid grid-cols-4 gap-2" : "grid grid-cols-3 gap-2"}>
                  {ONB_GROUPS.filter((g) => g.row === row).map((g) => {
                    const active = group.code === g.code;
                    return (
                      <button
                        key={g.code}
                        type="button"
                        onClick={() => pickGroup(g.code)}
                        aria-pressed={active}
                        className="tap-scale w-full rounded-full px-1 py-2 text-center text-[11px]"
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
                        {g.title}
                      </button>
                    );
                  })}
                </div>
              ))}
            </div>
          </div>

          {/* Competencies — عمران: اجرا/نظارت/محاسبات · معماری/مکانیک/برق: اجرا/نظارت/طراحی ·
              شهرسازی/نقشه‌برداری/ترافیک: تک‌صلاحیت «آزمون یکپارچه» (دستور کاربر V3.1.1) */}
          <div className="onb-anim space-y-3 rounded-[24px] p-4" style={card()}>
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium" style={{ color: C.textMain }}>صلاحیت آزمون</span>
              <span className="text-[10px] font-light" style={{ color: C.textMuted }}>
                {isSingle ? "تک‌صلاحیت" : "انتخاب یک یا چند مورد"}
              </span>
            </div>
            {isSingle ? (
              <div
                className="rounded-2xl px-4 py-3 text-center text-xs font-bold"
                style={{ border: `1px solid ${C.emerald}66`, background: C.emeraldSoft, color: C.emerald }}
              >
                آزمون یکپارچه — این رشته تنها یک صلاحیت دارد
              </div>
            ) : (
              <div className="grid grid-cols-3 gap-2" data-testid="onb-comps">
                {group.comps.map((c) => {
                  const active = selected.includes(c.label);
                  return (
                    <button
                      key={c.label}
                      type="button"
                      onClick={() => toggleComp(c.label)}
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
                      {c.label}
                    </button>
                  );
                })}
              </div>
            )}
          </div>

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

        {/* Submit — گرادیان طلایی مرجع، فقط «ورود» (دستور کاربر V3.1.1) */}
        <button
          type="button"
          onClick={finish}
          className="tap-scale w-full rounded-2xl py-3.5 text-xs font-semibold"
          style={{
            background: "linear-gradient(90deg, #F3D266 0%, #EE9245 100%)",
            color: "#1A241E",
            boxShadow: "0 12px 30px -10px rgba(238,146,69,0.55)",
          }}
        >
          ورود
        </button>
      </div>
    </div>
  );
}
