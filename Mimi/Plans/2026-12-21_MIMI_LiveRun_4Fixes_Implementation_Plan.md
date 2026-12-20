# Implementation Plan: Live-Run Production Fixes (4 Items)

- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `e747c8ca44d37d558028552bd5abd8200911a40b`
- **Date:** 2026-12-21
- **Status:** Plan awaiting user approval (no source edits made yet)

## Goal Description

Fix 4 concrete production issues exposed during the first live run of `ImaterialC/Leave-it-to-Mimi`:

1. **Standardize Skill Effects XUAT regex output to match `PriconneRe-TL`** (`KururuX.txt`, `AlmondEye.txt`, `DaringTact.txt`, `GoldenShip.txt`):
   - Replace the 80-character `SKILL_NUMBER_CAPTURE` regex with `(\d+)`.
   - Emit unquoted RHS `r:"^...$"=...` in `format_xuat_regex_line()` unless quoting is strictly required (when RHS contains `"` or starts with `r:`/`sr:`).
   - Emit clean `$1`, `$2`, ... in compiled replacements (using `${n}` only when immediately followed by an ASCII digit `0-9`), and auto-refresh cached `state.json` patterns/rules so the 6 already-verified Hiyori/Yui rules upgrade automatically on the next export/sync.
2. **Fix leading tab/whitespace leak on exported literal keys**:
   - Observed in `0_MasterDB/Caravan.txt` line 89 (`\t平凡な未鑑定トレジャーを2個獲得する。=...`) and 85+ other active `decoded_jp` rows with leading/trailing `\t`, ` `, or `\u3000`.
   - Trim outer `.NET` whitespace on encoded literal keys in `escape_xuat_field(..., is_key=True)` before reserved-prefix validation so exported keys are clean and still match both raw and untrimmed game strings via XUnity's 4-form `Trimmed`/`TrimmedAndCollapsed` lookup.
3. **Eliminate sparse 1-line `Units/*.txt` files & deliver cohesive per-character progress in `auto_start()`**:
   - Observed in live run 1: 15 sparse 1-line `0_MasterDB/Units/<Variant>.txt` files spawned solely from auto-materialized `glossary_v3_deterministic` unit names, while `auto_start()` packed 3 alphabetical `Caravan` packs + 1 stray Hiyori/Yui skill pack.
   - Fold standalone `glossary_v3_deterministic` unit names into `0_MasterDB/Z_Shared.txt` until the character has real non-deterministic ordinary translations or verified skill effects (auto-pruning existing 1-line unit files as orphans on next apply).
   - Make `auto_start()` prioritize playable characters cohesively (in-progress units first, then ascending `unit_id`; per-unit category order `Character -> Skills -> UniqueEquipment -> HomeScreen -> GuildHouse`; pair ordinary packs with all single-unit + shared skills owned by those character(s)) before falling back to `Caravan`/catalogs.
4. **Eliminate CLI ping-pong for Agent mode**:
   - Keep `MODE: TRANSLATION ONLY` during the `next-pack` / `save-pack` loop and keep manual edits to `PriconneRe-TL` strictly forbidden.
   - Once `next-pack` reports `Ready for collection`, instruct the Agent in `agent_job.prompt()` to run `"<project_root>\mimi.bat" auto-collect-apply` as its final step and report applied files/entries and Undo `run_id`.

---

## Key Design Decisions & Live-Run Edge Cases

1. **`0_MasterDB/Z_Shared.txt` vs. `0_MasterDB/UnitNames.txt` (Recommendation: `Z_Shared.txt`)**
   - Live inspection of `0_MasterDB/Z_Shared.txt` shows ~360 deterministic `unit_data.unit_name` rows (shared across enemy/story/unit tables) already live in `Z_Shared.txt` under `// --- unit_data.unit_name ---`, while only ~15 single-unit variant names leaked into 1-line `Units/<Variant>.txt` files.
   - Folding standalone `glossary_v3_deterministic` single-unit names into `Z_Shared.txt` keeps all untranslated character names in one file, preserves XUAT descending load order (`Z_Shared.txt` loads first, before `Units/`), promotes the unit name back into `Units/<Unit>.txt` automatically once the unit has real translations or verified skills, and auto-prunes the 15 existing 1-line `Units/*.txt` files as orphans on the next `auto-collect-apply`.
2. **`auto-collect-apply` on `Needs clarification` (holds)**
   - Recommended default: instruct the Agent to run `mimi.bat auto-collect-apply` **only** on `Ready for collection` (0 pending, 0 holds), and stop without applying on `Needs clarification` (holds).
   - Rationale: `auto_collect_apply()` auto-closes Agent runs when recovering partial checkpoints/holds (`should_close`), which forfeits `mimi dispatch --reopen-hold` on that run. Stopping before apply preserves the owner's choice between reopening holds vs. running Option 2 (`Collect & Apply`) for partial recovery.
3. **Cached `data/skill_effects/state.json` & `_SKILL_SAMPLES_A/B`**
   - Changing `SKILL_NUMBER_CAPTURE` to `(\d+)` requires updating decimal/comma sample strings (`"56.7"`, `"1,234"`, `"12.5"`, `"5,678"`) in `src/mimi/skill/compiler.py` (`_SKILL_SAMPLES_A/B`) and `"３，４５６"` in `tests/test_m_skill_01_slice1b.py` to pure integer strings.
   - Because `data/skill_effects/state.json` already caches 6 `VERIFIED` Hiyori/Yui rules in the old format and `sync_skill_state()` skips rebuilding on unchanged DB SHA, both `state.py` (cache-hit refresh + live-pattern bootstrap index) and `exporter.py` (re-deriving `compiled_rules` from `en_text` + `compile_patterns`) will auto-upgrade cached rules without requiring a manual reset.

---

## Proposed File Changes

### Component 1: XUAT Codec & Skill Effects Regex Standardization
- `src/mimi/xuat/patterns.py`: Set `SKILL_NUMBER_CAPTURE = r"(\d+)"`; in `build_skill_action_regex()`, emit `$g` unless next char is ASCII `0-9` (`${g}`).
- `src/mimi/xuat/codec.py`:
  - `format_xuat_regex_line()`: emit unquoted RHS `r:"^...$"=...` unless `'"' in enc_rep` or `enc_rep.startswith(f"{k}:")`.
  - `escape_xuat_field(..., is_key=True)`: trim outer `.NET` whitespace via `strip_dotnet_whitespace(text)` before empty/reserved-prefix checks (Item 2).
- `src/mimi/xuat/lookup_forms.py`: Export `strip_dotnet_whitespace(text: str) -> str` (alias of `_dotnet_strip`).
- `src/mimi/skill/compiler.py`: Replace decimal/comma entries in `_SKILL_SAMPLES_A/B` with integers; add `format_dotnet_group_ref(group, next_char)` and use it in `en_to_dotnet_replacement()` and `render()`.
- `src/mimi/ops/protocol.py`: Align `check_skill_answer()` `.NET` replacement builder with `$n` / `${n}`-before-ASCII-digit.
- `src/mimi/skill/state.py`: Auto-refresh stale cached `compile_patterns[i]["pattern"]` and `VERIFIED` `compiled_rules` on DB-SHA cache hit in `sync_skill_state()`; compute live pattern from `(literals, groups)` in `bootstrap_from_managed_tree()`.

### Component 2: Sparse Unit Files & Cohesive Per-Character `auto_start()`
- `src/mimi/xuat/ownership.py`: Track `is_deterministic_only` on `RoutedItem`; accept `populated_skill_units: set[int] | None = None` in `resolve_corpus_ownership()`; re-route `Units/<Unit>.txt` files containing only `glossary_v3_deterministic` items (and no verified single-unit skills) into `Z_Shared.txt` and remove them from `plan.all_active_target_files`.
- `src/mimi/xuat/exporter.py`: Load `skill_state` before `resolve_corpus_ownership()` to pass `populated_skill_units`; re-derive `compiled_rules` from `en_text` + `compile_patterns` on export (with fallback to stored rules); decode skill rule RHS via `parse_xuat_line(rline, 1).decoded_value` for guard checks.
- `src/mimi/workpack/splitter.py`: Add optional `unit_first: bool = False` and `priority_unit_ids: Sequence[int] | None = None` to `split_workpacks()` with per-unit category order `Character -> Skills -> UniqueEquipment -> HomeScreen -> GuildHouse` and catalog fallback after playable units.
- `src/mimi/skill/workflow.py`: Add optional `priority_unit_ids` and `exclude_group_ids` to `build_skill_workpacks()`; when `unit_ids` is specified, pack a targeted character's single-unit and shared skills together in one pack (up to `pack_size` / `SKILL_PACK_MAX_JP_CHARS`) instead of force-flushing between single and shared.
- `src/mimi/ops/auto_flow.py`: In `auto_start()`, compute `in_progress_units` (units with existing verified skills or non-deterministic Mimi ordinary translations), pass `unit_first=True` + `priority_unit_ids` when `categories is None`, pair `ord_packs` unit IDs into `build_skill_workpacks()` (with priority-ordered fallback if those units have no remaining pending skills), and pass `project_root=cfg.project_root` to `agent_job.prompt()`.

### Component 3: Eliminate Agent CLI Ping-Pong
- `src/mimi/ops/agent_job.py`: Add `project_root: Path | None = None` (default `repo_root()`) to `prompt()`, `publish()`, and `format_handoff()`; keep `MODE: TRANSLATION ONLY` and forbid manual `PriconneRe-TL` edits; add Step 4 instructing the Agent to run `"<project_root>\mimi.bat" auto-collect-apply` (noting PowerShell `& ` prefix) on `Ready for collection` and report applied files/entries and Undo `run_id`; stop without applying on `Needs clarification` (holds), blockers, or session limits.
- `src/mimi/ops/wizard.py`: Pass `project_root=cfg.project_root` to `agent_job.publish()`, `prompt()`, and `format_handoff()`.
- `src/mimi/ops/dashboard.py`: Pass `project_root=cfg.project_root` to `agent_job.prompt()`, and update Agent card footer note.

### Component 4: Minimal Synthetic Test Alignment
- `tests/test_phase6_regressions.py`: Update old 80-char `SKILL_NUMBER_CAPTURE` assertions and `"Translated skill ${1}"` -> `"Translated skill $1"`; cover unquoted vs. `"`-quoted RHS in `format_xuat_regex_line()`.
- `tests/test_m_skill_01_slice1b.py`: Update `"３，４５６"` -> `"3456"` and expected `render()` output to `$1`/`$2`.
- `tests/test_unified_click_and_apply.py`: Update expected `en_to_dotnet_replacement()` output to `$1` (plus `${1}0` digit-boundary check).

---

## Verification Plan

### Smart Agent Stop Point
- Run `py -3.12 -m py_compile` on all changed `src/` files and stop (no mass test runs or source-repo docs).

### Remaining Verification Checklist (Chores Agent — Real-Program First)
1. **Real export/apply check on live `data/mimi.db` + `state.json`**: Verify `Units/Hiyori_100101.txt` & `Units/Yui_100201.txt` use `(\d+)`, unquoted RHS, `$1`/`$2`; verify `Caravan.txt` has zero leading `\t`; verify the 15 sparse 1-line `Units/*.txt` files are pruned as orphans and deterministic names live in `Z_Shared.txt`.
2. **Real `auto-start --mode agent --no-open` check**: Verify cohesive character-first pack selection (Hiyori `Character`/`Skills`/`UniqueEquipment` + Hiyori's remaining shared skills), inspect `PROMPT.txt` and `worker_dashboard.html`, then close the test dispatch cleanly.
3. **Targeted pytest run**: `tests/test_xuat_codec_and_forms.py`, `tests/test_phase6_regressions.py`, `tests/test_m_skill_01_slice1b.py`, `tests/test_unified_click_and_apply.py`, `tests/test_m_ops_01_dispatch_collect.py`.
4. **Hygiene check**: `config/default_config.json` unchanged, `SCHEMA_VERSION == "2"`, untracked local files untouched.
