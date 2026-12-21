# MIMI Skill Constant Folding & `SKILL_NUMBER_CAPTURE` Revert — Core Implementation Handoff

- **Baseline Repo**: `ImaterialC/Leave-it-to-Mimi` `main` @ `f0c7418e1806cd8dfc20fe040d4e3d6fef973558`
- **Empirical Sources Audited (Read-Only)**:
  - `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (TruthVersion `10071810`, 2,452 `READY_FOR_1B` playable popups)
  - `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Character\*.txt` (1,350 regex rules)
- **Syntax Check**: `py -3.12 -m py_compile src/mimi/skill/metadata.py src/mimi/skill/compiler.py src/mimi/skill/state.py src/mimi/ops/protocol.py src/mimi/xuat/patterns.py` -> **PASS**

## Empirical Findings (MasterDB + PriconneRe-TL)

### Folded `action_type`s (Zero-Scaling Integer Constants)
Verified against live `PriconneRe-TL` rules with **0 literal mismatches** (requires positive integer base value; drops the stale `level_up_disp` empty check after confirming 50/50 exact literal matches and 0 mismatches on 97 zero-scale actions where Cygames left copy-pasted `level_up_disp` strings such as Arisa 450/720 TP, Misato 40 M.CRIT, Chika 50 P.CRIT, Labyrista 50/75 P.CRIT, Tomo 220 TP, Ninon 150/1000 TP, Yori 360 TP, Suzume 300 TP, Eriko 400 P.CRIT, Neneka 15 TP Boost field, ShizuruV 100 P.CRIT / 5 TP Boost field):
1. `action_type = 10` (Buff/Debuff: `v2 + v3 * lv` -> `v2` when `v3 == 0`)
2. `action_type = 16` (TP Charge/Loss: `v1 + v2 * lv` -> `v1` when `v2 == 0`)
3. `action_type = 38` (Aura Field: `v1 + v2 * lv` -> `v1` when `v2 == 0`)
4. `action_type = 72` (Damage Cut %: `v1 + v2 * lv` -> `v1` when `v2 == 0`)
5. `action_type = 96` (TP Regen Field: `v1 + v2 * lv` -> `v1` when `v2 == 0`)

### Explicitly Excluded Edge Cases
- **Non-integer zero-scale values (`val.is_integer()` guard)**: Miyako (`100701104`, `100701202`, `100702202`) has `action_type = 10`, `v2 = 30.1`, `v3 = 0` (`自分の回避を{0}アップ`), whereas `Miyako.txt` matches `(\d+)` (integer). Excluded from folding so rounding conventions are never guessed.
- **`action_type = 90` (EX+ secondary stat bonus)**: 27 zero-scale rows (`v3 == 0, v4 == 1`); 27/27 appear as `(\d+)` in `PriconneRe-TL` (0 literal confirmations), so kept dynamic.
- **`action_type = 1` (Damage)**: ATK-scaling (`v3`) plus 1 isolated row (`129310104`, `v1 = 5`); excluded.
- **`action_type = 102` (Per-hit damage ramp)**: Only 1 playable zero-scale row (`135500108`); kept dynamic for conservatism.

### Corpus Grouping & Slot-Precise Overlap Guard Impact
Naive folding without an overlap guard would introduce 51 regex overlap collisions (40 same-unit RF capped TP vs pre-261 scaling TP + 11 cross-unit constant vs dynamic `{0}`, e.g. Kyouka S2 `300` vs Neneka Summer EX+ `{0}`), which `_check_global_skill_collisions()` in `workflow.py` would hard-reject.

With the slot-precise overlap guard in `fold_verified_constants_for_ready_popups()` (unfolding only the specific constant occurrence(s) colliding against a dynamic `{0}` at the same numeric-run slot on the same non-numeric skeleton):
- **Before folding**: `1,345` groups (`1,257` single-unit, `88` multi-unit shared, `1,103` popups in shared), `3` pre-existing regex overlaps (`170101`/`105701`, `126901`).
- **After folding + overlap guard**: `1,372` groups (`1,293` single-unit, `79` multi-unit shared, `1,072` popups in shared), `711` popups folded (`1,146 / 1,201` constant occurrences folded, `55` unfolded solely for overlap safety), **`0` regex overlaps corpus-wide** (also resolves the 3 pre-existing overlaps by unifying Collab Djeeta `170101` with Djeeta `105701`).
- **Existing `data/skill_effects/state.json` (39 `VERIFIED` groups)**:
  - `23` unchanged (including Kyouka/NenekaS `sk_2249c1a2e67e` protected by the overlap guard).
  - `16` single-unit 1-to-1 groups (including Daring Tact `1413001`/`1413002`, Almond Eye `1411001`/`1411002`, Gold Ship `1410002`, Kururu X `1419002`/`1419003`, Akari Angel `1137002`/`1137012+1137212`, Yui, Akari, Kyouka `1036022`) qualify for deterministic 1-to-1 `VERIFIED` upgrade via `{k} -> const` + sequential renumbering + `.NET` batch verification.

### Pilot / Slice 1A & 1B Note
- `build_skill_inventory()` and `assemble_skill_popup()` remain untouched, preserving all `pilot_specs.py` `OWNERS` `content_sha256` pins and Slice 1A/1B invariants.
- **Flagged pre-existing note for Chores Agent**: `pilot_specs.py` `SAMPLES[1]` contains `"+25.5"`, `"-36"`, `"4,567"`, which requires the wider regex from Slice 1B rather than `SKILL_NUMBER_CAPTURE = r"(\d+)"` (already diverged since `4c94e4b` when `(\d+)` was first introduced). Verify `skill verify-pilot` behavior separately and report if `pilot.py` expects a dedicated capture pattern or updated pilot samples.

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes**:
  - `src/mimi/skill/metadata.py`: Expanded `infer_verified_constant_value()` with `_verified_positive_int()` guard covering empirically verified zero-scale `action_type`s `10`, `16`, `38`, `72`, `96`.
  - `src/mimi/skill/compiler.py`: Added `rewrite_skill_en_placeholders()` for single-pass `{k} -> const` substitution and sequential `{1..K'}` renumbering.
  - `src/mimi/skill/state.py`: Added `CONSTANT_FOLDING_VERSION = 1`, `_cluster_popups()`, `_tokenize_skeleton_runs()`, `_materialize_folded_popup()`, and `fold_verified_constants_for_ready_popups()` wired into `_group_ready_popups()` upstream of `collisions.index()`/union-find; updated `sync_skill_state()` with cache-version invalidation, safe deterministic 1-to-1 `VERIFIED` upgrade (Python + collision + `.NET` verified, `STALE`+`prior_en` fallback when split/ambiguous/unverified), and `_refresh_cached_skill_patterns()` on full sync.
  - `src/mimi/ops/protocol.py`: Updated `SKILL_GUIDE_CORE` placeholder/constant guidance.
  - `src/mimi/xuat/patterns.py`: Reverted `SKILL_NUMBER_CAPTURE` back to `r"(\d+)"`.
- **Test Focus**:
  - Real-DB `auto-sync` against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` + existing `data/skill_effects/state.json`: confirm automatic re-sync without `--force` (via `constant_folding_version`), 39/39 `VERIFIED` groups preserved/upgraded cleanly (0 accidental `STALE` regressions on 1-to-1 groups, 0 zombie `removed=True` duplicates for upgraded IDs), `1,372` unique groups, and `0` overlap collisions.
  - 10-character export check (starting with `Daring Tact_141301.txt`, plus `Almond Eye_141101.txt`, `Gold Ship_141001.txt`, `Kururu (Christmas)_141901.txt`, `Akari (Angel)_113701.txt`, `Yui_100201.txt`, `Akari_100601.txt`, `Kyouka_103601.txt`, `Hiyori_100101.txt`, `Anna_100901.txt`): confirm folded literal constants (`3％`, `30回復`, `150回復`, `6％`, `1000回復`, `600アップ`), `(\d+)` capture syntax, and clean `$1`/`$2` replacements.
  - Unit tests for: (a) constant folding splitting two units with differing constants into single-unit groups keeping distinct `cast_time`/`duration`, (b) slot-precise overlap guard unfolding only conflicting dynamic-vs-constant slots while preserving non-conflicting folds (e.g. `1137012`/`1137212`), (c) Miyako `30.1` non-integer exclusion, (d) deterministic 1-to-1 `VERIFIED` upgrade vs split-group `STALE`+`prior_en` fallback, and (e) `verify-refs` / `verify-pilot`.
- **Remaining Chores**:
  - Update the 2 `SKILL_NUMBER_CAPTURE` test assertions from `r"(\d+(?:\.\d+)?)"` (and `"12.5"` match checks) back to `r"(\d+)"` in `tests/test_phase6_regressions.py` (lines 134–136) and `tests/test_production_improvements.py` (lines 413–415).
  - Add unit tests for upstream constant folding, overlap guard, and deterministic `VERIFIED` upgrade / `STALE` fallback.
  - Run full `pytest`, real-DB `auto-sync`, 10-character export verification (`Daring Tact_141301.txt` first), and `mimi skill verify-refs` / `mimi skill verify-pilot` (note `py_compile` is the only check run so far; runtime behavior is unverified).
