"use client";

import { useState } from "react";
import { fa, SUBJECTS } from "@/lib/preview-data";
import {
  Search,
  Ruler,
  Layers,
  Frame,
  Mountain,
  Droplets,
  Compass,
  FileText,
  HardHat,
  BookOpen,
  ChevronLeft,
  Sparkles,
} from "lucide-react";

const ICONS = { Ruler, Layers, Frame, Mountain, Droplets, Compass, FileText, HardHat };

export default function LearnScreen({
  onStartSubject,
}: {
  onStartSubject: (name: string) => void;
}) {
  const [query, setQuery] = useState("");
  const list = SUBJECTS.filter((s) => s.name.includes(query.trim()));

  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      <h1 className="pt-4 text-[19px] font-extrabold" style={{ color: "var(--foreground)" }}>
        مطالعه
      </h1>
      <p className="mt-0.5 text-[12px]" style={{ color: "var(--muted-foreground)" }}>
        همه مباحث · مرور فاصله‌دار فعال
      </p>

      {/* search */}
      <div className="relative mt-3.5">
        <Search
          size={17}
          className="absolute right-3.5 top-1/2 -translate-y-1/2"
          style={{ color: "var(--muted-foreground)" }}
        />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="جستجوی مبحث..."
          aria-label="جستجوی مبحث"
          className="h-12 w-full rounded-2xl border pr-10 pl-4 text-[13.5px] outline-none focus:ring-2"
          style={{
            background: "var(--card)",
            borderColor: "var(--border)",
            color: "var(--foreground)",
          }}
        />
      </div>

      {/* spaced-repetition banner */}
      <div
        className="mt-3.5 flex items-center gap-3 rounded-2xl border p-3.5"
        style={{ background: "var(--primary-soft)", borderColor: "transparent" }}
      >
        <Sparkles size={20} style={{ color: "var(--primary)" }} className="shrink-0" />
        <p className="text-[12px] leading-5" style={{ color: "var(--foreground)" }}>
          <b>{fa(14)} سوال</b> امروز آماده مرور فاصله‌دار است — برای تثبیت حافظه مرورشان کن.
        </p>
      </div>

      {/* subject list */}
      <h2 className="mb-2.5 mt-5 text-[14.5px] font-bold" style={{ color: "var(--foreground)" }}>
        {query ? `${fa(list.length)} نتیجه` : "همه مباحث"}
      </h2>
      <div className="space-y-2.5">
        {list.map((s) => {
          const Icon = ICONS[s.icon as keyof typeof ICONS] ?? BookOpen;
          return (
            <button
              key={s.id}
              onClick={() => onStartSubject(s.name)}
              className="flex min-h-[64px] w-full items-center gap-3 rounded-2xl border p-3.5 text-right transition-colors hover:bg-[var(--surface)]"
              style={{ background: "var(--card)", borderColor: "var(--border)" }}
            >
              <div
                className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl"
                style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
              >
                <Icon size={22} />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-2">
                  <p className="truncate text-[14px] font-bold" style={{ color: "var(--foreground)" }}>
                    {s.name}
                  </p>
                  <span className="shrink-0 text-[11px]" style={{ color: "var(--muted-foreground)" }}>
                    {fa(s.questions)} سوال
                  </span>
                </div>
                <div className="mt-2 flex items-center gap-2">
                  <div
                    className="h-1.5 flex-1 overflow-hidden rounded-full"
                    style={{ background: "var(--muted)" }}
                  >
                    <div
                      className="h-full rounded-full transition-all"
                      style={{
                        width: `${s.mastery}%`,
                        background:
                          s.mastery >= 60
                            ? "var(--success)"
                            : s.mastery > 0
                              ? "var(--primary)"
                              : "var(--border)",
                      }}
                    />
                  </div>
                  <span
                    className="text-[10.5px] font-bold"
                    style={{ color: s.mastery > 0 ? "var(--primary)" : "var(--muted-foreground)" }}
                  >
                    ٪{fa(s.mastery)}
                  </span>
                </div>
                <p className="mt-1 text-[10.5px]" style={{ color: "var(--muted-foreground)" }}>
                  {s.seen > 0
                    ? `${fa(s.seen)} سوال دیده‌شده از ${fa(s.questions)}`
                    : "هنوز شروع نشده"}
                </p>
              </div>
              <ChevronLeft size={17} style={{ color: "var(--muted-foreground)" }} />
            </button>
          );
        })}
        {list.length === 0 && (
          <p className="py-10 text-center text-[13px]" style={{ color: "var(--muted-foreground)" }}>
            مبحثی با این فیلتر موجود نیست
          </p>
        )}
      </div>
    </div>
  );
}
