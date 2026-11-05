import fs from "fs";
import path from "path";
import { NextResponse } from "next/server";
import type { MhyBand } from "@/lib/mhy/content-core";

// ─── Special books reading content (E-series) — db/special-books.json ───
// Response shape mirrors /api/mhy/regulations: { bookId, title, source, bands }

type SpecialBookData = Record<string, { title: string; source: string; meta: string; bands: MhyBand[] }>;

export async function GET(req: Request) {
  const bookId = new URL(req.url).searchParams.get("bookId");
  if (!bookId) return NextResponse.json({ error: "bookId required" }, { status: 400 });
  try {
    const all = JSON.parse(fs.readFileSync(path.join(process.cwd(), "db", "special-books.json"), "utf8")) as SpecialBookData;
    const book = all[bookId];
    if (!book) return NextResponse.json({ error: "not found" }, { status: 404 });
    return NextResponse.json({ bookId, title: book.title, source: book.source, bands: book.bands });
  } catch {
    return NextResponse.json({ error: "special books data unavailable" }, { status: 500 });
  }
}
