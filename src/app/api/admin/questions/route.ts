import { NextRequest } from "next/server";
import { bad, fileExists, ok, readJson, syncPublicData, writeJsonRel } from "../_lib";

export const runtime = "nodejs";

type TypedQuestion = { n: number; stem: string; opts: string[]; fig: boolean; page?: number };
type TypedFile = {
  schemaVersion: number;
  examId: string;
  generatedAt?: string;
  method?: string;
  questionCount: number;
  figures?: number;
  questions: { n: number; stem: string; opts: string[]; fig: boolean }[];
  qPage?: Record<string, number>;
  sourceFile?: string;
};

export async function GET(req: NextRequest) {
  const id = req.nextUrl.searchParams.get("id") ?? "";
  if (!id || !/^[0-9]{4}-[a-z0-9-]+$/.test(id)) return bad("شناسهٔ آزمون نامعتبر است");
  const rel = `db/exam-questions/${id}.json`;
  if (!(await fileExists(rel))) return ok(null);
  try {
    const data = await readJson<TypedFile>(rel);
    return ok(data);
  } catch (e) {
    return bad(`فایل سؤالات خراب است: ${String(e)}`, 500);
  }
}

export async function POST(req: NextRequest) {
  let body: { examId?: string; questions?: TypedQuestion[]; method?: string };
  try {
    body = await req.json();
  } catch {
    return bad("بدنهٔ درخواست JSON نیست");
  }
  const examId = String(body.examId ?? "");
  if (!/^[0-9]{4}-[a-z0-9-]+$/.test(examId)) return bad("شناسهٔ آزمون نامعتبر است");
  const qs = body.questions ?? [];
  if (!qs.length) return bad("هیچ سؤالی برای ذخیره نیامده است");

  // اعتبارسنجی سخت
  const problems: string[] = [];
  qs.forEach((q, i) => {
    if (q.n !== i + 1) problems.push(`ترتیب شماره‌ها: جای ${i + 1} شمارهٔ ${q.n} است`);
    if (!q.stem || !q.stem.trim()) problems.push(`سؤال ${i + 1}: صورت خالی است`);
    if (!Array.isArray(q.opts) || q.opts.length !== 4) problems.push(`سؤال ${i + 1}: تعداد گزینه‌ها ${q.opts?.length ?? 0} است (باید ۴ باشد)`);
    else if (q.opts.some((o) => !o || !String(o).trim())) problems.push(`سؤال ${i + 1}: یکی از گزینه‌ها خالی است`);
    if (!(Number(q.page) >= 1)) problems.push(`سؤال ${i + 1}: شمارهٔ صفحهٔ دفترچه نامعتبر است`);
  });
  if (problems.length) return bad(problems.slice(0, 6).join(" | "), 422);

  try {
    const arch = await readJson<{ generatedAt?: string; exams: (Record<string, unknown> & { id: string; questionCount?: number })[] }>(
      "db/official-exams.json",
    );
    const exam = arch.exams.find((e) => e.id === examId);
    if (!exam) return bad(`آزمون یافت نشد: ${examId}`, 404);

    const pages = (exam.paperPages as string[] | undefined)?.length ?? 0;
    for (const q of qs) {
      if (Number(q.page) > pages && pages > 0) {
        return bad(`سؤال ${q.n}: صفحهٔ ${q.page} بزرگ‌تر از تعداد صفحات دفترچه (${pages}) است`, 422);
      }
    }

    const prev = (await fileExists(`db/exam-questions/${examId}.json`))
      ? await readJson<TypedFile>(`db/exam-questions/${examId}.json`)
      : null;

    const questions = qs.map((q) => ({ n: q.n, stem: String(q.stem).trim(), opts: q.opts.map((o) => String(o)), fig: !!q.fig }));
    const qPage: Record<string, number> = {};
    for (const q of qs) qPage[String(q.n)] = Number(q.page) - 1; // اندیس 0-base مطابق قالب موجود

    const payload: TypedFile = {
      schemaVersion: 2,
      examId,
      generatedAt: new Date().toISOString(),
      method: body.method ?? (prev?.method ? `${prev.method}+admin` : "admin-manual-edit"),
      questionCount: questions.length,
      figures: questions.filter((q) => q.fig).length,
      questions,
      qPage,
      sourceFile: (exam.sourceFile as string) ?? prev?.sourceFile ?? "",
    };
    await writeJsonRel(`db/exam-questions/${examId}.json`, payload);
    await syncPublicData(`exam-questions/${examId}.json`);

    // همگام‌سازی تعداد سؤال در آرشیو (کم‌وزیاد کردن سؤال از پنل)
    if (Number(exam.questionCount) !== questions.length) {
      exam.questionCount = questions.length;
      arch.generatedAt = new Date().toISOString();
      await writeJsonRel("db/official-exams.json", arch);
      await syncPublicData("official-exams.json");
    }
    return ok({ done: true, questionCount: questions.length, figures: payload.figures });
  } catch (e) {
    return bad(`خطا در ذخیرهٔ سؤالات: ${String(e)}`, 500);
  }
}
