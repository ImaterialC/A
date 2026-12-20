# Mimi Live-Run 4-Fixes Core Implementation Handoff

- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `e747c8ca44d37d558028552bd5abd8200911a40b`
- **Plan:** https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-21_MIMI_LiveRun_4Fixes_Implementation_Plan.md
- **Date:** 2026-12-21
- **Verification Completed:** `py -3.12 -m py_compile` passed (exit 0) on all 17 modified files. Runtime/live-program checks and pytest are intentionally deferred to Chores Agent.

## Changes

### 1. Standardized Skill Effects XUAT Regex Output (`PriconneRe-TL` Parity)
- `src/mimi/xuat/patterns.py`: Replaced 80-char `SKILL_NUMBER_CAPTURE` with `r"(\d+)"`; updated `build_skill_action_regex()` to emit `$N` by default and `${N}` only when followed by ASCII `0-9`.
- `src/mimi/xuat/codec.py`: Updated `format_xuat_regex_line()` to emit unquoted RHS `r:"^...$"=...` unless `"` appears in the replacement or it starts with `f"{k}:"` (preserving Kevga `RegexTranslation.cs` quote-slicing round-trip safety).
- `src/mimi/skill/compiler.py`: Updated `_SKILL_SAMPLES_A/B` to integer-only strings matching `(\d+)`; added `format_dotnet_group_ref()` and wired it into `en_to_dotnet_replacement()` and `render()`.
- `src/mimi/ops/protocol.py`: Aligned `check_skill_answer()` `.NET` replacement generation with `$N` / `${N}`-before-ASCII-digit.
- `src/mimi/skill/state.py`: Added `_refresh_cached_skill_patterns()` on DB-SHA cache hit in `sync_skill_state()` and live `(literals, groups)` pattern derivation in `bootstrap_from_managed_tree()`.
- `src/mimi/xuat/exporter.py`: Re-derives `compiled_rules` from `en_text` + `compile_patterns` on export (with stored-rule fallback) so the 6 already-verified Hiyori/Yui rules upgrade automatically on the next apply; decodes skill rule RHS via `parse_xuat_line()` for guard checks.

### 2. Leading Tab / Outer Whitespace Normalization on Exported Literal Keys
- `src/mimi/xuat/lookup_forms.py`: Exported `strip_dotnet_whitespace()` (alias of `_dotnet_strip`).
- `src/mimi/xuat/codec.py`: Updated `escape_xuat_field(..., is_key=True)` to strip outer `.NET` whitespace before empty-key and reserved-prefix checks, preserving internal whitespace and 4-form XUnity matching.

### 3. Eliminate Sparse 1-Line `Units/*.txt` Files & Cohesive Per-Character `auto_start()`
- `src/mimi/xuat/ownership.py` & `src/mimi/xuat/exporter.py`: Tracked `is_deterministic_only` on literal `RoutedItem`s and passed `populated_skill_units` from `skill_state` into `resolve_corpus_ownership()`. Standalone `glossary_v3_deterministic` unit-only files (no real ordinary translations and no verified single-unit skills) now fold into `0_MasterDB/Z_Shared.txt` and auto-promote into `Units/<Unit>.txt` once real content exists.
- `src/mimi/workpack/splitter.py`: Added optional `unit_first: bool = False` and `priority_unit_ids` to `split_workpacks()` with per-unit category order `Character -> Skills -> UniqueEquipment -> HomeScreen -> GuildHouse` and catalog fallback after playable units.
- `src/mimi/skill/workflow.py`: Added `priority_unit_ids` and `exclude_group_ids` to `build_skill_workpacks()`, and packed targeted character single-unit + shared skills together cohesively up to `pack_size` / `SKILL_PACK_MAX_JP_CHARS`.
- `src/mimi/ops/auto_flow.py`: Updated `auto_start()` to prioritize in-progress characters first, pass `unit_first=True` when `categories is None`, and pair `ord_packs` unit IDs into `build_skill_workpacks()` (with priority-ordered fallback).

### 4. Eliminate Agent CLI Ping-Pong
- `src/mimi/ops/agent_job.py`: Added `project_root` parameter (default `repo_root()`) to `prompt()`, `publish()`, and `format_handoff()`; kept `MODE: TRANSLATION ONLY` and forbidden manual `PriconneRe-TL` edits; added Step 4 instructing the Agent to run `"<project_root>\mimi.bat" auto-collect-apply` (noting PowerShell `& ` prefix) on `Ready for collection` and report applied files/entries and Undo `run_id`, while stopping without applying on `Needs clarification` (holds).
- `src/mimi/ops/wizard.py`, `src/mimi/ops/dashboard.py`, `src/mimi/ops/auto_flow.py`: Propagated `project_root=cfg.project_root` and updated Agent handoff/dashboard footer text.

### Minimal Synthetic Test Alignment
- `tests/test_phase6_regressions.py`, `tests/test_m_skill_01_slice1b.py`, `tests/test_unified_click_and_apply.py`: Updated old 80-char capture / `${1}` assertions and added quoted-vs-unquoted RHS coverage.

## Test Focus

1. **Real-Program Live Apply (`mimi.bat auto-collect-apply` on live `data/mimi.db` + `data/skill_effects/state.json`)**:
   - Verify `PriconneRe-TL/src/BepInEx/Translation/en/Text/0_MasterDB/Units/Hiyori_100101.txt` and `Yui_100201.txt` now emit clean `(\d+)`, unquoted RHS (`=Cast time:...` / `=►...`), and `$1`, `$2`, ... (no `${n}` unless before ASCII `0-9`).
   - Verify `0_MasterDB/Caravan.txt` line `平凡な未鑑定トレジャーを2個獲得する。=...` has zero leading `\t`.
   - Verify all 15 sparse 1-line `Units/<Variant>.txt` files are pruned as orphans and their deterministic names live in `0_MasterDB/Z_Shared.txt`.
2. **Real-Program Cohesive Dispatch (`mimi.bat auto-start --mode agent --no-open`)**:
   - Verify Hiyori (`100101`) is selected cohesively (`Character`, `Skills`, `UniqueEquipment` + Hiyori's remaining shared skills) instead of `Caravan`.
   - Verify generated `PROMPT.txt` and `worker_dashboard.html` contain `MODE: TRANSLATION ONLY`, quoted `"D:\Leave-it-to-Mimi\mimi.bat" auto-collect-apply` on `Ready for collection`, and stop-without-apply on `Needs clarification`.
   - Close the test dispatch cleanly (`mimi.bat dispatch --close <run_id> --yes`) afterward.
3. **Targeted Pytest & Edge Cases**:
   - `py -3.12 -m pytest tests/test_xuat_codec_and_forms.py tests/test_phase6_regressions.py tests/test_m_skill_01_slice1b.py tests/test_unified_click_and_apply.py tests/test_m_ops_01_dispatch_collect.py`
   - Edge cases: RHS containing `"` stays quoted; `${1}0` stays braced before ASCII digits; internal tabs in literal keys preserved; `auto_sync` refreshes `data/skill_effects/state.json` cached `pattern` + `compiled_rules`.

## Remaining Chores

- Run real-program checks (items 1 & 2 above) and targeted pytest suite (item 3 above) — currently **unverified** beyond `py_compile`.
- Verify `config/default_config.json` unchanged, `SCHEMA_VERSION == "2"`, and untracked local files (`Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `update_docs.py`, `local_config.json`) untouched.
- Commit and push `Leave-it-to-Mimi` changes after verification passes.
