# M-OPS-01 Identifier Fix Handoff

- **Status:** `[HANDOFF: READY FOR TESTING & CHORES]`
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Base HEAD:** `9891aceb9b76b8633885bae9ffa4452e659d40e8` (uncommitted local edits only; no commit/push/PR/merge)

## Changes

- `src/mimi/ops/protocol.py` (`ID_PATTERN`, `identifier`, `packet_name`, `response_name`, `check_response`)
  - Aligned `ID_PATTERN` with `text_utils._INVALID_FILENAME_RE`: `r"[^\x00-\x1f<>:\"/\\|?*\x7f]{1,170}"`, allowing legal Windows filename characters produced by `binding.format_workpack_id()` / `sanitize_filename()` (verified against the real workspace `MANIFEST.json`: 791/1479 real workpack IDs failed the old `[\w.-]` check due to `(`, `)`, and `&`; all 1479 are unique case-insensitively, max length 69, no leading/trailing dots/spaces, and all `entry_id` values in `data/mimi.db` are 64-hex).
  - Hardened `identifier(value, *, label="identifier")` to explicitly reject `.`, `..`, embedded `..`, leading/trailing `.` or space, and Windows reserved device names (`WINDOWS_DEVICE`), and include both the field label and offending value in `ValueError` (`f"Invalid protocol {label}: {value!r}"`).
  - Passed `label="workpack_id"` / `label="entry_id"` at internal call sites.
- `src/mimi/ops/manifest.py` — passed explicit `label` arguments (`entry_id`, `workpack_id`, `run_id`, `worker_id`) to `identifier()`.
- `src/mimi/ops/github.py` — passed `label="run_id"` to `identifier()`.
- `src/mimi/ops/zip_bundle.py` — captured the workpack ID group in `MEMBER` and validated it with `identifier(..., label="workpack_id")` so ZIP archive inspection shares the exact same rules (accepting variant IDs while rejecting reserved names, `..`, leading/trailing dots/spaces, etc.).
- `tests/test_m_ops_01_dispatch_collect.py` — added `test_real_variant_workpack_ids_and_identifier_safety` covering real-style variant `workpack_id`s (`(`, `)`, `&`) through `protocol.identifier`, `packet_name`, `response_name`, and `zip_bundle.inspect_archive`, plus rejection of traversal, reserved names, control chars, outer spaces/dots, and diagnostic error messages.

## Syntax Verification Performed

- `PYTHONDONTWRITEBYTECODE=1 py -3.12 -m py_compile src/mimi/ops/protocol.py src/mimi/ops/manifest.py src/mimi/ops/github.py src/mimi/ops/zip_bundle.py tests/test_m_ops_01_dispatch_collect.py` → passed (`exit 0`).
- Read-only inspection of `D:\Leave-it-to-Mimi\workspace\workpacks\MANIFEST.json` confirmed 791/1479 real workpack IDs contained `(`, `)`, or `&`, and 0 contained any other non-`[A-Za-z0-9_.-]` character.
- **Unverified:** Full pytest suite, Ruff check, and real disposable MasterDB end-to-end smoke tests were NOT run in this core implementation pass.

## Test Focus

1. **Real disposable MasterDB smoke test** (using `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` into a temp directory):
   - `extract` → `split` (including variant units with `()`, `&` such as `Akari(Angel)_113701`, `Pecorine(Princess)_105801`, `Hatsune&Shiori_180701`) → `dispatch --mode agent` and `dispatch --mode zip`.
   - Confirm `worker.py next`/`save` and `check_bundle.py responses` / `collect` handle parentheses and `&` in filenames cleanly without shell-escaping surprises in generated prompts or PowerShell/cmd commands.
2. **Safety regressions:** Confirm traversal (`../`, `a/b`, `a\b`, `a..b`), leading/trailing dots or spaces, NUL/control characters, `CON`/`NUL.txt`, case-insensitive duplicates, and invalid archive member sizes/symlinks remain rejected.
3. **GitHub/dashboard compatibility:** Verify `github.py` response path matching (`responses/{worker}/{workpack_id}.response.json`) and `dashboard.py` DOM rendering (uses `textContent` / `el()`) work with variant IDs.

## Remaining Chores

- Run `py -3.12 -m ruff check --no-cache src tests` and `py -3.12 -m pytest -q -ra` (isolating `local_config.json` and `MIMI_REPORTS_DIR`).
- Execute the disposable real-MasterDB `extract` → `split` → `dispatch --mode agent` & `--mode zip` smoke test.
- Commit/push only after verification passes.

## Additional Real-MasterDB / UX Notes

- `wizard.py` `choose()` (`line 207`) asks `Confirm the selected workspace contains only synthetic pilot data [y/N]` and then proceeds silently into `manifest.current()`/`verify_generation()` — any validation error afterward reads as `OPS_BLOCKED` right after typing `y` with no progress message (e.g., `"Validating workpacks..."`). The new diagnostic error message fixes the blind spot for identifier errors, and adding a brief status line before preflight would further improve interactive UX.
- `github.py` `board` / `dashboard.py`: `workpack_id` values with `&` or `()` are only used in JSON/DOM text and `responses/{worker}/{workpack_id}.response.json` paths (not raw URL segments, since branch names are `worker/{run}/{worker}`), which is safe. Still, verify that GitHub REST API `/pulls/{number}/files` returns raw unescaped `filename` strings matching `runs/{run}/responses/{worker}/{workpack_id}.response.json` during the live board pilot.
