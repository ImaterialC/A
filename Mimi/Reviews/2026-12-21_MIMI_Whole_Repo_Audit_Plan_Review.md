# Lead Plan Review — Mimi Whole-Repo Audit & Cleanup Plan

- **Date:** 2026-12-21
- **Reviewer:** Lead Project AI (Mimi)
- **Target Plan:** `Mimi/Plans/2026-12-21_MIMI_Whole_Repo_Audit_And_Misora_Adoption_Plan.md` (`ImaterialC/A@9b1a7ec8409ea9a016a640a066319f0e10d5aaf7`)
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `57cbaf0173da383c95fcb6145ca3f85e92ed127b`
- **Verdict:** **`READY` (Mimi Cleanup Scope Approved; Misora Deferred to Lead Misora)**

## Owner Decisions Confirmed

1. **Repo Boundary:** Execute **Mimi repository cleanup & hardening only** (`ImaterialC/Leave-it-to-Mimi`). The Misora Option B blueprint in Deliverable 4 is archived cleanly as a reference for Lead Misora; no Misora edits or design locking are performed by Mimi.
2. **Mimi Execution Scope (PR 1 + PR 2 combined into one clean coding pass):**
   - **Hardening & Efficiency (PR 1):** Fix P1 dead worker glossary-avoid self-audit (`enforce in (True, "error")`), align skill tail absorption (`WINDOW_SKILL_MAX_ENTRIES = 14`), fix `auto-collect-apply` exit/error guards and `mimi export` `skill_state_path` parity, emit `unit_id` in `manifest.py` + unit-boundary entry budgeting in `splitter.py`/`auto_flow.py`, eliminate Turn-0 `README_WORKER.md` read by making `PROMPT.txt` self-contained, filter sliced-pack wire glossary to active window entries, skip unused `.prompt.md` writes in `auto_start`, separate `missing` vs `modified` managed-file errors + opt-in `reconcile_missing`, fail closed on explicit missing `--config`, harmonize `mimi.bat`/`mimi.ps1` UTF-8 + `-P`, and fix the final-step double disk scan.
   - **Safe Dead-Code Trim (PR 2):** Retire permanently-held `mimi skill verify-pilot` (`pilot.py`, `pilot_specs.py`, and pilot-only helpers in `metadata.py`/`collisions.py`/`compiler.py`), preserving `verify-refs` and migrating useful non-pilot tests in `tests/test_m_skill_01_slice1b.py`; sync `README.md` to the current `mimi.bat` + Worker v2 workflow.
3. **Explicitly Retained in Mimi:** Keep `runner/`, `env_builder.py`, legacy v1 worker commands (`next`/`save`/`next-pack`/`save-pack`/`responses`), ZIP/GitHub transports, and dual glossary v2/v3 intact.
4. **One Technical Edge Case to Account For During Coding:**
   - In `_step_agent` crash-idempotency (`pending_batch` intent in `.worker.counts.json`), note that `_read_cache_doc()` currently discards the cache document whenever `results/` `names_sha` or `total` changes. After a mid-batch crash (some checkpoints written, cache not finalized), `names_sha`/`total` will mismatch—so `pending_batch` recovery needs to be read independently of the normal counts-cache match check (with enough item identity to resume/verify missing checkpoints and still fail closed on conflicting payloads).

## Verification Gate
- Smart Agent stops immediately after coding + `py -3.12 -m py_compile` on changed modules.
- Chores Agent runs `ruff check --no-cache src tests`, full `pytest -q -ra`, 710-entry offline deterministic replay, and real CLI smoke checks in one pass before commit/push.
