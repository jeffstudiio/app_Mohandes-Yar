import { NextRequest } from "next/server";
import { promises as fsp } from "fs";
import path from "path";
import { bad, ok, spawnDetached, ROOT } from "../_lib";

export const runtime = "nodejs";

const LOG = "scripts/admin-deploy.log";

export async function GET() {
  try {
    const raw = await fsp.readFile(path.join(ROOT, LOG), "utf-8");
    const tail = raw.split("\n").slice(-60).join("\n");
    const done = /DEPLOY-OK|DEPLOY-FAIL|NOTHING-TO-COMMIT|deploy end/.test(raw.split("deploy start").pop() ?? "");
    return ok({ logTail: tail, finished: done });
  } catch {
    return ok({ logTail: "", finished: true });
  }
}

export async function POST(req: NextRequest) {
  try {
    const body = (await req.json()) as { message?: string };
    const msg = String(body.message ?? "").trim();
    if (!msg) return bad("پیام کامیت الزامی است");
    spawnDetached(["bash", "scripts/admin_deploy.sh", msg], LOG, true);
    return ok({ started: true });
  } catch (e) {
    return bad(`شروع دیپلوی ناموفق بود: ${String(e)}`, 500);
  }
}
