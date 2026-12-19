# M-GCV3-02-PRE Verification

## Result

**FAIL — stopped at the combined targeted pytest run.** Native Windows hard-link test passed. Full pytest, Ruff and native MasterDB smoke remain **UNVERIFIED** under the stop-on-first-failure rule. No source edits or fixes were made.

## Preconditions and EOL

**PASS** — branch `feat/m-gcv3-02-pre-safety-hardening`, HEAD `69968bdb7fa267c446ae978964dd403991f38f73`. `git status --short --untracked-files=all` showed exactly seven modified ledger files, the new test file and pre-existing untracked `Leave-it-to-Mimi.zip`. All eight SHA-256 values matched the supplied ledger. The zip was not touched.

| Status | Path | SHA-256 |
|---|---|---|
| M | config/default_config.json | 00a9d9595bdf5db9e847f62c6c858583e85e03b17d6f33570282f146a36de12e |
| M | src/mimi/cli.py | fff518d13bd33dba3bcddfd1ceeaab7a31c40e0d81f83737ca2b91c18471b046 |
| M | src/mimi/extract/readonly.py | 1a5c6d22fde3cbf5b98f762388deb16965198e263ef4a04c75bb4773a946c871 |
| M | src/mimi/extract/glossary_sync.py | 5ae40ebeb3fb1e043a694b2425a666b3cc120bfd29851530ec3bc3a5e9f262e1 |
| M | src/mimi/xuat/exporter.py | f201a0bc4627db4443838b443b1c510b0afc54025118301a8da8b76e2e55dd26 |
| M | src/mimi/xuat/archiver.py | 932fc57929afb09444cf84857c162e75e6e40890ee1ef0c2074eb9c55dc376b3 |
| M | src/mimi/xuat/codec.py | ad43f29e4a448d2a5b681d58ba1bbfe16a407bebbde6620d435cb272b6e8a594 |
| ?? | tests/test_safety_hardening_pre.py | f5c925483d793f324f8ccdae59dc92ba9d62deb2c2cf0a1aff894ab720b53b8e |

Read-only commands included `git branch --show-current`, `git rev-parse HEAD`, `git status --short --untracked-files=all` and `Get-FileHash -LiteralPath <path> -Algorithm SHA256`, all successful.

**EOL PASS** — binary counts of worktree and `git show HEAD:src/mimi/extract/readonly.py` were respectively 5,640 and 4,196 bytes, 154 and 120 LF-only lines, zero CRLF and zero standalone CR in both. Inspection exited 0. No EOL conversion performed.

## Automated checks

Native win32, Python 3.12.10, pytest 9.2.0. Set `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`; unset `RUFF_NO_CACHE`.

`py -3.12 -m pytest -v tests/test_safety_hardening_pre.py`

**PASS**, exit 0, 26 passed, 0 skipped, 6.66s. Each entry below is relative to `tests/test_safety_hardening_pre.py`.

```text
test_workspace_source_hardlink_alias_rejected PASSED
test_workspace_alias_guard_covers_all_configured_inputs PASSED
test_open_readonly_refuses_active_nonempty_wal PASSED
test_open_readonly_refuses_journal_and_shm_but_allows_empty_wal PASSED
test_broken_or_malformed_provenance_fails_closed[{] PASSED
test_broken_or_malformed_provenance_fails_closed[] PASSED
test_broken_or_malformed_provenance_fails_closed[[]] PASSED
test_broken_or_malformed_provenance_fails_closed[null] PASSED
test_broken_or_malformed_provenance_fails_closed[42] PASSED
test_broken_or_malformed_provenance_fails_closed[{"glossary": "v2"}] PASSED
test_broken_or_malformed_provenance_fails_closed[{"glossary": {"profile": 123}}] PASSED
test_broken_or_malformed_provenance_fails_closed[{"glossary": {}}] PASSED
test_valid_legacy_provenance_without_glossary_treated_as_v2[{}] PASSED
test_valid_legacy_provenance_without_glossary_treated_as_v2[{"meta": {"version": "1.0"}}] PASSED
test_apply_refuses_dirty_orphan_or_untracked_destination[True] PASSED
test_apply_refuses_dirty_orphan_or_untracked_destination[False] PASSED
test_apply_preflight_blocks_before_mutating_other_files PASSED
test_undo_preserves_recreated_orphan_and_stays_active PASSED
test_undo_blocks_missing_or_tampered_backup PASSED
test_undo_blocks_wrong_text_root PASSED
test_undo_blocks_non_committed_manifest PASSED
test_non_utf8_retirement_skipped_with_warning_and_bytes_preserved PASSED
test_find_duplicate_lines_strict_utf8_modes PASSED
test_archive_duplicates_skips_non_utf8_without_rewriting PASSED
test_default_config_uses_forward_slash_relative_paths PASSED
test_verify_dotnet_regex_reports_missing_powershell PASSED
```

`py -3.12 -m pytest -q tests/test_safety_hardening_pre.py tests/test_extract_and_delta.py tests/test_glossary_profile_and_readonly.py tests/test_exporter_archive_and_undo.py tests/test_phase6_regressions.py tests/test_xuat_codec_and_forms.py tests/test_glossary_v3_extract_and_candidates.py`

**FAIL**, exit 1, 88 passed, 1 failed in 20.70s. Failure output follows.

```text
================================== FAILURES ===================================
_______________ test_removed_paid_runner_references_are_absent ________________

    def test_removed_paid_runner_references_are_absent() -> None:
        root = Path(__file__).resolve().parents[1]
        paths = [root / "src", root / "tests", root / "config", root / "README.md", root / "mimi.bat"]
        forbidden = ["OpenAI" + "CompatBackend", "MIMI" + "_API_", "--backend" + " api", "_" + "legacy"]
        hits: list[str] = []
        for path in paths:
            files = path.rglob("*") if path.is_dir() else [path]
            for file in files:
                if not file.is_file() or ".git" in file.parts:
                    continue
                try:
                    text = file.read_text(encoding="utf-8")
                except (UnicodeDecodeError, OSError):
                    continue
                for token in forbidden:
                    if token in text:
                        hits.append(f"{file.relative_to(root)}:{token}")
>       assert not hits
E       AssertionError: assert not ['tests\\test_safety_hardening_pre.py:_legacy']

tests\\test_phase6_regressions.py:179: AssertionError
=========================== short test summary info ============================
FAILED tests/test_phase6_regressions.py::test_removed_paid_runner_references_are_absent
1 failed, 88 passed in 20.70s
```

The scan matched the literal substring `_legacy` in the new test file. No repair or rerun was attempted.

## Remaining checks

- **UNVERIFIED** — `py -3.12 -m pytest -q` was not run.
- **UNVERIFIED** — `py -3.12 -m ruff check --no-cache src tests` was not run.
- **UNVERIFIED** — native MasterDB smoke, pinned glossary extraction and downstream v3 split hold were not run. No MasterDB before/after hash or sidecar inspection was performed. Expected MasterDB SHA-256 is `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`.
- **UNVERIFIED** — post-run reports snapshot, source status and eight-file hash reconciliation were not performed after the failure. The table above is the verified precheck ledger only.
