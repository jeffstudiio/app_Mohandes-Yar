"use client";

import { fa } from "@/lib/preview-data";
import {
  Home,
  BookOpen,
  ClipboardList,
  ChartColumn,
  User,
} from "lucide-react";

export type Tab = "home" | "learn" | "quiz" | "progress" | "profile";

export const TABS: { id: Tab; label: string; icon: React.ElementType }[] = [
  { id: "home", label: "خانه", icon: Home },
  { id: "learn", label: "مطالعه", icon: BookOpen },
  { id: "quiz", label: "آزمون", icon: ClipboardList },
  { id: "progress", label: "پیشرفت من", icon: ChartColumn },
  { id: "profile", label: "پروفایل", icon: User },
];

export function StatusBar() {
  return (
    <div
      className="flex items-center justify-between px-6 pt-3 pb-1 text-[11px] font-medium text-white select-none"
      style={{ background: "var(--statusbar)" }}
    >
      <span>۲۱:۴۵</span>
      <div className="flex items-center gap-1.5" aria-hidden="true">
        {/* signal */}
        <svg width="15" height="11" viewBox="0 0 15 11" fill="currentColor">
          <rect x="0" y="7" width="2.4" height="4" rx="0.6" />
          <rect x="4" y="4.5" width="2.4" height="6.5" rx="0.6" />
          <rect x="8" y="2" width="2.4" height="9" rx="0.6" />
          <rect x="12" y="0" width="2.4" height="11" rx="0.6" opacity="0.4" />
        </svg>
        {/* wifi */}
        <svg width="14" height="11" viewBox="0 0 14 11" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
          <path d="M1 3.5a9 9 0 0 1 12 0" />
          <path d="M3.5 6a5.5 5.5 0 0 1 7 0" />
          <circle cx="7" cy="9" r="1.2" fill="currentColor" stroke="none" />
        </svg>
        {/* battery */}
        <svg width="20" height="11" viewBox="0 0 20 11" fill="none">
          <rect x="0.5" y="0.5" width="17" height="10" rx="2.5" stroke="currentColor" opacity="0.5" />
          <rect x="2" y="2" width="12" height="7" rx="1.5" fill="currentColor" />
          <path d="M19 3.5v4a2 2 0 0 0 0-4z" fill="currentColor" opacity="0.5" />
        </svg>
      </div>
    </div>
  );
}

export function BottomTabs({
  active,
  onChange,
}: {
  active: Tab;
  onChange: (t: Tab) => void;
}) {
  return (
    <nav
      aria-label="ناوبری اصلی"
      className="shrink-0 border-t backdrop-blur"
      style={{ background: "var(--tabbar)" }}
    >
      <div className="flex items-stretch justify-around px-1 pb-[max(0.5rem,env(safe-area-inset-bottom))] pt-1.5">
        {TABS.map(({ id, label, icon: Icon }) => {
          const isActive = id === active;
          return (
            <button
              key={id}
              onClick={() => onChange(id)}
              aria-label={label}
              aria-current={isActive ? "page" : undefined}
              className="flex min-h-[52px] min-w-[56px] flex-col items-center justify-center gap-0.5 rounded-xl px-2 transition-colors"
              style={{
                color: isActive ? "var(--primary)" : "var(--muted-foreground)",
                background: isActive ? "var(--primary-soft)" : "transparent",
              }}
            >
              <Icon size={22} strokeWidth={isActive ? 2.4 : 1.9} />
              <span
                className="text-[10.5px] leading-none"
                style={{ fontWeight: isActive ? 700 : 500 }}
              >
                {label}
              </span>
            </button>
          );
        })}
      </div>
    </nav>
  );
}

export function PhoneFrame({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={
        "relative h-[min(88vh,760px)] w-[380px] max-w-full overflow-hidden rounded-[2.4rem] border-[10px] shadow-2xl " +
        className
      }
      style={{
        borderColor: "#10151c",
        background: "var(--surface)",
      }}
      role="region"
      aria-label="پیش‌نمایش اپ مهندس‌یار"
    >
      {/* notch */}
      <div
        className="absolute left-1/2 top-0 z-30 h-6 w-32 -translate-x-1/2 rounded-b-2xl"
        style={{ background: "#10151c" }}
        aria-hidden="true"
      />
      <div className="flex h-full flex-col">{children}</div>
    </div>
  );
}
