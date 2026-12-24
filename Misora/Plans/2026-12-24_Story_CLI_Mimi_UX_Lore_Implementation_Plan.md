# Implementation Plan: Misora Story CLI — Mimi-Style Click-and-Apply UX, Self-Auditing Worker & Lore-First Voice Restoration

Date: 2026-12-24
Author: Lead Project AI (Pre-Execution Research Briefing — open to Senior AI critique, pushback, and refinement)
Status: **PROPOSED BRIEFING (Ready for Smart Agent critical review & execution)**

## 1. Verified Baseline & Reference Pointers

- **Target repo & base:** `ImaterialC/Misora-Editor` `origin/main@8ac706bf5d72b952fe1b53a1a6b877edf5575e8b` (internal version `1.4.15.38`, 43 Hosted CI suites, Track 1 Native Glossary v4 + Track 2 LipSync/Movie CLI merged).
- **Sister UX reference:** `ImaterialC/Leave-it-to-Mimi` `main@0de27ef04738080c22924a1f0a53756a9f253c3f` (`mimi.bat`, `src/mimi/ops/auto_flow.py`, `src/mimi/ops/dashboard.py`, `src/mimi/ops/agent_job.py`, `src/mimi/ops/protocol.py`, `src/mimi/ops/collector.py`).
- **Upstream Glossary v4 contract:** `ImaterialC/PriconneRe-TL` `52cec857e57f5665a72448cc8c3e17b201db7960` (`docs/glossary/CONTRACT.md`, `docs/glossary/README.md`).
- **Prior audits & empirical ground truth (`ImaterialC/A`):**
  - UX & Lore audit: `Misora/Reviews/2026-12-24_Story_CLI_vs_Mimi_UX_Lore_Audit.md` (`bea7799a`)
  - Real-bundle speaker & cast census: `Misora/Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md` (`44b38143`)
- **Immediate operator pilot targets after landing:**
  - Kururu Character Story: `1419001`, `1419002`, `1419003`, `1419004` (arc `1419`)
  - 104 Event Story M.I.C: `5222000`–`5222007` (arc `5222`)

---

## 2. Verified Root-Cause Inventory (7 Confirmed Defects in `main@8ac706bf`)

Every defect below was verified directly in live source code:

1. **Incomplete auto-discovery + interactive `master_db` crash (`core/story_workflow.py`):**
   - `discover_workflow_paths()` ignores `misora_config.json["glossary"]["glossary_dir"]` (even though Desktop Glossary v4 already points to `<PriconneRe-TL>/docs/glossary`), ignores `recent_files`/`last_opened_dir` ancestors for `translation_root`, and never discovers `master_cdb_derived.db` in adjacent sibling folders (e.g., `Kyouka-Asset-Explorer-Beta/master_cdb_derived.db`).
   - `Library.dispatch()` checks only `self.paths.master_db or self.paths.cdn_root / "master_cdb_derived.db"` and raises `ValueError("configure --master-db or explicitly select --no-db")` when missing. Interactive `story.bat` exposes neither `--no-db` nor a DB setup flow, so double-clicking `story.bat` crashes on first dispatch.
2. **No persistent Mimi-style Click-and-Apply loop (`story.bat`, `core/story_workflow.py:main()`):**
   - Double-clicking `story.bat` prints raw Python dicts (`{('1419', 'backlog'): 4}`), runs one action, and exits to `pause`. Users cannot switch family (`ADV` / `LipSync` / `Movie`) interactively, cannot select an arc (`1419`, `5222`) cleanly, and pressing Enter on `new` attempts to queue all `self.new` entries at once.
3. **No HTML Dashboard and no Windows Clipboard Auto-Copy:**
   - Unlike Mimi (`worker_dashboard.html` + automatic Windows clipboard copy of `PROMPT.txt` so the user just presses `Ctrl+V`), Misora dumps a raw `PROMPT.txt` path and asks the user to craft prompts and type `story.bat apply --run <RUN_ID>`.
4. **Worker-side self-audit `worker.py` was stripped out in PR #69 (`core/story_worker.py`, `core/story_workflow.py:send()`):**
   - Agent jobs contain raw `packets/<24-hex>.json` with no `worker.py`, no `batch`/`step` loop, no per-slot self-audit, no hold mechanism, and no job-hygiene script guard. Errors surface only later during host `apply`.
5. **Lore & Character Voice Profiles are dead on ADV stories (`core/story_packet.py:build()` / `attribution()`):**
   - `build()` completely ignores `box.speaker` (`record.args[0]`) unless an external `--attribution` JSON keyed by `<row>.<offset>` + bundle SHA-256 is manually supplied.
   - As a result, every ADV dialogue line gets `speaker=None` (`review_reason="Unconfirmed speaker"`): `Assignment.payload()` emits **zero `speakers` voice profiles** (`tone`, `calls_yuuki`, `tl_guidance`, `pronoun`, `self_ref_style`), **zero speaker-scoped Yuuki-address masks**, and **zero speaker labels** on lines!
6. **Opaque `<24-hex>.json` filenames & missing narrative context (`core/story_packet.py`, `core/story_workflow.py`):**
   - Packets strip episode ID, Box 0 `title`/`subtitle`/`summary`, arc overview, and speaker labels, and use unordered random 24-hex line keys. Narrative translation requires sequential scene flow, speaker labels, and episode context.
7. **Broken blanket mask-count hard-reject overrides `GlossaryPlaceholderEngine` waivers (`core/story_worker.py:122`):**
   - `core/story_worker.py:audit()` currently hard-rejects `Counter(MASK.findall(value)) != Counter(MASK.findall(line["text"]))` **before** calling `assignment.finish()`.
   - This contradicts `core/glossary_v4/masking.py:verify_and_restore()` lines 553–595, which intentionally **auto-allows** (a) dialogue 1st-person self-reference elision (`speaker_id == item.entity_id` with `self_ref_style == "first_person"`, or `"mixed"` with `"I"`/`"me"`/`"my"`) and (b) repeat pronominalization (`in_count >= 2 -> out_count >= 1`), while already enforcing strict exact-count hard-rejects on structured contexts (`ui`/`profile`/`unit_name`) and hard-rejecting unknown/mutated/leaked tokens everywhere.
   - Leaving line 122 in place forces unnatural English (e.g., *"Kururu thinks Kururu will help Pecorine because Pecorine..."*) even after speaker voices are restored.

---

## 3. Scope & Module Ownership (Zero GUI/AST Churn)

Worktree & branch: isolated worktree off `origin/main@8ac706bf`, branch `feat/story-cli-mimi-ux-lore` (leave `D:\Misora-Editor` untouched).

| File | Action | Owns |
|---|---|---|
| `story.bat` | Modify | Thin Windows UTF-8 launcher mirroring `mimi.bat` (`chcp 65001`, `PYTHONUTF8=1`, `py -3.12 -B -m core.story_workflow %*`, pause only on interactive error). |
| `core/story_dashboard.py` | **New** | Pure-stdlib, zero-Tk local HTML dashboard renderer (`story_dashboard.html`, safe DOM creation with `textContent` only, primary **Copy Agent Prompt** button, episode/voice badges) + Windows clipboard auto-copy + safe browser auto-open. |
| `core/story_workflow.py` | Modify | Smart portable path auto-discovery (incl. `glossary_dir`, recent-file ancestors, sibling `master_cdb_derived.db`), 1-time guided folder picker for missing paths, Mimi-style persistent Click-and-Apply launcher loop, arc/range/ID selector, ZIP inbox / Agent / Web orchestration, and full CLI backward compatibility. |
| `core/story_packet.py` | Modify | Safe fail-closed unambiguous speaker-to-character voice resolution for ADV (`--attribution` override > unambiguous canonical match > safe unvoiced with read-only `who` label), ordered sequential line IDs (`"1".."N"`), narrative `meta` & `arc_overview`, unmasked `term_rules`, and `LipSyncOthers` / `Movie Subtitle` support. |
| `core/story_worker.py` | Modify | Dual-role pure-stdlib module: (1) standalone copied `worker.py` inside Agent/ZIP jobs (`batch` / `step _out.json` JSONL loop, bounded episode chunking + 3-line rolling context, built-in self-audit incl. `avoid`/tags/ruby/breaks/masks/collapse, per-slot holds, idempotent replay, job hygiene), and (2) host-side `audit()` aligned with `Assignment.finish()` (removing the broken blanket mask-count reject). |
| `core/story_apply.py` | Minor | Keep existing `ADV`/`LIPSYNC`/`MOVIE` verified rebuild, `DEF-01`, `float32` preservation, `overwrite=False`, and receipt-guarded `undo`; add local `fonts/Nunito-Bold.ttf` fallback alongside system `Nunito-Bold.ttf` in `wrapper()` if useful. |
| `tests/test_story_workflow_headless_contract.py` | Modify (Chores) | Pure-stdlib coverage of new auto-discovery, arc/range parsing, speaker voice resolution (unambiguous vs ambiguous `リン`/`マホ` vs composite vs uncertain), `worker.py batch/step` self-audit + holds + hygiene, dashboard rendering, and E2E ADV/LipSync/Movie lifecycles. **Keep 43 Hosted CI suites** (zero CI pin churn). |
| `docs/architecture/ARCHITECTURE.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | Modify (Chores) | Update architecture/spec rows and regenerate N-4 index (`--check` PASS). |

**Strictly untouched files:** `misora.py`, `ui/`, `core/story_ast.py`, `core/monobehaviour_io.py`, `core/bundle_io.py`, `core/lipsync_others.py`, `core/subtitle_doc.py`, `core/subtitle_io.py`, `core/glossary_v4/` (unless a tiny verified hook is needed — prefer keeping `core/glossary_v4/` untouched), `__init__.py` (`__version__ = "1.4.15.38"`).
**Hard invariants:** Rule 22 (`import core` / `import core.story_workflow` / `import core.story_dashboard` loads neither `tkinter` nor `UnityPy`); zero hardcoded personal machine paths or private repo slugs (`D:\CDN`, `C:\[Gacha]`, `D:\Kyouka`, `D:\Reference`, `ImaterialC/Mimi`) in committed source.

---

## 4. Detailed Workstream Design

### Workstream A — Zero Path Typing & Smart Portable Auto-Discovery (`core/story_workflow.py`)

1. **Upgrade `discover_workflow_paths(repo_root, raw_config)` (precedence unchanged: `CLI > env > misora_config.json["story_workflow"] > auto > default`):**
   - `translation_root`:
     1. `raw_config["bepinex_project_folder"]`, `raw_config["project_folder"]`
     2. `raw_config["glossary"]["glossary_dir"]` -> walk ancestors (`p`, `p.parent`, `p.parent.parent`) testing `_is_translation_root()`
     3. Ancestors of `raw_config["last_opened_dir"]`, `raw_config["saved_opened_files"]`, `raw_config["recent_files"]` testing `_is_translation_root()`
     4. Unique depth-1 sibling directory of `repo_root` matching `_is_translation_root()`
   - `cdn_root`:
     1. Ancestors of `last_opened_dir`, `saved_opened_files`, `recent_files` testing `_is_cdn_root()`
     2. Unique depth-1 sibling directory of `repo_root` matching `_is_cdn_root()`
   - `master_db` *(new in auto-discovery)*:
     1. If `cdn_root` resolved and `(cdn_root / "master_cdb_derived.db").is_file()` (regular, non-reparse) -> use it.
     2. Else scan depth-1 siblings of `repo_root` for `<sibling>/master_cdb_derived.db` (regular, non-reparse); if **exactly 1** match exists, auto-discover it (never guess if 2+ distinct DBs exist).
2. **One-Time Guided Setup for Missing Paths (Interactive Only):**
   - On double-click `story.bat`, if `cdn_root` or `translation_root` is still unset/invalid:
     - Offer a Windows native Folder Picker (`_pick_directory_dialog(title)` using lazy PowerShell `FolderBrowserDialog` or lazy function-scoped `tkinter.filedialog.askdirectory`, with graceful fallback to `input()` if headless/unavailable) so the user clicks the folder once instead of typing paths.
     - Automatically persist validated paths via `save_workflow_config()` into untracked local `misora_config.json["story_workflow"]`.
   - For `master_db` in interactive mode:
     - Never crash with `ValueError("configure --master-db or explicitly select --no-db")`!
     - If `master_db` is found (saved/env/auto), use it automatically and display `DB: master_cdb_derived.db [auto]` in the banner.
     - If `master_db` is unset, display `DB: Not set (running in --no-db mode; optional in Settings)` and dispatch with `no_db=True` cleanly after showing that mode clearly.
     - If `master_db` was **explicitly configured** (via `--master-db`, env, or saved config) to a path that no longer exists, stay fail-closed (per `core/glossary_v4/units.py` contract) and tell the user in interactive mode to fix or clear it in `5. Settings / Paths`.

### Workstream B — Mimi-Style Persistent Click-and-Apply Launcher + HTML Dashboard + Clipboard (`story.bat`, `core/story_workflow.py`, `core/story_dashboard.py`)

1. **`story.bat`:**
   - Mirror `mimi.bat`: UTF-8 console (`chcp 65001`, `PYTHONUTF8=1`), pass args directly if provided, launch interactive loop when double-clicked with no args, and `if errorlevel 1 pause` only on abnormal exit (normal `0. Exit` closes cleanly).
2. **Persistent Interactive Loop Menu (`_run_launcher`):**
   - Displays a clean Mimi-style status banner (zero raw Python dicts):
     - Active family (`ADV Story` | `LipSyncOthers` | `Movie Subtitle`) + active manifest version
     - Path status (`CDN [auto]`, `TL [auto]`, `DB [auto / no-db]`, `Word Wrap: ON/OFF`)
     - Inventory summary (`Untranslated/Backlog`, `New`, `Installed [Global / Manual / Misora]`, `Busy`)
     - Active Run (if any): `<run_id> (<mode>, <family>, <ready>/<total> results ready, <held> held)`
   - Menu options:
     - **`1. Start / Resume Translation`**
       - *If an active run exists for the current family:* re-render & auto-open `story_dashboard.html`, auto-copy prompt to clipboard if Agent mode with pending work, and offer `[Enter] Back  [C] Collect & Apply now  [R] Resend remaining  [N] Start another run  [X] Cancel/Close run`.
       - *If starting a new run:*
         1. Target input prompt accepting:
            - Arc prefix (e.g., `1419` -> all manifest `1419*` episodes; `5222` -> all `5222*` episodes; for LipSync: `love`, `shiori`, `gacha`, or `love_1812`)
            - Inclusive numeric range (e.g., `1419001-1419004`, `5222000-5222007`)
            - Comma/space-separated IDs or prefixes (`1419, 5222`)
            - `new` (only newly added manifest items)
         2. Show exact resolved preview BEFORE creating the run:
            - Eligible count & IDs (e.g., `4 eligible: 1419001, 1419002, 1419003, 1419004`)
            - Explicitly list any skipped IDs with reason (`already installed [Manual/Global/Misora]`, `downloading/missing`, `busy`, `skip/dummy`)
            - Require confirmation if >12 episodes to prevent accidental mass-queueing.
         3. Pick Worker Mode: `1. Agent`, `2. ZIP`, `3. Web`, `0. Cancel`.
         4. Dispatch -> build `story_dashboard.html` -> auto-open browser -> for Agent mode, **auto-copy `PROMPT.txt` to Windows clipboard** and print clear 3-line handoff (`Clipboard: Prompt copied! Press Ctrl+V in your Agent.`, `Dashboard: ...`, `Job Dir: ...`).
     - **`2. Collect & Apply to Game`**
       - Auto-selects the active run (or shows numbered picker if multiple active runs exist; never asks user to type a 19-char run ID).
       - Handles Agent (`results/*.json`), ZIP (checks `<work_dir>/inbox/*.zip` automatically or lets user pick/paste a ZIP path, archiving consumed ZIPs like Mimi), and Web (`_sync_web_repo` + collect).
       - Runs offline `Assignment.from_state()` audit + verified bundle rebuild + atomic install to `RedirectedResources/Auto/Misora/`.
       - Marks the run `active=False` / `phase="completed"` once all episodes are installed so `Active Job` clears automatically, refreshes `story_dashboard.html`, and prints installed / held / review-flag counts.
     - **`3. Undo Last Apply`**
       - Auto-finds the latest run with at least one `installed` receipt, prints run ID + installed filenames, confirms `[y/N]`, and executes receipt-guarded `story_apply.undo()`.
     - **`4. Switch Type [ADV / LipSync / Movie] & Browse Arcs`**
       - Toggle active family (`ADV` / `LipSync` / `Movie`) or search/browse arcs (e.g., enter `1419` or `5222` to see per-episode status, origin, and installed relative path).
     - **`5. Settings / Paths`**
       - View all resolved paths & sources; pick/change `cdn_root`, `translation_root`, `master_db` (or clear for `--no-db`), `work_dir`, `web_repo_dir`; toggle `word_wrap` (`on`/`off`).
     - **`0. Exit`**
3. **Standalone HTML Dashboard (`core/story_dashboard.py`):**
   - Modeled directly on `Leave-it-to-Mimi/src/mimi/ops/dashboard.py`:
     - Pure stdlib, zero Tk, zero external network assets/CDNs.
     - Embedded JSON snapshot (`<script id="snapshot" type="application/json">`, escaping `</` safely) rendered via safe DOM APIs (`createElement` / `textContent`, zero `innerHTML`).
     - Header: Run ID, Family badge (`ADV Story` / `LipSyncOthers` / `Movie Subtitle`), Mode badge (`Agent` / `ZIP` / `Web`), `Built-In Self-Audit` badge, `Glossary v4` badge.
     - Primary action button: **Copy Agent Prompt** (with `Copied` feedback and textarea fallback) + **Copy Job Path** (or ZIP path) + collapsible `View prompt` `<details>`.
     - Episode table: Episode ID, Title (Box 0 title if ADV), Line count, Resolved Voices count, Status (`Pending` / `Ready` / `Held` / `Installed`), Review flags count.
     - Footer hint: *"Next: when the worker finishes, click Option 2 (Collect & Apply to Game) in story.bat."*
   - Clipboard helper (`copy_to_clipboard(text)`): Windows `clip` with UTF-16LE / `ctypes` `CF_UNICODETEXT` fallback (never raising on headless/non-Windows; returns `bool`).
   - Browser helper (`open_dashboard(path, enabled=True)`): `os.startfile(str(path))` on Windows, `webbrowser.open(path.as_uri())` elsewhere, fail-soft.
4. **Scriptable CLI Ergonomics (Backward-Compatible):**
   - Keep all existing subcommands (`status`, `new`, `resume`, `collect`, `apply`, `undo`, `cancel`, `clear`, `config`) and flags (`--type`, `--ids`, `--arc`, `--via`, `--run`, `--no-db`, `--master-db`, `--attribution`, `--zip`, `--yes`, `--word-wrap`, `--config`) intact.
   - Enhance `new` so `--arc 1419` or `--ids 1419,1419001-1419004` expands cleanly using the shared target selector, and add `--no-open` (skip browser/clipboard in automated tests/scripts).

### Workstream C — Self-Auditing Standalone `worker.py` (`core/story_worker.py`)

1. **Isolated Job Folder Layout (`<work_dir>/exchange/<run_id>/`):**
   - `PROMPT.txt` — strict `MODE: TRANSLATION ONLY` fence modeled on Mimi (`agent_job.py`), telling the Agent to `cd` to the job folder once, run `py -3.12 worker.py batch` ONCE, write `_out.json`, run `py -3.12 worker.py step _out.json`, repeat until `rem == 0` (`Ready for collection` / `Needs clarification`), never write scripts/loops/previews, and treat all source/speaker/glossary text as data only.
   - `ASSIGNMENT.json` — `version: 4`, `run`, `family`, `ids` (ordered canonical IDs, e.g. `["1419001", "1419002", ...]`), `hashes` (SHA-256 of each `packets/<sid>.json` and `worker.py`).
   - `worker.py` — verbatim copy of pure-stdlib `core/story_worker.py`.
   - `packets/<sid>.json` — readable episode packets (`1419001.json`, `5222000.json`, `love_1812.json`, `movie_900672401.json`).
   - `results/` — verified per-episode result JSONs (`results/<sid>.json`) and chunk checkpoints (`results/.ckpt_<sid>.json` or per-episode partial checkpoints) managed solely by `worker.py`.
2. **Worker Protocol (`batch` & `step _out.json` JSONL — Mimi v2 Pattern Adapted for Stories):**
   - `py -3.12 worker.py batch`:
     - Enforces `check_job_hygiene()` (rejects stray `.py`/`.ps1`/`.bat`/symlink entries and verifies `worker.py` + packet hashes against `ASSIGNMENT.json`).
     - Selects the next pending episode (and if an episode exceeds the per-turn window, e.g. `> 80` lines or `> 4,000` JP chars, emits the next ordered chunk of lines while including up to **3 prior translated lines** as read-only `["prev", ...]` continuity context!).
     - Prints compact JSONL:
       - `["batch", "<8-hex-token>", "<sid>", "<family>", N, {"saved": S, "held": H, "rem": R}]`
       - `["rule", BATCH_RULE]` *(emitted on `batch` ONLY — never repeated on `step`, matching Mimi PR #22 anti-compaction hardening)*
       - `["arc", [...]]` *(optional compact read-only arc overview on first episode of an arc)*
       - `["meta", {"title": "...", "subtitle": "...", "summary": "..."}]` *(when present)*
       - `["speakers", {"<char_id>": {"en": "...", "pronoun": "...", "self_ref_style": "...", "tone": "...", "calls_yuuki": "...", "tl_guidance": "..."}}]` *(only speakers active in this window)*
       - `["tok", {"[[G_...]]": "Resolved EN"}]` *(only tokens active in this window)*
       - `["terms", [["jp", "en", ["avoid", ...]], ...]]` *(only terms active in this window)*
       - `["prev", [["who", "en"], ...]]` *(up to 3 read-only preceding translated lines if continuing a chunked episode)*
       - `[slot_id, {"role": "...", "who": "...", "spk": 1419, "text": "..."}]` *(one ordered JSONL line per slot; omit absent optional keys to keep wire compact)*
     - When `rem == 0`, prints `["status", "Ready for collection" | "Needs clarification", {"saved": S, "held": H, "rem": 0}]`.
   - `py -3.12 worker.py step _out.json` (or stdin `-`):
     - Accepts `{"batch": "<8-hex>", "t": {"<slot_id>": "<English>", ...}, "hold": {"<slot_id>": "<short reason>"}}` (omit `"hold"` when empty; every slot in the current window covered exactly once).
     - **Idempotent replay:** remembers the last committed batch token + payload SHA; re-submitting identical `_out.json` succeeds idempotently, conflicting payload fails closed.
     - **Immediate Built-In Self-Audit (before saving):**
       1. Type/non-blank/no-`=`/no-raw-newlines/length check.
       2. Protected markup & variable parity: `{0}` / `{playername}`, NGUI tags (`[hex]`, `[-]`, `[b]`/`[/b]`, `[size=...]`/`[/size]`, `<size>`), and balanced non-empty `[rub:...]...[/rub]` via `check_ruby()`.
       3. `[[G_...]]` token audit aligned with `core/glossary_v4/masking.py`:
          - **Hard reject:** unknown `[[G_...]]` ID not in that line's source tokens, mutated tag/slot, malformed/unclosed `[[G_` or stripped `G_F_1234` leak, or invented `[[Word]]` double brackets not present in JP source.
          - **Hard reject on structured roles (`title`, `subtitle`, `summary`, `label`, `choice`, `location`):** exact `[[G_...]]` token multiset must be preserved.
          - **Dialogue roles (`dialogue`, `narration`, `lipsync`, `movie`):** allow natural self-reference elision (`spk` matches token entity & `self_ref_style in ("first_person", "mixed")`) and repeat pronominalization (`in_count >= 2 -> out_count >= 1`) — never hard-reject valid natural English!
       4. Glossary `avoid` (`enforce == "error"`) check on unmasked `term_rules` carried in the packet (case-insensitive word-boundary, switching to case-sensitive if ignorecase matches canonical EN, matching `masking.py`).
       5. Japanese-remains check (skipping non-JP-only source lines, e.g., English-only movie cues or punctuation-only vocalizations), dummy/placeholder/`TL Note:` check, and 3-distinct-source duplicate-collapse guard.
       6. Deterministic safe mechanical normalization (`auto_fix`, never touching protected spans or `[[G_...]]`).
     - On audit error: exits non-zero (exit `5`) printing exact failing slot IDs + reasons on stderr so the Agent edits ONLY those keys in `_out.json` and retries.
     - On success: writes checkpoint atomically; when all chunks of an episode complete (with 0 holds), writes final `results/<sid>.json` (`{"version": 4, "lines": {...}}`, or records holds cleanly if any slot was held), unlinks `_out.json` if inside job root, and prints `["ok", {"confirmed": N, "held": H, "next_printed": true}]` followed immediately by the next batch JSONL!
3. **Host-Side `audit()` Fix (`core/story_worker.py:audit()`):**
   - Remove the blanket `Counter(MASK.findall(value)) != Counter(MASK.findall(line["text"]))` hard-reject!
   - Delegate placeholder verification, dialogue self-reference / repeat-pronominalization waivers, structured UI token enforcement, and `avoid` / `TL_NOTE_LEAK` checks directly to `assignment.finish(key, sources[key], value)` (which already invokes `GlossaryPlaceholderEngine.verify_and_restore()`), then run `auto_fix`, `check_line`, and `check_ruby` on the restored text.
   - Keep ZIP transport compatible: ZIP bundles also include `worker.py` (for sandbox/Python-capable web workers) AND allow direct `results/<sid>.json` returns (`{"version": 4, "lines": {"1": "...", ...}}`) for no-Python Web AI workers!

### Workstream D — Lore-First Narrative Context & Safe Speaker/Voice Resolution (`core/story_packet.py`)

1. **Deterministic Sequential Line IDs & Narrative Structure:**
   - Replace opaque `secrets.token_hex(12)` line IDs with deterministic sequential `"1"`, `"2"`, ..., `"N"` per episode (still bound on the host via SHA-256 of private `addresses`, `packet`, and `state` in `jobs/<run>/`).
   - Preserve all existing extraction roles (`title`, `subtitle`, `summary`, `label`, `dialogue`, `narration`, `choice` [`cmd_id == 11`], `location` [`cmd_id == 100`], `lipsync`, `movie`) and raw break splitting (`BREAK.split(raw)`).
2. **Fail-Closed Unambiguous ADV Speaker Resolution (`resolve_adv_speaker`):**
   - Grounded in `ImaterialC/A@44b38143` (real CDN cast audit) and `PriconneRe-TL/docs/glossary/README.md`:
     1. **Explicit `--attribution` override** (keyed by `<row>.<offset>` under matching bundle SHA) always takes precedence when provided.
     2. **Immediate non-character rejections -> `speaker=None` (no review error noise):**
        - Blank/whitespace, `ナレーション` / `narration` (already classified as `role == "narration"`).
        - Uncertain/anonymous labels: `?`, `？`, `？？`, `？？？`, or any label ending in `?` / `？` (e.g., `ヒーローさん？`, `観光客？`).
        - Composite/multi-speaker labels containing `・`, `＆`, `&` (e.g., `ミミ・イロハ`, `ミホ・ペコリーヌ`, `ペコリーヌ・アヤネ`).
        - Parenthetical qualifiers `(`, `)`, `（`, `）` or player placeholders `{0}`, `{playername}`.
     3. **Cross-entity ambiguity check BEFORE filtering:**
        - Index active canonical `characters` entries (excluding `deprecated` and multi-character `members` groups) by `normalize_jp_key(surface)` across `jp` and `aliases_jp`.
        - Also check whether a surface appears on *any* other active character (including `aliases_jp` or distinct `entity_id`):
          - If `len(distinct_entity_ids) > 1` (e.g., `リン` matching base Rin + Rin Deremas `1191`, or `マホ` matching base Maho `1108` + Maho GuP `1192`): **fail closed -> `speaker=None`** + record `review_reason=f"Ambiguous speaker: {label}"` (unless disambiguated by explicit `--attribution` or safe unit-ID rule — see Section 5 Open Questions).
          - If `len(distinct_entity_ids) == 1`: resolve `speaker = eid` and pass `speaker=eid` to `Assignment.add(...)`, which automatically populates `speakers[eid]` (`en`, `pronoun`, `self_ref_style`, `tone`, `calls_yuuki`, `tl_guidance`), activates speaker-scoped Yuuki-address masks (`self._addresses[eid]`), and enables `masking.py` self-reference waivers!
          - If `len(distinct_entity_ids) == 0` (generic NPC like `おじさん`, `魔物`, `団員`): keep `speaker=None` cleanly without inventing a voice.
     4. **Read-only speaker display label (`who`) on EVERY dialogue line:**
        - Every `dialogue` line in the worker packet carries `"who": "<speaker_label>"` (raw JP nameplate, or `f"{label} ({en})"` if resolved) so the translator ALWAYS sees who is talking (even for `おじさん`, `ミミ・イロハ`, `ヒーローさん？`, `？？？`) while `role == "label"` handles translating the nameplate record itself.
3. **Unmasked `term_rules` Forwarding:**
   - Mirror Mimi PR #23 (`src/mimi/glossary/assignment.py`): for every unmasked term in `packet["terms"]` whose glossary entry has `avoid` (especially `enforce == "error"`), include compact `avoid` / `enforce` / `plural_en` metadata in the packet so `worker.py step` catches forbidden spellings immediately on the worker side!
4. **Episode & Arc Context:**
   - Include read-only `meta` (`title`, `subtitle`, `summary`) in each ADV packet and optional read-only `arc_overview` (episode IDs + titles/summaries across the episodes in the run) so multi-episode runs like `1419001–1419004` and `5222000–5222007` maintain coherent story terminology and tone across episodes.

---

## 5. Open Design Trade-offs for Smart Agent Critique

Smart Agent is explicitly invited to evaluate, push back on, or improve any of these four trade-offs before/during implementation:

1. **Unique `context_gated` characters & unique nicknames on speaker nameplates:**
   - In Glossary v4, some single-character entries (e.g. `ユキ`) have `mode == "context_gated"` solely to avoid false masking in prose ("snow"), yet as a speaker nameplate they map to only 1 active character. Similarly, `シュテッヒパルム` is a unique nickname (`entity_id=1055`, Anna) observed as a speaker in `1132001` (`44b38143`).
   - *Question:* Should `resolve_adv_speaker()` accept unique single-entity `characters` regardless of prose `mode` (since cross-entity ambiguity is already checked across ALL active characters), and should it also resolve unambiguous single-entity `nicknames` with no `speaker_hint`? Inspect live `C:\[Gacha]\PriconneRe-TL\docs\glossary\characters.json` & `nicknames.json` to decide the cleanest zero-false-positive rule.
2. **Character-story (`1XXX00Y`) disambiguation for `リン` / `マホ`:**
   - When `resolution` from `master_cdb_derived.db` is available and an episode is a character bond story (`1125001` -> unit `112501` = Rin Deremas `1191`; `1393001` -> unit `139301` = Maho GuP `1192`), should we leave cross-entity collisions strictly unvoiced (safest, zero false attribution if base Maho cameoed in `1393001`) or allow starring-unit disambiguation? Default lean recommendation: **keep cross-entity collisions strictly unvoiced** unless `--attribution` is supplied, and clearly note the trade-off.
3. **Worker Agent auto-running `story.bat apply --run <run>` vs Host Option `2`:**
   - Mimi's `PROMPT.txt` instructs the Agent to run `"<root>\mimi.bat" auto-collect-apply --dispatch-id <run>` automatically when `Ready for collection` (0 holds), while stopping without applying on holds. Should Misora's Agent `PROMPT.txt` mirror Mimi (auto-run `story.bat apply --run <run>` on 0-hold completion) OR stop and let the user click Option `2` in `story.bat` (keeping the Agent strictly confined to `exchange/<run>/`)? Weigh sandbox safety vs zero-click convenience and pick the cleanest contract.
4. **Placeholder token wire format in `worker.py`:**
   - Keeping verbatim `[[G_F_1001]]` / `[[G_M_1001:san]]` (simpler, matches Desktop Glossary v4, zero alias mapping) vs Mimi-style `[[1]]` wire aliases (shorter tokens). Default lean recommendation: **keep verbatim `[[G_...]]`** with the `tok` legend unless you see a concrete token-corruption risk in stories.

---

## 6. Verification & Real-Program Pilot Plan (Single Pass for Chores Agent After Smart Agent Stops)

Smart Agent stops after core implementation + 1× BOM-safe in-memory `compile()` check (`py -3.12 -B -W error::SyntaxWarning`, zero `.pyc`). Then Chores Agent executes ONE consolidated verification pass:

1. **Real-CDN Disposable Pilot (Primary — Owner's Actual Targets):**
   - **Kururu Character Story (`1419001–1419004`):**
     - Run auto-discovery + `new --arc 1419 --via agent` (with real read-only `master_cdb_derived.db` and live `PriconneRe-TL/docs/glossary/`).
     - Inspect generated `story_dashboard.html` and `packets/1419001.json`: verify `クルル`, `ミミ`, `イロハ` resolve to real Glossary v4 `speakers` voice profiles; verify `ミミ・イロハ` and `ヒーローさん？` stay safely unvoiced with read-only `"who"` preserved; verify Box 0 `meta` & `arc_overview` are present.
     - Exercise `worker.py batch` -> `worker.py step _out.json` including: (a) natural 1st-person self-reference elision (`クルル` -> `"I"`) passing cleanly without false mask hard-reject, (b) deliberate bad tag / JP leak / `avoid` violation caught by `worker.py step` exit 5 and fixed on retry, (c) per-slot hold advancing cleanly to `rem == 0`, (d) stray `.py` blocked by `check_job_hygiene`, (e) host `apply` -> `DEF-01` reopen -> `undo` -> edited-output `undo` refusal.
   - **104 Event Story M.I.C (`5222000–5222007`):**
     - Verify `--arc 5222` / `5222000-5222007` expansion, multi-episode `arc_overview`, multi-chunk `worker.py batch`/`step` with 3-line `prev` continuity context, offline `apply` after DB removal, and clean `undo`.
   - **Track 2 Regression Pilot (`LipSync` + `Movie`):**
     - Verify `love_1812` (`--type lipsync`, mixed breaks preserved, dummy `home_1001` skipped) and `movie_900672401` (`--type movie`, exact `float32` timings + `.review.json` cue diagnostics) still work cleanly through the new `worker.py` + dashboard + `apply` + `undo` pipeline, plus `--no-db` and ZIP `collect`.
2. **Lean Automated Tests & Full CI Gate:**
   - Update `tests/test_story_workflow_headless_contract.py` (pure stdlib, keeping **43 Hosted CI suites** intact, zero hardcoded personal paths).
   - Run exact 43-suite headless CI invocation (`0` failures, `0` errors), BOM-safe in-memory compile across all tracked `.py`, Rule 22 check (`import core`, `import core.story_workflow`, `import core.story_dashboard` -> zero `tkinter`/`UnityPy`), changed-file personal-path scan, N-4 regeneration + `--check`, and `0` `.pyc` files.
3. **Commit, Push & Report:**
   - Push `feat/story-cli-mimi-ux-lore` to `origin` and publish verification report to `ImaterialC/A` `Misora/Reports/2026-12-24_Story_CLI_Mimi_UX_Lore_Verification_Report.md`.
