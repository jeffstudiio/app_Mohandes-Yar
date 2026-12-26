import { NextRequest } from "next/server";
import { promises as fsp } from "fs";
import path from "path";
import { spawnSync } from "child_process";
import {
  bad,
  fileExists,
  ok,
  readJson,
  spawnDetached,
  syncPublicData,
  writeJsonRel,
  ROOT,
} from "../_lib";

export const runtime = "nodejs";

type ExamMeta = Record<string, unknown> & { id: string; paperPages?: string[] };

const PERIOD_SLUG: Record<string, string> = {
  "فروردین": "farvardin",
  "اردیبهشت": "ordibehesht",
  "خرداد": "khordad",
  "تیر": "tir",
  "مرداد": "mordad",
  "شهریور": "shahrivar",
  "مهر": "mehr",
  "آبان": "aban",
  "آذر": "azar",
  "دی": "dey",
  "بهمن": "bahman",
  "اسفند": "esfand",
};

// ترتیب تقویمی ماه برای periodOrder آزمون‌های جدید (متادیتا؛ مرتب‌سازی اپ به آن وابسته نیست)
const PERIOD_ORDER: Record<string, number> = {
  "فروردین": 1,
  "اردیبهشت": 2,
  "خرداد": 3,
  "تیر": 4,
  "مرداد": 5,
  "شهریور": 6,
  "مهر": 7,
  "آبان": 8,
  "آذر": 9,
  "دی": 10,
  "بهمن": 11,
  "اسفند": 12,
};

function pageLog(examId: string) {
  return `scripts/admin-ocr-${examId}.log`;
}

async function cpCount(cache: string, examId: string): Promise<number> {
  try {
    const files = await fsp.readdir(path.join(ROOT, cache, examId));
    return files.filter((f) => /^idx-\d+\.json$/.test(f)).length;
  } catch {
    return 0;
  }
}

function isRunning(pattern: string): boolean {
  const r = spawnSync("pgrep", ["-f", pattern], { encoding: "utf-8" });
  return r.status === 0 && (r.stdout ?? "").trim().length > 0;
}

// پایتونی که pypdfium2 دارد را پیدا کن (PATH سرور ممکن است به venv اشاره نکند)
let pyCache: string | null = null;
function pythonBin(): string {
  if (pyCache) return pyCache;
  const cands = [process.env.PYTHON3, "python3", "/home/z/.venv/bin/python3", "/usr/bin/python3"].filter(
    Boolean,
  ) as string[];
  for (const c of cands) {
    try {
      const r = spawnSync(c, ["-c", "import pypdfium2, sys; sys.exit(0)"], { timeout: 30_000 });
      if (r.status === 0) {
        pyCache = c;
        return c;
      }
    } catch {
      // بعدی
    }
  }
  pyCache = "python3";
  return pyCache;
}

export async function GET(req: NextRequest) {
  const id = req.nextUrl.searchParams.get("id") ?? "";
  if (!id || !/^[0-9]{4}-[a-z0-9-]+$/.test(id)) return bad("شناسهٔ آزمون نامعتبر است");
  const arch = await readJson<{ exams: ExamMeta[] }>("db/official-exams.json");
  const exam = arch.exams.find((e) => e.id === id);
  if (!exam) return bad(`آزمون یافت نشد: ${id}`, 404);
  const pages = exam.paperPages?.length ?? 0;
  const [a, b, c] = [await cpCount("scripts/ocr-cache", id), await cpCount("scripts/ocr-cacheB", id), await cpCount("scripts/ocr-cacheC", id)];
  const done = await fileExists(`db/exam-questions/${id}.json`);
  const running =
    isRunning(`ocr_exam_questions.py --only ${id}`) ||
    isRunning(`ocr_exam_passB.py --only ${id}`) ||
    isRunning(`ocr_exam_passC.py --only ${id}`);
  let logTail = "";
  try {
    const raw = await fsp.readFile(path.join(ROOT, pageLog(id)), "utf-8");
    logTail = raw.split("\n").slice(-40).join("\n");
  } catch {
    logTail = "";
  }
  return ok({ examId: id, pages, passA: a, passB: b, passC: c, done, running, logTail });
}

export async function POST(req: NextRequest) {
  const ct = req.headers.get("content-type") ?? "";

  if (ct.includes("multipart/form-data")) {
    // آپلود PDF آزمون جدید + متادیتا → ساخت آزمون → رندر دفترچه → شروع پاس A در پس‌زمینه
    try {
      const form = await req.formData();
      const pdf = form.get("pdf") as File | null;
      const metaRaw = String(form.get("meta") ?? "{}");
      const meta = JSON.parse(metaRaw) as Record<string, string | number>;
      if (!pdf) return bad("فایل PDF ارسال نشده است");
      const buf = Buffer.from(await pdf.arrayBuffer());
      if (buf.length > 200 * 1024 * 1024) return bad("حجم PDF بیش از ۲۰۰ مگابایت است", 413);

      const year = Number(meta.year ?? 1404);
      const period = String(meta.period ?? "دی");
      const periodSlug = PERIOD_SLUG[period] ?? "custom";
      const disciplineCode = String(meta.disciplineCode ?? "CIVIL").toUpperCase();
      const qualificationCode = String(meta.qualificationCode ?? "").toUpperCase();
      const examId = qualificationCode
        ? `${year}-${periodSlug}-${disciplineCode.toLowerCase()}-${qualificationCode.toLowerCase()}`
        : `${year}-${periodSlug}-${disciplineCode.toLowerCase()}`;

      const arch = await readJson<{ generatedAt?: string; exams: ExamMeta[] }>("db/official-exams.json");
      if (arch.exams.some((e) => e.id === examId)) {
        return bad(`آزمونی با شناسهٔ ${examId} از قبل موجود است؛ ابتدا آن را حذف کنید یا شناسه را تغییر دهید`, 409);
      }

      // ذخیرهٔ PDF در upload/ (منبع OCR)
      const upDir = path.join(ROOT, "upload");
      await fsp.mkdir(upDir, { recursive: true });
      let sourceFile = `${disciplineCode}-${qualificationCode || "EXAM"}.pdf`;
      if (await fileExists(`upload/${sourceFile}`)) {
        sourceFile = `${disciplineCode}-${qualificationCode || "EXAM"}-${Date.now()}.pdf`;
      }
      await fsp.writeFile(path.join(upDir, sourceFile), buf);

      // شمارش صفحات PDF
      const py = pythonBin();
      const pc = spawnSync(
        py,
        ["-c", "import pypdfium2 as p,sys;print(len(p.PdfDocument(sys.argv[1])))", path.join(upDir, sourceFile)],
        { encoding: "utf-8", timeout: 60_000 },
      );
      const pageCount = parseInt((pc.stdout ?? "").trim(), 10);
      if (!(pageCount >= 1 && pageCount <= 120)) {
        return bad(`شمارش صفحات PDF ناموفق بود: ${(pc.stderr || pc.stdout || "خروجی خالی").slice(-200)}`);
      }

      // رندر صفحات دفترچه برای نمایش در اپ
      const render = spawnSync(
        py,
        ["scripts/admin_render_pages.py", path.join(upDir, sourceFile), path.join(ROOT, "public", "exams", examId)],
        { encoding: "utf-8", timeout: 300_000, cwd: ROOT },
      );
      if (render.status !== 0) {
        return bad(`رندر صفحات ناموفق بود: ${(render.stderr || render.stdout || "").slice(-300)}`);
      }

      // ثبت آزمون در آرشیو (رشته‌های تک‌صلاحیت: صلاحیت null)
      const discipline = String(meta.discipline ?? "عمران");
      const qualification = String(meta.qualification ?? "").trim();
      const entry: ExamMeta = {
        id: examId,
        year,
        period,
        periodOrder: Number(meta.periodOrder ?? PERIOD_ORDER[period] ?? 2),
        series: String(meta.series ?? "A"),
        discipline,
        disciplineCode,
        qualification: qualification || null,
        qualificationCode: qualificationCode || null,
        officialTitle: String(meta.officialTitle ?? (qualification ? `${discipline} (${qualification})` : discipline)),
        examDate: String(meta.examDate ?? ""),
        durationMin: Number(meta.durationMin ?? 150),
        questionCount: Number(meta.questionCount ?? 0),
        organizer: String(meta.organizer ?? "شرکت خدمات آموزشی سنجش آموزش کشور"),
        negativeMark: String(meta.negativeMark ?? "1/3"),
        answers: {},
        cancelled: [],
        paperPages: Array.from({ length: pageCount }, (_, i) => `/exams/${examId}/p${String(i + 1).padStart(2, "0")}.jpg`),
        sourceFile,
      };
      arch.exams.push(entry);
      arch.generatedAt = new Date().toISOString();
      await writeJsonRel("db/official-exams.json", arch);
      await syncPublicData("official-exams.json");

      // شروع پاس A در پس‌زمینه (چک‌پوینتی و مقاوم به قطعی)
      if (Number(meta.questionCount ?? 0) > 0) {
        spawnDetached([pythonBin(), "scripts/ocr_exam_questions.py", "--only", examId], pageLog(examId), true);
      }

      return ok({ done: true, examId, pages: pageCount, sourceFile, ocrStarted: Number(meta.questionCount ?? 0) > 0 });
    } catch (e) {
      return bad(`خطا در آپلود آزمون: ${String(e)}`, 500);
    }
  }

  // JSON: rerun / merge
  try {
    const body = (await req.json()) as { action?: string; examId?: string; pass?: string };
    const examId = String(body.examId ?? "");
    if (!/^[0-9]{4}-[a-z0-9-]+$/.test(examId)) return bad("شناسهٔ آزمون نامعتبر است");
    const arch = await readJson<{ exams: ExamMeta[] }>("db/official-exams.json");
    if (!arch.exams.some((e) => e.id === examId)) return bad("آزمون یافت نشد", 404);

    if (body.action === "merge") {
      // ادغام از چک‌پوینت‌ها — همگام و سریع (بدون تماس با مدل)
      const r = spawnSync(pythonBin(), ["scripts/ocr_exam_questions.py", "--check", "--only", examId], {
        encoding: "utf-8",
        timeout: 120_000,
        cwd: ROOT,
      });
      const tail = ((r.stdout ?? "") + "\n" + (r.stderr ?? "")).split("\n").slice(-25).join("\n");
      const done = await fileExists(`db/exam-questions/${examId}.json`);
      if (done) await syncPublicData(`exam-questions/${examId}.json`);
      return ok({ done, output: tail });
    }

    if (body.action === "reconcile") {
      spawnDetached(["python3", "scripts/reconcile_questions.py"], "scripts/admin-ocr-reconcile.log", true);
      return ok({ started: true });
    }

    if (body.action === "rerun") {
      const pass = String(body.pass ?? "A").toUpperCase();
      const map: Record<string, string[]> = {
        A: [pythonBin(), "scripts/ocr_exam_questions.py", "--only", examId],
        B: [pythonBin(), "scripts/ocr_exam_passB.py", "--only", examId],
        C: [pythonBin(), "scripts/ocr_exam_passC.py", "--only", examId],
      };
      const cmd = map[pass];
      if (!cmd) return bad("پاس نامعتبر (A/B/C)");
      spawnDetached(cmd, pageLog(examId), pass === "A");
      return ok({ started: true, pass });
    }

    return bad("action نامعتبر (rerun | merge | reconcile)");
  } catch (e) {
    return bad(`خطا: ${String(e)}`, 500);
  }
}
