# Official Release Cut `v1.5.0` — Audited Implementation Plan

- **Target Repository:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`)
- **Verified Local Baseline:** `main@df257c4b5a0428217350f0a51ac72e7dee449239` (post-Track 5 merge; N-4 `CHECK PASS` @ `bfa156ff`, 80 indexed Python files; `__version__ = "1.4.15.38"`; 43 Hosted CI suites; 0 existing Git tags on local or `origin`)
- **Authorization Basis:** Project Lead (`ImaterialC` / `Cornelia`) directive (2026-12-25) recorded in `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`efd2e93a`)
- **Lead Draft Audited:** `ImaterialC/A` `Misora/Plans/2026-12-25_V150_Release_Cut_Draft_Plan.md` (`a2aeb0bc`)
- **CI Policy:** Preserve exact **43** Hosted CI Step D headless suites (`ubuntu-latest` + `windows-latest`, Python 3.12) and `permissions: contents: read`.

---

## Goal Description

Promote `ImaterialC/Misora-Editor` from internal stabilization version `1.4.15.38` to the official public **`v1.5.0`** desktop release after completing all five `v1.5.0` desktop editor tracks (`Tracks 1–5`, merged through `main@df257c4b`). Specifically, this release cut:

1. Promotes root `__init__.__version__` from `"1.4.15.38"` to `"1.5.0"` and verifies single-source version parity across all **four** runtime consumers (`misora.py`, `core/mtl_engine.py`, `assets/splash.py`, and `ui/widgets.py`).
2. Supersedes historical `DEC-01A` (`v1.5.0 CANCELLED / NOT RELEASED`) with new binding decision **`DEC-30`** authorizing the `v1.5.0` public desktop release, clarifying post-`v1.5.0` versioning policy, and setting **`v1.5.1` (Misora Auto Story CLI)** as the next queued target.
3. Reconciles the **5** Hosted CI contract tests that currently hardcode `'__version__ = "1.4.15.38"'` without violating `test_v15_s08_release_gate_stress.py`'s AST anti-hardcoding guard or any of the **43-suite** CI locks.
4. Synchronizes Track 5 documentation (`core/win_chrome.py`, `WISH-09`/`T-10`, `WISH-10`, `WISH-11`) and clears accumulated version/baseline staleness across all active release ledgers (`CHANGELOG.md`, `README.md`, `PROJECT_STATE.md`, `docs/project/*`, `docs/architecture/ARCHITECTURE.md`, `docs/specs/TECHNICAL_SPEC.md`) while keeping every CI doc-governance lock intact and leaving immutable archives untouched.
5. Enforces the strict **2-commit N-4 symbol-index sequence** and **regular (`--no-ff`) merge strategy**, runs all local headless + Live Tk release gates, waits for Hosted CI green on `main`, and optionally publishes the repository's first annotated Git tag `v1.5.0` (source-only; no automated ZIP/EXE binaries under `T-14`).

---

## Local Codebase Audit Findings & Critique of the Lead Draft

Auditing the Lead Draft (`a2aeb0bc`) directly against `D:\Misora-Editor@df257c4b` surfaced **9 concrete findings** that must be corrected or accounted for during execution:

| # | Area | Lead Draft Assumption | Verified Local Repo Reality (`main@df257c4b`) | Plan Adjustment |
|---|---|---|---|---|
| 1 | `AGENTS.md` | "Update `§8` current release authority from `1.4.15` / `1.4.15.38` to released `1.5.0`" | `AGENTS.md` (5,093 B / 56 lines) is the compact ENV-01 contract and has **no `§8`** and **no hardcoded version numbers**; it delegates release status to `PROJECT_STATE.md`. | **Critique:** Do not inject mutable version numbers or `v1.5.1` roadmap prose into `AGENTS.md`. Either leave it untouched or make a 1-sentence version-agnostic clarification pointing to `PROJECT_STATE.md` + `DECISIONS.md`. |
| 2 | `README.md` | Mentions verifying version references & preserving `test_v15_s11b` locks | Line 11 has a hardcoded `public%20version-1.4.15` shields.io badge; line 111 has a stale tree comment `Eight MisoraApp UI mixins` (actually **nine** since `BottomDockMixin` in PA-02a). | Update badge to `1.5.0`, fix `Nine MisoraApp UI mixins`, refresh v1.5.0 feature highlights, and preserve all 4 `test_v15_s11b` locks verbatim. |
| 3 | Runtime `__version__` loaders | Lists 3 runtime modules (`misora.py`, `core/mtl_engine.py`, `assets/splash.py`) | There is a **4th runtime loader**: `ui/widgets.py:_load_app_version()` -> `ui.widgets.__version__` (used in `NGUI Color & Gradient Picker (v{__version__})` at `ui/widgets.py:242`). `rg '1\.4\.\d+'` confirmed **zero** hardcoded `1.4.x` literals in any production `.py` file other than `__init__.py:2`. | Add `ui.widgets.__version__ == "1.5.0"` to the release-gate parity check. |
| 4 | CI doc-governance lock tests | Focuses on the 5 `__version__` string pins | **7** registered Hosted CI tests enforce verbatim substring locks inside `DECISIONS.md`, `FEATURES.md`, `MILESTONES.md`, `MANUAL_QA.md`, `ARCHITECTURE.md`, `TECHNICAL_SPEC.md`, `PROJECT_STATE.md`, and `README.md`. | Embed the full **CI Governance-Lock Preservation Matrix** below so doc edits cannot break CI. |
| 5 | Scope of doc staleness | Emphasizes Track 5 doc sync + release notes | Multiple active docs drifted well before Track 5: `PROJECT_STATE.md` still says `Track 3 working baseline main@5d6df2ad` and `PR #72 / 95d81e07 N-4 failure`; `TECHNICAL_SPEC.md` still says `Applies to: main@56816077` (PR #44) and omits Tracks 1, 4, 5; `ARCHITECTURE.md` omits `core/win_clipboard.py`, `core/ruler_tiers.py`, `core/win_chrome.py`, still labels PA-04 `EXPERIMENTAL`, and still lists retired `core/glossary_plugin/` & `core/story_glossary.py`; `MILESTONES.md` omits Tracks 1, 2, 5 and says Track 3 report pending; `ROADMAP.md` still says `PA-04 remains EXPERIMENTAL` and `Post-squash N-4 parity needs regeneration`; `FEATURES.md` still lists `T-10` (and `T-09`) active and calls `v1.5.0` "cancelled" in `T-14`; `BUGS.md` & `MANUAL_QA.md` have stale snapshots. | Expand doc sync to reconcile **all** active ledgers cleanly while keeping immutable historical snapshots (`docs/archive/**`, `ENV01_MIGRATION_MAP.md`, `PACKAGE_A_PROPOSAL.md`, `TIER2_BACKUP_CONTRACT.md`, `POST_T04_AUDIT.md`, `TEST_DEBT.md`) untouched. |
| 6 | N-4 merge trap | Notes 2-commit sequence (`Commit 1` -> `Commit 2` N-4) | `tools/generate_symbol_index.py` computes `Indexed Source Revision` via `git log -1 --format=%H HEAD -- __init__.py misora.py ...`. Because `__init__.py` is an indexed source file, **squash-merging on GitHub changes `__init__.py`'s commit SHA and immediately breaks N-4 `--check` on `main`** (the exact failure recorded at `95d81e07`). | Mandate a **regular merge commit (`--no-ff`)** matching Tracks 1–5 (`2cd6133`, `5d6df2a`, `417c40f`, `df257c4`), or explicitly budget a post-squash N-4 commit on `main` before tagging. |
| 7 | Local `.pyc` baseline | Expects `0` `.pyc` files | The local `D:\Misora-Editor` checkout currently has **106** pre-existing gitignored `.pyc` files (`__pycache__/`). `git ls-files '*.pyc'` is `0`, and fresh Hosted CI checkouts assert `0` total `.pyc`. | Locally assert `git ls-files '*.pyc'` == 0 AND `pre_pyc_count == post_pyc_count` (`0` new `.pyc` delta via `py -3.12 -B`); do not blindly delete user-local ignored caches or fail on pre-existing ignored `.pyc`. |
| 8 | Live Tk gate completeness | Lists 7 Live Tk suites + notes `test_phase4_import_export_preview` | `tests/test_p3_s02_hygiene.py` also verifies DeepL `User-Agent: Misora-Story-Editor/<__version__>` and single-source parity across `misora`, `core.mtl_engine`, and `assets.splash`. | Expand the Live Tk + hygiene release gate to **9 explicit suites** plus the 4-module runtime parity one-liner. |
| 9 | Git tags | Asks whether to create annotated tag `v1.5.0` | `git tag -l` and `git ls-remote --tags origin` are both **empty** (0 tags exist in repo history). | Use a **2-Phase Gate**: merge & verify Hosted CI green on `main` first, then push the repository's first annotated tag `v1.5.0` (and optional source-only GitHub Release). |

---

## User Review Required

> [!IMPORTANT]
> **Decision 1 — How should the 5 historical version-pin contract tests handle `__version__`?**
> Five Hosted CI tests (`test_pa02a`, `test_pa03`, `test_pa04`, `test_pa05b`, `test_mecab_ruby`) currently contain `self.assertIn('__version__ = "1.4.15.38"', ...)`. Those pins were added during `DEC-01A`'s stabilization freeze to catch accidental version bumps.
>
> - **Option A (Recommended — Dynamic Single-Source + Format Check):** Replace the 5 hardcoded `"1.4.15.38"` assertions with a stdlib-only AST/regex format check (`^\d+\.\d+\.\d+(?:\.\d+)?$`) + `core.mtl_engine.APP_VERSION` single-source parity check.
>   - *Pros:* Eliminates 5-file boilerplate churn across unrelated historical feature tests on every future release (`1.5.1`, `1.5.2`, `1.6.0`); matches the repo's own single-source philosophy (`test_v15_s08`, `test_p3_s02`, `test_phase4`).
>   - *Cons:* Does not fail CI if a future PR modifies `__init__.py` without authorization (relies on code review + `DEC-30` instead of a literal pin).
> - **Option B (Conservative — Update All 5 Literals to `"1.5.0"`):** Change `'__version__ = "1.4.15.38"'` -> `'__version__ = "1.5.0"'` in all 5 files.
>   - *Pros:* Minimal 1-line diff per file; keeps a strict CI tripwire against unintended `__init__.py` bumps during intermediate `v1.5.1` development.
>   - *Cons:* Requires touching 5 unrelated historical test files on every future release cut.
> - **Option C (Hybrid — 4 Dynamic + 1 Centralized Pin):** Convert 4 historical tests (`pa02a`, `pa03`, `pa05b`, `mecab_ruby`) to Option A dynamic parity, and keep **one** explicit literal pin (`'__version__ = "1.5.0"'`) in `test_pa04_headless_contract.py` (which already acts as the centralized 43-suite / governance lock test).
>   - *Pros:* Preserves the anti-drift tripwire in **one** predictable place while cutting future release-cut test churn by 80%.
>
> *Option A, B, and C are all 100% compatible with `test_v15_s08_release_gate_stress.py`'s AST scan (which only scans `misora.py`, `core/mtl_engine.py`, and `assets/splash.py`).*

> [!IMPORTANT]
> **Decision 2 — Post-`v1.5.0` Versioning Policy in `DEC-30` (Interaction with `DEC-16`)**
> During `1.4.15 -> 1.5.0`, internal engineering slices after `1.4.15.38` (PA-01..PA-05b, PRs #47–#74, Tracks 1–5) held `__version__` flat at `"1.4.15.38"` instead of incrementing the 4th segment per `DEC-16`. For `DEC-30`, please confirm which policy governs work between `v1.5.0` and `v1.5.1` (Misora Auto Story):
> - **Recommended (`Flat-Until-Cut`):** Keep `__version__ = "1.5.0"` flat across intermediate `v1.5.1` engineering PRs until the dedicated `v1.5.1` Release Cut PR promotes it to `"1.5.1"` (matching how PA-01..Track 5 worked cleanly without per-PR version churn, and aligning with `DEC-16`'s docs-only rule). Mark `DEC-16` as `HISTORICAL-REFERENCE` / optional only if a formal stabilization patch series is reopened.
> - **Alternative (`4-Segment Stabilization`):** Re-enable `DEC-16` 4th-segment increments (`1.5.0.1`, `1.5.0.2`, ...) for every code PR leading to `1.5.1` (note: incompatible with Option B/C literal `"1.5.0"` pins).

> [!IMPORTANT]
> **Decision 3 — Merge, Tagging, and GitHub Release Scope**
> - **Recommended (2-Phase Gate):**
>   1. Execute Release Cut on a dedicated branch (e.g., `release/v1.5.0`), run all local gates, open/merge via **regular merge commit (`--no-ff`)** to preserve N-4 `Indexed Source Revision`, and verify Hosted CI (`ubuntu-latest`, `windows-latest`, `riri-ai-slices`) is **100% GREEN** on `main`.
>   2. Once Hosted CI is green on `main`, create and push annotated Git tag **`v1.5.0`** (`git tag -a v1.5.0 <green-main-sha> -m "Misora: Story Editor v1.5.0"`), and optionally publish a **source-only** GitHub Release using the `CHANGELOG.md` `## [1.5.0]` notes (strictly keeping `T-14` automated ZIP/EXE packaging `DEFERRED`).
> - **Execution Authority Note:** Local workspace rule `.agents/rules/misora-reference-delivery.md` normally forbids `git commit`/`git push` inside `D:\Misora-Editor` during ad-hoc coding slices. Because N-4 (`tools/generate_symbol_index.py`) **hard-fails** on dirty indexed source files (`__init__.py`), the execution handoff must explicitly specify whether the **Chores / Release Agent** executes Commit 1 -> Commit 2 (N-4) -> `--no-ff` merge -> push -> post-CI tag (matching Tracks 1–5 closeouts), or whether the Coding Agent edits locally and hands off committing/N-4/merging to the Chores Agent.

> [!NOTE]
> **Decision 4 — `FEATURES.md` `T-09` Row Cleanup**
> `docs/project/FEATURES.md` already states under *Historical governance pointers* that `T-09` was reconciled in the PA-04 toolbar follow-up, yet still retains a stale `| **T-09** |` row in *Active proposals*. Verified via repo grep: no test asserts `T-09` in `FEATURES.md` (`test_pa04` only checks `T-09` in `MILESTONES.md`). **Recommendation:** Remove both `T-10` (shipped in Track 5) and the duplicate `T-09` row from *Active proposals* (keeping `T-09`'s historical governance pointer paragraph intact).

---

## CI Governance-Lock Preservation Matrix (Do Not Break)

Every doc edit in this release cut **must preserve** these exact tokens asserted by registered Hosted CI tests (and `test_v15_s11b`):

| File | Guarding Test(s) | Exact Required / Forbidden Tokens |
|---|---|---|
| `README.md` | `test_v15_s11b_scanner_save_preview` | **MUST contain:** `"Ctrl + S"`, `"Save Project"`, `"Ctrl + Shift + S"`. **MUST NOT contain:** `"Save As \| Save active story under a new filename"`. |
| `AGENTS.md` | `ci-headless.yml` Step B | File size `<= 6,144` bytes. |
| `PROJECT_STATE.md` | `ci-headless.yml` Step B, `test_pa05a` | File size `<= 15,360` bytes (`<= 15 * 1024`). |
| `docs/project/DECISIONS.md` | `test_pa05b`, `test_mecab_ruby` | **MUST contain:** `"DEC-25"`, `"DEC-26"`, `"not a security sandbox"` (case-insensitive), `"Tier-1"`, `"120 s"`, `"Commit zero MeCab binaries or dictionaries"`, ``"If `dic_dir` is empty, validation fails closed unless an adjacent"``, ``"canonical_mecab_identity` does not hash `mecabrc`"``. |
| `docs/project/FEATURES.md` | `test_pa03`, `test_pa05a`, `test_pa05b`, `test_mecab_ruby` | **MUST contain:** ``"`PA-05b` (offline translator plugins"``, `"authorized by \`PROJECT-LEAD-GO\`"`, `"7710610334"`, `"7712053472"`, `"7718916477"`, `"7725923694"`, `"PA-05a"`, `"PROJECT-LEAD-GO"`, `"7582739626"`, `"TIER2_BACKUP_CONTRACT.md"`, `"MeCab Render-Only Furigana & Dual-Backend Tokenizer"`, `"PA-05b2"`, `"PA-05c"`, `"PA-06"`, `"Q-18"`. **MUST NOT contain:** `"7556953059"`, `"Issue #35 comment 7526835784"`, `"Issue #31 comment 7471963528"`. |
| `docs/project/MILESTONES.md` | `test_pa02a`, `test_pa02b`, `test_pa03`, `test_pa04` | **MUST contain:** `"PA-02b"`, `"PA-03"`, `"PR #36"`, `"Issue #35"`, `"7539533133"`. **Line starting with `\| PA-04 \|` MUST contain:** `"PROJECT-LEAD-GO"`, `"Issue #38 comment 7556953059"`, `"T-09"`, `"PR #39"`, `"WISH-08"`, `"WISH-01"`, `"WISH-07"`. |
| `docs/project/MANUAL_QA.md` | `test_pa04` | **MUST contain:** `"PA-04 — Live Game Client: SIGNED OFF"`. |
| `docs/architecture/ARCHITECTURE.md` | `test_mecab_ruby` | **MUST contain:** `"core/mecab/"`, `"config.py"`, `"formatter.py"`, `"supervisor.py"`, `"python_backend.py"`, `"runtime.py"`, `"ui/ruby_layout.py"`, `"ui/ruby_view.py"`. |
| `docs/specs/TECHNICAL_SPEC.md` | `test_pa05a`, `test_pa05b`, `test_mecab_ruby` | **MUST contain:** `"TIER2_BACKUP_CONTRACT.md"`, `"DEC-25"`, `"DEC-26"`, `"not a security sandbox"` (case-insensitive), `"Tier-1"`, `"Exactly one \`tk.Tk()\` root"`, ``"canonical_mecab_identity` does not hash `mecabrc`"``. |
| `.github/workflows/ci-headless.yml` | `test_pa02a/02b/03/04/05a/05b`, `test_mecab_ruby` | **DO NOT MODIFY** — exact 43 suites, `permissions:\n  contents: read`, no `upload-artifact`. |
| `assets/icons/**` | `test_pa04` (`DEC-04`) | **DO NOT MODIFY** — `git diff --name-only HEAD -- assets/icons` must remain empty. |

---

## Proposed Changes

### Component 1 — Single-Source Version Authority

#### `[MODIFY]` `__init__.py`
Promote the sole production version literal from `"1.4.15.38"` to `"1.5.0"`:

```diff
 """Misora: Story Editor."""
-__version__ = "1.4.15.38"
+__version__ = "1.5.0"
```

All four runtime version consumers derive directly from root `__init__.py` with zero edits required:
- `misora.py:_get_app_version()` -> `misora.__version__` (used in `self.title(...)`, `_build_window_title()`, and About dialog)
- `core/mtl_engine.py:_get_app_version()` -> `core.mtl_engine.APP_VERSION` (used in DeepL `User-Agent: Misora-Story-Editor/1.5.0`)
- `assets/splash.py:_load_app_version()` -> `assets.splash._VERSION` (used on splash canvas)
- `ui/widgets.py:_load_app_version()` -> `ui.widgets.__version__` (used in `NGUI Color & Gradient Picker (v1.5.0)`)

---

### Component 2 — Version-Pin Contract Tests (5 Registered CI Suites)

Update the 5 Hosted CI tests that currently hardcode `'__version__ = "1.4.15.38"'`. Below are the exact diffs for **Option A (Recommended)** and **Option B (Conservative alternative)**; for **Option C (Hybrid)**, apply Option A to `pa02a`, `pa03`, `pa05b`, `mecab_ruby` and Option B to `pa04`.

#### `[MODIFY]` `tests/test_pa02a_headless_contract.py` (`L564-L568`)
- **Option A (Recommended):**
```diff
         root = Path(__file__).resolve().parent.parent
         version = (root / "__init__.py").read_text(encoding="utf-8")
-        self.assertIn('__version__ = "1.4.15.38"', version)
+        m = re.search(r'^__version__\s*=\s*"(\d+\.\d+\.\d+(?:\.\d+)?)"\s*$', version, re.M)
+        self.assertIsNotNone(m, "Root __init__.py must declare a valid single-source __version__")
+        import core.mtl_engine as mtl_engine
+        self.assertEqual(mtl_engine.APP_VERSION, m.group(1))
```
- **Option B (Conservative literal pin):**
```diff
-        self.assertIn('__version__ = "1.4.15.38"', version)
+        self.assertIn('__version__ = "1.5.0"', version)
```
*(Ensure `import re` is present at module scope if Option A is chosen.)*

#### `[MODIFY]` `tests/test_pa03_headless_contract.py` (`L394-L396`)
- **Option A:** Replace `self.assertIn('__version__ = "1.4.15.38"', _read("__init__.py"))` with single-source regex + `core.mtl_engine.APP_VERSION` parity check.
- **Option B:** Replace `"1.4.15.38"` with `"1.5.0"`.

#### `[MODIFY]` `tests/test_pa04_headless_contract.py` (`L546-L548`)
- **Option A:** Replace `self.assertIn('__version__ = "1.4.15.38"', _read("__init__.py"))` with single-source regex + `core.mtl_engine.APP_VERSION` parity check.
- **Option B / Option C:** Replace `"1.4.15.38"` with `"1.5.0"`.
- **Keep untouched:** `self.assertEqual(len(registered), 43)` (cross-checked by `test_mecab_ruby_headless_contract.py:1233`).

#### `[MODIFY]` `tests/test_pa05b_headless_contract.py` (`L760-L762`)
- **Option A:** Replace `self.assertIn('__version__ = "1.4.15.38"', self.read("__init__.py"))` with single-source regex + `core.mtl_engine.APP_VERSION` parity check.
- **Option B:** Replace `"1.4.15.38"` with `"1.5.0"`.

#### `[MODIFY]` `tests/test_mecab_ruby_headless_contract.py` (`L1222-L1224`)
- **Option A:** Replace `self.assertIn('__version__ = "1.4.15.38"', self.read("__init__.py"))` with single-source regex + `core.mtl_engine.APP_VERSION` parity check.
- **Option B:** Replace `"1.4.15.38"` with `"1.5.0"`.

---

### Component 3 — Governance & Release Authority

#### `[MODIFY]` `docs/project/DECISIONS.md`
1. Update `DEC-01A` lifecycle from `ACTIVE` to `SUPERSEDED` (preserving its historical wording verbatim and noting supersession by `DEC-30`). Keep `DEC-01`, `DEC-10`, and `DEC-11` intact as historical audit trail.
2. Add **`DEC-30`** (verified next sequential ID after `DEC-29`):
   ```markdown
   | DEC-30 | 2026-12-25 | `ACTIVE` | `v1.5.0` public release & post-release versioning | Supersedes `DEC-01A` under Project Lead release charter (`ImaterialC/A@efd2e93a`). Authorizes promotion of root `__init__.__version__` from internal `1.4.15.38` to public release **`1.5.0`** after completion and green verification of Desktop Tracks 1–5 (`main@df257c4b`). `1.5.0` becomes the latest public release baseline; **Misora Auto Story** (`story.bat` / headless Story CLI) enhancements target **`1.5.1`**. Intermediate engineering slices hold `__version__` flat at the released baseline until an explicit release-cut charter promotes the next version (docs-only commits never increment `__version__`). Feature Freeze remains active for parked `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, and deferred `T-14` automated ZIP/EXE packaging. |
   ```
   *(Adjust the post-release versioning sentence if Decision 2 selects 4-segment `DEC-16` increments instead of flat-until-cut.)*
3. Preserve all `DEC-25` and `DEC-26` verbatim lock strings.

#### `[MODIFY]` `AGENTS.md` (`L12-L19`, Minimal Optional Tweak — Version-Agnostic)
Keep `AGENTS.md` strictly version-agnostic and well under the 6,144-byte cap (currently 5,093 bytes). Only refine the one sentence in *Authority and freshness* so it remains accurate when public and code versions match:

```diff
-- Root `__init__.py` is the internal code-version authority. The public release version is separate; see `PROJECT_STATE.md`.
+- Root `__init__.py` is the single `__version__` authority. See `PROJECT_STATE.md` and `docs/project/DECISIONS.md` for release status and versioning policy.
```

---

### Component 4 — User-Facing & Startup Dashboards

#### `[MODIFY]` `README.md`
1. Line 11 badge: update `public%20version-1.4.15` -> `public%20version-1.5.0` (`alt="Public version 1.5.0"`).
2. Line 111 tree comment: update `# Eight MisoraApp UI mixins` -> `# Nine MisoraApp UI mixins`.
3. Concisely update *Key features* to reflect shipped `v1.5.0` capabilities (first-run setup wizard & `.unity3d` cross-import, graduated continuation boxes & multi-tier ruler / Smart Auto Word Wrap, All Script Excel-style multi-box selection, Windows DWM dark title bar & themed scrollbars, `LipSyncOthers` & movie subtitle workspaces, render-only MeCab furigana, native Glossary v4, and offline translator plugins).
4. **Preserve `test_v15_s11b` locks verbatim:** keep `"Ctrl + S"`, `"Save Project"`, `"Ctrl + Shift + S"`, and never reintroduce `"Save As | Save active story under a new filename"`.

#### `[MODIFY]` `PROJECT_STATE.md`
Keep compact (target `~7–8 KiB`, strictly `<= 15,360` bytes):
1. Update **Snapshot** header to `2026-12-25 · v1.5.0 Release Cut (based on main@df257c4b5a0428217350f0a51ac72e7dee449239) · public release 1.5.0`.
2. Update **Version authority** line to state: `root __init__.py (1.5.0). Latest public release is 1.5.0 (DEC-30, superseding DEC-01A). Next planned target: v1.5.1 (Misora Auto Story CLI).`
3. Reconcile *Current architecture* bullets to include **Track 1** (`BUG-NEW-01..04`: calibrated 54d width, cross-box Undo/Redo, EOF clamp, eager Win32 `CF_UNICODETEXT` clipboard) and **Track 5** (`WISH-09..11`: All Script Excel range selection & 4-state palette, Windows DWM dark title bar + flat `ttk.Scrollbar`, right-aligned window title version), and remove Track 3's stale `"Internal code version remains 1.4.15.38; this engineering milestone does not authorize a public release."` clause.
4. Update *Latest verification snapshot* from stale PR #72 / `95d81e07` N-4 failure to the verified Track 5 + `v1.5.0` Release Cut headless (43 suites) + Live Tk (9 suites) + N-4 `CHECK PASS` evidence (recorded honestly during execution).
5. Update *Active work state*: remove the contradictory `"PA-05c also depends on live PA-04 client verification"` (since PA-04 is graduated; `PA-05c` remains parked/frozen pending separate Project Lead GO), keep `T-08b` (`ACTIVE`) and `T-16` (`ACTIVE — REPRO NEEDED`), and note `v1.5.1` (Misora Auto Story) as the next queued roadmap target.

#### `[MODIFY]` `CHANGELOG.md` (`L1-L25`)
1. Update the top Release Authority banner from `DEC-01A` hold to **`DEC-30`** (`1.5.0` is the latest public release; historical `1.4.15.1..1.4.15.38` entries remain intact below as internal stabilization history).
2. Replace the stale `## [Unreleased]` TD-04 stub with a clean empty `## [Unreleased]` (noting `v1.5.1` Misora Auto Story queued) followed by a comprehensive **`## [1.5.0] — 2026-12-25`** public release section organized cleanly by *Added / Changed / Fixed / Security & Containment / Verification* covering everything shipped since `v1.4.15`:
   - `STAB-W0..W2`, `DEF-10` modularization (`MOD-01..MOD-13`), `BUGFIX-W1A..W3B`, and `TD-04` Hosted CI (43 suites + N-4 AST symbol index)
   - Package A UI/UX (`PA-01`, `PA-02a`, `PA-02b`, `PA-03`, graduated `PA-04`, `PA-05a`, `PA-05b`) & Issue #46 (`DEC-26` render-only MeCab furigana)
   - `MTL-RUNTIME-01` & `MTL-UX-01` (`DEC-28`)
   - `LIPSYNC-01/02` (`Elements.LipSyncOthersData`) & `SUB-01/02` (`Elements.SubtitleData` dedicated workspace & codecs)
   - Native Glossary v4 (`GLOSS-V4-01`, `GLOSS-V4-ADV`, `GLOSS-V4-DESKTOP`, retiring v3 and `core/story_batch/`) & Story CLI v4 (`story.bat`, PRs #58–#72)
   - `v1.5.0` Desktop Tracks 1–5 (`BUG-NEW-01..04`, `WISH-01..11`, reconciling `T-06`, `T-09`, `T-10`, `T-20`, `T-21`, and `T-05` GUI/RedirectedResources slices)
3. **Never alter** historical `## [1.4.15.38]` and earlier sections below line 16.

---

### Component 5 — Project Ledgers

#### `[MODIFY]` `docs/project/MILESTONES.md`
1. Update `Current baseline` header to `v1.5.0` (`main@df257c4b` / Release Cut).
2. In the `| PA-04 |` row: replace `Track 2 verification pending` with the Track 2 merge commit `5d6df2ad` while **preserving all 7 lock tokens** (`PROJECT-LEAD-GO`, `Issue #38 comment 7556953059`, `T-09`, `PR #39`, `WISH-08`, `WISH-01`, `WISH-07`).
3. Update *Version map*:
   - Latest public release: **`1.5.0`** (`DEC-30`, superseding `DEC-01A`; prior public release `1.4.15`).
   - Retain historical internal stabilization map (`1.4.15.1..1.4.15.38`).
   - Remove the active `"v1.5.0: CANCELLED / NOT RELEASED / promotion not authorized"` bullet (note `DEC-01A` as superseded by `DEC-30`).
4. In *Post-PR #47 milestones*:
   - Add missing rows for **v1.5.0 Track 1** (`main@66a91bfd`, linking `Misora/Reports/2026-12-25_V150_Track1_Full43_CI_Check.md`), **v1.5.0 Track 2** (`main@5d6df2ad`, linking `Misora/Reports/2026-12-25_V150_Track2_Verification_Report.md`), **v1.5.0 Track 5** (`main@df257c4b`, linking `Misora/Reports/2026-12-25_V150_Track5_Verification_Report.md`), and **v1.5.0 Public Release Cut** (`DEC-30`, `__version__ = "1.5.0"`).
   - Update **v1.5.0 Track 3** (`main@417c40f0`) from `"Verification report pending"` to link `Misora/Reports/2026-12-25_V150_Track3_Verification_Report.md` and remove `"Internal version remains 1.4.15.38; no public release is implied."`.
   - Update **v1.5.0 Track 4** (`main@40033c80`) to link `Misora/Reports/2026-12-25_V150_Track4_Verification_Retry_Report.md`.
5. Replace *Post-PR #72 hosted verification* with a concise *`v1.5.0` Release Cut verification snapshot* (retaining PR #72 as one historical note if desired, without leaving stale "N-4 regeneration needed" active text).
6. Preserve all `PA-02b`, `PA-03`, `PR #36`, `Issue #35`, `7539533133` locks.

#### `[MODIFY]` `docs/project/ROADMAP.md`
1. Update `Snapshot` header to `v1.5.0` (`2026-12-25`).
2. Update *Current gate*:
   - Record `v1.5.0` Desktop release completion (Tracks 1–5 merged through `df257c4b`, promoted under `DEC-30`).
   - Set **`v1.5.1` (Misora Auto Story CLI)** as the next queued roadmap target (reaffirming that roadmap presence is not implementation authorization).
   - Remove stale `"PA-04 remains EXPERIMENTAL"` and `"PA-05c also requires live PA-04 verification"` text; keep Feature Freeze active for `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, and `PERF-01`/`T-12`.
3. Update *Watch items*: remove the resolved `"Post-squash N-4 parity at the pinned baseline needs separately authorized index regeneration"` watch item (resolved through Tracks 1–5 and Release Cut N-4 parity).

#### `[MODIFY]` `docs/project/FEATURES.md`
1. Update `Snapshot` header to `v1.5.0` (`2026-12-25`).
2. Under *Historical governance pointers*, add a concise bullet noting **`T-10` (All Script selected-box card highlighting)** was reconciled in `v1.5.0` Track 5 (`main@df257c4b`, `WISH-09`), and remove the **`T-10`** row (and duplicate reconciled **`T-09`** row per Decision 4) from *Active proposals*.
3. Update **`T-14`** wording from `"The cancelled v1.5.0 campaign does not authorize this..."` to `"The v1.5.0 desktop release cut does not authorize automated ZIP/EXE packaging; reconsider only with a new release/build/signing/licensing/AV/reproducibility/rollback charter."` (keeping `T-14` `PROPOSAL · DEFERRED`).
4. **Preserve every single CI lock token** listed in the Preservation Matrix above (`PA-05a`, `PA-05b`, `7582739626`, `7710610334`, `7712053472`, `7718916477`, `7725923694`, `TIER2_BACKUP_CONTRACT.md`, `MeCab Render-Only Furigana & Dual-Backend Tokenizer`, `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, and never introduce `7556953059` or the two forbidden Issue #31/#35 comments).

#### `[MODIFY]` `docs/project/MANUAL_QA.md` & `docs/project/BUGS.md`
- `MANUAL_QA.md`: Update `Snapshot` header to `v1.5.0` (`2026-12-25`); keep all pending native 125% OS DPI and `SUB-02` live-client gates honestly listed; optionally add a concise `Track 5` visual sign-off note (Windows 10/11 DWM dark title bar + flat `TScrollbar` + 4-state All Script card palette at native 125% DPI). **Preserve `"PA-04 — Live Game Client: SIGNED OFF"` verbatim.**
- `BUGS.md`: Update `Snapshot` header to `v1.5.0` (`2026-12-25`). Keep `T-08b` (`ACTIVE`) and `T-16` (`ACTIVE — REPRO NEEDED`) untouched.

---

### Component 6 — Architecture & Technical Spec Sync

#### `[MODIFY]` `docs/architecture/ARCHITECTURE.md`
1. Update `Baseline` header to `v1.5.0` (`main@df257c4b` / Release Cut).
2. Add missing Track 1 / Track 2 / Track 5 module ownership rows:
   - `core/win_clipboard.py` — Pure-stdlib eager Win32 `CF_UNICODETEXT` clipboard (`BUG-NEW-04`) enabling cross-instance `Copy Box -> Paste Box`.
   - `core/ruler_tiers.py` — Pure-stdlib empirical 5-tier ruler & wrap thresholds (`WISH-01`, `DEC-08`).
   - `core/win_chrome.py` — Pure-stdlib Windows DWM dark title bar (`DwmSetWindowAttribute` 20 fallback 19 + `SWP_FRAMECHANGED`, skipping `overrideredirect` popups, non-Windows no-op; `WISH-10`).
3. Update `ui/theme_utils.py`, `ui/mixins/all_script_view.py`, and shared UI scrollbar notes:
   - Document `ui/theme_utils.py:get_all_script_card_palette()` (4 WCAG-verified All Script card states) and `blend_hex_color()`.
   - Document `AllScriptViewMixin` Excel-like `Shift+Up/Down` & `Shift+Click` range selection (including Box 0 `-1`, disjoint base selection preservation, `<Escape>` clear, virtualized pool focus continuity without rebuilding cards, preserving the 55-callable `test_mod_10` lock).
   - Note that all 19 classic `tk.Scrollbar` instances across 8 UI modules were migrated to themed `clam` `ttk.Scrollbar` (`TScrollbar`).
4. Remove stale `EXPERIMENTAL` qualifiers from graduated `PA-04` rows (`core/continuation_box.py`, `ui/dialogs/continuation_warning.py`, and summary sentence at line 91).
5. Mark the `core/glossary_plugin/` and `core/story_glossary.py` table rows clearly as **retired / superseded by `core/glossary_v4/`** (verified `git ls-files` empty on `main@df257c4b`), while preserving all `core/mecab/` and `ui/ruby_*` CI lock tokens.

#### `[MODIFY]` `docs/specs/TECHNICAL_SPEC.md`
1. Update `Applies to` header to `v1.5.0` (`main@df257c4b` / Release Cut).
2. Add concise normative contract subsections for the undocumented `v1.5.0` tracks:
   - **Track 1 editor ergonomics (`BUG-NEW-01..04`):** Active-font `54d` calibration across ruler/overflow/All Script/Preview/Word Wrap; per-file cross-box Undo/Redo (`MAX_HISTORY = 200`) with automatic box jump/focus and navigation flush; EOF sentinel newline clamping on Select All / Copy / Cut; eager Win32 `CF_UNICODETEXT` clipboard (`core/win_clipboard.py`) and Meta-only CSIF paste routing.
   - **Track 4 setup, navigation, and `.unity3d` cross-import (`WISH-04..06`):** `core/setup_wizard.py` + `FirstRunSetupWizard` (`allow_first_run_wizard=False` default, `--no-wizard`, `story_workflow.cdn_root` unification); `Opened Files` keyboard navigation (`<Up>`, `<Down>`, `<Home>`, `<End>`, `<Return>`, `<KP_Enter>`); lossless `core/bundle_import.py` extraction with `dispose_unity_env` in `finally:`, `DragQueryPoint`/`ClientToScreen` drop disambiguation (`Replace`/`Open`/`Cancel`), lock-skipping, `XU003` guard, and 1-step Undo.
   - **Track 5 All Script selection, dark chrome, and title bar (`WISH-09..11`):**
     - `WISH-09` (`T-10`): Excel-like `Shift+Up/Down` and `Shift+Click` range selection (including Box 0 `-1`, disjoint base selection preservation, `<Escape>` clear, pool focus continuity) and 4-state card palette (`Normal`, `Active Pointer`, `Selected`, `Active Pointer + Selected`) via `ui/theme_utils.py:get_all_script_card_palette()`.
     - `WISH-10`: `core/win_chrome.py` (`DwmSetWindowAttribute` 20 fallback 19 + `SWP_FRAMECHANGED`, skipping `overrideredirect` popups, non-Windows no-op) on root & `Toplevel` startup/map/live theme switch; themed `clam` `ttk.Scrollbar` (`TScrollbar`) replacing all 19 classic `tk.Scrollbar` instances.
     - `WISH-11`: Right-aligned version in window title bar (`Misora: Story Editor v<version>` / `<*>filename — Episode Title — Misora: Story Editor v<version>`, preserving Q-12 65-char truncation).
3. Add a 1-line supersession callout at the top of `## Canonical Glossary v3 (DEC-27)` noting it is historical provenance superseded by `### Desktop Glossary v4` below (without deleting provenance or breaking any `DEC-25`/`DEC-26`/`TIER2_BACKUP_CONTRACT.md` lock tokens).

#### Untouched Immutable Historical Files (Explicit Non-Goals)
Do **not** modify: `docs/archive/**`, `docs/ai/ENV01_MIGRATION_MAP.md`, `docs/specs/PACKAGE_A_PROPOSAL.md`, `docs/specs/TIER2_BACKUP_CONTRACT.md`, `docs/research/POST_T04_AUDIT.md`, `docs/project/TEST_DEBT.md`, `.github/workflows/ci-headless.yml`, `assets/icons/**`.

---

### Component 7 — Strict 2-Commit N-4 Symbol Index & Merge Workflow

Because `__init__.py` is in `INDEXED_PATHSPECS` of `tools/generate_symbol_index.py`, modifying `__init__.py` changes its SHA-256 fingerprint and `Indexed Source Revision`. Execution **must** follow this exact commit/merge topology:

```mermaid
flowchart LR
    C1["Commit 1 (release/v1.5.0): __init__.py + 5 tests + release docs"] --> C2["Commit 2 (release/v1.5.0): Regenerate N-4 MISORA_SYMBOL_INDEX.md"]
    C2 --> LocalGate["Local Gate: Step A/B/C/D (43 suites) + 9 Live Tk suites"]
    LocalGate --> Merge["Merge to main (--no-ff regular merge commit)"]
    Merge --> HostedCI["Hosted CI Green: ubuntu-latest + windows-latest + riri-ai-slices"]
    HostedCI --> Tag["Phase 2 (Optional): git tag -a v1.5.0 + source-only Release"]
```

> [!CAUTION]
> **Never Squash-Merge the Release Cut PR.** `tools/generate_symbol_index.py` computes `Indexed Source Revision` from `git log -1 --format=%H HEAD -- __init__.py ...`. Squash-merging rewrites `__init__.py`'s commit SHA and immediately fails Step C (`N-4`) on `main` (which is strict on `push`). Use a **regular merge commit (`--no-ff`)** so `Indexed Source Revision` continues resolving to Commit 1!

---

## Verification Plan

### Automated Tests & Release Gates (Run with `py -3.12 -B -W error::SyntaxWarning` and `PYTHONDONTWRITEBYTECODE=1`)

1. **Pre-run Bytecode Baseline & Rule 22 Lazy-Import Isolation:**
   ```powershell
   $env:PYTHONDONTWRITEBYTECODE = "1"
   py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; print('PRE_PYC:', len(list(Path('.').rglob('*.pyc'))))"
   py -3.12 -B -W error::SyntaxWarning -c "import sys, core; assert 'tkinter' not in sys.modules and 'UnityPy' not in sys.modules; print('RULE22 PASS')"
   ```

2. **Step A — BOM-Safe In-Memory Compile (`utf-8-sig`) Across All Tracked `.py` Files:**
   Run the exact Step A script from `.github/workflows/ci-headless.yml` (verifies all 232 tracked Python files compile cleanly with zero `SyntaxWarning`).

3. **4-Module Single-Source Runtime Version Parity Check:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "import misora, core.mtl_engine as mtl, assets.splash as sp, ui.widgets as w; vals = {'misora': misora.__version__, 'get': misora._get_app_version(), 'mtl': mtl.APP_VERSION, 'splash': sp._VERSION, 'widgets': w.__version__}; assert all(v == '1.5.0' for v in vals.values()), vals; print('VERSION PARITY PASS:', vals)"
   ```

4. **Step B — Governance Caps, Icon Immutability, & Stale-Banner Sweep:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; a = Path('AGENTS.md').stat().st_size; p = Path('PROJECT_STATE.md').stat().st_size; assert a <= 6144 and p <= 15360, (a, p); print(f'CAPS PASS: AGENTS={a}<=6144, PROJECT_STATE={p}<=15360')"
   git ls-files "*.pyc"
   git diff --name-only HEAD -- assets/icons
   ```
   Also run `rg` over active docs (`README.md`, `AGENTS.md`, `PROJECT_STATE.md`, `docs/project/`, `docs/architecture/ARCHITECTURE.md`, `docs/specs/TECHNICAL_SPEC.md`, and top 30 lines of `CHANGELOG.md`) to confirm zero active `"1.4.15.38"` or `"v1.5.0 CANCELLED"` banners remain outside explicitly historical rows (`DEC-01A` `SUPERSEDED`, `MILESTONES.md` `1.4.15.1..38` history).

5. **Step C — N-4 Symbol Index Regeneration & Parity (Strictly After Commit 1):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
   ```
   Commit `docs/architecture/MISORA_SYMBOL_INDEX.md` as Commit 2, then re-run `--check` after `--no-ff` merge to `main`.

6. **Step D — Exact 43 Registered Hosted CI Headless Suites:**
   ```powershell
   $workflow = Get-Content .github/workflows/ci-headless.yml -Raw
   $suites = [regex]::Matches(($workflow -split 'Step D — verified headless unittest suites')[1], '(?m)^\s+(tests\.test_\w+)\s*\\?\s*$') | ForEach-Object { $_.Groups[1].Value }
   if ($suites.Count -ne 43) { throw "Expected 43 suites, got $($suites.Count)" }
   py -3.12 -B -W error::SyntaxWarning -m unittest -v @suites
   ```
   Expected: **0 FAIL / 0 ERROR** across all 43 suites (2 platform-only skips expected on Windows).

7. **Live Windows Tk & Version-Hygiene Release Gate (9 Suites):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v `
     tests.test_v15_s01_stability_remediation `
     tests.test_v15_s05_speaker_console_about `
     tests.test_v15_s08_release_gate_stress `
     tests.test_v15_s11b_scanner_save_preview `
     tests.test_v15_s11d_import_ux_productivity `
     tests.test_v15_s11e_polish_splash_menu_tooltips `
     tests.test_v15_track5_live_tk `
     tests.test_phase4_import_export_preview `
     tests.test_p3_s02_hygiene
   ```
   Expected: **0 FAIL / 0 ERROR** across all 9 suites.

8. **Post-Run Bytecode Delta Check:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; print('POST_PYC:', len(list(Path('.').rglob('*.pyc'))))"
   ```
   Expected: `POST_PYC == PRE_PYC` (`0` newly generated `.pyc` files) and `git status -sb` clean.

9. **Post-Merge Hosted CI & Tag Verification:**
   - Verify GitHub Actions `ci-headless.yml` (`ubuntu-latest` + `windows-latest`, Python 3.12) and `riri-ai-slices.yml` are **100% GREEN** on the merged `main` commit.
   - If Phase 2 tagging is authorized, verify `git show v1.5.0 --stat` points strictly to the green `main` merge commit.

### Manual Verification (Windows 11 Smoke Check)

1. Launch via `misora.bat` (`pyw -3.12`) and verify:
   - Splash screen displays **`v1.5.0`** alongside `PriconneRe:TL` and `Cornelia`.
   - Main window title displays **`Misora: Story Editor v1.5.0`** (and `<*>filename — Episode Title — Misora: Story Editor v1.5.0` when a story is open).
   - `Help -> About` displays **`v1.5.0`**.
   - `NGUI Color & Gradient Picker` window title displays **`(v1.5.0)`**.
2. Honest boundary disclosure: Unclosed native Windows 125% OS DPI visual checks (`Track 4`, `Desktop Glossary v4`, `Issue #46`, `PA-05a`, `T-08b M-1/M-2`) and `SUB-02` live-client playback remain accurately tracked in `docs/project/MANUAL_QA.md` and are **not** falsely claimed as signed off by this release cut.

### Rollback Plan

- **Pre-merge (on `release/v1.5.0`):** Abandon branch or revert individual commits; `main` remains untouched at `df257c4b`.
- **Post-merge (on `main` before tagging):** Create a clean revert commit restoring `__init__.py` (`1.4.15.38`), the 5 test files, and docs, followed by N-4 symbol-index regeneration (`tools/generate_symbol_index.py`) so `main` CI stays green.
- **Post-tag:** Never force-push or delete/re-push a published public tag `v1.5.0`; supersede via `v1.5.1` hotfix if a post-tag defect is discovered.
