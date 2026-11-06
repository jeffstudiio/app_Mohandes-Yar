"use client";

import { useState } from "react";
import { fa } from "@/lib/preview-data";
import {
  KeyRound,
  Moon,
  Bell,
  WifiOff,
  Info,
  ShieldAlert,
  ChevronLeft,
  BadgeCheck,
  RefreshCw,
  Database,
} from "lucide-react";

function Row({
  icon: Icon,
  title,
  desc,
  children,
  onClick,
  danger,
}: {
  icon: React.ElementType;
  title: string;
  desc?: string;
  children?: React.ReactNode;
  onClick?: () => void;
  danger?: boolean;
}) {
  const inner = (
    <>
      <div
        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
        style={{
          background: danger ? "var(--danger-soft)" : "var(--primary-soft)",
          color: danger ? "var(--danger)" : "var(--primary)",
        }}
      >
        <Icon size={19} />
      </div>
      <div className="min-w-0 flex-1">
        <p
          className="text-[13.5px] font-bold"
          style={{ color: danger ? "var(--danger)" : "var(--foreground)" }}
        >
          {title}
        </p>
        {desc && (
          <p className="mt-0.5 text-[11px] leading-4.5" style={{ color: "var(--muted-foreground)" }}>
            {desc}
          </p>
        )}
      </div>
      {children ?? <ChevronLeft size={16} style={{ color: "var(--muted-foreground)" }} />}
    </>
  );
  return onClick ? (
    <button
      onClick={onClick}
      className="flex min-h-[60px] w-full items-center gap-3 p-3.5 text-right"
    >
      {inner}
    </button>
  ) : (
    <div className="flex min-h-[60px] items-center gap-3 p-3.5">{inner}</div>
  );
}

export default function ProfileScreen({
  dark,
  onToggleDark,
  onRestartOnboarding,
}: {
  dark: boolean;
  onToggleDark: (v: boolean) => void;
  onRestartOnboarding: () => void;
}) {
  const [reminder, setReminder] = useState(true);
  const [showDeactivate, setShowDeactivate] = useState(false);
  const [deactivated, setDeactivated] = useState(false);

  return (
    <div className="phone-scroll flex-1 overflow-y-auto px-4 pb-6 screen-in">
      {/* header */}
      <div className="flex items-center gap-3.5 pt-5">
        <div
          className="flex h-16 w-16 items-center justify-center rounded-2xl text-[22px] font-extrabold"
          style={{ background: "var(--primary)", color: "var(--primary-foreground)" }}
        >
          م‌ع
        </div>
        <div className="flex-1">
          <h1 className="text-[17px] font-extrabold" style={{ color: "var(--foreground)" }}>
            مهندس علی محمدی
          </h1>
          <div className="mt-1 flex items-center gap-1.5">
            <span
              className="rounded-full px-2.5 py-0.5 text-[10.5px] font-bold"
              style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
            >
              رتبه {fa(12)} دوره عمران
            </span>
            <span
              className="flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[10.5px] font-bold"
              style={{ background: "var(--success-soft)", color: "var(--success)" }}
            >
              <BadgeCheck size={11} />
              لایسنس فعال
            </span>
          </div>
        </div>
      </div>

      {/* license */}
      <h2 className="mb-2 mt-6 text-[13px] font-bold" style={{ color: "var(--muted-foreground)" }}>
        لایسنس
      </h2>
      <div
        className="rounded-2xl border"
        style={{ background: "var(--card)", borderColor: "var(--border)" }}
      >
        <Row
          icon={KeyRound}
          title={deactivated ? "لایسنس غیرفعال شد" : "توکن فعال‌سازی"}
          desc={
            deactivated
              ? "دسترسی محتوا قطع شده است — دوباره توکن وارد کنید"
              : "آفلاین — ۲۳ روز اعتبار · هر ۳۰ روز یک‌بار برای تمدید به اتصال نیاز دارد"
          }
        >
          <button
            onClick={() => {
              setDeactivated(false);
              setShowDeactivate(false);
            }}
            className="flex min-h-[42px] items-center gap-1.5 rounded-xl px-3.5 text-[12px] font-bold"
            style={{ background: "var(--primary)", color: "var(--primary-foreground)" }}
          >
            <RefreshCw size={14} />
            {deactivated ? "فعال‌سازی" : "تمدید"}
          </button>
        </Row>
      </div>

      {/* settings */}
      <h2 className="mb-2 mt-5 text-[13px] font-bold" style={{ color: "var(--muted-foreground)" }}>
        تنظیمات
      </h2>
      <div
        className="overflow-hidden rounded-2xl border"
        style={{ background: "var(--card)", borderColor: "var(--border)" }}
      >
        <div className="[&>div]:border-b" style={{ borderColor: "var(--border)" }}>
          <Row icon={Moon} title="حالت تیره" desc="کاهش خیرگی چشم در مطالعه شبانه">
            <button
              role="switch"
              aria-checked={dark}
              aria-label="حالت تیره"
              onClick={() => onToggleDark(!dark)}
              className="relative h-7 w-12 shrink-0 rounded-full transition-colors"
              style={{ background: dark ? "var(--primary)" : "var(--border)" }}
            >
              <span
                className="absolute top-0.5 h-6 w-6 rounded-full bg-white shadow transition-all"
                style={{ right: dark ? 2 : 22 }}
              />
            </button>
          </Row>
          <Row icon={Bell} title="یادآور روزانه" desc="هر شب ساعت ۲۱:۰۰ برای حفظ زنجیره">
            <button
              role="switch"
              aria-checked={reminder}
              aria-label="یادآور روزانه"
              onClick={() => setReminder(!reminder)}
              className="relative h-7 w-12 shrink-0 rounded-full transition-colors"
              style={{ background: reminder ? "var(--primary)" : "var(--border)" }}
            >
              <span
                className="absolute top-0.5 h-6 w-6 rounded-full bg-white shadow transition-all"
                style={{ right: reminder ? 2 : 22 }}
              />
            </button>
          </Row>
          <Row
            icon={Database}
            title="ذخیره‌سازی آفلاین"
            desc={`همه سوالات روی همین گوشی ذخیره می‌شوند و بدون اینترنت هم در دسترس هستند · سوالات دیده‌شده: ${fa(847)}`}
          >
            <span
              className="shrink-0 rounded-full px-2.5 py-1 text-[10px] font-bold"
              style={{ background: "var(--success-soft)", color: "var(--success)" }}
            >
              فعال
            </span>
          </Row>
        </div>
      </div>

      {/* about */}
      <h2 className="mb-2 mt-5 text-[13px] font-bold" style={{ color: "var(--muted-foreground)" }}>
        درباره
      </h2>
      <div
        className="overflow-hidden rounded-2xl border"
        style={{ background: "var(--card)", borderColor: "var(--border)" }}
      >
        <div className="[&>div]:border-b" style={{ borderColor: "var(--border)" }}>
          <Row
            icon={Info}
            title="درباره مهندس‌یار"
            desc="نسخه ۲.۰.۰ (پریویو بازطراحی) · تمرین با ۲۱۹۱ سوال واقعی، درسنامه‌ها و مرور فاصله‌دار — همه آفلاین"
          />
          <Row
            icon={ShieldAlert}
            title="غیرفعال‌سازی لایسنس"
            desc="با غیرفعال‌سازی، دسترسی به محتوا قطع می‌شود و باید دوباره توکن را وارد کنید"
            danger
            onClick={() => setShowDeactivate(true)}
          />
        </div>
      </div>

      <button
        onClick={onRestartOnboarding}
        className="mt-5 min-h-[48px] w-full rounded-2xl border text-[13px] font-bold"
        style={{ background: "var(--card)", color: "var(--muted-foreground)", borderColor: "var(--border)" }}
      >
        نمایش مجدد راهنمای شروع (آنبوردینگ)
      </button>

      <p className="mt-4 text-center text-[10px]" style={{ color: "var(--muted-foreground)" }}>
        ساخته‌شده بر اساس گزارش تحلیل UI/UX نسخه ۱.۰.۰
      </p>

      {/* deactivate dialog */}
      {showDeactivate && (
        <div
          className="absolute inset-0 z-40 flex items-center justify-center bg-black/45 px-6"
          role="dialog"
          aria-modal="true"
          aria-label="تایید غیرفعال‌سازی لایسنس"
        >
          <div
            className="pop-in w-full rounded-3xl p-5"
            style={{ background: "var(--card)" }}
          >
            <div
              className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl"
              style={{ background: "var(--danger-soft)", color: "var(--danger)" }}
            >
              <ShieldAlert size={24} />
            </div>
            <p className="mt-3 text-center text-[15px] font-extrabold" style={{ color: "var(--foreground)" }}>
              غیرفعال‌سازی لایسنس
            </p>
            <p className="mt-2 text-center text-[12.5px] leading-6" style={{ color: "var(--muted-foreground)" }}>
              با غیرفعال‌سازی، دسترسی به محتوا قطع می‌شود و باید دوباره توکن را وارد کنید. مطمئنید؟
            </p>
            <div className="mt-5 flex gap-2.5">
              <button
                onClick={() => setShowDeactivate(false)}
                className="min-h-[46px] flex-1 rounded-2xl border text-[13.5px] font-bold"
                style={{ borderColor: "var(--border)", color: "var(--foreground)", background: "var(--card)" }}
              >
                انصراف
              </button>
              <button
                onClick={() => {
                  setDeactivated(true);
                  setShowDeactivate(false);
                }}
                className="min-h-[46px] flex-1 rounded-2xl text-[13.5px] font-bold"
                style={{ background: "var(--danger)", color: "#fff" }}
              >
                غیرفعال کن
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
