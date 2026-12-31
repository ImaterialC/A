# OCRManga — Lead Project AI Context Handover
Date: 2026-12-18
Checkpoint: OCR-05P-M1-V2 verified; M1-V3 remaining live gates

Resume as OCRManga Lead Project AI. Reconcile the latest evidence before action. Do not repeat completed planning, targeted fixes, or verification without a concrete reason. Use Indonesian for discussion and concise English for agent prompts.

## 1. Goal and approved architecture

Build a reliable local Japanese-to-English manga translation system reusing the validated Sugoi backend, with a new clean-room Chrome MV3 TypeScript extension for online and local manga readers. Preserve the existing offline pipeline, models, and legacy extension. The owner explicitly approved M0 and M1 using OCR-05P-R2; there is no need for R3.

Authoritative approved plan: [implementation_plan(2).md](https://chatgpt.com/library?file_id=libfile_fde3_f-a81060c354fc8191baff829ccb1ac3a4_5eba8e5cf9888191a7521d85fc31458b&account_id=personal). Read this file before changing the architecture; it is a Library file, not necessarily present in the local Windows checkout. Previous handover: [OCRManga_OCR-05P_Context_Handover(1).md](https://chatgpt.com/library?file_id=libfile_fde3_f-50d596b956848191aec5fe14b86f8f8a_5eba8e5cf9888191a7521d85fc31458b&account_id=personal).

M0 decisions: mandatory localhost token auth by default; one-time extension pairing; only print token file path, not the secret; explicit extension-origin allowlist and Host/Origin checks; internal nonce; backend remote URL fetching disabled; remove broken unqueued public batch endpoints; keep local web UI authenticated.

## 2. Repository boundaries

- Root: D:\OCRManga, ImaterialC/OCRManga, branch main. Tracks launcher start_translator.bat and future ocrmanga-extension/. Nested repositories are ignored; no submodule conversion.
- Backend: D:\OCRManga\manga-image-translator, standalone repo; reported origin https://github.com/zyddnys/manga-image-translator.git, branch ocrmanga/sugoi-ja-en-only. Do not push to upstream or create a fork without owner authorization. Backend code is not automatically persisted by root repo.
- Retired extension: D:\OCRManga\manga-image-translator-chrome-extension, standalone reference-only repository.
- Project reports: https://github.com/ImaterialC/A/tree/main/OCRManga/Reports . Prefer GitHub MCP, read actual files. Current Lead could read these reports but could not access Windows working tree directly.
- Backend HEAD reported at V2: d7ede06e605a52a8918929c13ae8b24a719ec3ba.
- V2 working-tree identity: b5c560b09a30c0e89a55b66f8505ea8a211f87b69304eeac1497d0f7fd666c04.
- Identity algorithm: SHA-256 of git diff --binary bytes followed by each untracked file in git status --short order as path NUL SHA-256(file bytes) LF. Tracked diff SHA-256: 5fc755c23d4d65526f4dd2bd98e97867d671664523a7dc143442bde6e659b76c.
- M1 source still uncommitted. No stage/commit/push/PR/merge authorization; do not mix pre-existing Sugoi changes with M1. Reconcile publication destination with owner after acceptance.
- Protected pre-existing changes: manga_translator/translators/sugoi.py (dirty) and test/test_sugoi.py (untracked). Model assets untouched in reports. Historical pre-M1 hashes were unavailable; repair-to-V2 preservation confirmed by report, not a claim of complete historical preservation.

M1 changed-file scope (13 files): manga_translator/mode/share.py; server/auth.py; server/jobs.py; server/request_extraction.py; server/sent_data_internal.py; server/instance.py; server/streaming.py; server/myqueue.py; server/args.py; server/main.py; server/index.html; server/manual.html; test/test_server_lifecycle.py. V2 status includes these plus the two pre-existing Sugoi files (15 total).

## 3. Completed work and evidence

Read these three reports directly when resuming:
- [M1-V1 failed verification](https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1_VERIFICATION_REPORT.md): F01 HTTP 200 instead of 409 on idempotency mismatch; F02 asyncio.Event bound to different loop, queue stalled. V1 report preserved.
- [F01-F02 focused repair](https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-F01-F02_REPAIR_REPORT.md): fixed fingerprint mismatch before reusable check; compatible Context test fixtures and terminal status 0 PNG assertions; loop-local lazy synchronization, queue position recheck, release budget before terminal signal. Four files changed. Three targeted tests passed.
- [M1-V2 final backend reverification](https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-V2_VERIFICATION_REPORT.md): 11 Sugoi tests and 16 lifecycle tests passed (single process), no stalls/event-loop errors; live authenticated GPU (RTX 3080 PID in nvidia-smi), offline flags, valid 720x360 RGBA PNG status 0, disconnect while worker locked, same-key reconciliation same job ID, distinct subsequent job success, unauthorized route 401, Chrome unlock via UI auth. Eight Sugoi source/test/model hashes match repair report. HEAD and working-tree identity unchanged; both verification launchers stopped, ports 8000/8001 clear. Report states UI rendering unverified due native picker; live crash not injected (unit recovery passed). Offline model choice during live probe not fully established: report mentions local CTD/48px OCR/Sugoi, corrected upscale by omitting block. Do not presume OCR was mocr.
- Lead directly read GitHub reports, not source or local runtime. All test evidence is agent-reported.

Verdict: backend verification PASS, F01/F02 closed, M1 final acceptance PARTIAL pending V3. No new Smart Agent needed unless a concrete failure emerges.

## 4. Immediate next authorized action — OCR-05P-M1-V3

Chores Agent, no new Plan, continuation of V2 tab if available; otherwise new tab using this handover. A V3 prompt has already been issued in prior chat; no evidence V3 ran yet. Do not repeat 27 passing tests if worktree identity matches above. If identity differs, stop and reconcile exact diff and affected gates.

Execute only:
1. Reconcile HEAD and working-tree identity. Start owned launcher D:\OCRManga\start_translator.bat with existing cached models.
2. Verify authenticated native web UI actual upload/translation/result rendering. Native picker was inaccessible. Prefer existing local Chrome DevTools DOM.setFileInputFiles or Playwright set_input_files if available, otherwise request owner manual file selection; no installing dependencies. Record observed rendered result, not just API success or HTTP 200.
3. Verify live crash recovery by controlled termination of ONLY the worker spawned for the verification, replacement readiness and subsequent successful translation. Record old/new worker process identity and evidence of recovery, no secret values. Do not disrupt other processes.
4. Confirm effective approved offline configuration in existing logs or these probes: detector ctd, OCR mocr, translator sugoi target ENG, inpainter none, colorizer none, upscale_ratio null (no upscaling); R2 includes full validated Pydantic JSON. Do not infer model use from installed inventory.
5. Report PASS/FAIL/UNVERIFIED, exact identity, evidence and cleanup of processes started for check. Produce OCR-05P-M1-V3_FINAL_VERIFICATION_REPORT.md; preserve V1/V2 history. No source or test edits, installs, downloads, stage, commit, push or merge.

When V3 report arrives, Lead should read it via GitHub and assess M1 against R2; if all applicable gates pass, mark M1 accepted and request explicit owner authorization for safe publication and destination. If genuinely blocked, identify exact residual gate and seek owner decision; do not silently waive. No automatic Git mutation. Do not rerun full suite without reason.

## 5. Remaining roadmap (approved R2)

M0 architecture lock (approved); M1 backend reliability/job reconciliation/admission/auth (implemented; final live gate pending); M2 MV3 extension core; M3 manual native online readers, chapter lifecycle/cancellation; M4 automatic viewport scheduler only after M3; M5 optional viewer interoperability (verify live installed MangaOnlineViewer/MangaLoader contracts first); M6 site registry/config UI; M7 local folder/ZIP/CBZ scrolling reader; M8 final integrated acceptance.

Important M2 guardrails: Chrome storage.local access restricted to TRUSTED_CONTEXTS before writing token; never expose token to content scripts; verify redirect permission handling in actual MV3 (manual fetch can yield opaque redirect; fail closed, don't loosen security); align 32 MB backend result cap and 25 MB Port transfer cap; reconcile backend job status before automatic retry; preserve subscriber cancellation isolation and legal origin/CDN permissions. Exact canonical SHA-256 idempotency key (M1 fix), atomic deduplication, mismatch 409. Never release lease until actual worker completion or confirmed termination/recovery. Treat terminal status 0 + valid decoded image as success, not HTTP 200 by itself. Ensure bounded upload, memory, queue, result retention, cache, archive inflation.

## 6. Orchestration conventions

Quota-first: Lead performs safe authorized remote operations; Other Web AI can independently review uncertain design/diff; local Chores handles deterministic tests; Smart only critical local core/GUI coding or focused repair, stop-after-coding and Remaining Tests handoff. Use task-delegator and agent-delegator skills if available, context-handover for heavy context. No repeated plan loop; distinguish verified evidence vs agent claims; no false-green. User chooses exact model/platform. Use human routing header outside concise English prompt (Agent, Mode, Sesi, Catatan). Keep one writer per overlapping scope, no unnecessary parallel tracks. User wants fresh session due context ~84% full. Continue at V3 without repeating V2.

