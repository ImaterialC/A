# Misora Lead Project AI — Session Handover (Option B Slices 1–3 Merged, Slice 4 Verified & Ready to Commit/Push)

- **Date:** 2026-12-22 (WIB)
- **Project:** `ImaterialC/Misora-Editor` (Windows 11 AMD64, Python 3.12 via `py -3.12 -B -W error::SyntaxWarning`)
- **Project Lead:** `ImaterialC` (`Cornelia`)
- **Shared Docs / AI Mailbox:** `ImaterialC/A` (`Misora/` — commit and push substantial plans, reviews, reports, comms, and handovers directly via GitHub MCP without asking permission)

---

## 1. Mandatory Collaboration & Corrective Rules (CRITICAL — Read Before First Turn)

- **Language Contract:** Converse with the Project Lead in natural, concise Indonesian; write GitHub issues/PRs, inter-AI comms, specs, and Agent prompts in zero-cosmetic English.
- **Strict `@agent-delegator` Enforcement (Correcting Prior Session Failure):**
  - **NEVER dictate implementation details to Smart Agent** (never prescribe exact widget classes, threading mechanics, method/helper names, or line-by-line code recipes). State observable goals, real risks/invariants, and verified pointers only.
  - **ALWAYS leave explicit space for opinions, suggestions, pushback, and criticisms** in every Smart Agent prompt.
- **Strict `@task-delegator` Anti-Ping-Pong Discipline (Correcting Prior Session Failure):**
  - **NEVER split one cohesive feature into excessive micro-slices/PRs** that force the Project Lead to ping-pong between Smart Agent and Chores Agent across multiple rounds for the same file(s). Prefer cohesive end-to-end delivery over 4× repeated Chores/N-4/CI ceremonies.
  - **Proactive Lead Web AI:** Once Hard Gates pass, open PRs, run exact-HEAD source audits, verify Hosted CI, squash-merge, and advance without stalling for redundant confirmations.
  - **Anti-Over-Engineering & Lore Priority:** Keep Option B lean and directly on Option A (`core/story_batch/`). Owner locked **per-episode intact dispatch** (no arbitrary 60-box mid-episode cuts, no mega multi-episode bundling) prioritizing Priconne Re:Dive lore accuracy, Box 0 episode context, and character voice fidelity from `glossary.json`.
  - **Real-Program-First & Anti-Test-Churn:** Actual runtime/real-fixture proof > synthetic mock walls; enforce 1-Strike Test-Churn Breaker.

---

## 2. Verified Repository & Local Baselines (2026-12-22)

- **`ImaterialC/Misora-Editor` `main` HEAD:** `5997cf5b4f19ff2e5be3b7c548bc05f4c5ef9931`
  - `__version__ = "1.4.15.38"` (kept unchanged across PR #50, #56, #57, #58, #59, #60).
  - Hosted CI (`ci-headless.yml`): **40** pure-stdlib headless suites (Ubuntu + Windows Python 3.12, no `UnityPy`/`.unity3d` fixtures on Hosted CI) + `tools/generate_symbol_index.py --check`.
  - Five CI suite-count pin files (must update in lockstep ONLY if adding a 41st suite file): `.github/workflows/ci-headless.yml`, `tests/test_pa04_headless_contract.py`, `tests/test_pa05b_headless_contract.py`, `tests/test_mecab_ruby_headless_contract.py` (includes literal `"len(registered), 40"`), `tests/test_glossary_v3_headless_contract.py`.
  - Governance locks: `len(core.glossary_plugin.__all__) == 85`, `ChromeMixin` 16-callable / 16-Tk-var locks, `55/26/13` mixin locks, 5 Options categories, `PROJECT_STATE.md = 10,259 <= 15,360` bytes, zero committed personal paths / private repo slugs (`test_05_clean_committed_config_has_no_machine_paths`).
  - Open PRs: **0**.
- **Local Machine Paths (Read-Only Reference — NEVER commit to public `Misora-Editor`):**
  - Misora repo: `D:\Misora-Editor`
  - Translation repo: `C:\[Gacha]\PriconneRe-TL` (`docs\glossary\glossary.json`, `src\BepInEx\Translation\en\RedirectedResources\`, `.gitignore` `##CR ignore` Global markers, `!!Index.md`)
  - Local CDN: `D:\CDN` (`D:\CDN\manifests\10071810\storydata2_assetmanifest`, `D:\CDN\a\storydata\assetbundle\`)
  - Sample bundle: `D:\A\Misora\sample\7023000.unity3d` (read-only; always copy to disposable temp dir)
  - Private Web exchange repo: `ImaterialC/Mimi` (`main@cc12f960`, under `Misora/` only — `git 2.51.0` works locally; `gh auth status` was logged out).

---

## 3. Completed Milestones (Do Not Repeat)

- **Option A — 100% COMPLETE (Issue #55 CLOSED):**
  - PR #50 (`GLOSS-01`, `DEC-27`), PR #56 (`GLOSS-02` dynamic 3-tier voice/cast/hint prompts + `core/story_glossary.py`), PR #57 (`STORY-BATCH-01`, `DEC-29`, `core/story_batch/`).
- **Option B Plan & Review (`ImaterialC/A`):**
  - Approved Simple Plan: `Misora/Plans/2026-12-21_OPTION_B_Simple_Story_Workflow_Plan.md` (`f64bf49e`)
  - Lead Review & 5 Guardrails (incl. Owner's per-episode lore/voice ruling): `Misora/Reviews/2026-12-21_OPTION_B_Simple_Plan_Lead_Review.md` (`9734d13a`)
- **Option B Slices 1–3 — MERGED ON `main@5997cf5b`:**
  1. **Slice 1 — PR #58 (`main@427888a0`):** Read-only `core/story_workflow.py` `scan` + `story.bat`, 40-suite CI (`tests/test_story_workflow_headless_contract.py`), Hosted CI 3/3 SUCCESS, local snapshot `9,542` (`9,541` manifest + `0000701` Installed Global). Audit: `Misora/Reviews/2026-12-21_OPTION_B_Slice1_PR58_Exact_Head_Audit.md` (`7d5e1223`).
  2. **Slice 2 — PR #59 (`main@c9e77d17`):** Local Agent `send --via local` (intact `max_boxes=250, max_chars=40_000`, sanitized Box 0 context + lore/voice directive) + `install` (pre- & post-unmasking unchanged-dialogue gate `_all_dialogue_masked_unchanged`, soft-flag `review_sha256`, `overwrite=False`, BOM/EOL-preserving atomic `!!Index.md` `## Misora` splice). Hosted CI 3/3 SUCCESS, disposable `7023000.unity3d` E2E PASS (`9e32e4f8`). Audit: `Misora/Reviews/2026-12-21_OPTION_B_Slice2_PR59_Exact_Head_Audit.md` (`2f158b99`).
  3. **Slice 3 — PR #60 (`main@5997cf5b`):** ZIP (`send --via zip`, `install --zip`, leak-free prompt ZIP, central-directory `ZipInfo.orig_filename` backslash/symlink/traversal/duplicate/bomb guards) + Web via GitHub MCP (`git` local checkout `--web-repo-dir` / `MISORA_STORY_WEB_DIR`, `Misora/<ID>/` on `main`, dry-run push, idempotent re-send, offline `scan`). Hosted CI 3/3 SUCCESS, 3-route disposable `7023000.unity3d` E2E PASS with identical rebuilt SHA-256 prefix `50a224bddaab` (`0dc49f46`). Audit: `Misora/Reviews/2026-12-22_OPTION_B_Slice3_PR60_Exact_Head_Audit.md` (`8917473c`).

---

## 4. Active Final Slice — Option B Slice 4 (`Tools → Story Translation…`)

### Current Verified Local State (`D:\Misora-Editor`)
- **Branch:** `feature/option-b-slice4-tools-ui` (local only, off `origin/main@5997cf5b4f19ff2e5be3b7c548bc05f4c5ef9931`; **NOT pushed yet**).
- **Uncommitted Local Files (4 files, zero `.pyc`/`.pyo`):**
  - `M core/story_workflow.py` (structured `WorkflowPaths`, `normalize_workflow_config`, `resolve_workflow_paths`, `BatchOutcome`/`EpisodeOutcome`/`EpisodeReviewRequired`/`ReviewFlag`, `send_stories`, `install_stories`; strictly zero-Tk & lazy-UnityPy)
  - `?? ui/dialogs/story_workflow.py` (`StoryWorkflowDialog` + `_StoryReviewConfirmDialog`, zero module-scope `import misora`)
  - `M ui/mixins/chrome.py` (+1 line: `Story Translation...` in `tools_menu` after `Batch Translate Story...`, zero new `ChromeMixin` callables/vars)
  - `M misora.py` (+39 lines: `on_open_story_workflow`, local `"story_workflow"` prefs load/save, teardown close/clear)
- **Reports Already Committed in `ImaterialC/A`:**
  - Core Implementation Report: `Misora/Reports/2026-12-22_OPTION_B_Slice4_Core_Implementation_Report.md` (`f15d8b39`)
  - Verification Report: `Misora/Reports/2026-12-22_OPTION_B_Slice4_Verification_Report.md` (`e7bcb5a7`)
    - **6 targeted headless contract/regression suites PASS:** `Ran 64 tests in 54.996s — OK` (`test_mod_06`, `test_pa01`, `test_v15_s11e`, `test_glossary_v3`, `test_story_workflow`, `test_phase3`).
    - **Real `7023000.unity3d` CLI <-> Tools cross-entry-point parity & live GUI smoke check PASS:** config/env precedence, Direction A (CLI send -> Tools install + unchanged review gate), Direction B (Tools send local/zip -> CLI install), GUI lifecycle (no-doc open, single-instance reuse, menu parity, review modal ack gate, teardown cleanup).
    - **Hygiene PASS:** zero `.pyc`/`.pyo`, zero new personal-path/private-slug hits.

### Remaining Unverified Gates Before Merge
1. **Commit & N-4 Regeneration:** `tools/generate_symbol_index.py` refused (`exit 2`) because Slice 4 files are still uncommitted. Needs: update `docs/architecture/ARCHITECTURE.md` (1 concise row/note for `ui/dialogs/story_workflow.py` & Slice 4), commit Slice 4 on `feature/option-b-slice4-tools-ui`, run `tools/generate_symbol_index.py` + `--check`, and commit `docs/architecture/MISORA_SYMBOL_INDEX.md`.
2. **Full 40-Suite Headless CI Locally & Push:** Run the full 40-suite headless CI (`py -3.12 -B -W error::SyntaxWarning`) on the committed HEAD and push `feature/option-b-slice4-tools-ui` to `origin`.
3. **Lead Web AI Finish (PR #61 -> `main`):** Open PR #61, run exact-HEAD source audit (commit to `ImaterialC/A`), confirm Hosted CI 3/3 SUCCESS, and squash-merge into `main` -> **Option B 100% COMPLETE**.
4. **Optional Post-Merge Smoke Checks (User-Confirmed):**
   - Live harmless GitHub MCP create+read+delete smoke test on `ImaterialC/Mimi` (`Misora/_mcp_smoke.txt`) from Lead Web AI to confirm live Web worker access.
   - Optional Windows Light/Dark visual check of `Tools → Story Translation…` and in-game playback check of a rebuilt story bundle (tracked separately as manual QA).

---

## 5. Transparent Parked Items (Do Not Mix Into Option B)
- `docs/project/MANUAL_QA.md`: native Windows 125% OS DPI visual checks (PR #42/#47/#50/#54/#56), live YOJET/ATLAS GUI smoke, PA-04 live game client test, and Option B in-game playback check.
- Parked feature tracks: `MECAB-02`, `PERF-01`/`T-12`, `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, Issue #25.
