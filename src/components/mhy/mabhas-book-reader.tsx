"use client";

/* ═══ MabhasBookReader — کتابِ ساختاریافتهٔ مباحث مقررات (V3.4.0) ═══
 * برای هر مبحثِ دارای فایل data/mabhas{N}-structure.json کار می‌کند: مبحث ۲ (نظامات اداری)
 * و مبحث‌های ۳ تا ۸ (حریق، الزامات عمومی، مصالح، بارها، ژئوتکنیک، بنایی).
 * قابلیت‌ها:
 *  ۱) نوار مسیر (Breadcrumb) زنده در بالای صفحه: مبحث ← فصل ← بخش ← بند
 *  ۲) شماره‌گذاری ثابت و رسمی کتاب — هیچ فصل/بخش/پیوستی حذف یا تغییر شماره نمی‌شود
 *  ۳) جعبه‌های بصری متمایز: تبصره (نوار کناری سبز)، تعاریف کلیدی (برجسته + خط‌کشی)،
 *     نکته آزمونی/پرتکرار (برچسب طلایی کنار کد بند) — بدون تغییر متن اصلی کتاب
 *  ۴) دکمهٔ ثابت «جداول مرجع» در بالای صفحه → پیوست‌های انتهای کتاب به‌صورت بازشو
 *  ۵) پرش مستقیم از تست به بند (jumpBand) و دکمهٔ «تست‌های مرتبط» زیر هر بند
 *  ۶) فهرست آکاردئونی (V3.3.1): سر فصل کلیک → زیر فصل‌ها؛ زیر فصل کلیک → بندها
 *  ۷) دکمهٔ شناور «فصل‌ها» حین مطالعه (V3.3.1): شیت پرش سریع با باز شدن خودکار فصل جاری
 */
import { useEffect, useMemo, useRef, useState } from "react";
import type { MhyQuestion } from "@/lib/mhy/content-core";
import { api } from "@/lib/mhy/api";
import { useMhy, mabhasTitle } from "@/lib/mhy/store";
import { faNum } from "@/lib/mhy/engines";
import { LoadingBlock, EmptyState, SearchField, Eyebrow, ProgressBar, CheckBadge, MabhasCover, BidiText } from "./ui";
import {
  BookMarked,
  X,
  ChevronLeft,
  CheckCircle2,
  CheckCheck,
  Table2,
  Lightbulb,
  PenLine,
  Bookmark,
} from "lucide-react";

type M2Note = { type: string; code?: string; text: string };
type M2Clause = {
  id: number;
  code: string;
  title: string;
  text: string;
  kind?: "definition";
  notes: M2Note[];
  isHighYield?: boolean;
  examTip?: string;
  bandRefs?: string[];
  relatedTableId?: string;
  page?: number;
  sourceMateria?: string;
};
type M2Section = { id: string; code: string; title: string; clauses: M2Clause[] };
type M2Chapter = { id: string; code: string; title: string; sections: M2Section[] };
type M2Appendix =
  | { id: string; code: string; title: string; type: "table"; columns: string[]; rows: string[][]; footnote?: string }
  | { id: string; code: string; title: string; type: "forms"; groups: { title: string; items: { label: string; note?: string }[] }[]; footnote?: string };
type Mabhas2Book = {
  num: number;
  code: string;
  title: string;
  edition: string;
  source: string;
  chapters: M2Chapter[];
  appendices: M2Appendix[];
};

const toEn = (s: string) => s.replace(/[۰-۹٠-٩]/g, (d) => String("۰۱۲۳۴۵۶۷۸۹".indexOf(d) % 10));

export default function MabhasBookReader({
  mabhas,
  jumpBand,
  onBack,
  hasLesson,
  onOpenLesson,
  src,
  title,
}: {
  mabhas: number;
  jumpBand?: string;
  onBack: () => void;
  hasLesson: boolean;
  onOpenLesson: () => void;
  /** حالت کتاب تخصصی/راهنما — داده از مسیر سفارشی (guide-e1-structure.json …) */
  src?: string;
  /** عنوان نمایشی در حالت راهنما */
  title?: string;
}) {
  const pid = `m${mabhas}`; // پیشوند idهای درون‌صفحه‌ای
  const isGuide = Boolean(src);
  const bookName = isGuide ? (title ?? "کتاب") : `مبحث ${faNum(mabhas)}`;
  const [book, setBook] = useState<Mabhas2Book | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [tocOpen, setTocOpen] = useState(false);
  const [tocInitCh, setTocInitCh] = useState<string | null>(null); // فصل جاری برای باز شدن خودکار در شیت (V3.3.1)
  const [chOpen, setChOpen] = useState<Set<string>>(new Set()); // آکاردئون فهرست درون‌صفحه‌ای: فصل‌های باز
  const [secOpen, setSecOpen] = useState<Set<string>>(new Set()); // زیر فصل‌های باز
  const [tablesOpen, setTablesOpen] = useState(false);
  const [relatedOpen, setRelatedOpen] = useState<number | null>(null);
  const [flashId, setFlashId] = useState<number | null>(null);
  const [loc, setLoc] = useState<{ ch?: M2Chapter; sec?: M2Section; clause?: M2Clause }>({});
  const scrollRef = useRef<HTMLDivElement>(null);
  const { studiedBands, toggleStudiedBand, setLastStudy } = useMhy();
  const [m2Questions, setM2Questions] = useState<MhyQuestion[]>([]);

  useEffect(() => {
    const BASE = process.env.NEXT_PUBLIC_BASE_PATH ?? "";
    const url = src ? `${BASE}${src}` : `${BASE}/data/mabhas${mabhas}-structure.json`;
    fetch(url, { cache: "force-cache" })
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((j) => setBook(j))
      .catch(() => setError("ساختار کتاب بارگذاری نشد."));
    if (!isGuide) setLastStudy({ mabhas, bandId: null, kind: "regulation", at: Date.now() });
  }, [mabhas, src, isGuide, setLastStudy]);

  // تست‌های مرتبط — داده‌محور از ارجاع بندها در کارت منبع سؤالات (بدون جعل)
  useEffect(() => {
    if (isGuide) return;
    api.questions({ mabhas, limit: 100 })
      .then((j) => setM2Questions(j.items ?? []))
      .catch(() => setM2Questions([]));
  }, [mabhas, isGuide]);

  const chapters = book?.chapters ?? [];
  const allClauses = useMemo(() => chapters.flatMap((c) => c.sections.flatMap((s) => s.clauses)), [chapters]);
  const appendices = book?.appendices ?? [];

  /** نقشهٔ بند ← سؤالات مرتبط (مطابقت کد بند کتاب با citation.band سؤال) */
  const relatedMap = useMemo(() => {
    const map = new Map<number, MhyQuestion[]>();
    for (const q of m2Questions) {
      const band = toEn((q.citation?.band ?? "").trim());
      if (!band) continue;
      for (const c of allClauses) {
        const refs = (c.bandRefs ?? []).map(toEn);
        if (refs.includes(band) || toEn(c.code) === band) {
          map.set(c.id, [...(map.get(c.id) ?? []), q]);
        }
      }
    }
    return map;
  }, [m2Questions, allClauses]);

  const total = allClauses.length;
  const studiedInBook = useMemo(() => allClauses.filter((c) => studiedBands.includes(c.id)).length, [allClauses, studiedBands]);
  const pct = total ? Math.round((studiedInBook / total) * 100) : 0;

  const filterClause = (c: M2Clause, q: string) => {
    const t = q.trim();
    if (!t) return true;
    const en = toEn(t);
    if (toEn(c.code).includes(en)) return true;
    if (c.title.includes(t)) return true;
    if (c.text.includes(t)) return true;
    return c.notes.some((n) => n.text.includes(t) || (n.code ?? "").includes(t));
  };
  const filteredFlat = useMemo(() => {
    if (!query.trim()) return null;
    const out: { sec: M2Section; ch: M2Chapter; clause: M2Clause }[] = [];
    for (const ch of chapters)
      for (const sec of ch.sections)
        for (const c of sec.clauses)
          if (filterClause(c, query)) out.push({ ch, sec, clause: c });
    return out;
  }, [query, chapters]);

  // پرش ارجاع از رانر سؤال («مشاهده بند دقیق در مبحث ۲») — کد بند یا ارجاع بند
  useEffect(() => {
    if (!book || !jumpBand) return;
    const jb = toEn(jumpBand);
    const target =
      allClauses.find((c) => toEn(c.code) === jb) ?? allClauses.find((c) => (c.bandRefs ?? []).map(toEn).includes(jb));
    if (!target) return;
    const t1 = setTimeout(() => {
      document.getElementById(`band-${target.id}`)?.scrollIntoView({ behavior: "smooth", block: "start" });
      setFlashId(target.id);
      const t2 = setTimeout(() => setFlashId(null), 2400);
      return () => clearTimeout(t2);
    }, 220);
    return () => clearTimeout(t1);
  }, [book, jumpBand, allClauses]);

  const jumpTo = (id: string, close?: () => void) => {
    close?.();
    const t = setTimeout(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
      clearTimeout(t);
    }, 60);
  };

  // آکاردئون فهرست (V3.3.1 — درخواست کاربر): سر فصل کلیک → زیر فصل‌ها؛ زیر فصل کلیک → بندها
  const toggleChOpen = (code: string) =>
    setChOpen((prev) => {
      const n = new Set(prev);
      if (n.has(code)) n.delete(code);
      else n.add(code);
      return n;
    });
  const toggleSecOpen = (code: string) =>
    setSecOpen((prev) => {
      const n = new Set(prev);
      if (n.has(code)) n.delete(code);
      else n.add(code);
      return n;
    });
  // پرش سریع به فصل‌ها (V3.3.1): در حالت جست‌وجو اول به جریان کتاب برمی‌گردد؛
  // با withCurrent فصلِ در حال مطالعه در شیت خودکار باز می‌شود تا کاربر «سر خط» بیاید
  const openToc = (withCurrent: boolean) => {
    if (searchOpen) {
      setSearchOpen(false);
      setQuery("");
    }
    setTocInitCh(withCurrent ? loc.ch?.code ?? null : null);
    setTocOpen(true);
  };

  // نوار مسیر زنده — آخرین بند پدیدار در زیر هدر چسبان
  useEffect(() => {
    if (!book) return;
    const el = scrollRef.current;
    if (!el) return;
    let raf = 0;
    const onScroll = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        const nodes = el.querySelectorAll<HTMLElement>("[data-clause-loc]");
        let cur: { ch?: M2Chapter; sec?: M2Section; clause?: M2Clause } = {};
        for (const n of Array.from(nodes)) {
          if (n.getBoundingClientRect().top <= 150) {
            cur = JSON.parse(n.dataset.clauseLoc || "{}") as { ch?: M2Chapter; sec?: M2Section; clause?: M2Clause };
          } else break;
        }
        setLoc((p) => (p.clause?.id === cur.clause?.id && p.sec?.code === cur.sec?.code ? p : cur));
      });
    };
    el.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    return () => {
      el.removeEventListener("scroll", onScroll);
      cancelAnimationFrame(raf);
    };
  }, [book, query]);

  if (error) {
    return (
      <div className="flex min-h-0 flex-1 flex-col screen-in">
        <SubHeader mabhas={mabhas} onBack={onBack} title={isGuide ? title : undefined} />
        <div className="phone-scroll min-h-0 flex-1 overflow-y-auto">
          {!isGuide && (
            <MabhasCover mabhas={mabhas} variant="hero" className="mx-5 mt-2" title={mabhasTitle(mabhas)} meta="متن ساختاریافتهٔ کتاب" />
          )}
          <EmptyState icon={BookMarked} title="ساختار کتاب بارگذاری نشد" desc="اتصال را بررسی کنید و صفحه را مجدد باز کنید." />
        </div>
      </div>
    );
  }
  if (!book) return <LoadingBlock label="بارگذاری کتاب…" />;

  const crumbs = (
    <>
      {loc.ch && (
        <button onClick={() => jumpTo(`${pid}-ch-${loc.ch!.code}`)} className="num hover:opacity-80 shrink-0 whitespace-nowrap" aria-label={`پرش به فصل ${faNum(loc.ch!.code)}`}>
          فصل {faNum(loc.ch!.code)}
        </button>
      )}
      {loc.sec && (
        <>
          <span aria-hidden className="shrink-0"> ← </span>
          <button onClick={() => jumpTo(`${pid}-sec-${loc.sec!.code}`)} className="num hover:opacity-80 shrink-0 whitespace-nowrap" aria-label={`پرش به بخش ${faNum(loc.sec!.code)}`}>
            بخش {faNum(loc.sec!.code)}
          </button>
        </>
      )}
      {loc.clause && (
        <>
          <span aria-hidden className="shrink-0"> ← </span>
          <button onClick={() => jumpTo(`band-${loc.clause!.id}`)} className="num hover:opacity-80 shrink-0 whitespace-nowrap" aria-label={`پرش به بند ${faNum(loc.clause!.code)}`}>
            بند {faNum(loc.clause!.code)}
          </button>
        </>
      )}
    </>
  );

  return (
    <div className="flex min-h-0 flex-1 flex-col screen-in">
      {/* reader top bar — همان کالبدشناسی خوانندهٔ مباحث + دکمهٔ ثابت «جداول مرجع» */}
      <div className="flex items-center gap-1.5 border-b px-3 pb-2.5 pt-4" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
        <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
          <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
        </button>
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-[14px] font-extrabold" style={{ color: "var(--foreground)", direction: "rtl" }}>
            {isGuide ? (title ?? book.title) : `مبحث ${faNum(book.num)} — ${book.title}`}
          </h1>
          <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
            {isGuide ? `${book.edition} · ` : `مبحث ${faNum(book.num)} · `}{faNum(chapters.length)} فصل · {faNum(chapters.reduce((a, c) => a + c.sections.length, 0))} بخش · {faNum(total)} بند · ٪{faNum(pct)} مطالعه‌شده
          </p>
        </div>
        {appendices.length > 0 && (
          <button
            onClick={() => setTablesOpen(true)}
            aria-label="جداول مرجع"
            className="press flex h-10 w-10 items-center justify-center rounded-xl"
            style={{ color: "var(--primary)", background: "var(--primary-soft)" }}
          >
            <Table2 size={18} />
          </button>
        )}
        <button onClick={() => openToc(false)} aria-label="فهرست کتاب" className="press flex h-10 w-10 items-center justify-center rounded-xl" style={{ color: "var(--primary)", background: "var(--primary-soft)" }}>
          <BookMarked size={18} />
        </button>
        <button
          onClick={() => {
            setSearchOpen((v) => {
              // بستن جست‌وجو = بازگشت به جریان پیوستهٔ کتاب — عبارت فیلتر پاک می‌شود
              if (v) setQuery("");
              return !v;
            });
          }}
          aria-label="جستجو در بندها"
          aria-expanded={searchOpen}
          className="press flex h-10 w-10 items-center justify-center rounded-xl"
          style={{ color: "var(--muted-foreground)" }}
        >
          {searchOpen ? <X size={18} /> : <SearchGlyph />}
        </button>
      </div>

      {/* نوار مسیر (Breadcrumb) — کاربر همیشه می‌بیند دقیقاً کجای کتاب است */}
      <div
        className="flex items-center gap-1 overflow-x-auto whitespace-nowrap border-b px-4 py-1.5 no-scrollbar"
        style={{ borderColor: "var(--border)", background: "var(--card)" }}
        aria-label="نوار مسیر کتاب"
      >
        <span className="num text-[10.5px] font-extrabold shrink-0 whitespace-nowrap" style={{ color: "var(--primary)" }}>
          {bookName}
        </span>
        {loc.ch ? crumbs : (
          <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>
            {" ← فهرست کتاب"}
          </span>
        )}
      </div>

      <div className="px-4 pt-2.5">
        <ProgressBar pct={pct} height={4} gradient />
      </div>

      {searchOpen && (
        <div className="fade-in px-4 pt-2.5">
          <SearchField value={query} onChange={setQuery} placeholder="جستجو در کد، عنوان، متن و تبصرهٔ بندها…" ariaLabel={`جستجو در بندهای مبحث ${faNum(mabhas)}`} autoFocus />
        </div>
      )}

      {/* سطح مطالعه — خودِ کتاب: جلد، فهرست، فصل‌ها، بخش‌ها، بندها */}
      <div ref={scrollRef} className="phone-scroll min-h-0 flex-1 overflow-y-auto px-5 pb-16 pt-4">
        <div className="mx-auto max-w-[560px]">
          {isGuide ? (
            <div
              className="mb-4 rounded-3xl border px-5 py-6 text-center"
              style={{ borderColor: "var(--border)", background: "var(--primary-soft)" }}
            >
              <div className="text-[11px] font-bold" style={{ color: "var(--primary)" }}>کتاب تخصصی کتابخانه</div>
              <div className="mt-1.5 text-[15px] font-extrabold leading-6" style={{ color: "var(--foreground)" }}>{title ?? book.title}</div>
              <div className="num t-meta mt-1" style={{ color: "var(--muted-foreground)" }}>{book.edition}</div>
            </div>
          ) : (
            <MabhasCover
              mabhas={mabhas}
              variant="banner"
              className="mb-4"
              title={mabhasTitle(mabhas)}
              meta={`${faNum(chapters.length)} فصل · ${faNum(total)} بند · ٪${faNum(pct)} مطالعه‌شده`}
              progress={pct}
            />
          )}
          <p className="t-caption mb-4 text-center leading-5" style={{ color: "var(--muted-foreground)" }}>
            {book.edition}
          </p>

          {/* فهرست کتاب — هر ردیف به جای خودش پرش می‌کند */}
          {!query.trim() && (
            <section aria-label="فهرست کتاب" className="mb-6">
              <div className="construction mb-3" />
              <div className="mb-2 flex items-baseline justify-between">
                <Eyebrow tone="accent">فهرست کتاب</Eyebrow>
                <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>
                  روی سر فصل بزنید تا زیر فصل‌ها و بندها باز شود
                </span>
              </div>
              <div className="divide-y rounded-2xl border" style={{ borderColor: "var(--border)", background: "var(--card)" }}>
                {chapters.map((ch, ci) => {
                  const chIsOpen = chOpen.has(ch.code);
                  const chStudied = ch.sections.reduce((a, s) => a + s.clauses.filter((c) => studiedBands.includes(c.id)).length, 0);
                  const chTotal = ch.sections.reduce((a, s) => a + s.clauses.length, 0);
                  return (
                    <div key={ch.code} className="py-1">
                      {/* سر فصل — کلیک: باز/بستن زیر فصل‌ها (آکاردئون V3.3.1) */}
                      <button
                        onClick={() => toggleChOpen(ch.code)}
                        className="press flex min-h-[50px] w-full items-center gap-3 px-3.5 py-2.5 text-right"
                        aria-expanded={chIsOpen}
                        aria-label={chIsOpen ? `بستن زیر فصل‌های فصل ${faNum(ch.code)}` : `باز کردن زیر فصل‌های فصل ${faNum(ch.code)}`}
                      >
                        <span className="num flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[10px] font-extrabold" style={{ background: "var(--primary-soft)", color: "var(--primary)" }}>
                          {faNum(ch.code)}
                        </span>
                        <span className="min-w-0 flex-1">
                          <span className="block truncate text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                            فصل {faNum(ch.code)} — {ch.title}
                          </span>
                          <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                            {faNum(ch.sections.length)} بخش · {faNum(chTotal)} بند{chStudied > 0 ? ` · ${faNum(chStudied)} مطالعه‌شده` : ""}
                          </span>
                        </span>
                        <ChevronLeft size={15} style={{ color: "var(--muted-foreground)", flexShrink: 0, transform: chIsOpen ? "rotate(-90deg)" : "none", transition: "transform .2s" }} />
                      </button>
                      {/* زیر فصل‌ها — فقط با کلیک روی سر فصل ظاهر می‌شوند (بدون تغییر شماره رسمی) */}
                      {chIsOpen && (
                        <div className="mt-1 divide-y pb-1" style={{ borderColor: "var(--border)" }}>
                          {ch.sections.map((sec) => {
                            const secIsOpen = secOpen.has(sec.code);
                            const secStudied = sec.clauses.filter((c) => studiedBands.includes(c.id)).length;
                            return (
                              <div key={sec.code}>
                                <div className="flex items-center pr-8">
                                  <button
                                    onClick={() => toggleSecOpen(sec.code)}
                                    className="press flex min-h-[42px] min-w-0 flex-1 items-center gap-2.5 py-2 pl-2 text-right"
                                    aria-expanded={secIsOpen}
                                    aria-label={secIsOpen ? `بستن بندهای بخش ${faNum(sec.code)}` : `باز کردن بندهای بخش ${faNum(sec.code)}`}
                                  >
                                    <span className="num min-w-0 shrink-0 text-[11px] font-extrabold" style={{ color: "var(--primary)" }}>
                                      {faNum(sec.code)}
                                    </span>
                                    <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>
                                      {sec.title}
                                    </span>
                                    {secStudied > 0 && (
                                      <span className="num shrink-0 text-[9.5px] font-bold" style={{ color: "var(--success)" }}>
                                        {faNum(secStudied)}/{faNum(sec.clauses.length)}
                                      </span>
                                    )}
                                    <ChevronLeft size={13} style={{ color: "var(--muted-foreground)", flexShrink: 0, transform: secIsOpen ? "rotate(-90deg)" : "none", transition: "transform .2s" }} />
                                  </button>
                                  <button
                                    onClick={() => jumpTo(`m2-sec-${sec.code}`)}
                                    aria-label={`پرش به بخش ${faNum(sec.code)}`}
                                    className="press flex h-8 w-8 shrink-0 items-center justify-center rounded-xl"
                                    style={{ color: "var(--primary)", background: "var(--primary-soft)" }}
                                  >
                                    <ChevronLeft size={14} />
                                  </button>
                                </div>
                                {/* بندها — با کلیک روی زیر فصل باز می‌شوند */}
                                {secIsOpen && (
                                  <div className="pb-1 pl-3 pr-12">
                                    {sec.clauses.map((c) => (
                                      <button
                                        key={c.id}
                                        onClick={() => jumpTo(`band-${c.id}`)}
                                        className="press flex min-h-[40px] w-full items-center gap-2.5 rounded-lg py-1.5 text-right"
                                        aria-label={`پرش به بند ${faNum(c.code)}`}
                                      >
                                        <CheckBadge on={studiedBands.includes(c.id)} />
                                        <span className="num shrink-0 text-[11px] font-bold" style={{ color: "var(--foreground)" }}>
                                          {faNum(c.code)}
                                        </span>
                                        <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>
                                          {c.title}
                                        </span>
                                      </button>
                                    ))}
                                  </div>
                                )}
                              </div>
                            );
                          })}
                        </div>
                      )}
                      {ci < chapters.length - 1 && <div className="construction mx-3 my-2" aria-hidden />}
                    </div>
                  );
                })}
                {/* پیوست‌ها و جداول مرجع + تمرین + درسنامه */}
                {appendices.length > 0 && (
                <button
                  onClick={() => setTablesOpen(true)}
                  className="press flex min-h-[52px] w-full items-center gap-3 px-3.5 py-2.5 text-right"
                  aria-label="پیوست‌ها و جداول مرجع"
                >
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg" style={{ background: "var(--warning-soft)", color: "var(--warning)" }}>
                    <Table2 size={16} />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                      پیوست‌ها و جداول مرجع
                    </span>
                    <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                      {appendices.map((a) => a.code).join(" · ")}
                    </span>
                  </span>
                  <ChevronLeft size={15} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                </button>
                )}
                <button
                  onClick={() => useMhy.getState().requestPracticeMabhas(mabhas)}
                  className="press flex min-h-[52px] w-full items-center gap-3 px-3.5 py-2.5 text-right"
                  aria-label={`تمرین سؤالات مبحث ${faNum(mabhas)}`}
                  hidden={isGuide}
                >
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg" style={{ background: "var(--primary-soft)", color: "var(--primary)" }}>
                    <PenLine size={16} />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                      تمرین سؤالات این مبحث
                    </span>
                    <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                      {faNum(m2Questions.length)} سؤال مرتبط با مبحث {faNum(mabhas)}
                    </span>
                  </span>
                  <ChevronLeft size={15} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                </button>
                {hasLesson && (
                  <button onClick={onOpenLesson} className="press flex min-h-[52px] w-full items-center gap-3 px-3.5 py-2.5 text-right" aria-label="درسنامه آموزشی این مبحث">
                    <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg" style={{ background: "var(--success-soft)", color: "var(--success)" }}>
                      <Bookmark size={16} />
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className="block text-[13px] font-bold" style={{ color: "var(--foreground)" }}>
                        درسنامه آموزشی مبحث {faNum(mabhas)}
                      </span>
                      <span className="t-meta" style={{ color: "var(--muted-foreground)" }}>
                        جمع‌بندی آموزشی — پیوست کتاب
                      </span>
                    </span>
                    <ChevronLeft size={15} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                  </button>
                )}
              </div>
            </section>
          )}

          {/* حالت جستجو — بندهای یافته‌شده با برچسب فصل/بخش */}
          {filteredFlat ? (
            <>
              {filteredFlat.map(({ ch, sec, clause }) => (
                <div key={clause.id} data-clause-loc={JSON.stringify({ ch: { code: ch.code, title: ch.title }, sec: { code: sec.code, title: sec.title }, clause: { id: clause.id, code: clause.code } })}>
                  <p className="num t-meta mb-1 mt-5" style={{ color: "var(--muted-foreground)" }}>
                    فصل {faNum(ch.code)} ← بخش {faNum(sec.code)}
                  </p>
                  <ClauseCard
                    mabhas={mabhas}
                    clause={clause}
                    studied={studiedBands.includes(clause.id)}
                    related={relatedMap.get(clause.id) ?? []}
                    flash={flashId === clause.id}
                    onOpenRelated={() => setRelatedOpen(clause.id)}
                  />
                </div>
              ))}
              {filteredFlat.length === 0 && (
                <p className="py-10 text-center t-body-sm" style={{ color: "var(--muted-foreground)" }}>
                  بندی با این عبارت پیدا نشد.
                </p>
              )}
            </>
          ) : (
            /* جریان پیوستهٔ کتاب — فصل‌ها و بخش‌ها با شمارهٔ رسمی */
            chapters.flatMap((ch) =>
              ch.sections.flatMap((sec) =>
                sec.clauses.map((clause, ci) => (
                  <section
                    key={clause.id}
                    id={`band-${clause.id}`}
                    aria-label={`بند ${clause.code}`}
                    className="rounded-2xl scroll-mt-4"
                    data-clause-loc={JSON.stringify({ ch: { code: ch.code, title: ch.title }, sec: { code: sec.code, title: sec.title }, clause: { id: clause.id, code: clause.code } })}
                    style={{
                      transition: "background 0.6s ease, box-shadow 0.6s ease",
                      background: flashId === clause.id ? "var(--primary-soft)" : "transparent",
                      boxShadow: flashId === clause.id ? "0 0 0 1.5px var(--primary)" : "none",
                      scrollMarginTop: "8px",
                    }}
                  >
                    {/* سرآغاز فصل */}
                    {ci === 0 && (
                      <div id={`${pid}-ch-${ch.code}`} className="mb-3 mt-8 first:mt-0 scroll-mt-4">
                        <div className="construction mb-3" />
                        <p className="num text-[11px] font-extrabold tracking-[0.1em]" style={{ color: "var(--primary)" }}>
                          فصل {faNum(ch.code)}
                        </p>
                        <h2 className="text-[15px] font-extrabold" style={{ color: "var(--foreground)" }}>
                          {ch.title}
                        </h2>
                      </div>
                    )}
                    {/* سرآغاز بخش */}
                    {ci === 0 && (
                      <div id={`${pid}-sec-${sec.code}`} className="mb-2 mt-4 scroll-mt-4">
                        <h3 className="text-[13px] font-bold leading-6" style={{ color: "var(--primary)" }}>
                          بخش {faNum(sec.code)} — {sec.title}
                        </h3>
                        <div className="mt-1.5 h-px w-full" style={{ background: "var(--border)" }} aria-hidden />
                      </div>
                    )}
                    <ClauseCard
                      mabhas={mabhas}
                      clause={clause}
                      studied={studiedBands.includes(clause.id)}
                      related={relatedMap.get(clause.id) ?? []}
                      flash={flashId === clause.id}
                      onOpenRelated={() => setRelatedOpen(clause.id)}
                    />
                    {ci === sec.clauses.length - 1 && <div className="construction my-5" aria-hidden />}
                  </section>
                ))
              )
            )
          )}

          {/* پیوست‌ها — در انتهای جریان کتاب هم قابل مطالعه هستند */}
          {!query.trim() && appendices.length > 0 && (
            <section id={`${pid}-appendices`} aria-label="پیوست‌ها و جداول مرجع" className="mt-8">
              <div className="construction mb-3" />
              <Eyebrow tone="accent">پیوست‌ها و جداول مرجع</Eyebrow>
              <div className="mt-3 space-y-3">
                {appendices.map((a) => (
                  <button
                    key={a.id}
                    onClick={() => setTablesOpen(true)}
                    className="press gcard flex w-full items-center justify-between gap-3 rounded-2xl p-3.5 text-right"
                    aria-label={`باز کردن ${a.title}`}
                  >
                    <span className="min-w-0">
                      <span className="num block text-[11px] font-extrabold" style={{ color: "var(--warning)" }}>
                        {a.code}
                      </span>
                      <span className="block truncate text-[12.5px] font-bold" style={{ color: "var(--foreground)" }}>
                        {a.title}
                      </span>
                    </span>
                    <ChevronLeft size={16} style={{ color: "var(--muted-foreground)", flexShrink: 0 }} />
                  </button>
                ))}
              </div>
            </section>
          )}
        </div>
      </div>

      {/* پرش سریع به فصل‌ها حین مطالعه (V3.3.1 — درخواست کاربر): دکمهٔ شناور همیشه زیر دست */}
      <button
        onClick={() => openToc(true)}
        aria-label="پرش سریع به فصل‌ها"
        className="press absolute bottom-4 left-4 z-30 flex items-center gap-1.5 rounded-2xl px-3.5 py-2.5 text-[12px] font-extrabold shadow-lg"
        style={{ background: "var(--primary)", color: "#fff" }}
      >
        <BookMarked size={15} aria-hidden />
        <span className="num">فصل‌ها</span>
      </button>

      {/* فهرست sheet — آکاردئون (V3.3.1): با openToc(true) فصل جاری خودکار باز می‌شود */}
      {tocOpen && (
        <TocSheet
          pid={pid}
          mabhas={mabhas}
          initialCh={tocInitCh}
          currentCh={loc.ch?.code ?? null}
          chapters={chapters}
          studiedBands={studiedBands}
          studiedInBook={studiedInBook}
          total={total}
          sectionsTotal={chapters.reduce((a, c) => a + c.sections.length, 0)}
          hasAppendices={appendices.length > 0}
          hasLesson={hasLesson}
          onOpenLesson={onOpenLesson}
          onClose={() => setTocOpen(false)}
          onTables={() => { setTocOpen(false); setTablesOpen(true); }}
          jumpTo={jumpTo}
        />
      )}

      {/* جداول مرجع sheet — پیوست‌های انتهای کتاب */}
      {tablesOpen && (
        <div className="absolute inset-0 z-40 flex flex-col justify-end" role="dialog" aria-modal="true" aria-label={`جداول مرجع مبحث ${faNum(mabhas)}`}>
          <div className="fade-in absolute inset-0" style={{ background: "var(--scrim)" }} onClick={() => setTablesOpen(false)} aria-hidden />
          <div className="sheet-up relative flex max-h-[85%] flex-col rounded-t-3xl border-t" style={{ background: "linear-gradient(var(--card), var(--card)), var(--background)", borderColor: "var(--border)" }}>
            <div className="flex items-center justify-between px-5 pb-2 pt-4">
              <h2 className="t-section">پیوست‌ها و جداول مرجع{isGuide ? "" : ` — مبحث ${faNum(mabhas)}`}</h2>
              <button onClick={() => setTablesOpen(false)} aria-label="بستن" className="press flex h-9 w-9 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
                <X size={18} />
              </button>
            </div>
            <p className="px-5 t-meta" style={{ color: "var(--muted-foreground)" }}>
              پیوست‌های انتهای کتاب — بدون بستن بند فعلی قابل مرور است
            </p>
            <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-4 py-3">
              {appendices.map((a) => (
                <div key={a.id} className="mb-5">
                  <p className="num text-[11px] font-extrabold" style={{ color: "var(--warning)" }}>
                    {a.code}
                  </p>
                  <h3 className="text-[13px] font-extrabold" style={{ color: "var(--foreground)" }}>
                    {a.title}
                  </h3>
                  {a.type === "table" ? (
                    <div className="mt-2 overflow-x-auto rounded-2xl border" style={{ borderColor: "var(--border)" }}>
                      <table className="w-full min-w-[460px] border-collapse text-right" style={{ background: "var(--card)" }}>
                        <thead>
                          <tr>
                            {a.columns.map((col, i) => (
                              <th
                                key={i}
                                className="px-2.5 py-2 text-[10.5px] font-extrabold"
                                style={{ background: "var(--primary-soft)", color: "var(--primary)", borderColor: "var(--border)", border: "1px solid var(--border)" }}
                              >
                                {col}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {a.rows.map((row, ri) => (
                            <tr key={ri}>
                              {row.map((cell, ci) => (
                                <td
                                  key={ci}
                                  className="px-2.5 py-2 text-[10.5px] leading-5 align-top"
                                  style={{ color: ci === 0 ? "var(--foreground)" : "var(--muted-foreground)", fontWeight: ci === 0 ? 800 : 500, borderColor: "var(--border)", border: "1px solid var(--border)" }}
                                >
                                  {cell}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ) : (
                    <div className="mt-2 space-y-3">
                      {a.groups.map((g) => (
                        <div key={g.title}>
                          <p className="text-[11.5px] font-extrabold" style={{ color: "var(--foreground)" }}>
                            {g.title}
                          </p>
                          <div className="mt-1.5 space-y-1.5">
                            {g.items.map((it, i) => (
                              <div key={i} className="rounded-xl border px-3 py-2" style={{ borderColor: "var(--border)", background: "var(--surface)" }}>
                                <p className="text-[11px] font-bold leading-5" style={{ color: "var(--foreground)" }}>
                                  {it.label}
                                </p>
                                {it.note && (
                                  <p className="t-meta mt-0.5" style={{ color: "var(--muted-foreground)" }}>
                                    {it.note}
                                  </p>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  {a.footnote && (
                    <p className="t-caption mt-2 leading-5" style={{ color: "var(--muted-foreground)" }}>
                      {a.footnote}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* تست‌های مرتبط sheet — داده‌محور از ارجاع کارت منبع سؤال */}
      {relatedOpen != null && (
        <RelatedSheet
          mabhas={mabhas}
          clause={allClauses.find((c) => c.id === relatedOpen)!}
          questions={relatedMap.get(relatedOpen) ?? []}
          onClose={() => setRelatedOpen(null)}
        />
      )}
    </div>
  );
}

/* ── شیت فهرست — آکاردئون سر فصل ← زیر فصل ← بند (V3.3.1 — درخواست کاربر) ──
 * فقط سر فصل‌ها بسته‌اند؛ کلیک روی فصل → زیر فصل‌ها؛ کلیک روی زیر فصل → بندها.
 * initialCh: فصلی که هنگام باز شدن شیت خودکار باز است (پرش سریع از دکمهٔ شناور). */
function TocSheet({
  pid,
  mabhas,
  initialCh,
  currentCh,
  chapters,
  studiedBands,
  studiedInBook,
  total,
  sectionsTotal,
  hasAppendices,
  hasLesson,
  onOpenLesson,
  onClose,
  onTables,
  jumpTo,
}: {
  pid: string;
  mabhas: number;
  initialCh: string | null;
  currentCh: string | null;
  chapters: M2Chapter[];
  studiedBands: number[];
  studiedInBook: number;
  total: number;
  sectionsTotal: number;
  hasAppendices: boolean;
  hasLesson: boolean;
  onOpenLesson: () => void;
  onClose: () => void;
  onTables: () => void;
  jumpTo: (id: string, close?: () => void) => void;
}) {
  const [chOpen, setChOpen] = useState<Set<string>>(new Set(initialCh ? [initialCh] : []));
  const [secOpen, setSecOpen] = useState<Set<string>>(new Set());
  const toggleChOpen = (code: string) =>
    setChOpen((p) => {
      const n = new Set(p);
      if (n.has(code)) n.delete(code);
      else n.add(code);
      return n;
    });
  const toggleSecOpen = (code: string) =>
    setSecOpen((p) => {
      const n = new Set(p);
      if (n.has(code)) n.delete(code);
      else n.add(code);
      return n;
    });
  return (
    <div className="absolute inset-0 z-40 flex flex-col justify-end" role="dialog" aria-modal="true" aria-label="فهرست کتاب">
      <div className="fade-in absolute inset-0" style={{ background: "var(--scrim)" }} onClick={onClose} aria-hidden />
      <div className="sheet-up relative flex max-h-[78%] flex-col rounded-t-3xl border-t" style={{ background: "linear-gradient(var(--card), var(--card)), var(--background)", borderColor: "var(--border)" }}>
        <div className="flex items-center justify-between px-5 pb-2 pt-4">
          <h2 className="t-section">فهرست کتاب</h2>
          <button onClick={onClose} aria-label="بستن" className="press flex h-9 w-9 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
            <X size={18} />
          </button>
        </div>
        <p className="num px-5 t-caption" style={{ color: "var(--muted-foreground)" }}>
          {faNum(studiedInBook)} از {faNum(total)} بند مطالعه‌شده · {faNum(chapters.length)} فصل · {faNum(sectionsTotal)} بخش · روی سر فصل بزنید تا بندها باز شود
        </p>
        <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-4 py-3">
          {chapters.map((ch) => {
            const chIsOpen = chOpen.has(ch.code);
            const chStudied = ch.sections.reduce((a, s) => a + s.clauses.filter((c) => studiedBands.includes(c.id)).length, 0);
            const chTotal = ch.sections.reduce((a, s) => a + s.clauses.length, 0);
            const isCurrent = currentCh === ch.code;
            return (
              <div key={ch.code} className="mb-2">
                <button
                  onClick={() => toggleChOpen(ch.code)}
                  aria-expanded={chIsOpen}
                  className="press flex min-h-[44px] w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-right"
                  style={{ background: isCurrent ? "var(--primary-soft)" : "var(--surface)" }}
                  aria-label={`فهرست — فصل ${faNum(ch.code)}`}
                >
                  <span className="num text-[11.5px] font-extrabold" style={{ color: "var(--primary)" }}>
                    فصل {faNum(ch.code)}
                  </span>
                  <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--foreground)" }}>
                    {ch.title}
                  </span>
                  <span className="num shrink-0 text-[9.5px] font-bold" style={{ color: isCurrent ? "var(--primary)" : "var(--muted-foreground)" }}>
                    {faNum(chStudied)}/{faNum(chTotal)}
                  </span>
                  <ChevronLeft size={14} style={{ color: "var(--muted-foreground)", flexShrink: 0, transform: chIsOpen ? "rotate(-90deg)" : "none", transition: "transform .2s" }} />
                </button>
                {chIsOpen && (
                  <div className="mt-1 divide-y" style={{ borderColor: "var(--border)" }}>
                    {ch.sections.map((sec) => {
                      const secIsOpen = secOpen.has(sec.code);
                      const secStudied = sec.clauses.filter((c) => studiedBands.includes(c.id)).length;
                      return (
                        <div key={sec.code}>
                          <div className="flex items-center pr-4">
                            <button
                              onClick={() => toggleSecOpen(sec.code)}
                              aria-expanded={secIsOpen}
                              className="press flex min-h-[40px] min-w-0 flex-1 items-center gap-2.5 py-2 pl-2 text-right"
                              aria-label={secIsOpen ? `بستن بندهای بخش ${faNum(sec.code)}` : `باز کردن بندهای بخش ${faNum(sec.code)}`}
                            >
                              <span className="num min-w-0 shrink-0 text-[10.5px] font-extrabold" style={{ color: "var(--primary)" }}>
                                {faNum(sec.code)}
                              </span>
                              <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>
                                {sec.title}
                              </span>
                              {secStudied > 0 && (
                                <span className="num shrink-0 text-[9.5px] font-bold" style={{ color: "var(--success)" }}>
                                  {faNum(secStudied)}/{faNum(sec.clauses.length)}
                                </span>
                              )}
                              <ChevronLeft size={13} style={{ color: "var(--muted-foreground)", flexShrink: 0, transform: secIsOpen ? "rotate(-90deg)" : "none", transition: "transform .2s" }} />
                            </button>
                            <button
                              onClick={() => jumpTo(`${pid}-sec-${sec.code}`, onClose)}
                              aria-label={`پرش به بخش ${faNum(sec.code)}`}
                              className="press flex h-8 w-8 shrink-0 items-center justify-center rounded-xl"
                              style={{ color: "var(--primary)", background: "var(--primary-soft)" }}
                            >
                              <ChevronLeft size={14} />
                            </button>
                          </div>
                          {secIsOpen && (
                            <div className="pb-1 pl-2 pr-10">
                              {sec.clauses.map((c) => (
                                <button key={c.id} onClick={() => jumpTo(`band-${c.id}`, onClose)} className="press flex min-h-[40px] w-full items-center gap-2.5 py-1.5 text-right" aria-label={`پرش به بند ${faNum(c.code)}`}>
                                  <CheckBadge on={studiedBands.includes(c.id)} />
                                  <span className="num shrink-0 text-[11px] font-bold" style={{ color: "var(--foreground)" }}>
                                    {faNum(c.code)}
                                  </span>
                                  <span className="t-caption min-w-0 flex-1 truncate" style={{ color: "var(--muted-foreground)" }}>
                                    {c.title}
                                  </span>
                                </button>
                              ))}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
          {hasAppendices && (
            <button onClick={onTables} className="press flex min-h-[48px] w-full items-center gap-2.5 rounded-xl px-3 py-2 text-right" style={{ background: "var(--warning-soft)" }} aria-label="پیوست‌ها و جداول مرجع">
              <Table2 size={16} style={{ color: "var(--warning)" }} />
              <span className="text-[13px] font-bold" style={{ color: "var(--warning)" }}>
                پیوست‌ها و جداول مرجع
              </span>
            </button>
          )}
          {hasLesson && (
            <button
              onClick={() => {
                onClose();
                onOpenLesson();
              }}
              className="press mt-2 flex min-h-[48px] w-full items-center gap-2.5 rounded-xl px-3 py-2 text-right"
              style={{ background: "var(--success-soft)" }}
              aria-label="درسنامه آموزشی این مبحث"
            >
              <Bookmark size={16} style={{ color: "var(--success)" }} />
              <span className="text-[13px] font-bold" style={{ color: "var(--success)" }}>
                درسنامه آموزشی مبحث {faNum(mabhas)}
              </span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

/* ── کارت بند: کد رسمی + تبصرة متمایز + تعریف برجسته + نکتهٔ آزمونی + تیک مطالعه ── */
function ClauseCard({
  mabhas,
  clause: c,
  studied,
  related,
  flash,
  onOpenRelated,
}: {
  mabhas: number;
  clause: M2Clause;
  studied: boolean;
  related: MhyQuestion[];
  flash: boolean;
  onOpenRelated: () => void;
}) {
  const { toggleStudiedBand } = useMhy();
  return (
    <div>
      <div className="flex items-start justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <span
            className="num inline-flex items-center rounded-md px-2 py-0.5 text-[11px] font-extrabold"
            style={{ background: studied ? "var(--success-soft)" : "var(--primary-soft)", color: studied ? "var(--success)" : "var(--primary)" }}
          >
            بند {faNum(c.code)}
          </span>
          {/* نکته آزمونی / پرتکرار — برچسب طلایی کنار کد بند */}
          {c.isHighYield && (
            <span className="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-[10px] font-extrabold" style={{ background: "var(--warning-soft)", color: "var(--warning)" }}>
              <Lightbulb size={11} aria-hidden />
              نکته آزمونی
            </span>
          )}
          {c.kind === "definition" && (
            <span className="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-[10px] font-extrabold" style={{ background: "var(--success-soft)", color: "var(--success)" }}>
              تعریف کلیدی
            </span>
          )}
          {c.page ? (
            <span className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
              ص {faNum(c.page)}
            </span>
          ) : null}
        </div>
        <button
          onClick={() => toggleStudiedBand(c.id, mabhas)}
          aria-pressed={studied}
          aria-label={studied ? "حذف از مطالعه‌شده" : "علامت‌گذاری مطالعه‌شده"}
          className="press flex h-9 w-9 shrink-0 items-center justify-center rounded-lg"
          style={{ color: studied ? "var(--success)" : "var(--muted-foreground)", background: studied ? "var(--success-soft)" : "transparent" }}
        >
          {studied ? <CheckCircle2 size={19} /> : <CheckCheck size={19} />}
        </button>
      </div>
      <h4 className="mt-2.5 text-[14px] font-bold leading-7" style={{ color: "var(--foreground)" }}>
        {c.title}
      </h4>
      {/* متن عین کتاب؛ تعاریف کلیدی با فونت برجسته و خط‌کشی ظریف */}
      <div className="mt-2">
        {c.kind === "definition" ? (
          <div className="rounded-xl border-b-2 px-3 py-2" style={{ background: "var(--surface)", borderColor: "var(--primary)", borderBottomWidth: 2 }}>
            <p className="reader-body font-bold" style={{ color: "var(--foreground)" }}>
              <BidiText text={c.text} />
            </p>
          </div>
        ) : (
          c.text.split("\n").map((para, i) => (
            <p key={i} className="reader-body mt-1.5 leading-8" style={{ color: "var(--foreground)", opacity: studied ? 0.62 : 1 }}>
              <BidiText text={para} />
            </p>
          ))
        )}
      </div>
      {/* تبصره‌ها — جعبهٔ متمایز با نوار کناری */}
      {c.notes.map((n, i) => (
        <div
          key={i}
          className="mt-2.5 rounded-xl border px-3 py-2"
          style={{ borderColor: "var(--border)", background: "var(--success-soft)", borderInlineStart: "3px solid var(--success)" }}
        >
          <p className="num text-[10.5px] font-extrabold" style={{ color: "var(--success)" }}>
            {n.code || n.type}
          </p>
          <p className="reader-body mt-1 text-[12px] leading-7" style={{ color: "var(--foreground)" }}>
            <BidiText text={n.text} />
          </p>
        </div>
      ))}
      {/* نکتهٔ آزمونی متن‌باز */}
      {c.examTip && (
        <div className="mt-2.5 rounded-xl border px-3 py-2" style={{ borderColor: "var(--border)", background: "var(--warning-soft)", borderInlineStart: "3px solid var(--warning)" }}>
          <p className="text-[10.5px] font-extrabold" style={{ color: "var(--warning)" }}>
            نکتهٔ آزمونی
          </p>
          <p className="mt-1 text-[12px] leading-7" style={{ color: "var(--foreground)" }}>
            <BidiText text={c.examTip} />
          </p>
        </div>
      )}
      {/* ارجاع منبع در کتاب + جداول مرتبط + تست‌های مرتبط */}
      {(c.sourceMateria || c.relatedTableId || related.length > 0) && (
        <div className="mt-2.5 flex flex-wrap items-center gap-1.5">
          {c.relatedTableId && (
            <span className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-[10px] font-bold" style={{ background: "var(--warning-soft)", color: "var(--warning)" }}>
              <Table2 size={11} aria-hidden />
              جدول مرتبط — پیوست‌های بالای صفحه
            </span>
          )}
          {c.sourceMateria && (
            <span className="num rounded-lg px-2 py-1 text-[10px] font-bold" style={{ background: "var(--surface)", border: "1px solid var(--border)", color: "var(--muted-foreground)" }}>
              ارجاع: {c.sourceMateria}
            </span>
          )}
          {related.length > 0 && (
            <button
              onClick={onOpenRelated}
              className="press num inline-flex items-center gap-1 rounded-lg px-2 py-1 text-[10px] font-extrabold"
              style={{ background: "var(--primary-soft)", color: "var(--primary)" }}
              aria-label={`نمایش ${faNum(related.length)} تست مرتبط`}
            >
              <PenLine size={11} aria-hidden />
              {faNum(related.length)} تست مرتبط
            </button>
          )}
        </div>
      )}
    </div>
  );
}

/* ── شیت تست‌های مرتبط بند — متن سؤال + پرش به تمرین مبحث ── */
function RelatedSheet({ mabhas, clause, questions, onClose }: { mabhas: number; clause: M2Clause; questions: MhyQuestion[]; onClose: () => void }) {
  return (
    <div className="absolute inset-0 z-40 flex flex-col justify-end" role="dialog" aria-modal="true" aria-label="تست‌های مرتبط">
      <div className="fade-in absolute inset-0" style={{ background: "var(--scrim)" }} onClick={onClose} aria-hidden />
      <div className="sheet-up relative flex max-h-[70%] flex-col rounded-t-3xl border-t" style={{ background: "linear-gradient(var(--card), var(--card)), var(--background)", borderColor: "var(--border)" }}>
        <div className="flex items-center justify-between px-5 pb-2 pt-4">
          <h2 className="t-section">
            تست‌های مرتبط — بند {faNum(clause.code)}
          </h2>
          <button onClick={onClose} aria-label="بستن" className="press flex h-9 w-9 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
            <X size={18} />
          </button>
        </div>
        <div className="phone-scroll min-h-0 flex-1 overflow-y-auto px-4 py-3">
          {questions.map((q) => (
            <div key={q.id} className="mb-2 rounded-xl border p-3" style={{ borderColor: "var(--border)", background: "var(--surface)" }}>
              <p className="num t-meta" style={{ color: "var(--muted-foreground)" }}>
                {q.sourceType === "OFFICIAL_EXAM" ? "سؤال رسمی" : "تألیفی"}
                {q.examSession ? ` · جلسه ${q.examSession}` : ""}
                {q.citation?.band ? ` · بند ${faNum(q.citation.band)}` : ""}
              </p>
              <p className="mt-1 text-[12px] leading-6" style={{ color: "var(--foreground)" }}>
                <BidiText text={q.text.slice(0, 180)} />
                {q.text.length > 180 ? "…" : ""}
              </p>
            </div>
          ))}
          {questions.length === 0 && (
            <p className="py-6 text-center t-body-sm" style={{ color: "var(--muted-foreground)" }}>
              برای این بند سؤالی با ارجاع مستقیم ثبت نشده است.
            </p>
          )}
          <button
            onClick={() => {
              onClose();
              useMhy.getState().requestPracticeMabhas(mabhas);
            }}
            className="press mt-2 flex min-h-[46px] w-full items-center justify-center gap-1.5 rounded-2xl text-[12px] font-extrabold"
            style={{ background: "var(--primary)", color: "#fff" }}
            aria-label={`شروع تمرین مبحث ${faNum(mabhas)}`}
          >
            <PenLine size={15} aria-hidden />
            تمرین کامل مبحث {faNum(mabhas)}
          </button>
        </div>
      </div>
    </div>
  );
}

function SubHeader({ mabhas, onBack, title }: { mabhas: number; onBack: () => void; title?: string }) {
  return (
    <div className="flex items-center gap-2 px-3 pt-4">
      <button onClick={onBack} aria-label="بازگشت" className="press flex h-11 w-11 items-center justify-center rounded-xl" style={{ color: "var(--muted-foreground)" }}>
        <ChevronLeft size={20} style={{ transform: "rotate(180deg)" }} />
      </button>
      <h1 className="min-w-0 flex-1 truncate text-[16px] font-extrabold" style={{ color: "var(--foreground)" }}>
        {title ?? `مبحث ${faNum(mabhas)} — ${mabhasTitle(mabhas)}`}
      </h1>
    </div>
  );
}

function SearchGlyph() {
  return (
    <svg viewBox="0 0 24 24" width={18} height={18} fill="none" aria-hidden>
      <circle cx="11" cy="11" r="7" stroke="currentColor" strokeWidth="1.9" />
      <path d="M20 20l-3.2-3.2" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" />
    </svg>
  );
}
