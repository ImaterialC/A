# Lead Exact-Head Audit — Unified Click-and-Apply (PR #20)

- **Date:** 2026-12-21
- **Auditor:** Lead Project AI
- **PR:** `ImaterialC/Leave-it-to-Mimi#20` (`feat/unified-click-and-apply` -> `main`)
- **Exact Head Inspected:** `bacb54ab3648954832114260c9f5a1cb12c2cc9b` (`28` files, `+4,085 / -398`)
- **Approved Plan:** `ImaterialC/A@2c313f92` (Sign-off `ImaterialC/A@40baf3cf`)
- **Verification Evidence:** `ImaterialC/A@7f3f1f57` (`Mimi/Reports/2026-12-21_MIMI_Unified_Click_And_Apply_Verification.md`)
- **Verdict:** **`PASS` (Approved for Squash-Merge)**

## 1. Exact-Head Code Audit Checklist

- **Hard Invariants:**
  - `src/mimi/db/schema.sql` untouched (`SCHEMA_VERSION = "2"`).
  - `config/default_config.json` untouched (`glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
  - Python 3.12 stdlib-only runtime; `src/mimi/progress.py` is 100% single-threaded stderr-only (zero background threads, zero `--json` stdout pollution).
  - Zero `_legacy` literals across the repository.
  - All existing manual CLI commands preserve backward-compatible defaults (`mimi collect` defaults to `promote_clean=False`, `mimi export` defaults to `defer_manual_review_names=False`).
- **Owner Architecture & UX Requirements:**
  - `mimi.bat` launches `py -3.12 -m mimi launcher` (`chcp 65001`, `PYTHONUTF8=1`) with CLI passthrough preserved.
  - `auto_sync()` removes the interim F-01 guard, auto-detects MasterDB/glossary SHA changes, materializes clean v3 deterministic names (`materialize.py`), syncs `data/skill_effects/state.json`, never calls `index_priconnere_tl()` or `seed`, treats `SEEDED` rows as unprocessed by Mimi, and bootstraps cold-reset state strictly from verified Mimi-header files under `0_MasterDB/` (`// mimi:sk=<gid>:<sha16>`).
  - `auto_start()` uses homogeneous typed packs (`ordinary` | `skill_effects`) under one unified dispatch, asks only Worker Mode in `mimi.bat` Option `1`, and auto-opens `worker_dashboard.html` with a prominent primary Copy Prompt button.
  - Anti-wandering & zero-token-waste controls verified in `ops/protocol.py` and `ops/agent_job.py`: `MODE: TRANSLATION ONLY` fence across Agent/ZIP/GitHub, `check_job_hygiene()` blocking stray `.py`/`.ps1`/`.bat`/etc. scripts in `<job_dir>`, `compile_meta` stripped from `next-pack` stdout, and built-in self-audit (`TL Note:`, `XU003`, glossary hard `avoid`, `{1}..{K}` skill placeholder check, Python `re` + PowerShell `.NET` batch verification).
  - `auto_collect_apply()` recovers partial Agent work and auto-closes partial Agent runs to avoid `verify_pending()` drift, then writes combined ordinary literals + stamped `r:"^...$"=` skill rules directly into `0_MasterDB/Units/<Unit>.txt` and `0_MasterDB/Z_Shared.txt` (`retire_duplicates="none"`, `skip_unmanaged_scan=True`), reversible via glossary-independent LIFO `mimi undo`.
- **Verified Runtime Evidence at Exact Head (`bacb54ab`):**
  - `ruff check --no-cache src tests`: PASS (`0` errors).
  - `PYTHONUTF8=1 py -3.12 -m pytest -q`: **`342 passed`** (including 8 new unified tests in `tests/test_unified_click_and_apply.py` and updated 20-slot extract test in `tests/test_m_skill_01_slice1a.py`).
  - Disposable real-MasterDB (`v10071810` / `19d7c6d4`) smoke run: cold `auto_sync()` `9.72s` (`1,108` v3 names materialized, `1,345` skill groups synced, `71` manual-review deferred), warm `auto_sync()` `0.95s`, `auto_start()` (`4` packs, `["ordinary", "skill_effects"]`), `auto_collect_apply()` (`16` files / `384` entries in `0_MasterDB/`, unmanaged file untouched), and `undo_run()` (`0` files left): PASS.
  - Real bug caught and fixed during smoke run (`_match_skill_glossary()` in `src/mimi/skill/workflow.py` updated to `GlossaryV3Matcher.match_occurrence(combined, context="all")`).

## 2. Minor Non-Blocking Notes (Future Hygiene)

1. `src/mimi/skill/state.py:_group_ready_popups()` derives `compile_patterns` from `members[0]`; if a future game patch merges two popups with distinct `initial_lookup_template` via a shared `retry_lookup_template`, iterating distinct forms across all `members` would cover both initial forms (zero impact on current MasterDB `19d7c6d4` where initial and retry both have `1,345` unique keys).
2. `src/mimi/xuat/exporter.py:559` splits `rline` on `"="` for `_check_output_guards()`; switching to `parse_xuat_line(rline, 1).decoded_value` in a future touch will guard against any regex literal containing an escaped `=`.
