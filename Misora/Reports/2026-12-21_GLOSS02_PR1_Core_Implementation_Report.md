# GLOSS-02 (Option A Phase A2 / PR 1) — Core Implementation Report

- **Date:** 2026-12-21 (WIB)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #55 (`STORY-AUTO-01`)
- **Approved Plan:** `Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md` (`cade3bda`)
- **Base Working Tree:** `D:\Misora-Editor` (`4555038b` / PR #50 code merged as `main@f6677cdc`; left uncommitted per repo rule; `__version__ = "1.4.15.38"` untouched)
- **Scope Executed:** PR 1 (`Phase A2 / GLOSS-02` dynamic glossary-driven AI prompts + lean zero-Tk `core/story_glossary.py` bridge + thin `misora.py` wiring). PR 2 (`Phase A3 / core/story_batch/` CLI) was NOT started because PR 1 must be verified and merged first.

## Changes

- **`core/glossary_plugin/models.py`**
  - Added frozen immutable `CastBriefingItem` and `WithheldSpeakerNote` dataclasses.
  - Extended `PromptBuildResult` with backward-compatible defaults (`included_cast`, `omitted_cast`, `resolved_speaker_ids`, `withheld_speakers`).
- **`core/glossary_plugin/context.py`**
  - Preserved `resolve_speaker_evidence()` verbatim (`v3-safe-external-1` `display-is-not-identity` contract untouched).
  - Added `NON_CHARACTER_SPEAKER_LABELS`, `_build_active_character_surface_index()`, `_is_dialogue_eligible()`, `resolve_story_speaker_evidence()` (separating canonical cast identity, independent voice authorization, and `DL-03` restoration waivers; rejects narration/blanks/unknown markers/placeholders/composites `&`/`＆`/parentheticals/non-JP/mixed labels without stripping or rewriting; checks ambiguity before eligibility; requires `dialogue`/`all` context and `mode == "auto"` on both matching and canonical rows; drops `unit_overrides` veto; keeps `source="unambiguous_story_speaker"` distinct from `"verified"`), and `collect_active_cast_briefing()` (merges speakers and referenced ledger characters, ranked by frequency descending → first appearance → entity ID).
- **`core/glossary_plugin/prompt_builder.py`**
  - Upgraded `_sanitize_prose_field()` (strips C0/C1 control chars and U+2028/U+2029, collapses newlines/whitespace runs, defangs directive lines including fences, inline fence runs, and `[[G_` placeholder lookalikes) and added `_sanitize_list_items()` for tuple fields.
  - Upgraded `build_glossary_micro_prompt()` with backward-compatible kwargs (`cast_items`, `withheld_speakers`, `include_metadata_directives`, `metadata_fields`), exact mandatory protocol + worst-case omission summary reservation (raises `GlossaryLimitError` instead of slicing output), 3-tier `50% / 25% / 25%` initial share allocation over populated tiers (`Tier 1` speaking voices with `pronoun`, non-default `self_ref_style`, `first_person_jp`, `calls_yuuki`, `speech_markers_jp`, `tone`, `tl_guidance`; `Tier 2` non-voiced speakers + referenced cast; `Tier 3` `prompt_only` terms, masked nickname hints, winning stutter skips), skip-oversized row scanning, deterministic surplus rollover (`3 -> 1 -> 2`), and separate per-tier included/omitted counts vs. `withheld_speakers`.
- **`core/glossary_plugin/__init__.py`**
  - Exported `NON_CHARACTER_SPEAKER_LABELS`, `CastBriefingItem`, `WithheldSpeakerNote`, `resolve_story_speaker_evidence`, and `collect_active_cast_briefing`.
- **`core/story_glossary.py` (NEW)**
  - Pure-Python, zero-Tk, zero-`misora` bridge owning no session store, clipboard, filesystem I/O, or Undo state.
  - Exposes `MULTISEGMENT_POLICY_FLAT_FIRST = "dec17_flat_first"`, `compute_segment_signature()`, `compute_raw_segments_sha256()`, `DurableTargetDescriptor` (process-independent, zero persisted `Record.uid`), `StoryExportPlan`, `build_live_target_snapshots()`, `prepare_story_glossary_export()` (with PR-2-ready `extra_ledger_items`, `extra_unmasked_terms`, `extra_stutters`, `include_metadata_directives`, `metadata_fields`), and `stage_glossary_candidates()` (private `StoryDocument` clone, strict UID/ordinal resolution, `DEC-17` `inject_box(..., new_speaker=None, new_text=..., seg_texts=None)` flat-first redistribution on changed boxes only, no-op original-split preservation, Box 0 metadata & untargeted raw-segment invariance, and `scan_story_doc_xu003()` gate).
- **`misora.py`**
  - Added missing `is_continuation_record`, `core.glossary_plugin`, `core.glossary_plugin.models`, and new `core.story_glossary` imports in both `misora.core` and `core` fallback branches.
  - Delegated `_build_live_glossary_snapshots()`, `on_copy_ai_prompt()` preparation/preflight/prompt assembly (retaining the zero-eligible ordinary-copy fallback dialog, `allow_metadata=False`, clipboard `is True` check, `_glossary_test_hook("after_clipboard_set")`, post-clipboard revalidation, and session budget check), and `_apply_glossary_candidates_atomically()` staging to `core/story_glossary.py` with `allow_multisegment=True`.
  - Updated Copy toast/status summary to show `voices`, `cast`, `hints`, omissions, and explicit `dec17_flat_first` multi-segment count.

## Verification Status

- **Run:** Single BOM-safe in-memory `compile()` check (`python -B -W error::SyntaxWarning`) across all 6 created/modified Python files → `COMPILE OK: 6 files`.
- **Unverified (stopped before tests & chores per directive):**
  - No new unit/contract test file authored.
  - No test suites executed (neither focused nor 37/38-suite CI matrix).
  - No live `glossary.json` / `7023000.unity3d` runtime verification or GUI Copy spot-check run.
  - Zero-Tk fresh-process import guard not yet executed.

## Test Focus

- `resolve_story_speaker_evidence()`: narration/blank/unknown/placeholder sentinels, composite `&`/`＆`, parentheticals `キャラ（？）`, non-JP/mixed labels, cross-entity ambiguity before filtering, `context_gated` rows & gated aliases to auto canonical rows (`Maho`/`Rin` fail-closed), `ineligible_context`, `unit_overrides` non-regression, `voice_missing` vs `voice_exclusion_unverified` vs `excluded_unit` keeping Tier 2 cast identity intact, and `DL-03` restoration waivers staying strictly on `source == "verified"`.
- `build_glossary_micro_prompt()`: hostile scalar + tuple prose sanitization (`@@`, `GLOSS-SESSION:`, `=====`, fences, `[[G_`, U+2028/U+2029, C0/C1 controls), 3-tier `50% / 25% / 25%` saturation & rollover `3 -> 1 -> 2`, skip-oversized row scan, exact protocol reservation raising `GlossaryLimitError` on tiny `max_chars` (no slicing), metadata directive toggle, omission arithmetic, determinism with fixed nonce, and backward compatibility with `tests/test_glossary_v3_headless_contract.py`.
- `core/story_glossary.py` + `misora.py`: both `misora.core` and `core` import paths, fresh-process zero-Tk import, removed/foreign/duplicate segment UID rejection, multi-segment (`len(segs) >= 1`) export/verify/staged-apply round-trip (`DEC-17` flat-first preserving `wait`/`chara`/`voice` records, trailing breaks, leading blank segments, no-op original splits, Box 0 metadata immutability, `XU003` rejection), `PA-04` continuation & locked box exclusion, clipboard failure/drift rollback, `_glossary_test_hook` seams, `DocumentRecordsDelta` Undo/Redo, and 55/26/13 mixin callable locks.
- Real read-only data checks: `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` (26/27 flagship voice reach, `Maho`/`Rin` withheld) and `D:\A\Misora\sample\7023000.unity3d` (33/33 boxes incl. 30 multi-segment, 0 voices, dynamic cast + hints).

## Remaining Chores

- Author `tests/test_glossary_v3_dynamic_prompt_contract.py`.
- Update all 5 CI suite-count pins (`37 -> 38`) while keeping `__version__ = "1.4.15.38"`:
  1. `.github/workflows/ci-headless.yml`
  2. `tests/test_pa04_headless_contract.py`
  3. `tests/test_pa05b_headless_contract.py`
  4. `tests/test_mecab_ruby_headless_contract.py` (including literal `"len(registered), 37"` check against PA-04)
  5. `tests/test_glossary_v3_headless_contract.py`
- Run focused + full 38-suite headless CI matrix (local + hosted Ubuntu/Windows), zero-`.pyc` check, and live `glossary.json` / `7023000.unity3d` GUI Copy spot-check.
- Surgically update `docs/specs/TECHNICAL_SPEC.md` and `docs/architecture/ARCHITECTURE.md` (keeping `PROJECT_STATE.md` <= `15,360` bytes).
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` via `tools/generate_symbol_index.py` and pass `--check`.
- After PR 1 is verified and merged onto `main`, proceed to **PR 2 (`Phase A3 / core/story_batch/` CLI)**.
