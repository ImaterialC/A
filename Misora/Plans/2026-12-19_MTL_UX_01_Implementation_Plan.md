# Unified Implementation Plan — `MTL-UX-01` (Issue #53)

- **Date:** 2026-12-19 (Asia/Bangkok)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@7cdce410341b520f704474ca1722bc1ad1c76e68` (`__version__ = "1.4.15.38"`, unchanged)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #53
- **Evidence Baseline:** Live Windows QA + [2026-12-19_MTL_UX_And_PA05a_Policy_Findings.md](../Reports/2026-12-19_MTL_UX_And_PA05a_Policy_Findings.md) (`45cdb756`)
- **Exclusions:** `feature/gloss-01` (Draft PR #50 stays isolated until `main` merge), `MECAB-02`, `PERF-01`/`T-12`, `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, and sister-repo `PriconneRe-TL` edits.

---

## Goal Description

Address all four live user findings recorded in Issue #53:
1. **PA-05a Policy Amendment (Non-Blocking Corrupt-File Bypass):** Separate regular-file decode errors (`UnicodeDecodeError`) from OS/path containment hazards (symlinks, junctions, hardlinks, mid-read swaps). Keep healthy files (`1,820 / 1,821`, `220,490` entries) usable for matching, Apply, and cache-first MTL with a non-blocking Amber warning (`1 corrupt file skipped`) + exact path/line/byte diagnostics, while keeping `MTLEngine.translate()` / `test_pa05a` fail-closed guards explicitly documented or scoped per DEC-28.
2. **YOJET / Sugoi v4 Wire Compatibility (`core/mtl_plugins/sugoi_plugin.py`):** Inspect `C:\Tool\YOJET\pys\yojetServer.py` locally and add Sugoi v4 / YOJET request/response support (`"translate sentences"` / list or string JSON responses) while preserving legacy `"translate"` and LibreTranslate compatibility and rejecting 2xx JSON errors.
3. **ATLAS V14 Auto-Detect & Path/PE Validation (`ui/dialogs/mtl.py`, `core/mtl_plugins/atlas_supervisor.py`):** Add an `Auto-Detect` action scanning standard Windows 32-bit Python (`py -0p`, `%LOCALAPPDATA%\Python\pythoncore-*-32\python.exe`) and `ATLAS V14` (`C:\Program Files (x86)\ATLAS V14`, etc.) without silently granting S1 consent; auto-resolve `dir\python.exe` when a folder is selected and surface inline validation before Save.
4. **Unified MTL Settings UX & Non-Truncated Card Actions (`ui/dialogs/options_modal.py`, `ui/dialogs/mtl.py`, `ui/mixins/mtl_drawer.py`):** Consolidate MTL engine configuration inside `Options & Settings -> MTL & XUAT Settings` (preserving exact 5 categories), add direct per-card `Config` shortcut on unconfigured/errored cards, and prevent mid-word truncation of `Error: Offline HTTP` / `Error: ATLAS 32-bit Py`.

---

## Hard Invariants to Preserve

- `MtlDrawerMixin`: **26** callables (`3 × after(50)`, `1` `StringVar`).
- `SearchReplaceMixin`: **20** callables (`2 × after(100)`).
- `AllScriptViewMixin`: **55** callables (`0` `after`).
- `ChromeMixin`: **16** callables; `PanelsMixin`: **13** callables.
- `OptionsSettingsModal`: **5** categories (`test_mecab_ruby_headless_contract.py`).
- Zero module-scope `import misora` in `ui/` and `core/`; `0` new `.pyc` files; N-4 `MISORA_SYMBOL_INDEX.md` regenerated & `--check` PASS.

---

## Proposed Changes & Verification Plan

1. **`core/xuat_index.py` & `ui/xuat_cache.py`:** Add non-blocking partial-decode reporting (`ScanHealth.PARTIAL` / warning state) while keeping path/reparse/handle checks intact; add `Open Config` hook on XUAT/MTL cards.
2. **`core/mtl_plugins/sugoi_plugin.py`:** Support YOJET / Sugoi v4 protocol (verified against `C:\Tool\YOJET\pys\yojetServer.py`) + fallback compatibility.
3. **`ui/dialogs/mtl.py` & `ui/dialogs/options_modal.py`:** Add `Auto-Detect` + `python.exe` folder normalization + unified MTL engine sections inside `MTL & XUAT Settings`.
4. **`ui/mixins/mtl_drawer.py`:** Full error tooltip/detail text + quick `Config` button on unconfigured/errored cards.
5. **Tests & N-4:** Update relevant headless contract tests (keeping CI suite count compatible with `main` / PR #50), run BOM-safe in-memory `compile()`, targeted + full CI suites, and live Windows Tk QA against `7023000.unity3d`, `YOJET` (`127.0.0.1:14366`), and `ATLAS V14`.
