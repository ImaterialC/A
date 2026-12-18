# Active Findings & Policy Amendment Record — `MTL-UX-01` (2026-12-19)

- **Date:** 2026-12-19 (Asia/Bangkok)
- **Author:** Misora Lead Project AI (from live Project Lead Windows testing + source verification)
- **Repo Baseline:** `ImaterialC/Misora-Editor` `main@7cdce410341b520f704474ca1722bc1ad1c76e68` (PR #52 merged; Issue #51 closed)
- **PR #50 Status:** `feature/gloss-01@54e2ac4de80bd731b611f00e488f6c9d4ddb75b5` synced with `main@7cdce410` (37 local suites `398 PASS / 1 SKIP / 0 FAIL`, Hosted CI Ubuntu + Windows + AI Slices mirror `3/3 SUCCESS` — see [2026-12-19_GLOSS01_Main_Sync_Report.md](2026-12-19_GLOSS01_Main_Sync_Report.md)).

---

## 1. Policy Ruling: Amend PA-05a Fail-Closed Rule for Regular Corrupt `.txt` Files

- **Live Observation:** Deleting the single corrupt file (`Event\98\98_GnPEvent.txt`) immediately restored full XUAT Cache detection (`CheerUpHeroes.txt:13` green pill + translation populated).
- **Owner Objection & Lead Concession:** Treating a single regular `.txt` `UnicodeDecodeError` as a fatal blocker for all 1,820 other healthy files (`220,490` entries) is **not** an actual security boundary—it is an overly strict duplicate-completeness assumption that creates severe UX friction.
- **Target Contract Amendment (for `MTL-UX-01` / `DEC-28`):**
  1. Preserve OS/path containment checks (symlinks, NTFS junctions, hardlinks, mid-read swaps rejected/excluded as appropriate).
  2. For regular dictionary files failing strict decoding (`UnicodeDecodeError`), **bypass/skip the corrupt file per-file** (`ScanHealth.PARTIAL` / non-blocking degraded state) while keeping all healthy files (`1,820 / 1,821`) active, matchable, and applyable.
  3. Display a non-blocking warning indicator + inspectable skipped-files list (exact path, line, byte offset) so users can repair broken files at their convenience without being locked out of XUAT Cache.

---

## 2. Verified Runtime Bug: `Local / Sugoi` Incompatible With YOJET / Sugoi v4

- **Source Evidence (`core/mtl_plugins/sugoi_plugin.py` @ `7cdce410`):**
  - Sends `payload = {"message": "translate", "content": text}` to `http://127.0.0.1:14366`.
- **Live Server Traceback (`C:\Tool\YOJET\pys\yojetServer.py`, YOJET Server v0.5 / CTranslate2 `sugoi-ct2-4.0`):**
  - `POST /` raises Flask HTTP 500:
    `TypeError: The view function for 'sendTranslation' did not return a valid response. The function either returned None or ended without a return statement.`
  - Cause: Sugoi v4 / YOJET expects `"message": "translate sentences"` (or `"translate batch"`), so `"message": "translate"` falls through `sendTranslation()` returning `None`.
- **Required Fix:** Inspect `C:\Tool\YOJET\pys\yojetServer.py` wire format locally and update `sugoi_plugin.py` to support Sugoi v4 / YOJET cleanly alongside legacy Sugoi & LibreTranslate formats.

---

## 3. Verified Usability Defects: ATLAS V14 Configuration & Auto-Detect

- **Why config was blank after PA-05b QA:** PA-05b local QA tested ATLAS V14.0L10 against an isolated temporary `misora_config.json` to avoid mutating the owner's production config, leaving `atlas_python32_path` / `atlas_dll_dir` blank in `D:\Misora-Editor\misora_config.json`.
- **Why ATLAS card showed `Error: ATLAS 32-bit Py`:** User screenshot showed `32-bit Python (.exe)` set to the directory `C:\Users\Cornelia\AppData\Local\Python\pythoncore-3.12-32` instead of `...\python.exe`; Settings allowed saving a folder path without inline validation, and `validate_atlas_paths()` rejected it at translation time.
- **Required Fix:**
  1. Add `Auto-Detect` for Windows 32-bit Python (`py -0p`, `%LOCALAPPDATA%\Python\pythoncore-*-32\python.exe`, etc.) and `ATLAS V14` (`C:\Program Files (x86)\ATLAS V14`, etc.).
  2. Auto-resolve `dir\python.exe` if a user picks a Python directory, and validate paths + PE32 x86 + `AtleCont.dll` inline inside the settings UI before Save.

---

## 4. Verified UX Defect: Fragmented MTL Settings & Truncated Card Errors

- **Problem:** Settings are split between `Options & Settings -> MTL & XUAT Settings` (which already embeds `XUAT Cache Source`, engine visibility toggles, and inline `MeCab` settings) and a separate nested modal `Configure MTL Sources & Keys...` (hiding DeepL, Sugoi/YOJET, Custom Offline HTTP, ATLAS V14, and LLM configs). Meanwhile drawer card errors truncate mid-word (`Error: Offline HTTP`, `Error: ATLAS 32-bit Py`).
- **Required Fix:** Unify MTL engine configuration cleanly inside `Options & Settings -> MTL & XUAT Settings` (keeping exact 5 `OptionsSettingsModal` categories), add direct per-card config shortcut / clear status hints, and streamline `Test Connection` ergonomics.
