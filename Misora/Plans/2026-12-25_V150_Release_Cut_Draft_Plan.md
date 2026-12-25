# Draft Implementation Plan — Official Release Cut `v1.5.0` (Desktop Editor Promotion & Governance Sync)

- **Status:** Lead Web AI Draft (for Senior Smart Agent local codebase audit, critique, expansion, and finalization)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `main` `df257c4b5a0428217350f0a51ac72e7dee449239` (post-Track 5 merge + N-4 `d8829875`, `ai-slices` `d7d782c2`, internal `__version__ = "1.4.15.38"`)
- **Authorization Basis:** Project Lead (`ImaterialC` / `Cornelia`) directive (2026-12-25, recorded in `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` @ `efd2e93a`): all five desktop editor tracks (`Tracks 1–5`, excluding Misora Auto Story CLI which is targeted for `v1.5.1`) are complete and green on `main@df257c4b`, authorizing formal promotion from internal `1.4.15.38` to public release **`1.5.0`**.
- **CI Policy:** Keep Hosted CI pinned at **43 suites** (`tests/test_v15_s08_release_gate_stress.py` & `tests/test_v15_s01_stability_remediation.py` verify single-source derived version parity from `__init__.__version__`).

---

## 1. Release Scope & Observable Goals

1. **Single-Source Version Bump (`__init__.py`):**
   - Promote `__version__ = "1.4.15.38"` -> `__version__ = "1.5.0"`.
   - Confirm derived single-source parity across `misora._get_app_version()`, `core.mtl_engine.APP_VERSION`, `assets.splash._VERSION`, About dialog, and right-aligned window title bar (`Misora: Story Editor v1.5.0`).
2. **Governance Decision Supersession (`docs/project/DECISIONS.md`):**
   - Add new decision entry (e.g., `DEC-30` or next sequential `DEC-*` ID verified on disk) superseding historical `DEC-01A`'s `"v1.5.0 CANCELLED / NOT RELEASED"` hold for this new `v1.5.0` desktop release charter (while keeping historical `DEC-01A` / `DEC-10` / `DEC-11` audit trail intact as `SUPERSEDED` / `HISTORICAL-REFERENCE`, never deleting history).
   - State the post-`v1.5.0` versioning policy cleanly: `1.5.0` is the new public release baseline; Misora Auto Story CLI enhancements target **`1.5.1`**.
3. **Update Version-Pin Contract Tests (5 Verified Test Files):**
   - Verified via GitHub search on `main` that 5 registered Hosted CI contract tests currently assert the literal `'__version__ = "1.4.15.38"'`:
     1. `tests/test_pa02a_headless_contract.py`
     2. `tests/test_pa03_headless_contract.py`
     3. `tests/test_pa04_headless_contract.py`
     4. `tests/test_pa05b_headless_contract.py`
     5. `tests/test_mecab_ruby_headless_contract.py`
   - Update these literal version pins (either to `"1.5.0"` or to single-source `__init__.__version__` parity where appropriate — Smart Agent to evaluate whether literal `"1.5.0"` or derived check is cleaner while preserving `test_v15_s08_release_gate_stress.py`'s AST anti-hardcoding rule!).
4. **Canonical Documentation & Track 5 Doc Reconciliation:**
   - Note: Track 5 commit `bfa156ff` delivered all code + tests cleanly but did not yet add Track 5's doc entries. Consolidate Track 5 doc sync + `v1.5.0` release notes cleanly in this cut:
     - `CHANGELOG.md`: Add comprehensive `## [1.5.0] — 2026-12-25` public release section summarizing everything shipped since `v1.4.15` (stabilization + Package A `PA-01..PA-05b`, MeCab Furigana `DEC-26`, Native Glossary v4, `LipSyncOthers` & Movie Subtitle desktop support, and `v1.5.0` Tracks 1–5).
     - `AGENTS.md` (<= 6,144 bytes hard cap): Update §8 current release authority from `1.4.15` / `1.4.15.38` to released **`1.5.0`** (next target: `1.5.1` Misora Auto Story).
     - `PROJECT_STATE.md` (<= 15,360 bytes hard cap): Reconcile current version to `1.5.0`, record Track 5 (`df257c4b`) + `v1.5.0` release verification baseline, and set next planned track to `v1.5.1` (Misora Auto Story).
     - `docs/architecture/ARCHITECTURE.md`: Add `core/win_chrome.py` and Track 5 All Script / `TScrollbar` ownership updates.
     - `docs/specs/TECHNICAL_SPEC.md`: Document `WISH-09` (All Script Excel-like selection & 4-state card palette), `WISH-10` (Windows DWM dark title bar + `ttk.Scrollbar` theming), and `WISH-11` (right-aligned window title version).
     - `docs/project/FEATURES.md`: Close `T-10` (reconciled in Track 5) and sync active backlog (`v1.5.1` Misora Auto Story + remaining parked proposals like `PA-05c` / `T-19`).
     - `docs/project/MILESTONES.md` & `docs/project/ROADMAP.md`: Add Track 5 (`df257c4b`) and the `v1.5.0` public release milestone; point next roadmap milestone to `v1.5.1`.
     - `README.md`: Verify release version references and feature highlights accurately reflect `v1.5.0` (keep `Ctrl+S` / `Ctrl+Shift+S` / `Ctrl+Alt+S` shortcut locks intact for `test_v15_s11b`).
5. **N-4 Symbol Index & Optional Release Tag:**
   - Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (strictly as Commit 2 after `__init__.py` changes!) and confirm `CHECK PASS` before and after merge.
   - Verify whether an annotated Git tag `v1.5.0` (and GitHub Release draft/notes) should be created on the merged `main` commit once Hosted CI (`ubuntu-latest`, `windows-latest`, `ai-slices`) is 100% green.

---

## 2. Verification Gate for Release Cut `v1.5.0`

1. **BOM-safe in-memory compile (`utf-8-sig`)** across all tracked `.py` files + **Rule 22** (`import core` loads neither `tkinter` nor `UnityPy`).
2. **All 43 Hosted CI Step D headless suites** (0 FAIL / 0 ERROR).
3. **Version-parity & Release-Gate Live Tk suites:**
   - `tests.test_v15_s01_stability_remediation`
   - `tests.test_v15_s05_speaker_console_about`
   - `tests.test_v15_s08_release_gate_stress`
   - `tests.test_v15_s11b_scanner_save_preview`
   - `tests.test_v15_s11d_import_ux_productivity`
   - `tests.test_v15_s11e_polish_splash_menu_tooltips`
   - `tests.test_v15_track5_live_tk`
   *(Plus verify `test_phase4_import_export_preview` About-dialog version assertion!)*
4. **Hygiene & Governance Caps:**
   - `AGENTS.md <= 6,144` bytes; `PROJECT_STATE.md <= 15,360` bytes.
   - Zero tracked `.pyc` files and `0` `.pyc` delta (`py -3.12 -B`, `PYTHONDONTWRITEBYTECODE=1`).
   - `git diff -- assets/icons` empty (`DEC-04`).
   - `tools/generate_symbol_index.py --check` -> `CHECK PASS` on both feature branch and merged `main`.
   - Zero leftover stale `"1.4.15.38"` assertions or misleading `"v1.5.0 CANCELLED"` active banners in active docs (while preserving historical changelog/archive entries untouched).

---

## 3. Open Audit Points for Senior Smart Agent

1. **Complete `1.4.15.38` & `CANCELLED` Grep Audit:** Scan the entire repo (`tests/`, `docs/`, `misora.py`, `core/`, `ui/`, `assets/`, `README.md`, `AGENTS.md`, `PROJECT_STATE.md`) for any other references to `1.4.15.38`, `DEC-01A`, or `v1.5.0` that tests assert or docs still mark as active hold.
2. **AST Anti-Hardcoding Check (`test_v15_s08_release_gate_stress.py`):** Verify exact regex/rules in `test_v15_s08_release_gate_stress.py` and `test_v15_s01_stability_remediation.py` so bumping `__init__.__version__ = "1.5.0"` passes every derived-version and splash/About/title check with zero surprises.
3. **N-4 Cleanliness Check:** Verify whether modifying `__init__.py` affects `docs/architecture/MISORA_SYMBOL_INDEX.md` (it is an indexed Python file!), confirming the exact 2-commit sequence (`Commit 1`: version + tests + docs; `Commit 2`: regenerated symbol index).
4. **Git Tag / Release Scope:** Recommend whether this execution should end at merged/pushed `main` + Hosted CI verification, or also tag `v1.5.0` immediately after Hosted CI turns green.
