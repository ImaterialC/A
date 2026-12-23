# GLOSS-V4-ADV Verification Report · 2026-12-23 (PASSED)

- **Status:** **PASSED — COMMITTED & PUSHED** (after Smart Agent fixed `cmd_id == 11` choices and `cmd_id == 100` location banners in `core/story_packet.py`).
- **Worktree & Branch:** `D:\Misora-Editor-gloss-v4-adv` on `feat/gloss-v4-adv-cutover` (base `origin/main@0078ac411fe06471508a7e495e1b61479e3f4d5a`; no PR opened, no merge to `main`, `D:\Misora-Editor` untouched).
- **Commits (pushed to `origin/feat/gloss-v4-adv-cutover`):**
  - **Commit 1:** `438790a` — `feat(GLOSS-V4-ADV): cut over ADV Story CLI to native Glossary v4 & retire core/story_batch` (`23 files changed, 1387 insertions(+), 5544 deletions(-)`)
  - **Commit 2 (HEAD):** `bd9856d` — `docs: regenerate N-4 symbol index for GLOSS-V4-ADV` (`1 file changed, 95 insertions(+), 77 deletions(-)`)
- **Environment:** `Python 3.12.10` (`py -3.12 -B -W error::SyntaxWarning`, `PYTHONUTF8=1`), Windows.
- **Read-only pilot inputs (copied to disposable temp dir; originals untouched):**
  - CDN ADV bundles: `D:\CDN\a\storydata\assetbundle\{1001006,2001001,1125001}.unity3d`
  - Glossary v4: `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (zero diff vs `b3b12ded`)
  - Master DB: `D:\A\Glossary\master_cdb_derived.db` (`sha256=5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`)

## 1. Disposable Real-Story Pilot (PASSED)

### Direct Extraction Checks
- **`1001006`** (`sha256=6226ae95ef92bdf81ff4f75b40737bd6e19cc9b67304549f62515d06bf9f8de5`): extracted **all 5** `cmd_id == 11` choices while preserving numeric `args[1]` branch IDs:
  - `239`: `('手のひらに人と書いてそれを飲む。', '1')`
  - `240`: `('自分を縛って、動けなくする……？', '2')`
  - `326`: `('調子がいいなら無理に休まないほうが。', '4')`
  - `402`: `('一緒に助けよう。', '5')`
  - `546`: `('終わったらすぐ駆けつける。', '6')`
- **`2001001`** (`sha256=862e50a8cddc715f1b085aa051ba3ac289d2cec13a03d864eba3f6d44f65cc2e`): extracted `cmd_id == 100` location banner `[(9, 'location', 'ランドソル')]`.
- **`1125001`** (`sha256=113ad97b5fe1fbef589dc139d3c02aca6fd90ef303b05f355e754071332ed2fc`): bare Rin lines (`107`) remained unvoiced with `{'review_reason': 'Unconfirmed speaker'}`; confirmed `--attribution` on `25.0` (`unit=112501`, `owner=1191`) produced `attributed voiced=1, unvoiced=221`.

### Full CLI Lifecycle (`new` -> `send` with DB -> delete DB -> `apply` -> reopen -> `undo`)
- `new --via agent --ids 1001006,2001001,1125001 --master-db ... --attribution ...`: `rc=0` (`run_id=20261224-f230340512`).
- Deleted `master_cdb_derived.db` before `apply`: `apply rc=0` (`{'installed': 3}`).
- Reopen parity & mask leak checks (all passed, **zero** leaked `[[G_...]]` masks, choice branch IDs preserved):
  - `1001006`: `out_sha=8da84ced8a39acf8bca2cc3ed5fcec1222dcb059b3dac571fd07ad9d6a892c2e` (`records=587, boxes=41`)
  - `2001001`: `out_sha=153ff3aea79c654535cb4401584f3fd0669d3825b6a1ce859a61bbde6ed218f4` (`records=859, boxes=53`)
  - `1125001`: `out_sha=cc990db2a2863219164aba1f6fe93e756ac66ece49a534c78b36c9dbf4cde78e` (`records=1268, boxes=67`)
- `undo #1`: `rc=0` (`0` outputs remaining); `undo #2` (repeated/missing): `rc=0`.
- Explicit `--no-db` mode: `rc=0`.

## 2. Test, CI & Doc Migration (Commit 1 `438790a`)

- Deleted `tests/test_story_batch_headless_contract.py` and removed `tests.test_story_batch_headless_contract` from `.github/workflows/ci-headless.yml` (`43 -> 42` suites).
- Synced all 4 CI suite-count pins (`43 -> 42`):
  - `tests/test_pa04_headless_contract.py`
  - `tests/test_pa05b_headless_contract.py`
  - `tests/test_mecab_ruby_headless_contract.py` (including `len(registered), 42`)
  - `tests/test_glossary_v3_headless_contract.py` (removed `tests.test_story_batch_headless_contract` assertion)
- Rewrote `tests/test_story_workflow_headless_contract.py` (pure stdlib, 8 tests, zero local paths): `story_files` / `story_bundle` safety negatives, `cmd_id == 11` choices & `cmd_id == 100` location banners, legacy `cmd_id == 91` ignored, bounded/duplicate-safe JSON, ruby & cross-segment mask ownership checks, agent/ZIP/bare-git web validation, offline apply after DB removal, explicit `--no-db`, changed glossary rejection, legacy pre-v4 job isolation, and receipt-only undo (repeated & edited output blocked).
- Canonical docs updated: `docs/project/DECISIONS.md` (`DEC-29` marked `SUPERSEDED`) and `docs/architecture/ARCHITECTURE.md` (retired `core/story_batch/`, documented `core/story_bundle.py`, `core/story_files.py`, and Glossary v4 ADV CLI).
- Untouched boundaries preserved: `misora.py`, `ui/`, `core/story_ast.py`, `core/glossary_plugin/` (`85` exports), `core/story_glossary.py`, `__version__ = "1.4.15.38"`.

## 3. Final Verification Gates on Exact HEAD `bd9856d`

| Gate | Result |
|---|---|
| `tools/generate_symbol_index.py` + `--check` | **PASS** (`CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`) |
| Exact 42-suite headless CI (`.github/workflows/ci-headless.yml`) | **PASS** — `Ran 459 tests in 19.914s`, `OK (skipped=2)`, `0` failures, `0` errors |
| Remaining `core.story_batch` imports | **PASS** (`0` hits) |
| BOM-safe in-memory compile (`231` tracked `.py`) | **PASS** |
| Rule 22 (`import core` loads neither `UnityPy` nor `tkinter`) | **PASS** |
| `core.glossary_plugin.__all__` exports & version | **PASS** (`85`, `1.4.15.38`) |
| Hardcoded machine paths in `24` branch-changed files | **PASS** (`0` hits) |
| Recursive `.pyc` count | **PASS** (`0`) |
| `git status --short` | **PASS** (clean) |

## Prior Blocker Resolution

The previous stop (`ImaterialC/A@6b95d7a`, real-CDN `cmd_id == 91` vs `cmd_id == 11` mismatch) is resolved and verified end-to-end on real CDN story bundles.
