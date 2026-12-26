import { NextRequest } from "next/server";
import { bad, ok, readJson, syncPublicData, writeJsonRel } from "../_lib";

export const runtime = "nodejs";

type NewsItem = Record<string, unknown>;
type NewsFile = { updatedAt?: string; source?: string; items: NewsItem[] };

export async function GET() {
  try {
    const data = await readJson<NewsFile>("db/news.json");
    return ok(data);
  } catch (e) {
    return bad(`خواندن اخبار ناموفق بود: ${String(e)}`, 500);
  }
}

export async function POST(req: NextRequest) {
  try {
    const body = (await req.json()) as { items?: NewsItem[] };
    const items = body.items ?? [];
    if (!Array.isArray(items)) return bad("items باید آرایه باشد");
    const cleaned = items.filter((it) => it && String(it.title ?? "").trim());
    const data: NewsFile = {
      updatedAt: new Date().toISOString(),
      source: "admin-panel",
      items: cleaned,
    };
    await writeJsonRel("db/news.json", data);
    await syncPublicData("news.json");
    return ok({ done: true, count: cleaned.length });
  } catch (e) {
    return bad(`ذخیرهٔ اخبار ناموفق بود: ${String(e)}`, 500);
  }
}
