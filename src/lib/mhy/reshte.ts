// ─── رشته photo system — real photos per discipline group (user-provided) ───
// Codes follow groupDisciplines(): majorCode.split("-")[0] → CIVIL | ARCH | ELEC | MECH | URBAN | SURV | TRAFFIC

const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? "";

const VALID = new Set(["CIVIL", "ARCH", "ELEC", "MECH", "URBAN", "SURV", "TRAFFIC"]);

/** 3:2 card photo (720×480) — for onboarding cards, headers, banners */
export function reshtePhotoSrc(code: string | null | undefined): string | null {
  const c = (code ?? "").toUpperCase();
  return VALID.has(c) ? `${BASE}/discipline-photos/${c.toLowerCase()}.jpg` : null;
}

/** 1:1 thumb (160×160) — for chips, avatars, dense rows */
export function reshteThumbSrc(code: string | null | undefined): string | null {
  const c = (code ?? "").toUpperCase();
  return VALID.has(c) ? `${BASE}/discipline-photos/${c.toLowerCase()}-sq.jpg` : null;
}

/** 9:16 full-screen background (720×1280) — onboarding / hero backdrops */
export function reshteBgSrc(code: string | null | undefined): string | null {
  const c = (code ?? "").toUpperCase();
  return VALID.has(c) ? `${BASE}/discipline-photos/${c.toLowerCase()}-bg.jpg` : null;
}
