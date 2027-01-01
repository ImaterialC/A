# Misora Editor · Wave 1 Rev 5 coding handoff

2027-01-01 · [Plan](../Plans/2027-01-01_Wave1_Core_AST_Bundle_CAT_ADV_Plan.md) · [Incoming Wave 0](2027-01-01_Wave0_Rev5_Coding_Handoff.md)

**Checkpoint** — `fix/v1610-wave0-ci-youagain-hygiene`. HEAD, merge base and origin/main match `8ced16c5a67a0bab8b144685a136009941e8a8e9`. No open branch PR or v1.6.10 tag found. The owner's instruction to continue was taken as acceptance of the matching W0 working diff for coding. SHA-256 of `git diff --binary HEAD --` on Windows, W0 → cumulative W1

- `7c820fb44935ca04cb481030a3c815a8d9d4754bee736ec47be7be641755fda6` (23 paths)
- `40913f425ad9e9fb522352a60f7e24f84a51c9aa5202d79ea046f1e4cdc299a7` (42 paths)

All changes remain unstaged. No untracked files, source commit or push. For recovery isolate W1 hunks against the accepted W0 diff, particularly shared `core/bundle_integrity.py`. HEAD alone lacks W0.

## Changes

| Package | Disposition and static evidence |
| --- | --- |
| W1a · S07 | IMPLEMENTED B01–B12 in `core/`. `continuation_box.py` checks parent and breaker ownership, rolls back live aliases and defers UID allocation until rebuild validation. `story_ast.py` preserves the effective leading and interleaved voice cues, validates explicit IDs and records PRINT and sentinel behavior. `undo_journal.py` replaces the whole final segment payload. `word_wrap.py` handles gradients, grapheme boundaries and custom separators. `text_encoding.py` resolves aliases and validates CP932. B13 ALREADY PRESENT in `script_codec.py` via slash-aware escaping. |
| W1b · S08 | IMPLEMENTED B01/B04/B05 in `bundle_io.py` and `monobehaviour_io.py` with composite keys, verified non-targets, staged backups and fresh identity plus SHA on each replace attempt. B06/B10/B11/B13 in `installed_bundles.py` cover aborts, deadlines, color closing and metadata churn. ALREADY PRESENT local _backup exclusion in `story_config.py` and B07 slot preservation from W0. IMPLEMENTED B08/B12 in `bundle_integrity.py` and `inject_workflow.py` with count and stale vetoes. B09/B14 in `subtitle_doc.py` and `lipsync_others.py` guard UID and timing mutation. |
| W1b exceptions | QUARANTINE B02/B03 per ADJ-01/02, Linux claim disproven and verified SHA reset already shipped. HOLD B15/B16 pending media owner evidence on actual TypeTree disabled values and mixed-case m_Name versus filename. Keep recognition narrow. External PrincessRedirector scan behavior UNVERIFIED. |
| W1c · S09 | IMPLEMENTED B01/B02/B05 in `story_ast.py`, `adv_commands.py` and `adv_edits.py`. Preserve numeric IDs and ambiguous bare provenance, block unsafe output and edits, scope field defaults. B03/B04/B06 in `ui/kernels/adv_host_kernel.py` handle logging, dirty flush and ruler parent. Direct caller `ui/mixins/bottom_dock.py` now honors failed navigation. Retain Rev 5 owner decisions D1 conservative and D6 history intact. |

## Test Focus

20 new cases in five existing suites under `tests/`. All remain **UNVERIFIED**.

- `test_bugfix_w1a_core_data_safety.py`, `test_stab_w1_05_ast_voice_span.py` and `test_script_codec.py` cover adjacent boxes, natural taps, failed rebuild, voice flags, final None, wrapping, codecs, CSIF and dialect. Also exercise undo after failed delete, legacy missing parents, binary round trips and performance of structural snapshots on large documents.
- `test_stab_w1_11_bundle_external_fingerprint.py` covers both retry paths, staged identity, late creation and incomplete backups. Check existing backups and non-target drift. Hard-link publication fails closed on unsupported filesystems. A race remains between last check and replace.
- `test_v161_headless_contract.py` covers sibling timeout, worker failure, color, stale selection, media validation, navigation and defaults. Check late worker results, real media copies and live Raw/Quick transitions. Running threads cannot be forcibly stopped.

## Remaining Chores

**Syntax PASS** — Windows x64 Python 3.12.10, single `python -B -W error::SyntaxWarning -` pass calling `compile` on UTF-8-sig text for all 35 changed Python files. **Behavior UNVERIFIED** — no suites, lint, hardware QA or CI run. Integrator reviews and owns the local checkpoint. Transfer encoding to W2, PA-04 ownership and rollback to W3, publication and journal replay to W4, text and ADV to W5. Final Chores after W5 owns tier gates, lint, real-copy and UI verification, docs, symbol index and release checks.
