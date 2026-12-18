# OCR-05P-M1-F01-F02 — Focused Repair Report

Date: 2026-12-18  
Workspace: `D:\OCRManga\manga-image-translator`  
Branch: `ocrmanga/sugoi-ja-en-only`  
Base HEAD: `d7ede06e605a52a8918929c13ae8b24a719ec3ba` (uncommitted working tree; no stage/commit/push/merge performed in source repo)

## Root Causes and Focused Changes

### F01 — Idempotency Mismatch (`HTTP 200` instead of `409`)

1. **Test Fixture Contract Violation (`test/test_server_lifecycle.py`):**
   - **Contract:** Per the approved R2 plan (`implementation_plan.md`) and `manga_translator/mode/share.py:42-55`, worker results are deserialized exclusively with `RestrictedUnpickler` (`restricted_loads`), which permits only `SAFE_PICKLE_MODULES` and modules starting with `PIL`, `shapely`, or `manga_translator`. Production `MangaTranslator.translate()` returns `manga_translator.utils.generic.Context`.
   - **Observed Mismatch:** `test/test_server_lifecycle.py` defined a local class `test_server_lifecycle._StubCtx` and pickled it in `_StubManga.translate`, `_fake_sent_stream`, `_slow_stream`, and `_hanging_then_ok`. In `test_idempotency_dedup_mismatch_409_and_reconciliation_zero_duplicate`, `server/myqueue.py:257` called `restricted_loads(term_payload)`, raising `pickle.UnpicklingError: Deserialization of test_server_lifecycle._StubCtx is not allowed`.
   - **Failure Cascade:** `wait_in_queue` caught that exception and marked the deduplicated job `status="failed"` (`INTERNAL_ERROR`, `result_bytes=None`), emitting terminal frame `(2, ...)` inside the already-started HTTP `200` stream. Because `r1`/`r2` only checked HTTP `200`, the test reached `r_conflict` with a `failed` existing record; `submit_or_attach` saw `reusable == False`, skipped the fingerprint check, and created a new job (`HTTP 200`).
   - **Fix:** Replaced `_StubCtx` with `_make_stub_ctx(img) -> manga_translator.utils.generic.Context` across all 4 stub sites in `test/test_server_lifecycle.py`, and strengthened `test_idempotency_dedup_mismatch_409_and_reconciliation_zero_duplicate` to also assert terminal `status == 0` PNG frames on `r1` and `r2`.

2. **Idempotency Mismatch Guard Hardening (`server/jobs.py`):**
   - In `BackendJobStore.submit_or_attach`, moved the `existing.request_fingerprint != request_fingerprint` -> `HTTP 409` check **before** the `reusable` check.
   - Effect: Reusing an active/known `X-Idempotency-Key` with a different effective request payload/config/endpoint/model fingerprint now always raises `HTTP 409`, while retrying the *same* effective request after failure, cancellation, or LRU eviction continues to create a fresh job cleanly.

### F02 — Asyncio Event-Loop Binding (`RuntimeError: asyncio.Event is bound to a different event loop`)

- **Root Cause:** Module-level singletons (`task_queue` in `server/myqueue.py`, `executor_instances` in `server/instance.py`, and `budget_manager` / `job_store` in `server/jobs.py`) eagerly instantiated `asyncio.Event()` and `asyncio.Lock()` at import time and never rebound or cleared them across event-loop lifecycles (`IsolatedAsyncioTestCase` / repeated event loops in the same process). Once awaited on Loop 1, Python 3.12 permanently bound `_loop = loop_1`; awaiting on Loop 2 raised `RuntimeError` inside the background `wait_in_queue` task (`server/myqueue.py:129, 355`), crashing dispatch without failing the job and stalling streaming subscribers.
- **Focused Fix:**
  - `server/myqueue.py` (`TaskQueue`): Lazily bind `_queue_event` to `asyncio.get_running_loop()` via `_get_event()` / `_notify_waiters()`, preserving a compatible `queue_event` property and resetting `_queue_event` / `_event_loop` in `clear()`. Also re-read `queue_pos` after `await job_store.update_queue_position(...)` in `wait_in_queue` so there is no `await` gap before `wait_for_event()`.
  - `server/instance.py` (`Executors`): Lazily bind `_lock` and `_event` to `asyncio.get_running_loop()` via `_get_lock()` / `_get_event()` / `_notify_event()`, preserving `lock` and `event` properties and clearing them in `clear()`. Actual worker completion/unlock/recovery remains the executor lease release gate.
  - `server/jobs.py` (`ResourceBudgetManager`, `BackendJobStore`): Lazily bind `_lock` to `asyncio.get_running_loop()` via `_get_lock()` and clear it in `reset()`. Release budget reservations inside `complete_job`, `fail_job`, and queued `request_cancel` before pushing terminal frames / setting `done_event` so budget release is visible as soon as terminal frames are delivered.

## Changed Files (Focused Repair Only)

- `server/jobs.py`
- `server/myqueue.py`
- `server/instance.py`
- `test/test_server_lifecycle.py`

## Protected-File Preservation Evidence (SHA-256)

All existing Sugoi source/test files and cached model assets were untouched (identical before and after repair):

| File | Before Repair SHA-256 | After Repair SHA-256 | Match |
|---|---|---|---|
| `manga_translator/translators/sugoi.py` | `21dcd0dbbf2290e0de8cccca241abcdb99cf3e7b243c10b9f11950efc594430b` | `21dcd0dbbf2290e0de8cccca241abcdb99cf3e7b243c10b9f11950efc594430b` | YES |
| `test/test_sugoi.py` | `83799f2d12eb077be148bc97a50981af5cade47de32b407ee281844d0cb6c43e` | `83799f2d12eb077be148bc97a50981af5cade47de32b407ee281844d0cb6c43e` | YES |
| `models/translators/sugoi/big-ja-en/config.json` | `3e732fbc16f7155d1354f96e746092f95f290d6b0a0cac56e9e4a1dd7ddb13d2` | `3e732fbc16f7155d1354f96e746092f95f290d6b0a0cac56e9e4a1dd7ddb13d2` | YES |
| `models/translators/sugoi/big-ja-en/model.bin` | `de9bbeeb1b74716536c08a82e44d4ce1950b3cf690c4a426f6ce44a6c1c17a3d` | `de9bbeeb1b74716536c08a82e44d4ce1950b3cf690c4a426f6ce44a6c1c17a3d` | YES |
| `models/translators/sugoi/big-ja-en/source_vocabulary.json` | `1ae20a6f46611cfd6766fc9dd289747ec835aebbc27a161c1ab4bd311912af4c` | `1ae20a6f46611cfd6766fc9dd289747ec835aebbc27a161c1ab4bd311912af4c` | YES |
| `models/translators/sugoi/big-ja-en/target_vocabulary.json` | `ad53ade1465d0752842772e1e1d5c5eb870afb9b42de99a8a23442008a4a35e8` | `ad53ade1465d0752842772e1e1d5c5eb870afb9b42de99a8a23442008a4a35e8` | YES |
| `models/translators/sugoi/spm.en.nopretok.model` | `183aad11f5fa48b21fdbbb7a97082d160b86cbcc4f9dc5e61d0eebd48390d36a` | `183aad11f5fa48b21fdbbb7a97082d160b86cbcc4f9dc5e61d0eebd48390d36a` | YES |
| `models/translators/sugoi/spm.ja.nopretok.model` | `1bff3529a8e0bd898f00707a4e36dc16540d84112cc8a4a14462c0099e4aab9d` | `1bff3529a8e0bd898f00707a4e36dc16540d84112cc8a4a14462c0099e4aab9d` | YES |

## Minimal Targeted Reproduction Results

| Check | Result |
|---|---|
| `.venv/Scripts/python.exe -m py_compile server/jobs.py server/myqueue.py server/instance.py test/test_server_lifecycle.py` | PASS (exit 0) |
| Sequential targeted `unittest` run in one process: `test_idempotency_dedup_mismatch_409_and_reconciliation_zero_duplicate` + 2 consecutive runs of `test_queue_saturation_429_and_single_active_inference` across 3 fresh event loops | PASS (`Ran 3 tests in 0.367s — OK`; zero `RuntimeError`, zero stalls) |

## Unverified Scope (Left to Verification / Chores Agent)

- Full `test/test_server_lifecycle.py` regression suite (all remaining worker, EXIF, cancel, stream protocol, timeout/crash/breaker, and offline tests).
- Full `test/test_sugoi.py` regression re-run.
- Live authenticated server startup (`D:\OCRManga\start_translator.bat`), live Sugoi GPU translation, disconnect/reconciliation live checks, and local Web UI check.

```text
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: server/jobs.py (ResourceBudgetManager._get_lock, BackendJobStore._get_lock, submit_or_attach fingerprint mismatch check before reusable, budget release before terminal frame signal, reset), server/myqueue.py (TaskQueue._get_event/_notify_waiters/clear, wait_in_queue queue_pos recheck), server/instance.py (Executors._get_lock/_get_event/_notify_event/clear), test/test_server_lifecycle.py (_make_stub_ctx using manga_translator.utils.generic.Context, terminal frame assertions on r1/r2)
- Test Focus: Full test_server_lifecycle.py suite in a single process (especially sequential IsolatedAsyncioTestCase loop isolation, idempotency 409 & zero-duplicate reconciliation, queue saturation 429 & budget release, timeout/crash recovery & circuit breaker), test_sugoi.py regression, and live M1 GPU/auth/reconciliation gates.
- Remaining Chores: Run full test_sugoi.py and test_server_lifecycle.py suites; run live M1 backend verification gates via start_translator.bat; update M1 verification report.
```
