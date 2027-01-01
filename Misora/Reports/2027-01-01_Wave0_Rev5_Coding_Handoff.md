# Misora Editor · Wave 0 Rev 5 coding handoff

2027-01-01 · [Plan](../Plans/2027-01-01_Wave0_v1610_Implementation_Plan.md) · [Local audit](../Reviews/v169_audit/2027-01-01_Wave0_Rev5_Local_Implementation_Review.md) · Decision snapshot `ac2bb9e`

**Checkpoint** — `fix/v1610-wave0-ci-youagain-hygiene` at `8ced16c5a67a0bab8b144685a136009941e8a8e9` → uncommitted local candidate including the incoming patch. Same 23 paths, +649/−115. SHA-256 of `git diff --binary HEAD --` on Windows is `7c820fb44935ca04cb481030a3c815a8d9d4754bee736ec47be7be641755fda6`. No source staging, publication or PR. Preserve the incoming edits on rollback. HEAD alone does not contain them.

## Changes

| Package | Disposition and static evidence |
| --- | --- |
| W0a | IMPLEMENTED S15-B01 in `ci-headless.yml`. Hard byte limits restored at 8192 and 15360. ALREADY PRESENT S15-B06/B11/B12 including tracked script compilation, temp setup and narrow Tk exception. |
| W0b | IMPLEMENTED S15-B02 in both workflows and `tests/run_tier.py`. `resolve_tier` requires Tier 2 on main pushes without the candidate tag, including subsequent index pushes. Unknown bases fall back to Tier 2. Manual release still forces 2. ALREADY PRESENT S15-B03 routing. |
| W0c | IMPLEMENTED LIVE-B01. `core/story_apply.py` and `core/story_qc.py` use record and argument ownership in `inject` and `glued_adv_boundaries`. Right-only repair prefixes the bound argument. Compiled QC drops the narrower ASCII filter. `core/word_wrap.py` supplies `repair_adv_separator` to `core/bundle_integrity.py` Health and installed Revert and `ui/kernels/word_wrap_kernel.py` desktop Revert. Count boxes separately from boundaries. Preserve backup, no-op and undo paths. |
| W0d | ALREADY PRESENT S15-B05 in `.gitignore`. IMPLEMENTED S15-B07 in `tools/generate_symbol_index.py` for ignored subtrees. Retained incoming MRO assertion. |
| W0e | IMPLEMENTED S15-B09 in `tools/release/__init__.py` and `release.yml`. Strict current version and matching publication tag, historical parsing separate in release tooling. ALREADY PRESENT S15-B10 bounded announcement retry in `misora_announce.py`. Added release cases including S15-OP03. |
| Exceptions | DEFERRED W0f S15-B04. Incoming root version, AGENTS, project state, test debt and changelog remain provisional. QUARANTINE S15-B08 / ADJ-06. Backup workflow already binds SHA and message. No change. |

Owner accepted offline ADV false positives such as `some thing`. Desktop has no segment-aligned CDN original. Installed Revert respects aligned source splits and skips mismatched slots. Duplicate ASCII spaces collapse only at eligible joins. Existing explicit unwrap remains distinct from spacing repair.

## Test Focus

**Syntax PASS** — Windows x64 CPython 3.12.10, one `python -B -W error::SyntaxWarning -` in-memory `compile` pass reading UTF-8-SIG for all 16 changed Python files. Git warned about LF to CRLF on three paths. No formatting performed.

**Behavior UNVERIFIED** — no suite, workflow, live bundle, webhook or GUI execution. Cases authored in `tests/test_story_workflow_headless_contract.py` and `tests/test_v162_integrity_and_translation_inspection.py` cover PRINT / SE / PRINT / TOUCH / next box, binary QC bypass, partial UIDs, duplicate spaces, backup, repeat and undo. Check source mismatches, locked boxes and preserved dialogue breaks. Exercise `tests/test_release.py` and `tests/test_architecture_guard.py` for push ranges, tag rejection, webhook retries, paired Yui cases and ignored scratch trees. Confirm byte budgets on both CI runners.

## Remaining Chores

Integrator owns static acceptance before Wave 1. Keep D1 ADV Unknown preservation, transfer ordinary offline Revert coverage to W1b S08-B07 and selection/QC regression coverage to W3. Review operator counters in launcher and audit UI separately. Testing & Chores owns consolidated verification after W5, lint, symbol index generation and check, W0f documentation, version and release reconciliation. No Wave 1 or release sign-off here.
