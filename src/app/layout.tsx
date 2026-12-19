import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import "./globals.css";
import { Toaster } from "@/components/ui/toaster";

const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

// وزیرمتن — باندل‌شده با next/font (مسیر صحیح با basePath روی Pages؛ بدون 404 فونت)
const vazirmatn = localFont({
  src: [
    { path: "../../public/fonts/Vazirmatn-Regular.ttf", weight: "400", style: "normal" },
    { path: "../../public/fonts/Vazirmatn-Medium.ttf", weight: "500", style: "normal" },
    { path: "../../public/fonts/Vazirmatn-Bold.ttf", weight: "700", style: "normal" },
    { path: "../../public/fonts/Vazirmatn-ExtraBold.ttf", weight: "800", style: "normal" },
  ],
  variable: "--font-vazir",
  display: "swap",
});

export const metadata: Metadata = {
  title: "مهندس‌یار V3 — میزکار آمادگی آزمون نظام مهندسی",
  description:
    "پیاده‌سازی کامل معماری V3 روی محتوای واقعی APK: داشبورد، مطالعه مقررات، تمرین با هویت منبع، آزمون رسمی/جامع، نقشه راه، شمارش معکوس شمسی و جستجوی سراسری",
  icons: {
    icon: `${BASE}/app-icon.webp`,
  },
};

export const viewport: Viewport = {
  themeColor: "#0a4e7a",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fa" dir="rtl" suppressHydrationWarning className={vazirmatn.variable}>
      <body className="antialiased bg-background text-foreground">
        {children}
        <Toaster />
      </body>
    </html>
  );
}
