"use client";

import { useMemo, useState } from "react";
import {
  fa,
  QUESTIONS,
  QUIZ_MODE_LABEL,
  SUBJECTS,
  type QuizMode,
} from "@/lib/preview-data";
import {
  X,
  Timer,
  Check,
  ChevronLeft,
  Lightbulb,
  RotateCcw,
  Trophy,
  FileQuestion,
  BookOpenCheck,
  MessageSquareText,
} from "lucide-react";

type Stage = "setup" | "run" | "result";

const MODE_META: Record<
  QuizMode,
  { icon: React.ElementType; desc: string }
> = {
  standard: { icon: FileQuestion, desc: "پرسش‌های چهارگزینه‌ای کلاسیک" },
  problem: { icon: BookOpenCheck, desc: "تمرکز بر محاسبات و مسائل" },
  story: { icon: MessageSquareText, desc: "سناریوهای واقعی کارگاه و پروژه" },
};

export default function QuizScreen({
  initialSubject,
}: {
  initialSubject: string | null;
}) {
  const [stage, setStage] = useState<Stage>("setup");
  const [subject, setSubject] = useState<string | null>(initialSubject ?? null);
  const [mode, setMode] = useState<QuizMode>("standard");
  const [count, setCount] = useState(5);
  const [qIndex, setQIndex] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [answers, setAnswers] = useState<(number | null)[]>([]);

  const questions = useMemo(() => {
    const pool = subject ? QUESTIONS.filter((q) => q.subject === subject) : QUESTIONS;
    const src = pool.length >= 2 ? pool : QUESTIONS;
    return src.slice(0, Math.min(count, src.length));
  }, [stage, subject, count]);

  const start = () => {
    setQIndex(0);
    setAnswers([]);
    setPicked(null);
    setStage("run");
  };

  const q = questions[qIndex];
  const correctCount = answers.filter(
    (a, i) => a !== null && questions[i] && a === questions[i].answer
  ).length;

  const pick = (i: number) => {
    if (picked !== null) return;
    setPicked(i);
    setAnswers((prev) => {
      const next = [...prev];
      next[qIndex] = i;
      return next;
    });
  };

  const next = () => {
    if (qIndex + 1 >= questions.length) setStage("result");
    else {
      setQIndex((i) => i + 1);
      setPicked(null);
    }
  };

  /* ─────────── setup ─────────── */
  if (stage === "setup") {
    const available = subject
      ? QUESTIONS.filter((x) => x.subject === subject).length
      : QUESTIONS.length;
    return (
      <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
        <h1 className="pt-4 text-[19px] font-extrabold" style={{ color: "var(--foreground)" }}>
          تنظیمات آزمون
        </h1>
        <p className="mt-0.5 text-[12px]" style={{ color: "var(--muted-foreground)" }}>
          آزمون سفارشی بساز و شروع کن
        </p>

        <h2 className="mb-2.5 mt-5 text-[14px] font-bold" style={{ color: "var(--foreground)" }}>
          مبحث
        </h2>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setSubject(null)}
            className="min-h-[38px] rounded-full border px-3.5 text-[12.5px] font-bold transition-colors"
            style={{
              background: subject === null ? "var(--primary)" : "var(--card)",
              color: subject === null ? "var(--primary-foreground)" : "var(--muted-foreground)",
              borderColor: subject === null ? "var(--primary)" : "var(--border)",
            }}
          >
            همه مباحث
          </button>
          {SUBJECTS.filter((s) => QUESTIONS.some((q) => q.subject === s.name)).map((s) => {
            const on = subject === s.name;
            return (
              <button
                key={s.id}
                onClick={() => setSubject(s.name)}
                className="min-h-[38px] rounded-full border px-3.5 text-[12.5px] font-bold transition-colors"
                style={{
                  background: on ? "var(--primary)" : "var(--card)",
                  color: on ? "var(--primary-foreground)" : "var(--muted-foreground)",
                  borderColor: on ? "var(--primary)" : "var(--border)",
                }}
              >
                {s.name}
              </button>
            );
          })}
        </div>

        <h2 className="mb-2.5 mt-5 text-[14px] font-bold" style={{ color: "var(--foreground)" }}>
          نوع آزمون
        </h2>
        <div className="space-y-2">
          {(Object.keys(QUIZ_MODE_LABEL) as QuizMode[]).map((m) => {
            const on = mode === m;
            const Icon = MODE_META[m].icon;
            return (
              <button
                key={m}
                onClick={() => setMode(m)}
                className="flex min-h-[62px] w-full items-center gap-3 rounded-2xl border p-3.5 text-right transition-colors"
                style={{
                  background: on ? "var(--primary-soft)" : "var(--card)",
                  borderColor: on ? "var(--primary)" : "var(--border)",
                }}
                aria-pressed={on}
              >
                <Icon
                  size={22}
                  style={{ color: on ? "var(--primary)" : "var(--muted-foreground)" }}
                />
                <div className="flex-1">
                  <p className="text-[13.5px] font-bold" style={{ color: "var(--foreground)" }}>
                    {QUIZ_MODE_LABEL[m]}
                  </p>
                  <p className="text-[11px]" style={{ color: "var(--muted-foreground)" }}>
                    {MODE_META[m].desc}
                  </p>
                </div>
                <div
                  className="flex h-5 w-5 items-center justify-center rounded-full border-2"
                  style={{
                    borderColor: on ? "var(--primary)" : "var(--border)",
                  }}
                  aria-hidden="true"
                >
                  {on && (
                    <div
                      className="h-2.5 w-2.5 rounded-full"
                      style={{ background: "var(--primary)" }}
                    />
                  )}
                </div>
              </button>
            );
          })}
        </div>

        <h2 className="mb-2.5 mt-5 text-[14px] font-bold" style={{ color: "var(--foreground)" }}>
          تعداد سوال
        </h2>
        <div className="flex gap-2">
          {[5, 10, 20].map((c) => (
            <button
              key={c}
              onClick={() => setCount(c)}
              className="min-h-[42px] flex-1 rounded-xl border text-[13px] font-bold transition-colors"
              style={{
                background: count === c ? "var(--primary)" : "var(--card)",
                color: count === c ? "var(--primary-foreground)" : "var(--muted-foreground)",
                borderColor: count === c ? "var(--primary)" : "var(--border)",
              }}
            >
              {fa(c)} سوال
            </button>
          ))}
        </div>

        <p className="mt-4 text-center text-[11.5px]" style={{ color: "var(--muted-foreground)" }}>
          {subject ? `${subject} · ` : ""}
          {fa(Math.max(available, 6))} سوال موجود در این فیلتر
        </p>

        <button
          onClick={start}
          className="mt-4 min-h-[52px] w-full rounded-2xl text-[15px] font-bold transition-transform active:scale-[0.99]"
          style={{ background: "var(--primary)", color: "var(--primary-foreground)" }}
        >
          شروع آزمون
        </button>
      </div>
    );
  }

  /* ─────────── result ─────────── */
  if (stage === "result") {
    const pct = Math.round((correctCount / questions.length) * 100);
    const passed = pct >= 60;
    return (
      <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
        <div className="flex flex-col items-center pt-8 text-center">
          <div
            className="pop-in relative flex h-36 w-36 items-center justify-center rounded-full"
            style={{
              background: `conic-gradient(${passed ? "var(--success)" : "var(--danger)"} ${pct * 3.6}deg, var(--muted) 0deg)`,
            }}
            role="img"
            aria-label={`نمره: ${fa(pct)} درصد`}
          >
            <div
              className="flex h-[116px] w-[116px] flex-col items-center justify-center rounded-full"
              style={{ background: "var(--card)" }}
            >
              <span className="text-[30px] font-extrabold" style={{ color: "var(--foreground)" }}>
                ٪{fa(pct)}
              </span>
              <span className="text-[11px]" style={{ color: "var(--muted-foreground)" }}>
                نمره آزمون
              </span>
            </div>
          </div>
          <h1 className="mt-5 text-[18px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {passed ? "آفرین! عملکرد خوبی داشتید 🎉" : "تلاش کنید! بار دیگر تمرین کنید 💪"}
          </h1>
          <p className="mt-1.5 text-[12.5px]" style={{ color: "var(--muted-foreground)" }}>
            {subject ?? "همه مباحث"} · {QUIZ_MODE_LABEL[mode]}
          </p>
        </div>

        <div className="mt-6 grid grid-cols-3 gap-2.5">
          {[
            { label: "پاسخ درست", value: fa(correctCount), color: "var(--success)", bg: "var(--success-soft)" },
            {
              label: "پاسخ نادرست",
              value: fa(questions.length - correctCount),
              color: "var(--danger)",
              bg: "var(--danger-soft)",
            },
            { label: "زمان", value: "۴:۲۲", color: "var(--warning)", bg: "var(--warning-soft)" },
          ].map((s) => (
            <div
              key={s.label}
              className="rounded-2xl p-3 text-center"
              style={{ background: s.bg }}
            >
              <p className="text-[19px] font-extrabold" style={{ color: s.color }}>
                {s.value}
              </p>
              <p className="mt-0.5 text-[10.5px]" style={{ color: s.color, opacity: 0.85 }}>
                {s.label}
              </p>
            </div>
          ))}
        </div>

        {/* per-question review */}
        <h2 className="mb-2 mt-6 text-[14px] font-bold" style={{ color: "var(--foreground)" }}>
          مرور پاسخ‌ها
        </h2>
        <div className="space-y-2">
          {questions.map((qq, i) => {
            const a = answers[i];
            const ok = a === qq.answer;
            return (
              <div
                key={qq.id}
                className="flex items-center gap-3 rounded-xl border p-3"
                style={{ background: "var(--card)", borderColor: "var(--border)" }}
              >
                <div
                  className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full"
                  style={{
                    background: ok ? "var(--success-soft)" : "var(--danger-soft)",
                    color: ok ? "var(--success)" : "var(--danger)",
                  }}
                >
                  {ok ? <Check size={15} /> : <X size={15} />}
                </div>
                <p
                  className="flex-1 truncate text-[12.5px]"
                  style={{ color: "var(--foreground)" }}
                  title={qq.text}
                >
                  {qq.text}
                </p>
                <span className="shrink-0 text-[10.5px]" style={{ color: "var(--muted-foreground)" }}>
                  سوال {fa(i + 1)}
                </span>
              </div>
            );
          })}
        </div>

        <div className="mt-6 flex gap-2.5">
          <button
            onClick={start}
            className="flex min-h-[50px] flex-1 items-center justify-center gap-2 rounded-2xl text-[14px] font-bold"
            style={{ background: "var(--primary)", color: "var(--primary-foreground)" }}
          >
            <RotateCcw size={17} />
            تمرین مجدد
          </button>
          <button
            onClick={() => setStage("setup")}
            className="min-h-[50px] flex-1 rounded-2xl border text-[14px] font-bold"
            style={{ background: "var(--card)", color: "var(--foreground)", borderColor: "var(--border)" }}
          >
            آزمون جدید
          </button>
        </div>
      </div>
    );
  }

  /* ─────────── run ─────────── */
  const answered = qIndex + (picked !== null ? 1 : 0);
  return (
    <div className="flex flex-1 flex-col screen-in">
      {/* header */}
      <div
        className="flex items-center justify-between border-b px-4 py-3"
        style={{ borderColor: "var(--border)", background: "var(--card)" }}
      >
        <button
          onClick={() => setStage("setup")}
          aria-label="بستن آزمون"
          className="flex h-11 w-11 items-center justify-center rounded-xl"
          style={{ color: "var(--muted-foreground)" }}
        >
          <X size={20} />
        </button>
        <div className="text-center">
          <p className="text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
            {subject ?? "همه مباحث"} · {QUIZ_MODE_LABEL[q.mode]}
          </p>
          <p className="text-[10.5px]" style={{ color: "var(--muted-foreground)" }}>
            سوال {fa(qIndex + 1)} از {fa(questions.length)}
          </p>
        </div>
        <div
          className="flex items-center gap-1 rounded-full px-2.5 py-1.5 text-[11px] font-bold"
          style={{ background: "var(--warning-soft)", color: "var(--warning)" }}
          aria-label="زمان باقی‌مانده"
        >
          <Timer size={13} />
          ۰۹:۱۲
        </div>
      </div>

      {/* progress dots */}
      <div className="flex gap-1 px-4 pt-3" aria-hidden="true">
        {questions.map((_, i) => (
          <div
            key={i}
            className="h-1.5 flex-1 rounded-full transition-colors"
            style={{
              background:
                i < qIndex
                  ? "var(--primary)"
                  : i === qIndex
                    ? "var(--primary)"
                    : "var(--muted)",
              opacity: i === qIndex ? 1 : i < qIndex ? 0.9 : 1,
            }}
          />
        ))}
      </div>

      {/* question */}
      <div className="phone-scroll flex-1 overflow-y-auto px-4 pt-4">
        <div
          key={q.id}
          className="screen-in rounded-2xl border p-4"
          style={{ background: "var(--card)", borderColor: "var(--border)" }}
        >
          <p className="text-[14.5px] font-bold leading-7" style={{ color: "var(--foreground)" }}>
            {q.text}
          </p>
        </div>

        <div className="mt-3.5 space-y-2.5" role="group" aria-label="گزینه‌های پاسخ">
          {q.options.map((opt, i) => {
            const isPicked = picked === i;
            const isAnswer = q.answer === i;
            const revealed = picked !== null;
            let bg = "var(--card)";
            let border = "var(--border)";
            let fg = "var(--foreground)";
            if (revealed && isAnswer) {
              bg = "var(--success-soft)";
              border = "var(--success)";
              fg = "var(--success)";
            } else if (revealed && isPicked && !isAnswer) {
              bg = "var(--danger-soft)";
              border = "var(--danger)";
              fg = "var(--danger)";
            }
            return (
              <button
                key={i}
                onClick={() => pick(i)}
                disabled={revealed}
                aria-pressed={isPicked}
                className="flex min-h-[54px] w-full items-center gap-3 rounded-2xl border p-3.5 text-right transition-all"
                style={{ background: bg, borderColor: border, color: fg }}
              >
                <span
                  className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full border text-[12px] font-bold"
                  style={{ borderColor: border, color: fg }}
                >
                  {revealed && isAnswer ? (
                    <Check size={15} />
                  ) : revealed && isPicked ? (
                    <X size={15} />
                  ) : (
                    fa(i + 1)
                  )}
                </span>
                <span className="text-[13.5px] font-medium leading-6">{opt}</span>
              </button>
            );
          })}
        </div>

        {picked !== null && (
          <div
            className="pop-in mt-3.5 flex gap-2.5 rounded-2xl p-3.5"
            style={{ background: "var(--primary-soft)" }}
          >
            <Lightbulb size={19} className="shrink-0" style={{ color: "var(--primary)" }} />
            <div>
              <p className="text-[12px] font-bold" style={{ color: "var(--primary)" }}>
                توضیح
              </p>
              <p className="mt-1 text-[12.5px] leading-6" style={{ color: "var(--foreground)" }}>
                {q.explanation}
              </p>
            </div>
          </div>
        )}
      </div>

      {/* footer action */}
      <div className="border-t px-4 py-3" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button
          onClick={next}
          disabled={picked === null}
          className="flex min-h-[50px] w-full items-center justify-center gap-2 rounded-2xl text-[14.5px] font-bold transition-opacity"
          style={{
            background: picked === null ? "var(--muted)" : "var(--primary)",
            color: picked === null ? "var(--muted-foreground)" : "var(--primary-foreground)",
          }}
        >
          {qIndex + 1 >= questions.length ? "پایان و مشاهده کارنامه" : "بعدی ←"}
          {qIndex + 1 < questions.length && <ChevronLeft size={17} />}
        </button>
        <p className="mt-2 text-center text-[10.5px]" style={{ color: "var(--muted-foreground)" }}>
          {fa(answered)} از {fa(questions.length)} سوال پاسخ داده شد
        </p>
      </div>
    </div>
  );
}
