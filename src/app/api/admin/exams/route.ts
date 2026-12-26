import { NextRequest } from "next/server";
import { promises as fsp } from "fs";
import path from "path";
import { bad, fileExists, ok, readJson, rmRf, syncPublicData, writeJsonRel, ROOT } from "../_lib";

export const runtime = "nodejs";

type ExamMeta = Record<string, unknown> & { id: string };

// ترتیب تقویمی ماه شمسی برای periodOrder پیش‌فرض آزمون‌های جدید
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

// فیلدهای مجاز برای ویرایش از پنل
const EXAM_FIELDS = [
  "year",
  "period",
  "periodOrder",
  "series",
  "discipline",
  "disciplineCode",
  "qualification",
  "qualificationCode",
  "officialTitle",
  "examDate",
  "durationMin",
  "questionCount",
  "organizer",
  "negativeMark",
  "answers",
  "cancelled",
  "paperPages",
  "sourceFile",
] as const;

export async function GET(_req: NextRequest) {
  try {
    const arch = await readJson<{ exams: ExamMeta[] }>("db/official-exams.json");
    return ok(arch);
  } catch (e) {
    return bad(`خطا در خواندن آرشیو: ${String(e)}`, 500);
  }
}

export async function POST(req: NextRequest) {
  let body: { action?: string; id?: string; patch?: Record<string, unknown>; exam?: Record<string, unknown> };
  try {
    body = await req.json();
  } catch {
    return bad("بدنهٔ درخواست JSON نیست");
  }
  try {
    const arch = await readJson<{ schemaVersion?: number; generatedAt?: string; note?: string; exams: ExamMeta[] }>(
      "db/official-exams.json",
    );
    const action = body.action ?? "update";

    if (action === "update") {
      const id = String(body.id ?? "");
      const exam = arch.exams.find((e) => e.id === id);
      if (!exam) return bad(`آزمون یافت نشد: ${id}`, 404);
      const patch = body.patch ?? {};
      for (const [k, v] of Object.entries(patch)) {
        if (!(EXAM_FIELDS as readonly string[]).includes(k)) return bad(`فیلد غیرمجاز: ${k}`);
        (exam as Record<string, unknown>)[k] = v;
      }
      // validation سبک
      if ("questionCount" in patch && (Number(patch.questionCount) < 1 || Number(patch.questionCount) > 200)) {
        return bad("تعداد سؤال باید بین ۱ تا ۲۰۰ باشد");
      }
      if ("answers" in patch) {
        const n = Number(exam.questionCount);
        for (const [q, a] of Object.entries(patch.answers as Record<string, number>)) {
          const qi = Number(q);
          if (!(qi >= 1 && qi <= n)) return bad(`کلید سؤال ${q} خارج از بازهٔ ۱..${n} است`);
          if (!([1, 2, 3, 4] as number[]).includes(Number(a))) return bad(`کلید سؤال ${q} باید ۱ تا ۴ باشد`);
        }
      }
      if ("cancelled" in patch) {
        const n = Number(exam.questionCount);
        for (const c of patch.cancelled as number[]) {
          if (!(Number(c) >= 1 && Number(c) <= n)) return bad(`سؤال حذفی ${c} خارج از بازهٔ ۱..${n} است`);
        }
      }
    } else if (action === "create") {
      const ex = body.exam ?? {};
      const id = String(ex.id ?? "");
      if (!/^[0-9]{4}-[a-z0-9-]+$/.test(id)) {
        return bad("شناسهٔ آزمون باید مثل 1404-dey-civil-execution باشد (حروف کوچک لاتین، خط تیره)");
      }
      if (arch.exams.some((e) => e.id === id)) return bad(`آزمون با این شناسه از قبل موجود است: ${id}`, 409);
      const discipline = String(ex.discipline ?? "");
      const qualification = String(ex.qualification ?? "").trim();
      // رشته‌های تک‌صلاحیت (ترافیک، شهرسازی، نقشه‌برداری) صلاحیت خالی/null دارند
      if (!discipline) return bad("رشته الزامی است");
      const entry: ExamMeta = {
        id,
        year: Number(ex.year ?? 1404),
        period: String(ex.period ?? "دی"),
        periodOrder: Number(ex.periodOrder ?? PERIOD_ORDER[String(ex.period ?? "دی")] ?? 2),
        series: String(ex.series ?? "A"),
        discipline,
        disciplineCode: String(ex.disciplineCode ?? "").toUpperCase(),
        qualification: qualification || null,
        qualificationCode: String(ex.qualificationCode ?? "").toUpperCase() || null,
        officialTitle: String(ex.officialTitle ?? (qualification ? `${discipline} (${qualification})` : discipline)),
        examDate: String(ex.examDate ?? ""),
        durationMin: Number(ex.durationMin ?? 150),
        questionCount: Number(ex.questionCount ?? 0),
        organizer: String(ex.organizer ?? "شرکت خدمات آموزشی سنجش آموزش کشور"),
        negativeMark: String(ex.negativeMark ?? "1/3"),
        answers: {},
        cancelled: [],
        paperPages: [],
        sourceFile: String(ex.sourceFile ?? ""),
      };
      arch.exams.push(entry);
    } else if (action === "delete") {
      const id = String(body.id ?? "");
      const before = arch.exams.length;
      arch.exams = arch.exams.filter((e) => e.id !== id);
      if (arch.exams.length === before) return bad(`آزمون یافت نشد: ${id}`, 404);
      // حذف فایل‌های مرتبط (بهترین تلاش)
      await rmRf(`public/exams/${id}`);
      await rmRf(`scripts/ocr-pages/${id}`);
      await rmRf(`scripts/ocr-cache/${id}`);
      await rmRf(`scripts/ocr-cacheB/${id}`);
      await rmRf(`scripts/ocr-cacheC/${id}`);
      for (const rel of [`db/exam-questions/${id}.json`, `public/data/exam-questions/${id}.json`]) {
        try {
          await fsp.unlink(path.join(ROOT, rel));
        } catch {
          // نبود — مهم نیست
        }
      }
    } else {
      return bad(`action نامعتبر: ${action}`);
    }

    arch.generatedAt = new Date().toISOString();
    await writeJsonRel("db/official-exams.json", arch);
    await syncPublicData("official-exams.json");
    return ok({ done: true, exams: arch.exams.length });
  } catch (e) {
    return bad(`خطا در ذخیرهٔ آرشیو: ${String(e)}`, 500);
  }
}

/** آیا سؤالات تایپی این آزمون موجود است؟ (برای UI) */
export async function PUT(req: NextRequest) {
  const { searchParams } = req.nextUrl;
  const id = searchParams.get("id") ?? "";
  if (!id) return bad("پارامتر id الزامی است");
  return ok({ hasTyped: await fileExists(`db/exam-questions/${id}.json`) });
}
