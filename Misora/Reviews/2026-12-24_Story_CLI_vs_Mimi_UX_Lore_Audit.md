# Audit: Misora Story CLI (`8ac706bf`) vs. Leave-it-to-Mimi (`0de27ef0`) — UX & Lore Regressions

Date: 2026-12-24
Scope: Side-by-side code audit of `ImaterialC/Misora-Editor@8ac706bf` (`story.bat`, `core/story_workflow.py`, `core/story_packet.py`, `core/story_worker.py`, `core/story_apply.py`) against `ImaterialC/Leave-it-to-Mimi@0de27ef0` (`mimi.bat`, `src/mimi/ops/auto_flow.py`, `src/mimi/ops/dashboard.py`, `src/mimi/ops/agent_job.py`).

## Verdict

**FAIL — Unusable UX & Broken Lore Pipeline.**
While the underlying native Glossary v4 engine (`core/glossary_v4/`) and bundle I/O (`core/bundle_io.py`, `core/lipsync_others.py`, `core/subtitle_io.py`) are solid, the Story CLI UX and packet/worker workflow regressed sharply during the v2/v4 rewrites (PR #64 / PR #69) and do **not** follow Mimi's proven Click-and-Apply operator loop.

## Confirmed Defects (Code-Verified)

### 1. Forces Manual Path Entry & Crashes on Missing `master_db` in Interactive Mode
- **`core/story_workflow.py:discover_workflow_paths()`:** Only checks depth-1 siblings of `Misora-Editor` and `bepinex_project_folder` / `project_folder` / `recent_files`. Does **not** inspect `glossary.glossary_dir` (which already points to `<PriconneRe-TL>/docs/glossary`), does **not** discover `master_cdb_derived.db` in sibling directories (e.g., Kyouka), and does not offer a one-time folder picker / clean persisted setup.
- **`core/story_workflow.py:Library.dispatch()`:** Looks only at `self.paths.master_db or self.paths.cdn_root / "master_cdb_derived.db"` and immediately raises `ValueError("configure --master-db or explicitly select --no-db")`. Because `master_cdb_derived.db` lives outside `cdn_root` and interactive `story.bat` exposes neither `--no-db` nor a `master_db` prompt, double-clicking `story.bat` and starting a run crashes immediately.

### 2. Missing Mimi's 3-Action Loop, HTML Dashboard & Automatic Clipboard Copy
- **Mimi (`mimi.bat` -> `auto_flow.py` + `dashboard.py`):** Double-click -> auto-sync banner -> persistent loop menu (`1. Start / Resume`, `2. Collect & Apply`, `3. Undo Last Apply`, `0. Exit`) -> pick mode (`1. Agent / 2. ZIP / 3. GitHub`) -> **auto-copies full prompt to Windows clipboard + auto-opens `worker_dashboard.html`** with a primary **Copy Agent Prompt** button -> user hits `Ctrl+V` in Agent -> clicks `2` to collect & apply. Zero manual CLI flags or run IDs needed.
- **Misora (`story.bat` -> `core/story_workflow.py:main()`):** Prints raw Python dict counters (`{('1419', 'backlog'): 4}`), runs a single action and exits to `pause`, cannot switch family (`ADV` / `LipSync` / `Movie`) interactively, has **no** HTML dashboard, **no** clipboard copy, and dumps raw file paths expecting the user to craft prompts and type `story.bat apply --run <ID>`.

### 3. Self-Auditing `worker.py` Was Stripped Out in PR #69
- **Mimi (`agent_job.py`):** Copies `worker.py` into the isolated job folder; Agent loops `worker.py batch` -> `worker.py save-pack --file _out.json` with automatic built-in self-audit (IDs, masks, tags, avoid rules, JP/dummy leaks) so errors are caught and repaired *before* the worker finishes.
- **Misora (`core/story_worker.py`, `core/story_workflow.py:send()`):** Stripped `worker.py` out of the job folder. Agent is told to manually edit raw `packets/<24-hex>.json` -> `results/<24-hex>.json` with zero worker-side self-audit; any minor tag/mask/format error only surfaces later during host `apply`.

### 4. Lore & Character Voice Profiles Are Dead on ADV Stories Without Manual `--attribution`
- **`core/story_packet.py:build()` / `attribution()`:** Ignores `box.speaker` (`record.args[0]`) completely unless the operator manually supplies an external `--attribution <json>` file keyed by `<row>.<offset>` and bundle SHA-256.
- Consequently, every ADV dialogue line is dispatched with `speaker=None` (`review_reason="Unconfirmed speaker"`): `Assignment.payload()` emits **zero `speakers` voice profiles** (`tone`, `calls_yuuki`, `tl_guidance`, `self_ref_style`, `pronoun`), **zero speaker-scoped Yuuki-address masks**, and **zero speaker labels** on the lines in the packet!
- `core/glossary_v4/worker.py:Assignment.add()` already supports `speaker: int` cleanly. Resolving **unambiguous** `box.speaker` labels (exact single canonical active character match, excluding ambiguous collisions like multi-entry `"リン"` and unknown labels like `"？？？"`) immediately restores character voices while keeping ambiguous/unknown speakers safely unvoiced with read-only speaker labels + review flags.

### 5. Opaque Hex Filenames & Missing Story Context Hurt Narrative Translation
- `packets/<24-hex>.json` hides episode ID, arc grouping, and narrative metadata (`title`/`subtitle`/`summary`), and strips speaker labels from lines. Unlike mechanical MasterDB strings, story localization requires knowing the episode title/synopsis, who is speaking each line, and scene flow across consecutive episodes in an arc.

### 6. Unfriendly Episode / Arc Selection in Interactive Launcher
- Pressing Enter on `new` in Misora attempts to queue *all* new stories (potentially thousands on first run) rather than letting the user pick a family (`ADV` / `LipSync` / `Movie`), search/select an arc or episode IDs (e.g. `1419` or `5222` or `1419001-1419004`), or pick a sensible bounded batch.

## Required Remediation (Single Cohesive Overhaul — Model Directly After Mimi)

1. **Zero-Friction Click-and-Apply `story.bat` Launcher (`core/story_workflow.py` + `core/story_dashboard.py`):**
   - Double-click `story.bat` enters a persistent loop menu modeled directly on `mimi.bat` (`1. Start / Resume Translation`, `2. Collect & Apply to Game`, `3. Undo Last Apply`, `4. Switch Type [ADV / LipSync / Movie] & Status`, `5. Settings / Paths`, `0. Exit`).
   - Smart portable auto-discovery (zero hardcoded personal paths in committed code): check `misora_config.json` (including `glossary.glossary_dir` -> parent×2 for `translation_root`, `bepinex_project_folder`, `recent_files`), sibling folders for `cdn_root` / `translation_root` / `master_cdb_derived.db`, and on first-run missing path offer a Windows folder picker / 1-time prompt persisted to local `misora_config.json`. Never crash on missing `master_db` in interactive mode (auto-use if found, else clearly display DB status & allow explicit one-click `--no-db` or pick DB).
   - Easy arc/episode selection in Option `1`: accept arc prefix (`1419`, `5222`), ranges (`1419001-1419004`), comma-separated IDs, or `new` (capped / confirmed before mass-queuing).
   - Pick worker mode (`1. Agent`, `2. ZIP`, `3. GitHub Web`) -> **auto-copy ready-to-paste Agent prompt to Windows clipboard** + **auto-open local `story_dashboard.html`** with primary **Copy Agent Prompt** button, episode/voice coverage badges, and step-by-step status.
   - Option `2. Collect & Apply to Game` automatically picks the active run (or lets user pick if multiple), collects from Agent / ZIP inbox / Web, validates, installs to `RedirectedResources/Auto/Misora/`, and prints a clear summary.
   - Option `3. Undo Last Apply` performs safe receipt-guarded rollback of the latest installed run without typing `--run <ID>`.
2. **Bring Back Self-Auditing `worker.py` in Agent/ZIP Jobs:**
   - Copy a pure-stdlib `worker.py` into every Agent/ZIP job folder (`batch` / `save --file _out.json` / `check`) so the Worker Agent translates episode-by-episode with immediate built-in self-audit (IDs, `[[G_...]]` masks, tags, ruby, variables, `avoid` terms, JP/dummy leaks, breaks) and automatic 1-pass repair before finishing.
3. **Restore Lore-First Story Context & Safe Unambiguous Voice Resolution (`core/story_packet.py`):**
   - Resolve unambiguous `box.speaker` labels (exact single active canonical character match in Glossary v4; never guess on multi-character collisions like `"リン"` or `"？？？"`, and honor explicit `--attribution` overrides when provided).
   - Include read-only narrative context in packets: episode ID, Box 0 `title`/`subtitle`/`summary`, ordered line sequence, and read-only speaker label per dialogue line (`speaker_label` + linked `speaker` voice profile ID when verified) so the translator preserves character voice, tone, and plot continuity.
   - Keep `core/glossary_v4/` offline replay (`dump_state()`/`from_state()`), strict `DEF-01` / `save_bundle_lipsync` / `save_bundle_subtitle` verification, `overwrite=False` collision protection, and receipt-guarded `undo` 100% intact.
