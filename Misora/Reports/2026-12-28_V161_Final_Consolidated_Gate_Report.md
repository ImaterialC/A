# Misora Editor `v1.6.1` — Final Consolidated Gate Verification Report

- **Date:** 2026-12-28 (Asia/Jakarta)
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Branch:** `release/v161-marathon` (branched off `origin/main@34f6521945f2398203b51a0d2f1e9a69b9cc3597`)
- **Pushed Verified HEAD:** `b4b16dcdc6033fb2320a62df1e339cac59aa29d0` (`__version__ = "1.6.1"`)
- **Execution Plan:** `Misora/Plans/2026-12-28_V161_Full_Marathon_Execution_Plan.md` (`9b45986e9f4d2de6fa3747adb4bc4ad83b5ccb74`)

---

## 1. Complete Commit Chain (`origin/main@34f65219..b4b16dcd`)

| Order | Commit SHA | Summary |
|---|---|---|
| Batch 1 | `b9e29779efdc44914593cbedfd503581ce0460f3` | Dark main menubar (`ui/dark_menubar.py`), full ttk Dark polish, Dark->Light fix, inline ADV `Size`/`Type`, live split auto-resize Preview (`ui/live_preview.py`, 3 Pillow frames), ruler tooltips & `Ctrl+Wheel` (incl. Box 0) |
| Batch 2 | `e1055074096b83c91bf382c3329d3c9519c988e4` | MTL Drawer Overhaul: per-card `⚙` config, `📌` pin + engine order, separate renameable `Sugoi`/`Local`/`ATLAS V14`, default-ON live auto-translate (auto-OFF when inactive, 180 ms debounce, paid-API guard) |
| Batch 3 | `7cb4f9b00701bbbe747231ee4b5630fe540c829c` | `MECAB-02` independent `Wakati` + legacy migration + full-JP Romaji/kana Ruby scope (`word_gap_px`, verbatim surface parity) & `Q-18` Canvas Dialogue Preview Ruby (`ui/preview_ruby.py`) |
| Batch 4 | `2f2b83fe8a5157bb5baec4c63a4fb5586d53cd9a` | `PA-06` symmetric 4-scope Find & Replace, `T-17` 4-stage broad Replace All pre-scan (`ui/replace_prescan_dialog.py`), Issue G amber highlights + `Esc`/`Clear Highlights`, `T-19` Box 0 in Select All (`BUGFIX-W1B` preserved), `T-05`/`T-06b`/`T-07`/`T-08`/`T-22` ergonomics |
| Batch 5 | `057cacb479258e5110f4295219a7fd2a55238611` | `PA-05c` (`T-11`/`T-13`) `core/tier2_backup.py` + `ui/tier2_restore_dialog.py` (`TIER2_BACKUP_CONTRACT.md` golden vectors, pristine verification, crash-isolated sidecar, Restore via `BoxSnapshotReplaceDelta`) & `PA-05b2` `Custom Offline CLI` (`core/mtl_plugins/custom_cli_plugin.py` via `core/win32_process.py`) |
| Batch 6 | `7553be68ba8dc853717448a17796eaa6d86f7bf7` | `PERF-01` / `T-12` bounded parallel XUAT indexing (`core/xuat_index.py`), bounded parallel search + 256-entry LRU cache (`core/search_engine.py`), host invalidation hooks, `tier2_kernel.original_for_index()` cache |
| Live-Tk Fix | `515deba27d446f796e219044ac2a7eeb319aa8d7` | Fixed 3 genuine UI defects caught by first Final Gate pass: Dual View provenance height/alignment (`src_top == tgt_top`) & clean `lbl_dual_src_actor`, `pa01_layout.py` teardown `TclError` guards, and synchronous `live_preview.render_now()` + `preview_frame` safe-area line |
| Commit A | `32f4b2b4ce04d229452fba33b44fd4556adf3db3` | Reconciled tests (`test_v154_adv_live_tk`, `test_v15_s09`, `test_pa05b`, `test_mecab_ruby`, etc.), added `tests/test_v161_headless_contract.py` (suite #47 in `.github/workflows/ci-headless.yml`) & `tests/test_v161_theme_live_tk.py`, synced all release docs |
| Commit B | `b4b16dcdc6033fb2320a62df1e339cac59aa29d0` | Regenerated N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` `CHECK PASS`) |

---

## 2. Local Verification Evidence (`b4b16dcd`, Windows 11, Python 3.12, `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning`)

### A. Static, Governance & Hygiene Gates
- **UTF-8-SIG in-memory compile:** `PASS` — 280 tracked Python files.
- **AST checks:** `PASS` — `0` runtime module-scope `import misora` across `ui/**`, `0` `tkinter` imports in `ui/ruby_layout.py`, `0` `core.*` imports in `core/story_worker.py`.
- **9-Mixin MRO & AST Locks:** `PASS` — `['ChromeMixin', 'PanelsMixin', 'BottomDockMixin', 'SideDrawerMixin', 'SpeakerAutocompleteMixin', 'AllScriptViewMixin', 'ShellIntegrationMixin', 'MtlDrawerMixin', 'SearchReplaceMixin', 'Tk']`.
- **Rule 22 & Version Parity:** `PASS` — `import core` loads neither `tkinter` nor `UnityPy`; `__init__.__version__ == misora.__version__ == "1.6.1"`.
- **N-4 Symbol Index:** `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md` (exit 0).
- **Doc Byte Caps:** `PROJECT_STATE.md` **12,541 bytes** (`<= 15,360`), `AGENTS.md` **5,125 bytes** (`<= 6,144`).
- **Bytecode Hygiene:** `0` `.pyc` files in worktree; `git ls-files '*.pyc'` empty; `git status -s` clean.

### B. Full Headless CI Matrix (47 Suites, Re-Run on Commit B `b4b16dcd`)
- **Result:** **628 tests in 39.518s — `OK (skipped=6)`** (`622 PASS / 6 SKIP / 0 FAIL / 0 ERROR`).

### C. Isolated Live Windows Tk Suites (1 Process Per Suite)
| Suite | Result | Duration | Notes |
|---|---|---|---|
| `tests.test_v154_adv_live_tk` | **8/8 PASS** | 60.597s | Inline `Size:`/`Type:`, tooltip provenance, `adv_default_edit_scope`, shared-range confirmation, locked sibling, Undo/Redo, 125% narrow contrast |
| `tests.test_v15_track5_live_tk` | **8/8 PASS** | 71.268s | All Script selection, DWM dark chrome, flat scrollbars, window titles |
| `tests.test_v15_s04_layout_drawer_controls` | **8/8 PASS** | 57.888s | 4-row layout, drawer controls, search tab double-click |
| `tests.test_pa02b_live_tk` | **7/7 PASS** | 61.246s | Dual View symmetry (`src_top == tgt_top`), clean `lbl_dual_src_actor`, Options modal |
| `tests.test_v15_s03_all_script_preview_paste` | **10/10 PASS** | 66.294s | Live Preview frames, `NO-02`, BoxSnapshot paste, zero teardown `TclError` |
| `tests.test_v161_theme_live_tk` | **1/1 PASS** | 14.785s | Bidirectional `Light -> Dark -> Light -> Dark` verifying `btn_tab_search`, `btn_lock_box`, `btn_pin_speaker`, `btn_prev`/`btn_next`, `DarkMenuBar` vs native menu, `XUAT Cache` pills, Options `TSpinbox`/`TNotebook.Tab` |
| `tests.test_v15_s09_core_fixes_54d` | `test_probe_5` & `test_probe_5b` **PASS** | — | Pre-existing `test_probe_2` (`'Pecorine' != 'Kokkoro'`) remains documented baseline debt (`docs/project/TEST_DEBT.md` #2) |

### D. Measured `PERF-01` / `T-12` Benchmarks (`DEC-06`)
- **Commit B run (`core.xuat_index.build_xuat_index`, 60 files × 40 lines = 2,400 pairs):** cold **`125.85 ms`** → warm (`previous=idx1`) **`53.97 ms`** (**~2.33× speedup**, `entries=2400`, `health=ok`).
- **First-pass run (60 files × 50 lines = 3,000 entries/hits):**
  - `build_xuat_index`: `175.85 ms` cold → `120.74 ms` warm (`-31.3%`).
  - `ProjectSearchEngine.search_directory`: `510.37 ms` cold → `494.88 ms` warm (`-3.0%`).

---

## 3. Explicitly `UNVERIFIED` / Manual-Only Items

- **Hosted CI (`ubuntu-latest`, `windows-latest`, `publish`):** Pending PR CI run completion (must pass 3/3 GREEN before merge).
- **Native Windows 125% OS DPI (`GetDpiForWindow == 120`):** Visual QA sign-off remains open in `docs/project/MANUAL_QA.md`.
- **Live *Princess Connect! Re:Dive* Client Checks:** `PA-04`, `SUB-02`, and native `36`/`85` live-client verification remain manual-only.
- **Pristine Custodian Deployment:** External `MISORA_PRISTINE_PIN` & custodian-signed Ed25519 manifests remain operator-provisioned; missing proof fails closed as designed.
- **Pre-existing Debt:** `test_v15_s09_core_fixes_54d::test_probe_2` (`TEST_DEBT.md` #2), `T-08b` M-1/M-2, `T-16`, and deferred `T-14` automated ZIP/EXE release pipeline.
