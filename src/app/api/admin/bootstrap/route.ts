import { NextRequest } from "next/server";
import { bad, listDir, ok, readJson, statFile } from "../_lib";

export const runtime = "nodejs";

type ExamMeta = {
  id: string;
  year: number;
  period: string;
  discipline: string;
  qualification: string;
  questionCount: number;
  answers?: Record<string, number>;
  cancelled?: number[];
  paperPages?: string[];
};

export async function GET(_req: NextRequest) {
  try {
    const arch = await readJson<{ exams: ExamMeta[] }>("db/official-exams.json");
    const news = (await readJson<{ items?: unknown[] }>("db/news.json").catch(() => ({ items: [] }))) as {
      items?: unknown[];
    };
    const exams = arch.exams.map((e) => ({
      id: e.id,
      year: e.year,
      period: e.period,
      discipline: e.discipline,
      qualification: e.qualification,
      questionCount: e.questionCount,
      pages: e.paperPages?.length ?? 0,
      hasTyped: false, // در پایین پر می‌شود
      answersCount: Object.keys(e.answers ?? {}).length,
      cancelledCount: e.cancelled?.length ?? 0,
    }));
    const typedFiles = await listDir("db/exam-questions");
    const typedIds = new Set(
      typedFiles.filter((f) => f.endsWith(".json")).map((f) => f.replace(/\.json$/, "")),
    );
    for (const e of exams) e.hasTyped = typedIds.has(e.id);
    const dbFiles: { name: string; size: number; mtime: number }[] = [];
    for (const f of await listDir("db")) {
      if (!f.endsWith(".json")) continue;
      const st = await statFile(`db/${f}`);
      if (st) dbFiles.push({ name: f, size: st.size, mtime: st.mtime });
    }
    const pkg = await readJson<{ version: string }>("package.json");
    const typedQuestions = exams.reduce((s, e) => s + (e.hasTyped ? e.questionCount : 0), 0);
    return ok({
      exams,
      typedQuestions,
      totals: {
        exams: exams.length,
        typed: exams.filter((e) => e.hasTyped).length,
        typedQuestions,
        answers: exams.reduce((s, e) => s + e.answersCount, 0),
        news: news.items?.length ?? 0,
      },
      dbFiles,
      version: pkg.version,
      serverTime: new Date().toISOString(),
    });
  } catch (e) {
    return bad(`خطا در خواندن داده‌ها: ${String(e)}`, 500);
  }
}
