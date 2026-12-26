// کتابخانهٔ مشترک پنل مدیریت — فقط محلی (در بیلد استاتیک کل src/app/api کنار گذاشته می‌شود)
import { promises as fs, openSync } from "fs";
import path from "path";
import { spawn } from "child_process";
import { NextResponse } from "next/server";

export const ROOT = process.cwd();

export function ok(data: unknown) {
  return NextResponse.json(data);
}

export function bad(msg: string, status = 400) {
  return NextResponse.json({ error: msg }, { status });
}

export async function readJson<T = unknown>(rel: string): Promise<T> {
  const raw = await fs.readFile(path.join(ROOT, rel), "utf-8");
  return JSON.parse(raw) as T;
}

/** نوشتن JSON با بکاپ خودکار در db/backups/ */
export async function writeJsonRel(rel: string, data: unknown, backup = true): Promise<void> {
  const abs = path.join(ROOT, rel);
  if (backup) {
    try {
      const bdir = path.join(ROOT, "db", "backups");
      await fs.mkdir(bdir, { recursive: true });
      const prev = await fs.readFile(abs, "utf-8");
      const stamp = new Date().toISOString().replace(/[:.]/g, "-");
      await fs.writeFile(path.join(bdir, `${path.basename(abs)}.${stamp}.json`), prev, "utf-8");
    } catch {
      // فایل قبلی موجود نبود — بکاپ لازم نیست
    }
  }
  await fs.mkdir(path.dirname(abs), { recursive: true });
  await fs.writeFile(abs, JSON.stringify(data, null, 1) + "\n", "utf-8");
}

/** کپی همگام به public/data برای بیلد استاتیک محلی (در CI هم workflow همین کار را می‌کند) */
export async function syncPublicData(relFromDb: string): Promise<void> {
  try {
    const src = path.join(ROOT, "db", relFromDb);
    const dst = path.join(ROOT, "public", "data", relFromDb);
    await fs.mkdir(path.dirname(dst), { recursive: true });
    await fs.copyFile(src, dst);
  } catch {
    // public/data وجود ندارد — برای dev مهم نیست
  }
}

export async function fileExists(rel: string): Promise<boolean> {
  try {
    await fs.access(path.join(ROOT, rel));
    return true;
  } catch {
    return false;
  }
}

export async function statFile(rel: string): Promise<{ size: number; mtime: number } | null> {
  try {
    const st = await fs.stat(path.join(ROOT, rel));
    return { size: st.size, mtime: st.mtimeMs };
  } catch {
    return null;
  }
}

export async function listDir(rel: string): Promise<string[]> {
  try {
    const entries = await fs.readdir(path.join(ROOT, rel));
    return entries.sort();
  } catch {
    return [];
  }
}

export async function rmRf(rel: string): Promise<void> {
  try {
    await fs.rm(path.join(ROOT, rel), { recursive: true, force: true });
  } catch {
    // بهترین تلاش
  }
}

/** اجرای پس‌زمینه‌ایِ مستقل از چرخهٔ عمر route — خروجی به فایل لاگ */
export function spawnDetached(cmd: string[], logRel: string, truncate = false): number {
  const abs = path.join(ROOT, logRel);
  fs.mkdir(path.dirname(abs), { recursive: true }).catch(() => undefined);
  const out = openSync(abs, truncate ? "w" : "a");
  const child = spawn(cmd[0], cmd.slice(1), {
    cwd: ROOT,
    detached: true,
    stdio: ["ignore", out, out],
  });
  child.unref();
  return child.pid ?? 0;
}
