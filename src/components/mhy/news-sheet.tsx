"use client";

import { BottomSheet } from "./ui";
import { jalaliFullLabel } from "@/lib/mhy/jalali";
import { faNum } from "@/lib/mhy/engines";
import { Newspaper, ExternalLink, Info } from "lucide-react";

/* ═══ صفحهٔ اخبار نظام مهندسی — لیست کامل اسکرولی (درخواست کاربر V3.1.2) ═══
 * داده از data/news.json که ربات روزانه (update-news.yml، هر ۲۴ ساعت) از inbr.ir
 * به‌روز می‌کند؛ کش آفلاین هم در localStorage داشبورد نگه داشته می‌شود. */

export type NewsItem = { title: string; link: string; ts?: number; src?: string };

const DAY = 86400000;

/** برچسب تازگی خبر — امروز / دیروز / تاریخ کامل جلالی */
function newsAgeLabel(ts?: number): string | null {
  if (!ts) return null;
  const today = Math.floor(Date.now() / DAY);
  const day = Math.floor(ts / DAY);
  if (day === today) return "امروز";
  if (day === today - 1) return "دیروز";
  return jalaliFullLabel(ts);
}

export function NewsSheet({ items, onClose }: { items: NewsItem[] | null; onClose: () => void }) {
  const list = items ?? [];
  return (
    <BottomSheet open onClose={onClose} title="آخرین اخبار نظام مهندسی" ariaLabel="صفحهٔ اخبار نظام مهندسی">
      {/* نوار وضعیت به‌روزرسانی */}
      <div
        className="mb-3 flex items-center gap-2 rounded-xl px-3 py-2"
        style={{ background: "var(--surface)", border: "1px solid var(--border)" }}
      >
        <Newspaper size={13} style={{ color: "var(--primary)" }} aria-hidden />
        <span className="t-meta flex-1" style={{ color: "var(--muted-foreground)" }}>
          به‌روزرسانی خودکار هر ۲۴ ساعت · منبع: inbr.ir
        </span>
        {items && (
          <span className="num rounded-full px-2 py-0.5 text-[9.5px] font-extrabold" style={{ background: "var(--primary-soft)", color: "var(--primary)" }}>
            {faNum(list.length)} خبر
          </span>
        )}
      </div>

      {/* حالت‌های خالی */}
      {!items && (
        <div className="space-y-2" aria-label="در حال دریافت اخبار">
          {[0, 1, 2, 3].map((i) => (
            <div key={i} className="h-16 animate-pulse rounded-xl" style={{ background: "var(--muted)" }} />
          ))}
        </div>
      )}

      {items && list.length === 0 && (
        <div className="flex flex-col items-center gap-2 py-10 text-center">
          <Info size={22} style={{ color: "var(--muted-foreground)" }} aria-hidden />
          <p className="t-caption max-w-[260px]" style={{ color: "var(--muted-foreground)" }}>
            هنوز خبری ثبت نشده — با نخستین به‌روزرسانی روزانه، تازه‌ترین اخبار اینجا نمایش داده می‌شود.
          </p>
        </div>
      )}

      {/* لیست کامل اخبار — اسکرولی */}
      {items && list.length > 0 && (
        <ul className="space-y-2 pb-2">
          {list.map((n, i) => {
            const age = newsAgeLabel(n.ts);
            return (
              <li key={i}>
                <a
                  href={n.link}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="gcard press flex items-start gap-2.5 p-3"
                  style={{ borderRadius: "1rem" }}
                  aria-label={n.title}
                >
                  <span
                    className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg"
                    style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
                    aria-hidden
                  >
                    <Newspaper size={13} />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block text-[12px] font-bold leading-5" style={{ color: "var(--foreground)" }}>
                      {n.title}
                    </span>
                    <span className="mt-1 flex items-center gap-1.5 t-meta" style={{ color: "var(--faint)" }}>
                      {age && <span style={{ color: "var(--primary)", fontWeight: 700 }}>{age}</span>}
                      {n.src && age && <span aria-hidden>·</span>}
                      {n.src && <span className="truncate">{n.src}</span>}
                    </span>
                  </span>
                  <ExternalLink size={13} className="mt-1 shrink-0" style={{ color: "var(--muted-foreground)" }} aria-hidden />
                </a>
              </li>
            );
          })}
        </ul>
      )}
    </BottomSheet>
  );
}
