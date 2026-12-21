# Option B Slice 2 Unchanged-Dialogue Gate Fix Report (2026-12-21)

- **Repository:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`)
- **Branch:** `feature/option-b-slice2-local-e2e` (uncommitted per handoff contract; baseline `427888a0de4ae034572e6e5c87327f67050efa17`)
- **Blocker reference:** `Misora/Reports/2026-12-21_OPTION_B_Slice2_Verification_Report.md` (`b0661c2fdf47fe7b2ee8c489ca0daee1c83b1071`)
- **Scope locks preserved:** `core/story_batch/`, `__init__.py` (`1.4.15.38`), `misora.py`, `ui/`, and `core/glossary_plugin/__init__.py` untouched; strictly zero-Tk, lazy-UnityPy, zero hardcoded machine paths.

## Changes

- `core/story_workflow.py`:
  - Imported `read_bounded_bytes` from `.story_batch.models`.
  - Added `_all_dialogue_masked_unchanged(folder, bundle, expected_dialogue_count)` which lazily imports `MAX_AGGREGATE_RESPONSE_BYTES` (`.glossary_plugin.models`) and `compute_text_sha256`, `extract_glossary_envelope`, `parse_canonical_sparse_csif_with_metadata` (`.glossary_plugin.session`), reads each part's response via `resolve_contained_path` + `read_bounded_bytes`, unwraps outer Markdown fences/BOM/CRLF via `extract_glossary_envelope`, verifies nonce & dialogue sparse addresses fail-closed, and compares each parsed dialogue block (`blk.text` and `blk.text.strip()`) against `WorkpackBoxTarget.masked_sha256`.
  - Updated `_install()` to capture `folder, bundle = _manifest(pack)` and compute:
    `unchanged = verified.verified_dialogue_count > 0 and (verified.changed_dialogue_count == 0 or _all_dialogue_masked_unchanged(folder, bundle, verified.verified_dialogue_count))`
    so both post-unmasking zero-change responses and pre-unmasking masked-input echoes (including episodes with `[[G_...]]` placeholders, CRLF/BOM, outer Markdown fences, or translated Box 0 metadata with untouched dialogue) are blocked unless `--allow-unchanged` is explicitly supplied, while metadata-only episodes (`verified_dialogue_count == 0`) remain eligible.

## Verification Run

- Single BOM-safe in-memory compile check:
  - `py -3.12 -B -W error::SyntaxWarning -c "... compile(...) ..."` -> `COMPILE PASS: core\story_workflow.py`
  - `git status --short` -> `M core/story_workflow.py` (zero new `.pyc` files).
- **Unverified:** Disposable `7023000.unity3d` UnityPy E2E, Slice 2 unit tests, N-4 symbol index regeneration, and full 40-suite headless CI (left for Chores Agent).

## Test Focus

- Real disposable `7023000.unity3d` E2E:
  - Verbatim echo of `part_001.input.csif.txt` (with 18 `[[G_...]]` boxes) -> blocked awaiting `--allow-unchanged`, nothing installed.
  - Outer-fenced (```` ``` ````) verbatim echo and metadata-changed-only echo -> blocked awaiting `--allow-unchanged`.
  - Passing `--allow-unchanged` on unchanged dialogue -> installs cleanly; genuine translated dialogue -> installs without `--allow-unchanged`.
  - Remaining Slice 2 E2E steps (`4c` bad nonce, `4d` soft-flag `TOKEN_DROP` stale vs matching digest, `5` clean install + reopen, `6` pack removal + repeat scan/install/send, `7` mixed-ID isolation).
- Headless contract tests in `tests/test_story_workflow_headless_contract.py`:
  - Pre-unmasking unchanged check (masked echo with `changed_dialogue_count > 0`, outer-fenced echo, whitespace-padded echo, translated dialogue passing).
  - Note for test fixtures: `_all_dialogue_masked_unchanged` enforces `sum(len(p.box_targets) for p in bundle.parts) == verified.verified_dialogue_count` (fail-closed against manifest drift), so mocked `_install` tests with `verified_dialogue_count > 0` and `changed_dialogue_count > 0` should populate matching `box_targets` + response files in the synthetic workpack manifest.
  - Metadata-only story (`verified_dialogue_count == 0`) passes without `--allow-unchanged`.
  - Post-unmasking zero-change (`changed_dialogue_count == 0`) still short-circuits to `unchanged=True`.

## Remaining Chores

- Re-run disposable `7023000.unity3d` UnityPy E2E end-to-end.
- Extend `tests/test_story_workflow_headless_contract.py` (keep CI at 40 suites).
- Update `core/story_workflow.py` row in `docs/architecture/ARCHITECTURE.md`.
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` and verify `--check`.
- Run full 40-suite headless CI (`py -3.12 -B -W error::SyntaxWarning`), commit on `feature/option-b-slice2-local-e2e`, push to `origin`, and publish updated verification report to `ImaterialC/A`.
