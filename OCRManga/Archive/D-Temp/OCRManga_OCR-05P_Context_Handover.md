# OCRManga — Lead Project AI Context Handover
Date: 2026-12-18 (Asia/Bangkok)
Checkpoint: OCR-05P architecture review — REVISE / implementation HOLD

Resume as the Lead Project AI for OCRManga. Do not start implementation from this handover alone. Reconcile the latest state first, respect authorization boundaries, and continue the planning/review workflow instead of repeating completed investigations.

## 1. Project purpose and owner requirements
- Build a reliable, free, local-first manga image translation system in Google Chrome. Translate Japanese to English using the existing Sugoi local backend. No paid translation or remote inference; no new model downloads without explicit approval.
- Online: recognize manga pages across different websites, process multiple pages in one chapter, support manual and automatic viewport-prioritized translation, retain the original image, recover individual failures, and handle chapter transitions without stuck or misapplied translations.
- Interoperate with third-party long-strip/all-pages viewers, particularly MangaOnlineViewer (Greasy Fork) and MangaLoader, without requiring those scripts for the native reader. Support optional per-site profiles and a generic fallback; not every website needs a hand-written profile if reliable shared templates or detection suffice.
- Local: user selects downloaded manga folders or archives, opens a Chrome extension reader with ordered continuous vertical scrolling, and uses the same translation, cache, and chapter lifecycle. Recommend folders + ZIP/CBZ for v1; RAR/CBR/7Z deferred pending agreement.
- Do not initiate unsolicited external navigation/tabs/popunders. Rawkuma's own advertising behavior is a separate issue; do not promise to suppress all host-site popups.
- User values practical tests, evidence, efficient use of agent quotas, and maintaining a working inference pipeline.

## 2. Working environment / repository baseline
Historical identifiers from local reports and prior Lead review; re-check before edits or Git operations. The owner's Windows machine is not the same as the ChatGPT/Codex cloud workspace.
- Owner project repository: https://github.com/ImaterialC/OCRManga (current layout/remote HEAD not independently reconciled).
- Root: D:\OCRManga.
- Backend: D:\OCRManga\manga-image-translator, branch ocrmanga/sugoi-ja-en-only, reported HEAD d7ede06e605a52a8918929c13ae8b24a719ec3ba.
  Upstream pinned source: https://github.com/zyddnys/manga-image-translator/tree/d7ede06e605a52a8918929c13ae8b24a719ec3ba
  Validated local working changes: M manga_translator/translators/sugoi.py; ?? test/test_sugoi.py. Preserve both; do not reset or replace them. Their latest committed/working-tree state is unverified following the repository repair.
- Existing PoC extension: D:\OCRManga\manga-image-translator-chrome-extension, reported HEAD 9946f8aaa0df092ee6bb270dd744ade8c4204f6f.
  Upstream pinned source: https://github.com/hcharbonnier/manga-image-translator-chrome-extension/tree/9946f8aaa0df092ee6bb270dd744ade8c4204f6f
  Loaded unpacked from dist. Retain as reference, not the proposed production architecture.
- Proposed new extension (NOT implemented/approved yet): D:\OCRManga\ocrmanga-extension.
- User's latest repository message: "sudah selesai masalah repo". Nested repository problem reported resolved; exact new Git topology, branch, remotes, SHAs and dirty files remain unverified. Do not claim merge/push/clean worktree or redo the repair without evidence. No Git mutation is authorized by this handover.
- Local launcher: D:\OCRManga\start_translator.bat (reported Python server/main.py --host 127.0.0.1 --port 8000 --use-gpu in offline Hugging Face mode). Public API 127.0.0.1:8000; worker 127.0.0.1:8001.
- RTX 3080 10 GB; use installed Sugoi V4 and Manga OCR. Protected asset root C:\Tool\Sugoi-Toolkit\Code, reuse via existing junctions. Historical provisioning: 14 protected hashes, 4 CTD/MOCR model files totaling 361.53 MiB; preserve. Do not overwrite/remove protected assets, install unrelated models, or assume additional GPU memory.
- Validated effective preset: translator=sugoi, target_lang=ENG, detector=ctd, OCR=mocr, inpainter=none, upscale=0, colorizer=none. Match validated settings exactly first; deviations require explicit review and no surprise model downloads.
- Use existing Python .venv, offline models and unittest. Plan reports Pillow 13.0.0, unittest/httpx available; pytest not installed in that venv. Verify before relying on versions.

## 3. Completed milestones & evidence boundaries
Historical local-agent reports unless expressly identified as source review. Lead has not personally rerun Windows/GPU/Chrome tests.
- OCR-01/02: Sugoi JA→EN implementation validated, 11/11 tests and 13/13 CUDA lifecycle checks reported PASS.
- OCR-03: synthetic image translation pipeline PASS.
- OCR-04A: streaming translation PASS; reported cold 39.696 s, warm 2.55 s, distinct 600x400 output. Proof-of-concept local API works.
- OCR-04R: initially blocked by Chrome MCP configuration; subsequently recovered. Installed chrome-devtools-plugin v1.14.0 supplied skills only, not MCP registration. chrome-devtools-mcp@1.17.0 CLI confirmed with --version/--help; configured separately in Antigravity. Later local reports successfully called Chrome DevTools MCP and installed/operated unpacked extension.
- OCR-04B/C: real Rawkuma single-image translation succeeded; multi-page and subsequent chapter operation FAILED. Do not conflate one successful image with integration acceptance.
- OCR-04D: local controlled reproduction and static audit identified root causes below. Previous temporary backend stopped; reports said no remaining Python process/listeners on 8000/8001 at that checkpoint. Current live status unverified.
- OCR-05P: Smart Agent generated architecture plan in read-only Plan mode. Lead reviewed and issued REVISE, not READY. No implementation authorized.

## 4. OCR-04D root cause and defect inventory
Confirmed by reported controlled reproduction:
1. PIL metadata containing IFDRational serializes fractions.Fraction. RestrictedUnpickler rejects it in manga_translator/mode/share.py (~31–37, 138–170; error at 161). Worker lock is acquired before request validation/deserialization; pre-task exception returns 500 and leaves /is_locked true indefinitely. Normal valid request releases lock.
2. server/myqueue.py (~108–148): main server sees executor available (busy=False, /queue-size=0) although worker remains locked. Valid subsequent request reaches worker and returns 429. This explains the "works once / fails afterward" pattern in the observed case.
3. server/request_extraction.py (~61–73): detached streaming task. Public POST /translate/with-form/image/stream returns HTTP 200 even when worker fails. Captured frames: status 3 queue position 0; status 4 waiting; terminal status 2 "Translation failed: 429: ... some Method is already being executed." HTTP 200 alone is not success.
4. Rawkuma external tabs: local agent reproduced site-originated popunders even with extension disabled, using tabs.onCreated / webNavigation.onCreatedNavigationTarget. Treat extension-origin and site-origin navigation separately. Preserve evidence; do not visit ad destinations.

Confirmed in source, full live regression still pending:
- Existing dist/background.js ~336–408: processingList.add before early null-blob return and unguarded fetch, no guaranteed finally cleanup; stuck cache keys, retry gets "Already in processing list". Live injected-failure regression unverified.
- dist/background.js ~246–252: status 2 incorrectly handled like progress; terminal failure not correctly surfaced.
- manga_translator/mode/share.py ~61–80: one shared progress_queue across requests, potential stale frames if a client disconnects and worker continues. Live mid-stream failure scenario unverified.
- server/streaming.py: raw pickle.loads in internal response path. server/sent_data_internal.py supports headers; nonce propagation incomplete; server/main.py logs nonce and has wildcard CORS. Temporary --nonce None was a diagnostic workaround only, NOT a production setting.
- PoC contentScript.js: port reconnect without re-binding listeners, broad permissions, generic large-image filter (~700k pixels), weak DOM identification/overlay lifecycle, HTTP-oriented forceTranslate, heavy JSON binary transport/storage/polling. Refer to pinned upstream and actual local state for exact lines.
- Rawkuma reported chapter DOM: 23 ordered images from cdn.rawkuma.com (1125x1600), inside section.w-full.flex.flex-col.justify-center.items-center.text-accent; standard Prev/Next MPA links. Historical observation, not a permanent template assumption. Verify actual current DOM and CDN permissions before adapter coding.

## 5. Chrome/Antigravity local test workflow
- Antigravity: fastsh MCP for bounded local shell/diagnostics, separately registered chrome-devtools MCP for local Chrome automation. Installed plugin skills alone are not a server. Do not repeat installation troubleshooting unless capability regresses.
- Historical MCP registration used command npx, args chrome-devtools-mcp@latest, --categoryExtensions, --isolated, in C:\Users\Cornelia\.gemini\config\mcp_config.json. CLI version observed 1.17.0. Verify actual tools and current config first; do not overwrite user's global settings automatically. Use an isolated or dedicated test Chrome profile, never personal profile.
- Tools used successfully: list_pages, install_extension, list_extensions, trigger_extension_action, navigate_page, evaluate_script, take_snapshot, take_screenshot, list_console_messages. Chrome version reported 158.0.8127.108 (historical).
- Prefer actual local MCP tools and research official Antigravity/Chrome MCP documentation or CLI help when capability is uncertain. Do not claim cloud browser can load user's Windows unpacked extension. Test only allowed local resources and explicitly intended websites.
- Use bounded synthetic fixtures first; separate automated/stubbed and genuine GPU/Chrome tests. Stop temporary processes and report cleanup. No model downloads, unrelated configuration changes, or personal profile modifications.

## 6. Reference materials and reusable architecture ideas
Already supplied in chat; do not ask owner to re-upload unless access is genuinely unavailable. Read the current files or pinned sources when needed:
- MangaOnlineViewer.txt: Tago MIT header, older 2025.02.08 variant. Site/template rules, listImages/listPages, lazy/wait logic, folder selection, JSZip ZIP/CBZ, natural numeric order, blob URLs, PageImgN DOM.
- Adult.txt: reference only for generic reader architecture, newer 2026.10.17.build-2343 MIT metadata; Lit Web Components / <manga-online-viewer> Shadow DOM, browser image-fetch pool 5–20, viewport-prefetch and finally cleanup. This is image fetching, NOT acceptable simultaneous GPU inference. Do not incorporate explicit content or site lists indiscriminately.
- MangaLoader.txt: older 1.11.29, selector/function adapters and progressive loading. Upstream https://github.com/fuzetsu/manga-loader; MOV https://github.com/TagoDR/MangaOnlineViewer. Verify actual installed viewer versions and contracts (older light DOM vs newer Shadow DOM), dynamic activation and handoff, not just a guessed selector. No wholesale script copy or executing imported JS.
- Library reference IDs:
  implementation_plan.md — libfile_fde3_f-ed0b4ce6f4f481919613396139b6c8ea_5eba8e5cf9888191a7521d85fc31458b
  MangaOnlineViewer.txt — libfile_fde3_f-7853bdbc49208191a245a737b1e02fd0_5eba8e5cf9888191a7521d85fc31458b
  Adult.txt — libfile_fde3_f-2c0e22be1ad88191bc28b75dbad25224_5eba8e5cf9888191a7521d85fc31458b
  MangaLoader.txt — libfile_fde3_f-8566503806a481919d06e2cc12c50e7c_5eba8e5cf9888191a7521d85fc31458b
  task-delegator.md — libfile_fde3_f-a7b48392d2008191bcf1f4edb917a634_5eba8e5cf9888191a7521d85fc31458b
  agent-delegator-chatgpt.md — libfile_fde3_f-66ab784ad5908191b40206e42c0a2b6d_5eba8e5cf9888191a7521d85fc31458b
  ai-meeting-invite-gpt.md — libfile_fde3_f-2beaafa9e8348191a7604a368f5557f2_5eba8e5cf9888191a7521d85fc31458b
  context-handover.md — libfile_fde3_f-8d75dba64b788191ac2bcc153ced3cc4_5eba8e5cf9888191a7521d85fc31458b
  Historical reports: Pasted text(5).txt — libfile_fde3_f-9f3bfc37131481918a98aa2161877952_5eba8e5cf9888191a7521d85fc31458b; Pasted text(6).txt — libfile_fde3_f-a1a7fd4f96408191829e4fdec25f72ae_5eba8e5cf9888191a7521d85fc31458b; Pasted text.txt — libfile_fde3_f-e495dff627f0819182d51cc1b349e5c8_5eba8e5cf9888191a7521d85fc31458b.
  Library IDs are retrieval pointers, not paths; if unavailable, use filename search or owner-supplied exact artifact.

## 7. OCR-05P plan review and required revision
The original implementation_plan.md was re-read for this handover: Library version 0, 556 lines, 51,146 bytes. It is NOT a reviewed revised plan. The Lead awaits the revised Plan Artifact.
Provisionally supported architectural direction, pending owner/independent review:
- Minimal-diff reliability fixes to existing backend (retain working inference, routes and launcher compatibility); avoid wholesale rewrite or unnecessary pickle allowlist expansion. Normalize safe decoded pixels, apply orientation deliberately, discard unnecessary metadata, handle unknown/corrupt inputs; lock lifecycle and per-request progress isolation.
- New clean-room MV3 TypeScript extension in ocrmanga-extension; Vite or comparable build, Vitest, bundled resources/icons, no external UI CDNs; leave PoC as reference.
- Unified jobs, bounded IndexedDB blob cache (content hash + effective config/model fingerprint), non-destructive overlays, user-visible retry and Original/Translated toggle, declarative site registry, native and third-party adapters and built-in local reader. Prefer URL metadata transport where safe, bounded blob/chunk transport otherwise. Avoid storage.local for large image payloads.
- Recommend opt-in site and necessary CDN permissions; no blanket all-URLs access by default. ZIP/CBZ + folders first; other archives deferred. These are Lead recommendations, not explicit owner choices.
Mandatory revision gates before READY:
1. Fix presets: original plan proposes lama_large/default inpaint and mocr/48px; preserve exact validated no-inpaint Sugoi preset by default, no automatic extra downloads.
2. One authoritative inference admission/serialization policy across ALL tabs, manual/auto clients and local reader. Browser fetch concurrency may be independent; never assume per-tab or MV3-memory queue controls global GPU. Clarify dedup scope and queue backpressure.
3. Explicit job/request IDs, state machine, leases and terminal outcomes, cancellation distinction (client detach/abort vs confirmed worker completion), single ownership and health/restart reconciliation. Do not release an executor early because HTTP stream closed. Ensure invalid methods/payloads/worker 500/429 cannot wedge worker or misreport readiness; no unbounded retry.
4. Isolate progress queues per request; guarantee cleanup in all paths including invalid body/method, disconnect, cancellation, failure and simple_execute. Test true disconnect with a running worker, not only a stub returning immediately. Correlate frames/job identity.
5. Harden local API AND worker RPC authentication; propagate X-Nonce internally, protect tokens from logs/content scripts/page JS, bind loopback, least-privilege and explicit origin/host policy, avoid wildcard CORS as protection. Do not use --nonce None for normal operation. Restrict internal methods/deserialization and preserve legitimate routes; specify pairing/credential flow. No raw untrusted pickle loads.
6. Preserve existing API/stream compatibility where feasible; define status 0 success, 1 progress, 2 terminal error, 3 queue, 4 waiting and actual HTTP failure handling, malformed/truncated/oversized frames and retries. Terminal status 2 is failure even with HTTP 200. Health differentiates busy from unhealthy and authentication/worker failure.
7. MV3 worker suspend/restart, port reconnect/listener setup, missing results or stale epochs: reconcile authoritative backend job status and persistent metadata/cache; no reliance on ephemeral processingList; no duplicate inferences or stale overlays. Distinguish accepted request from final completion. Local reader and online sites obey same coordination.
8. Validate source image acquisition: permitted origins/URLs, redirects, MIME plus decoded dimensions/bytes, limits for data/blob/chunks, avoid arbitrary privileged fetches or page-to-privileged confused deputy. Preserve legitimate CDN auth scenarios without leaking credentials. No executing imported rules; validate constrained declarative matchers/selectors.
9. Chapter identity and lifecycle BEFORE automatic scheduling. MPA/SPA/lazy load/container/active-viewer transitions, reject late results, release blob URLs, detach observers and overlays; avoid duplicate work on native→viewer handoff. Site profiles are optional; user override precedence must be explicit.
10. Navigation guarantee only for OCRManga's own navigation/actions; own overlay control event isolation cannot guarantee blocking site capture-phase/popunder scripts. Test website with extension disabled vs enabled, attribute new tab/navigation initiators; never auto-click site chapter links. Owner-initiated settings/local reader tabs are legitimate.
11. Version-specific MOV/MangaLoader contracts and fixtures, observe actual supported DOM, safe fallback if closed/unknown shadow roots, no unsupported claims. Rawkuma selectors require live validation; exclude logos, ads and placeholders.
12. Local archive safety: ZIP/CBZ and folders, deterministic natural sorting, exclude nonimage entries, bounded expansion/count/size/dimensions/decompression, reject dangerous entries/path traversal, cleanup/caching; no silent extraction to disk or remote data upload. Explicit unsupported/encrypted/corrupt archive behavior.
13. Evidence-driven milestone gates: protected Sugoi regressions, malformed image/metadata, invalid method, worker lock and lease consistency, authenticated startup, stream failure/abort, concurrent clients, worker crash/recovery, MV3 restart/reconnect, raw native multiple pages, retry, chapter switching, viewer handoff, local archives. Report actual PASS/FAIL/BLOCKED/UNVERIFIED, not aspirational tests.

Suggested revised milestone ordering (not authorized execution):
M0 architecture/repository reconciliation and acceptance; M1 minimal backend reliability/security; M2 MV3 core + protocol/cache/coordinator; M3 manual native Rawkuma multipage with retry; M4 chapter lifecycle; M5 auto viewport scheduler; M6 third-party viewers; M7 local scrolling reader; M8 declarative site profiles/options; M9 integrated QA. Confirm dependencies, measurable acceptance criteria and boundaries in revised plan.

## 8. Owner's delegation and review workflow
- Work in Indonesian for owner discussion; concise English prompts for external agents. Lead is accountable for architecture, evidence, review and coordination, not a passive note taker.
- Quota-first: Lead directly handles authorized safe remote/read-only tasks and review; Other Web AI independent critique/remote verification; Chores Agent bounded local mechanical work/testing; Smart Agent only critical local architecture/core/GUI or genuinely complex debugging. Split before escalating; no unnecessary costly agent loops. If parallel work is explicitly authorized, 2–3 disjoint tracks max, one writer per overlapping area/branch.
- Use task-delegator / agent-delegator / context-handover skills if available, or previously supplied Markdown manually. Never claim a skill/MCP is installed just because a file exists. Native Plan mode only if verified read-only; give goal + pointers, not a pre-baked implementation. Review PLAN as READY / REVISE / UNVERIFIED. Revision prompt contains delta and acceptance gaps, not redundant full prompt. For costly execution prompts self-audit evidence, scope, quota, pointers and zero-cosmetic work; route verdict KEEP AS-IS / REWRITE / DOWNGRADE TO INVESTIGATION / CANCEL / HOLD as relevant.
- State Agent / Mode / Session outside the English agent prompt. Smart implementation stops after coding/self-check; list Remaining Tests for separate bounded agent execution, unless otherwise authorized. Do not fabricate tests or perform a huge retest of established gates without reason.
- Recommend AI Meeting for major design uncertainty or confirmation bias; independent reviewer should see repository-first pinned links, proposal and evidence boundaries. Use ai-meeting-invite-gpt.md for neutral English invitation; downloadable Markdown or copyable fallback. Do not require user to re-upload references already accessible, or publish private plan without authorization. Context handover is appropriate after architecture lock and major checkpoints.

## 9. Immediate next permissible action
1. Wait for/obtain the revised OCR-05P Plan Artifact from the same Smart Agent read-only Plan session. Do not assume the original implementation_plan.md is revised. If the owner has not run the revision yet, direct them to the existing revision prompt or reproduce a concise delta using Section 7.
2. Reconcile repository only as needed via read-only evidence (owner has reported repair complete; distinguish that from direct verification). Do not make new code or Git mutations simply because the repair is done.
3. Audit revised plan against all gates above, preserve architecture constraints, flag open decisions explicitly. If still REVISE, send bounded revision delta. If credible, conduct independent AI Meeting/critique, then obtain owner agreement and authorization for milestone execution.
4. After architecture is locked and authorized, delegate M1 only with precise scope, protected files and regression gates. No implementation, installation, push, PR, merge or broad configuration change is currently approved by this handover.

Current verdict: OCR-05P REVISE; architecture not locked; implementation HOLD. Repository repair reported complete by owner, not independently verified. No new source files or repository changes made by Lead while preparing this handover.

