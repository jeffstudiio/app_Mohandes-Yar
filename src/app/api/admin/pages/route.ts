import { NextRequest } from "next/server";
import sharp from "sharp";
import { promises as fsp } from "fs";
import path from "path";
import { bad, ok, readJson, statFile, syncPublicData, writeJsonRel, ROOT } from "../_lib";

export const runtime = "nodejs";

type ExamMeta = Record<string, unknown> & { id: string; paperPages?: string[] };

export async function GET(req: NextRequest) {
  const id = req.nextUrl.searchParams.get("id") ?? "";
  if (!id || !/^[0-9]{4}-[a-z0-9-]+$/.test(id)) return bad("شناسهٔ آزمون نامعتبر است");
  const arch = await readJson<{ exams: ExamMeta[] }>("db/official-exams.json");
  const exam = arch.exams.find((e) => e.id === id);
  if (!exam) return bad(`آزمون یافت نشد: ${id}`, 404);
  const pages = exam.paperPages ?? [];
  const out: { url: string; exists: boolean; size: number }[] = [];
  for (let i = 0; i < pages.length; i++) {
    const rel = `public${pages[i]}`;
    const st = await statFile(rel);
    out.push({ url: pages[i], exists: !!st, size: st?.size ?? 0 });
  }
  return ok({ pages: out });
}

export async function POST(req: NextRequest) {
  const ct = req.headers.get("content-type") ?? "";
  try {
    const arch = await readJson<{ generatedAt?: string; exams: ExamMeta[] }>("db/official-exams.json");

    if (ct.includes("multipart/form-data")) {
      // جایگزینی/افزودن تصویر یک صفحه
      const form = await req.formData();
      const examId = String(form.get("examId") ?? "");
      const pageNum = Number(form.get("pageNum") ?? 0); // 1-based
      const file = form.get("file") as File | null;
      const exam = arch.exams.find((e) => e.id === examId);
      if (!exam) return bad(`آزمون یافت نشد: ${examId}`, 404);
      if (!file) return bad("فایل تصویر ارسال نشده است");
      if (!(pageNum >= 1 && pageNum <= 400)) return bad("شمارهٔ صفحه نامعتبر است");
      const buf = Buffer.from(await file.arrayBuffer());
      if (buf.length > 25 * 1024 * 1024) return bad("حجم تصویر بیش از ۲۵ مگابایت است", 413);

      const dir = path.join(ROOT, "public", "exams", examId);
      await fsp.mkdir(dir, { recursive: true });
      const abs = path.join(dir, `p${String(pageNum).padStart(2, "0")}.jpg`);
      await sharp(buf)
        .rotate()
        .resize({ width: 1240, withoutEnlargement: true })
        .jpeg({ quality: 80 })
        .toFile(abs);

      const url = `/exams/${examId}/p${String(pageNum).padStart(2, "0")}.jpg`;
      const pages = exam.paperPages ?? [];
      if (pageNum > pages.length) {
        // صفحات میانی نباید خالی بمانند — فقط افزودن در ادامه مجاز است
        if (pageNum !== pages.length + 1) {
          return bad(`فقط می‌توانید صفحهٔ ${pages.length + 1} را اضافه کنید (صفحات متوالی باشند)`, 422);
        }
        pages.push(url);
        exam.paperPages = pages;
      }
      // اگر صفحهٔ موجود جایگزین شد فقط فایل نوشته شد — نیازی به تغییر آرشیو نیست
      arch.generatedAt = new Date().toISOString();
      await writeJsonRel("db/official-exams.json", arch);
      await syncPublicData("official-exams.json");
      return ok({ done: true, url, pages: pages.length });
    }

    // JSON: حذف صفحه
    const body = (await req.json()) as { action?: string; examId?: string; pageNum?: number };
    if (body.action !== "delete") return bad("action نامعتبر است");
    const exam = arch.exams.find((e) => e.id === String(body.examId ?? ""));
    if (!exam) return bad("آزمون یافت نشد", 404);
    const pages = exam.paperPages ?? [];
    const idx = Number(body.pageNum ?? 0) - 1; // 0-based
    if (!(idx >= 0 && idx < pages.length)) return bad("شمارهٔ صفحه خارج از بازه است");

    pages.splice(idx, 1);
    exam.paperPages = pages;

    // اصلاح نگاشت سؤال→صفحه در فایل تایپی (صفحه‌های بعدی یکی شیفت می‌خورند)
    const typedRel = `db/exam-questions/${exam.id}.json`;
    try {
      const typed = await readJson<{ qPage?: Record<string, number>; generatedAt?: string }>(typedRel);
      if (typed.qPage) {
        const fixed: Record<string, number> = {};
        for (const [n, v] of Object.entries(typed.qPage)) {
          const vi = Number(v);
          if (vi > idx) fixed[n] = vi - 1;
          else if (vi === idx) fixed[n] = Math.max(0, idx - 1);
          else fixed[n] = vi;
        }
        typed.qPage = fixed;
        typed.generatedAt = new Date().toISOString();
        await writeJsonRel(typedRel, typed);
        await syncPublicData(`exam-questions/${exam.id}.json`);
      }
    } catch {
      // فایل تایپی نبود — فقط آرشیو
    }

    arch.generatedAt = new Date().toISOString();
    await writeJsonRel("db/official-exams.json", arch);
    await syncPublicData("official-exams.json");
    return ok({ done: true, pages: pages.length });
  } catch (e) {
    return bad(`خطا در مدیریت صفحات: ${String(e)}`, 500);
  }
}
