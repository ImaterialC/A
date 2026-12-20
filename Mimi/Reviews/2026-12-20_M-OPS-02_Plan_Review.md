# Lead Plan Review — M-OPS-02 Full Autonomous Pipeline & Direct PriconneRe-TL Release

- **Date:** 2026-12-20
- **Reviewer:** Mimi Lead Project AI
- **Reviewed Artifact:** `Mimi/Plans/2026-12-20_M-OPS-02_Full_Autonomous_Pipeline_And_PriconneReTL_Release_Plan.md` (`ImaterialC/A@34f83d65`)
- **Verified Baseline:** `ImaterialC/Leave-it-to-Mimi` `main@bfb2f711` (+ 3 local dirty files reverting `wizard.py` `Max packs = all`), `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`19d7c6d4`, Kyouka `v1.0.124`, 20-slot/7-value)
- **Verdict:** **CONDITIONAL READY / REVISE BEFORE CODING (Strong Core Design; 5 Concrete Gaps to Close)**

---

## 1. What Is Strong in This Plan

1. **Caught the `v3` Deterministic Name Gap (`1,112` reserved + `71` manual-review):** Without `materialize-names`, bypassing `seed` for full Mimi replacement leaves 1,112 `reserved_from_llm_workpack=True` names unpopulated forever and exposes 71 `requires_manual_review=True` names at export time.
2. **Clean `export --category Character` fix (`source_categories`):** Adding `source_categories` on `RoutedItem` and `source_category` on `DriftedEntry` fixes the 0-file filter bug while preserving backward compatibility for `--category Units` and `--category Shared`.
3. **M-SKILL-01 plug-in seam matches adjudicated Slice 3 constraints:** Excluding `0_MasterDB/SkillEffects/` from ordinary `compute_managed_orphans()` and adding an `extra_plans` hook in `exporter.py` prevents ordinary releases from pruning future skill-effect files.
4. **Preserves core safety invariants:** `SCHEMA_VERSION = "2"`, `default_config.json` defaults (`v2`, `pilot_verified_modes: []`), `Max packs = all` default, `APPROVED`/`human` protection, and glossary-independent LIFO `undo` all remain intact.

---

## 2. Five Concrete Criticisms & Required Adjustments

### C-01 — Clarify the `71` `requires_manual_review` Resolution Path Before Wave 0
- `materialize-names` collects `requires_manual_review=True` entries (`69` currently `UNTRANSLATED`) into `manual_review_pending` without writing them, while stating they hard-block export (`v3_manual_review_name_conflict`) until `APPROVED`.
- **Gap:** Confirm directly in `ownership.py` whether `UNTRANSLATED` `requires_manual_review` rows block export globally or only when an eligible translation exists for that shared/name key. Either way, provide a concrete, low-friction path for the owner to inspect and approve those 71 entries (e.g., an exportable review JSON/pack or explicit single-command review helper) so Wave 0 does not stall on manual SQLite edits.

### C-02 — Drop `--approve-clean` from `mimi release` (Keep `REVIEWED` vs `APPROVED` Boundary Pure)
- Because `export` / `release` already defaults to `--min-status REVIEWED`, promoting 7-Gate-clean agent translations to `REVIEWED` via `collect --promote-clean` is sufficient for full autonomous release.
- **Risk:** Adding `--approve-clean` to `mimi release` blurs the boundary between machine-verified (`REVIEWED`, safely re-splittable) and human-locked (`APPROVED`, protected by `is_protected_translation()`). Drop `--approve-clean` from `mimi release` and keep `APPROVED` strictly human-initiated via `mimi approve`.

### C-03 — Gate `--retire-duplicates all` on Explicit Conflicting-Line Review & Shadowing Visibility
- In XUAT descending load order (`Character/` > `0_MasterDB/`), any unretired conflicting legacy literal in `Character/` silently shadows the newly exported `0_MasterDB/` translation (`still_shadowed_conflicting > 0`).
- Conversely, running `--retire-duplicates all` blindly in an automated Chores prompt immediately retires human-authored conflicting lines in `PriconneRe-TL` in favor of unreviewed machine `REVIEWED` outputs.
- **Adjustment:** Surface `still_shadowed_conflicting` and `duplicate_conflicting_count` prominently in `mimi release` preflight (and fail/warn explicitly when `--retire-duplicates none/identical` leaves `still_shadowed_conflicting > 0`), and start the first live pilot wave with `--retire-duplicates identical` (or require explicit owner inspection of the conflicting diff list in `release_preview_<run_id>.json` before passing `--retire-duplicates all`).

### C-04 — Check Glossary Freshness + Windows `PYTHONUTF8=1` in Preflight & Verification
- `mimi release` checks `derived_db_path` SHA-256 against `snapshots.db_sha256`, which is great, but should also confirm the pinned `v3` glossary SHA-256 matches the workspace snapshot (already guarded by `_DUAL_PROFILE_SNAPSHOT_COMMANDS`, make sure `release` enforces it before staging).
- In `ImaterialC/A@5d570643`, running `py -3.12 -m pytest -q` on Windows without `PYTHONUTF8=1` failed 5 subprocess-decoding tests under CP932. Document `PYTHONUTF8=1` in the verification commands (or fix the underlying subprocess UTF-8 encoding in tests/CLI so Windows CP932 never causes false-red runs).

### C-05 — Commit the 3-File `wizard.py` Revert First & Keep Scope Tight
- Agree with User Review #1: commit the 3-file `Max packs = all` revert (`wizard.py`, `USAGE_GUIDE.md`, `test_m_ops_01_dispatch_collect.py`) as its own clean commit on `bfb2f711` before opening the M-OPS-02 feature branch.
- Keep `mimi.bat` menu additions minimal (`R. Release Preview / Apply`) without re-introducing interactive clutter.

---

## 3. Recommended Owner Decisions (4 User Review Items)
1. **3-file revert commit first:** **YES** — separate clean commit before M-OPS-02.
2. **Clean-row status policy:** **`REVIEWED` via `collect --promote-clean`**; **drop** `--approve-clean` on `mimi release`.
3. **Legacy duplicate retirement:** Preview `release_preview_<run_id>.json` conflicting keys first; use `--retire-duplicates identical` on Wave 0 pilot, then `--retire-duplicates all` once owner approves the conflicting-key sample for each wave.
4. **Local `pilot_verified_modes`:** **YES** — set `["agent"]` only in gitignored `local_config.json`, keeping `[]` in `config/default_config.json`.
