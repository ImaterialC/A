# OCR-05P-M2.5 Core Implementation Report

> [!IMPORTANT]
> **Status:** Core coding and focused development checks complete (**NOT** runtime-accepted or milestone-complete). Full independent verification (P1–P16), Stage A cleanup, and post-cleanup verification remain **UNVERIFIED / PENDING**. No product source changes have been committed, pushed, or merged.

---

## 1. Backup and Restorability Evidence (Gates B1–B2)

Executed **before** modifying any source file using `C:\Users\Cornelia\.gemini\antigravity\brain\8f2627c2-d65a-4b9d-9d39-a9300fc18b66\scratch\run_b1_b2.py`.

- **Gate B1 (Baseline Snapshot):** **PASS**
  - **Backup Path:** `C:\Users\Cornelia\AppData\Local\OCRManga\backups\m2.5-baseline-20261218-231415`
  - **Manifest:** `manifest.sha256` (`33` entries, SHA-256 `5a3b88519980b67efe9da76d0b26448d1e178944768895186a356be47045b782`)
  - **Root Repo (`D:\OCRManga`):** `HEAD=f457932d4a7f9b6662627875fec4332dd777b38b`, branch `main`, `repo.bundle` + `git_dir.tar.gz`, `staged.patch` (0 B), `unstaged.patch` (0 B), `1` untracked file (`filesList.txt`), `3` mixed-EOL overrides (`.gitignore`, `OCR-05P-M1_VERIFICATION_REPORT.md`, `start_translator.bat`), `live_file_count=45`, `live_state.json` SHA-256 `7dde343e9946f450bd6b444077932af717799c7e12e7bd4b9d6f8ce673df670a`.
  - **Nested Backend Repo (`D:\OCRManga\manga-image-translator`):** `HEAD=d7ede06e605a52a8918929c13ae8b24a719ec3ba`, branch `ocrmanga/sugoi-ja-en-only` (**shallow clone** — preserved via `git_dir.tar.gz` after Gate B2 dry-run detected that `git bundle` omits grafted shallow parent objects), `staged.patch` (0 B), `unstaged.patch` (`149,649` B, SHA-256 `5fc755c23d4d65526f4dd2bd98e97867d671664523a7dc143442bde6e659b76c`), `4` untracked M1 files (`server/auth.py`, `server/jobs.py`, `test/test_server_lifecycle.py`, `test/test_sugoi.py`), `9` LF-EOL overrides, `live_file_count=331`, `live_state.json` SHA-256 `eb40c611cc9f1dc09397ed0157ac5bb80ca766cdcbae21881de3b135478f113a`.
  - **Local Rollback Assets & Junctions Archived:** `spm.en.nopretok.model`, `spm.ja.nopretok.model`, and `backend/junctions.json` recording:
    - `big-ja-en` -> `C:\Tool\Sugoi-Toolkit\Code\backendServer\Program-Backend\Sugoi-Japanese-Translator\offlineTranslation\models\ct2Model`
    - `manga-ocr-base` -> `C:\Tool\Sugoi-Toolkit\Code\backendServer\Modules\OCR-Server\OCR Model`
- **Gate B2 (Dry-Run Restorability Verification):** **PASS**
  - Restored both `root` (`git_bundle`) and `backend` (`shallow_git_dir_archive` + `git reset --hard` + patches + untracked + EOL overrides) into temporary `%TEMP%\ocrmanga-backup-verify-20261218-231415\`.
  - Verified `restored_head` exact match, `staged_and_unstaged_diff_exact_match=true`, `hash_exact_match=true` across all `45` root files and `331` backend files, and `backend` `git status --porcelain=v1 -uall` exact match (`root` showed only 3 CRLF/mixed-EOL stat-cache flags with empty `git diff`). Temp verify folder removed after verification.

---

## 2. Exact Baseline Revisions & Changed Files

### Baseline Revisions (No Product Source Commits/Merges Performed)
- **Root Repository (`D:\OCRManga`):** `main` @ `f457932d4a7f9b6662627875fec4332dd777b38b` (clean tracked baseline + untracked `filesList.txt`)
- **Nested Backend Repository (`D:\OCRManga\manga-image-translator`):** `ocrmanga/sugoi-ja-en-only` @ `d7ede06e605a52a8918929c13ae8b24a719ec3ba` (with pre-existing M1 tracked edits + 4 untracked M1 files)

### Files Created / Modified in M2.5 Core Coding

#### Backend (`D:\OCRManga\manga-image-translator`)
| Status | File | Purpose |
|---|---|---|
| `[NEW]` | `manga_translator/utils/sugoi_providers.py` | Precedence loader (`CLI > Env > Persisted > Default`), trusted-root & loopback validators, fail-closed Win32 TCP listener ownership & generation-isolated verification, fail-closed `0.0.0.0` Windows Firewall verifier, 5-scenario duplicate-launch prevention, bounded `httpx.AsyncClient` (`trust_env=False`, `follow_redirects=False`), `Semaphore(1)` contention control, absolute monotonic deadlines, zero blind retries. |
| `[MOD]` | `manga_translator/translators/sugoi.py` | `SugoiTranslator` external mode (`sugoi_toolkit` default / `yojet` optional) via `ACTIVE_SUGOI_BINDING` + local CT2 unload/resource cleanup (`unload_model`, `gc.collect`, `torch.cuda.empty_cache`); preserves M1 `_MODEL_DIR` unit-test compatibility. |
| `[MOD]` | `manga_translator/mode/share.py` | Binds/resets `ACTIVE_SUGOI_BINDING` per RPC execution (`SAFE_PICKLE_MODULES` untouched) and adds authenticated `POST /unload_translator` worker endpoint. |
| `[MOD]` | `server/auth.py` | Adds `X-Model-Fingerprint` to `ALLOWED_CORS_HEADERS` and `EXPOSED_CORS_HEADERS` without broadening allowed origins, host checks, or Chrome host permissions. |
| `[MOD]` | `server/jobs.py` | Stores `model_fingerprint` and `sugoi_binding` on `JobRecord`, exposes `model_fingerprint` in `to_status_dict()`, adds `lookup_reusable_by_key()` and `has_active_jobs()`. |
| `[MOD]` | `server/sent_data_internal.py` | Forwards optional `sugoi_binding` inside pickled worker RPC attributes. |
| `[MOD]` | `server/instance.py` | Forwards optional `sugoi_binding` in `ExecutorInstance` RPC methods and adds `unload_sugoi_local()`. |
| `[MOD]` | `server/myqueue.py` | Stores `sugoi_binding` on `QueueElement`/`BatchQueueElement` and forwards it to `ExecutorInstance` only when non-`None`. |
| `[MOD]` | `server/request_extraction.py` | Bumps `PIPELINE_SCHEMA_VERSION = "ocrmanga-m2.5-sugoi-provider-v1"`, isolates `base_model_asset_fingerprint` from `.git/` and `translators/sugoi/`, enforces `admission_config_lock` + `config_epoch`, enforces `X-Model-Fingerprint` (`409` on mismatch), preserves existing-job reattach + strict `request_fingerprint` payload-mismatch checks even when current Sugoi provider is offline/changed, fast-fails (`503`) before decode/budget reserve for offline new Sugoi jobs. |
| `[MOD]` | `server/args.py` | Adds optional `--sugoi-provider`, `--sugoi-endpoint`, `--sugoi-location` CLI override flags. |
| `[MOD]` | `server/main.py` | Applies CLI overrides in `prepare()`, adds `"sugoi"` status block + live `model_fingerprint` to `/health/details`, adds `GET /sugoi/status`, `POST /sugoi/config` (CLI/env lock `409`, active-job drain `409`, worker local CT2 unload, atomic persist), `POST /sugoi/test`, `POST /sugoi/start` (firewall gate `412`, incompatible occupant `409`, `202` on slow start), and returns `X-Model-Fingerprint` headers on `/translate/*`, `/jobs/{job_id}/result`, and `/jobs/{job_id}/stream`. |

#### Root & Chrome Extension (`D:\OCRManga`)
| Status | File | Purpose |
|---|---|---|
| `[MOD]` | `start_translator.bat` | Forwards optional CLI arguments (`%*`) without setting any `OCRMANGA_SUGOI_*` or `--sugoi-*` default overrides (preserving saved settings precedence). |
| `[MOD]` | `ocrmanga-extension/src/shared/types.ts` | Adds `SugoiProviderId`, `SugoiServiceStatus`, `SugoiConfigUpdatePayload`, `SugoiTestResponse`, `SugoiStartResponse`, `JobStatusResponse.model_fingerprint`, and trusted runtime request variants. |
| `[MOD]` | `ocrmanga-extension/src/shared/defaults.ts` | Adds `SUGOI_PROVIDER_PRESETS` and `normalizeAndValidateSugoiEndpoint`; preserves `CANONICAL_OFFLINE_SUGOI_CONFIG` (1,231 bytes) untouched. |
| `[MOD]` | `ocrmanga-extension/src/background/api-client.ts` | Adds `getSugoiStatus`, `saveSugoiConfig`, `testSugoiConnection`, `startSugoiService`; sends `X-Model-Fingerprint` on `submitTranslateStream`; parses structured `{code, message}` errors; checks `x-model-fingerprint` on `getJobResult`. |
| `[MOD]` | `ocrmanga-extension/src/background/service-worker.ts` | Handles `save_sugoi_config`, `reset_sugoi_config`, `test_sugoi_connection`, `start_sugoi_service` via trusted UI sender gate. |
| `[MOD]` | `ocrmanga-extension/src/background/job-coordinator.ts` | Gates new `sugoi` requests on `details.sugoi.verified && details.sugoi.cache_identity_verified` before IndexedDB cache lookup; handles `409 model_fingerprint_mismatch` with bounded 1-shot `/health/details` refresh; verifies `modelFingerprint` before IndexedDB `put()`; keeps existing-job reconciliation paths independent of current provider status. |
| `[MOD]` | `ocrmanga-extension/src/options/options.html` & `options.ts` | Adds **External Sugoi Translation Service (M2.5)** controls (provider, dir, endpoint, precedence/lock indicators, firewall/bind policy, explicit unchecked-by-default wildcard approval, **Save / Test Connection / Start Sugoi / Reset Defaults**, no Stop control). |
| `[MOD]` | `ocrmanga-extension/src/popup/popup.html` & `popup.ts` | Adds compact **Sugoi Translation Service** status & **Test Connection / Start Sugoi** controls (no Stop control). |

*(Preserved untouched: `public/manifest.json` permissions, `C:\Tool\Sugoi-Toolkit\*`, `C:\Tool\YOJET\*`, both NTFS junctions `big-ja-en` and `manga-ocr-base`, local `spm.*.nopretok.model`, `D:\OCRManga\audit\*`, and all Stage A / Stage B targets.)*

---

## 3. Implementation Summary & Unresolved Risks

### Architectural & Acceptance Alignment
- **Primary / Optional Providers:** `sugoi_toolkit` (`C:\Tool\Sugoi-Toolkit`, `http://127.0.0.1:14366`) is default; `yojet` (`C:\Tool\YOJET`, `http://127.0.0.1:14467`) is optional; `local` is temporary rollback only.
- **Fail-Closed Listener Ownership & Generation-Isolated Caching:** `inspect_listener_ownership()` resolves TCP listener PID via `psutil.net_connections`, validates Win32 `GetProcessTimes` `create_time_ns`, executable `realpath`, and script argument; fails closed whenever ownership cannot be proved. Verification checks `max_asset_mtime_ns <= create_time_ns` and tracks per-generation asset baselines so any post-launch or intra-generation on-disk change fails closed immediately; `cache_identity` isolates caches per `(pid, create_time_ns, asset_digest, cfg_digest)`.
- **Firewall-Gated Wildcard Startup:** `verify_wildcard_port_firewall()` fails closed on `0.0.0.0`-bound providers unless all Windows Firewall profiles are `ON + BlockInbound` and no unblocked non-loopback Inbound Allow rule exposes the target TCP port (or explicit owner approval is enabled).
- **Restricted M1 CORS Parity:** `X-Model-Fingerprint` added strictly to `ALLOWED_CORS_HEADERS` and `EXPOSED_CORS_HEADERS` in `server/auth.py` with zero changes to origin allowlists or `manifest.json` host permissions.
- **Idempotency & Reconciliation Integrity:** Existing reusable jobs still execute `decode_and_reserve_image()` and `compute_request_fingerprint()` against `existing.model_fingerprint` (so an existing `idempotency_key` never bypasses payload/config mismatch `409`), while allowing reattach/retained delivery even when the current Sugoi provider is offline or switched. Pairing and `none`/`original` translators continue working normally when external Sugoi is offline.
- **No Timeout Cancellation Assumption / Bounded Resources:** External HTTP timeouts immediately abort the client read without retries (`retryable: false` for external errors), preventing queued duplicate batches in the shared server.

### Unresolved Risks (Honest Tracking)
1. **Legacy M1 Lifecycle Test Environment Dependency (`test/test_server_lifecycle.py`):** `TestJobsIdempotencyBudgetsAndRecovery` was not modified and posts `VALID_OFFLINE_SUGOI_CONFIG` (`translator="sugoi"`) against stub local models without mocking or running external `Sugoi-Toolkit` (`14366`). Under M2.5's Sugoi-Toolkit-first default, running `test_server_lifecycle.py` without `OCRMANGA_SUGOI_PROVIDER=local` when `14366` is offline will fail with `503` (by design); Gate P1 must either run `test_server_lifecycle.py` with `OCRMANGA_SUGOI_PROVIDER=local` or update its M1 stub test `setUp` during verification.
2. **Host Firewall Exposure on `14366`:** On this host, `verify_wildcard_port_firewall(14366, ...)` confirmed `firewall_verified=False` (24 matching Inbound Allow rules without an overriding Block rule, including `Python` Private-profile Allow for `Sugoi-Toolkit\...\python.exe`). Managed `POST /sugoi/start` will fail-closed (`412`) by default until the owner starts Sugoi-Toolkit manually, hardens Windows Firewall, or enables explicit approval.
3. **Full Integration & Concurrency Suite Pending:** Live GPU/VRAM (`nvidia-smi`), concurrent MTL compatibility (Gate P6), extension Vitest suite, and multi-scenario backend/extension integration tests have not yet been executed in this core coding phase.

---

## 4. Actual Commands Executed & Observed Outcomes

| Check | Command | Outcome | Status |
|---|---|---|---|
| Backup & Restorability (B1–B2) | `"D:/OCRManga/manga-image-translator/.venv/Scripts/python.exe" ".../run_b1_b2.py"` | Backup created (`33` manifest entries, `manifest.sha256=5a3b8851...`); dry-run restore verified `45/45` root + `331/331` backend SHA-256 parity. | **PASS** |
| Python Syntax Compile | `".venv/Scripts/python.exe" -m py_compile manga_translator/utils/sugoi_providers.py ... server/main.py` | Exit `0` across all 11 backend files. | **PASS** |
| M1 Sugoi Unit Tests | `".venv/Scripts/python.exe" -m unittest discover -s test -p "test_sugoi.py" -v` | `Ran 11 tests in 0.545s — OK`. | **PASS** |
| Extension Typecheck & Build | `npm --prefix D:/OCRManga/ocrmanga-extension run typecheck && npm --prefix D:/OCRManga/ocrmanga-extension run build` | Exit `0`; `tsc --noEmit` + Vite `dist/` + `dist/content/client.js` built cleanly. | **PASS** |
| Focused Dev Smoke Check | Python one-liner checking canonical parity, `load_sugoi_config()`, `validate_trusted_location()` (`Sugoi-Toolkit` & `YOJET`), `verify_wildcard_port_firewall(14366)`, and `dist/manifest.json` | `CANONICAL_PARITY: 1231 True 22ced4ef...`; `DEFAULT_CFG: sugoi_toolkit http://127.0.0.1:14366 C:\Tool\Sugoi-Toolkit`; `SUGOI_TOOLKIT_LOC: True 14366 False`; `YOJET_LOC: True 14467 False`; `FIREWALL_14366: True False (24 rules)`; `MANIFEST_HOST_PERMS: ['http://127.0.0.1:8000/*', 'http://localhost:8000/*']`. | **PASS** |
| M1 Lifecycle Suite (`test_server_lifecycle.py`) | Not run in core coding phase | Not executed (`UNVERIFIED`; see Risk #1 above). | **UNVERIFIED** |
| Extension Vitest Suite (`npm test`) | Not run in core coding phase | Not executed (`UNVERIFIED`). | **UNVERIFIED** |
| New M2.5 Backend/Extension Integration, Live GPU/MTL/Cleanup | Not run in core coding phase | Not executed (`UNVERIFIED`). | **UNVERIFIED** |

---

## 5. Source Diff Location & Hashes

Captured in `C:\Users\Cornelia\AppData\Local\OCRManga\diffs\m2.5-core-20261218-232907` (outside both repositories to avoid polluting working trees):

- `root.patch`: `42,169` bytes — SHA-256 `3e574e94504cc14d1dd455c6e3dd6b3390e22bfc9d94af987f7ff14b82b69729` (covers `ocrmanga-extension/src/*` and `start_translator.bat` relative to `f457932`)
- `backend.patch`: `176,178` bytes — SHA-256 `224227e75245e59f29afb19afeaa7d13082d9c47d9ebdf4a316bb93a972c85f6` (cumulative tracked diff relative to shallow `d7ede06`, including M1 baseline `149,649` B + M2.5 edits)
- `sugoi_providers.py`: `79,265` bytes — SHA-256 `780b06bee5654899e61a59160fee8f35b7e29b67bf9f48f3acc70c4a35d866fb` (new untracked module)

---

## 6. Explicit Remaining Tests Checklist (Mapped to Approved Gates P1–P16)

| Gate | Scope | Current Status | Remaining Independent Verification Action |
|---|---|---|---|
| **P1** | M1 backend regression (`test_sugoi.py` + `test_server_lifecycle.py`) | `test_sugoi.py` **PASS** (11/11); `test_server_lifecycle.py` **UNVERIFIED** | Run `test_server_lifecycle.py` with `OCRMANGA_SUGOI_PROVIDER=local` (or update stub `setUp`) and confirm 16/16 pass. |
| **P2** | Extension TS typecheck, production build, `manifest.json` perms & canonical config parity | **PASS** (dev build/parity verified) | Re-verify `audit/parity.py` & `dist/manifest.json` in full verification run. |
| **P3** | Automated backend & extension M2.5 tests (`unittest` + `npm test`) | **UNVERIFIED** | Author & run M2.5 backend unit tests (`sugoi_providers`, CORS `X-Model-Fingerprint`, firewall gate, generation checks, admission lock, deadlines) and full `vitest` suite (35 M2-R1 + M2.5 UI/coordinator tests). |
| **P4** | Config precedence (`CLI > env > persisted > default`) & no batch override | **UNVERIFIED** (default check **PASS**) | Test persisted `yojet` surviving `start_translator.bat`, `env` overriding persisted + `409` on `POST /sugoi/config`, and CLI overriding `env`. |
| **P5** | Wildcard `0.0.0.0` firewall gate & safe fallback | **UNVERIFIED** (host check `412`-ready **PASS**) | Verify `POST /sugoi/start` returns `412` when unverified, attaches to manual startup cleanly, and allows start with explicit owner approval or verified firewall mock. |
| **P6** | Measurable concurrent MTL compatibility (`14366` + optional `14467`) | **UNVERIFIED** | Run `>=30s` concurrent MTL single-line probe + multi-bubble OCRManga translation; measure 0 errors, 100% response integrity, p95 <= 5,000 ms, max <= 15,000 ms. |
| **P7** | Live Sugoi-Toolkit (`14366`) & optional YOJET (`14467`) compatibility | **UNVERIFIED** | Execute live `Test Connection` + translation on `sugoi_toolkit` and `yojet` (`<unk>` strip, no `POST {"message":"status"}`). |
| **P8** | Existing server PID preservation & non-destructive conflict (`409`) | **UNVERIFIED** | Verify external PIDs unchanged across OCRManga start/translate/stop and `409 occupied_incompatible` without killing occupant. |
| **P9** | Duplicate-process prevention (all 5 scenarios) | **UNVERIFIED** | Test concurrent Start clicks, slow startup, 30s timeout retry, backend restart while booting/running, and occupied incompatible port. |
| **P10** | Service-generation & fingerprint race closure | **UNVERIFIED** | Test server restart / post-launch asset edit fail-closed, `409 model_fingerprint_mismatch` + 1-shot refresh, mid-job generation mismatch, and unverified cache block. |
| **P11** | Existing-job reconciliation offline/post-switch + atomic admission/config | **UNVERIFIED** | Verify existing jobs reconcile offline/post-switch with payload-mismatch `409` preserved and 0 duplicate inference; verify concurrent `POST /sugoi/config` `409` + 0 leaked slots. |
| **P12** | Offline fast-fail (`503`), absolute deadlines & recovery | **UNVERIFIED** | Verify `503` pre-decode fast-fail (`active_slots == 0`), multi-chunk `<= 90s` deadline enforcement, zero retries on timeout, and recovery after start. |
| **P13** | Local CT2 resource release & GPU VRAM (`nvidia-smi`) | **UNVERIFIED** | Measure worker VRAM under `local` vs `sugoi_toolkit` and live `local -> sugoi_toolkit` switch confirming `POST /unload_translator` frees local CT2 VRAM. |
| **P14** | Real Japanese end-to-end manga translation | **UNVERIFIED** | Run end-to-end real Japanese manga page via `start_translator.bat` + packaged extension. |
| **P15** | Zero external installation changes | **UNVERIFIED** | Compare SHA-256 & mtimes of `C:\Tool\Sugoi-Toolkit\*` and `C:\Tool\YOJET\*` before and after verification. |
| **P16** | Zero unexpected remote network traffic | **UNVERIFIED** | Verify offline run (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `trust_env=False`) emits 0 non-loopback requests and 0 leaked `X-OCRManga-Token` headers. |

*(Stage A cleanup + Gates C1–C4 and deferred Stage B + Gates S1–S3 were **NOT** executed and remain pending separate verification/approval.)*
