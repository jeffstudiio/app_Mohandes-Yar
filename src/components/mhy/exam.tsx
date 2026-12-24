"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import type { Bootstrap, MhyQuestion } from "@/lib/mhy/server";
import { api } from "@/lib/mhy/api";
import { useMhy, mabhasTitle, type ExamDraft } from "@/lib/mhy/store";
import { useExamRuntime } from "@/lib/mhy/exam-runtime";
import { faNum, scoreAttempt, generateComprehensive, remainingSec, type ExamAttempt, type AttemptItem, type QLite } from "@/lib/mhy/engines";
import {
  fetchOfficialArchive,
  fetchExamQuestions,
  archiveTree,
  groupByDiscipline,
  keyScore,
  keyAnswerOf,
  examImagePath,
  type OfficialExam,
  type OfficialArchive,
  type ExamQuestions,
} from "@/lib/mhy/official-exams";
import { reshteThumbSrc } from "@/lib/mhy/reshte";
import { Card, SectionHeader, EmptyState, Btn, SourceBadge, ReviewFlagBadge, MabhasChip, SearchField, LoadingBlock, MeterRows, ProgressRing, SegmentedControl, TechFrame, Eyebrow, CompareCard, DenseRow, DenseList, MabhasCover, Modal, BottomSheet, TrendChart } from "./ui";
import { QuestionRunner } from "./question-runner";
import {
  ShieldCheck,
  Zap,
  Layers,
  Timer,
  AlertCircle,
  ChevronLeft,
  Check,
  CheckCheck,
  X,
  Flag,
  ClipboardList,
  RotateCcw,
  ArrowUpRight,
  ArrowDownRight,
  History,
  Play,
  FileWarning,
  BookOpen,
  FileText,
  CalendarDays,
  Ban,
} from "lucide-react";

/** مرز قبولی آزمون‌های نظام مهندسی — ۵۰٪ (مستند بریف/تحلیل معماری) */
export const PASS_MARK = 50;

type EView =
  | { kind: "root" }
  | { kind: "official-archive" }
  | { kind: "custom" }
  | { kind: "run"; qids: number[]; mode: "OFFICIAL" | "QUICK" | "CUSTOM" | "COMPREHENSIVE"; title: string; durationMin: number; resume?: ExamDraft }
  | { kind: "result"; attempt: ExamAttempt }
  | { kind: "key-run"; examId: string; from: "root" | "archive"; resume?: ExamDraft | null; review?: { selections: Record<number, number>; attempt: ExamAttempt } | null }
  | { kind: "key-result"; examId: string; attempt: ExamAttempt; selections: Record<number, number> };

export default function Exam({
  bootstrap,
  majors,
  presetKind,
  onPresetConsumed,
}: {
  bootstrap: Bootstrap | null;
  majors: string[];
  presetKind: "official" | "quick" | "comprehensive" | null;
  onPresetConsumed: () => void;
}) {
  const [view, setView] = useState<EView>({ kind: "root" });
  const examDraft = useMhy((s) => s.examDraft);
  const setExamDraft = useMhy((s) => s.setExamDraft);
  const archive = useOfficialArchive();

  useEffect(() => {
    if (!presetKind) return;
    const t = setTimeout(() => {
      if (presetKind === "official") setView({ kind: "official-archive" });
      else if (presetKind === "quick") {
        api.questionsForMajors(majors, { limit: 10 })
          .then((j) => setView({ kind: "run", qids: (j.items ?? []).map((q: MhyQuestion) => q.id), mode: "QUICK", title: "آزمون سریع", durationMin: 15 }))
          .catch(() => setView({ kind: "root" }));
      } else if (presetKind === "comprehensive") setView({ kind: "custom" });
      onPresetConsumed();
    }, 0);
    return () => clearTimeout(t);
  }, [presetKind]);

  if (view.kind === "run") {
    return <ExamRunner {...view} majors={majors} onExit={() => setView({ kind: "root" })} onFinish={(a) => setView({ kind: "result", attempt: a })} />;
  }
  if (view.kind === "result") {
    return (
      <ExamResult
        attempt={view.attempt}
        onHome={() => setView({ kind: "root" })}
        onReview={() =>
          setView({ kind: "run", qids: view.attempt.items.map((i) => i.qid), mode: view.attempt.kind, title: `مرور ${view.attempt.title}`, durationMin: 0 })
        }
      />
    );
  }
  if (view.kind === "key-run") {
    return (
      <KeyExamView
        examId={view.examId}
        resume={view.resume ?? null}
        review={view.review ?? null}
        onExit={() => setView({ kind: "root" })}
        onExitToResult={() =>
          view.review
            ? setView({ kind: "key-result", examId: view.examId, attempt: view.review.attempt, selections: view.review.selections })
            : setView({ kind: "official-archive" })
        }
        onFinish={(attempt, selections) => setView({ kind: "key-result", examId: view.examId, attempt, selections })}
      />
    );
  }
  if (view.kind === "key-result") {
    return (
      <KeyExamResultView
        examId={view.examId}
        attempt={view.attempt}
        selections={view.selections}
        onHome={() => setView({ kind: "official-archive" })}
        onReview={(sel, att) => setView({ kind: "key-run", examId: view.examId, from: "archive", review: { selections: sel, attempt: att } })}
      />
    );
  }
  if (view.kind === "official-archive") {
    return (
      <OfficialArchiveView
        onBack={() => setView({ kind: "root" })}
        startExam={(examId) => setView({ kind: "key-run", examId, from: "archive" })}
      />
    );
  }
  if (view.kind === "custom") {
    return <CustomExam bootstrap={bootstrap} majors={majors} onBack={() => setView({ kind: "root" })} onStart={(qids, title, min, mode) => setView({ kind: "run", qids, mode, title, durationMin: min })} />;
  }

  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      <h1 className="t-title pt-4">آزمون</h1>
      <p className="t-caption mt-0.5" style={{ color: "var(--muted-foreground)" }}>
        آیا برای آزمون آماده‌ام؟
      </p>

      {/* بازیابی آزمون ناتمام — ذخیره لحظه‌ای (شکاف ۲ بریف) */}
      {examDraft && examDraft.qids.length > 0 && (
        <div
          className="mt-4 rounded-3xl border p-4"
          role="status"
          style={{ background: "var(--card)", borderColor: "var(--warning)", borderWidth: 1 }}
        >
          <div className="flex items-start gap-3">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl" style={{ background: "var(--warning-soft)", color: "var(--warning)" }}>
              <FileWarning size={19} />
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-extrabold" style={{ color: "var(--foreground)" }}>
                آزمون ناتمام شناسایی شد
              </p>
              <p className="num t-caption mt-0.5 leading-5" style={{ color: "var(--muted-foreground)" }}>
                {examDraft.title} · سؤال {faNum(examDraft.idx + 1)} از {faNum(examDraft.qids.length)} ·{" "}
                {faNum(Object.keys(examDraft.selections).length)} پاسخ ثبت‌شده
                {examDraft.durationMin > 0 ? ` · ${faNum(Math.max(0, Math.round((examDraft.durationMin * 60000 - (Date.now() - examDraft.startedAt)) / 60000)))} دقیقه زمان باقی‌مانده` : ""}
              </p>
              <div className="mt-3 flex gap-2">
                <div className="flex-1">
                  <Btn
                    full
                    size="sm"
                    onClick={() =>
                      examDraft.mode === "OFFICIAL_KEY"
                        ? setView({ kind: "key-run", examId: examDraft.keyExamId ?? "", from: "root", resume: examDraft })
                        : setView({
                            kind: "run",
                            qids: examDraft.qids,
                            mode: examDraft.mode,
                            title: examDraft.title,
                            durationMin: examDraft.durationMin,
                            resume: examDraft,
                          })
                    }
                  >
                    <Play size={14} />
                    ادامه آزمون
                  </Btn>
                </div>
                <Btn variant="secondary" size="sm" onClick={() => setExamDraft(null)} ariaLabel="کنار گذاشتن آزمون ناتمام">
                  کنار گذاشتن
                </Btn>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="mt-4 space-y-2.5">
        <Card onClick={() => setView({ kind: "official-archive" })} ariaLabel="آزمون‌های رسمی" elevated>
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl" style={{ background: "var(--grad-hero)", color: "#fff" }}>
              <ShieldCheck size={21} />
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>
                آزمون‌های رسمی
              </p>
              <p className="num mt-0.5 t-caption" style={{ color: "var(--muted-foreground)" }}>
                {archive
                  ? archive.exams.length
                    ? `${faNum(archive.exams.length)} آزمون رسمی · به تفکیک سال، دوره، رشته و صلاحیت`
                    : "آرشیو رسمی خالی است — به‌زودی دوره‌های جدید" 
                  : "آرشیو دوره‌های رسمی ورود به حرفه"}
              </p>
            </div>
            <ChevronLeft size={17} style={{ color: "var(--muted-foreground)" }} />
          </div>
        </Card>
        <Card onClick={() => setView({ kind: "custom" })} ariaLabel="آزمون جامع و سفارشی">
          <div className="flex items-center gap-3">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl" style={{ background: "var(--success-soft)", color: "var(--success)" }}>
              <Layers size={21} />
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>
                آزمون جامع / سفارشی
              </p>
              <p className="t-caption mt-0.5" style={{ color: "var(--muted-foreground)" }}>
                پوشش متوازن مباحث با مولد قاعده‌محور
              </p>
            </div>
            <ChevronLeft size={17} style={{ color: "var(--muted-foreground)" }} />
          </div>
        </Card>
      </div>

      <SectionHeader title="آزمون سریع" />
      <div className="grid grid-cols-3 gap-2.5">
        {[5, 10, 20].map((n) => (
          <QuickCard key={n} n={n} majors={majors} onStart={(qids) => setView({ kind: "run", qids, mode: "QUICK", title: `آزمون سریع ${faNum(n)} سؤالی`, durationMin: Math.max(5, Math.round(n * 1.2)) })} />
        ))}
      </div>

      <SectionHeader title="تاریخچه آزمون‌ها" />
      <AttemptHistory />
    </div>
  );
}

function QuickCard({ n, majors, onStart }: { n: number; majors: string[]; onStart: (qids: number[]) => void }) {
  const [busy, setBusy] = useState(false);
  return (
    <button
      onClick={async () => {
        if (busy) return;
        setBusy(true);
        try {
          const j = await api.questionsForMajors(majors, { limit: n });
          onStart((j.items ?? []).map((q: MhyQuestion) => q.id));
        } finally {
          setBusy(false);
        }
      }}
      className="press flex min-h-[70px] flex-col items-center justify-center gap-1 rounded-2xl border"
      style={{ background: "var(--card)", borderColor: "var(--border)" }}
    >
      <Zap size={17} style={{ color: "var(--primary)" }} />
      <span className="num text-[12px] font-extrabold" style={{ color: "var(--foreground)" }}>
        {faNum(n)} سؤال
      </span>
    </button>
  );
}

/* ═══════════════════════════════════════════════════════════════════════════
   V3.7.0 — آرشیو آزمون‌های رسمی ورود به حرفه
   ساختار (دستور کاربر): سال ← دوره ← رشته ← صلاحیت ← سوالات
   منبع داده: db/official-exams.json (کلید رسمی + مشخصات جلد دفترچه)
   دفترچهٔ سؤالات: صفحات اسکن‌شدهٔ PDF رسمی (public/exams/<id>/)
   تصحیح: بر پایهٔ کلید رسمی + نمرهٔ منفی ۱/۳ طبق تذکرات دفترچه
   ═══════════════════════════════════════════════════════════════════════════ */

function useOfficialArchive(): OfficialArchive | null {
  const [archive, setArchive] = useState<OfficialArchive | null>(null);
  useEffect(() => {
    let ok = true;
    fetchOfficialArchive().then((a) => {
      if (ok) setArchive(a);
    });
    return () => {
      ok = false;
    };
  }, []);
  return archive;
}

function keyExamTitle(e: OfficialExam): string {
  const base = e.qualification ? `${e.discipline} — ${e.qualification}` : e.officialTitle;
  return `${base} · ${e.period} ${faNum(e.year)}`;
}

const faDate = (d: string) => faNum(d);

/* ── مرورگر آرشیو: سال ← دوره ← رشته ← صلاحیت ← جزئیات آزمون ── */
type ArchiveNav =
  | { step: "years" }
  | { step: "periods"; year: number }
  | { step: "disciplines"; year: number; period: string }
  | { step: "exams"; year: number; period: string; disc: string };

function OfficialArchiveView({
  onBack,
  startExam,
}: {
  onBack: () => void;
  startExam: (examId: string) => void;
}) {
  const archive = useOfficialArchive();
  const { officialSessionsSeen } = useMhy();
  const [nav, setNav] = useState<ArchiveNav>({ step: "years" });
  const [detailExam, setDetailExam] = useState<OfficialExam | null>(null);
  const [keySheet, setKeySheet] = useState(false);
  const [paperSheet, setPaperSheet] = useState(false);

  if (!archive) return <LoadingBlock label="آماده‌سازی آرشیو آزمون‌های رسمی…" />;
  const exams = archive.exams;
  if (!exams.length) {
    return (
      <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
        <ArchiveHeader title="آرشیو آزمون‌های رسمی" onBack={onBack} />
        <EmptyState
          icon={ShieldCheck}
          title="هنوز آزمونی در آرشیو رسمی نیست"
          desc="دوره‌های برگزاری به تفکیک سال، دوره، رشته و صلاحیت همین‌جا اضافه می‌شوند."
          action={{ label: "بازگشت", onClick: onBack }}
        />
      </div>
    );
  }

  if (detailExam) {
    return (
      <KeyExamDetail
        exam={detailExam}
        done={officialSessionsSeen.includes(detailExam.id)}
        onBack={() => setDetailExam(null)}
        startExam={() => startExam(detailExam.id)}
        keySheet={keySheet}
        setKeySheet={setKeySheet}
        paperSheet={paperSheet}
        setPaperSheet={setPaperSheet}
      />
    );
  }

  const years = archiveTree(exams);
  const stepBack = () => {
    if (nav.step === "periods") setNav({ step: "years" });
    else if (nav.step === "disciplines") setNav({ step: "periods", year: nav.year });
    else if (nav.step === "exams") setNav({ step: "disciplines", year: nav.year, period: nav.period });
    else onBack();
  };

  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      <ArchiveHeader title="آرشیو آزمون‌های رسمی" onBack={stepBack} />

      {nav.step === "years" && (
        <>
          <p className="t-caption mt-1 px-1" style={{ color: "var(--muted-foreground)" }}>
            کلید رسمی، مشخصات دفترچه و تصحیح دقیق — به تفکیک سال و دورهٔ برگزاری.
          </p>
          <div className="mt-3 space-y-2.5">
            {years.map((y) => {
              const count = y.periods.reduce((s, p) => s + p.exams.length, 0);
              return (
                <Card key={y.year} onClick={() => setNav({ step: "periods", year: y.year })} ariaLabel={`سال ${faNum(y.year)}`}>
                  <div className="flex items-center gap-3">
                    <div className="num flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl text-[15px] font-extrabold" style={{ background: "var(--primary-soft)", color: "var(--primary)" }}>
                      {faNum(y.year)}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>
                        سال {faNum(y.year)}
                      </p>
                      <p className="num mt-0.5 t-caption" style={{ color: "var(--muted-foreground)" }}>
                        {faNum(y.periods.length)} {y.periods.length === 1 ? "دورهٔ برگزاری" : "دورهٔ برگزاری"} · {faNum(count)} آزمون رسمی
                      </p>
                    </div>
                    <ChevronLeft size={17} style={{ color: "var(--muted-foreground)" }} />
                  </div>
                </Card>
              );
            })}
          </div>
        </>
      )}

      {nav.step === "periods" && (
        <>
          <p className="t-caption mt-1 px-1" style={{ color: "var(--muted-foreground)" }}>
            دوره‌های برگزاری سال {faNum(nav.year)} — هر دوره شامل چند رشته و صلاحیت است.
          </p>
          <div className="mt-3 space-y-2.5">
            {years
              .find((y) => y.year === nav.year)!
              .periods.map((p) => {
                const dates = [...new Set(p.exams.map((e) => e.examDate))].sort();
                return (
                  <Card key={p.period} onClick={() => setNav({ step: "disciplines", year: nav.year, period: p.period })} ariaLabel={`دورهٔ ${p.period}`}>
                    <div className="flex items-center gap-3">
                      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl" style={{ background: "var(--success-soft)", color: "var(--success)" }}>
                        <CalendarDays size={20} />
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-[14px] font-extrabold" style={{ color: "var(--foreground)" }}>
                          دورهٔ {p.period} {faNum(nav.year)}
                        </p>
                        <p className="num mt-0.5 t-caption" style={{ color: "var(--muted-foreground)" }}>
                          {faNum(p.exams.length)} آزمون · تاریخ برگزاری {dates.map(faDate).join(" و ")}
                        </p>
                      </div>
                      <ChevronLeft size={17} style={{ color: "var(--muted-foreground)" }} />
                    </div>
                  </Card>
                );
              })}
          </div>
        </>
      )}

      {nav.step === "disciplines" && (
        <>
          <p className="t-caption mt-1 px-1" style={{ color: "var(--muted-foreground)" }}>
            رشته‌های دورهٔ {nav.period} {faNum(nav.year)} — برای رسیدن به صلاحیت‌ها انتخاب کنید.
          </p>
          <div className="mt-3 rounded-2xl border px-4" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
            <DenseList>
              {groupByDiscipline(
                years.find((y) => y.year === nav.year)!.periods.find((p) => p.period === nav.period)!.exams
              ).map((g) => {
                const thumb = reshteThumbSrc(g.code);
                return (
                  <DenseRow
                    key={g.code}
                    glyph={
                      thumb ? (
                        <img src={thumb} alt={g.title} className="h-10 w-10 shrink-0 rounded-xl object-cover" loading="lazy" />
                      ) : (
                        <span className="flex h-10 w-10 items-center justify-center" style={{ color: "var(--muted-foreground)" }}>
                          <ClipboardList size={18} />
                        </span>
                      )
                    }
                    title={<span style={{ color: "var(--foreground)" }}>{g.title}</span>}
                    desc={
                      <span className="num">
                        {faNum(g.exams.length)} {g.exams.length === 1 ? "آزمون" : "آزمون"}
                        {g.exams.some((e) => e.qualification)
                          ? ` · ${g.exams.filter((e) => e.qualification).map((e) => e.qualification).join("، ")}`
                          : ""}
                      </span>
                    }
                    right={<ChevronLeft size={16} style={{ color: "var(--muted-foreground)" }} />}
                    onClick={() => setNav({ step: "exams", year: nav.year, period: nav.period, disc: g.code })}
                  />
                );
              })}
            </DenseList>
          </div>
        </>
      )}

      {nav.step === "exams" && (
        <>
          <p className="t-caption mt-1 px-1" style={{ color: "var(--muted-foreground)" }}>
            صلاحیت‌های این رشته در دورهٔ {nav.period} {faNum(nav.year)} — انتخاب آزمون برای مشاهدهٔ مشخصات، کلید و تصحیح.
          </p>
          <div className="mt-3 rounded-2xl border px-4" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
            <DenseList>
              {groupByDiscipline(
                years.find((y) => y.year === nav.year)!.periods.find((p) => p.period === nav.period)!.exams
              )
                .find((g) => g.code === nav.disc)!
                .exams.map((e) => {
                  const done = officialSessionsSeen.includes(e.id);
                  return (
                    <DenseRow
                      key={e.id}
                      glyph={
                        <span className="num flex h-10 w-10 items-center justify-center" style={{ color: "var(--muted-foreground)", borderRight: "1px solid var(--border)", paddingLeft: 8 }}>
                          <FileText size={18} />
                        </span>
                      }
                      title={<span style={{ color: "var(--foreground)" }}>{e.qualification ?? e.officialTitle}</span>}
                      desc={
                        <span className="num">
                          {faNum(e.questionCount)} سؤال · {faNum(e.durationMin)} دقیقه{e.series ? ` · سری ${e.series}` : ""} · کلید رسمی
                        </span>
                      }
                      right={
                        <span className="flex shrink-0 items-center gap-1.5">
                          {done && (
                            <span className="num inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold" style={{ background: "var(--success-soft)", color: "var(--success)" }}>
                              <Check size={10} strokeWidth={3} />
                              برگزار‌شده
                            </span>
                          )}
                          <ChevronLeft size={16} style={{ color: "var(--muted-foreground)" }} />
                        </span>
                      }
                      onClick={() => setDetailExam(e)}
                    />
                  );
                })}
            </DenseList>
          </div>
        </>
      )}
    </div>
  );
}

function ArchiveHeader({ title, onBack }: { title: string; onBack?: () => void }) {
  return (
    <div className="flex items-center gap-2 px-1 pt-4">
      {onBack ? (
        <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
        </button>
      ) : (
        <span className="w-11" />
      )}
      <h1 className="flex-1 text-[16px] font-extrabold" style={{ color: "var(--foreground)" }}>
        {title}
      </h1>
    </div>
  );
}

/* ── صفحهٔ جزئیات آزمون رسمی — مشخصات دفترچه + کلید + دفترچه + شروع ── */
function KeyExamDetail({
  exam,
  done,
  onBack,
  startExam,
  keySheet,
  setKeySheet,
  paperSheet,
  setPaperSheet,
}: {
  exam: OfficialExam;
  done: boolean;
  onBack: () => void;
  startExam: () => void;
  keySheet: boolean;
  setKeySheet: (v: boolean) => void;
  paperSheet: boolean;
  setPaperSheet: (v: boolean) => void;
}) {
  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      <div className="flex items-center gap-2 pt-4">
        <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
        </button>
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-[16px] font-extrabold" style={{ color: "var(--foreground)" }}>
            {exam.qualification ?? exam.officialTitle}
          </h1>
          <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
            {exam.discipline} · دورهٔ {exam.period} {faNum(exam.year)}
          </p>
        </div>
        {done && (
          <span className="num inline-flex shrink-0 items-center gap-1 rounded-full px-2 py-1 text-[10px] font-bold" style={{ background: "var(--success-soft)", color: "var(--success)" }}>
            <Check size={10} strokeWidth={3} />
            برگزار‌شده
          </span>
        )}
      </div>

      {/* مشخصات رسمی دفترچه — عیناً از جلد و کلید رسمی */}
      <TechFrame className="tech-glow blueprint-grid mt-3 rounded-3xl border px-4 pb-4 pt-4" style={{ background: "var(--surface)", borderColor: "var(--border)" }}>
        <Eyebrow tone="copper">مشخصات آزمون — از جلد دفترچهٔ رسمی</Eyebrow>
        <div className="mt-3 divide-y" style={{ borderColor: "var(--border)" }}>
          {[
            { l: "عنوان رسمی", v: exam.officialTitle, num: false },
            { l: "تاریخ برگزاری", v: faDate(exam.examDate), num: true },
            { l: "تعداد سؤال", v: `${faNum(exam.questionCount)} سؤال`, num: true },
            { l: "زمان پاسخگویی", v: `${faNum(exam.durationMin)} دقیقه`, num: true },
            { l: "سری دفترچه", v: exam.series ? `سری ${exam.series}` : "بدون سری روی کلید", num: false },
            { l: "سؤالات حذف‌شده در کلید", v: exam.cancelled.length ? exam.cancelled.map((c) => faNum(c)).join("، ") : "ندارد", num: true },
            { l: "برگزارکننده", v: exam.organizer, num: false },
          ].map((r) => (
            <div key={r.l} className="flex items-start justify-between gap-3 py-2.5">
              <span className="t-caption shrink-0" style={{ color: "var(--muted-foreground)" }}>
                {r.l}
              </span>
              <span className={`text-left text-[12.5px] font-bold ${r.num ? "num" : ""}`} style={{ color: "var(--foreground)" }}>
                {r.v}
              </span>
            </div>
          ))}
        </div>
        <div className="mt-2 flex items-start gap-2 rounded-xl p-3" style={{ background: "var(--warning-soft)" }}>
          <AlertCircle size={14} style={{ color: "var(--warning)" }} className="mt-0.5 shrink-0" />
          <p className="t-caption leading-5" style={{ color: "var(--warning)" }}>
            طبق تذکرات دفترچه: به پاسخ‌های اشتباه یا بیش از یک انتخاب، {faNum(1)}/۳ نمرهٔ منفی تعلق می‌گیرد. سؤالات حذف‌شدهٔ کلید در تصحیح لحاظ نمی‌شوند.
          </p>
        </div>
      </TechFrame>

      <div className="mt-4 space-y-2.5">
        <Btn full size="lg" onClick={startExam} aria-label="شروع آزمون">
          <Play size={17} />
          شروع آزمون
        </Btn>
        <div className="flex gap-2.5">
          <div className="flex-1">
            <Btn full variant="secondary" onClick={() => setKeySheet(true)}>
              <FileText size={15} />
              کلید رسمی
            </Btn>
          </div>
          <div className="flex-1">
            <Btn full variant="secondary" onClick={() => setPaperSheet(true)}>
              <BookOpen size={15} />
              دفترچهٔ سؤالات
            </Btn>
          </div>
        </div>
      </div>

      <BottomSheet open={keySheet} onClose={() => setKeySheet(false)} title="کلید رسمی آزمون" ariaLabel="کلید رسمی">
        <KeySheetGrid exam={exam} selections={null} />
        <p className="t-caption mt-3 leading-5" style={{ color: "var(--muted-foreground)" }}>
          کلید عیناً از برگهٔ رسمی «کلید سوالات» استخراج شده؛ سلول‌های «حذف» یعنی آن سؤال در تصحیح رسمی کنار گذاشته شده است.
        </p>
      </BottomSheet>

      <BottomSheet open={paperSheet} onClose={() => setPaperSheet(false)} title="دفترچهٔ سؤالات" ariaLabel="دفترچهٔ سؤالات">
        <PaperView exam={exam} />
      </BottomSheet>
    </div>
  );
}

/* ── شبکهٔ کلید رسمی — ۶ ستون، سؤالات حذف‌شده متمایز ── */
function KeySheetGrid({ exam, selections }: { exam: OfficialExam; selections: Record<number, number> | null }) {
  const cancelledSet = new Set(exam.cancelled);
  return (
    <div className="mt-1 grid grid-cols-6 gap-1.5" role="table" aria-label="کلید رسمی سوالات">
      {Array.from({ length: exam.questionCount }, (_, i) => i + 1).map((q) => {
        const cancelled = cancelledSet.has(q);
        const key = keyAnswerOf(exam, q);
        const sel = selections?.[q];
        const right = selections != null && !cancelled && sel != null && sel === key;
        const wrong = selections != null && !cancelled && sel != null && sel !== key;
        return (
          <div
            key={q}
            className={`num flex flex-col items-center rounded-lg border py-1.5 text-[10.5px] font-bold ${cancelled ? "opacity-70" : ""}`}
            style={{
              background: cancelled ? "var(--muted)" : right ? "var(--success-soft)" : wrong ? "var(--danger-soft)" : "var(--surface)",
              borderColor: cancelled ? "var(--border)" : right ? "var(--success)" : wrong ? "var(--danger)" : "var(--border)",
              color: cancelled ? "var(--muted-foreground)" : right ? "var(--success)" : wrong ? "var(--danger)" : "var(--foreground)",
              borderStyle: cancelled ? "dashed" : "solid",
            }}
            aria-label={`سوال ${q}: ${cancelled ? "حذف‌شده" : `پاسخ ${key}`}`}
          >
            <span>{faNum(q)}</span>
            <span>{cancelled ? "حذف" : faNum(key ?? 0)}</span>
          </div>
        );
      })}
    </div>
  );
}

/* ── نمایشگر دفترچهٔ سؤالات — صفحات اسکن رسمی، lazy + prefetch ── */
function PaperView({ exam }: { exam: OfficialExam }) {
  const [page, setPage] = useState(0);
  const pages = exam.paperPages;
  const img = page < pages.length ? pages[page] : null;
  useEffect(() => {
    // prefetch صفحهٔ بعد — ورق‌زدن روان حتی روی شبکهٔ ضعیف
    if (page + 1 < pages.length) {
      const im = new Image();
      im.src = examImagePath(pages[page + 1]);
    }
  }, [page, pages]);
  if (!img) return null;
  return (
    <div>
      <div className="phone-scroll no-scrollbar max-h-[52vh] overflow-y-auto rounded-2xl border" style={{ borderColor: "var(--border)", background: "var(--surface)" }}>
        <img
          src={examImagePath(img)}
          alt={`صفحهٔ ${page + 1} دفترچهٔ ${exam.officialTitle}`}
          loading="lazy"
          className="w-full"
          style={{ display: "block" }}
        />
      </div>
      <div className="mt-3 flex items-center justify-between gap-2">
        <Btn variant="secondary" size="sm" onClick={() => setPage((p) => Math.min(pages.length - 1, p + 1))} disabled={page >= pages.length - 1}>
          صفحهٔ بعد
          <ChevronLeft size={15} />
        </Btn>
        <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
          صفحهٔ {faNum(page + 1)} از {faNum(pages.length)}
        </span>
        <Btn variant="secondary" size="sm" onClick={() => setPage((p) => Math.max(0, p - 1))} disabled={page === 0}>
          <ChevronLeft size={15} style={{ transform: "rotate(180deg)" }} />
          صفحهٔ قبل
        </Btn>
      </div>
    </div>
  );
}

/* ── resolves exam from archive then mounts the runner ── */
function KeyExamView({
  examId,
  resume,
  review,
  onExit,
  onExitToResult,
  onFinish,
}: {
  examId: string;
  resume: ExamDraft | null;
  review: { selections: Record<number, number>; attempt: ExamAttempt } | null;
  onExit: () => void;
  onExitToResult: () => void;
  onFinish: (attempt: ExamAttempt, selections: Record<number, number>) => void;
}) {
  const [exam, setExam] = useState<OfficialExam | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let ok = true;
    fetchOfficialArchive().then((a) => {
      if (!ok) return;
      const e = a.exams.find((x) => x.id === examId) ?? null;
      if (e) setExam(e);
      else setFailed(true);
    });
    return () => {
      ok = false;
    };
  }, [examId]);
  if (failed)
    return (
      <EmptyState
        icon={AlertCircle}
        title="آزمون رسمی پیدا نشد"
        desc="این آزمون در آرشیو رسمی موجود نیست."
        action={{ label: "بازگشت", onClick: onExit }}
      />
    );
  if (!exam) return <LoadingBlock label="آماده‌سازی آزمون رسمی…" />;
  return <KeyExamRunner exam={exam} resume={resume} review={review} onExit={onExit} onExitToResult={onExitToResult} onFinish={onFinish} />;
}

/* ── رانر آزمون رسمی — V3.8.0: سؤالات تایپی (پیش‌فرض) + دفترچهٔ اصلی تصویری ──
   سه حالت: typed = متن سؤال + گزینه‌ها زیر آن (رونویسی رسمی) | paper = دفترچهٔ اسکن | sheet = پاسخ‌برگ عمومی (فقط وقتی متن تایپی موجود نیست) */
function KeyExamRunner({
  exam,
  resume,
  review,
  onExit,
  onExitToResult,
  onFinish,
}: {
  exam: OfficialExam;
  resume: ExamDraft | null;
  review: { selections: Record<number, number>; attempt: ExamAttempt } | null;
  onExit: () => void;
  onExitToResult: () => void;
  onFinish: (attempt: ExamAttempt, selections: Record<number, number>) => void;
}) {
  const isReview = review != null;
  const durationMin = isReview ? 0 : exam.durationMin;
  const [mode, setMode] = useState<"typed" | "paper" | "sheet">("typed");
  const [typed, setTyped] = useState<ExamQuestions | null>(null);
  const [typedState, setTypedState] = useState<"loading" | "ready" | "failed">("loading");
  const [paperPage, setPaperPage] = useState(0);
  const [idx, setIdx] = useState(resume?.idx ?? 0);
  const [selections, setSelections] = useState<Record<number, number>>(review?.selections ?? resume?.selections ?? {});
  const [marked, setMarked] = useState<Set<number>>(new Set(resume?.marked ?? []));
  const [startedAt] = useState(() => review ? 0 : resume?.startedAt ?? Date.now());
  const [left, setLeft] = useState(
    durationMin === 0 ? 0 : resume ? Math.max(0, exam.durationMin * 60 - Math.floor((Date.now() - resume.startedAt) / 1000)) : exam.durationMin * 60
  );
  const [reviewOpen, setReviewOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [exitOpen, setExitOpen] = useState(false);
  const submittedRef = useRef(false);
  const submitRef = useRef<(() => void) | null>(null);
  const setExamDraft = useMhy((s) => s.setExamDraft);
  const markSessionSeen = useMhy((s) => s.markSessionSeen);
  const addAttempt = useMhy((s) => s.addAttempt);
  const setExamActive = useExamRuntime((s) => s.setActive);

  // سؤالات تایپی دفترچهٔ رسمی — lazy + کش آفلاین؛ نبود فایل → حالت پاسخ‌برگ عمومی
  useEffect(() => {
    let ok = true;
    setTypedState("loading");
    setTyped(null);
    fetchExamQuestions(exam.id).then((d) => {
      if (!ok) return;
      if (d) {
        setTyped(d);
        setTypedState("ready");
      } else {
        setTypedState("failed");
        // نبود فایل تایپی: شروع تازه → دفترچهٔ اصلی؛ مرور برگه → پاسخ‌برگ (نمای کلید و پاسخ‌ها)
        setMode((m) => (m === "typed" ? (isReview ? "sheet" : "paper") : m));
      }
    });
    return () => {
      ok = false;
    };
  }, [exam.id]);

  useEffect(() => {
    setExamActive(true);
    return () => setExamActive(false);
  }, [setExamActive]);

  // timestamp-derived countdown (same engine as the DB runner)
  useEffect(() => {
    if (durationMin === 0 || isReview) return;
    const t = setInterval(() => {
      const rem = remainingSec(startedAt, durationMin * 60);
      setLeft(rem);
      if (rem === 0) clearInterval(t);
    }, 1000);
    return () => clearInterval(t);
  }, [durationMin, startedAt, isReview]);

  // ذخیرهٔ لحظه‌ای — پیش‌نویس با کلید OFFICIAL_KEY (بازیابی از تب آزمون یا آرشیو)
  useEffect(() => {
    if (isReview || durationMin === 0) return;
    if (submittedRef.current) return;
    setExamDraft({
      qids: Array.from({ length: exam.questionCount }, (_, i) => i + 1),
      mode: "OFFICIAL_KEY",
      keyExamId: exam.id,
      title: keyExamTitle(exam),
      durationMin: exam.durationMin,
      startedAt,
      selections,
      marked: [...marked],
      idx,
      savedAt: Date.now(),
    });
  }, [selections, marked, idx, isReview, durationMin, exam, startedAt, setExamDraft]);

  // پایان زمان → ثبت خودکار
  useEffect(() => {
    if (durationMin === 0 || isReview || left > 0 || submittedRef.current) return;
    const t = setTimeout(() => submitRef.current?.(), 400);
    return () => clearTimeout(t);
  }, [left, durationMin, isReview]);

  const cancelledSet = useMemo(() => new Set(exam.cancelled), [exam]);
  const q = idx + 1;
  const typedReady = typedState === "ready" && typed != null;
  const typedQ = typedReady ? typed!.questions.find((x) => x.n === q) ?? null : null;
  /** ایندکس صفحهٔ دفترچهٔ حاوی این سؤال — از نگاشت رونویسی */
  const pageOf = (qn: number): number | null => {
    const p = typed?.qPage?.[String(qn)];
    return typeof p === "number" && p >= 0 && p < exam.paperPages.length ? p : null;
  };
  /** رفتن به دفترچهٔ اصلی روی صفحهٔ سؤال جاری */
  const goPaperFor = (qn: number) => {
    const p = pageOf(qn);
    if (p != null) setPaperPage(p);
    setMode("paper");
  };
  const gotoIdx = (i: number) => {
    setIdx(i);
    if (mode === "paper") {
      const p = pageOf(i + 1);
      if (p != null) setPaperPage(p);
    }
  };
  const answeredN = Object.keys(selections).length;
  const flaggedN = marked.size;
  const mm = String(Math.floor(left / 60)).padStart(2, "0");
  const ss = String(left % 60).padStart(2, "0");
  const warnTime = durationMin > 0 && left <= 15 * 60;
  const lowTime = durationMin > 0 && left <= 5 * 60;

  const buildAttempt = (): ExamAttempt => {
    const items: AttemptItem[] = [];
    for (let n = 1; n <= exam.questionCount; n++) {
      if (cancelledSet.has(n)) continue; // حذف‌شده‌های کلید — خارج از تصحیح
      const choice = selections[n] ?? null;
      const key = keyAnswerOf(exam, n);
      items.push({ qid: n, choice, correct: choice === null || key == null ? null : choice === key, flagged: marked.has(n) });
    }
    return {
      id: `att-key-${exam.id}-${Date.now()}`,
      kind: "OFFICIAL",
      title: keyExamTitle(exam),
      startedAt,
      finishedAt: Date.now(),
      durationSec: Math.max(1, Math.round((Date.now() - startedAt) / 1000)),
      items,
      mabhasOf: {},
    };
  };

  const submit = () => {
    if (submittedRef.current || isReview) return;
    submittedRef.current = true;
    const attempt = buildAttempt();
    markSessionSeen(exam.id);
    setExamDraft(null);
    addAttempt(attempt); // تاریخچهٔ آزمون‌ها — همان مسیر رانر بانک سؤال
    onFinish(attempt, selections);
  };
  submitRef.current = submit;

  const openExit = () => {
    if (isReview) return onExitToResult();
    return durationMin === 0 ? onExit() : setExitOpen(true);
  };

  return (
    <div className="flex flex-1 flex-col overflow-hidden screen-in">
      {/* chrome */}
      <div className="flex items-center justify-between border-b px-3 py-2.5" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button onClick={openExit} aria-label="خروج از آزمون" className="press flex h-10 w-10 items-center justify-center rounded-xl" style={{ color: "var(--danger)" }}>
          <X size={19} />
        </button>
        <div className="min-w-0 text-center">
          <p className="num truncate text-[12px] font-bold" style={{ color: "var(--foreground)" }}>
            {keyExamTitle(exam)}
          </p>
          <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
            {isReview ? "مرور برگه و کلید رسمی" : `${faNum(answeredN)} پاسخ داده شده`}
          </p>
        </div>
        {durationMin > 0 ? (
          <div
            className={`num flex items-center gap-1.5 rounded-full border px-2.5 py-1.5 text-[12px] font-extrabold ${lowTime ? "pulse-soft" : ""}`}
            style={{
              background: lowTime ? "var(--danger-soft)" : warnTime ? "var(--warning-soft)" : "var(--primary-soft)",
              color: lowTime ? "var(--danger)" : warnTime ? "var(--warning)" : "var(--primary)",
              borderColor: lowTime ? "var(--danger)" : warnTime ? "var(--warning)" : "var(--primary)",
            }}
            aria-label="زمان باقی‌مانده"
          >
            <Timer size={13} />
            {faNum(mm)}:{faNum(ss)}
          </div>
        ) : (
          <div className="w-10" />
        )}
      </div>

      {/* mode toggle — سؤالات تایپی / دفترچهٔ اصلی (پاسخ‌برگ عمومی فقط وقتی متن تایپی نیست) */}
      <div className="px-4 pt-3" style={{ background: "var(--card)" }}>
        {typedState === "failed" ? (
          <SegmentedControl
            ariaLabel="حالت آزمون"
            value={mode === "typed" ? "paper" : mode}
            onChange={(v) => setMode(v)}
            options={[
              { value: "paper" as const, label: "دفترچهٔ سؤالات", icon: BookOpen },
              { value: "sheet" as const, label: "پاسخ‌برگ", icon: ClipboardList },
            ]}
          />
        ) : (
          <SegmentedControl
            ariaLabel="حالت آزمون"
            value={mode === "sheet" ? "typed" : mode}
            onChange={(v) => (v === "paper" ? goPaperFor(idx + 1) : setMode(v))}
            options={[
              { value: "typed" as const, label: "سؤالات تایپی", icon: ClipboardList },
              { value: "paper" as const, label: "دفترچهٔ اصلی", icon: BookOpen },
            ]}
          />
        )}
      </div>

      {/* question chips strip — حالت تایپی/پاسخ‌برگ */}
      {typedState !== "loading" && mode !== "paper" && (
        <div className="phone-scroll no-scrollbar flex gap-1.5 overflow-x-auto px-4 py-2.5" style={{ background: "var(--card)" }} role="tablist" aria-label="ناوبری سوالات">
          {Array.from({ length: exam.questionCount }, (_, i) => i + 1).map((n, i) => {
            const answered = selections[n] != null;
            const flagged = marked.has(n);
            const cancelled = cancelledSet.has(n);
            const current = i === idx;
            return (
              <button
                key={n}
                onClick={() => gotoIdx(i)}
                aria-label={`سوال ${faNum(n)}${cancelled ? " حذف‌شده" : answered ? " پاسخ‌داده" : ""}${flagged ? " نشان‌گذاری‌شده" : ""}`}
                className="num relative flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-[11px] font-bold"
                style={{
                  background: current ? "var(--primary)" : cancelled ? "var(--muted)" : answered ? "var(--success-soft)" : "var(--muted)",
                  color: current ? "var(--primary-foreground)" : cancelled ? "var(--muted-foreground)" : answered ? "var(--success)" : "var(--muted-foreground)",
                  border: current ? "2px solid var(--primary)" : cancelled ? "1px dashed var(--warning)" : "1px solid var(--border)",
                }}
              >
                {faNum(n)}
                {flagged && (
                  <Flag size={8} className="absolute left-0.5 top-0.5" style={{ color: current ? "#fff" : "var(--warning)" }} fill="currentColor" />
                )}
              </button>
            );
          })}
        </div>
      )}

      {/* content */}
      {typedState === "loading" ? (
        <div className="flex min-h-0 flex-1 items-center justify-center">
          <LoadingBlock label="بارگیری سؤالات تایپی دفترچه…" />
        </div>
      ) : mode === "paper" ? (
        <div className="flex min-h-0 flex-1 flex-col px-4 pb-3">
          <div className="phone-scroll no-scrollbar flex min-h-0 flex-1 flex-col overflow-y-auto rounded-2xl border" style={{ borderColor: "var(--border)", background: "var(--surface)" }}>
            <PaperPager exam={exam} page={paperPage} onPage={setPaperPage} />
          </div>
          <p className="t-caption mt-2 text-center" style={{ color: "var(--muted-foreground)" }}>
            سؤال {faNum(idx + 1)} در دفترچه؟ برای پاسخ‌دادن به «سؤالات تایپی» برگردید یا از نوار بالا استفاده کنید.
          </p>
          <div className="mt-2 flex items-center gap-2">
            <Btn variant="secondary" size="sm" onClick={() => gotoIdx(Math.max(0, idx - 1))} disabled={idx === 0}>
              <ChevronLeft size={15} style={{ transform: "rotate(180deg)" }} />
              سؤال قبلی
            </Btn>
            <div className="flex-1">
              <Btn size="sm" full onClick={() => gotoIdx(Math.min(exam.questionCount - 1, idx + 1))} disabled={idx >= exam.questionCount - 1}>
                سؤال بعدی
                <ChevronLeft size={15} />
              </Btn>
            </div>
            {typedState === "ready" ? (
              <Btn size="sm" onClick={() => setMode("typed")}>
                سؤالات
              </Btn>
            ) : (
              <Btn size="sm" onClick={() => setMode("sheet")}>
                پاسخ‌برگ
              </Btn>
            )}
          </div>
        </div>
      ) : mode === "typed" && typedQ ? (
        <div className="phone-scroll flex min-h-0 flex-1 flex-col overflow-y-auto px-4 pb-3">
          <div className="mt-2 flex items-center justify-between rounded-2xl border px-4 py-3" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
            <span className="t-caption" style={{ color: "var(--muted-foreground)" }}>
              سؤال
            </span>
            <span className="num text-[22px] font-extrabold" style={{ color: "var(--foreground)" }}>
              {faNum(q)} <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>از {faNum(exam.questionCount)}</span>
            </span>
          </div>

          {cancelledSet.has(q) && (
            <div className="mt-3 flex items-start gap-2 rounded-xl p-3" style={{ background: "var(--warning-soft)" }}>
              <Ban size={15} style={{ color: "var(--warning)" }} className="mt-0.5 shrink-0" />
              <p className="t-caption leading-5" style={{ color: "var(--warning)" }}>
                این سؤال در کلید رسمی «حذف» شده است — پاسخ شما در تصحیح لحاظ نمی‌شود.
              </p>
            </div>
          )}

          {/* صورت سؤال — عین دفترچهٔ رسمی */}
          <div className="mt-3 rounded-2xl border px-4 py-3.5" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
            <p className="text-[14px] leading-7" style={{ color: "var(--foreground)", whiteSpace: "pre-wrap" }}>
              {typedQ.stem}
            </p>
            {typedQ.fig && pageOf(q) != null && (
              <button
                onClick={() => goPaperFor(q)}
                className="press mt-3 flex w-full items-center justify-center gap-1.5 rounded-xl border py-2 text-[11.5px] font-extrabold"
                style={{ background: "var(--primary-soft)", borderColor: "var(--primary)", color: "var(--primary)" }}
                aria-label="مشاهدهٔ شکل سؤال در دفترچهٔ اصلی"
              >
                <BookOpen size={14} />
                مشاهدهٔ شکل سؤال در دفترچهٔ اصلی
              </button>
            )}
          </div>

          <div className="mt-3 space-y-2" role="radiogroup" aria-label={`گزینه‌های سوال ${q}`}>
            {[1, 2, 3, 4].map((c) => {
              const selected = selections[q] === c;
              const key = keyAnswerOf(exam, q);
              const correct = isReview && key === c;
              const wrongSel = isReview && selected && key !== c;
              const optText = typedQ.opts[c - 1] || `گزینهٔ ${faNum(c)}`;
              return (
                <button
                  key={c}
                  onClick={() => {
                    if (isReview) return;
                    setSelections((s) => {
                      const n2 = { ...s };
                      if (selected) delete n2[q];
                      else n2[q] = c;
                      return n2;
                    });
                  }}
                  aria-pressed={selected}
                  aria-label={`گزینه ${faNum(c)}`}
                  className="press flex w-full items-center gap-3 rounded-2xl border px-4 py-3.5 text-right"
                  style={{
                    background: correct ? "var(--success-soft)" : wrongSel ? "var(--danger-soft)" : selected ? "var(--primary-soft)" : "var(--card)",
                    borderColor: correct ? "var(--success)" : wrongSel ? "var(--danger)" : selected ? "var(--primary)" : "var(--border)",
                  }}
                >
                  <span
                    className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-[14px] font-extrabold"
                    style={{
                      background: correct ? "var(--success)" : wrongSel ? "var(--danger)" : selected ? "var(--primary)" : "var(--muted)",
                      color: correct || wrongSel || selected ? "#fff" : "var(--muted-foreground)",
                    }}
                  >
                    {faNum(c)}
                  </span>
                  <span className="flex-1 text-[13px] font-bold leading-6" style={{ color: "var(--foreground)" }}>
                    {optText}
                    {isReview && correct ? " — پاسخ صحیح کلید" : ""}
                  </span>
                  {selected && !isReview && <Check size={17} style={{ color: "var(--primary)" }} strokeWidth={3} />}
                  {correct && <Check size={17} style={{ color: "var(--success)" }} strokeWidth={3} />}
                  {wrongSel && <X size={17} style={{ color: "var(--danger)" }} strokeWidth={3} />}
                </button>
              );
            })}
          </div>

          {isReview && selections[q] == null && keyAnswerOf(exam, q) != null && !cancelledSet.has(q) && (
            <p className="num t-caption mt-2" style={{ color: "var(--muted-foreground)" }}>
              پاسخ نداده‌اید — پاسخ صحیح کلید: گزینهٔ {faNum(keyAnswerOf(exam, q) ?? 0)}
            </p>
          )}

          <div className="mt-4 flex items-center gap-2">
            <Btn variant="secondary" onClick={() => gotoIdx(Math.max(0, idx - 1))} disabled={idx === 0} ariaLabel="سوال قبلی">
              قبلی
              <ChevronLeft size={16} style={{ transform: "rotate(180deg)" }} />
            </Btn>
            <div className="flex-1">
              <Btn full onClick={() => (idx + 1 >= exam.questionCount ? setReviewOpen(true) : gotoIdx(idx + 1))}>
                بعدی
                <ChevronLeft size={17} />
              </Btn>
            </div>
          </div>
        </div>
      ) : (
        <div className="phone-scroll flex min-h-0 flex-1 flex-col overflow-y-auto px-4 pb-3">
          <div className="mt-2 flex items-center justify-between rounded-2xl border px-4 py-3" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
            <span className="t-caption" style={{ color: "var(--muted-foreground)" }}>
              سؤال
            </span>
            <span className="num text-[22px] font-extrabold" style={{ color: "var(--foreground)" }}>
              {faNum(q)} <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>از {faNum(exam.questionCount)}</span>
            </span>
          </div>

          {cancelledSet.has(q) && (
            <div className="mt-3 flex items-start gap-2 rounded-xl p-3" style={{ background: "var(--warning-soft)" }}>
              <Ban size={15} style={{ color: "var(--warning)" }} className="mt-0.5 shrink-0" />
              <p className="t-caption leading-5" style={{ color: "var(--warning)" }}>
                این سؤال در کلید رسمی «حذف» شده است — پاسخ شما در تصحیح لحاظ نمی‌شود.
              </p>
            </div>
          )}

          <div className="mt-3 space-y-2" role="radiogroup" aria-label={`گزینه‌های سوال ${q}`}>
            {[1, 2, 3, 4].map((c) => {
              const selected = selections[q] === c;
              const key = keyAnswerOf(exam, q);
              const correct = isReview && key === c;
              const wrongSel = isReview && selected && key !== c;
              return (
                <button
                  key={c}
                  onClick={() => {
                    if (isReview) return;
                    setSelections((s) => {
                      const n2 = { ...s };
                      if (selected) delete n2[q];
                      else n2[q] = c;
                      return n2;
                    });
                  }}
                  aria-pressed={selected}
                  aria-label={`گزینه ${faNum(c)}`}
                  className="press num flex w-full items-center gap-3 rounded-2xl border px-4 py-3.5 text-right"
                  style={{
                    background: correct ? "var(--success-soft)" : wrongSel ? "var(--danger-soft)" : selected ? "var(--primary-soft)" : "var(--card)",
                    borderColor: correct ? "var(--success)" : wrongSel ? "var(--danger)" : selected ? "var(--primary)" : "var(--border)",
                  }}
                >
                  <span
                    className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-[14px] font-extrabold"
                    style={{
                      background: correct ? "var(--success)" : wrongSel ? "var(--danger)" : selected ? "var(--primary)" : "var(--muted)",
                      color: correct || wrongSel || selected ? "#fff" : "var(--muted-foreground)",
                    }}
                  >
                    {faNum(c)}
                  </span>
                  <span className="flex-1 text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                    گزینهٔ {faNum(c)}
                    {isReview && correct ? " — پاسخ صحیح کلید" : ""}
                  </span>
                  {selected && !isReview && <Check size={17} style={{ color: "var(--primary)" }} strokeWidth={3} />}
                  {correct && <Check size={17} style={{ color: "var(--success)" }} strokeWidth={3} />}
                  {wrongSel && <X size={17} style={{ color: "var(--danger)" }} strokeWidth={3} />}
                </button>
              );
            })}
          </div>

          {isReview && selections[q] == null && keyAnswerOf(exam, q) != null && !cancelledSet.has(q) && (
            <p className="num t-caption mt-2" style={{ color: "var(--muted-foreground)" }}>
              پاسخ نداده‌اید — پاسخ صحیح کلید: گزینهٔ {faNum(keyAnswerOf(exam, q) ?? 0)}
            </p>
          )}

          <div className="mt-4 flex items-center gap-2">
            <Btn variant="secondary" onClick={() => gotoIdx(Math.max(0, idx - 1))} disabled={idx === 0} ariaLabel="سوال قبلی">
              قبلی
              <ChevronLeft size={16} style={{ transform: "rotate(180deg)" }} />
            </Btn>
            <div className="flex-1">
              <Btn full onClick={() => (idx + 1 >= exam.questionCount ? setReviewOpen(true) : gotoIdx(idx + 1))}>
                بعدی
                <ChevronLeft size={17} />
              </Btn>
            </div>
          </div>
        </div>
      )}

      {/* action row — حالت تایپی/پاسخ‌برگ */}
      {mode !== "paper" && typedState !== "loading" && !isReview && (
        <div className="flex items-center gap-2 border-t px-4 py-3 pb-[max(0.85rem,env(safe-area-inset-bottom))]" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
          <button
            onClick={() => setMarked((s) => { const n = new Set(s); if (n.has(q)) n.delete(q); else n.add(q); return n; })}
            aria-label="علامت‌گذاری برای بازبینی"
            aria-pressed={marked.has(q)}
            className="press flex h-[47px] w-[47px] shrink-0 items-center justify-center rounded-2xl border"
            style={{
              background: marked.has(q) ? "var(--warning-soft)" : "var(--muted)",
              borderColor: marked.has(q) ? "var(--warning)" : "var(--border)",
              color: marked.has(q) ? "var(--warning)" : "var(--muted-foreground)",
            }}
          >
            <Flag size={17} fill={marked.has(q) ? "currentColor" : "none"} />
          </button>
          <button
            onClick={() => setReviewOpen(true)}
            aria-label="تحویل و مشاهدهٔ کارنامه"
            className="press flex h-[47px] w-[47px] shrink-0 items-center justify-center rounded-2xl border"
            style={{ background: "var(--primary-soft)", borderColor: "var(--primary)", color: "var(--primary)" }}
          >
            <CheckCheck size={18} />
          </button>
          <Btn variant="secondary" onClick={() => gotoIdx(Math.max(0, idx - 1))} disabled={idx === 0} ariaLabel="سوال قبلی">
            قبلی
            <ChevronLeft size={16} style={{ transform: "rotate(180deg)" }} />
          </Btn>
          <div className="flex-1">
            <Btn full onClick={() => (idx + 1 >= exam.questionCount ? setReviewOpen(true) : gotoIdx(idx + 1))}>
              بعدی
              <ChevronLeft size={17} />
            </Btn>
          </div>
        </div>
      )}

      {/* مرور نهایی قبل از ثبت */}
      <BottomSheet open={reviewOpen} onClose={() => setReviewOpen(false)} title="مرور نهایی آزمون" ariaLabel="مرور نهایی">
        <div className="flex items-stretch rounded-2xl border" style={{ background: "var(--surface)", borderColor: "var(--border)" }} role="group" aria-label="خلاصهٔ وضعیت پاسخ‌ها">
          {[
            { v: faNum(answeredN), l: "پاسخ‌داده", c: "var(--success)" },
            { v: faNum(exam.questionCount - answeredN), l: "بی‌پاسخ", c: exam.questionCount - answeredN ? "var(--warning)" : "var(--muted-foreground)" },
            { v: faNum(flaggedN), l: "نشان‌دار", c: flaggedN ? "var(--primary)" : "var(--muted-foreground)" },
            { v: faNum(exam.cancelled.length), l: "حذف کلید", c: exam.cancelled.length ? "var(--warning)" : "var(--muted-foreground)" },
          ].map((x, i) => (
            <div key={x.l} className={`flex-1 py-3 text-center ${i > 0 ? "border-r" : ""}`} style={{ borderColor: "var(--border)" }}>
              <p className="t-kpi num" style={{ fontSize: 18, color: x.c }}>
                {x.v}
              </p>
              <p className="t-meta mt-0.5" style={{ color: "var(--muted-foreground)" }}>
                {x.l}
              </p>
            </div>
          ))}
        </div>
        <div className="mt-3 grid grid-cols-10 gap-1.5">
          {Array.from({ length: exam.questionCount }, (_, i) => i + 1).map((n) => {
            const answered = selections[n] != null;
            const cancelled = cancelledSet.has(n);
            return (
              <button
                key={n}
                onClick={() => { gotoIdx(n - 1); setMode(typedState === "ready" ? "typed" : "sheet"); setReviewOpen(false); }}
                aria-label={`سوال ${faNum(n)}${cancelled ? " حذف‌شده" : answered ? " پاسخ‌داده" : " بی‌پاسخ"}`}
                className="num flex h-8 items-center justify-center rounded-md text-[10.5px] font-bold"
                style={{
                  background: cancelled ? "var(--muted)" : answered ? "var(--success-soft)" : "var(--muted)",
                  color: cancelled ? "var(--muted-foreground)" : answered ? "var(--success)" : "var(--muted-foreground)",
                  border: cancelled ? "1px dashed var(--warning)" : "1px solid var(--border)",
                }}
              >
                {faNum(n)}
              </button>
            );
          })}
        </div>
        <div className="mt-4">
          <Btn full size="lg" onClick={() => setConfirmOpen(true)}>
            ادامه و ثبت و مشاهدهٔ کارنامه
          </Btn>
        </div>
      </BottomSheet>

      {/* تایید ثبت */}
      <Modal open={confirmOpen} onClose={() => setConfirmOpen(false)} ariaLabel="تایید ثبت نهایی آزمون">
        <p className="text-center text-[15px] font-extrabold" style={{ color: "var(--foreground)" }}>
          ثبت و تصحیح با کلید رسمی؟
        </p>
        <p className="t-body-sm mt-2 text-center leading-6" style={{ color: "var(--muted-foreground)" }}>
          پاسخ‌ها با کلید رسمی همین دفترچه تصحیح می‌شود؛ سؤالات حذف‌شدهٔ کلید ({faNum(exam.cancelled.length)} سؤال) محاسبه نمی‌شوند و نمرهٔ منفی {faNum(1)}/۳ طبق تذکرات دفترچه اعمال می‌شود.
        </p>
        <div className="mt-5 flex gap-2.5">
          <Btn variant="secondary" onClick={() => setConfirmOpen(false)}>
            بازگشت به آزمون
          </Btn>
          <div className="flex-1">
            <Btn full onClick={submit}>
              ثبت نهایی و کارنامه
            </Btn>
          </div>
        </div>
      </Modal>

      {/* تایید خروج — پیش‌نویس ذخیره می‌ماند */}
      <Modal open={exitOpen} onClose={() => setExitOpen(false)} ariaLabel="تایید خروج از آزمون">
        <p className="text-center text-[15px] font-extrabold" style={{ color: "var(--foreground)" }}>
          از آزمون خارج می‌شوید؟
        </p>
        <p className="t-body-sm mt-2 text-center leading-6" style={{ color: "var(--muted-foreground)" }}>
          تایمر ادامه دارد و {faNum(answeredN)} پاسخ ثبت‌شدهٔ شما ذخیره می‌ماند؛ از تب آزمون می‌توانید همین آزمون را ادامه دهید.
        </p>
        <div className="mt-5 flex gap-2.5">
          <Btn variant="secondary" onClick={() => setExitOpen(false)}>
            ادامهٔ آزمون
          </Btn>
          <div className="flex-1">
            <Btn full variant="danger" onClick={onExit}>
              خروج و ذخیره
            </Btn>
          </div>
        </div>
      </Modal>
    </div>
  );
}

/* دفترچهٔ داخل رانر — صفحات رسمی با ناوبری صفحه؛ صفحه کنترل‌شده برای هم‌گام‌سازی سؤال↔صفحه */
function PaperPager({ exam, page, onPage }: { exam: OfficialExam; page: number; onPage: (p: number) => void }) {
  const pages = exam.paperPages;
  const safePage = Math.min(Math.max(0, page), pages.length - 1);
  useEffect(() => {
    if (safePage + 1 < pages.length) {
      const im = new Image();
      im.src = examImagePath(pages[safePage + 1]);
    }
  }, [safePage, pages]);
  if (!pages.length) {
    return (
      <p className="t-caption py-10 text-center" style={{ color: "var(--muted-foreground)" }}>
        تصاویر دفترچه در دسترس نیست.
      </p>
    );
  }
  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="min-h-0 flex-1">
        <img
          src={examImagePath(pages[safePage])}
          alt={`صفحهٔ ${safePage + 1} دفترچهٔ ${exam.officialTitle}`}
          loading="lazy"
          className="w-full"
          style={{ display: "block" }}
        />
      </div>
      <div className="sticky bottom-0 flex items-center justify-between gap-2 border-t px-3 py-2" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button
          onClick={() => onPage(Math.min(pages.length - 1, safePage + 1))}
          disabled={safePage >= pages.length - 1}
          aria-label="صفحهٔ بعد"
          className="press flex h-9 items-center gap-1 rounded-xl px-3 text-[12px] font-bold disabled:opacity-40"
          style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
        >
          بعدی
          <ChevronLeft size={14} />
        </button>
        <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
          صفحهٔ {faNum(safePage + 1)} از {faNum(pages.length)}
        </span>
        <button
          onClick={() => onPage(Math.max(0, safePage - 1))}
          disabled={safePage === 0}
          aria-label="صفحهٔ قبل"
          className="press flex h-9 items-center gap-1 rounded-xl px-3 text-[12px] font-bold disabled:opacity-40"
          style={{ background: "var(--muted)", color: "var(--foreground)" }}
        >
          <ChevronLeft size={14} style={{ transform: "rotate(180deg)" }} />
          قبلی
        </button>
      </div>
    </div>
  );
}

/* ── کارنامهٔ آزمون رسمی — درصد، نمرهٔ خام رسمی، پاسخ‌نامهٔ کامل ── */
function KeyExamResultView({
  examId,
  attempt,
  selections,
  onHome,
  onReview,
}: {
  examId: string;
  attempt: ExamAttempt;
  selections: Record<number, number>;
  onHome: () => void;
  onReview: (selections: Record<number, number>, attempt: ExamAttempt) => void;
}) {
  const [exam, setExam] = useState<OfficialExam | null>(null);
  const [revealed, setRevealed] = useState(false);
  const [keySheet, setKeySheet] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setRevealed(true), 350);
    return () => clearTimeout(t);
  }, []);
  useEffect(() => {
    let ok = true;
    fetchOfficialArchive().then((a) => {
      if (!ok) return;
      setExam(a.exams.find((x) => x.id === examId) ?? null);
    });
    return () => {
      ok = false;
    };
  }, [examId]);
  if (!exam) return <LoadingBlock label="آماده‌سازی کارنامه…" />;

  const s = keyScore(exam, selections);
  const pass = s.pctCorrect >= PASS_MARK;
  const cancelledSet = new Set(exam.cancelled);
  const rawInt = Number.isInteger(s.rawScore);
  const rawFmt = rawInt ? faNum(s.rawScore) : faNum(s.rawScore.toFixed(1)).replace(".", "٫");
  const durMin = Math.max(1, Math.round(attempt.durationSec / 60));

  return (
    <div className="phone-scroll flex-1 overflow-y-auto pb-6 screen-in">
      <TechFrame className="tech-glow blueprint-grid mx-4 mt-4 overflow-hidden rounded-3xl border" style={{ background: "var(--surface)", borderColor: "var(--border)" }}>
        <div className="flex flex-col items-center px-4 pb-5 pt-5 text-center">
          <Eyebrow tone={pass ? "accent" : "muted"}>کارنامهٔ آزمون رسمی — تصحیح با کلید رسمی</Eyebrow>
          <div className="pop-in mt-3">
            <ProgressRing
              pct={revealed ? s.pctCorrect : 0}
              size={150}
              strokeWidth={12}
              label="درصد پاسخ درست"
              color={pass ? "var(--primary)" : "var(--danger)"}
            />
          </div>
          <h1 className="t-title mt-3">{pass ? "آفرین! بالای مرز قبولی" : "پایه‌ها را محکم‌تر کنید"}</h1>
          <p className="num t-caption mt-1" style={{ color: "var(--muted-foreground)" }}>
            {keyExamTitle(exam)} · {faNum(durMin)} دقیقه · {new Date(attempt.finishedAt).toLocaleDateString("fa-IR")} · مرز قبولی ٪{faNum(PASS_MARK)}
          </p>
          <span
            className="num mt-2 inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-[11px] font-extrabold"
            style={{ background: pass ? "var(--success-soft)" : "var(--danger-soft)", color: pass ? "var(--success)" : "var(--danger)" }}
          >
            {pass ? <Check size={12} strokeWidth={3} /> : <X size={12} strokeWidth={3} />}
            {pass ? `بالای مرز قبولی — ٪${faNum(s.pctCorrect - PASS_MARK)} فاصله` : `پایین مرز قبولی — ٪${faNum(PASS_MARK - s.pctCorrect)} تا قبولی`}
          </span>
        </div>
      </TechFrame>

      {/* KPIs */}
      <div className="mx-4 mt-3 flex items-stretch rounded-2xl border" style={{ background: "var(--card)", borderColor: "var(--border)" }} role="group" aria-label="خلاصهٔ نتیجه">
        {[
          { v: faNum(s.correct), l: "درست", c: "var(--primary)" },
          { v: faNum(s.wrong), l: "نادرست", c: "var(--danger)" },
          { v: faNum(s.unanswered), l: "بی‌پاسخ", c: "var(--warning)" },
          { v: faNum(s.cancelledCount), l: "حذف کلید", c: "var(--muted-foreground)" },
        ].map((x, i) => (
          <div key={x.l} className={`flex-1 py-3 text-center ${i > 0 ? "border-r" : ""}`} style={{ borderColor: "var(--border)" }}>
            <p className="t-kpi num" style={{ fontSize: 18, color: x.c }}>
              {x.v}
            </p>
            <p className="t-meta mt-0.5" style={{ color: "var(--muted-foreground)" }}>
              {x.l}
            </p>
          </div>
        ))}
      </div>

      {/* نمرهٔ خام رسمی — طبق تذکرات دفترچه */}
      <section className="mx-4 mt-5" aria-label="نمرهٔ خام رسمی">
        <Eyebrow tone="copper">نمرهٔ خام رسمی (با نمرهٔ منفی ۱/۳)</Eyebrow>
        <div className="mt-2 rounded-2xl border px-4 py-3.5" style={{ background: "var(--card)", borderColor: "var(--border)" }}>
          <div className="flex items-center justify-between">
            <span className="t-caption" style={{ color: "var(--muted-foreground)" }}>
              درست − (نادرست ÷ {faNum(3)})
            </span>
            <span className="num text-[16px] font-extrabold" style={{ color: "var(--foreground)" }}>
              {rawFmt} <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>از {faNum(s.validTotal)}</span>
            </span>
          </div>
          <div className="mt-2 flex items-center justify-between border-t pt-2" style={{ borderColor: "var(--border)" }}>
            <span className="t-caption" style={{ color: "var(--muted-foreground)" }}>
              درصد با نمرهٔ منفی
            </span>
            <span className="num text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
              ٪{faNum(s.pctNegative)}
            </span>
          </div>
          <p className="t-caption mt-2 leading-5" style={{ color: "var(--muted-foreground)" }}>
            {exam.cancelled.length ? `${faNum(exam.cancelled.length)} سؤال حذف‌شدهٔ کلید از هر دو محاسبه خارج شد و درصد روی ${faNum(s.validTotal)} سؤال مؤثر است. ` : ""}
            حلقهٔ بالا درصد پاسخ درست (بدون نمرهٔ منفی) است.
          </p>
        </div>
      </section>

      {/* پاسخ‌نامهٔ کامل */}
      <section className="mx-4 mt-5" aria-label="پاسخ‌نامهٔ کامل">
        <div className="flex items-center justify-between">
          <Eyebrow>پاسخ‌نامهٔ کامل</Eyebrow>
          <button onClick={() => setKeySheet(true)} className="press flex items-center gap-1 text-[11px] font-extrabold" style={{ color: "var(--primary)" }} aria-label="مشاهدهٔ کلید رسمی">
            <FileText size={12} />
            کلید رسمی
          </button>
        </div>
        <div className="mt-2 grid grid-cols-10 gap-1.5">
          {Array.from({ length: exam.questionCount }, (_, i) => i + 1).map((n) => {
            const cancelled = cancelledSet.has(n);
            const sel = selections[n];
            const key = keyAnswerOf(exam, n);
            const state = cancelled ? "cancelled" : sel == null ? "blank" : sel === key ? "ok" : "bad";
            const styles: Record<string, React.CSSProperties> = {
              cancelled: { background: "var(--muted)", color: "var(--muted-foreground)", border: "1px dashed var(--warning)" },
              blank: { background: "var(--muted)", color: "var(--muted-foreground)", border: "1px solid var(--border)" },
              ok: { background: "var(--success-soft)", color: "var(--success)", border: "1px solid var(--success)" },
              bad: { background: "var(--danger-soft)", color: "var(--danger)", border: "1px solid var(--danger)" },
            };
            return (
              <div key={n} className={`num flex h-8 items-center justify-center rounded-md text-[10.5px] font-bold ${state === "cancelled" ? "opacity-70" : ""}`} style={styles[state]} aria-label={`سوال ${faNum(n)}: ${state === "ok" ? "درست" : state === "bad" ? "نادرست" : state === "blank" ? "بی‌پاسخ" : "حذف‌شده"}`}>
                {faNum(n)}
              </div>
            );
          })}
        </div>
        <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1">
          {[
            { l: "درست", c: "var(--success)" },
            { l: "نادرست", c: "var(--danger)" },
            { l: "بی‌پاسخ", c: "var(--muted-foreground)" },
            { l: "حذف کلید", c: "var(--warning)" },
          ].map((x) => (
            <span key={x.l} className="flex items-center gap-1.5 t-meta" style={{ color: "var(--muted-foreground)" }}>
              <span aria-hidden className="inline-block h-2.5 w-2.5 rounded-sm" style={{ background: x.c }} />
              {x.l}
            </span>
          ))}
        </div>
      </section>

      <div className="mx-4 mt-6 space-y-2.5">
        <Btn full size="lg" onClick={() => onReview(selections, attempt)}>
          <RotateCcw size={16} />
          مرور برگه و کلید
        </Btn>
        <Btn full variant="secondary" onClick={onHome}>
          بازگشت به آرشیو رسمی
        </Btn>
      </div>

      <BottomSheet open={keySheet} onClose={() => setKeySheet(false)} title="کلید رسمی در کنار پاسخ شما" ariaLabel="کلید رسمی">
        <KeySheetGrid exam={exam} selections={selections} />
        <p className="t-caption mt-3 leading-5" style={{ color: "var(--muted-foreground)" }}>
          سبز: پاسخ شما با کلید یکسان · قرمز: متفاوت · خاکستری: بی‌پاسخ · کادر خط‌چین: حذف‌شدهٔ کلید.
        </p>
      </BottomSheet>
    </div>
  );
}

/* ═══ Custom + Comprehensive (§26/§28) ═══ */
function CustomExam({
  bootstrap,
  majors,
  onBack,
  onStart,
}: {
  bootstrap: Bootstrap | null;
  majors: string[];
  onBack: () => void;
  onStart: (qids: number[], title: string, min: number, mode: "CUSTOM" | "COMPREHENSIVE") => void;
}) {
  const [count, setCount] = useState(30);
  const [sourceMix, setSourceMix] = useState<"ALL" | "OFFICIAL_EXAM" | "AUTHORED">("ALL");
  const [mabhasSel, setMabhasSel] = useState<number[]>([]);
  const [pool, setPool] = useState<QLite[] | null>(null);
  const [busy, setBusy] = useState(false);
  const { answers } = useMhy();

  useEffect(() => {
    let cancelled = false;
    api.questionsForMajors(majors, { sourceType: sourceMix !== "ALL" ? sourceMix : undefined, limit: 1500 })
      .then((j) => {
        if (!cancelled)
          setPool((j.items ?? []).map((q: MhyQuestion) => ({ id: q.id, mabhas: q.mabhas, difficulty: q.difficulty, sourceType: q.sourceType, topic: q.topic, status: q.status })));
      })
      .catch(() => !cancelled && setPool([]));
    return () => {
      cancelled = true;
    };
  }, [majors, sourceMix]);

  const filteredPool = useMemo(() => (pool ?? []).filter((q) => (mabhasSel.length ? q.mabhas != null && mabhasSel.includes(q.mabhas) : true)), [pool, mabhasSel]);

  const startComprehensive = () => {
    if (!pool) return;
    setBusy(true);
    // rule-based generator with coverage (no naive random)
    const ids = generateComprehensive(filteredPool, answers, Math.min(count, filteredPool.length), Date.now() % 100000);
    const min = Math.max(15, Math.round(ids.length * 1.2));
    setTimeout(() => {
      setBusy(false);
      onStart(ids, "آزمون جامع", min, "COMPREHENSIVE");
    }, 50);
  };

  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      <div className="flex items-center gap-2 pt-4">
        <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
        </button>
        <h1 className="flex-1 text-[16px] font-extrabold" style={{ color: "var(--foreground)" }}>
          آزمون جامع / سفارشی
        </h1>
      </div>

      <SectionHeader title="تعداد سؤال" />
      <SegmentedControl
        ariaLabel="تعداد سؤال"
        value={String(count)}
        onChange={(v) => setCount(Number(v))}
        options={[
          { value: "20", label: "۲۰" },
          { value: "30", label: "۳۰" },
          { value: "60", label: "۶۰" },
        ]}
      />

      <SectionHeader title="ترکیب منبع" />
      <SegmentedControl
        ariaLabel="ترکیب منبع"
        value={sourceMix}
        onChange={(v) => {
          setSourceMix(v);
          setPool(null);
        }}
        options={[
          { value: "ALL" as const, label: "رسمی + تألیفی" },
          { value: "OFFICIAL_EXAM" as const, label: "رسمی" },
          { value: "AUTHORED" as const, label: "تألیفی" },
        ]}
      />

      <SectionHeader title="مباحث (خالی = همه با پوشش متوازن)" />
      <div className="flex flex-wrap gap-2">
        {(bootstrap?.mabhasIndex ?? []).map((m) => {
          const on = mabhasSel.includes(m.mabhas);
          return (
            <button
              key={m.mabhas}
              onClick={() => setMabhasSel((s) => (on ? s.filter((x) => x !== m.mabhas) : [...s, m.mabhas]))}
              aria-pressed={on}
              className="press min-h-[40px] rounded-full border px-3.5 text-[12px] font-bold"
              style={{
                background: on ? "var(--primary)" : "var(--card)",
                color: on ? "var(--primary-foreground)" : "var(--muted-foreground)",
                borderColor: on ? "var(--primary)" : "var(--border)",
              }}
            >
              مبحث {faNum(m.mabhas)}
            </button>
          );
        })}
      </div>

      <p className="num mt-4 text-center text-[11px]" style={{ color: "var(--muted-foreground)" }}>
        {pool === null ? "در حال آماده‌سازی…" : `${faNum(filteredPool.length)} سؤال در این فیلتر موجود است`}
      </p>

      <div className="mt-4 space-y-2.5">
        <Btn full size="lg" onClick={startComprehensive} loading={busy} disabled={!pool?.length}>
          <Layers size={17} />
          شروع آزمون جامع (پوشش متوازن)
        </Btn>
      </div>
    </div>
  );
}

/* ═══ Exam runner — isolated, autosaved, timestamp-based timer (§89 + شکاف‌های ۱/۲/۳ بریف) ═══ */
function ExamRunner({
  qids,
  mode,
  title,
  durationMin,
  majors,
  onExit,
  onFinish,
  resume,
}: {
  qids: number[];
  mode: "OFFICIAL" | "QUICK" | "CUSTOM" | "COMPREHENSIVE";
  title: string;
  durationMin: number;
  majors: string[];
  onExit: () => void;
  onFinish: (a: ExamAttempt) => void;
  resume?: ExamDraft | null;
}) {
  const [questions, setQuestions] = useState<MhyQuestion[] | null>(null);
  const [idx, setIdx] = useState(resume?.idx ?? 0);
  const [selections, setSelections] = useState<Record<number, number>>(resume?.selections ?? {});
  const [marked, setMarked] = useState<Set<number>>(new Set(resume?.marked ?? []));
  const [startedAt] = useState(() => resume?.startedAt ?? Date.now());
  const [left, setLeft] = useState(
    durationMin === 0 ? 0 : resume ? Math.max(0, durationMin * 60 - Math.floor((Date.now() - resume.startedAt) / 1000)) : durationMin * 60
  );
  const [reviewOpen, setReviewOpen] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [exitOpen, setExitOpen] = useState(false);
  const submittedRef = useRef(false);
  const submitRef = useRef<(() => void) | null>(null);
  const { addAttempt, markSessionSeen, setExamDraft } = useMhy();
  const setExamActive = useExamRuntime((s) => s.setActive);

  // ایزوله‌سازی محیط آزمون (شکاف ۳) — hide bottom nav + attention bar while mounted
  useEffect(() => {
    setExamActive(true);
    return () => setExamActive(false);
  }, [setExamActive]);

  useEffect(() => {
    if (!qids.length) {
      const t = setTimeout(() => setQuestions([]), 0);
      return () => clearTimeout(t);
    }
    api.questions({ ids: qids, limit: qids.length })
      .then((j) => {
        const items = (j.items ?? []).filter((q: MhyQuestion) => q != null);
        // بازیابی: اگر سؤال‌های پیش‌نویس دیگر قابل واکشی نبودند، پیش‌نویس بی‌اعتبار است
        if (resume && items.length < Math.min(qids.length, 1)) setExamDraft(null);
        setQuestions(items);
      })
      .catch(() => setQuestions([]));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [qids]);

  // timestamp-derived countdown
  useEffect(() => {
    if (durationMin === 0) return;
    const t = setInterval(() => {
      const rem = remainingSec(startedAt, durationMin * 60);
      setLeft(rem);
      if (rem === 0) clearInterval(t);
    }, 1000);
    return () => clearInterval(t);
  }, [durationMin, startedAt]);

  // ذخیرهٔ لحظه‌ای هر انتخاب/نشان/پرش (شکاف ۲) — فقط برای آزمون زمان‌دار (مرور کاری پیش‌نویس ندارد)
  useEffect(() => {
    if (durationMin === 0 || questions === null || questions.length === 0) return;
    if (submittedRef.current) return;
    setExamDraft({
      qids,
      mode,
      title,
      durationMin,
      startedAt,
      selections,
      marked: [...marked],
      idx,
      savedAt: Date.now(),
    });
  }, [selections, marked, idx, questions, durationMin, qids, mode, title, startedAt, setExamDraft]);

  // پایان زمان → ثبت خودکار کارنامه (ثانیه‌شمار به صفر رسید) — بالای early-returnها
  useEffect(() => {
    if (durationMin === 0 || left > 0 || submittedRef.current) return;
    if (!questions || questions.length === 0) return;
    const t = setTimeout(() => submitRef.current?.(), 400);
    return () => clearTimeout(t);
  }, [left, durationMin, questions]);

  if (questions === null) return <LoadingBlock label="آماده‌سازی آزمون…" />;
  if (!questions.length) {
    return <EmptyState icon={AlertCircle} title="سؤالی برای این آزمون یافت نشد" desc="فیلترها یا جلسه دیگری را انتخاب کنید." action={{ label: "بازگشت", onClick: onExit }} />;
  }

  const submit = () => {
    if (submittedRef.current) return;
    submittedRef.current = true;
    const items: AttemptItem[] = questions.map((q) => {
      const choice = selections[q.id] ?? null;
      return { qid: q.id, choice, correct: choice === null ? null : choice === q.answer, flagged: marked.has(q.id) };
    });
    const mabhasOf: Record<number, number | null> = {};
    for (const q of questions) mabhasOf[q.id] = q.mabhas;
    const attempt: ExamAttempt = {
      id: `att-${Date.now()}`,
      kind: mode,
      title,
      startedAt,
      finishedAt: Date.now(),
      durationSec: Math.round((Date.now() - startedAt) / 1000),
      items,
      mabhasOf,
    };
    // also record into answers for mastery
    const { recordAnswer } = useMhy.getState();
    for (const it of items) recordAnswer(it.qid, it.choice, it.correct);
    if (mode === "OFFICIAL") {
      const s = questions[0]?.examSession;
      if (s) markSessionSeen(s);
    }
    setExamDraft(null); // آزمون ثبت شد — پیش‌نویس باید پاک شود
    addAttempt(attempt);
    onFinish(attempt);
  };
  submitRef.current = submit;

  const q = questions[idx];
  const answeredN = Object.keys(selections).length;
  const flaggedN = marked.size;
  const unansweredN = questions.length - answeredN;
  const mm = String(Math.floor(left / 60)).padStart(2, "0");
  const ss = String(left % 60).padStart(2, "0");
  // تایمر رنگی — هشدار ۱۵ دقیقه آخر، خطر ۵ دقیقه آخر (مشخصات کاربر)
  const warnTime = durationMin > 0 && left <= 15 * 60;
  const lowTime = durationMin > 0 && left <= 5 * 60;

  return (
    <div className="flex flex-1 flex-col overflow-hidden screen-in">
      {/* exam chrome — focused, minimal (§18) */}
      <div className="flex items-center justify-between border-b px-3 py-2.5" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button onClick={() => (durationMin === 0 ? onExit() : setExitOpen(true))} aria-label="خروج از آزمون" className="press flex h-10 w-10 items-center justify-center rounded-xl" style={{ color: "var(--danger)" }}>
          <X size={19} />
        </button>
        <div className="min-w-0 text-center">
          <p className="num truncate text-[12px] font-bold" style={{ color: "var(--foreground)" }}>
            {faNum(idx + 1)} / {faNum(questions.length)}
          </p>
          <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
            {faNum(answeredN)} پاسخ داده شده
          </p>
        </div>
        {durationMin > 0 ? (
          <div
            className={`num flex items-center gap-1.5 rounded-full border px-2.5 py-1.5 text-[12px] font-extrabold ${lowTime ? "pulse-soft" : ""}`}
            style={{
              background: lowTime ? "var(--danger-soft)" : warnTime ? "var(--warning-soft)" : "var(--primary-soft)",
              color: lowTime ? "var(--danger)" : warnTime ? "var(--warning)" : "var(--primary)",
              borderColor: lowTime ? "var(--danger)" : warnTime ? "var(--warning)" : "var(--primary)",
            }}
            aria-label="زمان باقی‌مانده"
          >
            <Timer size={13} />
            {faNum(mm)}:{faNum(ss)}
          </div>
        ) : (
          <div className="w-10" />
        )}
      </div>

      {/* ═══ V2 تایمر سینمایی — شمارش زندهٔ ثانیه‌ها با حلقهٔ پیشرفت ═══ */}
      {durationMin > 0 && (
        <div className="gcard relative mx-4 mt-3 flex items-center gap-3.5 overflow-hidden px-4 py-3" role="timer" aria-live="off" aria-label={`زمان باقی‌مانده ${faNum(mm)} دقیقه و ${faNum(ss)} ثانیه`}>
          <span
            aria-hidden
            className="pointer-events-none absolute -left-10 -top-16 h-40 w-40 rounded-full"
            style={{ background: "radial-gradient(circle, var(--glow1), transparent 62%)", filter: "blur(24px)", opacity: 0.45 }}
          />
          <div className="relative min-w-0 flex-1">
            <span className="flex items-center gap-1.5 t-meta" style={{ color: "var(--muted-foreground)" }}>
              <span className="beat-dot" style={{ width: 6, height: 6 }} aria-hidden />
              زمان باقی‌مانده — شمارش زنده
            </span>
            <b
              className={`timer-glow num mt-1 block text-[30px] font-extrabold leading-none ${lowTime ? "pulse-soft" : ""}`}
              style={{ letterSpacing: "0.04em" }}
            >
              {faNum(mm)}:{faNum(ss)}
            </b>
            <i className="t-meta mt-1 block not-italic" style={{ color: "var(--muted-foreground)", opacity: 0.8 }}>
              هر ثانیه واقعاً کم می‌شود
            </i>
          </div>
          <div className="relative shrink-0">
            <ProgressRing
              pct={Math.max(0, Math.min(100, (left / Math.max(durationMin * 60, 1)) * 100))}
              size={72}
              strokeWidth={7}
              color={lowTime ? "var(--danger)" : warnTime ? "var(--warning)" : undefined}
            />
          </div>
        </div>
      )}

      {/* question grid nav */}
      <div className="phone-scroll no-scrollbar flex gap-1.5 overflow-x-auto px-4 py-2.5" style={{ background: "var(--card)" }} role="tablist" aria-label="ناوبری سؤالات">
        {questions.map((qq, i) => {
          const answered = selections[qq.id] != null;
          const flagged = marked.has(qq.id);
          const current = i === idx;
          return (
            <button
              key={qq.id}
              onClick={() => setIdx(i)}
              aria-label={`سوال ${i + 1}${answered ? " پاسخ‌داده" : ""}${flagged ? " نشان‌گذاری‌شده" : ""}`}
              className="num relative flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-[11px] font-bold"
              style={{
                background: current ? "var(--primary)" : answered ? "var(--success-soft)" : "var(--muted)",
                color: current ? "var(--primary-foreground)" : answered ? "var(--success)" : "var(--muted-foreground)",
                border: current ? "2px solid var(--primary)" : "1px solid var(--border)",
              }}
            >
              {faNum(i + 1)}
              {flagged && (
                <Flag size={8} className="absolute left-0.5 top-0.5" style={{ color: current ? "#fff" : "var(--warning)" }} fill="currentColor" />
              )}
            </button>
          );
        })}
      </div>

      {/* runner host — MUST be a flex-col with min-h-0: a plain flex-1 block makes
          QuestionRunner's inner flex-1 height unconstrained → phone-scroll collapses
          (clientHeight == scrollHeight) and overflow-hidden clips the options. */}
      <div className="flex min-h-0 flex-1 flex-col">
        <QuestionRunner
          question={q}
          index={idx}
          total={questions.length}
          mode="official-exam"
          locked
          selected={selections[q.id] ?? null}
          onSelect={(c) => setSelections((s) => ({ ...s, [q.id]: c }))}
          onNext={() => (idx + 1 >= questions.length ? setReviewOpen(true) : setIdx((i) => i + 1))}
          onPrev={() => setIdx((i) => Math.max(0, i - 1))}
        />
      </div>

      {/* ═══ ردیف عملیات آزمون — همان چیدمان ماکاپ: نشان/تحویل + قبلی/بعدی ═══ */}
      <div className="flex items-center gap-2 border-t px-4 py-3 pb-[max(0.85rem,env(safe-area-inset-bottom))]" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button
          onClick={() => setMarked((s) => { const n = new Set(s); if (n.has(q.id)) n.delete(q.id); else n.add(q.id); return n; })}
          aria-label="علامت‌گذاری برای بازبینی"
          aria-pressed={marked.has(q.id)}
          className="press flex h-[47px] w-[47px] shrink-0 items-center justify-center rounded-2xl border"
          style={{
            background: marked.has(q.id) ? "var(--warning-soft)" : "var(--muted)",
            borderColor: marked.has(q.id) ? "var(--warning)" : "var(--border)",
            color: marked.has(q.id) ? "var(--warning)" : "var(--muted-foreground)",
          }}
        >
          <Flag size={17} fill={marked.has(q.id) ? "currentColor" : "none"} />
        </button>
        <button
          onClick={() => setReviewOpen(true)}
          aria-label="تحویل و مشاهده کارنامه"
          className="press flex h-[47px] w-[47px] shrink-0 items-center justify-center rounded-2xl border"
          style={{ background: "var(--primary-soft)", borderColor: "var(--primary)", color: "var(--primary)" }}
        >
          <CheckCheck size={18} />
        </button>
        <Btn variant="secondary" onClick={() => setIdx((i) => Math.max(0, i - 1))} disabled={idx === 0} ariaLabel="سوال قبلی">
          قبلی
          <ChevronLeft size={16} style={{ transform: "rotate(180deg)" }} />
        </Btn>
        <div className="flex-1">
          <Btn full onClick={() => (idx + 1 >= questions.length ? setReviewOpen(true) : setIdx((i) => i + 1))}>
            بعدی
            <ChevronLeft size={17} />
          </Btn>
        </div>
      </div>

      {/* ═══ مرور نهایی — آمار + شبکه سؤالات قبل از ثبت (شکاف ۱ بریف) ═══ */}
      <BottomSheet open={reviewOpen} onClose={() => setReviewOpen(false)} title="مرور نهایی آزمون" ariaLabel="مرور نهایی">
        <div className="flex items-stretch rounded-2xl border" style={{ background: "var(--surface)", borderColor: "var(--border)" }} role="group" aria-label="خلاصه وضعیت پاسخ‌ها">
          {[
            { v: faNum(answeredN), l: "پاسخ‌داده", c: "var(--success)" },
            { v: faNum(unansweredN), l: "بی‌پاسخ", c: unansweredN ? "var(--warning)" : "var(--muted-foreground)" },
            { v: faNum(flaggedN), l: "نشان‌دار", c: flaggedN ? "var(--primary)" : "var(--muted-foreground)" },
          ].map((x, i) => (
            <div key={x.l} className={`flex-1 py-3 text-center ${i > 0 ? "border-r" : ""}`} style={{ borderColor: "var(--border)" }}>
              <p className="t-kpi num" style={{ fontSize: 18, color: x.c }}>{x.v}</p>
              <p className="t-meta mt-0.5" style={{ color: "var(--muted-foreground)" }}>{x.l}</p>
            </div>
          ))}
        </div>
        <p className="t-caption mt-3 leading-5" style={{ color: "var(--muted-foreground)" }}>
          روی شمارهٔ هر سؤال بزنید تا به همان سؤال برگردید؛ ثبت نهایی در گام بعد انجام می‌شود.
        </p>
        <div className="mt-3 flex flex-wrap gap-1.5" role="tablist" aria-label="وضعیت سؤالات">
          {questions.map((qq, i) => {
            const answered = selections[qq.id] != null;
            const flagged = marked.has(qq.id);
            return (
              <button
                key={qq.id}
                onClick={() => { setIdx(i); setReviewOpen(false); }}
                aria-label={`سوال ${i + 1}${answered ? " پاسخ‌داده" : " بی‌پاسخ"}${flagged ? " نشان‌دار" : ""}`}
                className="num relative flex h-9 w-9 items-center justify-center rounded-lg text-[11px] font-bold"
                style={{
                  background: answered ? "var(--success-soft)" : "var(--muted)",
                  color: answered ? "var(--success)" : "var(--muted-foreground)",
                  border: i === idx ? "2px solid var(--primary)" : "1px solid var(--border)",
                }}
              >
                {faNum(i + 1)}
                {flagged && <Flag size={8} className="absolute left-0.5 top-0.5" style={{ color: "var(--warning)" }} fill="currentColor" />}
              </button>
            );
          })}
        </div>
        <div className="mt-4">
          <Btn full size="lg" onClick={() => setConfirmOpen(true)}>
            ادامه و ثبت نهایی
          </Btn>
        </div>
      </BottomSheet>

      {/* ═══ تایید دومرحله‌ای — هشدار شفاف قبل از ثبت غیرقابل‌برگشت ═══ */}
      <Modal open={confirmOpen} onClose={() => setConfirmOpen(false)} ariaLabel="تایید ثبت نهایی آزمون">
        <p className="text-center text-[15px] font-extrabold" style={{ color: "var(--foreground)" }}>
          ثبت نهایی آزمون؟
        </p>
        <p className="t-body-sm mt-2 text-center leading-6" style={{ color: "var(--muted-foreground)" }}>
          {unansweredN > 0 || flaggedN > 0 ? (
            <>
              <b className="num" style={{ color: unansweredN ? "var(--warning)" : "var(--foreground)" }}>
                {unansweredN > 0 ? `${faNum(unansweredN)} سؤال بی‌پاسخ` : ""}
                {unansweredN > 0 && flaggedN > 0 ? " و " : ""}
                {flaggedN > 0 ? `${faNum(flaggedN)} سؤال نشان‌دار` : ""}
              </b>{" "}
              دارید. پس از ثبت، پاسخ‌ها قابل تغییر نیستند و کارنامه صادر می‌شود.
            </>
          ) : (
            <>به همهٔ {faNum(questions.length)} سؤال پاسخ داده‌اید. پس از ثبت، کارنامه صادر می‌شود.</>
          )}
        </p>
        <div className="mt-5 flex gap-2.5">
          <Btn variant="secondary" onClick={() => setConfirmOpen(false)}>
            بازگشت به آزمون
          </Btn>
          <div className="flex-1">
            <Btn full variant={unansweredN > 0 ? "danger" : "primary"} onClick={submit}>
              ثبت نهایی و مشاهده کارنامه
            </Btn>
          </div>
        </div>
      </Modal>
      {/* ═══ تایید خروج — پیش‌نویس ذخیره‌شده باقی می‌ماند و بعداً قابل ادامه است ═══ */}
      <Modal open={exitOpen} onClose={() => setExitOpen(false)} ariaLabel="تایید خروج از آزمون">
        <p className="text-center text-[15px] font-extrabold" style={{ color: "var(--foreground)" }}>
          از آزمون خارج می‌شوید؟
        </p>
        <p className="t-body-sm mt-2 text-center leading-6" style={{ color: "var(--muted-foreground)" }}>
          تایمر ادامه دارد و {faNum(answeredN)} پاسخ ثبت‌شده شما ذخیره می‌ماند؛ از تب آزمون می‌توانید همین آزمون را ادامه دهید.
        </p>
        <div className="mt-5 flex gap-2.5">
          <Btn variant="secondary" onClick={() => setExitOpen(false)}>
            ادامه آزمون
          </Btn>
          <div className="flex-1">
            <Btn full variant="danger" onClick={onExit}>
              خروج و ذخیره
            </Btn>
          </div>
        </div>
      </Modal>
    </div>
  );
}

/* ═══ Result — WOW#3: score reveals itself (ring draw + count-up via animated pct) ═══ */
function ExamResult({ attempt, onHome, onReview }: { attempt: ExamAttempt; onHome: () => void; onReview: () => void }) {
  const { attempts } = useMhy();
  const [revealed, setRevealed] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setRevealed(true), 350);
    return () => clearTimeout(t);
  }, []);
  const s = useMemo(() => scoreAttempt(attempt), [attempt]);

  // comparison vs previous attempt of the same kind (real history, no fake deltas)
  const prev = useMemo(() => {
    const sameKind = attempts.filter((a) => a.kind === attempt.kind && a.id !== attempt.id);
    return sameKind[0] ? scoreAttempt(sameKind[0]) : null;
  }, [attempts, attempt]);
  const delta = prev ? s.accuracyPct - prev.accuracyPct : null;

  const pass = s.accuracyPct >= PASS_MARK;
  const durMin = Math.max(1, Math.round(attempt.durationSec / 60));

  // برچسب وضعیت هر مبحث — <۴۰٪ ضعیف، ۴۰–۵۵ مرزی، >۵۵ قوی (شکاف ۵ بریف)
  const mabhasStatus = (pct: number) =>
    pct < 40 ? { label: "ضعیف", color: "var(--danger)" } : pct <= 55 ? { label: "مرزی", color: "var(--warning)" } : { label: "قوی", color: "var(--success)" };

  const perMabhasRows = useMemo(
    () =>
      Object.entries(s.perMabhas)
        .map(([m, v]) => {
          const n = v.correct + v.wrong;
          const pct = n ? Math.round((v.correct / n) * 100) : 0;
          return { m: Number(m), pct, ...v };
        })
        .sort((a, b) => a.pct - b.pct),
    [s]
  );
  const weakAreas = perMabhasRows.filter((r) => r.pct < 60 && r.correct + r.wrong > 0).slice(0, 3);
  const requestPractice = useMhy((st) => st.requestPracticeMabhas);

  return (
    <div className="phone-scroll flex-1 overflow-y-auto pb-6 screen-in">
      {/* score reveal — composition surface, not a card stack */}
      <TechFrame
        className="tech-glow blueprint-grid mx-4 mt-4 overflow-hidden rounded-3xl border"
        style={{ background: "var(--surface)", borderColor: "var(--border)" }}
      >
        <div className="flex flex-col items-center px-4 pb-5 pt-5 text-center">
          <Eyebrow tone={pass ? "accent" : "muted"}>کارنامه آزمون</Eyebrow>
          <div className="pop-in mt-3">
            <ProgressRing
              pct={revealed ? s.accuracyPct : 0}
              size={150}
              strokeWidth={12}
              label="دقت پاسخ‌ها"
              color={pass ? "var(--primary)" : "var(--danger)"}
            />
          </div>
          <h1 className="t-title mt-3">{pass ? "آفرین! عملکرد حرفه‌ای بود" : "پایه‌ها را محکم‌تر کنید"}</h1>
          <p className="num t-caption mt-1" style={{ color: "var(--muted-foreground)" }}>
            {attempt.title} · {faNum(durMin)} دقیقه · {new Date(attempt.finishedAt).toLocaleDateString("fa-IR")} · مرز قبولی ٪{faNum(PASS_MARK)}
          </p>
          <span
            className="num mt-2 inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-[11px] font-extrabold"
            style={{
              background: pass ? "var(--success-soft)" : "var(--danger-soft)",
              color: pass ? "var(--success)" : "var(--danger)",
            }}
          >
            {pass ? <Check size={12} strokeWidth={3} /> : <X size={12} strokeWidth={3} />}
            {pass ? `بالای مرز قبولی — ٪${faNum(s.accuracyPct - PASS_MARK)} فاصله` : `پایین مرز قبولی — ٪${faNum(PASS_MARK - s.accuracyPct)} تا قبولی`}
          </span>
          {delta !== null && (
            <span
              className="num mt-2.5 inline-flex items-center gap-1 rounded-full px-3 py-1 text-[11px] font-extrabold"
              style={{
                background: delta >= 0 ? "var(--success-soft)" : "var(--danger-soft)",
                color: delta >= 0 ? "var(--success)" : "var(--danger)",
              }}
            >
              {delta >= 0 ? <ArrowUpRight size={13} /> : <ArrowDownRight size={13} />}
              {delta >= 0 ? "+" : "−"}
              {faNum(Math.abs(delta))}٪ نسبت به آزمون قبلی
            </span>
          )}
        </div>
      </TechFrame>

      {/* four KPIs — one strong surface, hairline-divided columns */}
      <div className="mx-4 mt-3 flex items-stretch rounded-2xl border" style={{ background: "var(--card)", borderColor: "var(--border)" }} role="group" aria-label="خلاصه نتیجه">
        {[
          { v: faNum(s.correct), l: "درست", c: "var(--primary)" },
          { v: faNum(s.wrong), l: "نادرست", c: "var(--danger)" },
          { v: faNum(s.unanswered), l: "بی‌پاسخ", c: "var(--warning)" },
          { v: faNum(s.total), l: "کل", c: "var(--foreground)" },
        ].map((x, i) => (
          <div key={x.l} className={`flex-1 py-3 text-center ${i > 0 ? "border-r" : ""}`} style={{ borderColor: "var(--border)" }}>
            <p className="t-kpi num" style={{ fontSize: 18, color: x.c }}>
              {x.v}
            </p>
            <p className="t-meta mt-0.5" style={{ color: "var(--muted-foreground)" }}>
              {x.l}
            </p>
          </div>
        ))}
      </div>

      {/* comparison vs previous attempt — slanted divider, winner emphasis */}
      {prev && (
        <section className="mx-4 mt-5" aria-label="مقایسه با آزمون قبلی">
          <Eyebrow>روند عملکرد</Eyebrow>
          <CompareCard
            ariaLabel="مقایسه دقت این آزمون با آزمون قبلی"
            items={[
              { label: "آزمون قبلی", value: `٪${faNum(prev.accuracyPct)}` },
              { label: "این آزمون", value: `٪${faNum(s.accuracyPct)}`, winner: s.accuracyPct >= prev.accuracyPct, hint: delta !== null ? (delta >= 0 ? `${faNum(delta)}٪ رشد` : `${faNum(Math.abs(delta))}٪ افت`) : undefined },
            ]}
          />
        </section>
      )}

      {/* per-mabhas analysis — dense bars with status labels + pass mark note */}
      <section className="mx-4 mt-5" aria-label="تحلیل بر اساس مبحث">
        <div className="flex items-center justify-between">
          <Eyebrow>تحلیل بر اساس مبحث</Eyebrow>
          <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>مرز قبولی ٪{faNum(PASS_MARK)}</span>
        </div>
        <div className="mt-3">
          <MeterRows
            items={perMabhasRows.map((r) => {
              const st = mabhasStatus(r.pct);
              return {
                label: r.m === 0 ? "عمومی" : mabhasTitle(r.m),
                pct: r.pct,
                color: st.color,
                meta: `${st.label} · ${faNum(r.correct)} درست · ${faNum(r.wrong)} نادرست${r.unanswered ? ` · ${faNum(r.unanswered)} بی‌پاسخ` : ""}`,
              };
            })}
          />
        </div>
      </section>

      {/* weak areas → targeted action */}
      {weakAreas.length > 0 && (
        <section className="mx-4 mt-6" aria-label="نیاز به مرور">
          <Eyebrow tone="copper">نیاز به مرور</Eyebrow>
          <div className="mt-2 divide-y" style={{ borderColor: "var(--border)" }}>
            {weakAreas.map((r) => {
              const st = mabhasStatus(r.pct);
              return (
                <div key={r.m} className="flex items-center gap-2.5 py-2.5">
                  <MabhasCover mabhas={r.m} variant="thumb" className="shrink-0" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                      {mabhasTitle(r.m)}
                    </p>
                    <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                      <span style={{ color: st.color }}>{st.label}</span> · {faNum(r.correct)} درست از {faNum(r.correct + r.wrong)} پاسخ
                    </p>
                  </div>
                  <button
                    onClick={() => requestPractice(r.m)}
                    className="press flex h-9 shrink-0 items-center gap-1 rounded-xl px-2.5 text-[11px] font-extrabold"
                    style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
                    aria-label={`تمرین مبحث ${mabhasTitle(r.m)}`}
                  >
                    <RotateCcw size={12} />
                    تمرین این مبحث
                  </button>
                </div>
              );
            })}
          </div>
          <p className="t-caption mt-2" style={{ color: "var(--muted-foreground)" }}>
            مرور اشتباهات همین آزمون، سریع‌ترین راه ترمیم این مباحث است.
          </p>
        </section>
      )}

      <div className="mx-4 mt-6 space-y-2.5">
        <Btn full size="lg" onClick={onReview}>
          <RotateCcw size={16} />
          مرور اشتباهات
        </Btn>
        <Btn full variant="secondary" onClick={onHome}>
          بازگشت به آزمون‌ها
        </Btn>
      </div>
    </div>
  );
}

function AttemptHistory() {
  const { attempts } = useMhy();
  if (!attempts.length) {
    return (
      <EmptyState
        icon={History}
        title="هنوز آزمونی نداده‌اید"
        desc="با یک آزمون سریع شروع کنید یا یکی از جلسات رسمی را شبیه‌سازی کنید."
      />
    );
  }
  // روند آزمون‌های اخیر (قدیمی → جدید) با خط حدنصاب ۵۰٪ (شکاف ۴ بریف)
  const trend = [...attempts.slice(0, 8)].reverse().map((a) => scoreAttempt(a).accuracyPct);
  return (
    <div>
      {trend.length >= 2 && (
        <div className="mb-3">
          <TrendChart data={trend} ariaLabel="روند دقت آزمون‌های اخیر" threshold={PASS_MARK} />
          <p className="num t-meta mt-1.5" style={{ color: "var(--muted-foreground)" }}>
            روند {faNum(trend.length)} آزمون اخیر · خط مسی: مرز قبولی ٪{faNum(PASS_MARK)}
          </p>
        </div>
      )}
      <div className="divide-y" style={{ borderColor: "var(--border)" }}>
        {attempts.slice(0, 5).map((a) => {
          const s = scoreAttempt(a);
          const passed = s.accuracyPct >= PASS_MARK;
          return (
            <div key={a.id} className="flex items-center gap-3 py-3">
              <div
                className="num flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-[11px] font-extrabold"
                style={{
                  background: passed ? "var(--success-soft)" : "var(--danger-soft)",
                  color: passed ? "var(--success)" : "var(--danger)",
                }}
              >
                ٪{faNum(s.accuracyPct)}
              </div>
              <div className="min-w-0 flex-1">
                <p className="truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                  {a.title}
                </p>
                <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                  {faNum(s.correct)} درست از {faNum(s.total)} · {new Date(a.finishedAt).toLocaleDateString("fa-IR")} ·{" "}
                  <span style={{ color: passed ? "var(--success)" : "var(--danger)" }}>
                    {passed ? "بالای مرز قبولی" : "پایین مرز قبولی"}
                  </span>
                </p>
              </div>
              <ChevronLeft size={16} style={{ color: "var(--muted-foreground)" }} />
            </div>
          );
        })}
      </div>
    </div>
  );
}
