# OCRManga — Lead Project AI Context Handover
Date: 2026-12-18
Checkpoint: OCR-05P-M2 implemented; independent source audit and sandbox verification pending.

Resume as OCRManga Lead Project AI. The owner is rotating to a fresh chat, intends to upload the OCRManga source archive, and wants a higher-reasoning model to independently find bugs, blockers, and contract violations, not merely run existing tests. Avoid reopening completed R2 planning and M1 verification. Discuss decisions in Indonesian, use concise English for technical briefs/reports. Prioritize quota and evidence quality.

## 1. Goal, governing plan and authority
- Build a free, local-first Japanese-to-English manga translator with the existing Sugoi/MangaOCR backend and a new clean-room Chrome Manifest V3 TypeScript extension for online/native readers, optional viewer integration, and local folder/ZIP/CBZ scrolling readers.
- Authoritative R2 reference recovered in this session:
  [OCR-05P-R2_Implementation_Plan_Reconstructed.md](https://chatgpt.com/library?file_id=libfile_fde3_f-abf3a5e476288191b2ec80e41cc74832_5eba8e5cf9888191a7521d85fc31458b&account_id=personal)
  It is a 512-line/49,369-byte reconstructed reference, saved under Library folder manga OCR. Read it in the fresh chat. Original implementation_plan(2).md became inaccessible; the reconstruction is not a byte-for-byte copy or a new R3. Exact missing details must be derived from accepted source instead of guessed. M0/M1 are accepted; R2 remains approved.
- The owner explicitly instructed: no commit, everything already matches, proceed to M2. No stage, commit, push, merge, fork, submodule conversion, release or publication.
- Active task is independent audit and verification of uploaded source in sandbox, identify concrete bugs/blockers, report proof and narrowly scoped repair recommendations. Do not silently modify production source or tests, expand into M3+, or authorize repairs/publication. Temporary isolated test harness or fixtures are fine if disclosed; retain original uploaded bytes.

## 2. Repository boundaries and accepted M1 baseline
- Root Windows checkout: D:\OCRManga; owner repo ImaterialC/OCRManga, main. Root tracks start_translator.bat and new ocrmanga-extension/. Nested backend and retired extension are intentionally ignored; no submodule conversion.
- Backend: D:\OCRManga\manga-image-translator; standalone upstream origin historically https://github.com/zyddnys/manga-image-translator.git, branch ocrmanga/sugoi-ja-en-only. Do not push upstream.
- Retired legacy extension: D:\OCRManga\manga-image-translator-chrome-extension, reference-only, no edits.
- M2 new extension: D:\OCRManga\ocrmanga-extension.
- Reports: D:\A\OCRManga\Reports and https://github.com/ImaterialC/A/tree/main/OCRManga/Reports.
- Accepted backend HEAD: d7ede06e605a52a8918929c13ae8b24a719ec3ba.
- Accepted backend working-tree SHA-256: b5c560b09a30c0e89a55b66f8505ea8a211f87b69304eeac1497d0f7fd666c04.
- Tracked diff SHA-256: 5fc755c23d4d65526f4dd2bd98e97867d671664523a7dc143442bde6e659b76c.
- Identity algorithm: SHA-256 of raw git diff --binary bytes followed by each untracked path in git status --short order as path NUL lowercase SHA-256(file bytes) LF.
- M1 scope (13 files): manga_translator/mode/share.py; server/auth.py; server/jobs.py; server/request_extraction.py; server/sent_data_internal.py; server/instance.py; server/streaming.py; server/myqueue.py; server/args.py; server/main.py; server/index.html; server/manual.html; test/test_server_lifecycle.py.
- Pre-existing protected changes: manga_translator/translators/sugoi.py (dirty), test/test_sugoi.py (untracked); preserve all cached models/assets. Backend uncommitted at latest reports. No reset/clean/stash. An archive without .git cannot independently reproduce the Windows Git identity; record source manifest hash and evidence boundaries, do not fake equivalence.

## 3. Completed M1 — do not rerun absent concrete reason
- M0 secure localhost API: mandatory token auth, explicit Host/Origin allowlist, one-time extension pairing, internal nonce, loopback binding, protected native UI cookie flow, no public remote URL fetch, no broken unqueued public batch endpoints, print token file path only.
- V1 F01 key fingerprint mismatch 200 rather than 409 and F02 asyncio loop binding/queue stall; focused repair fixed both. V2: 11 Sugoi + 16 lifecycle tests passed in one process, real authenticated offline GPU translation, disconnect/reconciliation same job ID, terminal decoded PNG, subsequent successful job; protected eight hashes matched repair report.
- V3: live native Chrome uploaded and rendered 960x540 translated PNG; UI selected/defaulted 48px OCR, not proof of R2 API preset. R2 does not force native UI default to mocr. No crash was injected in V3.
- V4: accepted explicit API preset with ctd, mocr, sugoi target ENG, inpainter none, colorizer none, upscale ratio null/revert false; live CUDA MangaOCR/Sugoi logs, terminal success 0, decoded 960x540 RGBA PNG. Controlled termination of owned worker PID 37424, triggering request terminal 2, replacement PID 26580 healthy with restarts 1, distinct subsequent successful translation. Same accepted source identity before/after. No independent complete worker config dump; parsed Config and live logs support preset. Lead reviewed reports, not direct Windows runtime.
- Evidence: https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1_VERIFICATION_REPORT.md ; https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-F01-F02_REPAIR_REPORT.md ; https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-V2_VERIFICATION_REPORT.md
- V3 and V4 local reports: OCR-05P-M1-V3_FINAL_VERIFICATION_REPORT.md, OCR-05P-M1-V4_FINAL_VERIFICATION_REPORT.md. V3 supplied as attachment, V4 pasted; don't assume published. Earlier V2 context file: https://chatgpt.com/library?file_id=libfile_fde3_f-c75ecf6f44088191b9a4a46f047af624_5eba8e5cf9888191a7521d85fc31458b&account_id=personal.
- M1 accepted locally, no additional test agent or Git operations. If independent audit finds a concrete regression/interface mismatch, isolate and report evidence rather than waive or reopen every M1 gate.

## 4. Latest M2 Smart Agent handoff (reported; source not yet independently inspected)
M2 implementation reported completed in D:\OCRManga\ocrmanga-extension. Claimed M1 identity unchanged and no Git mutations. Changed/created files:
- .gitignore, package.json, tsconfig.json, vite.config.ts, vite.content.config.ts, vitest.config.ts, manifest.json, three PNG icons (16/48/128).
- src/shared/: types.ts, defaults.ts, hash.ts, protocol.ts, storage.ts, ui.css.
- src/background/: trust-validator.ts, image-fetcher.ts, api-client.ts, cache-db.ts, job-coordinator.ts, service-worker.ts.
- Content client.ts, popup.html/popup.ts, options.html/options.ts.
- tests/: defaults-and-hash.test.ts, protocol-and-port.test.ts, trust-and-fetcher.test.ts, cache-db.test.ts, coordinator-reconciliation.test.ts.

Reported derived contracts to verify directly from source:
- Config canonicalization via Config.model_validate and server/jobs.py:canonical_config_json, 1231 bytes sorted JSON without whitespace; computeIdempotencyKey SHA-256(imageBytes || 0x00 || utf8(canonicalConfig) || 0x00 || utf8(modelFingerprint) || 0x00 || "image"), hex64; model_fingerprint from /auth/pair and /health/details. Validate semantic parity, not just regex. Inspect actual server fingerprint vs client identity, endpoint marker, effective config changes, cache keys, and failure behavior; do not assume this algorithm is correct merely because hash is hex.
- Protocol: 1-byte status + 4-byte big-endian length; caps status 0 32 MB, 1 4 KB, 2 16 KB, 3/4 64 B. Status 0 valid decoded PNG only, status 2 failure even on HTTP 200. Parser claimed to reject unknown, over-cap, truncated, trailing/duplicate terminal, invalid PNG. Derive exact behavior from actual source, including stream chunk boundaries and terminal semantics.
- 25 MB Port result cap vs backend 32 MB: explicit RESULT_OVER_CAP rather than truncation; ~1 MB raw chunks encoded base64 for Chrome JSON Port. Check decoded aggregate and serialized size/ownership/reassembly limits; valid backend 25–32 MB result intentionally cannot be delivered through M2 Port.
- chrome.storage.local and session (if supported) set TRUSTED_CONTEXTS before token reads/writes. Manifest host permissions localhost, optional per-origin permissions, dynamic content script standalone IIFE. Pairing token trusted extension only.
- Trust validator claims block localhost/private/link-local/metadata/integer-literal hosts, omit credentials/API tokens, manual redirects, fail closed opaque redirect/status 0, <=5 hops with permission checks. Distinguish literal host checks from DNS-resolved private destination behavior: do not overclaim.
- JobCoordinator stores metadata only in chrome.storage.session, reconciles GET /jobs/{jobId} or /jobs/by-key/{key}, reattaches /stream or /result before retry, isolates per-subscriber cancellation/disconnect. Claimed no retries 401/403/400/413/422/409/410.
- Minimal popup/options pairing and synthetic translation test UI. M3 production adapters/overlays not implemented.
- Agent initially tsc --noEmit passed src/**/*.ts but found config/test Node-types/Response BodyInit/mock-typing problems; made changes, then stopped. **No final typecheck/build/Vitest execution after last edits.** Do not treat as passed.

## 5. Verification attempts and present blockers
- M2-V1 delegated to Chores Luna. It refused authentication, token-exposure, permission, redirect, private-IP verification. No commands run; no files changed/report published.
- Split M2-V1A to ordinary tsc/build/Vitest. Luna reported BLOCKED: PowerShell could not find tsc, exit 1; no npm run build/test, no source or Git changes. This is reported command availability failure, not proof of TypeScript error. Avoid another blind global tsc attempt. Local dependency executable (e.g. node_modules/.bin/tsc or Windows .cmd) or package script can be used when installed; inspect scripts.
- Prior sandbox had Node v24.24.0 and npm 11.21.3; no source archive or local tsc on PATH. New chat tool/environment state may differ. Discover actual access. Network/npm installation may be blocked; don't claim success or bypass restrictions. Distinguish missing dependency/environment from confirmed source defects.
- Owner now intends to upload OCRManga source (ideally root launcher, M1 backend source/tests, M2 extension source/tests/package manifest+lock). Exclude credentials, API/nonce files, .env secrets, model binaries/cache, .venv, node_modules, dist, large generated output and unrelated user data. Exclude .git if sensitive; optionally provide separate sanitized status/HEAD/diff identity manifest. Retired source is optional read-only reference. Use attached ZIP directly; never assume access to Windows D: drive.
- M2 status: IMPLEMENTED, not accepted, no verified final tests.

## 6. Next task: independent sandbox audit and verification (M2-V1A + focused audit)
1. Read reconstructed R2 plan and actual uploaded archive. Inventory, ensure safe extraction into scratch (reject traversal/absolute paths, unintended links, excessive size); keep original source bytes intact, record SHA-256/archive and source manifest pinned identity; distinguish missing backend/lock/test files. Inspect project-local instructions and package scripts before running. Do not leak secrets.
2. Reconcile M2 implementation against actual M1 backend source interfaces, manifest/security boundary and approved R2. Perform substantive adversarial code review, not just accepting agent claims. Prioritize correctness failures and security/integrity breakage, runtime blockers, race conditions; give exact file:line evidence and reproducer/tests. Focus:
   - API pairing/auth/origin, exact request config and model fingerprint, key collision/conflict/retry semantics, decoded PNG and stream limits.
   - SW restart/reconnect while queued/running/completed/failed; persisted ledger before POST and lost response; duplicate POST/inference; reconciliation before retry, dedup atomicity, stale epochs, subscriber/cancel isolation, cleanup.
   - Cache key/expiry/LRU/resource accounting and error handling, bounded image fetch and chunking/reassembly; actual byte caps and decoded dimensions; malformed terminal result cases.
   - Secure token storage before access; sender/context authorization, dynamic registration/revocation, origin/CDN permission enforcement, fail-closed redirect and literal/private destination policy; use controlled local/synthetic tests, no external unauthorized probes.
   - Actual manifest, Vite output, worker/content script format and asset paths, popup/options functionality, test adequacy (mock-only checks don't prove actual browser behavior).
3. Run ordinary final typecheck using local compiler/npm script, npm run build, npm test on unchanged source if dependencies available. Use lock/reproducible dependencies where present and authorized environment allows; no global installs, secret/model downloads, arbitrary package fetch workaround. If blocked, record exact command/error and continue independent static review where possible. Do not amend source/tests to turn red green. Add temporary synthetic harness outside original tree only if needed to make a finding reproducible and disclose it.
4. Report actual toolchain, archive/source identity, commands, exit codes, test counts, artifact inventory, failed tests, prioritized findings/blockers and exact reproduction. Separate VERIFIED PASS / FAIL / BLOCKED / UNVERIFIED; distinguish source bug vs missing runtime/tooling, static inference vs observed failure. Provide a concise repair recommendation and gate-specific remaining tests; don't patch production or reopen architecture unless explicitly approved.
5. If M2 audit finds concrete blockers, halt M2 acceptance and route only targeted repairs. No unnecessary repeated full suites; reverify affected gates after accepted fix. If source/build/tests pass, M2 still needs live M2-V1B/C on owner's Windows Chrome/GPU.

## 7. Live gates remaining after sandbox
- Dedicated isolated Chrome profile + accepted start_translator.bat; pre-pair auth negative and authenticated pairing, verify TRUSTED_CONTEXTS on actual Chrome without printing credentials, optional permission grant/revoke and dynamic registration, controlled redirect/private-destination negative behavior; actual MV3 opaque redirects may be fail-closed. Avoid claiming complete DNS/private IP protection if not demonstrated.
- Live synthetic request -> decoded PNG UI preview and IndexedDB cache, repeated same key hits cache/no duplicate GPU run.
- Real SW stop/restart using distinct uncached job, confirm running before stop, attach/reconcile same backend job/result, record job IDs, POST counts and exactly one inference; completed cache hit alone isn't restart proof. Clean up only owned processes/profile. Windows local RTX 3080/CUDA/Chrome unavailable in prior cloud sandbox; don't conflate simulation/static with live proof.
- M2 exits only when relevant build/tests, real pairing, trusted boundary and SW restart/no duplicate inference evidence satisfy R2. The owner's local agent previously refused some verification jobs; don't try to disguise requests or bypass tool limitations. Route genuine live leftovers to capable authorized local environment or manual owner test.

## 8. Roadmap and orchestration
M0 approval done; M1 accepted; M2 active. M3 native online/manual multi-page + chapter lifecycle/cancellation; M4 viewport auto scheduler after M3; M5 verified installed optional MangaOnlineViewer/MangaLoader interoperability; M6 declarative site registry/options; M7 local folder/ZIP/CBZ scrolling reader; M8 integrated final QA.
Use quota-first workflow: Lead directly handles sandbox and remote read-only work; Smart Agent only genuinely required core/GUI/focused repair, stop-after-coding + Remaining Tests; Chores bounded local verification. Owner selects models. No redundant plan cycle or premature M3. Prioritize concrete evidence and clear stop/go decisions.
