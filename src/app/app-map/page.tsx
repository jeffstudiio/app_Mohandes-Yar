"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, Download, ZoomIn, ZoomOut, Maximize, MousePointerClick } from "lucide-react";
import { faNum } from "@/lib/mhy/engines";

const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? "";
const ZOOMS = [1, 1.5, 2, 3, 4];

/**
 * نقشهٔ بخش‌های نرم‌افزار — نمایشگر چارت داخل اپ (Task 19)
 * مسیر مستقیم: /app-map · ورودی: تنظیمات ← «نقشهٔ بخش‌های نرم‌افزار»
 * موبایل‌اول: زوم دکمه‌ای + پن با کشیدن + دانلود همان‌جا (بدون لینک بیرونی)
 */
export default function AppMapPage() {
  const router = useRouter();
  const [zi, setZi] = useState(0);
  const zoom = ZOOMS[zi];

  return (
    <div className="flex h-dvh flex-col" style={{ background: "var(--background)" }}>
      {/* هدر — بازگشت + دانلود */}
      <header
        className="flex items-center gap-2 border-b px-3 py-2.5"
        style={{ borderColor: "var(--border)", background: "var(--card)" }}
      >
        <button
          onClick={() => router.push("/")}
          aria-label="بازگشت به برنامه"
          className="press flex h-11 w-11 shrink-0 items-center justify-center rounded-xl"
          style={{ background: "var(--surface)", color: "var(--foreground)" }}
        >
          <ArrowRight size={20} />
        </button>
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-[15px] font-extrabold" style={{ color: "var(--foreground)" }}>
            نقشهٔ بخش‌های نرم‌افزار
          </h1>
          <p className="t-meta num truncate" style={{ color: "var(--muted-foreground)" }}>
            {faNum(9)} بخش · زیرمجموعه‌ها · صف کارها — مهندس‌یار V2
          </p>
        </div>
        <a
          href={`${BASE}/app-map-chart.png`}
          download="نقشه-بخش‌های-مهندسیار-V2.png"
          aria-label="دانلود تصویر چارت"
          className="press flex h-11 shrink-0 items-center gap-1.5 rounded-xl px-3.5 text-[13px] font-bold"
          style={{ background: "var(--grad-hero)", color: "#fff" }}
        >
          <Download size={16} />
          دانلود
        </a>
      </header>

      {/* نمایشگر چارت — پن با اسکرول، زوم با دکمه‌ها */}
      <div className="relative min-h-0 flex-1">
        <div className="absolute inset-0 overflow-auto overscroll-contain" style={{ WebkitOverflowScrolling: "touch" }}>
          <img
            src={`${BASE}/app-map-chart.png`}
            alt="چارت نقشهٔ بخش‌های مهندس‌یار V2 — هر بخش به‌اضافهٔ زیرمجموعه‌هایش با وضعیت لایو و صف کارها"
            className="block h-auto max-w-none select-none"
            style={{ width: `${zoom * 100}%` }}
            draggable={false}
          />
        </div>

        {/* قرص زوم شناور */}
        <div className="pointer-events-none absolute inset-x-0 bottom-4 flex justify-center px-4">
          <div
            className="pointer-events-auto flex items-center gap-0.5 rounded-full border p-1.5 shadow-lg"
            style={{
              background: "color-mix(in srgb, var(--card) 90%, transparent)",
              borderColor: "var(--border)",
              backdropFilter: "blur(10px)",
              WebkitBackdropFilter: "blur(10px)",
            }}
          >
            <button
              onClick={() => setZi((v) => Math.max(0, v - 1))}
              disabled={zi === 0}
              aria-label="کوچک‌نمایی"
              className="press flex h-10 w-10 items-center justify-center rounded-full disabled:opacity-35"
              style={{ color: "var(--foreground)" }}
            >
              <ZoomOut size={18} />
            </button>
            <span className="num min-w-[48px] text-center text-[12px] font-bold" style={{ color: "var(--foreground)" }}>
              {faNum(Math.round(zoom * 100))}٪
            </span>
            <button
              onClick={() => setZi((v) => Math.min(ZOOMS.length - 1, v + 1))}
              disabled={zi === ZOOMS.length - 1}
              aria-label="بزرگ‌نمایی"
              className="press flex h-10 w-10 items-center justify-center rounded-full disabled:opacity-35"
              style={{ color: "var(--foreground)" }}
            >
              <ZoomIn size={18} />
            </button>
            <span className="mx-1 h-5 w-px" style={{ background: "var(--border)" }} />
            <button
              onClick={() => setZi(0)}
              disabled={zi === 0}
              aria-label="اندازهٔ متناسب"
              className="press flex h-10 w-10 items-center justify-center rounded-full disabled:opacity-35"
              style={{ color: "var(--foreground)" }}
            >
              <Maximize size={17} />
            </button>
          </div>
        </div>
      </div>

      {/* نوار پایین — نسخهٔ تعاملی */}
      <footer
        className="flex items-center justify-center border-t px-4 py-2"
        style={{ borderColor: "var(--border)", background: "var(--card)" }}
      >
        <a
          href={`${BASE}/chart.html`}
          target="_blank"
          rel="noopener"
          className="t-meta flex items-center gap-1.5"
          style={{ color: "var(--primary)" }}
        >
          <MousePointerClick size={13} />
          نسخهٔ تعاملی چارت (HTML)
        </a>
      </footer>
    </div>
  );
}
