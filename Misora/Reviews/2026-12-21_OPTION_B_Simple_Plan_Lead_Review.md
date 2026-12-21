# Lead Project AI Review — Option B Simple Story Workflow Plan (`f64bf49e`)

- **Date:** 2026-12-21 (WIB)
- **Reviewer:** Lead Project AI
- **Plan Under Review:** `Misora/Plans/2026-12-21_OPTION_B_Simple_Story_Workflow_Plan.md` (`f64bf49eaceeb82e67442bd8b9775f4f463aaed3`)
- **Codebase Baseline Verified:** `ImaterialC/Misora-Editor` `main@55c5174db5169f1f5e5d0846c23a511071d5bba8` (`core/story_batch/`, `ui/mixins/chrome.py`, `tests/`), `ImaterialC/Mimi@cc12f960`, `ImaterialC/PriconneRe-TL` (`src/BepInEx/Translation/en/RedirectedResources/`)

## Verdict: `READY WITH 4 BOUNDED GUARDRAILS` (No Redesign Needed)

This fresh-tab plan is a dramatic improvement over archived Rev 1 (`20fceac3`). It eliminates all Mimi-style over-engineering (no Worker Protocol v2 JSONL, no custom packet compiler, no 3-way binary overlay, no separate task DB/hash ledger) and builds directly on Option A (`core/story_batch/` + `GLOSS-02`).

### What Is Verified Solid
1. **Direct Option A Reuse:** `core/story_batch/rebuild.py:390-395` (`single_file_out`) already supports writing a single rebuilt bundle to an explicit `.unity3d` destination filename (`RedirectedResources/storydata_<ID>.unity3d`) even when the source is `D:\CDN\a\storydata\assetbundle\<ID>.unity3d`, with `overwrite=False` create-if-absent safety and `DEF-01` reopen verification.
2. **Real-Data Grounding:** Verified against `ImaterialC/PriconneRe-TL` (`!!Index.md`, `storydata_0000011.unity3d`, `storydata_1419001..1419004.unity3d`, missing `5222000..5222007`) and `ImaterialC/Mimi@cc12f96` (no `Misora/` folder yet).
3. **Minimal Provenance:** Reusing `RedirectedResources/!!Index.md` with `- storydata_<ID> (Misora)` under `## Misora` while treating `.gitignore` `##CR ignore` as Global avoids any extra database or JSON state file and keeps Global permanently protected.
4. **Clean 4-Slice Execution Order:** Slice 1 (read-only `scan` + `story.bat`) -> Slice 2 (Local Agent E2E) -> Slice 3 (ZIP + Web) -> Slice 4 (Misora `Tools` dialog) isolates risk cleanly and allows real-program proof at every step.

### Four Concrete Guardrails to Apply During Implementation (Zero Architecture Churn)

1. **Public-Repo Machine-Path Hygiene (CRITICAL — Slices 1–4):**
   - `ImaterialC/Misora-Editor` is a public repository with strict zero-machine-path hygiene (see `test_05_clean_committed_config_has_no_machine_paths`).
   - Do **not** hardcode personal Windows paths (`D:\CDN\manifests`, `D:\CDN\a\storydata\assetbundle`, `C:\[Gacha]\PriconneRe-TL`) or private repository slugs (`ImaterialC/Mimi`) as committed defaults in `core/story_workflow.py`, `story.bat`, or `misora_config.json`.
   - Keep committed defaults neutral/empty and read actual paths from local `misora_config.json` (untracked/gitignored), CLI flags, or local environment variables.

2. **Local Transport for Web via GitHub MCP (Clarify Before Slice 3):**
   - The Web worker uses GitHub MCP remotely, whereas local `story.bat` / Misora runs pure-Python stdlib on Windows without MCP.
   - Clarify the local publish/fetch mechanism before starting Slice 3. Recommended lean option: operate against a user-configured **local git checkout** of the private exchange repo via `git` CLI (`git pull` / `git add` / `git commit` / `git push`) — zero embedded PATs, zero DPAPI/HTTP-client sprawl, and trivially testable against a local bare git repo. (Alternative: `gh` CLI.)

3. **Zero-Changed-Dialogue Preflight Override (Slice 2):**
   - Option A `verify_workpacks()` reports `verified_dialogue_count` and `changed_dialogue_count`, so flagging `verified_dialogue_count > 0 and changed_dialogue_count == 0` in `core/story_workflow.py` works cleanly without modifying Option A.
   - Because Option A `rebuild_bundles()` does not emit a `review_sha256` soft-flag code for unchanged dialogue, ensure the workflow provides its own explicit confirmation/flag (e.g., `--allow-unchanged` / dialog confirmation) if the operator intentionally approves an unchanged result, rather than routing it through Option A's `--accept-soft-flag-codes`.

4. **Misora Repo Governance & Mixin/Menu Locks (Slices 1–4):**
   - Keep `core/story_workflow.py` strictly zero-Tk and lazy-UnityPy; never invoke `git` commands inside the game translation repo (`PriconneRe-TL`), and update `!!Index.md` atomically while preserving existing encoding/line endings (creating `## Misora` if absent).
   - In Slice 4, wire the `Tools -> Story Translation...` menu item in `ui/mixins/chrome.py:_build_menu()` to a handler on `MisoraApp` (not a new callable on `ChromeMixin`) so `ChromeMixin`'s 16-callable lock and `55/26/13` mixin locks stay intact, and verify `tests/test_pa01_layout_contract.py`.
   - Keep `__version__ = "1.4.15.38"` unchanged unless Owner authorizes a bump, and update all 5 headless CI suite-count pins (`39 -> 40+`) plus `docs/architecture/MISORA_SYMBOL_INDEX.md` in lockstep when adding pure-stdlib contract suites.

## Recommended Next Step
Approve `f64bf49e` with the 4 guardrails above and proceed straight to **Slice 1** (Read-only `core/story_workflow.py` `scan` + `story.bat` + config/flag path resolution), while Owner confirms preferred local transport for Slice 3 (`git` on local clone vs `gh` CLI).
