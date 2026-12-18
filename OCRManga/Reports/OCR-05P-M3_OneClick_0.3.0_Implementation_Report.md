# OCRManga 0.3.0 — Implementation Walkthrough & Verification Report

> **Honest Readiness Status:** All source changes, automated test suites (**62/62 extension**, **60/60 Python**), production build (`dist/`), per-user HKCU Native Messaging installation, read-only diagnostics, canonical config parity, and release package (`OCRManga-0.3.0-Release.zip` + `SHA256SUMS.txt`) are **COMPLETE & VERIFIED**.  
> **Live end-to-end Chrome + RawKuma + user-run YOJET** acceptance rows (`U02`/`U03` live translation, `U04` live browser OFF timings, `U06` live Chrome crash) remain **NOT TESTED** because `C:\Tool\YOJET` is currently not running (Sugoi-Toolkit `flaskServer.py` occupies port `14366` on this host, and per Contract #2 OCRManga never touches Toolkit or YOJET).

---

## 1. Baseline & Backup Evidence

- **Backup Directory:** `C:\Users\Cornelia\AppData\Local\OCRManga\backups\m3-baseline-20261219-042903` (`20` files + `manifest.sha256`)
- **0.2.1 Patch SHA-256 Verified:** `75d06e2ca192cce49edefaee0c1712e8a6a1aa2c620ba3afcc99bc084dddac1e`
- **Previous HKCU Registration:** `{"exists": false, "value": null}` (backed up automatically by `install_lib.py` to `backups/hkcu_native_host_backup.json` for clean restore on uninstall)

---

## 2. Changes Implemented

### Backend (`D:\OCRManga\manga-image-translator`)
| File | Key Changes |
|---|---|
| [auth.py](file:///d:/OCRManga/manga-image-translator/server/auth.py) | Added in-memory revocable origin-bound session tokens (`ocrm_sess_*`), `mint_session_token()`, `revoke_session_token()`, `verify_session_token()`, `active_session_count()`, `active_ui_session_count()`. Master token never leaves the local host. |
| [instance.py](file:///d:/OCRManga/manga-image-translator/server/instance.py) | Added `shutdown_requested` guard (blocks respawn on shutdown), `current_worker_identity()` (tracks live replacement worker PID/`create_time_ns`), and `async shutdown_worker()`. |
| [args.py](file:///d:/OCRManga/manga-image-translator/server/args.py) | Added `--managed-session` flag. |
| [main.py](file:///d:/OCRManga/manga-image-translator/server/main.py) | Switched to `uvicorn.Server` for clean Windows shutdown; added `POST /auth/mint-session`, `POST /auth/revoke-session`, `GET /internal/control/status`, `POST /internal/control/shutdown` (refuses `409` if other active sessions exist); disabled `POST /sugoi/start` by default (`403 external_lifecycle_disabled`); `CREATE_NO_WINDOW` for managed workers; draining rejects new `/translate*` (`503`); reset defaults now target `auto_yojet`. |
| [sugoi_providers.py](file:///d:/OCRManga/manga-image-translator/manga_translator/utils/sugoi_providers.py) | Dynamic port resolution from `C:\Tool\YOJET\config.json` (`resolve_yojet_config_endpoint()`); trusted YOJET script allowlist (`yojetServerCT2.py` + `yojetServer.py`); once-per-generation `POST /translate` (`{"t":["はい"]}`) handshake in `_verify_yojet_generation()`; reversible v1 Toolkit default → v2 `auto_yojet` migration (backs up to `sugoi_config.v1.bak.json`, never overwrites custom explicit configs); `can_start: False` in passive mode. |
| [test_yojet_discovery.py](file:///d:/OCRManga/manga-image-translator/test/test_yojet_discovery.py) | 7 new unit tests covering migration, explicit preservation, dynamic port, CT2+fairseq script trust, once-per-generation handshake, foreign script rejection, and passive `can_start=False`. |
| [test_session_auth_and_shutdown.py](file:///d:/OCRManga/manga-image-translator/test/test_session_auth_and_shutdown.py) | 3 new unit tests covering origin-bound session tokens, disabled `/sugoi/start`, and control shutdown protecting other clients. |

### Windows Native Messaging Host, Installer & Recovery (`D:\OCRManga`)
| File | Key Changes |
|---|---|
| [ocrmanga_host.py](file:///d:/OCRManga/native_host/ocrmanga_host.py) | Binary-mode Chrome Native Messaging host (`msvcrt.O_BINARY`), fixed allowlisted commands (`open_session`, `reconcile_session`, `get_status`, `heartbeat`, `close_session`), cross-process `session.lock`, listener verification (no credentials sent to foreign PID), `CREATE_NO_WINDOW` backend spawn, verified graceful shutdown with replacement-worker tracking, 15s disconnect grace reaper for SW restarts vs. Chrome crashes, redacted rotating logs. |
| [ocrmanga_host.cmd](file:///d:/OCRManga/native_host/ocrmanga_host.cmd) | Quoted relative launcher supporting installation paths with spaces. |
| [install_lib.py](file:///d:/OCRManga/native_host/install_lib.py) | Deterministic Windows unpacked extension ID derivation (`SHA-256(UTF-16LE realpath)` → `lkonejkpegcikebbmfeeepepbgfkdakl`), read-only Chrome `Preferences` cross-check, HKCU registration + backup/restore, emergency `stop_owned_processes()` (stops only verified session-owned processes). |
| [install_ocrmanga.bat](file:///d:/OCRManga/install_ocrmanga.bat), [install_ocrmanga.ps1](file:///d:/OCRManga/install_ocrmanga.ps1), [repair_ocrmanga.bat](file:///d:/OCRManga/repair_ocrmanga.bat), [uninstall_ocrmanga.bat](file:///d:/OCRManga/uninstall_ocrmanga.bat), [stop_ocrmanga.bat](file:///d:/OCRManga/stop_ocrmanga.bat) | Per-user install, repair, uninstall/restore, and emergency stop scripts (no admin, no Windows service, no startup task). |
| [ocrmanga_check.py](file:///d:/OCRManga/ocrmanga_check.py) | Updated read-only diagnostics checking Native Host registration, actual `C:\Tool\YOJET\config.json`, ports, and session state without printing tokens. |
| [OCRMANGA_QUICKSTART.md](file:///d:/OCRManga/OCRMANGA_QUICKSTART.md) & [package_ocrmanga.py](file:///d:/OCRManga/package_ocrmanga.py) | One-page user guide and clean packager excluding `.venv`, `node_modules`, `models`, tokens, logs, `.git`, and junction targets. |
| [test_native_host.py](file:///d:/OCRManga/native_host/tests/test_native_host.py) | 8 new unit tests covering binary framing, secret redaction, extension ID formula, path-with-spaces install/restore, port conflict without credentials, manual backend preservation, grace epoch cancellation, and emergency stop safety. |

### Chrome MV3 Extension (`D:\OCRManga\ocrmanga-extension`, version `0.3.0`)
| File | Key Changes |
|---|---|
| [manifest.json](file:///d:/OCRManga/ocrmanga-extension/public/manifest.json) | Removed `default_popup` and `optional_host_permissions`; added `nativeMessaging`; minimal `host_permissions` (`127.0.0.1:8000`, `localhost:8000`, `rawkuma.net`, `cdn.rawkuma.com`); added grayscale OFF icons (`icon-off-{16,48,128}.png`). |
| [native-host-client.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/native-host-client.ts) | `connectNative("com.ocrmanga.host")` wrapper with `req_id` correlation, timeouts, abort support, and `HOST_MISSING`/`HOST_DENIED` mapping. |
| [session-controller.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/session-controller.ts) | Serialized `OFF / STARTING / WAITING / ON / STOPPING / ERROR` state machine with generation fencing, startup cancel, YOJET progressive backoff (`2s..30s`), `STOP_FAILED` retry-OFF (never fake OFF), SW wake reconciliation, new-session-starts-OFF, alarm cleanup on OFF, badge/tooltip rendering. |
| [job-coordinator.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/job-coordinator.ts) | Session gating (`requireSessionActive`), generation-checked late-result ignoring, abortable image downloads, explicit `cancelAllSessionJobs()` (`force=false` preserving external clients), tab-close subscriber isolation, live active job count callback. |
| [service-worker.ts](file:///d:/OCRManga/ocrmanga-extension/src/background/service-worker.ts) | Top-level `chrome.action.onClicked`, `tabs.onUpdated` auto-injection on `rawkuma.net`, `tabs.onRemoved` cleanup, OFF-state port rejection, conditional alarms only while `desiredOn`. |
| [panel-detector.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/panel-detector.ts), [overlay-renderer.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/overlay-renderer.ts), [reader.ts](file:///d:/OCRManga/ocrmanga-extension/src/content/reader.ts) | `RawKumaAdapter` panel qualification, `<canvas>`/`<iframe>` unsupported notice, `IntersectionObserver` + `MutationObserver` + SPA chapter navigation, zero-shift in-place swap via `blob:` URLs, safe DOM restore (never overwrites newer reader updates), Shadow DOM toast. |
| [options.html](file:///d:/OCRManga/ocrmanga-extension/src/options/options.html) & [options.ts](file:///d:/OCRManga/ocrmanga-extension/src/options/options.ts) | Removed manual permission-request forms, Grant/Revoke buttons, `Start Sugoi`, and wildcard checkbox; replaced with read-only diagnostics, site access status, and optional explicit overrides. |
| Removed legacy UI | Deleted `src/popup/*`, `src/content/picker.ts`, `public/content/client.js`, and obsolete `tests/popup-recovery.test.ts`. |
| New Vitest Suites | `session-controller.test.ts` (8), `native-host-client.test.ts` (3), `job-coordinator-off.test.ts` (2), `reader-dom.test.ts` (3), `manifest-and-permissions.test.ts` (2). |

---

## 3. Executed Verification Results

| Check | Result | Details |
|---|---|---|
| Extension `tsc --noEmit` | **PASS** | Exit `0`, 0 errors |
| Extension `vitest run` | **PASS** | `12/12` files, **`62/62` tests passed** (0.90s) |
| Extension `npm run build` | **PASS** | Built `dist/service-worker.js` (129.85 kB), `dist/content/reader.js` (32.66 kB), `dist/options/options.{html,js}`, all 6 icons |
| `dist/` Audit & Secret Scan | **PASS** | No `default_popup`, no `optional_host_permissions`, no `permissions.request`, no `start_sugoi_service`, no tokens |
| Backend `test_server_lifecycle.py` | **PASS** | **`20/20` passed** (with `OCRMANGA_SUGOI_PROVIDER=local`) |
| Backend `test_sugoi*.py` | **PASS** | **`22/22` passed** |
| Backend `test_yojet_discovery.py` | **PASS** | **`7/7` passed** |
| Backend `test_session_auth_and_shutdown.py` | **PASS** | **`3/3` passed** |
| Native Host `test_native_host.py` | **PASS** | **`8/8` passed** |
| Canonical Config Parity | **PASS** | `1231 True 22ced4efc43d4f15a2eb31e3d6c0447aa4440fe004d8a609471e42971e57e5b1` |
| HKCU Installer (`install_lib.py`) | **PASS** | Registered `com.ocrmanga.host` for `chrome-extension://lkonejkpegcikebbmfeeepepbgfkdakl/` |
| Diagnostics (`ocrmanga_check.py`) | **PASS** | Python 3.12.10, Native Host OK, `YOJET config.json: port=14366, model=sugoi-ct2-4.0`, token file present |
| Release Package (`package_ocrmanga.py`) | **PASS** | `release/OCRManga-0.3.0-Release.zip` — `273,937` bytes, `93` files, SHA-256 `729a1721bc88be47b11345f5b141dd0573659527872038f68b3075885c916a3d` |

---

## 4. Mandatory Acceptance Matrix (U01–U09 — Real vs. Simulated Separated)

| ID | Scenario | Automated / Simulated | Live Windows/Chrome/RawKuma/YOJET | Evidence & Notes |
|---|---|---|---|---|
| **U01** | Clean profile & upgrade from 0.2.1 | **PASS** | **NOT TESTED** | Manifest verified (no popup, no permission forms, `nativeMessaging`, minimal hosts); HKCU installed for `lkonejkpegcikebbmfeeepepbgfkdakl`. Reload in Chrome to test live. |
| **U02** | Backend OFF, YOJET active, RawKuma chapter open | **PASS** (unit/mock) | **NOT TESTED** | Currently `flaskServer.py` (Toolkit) listens on `14366`; user must run YOJET before live translation test. |
| **U03** | YOJET opened later / port occupied by Toolkit | **PASS** (unit/mock) | **NOT TESTED** | Verified `test_yojet_rejects_foreign_script_ownership` + `WAIT` auto-resume on alarm. |
| **U04** | OFF during startup, download, inference, after results | **PASS** (unit/mock) | **NOT TESTED** | Verified cancel during `STARTING`, `prepAbortControllers`, stream abort, `force=false`, late-result ignore, and DOM restore. |
| **U05** | Manual backend & 2 tabs sharing images | **PASS** (unit/mock) | **NOT TESTED** | Verified `external_manual` never stopped on OFF + `force=false` + `handleTabRemoved` + `409` control shutdown protection. |
| **U06** | Rapid ON→OFF→ON, MV3 restart, Chrome crash, disable | **PASS** (unit/mock) | **NOT TESTED** | Verified generation fencing, SW wake reconcile (no duplicate spawn), grace-epoch cancellation, new session starts `OFF`. |
| **U07** | Long scroll, chapter change, CDN deny, unknown domain | **PASS** (jsdom) | **NOT TESTED** | Verified `RawKumaAdapter`, `<picture>`/`srcset` swap & safe restore, `<canvas>` notice, zero repeated prompts. |
| **U08** | Missing host, wrong ID, auth rejected, worker fails to stop | **PASS** (unit/mock) | **NOT TESTED** | Verified `HOST_MISSING`/`HOST_DENIED`/`PORT_CONFLICT`/`STOP_FAILED` mapping, retry-OFF, secret redaction. |
| **U09** | Reinstall, path with spaces, and recovery | **PASS** (real HKCU temp key) | **NOT TESTED** | Tested install + uninstall + restore on `"OCR Manga With Spaces"` dir with real HKCU key; emergency stopper ignores manual backend. |

---

## 5. Remaining User Steps for Live Sign-Off

1. Open Chrome → `chrome://extensions` → Reload (or Load unpacked) **`D:\OCRManga\ocrmanga-extension\dist`**.
2. Start **YOJET** yourself (note: `C:\Tool\YOJET\config.json` currently uses port `14366`, which Sugoi-Toolkit is currently holding; either close Toolkit first or change YOJET's port in `config.json`).
3. Open a chapter on `https://rawkuma.net/` and click the **OCRManga** icon once → verify `ON` & in-place translated panels → click again → verify `OFF` & original images restored → click `ON` again.
