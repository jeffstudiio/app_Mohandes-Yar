# Worklog

---
Task ID: 1
Agent: Main Agent (Super Z)
Task: Download Mohandesyar APK from Google Drive, analyze UI/UX statically, produce Persian RTL PDF report

Work Log:
- Downloaded APK (36.4MB) via gdown from Drive file id 1lt5yOytwo4313yjbzlVumEHaW_WsEJ60 → /home/z/my-project/apk_analysis/app.apk
- Installed apktool 2.10.0 (jar), hermes-dec (venv pip); decoded APK → decoded/
- Read AndroidManifest.xml: package com.mohandesyar.app, v1.0.0, minSdk 24 / targetSdk 34, supportsRtl, portrait-locked MainActivity, Theme.AppCompat.DayNight.NoActionBar, statusBarColor #ffffff hardcoded, colorPrimary #023c69
- Identified stack: React Native + Expo SDK 54 (assets/app.config), Hermes bytecode (magic c61fbc03), single ABI arm64-v8a, expo-sqlite (mohandesyar_v7.db, 2191 questions), expo-notifications, Firebase Messaging
- Disassembled Hermes bundle (hbc-disassembler → bundle.dis, 26.5MB) and extracted strings via scripts/extract_hermes_strings.py + deep_extract.py + a11y_extract.py: 82 Persian strings, 19 hex colors (mixed iOS/Google/Material), navigation architecture (5 tabs + 9 screens), no custom Persian font bundled, no onboarding, dev-build features exposed (admin dashboard + open exams)
- Viewed launcher icon webp: adaptive 3-layer icon with monochrome — good quality
- User clarifications (AskUserQuestion): 360° analysis, Persian PDF, comprehensive + roadmap, with code samples, audience = developer, Persian language
- Loaded pdf skill; read SKILL.md + configs/fonts.md + briefs/creative-flow.md + typesetting/{overflow,palette,typography,pagination,cover,fill-engine,cover-backgrounds,charts,geometry}.md
- Routed RTL Persian doc → Creative Flow (HTML dir=rtl + html2pdf-next.js, Chromium native @page via --nopaged since pagedjs unavailable)
- Downloaded Vazirmatn 4 weights (jsdelivr) → download/mohandesyar-uiux/fonts/
- Built report HTML in 4 parts (scripts/report_part1..4.html) → concatenated to download/mohandesyar-uiux/Mohandesyar-UIUX-Report.html (cover T07 RTL adaptation + 13 sections + ending; one blue family palette; tables/cards/bars RTL; LTR code blocks)
- Validation fixes: @font-face moved to runtime-injected style (validator FONT_NO_FALLBACK false-positive on @font-face descriptor), cover fact cards border→fill, end-meta padding ≥40px
- cover_validate.js full-document run was false-positive (flagged body section dividers, misapplied per SKILL.md scope note); isolated cover-only validation → PASS (0 overlaps, 4 fonts loaded)
- Rendered 15 pages; QA found page-14 void (2% fill); compressed checklist li padding (6→4px) + main-content bottom padding → 14 pages, all fill ratios pass
- Stamped page numbers (skip cover, body 1..13, Helvetica 9pt #5a7a96) + metadata (Title fa / Author Z.ai / Subject fa) via scripts/stamp_pagenum.py
- pdf_qa.py final: 9 warnings only — RTL text-extraction punctuation artifacts (visually verified as correct RTL rendering); 9 checks passed incl. fonts embedded, no overflow, no blank pages, fill ratio, full-bleed cover
- Visual page inspection (p1,2,5,8,9,12,13,14): Persian shaping, ZWNJ, RTL tables/bars, LTR code, emoji fallback all correct; 0 U+FFFD

Stage Summary:
- Deliverables: /home/z/my-project/download/mohandesyar-uiux/Mohandesyar-UIUX-Report.pdf (14 pages, ~305KB) + Mohandesyar-UIUX-Report.html (source) + fonts/
- Key findings: overall 6.0/10; 15 findings (4 critical: scattered 19-color palette without tokens, no bundled Persian font, dev-build distributed with admin dashboard, missing accessibility labels); 3-phase roadmap + 5 code samples
- Analysis artifacts kept in /home/z/my-project/apk_analysis/ (decoded/, bundle.dis, extracted.json) and scripts/ (extract_hermes_strings.py, deep_extract.py, a11y_extract.py, stamp_pagenum.py)

---
Task ID: 2
Agent: Main Agent (Super Z)
Task: Build interactive web preview (prototype) of Mohandesyar app implementing UI/UX report recommendations

Work Log:
- Initialized fullstack env (init-fullstack.sh), Next.js 16 + Tailwind 4 + TS
- Extracted real strings from APK analysis (extracted.json): tab labels (خانه/مطالعه/آزمون/پیشرفت من/پروفایل), quiz modes (استاندارد/مسئله‌محور/داستان‌محور), daily-goal & token texts — used verbatim for fidelity
- Copied Vazirmatn TTFs (4 weights) → public/fonts/, launcher foreground webp → public/app-icon.webp
- Unified design tokens in globals.css (single blue family on brand #023c69; light+dark sets), @font-face, Tailwind 4 @theme inline mapping, phone scrollbar + animations
- Built components (src/components/preview/): phone-chrome (frame/notch/status bar/bottom tabs), onboarding (3 slides + token form w/ validation), home (daily-goal gradient card, continue-studying, quick actions, week stats), learn (search + 8 subjects w/ mastery bars), quiz (setup chips/modes/count → run w/ timer, progress dots, instant ✓/✗ feedback + explanation → result w/ score ring, per-question review), progress (overview cards, weekly bar chart, SVG accuracy trend, badges), profile (license w/ 23-day validity, dark toggle switch, reminder, offline info, deactivate dialog), preview-shell (desktop side panel listing the 6 report fixes + phone frame)
- Fixed bugs: static .dark wrapper made phone permanently dark → dynamic className; weekly bars collapsed (height % in flex) → h-full justify-end columns + h-36; Tailwind 3 directives → Tailwind 4 @import "tailwindcss" + @custom-variant dark
- Agent-browser verification: onboarding flow incl. token error + success, quiz full loop (answer→explanation→result), all 5 tabs, dark mode (page + app), mobile 390×844 viewport; console/errors clean; dev.log 200s; ESLint 0 problems
- Screenshots saved under scripts/preview_*.png

Stage Summary:
- Deliverable: interactive preview at / route (only visible route) — simulates redesigned app faithful to v1.0.0 content with report fixes (tokens, bundled Vazirmatn, dark mode, 48dp targets, AA contrast, onboarding, no admin panel)
- Final: ESLint clean, browser-verified end-to-end, Complete(web_dev) called

---
Task ID: 3
Agent: Main Agent (Super Z)
Task: Execute Mahandesyar V2 Master Directive — full product transformation on real APK content

Work Log:
- PHASE 0: Located & copied real DB (decoded/res/raw/assets_db_mohandes_yar_server.db → mohandesyar_v7_real.db); dumped schema (disciplines/questions/choices/lessons/mabhas_bands); analyzed content: 2191 q (1245 official w/ 15 real exam sessions + exam_qnum, 946 authored), 15 disciplines, mabhas 1-23, 1733 band texts (mabhas 1,2,3,12,15,19,22), 22 structured lessons
- Content export (scripts/export_content.py): normalized db/content.json (3.8MB) + db/regulations.json (1.5MB); derived verification flags strictly from data (OPTION_UNREADABLE/NO_ANSWER_KEY/ANSWER_NEEDS_REVIEW) → 428 REVIEW_REQUIRED preserved & surfaced (§99); fixed cursor-reuse bug
- API layer: src/lib/mhy/server.ts (content cache, queryQuestions, regulations, lessons, globalSearch w/ debounce-friendly design, relatedQuestions data-driven) + 7 routes /api/mhy/{bootstrap,questions,question,regulations,lesson,lessons,search}
- Engines (src/lib/mhy/engines.ts): scoreAttempt (reproducible §90), mabhasMastery, readinessPct, todayPlan (adaptive §33), buildRoadmap (§10), generateComprehensive (deterministic mulberry32, round-robin coverage, no naive random §26/§91), remainingSec (timestamp timer §89), daysUntil
- Store (zustand persist): profile/onboarding, answers, mistakes, bookmarks, notes, attempts, studiedBands, officialSessionsSeen, reported, license, theme
- Design system (components/mhy/ui.tsx): Btn/Card/SourceBadge/DifficultyBadge/ReviewFlagBadge/MabhasChip/SectionHeader/ProgressBar/ProgressRing/EmptyState/StatTile/Countdown — tokens only
- Screens: onboarding (6 steps, real disciplines/sessions, user-provided exam date, token FAQ §40), dashboard (5-level §5/§94), study (roadmap + regulations browser + real-text band reader w/ search & studied-mark & resume + lessons w/ topics/mistakes/refs), practice (official/authored/mabhas/mistakes/bookmarks + filter sheet §21 + quick), exam (official sessions w/ exact order & computed duration, quick, custom/comprehensive, nav grid, flag, submit → per-mabhas result; attempt history), settings (profile, license states, dark toggle, content version + review-required transparency, reset dialog), global search overlay (regulations-first)
- Question runner: provenance header, progress dots, options, practice feedback + explanation + answer source, source panel (mabhas›band›page + real quote), related questions, note, report; official mode = selection-only (no feedback)
- Fixed lint/build: setState-in-effect → setTimeout scheduling; Chip hoisted out of render; ../ui → ./ui; daysUntil moved to engines; CheckCircle2 import; dev server cache-clear restart
- Browser QA (agent-browser, §80 journey): onboarding full flow w/ real data → dashboard (countdown empty-state, continue, plan, readiness) → regulations reader real text → official practice w/ feedback+source panel → official exam مهر ۹۹ (timer/nav/flag/submit) → per-mabhas result → search پارکینگ (regs+questions) → dark mode → mobile 390×844; ESLint 0 errors; no console errors
- Deliverables: download/mohandesyar-v2/MHY-V2-migration-plan.sql (25 additive tables/indexes/FTS5) + MHY-V2-execution-report.md (§104 report w/ explicit IMPLEMENTED/PARTIAL/BLOCKED statuses)

Stage Summary:
- Reference implementation of full V2 IA running on real APK content; RN-source-dependent items (build/AAB, manifest cleanup, 192.168.1.9 trace, TalkBack device QA) explicitly BLOCKED w/ remediation mapping; no fabricated content anywhere

---
Task ID: 4
Agent: Main Agent (Super Z)
Task: Upload final V2 to GitHub repo jeffstudiio/app_Mohandes-Yar + provide live preview

Work Log:
- Verified repo via API: private, empty (no commits), PAT has admin+push
- Prepared clean package: .gitignore extended (apk_analysis/ 317MB decompiled artifacts, tool-results/, upload/, download/, QA PNGs excluded); untracked .env; added .env.example
- Added docs/: V2-EXECUTION-REPORT.md, V2-MIGRATION-PLAN.sql, Mohandesyar-UIUX-Report.pdf; wrote Persian README.md (stack, real content stats 2191q/15 sessions/1733 bands, IA, run instructions, V2 principles)
- Git identity set (jeffstudiio); orphan branch v2-release → clean initial commit 5c47e2c7 (124 files, 14764 insertions) → pushed to GitHub main
- Fixed worktree race (reflog showed checkout reverted disk to old scaffold): git reset --hard 5c47e2c7 → worktree clean & synced with origin/main; .env confirmed NOT in pushed history
- Verified app post-reset: GET / 200, Persian V2 UI (مهندس‌یار/داشبورد/آزمون) served; GitHub contents API confirms full tree + commit 5c47e2c7
- Remote origin configured (token in local .git/config only, never committed)

Stage Summary:
- Repo live: https://github.com/jeffstudiio/app_Mohandes-Yar (main = 5c47e2c7) — clean V2 codebase, no APK/decompiled artifacts, no secrets
- Preview: dev server :3000 verified serving V2 reference implementation
- Development baseline for all future V2 phases = this repo

---
Task ID: 5
Agent: Main Agent (Super Z)
Task: Fix live preview — GitHub Pages static demo deployment from repo

Work Log:
- Platform preview URL not exposed (constructed link 404s) → chosen path: GitHub Pages static demo, auto-deployed from repo
- Isomorphic refactor (targeted, no rewrite): content-core.ts = pure query core over real DB content (all types + bootstrap/questions/question/related/regulations/lesson/lessons/search + parseQuestionFilter mirroring route parsing); server.ts = thin fs wrapper with identical exported signatures (7 API routes untouched); api.ts = client data layer, dual mode (NEXT_PUBLIC_DATA_MODE=static → in-browser queries over /data/*.json; else proxies /api/mhy/* — zero dev behavior change)
- Swapped 11 fetch call sites in 7 components (shell, exam×5, practice, study×2, question-runner, search-overlay)
- next.config.ts: conditional static export (output=export, basePath, trailingSlash, images unoptimized, distDir=.next-static so dev .next is never clobbered); layout icon basePath-aware; build:static script added
- Local static build verified end-to-end: export compiles clean, /app_Mohandes-Yar/ serves 200 (index + content.json 3.8MB + regulations.json), agent-browser QA: onboarding renders, all 15 real disciplines with per-field question counts hydrate from static JSON, competency step loads, console clean
- Workflow .github/workflows/deploy-pages.yml: bun install → configure-pages@v5 (enablement:true, base_path output) → stage db JSONs to public/data → stash src/app/api (export is serverless) → build → upload-pages-artifact(.next-static) → deploy-pages; restore API routes with if:always
- PAT limitation discovered: fine-grained token has Contents only — push of workflow files rejected (needs Workflows scope); Pages/Actions APIs 403. Code pushed (d6954469, 14 files) WITHOUT workflow file; workflow kept locally, ready to push after token gets Workflows (+Actions read, +Pages rw) permission

Stage Summary:
- Pushed: isomorphic data layer + static pipeline (server mode verified: bootstrap 2191q/15 disciplines, questions OK)
- Local: .github/workflows/deploy-pages.yml ready; deployment URL will be https://jeffstudiio.github.io/app_Mohandes-Yar/
- BLOCKED on: token permission "Workflows: Read and write" (one-time user action) → then push workflow → Pages auto-enables & deploys

---
Task ID: 5-c
Agent: main
Task: Pages 部署排障（repo 转公开后仍失败）

Work Log:
- 用户将仓库转为 public（"پابلیک شد"）；API 确认 visibility: public
- 检查 Actions：两个 run 均失败于 configure-pages "Create Pages site failed: Resource not accessible by integration"
- 重新 dispatch run 36389660034（repo 已公开）→ 仍同错误失败于同一步
- 用 PAT 直接 POST /pages → 403 "Resource not accessible by personal access token"
- 结论：POST /pages（创建站点）在 fine-grained 权限矩阵中需要 Administration write；
  GITHUB_TOKEN 无 administration 可授权，PAT 无 administration → 只有仓库 Settings UI 可创建
- 等待用户在 Settings → Pages → Source 选 "GitHub Actions" 后再 dispatch

Stage Summary:
- 代码/pipeline 全部就绪且已推送（ac955949）
- 唯一阻塞：Pages 站点创建需 UI 手动启用（2 clicks）
- 站点启用后现有 workflow 无需改动即可完整部署

---
Task ID: 5-d
Agent: main
Task: GitHub Pages 部署完成与最终验证

Work Log:
- 用户在 Settings → Pages 启用 Source: GitHub Actions（"انجام شد"）
- GET /pages 返回 200（站点已存在）→ dispatch run 36389998264 → build+deploy 全部 success
- 发现线上 HTML 中 /app-icon.webp 未带 basePath（shell.tsx:128 硬编码，React 19 还自动生成 preload）
- 修复 shell.tsx：BASE 常量 + img src 前缀化 → commit be5df778 → push 自动触发 run 36390261221 → success
- 最终验证：index/icon/content.json/regulations.json 全 200；HTML 无未前缀引用；
  10/10 JS/CSS chunks 200；数据完整性 2191 题/15 学科/15 场次

Stage Summary:
- ✅ Task 5 完成：预览上线 https://jeffstudiio.github.io/app_Mohandes-Yar/
- 部署链全自动：push main（src/public/db 等路径）→ 静态构建 → deploy-pages
- regulations.json 为 {法典号: [条款...]} 结构，应用端解析正常（非缺陷）
- 后续开发在 github.com/jeffstudiio/app_Mohandes-Yar 推进

---
Task ID: 6
Agent: main
Task: V1 原始 APK 归档入库（Google Drive → GitHub）

Work Log:
- 从 Google Drive 下载用户提供文件（1UsucjNrJMIVx1x8Ry4rbwAu8G-TQFitC）→ 35MB Android APK
- SHA256 验证：与 apk_analysis/app.apk 完全一致（fea17a191f4e251d...）= 已分析的 V1 原始包（React Native，res/SN.db 为内容源）
- 归档到 releases/v1/mohandesyar-v1.0.0.apk + 波斯语 README（技术规格、V2 关联、SHA256）→ commit b1ae72d7 推送
- 创建 GitHub Release v1.0.0-original（id 398028906）+ 上传 asset（201 uploaded）
- 双路径验证：release 下载 200 + raw 路径 200，SHA256 一致
- 主 README 增加 "📦 نسخه اصلی V1 (آرشیو)" 章节；worklog 提交
- releases/** 不在 workflow paths 过滤内 → 未触发多余 Pages 部署

Stage Summary:
- V1 原始包永久归档于仓库 + Release 双通道，含文档与哈希指纹
- 本地 download/v1-source-download 为临时副本（不推送）

---
Task ID: 7
Agent: main
Task: Premium Mobile UI Overhaul (V2 → Premium Exam & Study Product)

Work Log:
- Phase 1 audit: همه ۱۰ کامپوننت + ۵ فایل lib + ساختار داده خوانده شد
- یافته‌ها: competency اسکالر؛ رشته‌ها به صورت ترکیبی (عمران-نظارت) در onboarding؛ counts هاردکد (خط 121 onboarding)؛ باگ اشتباهات/نشانک‌ها (fetch فیلتری + فیلتر کلاینت خالی برمی‌گشت)
- Phase 2-3: globals.css توکن‌های premium (light/dark first-class، تایپوگرافی ۷ سطحی، motion keyframes، reduced-motion) + ui.tsx: ۲۵+ پریمیتیو (Btn/IconButton/Card/Chip/SegmentedControl/ProgressRing/CountdownRing/Sparkline/MeterRows/BottomSheet/Modal/Skeleton/EmptyState/SearchField/Toggle/SubHeader/ListItem/MhyGlyph/DisciplineGlyph/OrbitSpinner...)
- Phase 4: content-core getBootstrap → disciplineStats واقعی (total/official/authored از خود سؤالات)؛ store.ts: Profile جدید (disciplineGroup + competencies[] + activeCompetency) + migrate v0→v1 + groupDisciplines از داده واقعی؛ api.ts questionsForMajors (merge موازی)
- Phase 5-12: onboarding کامل (رشته والد + multi-select + جلسه واقعی + تاریخ + پیش‌نمایش زنده روزها)؛ shell (nav pill indicator + tab transitions + pool چند-major + موبایل full-bleed)؛ dashboard (countdown ring، continue hero، today، readiness، پیشرفت صلاحیت‌ها، روند ۷ روزه واقعی از timestamps پاسخ‌ها)؛ study (reading UI + فهرست بندها sheet + jump)؛ practice (فیلتر BottomSheet با شمارش زنده merged؛ باگ ids حل شد)؛ exam (جلسات با جستجو، runner لمسی، Result: ring + delta نسبت به آزمون قبلی + تحلیل مبحثی + نیاز به مرور)؛ settings (ادیتور صلاحیت‌ها/آزمون هدف)؛ search grouped
- Phase 13-15: lint پاک (بعد از ignore .next-static + import Check + حذف disable بی‌استفاده)؛ tsc پاک (بعد از fix QLite flags/examSession + MhyBand import + questionsForMajors typing)؛ npm run build EXIT:0 (با NEXT_DIST_DIR override + اسکریپت cp distDir-aware)؛ static export EXIT:0
- Browser QA (agent-browser): onboarding کامل (عمران ۱۰۷۲=مجموع واقعی؛ نظارت ۶۱۴؛ اجرا ۲۲۸)؛ multi-select ۲→۳ صلاحیت؛ فیلتر ۲۵۶=جمع واقعی رسمی دو صلاحیت؛ پاسخ+reveal؛ آزمون رسمی مهر ۹۶ (۲۰ سؤال/۲۴ دقیقه) + کارنامه واقعی (۱/۲/۱۷)؛ ادیتور تنظیمات؛ dark mode؛ بدون خطای کنسول
- CI failure اول: distDir spread باگ (undefined روی .next-static می‌نشیند) → fix merge order → deploy موفق a9369756 → live verified (index/content 200، refsbasePath-aware)

Stage Summary:
- تمام معیارهای §42 محقق؛ هیچ داده ساختگی اضافه نشده؛ منطق/engines حفظ شده
- جدی‌ترین limitation: تایپ‌چک examples/skills خارج از scope خطا دارد (پیش‌موجود، بی‌ربط)؛ URBAN-PLAN در داده اصلی عنوان نقشه‌برداری-کاردانی دارد و زیر URBAN گروه می‌شود (داده‌وفادار)

---
Task ID: 8
Agent: main
Task: تحلیل پک مرجع طراحی کاربر (۷ تصویر Google Drive) به‌عنوان ورودی Premium UI

Work Log:
- دانلود موازی ۷ فایل از Google Drive → design-refs/ (6×WebP + 1×AVIF→PNG)
- بازبینی بصری تک‌تک ref1..ref7 (habit tracker، fitness/stats، language learning، analytics kit)
- استخراج DNA مشترک ۱۲ الگو + ضدالگوها (rainbow chart، glow، عکس استوک)
- مپ الگوها به اسکرین‌های مهندس‌یار پس از Task 7 + ایده‌های Reference Pass
- سند کامل: design-refs/ANALYSIS.md

Stage Summary:
- ref4 (زبان‌آموزی) نزدیک‌ترین مرجع به «Premium Academic Productivity»؛ ref5 فقط منبع ایده نمودار (اجرایش ممنوع)
- پالت پیشنهادی: dark tinted neutral + تک‌اکسنت آکادمیک + کِرِم برای callout

---
Task ID: 9
Agent: main
Task: تحلیل عمیق ۷ رفرنس بصری + استخراج Design Direction واحد مهندس‌یار V2 (بدون تغییر کد)

Work Log:
- تحلیل ۷ تصویر در ۷ بُعد خواسته‌شده (layout/visual/dataviz/interaction/motion/graphics/UX)
- جمع‌بندی cross-reference: ۸ عامل پرمیوم بودن
- استخراج Design Direction با ۱۱ محور + Token Spec عددی
- Mapping رفرنس‌ها به ۱۱ بخش اپ (onboarding تا settings)
- سند نهایی: design-refs/DESIGN_DIRECTION.md (۵ اصل هویت + ۳ WOW moment)

Stage Summary:
- جهت‌گیری: «دفتر فنی مهندس» — ink surfaces + تک‌اکسنت سبز آکادمیک + کرم callout + مس فقط برای کانت‌داون آزمون
- ref4 = مرجع runner/study، ref3 = مرجع chart/analytics، ref7 = مرجع dashboard ساختار، ref5 فقط بانک ایده (اجرای خنثی)
- آماده برای فاز پیاده‌سازی پس از تأیید کاربر

---
Task ID: 10
Agent: main
Task: FINAL UI/UX Implementation Directive — 10-phase visual identity build («دفتر فنی مهندس»)

Work Log:
- PHASE 1 (c96b3b06): tokens بازنویسی — dark #0B0E13/#12161D/#1A2029 + hairline، اکسنت سبز آکادمیک #0e7a52/#7ce3a4، کرم/مس/کهربایی؛ تایپ scale دستور؛ blueprint-grid/construction/tech-glow؛ primitives جدید: Eyebrow/TechFrame/DenseRow/DenseList/WeekStrip/SegmentedProgress/TrendChart(callout)/CompareCard؛ CountdownRing مس با orbit node؛ بج‌ها (تألیفی خنثی، review کهربایی)؛ shell chrome
- PHASE 2 (4a411536): dashboard ترکیب پیوسته — header با گرید+تاریخ شمسی، کانت‌داون مس با فاز آمادگی، readiness inline بدون کارت، week strip واقعی از timestamps (برچسب تک‌حرفی)، hero ادامه مطالعه grad-hero + progress، امروز dense rows، TrendChart با callout + جمله insight، صلاحیت‌ها با construction divider
- PHASE 3 (f2a73cdd): runner — سؤال تایپوگرافیک بدون باکس + construction، گزینه‌های dense با index-chip مربع، SegmentedProgress checkpoint، reveal آرام (verdict line + توضیح + پنل منبع hairline)
- PHASE 4 (bec07ff2): result — TechFrame+blueprint+glow hero، ring draw با reveal delay (count-up مجانی از pct animation)، KPI hairline ۴ستونه، CompareCard مورب vs آزمون قبلی، تحلیل مبحثی بدون کارت، نیاز به مرور dense؛ تاریخچه dense
- PHASE 5 (6106ae97): reader فوکوس با حذف — بندها بدون باکس (typographic sections + construction)، chip بند سبز→success، فهرست sheet dense؛ regulations/lessons در DenseList با شماره فصل؛ roadmap checkpoint + SegmentedProgress
- PHASE 6-7 (aa60a248): practice entries dense + فیلتر → BottomSheet واقعی با CTA «N سؤال آماده تمرین»؛ **باگ واقعی: quick practice همیشه ۲۰ سؤال** (limit ثابت) + **api.ts: limit per-major در merge چند صلاحیت** → برش merged؛ هر دو فیکس؛ آرشیو جلسات رسمی dense با state انجام‌شده از officialSessionsSeen + copper برای جلسه هدف؛ pre-exam brief با KPI hairline
- PHASE 8 (165e8973): onboarding — Welcome TechFrame+blueprint+glow hero، SegmentedProgress steps + شمارنده، eyebrow های title-block؛ منطق ۶مرحله‌ای دست‌نخورده
- PHASE 9-10 (8d53353e): settings — حساب/نمایش در یک سطح dense (رشته/آزمون هدف copper/toggle تم)
- QA با agent-browser: داشبورد+week strip، runner reveal (درست/نادرست)، تمرین کامل→root، آزمون ۵سؤالی→کارنامه (۵ سؤال واقعی پس از فیکس)، reader بندهای واقعی، آرشیو جلسات، settings؛ reduced-motion در CSS
- Verify: tsc پاک (src)، eslint پاک، static export EXIT 0 (mv api stash مثل CI)
- یادداشت: dev server یک‌بار CSS کهنه سرو کرد؛ با append یک خط به globals.css watcher تحریک شد (#0e7a52 live شد)

Stage Summary:
- ۸ کامیت طبق نام‌های پیشنهادی دستور؛ همه قابلیت‌ها حفظ (routing/engines/store/migration)؛ هیچ داده ساختگی
- هویت بصری مستقل: ink surfaces + تک‌اکسنت سبز + کرم callout + مس فقط آزمون هدف + geometry (blueprint/orbit/construction/eyebrow)
- آماده push → Pages

---
Task ID: 10-b
Agent: main
Task: Deploy verification of visual identity on GitHub Pages

Work Log:
- push 1becf086 → Actions run 36411280554 completed: success
- live checks: / 200 · data/content.json 200 (3.84MB) · data/regulations.json 200 (1.52MB) · app-icon 200 · chunk 200
- QA screenshots committed to design-refs/

Stage Summary:
- «دفتر فنی مهندس» identity is LIVE on https://jeffstudiio.github.io/app_Mohandes-Yar/

---
Task ID: 11
Agent: main
Task: FINAL DRIBBBLE-DRIVEN PREMIUM UI/UX REDESIGN — imagery-driven pass (Mabhas cover system + carousels + premium library)

Work Log:
- PHASE 1: generated 23 real-subject covers (scripts/gen-covers.mjs, z-ai SDK + sharp) from REAL data grounding — question topics (8=بنایی, 9=بتن, 10=فولاد, 12=ایمنی کارگاه, 21=شهرسازی, 23=نقشه‌برداری), regulation bands, lesson titles; one shared dark-premium family (ink base, rim light, teal-green grade, grain, top negative space); text never baked into image → public/mabhas-covers/mabhas-01..23.webp (~30–115KB each, ~1.3MB total)
- primitives: src/lib/mhy/covers.ts (BASE-aware mapping) + MabhasCover (rail/hero/thumb/banner: oversized number, ink veil, technical grid, grain, micro progress, badge slot) + SnapRail (CSS scroll-snap, RTL-native, partial next, scroll-driven dots) + cover grading CSS
- PHASE 2: study root = premium technical library — masthead, hero continue-reading cover object, مباحث rail + end-cap, درسنامه rail + skeleton, roadmap row, editorial progress (commit 4cbf28e2 merged with phase 3)
- PHASE 3: regulations library — real-stats masthead, readable-first rail, 23-row visual catalog with real counts/mastery/REVIEW amber badges (§53 behavior from real pool)
- PHASE 4: dashboard L5 → cover hero (real mastery progress replaces positional mabhas/22 pseudo-progress)
- PHASE 5/6: runner source panel + result weak-areas get mabhas cover thumbs
- PHASE 7: onboarding untouched (already built to spec: parent disciplines, multi-competency real counts, TechFrame welcome)
- PHASE 8: reader/lesson chapter-opener banners + lessons list as chapter rows
- PHASE 9/10: practice مبحثی snap rail (sorted by real volume, one tap to run) + search regulation cover thumbs; settings intentionally quiet (§40)
- fixes: TSC ||/?? mixing; unused Card import; dev-server stale-CSS watcher (append-trigger recompile)
- QA (agent-browser 390×844): onboarding 6-step re-pass, study root rails, regs library rows, reader opener + band flow, practice rail → run → reveal → source panel cover, dashboard cover hero, dark mode (covers blend with ink), real console clean
- verification: tsc src clean, eslint clean, static export EXIT 0 with 23 covers, no unprefixed asset paths, CI-replicated (api stash, BASE_PATH)

Stage Summary:
- 5 commits: imagery system / study+library / dashboard / runner+result / practice+search
- «Content itself is now the visual identity»: هر مبحث هویت تصویری خودش را دارد؛ covers appear in study root, library, lessons, readers, dashboard, practice, runner source, result analysis, search
- all functionality/data/business logic preserved; zero fabricated statistics

---
Task ID: 11-b
Agent: main
Task: Deploy verification of imagery-driven premium pass

Work Log:
- push 133d9f15 (6 commits incl. worklog) → Pages run completed success
- live checks: / 200 · mabhas-covers/mabhas-01.webp 200 (28KB) · mabhas-23.webp 200 (29KB) · cover code present in deployed chunk 83908cf246fc2145.js
- agent-browser QA on https://jeffstudiio.github.io/app_Mohandes-Yar/: study library rails + hero + REAL amber review badge (مبحث ۱: ۳۲) + dark mode cohesive; screenshots scripts/qa-live-*.png

Stage Summary:
- imagery-driven identity is LIVE: هر مبحث هویت تصویری خودش را دارد؛ covers across study/library/dashboard/runner/result/practice/search/readers
- no deploy trigger for worklog-only commits (path filter respected)

---
Task ID: 12
Agent: main
Task: بخش‌به‌بخش (۱/کتابخانه مطالعه) — عنوان‌های رسمی مباحث + ویرایش‌ها + کاورهای مبحث‌محور اصلاحی

Work Log:
- کاربر لیست رسمی ۲۴ مبحث مقررات ملی ساختمان را با سال ویرایش ارائه داد؛ مقایسه با MABHAS_TITLES در store.ts نشان داد ۵+ عنوان اشتباه بود (۸=بتن‌آرمه❌/بناایی✓، ۱۱=چوبی❌/صنعتی✓، ۱۲=انرژی❌/ایمنی✓، ۱۸، ۲۳)
- store.ts: عنوان‌ها با لیست رسمی جایگزین شد + MABHAS_EDITIONS (۲۳ ویرایش) + helper mabhasEdition (فارسی با faNum)؛ import faNum از engines
- ui.tsx MabhasCover: خط میکرو «ویرایش ۱۳۹X» بالای عنوان برای واریانت‌های rail/hero/banner (thumb بدون متن)
- study.tsx: ردیف‌های کاتالوگ کتابخانه ویرایش را با tint سبز قبل از شمارش سؤال نشان می‌دهند
- gen-covers.mjs: سوژه‌های ۱ (کتاب مرجع فنی باز+ترسیم)، ۷ (لایه‌های خاک/ژئوتکنیک)، ۱۷ (لوله مسی گاز+شعله آبی)، ۲۱ (بلوک‌های بتنی پدافندی)، ۲۳ (پارکینگ طبقاتی+خط‌کشی ترافیکی) بازنویسی شد؛ ۵ کاور بازتولید و تک‌تک کنترل بصری شد
- مبحث ۲۴ (انطباق شهری ۱۴۰۴) ساخته نشد — داده واقعی تا ۲۳ مبحث دارد (اصل data-as-truth)
- QA: tsc پاک، eslint پاک، static export EXIT 0 (api stash/restore مثل CI)، مرورگر محلی (روشن+تیره) و لایو
- commit db1a8d62 → Actions run 36435822360 success → لایو تأیید شد (کاورهای جدید 200 با سایز جدید، عنوان/ویرایش روی سایت)

Stage Summary:
- هر ۲۳ مبحث حالا عنوان رسمی + ویرایش + کاور هم‌معنا با موضوع خودش دارد
- سبک خانواده کاور (ink + rim light + grade + grain) دست‌نخورده ماند — فقط سوژه‌ها دقیق شدند
- آماده بازخورد کاربر برای راند بعدی بخش کتابخانه

---
Task ID: 13
Agent: main
Task: بخش مطالعه → کتابخانه‌ی خالص: هر مبحث مثل کتاب (فهرست/فصل/بند)، ریل ۴تایی دوطرفه، دیوار سایز اصلی، حذف سؤال از مطالعه

Work Log:
- داده: هر ۱۷۳۳ بند ساختار شماره‌ای m-f(-b) دارند؛ فصل واقعی = سگمنت دوم (۲: ۱۱ فصل، ۳: ۱۸ فصل، ...) — بدون هیچ ساختگی؛ ترتیب اسکن داده غیرکتابی بود → فصل‌ها عددی سورت شدند
- content-core: mabhasIndex +bands (تعداد واقعی بند هر مبحث از regulations)
- ui.tsx: MabhasCover variant «mini» (78×104، بدون متن) + SnapRail arrows (دو فلش overlay، RTL-aware scrollBy، فقط وقتی count>4)
- study.tsx بازسازی: root = masthead + hero (بدون تسلط سؤالی) + ریل mini ۴تایی با arrows + endcap همه + قفسه «کتاب‌های تخصصی» (placeholder صادقانه) + پیشرفت بندها؛ ریل درسنامه و نقشه راه حذف؛ همه شمارش سؤال/بج بازبینی از مطالعه پاک شد
- regulations («همه»): گرید ۲ستونه کاورهای rail سایز اصلی (۱۶۸×۲۲۴) اسکرول عمودی — دقیقاً طبق spec کاربر
- RegulationReader → «کتاب»: فهرست کتاب inline (فصل‌ها با شماره/عنوان واقعی/تعداد بند + درسنامه به‌عنوان پیوست) + مارکر فصل داخل جریان مطالعه + شیت فهرست گروه‌بندی فصلی + پرش به فصل/بند + حذف دکمه «سؤالات مرتبط» per-band؛ حالت بدون متن: صادقانه + CTA درسنامه (بدون تمرین)
- LessonReader: بدون nav/سؤالات؛ بازگشت → کتاب همان مبحث
- shell: StudyView بدون roadmap/lessons؛ openRoadmap→study root؛ باگ واقعی layout: wrapper قاب (dark) fit-content بود و روی موبایل با محتوای باریک به 288px جمع می‌شد → w-full max-w-full lg:w-auto؛ dashboard: اکشن سریع «نقشه راه» → «کتابخانه فنی»
- QA مرورگر (390×844): rail ۴ آیتم+فلش‌ها، همه‌گرید، کتاب ۱ (فهرست ۱/۲/۱۰ عددی)، پرش فصل ۲ ✓، کتاب ۵ خالی + درسنامه CTA ✓، شیت فهرست مبحث ۳ (۱۸ فصل) ✓، درسنامه→بازگشت→کتاب ✓
- tsc/eslint پاک؛ static export EXIT 0؛ commit 4dd27d5e → Pages success → chunk دارای «فهرست کتاب» روی لایو

Stage Summary:
- مطالعه حالا دقیقاً «کتابخانه فنی» است: مباحث مثل کتاب با فهرست/فصل/بند همگی لینک، خواندن پیوسته یا پرش؛ درسنامه = پیوست آموزشی داخل کتاب مربوط؛ سؤال‌ها فقط در تمرین/آزمون
- قفسه کتاب‌های تخصصی آماده است — منتظر لیست کتاب‌ها و تصاویر از کاربر
---
Task ID: 14
Agent: main
Task: رفع قفل اسکرول + کتاب‌های تخصصی واقعی + تایمر آزمون ۱۴۰۵ + تب فروشگاه

Work Log:
- باگ اسکرول بازتولید و ریشه‌یابی شد: در RegulationReader کانتینر اسکرول داخل زنجیره flex تو در تو بدون min-height:0 بود → clientHeight=scrollHeight=90,680px و عملاً هیچ اسکرولی (کلاسیک min-height:auto flexbox bug)؛ روت مطالعه چون اسکرول مستقیم فرزند بود سالم می‌ماند
- فیکس همه‌جا: min-h-0 روی رپرها و کانتینرهای اسکرول (study reader/error/lesson، BottomSheet، practice empty)، .phone-scroll با min-height:0 + overscroll/触摸 hardening، فریم با .frame-h = 100dvh برای موبایل واقعی؛ QA با iPhone emulation: مبحث ۳ با 219k/237k px محتوا اسکرول دوطرفه ✓، شیت فهرست ✓
- کتاب‌های تخصصی: ۷ کتاب واقعی کاربر در store.ts (SPECIAL_BOOKS) + ۷ کاور AI هم‌خانواده با سوژه درست (زلزله/اخلاق/معلولیت/دیوار بنایی/نشریه ۵۵/جوش/قانون) با gen-books-covers.mjs؛ ریل ۴تایی دوطرفه + پایان‌سوپ «همه» + دیوار سایز اصلی عمودی + نمای جزئیات صادقانه (محتوا به‌زودی) — جایگزین placeholder
- هدف آزمون: ExamCountdown تیک‌هرثانیه (روز/ساعت/دقیقه/ثانیه با اعداد فارسی) + کپشن «زمان باقی مانده تا آزمون نظام مهندسی ۱۴۰۵»؛ تاریخ پیش‌فرض: پنجشنبه ۱۵ آبان ۱۴۰۵ (اعلان رسمی فقط «آبان» است — ثابت DEFAULT_EXAM_1405 قابل ویرایش؛ تاریخ شخصی تنظیمات همچنان override است)؛ باگ stale «مهر ۹۹» هم رفع شد
- فروشگاه: تب جدید قبل تنظیمات (shell)، دسته‌بندی رشته (۷ رشته) × نیاز (طراحی/اجرا/نظارت/محاسبات/پکیج‌ها)، ۱۵۰ محصول واقعی الگوگرفته از bonyadsite.com با لینک رسمی محصول (scrape-bonyad.py → db/shop.json، ۱۵ صفحه دسته)؛ تصاویر hotlink با onError → placeholder محترمانه (سرور بنیاد IP سرور ما را بعد از اسکرپ بلاک کرد؛ از شبکه ایران لود می‌شود)
- QA: tsc/eslint پاک، static export EXIT 0 (با stage کردن public/data مثل CI)، QA مرورگر روی export (روشن+تیره) و لایو
- ۳ کامیت: ed783125 فیکس اسکرول، 6aeca2b3 تایمر، 0b4c7ac6 فروشگاه+کتاب‌ها → Actions 36455557945 success → لایو تأیید شد (تایمر تیک، اسکرول ریدر، دیوار کتاب‌ها، ۱۵۰ کارت فروشگاه، کاورها 200)

Stage Summary:
- اسکرول در همه صفحات آزاد شد (باگ واقعی فلس‌باکس، نه فرض)
- قفسه کتاب‌های تخصصی با لیست واقعی کاربر فعال است — محتوای مطالعه این کتاب‌ها فاز بعد
- تایمر ۱۴۰۵ لایو است؛ روز دقیق آزمون به‌محض اعلان در DEFAULT_EXAM_1405 آپدیت می‌شود
- فروشگاه فاز placeholder است — منتظر جهت کاربر برای تکمیل (پرداخت/سبد/تصاویر واقعی)

---
Task ID: 15
Agent: main
Task: حذف گام «هدف را ثبت کنید» از ورود + یکدست‌سازی تایپوگرافی همه بخش‌ها + تأیید کاورهای کتاب‌های تخصصی

Work Log:
- درخواست کاربر: گام «هدف را ثبت کنید» (جلسه/تاریخ) بعد از «کدام صلاحیت‌ها» و قبل از توکن بیهوده است → کلا حذف
- onboarding.tsx: مسیر ۶ گامی → ۵ گامی (خوش‌آمد/آفلاین/رشته/صلاحیت‌ها/توکن)؛ SegmentedProgress total=4؛ فعال‌سازی step 4؛ state و importهای مرده پاک شد؛ completeOnboarding همچنان targetExam/targetExamDate=null می‌نویسد (سازگاری پروفایل‌های قدیمی)؛ شمارش معکوس داشبورد دست‌نخورده (کاربر: «همون خوبه»)
- تایپوگرافی: audit نشان داد ۱۶ سایز ad-hoc با نیم‌پیکسل (12.5/11.5/10.5/…) در ۱۳۰+ نقطه — ریشه ناهماهنگی؛ نگاشت به گرید صحیح: 8.5→9 · 9.5→10 · 10.5→11 · 11.5→12 · 12.5→13 · 13.5→14 · 14.5→14 · 15.5→16 · 22→20
- قانون گرید سایز (9–16 + 17/20/24/30/38) در کامنت Typography scale در globals.css مستند شد تا آینده دوباره خراب نشود
- کتاب‌های تخصصی: هر ۷ کاور AI هم‌معنا با موضوع (Task 14) روی لایو کنترل شد — ریل mini + دیوار «همه» + نمای جزئیات، همگی 200 و خوانا؛ درخواست «تصویر درست کن» هم‌زمان با ریلیز قبلی ارسال شده بود (crossed-in-flight) — کار انجام‌شده تأیید شد
- QA: مسیر کامل ورود (۳۹۰×۸۴۴، شمارنده‌های ۳/۴ و ۴/۴)، داشبورد/مطالعه/ریل‌ها/دیوار کتاب/جزئیات کتاب/فروشگاه/تنظیمات/تمرین/آزمون در ۳۹۰ و ۳۶۰ پیکسل، روشن+تیره — بدون تداخل متن؛ tsc پاک (۴ ارور خارج از پروژه: skills/examples)، eslint پاک، static export EXIT 0 + QA روی export با base path
- ۲ کامیت جدا: e58b02ef حذف گام ورود، 75c5d744 تایپوگرافی → Actions 36462515810 success → لایو تأیید شد (مسیر ۵ گامی + «۴ / ۴» روی گام توکن)

Stage Summary:
- ورود حالا ۵ مرحله‌ای است؛ گام بیهوده «هدف را ثبت کنید» حذف شد — تایمر داشبورد مرجع واحد آزمون ماند
- سایز متن‌ها در تمام بخش‌ها روی گرید صحیح یکدست شد؛ مستند در globals.css
- کاورهای ۷ کتاب تخصصی لایو و تأییدشده — محتوای مطالعه این کتاب‌ها فاز بعد

---
Task ID: 16
Agent: main
Task: باگ اسکرول اجرای آزمون + ریل دوطرفه تمرین مبحثی + دستور ثابت خروجی APK/iOS

Work Log:
- دستور کاربر: همه کدنویسی با هدف خروجی نهایی APK اندروید و iOS — در README بخش «دستور ثابت پروژه» ثبت شد (مسیر Capacitor، الگوهای لمسی/WebView، آفلاین‌محور، QA لمسی ۳۶۰–۴۳۰px پیش از کامیت)
- ریشه‌یابی باگ اسکرول آزمون: ExamRunner سؤال را در <div flex-1 overflow-hidden> می‌گذاشت که خودش flex container نبود → flex-1 داخلی QuestionRunner بی‌اثر، ارتفاع بی‌کران، overflow-hidden بیرونی گزینه‌های پایینی را می‌بُرد (همان کلاس باگ min-height فلس‌باکس Task 14)؛ فیکس: flex min-h-0 flex-1 flex-col + کامنت محافظ
- audit کل src برای همین الگو: فقط exam.tsx:584 خراب بود (shell:247/253 و practice:348 سالم)
- ریل «تمرین مبحثی»: حذف سقف ۱۲تایی → هر ۲۳ مبحث، SnapRail با arrows (فلش چپ/راست overlay)، پایان‌سوپ «همه» + اکشن هدر → شیت فیلتر با چیپ‌های ۲۳ مبحث و شمارش زنده
- QA: اجرای آزمون رسمی ۹ سؤالی — کانتینر سؤال 433/824 قابل اسکرول، گزینه‌های پایین کاملاً در دسترس؛ آرشیو جلسات (1159/775) و آزمون جامع (fit) تأیید؛ ریل ۲۴ آیتم حرکت واقعی هر دو جهت (0→540→0→540)؛ شیت ۲۳ چیپ
- نکته دیپلوی: تشخیص اولیه «باندل قدیمی» اشتباه بود — فقط ۲ چانک از ۱۰ را grep کرده بودم؛ grep کامل همه چانک‌ها تأیید کرد باندل جدید (endcap + نبود رشته قدیمی flex-1 overflow-hidden) لایو است
- tsc/eslint پاک؛ static export EXIT 0؛ ۳ کامیت جدا: 5cd34afa فیکس اسکرول، 739c3671 ریل تمرین، 72b56d40 دستور APK → Actions success → لایو تأیید شد (اسکرول 419/419، ریل ۲۴ آیتم/۲ فلش/دوطرفه)

Stage Summary:
- اسکرول در تمام نمای‌های آزمون (اجرا/آرشیو/جامع/کارنامه) آزاد است — گزینه‌های سؤال هیچ‌وقت بریده نمی‌شوند
- تمرین مبحثی مثل مطالعه ریل دوطرفه با فلش دارد؛ «همه» فهرست کامل ۲۳ مبحث را باز می‌کند
- هدف بومی‌سازی (APK اندروید + iOS) به‌عنوان دستور ثابت در README ثبت شد — توسعه‌های بعدی با همین قید انجام می‌شود

---
Task ID: 17
Agent: main
Task: تهیه نقشه کامل بخش‌های نرم‌افزار — docs/APP-MAP.md

Work Log:
- درخواست کاربر: «لیست بخش‌های مختلف نرم‌افزار تا بدونم چی به چیست و چه آیتم‌هایی باید جلو برود»
- inventory از خود کد استخراج شد (نه از حافظه): shell.tsx (۶ تب)، هر بخش (onboarding/dashboard/study/practice/exam/shop/settings)، سیستم‌های سراسری (search-overlay، engines، content-core، store، ui/covers، گرید تایپوگرافی) و زیرساخت (Pages + مسیر Capacitor)
- سند مرجع docs/APP-MAP.md ساخته شد: برای هر بخش «چیست / وضعیت / باقی‌مانده» + جدول صف کارها با اولویت پیشنهادی
- صف پیشنهادی: ۱) محتوای ۷ کتاب تخصصی (نیاز ورودی کاربر) ۲) تکمیل فروشگاه (تصاویر پایدار + سبد/پرداخت) ۳) شروع Capacitor bootstrap برای APK ۴) بازخورد داشبورد/تنظیمات ۵) مبحث ۲۴ با آمدن داده

Stage Summary:
- نقشه بخش‌ها به‌عنوان سند مرجع در ریپو ثبت شد؛ مرجع بعدی برای برنامه‌ریزی تسک‌های بعدی

---
Task ID: 18
Agent: main
Task: چارت تصویری نقشه بخش‌های نرم‌افزار (درختی دوطرفه + صف کارها)

Work Log:
- درخواست کاربر بعد از لیست متنی APP-MAP: «بصورت یک چارت شیت — هر بخش به‌اضافه زیرمجموعه‌هایش»؛ با AskUserQuestion قطعی شد: چارت تصویری + کامل با صف کارها + تم تیره دفتر فنی
- skill charts خواند (SKILL + mindmap-css + _rules)؛ ساختار Style B (دوطرفه) با ۹ شاخه: ۱-۴ راست (ورود/داشبورد/مطالعه/تمرین)، ۵-۹ چپ (آزمون/فروشگاه/تنظیمات/سیستم‌ها/زیرساخت) + نوار «صف کارها» ۵ اولویتی + لجند وضعیت
- تم تیره برند: پس‌زمینه radial #0e211a→#06090d، ریشه گرادیان سبز #0a3d2b→#0e7a52، بوردر hue اختصاصی هر شاخه، فونت Vazirmatn لوکال، RTL
- باگ رندر: خطوط ریشه↔شاخه از روی کارت‌ها عبور می‌کرد — ترتیب DOM سمت‌ها با منطق dir کانکتور جابه‌جا بود؛ فیکس یک‌خطی flex-direction: row-reverse روی .lr-tree (خواندن RTL از راست) — خطوط فقط در فاصله بین گره‌ها
- رندر Playwright (device_scale_factor=2 → 4020×2666، ۸۵۰KB، ۷۳ خط اتصال)؛ QA برش رزولوشن‌بالا: متن فارسی Vazirmatn تمیز
- خروجی: download/نقشه-بخش‌های-مهندسیار-V2.png + نسخه آرشیو design-refs/qa-app-map-chart.png؛ اسکریپت‌ها scripts/app-map-chart.html + render-app-map.py (قابل ویرایش برای به‌روزرسانی‌های بعدی)
- نکته: push هنوز با توکن منقضی گیت‌هاب متوقف است (از Task 17) — کامیت محلی

Stage Summary:
- نقشه نرم‌افزار به‌صورت چارت تصویری برند-همراه تحویل شد؛ اسکریپت رندر نگه‌داری می‌شود تا با هر تغییر ساختار، چارت به‌روز رندر شود

---
Task ID: 18-b
Agent: main
Task: لینک پریویو برای چارت — نمایشگر داخل اپ

Work Log:
- کاربر لینک دانلود می‌خواست؛ کارت دانلود IM به دستش نرسید و «تو پریویو بذار» شد
- چارت به public/app-map-chart.png کپی شد (سرور Next.js روی :3000 لایو آن را سرو می‌کند — 200) + صفحه نمایشگر public/chart.html (RTL تیره، دکمه دانلود با نام فارسی، نمایش تمام‌صفحه، مسیر نسبی → با دیپلوی بعدی روی Pages هم همین مسیر لایو می‌شود)
- QA: curl سه مسیر 200 + اسکرین‌شات Playwright صفحه نمایشگر (فونت/چارت/دکمه‌ها ✓)
- لینک پریویو: https://preview-ws-6aeaa1e9-de96-439f-811a-eee75afd442b.space-z.ai/chart.html

Stage Summary:
- چارت از پریویو قابل دیدن و دانلود است؛ با دیپلوی بعدی گیت‌هاب لینک دائمی Pages هم فعال می‌شود (منتظر توکن)

---
Task ID: 19
Agent: main
Task: چارت داخل اپ — مسیر /app-map + ورودی تنظیمات (رفع 404 لینک‌ها)

Work Log:
- کاربر: «لینک‌هایی که دادی 404 page not found میده» — ریشه‌یابی: هاست پریویو قبلی (preview-ws-6aeaa1e9-…) متعلق به سشن بازیافتی است و 404 می‌دهد (curl تأیید شد)؛ هیچ لینک متنی در چت بین سشن‌ها دوام ندارد
- راه‌حل ساختاری: چارت «داخل اپ» زندگی شد — مسیر /app-map (src/app/app-map/page.tsx): هدر بازگشت + دکمه دانلود (a download با نام فارسی)، نمایشگر با زوم دکمه‌ای ۱۰۰–۴۰۰٪ (قرص شناور شیشه‌ای) + پن اسکرولی، نوار «نسخهٔ تعاملی چارت (HTML)» → /chart.html
- ورودی از داخل اپ: تنظیمات ← بخش «درباره» ← ردیف «نقشهٔ بخش‌های نرم‌افزار» (DenseRow + آیکن Network، tone primary) → router.push(/app-map)
- QA با Playwright موبایل 390×844: مسیر مستقیم ✓ · زوم ۲۰۰٪ خوانا ✓ · download attr ✓ · تصویر 4020×2666 کامل ✓ · ورودی تنظیمات → ناوبری ✓ · صفر خطای JS
- نکته QA: نشانگر dev-overlay نکست (گوشه چپ) روی تب تنظیمات RTL پوینتر می‌دزدد — در اسکریپت QA حذف nextjs-portal (فقط مربوط به dev، در بیلد نیست)
- مسیرهای PNG/HTML با NEXT_PUBLIC_BASE_PATH ساخته شدند تا روی Pages زیرمسیر دار هم درست کار کند

Stage Summary:
- چارت دیگر به لینک بیرونی وابسته نیست: پریویو → تب تنظیمات → «نقشهٔ بخش‌های نرم‌افزار» → نمایشگر + دانلود؛ با دیپلوی بعدی Pages، مسیر /app-map آنجا هم دائمی لایو می‌شود

---
Task ID: 20
Agent: main
Task: دریافت بریف جامع UI/UX (۲۲ صفحه A–H) + تحلیل شکاف کامل با کد فعلی

Work Log:
- کاربر سند مرجع پروژه را آپلود کرد («اینو ببین») — pdftotext کامل ۲۲ صفحه استخراج شد
- ممیزی کد در برابر تک‌تک دلیوری‌ها: پرسش‌ها citation کامل دارند (band 100%، صفحه 55/2191)، فیلترشیت تمرین کامل، tnum/safe-area/Lucide/بج ویرایش موجود
- ۱۴ شکاف شناسایی شد — ۳ Critical در محیط آزمون: مرور نهایی+تایید دومرحله‌ای، ذخیره لحظه‌ای+بازیابی ناتمام، ایزوله‌سازی ناوبری
- ۴ انحراف مصوب مستند شد: پالت سبز دفتر فنی، خواننده بند-محور بجای PDF، ۶ تب، رزرو وضعیت‌های سینک برای فاز بک‌اند
- خروجی: docs/UIUX-BRIEF-GAP.md — جدول تطبیق + شکاف‌ها + صف اجرایی ادغام‌شده ۷ آیتمی (Task 21 سخت‌سازی آزمون اول است)

Stage Summary:
- بریف و کد یکپارچه شدند؛ مسیر ادامه بدون حدس: Task 21 → 22 → 23 → 24 → فروشگاه → APK

---
Task ID: 21
Agent: main
Task: تزریق متن کامل ۱۶ مبحث گمشده مقررات ملی (۴–۱۱، ۱۳، ۱۴، ۱۶–۱۸، ۲۰، ۲۱، ۲۳) از فایل‌های docx کاربر

Work Log:
- پایپ‌لاین scripts/mabhas_extract.py: استخراج پاراگراف از word/document.xml → نرمال‌سازی (ي→ی، ك→ک، حذف نویز کنترلی) → تشخیص بند با گارد (شروع کد = شماره مبحث، ≤۵ سطح، شروع متن با حرف فارسی) → تشخیص «فصل N»
- پارس «برگ N فایل» به‌عنوان شماره صفحه واقعی کتاب؛ حذف صفحات جلد/شناسنامه قبل از اولین فصل/بند (اسکن‌های خراب E و ۱۳/۱۴)
- حذف تکرار «فهرست مطالب»: هر گروه هم‌کد، نسخه دارای متن بدنه نگه داشته شد؛ عنوان‌های بلند از شماره صفحه چسبیده پاک شدند
- پاس لنگر: کدهای ادغام‌شده OCR (مثل ۹-۸۲۲ از ۹-۸-۲-۲) به نزدیک‌ترین فصل واقعی (≤۲۴) با کد سنتز «m-ch-0N» سنجاق شدند
- ۷ مبحث مرجع قبلی (۱،۲،۳،۱۲،۱۵،۱۹،۲۲ = ۱۷۳۳ بند ستون ارجاع ۲۱۹۱ سؤال) دست‌نخورده ماند؛ ids از ۱۷۳۴ ادامه یافت
- نتیجه: ۷۷۹۳ بند جدید — کل ۹۵۲۶ بند در ۲۳ مبحث (پوشش کامل)؛ stats.regulationBandTexts به‌روز شد؛ یکتایی ids با assert

Stage Summary:
- «متن کامل» هر ۲۳ مبحث حالا در اپ است؛ ریدر کتاب (فهرست/فصل/بند/پرش/جستجو/علامت مطالعه) بدون تغییر کد، داده جدید را سرو می‌کند

---
Task ID: 22
Agent: main
Task: محتوای مطالعاتی کتاب‌های تخصصی — E1/E2/E3 + دو کتاب جدید قفسه

Work Log:
- scripts/special_books_extract.py با همان پایپ‌لاین OCR (کد بند «فصل-بند» بدون پیشوند) → db/special-books.json: E1 راهنمای محاسبات (۱۱۴ بند)، E2 دیوارهای بنایی محوطه (۵۱ بند → همان کتاب masonry-wall قفسه)، E3 میراگرها و جداگرها (۱۳۰ بند)
- دو کتاب جدید به SPECIAL_BOOKS: structural-calc-guide + damper-guide با کاورهای هم‌خانواده (book-08/09.webp تولیدشده با gen-books-covers-e.mjs)
- SpecialBookReader بازنویسی شد: وقتی محتوا موجود است ریدر کامل (فهرست فصل‌ها + بندها + علامت مطالعه + جستجو + شیت فهرست)؛ بدون محتوا همان EmptyState صادق قبلی
- API: مسیر /api/mhy/special-book (سرور) + fetch در حالت استاتیک؛ ورک‌فلو دیپلوی برای استیج db/special-books.json آپدیت شد

Stage Summary:
- قفسه تخصصی از ۷ به ۹ کتاب رسید و سه کتاب E واقعاً خواندنی شد؛ الگوی bookId→chapters→clauses سند معماری محقق شد

---
Task ID: 23
Agent: main
Task: سخت‌سازی محیط آزمون (شکاف‌های Critical ۱+۲+۳ بریف UI/UX)

Work Log:
- ذخیره لحظه‌ای: examDraft (persisted، migration v1→v2) — هر انتخاب/نشان/پرش بلافاصله در Zustand ذخیره می‌شود
- بازیابی: بنر «آزمون ناتمام شناسایی شد» در ریشه آزمون با آمار و زمان باقی‌مانده → «ادامه آزمون» (بازگشت به سؤال، انتخاب‌ها و تایمر همان جلسه) / «کنار گذاشتن»
- مرور نهایی: BottomSheet با آمار (پاسخ‌داده/بی‌پاسخ/نشان‌دار) + شبکه وضعیت سؤالات با پرش → دکمه «ادامه و ثبت نهایی»
- تایید دومرحله‌ای: Modal شفاف («۳ بی‌پاسخ و ۲ نشان‌دار…»؛ دکمه قرمز فقط وقتی بی‌پاسخ هست)
- ایزوله‌سازی: useExamRuntime (غیر-persisted) → ناوبری پایین مخفی + نوار هشدار ۳px بالای فریم حین آزمون
- تایمر رنگی ۱۵/۵: عادی → کهربایی ≤۱۵ دقیقه → قرمز pulse ≤۵ دقیقه؛ ثبت خودکار کارنامه در صفر شدن زمان (guard ضد دوباره‌ثبتی)
- تایید خروج: X حین آزمون زمان‌دار → مودال «تایمر ادامه دارد، پاسخ‌ها ذخیره می‌ماند»؛ «پایان و تحویل» رانر هم به مرور نهایی وصل شد (قبلاً کور بود)
- اصلاح lint: انتقال افکت ثبت خودکار به بالای early-returnها (قاعده hooks)

Stage Summary:
- محیط آزمون حالا طبق سند: ایزوله، مقاوم به قطع‌شدن، با مرور نهایی دومرحله‌ای و ثبت خودکار پایان زمان

---
Task ID: 24
Agent: main
Task: تحلیل عملکرد به سطح سند (شکاف‌های ۴+۵+۶)

Work Log:
- PASS_MARK=50: کارنامه با «مرز قبولی ٪۵۰» + بج فاصله تا مرز (بالای/پایین)؛ رنگ دایره و عناوین بر اساس ۵۰
- برچسب وضعیت مباحث در تحلیل مبحثی: <۴۰ ضعیف (قرمز)، ۴۰–۵۵ مرزی (کهربایی)، >۵۵ قوی (سبز)
- دکمه «تمرین این مبحث» در «نیاز به مرور» → pendingPracticeMabhas در استور → shell به تب تمرین با پیش‌فرض مبحث می‌پرد
- روند آزمون‌ها در تاریخچه: TrendChart با خط حدنصاب مسی + برچسب «بالای/پایین مرز قبولی» هر ردیف
- سؤالات دام‌دار: wrongCounts در استور (هر پاسخ نادرست شمرده می‌شود، migration v2) → ویجت داشبورد «بیش از یک‌بار نادرست»

Stage Summary:
- کارنامه و تاریخچه حالا معیار واقعی قبولی را نشان می‌دهند و ضعف‌ها مستقیم به تمرین هدفمند وصل‌اند

---
Task ID: 25
Agent: main
Task: پرش ارجاع → کتابخانه + ردیف «اخیراً مشاهده‌شده» (شکاف‌های ۷+۸)

Work Log:
- کارت منبع رانر: دکمه «مشاهده بند در کتابخانه فنی ←» → pendingBandJump در استور → shell: تب مطالعه + ریدر مبحث با jumpBand
- RegulationReader: پس از بارگیری داده، بند کدِ مقصد پیدا و با scrollIntoView نرم + فلش ۲.۴ ثانیه‌ای (پس‌زمینه primary-soft + رینگ) نمایش داده می‌شود
- ردیف «اخیراً مشاهده‌شده»: recentStudies (حداکثر ۸، یکتا به‌ازای مبحث+نوع) در setLastStudy → ریل مینی‌کاور زیر ریل مباحث در ریشه کتابخانه
- اصلاح: نوع StudyView در shell هم jumpBand گرفت (خطای TS رفع و amend شد)

Stage Summary:
- حلقه سؤال→بند قانونی یک‌ضربه‌ای شد؛ همان موتور برای پرش‌های آینده (درسنامه/جستجو) قابل استفاده است

---
Task ID: 26
Agent: main
Task: تم ۳حالته + bidi-isolate + نسخه/آفلاین + پایداری حافظه (شکاف‌های ۹+۱۰+۱۱+۱۴ و بخش G)

Work Log:
- تم: "light"|"dark"|"system" در استور؛ resolve با matchMedia + listener زنده در shell؛ سگمنت‌کنترل ۳گزینه‌ای در تنظیمات (جای Toggle)؛ props مرده onToggleDark حذف شد
- BidiText در ui.tsx: Runs لاتین/اعداد اعشاری با unicode-bidi:isolate — روی متن سؤال، گزینه‌ها و متن بندها اعمال شد (شکاف ۱۱)
- تنظیمات/درباره: ردیف «نسخه برنامه» (V2.1.0 · Build ۱۴۰۴.۱۱) + «محتوای آفلاین» + نسخه محتوا به‌روز (۲۳ مبحث + ۳ کتاب)
- navigator.storage.persist() در mount (پایداری Zustand در APK)
- تایپوی واقعی فوتر BottomSheet بررسی شد — سالم بود (مورد قبلی خطای نمایش sed بود)
- lint کامل mhy سبز شد (خطای hooks افکت ثبت خودکار و setState همگام پرش‌ها)

Stage Summary:
- تم هم‌گام با سیستم، متن دوزبانه بی‌شکستگی، شناسنامه نسخه و پایداری حافظه — چهار شکاف بریف بسته شد

---
Task ID: 27
Agent: main
Task: بیلد نهایی + QA مرورگر ۱۱ مرحله‌ای

Work Log:
- بیلد سرور (standalone): سبز با مسیر جدید /api/mhy/special-book؛ بیلد استاتیک (STATIC_EXPORT=1، stash API مثل CI): سبز؛ data استیج‌شده ۱۴MB (نکته: GitHub Pages gzip خودکار)
- scripts/qa-final.py با Playwright موبایل 390×844: ۱۱ سناریو — ریدر مبحث ۹ (فهرست ۲۴ فصل/۱۴۹۲ بند)، ریدر E2، ایزوله‌سازی ناوبری حین آزمون، شیت مرور نهایی، تایید دومرحله‌ای، ثبت نهایی تا کارنامه با مرز ۵۰٪، پاک شدن پیش‌نویس، بنر ناتمام، ادامه آزمون، کنار گذاشتن، سگمنت تم ۳حالته — همه ✅ با صفر خطای JS
- درس QA: عنوان زیر کاورِ ریل قابل کلیک نیست (هدف لمس خود کاور است) — سلکتورها به aria-label کاور اصلاح شد
- اسکرین‌شات‌ها: design-refs/qa-final-*.png (۸ تصویر)

Stage Summary:
- نسخه نهایی روی هر دو مد بیلد سبز است و تمام فلوی حساس، رفتار سند را تأیید می‌کند

---
Task ID: 28
Agent: main
Task: بخش مباحث — به‌ترتیب‌سازی و فهرست‌گذاری کامل («به ترتیب . فهرست گذاری کن - مطالب رو دقیق و درست همشو جایگذاری کن»)

Work Log:
- ممیزی db/regulations.json: هر ۲۳ مبحث بندهای خارج از ترتیب کتاب داشتند (مبحث ۴: ۴۶۸/۶۱۴ جابه‌جا؛ شروع با 4-2-6 به‌جای 4-1) — ریشه: ترتیب OCR/استخراج، نه ترتیب کتاب
- scripts/fix_regulations_order.py: مرتب‌سازی سلسله‌مراتبی شماره بند (4-1 < 4-1-1 < 4-1-2، عددی به‌ازای هر مؤلفه، والد قبل از فرزند) + حذف ۳ ردیف تکراری OCR + پاک‌سازی ۱۲۷ عنوان دارای شماره صفحه چسبیده («کلیات ۱۳۸» → «کلیات») + کلیدهای عددی ۱..۲۳؛ بکاپ: db/regulations.pre-order-fix.json
- buildChapters (study.tsx): عنوان فصل از بند سرفصلِ همان فصل (پس از مرتب‌سازی، اولین نامزد) + گارد plausibleChapterTitle — قطعات جملهٔ OCR (مثل «این مهس ,باشن:») به‌عنوان عنوان فصل رد می‌شوند و فهرست صادقانه فقط «فصل N» نشان می‌دهد؛ cleanChapterTitle ارقام انتهایی را هم می‌زداید
- MABHAS_TITLES[1] «تعاریف» → «کلیات مباحث مقررات ملی ساختمان» (مطابق خود کتاب، بند 1-1)
- دو باگ بصری هم‌زمان: شیت «فهرست کتاب» شیشه‌ای بود و متن صفحه از پشتش می‌گذشت (سه شیت: فهرست، درسنامه، Sheet مشترک ui) → پس‌زمینهٔ مات با همان تینت (linear-gradient(var(--card),var(--card)) + var(--background))؛ کاور banner هر دو کاور ۹۲→۱۱۶px (عنوان دوخطی بریده می‌شد)
- QA اسکرین‌شات playwright: ریدر مبحث ۱/۴/۱۷ — فهرست فصل‌ها مرتب (۴: فصل ۱ کلیات … فصل ۹؛ ۱۷: فصل ۱..۱۷؛ ۱: فصل ۱،۲،۱۰)، شیت فهرست مات و خوانا، کاور بدون بریدگی، صفر خطای JS؛ tsc: بدون خطای جدید

Stage Summary:
- متن هر ۲۳ مبحث حالا دقیقاً به ترتیب کتاب چاپی جریان دارد، فهرستِ هر کتاب از سرفصل‌های واقعی خودش ساخته می‌شود و هر ۹۵۲۳ بند سر جای درست خود نشسته است

---
Task ID: 29
Agent: main
Task: رفع «صفحهٔ شروع بارگذاری نمی‌شود» — retry خودکار bootstrap در onboarding

Work Log:
- گزارش کاربر: بخش انتخاب رشته و صلاحیت در صفحهٔ شروع بارگذاری نمی‌شود؛ QA لوکال: صفحه سالم بود (۱۳ حباب، صفر خطای JS، پس‌زمینهٔ عکس لود) → ریشه: شکست لحظه‌ای api.bootstrap() (ری‌استارت سندباکس بین پیام‌ها → سرور چند ثانیه در دسترس نبود) → shell قبلی فقط یک‌بار fetch می‌کرد و catch آن bootstrap را null می‌گذاشت — onboarding تا ابد «در حال بارگذاری رشته‌ها…» نشان می‌داد بدون هیچ راه بازیابی
- فیکس سه‌لایه: shell.tsx چرخهٔ retry با بک‌آف (تأخیر ۲s→۶s، تا ۸ تلاش خودکار) + رفرنس manualBootRef (تلاش دستی فوری بدون تأخیر)؛ onboarding.tsx بعد از اولین خطا کارت صادقانه «بارگذاری فهرست رشته‌ها ناموفق بود» + دکمهٔ «تلاش دوباره» + دکمهٔ ارسال تا نبود داده disabled؛ api.ts تایم‌اوت ۹ ثانیه (AbortController) — fetch معلق هرگز چرخهٔ retry را بلوکه نمی‌کند
- QA سناریوی واقعی (scripts/qa_onb_retry.py): route.abort روی bootstrap → کارت خطا + دکمهٔ تلاش دوباره ظاهر شد؛ کلیک دکمه → ۱۳ حباب بدون reload رندر شد؛ فلوی کامل: ۲ صلاحیت (اجرا+محاسبات) چندانتخابی + نام → profile ذخیره شد (CIVIL-EXECUTION + CIVIL-DESIGN)؛ صفر خطای JS
- تلاش push: ls-remote سبز (توکن خواندن) ولی push «Invalid username or token» — توکن نوشتن همچنان منقضی؛ merge تک‌کامیت ریموت (worklog Task 16 که در HEAD هم بود) انجام شد تا درگاه push باز بماند
- build استاتیک CI-مانند (STATIC_EXPORT=1 + BASE_PATH): سبز؛ خروجی شامل ۲۱ عکس رشته (کارت/sq/bg) + ۳ data JSON + فونت‌ها

Stage Summary:
- صفحهٔ شروع در برابر قطعی لحظه‌ای شبکه/ری‌استارت سرور مقاوم است: خطای صادقانه + بازیابی خودکار + دکمهٔ دستی؛ سناریوی شکست کاربر در QA بازتولید و بسته شد

---
Task ID: 30
Agent: main
Task: بازسازی داشبورد دقیقاً مطابق اسکچ دستی کاربر (Untitled-1.jpg)

Work Log:
- کاربر: «چیدمان اصلی صفحه داشبورد هم به این صورت باشه . چیدمان قالب ها و محتوا» + اسکچ: هدر دوکادر (نام/تاریخ روز) → جملات انگیزشی → دو کارت (شمارش آزمون + اخبار) → فعالیت هفته → سه دکمهٔ ادامه → پیشرفت صلاحیت‌ها
- dashboard.tsx بازنویسی شد با همان ترتیب اسکچ: ① هدر دوکادر (کارت نام: آواتار رشته + نام + عنوان رشته / کارت تاریخ: تاریخ شمسی Intl fa-IR + سال تحصیلی) ② نوار جملهٔ روز (۱۰ جملهٔ محلی، چرخش روزانه + دکمهٔ جمله بعدی) ③ grid دو کارت: شمارش‌معکوس زندهٔ ثانیه‌ای تا آزمون هدف (targetExamDate یا DEFAULT_EXAM_1405، کلیک → تنظیمات) + کارت اخبار (فقط واقعی: سؤال رسمی/بند/مبحث از bootstrap + یادداشت صادقانهٔ اطلاع‌رسانی آینده) ④ فعالیت هفته: نمودار ستونی ۷روزه از answer timestamps + لیبل روز شمسی + استریک ⑤ سه دکمهٔ ادامه: مطالعه (lastStudy/مبحث ۹، گرادیان) / تمرین (آخرین مبحثِ واقعاً تمرین‌شده از answers) / آزمون (ناتمام → tint هشدار + نقطهٔ چشمک) ⑥ پیشرفت صلاحیت‌ها (دقت + پوشش واقعی)
- حذف شد: HERO رینگ، quick actions سه‌تایی، ۳ کارت اسپارک، WeekStrip مجزا، روند عملکرد (TrendChart) — اطلاعات مفیدشان در بلوک‌های اسکچ ادغام شد؛ برنامهٔ امروز/در حال خواندن/دام‌دار/قوی‌ضعیف بعد از بلوک‌های اسکچ حفظ شدند
- QA (scripts/qa_dashboard_sketch.py): هر ۱۰ بلوک اسکچ present، جمله بعدی تغییر می‌کند، تایمر تیک می‌خورد، ۷ ستون، ادامه تمرین → تب تمرین؛ صفر خطای JS؛ tsc سبز

Stage Summary:
- داشبورد از نظر ترتیب و قالب، کپی وفادار اسکچ کاربر است با پوستهٔ شیشه‌ای تأییدشده؛ فروشگاه در ناوبری پایین اسکچ نیست ولی دست‌نخورده ماند (تصمیم کاربر)

═══════════════════════════════════════════════════════

Task ID: 31
Agent: main
Task: V3 — حذف فروشگاه، حذف «در حال خواندن»، تاریخ شمسی آزمون، رفع باگ صفحهٔ شروع و کل اپ

Work Log:
- کاربر: «بخش فروشگاه رو کلا حذف کن . در صفحه داشبورد بخش درحال خواندن و رو حذف کن . برای قسمت چند روز مانده تا ازمون قابلیت تنظیم تاریخ بزار . تاریخ شمسی . صفحه شروع قبل اینکه وارد بشیم هنوز درست کار نمیکنه و قسمت انتخاب رشته و صلاحیت باز نمیشه که انتخاب کنم . رفع باگ کن کل نرم افزار رو . و نسخه V3 رو بهم بده»
- ① حذف کامل فروشگاه: shop.tsx و db/shop.json حذف، تب «فروشگاه» از TABS و Tab type، nav type در dashboard/study، ردیف فروشگاه از APP-MAP — ناوبری حالا ۵ تب است
- ② حذف «در حال خواندن» از داشبورد: بلوک MabhasCover + SectionHeader + mabhasMeta پاک شد؛ ادامهٔ مطالعه از دکمهٔ سه‌گانه سر جایش است
- ③ تاریخ شمسی آزمون: src/lib/mhy/jalali.ts (پورت کامل jalaali-js با مقایسهٔ فراگیر ۷۰هزار+ نقطه با مرجع — صفر اختلاف) + exam-date-sheet.tsx (JalaliDatePicker سه‌selectه + JalaliDatePreview + شیت کامل با گزینهٔ «آزمون رسمی ۱۴۰۵ پیش‌فرض») — کارت شمارش معکوس داشبورد کلیک → شیت شمسی؛ settings هم input میلادی‌اش با همین picker جایگزین شد؛ card عنوان تاریخ شمسی هدف را نشان می‌دهد
- ④ باگ صفحهٔ شروع (تشخیص نهایی): در مرورگر تمیز، صفحهٔ مستقر کار می‌کند؛ مشکل کاربر = شبکهٔ ضعیف/محدود ایران به GitHub Pages + content.json حجیم و تایم‌اوت ۹s → bootstrap می‌شکست و حباب‌های رشته باز نمی‌شد. فیکس دومرحله‌ای: public/data/disciplines.json (~۷KB، تولید از db/content.json با scripts/gen_disciplines_json.py — واقعی، بدون هاردکد) با تایم‌اوت ۱۲s → رشته/صلاحیت فوری رندر می‌شود؛ content.json در پس‌زمینه با تایم‌اوت 60s ادامه و bootstrap به نسخهٔ کامل ارتقا می‌یابد (api.bootstrapFast + مرحلهٔ ۲ در shell)
- ⑤ رفع باگ سراسری: فونت‌های وزیرمتن روی Pages 404 بودند (url("/fonts/…") بدون BASE_PATH) → next/font/local با variable --font-vazir + globals.css --font-sans از متغیر استفاده می‌کند؛ null-target draft در settings شمسی شد؛ آیکون کارت شمارش ← CalendarCog
- ⑥ V3: package.json 3.0.0، APP_VERSION «V3.0.0 · Build ۱۴۰۴.۱۲»، عنوان/متا layout، پنل دسکتاپ shell، statusbar، متن about تنظیمات، APP-MAP
- ⑦ زیرساخت CI: workflow step «Stage real content» حالا disciplines.json را هم regenerate می‌کند

Stage Summary:
- چهار درخواست صریح کاربر همه اجرا شد + دو باگ واقعی تولید (فونت 404) و ریشهٔ باگ گزارشی کاربر (شبکهٔ ضعیف + تایم‌اوت) رفع شد؛ نسخهٔ اپ رسمی V3.0.0
- QA نهایی: qa_v3.py (dev، همه سبز) + qa_v3_static.py (بیلد CI-مانند، ۱۳/۱۳ سبز) + qa_v3_live.py (سایت لایو Pages، ۹/۹ سبز) — صفر خطای کنسول، صفر 404
- طی QA دو باگ واقعی دیگر کشف و رفع شد: ① jalaliToEpoch روز ۱..۹ را بدون صفر می‌گذاشت → Date.parse NaN → کرش شیت (۱۴۰۵/۸/۱۵ → -100721) ② فرمول شمارش معکوس معکوس بود (remaining = now − target): هدف آینده همیشه ۰ و هدف گذشته زمان سپری‌شده را «مانده» نشان می‌داد؛ حالا target − now + پیام صادقانهٔ «برگزار شده» برای تاریخ گذشته

═══════════════════════════════════════════════════════

Task ID: 32
Agent: main
Task: ریشه‌ای‌کردن فیکس صفحهٔ شروع — bootstrap باندل‌شده با صفر درخواست شبکه (V3.0.1)

Work Log:
- کاربر دوباره گزارش داد «انتخاب رشته هنوز خرابه» + اسکرین‌شات اسپینر «در حال بارگذاری رشته‌ها…»
- عیب‌یابی لایو با Playwright (qa_live_diag.py): در مرورگر تمیز سندباکس، سایت لایو V3 در ~۲s حباب‌ها را رندر می‌کند (حتی disciplines.json روی Pages رزول است) → عامل خرابی کاربر = شبکهٔ ضعیف/محدود ایران به Pages؛ فاز ۱ قبلی هنوز یک fetch شبکه‌ای بود (تایم‌اوت ۱۲s) و بعد fallback به content.json ۳.۹MB با تایم‌اوت ۶۰s → اسپینر طولانی
- کشف باگ واقعی دیگر: فاز ۲ (bootstrap کامل) هر بار باز شدن اپ در static، content.json ۳.۹MB + regulations.json ۹MB (مجموع ~۱۳MB) را بیهوده دانلود می‌کرد چون خروجی getBootstrap دقیقاً همان ۶ فیلد سبک است — روی شبکهٔ ضعیف پهنای باند را می‌بلعید و همه‌چیز (عکس‌های پس‌زمینه و…) را قفل می‌کرد؛ pool سؤال‌ها هم قبل از onboarding شروع می‌شد
- فیکس ریشه‌ای: scripts/gen_boot_static.py → src/lib/mhy/boot-static.ts (اسنپ‌شات واقعی §9.2، باندل‌شده ~۹KB)؛ api.bootstrapFast در static دیگر هیچ fetchی ندارد؛ فاز ۲ حذف شد (سنگین‌ها lazy فقط برای قابلیت واقعی: تمرین/آزمون/مقررات)؛ pool فقط بعد از onboarded و با صلاحیت واقعی شروع می‌شود
- gen_disciplines_json.py کامل شد: mabhasIndex حالا bands واقعی از db/regulations.json دارد + slice(40) topics + mabhasWithRegulation واقعی (قبلاً خالی بود) → اسنپ‌شات حالا ۱:۱ با getBootstrap است
- workflow: gen_boot_static.py بعد از gen_disciplines_json.py در CI اجرا می‌شود (همیشه sync با db)

Stage Summary:
- QA: qa_onb_offline.py روی بیلد static — با بلاک کامل **/data/** (شبیه‌سازی قطع کامل داده) صفحهٔ شروع در ۰.۵s با هر ۷ رشته باز می‌شود، صلاحیت باز می‌شود، submit به داشبورد می‌رسد؛ onboarding صفر درخواست /data/؛ فروشگاه/در-حال-خواندن غایب؛ qa_v3.py روی dev همه سبز (۱۹/۱۹)؛ tsc پاک
- بومپ V3.0.1 (فیکس) — نسخهٔ برندینگ V3 حفظ شد

═══════════════════════════════════════════════════════

Task ID: 33
Agent: main
Task: onboarding داخل خود HTML اولیه + کارت «راهنمای مسیر — به زودی» (V3.0.2)

Work Log:
- کاربر: «روی گیت هاب درستش کن . هنوزم نمیاد قسمت onboarding بخش انتخاب رشته و صلاحیت . باگش چیه؟» + تغییر «برنامهٔ امروز آماده است» به «راهنمای مسیر» با متن «به زودی ...»
- ریشهٔ باگ برای کاربر: مجموع JS صفحات ~1.2MB است (بزرگ‌ترین chunk 340KB)؛ تا دانلود/هیدریت کامل نشود، کاربر فقط HTML prerender را می‌بیند که در آن فقط اسپینر «در حال بارگذاری رشته‌ها…» بود (اسکرین‌شات کاربر دقیقاً همین بود) — روی شبکهٔ ضعیف ایران یعنی دقیقه‌ها قفل
- فیکس: api.instantBootstrap (اسنپ‌شات باندل‌شده) → useState اولیهٔ shell → حباب‌های ۷ رشته + صلاحیت‌ها + دکمهٔ فعال همگی داخل HTML prerender؛ اسپینر از prerender حذف شد («در حال بارگذاری» = 0 occurrence در index.html بیلد)
- داشبورد: section «برنامهٔ امروز آماده است» (Flame + شروع کن + plan.items) کامل حذف و به کارت «راهنمای مسیر / به زودی ...» (MapIcon) تبدیل شد؛ plan/todayQs/doneToday/answeredCount و ایمپورت todayPlan پاک شد
- باگ جانبی که قبل از استقرار گرفته شد: ایمپورت Map از lucide کلاس سراسری Map را سایه می‌انداخت (new Map خراب می‌شد — tsc دو خطا در dashboard) → Map as MapIcon
- نکتهٔ ابزار: نمایش bidi ترمینال خط useMemo را «خراب» نشان می‌داد؛ با چک char-by-char سالم بودن خط تأیید شد (tsc فقط خطاهای examples/skills دارد)

Stage Summary:
- QA: qa_onb_offline.py روی بیلد static — ALL PASS (بلاک کامل /data/* → حباب‌ها ۰.۵s، submit → داشبورد، راهنمای مسیر + به زودی present، برنامهٔ امروز absent)؛ qa_v3.py روی dev — ALL PASS (assertion قدیمی V3.0.0 به prefix V3.0. عمومی شد)؛ prerender: عمران/نظارت present، اسپینر absent
- بامپ V3.0.2

═══════════════════════════════════════════════════════

Task ID: 34
Agent: main
Task: داشبورد V3.1 — هویت مهندس + تاریخ + شمارش روزی + اخبار inbr.ir + شیت فعالیت هفته/ماه (V3.1.0)

Work Log:
- onboarding: شفافیت پنل‌ها بیشتر شد (درخواست کاربر) — کارت 0.92→0.56، کارت تخت 0.72→0.42، اینپوت 0.72→0.46، اورلی روشن 0.78/0.88/0.95→0.55/0.72/0.88 و تیره 0.72/0.86/0.94→0.50/0.68/0.86؛ عکس پس‌زمینه پشت شیشه دیده می‌شود
- هدر داشبورد: نام → «مهندس {نام واردشده}»؛ زیرعنوان → «رشته · صلاحیت» (activeCompetency یا اولین صلاحیت، از competencyOfCode)
- کارت تاریخ: عبارت «تاریخ روز» و «سال تحصیلی ۱۴۰۵» حذف؛ فقط تاریخ روز جاری (سال اضافه شد به dateLabel)
- کارت شمارش معکوس: تایمر ثانیه‌ای (hh:mm:ss) حذف؛ فقط «N روز» با daysUntil؛ کتیشن «برای تنظیم تاریخ بزنید» + CalendarCog؛ کلیک کارت همچنان ExamDateSheet باز می‌کند
- اخبار: کارت «آخرین اخبار نظام مهندسی» از data/news.json (اسکرپ inbr.ir) با کش localStorage آفلاین؛ fallback به بولت‌های بانک وقتی خبر نیست؛ پانوشت per-src («منبع: inbr.ir» یا «اخبار حوزهٔ نظام مهندسی — {خبرگزاری}»)
- scripts/gen_news.py: اسکرپر ۴راهبردی (RSS خود سایت → صفحهٔ اصلی → Google News site:inbr.ir با فیلتر Untitled → Bing News «سازمان نظام مهندسی» با استخراج لینک واقعی url=)؛ هرگز fail نمی‌شود؛ seed = ۱۰ خبر واقعی ۱..۱۲ روزه از خبرگزاری‌ها (inbr.ir از IP سندباکس 403 می‌دهد — Actions متفاوت است)
- .github/workflows/update-news.yml: کرون روزانه ۰۹:۰۰ تهران + commit-if-changed → تریگر deploy
- deploy-pages: کپی guarded db/news.json → public/data
- store: studyLog (نشست مطالعه، گپ ≥۱۰دقیقه، سقف ۵۰۰) — دادهٔ واقعی نمودار مطالعه؛ بدون نیاز به migrate (پیش‌فرض [] با shallow merge)
- شیت weekly-activity-sheet.tsx: تب هفته/ماه؛ WaveChart SVG با درون‌یابی سینوسی-کسینوسی (1−cosπt)/2 برای دو سری (تمرین=primary، مطالعه=copper)؛ چیپ‌ها (تمرین، نشست مطالعه، روز پیوسته، دقت)؛ ردیف همهٔ ۷ روز هفته با تاریخ کامل + ماه ۳۰ روزه با جمع‌بندی و پرتلاش‌ترین روز؛ کارت «فعالیت هفته» داشبورد → button با «گزارش کامل»
- حذف خط footer «کتابخانه: … سؤال · رسمی · درسنامه»

Stage Summary:
- بامپ V3.1.0 (package.json + APP_VERSION)
- QA: tsc پاک (فقط خطاهای examples/skills خارج از src)؛ qa_v31.py روی dev موبایل ۳۹۰×۸۴۴ — ۲۷/۲۷ ALL PASS (آلفای کارت 0.56، «مهندس مصطفی جعفری»، «عمران · نظارت»، سال تحصیلی/تاریخ روز حذف، hh:mm:ss حذف، hint تنظیم تاریخ، شیت باز می‌شود، wave-svg + تب ماه، ۱۴ نقطه با دادهٔ تزریقی، دسکتاپ سالم)؛ qa_onb_offline.py روی بیلد static — ALL PASS (صفر درخواست /data/ در onboarding)؛ بیلد static export موفق؛ verify لایو: شفافیت 0.56 در HTML prerender + data/news.json لایو (۱۰ خبر) + ۴ نشانگر V3.1 در JS بارگذاری‌شدهٔ مرورگر واقعی (V3.1.0، hint، گزارش کامل، روند ۳۰ روز) — LIVE ALL PASS

═══════════════════════════════════════════════════════

Task ID: 35
Agent: main
Task: صفحهٔ ورود V3.1.1 — متن‌ها، دو ردیف رشته، جدول صلاحیت‌ها، دکمهٔ ورود، گیت هر باز شدن

Work Log:
- بج صفحهٔ ورود: «آزمون نظام مهندسی ۱۴۰۵» → «ویژه آزمون نظام مهندسی» (دستور ۱ کاربر)
- عنوان کادر ۲: «خوش آمدید، مهندس» و خط توضیح حذف → فقط «مشخصات خود را وارد کنید» (دستور ۲)
- رشته‌ها در دو ردیف ثابت (دستور ۳): ردیف ۱ grid-cols-4 [عمران، معماری، مکانیک، برق] · ردیف ۲ grid-cols-3 [شهرسازی، نقشه‌برداری، ترافیک]
- جدول صلاحیت‌ها (ONB_GROUPS در onboarding.tsx): عمران=اجرا/نظارت/محاسبات · معماری/مکانیک/برق=اجرا/نظارت/طراحی · شهرسازی/نقشه‌برداری/ترافیک=تک‌صلاحیت «آزمون یکپارچه»؛ برای مکانیک/برق چون دیتابیس فعلی فقط MECH-DESIGN/ELEC-DESIGN دارد، هر سه صلاحیت به همان بانک واقعی می‌رود (dedup) — جدول فقط یک فایل برای تغییر آینده است
- onboarding دیگر به bootstrap/groupDisciplines وابسته نیست — صفر وابستگی شبکه؛ UI تلاش دوباره/اسپینر حذف شد
- دکمهٔ CTA: «شروع و ورود به داشبورد ←» → فقط «ورود» (دستور ۴)
- گیت ورود در هر باز شدن اپ: shell «entered» state (session-only) — با رفرش/باز شدن دوباره صفحهٔ ورود با مشخصات پیش‌پرشده می‌آید؛ ورود → داشبورد
- پیش‌پر کردن: profile (نام/رشته/صلاحیت‌ها) یک‌بار پس از اولین rehydrate اعمال می‌شود (ref یک‌مصرف — فیکس timing persist)
- finish(): دیگر targetExam/targetExamDate را صفر نمی‌کند (ورود روزانه نباید تاریخ آزمون کاربر را پاک کند)؛ competencyLabels ذخیره می‌شود
- store: فیلد اختیاری competencyLabels (هم‌راستا با competencies) برای زیرعنوان دقیق «رشته · صلاحیت» حتی وقتی چند صلاحیت به یک major می‌روند (مثلاً «برق · طراحی»)؛ dashboard اول برچسب ذخیره‌شده، بعد برچسب دیتابیس؛ settings-editor برچسب‌ها را باطل می‌کند (fallback)
- حذف متن پایانی آمار onboarding («۲۱۹۱ سؤال واقعی · ۱۲۴۵ رسمی · بدون نیاز به اینترنت») (دستور ۵)
- فیکس CI: deploy-pages.yml تریگر خراب «branches: ain]» → [main] (پوش‌ها اصلاً دیپلوی نمی‌شدند!) + gen_news.py داخل مرحلهٔ staging؛ update-news.yml: push با GITHUB_TOKEN workflow دیگری را تریگر نمی‌کند → gh workflow run deploy-pages.yml صریح + permissions actions:write
- بامپ V3.1.1 (package.json + APP_VERSION)
- QA: qa_v31.py (dev، ۴۱ چک شامل چیدمان دو‌ردیفی، صلاحیت هر رشته، تک‌صلاحیت، گیت + پیش‌پر پس از reload) ALL PASS؛ qa_onb_offline.py (static + بلاک /data/*، حباب‌ها ۰.۱s) ALL PASS؛ qa_v3_static.py (static، شیت تاریخ سفارشی) ALL PASS؛ qa_v3.py (dev regression) ALL PASS؛ tsc پاک

Stage Summary:
- نسخهٔ V3.1.1 آمادهٔ پوش — فیکس تریگر دیپلوی در همین کامیت حیاتی است

---
Task ID: 36
Agent: main
Task: داشبورد V3.1.2 — چهار بند کاربر از روی اسکرین‌شات شماره‌گذاری‌شده

Work Log:
- بند ۱ (کادر ۱): لیبل بالای نام «نام و نام خانوادگی» → «مهندس»؛ خط دوم فقط نام کاربر (پیشوند «مهندس» از خط نام حذف شد)؛ fallback خالی «—»
- بند ۲ (کادر ۲): تاریخ روز با Intl fa-IR در برخی محیط‌ها ترتیب وارونه می‌داد («۱۴۰۵ آذر ۲۸, شنبه») → helper جدید jalaliFullLabel() در jalali.ts با ترتیب تضمین‌شده «شنبه ۲۸ آذر ۱۴۰۵» (روز هفته از getUTCDay تهران‌شده + ماه/روز/سال جلالی خود اپ — آفلاین و مستقل از ICU)
- بند ۳ (کادر ۳): متن «آزمون برگزار شده — برای دور بعد تاریخ جدید تنظیم کنید» حذف شد؛ حالا همیشه «عنوان آزمون · تاریخ جلالی هدف» (+ «سفارشی» در صورت تنظیم دستی) نمایش داده می‌شود؛ متغیر examPassed حذف
- بند ۴ (کادر ۴): کارت «آخرین اخبار نظام مهندسی» کلیک‌پذیر شد (role=button + کیبورد Enter/Space) → شیت اخبار جدید news-sheet.tsx: لیست کامل اسکرولی (تا ۴۰ خبر)، پیل «N خبر»، برچسب تازگی «امروز/دیروز/تاریخ کامل»، منبع هر خبر، لینک خارجی هر آیتم؛ چип «همهٔ اخبار» در پابرگ کارت؛ لینک تیترهای داخل کارت با stopPropagation مستقل ماند
- به‌روزرسانی ۲۴ساعتهٔ اخبار از قبل فعال: update-news.yml cron روزانه ۰۵:۳۰ UTC (۰۹:۰۵ تهران) → gen_news.py → کامیت db/news.json + gh workflow run deploy-pages.yml؛ تریگر push در deploy-pages.yml بررسی شد = [main] سالم (نمایش قبلی «ain]» آرتیفکت نمایشی بود نه فایل خراب)
- fetch اخبار اکنون لیست کامل (slice 40) را می‌گیرد و در کش localStorage می‌گذارد؛ پیش‌نمایش کارت همان ۲ تیتر اول
- بامپ V3.1.2 (package.json + APP_VERSION)
- QA: qa_v312.py جدید (۲۰ چک: لیبل/نام، «شنبه ۲۸ آذر ۱۴۰۵» دقیق، حذف دو متن، شیت اخبار + اسکرول‌پذیری + پیل شمارش + برچسب تازگی + بستن، رگرسیون شیت تاریخ و فعالیت) ALL PASS؛ tsc پاک؛ build:static موفق؛ اسکرین‌شات‌های داشبورد و شیت اخبار بازبینی چشمی شد

Stage Summary:
- نسخهٔ V3.1.2 آمادهٔ پوش — هر ۴ بند اسکرین‌شات پیاده و QA شده

---
Task ID: 37
Agent: main
Task: V3.1.3 — قابل‌ویرایش‌شدن متن «آزمون نظام مهندسی ۱۴۰۵» (پیش‌فرض) در کارت مدت زمان مانده تا آزمون

Work Log:
- درخواست کاربر: فقط در بخش «مدت زمان مانده تا آزمون»، متنِ پیش‌فرض اپ قابل تغییر باشد
- exam-date-sheet.tsx: ورودی «عنوان آزمون (اختیاری)» از حالت فقط-سفارشی به همیشه-نمایان منتقل شد (اولین آیتم شیت، با آیکون PenLine و راهنما: همین متن در کارت شمارش معکوس نمایش داده می‌شود؛ خالی = پیش‌فرض)؛ maxLength ۶۰
- منطق save مستقل شد: در حالت تاریخ پیش‌فرض هم اگر متن تغییر کرده باشد ذخیره می‌شود (targetExam)؛ خالی یا برابر متن پیش‌فرض → null (بازگشت به پیش‌فرض)؛ تاریخ پیش‌فرض دست‌نخورده می‌ماند
- کارت «هدف پیش‌فرض اپ» حالا عنوان زنده از ورودی می‌گیرد (به‌جای متن هاردکد «آزمون رسمی نظام مهندسی ۱۴۰۵») و زیرنویس «تاریخ پیش‌فرض اپ · …»؛ عنوان زنده هنگام تایپ به‌روز می‌شود
- سازگاری settings.tsx: saveExam با انتخاب تاریخ پیش‌فرض دیگر عنوان سفارشیِ ذخیره‌شده را پاک نمی‌کند (حفظ targetExam در صورت تفاوت با پیش‌فرض)
- بامپ V3.1.3
- فیکس محیط: public/data (gitignored) پس از ری‌سایکل سندباکس از بین رفته بود → بازسازی با همان زنجیرهٔ staging دیپلوی (gen_news بِینگ فالبک ۱۰ خبر تازه در آورد؛ db/news.json هم تازه شد)؛ core.fileMode=false برای نویز مود ۷۵۵
- QA: qa_v313.py جدید (۱۷ چک: ورودی همیشه‌نمایان + پیش‌پر، عنوان زنده روی کارت، ذخیره با تاریخ پیش‌فرض بدون برچسب سفارشی، بازگشایی با متن ذخیر‌شده، خالی=بازگشت به پیش‌فرض، رگرسیون حالت سفارشی + برچسب سفارشی) ALL PASS؛ qa_v312.py رگرسیون ۲۰ چک ALL PASS (با تاریخ داینامیک jdatetime — چک هاردکد تاریخ دیروز فیکس شد)؛ tsc پاک
- دیپلوی: کامیت d8b260a8 پوش و دیپلوی شد؛ وریفای لایو (جلسهٔ بعد): مارکرهای V3.1.3 (exam-title-input + V3.1.3 + متن راهنما) در باندل لایو تأیید + qa_v313.py روی لایو ۱۷/۱۷ ALL PASS + qa_v312.py روی لایو ۲۰/۲۰ ALL PASS — V3.1.3 کامل لایو و تأییدشده

Stage Summary:
- نسخهٔ V3.1.3 — عنوان آزمون هدف کاملاً قابل ویرایش — لایو و وریفای‌شده (۱۷+۲۰ چک PASS روی لایو)

---
Task ID: 38
Agent: main
Task: V3.2.0 — بازطراحی کامل بخش مطالعه → «کتابخانه» (۶ بند درخواست کاربر + فایل HTML مرجع)

Work Log:
- بند ۱: نام تب «مطالعه» → «کتابخانه» (shell.tsx) + Eyebrow سربرگ
- بند ۲: عنوان «کتاب مباحث» → «مباحث مقررات ملی ساختمان»؛ زیرنویس «۲۴ مبحث · ۹۵۲۶ بند واقعی» (دادهٔ واقعی)
- بند ۳: جست‌وجوی سراسری بدون تغییر ماند
- بند ۴: کارت «مسیر شما در کتاب مباحث» → کارت «مطالعه بندها» (کلیک‌پذیر، مثل کارت ۲ HTML مرجع: شمارش سبز + «از کل بندها» + نوار پیشرفت)؛ کلیک → پنل «جزئیات پیشرفت مطالعه بندها» با «بستن ✕» همین‌جا (درجا) باز می‌شود: متن «شما تاکنون X بند از مجموع ۹۵۲۶ بند را مطالعه کرده‌اید (Y بند باقی‌مانده)» + نوار درصد هر مبحث با پیشرفت واقعی (فقط مباحث با پیشرفت >۰، مرتب بر اساس درصد؛ زیر ۱۰٪ با یک رقم اعشار)
- بند ۴ (داده واقعی): store v2→v3 فیلد جدید studiedBandsByMabhas (نگاشت مبحث←بندهای تیک‌خورده)؛ RegulationReader حالا toggleStudiedBand(b.id, mabhas) صدا می‌زند؛ دادهٔ قدیم بدون مبحث همچنان در شمارش کل می‌ماند (سازگار)
- بند ۴: بخش «پیشرفت کتابخانه» (حلقهٔ بندها از مجموع کل) حفظ شد
- بند ۵: بخش «دسته‌بندی موضوعی» (MABHAS_GROUPS/MabhasGroups) کامل حذف شد → قفسهٔ افقی «۶ کتاب در کنار هم» (جلد مینی ۵۶×۸۰، gap ۴px، اسکرول چپ/راست) + دکمهٔ «مشاهده همه» (سربرگ سکشن + end-cap) → نمای دیوار کامل با جلد rail ۱۶۸×۲۳۸
- بند ۵: مبحث ۲۴ «انطباق شهری ساختمان» (ابلاغ رسمی وزارت راه و شهرسازی، ویرایش ۱۴۰۴ — وب‌سرچ) به MABHAS_TITLES/EDITIONS اضافه و به فهرست کتاب‌ها پیوست شد؛ متن کاملش در دیتابیس نیست → جلد با «در انتظار متن کامل» و خواننده‌اش EmptyState صادقانه (بدون محتوای جعلی)؛ فهرست کامل = ۲۴ مبحث
- بند ۵ (جلدها): MabhasCover بازنویسی کامل — جلد چاپی HTML مرجع: زمینهٔ تیرهٔ مبحثی (۸ پالت چرخشی)، بافت خطوط مورب ۱۲۵°، لوگوی ستاره‌ای قرمز بالا-راست، بج هشت‌ضلعی طلایی شمارهٔ مبحث بالا-چپ، خط «مبحث N» طلایی‌کم‌رنگ، نوار طلایی گرادیانی «مقررات ملّی ساختمان»، عنوان کتاب؛ ۵ واریانت (rail/mini/thumb/hero/banner) — بدون تصویر، کاملاً CSS/SVG؛ مصرف در practice/exam/question-runner/search-overlay هم‌خوان شد
- بند ۶: کتاب‌های تخصصی → لیست ردیفی مثل HTML مرجع (عنوان + زیرنویس + پیل کد با رنگ اکسنت چرخشی)؛ ۴ ردیف اول + «مشاهده همه (۹)» → همهٔ ۹ ردیف + «نمایش خلاصه» (قابل رشد برای کتاب‌های آینده)؛ فیلد code به SpecialBook اضافه شد (۲۸۰۰، نشریه ۵۵، میراگر، ...)؛ نمای دیوار special-books حذف (مرده) — خوانندهٔ هر کتاب سر جایش
- بامپ V3.2.0 (package.json + APP_VERSION)
- QA: qa_v320.py جدید (۳۹ چک: هر ۶ بند + جلد ۵۶px + نوار طلایی روی ۲۴ جلد + مبحث ۲۴ + درصد اعشاری + رگرسیون داشبورد) ALL PASS؛ فیکس‌های حین QA: درصد float (۲/۵۸۲ = ٪۰٫۳ نه ٪۰)، exact=True بازگشت در QA (برخورد با aria-label «بازگشت به …» ریل اخیر)
- رگرسیون: qa_v312.py (۲۰ چک) + qa_v313.py (۱۷ چک) ALL PASS؛ tsc پاک
- دیپلوی: کامیت 8eb70263 پوش و دیپلوی شد؛ وریفای لایو: مارکرهای V3.2.0 در باندل لایو (انطباق شهری/کتابخانه) + qa_v320 روی لایو ۳۹/۳۹ ALL PASS + qa_v312 لایو ۲۰/۲۰ + qa_v313 لایو ۱۷/۱۷ ALL PASS + اسکرین‌شات پنل جزئیات (٪۰٫۵ مبحث ۳ / ٪۰٫۱ مبحث ۹ — دادهٔ واقعی) و دیوار ۲۴ جلد بازبینی چشمی شد

Stage Summary:
- نسخهٔ V3.2.0 — کتابخانهٔ جدید با جلدهای واقعی، کارت مطالعه بندها با دادهٔ زنده و ۲۴ مبحث کامل — لایو و وریفای‌شده (۳۹+۲۰+۱۷ چک PASS روی لایو)

---
Task ID: 39
Agent: main
Task: V3.3.0 — پیاده‌سازی ساختار کامل مبحث ۲ «نظامات اداری» طبق فایل ساختار کاربر (فصل←بخش←بند←تبصره + پیوست‌ها)

Work Log:
- درخواست کاربر: پیاده‌سازی تعاملی مبحث ۲ دقیقاً بر اساس فایل «ساختار کامل و منطبق با کتاب» — بدون حذف یا تغییر شماره‌گذاری هیچ فصل/بخش/پیوستی + قابلیت‌های خواندن و جست‌وجو (نوار مسیر، تبصره‌های متمایز، نکته آزمونی، جداول مرجع)
- منبع متن: 02-نظامات-اداری.docx (چاپ سیزدهم، نشر توسعه ایران، ۱۳۸۴) — استخراج کامل ۱۶۷۸ پاراگراف (scripts/mabhas2_extract_text.py) و تألیف عینِ متن بندها با ارجاع به کد بند کتاب و صفحه
- db/mabhas2-structure.json (اسکیمای JSON کاربر): ۶ فصل (۲-۱ کلیات، ۲-۲ اشخاص و مراجع، ۲-۳ صلاحیت و ظرفیت و قراردادها، ۲-۴ مراحل پروانه/اجرا/نظارت/پایان‌کار، ۲-۵ بیمه و کنترل‌های عالیه و تخلفات، ۲-۶ بهره‌برداری و نگهداری) · ۲۴ بخش · ۷۶ بند (۳۹ برچسب نکته آزمونی، ۹ تعریف کلیدی، ۱۲ تبصره/تصویب‌نامه) · ۳ پیوست مرجع:
  · پیوست ۱ جدول گروه‌بندی (الف/ب/ج/د — زیربنا ۶۰۰/۲۰۰۰/۵۰۰۰، طبقات، حیطه کاربری، نمونه‌ها + جدول پایه×گروه طراح حقوقی)
  · پیوست ۲ جدول مراحل ارسال گزارش‌های نظارت (۵ مرحله + اعلام تخلف + پوشیده‌شونده‌ها)
  · پیوست ۳ نمونه فرم‌ها و مدارک الزامی (۱۴ مدرک پروانه اشتغال از ص ۷۱ کتاب + تابلو مشخصات + گزارش‌ها + پایان‌کار)
- گسترش تخت برای یکدستی: regulations.json['2'] ← ۳۹ بند OCR نویزی حذف و ۷۶ بند ساختاریافته (id ۹۲۰۰۰۱+) جایگزین شد → جست‌وجوی سراسری، شمارش بندها (stats.regulationBandTexts ۹۵۲۶→۹۵۶۰) و پیشرفت مطالعه (studiedBandsByMabhas) هم‌موتور با بقیهٔ مباحث؛ boot-static بازتولید
- src/components/mhy/mabhas2-reader.tsx (جدید) — خوانندهٔ کتاب ساختاریافته:
  · نوار مسیر زندهٔ چسبان: «مبحث ۲ ← فصل … ← بخش … ← بند …» با ردیابی اسکرول و پرش با کلیک
  · دکمهٔ ثابت «جداول مرجع» در نوار بالا → شیت پیوست‌های ۱-۳ (جدول RTL با اسکرول افقی + چک‌لیست فرم‌ها)
  · تبصره‌ها با جعبهٔ متمایز نوار کناری سبز؛ تعاریف کلیدی برجسته با خط‌کشی؛ نکتهٔ آزمونی با برچسب طلایی کنار کد بند
  · فهرست کتاب: فصل‌ها با بخش‌های رسمی شماره‌دار + درصد مطالعهٔ هر بخش + درسنامه + تمرین مبحث
  · جست‌وجو در کد/عنوان/متن/تبصره‌ها (بستن جست‌وجو = بازگشت به جریان پیوسته) + شماره‌گذاری ثابت رسمی
  · «تست‌های مرتبط» زیر هر بند — داده‌محور از citation.band سؤالات (بند ۲-۴-۶ ← ۲ تست، ۲-۴-۴، ۲-۱۷ ← ۱۰ تست) + شیت سؤال‌ها و CTA تمرین
  · پرش ارجاع از رانر سؤال (pendingBandJump با کد کتاب، از جمله 2-17 ← بند ۲-۶-۱-۳) با فلش سبز
  · تیک مطالعهٔ بند ← toggleStudiedBand(id, 2) — هم‌ثبات با کارت «مطالعه بندها» کتابخانه
- study.tsx: مسیریابی regulation-reader برای mabhas=2 به Mabhas2Reader (بقیهٔ مباحث روی خوانندهٔ قبلی)
- workflow دیپلوی: staging فایل mabhas2-structure.json به public/data اضافه شد
- بامپ V3.3.0 (package.json + APP_VERSION)
- QA: qa_v330.py جدید (۴۱ چک: ۶ فصل + بخش‌های کلیدی + هدر + جعبه‌های بصری + شیت جداول + مرزهای عددی + نوار مسیر زنده + تیک بند + جست‌وجو + شیت تست‌های مرتبط + پرش ارجاع + بازگشت) ALL PASS؛ فیکس‌های حین QA: بستن جست‌وجو عبارت فیلتر را پاک می‌کند، عنوان «مبحث ۲ — نظامات اداری» بدون تکرار، نوار مسیر بدون شکست خط
- رگرسیون روی dev: qa_v320 (۳۸ چک — شمارش بندها ۹۵۶۰ به‌روز شد) + qa_v313 (۱۷ چک) + qa_v312 (۲۰ چک پس از staging دوبارهٔ news.json) ALL PASS؛ tsc پاک؛ اسکرین‌شات‌های چشمی خواننده/جداول/فهرست بازبینی شد
- بیلد استاتیک موفق با فایل دادهٔ جدید در .next-static/data

Stage Summary:
- نسخهٔ V3.3.0 — کتابخانهٔ مباحث حالا مبحث ۲ کاملِ ساختاریافته دارد: ۶ فصل، ۲۴ بخش، ۷۶ بند عین کتاب با تبصره/نکته آزمونی/تعاریف، ۳ پیوست مرجع بازشو، نوار مسیر زنده و پرش از تست به بند
- دیپلوی: کامیت 37d97988 (rebase روی کامیت خبر بات + فیکس conflict db/news.json) پوش و دیپلوی شد؛ workflow run #29 success
- وریفای لایو: فایل data/mabhas2-structure.json روی لایو 200 (۹۷KB)؛ مارکرهای V3.3.0 در چانک خوانندهٔ لایو (5a0933c4) تأیید (mabhas2-structure / نکته آزمونی / جداول مرجع / m2-ch- / پیوست‌ها / تست مرتبط)؛ qa_v330 روی لایو ۴۱/۴۱ ALL PASS + رگرسیون qa_v320 و qa_v313 و qa_v312 روی لایو ALL PASS — V3.3.0 کامل لایو و تأییدشده

---
Task ID: 40
Agent: main
Task: V3.3.1 — دو نکتهٔ کاربر روی خوانندهٔ مبحث ۲: فهرست آکاردئونی + دکمهٔ شناور «فصل‌ها» برای پرش سریع

Work Log:
- درخواست کاربر: ۱) «لیست فهرست‌ها این‌طوری باشه که سر فصل باشه وقتی روش کلیک می‌کنیم زیر فصل‌ها و یا اون بند‌ها ظاهر بشه» ۲) «یک دکمه بذار وقتی دارم مطالعه می‌کنم یه قابلیتی باشه که بزنم بره بخش فصل‌ها که اگر خواستم برم یک فصل دیگه سریع بره سر خط»
- مabhas2-reader.tsx — نکته ۱ (آکاردئون دو سطحی، هم در فهرست درون‌صفحه‌ای و هم در شیت فهرست):
  · وضعیت اولیه: فقط ۶ سر فصل بسته (زیر فصل‌ها/بندها پنهان) + راهنمای «روی سر فصل بزنید تا زیر فصل‌ها و بندها باز شود»
  · کلیک سر فصل → باز/بستن زیر فصل‌ها (aria-expanded + چرخش فلش ۹۰°، پس‌زمینهٔ فصل جاری در شیت primary-soft، شمارش «X/Y مطالعه‌شده» هر فصل)
  · کلیک زیر فصل → باز/بستن بندها (CheckBadge + کد رسمی + عنوان)؛ کلیک بند → پرش به بند در جریان کتاب (شیت: بستن شیت + پرش)
  · دکمهٔ پرش مستقل «پرش به بخش …» در هر ردیف زیر فصل — پیل نرم primary-soft متمایز از فلش باز/بستن (بازبینی چشمی: دو فلش کنار هم اشتباه گرفته نمی‌شوند)
- مabhas2-reader.tsx — نکته ۲ (پرش سریع حین مطالعه):
  · دکمهٔ شناور «فصل‌ها» (BookMarked + برچسب) پایین-چپِ ناحیهٔ محتوا، z-30 زیر شیت‌ها، با سایه؛ همیشه حین مطالعه زیر دست
  · کلیک → openToc(true): اگر جست‌وجو باز باشد اول بسته و جریان کتاب برمی‌گردد؛ سپس شیت فهرست با فصلِ جاریِ در حال مطالعه (از loc بند زنده) خودکار باز می‌شود → کاربر «سر خط» می‌آید و با یک تپ فصل دیگری را باز می‌کند
  · شیت فهرست به کامپوننت TocSheet منتقل شد (mount-on-open، state آکاردئون محلی، initialCh)؛ فهرست درون‌صفحه‌ای با chOpen/secOpen در خود ریدر
  · padding انتهای اسکرول pb-16 تا دکمهٔ شناور روی محتوای آخر نیفتد
- بدون تغییر در شماره‌گذاری رسمی فصل/بخش/بند و بدون تغییر متن کتاب؛ ریدر مبحث‌های دیگر و صفحات دیگر دست‌نخورده
- بامپ V3.3.1 (package.json 0.3.3.1 + APP_VERSION)
- QA: qa_v331.py جدید (۳۸ چک: آکاردئون بستهٔ اولیه ۶ سر فصل/پنهان‌بودن زیر فصل‌ها، باز شدن ۳ زیر فصل فصل ۲-۱، باز شدن بندهای بخش ۲-۱-۱، پرش بند از فهرست + نوار مسیر، بستن دوبارهٔ فصل، پرش بخش ۲-۴-۵، حضور/برچسب دکمهٔ شناور، باز شدن خودکار فصل جاری ۲-۴ در شیت و بسته‌ماندن بقیه، پرش بخش ۲-۶-۱ از شیت + بستن شیت + رگرسیون کامل v330: هدر/جعبه‌های بصری/جداول مرجع/تیک/جست‌وجو/تست‌های مرتبط/بازگشت/پرش ارجاع/بدون خطای JS) — روی dev ALL PASS
- فیکس‌های حین QA: اسکریپت اسکرین‌شات دو بار به دلیل تغییر لیبل aria پس از باز شدن آکاردئون خطا داد → لوکیتور به ردیف با لیبل ثابت («پرش به بند …») تغییر کرد؛ متمایزسازی بصری دکمهٔ پرش بخش (h-8 rounded-xl primary-soft)
- رگرسیون روی dev: qa_v320 + qa_v313 + qa_v312 ALL PASS (jdatetime نصب شد)؛ tsc پاک
- بیلد استاتیک موفق (mabhas2-structure.json در .next-static/data)
- دیپلوی: کامیت ce67dcfc پوش شد
- وریفای لایو: مارکرهای V3.3.1 در چانک لایو (58c760f6 — «پرش سریع به فصل‌ها» / «باز کردن زیر فصل‌های فصل» / «روی سر فصل بزنید») + data/mabhas2-structure.json روی لایو 200 (۹۶KB) + qa_v331 روی لایو ۳۸/۳۸ ALL PASS + qa_v320 و qa_v313 و qa_v312 روی لایو ALL PASS

Stage Summary:
- نسخهٔ V3.3.1 — فهرست مبحث ۲ حالا آکاردئونی است (سر فصل ← زیر فصل ← بند) و دکمهٔ شناور «فصل‌ها» حین مطالعه با باز شدن خودکار فصل جاری، پرش سریع بین فصل‌ها را یک‌تپی می‌کند — لایو و وریفای‌شده (۳۸+۳۹+۱۷+۲۰ چک PASS روی لایو)

---
Task ID: 41
Agent: main
Task: V3.4.0 — کتاب‌های ساختاریافتهٔ مبحث‌های ۳ تا ۸ (مثل مبحث ۲) از docxهای آپلودی کاربر — «بقیه مباحث رو هم مثل مبحث ۲ درست کن و کامل باشه»

Work Log:
- درخواست کاربر: «بقیه مباحث رو هم مثل مبحث ۲ درست کن و کامل باشه. حتی اگر سیستم قطع شد یا خاموش شد تو کارتو ادامه بده.» — منابع: ۶ فایل docx آپلودی (۰۳ حریق، ۰۴ الزامات عمومی، ۰۵ مصالح، ۰۶ بارها، ۰۷ ژئوتکنیک، ۰۸ بنایی)
- مرحله ۱ — استخراج: scripts/mabhas368_extract_fulltext.py → متن کامل هر کتاب (۳۴۲/۱۶۶/۴۴۶/۱۷۱/۱۳۷/۱۹۲ هزار نویسه) در data/mabhas-batch1/mabhas-0N-fulltext.txt؛ حفظ نشانه‌های «صفحهٔ X کتاب» برای نگاشت صفحه
- مرحله ۲ — اسکلت رسمی: scripts/mabhas368_toc.py + toc2.py — فهرست رسمی خودِ کتاب (فصل/بخش/پیوست) با تصحیح ارقام خراب OCR بر پایهٔ دانش ساختار واقعی هر مبحث + بررسی خط‌به‌خط سرفصل‌های متن بدنه؛ هیچ فصل/بخش/پیوستی حذف یا تغییر شماره نشده
- مرحله ۳ — موتور ساخت: scripts/mabhas368_build.py — تخصیص ترتیبی خط شروع هر بخش (کد با کلاس گیج‌شدگی رقم OCR + شباهت عنوان + کدهای جایگزین + لنگر دستی)، تفکیک بندها با قواعد سخت ترتیب/ساختار (پیشوند اجباری کد بخش، صعود یکایی، ترمیم رقم گیج‌شونده، رد ارجاع درون‌متنی)، ادغام بندهای کوتاه حاصل از تقسیم اشتباه، استخراج تبصره‌ها (خطی و آغاز سطر)، استخراج ارجاع بندها از متن (bandRefs)، نکته‌های آزمونی منتخب هر کتاب، پیوست‌ها به‌صورت گروه/آیتم + جدول ۴-۳-۱ مبحث ۴ دست‌ساز؛ خروجی db/mabhas{3..8}-structure.json + کپی public/data
- نتیجه: ۱۷۱۵ بند ساختاریافته با کد رسمی کتاب — m۳: ۱۲فصل/۸۲بخش/۵۳۴بند · m۴: ۹/۶۹/۲۹۱ · m۵: ۲۱/۱۲۸/۵۱۵ · m۶: ۱۱/۸۷/۱۴۲ · m۷: ۷/۵۲/۱۲۹ · m۸: ۵/۳۰/۱۰۴ — QA ساختاری: صفر تکرار کد، صفر نقض پیشوند، صفر آلودگی نشانهٔ صفحه در متن
- استثنای ثبت‌شده: ۳ بخش مبحث ۷ (۷-۲-۵ هماهنگ‌سازی، ۷-۵-۴ ملاحظات طراحی و ساخت، ۷-۵-۶ فشار آب) سرفصل‌شان در اسکن اصلی ناخواناست — متنشان در بخش‌های مجاور حفظ شده و در ریدر با یادداشت شفاف مشخص‌اند
- مرحله ۴ — ریدر: mabhas2-reader.tsx → mabhas-book-reader.tsx (MabhasBookReader) — داده‌محور برای هر مبحث: عنوان/ویرایش از JSON کتاب، پیشوند id اختصاصی هر کتاب، جداول مرجع فقط وقتی پیوست هست (مبحث ۷ بدون پیوست → دکمه پنهان)، ارجاع پیوست‌ها به‌جای متن ثابت «۱ تا ۳»؛ study.tsx مسیریابی مبحث‌های ۲ تا ۸ به ریدر کتاب؛ tsc پاک
- مرحله ۵ — یکدست‌سازی داده: regulations.json مبحث‌های ۳ تا ۸ با بندهای ساختاریافتهٔ همین کتاب‌ها جایگزین شد (۵۸۲→۵۳۴، ۶۱۲→۲۹۱، ۹۱۴→۵۱۵، ۲۴۸→۱۴۲، ۳۲۶→۱۲۹، ۲۴۱→۱۰۴) — کدهای رسمی + پیشرفت مطالعه و جست‌وجوی سراسری یکدست با ریدر؛ stats.regulationBandTexts=۸۳۵۲؛ بررسی رگرسیون استناد سؤالات: صفر تغییر در «حل‌نشده‌ها» (استنادهای متنی قبلاً هم کد بند نبودند)
- فیکس‌های حین کار: فیلتر سربرگ‌ها سربرگ واقعی بخش را هم حذف می‌کرد → جداسازی حذف سربرگ تکراری به متن بندها؛ متن بخش بدون بند شماره‌دار به‌صورت کاراکتربه‌کاراکتر می‌شد (join روی str) → گارد isinstance؛ الگوی نشانهٔ صفحه فقط خط‌تیرهٔ امیز بود → عمومی‌سازی؛ عنوان بلند = جملهٔ اول بند → کوتاه‌سازی عنوان + انتقال جمله به متن؛ فاز ۶→۱/۳↔۹/۲↔۳ رقم‌های OCR → کلاس گیج‌شدگی به‌ازای هر کتاب؛ کد با خط‌تیره/دونقطه پایانی («7-۶-۹-»، «7-۵-۱:») → عمومی‌سازی lookahead
- QA: qa_v340.py جدید (۶۷ چک: هدر ۶ کتاب با شمار فصل/بخش/بند، آکاردئون دو سطحی، دکمهٔ شناور فصل‌ها، شیت فهرست، حضور/پنهانی جداول مرجع m۷، تیک مطالعه + ماندگاری، تبصرهٔ متمایز، جست‌وجو در m۳ و m۶، ویرایش V3.4.0 در تنظیمات، بدون خطای JS) — روی dev ALL PASS
- رگرسیون روی dev: qa_v330 + qa_v331 + qa_v320 + qa_v313 + qa_v312 ALL PASS (انتظارهای کهنهٔ «۹۵۶۰ بند» به ۸۳۵۲ و گام پرش ۲-۴-۵ مطابق آکاردئون V3.3.1 به‌روز شد)
- بامپ V3.4.0 (APP_VERSION)؛ بیلد استاتیک موفق (.next-static/data شامل mabhas2..8-structure.json)؛ workflow کپی ۷ فایل ساختار را انجام می‌دهد
- دیپلوی: push به main → deploy-pages

Stage Summary:
- نسخهٔ V3.4.0 — کتابخانهٔ مقررات حالا ۷ کتاب کامل ساختاریافته دارد (مباحث ۲ تا ۸، ۱۷۱۵+۷۶ بند رسمی) با همان تجربهٔ مبحث ۲: نوار مسیر، فهرست آکاردئونی، پرش سریع فصل، تبصره‌های متمایز، نکته آزمونی، جداول مرجع، تست مرتبط و جست‌وجو — بدون حذف یا تغییر شماره‌گذاری هیچ فصل/بخش/پیوست
- وریفای لایو: data/mabhas2..8-structure.json هر ۷ فایل روی لایو 200 و سالم (شمار فصل/بند مطابق)؛ regulations.json لایو ۸.۸MB؛ qa_v340 روی لایو ۶۷/۶۷ ALL PASS + رگرسیون qa_v330 و qa_v331 و qa_v320 و qa_v313 و qa_v312 روی لایو ALL PASS — V3.4.0 کامل لایو و تأییدشده

---
Task ID: 42
Agent: main
Task: V3.5.0 — کتاب ساختاریافتهٔ مبحث ۹ (طرح و اجرای ساختمان‌های بتن‌آرمه، ویرایش پنجم ۱۳۹۹) — «از مبحث ۹ تا ۱۷ رو هم دقیقا مثل مبحث های قبلی درست کن»

Work Log:
- منبع: data/mabhas-batch2/mabhas-09-fulltext.txt (استخراج عین متن docx آپلودی کاربر؛ ۷۶۵۸ خط، ۶۵۲ صفحه اسکن OCR)
- اسکلت رسمی از فهرست خود کتاب + تطبیق سربرگ‌های بدنه: ۲۳ فصل (۹-۱ تا ۹-۲۳)، ۱۷۰ بخش، بدون حذف یا تغییر شماره‌گذاری
- موتور ساخت جدید scripts/mabhas917_build.py (برگرفته از mabhas368_build.py) با بهبودها:
  · مکان‌یاب فصل‌آگاه (chapter-aware): فاز ۰ لنگر دستی فصل (chAnchors — عین سربرگ بدنه با ارقام خراب OCR)، فاز ۱ سربرگ قطعی canon با گارد «سربرگ قطعی فصل بعدی»، فاز ۲ جست‌وجوی بخش فقط درون پنجرهٔ فصل خودش (ریشه‌کنی مثبت کاذب بین‌فصلی)
  · مسیر بازیابی کد خراب OCR: زیردنبالهٔ ارقام (کد کوتاه‌تر: ≤۱ رقم جاافتاده؛ کد بلندتر: زیردنبالهٔ کامل) + wildcard فقط روی رقم بدنه در کلاس گیج‌شدگی + شباهت عنوان ≥۰/۷۲ + خط سربرگ‌نما
  · مسیر عنوان‌تنها درون پنجرهٔ فصل: شباهت ≥۰/۷۸ + ارقام کد با حداکثر یک جاافتادگی + رقم نخست یکسان
  · فیکس کارایی: کش norm/line_code، محدودسازی طول ورودی SequenceMatcher به ۱۲۰ نویسه (پاراگراف‌های بلند O(n²) می‌شدند)، فیکس فراخوانی تکراری build_pages داخل list-comprehension (۶۷۸۷×۰.۱s → ۱ بار)
  · پشتیبانی فصل بدون بخش شماره‌دار (syntheticRange) و تفکیک «عنوان: متن» به بند مستقل (syntheticSplit) — برای «تعاریف» مبحث ۱۰
- ۴۱ secAnchor دستی + ۲۳ chAnchor دستی از شواهد سربرگ بدنه (اسکریپت کمکی mabhas917_anchors.py و mabhas917_cands.py برای تولید کاندید)
- تصحیح عنوان بر اساس بدنه: ۹-۲-۱ «گستره»، ۹-۱۱-۸ «تیرهای عمیق»، ۹-۲۱-۵ «گروه میلگردها»، ۹-۱۶ بخش‌ها (جزئیات میلگردگذاری/الزامات مقاومتی)، ۹-۱۹ بدون «کلیات» (۹-۱۹-۱ گستره)
- پیوست‌ها با لنگر سربرگ واقعی بدنه: پ۱ دوام (۲۰۹)، پ۲ آتش‌سوزی (۱۹۷)، پ۳ خرپایی (۲۱۸)، پ۴ جمع‌شدگی (۶۱)، پ۵ لنگرخمشی دال‌ها (۹۸)، پ۶ طراحی ساده (۲۰۱)، واژه‌نامه (۱۴) — لنگر پ۱ با نشان «!» خط OCR یکتا شد (ارجاع میانی متن را نمی‌گرفت)
- نتیجه: db/mabhas9-structure.json (۲.۴۷MB) + کپی public/data — ۲۳ فصل / ۱۷۰ بخش همگی با متن / ۴۱۲ بند / ۷ پیوست / ۹ بند کوچک با متن جایگزین «ناخوانا در اسکن»
- QA ساختاری: صفر بخش بدون متن (فقط ۹-۲-۱ با عنوان درست از فهرست و متن ادغام‌شده در بندهای مجاور نیست — یافت شد و متن گرفت)
- کامیت: c6f69c9c (پایبندی به تداوم کار در برابر قطعی — هر مبحث یک کامیت)

Stage Summary:
- مبحث ۹ (بتن‌آرمه) کامل ساختاریافته شد — بزرگ‌ترین کتاب تاکنون (۶۵۲ صفحه، OCR سنگین) با موتور فصل‌آگاه جدید؛ ۸ مبحث دیگر (۱۰ تا ۱۷) در صف با همین ابزار

---
Task ID: 44
Agent: main
Task: V3.5.0 — کتاب‌های ساختاریافتهٔ مبحث‌های ۹ تا ۱۷ + رول‌اوت کامل و دیپلوی («از مبحث ۹ تا ۱۷ رو هم دقیقا مثل مبحث های قبلی درست کن»)

Work Log:
- مبحث ۱۱ (صنعتی، ویرایش ۲): ۶ فصل / ۵۲ بخش / ۲۴۷ بند — chRanges برای دور زدن مینی‌فهرست بین «قسمت»ها؛ فیکس اسلات تکراری «ملاحظات معماری» در _std11 برای ۱۱-۵/۱۱-۶؛ ۴ secAnchor (سربرگ‌های کد خراب 11-4-3/9، 11-6-3/5) — صفر گم‌شده
- مبحث ۱۲ (ایمنی، ویرایش ۴): ۱۱ فصل / ۶۷ بخش / ۱۶۴ بند — متن تمیز ۱۳۹۲، بدون هیچ لنگر دستی — صفر گم‌شده در اولین اجرا
- مبحث ۱۳ (تأسیسات برقی، ویرایش ۳): ۱۱ فصل / ۴۴ بخش / ۱۷۴ بند + ۱۰ پیوست (appRange) — فصل ۱۳-۱ «مبانی عمومی» بدون بخش شماره‌دار → پشتیبانی جدید «فصلِ بدون بخش» در build_book (کل متن فصل با کد فصل تفکیک بند می‌شود: ۱۳-۱-۱ به بعد) — ۱ secAnchor (۱۳-۶-۲ فیوزها) — صفر گم‌شده
- مبحث ۱۴ (مکانیکی، ویرایش ۳): ۱۵ فصل / ۱۰۷ بخش / ۲۷۴ بند + ۲ پیوست — ۴ chAnchor (۱۴-۸/۱۴-۹/۱۴-۱۲/۱۴-۱۳ سربرگ‌های جابه‌جا) + ۱۷ secAnchor با متن دقیق OCR (34-8-12، 77-12-4، 134-7 و…) — فیکس لنگر فارسی‌رقمی (anchor باید نُرم‌شده باشد) — صفر گم‌شده
- مبحث ۱۵ (آسانسور، ویرایش ۲): ۳ فصل / ۱۷ بخش / ۵۰ بند + ۴ پیوست — صفر گم‌شده
- مبحث ۱۶ (بهداشتی، ویرایش ۴): ۷ فصل / ۴۵ بخش / ۱۳۳ بند + ۱۰ پیوست — ساختار رسمی: تعاریف به‌صورت ۱۶-۱-۱۱ (برگهٔ TOC «16-۱۱ تعاریف»)؛ ۶ secAnchor (16-1-2، 16-1-10، 16-3-5/6/8، 16-4-4) — صفر گم‌شده
- مبحث ۱۷ (گاز طبیعی، ویرایش ۴): ۱۶ فصل / ۹۶ بخش / ۲۵۳ بند + ۵ پیوست — بخش اول/دوم (۱۷-۱ تا ۱۷-۹، ۱۷-۱۰ تا ۱۷-۱۶) کامل؛ فصل ۱۷-۲ تعاریف با پنجرهٔ خودکار؛ گیت عنوانِ ملایم روی مسیر قطعی فصل (جلوی گرفتن ارجاع درون‌متنی «17-7 قطر لوله رابط…» به‌عنوان سربرگ فصل)؛ ۳۳ secAnchor + ۲ chAnchor (۱۷-۱۲/۱۷-۱۳ هر دو «17-13» OCR شده‌اند) — صفر گم‌شده
- اصلاح مهندسی موتور: گیت عنوان ts≥0.35 روی مسیر exact فصل؛ مسیر بازیابی ارقام با wildcard جهت‌دار (فقط رقم بدنه)؛ مسیر عنوان‌تنها با ts≥0.85 + تطبیق کامل ارقام؛ book_end مبتنی بر appRange؛ پشتیبانی chRanges/syntheticSplit با پنجرهٔ خودکار
- regulations.json مبحث‌های ۹ تا ۱۷ با بندهای ساختاریافتهٔ کتاب‌ها جایگزین شد (۱۴۹۲→۴۱۲، ۵۷۴→۳۴۳، ۶۷۶→۲۴۷، ۳۴۷→۱۶۴، ۴۹۸→۱۷۴، ۵۱۴→۲۷۴، ۱۴۴→۵۰، ۲۶۹→۱۳۳، ۵۸۳→۲۵۳) — stats.regulationBandTexts = ۵٬۳۰۵؛ boot-static.ts و disciplines.json بازتولید؛ یکدست با ریدر و جست‌وجو
- study.tsx: مسیریابی ریدر کتاب به مبحث‌های ۲ تا ۱۷ (view.mabhas >= 2 && <= 17)؛ ریدر MabhasBookReader کاملاً داده‌محور بدون تغییر
- workflow deploy-pages.yml: کپی ۱۵ فایل ساختار (mabhas2 تا mabhas17)
- بامپ V3.5.0 (settings APP_VERSION + package.json 0.3.5.0)
- QA: qa_v350.py جدید (۹۴ چک: هدر ۹ کتاب با شمار فصل/بخش/بند، آکاردئون دومرحله‌ای، دکمهٔ شناور، شیت فهرست، جداول مرجع m11/m12 پنهان و بقیه حاضر، تیک + ماندگاری m9، نکته آزمونی، جستجوی «اتصال زمین» در m13، ۵٬۳۰۵ بند، V3.5.0، بدون خطای JS) — روی dev ALL PASS
- رگرسیون dev: qa_v340 (۶۶) + qa_v331 (۳۸) + qa_v330 (۴۱) + qa_v320 (۳۸) + qa_v313 (۱۸) + qa_v312 (۲۰) ALL PASS — انتظارهای کهنهٔ ۸۳۵۲→۵۳۰۵ و V3.4.0→V3.5.0 به‌روز شد؛ jdatetime نصب شد
- بیلد استاتیک موفق (۱۶ فایل ساختار در .next-static/data)؛ دیپلوی: کامیت ac385350 پوش شد → deploy-pages موفق
- وریفای لایو: هر ۱۵ فایل ساختار روی لایو 200؛ شمار فصل/بخش/بند ۹ کتاب جدید خط‌به‌خط با انتظار مطابق؛ content.json لایو = ۵٬۳۰۵؛ مارکر V3.5.0 در چانک لایو (fd82ec020a6b64e1)؛ qa_v350 روی لایو ۹۴/۹۴ + رگرسیون کامل (۶۶+۳۸+۴۱+۳۸+۱۷+۲۰) ALL PASS

Stage Summary:
- نسخهٔ V3.5.0 — کتابخانهٔ مقررات حالا ۱۶ کتاب کامل ساختاریافته دارد (مباحث ۲ تا ۱۷، بیش از ۳٬۹۰۰ بند رسمی + پیوست‌ها) با همان تجربهٔ مبحث ۲: نوار مسیر، فهرست آکاردئونی، پرش سریع فصل، تبصره‌های متمایز، نکتهٔ آزمونی، جداول مرجع، تست مرتبط و جست‌وجو — بدون حذف یا تغییر شماره‌گذاری هیچ فصل/بخش/پیوست؛ همهٔ ۹ مبحث جدید صفر بخش بدون متن دارند
- کامیت‌های افزایشی حین کار (تضمین تداوم در برابر قطعی): m9 (c6f69c9c) → m10 (c246fce3+6c34bd6d) → m11-14 (948f679b+04d7c3d8) → m15-17+deploy (ac385350)

---
Task ID: 45
Agent: main
Task: V3.6.0 — کتاب ساختاریافتهٔ مبحث ۱۸ (عایق‌بندی و تنظیم صدا، ویرایش سوم ۱۳۹۶) — «از مبحث 18 تا انتها رو هم دقیقا مثل مبحث های قبلی درست کن»

Work Log:
- منبع: data/mabhas-batch3/mabhas-18-fulltext.txt (استخراج عین متن docx آپلودی کاربر؛ 1125 پاراگراف، ۹۲ هزار نویسه، اسکن OCR)
- اسکلت رسمی از فهرست خود کتاب + تطبیق سربرگ‌های بدنه: ۲ فصل (18-1، 18-2)، ۱۳ بخش، بدون حذف یا تغییر شماره‌گذاری
- موتور ساخت mabhas1823_build.py (برگرفته از mabhas917_build.py) با تازه‌ها: fullFile برای راهنماها، reverseCode (ترمیم کد معکوس OCR مبحث ۱۹)، prefix/outFile برای راهنماها، noRefs، gapTol (پرش تا ۲ در رقم آخر بند هم‌پیشوند برای ریکاوری سربرگ گم‌شدهٔ OCR)
- secAnchors: 18-2-9 (سربرگ OCR خراب «۹۸ مراک تزایری») و 18-2-10 («18-2-1» با رقم افتاده) — صفر گم‌شده
- پیوست‌ها با appRange: پ۱ (۱۳۶KB صفحات ۵۱-۶۲)، پ۲، پ۳، پ۴، پ۵، واژه‌نامه، فهرست استانداردها — همگی با متن
- نتیجه: db/mabhas18-structure.json (۸۲KB) + کپی public/data — ۲ فصل / ۱۳ بخش / ۴۷ بند / ۷ پیوست؛ صفر بخش کم‌متن؛ سربرگ گم‌شدهٔ 18-2-2-2 در متن بند ۱۸-۲-۲-۱ حفظ شده (بدون شمارهٔ ساختگی)
Stage Summary:
- مبحث ۱۸ (عایق‌بندی و تنظیم صدا) کامل ساختاریافته شد — نخستین کتاب از دستهٔ ۱۸ تا انتها؛ کامیت افزایشی برای تداوم کار

---
Task ID: 45 (ادامه)
Task: V3.6.0 — کتاب ساختاریافتهٔ مبحث ۱۹ (مدیریت انرژی در ساختمان، ویرایش پنجم ۱۴۰۴)

Work Log:
- منبع: data/mabhas-batch3/mabhas-19-fulltext.txt (متن استخراج‌شدهٔ تمیز؛ ۲۱۸ هزار نویسه)
- ویژگی خاص: کدهای بندِ بدنه معکوس چاپ شده‌اند («1-1-2-19» = «19-2-1-1») → پیکربندی reverseCode=19 در موتور (بازچینش فقط وقتی کد با «19» تمام شود)
- فیکس مهندسی دوم: قاعدهٔ اتصال‌واژهٔ (در، به، از، …) بندهای واقعیِ ادامهٔ ترتیبی را نمی‌کشت — پذیرش ارجاع درون‌متنی فقط وقتی ادامهٔ ترتیبی نیست
- اسکلت رسمی: ۸ فصل (۱۹-۱ تا ۱۹-۸)، ۳۲ بخش؛ فصل تعاریف بدون بخش شماره‌دار → ۱۵۶ تعریف به‌صورت بند مستقل (۱۹-۱-۱ تا ۱۹-۱-۱۵۶)
- پیوست‌ها برخط: فقط فهرست ۹ پیوست + دسترسی QR در سند — به‌صورت یک گروه «پیوست‌های ویرایش پنجم (انتشار برخط)» ثبت شد (متن پیوست در خود کتاب چاپی وجود ندارد و در فهرست کتاب «به‌صورت برخط» قید شده)
- نتیجه: db/mabhas19-structure.json (۲۰۴KB) — ۸ فصل / ۳۲ بخش / ۲۲۷ بند؛ صفر گم‌شده، صفر کم‌متن
Stage Summary:
- مبحث ۱۹ کامل شد — بزرگ‌ترین مجموعه تعاریف (۱۵۶ بند) با ترمیم کد معکوس OCR

---
Task ID: 45 (ادامه)
Task: V3.6.0 — کتاب ساختاریافتهٔ مبحث ۲۰ (علائم و تابلوها، ویرایش دوم ۱۳۹۶)

Work Log:
- اسکلت رسمی: ۷ فصل (۲۰-۱ تا ۲۰-۷)، ۴۰ بخش — فصل تعاریف (۲۰-۲) بدون بخش شماره‌دار
- secAnchors برای سربرگ‌های خراب/جابه‌جای OCR: 20-1-2 («دامته شمول»)، 20-3-11 («۳۰-۳-۱۱»)، 20-3-12 (سربرگ با کد 20-3-13 چاپ شده)، 20-3-13 («ضوابظ کلی استفاده از لاتم ایمنی کلامی»)، 20-4-4/20-4-5، 20-5-2 (بدنه با کد 20-5-3 چاپ شده)، 20-6-4 (بدنه با کد 20-6-3 چاپ شده)
- استثنای ثبت‌شده: 20-5-3 «محل نصب تابلوی راهنمای واکنش اضطراری» سربرگش در اسکن اصلی نیامده — با عنوان رسمی فهرست + یادداشت شفاف «متن این بخش در اسکن اصلی ناخواناست» حفظ شد (الگوی قبلی مبحث ۷)
- نتیجه: db/mabhas20-structure.json (۱۱۵KB) — ۷ فصل / ۴۰ بخش / ۱۵۸ بند + فهرست استانداردها
Stage Summary:
- مبحث ۲۰ کامل شد — پرتکرارترین مبحث ایمنی علائم با ارتفاع‌های نصب و رنگ‌های ایمنی در نکته‌های آزمونی

---
Task ID: 45 (ادامه)
Task: V3.6.0 — کتاب ساختاریافتهٔ مبحث ۲۱ (پدافند غیرعامل، ویرایش دوم ۱۳۹۵)

Work Log:
- منبع: اسکن OCR سنگین (۱۷۳۳ پاراگراف) — chAnchors برای هر ۷ فصل + ۹ secAnchor برای سربرگ‌های گم/خراب OCR («21-5-» با خط‌تیره اضافه، «پاسخ استاتیکی- پاسخآد»، «تحلیل ۹ تجاعتی»، «فرجه ی اهمیت ساختمان»، «1 مقاهیم پدافند غیرعامل» و…)
- اسکلت رسمی: ۷ فصل / ۴۴ بخش — ۲۱-۳ بر اساس سربرگ بدنه («انفجار سطحی»، «انفجار در داخل زمین»)، ۲۱-۷ با کشف ساختار واقعی بدنه (۲۱-۷-۱ کلیات، ۲۱-۷-۲ مکانیکی، ۲۱-۷-۳ برقی، ۲۱-۷-۴ آسانسورهای اضطراری، ۲۱-۷-۵ تأسیسات فضای امن)
- پیوست‌ها با appRange: واژه‌نامه فارسی به انگلیسی + فهرست مراجع قابل استفاده
- نتیجه: db/mabhas21-structure.json (۱۳۱KB) — ۷ فصل / ۴۴ بخش / ۱۶۲ بند؛ صفر گم‌شده، صفر کم‌متن
Stage Summary:
- مبحث ۲۱ کامل شد — سنگین‌ترین OCR دسته؛ فهرستِ آکاردئونی و پرش فصل با همین داده کار می‌کند

---
Task ID: 45 (ادامه)
Task: V3.6.0 — کتاب ساختاریافتهٔ مبحث ۲۲ (مراقبت و نگهداری از ساختمان‌ها، ویرایش اول ۱۳۹۲)

Work Log:
- منبع تمیز (متن استخراج‌شده) — ۱۰ فصل / ۸۱ بخش مطابق فهرست رسمی، بدون هیچ لنگر دستی به‌جز ۲۲-۴-۳ «تجهیزات» (بدنه با کد تکراری 22-4-2 چاپ شده)
- نتیجه: db/mabhas22-structure.json (۱۱۱KB) — ۱۰ فصل / ۸۱ بخش / ۱۹۹ بند؛ صفر گم‌شده
Stage Summary:
- مبحث ۲۲ کامل شد — دوره‌های تناوب بازرسی (۲ سال معماری/سازه، سالانه تأسیسات) در نکته‌های آزمونی

---
Task ID: 45 (ادامه)
Task: V3.6.0 — کتاب ساختاریافتهٔ مبحث ۲۳ (الزامات ترافیکی ساختمان، ویرایش اول ۱۴۰۱)

Work Log:
- اسکلت رسمی: ۴ فصل / ۱۸ بخش (فهرست OCR بسیار خراب — بازسازی از سربرگ‌های بدنه)؛ ۴ chAnchor/secAnchor برای سربرگ‌های جابه‌جا («۲۳-۲ ضوابط ایمنی» برای فصل ۳، «۱۳-۴ ساختمان‌های مشموّن»، «۲۳-۲-۲ تعیین محدوده»، «۲۳-۳-۵ تعیین سفرسازی»، «۲۳-۴-۲ تجهیزات هدایت»)
- قابلیت جدید موتور: splitTerms — تفکیک «عنوان: متن» برای بخش تعاریف؛ ۵۹ تعریف بندبند شد (کدهای خراب OCR مثل «1343-2-71» = «23-1-2-71»)
- پیوست‌ها با appRange: پ۱ فرم‌های آمارگیری، پ۲ نرخ تولید/جذب، پ۳ شیبراه ویژه معلولین، پ۴ طرح‌های ایمن‌سازی کارگاهی + مراجع (سربرگ‌های پ۲/پ۳ در اسکن نیامده — مرزها بر اساس محتوا)
- نتیجه: db/mabhas23-structure.json (۱۱۹KB) — ۴ فصل / ۱۸ بخش / ۱۱۵ بند؛ صفر گم‌شده
Stage Summary:
- مبحث ۲۳ کامل شد — آخرین مبحث مقررات؛ جدول‌های سطوح توسعه و ابعاد پارکینگ در نکته‌های آزمونی

---
Task ID: 45 (ادامه)
Task: V3.6.0 — سه راهنمای تخصصی (E1-E3) کامل ساختاریافته — «دقیقاً مثل مبحث‌های قبلی»

Work Log:
- E1 پیش‌نویس راهنمای محاسبات و طراحی سازه‌ای (۲۴۸ص): ۷ فصل / ۷۵ بخش / ۷۹ بند + پیوست ۱ (کرنش جمع‌شدگی و خزش ACI 209) و پیوست ۲ (خیز سقف‌ها ACI 318) با appRange — chAnchors هفت‌گانه (سربرگ فصل تک‌رقمی با CODE_RE تطبیق نمی‌شد → همهٔ فصل‌ها لنگر دستی گرفتند) + ۴۰ secAnchor — ۱۳ بخش فقط سربرگ گم‌شده از اسکن (۱-۷، ۱-۱۴، ۱-۱۵، ۴-۸، ۴-۱۰، ۵-۲، ۵-۴، ۶-۳، ۶-۵، ۶-۶، ۶-۷، ۷-۴، ۷-۵) با یادداشت شفاف؛ متن همگی در بندهای مجاور حفظ شده
- E2 دستورالعمل دیوارهای بنایی محوطه (۷۵ص): ۵ فصل / ۲۰ بخش — فصل ۲ بدون بخش شماره‌دار در خود کتاب (بخش‌های ساختگی حذف شد) و چ۵ با کشف ۱۱ بخش واقعی از بدنه (۵-۱ تا ۵-۱۱: اتصال به کلاف قائم، کلاف افقی، بازشو، درز انبساط/انقطاع، اجرای روی شیب، تغییر امتداد، زهکشی، شبیه‌سازی اجزاء محدود، آزمایش‌های کنترل کیفیت، عمل‌آوری) — صفر گم‌شده
- E3 پیش‌نویس راهنمای طراحی میراگرها و جداگرها (۳۲۸ص): ۷ فصل / ۳۴ بخش / ۶۴ بند + ۲۵ secAnchor (سربرگ‌های «فصل N» وسط‌کتاب، «مج ۱ کلیات»، «پانل ویتلکوز»، «میراگرهای وشگهالاستیک» و…) — ۷ بخش سربرگ‌گم‌شده با یادداشت
- ویژگی موتور: fullFile + prefix (idBase 3100001/3200001/3300001) + outFile مستقل (db/guide-eN-structure.json) + noRefs
Stage Summary:
- هر سه راهنما با همان تجربهٔ ریدر مباحث (فهرست آکاردئونی، نوار مسیر، پرش فصل، تبصره، نکته آزمونی، جست‌وجو) داده‌محور شدند — ۲۵۶KB+۷۶KB+۲۵۲KB داده ساختاریافته

---
Task ID: 45
Agent: main
Task: V3.6.0 — رول‌اوت کامل «از مبحث ۱۸ تا انتها» (مبحث‌های ۱۸ تا ۲۳ + راهنماها E1-E3) + یکپارچه‌سازی + QA + دیپلوی + وریفای لایو — «از مبحث 18 تا انتها رو هم دقیقا مثل مبحث های قبلی درست کن. حتی اگر اینترنت قطع شد و سیستم خاموش شد به کارت ادامه بده.»

Work Log:
- رول‌اوت افزایشی با کامیت پس از هر کتاب (تضمین تداوم کار): m18 (fc14590a) → m19 (4e4e7727) → m20 (d4aafb4d) → m21 (086f457a) → m22 (058b330a) → m23 (3d5a4bbf) → راهنماها (ef8abce3) → یکپارچه‌سازی (913a587f/3884fe09) → QA (78916623/c53a5bb8)
- خلاصهٔ ۹ کتاب جدید (صفر فصل/بخش حذف‌شده، صفر تغییر شماره‌گذاری):
  · m۱۸ عایق‌بندی و تنظیم صدا (ویرایش ۳): ۲ فصل / ۱۳ بخش / ۴۷ بند / ۷ پیوست — secAnchor برای ۱۸-۲-۹ و ۱۸-۲-۱۰، gapTol=2
  · m۱۹ مدیریت انرژی (ویرایش ۵): ۸ فصل / ۳۲ بخش / ۲۲۷ بند — reverseCode (کد معکوس OCR) + ۱۵۶ تعریف بندبند + فیکس قاعدهٔ اتصال‌واژه برای ادامهٔ ترتیبی
  · m۲۰ علائم و تابلوها (ویرایش ۲): ۷ فصل / ۴۰ بخش / ۱۵۸ بند — ۷ secAnchor برای کدهای جابه‌جای OCR؛ ۲۰-۵-۳ سربرگ‌گم‌شده با یادداشت شفاف
  · m۲۱ پدافند غیرعامل (ویرایش ۲): ۷ فصل / ۴۴ بخش / ۱۶۲ بند — سنگین‌ترین OCR؛ chAnchors هفت‌گانه + ۹ secAnchor؛ ساختار واقعی ۲۱-۷ از بدنه
  · m۲۲ مراقبت و نگهداری (ویرایش ۱): ۱۰ فصل / ۸۱ بخش / ۱۹۹ بند — متن تمیز، فقط یک secAnchor (۲۲-۴-۳)
  · m۲۳ الزامات ترافیکی (ویرایش ۱): ۴ فصل / ۱۸ بخش / ۱۱۵ بند — قابلیت جدید splitTerms (۵۹ تعریف بندبند) + ۴ ch/secAnchor + ۵ پیوست
  · E۱ راهنمای محاسبات و طراحی سازه‌ای: ۷ فصل / ۷۵ بخش / ۷۹ بند + پیوست‌های ACI 209/318 — chAnchors برای فصل‌های تک‌رقمی (کد فصل تک‌قسمتی با CODE_RE تطبیق نمی‌شد) + ۴۰ secAnchor؛ ۱۳ بخش سربرگ‌گم‌شده با یادداشت
  · E۲ دیوارهای بنایی محوطه: ۵ فصل / ۲۰ بخش — چ۵ با ۱۱ بخش واقعی کشف‌شده از بدنه؛ صفر گم‌شده
  · E۳ میراگرها و جداگرها: ۷ فصل / ۳۴ بخش / ۶۴ بند — ۲۵ secAnchor (سربرگ‌های «فصل N» وسط‌کتاب)
- یکپارچه‌سازی: مسیریابی regulation-reader تا مبحث ۲۳ + حالت src در MabhasBookReader برای سه راهنمای تخصصی (بنر «کتاب تخصصی کتابخانه»، بدون تست/درسنامه)؛ regulations.json مبحث‌های ۱۸ تا ۲۳ با بندهای ساختاریافته (۵۳۰۵→۵۰۵۱ بند)؛ boot-static + disciplines بازتولید؛ workflow کپی ۲۵ فایل داده؛ بامپ V3.6.0 (settings + package.json 0.3.6.0)
- فیکس حین کار: باگ کلید رشته/عدد در حلقهٔ --reg؛ کانفلیکت rebase با کامیت ربات خبر (gen_news مجدد)
- QA: qa_v360.py جدید (چک‌های هدر ۶ مبحث + ۳ راهنما، آکاردئون، شناور فصل‌ها، جداول مرجع m22 پنهان، تیک + ماندگاری m18، نکته آزمونی، جستجوی «دوقلوی دیجیتال» در m19، بنر راهنما، V3.6.0، بدون خطای صفحه) — روی dev ALL PASS
- رگرسیون روی dev: qa_v350 + qa_v340 + qa_v331 + qa_v330 + qa_v320 + qa_v313 + qa_v312 — انتظارهای کهنه (۵۳۰۵→۵۰۵۱، V3.5.0→V3.6.0، jdatetime، gen_news) به‌روز شد — ALL PASS
- بیلد استاتیک موفق (.next-static/data شامل ۲۵ فایل)؛ دیپلوی: push c53a5bb8 → Deploy V2 demo to GitHub Pages | success
- وریفای لایو: هر ۹ فایل ساختار جدید روی لایو ۲۰۰؛ disciplines.json لایو با شمار بندهای جدید؛ مارکر V3.6.0 در چانک لایو (0c19a42d0d71a57d)؛ qa_v360 روی لایو ALL PASS + کل رگرسیون (v350/v340/v331/v330/v320/v313/v312) روی لایو ALL PASS

Stage Summary:
- نسخهٔ V3.6.0 — کتابخانهٔ مقررات حالا ۲۳ مبحث کامل ساختاریافته دارد (مبحث ۲۴ «انطباق شهری» با وضعیت «در انتظار متن کامل») + هر سه راهنمای تخصصی با همان تجربهٔ ریدر: نوار مسیر، فهرست آکاردئونی، پرش سریع فصل، تبصره‌های متمایز، نکتهٔ آزمونی، جداول مرجع و جست‌وجو — هیچ فصل/بخش/پیوستی حذف یا تغییر شماره نشده؛ بخش‌های با سربرگ ناخوانا در اسکن با یادداشت شفاف مشخص‌اند و متنشان در بندهای مجاور حفظ شده است

──────────────────────────────────────────────────────────────
## Task 46 — V3.6.1 — پاک‌سازی کامل بانک سؤالات آزمون (آماده‌سازی برای سؤال‌های جدید)
Date: 1404.12.24
Task ID: 46
Agent: main
Task: «بخش آزمون ها هرچی دیتا داره رو پاک کن تا سوالات جدید رو بهت بدم»

Work Log:
- scripts/clear_exam_data.py: db/content.json — questions 2191→۰، sessions ۱۵→۰، stats ریست (questions/official/authored/reviewRequired=0, sessions=0)؛ حفظ کامل: ۱۵ رشته صلاحیت، ۲۲ درسنامه، ۵۰۵۱ بند مقررات، هر ۲۵ فایل ساختار ریدر — فایل از ۳.۹MB به ۲۲KB رسید
- مهاجرت store v3→v4 (store.ts): یک‌بارِ همیشه روی دستگاه کاربر، دادهٔ آزمونِ متصل به سؤال‌های قدیمی صفر می‌شود (answers/bookmarks/notes/mistakes/attempts/examDraft/wrongCounts/reported/officialSessionsSeen) — profile/theme/license و کل دادهٔ مطالعهٔ کتابخانه (studiedBands/studiedBandsByMabhas/studyLog/recentStudies/lastStudy) دست‌نخورده می‌ماند
- فیکس وابستگی پنهان: قفسهٔ کتابخانه و ردیف‌های پیشرفت بندها به mabhasIndex (مشتق از سؤالات) وصل بود — با پاک‌شدن سؤالات قفسه خالی می‌شد. راه‌حل: فیلد جدید bootstrap.regulationBooks (شمار واقعی بندهای هر مبحث از پیکرهٔ مقررات، مستقل از سؤالات) در content-core getBootstrap + gen_disciplines_json + gen_boot_static + api MiniBoot؛ study.tsx قفسه و پیشرفت را از regulationBooks می‌خواند — libraryBooks = ۲۳ مبحث + مبحث ۲۴، شمار بندها واقعی (m2=۷۶ …)
- نسخهٔ لایو محلی: public/data قبلاً فقط disciplines.json داشت (کپی CI محلی انجام نمی‌شد) — کل ۲۵ فایل داده به public/data کپی شد تا ریدر مباحث روی dev کار کند
- boot-static.ts + disciplines.json بازتولید (regBooks=23, mabhasIndex=0, sessions=0)؛ بامپ V3.6.1 (settings.tsx + package.json 0.3.6.1)
- QA: qa_v361.py جدید — ۲۸ چک: بذر دادهٔ v3 + صفحهٔ ورود، داشبورد رندر کامل، مهاجرت (نام حفظ، پاسخ/نشانک/آزمون صفر، ۲ بند مطالعه حفظ)، تنظیمات (۰ سؤال کتابخانه، V3.6.1)، آزمون (۰ جلسه واقعی، آرشیو خالی با پیام مناسب، سازندهٔ جامع بدون مبحث)، تمرین بدون کرش، کتابخانه (۵٬۰۵۱ بند، ریدر m2 کامل: آکاردئون/شناور فصل‌ها/پیوست/تیک/ماندگاری/جستجو)، بدون pageerror — روی dev ALL PASS، روی لایو ALL PASS
- دو فیکس QA حین کار: چک ۵٬۰۵۱ و چک داشبورد poll-based شدند (لود async bootstrap روی شبکهٔ لایو)؛ ردیف «۰ سؤال رسمی» داشبورد فقط وقتی رندر می‌شود که اخبار خالی باشد → چک به رندر پایدار داشبورد تغییر کرد
- رگرسیون روی dev: qa_v360 + qa_v350 — فقط چک نسخهٔ کهنه (V3.6.0) متفاوت، بقیه ALL PASS
- بیلد استاتیک موفق؛ push 233be4fe (بعد از rebase با کامیت ربات خبر 9ddcbf79) → Deploy V2 demo to GitHub Pages
- وریفای لایو: disciplines.json لایو = questions:0/regBooks:23/sessions:0؛ qa_v361 روی لایو ALL PASS (۲۸/۲۸)

Stage Summary:
- نسخهٔ V3.6.1 — بانک سؤالات آزمون به‌طور کامل پاک شد (۲۱۹۱ سؤال و ۱۵ جلسهٔ رسمی حذف) و اپ برای ورود سؤال‌های جدید آماده است: ساختار صلاحیت‌ها (۱۵ رشته) و مباحث (۲۴ مبحث با شمار واقعی بندها) دست‌نخورده مانده، دادهٔ مطالعهٔ کاربر حفظ می‌شود و دادهٔ آزمونِ قدیمی روی دستگاه‌ها یک‌بار امن صفر می‌شود تا رفرنس dangling نماند. جدول کلیدی: settings «۰ سؤال در کتابخانه»، آزمون «۰ جلسه واقعی»، تمرین با حالت خالی تمیز. آمادهٔ دریافت سؤال‌های جدید با همان اسکیمای MhyQuestion.

──────────────────────────────────────────────────────────────
## Task 47 — V3.7.0 — آرشیو آزمون‌های رسمی: دورهٔ خرداد ۱۴۰۴ (۱۰ آزمون) با کلید رسمی و تصحیح
Date: 1404.12.24
Task ID: 47
Agent: main
Task: «تو بخش آزمون های رسمی. آزمون ها به تفکیک سال برات میفرستم. ابتدا سال باشه (تفکیک دوره) بعد رشته و صلاحیت و بعد سوالات. کلیه اطلاعات آزمون ها و مشخصات و جداول تو این فایل ها هست.»

Work Log:
- استخراج داده از ۱۰ PDF رسمی کاربر (دفترچهٔ سؤالات + کلید روی آخرین صفحه):
  · عمران اجرا / عمران بهسازی و بازسازی / برقی اجرا، طراحی، نظارت / مکانیکی اجرا، طراحی، نظارت / ترافیک / شهرسازی
  · scripts/extract_exam_keys.py (موقعیت کلمات pdfplumber) → ستون‌بندی RTL تأییدشده بصری: [A(31-60), Q(31-60), A(1-30), Q(1-30)]؛ بهسازی تک‌ستونی ۳۰ سؤال
  · «حذف» در سه قالب: متن ساده، معکوس OCR (فذح)، و CID سه‌گلیفی (برقی-طراحی س۲۸) — همه بصری وریفای شد
  · مشخصات جلد هر ۱۰ دفترچه با شیت برش خوانده شد: همه ۱۴۰۴/۰۳/۱۶؛ ۶۰ سؤال (بهسازی ۳۰)؛ مدت: اجرا/نظارت ۱۵۰، طراحی ۲۲۵، ترافیک ۱۳۵، شهرسازی ۱۷۰، بهسازی ۱۲۰ دقیقه؛ سری دفترچه A روی کلید ۷ آزمون
  · تذکرات رسمی: نمرهٔ منفی ۱/۳ برای پاسخ اشتباه یا بیش از یک انتخاب (بزرگ‌نمایی و تأیید شد)
- scripts/build_exam_archive.py → db/official-exams.json (۱۵KB): ۵۷۰ کلید، ۸ سؤال حذف (عمران اجرا ۲۶/۴۲/۴۴، بهسازی ۸/۲۷، برقی اجرا ۳۱، برقی طراحی ۲۸، مکانیکی طراحی ۴۴، ترافیک ۵۴)، انتگرالیتی چک سخت (هر شماره دقیقاً یک‌بار)
- public/exams/<id>/pNN.jpg: ۱۳۱ صفحهٔ دفترچه (خاکستری، autocontrast، عرض ۹۰۰، q62، ~۱۲MB) — صفحهٔ کلید از تصاویر مستثنی شد
- src/lib/mhy/official-exams.ts: تایپ OfficialExam + loader کش‌شده + archiveTree (سال→دوره) + groupByDiscipline (ترتیب ثابت رشته‌ها/صلاحیت‌ها) + keyScore (درصد پاسخ درست روی سؤالات مؤثر + نمرهٔ خام رسمی با ۱/۳ منفی)
- exam.tsx بازنویسی بخش رسمی: OfficialArchiveView (سال ← دوره ← رشته با عکس ← صلاحیت ← جزئیات) + KeyExamDetail (کارت مشخصات جلد + هشدار نمرهٔ منفی) + شیت کلید رسمی + PaperView/PaperPager (lazy + prefetch) + KeyExamRunner (سوییچ دفترچهٔ اصلی/پاسخ‌برگ، تایمر رسمی از مشخصات، ذخیرهٔ لحظه‌ای با mode جدید OFFICIAL_KEY، نوار حذف‌شده‌ها) + KeyExamResultView (حلقهٔ درصد، ۴KPI با «حذف کلید»، نمرهٔ خام، پاسخ‌نامهٔ کامل رنگی + کلید کنار پاسخ کاربر، مرور برگه و کلید) — فیکس‌های حین کار: aria فارسی، بازگشت breadcrumb، خروج به ریشه، addAttempt در submit، deselect صحیح گزینه
- store.ts: ExamDraft.mode += "OFFICIAL_KEY" + keyExamId (بدون مهاجرت جدید — v4 حفظ شد)
- workflow: cp db/official-exams.json؛ بامپ V3.7.0 (settings + package.json 0.3.7.0)
- QA: qa_v370.py جدید ۲۶ چک (پیمایش کامل سلسله‌مراتب، مشخصات، کلید، لود واقعی اسکن، رانر/پاسخ‌برگ/حذف ۳۱، پیش‌نویس و بازیابی، کارنامهٔ دقیق ۳/۱/۵۵/۱ + ۲٫۷ از ۵۹ + ٪۵، مرور، نشان برگزار‌شده، بهسازی ۳۰ سؤال، تاریخچه «۳ درست از ۵۹»، بدون pageerror) — روی dev ALL PASS و روی لایو ALL PASS
- رگرسیون روی dev + لایو: qa_v361 (چک‌های آرشیو به‌روز شد) + qa_v360 + qa_v350 — فقط چک نسخهٔ کهنه به‌روز شد — ALL PASS
- بیلد استاتیک موفق (data/ شامل official-exams.json + exams/ ده پوشه)؛ push 48108668 → Deploy V2 demo to GitHub Pages
- وریفای لایو: official-exams.json = ۱۰ آزمون؛ تصویر p01 لایو 200 (94KB)؛ نشان V3.7.0 در چانک 614b58a682bf4cbd؛ وریفای بصری اسکرین‌شات‌های لایو (آرشیو/جزئیات/رانر/کارنامه) — همگی سالم

Stage Summary:
- نسخهٔ V3.7.0 — بخش «آزمون‌های رسمی» با ساختار خواسته‌شدهٔ کاربر (سال ← دوره ← رشته ← صلاحیت ← سوالات) راه‌اندازی شد و دورهٔ خرداد ۱۴۰۴ با هر ۱۰ آزمون ورود به حرفه وارد شد: کلید رسمی عیناً از PDF، مشخصات جلد (تاریخ/تعداد/مدت/سری)، سؤالات حذف‌شدهٔ کلید متمایز، دفترچهٔ اسکن‌شده در اپ (۱۳۱ صفحه)، شبیه‌سازی آزمون با تایمر رسمی و پاسخ‌برگ + ذخیرهٔ لحظه‌ای، و کارنامهٔ تصحیح‌شده با کلید رسمی (درصد پاسخ درست روی سؤالات مؤثر + نمرهٔ خام رسمی با نمرهٔ منفی ۱/۳ طبق تذکرات دفترچه). برای دوره‌های بعدی فقط فایل‌های جدید به build_exam_archive اضافه می‌شود و ساختار سال/دوره خودکار گسترش می‌یابد.

──────────────────────────────────────────────────────────────
## Task 48 — V3.8.0 — رانر تایپی آزمون‌های رسمی (سؤال تایپی + گزینه‌ها زیر سؤال) با حفظ دفترچهٔ تصویری
Date: 1404.12.24
Task ID: 48
Agent: main
Task: «دفترچه سوالات بصورت تصویری عالیه، حفظش کن. ولی وقتی شروع آزمون رو میزنیم سوالات تایپی باشه و گزینه‌ها زیر سوال.»

Work Log:
- تکمیل خط تولید رونویسی سه‌پاسهٔ جلسهٔ قبل (پاس A پایه + پاس B/C با تفکر عمیق، هر صفحه با checkpoint مقاوم به قطعی) و تطبیق نهایی متن‌ها:
  · scripts/audit_pass_local.py — مقایسهٔ محلی A↔B↔C فقط از کش‌ها (بدون شبکه): ۲۰۵ اختلاف واقعی متن (مثل «ساییده‌ان»→«سایه‌بان»)
  · scripts/reconcile_questions.py — قاعدهٔ اکثریت ۲ از ۳ برای صورت سؤال و هر گزینه؛ در اختلاف، پاس تفکری (C>B>A)؛ fig با OR هر سه پاس؛ هر صفحهٔ ناهم‌تعداد → عیناً پاس پایهٔ A (۵ صفحهٔ elec-design)؛ اعتبارسنجی سخت: ۶۰/۶۰ (بهسازی ۳۰/۳۰)، ۴ گزینهٔ پر، بدون تکرار
  · هر ۱۰ آزمون بازنویسی شد (schemaVersion 2، method vision-ocr-3pass-majority) + گزارش db/exam-questions/reconcile-report.json (۴۲۶ اختلاف تطبیق‌شده)
  · وریفای بصری دو صفحهٔ پرخطا با اسکن اصلی: civil-execution p04 (سؤال ۱۳-۱۸) و p02 (سؤال ۱ «سایه‌بان... زاویة ۳۷») — متن تطبیق‌یافته عین چاپ دفترچه
- UI رانر رسمی (V3.8.0، از جلسهٔ قبل) راست‌آزمایی و تکمیل شد: حالت «سؤالات تایپی» پیش‌فرض با صورت سؤال عین رونویسی + ۴ گزینهٔ متنی زیر سؤال (انتخاب/لغو)، سوییچ «دفترچهٔ اصلی» حفظ شد، دکمهٔ «مشاهدهٔ شکل سؤال در دفترچهٔ اصلی» روی سؤال شکل‌دار → پرش به صفحهٔ درست دفترچه از qPage، حالت «پاسخ‌برگ عمومی» فقط وقتی فایل تایپی در دسترس نیست (fallback)، فیکس a11y: aria-label دکمهٔ شکل هم‌املا با متن شد («سؤال»)
- لایهٔ داده: official-exams.ts از قبل آماده بود (fetchExamQuestions با کش آفلاین localStorage mhy-examq-v1 + map سؤال↔صفحه)؛ workflow کپی public/data/exam-questions ✓
- نسخهٔ V3.8.0 (settings + package.json 0.3.8.0)
- QA: qa_v380.py جدید — ۳۲ چک پویا (انتظارها از JSON واقعی کلید/رونویسی محاسبه می‌شود): دکمهٔ شروع تایپی، دفترچهٔ تصویری حفظ‌شده، تایمر رسمی ۱۵۰، صورت سؤال ۱ و ۳ عین رونویسی، ۴ گزینهٔ متنی، انتخاب/لغو، چیپ‌ها، نوار حذف ۳۱، دکمهٔ شکل + پرش به صفحهٔ ۲ دفترچه + برگشت، کش آفلاین، پیش‌نویس/بازیابی، کارنامهٔ دقیق (۲ درست/۱ نادرست/خام ۱٫۷ از ۵۹/٪۳)، مرور تایپی با برچسب پاسخ صحیح، نشان برگزار‌شده، تاریخچه، سناریوی fallback با route.abort — روی dev ALL PASS
- رگرسیون روی dev: qa_v370 (به‌روز: برچسب دکمهٔ تایپی + حذف سوییچ پاسخ‌برگ از جریان اصلی) + qa_v361 + qa_v360 — فقط چک نسخهٔ کهنه به‌روز شد — ALL PASS
- بیلد استاتیک موفق (.next-static/data/exam-questions شامل ۱۰ فایل schema2 + exams/ ده پوشه)

Stage Summary:
- نسخهٔ V3.8.0 — دستور کاربر کامل اجرا شد: «شروع آزمون» حالا رانر تایپی دارد (صورت سؤال عین رونویسی رسمی + گزینه‌ها زیر سؤال) و دفترچهٔ تصویری اسکن هم به‌عنوان «دفترچهٔ اصلی» و برای شکل سؤال‌ها حفظ شده است. کیفیت رونویسی با تطبیق سه‌پاسهٔ اکثریتی بالا برده و دو صفحه به‌صورت بصری با اسکن اصلی وریفای شد؛ اگر فایل تایپی یک آزمون در دسترس نباشد اپ به‌صورت خودکار به دفترچهٔ تصویری + پاسخ‌برگ عمومی برمی‌گردد.

──────────────────────────────────────────────────────────────
## Task 49 — V3.9.0 — دستهٔ دوم آرشیو رسمی: ۶ آزمون جدید خرداد ۱۴۰۴ (عمران محاسبات/نظارت/گودبرداری، معماری اجرا/نظارت، نقشه‌برداری) + برچسب «شروع آزمون»
Date: 1404.12.24
Task ID: 49
Agent: main
Task: «این سوالات رو هم درست کن بزار. و در بخش شروع ازمون - سوالات تایپی فقط بنویس شروع آزمون»

Work Log:
- ورودی: ۶ PDF رسمی کاربر (دابتچهٔ سؤالات + کلید روی آخرین صفحه). جلد همه با رندر و خوانش بصری وریفای شد:
  · عمران (محاسبات) — ۱۴۰۴/۰۳/۰۸، ۶۰ سؤال، ۲۲۰ دقیقه، سری A (211A)
  · عمران (نظارت) — ۱۴۰۴/۰۳/۰۹، ۶۰ سؤال، ۱۵۰ دقیقه، سری A (303A)
  · عمران — گودبرداری (طرح و اجرای گود، بی و سازه نگهبان) — ۱۴۰۴/۰۳/۰۹، ۳۰ سؤال، ۱۲۰ دقیقه، سری F (301F)
  · معماری (اجرا) — ۱۴۰۴/۰۳/۰۸، ۶۰ سؤال، ۱۵۰ دقیقه، سری A (214A)
  · معماری (نظارت) — ۱۴۰۴/۰۳/۰۸، ۶۰ سؤال، ۱۵۰ دقیقه، سری A (209A)
  · نقشه‌برداری — ۱۴۰۴/۰۳/۰۸، ۶۰ سؤال، ۱۴۵ دقیقه، سری A (210A)
- کشف: تاریخ برگزاری در این دوره یکسان نیست (۰۸/۰۹/۱۶ خرداد) → build_exam_archive به examDate به‌ازای هر آزمون ارتقا یافت؛ کارت دوره هر سه تاریخ را با «و» نشان می‌دهد
- کلیدها با parse_key_page (مختصات‌محور) + اعتبارسنجی سخت استخراج شد؛ لیست حذف‌ها با خوانش بصری صفحهٔ کلید تطبیق داده شد:
  محاسبات [۱۲،۱۶،۱۹،۲۲،۲۸،۳۰،۴۱،۴۲،۴۳]، نظارت عمران [۱۹،۲۳]، گودبرداری []، معماری اجرا [۱۴،۲۴،۲۶]، معماری نظارت [۱۱،۲۱،۲۸]، نقشه‌برداری [۱۹،۳۳،۴۹] — ابهام حذف ۳/۳۳ نقشه‌برداری با وریفای بصری به نفع ۳۳ حل شد
- official-exams.json: ۱۰→۱۶ آزمون (۲۱KB)؛ public/exams/<id>/pNN.jpg برای ۶ آزمون جدید (۸۴ صفحهٔ دفترچه، کلید مستثنی)؛QUAL_ORDER به «اجرا، نظارت، طراحی، محاسبات، گودبرداری، بهسازی» گسترش یافت؛ ترتیب رشته‌ها CIVIL→ARCH→ELEC→MECH→URBAN→SURV→TRAFFIC از قبل آماده بود
- رونویسی تایپی سه‌پاسه (A پایه + B/C تفکری با checkpoint مقاوم به قطعی؛ ۸۴ صفحه × ۳):
  · حین کار: ۴29 طولانی API vision (~۱ ساعت) با حلقهٔ پایش عبور شد؛ کارهای بدون وابستگی (QA، بامپ، پیش‌رندر ۳۰۰dpi) در فاصلهٔ انتظار انجام شد
  · درس‌آموختهٔ مهم: اجرای بدون --only فایل‌های schema2 ده آزمون قدیمی را با merge پاس-A بازنویسی کرد → فوراً از git بازیابی شد؛ از این پس merge فقط با --only برای آزمون‌های جدید
  · دو صفحهٔ «مسئلهٔ مشترک» (legend شکل): معماری-اجرا p02 (سربرگ ۱۲ قلمی سؤالات ۱-۶) و معماری-نظارت p10 (سربرگ سؤالات ۴۸-۵۱) — سربرگ‌ها حذف و زیرسؤال‌ها نگه داشته شد (fig=True)؛ qPage سؤالات ۱-۶ اجرا → صفحهٔ ۲ و ۵۰-۵۱ نظارت → صفحهٔ ۱۰ اصلاح شد تا پرش «مشاهدهٔ شکل» به صفحهٔ شکل مشترک برود
  · reconcile سه‌پاسه برای هر ۱۶ آزمون بازتولید شد (۶۵۴ اختلاف تطبیق‌شده در گزارش)؛ فایل‌های قدیمی بایت‌به‌بایت IDENTICAL (فقط timestamp) — idempotency تأیید شد
  · وریفای بصری رونویسی: محاسبات p02 (خرپا ۴L/۳L+۳L، تیر سه‌دهانهٔ EI/2EI، قاب چهاردهانه با گزینه‌های qL²/24…) عین چاپ دفترچه
- UI: دکمهٔ شروع در جزئیات آزمون رسمی از «شروع آزمون — سؤالات تایپی» به «شروع آزمون» (دستور صریح کاربر)؛ aria-label هم‌املا؛ سوییچ داخلی رانر («سؤالات تایپی»/«دفترچهٔ اصلی») و fallback پاسخ‌برگ دست‌نخورده
- نسخهٔ V3.9.0 (settings + package.json 0.3.9.0)
- QA: qa_v390.py جدید — ۳۰ چک پویا (کارتهای رشته با صلاحیت‌های جدید، جزئیات گودبرداری/نقشه‌برداری/معماری-اجرا با مشخصات و حذف‌ها، سناریوی کامل E2E تایپی روی معماری-اجرا: رونویسی/۴ گزینه/انتخاب‌ولغو/چیپ‌ها/نوار حذف/پرش شکل به صفحهٔ ۲/پیش‌نویس/کارنامهٔ پویا ۲درست-۱نادرست-خام ۱٫۷ از ۵۷/مرور تایپی/تاریخچه) — دو فیکس حین کار: گام خروج از مرور + انتظار تاریخ که در فهرست صلاحیت‌ها نیست — روی dev ALL PASS
- رگرسیون روی dev + لایو: qa_v380 + qa_v370 (انتظارهای ۱۰→۱۶ آزمون، ۳ تاریخ دوره، رشته‌های جدید) + qa_v361 + qa_v360 (بامپ انتظار نسخه) — همگی ALL PASS
- بیلد استاتیک موفق (.next-static/data ۳۱ فایل + exam-questions ۱۷ + exams/ ۱۶ پوشه ۲۰MB)؛ push fc21712d → Deploy V2 demo to GitHub Pages موفق
- وریفای لایو: official-exams.json = ۱۶ آزمون با مشخصات درست؛ ۶ فایل تایپی schema2 + تصاویر p01/p02 لایو ۲۰۰؛ مارکر V3.9.0 در چانک f1953c89f308b2d1؛ qa_v390/qa_v380/qa_v370/qa_v361/qa_v360 روی لایو همگی ALL PASS

Stage Summary:
- نسخهٔ V3.9.0 — آرشیو آزمون‌های رسمی دورهٔ خرداد ۱۴۰۴ کامل شد: هر ۱۶ آزمون (۱۰ قبلی + ۶ جدید عمران محاسبات/نظارت/گودبرداری، معماری اجرا/نظارت و نقشه‌برداری) با کلید رسمی وریفای‌شده بصری، مشخصات جلد (تاریخ مخصوص هر آزمون)، دفترچهٔ تصویری اسکن‌شده و رونویسی تایپی سه‌پاسهٔ اکثریتی (۳۳۰ سؤال جدید؛ ۹۹۰ سؤال مجموع) — شروع آزمون حالا با دکمهٔ سادهٔ «شروع آزمون» رانر تایپی را باز می‌کند و ساختار صفحه‌های «مسئلهٔ مشترک» دفترچه‌ها هم درست نگاشت شد. برای دوره‌های بعدی فقط ورودی جدید به EXAMS اضافه می‌شود.

──────────────────────────────────────────────────────────────
## Task 50 — V3.10.0 — دستهٔ سوم آرشیو رسمی: دورهٔ دی ۱۴۰۴ (۹ آزمون) با کلید رسمی + دفترچهٔ تصویری؛ (مرحلهٔ ۱ — رونویسی تایپی در جریان)
Date: 1404.12.24
Task ID: 50
Agent: main
Task: «این آزمون هارو هم درست کن و مرتب بزار» — ۹ PDF کلید/دفترچهٔ دی‌ماه ۱۴۰۴ کاربر.

Work Log:
- ورودی: ۹ PDF رسمی دی ۱۴۰۴ (عمران اجرا/محاسبات/نظارت/بهسازی، برق اجرا/طراحی/نظارت، ترافیک، شهرسازی) — دفترچهٔ اسکن + کلید روی آخرین صفحه
- کلیدهای ۶ فایل با لایهٔ متنی با parse_key_page استخراج و با متن پیام کاربر تطبیق داده شد (۰ ناهماهنگی؛ mismatch ظاهری q49 نظارت = تایپ پیام بود):
  اجرا [حذف ۲۷،۲۹،۵۶]، محاسبات [۴۹]، نظارت [۲۰،۳۹،۴۸،۵۰]، بهسازی [۳،۷،۱۶]، ترافیک [۲۴،۳۳،۳۶،۳۹]، شهرسازی [۳۷،۵۸]
- سه فایل برق کلیدِ «تصویری» دارند (بدون لایهٔ متنی) → استخراج با vision + خوانش دستی؛ ۱۴ سلولِ اختلافی با کراپ ردیف‌محورِ شبکه‌بندی‌شده (تشخیص گلیف ستون پاسخ + شمارهٔ سؤال داخل کراپ، ۳۰ گلیف = ۳۰ ردیف تأیید) حل قطعی شد:
  برق-اجرا ۴۴→۳، ۴۵→۲، ۵۳→۴، ۵۴→۱، ۵۷→۱، ۵۹→۲، ۶۰→۱ (و ۳۱→۱، ۳۹→۳)؛ برق-طراحی ۳۱→۱، ۵۰→۳، ۵۳→۳، ۵۴→۴ — کلیدها literal در build_exam_archive
- مشخصات جلدها بصری وریفای شد (شیت تماسی + بزرگ‌نمایی تاریخ/مدت): همه «تستی»؛ تاریخ‌ها ۱۴۰۴/۱۰/۰۴ (ترافیک، شهرسازی، اجرا، محاسبات، برق اجرا، برق نظارت) و ۱۴۰۴/۱۰/۰۵ (بهسازی، نظارت عمران، برق طراحی)؛ کد دفترچه ۲۰۸E/۲۰۷A/۲۱۵A/۳۰۲F/۲۱۱A/۳۰۳A/۲۱۷A/۳۰۶A/۲۱۳A؛ مدت: ترافیک و شهرسازی ۱۲۵، بهسازی ۱۲۰، محاسبات و برق طراحی ۲۲۰، بقیه ۱۵۰؛ بهسازی ۳۰ سؤال، بقیه ۶۰
- build_exam_archive.py ارتقا یافت: فیلدهای year/period/periodOrder به‌ازای هر آزمون (خرداد=۱، دی=۲) + پشتیبانی literalKey برای کلیدهای تصویری → official-exams.json: ۱۶→۲۵ آزمون (۳۶KB)؛ ۱۳۸ صفحهٔ دفترچهٔ دی رندر شد (public/exams/1404-dey-*/pNN.jpg، ۱۴MB)؛ اعتبارسنجی انتگرالیتی کامل (هر شماره دقیقاً یک‌بار)
- خط تولید رونویسی تایپی (پاس A/B/C + reconcile) برای ۹ آزمون دی راه‌اندازی شد؛ API vision از ~۱۸:۳۰ تا ~۲۱:۰۰+ با ۴29 طولانی مواجه بود → درایورهای چک‌پوینت‌دار (run_chain_dey.sh) در پس‌زمینه ادامه می‌دهند؛ تا زمان آماده‌شدن فایل‌های تایپی، «شروع آزمون» دی‌ها به fallback رسمی (دفترچهٔ اصلی + پاسخ‌برگ عمومی) می‌رود — ۳۰/۳۱ صفحهٔ اول پاس A از قبل کش شد
- فیکس رگرسیون واقعی: مرور برگهٔ آزمون‌های بدون فایل تایپی از V3.8.0 به‌جای «پاسخ‌برگ» در حالت «دفترچهٔ سؤالات» باز می‌شد → exam.tsx: در نبود فایل تایپی، مرور (isReview) به پاسخ‌برگ می‌رود و شروع تازه به دفترچهٔ اصلی
- نسخهٔ V3.10.0 (settings + package.json 0.3.10.0)
- QA: qa_v3100.py جدید — ۳۱ چک دوحالته (حالت تایپی وقتی فایل رونویسی موجود است / حالت fallback تا آن‌هنگام): کارت ۲۵ آزمونی، دو دورهٔ سال ۱۴۰۴، کارت دی (۹ آزمون · دو تاریخ)، رشته‌های دی، جزئیات اجرا/ترافیک/شهرسازی/برق با حذف‌ها، E2E کامل fallback (دفترچهٔ اسکن، پاسخ‌برگ ۳ پاسخ، حذف ۲۷، پیش‌نویس/بازیابی، کارنامهٔ پویا ۲/۱ — خام ۱٫۷ از ۵۷ — ٪۴، مرور برگه، نشان برگزارشده، تاریخچه) — روی dev ALL PASS
- رگرسیون روی dev: qa_v390 + qa_v380 + qa_v370 (انتظارهای ۱۶→۲۵ آزمون و «۲ دورهٔ برگزاری») + qa_v361 + qa_v360 (بامپ نسخه) — همگی ALL PASS
- بیلد استاتیک موفق (exams/ ۲۵ پوشه ۳۲MB + official-exams.json ۲۵ آزمون)؛ push aef81b6b → Deploy V2 demo to GitHub Pages موفق
- وریفای لایو: official-exams.json = ۲۵ آزمون (۹ دی)؛ p01 اجرا و p18 شهرسازی لایو ۲۰۰؛ مارکر V3.10.0 در چانک 5fb963e29319a147؛ qa_v3100 + qa_v390 + qa_v370 + qa_v361 روی لایو همگی ALL PASS

Stage Summary:
- نسخهٔ V3.10.0 (مرحلهٔ ۱) — هر ۹ آزمون دورهٔ دی ۱۴۰۴ با کلید رسمی عیناً از PDF (سه کلید تصویری برق با خوانش شبکه‌بندی‌شدهٔ ردیف‌ها وریفای قطعی شد)، مشخصات جلد بصری‌وریفای، دفترچهٔ اسکن‌شدهٔ کامل در اپ و تصحیح با نمرهٔ منفی ۱/۳ وارد آرشیو شد؛ ساختار سال → دوره (خرداد، دی) → رشته → صلاحیت حفظ شد و مرور برگهٔ آزمون‌های بدون رونویسی هم درست به پاسخ‌برگ می‌رود. رونویسی تایپی دی‌ها با همان خط تولید سه‌پاسه در جریان است و با آماده‌شدن هر فایل، «شروع آزمون» همان مسیر تایپی (صورت سؤال + گزینه‌ها زیر سؤال) را باز می‌کند.

──────────────────────────────────────────────────────────────
## Task 51 — V3.11.0 — دستهٔ دوم دورهٔ دی ۱۴۰۴: ۷ آزمون جدید (گودبرداری، معماری اجرا/نظارت، مکانیکی اجرا/طراحی/نظارت، نقشه‌برداری) — کل دورهٔ دی ۱۶ آزمون شد
Date: 1404.12.25
Task ID: 51
Agent: main
Task: «رونویسی دی‌ها را ادامه بده . این فایل هارو هم بزار . و اگر سیستم قطع شد و یا خاموش شد تو کارتو ادامه بده.» — ۷ PDF رسمی دی ۱۴۰۴ (دفترچه + کلید در آخرین صفحه).

Work Log:
- هم‌گام‌سازی مخزن: شاخهٔ محلی عقب‌مانده بود (main در V3.7.0) در حالی‌که origin/main تا V3.10.0 جلوتر بود و درخت کاری همان محتوا را داشت → با مقایسهٔ هش تک‌تک فایل‌های تغییریافته/بینام‌گذاری با origin/main (همه byte-identical) اعتبارسنجی و سپس reset --hard امن انجام شد؛ کش‌های OCR محلی (پاس A ناقص ۳ آزمون دی) حفظ شد.
- کلیدهای ۶ فایل متنی با پارس هندسی pdfplumber استخراج شد؛ ۵ سلول سه‌گلیفی CID (گودبرداری ۳/۱۰/۲۸، مکانیک-طراحی ۳، مکانیک-نظارت ۳۰) و حذف‌های معماری (اجرا ۵۲، نظارت ۴۳/۵۴) با کراپ بزرگ‌نمایی ×۴ و خوانش بصری قطعی شدند — همگی «حذف».
- نقشه‌برداری کلید تصویری دارد (بدون لایهٔ متنی) → خوانش مستقل بصری کل جدول ۶۰ سطر: ۵۹ پاسخ + س۸ حذف.
- چک‌تقاطع خودکار سطر‌به‌سطر کلیدها با رونویسی پیوست کاربر (اسکریپت dey2_key_crosscheck.py): ۷/۷ OK (فقط تفاوت گلیف معکوس فذح/حذف که نرمال شد).
- مشخصات جلد هر ۷ فایل بصری خوانده شد: گودبرداری ۱۴۰۴/۱۰/۰۵ (۳۰ سؤال، ۱۲۰ دقیقه، سری F، کد 301F)؛ معماری اجرا/نظارت ۱۰/۰۴ (۶۰، ۱۵۰، A، 214A/209A)؛ مکانیکی اجرا ۱۰/۰۴ (۶۰، ۱۵۰، A، 216A)؛ مکانیکی طراحی ۱۰/۰۵ (۶۰، ۲۲۵ دقیقه — با بزرگ‌نمایی از ۲۲۰ تفکیک شد، A، 305A)؛ مکانیکی نظارت ۱۰/۰۴ (۶۰، ۱۵۰، A، 212A)؛ نقشه‌برداری ۱۰/۰۴ (۶۰، ۱۹۵ دقیقه، A، 210A).
- build_exam_archive.py: ۷ ورودی جدید + حالت افزایشی --only (ادغام با آرشیو موجود بدون رندر مجدد ۲۵ آزمون قبلی) → official-exams.json: ۲۵→۳۲ آزمون (۴۶KB)؛ ۸۸ صفحهٔ دفترچهٔ جدید رندر شد (public/exams/1404-dey-*/، ۷.۱MB)؛ انتگرالیتی‌چک کامل (هر شماره دقیقاً یک‌بار).
- درایورهای رونویسی (run_passA_dey2/run_passBC_dey) به فهرست داینامیک از آرشیو (۱۶ آزمون دی) ارتقا یافتند؛ زنجیرهٔ سه‌پاسه (run_chain_dey.sh، بودجهٔ ۱۲ ساعت) در پس‌زمینه راه‌اندازی شد — با چک‌پوینت هر صفحه؛ حین کار API vision با 429 طولانی مواجه بود و پاس‌ها با بک‌آف ادامه می‌دهند.
- وظیفهٔ نگهبان cron (هر ۸ ساعت) ساخته شد: در قطع/خاموشی، زنجیره را از همان‌جا ادامه می‌دهد و پس از CHAIN-COMPLETE نهایی‌سازی (reconcile سه‌پاسه + QA + بیلد + دیپلوی V3.12.0 + worklog) را خودکار انجام می‌دهد — طبق دستور صریح کاربر.
- نسخهٔ V3.11.0 (settings + package.json 0.3.11.0)
- QA: qa_v3110.py جدید — ۲۸ چک (کارت دورهٔ دی «۱۶ آزمون · دو تاریخ»، کارت رشته‌ها عمران ۵/معماری ۲/مکانیکی ۳/نقشه‌برداری ۱، جزئیات ۷ آزمون جدید با حذف‌ها و مدت‌ها، دفترچهٔ تصویری گودبرداری، برچسب دقیق «شروع آزمون»، E2E فال‌بک روی گودبرداری با کارنامهٔ پویا ۲/۱ — خام ۱٫۷ از ۲۷ — ٪۷، پیش‌نویس/بازیابی، مرور، نشان برگزارشده، تاریخچه) — روی dev ALL PASS
- رگرسیون روی dev: qa_v3100 (۲۷) + qa_v390 (۳۱) + qa_v380 (۳۲) + qa_v370 (۲۸ — انتظار شمار آزمون‌ها پویا شد) + qa_v361 (۲۹) + qa_v360 (۸۰) — همگی ALL PASS؛ سه فیکس حین کار: انتظار نسخه/شمار آزمون‌ها پویا از سورس/آرشیو خوانده می‌شود، ایمپورت Path، و بازتولید public/data برای dev (همان گام workflow).
- بیلد استاتیک موفق (data/ ۳۲ فایل + exam-questions ۱۷ + exams/ ۳۲ پوشه ۴۰MB)

Stage Summary:
- نسخهٔ V3.11.0 — دورهٔ دی ۱۴۰۴ با ۷ آزمون جدید کامل شد و حالا هر ۱۶ آزمون دورهٔ دی (هم‌تراز خرداد) در آرشیو است: کلیدهای رسمی با وریفای بصری سلول‌به‌سلول (حذف‌های سه‌گلیفی CID و معماری)، چک‌تقاطع خودکار با رونویسی پیوست کاربر، مشخصات جلد (تاریخ/مدت/سری/کد) و دفترچهٔ اسکن‌شدهٔ ۸۸ صفحه‌ای. رونویسی تایپی ۱۶ آزمون دی با همان خط تولید سه‌پاسه در پس‌زمینه در جریان است و «شروع آزمون» دی‌ها تا آماده‌شدن هر فایل به‌صورت خودکار از حالت فال‌بک (دفترچه + پاسخ‌برگ) به رانر تایپی می‌رود؛ نگهبان زمان‌بندی‌شده هم تداوم کار را در برابر قطعی تضمین می‌کند.

──────────────────────────────────────────────────────────────
## Task 52 — V3.12.0 — رونویسی تایپی کامل دورهٔ دی ۱۴۰۴: «شروع آزمون» هر ۱۶ آزمون دقیقاً مثل خرداد (صورت سؤال + ۴ گزینه زیر سؤال) در کنار دفترچهٔ تصویری
Date: 1404.12.26
Task ID: 52
Agent: main
Task: «سوالات دوره دی ماه ۱۴۰۴ هم مثل دوره خرداد باشه . دفترچه سوالات باشه ولی وقتی شروع ازمون میزنیم سوالات متنی باشه . دقیقا مثل دوره خرداد باشه فرمتش.» + «هنوزم همونطوره . به کارت ادامه بده و قطع نشو . درست کن ایرادشو»

Work Log:
- بازیابی مخزن پس از recycle سندباکس: refs گیت به V3.7.0 برگشته بود درحالی‌که origin/main تا V3.11.0 جلوتر بود؛ مقایسهٔ هش فایل‌به‌فایل وریفای و reset ترکیبی امن به 952afeac انجام شد — همهٔ آرتیفکت‌های محلی (چک‌پوینت‌های OCR، فایل‌های سوالات، بامپ V3.12) دست‌نخورده ماند. فیکس باگ زنجیره (پنجرهٔ tail 12→45 که نشانگر ALL-PAGES-DONE را می‌بلعید و پاس A را حلقهٔ بی‌پایان می‌کرد) + هم‌راستاسازی qa_v3100 با حالت تایپی هر schemaVersion — کامیت f2c20879.
- پاس اول رونویسی (خط تولید سه‌پاسهٔ رسمی) هر ۲۲۶ صفحهٔ ۱۶ آزمون دی تکمیل شد؛ پاس‌های تفکری B (۲۰/۲۲۶) با محدودیت نرخ API در جریان مانده و به‌صورت چک‌پوینتی ادامه دارد.
- reconcile سه‌پاسه روی کل آرشیو: با کش پاس A کاملِ دی + پاس‌های موجود، فایل تایپی هر ۳۲ آزمون (۱۶ خرداد + ۱۶ دی) با schemaVersion 2 تولید شد — دو اصلاح جراحی رونویسی: elec-design (باکس «مسئلهٔ تقاضای برق» که سؤال مستقل گرفته بود → ادغام در صورت سؤال ۳۲، ۶۱→۶۰) و arch-supervision (صفحهٔ مسئلهٔ شکل‌دار ۵۷/۵۸ دوبار تکراری → صفحه خالی و ادغام متن مسئله در هر دو صورت + fig=true)؛ postfix نگاشت qPage سؤال‌های شکل‌دار به صفحهٔ شکل (scripts/postfix_dey_figpages.py، idempotent برای اجراهای بعدی reconcile).
- وریفای داده: هر ۱۶ فایل دی در db و public/data — schemaVersion 2، شمار دقیق ۳۰/۶۰، بدون گزینهٔ خالی/تکراری؛ خوردادها فقط timestamp (بدون تغییر محتوا).
- QA روی dev: qa_v3110 (۳۰ چک — این بار مسیر E2E گودبرداری «تایپی» اجرا شد: صورت سؤال عین رونویسی، ۴ گزینهٔ متنی زیر سؤال، کش آفلاین mhy-examq-v1، مرور، کارنامهٔ پویا ۲/۱) + رگرسیون qa_v3100 (۳۵) + qa_v390 (۳۱) + qa_v380 (۳۲) + qa_v370 (۲۸) + qa_v361 (۲۹) + qa_v360 (۸۰) — جمعاً ۲۶۵ چک ALL PASS؛ tsc بدون خطای src.
- بیلد استاتیک موفق (exam-questions ۳۲ فایل شامل ۱۶ دی در data/ خروجی)؛ دیپلوی به GitHub Pages و وریفای لایو انجام شد.
- نسخهٔ V3.12.0 (settings + package.json 0.3.12.0)

Stage Summary:
- نسخهٔ V3.12.0 — «شروع آزمون» در هر ۱۶ آزمون دورهٔ دی ۱۴۰۴ الان دقیقاً مثل دورهٔ خرداد است: صورت سؤال تایپی (عین دفترچهٔ رسمی) با ۴ گزینهٔ متنی زیر سؤال، تایمر رسمی همان آزمون، سؤال‌های شکل‌دار با دکمهٔ «مشاهدهٔ شکل سؤال در دفترچهٔ اصلی» (نگاشت به صفحهٔ شکل)، سؤال‌های حذف‌شدهٔ کلید با نوار «حذف»، کش آفلاین و پیش‌نویس/بازیابی — و دفترچهٔ تصویری اسکن‌شده هم مثل قبل کامل در دسترس است. کیفیت متن سؤال‌ها با تکمیل پاس‌های تفکری B/C (چک‌پوینتی و در جریان) به‌صورت خودکار با reconcile سه‌پاسه بهبود و مجدداً دیپلوی می‌شود.

## Task 53 — V3.13.0 — پنل مدیریت دسکتاپ (Admin Dashboard): ویرایش همهٔ بخش‌ها + آپلود آزمون با OCR خودکار، وصل مستقیم به داده‌های اپ (فقط محلی؛ در نسخهٔ منتشرشده موجود نیست)

**خواستهٔ کاربر:** یک نرم‌افزار دسکتاپ مثل داشبورد مدیریت وب‌سایت‌ها که مستقیم به اپ وصل باشد: ویرایش/کم‌وزیاد هر بخش، آپلود فایل آزمون و تبدیل خودکار به متن، تعویض تصاویر.

**معماری:**
- `src/app/admin/page.tsx` — پنل فارسی RTL با تم سبز اپ؛ ۶ تب: داشبورد / آزمون‌ها / آپلود آزمون (OCR) / اخبار / محتوای درس‌ها / انتشار. فقط روی dev محلی (localhost:3000/admin).
- `src/app/api/admin/*` — ۸ route handler: bootstrap (آمار)، exams (متادیتا/کلید/حذف)، questions (ذخیرهٔ سؤالات تایپی با اعتبارسنجی سخت + همگام‌سازی questionCount)، pages (جایگزینی/افزودن/حذف تصویر دفترچه با sharp + اصلاح خودکار نگاشت qPage)، ocr (آپلود PDF → ثبت آزمون → رندر دفترچه → شروع پاس A چک‌پوینتی در پس‌زمینه + وضعیت/zaman + rerun A/B/C/reconcile/merge)، news، content (ویرایش JSON فایل‌های مبحث/راهنما/آیین‌نامه با بکاپ خودکار در db/backups/)، deploy (کامیت+push → GitHub Actions بیلد و انتشار).
- انتخاب‌گر پایتون هوشمند (pythonBin) برای محیط‌هایی که PATH به venv اشاره نمی‌کند.
- workflow: `src/app/admin` هم مثل `src/app/api` در بیلد استاتیک stash می‌شود — پنل هرگز به GitHub Pages نمی‌رود (تست‌شده در بیلد محلی).
- اسکریپت‌های جدید: scripts/admin_render_pages.py، scripts/admin_deploy.sh، scripts/qa_v3130_admin.py.

**قابلیت کلیدی OCR در پنل:** آپلود PDF دفترچهٔ جدید → صفحه‌شماری با pypdfium2 → رندر صفحات دفترچه در public/exams/<id>/ → ثبت در آرشیو → شروع خودکار رونویسی سه‌مرحله‌ای (همان خط تولید V3.8-3.12 با چک‌پوینت مقاوم به قطعی) → نمایش زندهٔ پیشرفت پاس A/B/C + لاگ → بعد از اتمام، کلید سؤالات را در ویرایشگر ثبت می‌کنید و آزمون «شروع آزمون» تایپی مثل بقیه می‌شود.

**QA:** qa_v3130_admin ۳۹/۳۹ PASS (چرخهٔ کامل آپلود PDF آزمایشی ۲ صفحه‌ای → ثبت → رندر → وضعیت → حذف کامل؛ کلید/سؤالات/صفحات/اخبار/محتوا/اعتبارسنجی‌ها؛ همهٔ تغییرات موقت با بکاپ بازیابی). رگرسیون اپ روی dev: qa_v3110 31/31 + qa_v3100 35/35 + qa_v390 31/31 + qa_v370 28/28 + qa_v361 29/29 + qa_v360 80/80 — جمعاً ۲۷۳ چک ALL PASS. (نکتهٔ محیطی: public/data در dev پاک‌شده بود و باعث fail ظاهری QAهای اپ می‌شد؛ با sync کامل دوباره همه پاس شد.)
- بیلد استاتیک محلی با stash (عین CI) موفق؛ بدون /admin در خروجی؛ ۳۳ فایل exam-questions در data/؛ نسخهٔ V3.13.0 در باندل.

**نسخه:** package.json 0.3.13.0 + settings APP_VERSION «V3.13.0 · Build ۱۴۰۴.۱۲». دیپلوی: push → GitHub Actions → وریفای لایو.

**افزودن ۱۴۰۴.۱۲.۲۶ (دسترسی به پنل از داخل اپ + بهسازی‌ها):**
- کاربر گزارش کرد `localhost:3000/admin` باز نمی‌شود — علت: سرور داخل سندباکس است و از مرورگر کاربر مستقیم در دسترس نیست؛ راه درست، پنل پیش‌نمایش (Preview) است که فقط پورت ۳۰۰۰ را منتشر می‌کند.
- نقطهٔ ورود dev-only به پنل اضافه شد: در «تنظیمات ← درباره» ردیف «پنل مدیریت (فقط محلی)» (آیکون LayoutDashboard) با `router.push("/admin")` — گیت‌شده با `process.env.NODE_ENV === "development"`؛ در بیلد استاتیک حذف می‌شود و هرگز به نسخهٔ منتشرشده نمی‌رسد (در بیلد محلی تأیید شد).
- رفع ۳ خطای تایپ در API ادمین (`_lib.ts` pid؟؟۰، تایپ آرایهٔ pages، generatedAt در questions) — tsc اپ اکنون بدون خطای src.
- همگام‌سازی کامل public/data برای dev (۳۳ exam-questions + ۲۵ structure + regulations و…) — QAهای مبحث‌ها بدون آن شکست ظاهری می‌خوردند.
- QA مجدد پس از تغییرات: qa_v3130_admin ۳۹/۳۹ + qa_v3110 + qa_v3100 + qa_v390 + qa_v370 + qa_v361 + qa_v360 — همه ALL PASS؛ بیلد استاتیک مجدد سالم (بدون /admin، ۳۳ فایل سؤال، V3.13.0).

**افزودن ۲ — ۱۴۰۴.۱۲.۲۶ (فرم آپلود پنل: هر ۱۲ ماه + صلاحیت‌های رسمی هر رشته):**
- خواستهٔ کاربر: «دوره کلاً ۶ ماه است، ۶ ماه بقیه را هم بگذار» + «در صلاحیت‌ها گزینه‌های موجود دیگر را هم اضافه کن؛ مثلاً ترافیک تک‌صلاحیتی است، عمران گود دارد، پی دارد».
- فهرست دوره از ۶ ماه به هر ۱۲ ماه شمسی گسترش یافت (فروردین…اسفند) در هر دو فرم «ویرایش آزمون» و «آپلود دفترچه»؛ PERIOD_SLUG (farvardin/ordibehesht/mordad/aban/azar/bahman اضافه شد) و PERIOD_ORDER تقویمی برای periodOrder آزمون‌های جدید.
- صلاحیت‌ها از فهرست تخت به نگاشت رشته→صلاحیت‌های رسمی تبدیل شد (QUALIFICATIONS_BY_DISCIPLINE): عمران = اجرا/نظارت/محاسبات/گودبرداری/بهسازی و بازسازی/پی(PILE جدید)؛ معماری و تاسیسات مکانیکی/برقی = اجرا/نظارت/طراحی؛ ترافیک/شهرسازی/نقشه‌برداری = تک‌صلاحیت (گزینهٔ «تک‌صلاحیت»، ذخیرهٔ null). برچسب رشته‌ها هم با آرشیو هم‌تراز شد (تاسیسات مکانیکی/تاسیسات برقی، کد SURV برای نقشه‌برداری). با تغییر رشته، صلاحیت به اولین گزینهٔ همان رشته ریست می‌شود.
- بک‌اند: route exams/create صلاحیت خالی را می‌پذیرد (null) و officialTitle بدون صلاحیت می‌سازد؛ route ocr شناسهٔ ۳بخشی برای تک‌صلاحیت‌ها می‌سازد (مثل 1403-farvardin-traffic) و periodOrder تقویمی می‌دهد؛ کد CALC (نه CALCULATION) مطابق آرشیو.
- تست دستی E2E: ساخت آزمون تک‌صلاحیت 1403-farvardin-traffic (qualification null، periodOrder 1) و حذف تمیز — موفق. tsc بدون خطای src.
- QA: qa_v3130_admin ۳۹/۳۹ + qa_v3110 ALL PASS؛ بیلد استاتیک با stash مجدد سالم.

──────────────────────────────────────────────────────────────
## Task 54 — V3.13.1 — ارتقای کیفیت متن سؤال‌های دی ۱۴۰۴: reconcile سه‌پاسه با اکثریت A+B (پاس C در جریان)
Date: 1404.10.06
Task ID: 54
Agent: main (نگهبان cron 587403)
Task: ادامهٔ برنامهٔ کیفیت رونویسی دی ۱۴۰۴ (فاز دومِ برنامهٔ کیفیتِ پس از V3.12.0) — بالابردن دقت متن ۱۶ آزمون دی با پاس‌های تفکری.

Work Log:
- پاس B (تفکری) برای کل ۱۶ آزمون دی کامل شد: ۲۲۶/۲۲۶ صفحهٔ دفترچه با OCR تفکری چک‌پوینتی (برش‌های مقاوم در چند نوبت نگهبان).
- پاس C: ۶۶/۲۲۶ صفحه تا این نوبت؛ ادامهٔ آن به‌خاطر محدودیت نرخ پلتفرم (429 پایدار ~۸ ساعت) به نوبت‌های بعدی واگذار شد — چک‌پوینت‌ها حفظ شده و reconcile با کش ناقص C سازگار است.
- reconcile سه‌پاسه روی آرشیو: ۱٬۳۸۵ اختلاف متن تطبیق داده شد (اکثریت A/B یا ترجیح پاس تفکری B)؛ نتیجه: یکدستی تایپوگرافی فارسی با دورهٔ خرداد (ویرگول «،»، ارقام فارسی «۱/۲»، نیم‌فاصله‌ها) + اصلاح واژه‌ای صفحات اختلافی؛ صفحات fallback→A: صفر؛ هر ۱۶ آزمون ۳۰/۶۰ سؤال، ۴ گزینهٔ پر، بدون تکرار واقعی، qPage کامل.
- postfix qPage (arch-supervision س۵۷/۵۸) مجدداً اعمال شد؛ db و public/data هم‌ارز (db==pub برای هر ۱۶).
- کشف مهم برای نوبت‌های بعدی: «ocr_exam_questions.py --check» فقط اعتبارسنج نیست — merge_exam را اجرا و فایل‌ها را از کش پایهٔ A با schemaVersion=1 بازنویسی می‌کند؛ بعد از reconcile نباید اجرا شود (در این نوبت ۱۲ فایل را برگرداند که با reconcile مجدد ترمیم شد).
- حادثهٔ محیطی: recycle سندباکس در میانهٔ نوبت public/data را به قبل برگرداند (mabhas/news 404 و شکست ظاهری qa_v361/v360) — همگام‌سازی کامل workflow مجدد اجرا و هر دو ALL PASS شدند.
- QA نهایی: qa_v3130_admin ۳۹/۳۹ + qa_v3110 + qa_v3100 + qa_v390 + qa_v380 + qa_v370 + qa_v361 + qa_v360 — همه ALL PASS.
- نسخه: package.json 0.3.13.1 + settings «V3.13.1 · Build ۱۴۰۴.۱۰».

Stage Summary:
- V3.13.1 — متن تایپی هر ۱۶ آزمون دی اکنون حاصل اجماع A+B (تفکری) است؛ پس از تکمیل پاس C و CHAIN-COMPLETE، reconcile مجدد (اکثریت کامل سه‌پاسه) و دیپلوی نهایی انجام می‌شود.

──────────────────────────────────────────────────────────────
## Task 55 — V3.13.2 — ثبت دورهٔ آبان ۱۴۰۳: ۱۰ آزمون رسمی با کلید رسمی و دفترچهٔ اسکن (مثل ۱۴۰۴)
Date: 1404.10.06
Task ID: 55
Agent: main (درخواست مستقیم کاربر)
Task: کاربر ۱۰ فایل PDF دورهٔ آبان ۱۴۰۳ را فرستاد و خواست «این فایل‌ها هم مثل آزمون ۱۴۰۴ دورهٔ اول و دوم درست شوند».

Work Log:
- کشف: فایل‌های v2 فقط «کلید» نیستند — دفترچه‌های کامل اسکن‌شده‌اند (جلد + تذکرات + سؤالات + پاسخ‌برگ + صفحهٔ کلید در آخر). کل ۱۶۰ صفحهٔ ۱۰ دفترچه رندر و در public/exams/1403-aban-*/ ذخیره شد (سبک ۱۴۰۴: عرض ~900px).
- کلید رسمی: فایل‌ها اسکن بدون لایهٔ متنی‌اند؛ متن OCR پیوست کاربر مبنا شد. سطرهای عادی «شماره/پاسخ/شماره/پاسخ» و سطرهای «حذف» با قاعدهٔ وارسته (هر دو تفسیر LTR ستونی و وارونهٔ RTL نتیجهٔ یکسان) — اعتبارسنجی ساختاری کامل (شمارهٔ راست ∈ 1..30، چپ ∈ 31..60، پوشش ۱..N بدون تکرار). وریفای بصری صفحهٔ کلید ۳ آزمون (برق-اجرا کامل، ترافیک و عمران-نظارت با تمام ۹ سطر حذف‌دار) — تطابق ۱۰۰٪.
- مشخصات جلد هر ۱۰ دفترچه از تصویر جلد خوانده شد: تاریخ برگزاری ۱۴۰۳/۰۸/۱۴ (برق-اجرا)، ۱۷/۰۸ (برق-نظارت، ترافیک، شهرسازی، عمران-اجرا، عمران-محاسبات)، ۱۸/۰۸ (برق-طراحی، بهسازی، گودبرداری، عمران-نظارت)؛ مدت از جلد (ترافیک ۱۶۵ دقیقه، برق-طراحی ۲۲۵، عمران-محاسبات ۲۲۰، شهرسازی ۱۵۰، بقیه مطابق ۱۴۰۴)؛ سری از کد دفترچه: A برای برق/عمران (به‌جز بهسازی و گود F) و E برای ترافیک و شهرسازی.
- آرشیو: ۱۰ رکورد با اسکیمای کامل ۱۴۰۴ (id سه‌بخشی 1403-aban-*، periodOrder=3 دورهٔ سوم، صلاحیت‌ها مطابق نگاشت رسمی؛ ترافیک/شهرسازی تک‌صلاحیتی null) به db/official-exams.json اضافه شد → ۴۲ آزمون (خرداد ۱۶ + دی ۱۶ + آبان ۱۰). حذف‌های کلید: برق-طراحی ۲۰/۲۱، برق-نظارت ۵۹، ترافیک ۸/۲۵/۳۷، شهرسازی ۳۹/۵۷، عمران-اجرا ۴۵، عمران-محاسبات ۴۲، عمران-نظارت ۱۳/۳۰/۵۱.
- رونویسی تایپی آبان هنوز شروع نشده (پلتفرم vision هنوز 429) — آزمون‌ها مثل مرحلهٔ V3.10 دورهٔ ۱۴۰۴ کار می‌کنند: دفترچهٔ اسکن + پاسخ‌برگ عمومی با تصحیح کلید رسمی و نمرهٔ منفی ۱/۳؛ زنجیرهٔ تایپی آبان (run_chain_aban.sh + نگهبان کرون جدید) برای ادامهٔ خودکار آماده شد.
- QA: qa_v3132 جدید ۶۹/۶۹ PASS (متادیتا/کلید/حذف‌ها/صفحات روی دیسک و HTTP ۱۶۰ صفحه از dev) + رگرسیون کامل: qa_v3130_admin ۳۹/۳۹ (چک نسخه داینامیک شد)، qa_v3110/v3100/v390/v380/v361/v360 ALL PASS، qa_v370 با به‌روزرسانی شمارش آرشیو (۴۲ آزمون) ALL PASS؛ tsc بدون خطای src.
- بیلد استاتیک با stash (api/admin) موفق: بدون /admin، ۳۳ فایل exam-questions، آرشیو خروجی ۴۲ آزمون با ۱۰ آبان، ۱۶۰ صفحهٔ جدید در خروجی، «V3.13.2 · Build» در باندل.
- نسخه: package.json 0.3.13.2 + settings «V3.13.2 · Build ۱۴۰۴.۱۰».

Stage Summary:
- V3.13.2 — دورهٔ آبان ۱۴۰۳ (دورهٔ سوم ۱۴۰۳) با هر ۱۰ آزمون رشته‌های برق/عمران/ترافیک/شهرسازی وارد آرشیو رسمی شد: سال ۱۴۰۳ جدید در درخت آرشیو، کلید رسمی دقیق (با حذف‌های کلید)، دفترچهٔ اسکن کامل هر ۱۰ دفترچه، پاسخ‌برگ عمومی با تصحیح رسمی — و مسیر تایپی‌شدن مثل ۱۴۰۴ از طریق زنجیرهٔ چک‌پوینتی جدید باز است.

──────────────────────────────────────────────────────────────
## Task 56 — V3.13.3 — تکمیل دورهٔ آبان ۱۴۰۳: ۶ آزمون باقی‌ماندهٔ معماری/مکانیک/نقشه‌برداری (مثل ۱۴۰۴)
Date: 1404.10.06
Task ID: 56
Agent: main (درخواست مستقیم کاربر)
Task: کاربر ۶ فایل PDF v2 آبان ۱۴۰۳ (معماری اجرا/نظارت، مکانیک اجرا/طراحی/نظارت، نقشه‌برداری) را فرستاد و خواست: ادامهٔ سؤال‌های در جریان + «سؤالات ۱۴۰۳ هم مثل ۱۴۰۴: تایپی به‌همراه دفترچهٔ تصویری» — همه‌چیز یک‌جا.

Work Log:
- کشف: این ۶ فایل دفترچهٔ کامل اسکن‌شده با لایهٔ متنی در صفحهٔ کلیدند (برخلاف ۱۰ فایل قبلی بدون لایهٔ متنی). هر ۸۶ صفحهٔ ۶ دفترچه رندر شد (public/exams/1403-aban-*/pNN.jpg، عرض ~900px؛ مجموع آبان: ۱۶ آزمون / ۲۴۶ صفحه).
- کلید رسمی از دو منبع مستقل استخراج و ۱۰۰٪ هم‌خوان شد: ① لایهٔ متنی صفحهٔ کلید با پارسر آینه‌ای یکتای جدید (aban_parse_keys_v2.py — هر دو ترتیب ستونی PDF؛ فقط یک تفسیر از اعتبارسنجی شمارهٔ راست 1..30 / چپ 31..60 پاس می‌شود)، ② متن پیوست کاربر. اعتبارسنجی ساختاری: پوشش کامل ۱..۶۰ بدون تکرار.
- حذف‌های کلید ۶ آزمون: معماری-اجرا ۲۷، مکانیک-اجرا ۳۳، مکانیک-طراحی ۳۶، مکانیک-نظارت ۴۸/۵۵/۵۹ (معماری-نظارت و نقشه‌برداری بدون حذف). توزیع پاسخ‌ها متوازن (~۱۵ برای هر گزینه).
- مشخصات جلد با وریفای بصری زوم‌شده: تاریخ ۱۴۰۳/۰۸/۱۷ برای معماری اجرا/نظارت، مکانیک اجرا/نظارت و نقشه‌برداری؛ ۱۴۰۳/۰۸/۱۸ برای مکانیک-طراحی؛ مدت ۱۵۰ دقیقه (نقشه‌برداری ۱۹۵ — مطابق الگوی دی؛ مکانیک-طراحی ۲۲۵)؛ هر ۶ آزمون سری A؛ هر ۶ آزمون ۶۰ سؤال.
- آرشیو: ۶ رکورد با اسکیمای کامل (1403-aban-arch-execution/-arch-supervision/-mech-execution/-mech-design/-mech-supervision/-surveying؛ کدهای ARCH/MECH/SURV از الگوی دی) → ۴۸ آزمون (خرداد ۱۶ + دی ۱۶ + آبان ۱۶).
- زنجیرهٔ تایپی آبان بدون تغییر کد ۱۶ آزمون را می‌پوشاند (کشف داینامیک period=آبان در run_chain_aban.sh)؛ پاس A از این نوبت روی ۲۴۶ صفحه ادامه می‌یابد. نگهبان کرون آبان به‌روزرسانی شد (۱۶ فایل تایپی + سنتینل نهایی‌سازی «Task 57 — V3.13.4»).
- پاس C دی ۱۴۰۴: همچنان ۱۶۰ صفحهٔ باقی‌مانده (۴۶۶/۲۲۶... وضعیت ۶۶/۲۲۶) — ادامهٔ خودکار با نگهبان ۵۸۷۴۰۳؛ در این نوبت برش‌های چک‌پوینتی اجرا شد.
- QA: qa_v3132_aban گسترش‌یافته ۱۱۱/۱۱۱ PASS (متادیتا/کلید/حذف‌ها/صفحات روی دیسک و HTTP برای هر ۱۶ آزمون آبان + چک‌های مشخص کلید ۶ آزمون جدید) + رگرسیون کامل ALL PASS: qa_v3130_admin، qa_v3110، qa_v3100، qa_v390، qa_v380، qa_v370 (کارت آرشیو «۴۸ آزمون رسمی»)، qa_v361، qa_v360؛ tsc تمیز (خطاهای محیطی فقط در examples/skills).
- بیلد استاتیک با stash موفق: بدون /admin، ۳۳ فایل exam-questions، آرشیو خروجی ۴۸ آزمون با ۱۶ آبان، ۸۶ صفحهٔ جدید در خروجی، «V3.13.3» در باندل.
- نسخه: package.json 0.3.13.3 + settings «V3.13.3 · Build ۱۴۰۴.۱۰».

Stage Summary:
- V3.13.3 — دورهٔ آبان ۱۴۰۳ اکنون کامل است: ۱۶ آزمون رسمی (برق/عمران/ترافیک/شهرسازی/معماری/مکانیک/نقشه‌برداری) با کلید رسمی دقیق، دفترچهٔ اسکن کامل و پاسخ‌برگ عمومی با تصحیح رسمی؛ رونویسی تایپی هر ۱۶ آزمون از طریق زنجیرهٔ چک‌پوینتی + نگهبان کرون در جریان است و پس از تکمیل، فایل‌های تایپی آبان (۱۶ فایل) با reconcile ساخته و دیپلوی می‌شود (سنتینل Task 57 — V3.13.4).

──────────────────────────────────────────────────────────────
## Task 57 — V3.13.4 — کیفیت نهایی متن سؤال‌های دی ۱۴۰۴: reconcile سه‌پاسهٔ کامل A+B+C + فیکس پیشوندها و سؤال‌های خراب
Date: 1404.10.07
Task ID: 57
Agent: main (نگهبان cron 587403 — «نگهبان بهبود کیفیت رونویسی دی ۱۴۰۴ پاس B/C»)
Task: تکمیل ۱۶۰ صفحهٔ باقی‌ماندهٔ پاس C دی ۱۴۰۴ (CHAIN-COMPLETE) و نهایی‌سازی کیفیت هر ۱۶ آزمون دی با فرمت خرداد (درخواست کاربر: «ادامه سوالات رو هم بزار»).

Work Log:
- پاس C دی ۱۴۰۴ با ۶ برش چک‌پوینتی (~۵۸ دقیقه) از ۶۶/۲۲۶ به ۲۲۶/۲۲۶ رسید و CHAIN-COMPLETE در scripts/dey-chain.log ثبت شد (محدودیت 429 رفع شده بود؛ سرعت ~۲۰ثانیه/صفحه).
- reconcile سه‌پاسهٔ کامل (اکثریت دوبه‌دو + ترجیح پاس تفکری C>B>A): ۱٬۲۲۲ اختلاف تطبیق‌شده؛ خروجی schemaVersion 2 (vision-ocr-3pass-majority) برای هر ۱۶ آزمون دی؛ ۱۶ آزمون ثبت‌شدهٔ آبان (فاقد کش) با وصلهٔ جدید skip می‌شوند نه شکست کل.
- کشف و فیکس: پاس C در ۳ صفحهٔ مکانیک/عمران شمارهٔ چاپی را اشتباه خوانده بود (mech-execution ۳۳-۳۵، mech-supervision ۳۱-۳۲، civil-execution ۱۱۱-۱۱۷) و رأی اکثریت متنِ خراب را برده بود → postfix_dey_shiftfix.py: حذف همهٔ پیشوندهای شمارهٔ چاپی از صورت سؤال‌ها برای هم‌ترازی با خرداد (۰/۹۰۰ در خرداد) — ۱۴۲ مورد.
- بازسازی q23/q24 نظارت مکانیک از روی تصویر زوم‌شدهٔ صفحهٔ ۵ دفترچه (متن ادغام‌شدهٔ خراب): سؤال‌های ترکیبی به قرارداد خرداد (آیتم‌های الف/ب/پ داخل صورت + ۴ گزینهٔ ترکیبی: «ب و پ/الف و ب/فقط ب/الف، ب و پ» و «پ و ت/فقط ب/فقط الف/الف، ب، پ و ت»)؛ غلط‌های q22 (تولت→توالت، نسب/نسبت→نصب) اصلاح شد؛ ترتیب گزینه‌های q21/q22 با تصویر وریفای شد.
- اصلاح ocr_exam_questions.py --check: از merge+ذخیرهٔ sv1 به «اعتبارسنجی صرف» (save=False) تغییر کرد — دیگر فایل نهایی sv2 را بازنویسی نمی‌کند (کشف Task 54 اکنون در کد تثبیت شد).
- postfix_dey_figpages مجدداً اعمال شد (فیکس صفحات شکل arch-supervision در db و public/data).
- حادثهٔ محیطی: refs گیت در recycle به V3.7.0 برگشته بود (الگوی شناخته‌شده) → fetch واقعی + reset --mixed origin/main؛ همچنین ماژول sharp در recycle خراب شده بود (ERR_DLOPEN_FAILED) → npm install --include=optional sharp و ری‌استارت dev.
- QA: qa_v3132_aban ۱۱۱/۱۱۱ + qa_v3130_admin ۳۹/۳۹ + qa_v3110/v3100/v390/v380/v370/v361/v360 ALL PASS روی dev؛ qa_v3110 روی لایو هم ALL PASS.
- بیلد استاتیک با stash موفق: بدون /admin، ۳۳ فایل exam-questions، فیکس‌ها در خروجی، «V3.13.4» در باندل.
- وریفای لایو: index 200؛ فایل زندهٔ 1404-dey-mech-supervision با sv=2 و q23/q24 اصلاح‌شده؛ 1404-dey-civil-execution بدون پیشوند ۱۱۱-.
- نسخه: package.json 0.3.13.4 + settings «V3.13.4 · Build ۱۴۰۴.۱۰».
- نگهبان کرون دی (587403) پس از این ثبت حذف می‌شود؛ سنتینل نهایی‌سازی آبان از «Task 57 — V3.13.4» به «Task 58 — V3.14.0» به‌روزرسانی شد (نگهبان آبان جایگزین شد؛ ۲۴۶ صفحهٔ پاس A آبان در جریان).

Stage Summary:
- V3.13.4 — متن تایپی هر ۱۶ آزمون دی ۱۴۰۴ اکنون حاصل اجماع کامل سه‌پاسه (A+B+C) با فیکس‌های نهایی است؛ پایپ‌لاین تایپی ۱۴۰۳ (آبان، ۱۶ آزمون/۲۴۶ صفحه) با نگهبان کرون خودش ادامه می‌یابد و پس از تکمیل به‌عنوان Task 58 — V3.14.0 دیپلوی می‌شود.

──────────────────────────────────────────────────────────────
## Task 57.5 — V3.13.5 — ریشه‌ای رفع «آرشیو رسمی خالی» سمت کلاینت: واکشی مقاوم چندمسیرهٔ دادهٔ استاتیک + شکستن کش کهنه
Date: 1404.10.07
Task ID: 57.5
Agent: main (گزارش زندهٔ کاربر: «هنوز آزمونی در آرشیو رسمی نیست — بخش آزمون‌ها چرا خالی است؟»)
Task: علت‌یابی گزارش کاربر و رفع پایدار آن (لایو در مرورگر تازه سالم بود؛ مشکل سمت دستگاه/مسیر بود).

Work Log:
- علت‌یابی: فایل زندهٔ data/official-exams.json سالم و ۴۸ آزمون (۱۶ خرداد + ۱۶ دی + ۱۶ آبان)؛ باندل زنده BASE درست inline‌شده (/app_Mohandes-Yar)؛ تست مرورگر تازه (agent-browser): آرشیو سال ۱۴۰۴/۱۴۰۳ کامل رندر می‌شود، fetch با 200. پس مشکل کلاینت کاربر است: کش کهنهٔ WebView/مرورگر (پاس 404/خالیِ مانده از دیپلوی‌های قبل) یا بازشدن اپ روی هاست/مسیر غیر از مسیر بیلد.
- حادثهٔ گیت کشف شد: refs محلی پس از recycle نه‌تنها به V3.7.0 برگشته بود بلکه HEAD/درخت هم V3.8-ناقص بود و ~۲۹۰۰ فایل (از جمله src/app/api/admin) نبود؛ همچنین فایل workflow دیپلوی در ریموت خراب بود (branches: ain] به‌جای [main — خوردگی بایت‌های [m در کامیت قدیمی). ترمیم: git fetch واقعی + git reset --hard origin/main (4196b280 = Task 57 — V3.13.4) + فیکس بایت‌دقیق branches به [main] (بازسازی با chr-codes؛ کانال ورودی/خروجی ابزار دنبالهٔ [m را می‌خورد).
- ریشه‌ای فیکس (static-data.ts جدید): fetchStaticData چندمسیره — نامزدها به‌ترتیب ${BASE}/data/... → data/... (نسبی) → /data/... (ریشه)؛ کش «مسیر برنده» بعد از اولین موفقیت؛ staticAssetPath برای تصاویر دفترچه بر پایهٔ مسیر برنده.
- اتصال به همهٔ نقاط دادهٔ استاتیک: official-exams.json (با cache: no-cache تا پاس 404/خالیِ کش‌شدهٔ WebView هرگز آرشیو را خالی نشان ندهد؛ revalidation با 304 ارزان است)، exam-questions/<id>.json، content.json + regulations.json (با حفظ timeout 60s)، special-books.json، news.json، ساختار مباحث (mabhas*-structure / guide-e*-structure در reader).
- تست E2E دو لایه روی باندل واقعی: (۱) سرو خروجی استاتیک روی همان مسیر + مسدودسازی شبکه‌ای /app_Mohandes-Yar/data/** با route-interception → نامزد پایه قطع، نامزد نسبی قطع، نامزد ریشه /data/official-exams.json با 200 → آرشیو سال ۱۴۰۴/۱۴۰۳ کامل رندر شد (اثبات شبکه‌ای fallback)؛ (۲) لایو GitHub Pages در مرورگر تازه: مسیر عادی بدون fallback هم سالم.
- بازسازی public/data محلی (۳۳ فایل exam-questions + محتوا/ساختارها + gen_news + gen_disciplines_json + gen_boot_static؛ boot-static بدون تغییر).
- نسخه: package.json 0.3.13.5 + settings «V3.13.5 · Build ۱۴۰۴.۱۰».
- QA روی dev:3000 (پس از ری‌استارت dev): qa_v3130_admin ۳۹/۳۹ + qa_v3110 + qa_v370 (کارت آرشیو) + qa_v3100 + qa_v390 + qa_v380 + qa_v361 + qa_v360 همگی ALL PASS؛ tsc تمیز (فقط خطاهای محیطی examples/skills).
- بیلد استاتیک با stash (api + admin): بدون /admin در خروجی، ۳۳ فایل exam-questions، «V3.13.5» و منطق چندمسیره در باندل (data/${e} + static-data-unreachable).

Stage Summary:
- V3.13.5 — دادهٔ استاتیک اپ (آرشیو رسمی، سؤالات تایپی، محتوا، اخبار، کتاب‌ها) اکنون با کشف چندمسیره و no-cache آرشیو واکشی می‌شود؛ سناریوی «آرشیو خالی» ناشی از کش کهنه یا هاست/مسیر متفاوت ریشه‌ای بسته شد. کاربران با یک refresh ساده (یا کشیک کردن اپ WebView) نسخهٔ تازه را می‌گیرند. نکته برای کاربر: اگر صفحهٔ قدیمی مانده، یک‌بار صفحه را کامل رفرش کنید (کشیک اپ در اندروید).

──────────────────────────────────────────────────────────────
## Task 58 — V3.14.0 — رونویسی تایپی کامل آبان ۱۴۰۳: هر ۱۶ آزمون با دفترچهٔ تصویری (مثل ۱۴۰۴)
Date: 1404.10.08
Task ID: 58
Agent: main (نگهبان کرون 588934 + درخواست کاربر: «آزمون‌های ۱۴۰۳ تایپی با دفترچه مثل ۱۴۰۴» و «همه‌کاره یک‌جا»)
Task: تکمیل پاس A رونویسی تایپی آبان ۱۴۰۳ (۱۶ آزمون / ۲۴۶ صفحه)، نهایی‌سازی و دیپلوی V3.14.0.

Work Log:
- پس از پنجرهٔ طولانی 429 (از ظهر تا ~۱۷:۴۰، پروب‌های مستقیم تأیید می‌کردند)، سرویس بینایی باز شد؛ با ۵ برش چک‌پوینتی درون‌نوبتی کل ۲۴۶ صفحه از ۳/۲۴۶ به ۲۴۶/۲۴۶ رسید و CHAIN-COMPLETE-ABAN ثبت شد (~۶-۱۰ ثانیه/صفحه).
- حادثهٔ تکراری محیط: refs گیت پس از recycle دوباره به V3.7.0 برگشته بود و ~۲۹۰۰ فایل غایب بودند؛ ترمیم با fetch واقعی + reset --hard origin/main (الگوی اثبات‌شدهٔ Task 57.5).
- کشف و ترمیم دقتِ OCR در ۴ آزمون (بر اساس تصاویر واقعی دفترچه، صفحه‌به‌صفحه):
  * elec-design: ۶۶ آیتم به‌جای ۶۰ — شش آیتم اضافی: ۴ «مسئله» بدون گزینه (ترانس، فضای اداری، مسکونی، P1 سه‌شکلی) که به صورتِ سؤال بعدی ادغام شدند + ۱ آیتم ساختگی در صفحهٔ فقط-مسئلهٔ Load Factor (p15 → ادغام در q47) + ۱ مسئلهٔ دیاگرام ۳ واحد در p17 (ادغام در q53). کشف کلیدی: شماره‌گذاری کلید رسمی با ترتیب فیزیکی دفترچه می‌خواند (p10=۲۷-۲۹، p11=۳۰-۳۲، p12=۳۳-۳۷ همه تأیید شدند) هرچند شماره‌های چاپی بعضی صفحات آشفته/جابجاست.
  * elec-execution q10: ۶ گزینه → صورت + دو شرط SELV/ارتفاع یکسان + ۴ گزینهٔ عددی (۲/۳/۲.۵/محدودیت) + فیکس تایپوی OCR («تقاع نسب»→«ارتفاع نصب»).
  * urban q31: stem-چسبیده → صورت (با فهرست «موارد زیر») + ۴ گزینهٔ شماره‌دار مصوبات شورای‌عالی.
  * civil-excavation q20: ۸ گزینه → آیتم‌های الف/ب/ج/د داخل صورت + ۴ گزینهٔ ترکیبی (قرارداد خرداد).
  * arch-execution q1: تعاریف A-D داخل صورت + گزینه‌های ترکیبی A و D / A و B / B و D / D و C.
  * arch-supervision q14: فهرست صنایع به صورت + ۴ ترتیب خطر.
  * اسکریپت‌های postfix_aban_fix.py و postfix_aban_fix2.py (با منطق codepoint مقاوم به RTL) + merge/reconcile مجدد.
- reconcile نهایی: هر ۱۶ آزمون آبان schemaVersion 2 (vision-ocr-3pass-majority)، ۳۰/۶۰ سؤال با ۴ گزینه؛ ocr --check = ۱۶/۱۶ CLEAN؛ فایل‌های نهایی دی/خرداد پس از هر reconcile به HEAD برگردانده شدند (reconcile بازتولید از کش، فیکس‌های postfix دی را از دست می‌داد — کشف مهم این نوبت).
- چک‌پوینت‌های پاس A آبان (۲۴۶ idx) برای مصونیت از recycle در گیت کامیت شدند.
- QA روی dev:3000: qa_v3132_aban ۱۱۱/۱۱۱ (انتظار نسخه به 0.3.14.0 به‌روز شد) + qa_v3130_admin ۳۹/۳۹ + qa_v3110 ALL PASS.
- بیلد استاتیک با stash (api + admin): بدون /admin، ۴۹ فایل exam-questions (۱۶ آبان جدید)، «V3.14.0» در باندل، official-exams با آبان در خروجی.
- نسخه: package.json 0.3.14.0 + settings «V3.14.0 · Build ۱۴۰۴.۱۰».
- نگهبان کرون آبان (588934) پس از این ثبت حذف می‌شود؛ زنجیرهٔ تایپی ۱۴۰۳-۱۴۰۴ آرشیو کامل شد.

Stage Summary:
- V3.14.0 — متن تایپی هر ۱۶ آزمون آبان ۱۴۰۳ اکنون در کنار دفترچهٔ تصویری (paperPages) و کلید رسمی در اپ موجود است؛ آرشیو رسمی اپ اکنون ۳ دورهٔ کامل دارد: آبان ۱۴۰۳، خرداد ۱۴۰۴، دی ۱۴۰۴ (۴۸ آزمون / ۶۸۷ صفحهٔ دفترچه / ۲٬۷۰۰ سؤال تایپی) — هم‌تراز با تجربهٔ ۱۴۰۴.

──────────────────────────────────────────────────────────────
## Task 59 — V3.15.0 — مرداد ۱۴۰۳ تایپی کامل از متن ارائهٔ کاربر: ۱۰ آزمون با کلید رسمی
Date: 1404.10.08
Task ID: 59
Agent: main (درخواست کاربر: «متن‌ها را اول می‌دهم بعد PDFها» — شروع مسیر همکاری «فایل تایپی بده، من جای‌گذاری و دیپلوی می‌کنم»)
Task: پردازش ۱۰ فایل متن تایپی دفترچه‌های مرداد ۱۴۰۳، تبدیل به فرمت استاندارد اپ، ثبت در آرشیو و دیپلوی V3.15.0.

Work Log:
- کاربر ۱۰ فایل متن تایپی آپلود کرد: برق اجرا/طراحی/نظارت، ترافیک، شهرسازی، عمران اجرا/بهسازی/گودبرداری/محاسبات/نظارت (هر فایل: سؤال‌ها + گزینه‌ها + توصیف شکل‌ها + جدول کلید رسمی در انتها). مسیر جدید — سریع‌تر و دقیق‌تر از OCR بینایی.
- پارسر اختصاصی scripts/parse_mordad_txt.py: تشخیص شروع سؤال (رقم+«-»)، گزینه‌ها (۱)…۴)) با ادامهٔ چندخطی، خطوط [شکل…] داخل stem + فلگ fig=true، بلوک «- مسئله…» و هر متنِ بعد از تکمیل ۴ گزینه → مقدمهٔ سؤال بعدی (buffer)، سربرگ/تذکرات دور ریخته، کد دفترچه (217A/208E/301F…) → سری، کلید رسمی از جدول «شماره | پاسخ»، اعتبارسنجی سخت (ترتیب ۱..N، ۴ گزینهٔ غیرخالی، پوشش کلید).
- سه اصلاح کیفی پارسر پس از سنجم نمونه‌ها: (۱) سربرگ/تذکرات به q1 نمی‌چسبد (فقط از خط «مسئله» به بعد پیش از q1 جمع می‌شود)، (۲) شکلِ بعد از «مسئله» به سؤال قبل چسبیده نمی‌شود (q11/q12 برق-اجرا)، (۳) براکت بستهٔ توصیف شکلِ چندخطی از گزینهٔ ۴ جدا و به stem برگردانده شد (محاسبات q14).
- خروجی: ۱۰ فایل db/exam-questions/1403-mordad-*.json — schemaVersion 2، ۶۰/۳۰ سؤال، شماره‌گذاری ترتیبی، کلید کامل رسمی، method=user-typed-text، figures بر پایهٔ [شکل در stem (محاسبات ۴۱ شکل)، qPage={} و paperPages=[] (PDF دفترچه بعداً؛ PaperPager پیام «تصاویر دفترچه در دسترس نیست» می‌دهد و دکمهٔ شکل بدون qPage مخفی می‌ماند — بررسی‌شده در exam.tsx).
- آرشیو: db/official-exams.json → ۵۸ آزمون؛ دورهٔ جدید «مرداد» با periodOrder=0 (پیش از آبان)، سری A/E/F، تاریخ ۱۴۰۳/۰۵/۰۴-۰۵، مدت ۱۲۰-۲۷۰ دقیقه، بدون حذف کلید.
- sync public/data + gen_news/disciplines/boot_static.
- QA روی dev:3000: qa_v3150_mordad جدید ۷۷/۷۷ (متادیتا + کلید + نمونه‌های کلید ۱/۳۰/۶۰ هر آزمون + q1 بدون سربرگ) + qa_v3130_admin ۳۹/۳۹ + qa_v3110 ALL PASS؛ یک چک‌اسمپ QA (شهرسازی q30=۴ نه ۳) با مراجعه به فایل منبع اصلاح شد.
- bump نسخه: package.json 0.3.15.0 + settings «V3.15.0 · Build ۱۴۰۴.۱۰».
- بیلد استاتیک با stash دوگانه (api + admin): بدون /admin، ۵۹ فایل exam-questions، آرشیو ۵۸ آزمونی در خروجی، «V3.15.0» در باندل.
- push موفق به main (89313877؛ کامیت ابزار ادمین ca1b8083 نیز حفظ و پوش شد)؛ دیپلوی Pages در ~۹۰ ثانیه کامل شد.
- وریفای لایو: ایندکس 200؛ 1403-mordad-elec-execution با sv2/۶۰ سؤال/همه ۴ گزینه؛ civil-rehab ۳۰ سؤال؛ آرشیو لایو ۵۸ آزمون با ۱۰ مرداد و کلید نمونه درست؛ qa_v3110 روی لایو ALL PASS.

Stage Summary:
- V3.15.0 — ۱۰ آزمون مرداد ۱۴۰۳ با کلید رسمی به آرشیو اپ اضافه شد (مسیر «متن تایپی کاربر» — ده‌ها برابر سریع‌تر از OCR بینایی و بدون خطای تشخیص). آرشیو رسمی اپ اکنون ۴ دورهٔ کامل دارد: مرداد ۱۴۰۳، آبان ۱۴۰۳، دی ۱۴۰۴، خرداد ۱۴۰۴ (۵۸ آزمون / ~۳٬۲۴۰ سؤال تایپی). قدم بعدی: دریافت PDF دفترچه‌های مرداد از کاربر → paperPages/qPage و دکمهٔ «مشاهدهٔ شکل در دفترچهٔ اصلی» فعال می‌شود.

──────────────────────────────────────────────────────────────
## Task 60 — V3.16.0 — نوبت دوم مرداد ۱۴۰۳ تایپی از متن ارائهٔ کاربر: ۶ آزمون (معماری×۲، مکانیک×۳، نقشه‌برداری) — آرشیو ۶۴ آزمونی
Date: 1404.10.08
Task ID: 60
Agent: main (درخواست کاربر: «اینارو هم بزار . تا مرحله بعد pdf بدم» — ادامهٔ مسیر «متن‌ها اول، بعد PDFها»)
Task: پردازش ۶ فایل متن تایپی دومِ مرداد ۱۴۰۳، تبدیل به فرمت استاندارد اپ، ثبت در آرشیو و دیپلوی V3.16.0.

Work Log:
- کاربر ۶ فایل متن تایپی دوم آپلود کرد: معماری اجرا/نظارت، مکانیک اجرا/طراحی/نظارت، نقشه‌برداری (۶۰ سؤال + گزینه‌ها + توصیف شکل + جدول کلید رسمی) — مرداد ۱۴۰۳ اکنون هر ۱۶ آزمون خود را دارد.
- ترمیم recycle گیت قبل از شروع: fetch + reset --hard origin/main → HEAD = 84eb5dcb (Task 59 / V3.15.0).
- پارسر scripts/parse_mordad_txt_v2.py (بر پایهٔ پارسر تأییدشدهٔ Task 59) با سه افزودنی: (۱) کلید «حذف» → cancelled=[58] و answers[n]=None (سؤال ۵۸ نقشه‌برداری؛ هم‌قرارداد آرشیو دی/خرداد)، (۲) جدول‌های Markdown ترازیابی (q18/q19 نقشه‌برداری) → خطوط متنی «ستون=مقدار» با حفظ کامل دادهٔ خام، (۳) حذف آرتیفکت سربرگ تکرارشده («نقشهبرداری» وسط دفترچه). idempotent: فقط مدخل‌های همین ۶ آزمون جایگزین می‌شود.
- خروجی: ۶ فایل db/exam-questions/1403-mordad-*.json — schemaVersion 2، هر کدام ۶۰ سؤال، ۴ گزینهٔ غیرخالی، شماره‌گذاری ترتیبی، method=user-typed-text، qPage={} و paperPages=[] (کلیدِ شکل‌ها: معماری-اجرا ۵، معماری-نظارت ۳، مکانیک-اجرا ۴، مکانیک-طراحی ۴، مکانیک-نظارت ۴، نقشه‌برداری ۱۶).
- وریفای مستقل کلید: هر ۳۶۰ کلید از جدول‌های تایپی با آرشیو مقایسه شد — صفر مغایرت؛ گروه «مسئله: … ۵۰ تا ۵۳» معماری-نظارت با شکل به q50-53 چسبید؛ q49 دست‌نخورده.
- آرشیو: db/official-exams.json → ۶۴ آزمون؛ ۶ مدخل جدید در اندیس ۴۲ (بعد از ۱۰ مرداد قبلی، پیش از آبان)؛ کدها عیناً مطابق آبان (ARCH/MECH/SURV)، سری A، تاریخ ۱۴۰۳/۰۵/۰۴-۰۵، مدت ۱۵۰/۱۹۵/۲۲۵ دقیقه.
- sync public/data (۶۵ فایل exam-questions)؛ QA روی dev:3000: qa_v3160_mordad2 جدید ۵۲/۵۲ PASS (متادیتا، کلید با پشتیبانی حذف، فایل سؤالات، جدول→متن، گروه مسئله، حفظ ۱۰ مرداد قبلی، نسخه).
- bump نسخه: package.json 0.3.16.0 + settings «V3.16.0 · Build ۱۴۰۴.۱۰».
- بیلد استاتیک با stash دوگانه (api + admin): exit 0، بدون /admin، ۶۵ فایل exam-questions، آرشیو ۶۴ آزمونی، ۱۶ مرداد در خروجی، «V3.16.0» در باندل.

Stage Summary:
- V3.16.0 — دورهٔ مرداد ۱۴۰۳ با متن تایپی کامل شد: هر ۱۶ آزمون (۶ تایپ کاربر نوبت اول + ۶ تایپ کاربر نوبت دوم + ۴ تکمیل‌شدهٔ قبلی) در اپ موجود است. آرشیو رسمی اپ: مرداد ۱۴۰۳، آبان ۱۴۰۳، دی ۱۴۰۴، خرداد ۱۴۰۴ (۶۴ آزمون / ~۳٬۶۰۰ سؤال تایپی). قدم بعدی اعلامی کاربر: PDF دفترچه‌های مرداد → paperPages/qPage و دکمهٔ «مشاهدهٔ شکل در دفترچهٔ اصلی».

## Task 61 — V3.17.0 — فاز ۱ وریفای PDF رسمی مرداد ۱۴۰۳: صفحات دفترچهٔ اورجینال ۱۰ آزمون آنلاین شد
Date: 1404.10.08
Task ID: 61
Agent: main (کاربر ۱۰ PDF اسکن‌شدهٔ مرداد فرستاد: برق اجرا/طراحی/نظارت، ترافیک، شهرسازی، عمران اجرا/بهسازی/گودبرداری/محاسبات/نظارت — طبق توافق «متن‌ها اول، بعد PDFها»)
Task: ورود ۱۰ PDF رسمی به‌عنوان سند اصلی؛ فعال‌سازی نمایشگر صفحات اورجینال + زیرساخت وریفای OCR متن تایپی کاربر.

Work Log:
- ترمیم recycle گیت: fetch + reset --hard origin/main → HEAD = c85c7f08 (Task 60 / V3.16.0).
- نگاشت PDF→آزمون مطابق قرارداد آبان (عمران-محاسبات → civil-design؛ مجموعاً ۱۵۸ صفحه، اسکن HP بدون لایهٔ متنی).
- scripts/mordad_prep.py: db/official-exams.json — sourceFile ده مرداد PDFدار → PDF رسمی، paperPages → /exams/<id>/pNN.jpg (۱۷/۲۱/۱۵/۱۲/۱۹/۱۴/۱۱/۱۰/۲۴/۱۵)؛ رندر ۳۰۰DPI همهٔ صفحات به scripts/ocr-pages (ورودی OCR) و public/exams (نمایشگر اپ).
- زنجیرهٔ وریفای OCR (scripts/mordad_verify.py — transcribe/keys/verify) با چک‌پوینت هر صفحه در scripts/ocr-cache/1403-mordad-*/idx-NN.json؛ فایل‌های تایپی کاربر تا پایان وریفا دست‌نخورده می‌مانند.
- OCR پیشرفت: ۲۱/۱۵۸ صفحه (elec-execution کامل ۱۷/۱۷) تا سرویس vision در ~۰۹:۵۵UTC با 429 پیوسته (~۲ ساعت) متوقف شد — چک‌پوینت‌ها محفوظ؛ ادامه در فاز ۲ (V3.18.0: qPage + پرچم شکل + کلید رسمی از صفحهٔ کلید PDF).
- وریفای کامل elec-execution به‌صورت دستی: OCR ۶۰/۶۰ سؤال با شماره‌های چاپی ۱..۶۰؛ ۷ مورد کم‌شباهت همگی بی‌ضرر (صورت مسئلهٔ مشترک در q12/q16 الگوی «به سوالات ۱۲ و ۱۳ / ۱۶ تا ۱۹ پاسخ دهید» + تفاوت نمادگذاری)؛ متن تایپی کاربر سالم تأیید شد.
- QA فاز ۱ (scripts/qa_v3170_mordad_pdf.py) روی dev:3000: ۷۷/۷۷ PASS (آرشیو ۶۴، paperPages ده‌گانه، تصاویر سالم، فایل سؤالات ۴گزینه‌ای، qPage محدوده‌ای، نسخه).
- bump: package.json 0.3.17.0 + settings «V3.17.0 · Build ۱۴۰۴.۱۰».
- بیلد استاتیک با stash دوگانه: exit 0، بدون /admin، ۶۵ فایل exam-questions، ۱۰ پوشهٔ صفحات مرداد در خروجی، V3.17.0 در باندل، paperPages در آرشیو سرو‌شده.

Stage Summary:
- V3.17.0 — برای ۱۰ آزمون مرداد ۱۴۰۳ نمایشگر «دفترچهٔ اورجینال» فعال شد (۱۵۸ صفحهٔ اسکن رسمی در اپ). زیرساخت وریفای PDF آماده است؛ فاز ۲ (qPage/شکل/کلید رسمی از PDF) پس از باز شدن پنجرهٔ سهمیهٔ vision شپ می‌شود. ۶ آزمون مرداد بدون PDF (معماری×۲، مکانیک×۳، نقشه‌برداری) منتظر PDFهای بعدی کاربر.

## Task 62 — V3.18.0 — فاز ۲ وریفای PDF مرداد ۱۴۰۳ کامل شد: qPage + شکل‌ها + کلید رسمی PDF
Date: 1404.10.09
Task ID: 62
Agent: main (نگهبان کرون 590931 — پنجرهٔ vision باز شد)
Task: تکمیل زنجیرهٔ وریفای PDF رسمی مرداد: رونویسی ۱۵۸ صفحه، کلید رسمی از صفحهٔ کلید PDF، تکمیل qPage/پرچم شکل.

Work Log:
- ترمیم گیت: HEAD = c4f186d1 (کامیت خبر روزانهٔ بات + 9abb85e0 فاز ۱).
- رونویسی vision همهٔ ۱۵۸ صفحهٔ ۱۰ دفترچهٔ مرداد با چرخ‌های بودجه‌دار (۴ چرخ ~۳۵ دقیقه)؛ TRANSCRIBE-ROUND-DONE؛ چک‌پوینت‌ها در scripts/ocr-cache/1403-mordad-*/.
- استخراج کلید رسمی صفحهٔ آخر هر دفترچه (پرامپت اختصاصی): ۸×۶۰ + ۲×۳۰ = ۵۴۰ کلید؛ هیچ «حذف» رسمی در کلیدهای چاپی مرداد نیست.
- مقایسهٔ کامل OCR ⇔ تایپی: شمار سؤال‌ها ۱۰/۱۰ مطابق (۶۰/۶۰ یا ۳۰/۳۰)؛ ۵۷۰ سؤال OCR با متن تایپی تطبیق داده شد؛ موارد کم‌شباهت همگی الگوی شناخته‌شدهٔ «صورت مسئلهٔ مشترک + تفاوت نمادگذاری» — هیچ سؤال یا گزینه‌ای جا نیفتاده.
- کلید: ۵۳۶/۵۴۰ سلول تطابق کامل دو منبع مستقل (تایپی کاربر ⇔ خوانش vision جدول کلید)؛ ۴ سلول اختلاف (elec-supervision q59، urban q43/44/48، civil-supervision q31) با زوم بصری مستقیم جدول چاپی داوری شد → کلید تایپی کاربر در هر ۴ سلول عیناً مطابق چاپ دفترچه بود؛ خوانش full-page vision در سلول‌های مجاور خطای جابه‌جایی داشت → بازگردانی (scripts/mordad_keys_restore.py + مستند scripts/mordad_key_visual_fixes.json).
- ترمیم qPage شکاف‌دار (خطای خواندن شمارهٔ چاپی OCR در ۵ آزمون): scripts/mordad_gapfix.py با تطبیق فازی متنِ مستقل از شمارهٔ چاپی → qPage ۵۴۰/۵۴۰ (۵۴۰ = ۸×۶۰+۲×۳۰) با حفظ یکنوایی صفحات.
- اعمال نهایی (scripts/mordad_apply.py): qPage + union پرچم شکل (۱۱۸ سؤال شکل‌دار در مجموع، ~۲۰ پرچم جدید از OCR) + method=user-typed-text+pdf-verified؛ آرشیو و ۱۰ فایل تایپی به‌روز؛ بازسازی public/data (پوشه در فاصلهٔ بین نوبت‌ها پاک شده بود).
- QA: qa_v3170_mordad_pdf + چک سخت qPage/کلید → ALL PASS.
- bump: package.json 0.3.18.0 + settings «V3.18.0 · Build ۱۴۰۴.۱۰».

Stage Summary:
- V3.18.0 — وریفای PDF رسمی مرداد ۱۴۰۳ کامل: متن تایپی کاربر ۱۰۰٪ تأیید شد (سؤال‌ها، گزینه‌ها، کلیدها ۵۴۰/۵۴۰، بدون حذف رسمی). دکمهٔ «مشاهدهٔ شکل در دفترچهٔ اصلی» و نمایشگر صفحات اورجینال برای هر ۶۰/۳۰ سؤال ده آزمون فعال است (qPage کامل). ۶ آزمون مرداد بدون PDF (معماری×۲، مکانیک×۳، نقشه‌برداری) همچنان منتظر PDF کاربر.

## Task 63 — V3.19.0 — موج دوم PDF رسمی مرداد ۱۴۰۳: ۶ آزمون باقی‌مانده کامل شد (۱۶/۱۶)
Date: 1404.10.10
Task ID: 63
Agent: main (کاربر ۶ PDF جدید فرستاد: معماری اجرا/نظارت، مکانیک اجرا/طراحی/نظارت، نقشه‌برداری)
Task: ادغام PDFهای رسمی ۶ آزمون باقی‌ماندهٔ مرداد و اجرای کامل زنجیرهٔ وریفای PDF (فاز ۱ + فاز ۲) برای آن‌ها.

Work Log:
- ترمیم گیت: HEAD = a938b846 (کامیت خبر روزانهٔ بات + 70b3377d فاز ۲ موج اول). کشف: کرون نگهبان فاز ۲ موج اول را کامل بسته و V3.18.0 روی لایو است.
- mordad_prep.py با ۶ نگاشت جدید: معماری-اجرا(۱۶صفحه)، معماری-نظارت(۱۵)، مکانیک-اجرا(۱۲)، مکانیک-طراحی(۱۴)، مکانیک-نظارت(۱۳)، نقشه‌برداری(۱۳) → sourceFile=PDF + paperPages ثبت؛ رندر ۳۰۰DPI به scripts/ocr-pages + public/exams (مجموع مرداد: ۲۴۱ صفحه).
- پروب vision باز بود → رونویسی هر ۸۳ صفحهٔ جدید در ۳ چرخ بودجه‌دار (~۲۵ دقیقه) با همان چک‌پوینت مانا؛ TRANSCRIBE-ROUND-DONE؛ ۸۳/۸۳ چک‌پوینت.
- استخراج کلید رسمی: ۵×۶۰ + نقشه‌برداری ۵۹ کلید با «حذف» رسمی q58 — دقیقاً مطابق حذفِ ثبت‌شده در متن تایپی V3.16.0 (تأیید دو منبع مستقل).
- وریفای OCR⇔تایپی (mordad_verify.py + پچ None-skip برای سؤال حذف‌شده): موارد کم‌شباهت همان الگوی بی‌ضرر موج اول؛ پرچم شکل جدید: arch-exec q55-57، arch-sup q39/51/53، mech-sup q40، surveying q18/19/21.
- نگاشت فازی qPage (mordad_gapfix.py برای ۱۶ آزمون؛ merge با فایل موج اول): هر ۶ آزمون ۶۰/۶۰ کامل، صفر شکاف، صفر اصلاح یکنوایی؛ بازمحاسبهٔ موج اول با نسخهٔ دیپلوی‌شده صفر اختلاف (deterministic).
- داوری کلید: ۸ سلول اختلاف خوانش full-page vision ⇔ کلید تایپی (arch-exec q38، arch-sup q32، mech-sup q5/9/10/60، surveying q25/31 — الگوی لغزش ۳↔۲) با زوم بصری مستقیم جدول چاپی داوری شد → در هر ۸ سلول کلید تایپی کاربر عیناً مطابق چاپ بود؛ vision لغزش داشت → بازگردانی (scripts/mordad_keys_restore2.py + مستند mordad_key_visual_fixes2.json) → ۸۹۹ کلید، اختلاف صفر.
- اعمال نهایی (mordad_apply.py برای ۱۶ آزمون + پچ None): qPage + union شکل + method=user-typed-text+pdf-verified؛ sync db⇄public/data (بازسازی پوشه).
- QA: qa_v3190_mordad_pdf16.py جدید — ۲۴۱ تصویر، qPage پوشش کامل+یکنوای ۱۶ آزمون، کلید PDF⟂answers ۱۶ آزمون، حذف q58، fig union → ۱۵۷ پاس / ۰ خطا روی dev:3000.
- حادثهٔ محیطی: بین نوبت‌ها کل پوشهٔ db/ به اسنپ‌شات پایان نشست قبل برگشته بود (mtimes)؛ چون همهٔ ورودی‌ها (qpage_final، کش OCR، key.jsonها، رندرها) سالم مانده بودند، prep+apply دوباره اجرا و همین‌جا مستند شد؛ درس: کامیت فوری پس از هر بازتولید db.
- bump: package.json 0.3.19.0 + settings «V3.19.0 · Build ۱۴۰۴.۱۰».

Stage Summary:
- V3.19.0 — دورهٔ مرداد ۱۴۰۳ اکنون ۱۶/۱۶ آزمون با PDF رسمی وریفای‌شده است: متن تایپی کاربر در همهٔ ۹۰۰ سؤال (۱۴×۶۰+۲×۳۰) با دفترچهٔ چاپی تأیید شد؛ کلید رسمی ۸۹۹ کلید + ۱ حذف رسمی (نقشه‌برداری q58)؛ qPage کامل برای نمایشگر «دفترچهٔ اورجینال» و دکمهٔ شکل. فقط PDFهای دوره‌های دیگر (آبان/دی/خرداد ۱۴۰۴) در انتظار ارسال کاربر است.

───────────────────────────────────────────────────────────────
Date: 1404.10.10
Task ID: 64
Agent: main (کاربر متن تایپی ۱۰ دفترچهٔ اسفند ۱۴۰۲ را فرستاد — پارت ۱؛ پارت دوم بعداً)
Task: ادغام دورهٔ جدید «اسفند ۱۴۰۲» (۱۰ آزمون تایپی کاربر) در آرشیو رسمی — الگوی ادغام تایپی V3.15.0 مرداد.

Work Log:
- ترمیم گیت: HEAD = 77de0559 (V3.19.0 — فاز ۲ مرداد کامل). کشف: اسفند ۱۴۰۲ در آرشیو نبود؛ دورهٔ جدید سال ۱۴۰۲ (قدیمی‌ترین دورهٔ آرشیو).
- پروب فرمت ۱۰ فایل خام (برق-اجرا/طراحی/نظارت، ترافیک، شهرسازی، عمران-اجرا/بهسازی/گودبرداری/محاسبات/نظارت): سه تلهٔ واقعی شناسایی شد — (۱) گزینه‌های شماره‌دار تکراری q28 برق-طراحی (۱|۱|۲|۳)، (۲) گزینهٔ شکستهٔ دوخطی q1 بهسازی («۰.۹ ضرب شوند.»)، (۳) ۳۸ خط [شکل…] بعد از گزینه‌ها با انتساب دوسویهٔ مبهم + خطوط نویز کپشن («5 m»، «مقطع تیر» چسبیده به گزینهٔ ۴).
- پارسر جدید scripts/parse_esfand1402_txt.py (ارث از parse_mordad_txt.py + ۵ بهبود): ایندکس گزینهٔ تکراری→اولین جای خالی؛ مقدمهٔ گروهی «به سوالات X تا/و Y» روی همهٔ اعضای گروه تکرار می‌شود (هر سؤال خودکفا — برخلاف مرداد که فقط یک‌بار کپی می‌شد)؛ انتساب شکلِ بعدازگزینه با زنجیرهٔ «مقدمهٔ شروع‌شده → override صریح (برق-طراحی q35 موتورخانه) → واژهٔ ارجاع تصویری در سؤال جاری → peek سؤال بعدی → سؤال جاری»؛ حذف نویز کپشن؛ مقدمهٔ پیشا‌سؤال فقط با «مسئله»/شکل شروع می‌شود (نشت تذکرات دور ریخته).
- IDها هم‌الگو با مرداد/آبان: 1402-esfand-{elec-execution,elec-design,elec-supervision,traffic,urban,civil-execution,civil-rehab,civil-excavation,civil-design,civil-supervision} — periodOrder=0 (تنها دورهٔ سال ۱۴۰۲)، series از کد دفترچه (A/E/F)، تاریخ‌ها ۱۴۰۲/۱۲/۱۷ و ۱۴۰۲/۱۲/۱۸، مدت ۱۲۰..۲۷۰ دقیقه.
- خروجی: ۵۴۰ سؤال (۸×۶۰+۲×۳۰)، ۱۳۵ پرچم شکل، method=user-typed-text، qPage={} (بدون PDF — PaperPager به‌آرامی degrade می‌شود)، paperPages=[]؛ آرشیو ۶۴→۷۴ آزمون.
- QA مستقل scripts/qa_v3200_esfand1402.py: کلیدها با استخراج‌کنندهٔ مستقل (روش split، مسیر کد متفاوت از KEY_RE) مقایسه شد — کشف: محتوای استخراج‌شدهٔ پیام کاربر در بازهٔ q50..54 برق-طراحی بلوک جابه‌جایی دارد (فایل خام مرجع: q50=۳ q51=۳ q52=۱ q53=۱ q54=۲)؛ ۳۲ اسپات‌چک انتساب مقدمه/شکل + چک نشت هدر (صفر) + اسکن خرده‌متن (۴ مورد، همه محتوای واقعی) → **۱۹۶۲ PASS / ۰ FAIL**.
- bump: package.json 0.3.20.0 + settings «V3.20.0 · Build ۱۴۰۴.۱۰»؛ sync public/data؛ بیلد استاتیک: بدون /admin، ۷۵ فایل exam-questions، آرشیو ۷۴ با ۱۰ اسفند، کلیدهای نمونه در باندل (civsup q1..q5=۳۲۴۱۲، elec-design q28 ترتیبی)، رشتهٔ V3.20.0 در chunk؛ پروب dev:3000: آرشیو و فایل سؤالات درست.

Stage Summary:
- V3.20.0 — دورهٔ اسفند ۱۴۰۲ با ۱۰ آزمون تایپی کامل وارد آرشیو شد (۷۴ آزمون در ۵ دورهٔ زمانی). مقدمه‌های مسئله‌های چندسؤالی روی هر عضو گروه تکرار شده و شکل‌ها با قاعدهٔ ارجاع درست منتسب‌اند؛ آمادهٔ پذیرش PDFهای همین دوره در صورت ارسال (الگوی مرداد: paperPages + qPage + کلید PDF) و پارت دوم متن‌ها (معماری/مکانیک/نقشه‌برداری اسفند ۱۴۰۲).

## Task 65 — V3.21.0 — پارت دوم متن‌های اسفند ۱۴۰۲: معماری×۲ + مکانیک×۳ + نقشه‌برداری (۳۶۰ سؤال)
Date: 1404.10.10
Task ID: 65
Agent: main (کاربر ۶ متن تایپی جدید فرستاد: معماری-اجرا/نظارت، مکانیک-اجرا/طراحی/نظارت، نقشه-برداری — «اینارو هم بزار»)
Task: ادغام موج ۲ اسفند ۱۴۰۲ در ادامهٔ موج ۱ (V3.20.0) — دورهٔ اسفند به ۱۶ آزمون کامل می‌رسد.

Work Log:
- ترمیم گیت: HEAD = 791d36af (V3.20.0 موج ۱ اسفند + V3.19.0 فاز ۲ مرداد). کرون نگهبان 590931 ماموریتش (فاز ۲ مرداد) پایان یافته بود.
- پروب ۶ فایل خام: چهار تلهٔ جدید شناسایی شد — (۱) مقدمه‌های «مسئله – …» (برخلاف موج ۱ «- مسئله:»)، (۲) گروه معماری-اجرا q47-49 با صورت «به سوالات ۴۷ تا ۴۹ مربوط به این شکل پاسخ دهید» (الگوی GROUP_RE موج ۱ نمی‌گرفت)، (۳) گزینهٔ شکستهٔ دومعمار: سطر دوم گزینهٔ ۳ قبل از تکمیل ۴ گزینه (نظارت q21) و ادامهٔ ~۱۱۰ کاراکتری گزینهٔ ۴ پس از تکمیل (اجرا q34 — قید ۶۰ کاراکتر موج ۱ کافی نبود)، (۴) کلید چاپی «۳ و ۴» در نظارت q57.
- پارسر scripts/parse_esfand1402_txt2.py (ارث کامل موج ۱ + ۴ تغییر مستند): MESLE_RE دوصو، GROUP_RE بدون الزام «پاسخ» متصل، چسباندن ادامهٔ گزینهٔ آخرِ پُرشده پیش از تکمیل ۴ گزینه، حذف قید طول در چسباندن ادامهٔ گزینهٔ ۴.
- رفع ایرادهای مستند منبع: مکانیک-طراحی q26 نویز کپشن («سطح بام لوله هواکش» از صورت، «آب سردکن» از سه گزینه) حذف شد؛ q40 مکانیک-طراحی با برچسب‌های «۳|۱|۲|۳» بر پایهٔ دو شاهد مستقل بازسازی شد (سؤال هم‌ارز خرداد ۱۴۰۴ q12: ۱۰۰ گاز + ۱۰۰ برق → ۴۳۳ ⇒ ضریب انرژی اولیهٔ برق مبحث ۱۹ = ۳٫۳؛ و کلید چاپی ۳): ۹۰×۳٫۳ + ۱۲۰×۱ = ۴۱۷ ≈ ۴۲۰ ⇒ ترتیب واقعی دفترچه ۱)۴۹۰ ۲)۳۰۰ ۳)۴۲۰ ۴)۲۱۰ (تأیید نهایی هنگام وریفای PDF این دوره). q25 و q37 (برچسب «۱|۱|۲|۳») طبق سیاست «متن خام مرجع» با قاعدهٔ ارثی اولین‌جای‌خالی ثبت و برای وریفای PDF علامت‌گذاری شد.
- کلید «۳ و ۴» نظارت q57 (هر دو گزینه در تصحیح رسمی پذیرفته): مانند الگوی حذف رسمی نقشه‌برداری ۱۴۰۳ → cancelled=[57]، خارج از تصحیح؛ ۵۹ کلید.
- خروجی: ۳۶۰ سؤال (۶×۶۰)، ۴۸ پرچم شکل، method=user-typed-text، qPage={} (بدون PDF — PaperPager degrade)، paperPages=[]؛ آرشیو ۷۴→۸۰ آزمون؛ دورهٔ اسفند ۱۴۰۲ اکنون ۱۶/۱۶ آزمون.
- QA مستقل scripts/qa_v3210_esfand1402_wave2.py: استخراج‌کنندهٔ کلید دوم (روش split)، ۵۰+ اسپات‌چک انتساب/اصلاح، اسکن نشت هدر — ۵۵۴ PASS / ۰ FAIL (مثبت کاذب «برگزارکنندهٔ مزایده» q51 نظارت اصلاح شد). رگرسیون موج ۱ qa_v3200 برای آرشیو ۸۰تایی پچ شد → ۱۹۶۲ PASS / ۰ FAIL.
- bump: package.json 0.3.21.0 + settings «V3.21.0 · Build ۱۴۰۴.۱۰»؛ staging الگوی CI (public/data از db)؛ بیلد استاتیک: exit 0، بدون /admin، ۸۱ فایل exam-questions (۸۰ آزمون + reconcile)، آرشیو سرو‌شده ۸۰ با ۱۶ اسفند، cancelled=[57] و ترتیب بازسازی‌شدهٔ q40 در خروجی، V3.21.0 در باندل.

Stage Summary:
- V3.21.0 — دورهٔ اسفند ۱۴۰۲ با هر دو موج تایپی کامل شد: ۱۶ آزمون، ۹۰۰ سؤال (۱۴×۶۰+۲×۳۰)، ۵۹۹ کلید + ۱ حذف چندپاسخ رسمی. تنها اقلام باز این دوره: PDFهای دفترچه برای وریفای PDF→paperPages/qPage (الگوی مرداد) و تأیید نهایی q25/q37/q40 مکانیک-طراحی و q7 نقشه‌برداری (متن خام حفظ شده). آمادهٔ پذیرش هر ورودی بعدی کاربر.
