# `v1.5.0` Release Cut — Execution Report & Chores/Test Handover

- **Date:** 2026-12-25
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`) @ `main` `df257c4b5a0428217350f0a51ac72e7dee449239` (uncommitted edits staged cleanly for Chores/Test Agent)
- **Plan Followed:** [`2026-12-25_V150_Release_Cut_Implementation_Plan.md`](../Plans/2026-12-25_V150_Release_Cut_Implementation_Plan.md) (`0c2a8fcb`)
- **Authorization Basis:** Project Lead (`ImaterialC` / `Cornelia`) directive (`ImaterialC/A@efd2e93a`) + execution & handover instruction (`2026-12-25`)
- **Decisions Applied (Plan Recommended Defaults):**
  - **Decision 1 (5 version-pin tests):** Option A — dynamic single-source regex format check + `core.mtl_engine.APP_VERSION` parity check across all 5 contract tests.
  - **Decision 2 (Post-`v1.5.0` versioning):** Flat-until-cut in `DEC-30` (hold `__version__` flat until next explicit release-cut charter; `DEC-16` marked `HISTORICAL-REFERENCE`; next target `v1.5.1` Misora Auto Story).
  - **Decision 3 (Git/merge/tag):** Uncommitted working tree handed to Chores/Test Agent for full verification -> `release/v1.5.0` branch -> Commit 1 -> Commit 2 (N-4) -> `--no-ff` merge to `main` -> push -> hygiene -> post-CI annotated tag `v1.5.0` (source-only; `T-14` packaging remains deferred).
  - **Decision 4 (`FEATURES.md`):** Removed reconciled duplicate `T-09` row and Track 5 `T-10` row from *Active proposals* while preserving `T-09` historical pointer and all CI lock tokens.

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes (18 Modified Files, `166 insertions(+), 74 deletions(-)`, 0 Untracked)

- **Version authority (1 file):**
  - `__init__.py` — promoted `__version__` from `"1.4.15.38"` to `"1.5.0"`.
- **Version-pin contract tests (5 files — Option A):**
  - `tests/test_pa02a_headless_contract.py`
  - `tests/test_pa03_headless_contract.py`
  - `tests/test_pa04_headless_contract.py` (preserved `len(registered), 43` cross-check)
  - `tests/test_pa05b_headless_contract.py`
  - `tests/test_mecab_ruby_headless_contract.py`
  - Replaced hardcoded `'__version__ = "1.4.15.38"'` with stdlib regex format check + `core.mtl_engine.APP_VERSION` single-source parity check.
- **Governance & startup dashboards (5 files):**
  - `docs/project/DECISIONS.md` — marked `DEC-01A` `SUPERSEDED`, marked `DEC-16` `HISTORICAL-REFERENCE`, added `DEC-30` authorizing `v1.5.0` and queuing `v1.5.1` (Misora Auto Story).
  - `AGENTS.md` — version-agnostic 1-line pointer refinement (`5,125 <= 6,144` bytes).
  - `README.md` — badge updated to `1.5.0`, fixed `Nine MisoraApp UI mixins`, refreshed `v1.5.0` feature highlights while preserving all `test_v15_s11b` locks.
  - `PROJECT_STATE.md` — updated snapshot/version authority, added Tracks 1 & 5 summaries, updated verification/active-work sections (`6,947 <= 15,360` bytes).
  - `CHANGELOG.md` — updated top Release Authority banner (`DEC-30`), added `## [1.5.0] — 2026-12-25` public release notes, kept all historical `1.4.15.38` and earlier entries intact.
- **Project ledgers (5 files):**
  - `docs/project/MILESTONES.md` — updated `PA-04` row (`5d6df2ad`, all 7 CI locks intact), updated *Version map*, added Tracks 1/2/5 + Release Cut rows, updated Track 3/4 links, refreshed verification snapshot.
  - `docs/project/ROADMAP.md` — synced `v1.5.0` completion, queued `v1.5.1` (Misora Auto Story), cleared stale `PA-04 EXPERIMENTAL` and N-4 watch text.
  - `docs/project/FEATURES.md` — added `T-10` Track 5 pointer, removed `T-09`/`T-10` active rows, updated `T-14` wording, preserved all CI locks.
  - `docs/project/MANUAL_QA.md` — updated snapshot, added `Track 5` visual DPI note, kept `PA-04 — Live Game Client: SIGNED OFF` verbatim.
  - `docs/project/BUGS.md` — updated snapshot; kept `T-08b` (`ACTIVE`) and `T-16` (`ACTIVE — REPRO NEEDED`).
- **Architecture & technical spec (2 files):**
  - `docs/architecture/ARCHITECTURE.md` — updated baseline, retired `core/glossary_plugin/` & `core/story_glossary.py` rows, added `core/win_clipboard.py`, `core/ruler_tiers.py`, `core/win_chrome.py`, updated `ui/theme_utils.py`, `ui/widgets.py`, `ui/mixins/all_script_view.py`, and graduated `PA-04` rows.
  - `docs/specs/TECHNICAL_SPEC.md` — updated baseline, added `DEC-27` supersession callout, added Track 1, Track 4, and Track 5 (`WISH-09..11`) contract subsections.

### Quick Pre-Handover Checks Actually Run (Windows / Python 3.12)

- **BOM-safe compile (`utf-8-sig`, `-B -W error::SyntaxWarning`) on 6 modified `.py` files:** `COMPILE PASS: 6`
- **Byte-cap check:** `AGENTS.md` `5,125 <= 6,144` bytes; `PROJECT_STATE.md` `6,947 <= 15,360` bytes (`PASS`)
- **Static CI doc-governance lock sweep:** `ALL DOC LOCKS PASS`
- **Icon immutability & tracked bytecode:** `git diff --name-only HEAD -- assets/icons` empty; `git ls-files "*.pyc"` empty (`PASS`)
- **Active stale-banner sweep:** zero active `"1.4.15.38"` or `"v1.5.0 CANCELLED"` banners outside explicit historical/supersession rows.

### Test Focus & Unverified Items

- **Unverified (not executed during coding turn per hard-stop / handover):**
  - Full Step A BOM-safe compile across all tracked `.py` files (232 files)
  - Rule 22 lazy-import isolation (`import core` loads neither `tkinter` nor `UnityPy`)
  - 4-module single-source runtime version parity (`misora.__version__`, `misora._get_app_version()`, `core.mtl_engine.APP_VERSION`, `assets.splash._VERSION`, `ui.widgets.__version__` == `"1.5.0"`)
  - Exact 43 Hosted CI Step D headless suites (specifically verifying the 5 updated contract tests and all doc-governance locks)
  - 9 Live Windows Tk & hygiene suites (`test_v15_s01`, `test_v15_s05`, `test_v15_s08`, `test_v15_s11b`, `test_v15_s11d`, `test_v15_s11e`, `test_v15_track5_live_tk`, `test_phase4_import_export_preview`, `test_p3_s02_hygiene`)
  - N-4 AST symbol index regeneration and parity (`tools/generate_symbol_index.py` + `--check` after Commit 1 and after `--no-ff` merge)
  - Post-run `.pyc` delta check (`POST_PYC == PRE_PYC`; note 106 pre-existing gitignored local `.pyc` files exist at baseline)
  - Hosted GitHub Actions CI (`ci-headless.yml` on `ubuntu-latest` + `windows-latest`, `riri-ai-slices.yml`) on merged `main`
  - Annotated Git tag `v1.5.0` (strictly post-CI green, source-only)
- **Known pending manual gates (not closed by automated tests):** Native Windows 125% OS DPI checks (`Track 5`, `Track 4`, `Desktop Glossary v4`, `Issue #46`, `PA-05a`, `T-08b M-1/M-2`) and `SUB-02` live subtitle playback remain tracked honestly in `docs/project/MANUAL_QA.md`.

### Remaining Chores

1. Run preflight + full automated & Live Tk release verification gate above.
2. If all green: record actual Release Cut pass/skip/fail/error totals in `PROJECT_STATE.md`, `CHANGELOG.md`, and `docs/project/MILESTONES.md`.
3. Create branch `release/v1.5.0`, make Commit 1 (exact 18 release-cut files), regenerate N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md`, make Commit 2, verify `--check`.
4. Merge via **`git merge --no-ff release/v1.5.0`** (never squash-merge!), re-verify `--check`, push `main`, delete merged local branch `release/v1.5.0`, confirm clean status and `POST_PYC == PRE_PYC`.
5. Wait for Hosted CI (`ci-headless.yml` + `riri-ai-slices.yml`) green on `main`, then create and push annotated tag `v1.5.0` (source-only; no ZIP/EXE packaging per `T-14`).
6. Publish verification report to `ImaterialC/A` at `Misora/Reports/2026-12-25_V150_Release_Cut_Verification_Report.md`.

---

## Rollback

- Before Commit 1: `D:\Misora-Editor` sits cleanly on `main@df257c4b` with 18 uncommitted edits (nothing pushed).
- After merge before tagging: revert merge cleanly and regenerate N-4 symbol index so `main` stays green.
- After tagging `v1.5.0`: never force-push or overwrite the published tag; ship a `v1.5.1` fix instead.
