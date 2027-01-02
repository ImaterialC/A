# Misora v1.6.14 — Cumulative Bug Ledger & Repair UX Parity Plan

- **Date:** 2027-01-02
- **Target Repo:** `D:\Misora-Editor` (`main @ 47fd005d`, bumping to `v1.6.14`)

## Cumulative Bug Tally (v1.6.11 → v1.6.14)

- **v1.6.11 (`e3fd2cee`):** 29 bugs fixed (`BUG-01..BUG-29`)
- **v1.6.12 (`477aef14`):** 8 bugs fixed (24-core parallelism, static 1-line bar + UnityPy warning silence, 79/79 ADV wrap revert, 44/44 LipSync partial JP + `gacha_1079`, Option 9 W/B preflight + PA-04 warnings, `global-repair-3.1` journals, dynamic folder-pair duplicates, flat Hub UX)
- **v1.6.13 (`0ed9c9e3`):** 8 bugs fixed (Reset All `2.14s` vs `>8:24m`, read-only `.local/web_cache/` Windows `PermissionError`, `story_packet.py` `NameError`, `love_1033` stale `d.review`, `repair_story.send` missing-DB crash, `regional_merge` benign-quirk rejection, `batch_park` lock/`Ledger` gap, `love_1033` post-install `Healthy`)
- **v1.6.14 (5 open UX/parity bugs):**
  1. **BUG-R1 (`story_launcher.py` + `repair_session.py`):** Exiting `Manage Repair Jobs` after `Collect`/`Undo`/`Recover` calls `refresh_metadata()` instead of `refresh_sids(mutated)`, leaving stale `44 Untranslated JP` in Hub UI despite 222/222 LipSync being `HEALTHY` on disk.
  2. **BUG-R2 (`repair_story.py`):** `Repair Dispatch` rejects `hybrid`/`zip`/`web` >1 batch instead of auto-splitting into `b01`, `b02`, ... like Option 1 (`_answers()` + `dashboard_views()` updated for per-batch cards).
  3. **BUG-R3 (`repair_story.py` + `story_launcher.py`):** `Repair Dispatch` does not render/open Unified HTML Dashboard (`latest_dashboard.html`) automatically.
  4. **BUG-R4 (`story_launcher.py` + `repair_session.py`):** Silent `[y/N]` cancellation without printing `"Cancelled."`.
  5. **BUG-R5 (`story_launcher.py:1259`):** Main Menu hides `D Open Dashboard (HTML)` when `active_records == []` even if Repair Jobs are active.
- **Total:** **45 fixed / 5 open = 50 tracked bugs.**

## Verification Gates

1. Repo-wide Ruff `E9,F821,F822,F823` -> `0` errors.
2. `test_integrity_global_repair_redesign` + Full Tier 2 (`tests.run_tier --tier 2 -v`) -> `0` fail, `0` error.
3. Disposable `%TEMP%` multi-batch `hybrid` E2E (>50k tokens / >780 slots -> auto-split `b01`/`b02` -> Dashboard HTML cards -> `collect` -> Hub `refresh_sids` -> `0` stale items).
