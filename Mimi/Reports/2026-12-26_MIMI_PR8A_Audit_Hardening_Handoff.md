# Leave-it-to-Mimi — PR 8A Audit Hardening Handoff (Segments 1 & 3)

**Date:** 2026-12-26  
**Branch:** `fix/audit-p8a-global-glossary-skills` @ `afc7b9c63283b8e220e00ad1603dbaaecdeec587` (branched from `main` @ `a19d4de507f65251ac5547268fae360da0a766d1`)  
**Scope:** Dual-AI audit synthesis Segment 1 (Global MasterDB & Glossary v4 cache/WAL integrity) and Segment 3 (Skill Effects metadata, balance-patch state machine, compiler, collisions, assembly & audit).  
**Status:** Core implementation complete and syntax-verified via `py -3.12 -m py_compile`; runtime/pytest verification and regression test authoring intentionally deferred to Chores Agent.

---

## 1. Changes

### Segment 1 — Global MasterDB & Glossary v4 Integrity
- **`src/mimi/extract/global_masterdb.py`** (`import_global_masterdb`)
  - Replaced premature `eligible.append(row)` with a post-gate `propagation_pool`: rows rejected by `exclude_entries`, `exclude_fields`, `check_global_quality_exclusion()`, or `skip_semantic_drift` can no longer receive propagated EN via `propagate_shared_keys=True`.
  - Added per-target `check_global_quality_exclusion()` filtering across all `raw_targets` after group newline policy/boss formatting so target-specific rules (e.g., `missing_popup_newlines`, `crushed_extended_ellipsis`) cannot be bypassed by propagation from a non-popup sibling.
  - Hardened `stale_global_eids_to_clear` via `_mark_stale_if_global()` so previously imported non-`APPROVED` `global_masterdb` rows are cleanly reverted when rejected individually (even if a clean sibling exists), when a field is added to `exclude_fields`, when a target fails target-specific quality checks, or when all PK candidates in a group are vetoed by quality/drift; also excluded `stale_global_eids_to_clear` rows from falsely triggering non-protected `divergent_prot` blocks against clean siblings.
- **`src/mimi/glossary/units.py`** (`_validate_readonly_db`, `_open_readonly_db`, `load_or_build_resolved_snapshot`)
  - Recomputed and verified `_compute_snapshot_sha256(candidate.to_raw_dict()) == candidate.snapshot_sha256` before accepting `resolved_units_*.json` cache hits; corrupt/tampered cache files trigger a clean rebuild and are skipped during prior-snapshot diffing.
  - Aligned `_open_readonly_db()` with `mimi.extract.readonly` (`SQLITE_HEADER`, non-symlink regular file, `detect_sidecars()` rejection of `-wal`/`-shm`/`-journal`, and `mode=ro&immutable=1` URI) and enforced `_validate_readonly_db()` at the entry of `load_or_build_resolved_snapshot()` so uncheckpointed WAL frames cannot alias an unchanged main-file `db_sha256` even on cache-hit paths.
- **`src/mimi/glossary/staged.py`** (`_check_glossary_pins`, `_is_valid_revision_dir`, `stage_and_activate_glossary`, `load_active_glossary`)
  - Verified existing `target_rev_dir` tree SHA-256 and `require_valid_tree()` before reusing it; on corruption/mismatch, atomically quarantines and replaces `target_rev_dir` from the validated staging copy and verifies post-install integrity before switching `active.json`.
  - Enforced `pinned_revision` (and `pinned_tree_sha256`) on `load_active_glossary()` fast-path cache hits as well as `allow_stage=False` loads.

### Segment 3 — Skill Effects Metadata, Balance-Patch State Machine & Compiler/Assembly
- **`src/mimi/skill/metadata.py`** (`format_const_number`, `_extract_single_popup_facts`)
  - Fixed `target_count = 99` AoE range false positives based on live MasterDB semantics (see §2 Empirical Findings): preserved genuine front (`target_area=1`) & omnidirectional (`target_area=2`) AoE range tags while suppressing `target_area not in (1, 2)` under `target_count == 99` (e.g., `102100201`/`102100202` `味方全体`), explicit single-target (`単体`) / full-field (`全体`) / reactive mark (`action_type=35`) clauses without `範囲`, visible follow-ups inheriting a visible non-header single-target parent (`target_count <= 1`, e.g., `u107901` slots 2/4/6/8 and `140100109`), and unsafe hidden `range` routing.
  - Replaced `:g` formatting in `format_const_number()` with `math.isfinite` + `Decimal` fixed-point formatting to eliminate 6-sig-fig truncation and scientific notation.
- **`src/mimi/skill/state.py`** (`fold_verified_constants_for_ready_popups`, `_group_ready_popups`, `sync_skill_state`, `bootstrap_from_managed_tree`, `audit_skill_state`, `reset_bad_skill_groups`)
  - **Balance-patch retryability (`S3-01`):** Preserved `assembly_mode="clause_v1"`, `clause_en`, `origin`, `prior_en`, and `reassembly_pending=True` across transient `.NET` verifier outages; updated `sync_skill_state()` fast-skip and reassembly eligibility so both normal (`force=False`) and forced (`force=True`) syncs after host recovery complete with 0 LLM calls. Recorded `reassembly_error` cleanly on collision/verification failures and cleared pending flags on success.
  - **LF-divergent shared-cluster initial coverage:** Collected distinct `initial`/`retry` compiled shapes across all cluster members (not only `members[0]`) in both `_group_ready_popups()` and `fold_verified_constants_for_ready_popups()`, appending `extra_lookup_sha256s` to `jp_text_sha256` only when extra member forms exist (0 hash churn for non-divergent groups).
  - **Audit & reset hardening:** Excluded interval/delay/cooldown wording (`every 1.8s`, `per`, `after`, `delay`, `cooldown`) from `div10_duration` extraction; used `format_skill_number()` instead of `:g`; expanded `_SKILL_ENUM_LEAK_RE` and `_SKILL_VAGUE_RANGE_RE` (and fixed `vis_spatial` check to `any(not ...)` matching `vis_durs`); set `assembly_version = 0` and cleared `reassembly_pending`/`reassembly_error` in `reset_bad_skill_groups()` and `legacy_whole` transitions.
- **`src/mimi/skill/workflow.py`** (`compile_group_en_from_state_record`, `_check_global_skill_collisions`, `commit_skill_answers`)
  - Failed closed in `_check_global_skill_collisions()` when an identical compiled regex pattern is owned by two distinct group IDs (`pattern_owners: dict[str, set[str]]`), and checked all cross-group owner pairs in skeleton buckets.
  - Passed `expected_counts=Counter(primary_groups)` to `en_to_dotnet_replacement()` and cleared `reassembly_pending`/`reassembly_error` on manual commit.
- **`src/mimi/skill/compiler.py`** (`_RAW_DOTNET_CAPTURE_RE`, `en_to_dotnet_replacement`, `compile_skill_en_to_rules`)
  - Made `_RAW_DOTNET_CAPTURE_RE` escape-aware (`(?<!\$)(?:\$\$)*\$(?!\$)(?:\{\d+\}|\d+)`) so escaped literal `$$5` / `$$1` passes validation while raw `$1` / `${1}` / `$$$1` remains blocked.
  - Upgraded placeholder validation from `set` to `Counter` multiplicity checks (rejecting missing, unexpected, and duplicate placeholder occurrences; supporting backrefs via `expected_counts`).
- **`src/mimi/ops/protocol.py`** (zero `mimi.*` imports preserved; stdlib `math` added)
  - Updated `RAW_DOTNET_CAPTURE_RE` to the same escape-aware pattern and made `_mechanical_normalize()`'s skill `$N -> {N}` normalization preserve `$$` pairs.
  - Fixed `format_skill_number()` `:g` 6-sig-fig truncation / scientific notation using `math.isfinite` + `f"{rounded:.4f}".rstrip("0").rstrip(".")`.
  - Fixed `inspect_jp_duration()` mixed dynamic+literal contradiction blind spot (e.g., `{0}秒間、20秒間` vs DB `18` now returns `contradiction`).
  - Made `_insert_metric_tags()` suffix-aware via `_TRAILING_METRIC_PAREN_RE` so partial/stale trailing tags are replaced cleanly (`(18s)` -> `(18s, 300 radius)`, never `(18s) (18s, 300 radius)`) and mid-sentence occurrences do not suppress trailing tags.
  - Fixed `assemble_popup_v2()` header punctuation normalization (`When is this?` -> `When is this:`, `Do not move!` -> `Do not move:`, preserving `...` instead of stripping it).
  - Upgraded `check_skill_answer()` and `_merge_skill_clause_replies()` to `Counter`-based placeholder multiplicity checks.

---

## 2. Empirical Findings & Pushback (Live `master_cdb_derived.db` & `PriconneRe-TL`)

### A. `target_count = 99` AoE Range Semantics (`src/mimi/skill/metadata.py`) — Nuanced Fix (Pushback on Blanket `target_area=1` / `99` Rejection)
Probing all **9,223 playable `skill_action` rows** in `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (1,020 visible range candidates) revealed a critical nuance in the GPT S3-02 finding:
- **`target_count = 99` IS Priconne's standard "unlimited targets in AoE range" sentinel** (all 1,020 local-range AoE rows use `target_count = 99`; finite counts `2..5` use `target_range = 2160`/`-1`).
- **`target_area = 1` means front-direction AoE (`前方範囲`), NOT single-target** (`target_area = 2` = around/both-sides AoE; `target_area = 3` = full battlefield `全体`). Out of 374 visible `(target_area=1, target_count=99)` rows, **344 explicitly say `範囲`** and 25 more are genuine front-AoE DoTs/debuffs/headers. Rejecting `target_count=99` or `target_area=1` would have dropped ~1,012 legitimate AoE range tags.
- **Actual false-positive rows in all 1,020 (exactly 8 rows):**
  1. `107900102/04/06/08` (`u107901` Tamaki Summer UB, `敵単体の物理防御力を{0}ダウン`) and `140100109` (`敵単体の被クリダメを{0}％アップ`) — all 5 have explicit `単体` JP AND `depend_action_id` pointing to a **visible non-header single-target parent** (`target_count=1`), whereas the 205 genuine AoE rows with `target_count=1` parents all point to **hidden** center-selector actions (and `141000208` points to a visible `header` action `141000207`).
  2. `102100201` & `102100202` (`味方全体の物理/魔法防御力を{0}アップ`, `target_area=3`, `target_count=99`, `target_range=200`) — full-field party buffs with bogus `200` range.
  3. `131100301` (`action_type=35`, `自分を攻撃した敵にネバネバを１つ付与する`, `target_range=750`) — reactive counter-seal on attackers, not spatial AoE.
- The implemented gate suppresses all 8 false positives while keeping all 1,012 genuine local AoE range facts and preserving backward compatibility with existing `test_pr6b_skill_clauses_v2.py` (`target_count=2, target_area=3`).

### B. `SKILL_NUMBER_CAPTURE = r"(\d+)"` (`src/mimi/xuat/patterns.py`) — **Pushback (Keep Unchanged)**
Empirical verification against both `master_cdb_derived.db` and `PriconneRe-TL`:
- **100% reference parity:** `772 / 772` capture groups across `PriconneRe-TL/src/BepInEx/Translation/en/Text/0_MasterDB/Units/*.txt` are strictly `(\d+)` (0 decimal, comma, or negative captures).
- **Miyako `30.1` (`100701104`, `100701202`, `100702202`):** Unity's runtime popup formatter rounds `{0}` to an integer (`CeilToInt`/`FloorToInt`), which is why `Miyako_100701.txt:104, 106, 108` uses `自分の回避を(\d+)アップ` and why `metadata.py:86` excludes `30.1` only from *compile-time constant folding* (not from `(\d+)` capture).
- **Zero `{0}秒` placeholders** exist across playable `skill_action` descriptions; all other 52 fractional DB rows are `action_type=16` TP per-level scalers formatted as integers at runtime.
- Keeping `SKILL_NUMBER_CAPTURE = r"(\d+)"` preserves `SYSTEM_LEDGER.md` & legacy regression contracts (`test_phase6_regressions.py:134-137`) and avoids over-matching punctuation or breaking collision disjointness.

---

## 3. Verification Status & Remaining Verification Checklist (Chores Agent)

### Completed (This Session)
- `py -3.12 -m py_compile` passed (exit 0) on all 8 touched Python files.
- Verified zero `mimi.*` imports in `src/mimi/ops/protocol.py`.
- Verified `config/default_config.json`, `src/mimi/xuat/patterns.py`, `format_record_key()`, and all live data files remain untouched.

### Unverified / Remaining Chores (Author Regression Tests & Run Suites)
1. **Run existing pytest suite** (especially `test_glossary_v4_core.py`, `test_pr4b_minigames_and_final_capture.py`, `test_pr5a_bossdesc_formatter.py`, `test_pr5b_deterministic_materializer.py`, `test_pr6b_skill_clauses_v2.py`, `test_skill_constant_folding.py`, `test_m_skill_01_slice1b.py`, `test_worker_protocol_v2.py`) under Python 3.12 on Windows (with `.NET` host enabled).
2. **Segment 1 regression tests:**
   - `global_masterdb.py`: shared-key `propagate_shared_keys=True` with (a) `skip_semantic_drift=True` + clean sibling, (b) `check_global_quality_exclusion` on source row + clean sibling, (c) target-specific `missing_popup_newlines` / `crushed_extended_ellipsis` on propagation target with no own Global EN row, and (d) `stale_global_eids_to_clear` reverting previously imported `global_masterdb` rows on drift, quality exclusion (with clean sibling present), and newly added `exclude_fields` (while never deleting `APPROVED` or protected human rows).
   - `glossary/units.py`: mutate each top-level payload collection in `resolved_units_*.json` without changing `glossary_sha256`/`db_sha256` -> assert rebuild; create WAL-mode DB with uncheckpointed frame (unchanged main DB SHA) -> assert `_open_readonly_db()` and `load_or_build_resolved_snapshot()` fail closed with `GlossaryV4Error(code="active_sidecars")`.
   - `glossary/staged.py`: corrupt an existing `revisions/<sha>/characters.json` and re-stage same source -> assert self-heal & valid `load_active_glossary(allow_stage=False)`; verify `pinned_revision` mismatch raises `GlossaryV4Error(code="pinned_revision_mismatch")` on both `load_active_glossary()` fast-path cache hits and `allow_stage=False`.
3. **Segment 3 regression tests:**
   - `skill/metadata.py`: `u107901` (`target_area=1, target_count=99, target_range=480, dep=single-target visible parent, desc=敵単体...`) -> no `range`; `140100109` -> no `range`; `102100201` (`target_area=3, target_count=99, target_range=200, desc=味方全体...`) -> no `range`; `131100301` (`action_type=35`) -> no `range`; genuine front AoE (`target_area=1, target_count=99, desc=範囲内の敵...`) and `141000208` (visible `header` parent) -> retains `range`; `format_const_number(123456.5) == "123456.5"` and `format_const_number(1000000.5) == "1000000.5"`.
   - `skill/state.py`: balance-patch `clause_v1` transient `.NET` outage (`NO_DOTNET_HOST`) -> persists `STALE` + `clause_v1` + `clause_en` + `reassembly_pending=True` -> host recovery -> **non-forced** (`force=False`) AND forced sync promote back to `VERIFIED` with 0 LLM calls and clear `reassembly_pending`.
   - `skill/state.py`: LF-divergent shared cluster where non-LF member sorts first (`rep = members[0]`) -> `compile_patterns` includes LF member's `initial` pattern; `audit_skill_state` ignores `every 1.8s` / `after 1.8s` for `div10`, catches `(2 range)` / `range of 2` / `target_area 1` enum leaks and `within the area` / `nearby` vague-range cases; `reset_bad_skill_groups` sets `assembly_version == 0` and clears `reassembly_pending`.
   - `skill/workflow.py`: `_check_global_skill_collisions()` fails closed on identical compiled regex owned by two distinct group IDs (both candidate-vs-verified and candidate-vs-candidate).
   - `skill/compiler.py` & `ops/protocol.py`: escape-aware `RAW_DOTNET_CAPTURE_RE` accepts `$$5`, `$$1`, `$ USD`, `$${1}` and blocks `$1`, `${1}`, `$5`, `$$$1`; `_mechanical_normalize` preserves `$$1`; `format_skill_number(123456.5) == "123456.5"`; `assemble_popup_v2` header `When is this?` -> `When is this:`, `Do not move!` -> `Do not move:`, `If low...` -> `If low...:`; `_insert_metric_tags` replaces trailing `(18s)` with `(18s, 300 radius)` without duplication and appends trailing `(18s)` even if `(18s)` appears mid-sentence; `inspect_jp_duration("{0}秒間、20秒間", 18)` returns `contradiction`; `Counter` placeholder multiplicity rejects duplicate `{1}` in `en_to_dotnet_replacement`, `check_skill_answer`, and `_merge_skill_clause_replies`, while accepting valid backref multiplicity.
   - Verify standalone `protocol.py` zero-`mimi` import test passes (`test_standalone_protocol_has_no_mimi_imports`).
