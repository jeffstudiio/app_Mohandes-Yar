"use client";

import { create } from "zustand";

// ─── Exam runtime — deliberately NOT persisted (شکاف ۳ بریف: ایزوله‌سازی محیط آزمون) ───
// While an exam runner is mounted, the shell hides the bottom navigation and shows
// the 2px attention bar, so the candidate stays inside the isolated exam surface.

type ExamRuntimeState = {
  active: boolean;
  setActive: (v: boolean) => void;
};

export const useExamRuntime = create<ExamRuntimeState>()((set) => ({
  active: false,
  setActive: (v) => set({ active: v }),
}));
