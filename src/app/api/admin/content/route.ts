import { NextRequest } from "next/server";
import { bad, listDir, ok, readJson, statFile, syncPublicData, writeJsonRel } from "../_lib";

export const runtime = "nodejs";

// فایل‌های محتوایی که از پنل قابل ویرایش‌اند (آرشیو آزمون‌ها و اخبار تب جدا دارند)
const EXTRA_FILES = ["content.json", "regulations.json", "special-books.json"];

function isAllowed(name: string): boolean {
  if (EXTRA_FILES.includes(name)) return true;
  if (/^mabhas\d+-structure\.json$/.test(name)) return true;
  if (/^guide-e\d+-structure\.json$/.test(name)) return true;
  return false;
}

export async function GET(req: NextRequest) {
  const file = req.nextUrl.searchParams.get("file");
  try {
    if (!file) {
      const names = new Set<string>();
      for (const f of await listDir("db")) if (isAllowed(f)) names.add(f);
      const files = [] as { name: string; size: number; mtime: number }[];
      for (const f of [...names].sort()) {
        const st = await statFile(`db/${f}`);
        if (st) files.push({ name: f, size: st.size, mtime: st.mtime });
      }
      return ok({ files });
    }
    if (!isAllowed(file)) return bad("این فایل از پنل قابل ویرایش نیست");
    const data = await readJson(`db/${file}`);
    return ok({ file, data });
  } catch (e) {
    return bad(`خواندن فایل ناموفق بود: ${String(e)}`, 500);
  }
}

export async function POST(req: NextRequest) {
  try {
    const body = (await req.json()) as { file?: string; data?: unknown };
    const file = String(body.file ?? "");
    if (!isAllowed(file)) return bad("این فایل از پنل قابل ویرایش نیست");
    if (body.data === undefined || body.data === null) return bad("محتوای خالی");
    // اعتبارسنجی سبک: باید JSON قابل استفاده بماند
    if (typeof body.data !== "object") return bad("محتوا باید یک شیء یا آرایهٔ JSON باشد");
    await writeJsonRel(`db/${file}`, body.data);
    await syncPublicData(file);
    return ok({ done: true, file });
  } catch (e) {
    return bad(`ذخیرهٔ فایل ناموفق بود: ${String(e)}`, 500);
  }
}
