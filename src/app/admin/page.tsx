"use client";

// پنل مدیریت مهندس‌یار — فقط برای اجرای محلی (npm run dev → /admin)
// در بیلد استاتیک (GitHub Pages) کنار گذاشته می‌شود و هرگز منتشر نمی‌شود.
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

type ExamMeta = {
  id: string;
  year: number;
  period: string;
  periodOrder?: number;
  series?: string;
  discipline: string;
  disciplineCode?: string;
  qualification: string | null;
  qualificationCode?: string | null;
  officialTitle?: string;
  examDate?: string;
  durationMin?: number;
  questionCount: number;
  organizer?: string;
  negativeMark?: string;
  answers?: Record<string, number>;
  cancelled?: number[];
  paperPages?: string[];
  sourceFile?: string;
};

type Boot = {
  exams: {
    id: string;
    year: number;
    period: string;
    discipline: string;
    qualification: string;
    questionCount: number;
    pages: number;
    hasTyped: boolean;
    answersCount: number;
    cancelledCount: number;
  }[];
  totals: { exams: number; typed: number; typedQuestions: number; answers: number; news: number };
  dbFiles: { name: string; size: number; mtime: number }[];
  version: string;
};

type QRow = { n: number; stem: string; opts: string[]; fig: boolean; page: number };
type TypedFile = {
  schemaVersion: number;
  examId: string;
  method?: string;
  questionCount: number;
  figures?: number;
  questions: { n: number; stem: string; opts: string[]; fig: boolean }[];
  qPage?: Record<string, number>;
  sourceFile?: string;
};

type NewsItem = { title: string; link?: string; date?: string; image?: string };
type NewsFile = { updatedAt?: string; source?: string; items: NewsItem[] };

type OcrStatus = {
  examId: string;
  pages: number;
  passA: number;
  passB: number;
  passC: number;
  done: boolean;
  running: boolean;
  logTail: string;
};

const fa = (n: number | string) => String(n).replace(/[0-9]/g, (d) => "۰۱۲۳۴۵۶۷۸۹"[Number(d)]);
const kb = (b: number) => (b > 1024 * 1024 ? `${(b / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`);

// هر ۱۲ ماه شمسی — دورهٔ آزمون ورود به حرفه (ثابت قبلی فقط ۶ ماه داشت)
const PERIODS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"];
// برچسب رشته‌ها و کدها دقیقاً مطابق آرشیو رسمی (تا گروه‌بندی اپ یکدست بماند)
const DISCIPLINES: [string, string][] = [
  ["عمران", "CIVIL"],
  ["معماری", "ARCH"],
  ["تاسیسات مکانیکی", "MECH"],
  ["تاسیسات برقی", "ELEC"],
  ["شهرسازی", "URBAN"],
  ["نقشه‌برداری", "SURV"],
  ["ترافیک", "TRAFFIC"],
];
// صلاحیت‌های رسمی هر رشته؛ رشته‌های تک‌صلاحیت (شهرسازی، نقشه‌برداری، ترافیک) فهرست خالی دارند
const QUALIFICATIONS_BY_DISCIPLINE: Record<string, [string, string][]> = {
  "عمران": [["اجرا", "EXECUTION"], ["نظارت", "SUPERVISION"], ["محاسبات", "CALC"], ["گودبرداری", "EXCAVATION"], ["بهسازی و بازسازی", "REHAB"], ["پی", "PILE"]],
  "معماری": [["اجرا", "EXECUTION"], ["نظارت", "SUPERVISION"], ["طراحی", "DESIGN"]],
  "تاسیسات مکانیکی": [["اجرا", "EXECUTION"], ["نظارت", "SUPERVISION"], ["طراحی", "DESIGN"]],
  "تاسیسات برقی": [["اجرا", "EXECUTION"], ["نظارت", "SUPERVISION"], ["طراحی", "DESIGN"]],
  "شهرسازی": [],
  "نقشه‌برداری": [],
  "ترافیک": [],
};
// گزینه‌های صلاحیت برای یک رشته؛ مقدار فعلی آزمون (اگر خارج از فهرست باشد) حفظ می‌شود
function qualOptions(discipline: string, current?: string | null, currentCode?: string | null): [string, string][] {
  const list = QUALIFICATIONS_BY_DISCIPLINE[discipline] ?? [];
  if (!list.length) return [["", ""]];
  const opts = [...list];
  if (current && !opts.some(([q]) => q === current)) opts.unshift([current, currentCode ?? ""]);
  return opts;
}

function useToast() {
  const [msg, setMsg] = useState<{ text: string; kind: "ok" | "err" } | null>(null);
  const show = useCallback((text: string, kind: "ok" | "err" = "ok") => {
    setMsg({ text, kind });
    window.setTimeout(() => setMsg(null), 5000);
  }, []);
  const node = msg ? (
    <div
      className={`fixed bottom-4 left-4 z-50 max-w-md rounded-xl px-4 py-3 text-sm shadow-lg border ${
        msg.kind === "ok"
          ? "bg-emerald-50 text-emerald-800 border-emerald-200"
          : "bg-red-50 text-red-800 border-red-200"
      }`}
      dir="rtl"
    >
      {msg.text}
    </div>
  ) : null;
  return { show, node };
}

async function api<T = unknown>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init);
  const j = (await r.json().catch(() => ({}))) as T & { error?: string };
  if (!r.ok) throw new Error((j as { error?: string }).error || `HTTP ${r.status}`);
  return j;
}

export default function AdminPage() {
  const [boot, setBoot] = useState<Boot | null>(null);
  const [tab, setTab] = useState("dashboard");
  const { show, node: toastNode } = useToast();
  const [loading, setLoading] = useState(true);

  const loadBoot = useCallback(async () => {
    try {
      const b = await api<Boot>("/api/admin/bootstrap");
      setBoot(b);
    } catch (e) {
      show(`خطا در دریافت آمار: ${String(e)}`, "err");
    } finally {
      setLoading(false);
    }
  }, [show]);

  useEffect(() => {
    loadBoot();
  }, [loadBoot]);

  return (
    <div dir="rtl" className="min-h-screen bg-gradient-to-b from-emerald-50/60 to-white text-slate-800">
      <div className="mx-auto max-w-6xl px-4 py-6">
        <header className="mb-6 flex items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-extrabold text-emerald-800">پنل مدیریت مهندس‌یار</h1>
            <p className="mt-1 text-sm text-slate-500">
              ویرایش مستقیم داده‌های اپ — فقط روی دستگاه شما اجرا می‌شود؛ برای انتشار، تب «انتشار» را ببینید.
            </p>
          </div>
          {boot && (
            <Badge variant="outline" className="font-bold text-emerald-700 border-emerald-300">
              نسخهٔ {boot.version}
            </Badge>
          )}
        </header>

        <Tabs value={tab} onValueChange={setTab} className="space-y-6">
          <TabsList className="grid grid-cols-3 gap-1 sm:grid-cols-6 h-auto flex-wrap">
            <TabsTrigger value="dashboard">داشبورد</TabsTrigger>
            <TabsTrigger value="exams">آزمون‌ها</TabsTrigger>
            <TabsTrigger value="ocr">آپلود آزمون (OCR)</TabsTrigger>
            <TabsTrigger value="news">اخبار</TabsTrigger>
            <TabsTrigger value="content">محتوای درس‌ها</TabsTrigger>
            <TabsTrigger value="deploy">انتشار</TabsTrigger>
          </TabsList>

          <TabsContent value="dashboard">
            <Dashboard boot={boot} loading={loading} onRefresh={loadBoot} onOpenExam={(id) => {
              setSelExam(id);
              setTab("exams");
            }} />
          </TabsContent>

          <TabsContent value="exams">
            <ExamsSection
              boot={boot}
              onDeleted={loadBoot}
              show={show}
              selExam={null}
            />
          </TabsContent>

          <TabsContent value="ocr">
            <OcrSection show={show} onRegistered={loadBoot} onOpenExam={(id) => {
              setSelExam(id);
              setTab("exams");
            }} />
          </TabsContent>

          <TabsContent value="news">
            <NewsSection show={show} />
          </TabsContent>

          <TabsContent value="content">
            <ContentSection show={show} />
          </TabsContent>

          <TabsContent value="deploy">
            <DeploySection show={show} />
          </TabsContent>
        </Tabs>
      </div>
      {toastNode}
    </div>
  );
}

// متغیر راهنما برای انتخاب آزمون از تب‌های دیگر — از طریق hash ساده
function setSelExam(id: string) {
  window.location.hash = `exam=${encodeURIComponent(id)}`;
  window.setTimeout(() => window.dispatchEvent(new HashChangeEvent("hashchange")), 0);
}

function Dashboard({
  boot,
  loading,
  onRefresh,
  onOpenExam,
}: {
  boot: Boot | null;
  loading: boolean;
  onRefresh: () => void;
  onOpenExam: (id: string) => void;
}) {
  if (loading) return <p className="text-slate-500">در حال بارگذاری…</p>;
  if (!boot) return <p className="text-red-600">آمار دریافت نشد — سرور dev روشن است؟</p>;
  const t = boot.totals;
  const cards = [
    { label: "آزمون‌های رسمی", value: t.exams, hint: "در آرشیو db/official-exams.json" },
    { label: "با سؤال تایپی", value: t.typed, hint: "«شروع آزمون» فعال است" },
    { label: "مجموع سؤالات تایپی", value: t.typedQuestions, hint: "رونویسی‌شده از دفترچه‌ها" },
    { label: "کلیدهای ثبت‌شده", value: t.answers, hint: "پاسخ‌های رسمی" },
    { label: "اخبار", value: t.news, hint: "db/news.json" },
  ];
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
        {cards.map((c) => (
          <Card key={c.label} className="border-emerald-100">
            <CardContent className="p-4 text-center">
              <div className="text-3xl font-extrabold text-emerald-700">{fa(c.value)}</div>
              <div className="mt-1 text-xs font-bold text-slate-600">{c.label}</div>
              <div className="mt-1 text-[10px] text-slate-400">{c.hint}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">آزمون‌ها</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>شناسه</TableHead>
                <TableHead>دوره</TableHead>
                <TableHead>رشته / صلاحیت</TableHead>
                <TableHead>سؤال</TableHead>
                <TableHead>صفحات</TableHead>
                <TableHead>تایپی</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {boot.exams.map((e) => (
                <TableRow key={e.id}>
                  <TableCell className="font-mono text-xs" dir="ltr">{e.id}</TableCell>
                  <TableCell>{e.period} {fa(e.year)}</TableCell>
                  <TableCell className="text-sm">{e.discipline} — {e.qualification}</TableCell>
                  <TableCell>{fa(e.questionCount)}</TableCell>
                  <TableCell>{fa(e.pages)}</TableCell>
                  <TableCell>
                    {e.hasTyped ? (
                      <Badge className="bg-emerald-600">دارد</Badge>
                    ) : (
                      <Badge variant="secondary">ندارد</Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    <Button size="sm" variant="outline" onClick={() => onOpenExam(e.id)}>
                      ویرایش
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <div className="flex justify-start">
        <Button variant="outline" onClick={onRefresh}>بازخوانی آمار</Button>
      </div>
    </div>
  );
}

function ExamsSection({
  boot,
  onDeleted,
  show,
}: {
  boot: Boot | null;
  onDeleted: () => void;
  show: (t: string, k?: "ok" | "err") => void;
  selExam?: string | null;
}) {
  const [selected, setSelected] = useState<string | null>(null);
  useEffect(() => {
    const apply = () => {
      const m = window.location.hash.match(/exam=([^&]+)/);
      if (m) setSelected(decodeURIComponent(m[1]));
    };
    apply();
    window.addEventListener("hashchange", apply);
    return () => window.removeEventListener("hashchange", apply);
  }, []);

  if (selected) {
    return <ExamEditor examId={selected} onBack={() => setSelected(null)} onDeleted={() => { setSelected(null); onDeleted(); }} show={show} />;
  }
  const list = boot?.exams ?? [];
  return (
    <div className="space-y-3">
      <p className="text-sm text-slate-500">یک آزمون را برای ویرایش متادیتا، کلید سؤالات، متن سؤال‌ها و صفحات دفترچه انتخاب کنید:</p>
      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
        {list.map((e) => (
          <button
            key={e.id}
            onClick={() => setSelected(e.id)}
            className="flex items-center justify-between rounded-xl border border-emerald-100 bg-white px-4 py-3 text-right shadow-sm transition hover:border-emerald-300 hover:shadow"
          >
            <div>
              <div className="text-sm font-bold text-slate-700">
                {e.discipline} — {e.qualification} <span className="text-slate-400">({e.period} {fa(e.year)})</span>
              </div>
              <div className="mt-0.5 font-mono text-[11px] text-slate-400" dir="ltr">{e.id}</div>
            </div>
            <div className="flex items-center gap-2">
              {e.hasTyped && <Badge className="bg-emerald-600">تایپی</Badge>}
              <span className="text-xs text-slate-400">{fa(e.questionCount)} سؤال</span>
            </div>
          </button>
        ))}
      </div>
      {!list.length && <p className="text-slate-500">آزمونی یافت نشد.</p>}
    </div>
  );
}

function ExamEditor({
  examId,
  onBack,
  onDeleted,
  show,
}: {
  examId: string;
  onBack: () => void;
  onDeleted: () => void;
  show: (t: string, k?: "ok" | "err") => void;
}) {
  const [exam, setExam] = useState<ExamMeta | null>(null);
  const [typed, setTyped] = useState<TypedFile | null>(null);
  const [rows, setRows] = useState<QRow[]>([]);
  const [pages, setPages] = useState<{ url: string; exists: boolean; size: number }[]>([]);
  const [savingMeta, setSavingMeta] = useState(false);
  const [savingKey, setSavingKey] = useState(false);
  const [savingQs, setSavingQs] = useState(false);
  const [ocr, setOcr] = useState<OcrStatus | null>(null);

  const load = useCallback(async () => {
    try {
      const arch = await api<{ exams: ExamMeta[] }>("/api/admin/exams");
      const ex = arch.exams.find((x) => x.id === examId);
      if (!ex) throw new Error("آزمون یافت نشد");
      setExam(ex);
      const t = await api<TypedFile | null>(`/api/admin/questions?id=${examId}`);
      setTyped(t);
      setRows(
        (t?.questions ?? []).map((q, i) => ({
          n: i + 1,
          stem: q.stem,
          opts: [q.opts[0] ?? "", q.opts[1] ?? "", q.opts[2] ?? "", q.opts[3] ?? ""],
          fig: !!q.fig,
          page: (t?.qPage?.[String(q.n)] ?? 0) + 1,
        })),
      );
      const p = await api<{ pages: { url: string; exists: boolean; size: number }[] }>(`/api/admin/pages?id=${examId}`);
      setPages(p.pages);
    } catch (e) {
      show(`خطا در بارگذاری آزمون: ${String(e)}`, "err");
    }
  }, [examId, show]);

  useEffect(() => {
    load();
  }, [load]);

  const pollOcr = useCallback(async () => {
    try {
      const st = await api<OcrStatus>(`/api/admin/ocr?id=${examId}`);
      setOcr(st);
      return st;
    } catch {
      return null;
    }
  }, [examId]);

  useEffect(() => {
    pollOcr();
    const t = window.setInterval(pollOcr, 6000);
    return () => window.clearInterval(t);
  }, [pollOcr]);

  const patch = async (p: Record<string, unknown>, msg: string) => {
    try {
      await api("/api/admin/exams", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ action: "update", id: examId, patch: p }),
      });
      show(msg);
      await load();
    } catch (e) {
      show(String(e), "err");
    }
  };

  const saveMeta = async () => {
    if (!exam) return;
    setSavingMeta(true);
    await patch(
      {
        year: Number(exam.year),
        period: exam.period,
        periodOrder: Number(exam.periodOrder ?? 2),
        series: exam.series ?? "A",
        discipline: exam.discipline,
        disciplineCode: (exam.disciplineCode ?? "").toUpperCase(),
        qualification: exam.qualification,
        qualificationCode: (exam.qualificationCode ?? "").toUpperCase(),
        officialTitle: exam.officialTitle ?? "",
        examDate: exam.examDate ?? "",
        durationMin: Number(exam.durationMin ?? 150),
        questionCount: Number(exam.questionCount),
        organizer: exam.organizer ?? "",
        negativeMark: exam.negativeMark ?? "1/3",
        sourceFile: exam.sourceFile ?? "",
      },
      "متادیتا ذخیره شد",
    );
    setSavingMeta(false);
  };

  const saveKey = async () => {
    if (!exam) return;
    setSavingKey(true);
    await patch({ answers: exam.answers ?? {}, cancelled: exam.cancelled ?? [] }, "کلید سؤالات ذخیره شد");
    setSavingKey(false);
  };

  const saveQuestions = async () => {
    if (!rows.length) return show("سؤالی برای ذخیره نیست", "err");
    setSavingQs(true);
    try {
      await api("/api/admin/questions", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ examId, questions: rows }),
      });
      show("سؤالات ذخیره شد و در اپ فعال است");
      await load();
    } catch (e) {
      show(String(e), "err");
    } finally {
      setSavingQs(false);
    }
  };

  const deleteExam = async () => {
    if (!window.confirm(`آزمون ${examId} به‌همراه تصاویر و سؤالاتش کامل حذف شود؟`)) return;
    try {
      await api("/api/admin/exams", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ action: "delete", id: examId }),
      });
      show("آزمون حذف شد");
      onDeleted();
    } catch (e) {
      show(String(e), "err");
    }
  };

  const rerun = async (pass: "A" | "B" | "C" | "reconcile" | "merge") => {
    try {
      const r = await api<{ started?: boolean; done?: boolean; output?: string }>("/api/admin/ocr", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ action: pass, examId }),
      });
      if (pass === "merge") {
        show(r.done ? "ادغام انجام و فایل تایپی ساخته شد" : `ادغام ناموفق: ${r.output?.slice(-200) ?? ""}`, r.done ? "ok" : "err");
        await load();
      } else if (pass === "reconcile") {
        show("reconcile سه‌پاسه در پس‌زمینه شروع شد (لاگ: scripts/admin-ocr-reconcile.log)");
      } else {
        show(`پاس ${pass} در پس‌زمینه شروع شد`);
      }
    } catch (e) {
      show(String(e), "err");
    }
  };

  const setPage = async (pageNum: number, file: File) => {
    const fd = new FormData();
    fd.append("examId", examId);
    fd.append("pageNum", String(pageNum));
    fd.append("file", file);
    try {
      await api("/api/admin/pages", { method: "POST", body: fd });
      show(`صفحهٔ ${fa(pageNum)} ذخیره شد`);
      await load();
    } catch (e) {
      show(String(e), "err");
    }
  };

  const deletePage = async (pageNum: number) => {
    if (!window.confirm(`صفحهٔ ${pageNum} از فهرست دفترچه حذف شود؟ (نگاشت سؤال‌ها به‌طور خودکار اصلاح می‌شود)`)) return;
    try {
      await api("/api/admin/pages", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ action: "delete", examId, pageNum }),
      });
      show("صفحه حذف شد");
      await load();
    } catch (e) {
      show(String(e), "err");
    }
  };

  if (!exam) return <p className="text-slate-500">در حال بارگذاری آزمون…</p>;

  const N = Number(exam.questionCount);
  const answers = exam.answers ?? {};
  const cancelled = new Set(exam.cancelled ?? []);

  return (
    <div className="space-y-8" dir="rtl">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <Button variant="outline" size="sm" onClick={onBack}>← بازگشت</Button>
          <h2 className="text-lg font-extrabold text-emerald-800">{exam.officialTitle ?? exam.id}</h2>
          <Badge variant="outline" className="font-mono text-[10px]" dir="ltr">{examId}</Badge>
        </div>
        <div className="flex gap-2">
          {typed && <Badge className="bg-emerald-600">سؤال تایپی فعال</Badge>}
          <Button variant="destructive" size="sm" className="bg-red-600 text-white hover:bg-red-700" onClick={deleteExam}>حذف کامل آزمون</Button>
        </div>
      </div>

      {ocr && (ocr.running || (ocr.pages > 0 && ocr.passA < ocr.pages)) && (
        <Card className="border-amber-200 bg-amber-50/60">
          <CardContent className="p-4 space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="font-bold text-amber-700">رونویسی OCR در جریان است…</span>
              <span className="text-amber-600">پاس A: {fa(ocr.passA)}/{fa(ocr.pages)} صفحه</span>
            </div>
            <Progress value={(ocr.passA / Math.max(1, ocr.pages)) * 100} />
            {ocr.logTail && (
              <pre className="max-h-32 overflow-auto rounded bg-white p-2 text-[11px] leading-5 text-slate-600" dir="rtl">
                {ocr.logTail}
              </pre>
            )}
          </CardContent>
        </Card>
      )}

      {/* متادیتا */}
      <Card>
        <CardHeader className="pb-2"><CardTitle className="text-base">مشخصات آزمون</CardTitle></CardHeader>
        <CardContent className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <Field label="سال"><Input type="number" value={exam.year} onChange={(e) => setExam({ ...exam, year: Number(e.target.value) })} /></Field>
          <Field label="دوره">
            <select className="h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={exam.period} onChange={(e) => setExam({ ...exam, period: e.target.value })}>
              {PERIODS.map((p) => <option key={p}>{p}</option>)}
            </select>
          </Field>
          <Field label="رشته">
            <select
              className="h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm"
              value={exam.discipline}
              onChange={(e) => {
                const d = DISCIPLINES.find((x) => x[0] === e.target.value);
                const q0 = (QUALIFICATIONS_BY_DISCIPLINE[e.target.value] ?? [])[0] ?? ["", ""];
                setExam({ ...exam, discipline: e.target.value, disciplineCode: d?.[1] ?? exam.disciplineCode, qualification: q0[0] || null, qualificationCode: q0[1] || null });
              }}
            >
              {DISCIPLINES.map(([name]) => <option key={name}>{name}</option>)}
            </select>
          </Field>
          <Field label="صلاحیت">
            <select
              className="h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm"
              value={exam.qualification ?? ""}
              onChange={(e) => {
                const q = (QUALIFICATIONS_BY_DISCIPLINE[exam.discipline] ?? []).find((x) => x[0] === e.target.value);
                setExam({ ...exam, qualification: e.target.value || null, qualificationCode: q?.[1] ?? exam.qualificationCode ?? null });
              }}
            >
              {qualOptions(exam.discipline, exam.qualification, exam.qualificationCode).map(([name]) => (
                <option key={name || "none"} value={name}>{name || "تک‌صلاحیت"}</option>
              ))}
            </select>
          </Field>
          <Field label="تاریخ آزمون"><Input value={exam.examDate ?? ""} onChange={(e) => setExam({ ...exam, examDate: e.target.value })} placeholder="1404/10/04" /></Field>
          <Field label="مدت (دقیقه)"><Input type="number" value={exam.durationMin ?? 150} onChange={(e) => setExam({ ...exam, durationMin: Number(e.target.value) })} /></Field>
          <Field label="تعداد سؤال"><Input type="number" value={exam.questionCount} onChange={(e) => setExam({ ...exam, questionCount: Number(e.target.value) })} /></Field>
          <Field label="نمرهٔ منفی"><Input value={exam.negativeMark ?? ""} onChange={(e) => setExam({ ...exam, negativeMark: e.target.value })} /></Field>
          <Field label="عنوان رسمی" className="col-span-2"><Input value={exam.officialTitle ?? ""} onChange={(e) => setExam({ ...exam, officialTitle: e.target.value })} /></Field>
          <Field label="فایل منبع (PDF در upload/)" className="col-span-2"><Input value={exam.sourceFile ?? ""} onChange={(e) => setExam({ ...exam, sourceFile: e.target.value })} dir="ltr" /></Field>
          <div className="col-span-2 flex items-end sm:col-span-4">
            <Button onClick={saveMeta} disabled={savingMeta}>{savingMeta ? "در حال ذخیره…" : "ذخیرهٔ مشخصات"}</Button>
          </div>
        </CardContent>
      </Card>

      {/* کلید سؤالات */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base flex items-center justify-between">
            <span>کلید سؤالات ({fa(Object.keys(answers).length)} از {fa(N)})</span>
            <div className="flex gap-2">
              <Button size="sm" variant="outline" onClick={() => setExam({ ...exam, answers: {}, cancelled: [] })}>پاک کردن کل کلید</Button>
              <Button size="sm" onClick={saveKey} disabled={savingKey}>{savingKey ? "…" : "ذخیرهٔ کلید"}</Button>
            </div>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 lg:grid-cols-6">
            {Array.from({ length: N }, (_, i) => i + 1).map((n) => {
              const a = answers[String(n)];
              const isCancel = cancelled.has(n);
              return (
                <div key={n} className={`rounded-lg border p-2 text-center ${isCancel ? "border-red-200 bg-red-50" : a ? "border-emerald-200 bg-emerald-50/50" : "border-slate-200"}`}>
                  <div className="flex items-center justify-between text-xs font-bold text-slate-500">
                    <span>{fa(n)}</span>
                    <button
                      className={`rounded px-1 text-[10px] ${isCancel ? "bg-red-600 text-white" : "bg-slate-200 text-slate-500"}`}
                      title="سؤال حذفی (کلید باطل)"
                      onClick={() => {
                        const c = new Set(exam.cancelled ?? []);
                        if (c.has(n)) c.delete(n); else c.add(n);
                        setExam({ ...exam, cancelled: [...c].sort((x, y) => x - y) });
                      }}
                    >
                      حذف
                    </button>
                  </div>
                  <div className="mt-1 flex justify-center gap-1">
                    {[1, 2, 3, 4].map((o) => (
                      <button
                        key={o}
                        className={`h-7 w-7 rounded text-xs font-bold ${a === o ? "bg-emerald-600 text-white" : "bg-white text-slate-500 border border-slate-200 hover:border-emerald-400"}`}
                        onClick={() => {
                          const an = { ...(exam.answers ?? {}) };
                          if (an[String(n)] === o) delete an[String(n)]; else an[String(n)] = o;
                          setExam({ ...exam, answers: an });
                        }}
                      >
                        {fa(o)}
                      </button>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {/* سؤالات تایپی */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base flex flex-wrap items-center justify-between gap-2">
            <span>سؤالات تایپی ({fa(rows.length)}) {typed?.method && <span className="text-xs font-normal text-slate-400">· {typed.method}</span>}</span>
            <div className="flex flex-wrap gap-2">
              <Button size="sm" variant="outline" onClick={() => rerun("A")} title="رونویسی دوبارهٔ صفحات فاقد چک‌پوینت">اجرای پاس A</Button>
              <Button size="sm" variant="outline" onClick={() => rerun("B")}>پاس B</Button>
              <Button size="sm" variant="outline" onClick={() => rerun("C")}>پاس C</Button>
              <Button size="sm" variant="outline" onClick={() => rerun("reconcile")}>reconcile</Button>
              <Button size="sm" variant="outline" onClick={() => rerun("merge")}>ادغام از کش</Button>
              <Button size="sm" onClick={() => { setRows([...rows, { n: rows.length + 1, stem: "", opts: ["", "", "", ""], fig: false, page: rows.at(-1)?.page ?? 1 }]); }}>+ سؤال</Button>
              <Button size="sm" onClick={saveQuestions} disabled={savingQs || !rows.length}>{savingQs ? "…" : "ذخیرهٔ سؤالات"}</Button>
            </div>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {!rows.length && (
            <p className="rounded-lg bg-slate-50 p-3 text-sm text-slate-500">
              هنوز سؤال تایپی برای این آزمون ثبت نشده است. اگر PDF منبع موجود است، «اجرای پاس A» را بزنید تا صفحات رونویسی شوند؛ بعد «ادغام از کش» فایل تایپی را می‌سازد.
            </p>
          )}
          {rows.map((q, i) => (
            <div key={i} className="rounded-xl border border-slate-200 p-3 space-y-2">
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <Badge variant="outline" className="font-bold">{fa(i + 1)}</Badge>
                <label className="flex items-center gap-1 text-slate-500">
                  <input type="checkbox" checked={q.fig} onChange={(e) => upd(rows, setRows, i, { fig: e.target.checked })} />
                  شکل‌دار
                </label>
                <label className="flex items-center gap-1 text-slate-500">
                  صفحهٔ دفترچه:
                  <Input className="h-7 w-16" type="number" min={1} value={q.page} onChange={(e) => upd(rows, setRows, i, { page: Math.max(1, Number(e.target.value)) })} />
                </label>
                {answers[String(i + 1)] ? (
                  <Badge className="bg-emerald-100 text-emerald-800 hover:bg-emerald-100">کلید: {fa(answers[String(i + 1)])}</Badge>
                ) : (
                  <Badge variant="secondary" className="text-amber-700">بدون کلید</Badge>
                )}
                {cancelled.has(i + 1) && <Badge className="bg-red-600">حذف‌شده</Badge>}
                <div className="ms-auto flex gap-1">
                  <Button size="sm" variant="ghost" disabled={i === 0} onClick={() => move(rows, setRows, i, -1)}>↑</Button>
                  <Button size="sm" variant="ghost" disabled={i === rows.length - 1} onClick={() => move(rows, setRows, i, 1)}>↓</Button>
                  <Button size="sm" variant="ghost" className="text-red-600" onClick={() => setRows(rows.filter((_, j) => j !== i).map((r, j) => ({ ...r, n: j + 1 })))}>حذف</Button>
                </div>
              </div>
              <Textarea rows={3} value={q.stem} onChange={(e) => upd(rows, setRows, i, { stem: e.target.value })} placeholder="متن صورت سؤال…" />
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                {q.opts.map((o, oi) => (
                  <Input key={oi} value={o} onChange={(e) => upd(rows, setRows, i, { opts: q.opts.map((x, j) => (j === oi ? e.target.value : x)) })} placeholder={`گزینهٔ ${fa(oi + 1)}`} />
                ))}
              </div>
            </div>
          ))}
        </CardContent>
      </Card>

      {/* صفحات دفترچه */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">صفحات دفترچه ({fa(pages.length)})</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-3 sm:grid-cols-5 lg:grid-cols-6">
            {pages.map((p, i) => (
              <div key={p.url} className="space-y-1 rounded-lg border border-slate-200 p-2 text-center">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={p.url} alt={`صفحهٔ ${i + 1}`} className="h-40 w-full rounded object-cover object-top" />
                <div className="text-[11px] font-bold text-slate-500">{fa(i + 1)} {p.exists ? "" : "(فایل نیست!)"}</div>
                <div className="flex justify-center gap-1">
                  <label className="cursor-pointer rounded bg-emerald-600 px-2 py-1 text-[10px] text-white">
                    جایگزینی
                    <input type="file" accept="image/*" className="hidden" onChange={(e) => { const f = e.target.files?.[0]; if (f) setPage(i + 1, f); e.target.value = ""; }} />
                  </label>
                  <Button size="sm" variant="ghost" className="h-6 px-1 text-[10px] text-red-600" onClick={() => deletePage(i + 1)}>حذف</Button>
                </div>
              </div>
            ))}
            <label className="flex h-48 cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed border-emerald-300 text-xs text-emerald-700 hover:bg-emerald-50">
              + افزودن صفحهٔ {fa(pages.length + 1)}
              <input type="file" accept="image/*" className="hidden" onChange={(e) => { const f = e.target.files?.[0]; if (f) setPage(pages.length + 1, f); e.target.value = ""; }} />
            </label>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function upd(rows: QRow[], setRows: (r: QRow[]) => void, i: number, p: Partial<QRow>) {
  setRows(rows.map((r, j) => (j === i ? { ...r, ...p } : r)));
}

function move(rows: QRow[], setRows: (r: QRow[]) => void, i: number, dir: -1 | 1) {
  const j = i + dir;
  if (j < 0 || j >= rows.length) return;
  const next = [...rows];
  [next[i], next[j]] = [next[j], next[i]];
  setRows(next.map((r, k) => ({ ...r, n: k + 1 })));
}

function Field({ label, children, className = "" }: { label: string; children: React.ReactNode; className?: string }) {
  return (
    <div className={className}>
      <Label className="mb-1 block text-xs text-slate-500">{label}</Label>
      {children}
    </div>
  );
}

function OcrSection({
  show,
  onRegistered,
  onOpenExam,
}: {
  show: (t: string, k?: "ok" | "err") => void;
  onRegistered: () => void;
  onOpenExam: (id: string) => void;
}) {
  const [meta, setMeta] = useState({
    year: 1404,
    period: "دی",
    discipline: "عمران",
    disciplineCode: "CIVIL",
    qualification: "اجرا",
    qualificationCode: "EXECUTION",
    durationMin: 150,
    questionCount: 60,
    examDate: "",
    series: "A",
    negativeMark: "1/3",
  });
  const [pdfFile, setPdfFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState<OcrStatus | null>(null);
  const [pollId, setPollId] = useState<string | null>(null);

  useEffect(() => {
    if (!pollId) return;
    const t = window.setInterval(async () => {
      try {
        const st = await api<OcrStatus>(`/api/admin/ocr?id=${pollId}`);
        setStatus(st);
      } catch {
        // ignore
      }
    }, 6000);
    return () => window.clearInterval(t);
  }, [pollId]);

  const submit = async () => {
    if (!pdfFile) return show("فایل PDF دفترچه را انتخاب کنید", "err");
    if (meta.questionCount < 1) return show("تعداد سؤال را درست وارد کنید", "err");
    setBusy(true);
    try {
      const fd = new FormData();
      fd.append("pdf", pdfFile);
      fd.append("meta", JSON.stringify(meta));
      const r = await api<{ examId: string; pages: number; ocrStarted: boolean }>("/api/admin/ocr", { method: "POST", body: fd });
      show(`آزمون ${r.examId} با ${fa(r.pages)} صفحه ثبت شد${r.ocrStarted ? " — رونویسی OCR شروع شد" : ""}`);
      setPollId(r.examId);
      onRegistered();
    } catch (e) {
      show(String(e), "err");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6" dir="rtl">
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">آپلود دفترچهٔ جدید (PDF اسکن‌شده)</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-xs leading-5 text-slate-500">
            PDF دفترچه را آپلود کنید: صفحات آن به‌صورت خودکار رندر و در اپ به‌عنوان دفترچهٔ تصویری نمایش داده می‌شود و سپس هر صفحه با مدل بینایی ماشین عیناً به متن تایپی (صورت سؤال + ۴ گزینه) رونویسی می‌شود. رونویسی چک‌پوینتی است؛ با قطع اینترنت یا بستن صفحه، از همان‌جا ادامه می‌دهد.
          </p>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Field label="سال"><Input type="number" value={meta.year} onChange={(e) => setMeta({ ...meta, year: Number(e.target.value) })} /></Field>
            <Field label="دوره">
              <select className="h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={meta.period} onChange={(e) => setMeta({ ...meta, period: e.target.value })}>
                {PERIODS.map((p) => <option key={p}>{p}</option>)}
              </select>
            </Field>
            <Field label="رشته">
              <select className="h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={meta.discipline} onChange={(e) => {
                const d = DISCIPLINES.find((x) => x[0] === e.target.value);
                const q0 = (QUALIFICATIONS_BY_DISCIPLINE[e.target.value] ?? [])[0] ?? ["", ""];
                setMeta({ ...meta, discipline: e.target.value, disciplineCode: d?.[1] ?? "CIVIL", qualification: q0[0], qualificationCode: q0[1] });
              }}>
                {DISCIPLINES.map(([name]) => <option key={name}>{name}</option>)}
              </select>
            </Field>
            <Field label="صلاحیت">
              <select className="h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={meta.qualification} onChange={(e) => {
                const q = (QUALIFICATIONS_BY_DISCIPLINE[meta.discipline] ?? []).find((x) => x[0] === e.target.value);
                setMeta({ ...meta, qualification: e.target.value, qualificationCode: q?.[1] ?? "" });
              }}>
                {qualOptions(meta.discipline, meta.qualification, meta.qualificationCode).map(([name]) => (
                  <option key={name || "none"} value={name}>{name || "تک‌صلاحیت"}</option>
                ))}
              </select>
            </Field>
            <Field label="تعداد سؤال"><Input type="number" value={meta.questionCount} onChange={(e) => setMeta({ ...meta, questionCount: Number(e.target.value) })} /></Field>
            <Field label="مدت (دقیقه)"><Input type="number" value={meta.durationMin} onChange={(e) => setMeta({ ...meta, durationMin: Number(e.target.value) })} /></Field>
            <Field label="تاریخ آزمون"><Input value={meta.examDate} onChange={(e) => setMeta({ ...meta, examDate: e.target.value })} placeholder="1404/10/04" /></Field>
            <Field label="نمرهٔ منفی"><Input value={meta.negativeMark} onChange={(e) => setMeta({ ...meta, negativeMark: e.target.value })} /></Field>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <label className="cursor-pointer rounded-lg border-2 border-dashed border-emerald-300 px-4 py-3 text-sm text-emerald-700 hover:bg-emerald-50">
              {pdfFile ? `PDF انتخاب شد: ${pdfFile.name}` : "انتخاب فایل PDF دفترچه…"}
              <input type="file" accept="application/pdf" className="hidden" onChange={(e) => setPdfFile(e.target.files?.[0] ?? null)} />
            </label>
            <Button onClick={submit} disabled={busy}>{busy ? "در حال ثبت…" : "ثبت آزمون + شروع رونویسی"}</Button>
          </div>
        </CardContent>
      </Card>

      {status && (
        <Card className={status.done ? "border-emerald-300" : "border-amber-200"}>
          <CardHeader className="pb-2">
            <CardTitle className="text-base flex items-center justify-between">
              <span>وضعیت رونویسی {status.examId}</span>
              {status.done && <Button size="sm" onClick={() => onOpenExam(status.examId)}>رفتن به ویرایشگر (کلید + بازبینی متن)</Button>}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="grid grid-cols-3 gap-2 text-center text-xs">
              <div className="rounded-lg bg-slate-50 p-2">پاس A: {fa(status.passA)}/{fa(status.pages)}</div>
              <div className="rounded-lg bg-slate-50 p-2">پاس B: {fa(status.passB)}/{fa(status.pages)}</div>
              <div className="rounded-lg bg-slate-50 p-2">پاس C: {fa(status.passC)}/{fa(status.pages)}</div>
            </div>
            <Progress value={(status.passA / Math.max(1, status.pages)) * 100} />
            {status.done && <Badge className="bg-emerald-600">فایل سؤالات تایپی ساخته شد — مرحلهٔ بعد: کلید سؤالات را در ویرایشگر ثبت کنید</Badge>}
            {status.logTail && (
              <pre className="max-h-48 overflow-auto rounded bg-slate-900 p-3 text-[11px] leading-5 text-emerald-200" dir="rtl">{status.logTail}</pre>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}

function NewsSection({ show }: { show: (t: string, k?: "ok" | "err") => void }) {
  const [items, setItems] = useState<NewsItem[]>([]);
  const [updatedAt, setUpdatedAt] = useState<string>("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api<NewsFile>("/api/admin/news")
      .then((d) => { setItems(d.items ?? []); setUpdatedAt(d.updatedAt ?? ""); })
      .catch((e) => show(String(e), "err"));
  }, [show]);

  const save = async () => {
    setBusy(true);
    try {
      await api("/api/admin/news", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ items }) });
      show("اخبار ذخیره شد");
    } catch (e) {
      show(String(e), "err");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4" dir="rtl">
      <Card className="border-amber-200 bg-amber-50/50">
        <CardContent className="p-3 text-xs text-amber-700">
          توجه: ربات روزانه اخبار سایت inbr.ir را خودکار به‌روزرسانی می‌کند و روی فایل می‌نویسد؛ ویرایش‌های دستی ممکن است فردا جایگزین شوند. برای اطلاعیهٔ ثابت دستی، متن را در همین‌جا اضافه کنید.
          {updatedAt && <span className="block mt-1 text-amber-500">آخرین به‌روزرسانی: {updatedAt}</span>}
        </CardContent>
      </Card>
      <div className="space-y-2">
        {items.map((it, i) => (
          <div key={i} className="space-y-2 rounded-xl border border-slate-200 p-3">
            <div className="flex items-center justify-between">
              <Badge variant="outline">{fa(i + 1)}</Badge>
              <Button size="sm" variant="ghost" className="text-red-600" onClick={() => setItems(items.filter((_, j) => j !== i))}>حذف</Button>
            </div>
            <Input value={it.title ?? ""} onChange={(e) => setItems(items.map((x, j) => (j === i ? { ...x, title: e.target.value } : x)))} placeholder="تیتر خبر…" />
            <Input value={it.link ?? ""} onChange={(e) => setItems(items.map((x, j) => (j === i ? { ...x, link: e.target.value } : x)))} placeholder="لینک (اختیاری)" dir="ltr" />
          </div>
        ))}
        <Button variant="outline" onClick={() => setItems([...items, { title: "", link: "" }])}>+ خبر جدید</Button>
      </div>
      <Button onClick={save} disabled={busy}>{busy ? "…" : "ذخیرهٔ اخبار"}</Button>
    </div>
  );
}

function ContentSection({ show }: { show: (t: string, k?: "ok" | "err") => void }) {
  const [files, setFiles] = useState<{ name: string; size: number; mtime: number }[]>([]);
  const [current, setCurrent] = useState<string | null>(null);
  const [raw, setRaw] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api<{ files: { name: string; size: number; mtime: number }[] }>("/api/admin/content")
      .then((d) => setFiles(d.files))
      .catch((e) => show(String(e), "err"));
  }, [show]);

  const open = async (name: string) => {
    try {
      const d = await api<{ data: unknown }>(`/api/admin/content?file=${encodeURIComponent(name)}`);
      setCurrent(name);
      setRaw(JSON.stringify(d.data, null, 2));
    } catch (e) {
      show(String(e), "err");
    }
  };

  const validate = () => {
    try {
      JSON.parse(raw);
      show("JSON معتبر است ✓");
    } catch (e) {
      show(`JSON نامعتبر: ${String(e)}`, "err");
    }
  };

  const save = async () => {
    if (!current) return;
    let data: unknown;
    try {
      data = JSON.parse(raw);
    } catch (e) {
      return show(`JSON نامعتبر — ذخیره نشد: ${String(e)}`, "err");
    }
    setBusy(true);
    try {
      await api("/api/admin/content", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ file: current, data }) });
      show(`${current} ذخیره شد (بکاپ در db/backups/)`);
    } catch (e) {
      show(String(e), "err");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4" dir="rtl">
      <p className="text-sm text-slate-500">ویرایش مستقیم فایل‌های محتوایی درس‌ها (مباحث، راهنماها، آیین‌نامه‌ها، کتاب‌های ویژه). قبل از ذخیره، اعتبارسنجی JSON را بزنید.</p>
      <div className="flex flex-wrap gap-2">
        {files.map((f) => (
          <button
            key={f.name}
            onClick={() => open(f.name)}
            className={`rounded-lg border px-3 py-2 text-xs font-mono transition ${current === f.name ? "border-emerald-400 bg-emerald-50 text-emerald-800" : "border-slate-200 bg-white text-slate-600 hover:border-emerald-300"}`}
            dir="ltr"
          >
            {f.name} <span className="text-slate-400">({kb(f.size)})</span>
          </button>
        ))}
      </div>
      {current && (
        <div className="space-y-2">
          <div className="flex items-center gap-2">
            <Badge className="bg-emerald-700" dir="ltr">{current}</Badge>
            <Button size="sm" variant="outline" onClick={validate}>اعتبارسنجی JSON</Button>
            <Button size="sm" onClick={save} disabled={busy}>{busy ? "…" : "ذخیره"}</Button>
          </div>
          <Textarea rows={22} value={raw} onChange={(e) => setRaw(e.target.value)} className="font-mono text-xs" dir="ltr" />
        </div>
      )}
    </div>
  );
}

function DeploySection({ show }: { show: (t: string, k?: "ok" | "err") => void }) {
  const [message, setMessage] = useState("");
  const [log, setLog] = useState("");
  const [busy, setBusy] = useState(false);
  const timer = useRef<number | null>(null);

  const refresh = useCallback(async () => {
    try {
      const d = await api<{ logTail: string; finished: boolean }>("/api/admin/deploy");
      setLog(d.logTail || "— هنوز دیپلویی از پنل اجرا نشده —");
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    refresh();
    return () => {
      if (timer.current) window.clearInterval(timer.current);
    };
  }, [refresh]);

  const deploy = async () => {
    setBusy(true);
    try {
      await api("/api/admin/deploy", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ message }) });
      show("دیپلوی شروع شد — پس از push، GitHub Actions بیلد و انتشار می‌کند (۳ تا ۵ دقیقه)");
      timer.current = window.setInterval(refresh, 5000);
    } catch (e) {
      show(String(e), "err");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4" dir="rtl">
      <Card className="border-emerald-100">
        <CardContent className="space-y-3 p-4">
          <p className="text-xs leading-5 text-slate-500">
            انتشار = کامیت + push به main. بعد از push، workflow خودِ مخزن (GitHub Actions) داده‌ها را به‌طور خودکار آماده می‌کند، بیلد استاتیک می‌گیرد و روی GitHub Pages منتشر می‌کند. پنل مدیریت و API آن در نسخهٔ منتشرشده وجود ندارند و فقط روی دستگاه شما کار می‌کنند.
          </p>
          <div className="flex flex-wrap gap-2">
            <Input value={message} onChange={(e) => setMessage(e.target.value)} placeholder="پیام کامیت — مثل: update exams via admin panel" className="sm:flex-1" dir="ltr" />
            <Button onClick={deploy} disabled={busy || !message.trim()}>{busy ? "…" : "کامیت و انتشار"}</Button>
            <Button variant="outline" onClick={refresh}>بازخوانی لاگ</Button>
          </div>
        </CardContent>
      </Card>
      <pre className="max-h-72 overflow-auto rounded-xl bg-slate-900 p-4 text-[11px] leading-5 text-emerald-200" dir="ltr">{log}</pre>
    </div>
  );
}
