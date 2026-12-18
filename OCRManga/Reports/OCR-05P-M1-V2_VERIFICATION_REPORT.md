# OCR-05P-M1-V2 Final Backend Reverification

Date: 2026-12-18  
Result: **PASS with one UI rendering gate UNVERIFIED**. Both complete regression suites passed. Live authenticated offline GPU inference, disconnect/reconciliation, worker health, and terminal image decoding passed. The local UI authenticated and rendered its unlocked application, but the UI translation result view could not be exercised because the native file picker was not addressable through the available computer control surface.

## Scope and references

Verification only. No source or test files were edited, and the source repository was not staged, committed, pushed, or merged. The V1 verification and F01-F02 repair reports were read from the local A mirror and preserved as historical evidence. The approved OCR-05P-R2 plan artifact was not present in the searched local A/project folders; GitHub content retrieval was unavailable because the connected GitHub account was not connected. The V1 procedure and repair report were reused.

- [V1 verification report](https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1_VERIFICATION_REPORT.md)
- [F01-F02 repair report](https://github.com/ImaterialC/A/blob/main/OCRManga/Reports/OCR-05P-M1-F01-F02_REPAIR_REPORT.md)
- Approved plan artifact: **UNVERIFIED / unavailable locally**

## Source revision and working-tree identity

- Repository: `D:\OCRManga\manga-image-translator`
- Branch: `ocrmanga/sugoi-ja-en-only`
- HEAD before and after: `d7ede06e605a52a8918929c13ae8b24a719ec3ba`
- Working-tree identity: `b5c560b09a30c0e89a55b66f8505ea8a211f87b69304eeac1497d0f7fd666c04`
- Identity algorithm: SHA-256 of `git diff --binary` bytes followed by each untracked file in `git status --short` order as `path NUL SHA-256(file bytes) LF`.
- Tracked diff SHA-256: `5fc755c23d4d65526f4dd2bd98e97867d671664523a7dc143442bde6e659b76c`
- Tracked diff: 11 modified files, 2,527 insertions and 608 deletions.
- Untracked files: `server/auth.py`, `server/jobs.py`, `test/test_server_lifecycle.py`, `test/test_sugoi.py`.
- The four focused repair files were present. SHA-256: `server/jobs.py` `d4ec21bd2e906d26ff1d782f557265c4b365e8d6071fbbbe3ca5f1994370c7681`; `server/myqueue.py` `9c33aa75f339076683f9c3c89bc4ab3a7abcf8d7e70677c3f23d1c92b0662482`; `server/instance.py` `d6c6fbe07832dbea2e596f4298226df28eeaddbe42596eb19a48217df97884aa`; `test/test_server_lifecycle.py` `611fc2a04885f0e13d88557893a454dcea89d813a665330fc5e248df81ef4d6b`.
- Final `git status --short` matched the initial status and this path list. No source changes resulted from verification.

## Protected Sugoi assets

All eight current hashes match the after-repair hashes in the F01-F02 report.

| Protected file | Current SHA-256 | Repair report match |
|---|---|---|
| `manga_translator/translators/sugoi.py` | `21dcd0dbbf2290e0de8cccca241abcdb99cf3e7b243c10b9f11950efc594430b` | PASS |
| `test/test_sugoi.py` | `83799f2d12eb077be148bc97a50981af5cade47de32b407ee281844d0cb6c43e` | PASS |
| `models/translators/sugoi/big-ja-en/config.json` | `3e732fbc16f7155d1354f96e746092f95f290d6b0a0cac56e9e4a1dd7ddb13d2` | PASS |
| `models/translators/sugoi/big-ja-en/model.bin` | `de9bbeeb1b74716536c08a82e44d4ce1950b3cf690c4a426f6ce44a6c1c17a3d` | PASS |
| `models/translators/sugoi/big-ja-en/source_vocabulary.json` | `1ae20a6f46611cfd6766fc9dd289747ec835aebbc27a161c1ab4bd311912af4c` | PASS |
| `models/translators/sugoi/big-ja-en/target_vocabulary.json` | `ad53ade1465d0752842772e1e1d5c5eb870afb9b42de99a8a23442008a4a35e8` | PASS |
| `models/translators/sugoi/spm.en.nopretok.model` | `183aad11f5fa48b21fdbbb7a97082d160b86cbcc4f9dc5e61d0eebd48390d36a` | PASS |
| `models/translators/sugoi/spm.ja.nopretok.model` | `1bff3529a8e0bd898f00707a4e36dc16540d84112cc8a4a14462c0099e4aab9d` | PASS |

## Regression commands

| Command | Exit code | Result |
|---|---:|---|
| `\.venv\Scripts\python.exe -m unittest discover -s test -p "test_sugoi.py" -v` | 0 | PASS — 11 tests in 0.144 s |
| `\.venv\Scripts\python.exe -m unittest discover -s test -p "test_server_lifecycle.py" -v` | 0 | PASS — 16 tests in 2.612 s, one process |

The complete lifecycle run included auth/host-origin checks, F01 idempotency mismatch and zero-duplicate reconciliation, 429 saturation, subscriber isolation, timeout/crash recovery and circuit breaker, EXIF/IFDRational normalization, offline Sugoi validation, worker cancellation and lock release, nonce/RPC allowlist, and stream truncation/size limits. It completed without event-loop binding errors, stalls, or leaked-task reports.

## Live startup and backend evidence

Started `D:\OCRManga\start_translator.bat` after both suites passed. It ran the web process on 8000 and the shared worker on 8001 with `--use-gpu`; the launcher set `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`.

- Unauthenticated `GET /health`: HTTP 200, `status=ok`, authentication required.
- Authenticated `GET /health/details`: HTTP 200, status ok, offline mode true, queue and active slots zero at idle, worker alive/unlocked/not degraded, zero restarts.
- Unauthenticated `GET /results/list`: HTTP 401.
- Authenticated `POST /auth/session`: HTTP 200; HttpOnly UI session cookie issued. Authenticated `GET /`: HTTP 200, 84,941 bytes. Native Chrome showed the unlocked translation application and its settings.
- A synthetic Japanese image was translated through the live Sugoi API. The disconnected request was observed in `running` state while the worker was locked. Reattaching with the same idempotency key returned the same job; it completed with terminal frame status `0`, and the PNG decoded as 720x360 RGBA. A distinct subsequent job also completed with status `0` and a decoded PNG.
- A telemetry run observed the active shared worker PID in `nvidia-smi` during live inference. That run also returned HTTP 200, terminal status `0`, and a decoded 720x360 RGBA PNG. This confirms actual GPU use on the NVIDIA GeForce RTX 3080.
- Same-key reconciliation reused the original job identity. The lifecycle test `test_idempotency_dedup_mismatch_409_and_reconciliation_zero_duplicate` also passed, including HTTP 409 on a fingerprint mismatch and zero-duplicate inference behavior.
- No model download/install activity occurred. Model inventory showed the local CTD, 48px OCR, Sugoi, and no inpainter/upscaler requirement for the probe; offline flags were active. Protected Sugoi hashes stayed unchanged.
- Initial hand-authored probes using an unsupported `upscaler=none` value and a non-null upscale ratio were rejected with HTTP 422 by offline config validation. The request was corrected by omitting the upscale block; no download or installation was attempted.
- The UI result rendering step remains **UNVERIFIED**: the app unlocked in Chrome, but the native file picker opened by its upload button could not be addressed by the available computer-control surface. No UI translation result was claimed.
- Worker recovery unit gates passed. No crash was induced in the live worker; live health showed zero restarts.

Both launcher instances started during verification were stopped afterward. Ports 8000 and 8001 had no listeners at final check.

## M1 gate results

| M1 gate | Status | Evidence |
|---|---|---|
| F01 mismatched fingerprint for a reused key returns HTTP 409 | PASS | Full lifecycle suite: idempotency test passed. |
| F01 valid duplicate requests reuse inference | PASS | Full lifecycle suite passed; live same-key reconciliation returned the same job ID. |
| F02 event-loop binding errors, stalls, leaked tasks | PASS | Complete 16-test lifecycle suite passed in one process without these failures. |
| Queue saturation returns 429 and releases reservations | PASS | Full lifecycle saturation test passed. |
| Loop rebinding leaves active worker lease held | PASS | Lazy lock/event rebind preserves active lease fields; worker cancellation/recovery lease tests passed. |
| Worker completion remains lease-release authority | PASS | Lifecycle worker completion/cancellation tests passed; live disconnect was followed by a still-locked worker and completed job. |
| Terminal result has valid decoded image | PASS | Live terminal status `0`; PNG decoded as 720x360 RGBA in multiple jobs. |
| Remaining M1 lifecycle regression gates | PASS | All 16 lifecycle tests passed, including stream limits, EXIF normalization, offline validation, nonce, recovery and breaker gates. |
| Authenticated startup and health | PASS | Live health and details returned 200/ok with auth required and worker ready. |
| Real offline Sugoi GPU translation | PASS | Live inference completed; active worker PID observed by `nvidia-smi`. |
| Mid-inference disconnect and subsequent job | PASS | Running/locked state observed before disconnect; reconciliation completed and a distinct subsequent job completed. |
| Backend reconciliation without duplicate inference | PASS | Same idempotency key reused same live job; dedicated regression passed. |
| Local UI authentication | PASS | Session endpoint returned 200 and Chrome displayed the unlocked UI. |
| Local UI result rendering | UNVERIFIED | File picker could not be targeted; no translated result was rendered through the UI. |
| Unauthorized request rejection | PASS | Live unauthenticated protected route returned 401; unit auth routes passed. |
| Worker recovery and restart safety | PASS (regression); UNVERIFIED (live crash) | Timeout/crash/nonce/circuit-breaker lifecycle test passed; no live crash injected. |
| No unexpected model downloads | PASS | Launcher offline flags, local model inventory, successful offline runs, and unchanged protected hashes. |
| Protected Sugoi preservation | PASS | All eight hashes match the repair report. |
| Source repository final identity/status | PASS | HEAD, diff identity, and status path list were unchanged; no source repo stage/commit/push/merge. |

## Final disposition

M1 backend regression and live GPU/backend gates pass. The local UI authentication gate passes. UI result rendering and live crash recovery were not dynamically exercised; crash/recovery regression coverage passed in the full suite. No authentication secret was included in this report. The original V1 failed report remains intact as historical evidence.
