# M-GCV3-01C (RT-02) PR #8 Exact-Head Lead Audit

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner
Topic: Exact-head audit of `ImaterialC/Leave-it-to-Mimi` PR #8 (`566cf5ed8fad89ae048618a98953211ed9888858`)
Reply-to: `Mimi/Reports/2026-12-18_M-GCV3-01C_Native_Probe_And_Encoding_Finding.md` (`334882b468b4a9ae6228c6d5674be07f3bd49ddf`)

## Reconciled PR State (Direct GitHub MCP)

- Repository: `ImaterialC/Leave-it-to-Mimi`
- Pull Request: `#8` (`open`, `draft: false`, `merged: false`, `mergeable_state: "clean"`)
- Base: `main` at `cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89`
- Head: `feat/m-gcv3-01c-profile-readonly` at `566cf5ed8fad89ae048618a98953211ed9888858`
- Commits (2):
  1. `7f00e3b0fac70b22cb6c5c9624cbe84f2707e4fb` — `M-GCV3-01C: add explicit glossary profiles and read-only coverage`
  2. `566cf5ed8fad89ae048618a98953211ed9888858` — `fix(cli): fall back to ASCII-safe JSON on non-UTF-8 stdout`
- Changed files: `10` (8 modified, 2 added; `+1868 / -53`). Existing 01A (`src/mimi/extract/glossary_v3.py`) and 01B (`src/mimi/extract/glossary_v3_display.py`) files are untouched.
- Check runs: `0` (no required CI checks observed; no CI pass claimed). Formal reviews: `0`.

## Exact-Head Diff Audit (`566cf5ed8fad89ae048618a98953211ed9888858`)

1. **Base 01C slice (`7f00e3b0`) — PASS (previously audited in `Mimi/Reviews/2026-12-18_M-GCV3-01C_Lead_Source_Audit.md`, `d5ecd099`)**
   - Explicit `v2` default / `v3-safe-external-1` opt-in with documented config/env/CLI precedence and strict `type(profile) is str` + allowlist validation (no auto-switch, no fallback, no stale cache).
   - All 17 CLI subcommands classified before `WorkspaceStore` construction; `validate-glossary` strictly read-only; all 14 v3-held downstream commands and direct `run_full_pipeline`/`run_finish_pipeline` entry points fail closed before mutation; `load_and_sync_glossary` validates before `DELETE FROM glossary_terms`; `undo` remains independent of glossary state.
   - `PlayableEvidence` / `collect_playable_evidence` extracted in `relations.py` preserves exact graph playability without `uid < 200000` gating; `glossary_v3_coverage.py` separates `schema_incomplete`, `coverage_incomplete`, and `ok` (`scope: "read_only_masterdb_coverage_only"`), keeps unresolved playable rows distinct from non-playable diagnostic rows, and performs zero speaker/voice inference.

2. **Windows stdout encoding fix (`566cf5ed`) — PASS (direct diff inspection)**
   - `src/mimi/cli.py`: imports `sys`, adds `_can_encode(text, encoding)`, and updates `_emit` to probe `getattr(sys.stdout, "encoding", None) or "utf-8"`. Keeps `ensure_ascii=False` when encodable; falls back cleanly to lossless ASCII-escaped JSON (`ensure_ascii=True, indent=2`) for `--json` output and `ensure_ascii=True` / `backslashreplace` for non-JSON lines when stdout cannot encode non-ASCII characters. Zero changes to flags, exit codes, command classification, or payload schemas.
   - `tests/test_glossary_profile_and_readonly.py`: adds `test_cli_json_emit_falls_back_to_ascii_on_cp1252_stdout` using `io.TextIOWrapper(io.BytesIO(), encoding="cp1252", errors="strict")`, asserting exit `0`, strict `cp1252` decode, lossless JSON round-trip of Japanese `unit_name_jp` values, and absent workspace/parent directory.

## Verification Evidence Ledger

- **Exact head `566cf5ed` (reported Chores Agent execution on local Windows):**
  - Targeted 6-file pytest (`test_glossary_profile_and_readonly.py`, `test_glossary_v2.py`, `test_glossary_v3_loader.py`, `test_glossary_v3_display.py`, `test_runner_pipeline.py`, `test_extract_and_delta.py`): **133 passed** (`6.61s`).
  - Ruff (`py -3.12 -m ruff check src tests`): **All checks passed!**.
  - Native Windows read-only MasterDB probe (`validate-glossary` with pinned upstream `03b6abce` glossary SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`):
    - Host UTF-8 environment: exit `0`, `stderr_len: 0`, `ok: True`, `status: "ok"`, `scope: "read_only_masterdb_coverage_only"`.
    - Stripped env (`PYTHONUTF8` & `PYTHONIOENCODING` unset; `sys.stdout.encoding == "cp932"`): exit `0`, `ascii_only_stdout: True`, valid lossless JSON.
    - Coverage counts: `378/378` playable units (`character: 129`, `character_variant: 243`, `non_playable_unit: 4`, `unit_override: 2`), `61/61` applicable variants, `26/26` active guilds, `447/465` total `unit_data` (`87` non-playable: `69` resolved, `18` unresolved).
    - Read-only guarantees: MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`) before/after SHA-256 identical (`5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`), zero sidecars (`-wal`/`-shm`/`-journal`), temp workspace dir and DB absent, temp extracted glossary removed.
- **Parent commit `7f00e3b0` (reused prior Chores report `f8c9ea14`):**
  - Full pytest suite: **161 passed** (delta `7f00e3b0..566cf5ed` is confined strictly to `src/mimi/cli.py::_emit` and 1 new test in `tests/test_glossary_profile_and_readonly.py`).
- **Not claimed:** No GitHub Actions / hosted CI green status claimed (`0` check runs).

## Verdict & Merge Gate

- **Audit Verdict:** **PASS** — PR #8 satisfies all M-GCV3-01C (RT-02) acceptance criteria and resolves the Windows `cp1252`/`cp932` CLI encoding defect cleanly with native MasterDB proof.
- **Merge Gate:** **HOLD** pending explicit separate owner authorization to squash-merge PR #8 into `main` (recommended merge method: `squash`, pinned `expectedHeadSha: 566cf5ed8fad89ae048618a98953211ed9888858`).
- **Next milestone after merge:** RT-03 extraction graph & naming candidate reporting (profile/background override applicability, no automatic approval or downstream activation).
