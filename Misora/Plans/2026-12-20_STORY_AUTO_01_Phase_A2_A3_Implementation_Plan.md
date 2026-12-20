# Implementation Plan (Revision 4 — Unified) — Option A Phase A2 (`GLOSS-02` Dynamic Glossary-Driven AI Prompts) & Phase A3 (Zero-Tk Headless Story Batch CLI/API)

- **Date:** 2026-12-20 (WIB) · **Status:** Proposed for Owner GO
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #55 (`STORY-AUTO-01`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@f6677cdc00e8f6143095737aeb2e36fb64e90ce5` (internal `__version__ = "1.4.15.38"`, kept unchanged across PR 1 & PR 2)
- **Lineage Reconciled:** Roadmap (`2026-12-19`) · Plan v1 (`884b0c8c`) · Peer Synthesis (`94f203e7`) · Plan v2 (`35740d90`) · GPT Revision 3 (`c2989b5b`)
- **Live Data Verified Read-Only:** `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` (SHA-256 `0c2777a8efa51f9c2efeb115023217e0c1f1f50fec6d6028b70d47505e8864e3`, 348 entries, 157 active characters, 27 `character_voices`), `D:\A\Misora\sample\7023000.unity3d` (SHA-256 `2b601d303dc5cf6909259d6987fa9fa07bb9301d7de0b4c2d6fda4e36dbfe0f2`, `storydata_7023000`, `path_id = -839459561337789838`, raw script SHA-256 `a62d09c543e6293b76c1ba09e8a616952d4bb9058e2499bb6968bf5404d057f2`, 474 records, 33 dialogue boxes)

---

## Goal Description

Deliver **Option A** inside `ImaterialC/Misora-Editor` as **two sequential PRs** before starting Option B (the external `"Leave-it-to-Mimi"`-style full batch story orchestrator):

| PR | Branch | Scope & Boundary |
|---|---|---|
| **PR 1** · Phase A2 / `GLOSS-02` | `feature/gloss-02-dynamic-prompt` | Pure-stdlib speaker/cast/voice resolution + starvation-resistant 3-tier `build_glossary_micro_prompt()` in `core/glossary_plugin/`; lean zero-Tk `core/story_glossary.py` bridge with durable target descriptors; enable multi-segment boxes (`len(segs) >= 1`) in both GUI Glossary Copy and CLI with transparent `DEC-17` flat-first pacing disclosure; thin `misora.py` delegation preserving in-memory sessions, Box 0 exclusion (`allow_metadata=False`), Undo, hooks, and locks. |
| **PR 2** · Phase A3 / `STORY-BATCH-01` | `feature/story-batch-cli` | Branch from merged PR 1. **Zero changes to `misora.py`, `ui/`, or `core/bundle_io.py`.** Pure-Python API & CLI (`python -B -m core.story_batch {extract,export,verify,rebuild}`) over lazy UnityPy with durable cross-process identity (zero persisted `Record.uid`), Box 0 metadata default ON (`--no-metadata` opt-out, exempt from dialogue wrap per `DEC-08`), Canonical Sparse CSIF responses only, pinned glossary snapshots, review-digest-bound soft-flag acceptance, and scratch-copy separate-output rebuild with `DEF-01` binary fixed-point reopen verification. |

Keep `__version__ = "1.4.15.38"` unchanged across both PRs (verified pinned in 6 headless contract suites).

---

## Reconciliation of Revision 2 (`35740d90`) vs. GPT Revision 3 (`c2989b5b`)

Every live baseline fact was independently verified against `D:\Misora-Editor`, `7023000.unity3d`, and `glossary.json`:

### Adopted Upgrades from GPT Revision 3 (`c2989b5b`)
1. **Zero modifications to `core/bundle_io.py`:** Keep both `load_bundle_story_with_fingerprint()` and `save_bundle_story()` completely untouched. Inspect `env.objects` directly in `core/story_batch/` after load, and execute separate-output rebuilds by copying the verified source bundle into a private scratch directory on the destination filesystem, patching that copy via unmodified `save_bundle_story(..., expected_source_sha256=source_sha256)` (so preflight + Gate 7 guard the exact scratch file!), reopening independently, and publishing atomically.
2. **Signed 64-bit `path_id` as canonical decimal string in JSON:** Verified `7023000.unity3d` has `path_id = -839459561337789838` (exceeds IEEE-754 safe integer `2^53 - 1`); serialize as `"-839459561337789838"`.
3. **Ordered raw-segment digest on `DurableTargetDescriptor`:** Catch silent segment redistribution with identical joined `clean_text`.
4. **Strict protocol reservation (no final string slicing) in `build_glossary_micro_prompt()`:** Reserve core protocol + nonce/envelope + footer + separators + worst-case per-tier omission summary up front; fail closed if mandatory protocol cannot fit `max_chars`.
5. **Typed `IntegrityReport.diagnostics` + review-digest-bound soft-flag acceptance:** Never infer soft-flag codes from English prose. Require `--accept-soft-flag-codes CODE,... --review-sha256 DIGEST` (bound to ordered part bindings + response byte hashes + sorted soft findings for one bundle) and drop blanket `--accept-all-soft-flags`.
6. **Exact `DEF-01` reopen invariant:** Let `B = staged.to_binary()`. Require `raw_script == B == reopened.to_binary()` AND record/argument equality to `StoryDocument.from_binary(B)` (accounting cleanly for `DEF-01` `" "` sibling spaces and `set_metadata()`'s `0..3` inserted records).
7. **Lean A3 v1 scope:** Complete-only responses (drop `--allow-partial`), no fake monospace auto-wrapping in CLI v1 (drop `--wrap-max-chars`), defer `--preserve-dir` to Option B, support metadata-only bundles/parts, and reject ambiguous duplicate active `cmd_id` `0`/`1`/`32` records.
8. **Create-if-absent atomic publish by default:** Use stdlib `os.rename()` on Windows (`FileExistsError` if destination exists — zero ctypes!) and `os.link()` + `os.unlink()` on POSIX so a pre-existing or last-second destination is never silently clobbered.

### Deliberate Pushbacks Against GPT Revision 3 (`c2989b5b`)
1. **Multi-`TextAsset` & naming (`storydata_` lockout):** Still **fail closed on every multi-`TextAsset` bundle by default** (counting unreadable `TextAsset`s too!), **but**:
   - Accept any single readable `TextAsset` that parses cleanly via `StoryDocument.from_binary()` without an arbitrary `storydata_` prefix lockout.
   - Provide an explicit `--asset-name NAME` selector escape hatch so operators are not permanently blocked on legitimate multi-`TextAsset` bundles (exact unique match required; pinned as `(asset_name, asset_path_id)` in manifests).
2. **Single outer Markdown code fence (` ``` ` / `~~~`) in CLI responses:** Keep `extract_glossary_envelope()`'s single-outer-fence stripping (still strictly rejecting preamble outside the fence, multiple fences, JSON responses, or nonce mismatch). Real LLMs (ChatGPT/Gemini/Claude) routinely wrap CSIF outputs in a single code fence; rejecting it breaks GUI/CLI parity and creates unnecessary friction in Option B.
3. **Explicit `--overwrite` opt-in for destination retries:** Keep atomic create-if-absent as the strict default (never clobbering existing outputs), while permitting explicit opt-in `--overwrite` (using pre-replace destination stat verification + bounded-retry `os.replace()` after full staging and reopen checks) so operators can retry into the same output directory cleanly when intended.
4. **Ergonomic fail-closed `--locked-boxes` for directory batches:** Do **not** force operators to list 49 empty rows with 49 SHA-256 hashes in a 50-bundle batch just to lock 3 boxes in 1 bundle. Accept a sparse versioned JSON sidecar (`schema_version: 1`) mapping `relative_path -> {source_bundle_sha256, asset_name, asset_path_id, locked_addresses}` while still strictly rejecting unmatched/extra file rows, duplicate rows, stale hashes/asset identity, booleans, Box 0, and out-of-range/duplicate ordinals (with optional `--require-all-locked-rows` if full-coverage enforcement is ever desired).
5. **Minor baseline count correction:** Live `glossary.json` has **5** active character entries containing normalized `&` (`1140 アキノ＆サレン`, `1141 アン＆グレア`, `1142 シズル＆リノ`, `1143 ハツネ＆シオリ`, `1144 ミソギ＆ミミ＆キョウカ`, all `mode="auto"`, `number="plural"`, `voice_id=None`), not 4. Rejecting composite `&`/`＆` labels before story-speaker lookup keeps all composite headers safely fail-closed.

---

## Verified Baseline Measurements

- **Canonical Glossary v3 (`glossary.json`, 156,725 bytes):**
  - 348 entries; 157 active `character` entries (150 `auto`, 7 `context_gated`: `1004 クリア`, `1108 マホ`, `1130 リン`, `1150 斜`, `1155 雪`, `1156 晶`, `1157 主人公`); 0 cross-entity surface collisions.
  - **Voice reach without trusted `unit_id`:** **26 / 27 (96.3%)** `character_voices` are `mode="auto"` with empty `exclude_unit_ids` (all flagship characters: Pecorine, Kokkoro, Kyaru, Kyouka, Kuuka, Miyako, Kaori, Makoto, Kasumi, Tamaki, Ninon, Suzuna, Anna, Nanaka, Illya, Shizuru, Rino, Chieru, Yuni, Chloe, Akino, Hatsune, Christina, Labyrista, Nephi Nela, Kaiser Insight). Only **1 / 27** (`Maho`, `1108`) is `context_gated` + `exclude_unit_ids=(139301,)`.
  - `unit_overrides` holds only `112501` (Rin) and `139301` (Maho), both already `context_gated`. Dropping naive `unit_overrides` veto prevents future alt-unit display overrides from silencing valid characters.
- **Sample Bundle (`7023000.unity3d`):**
  - 474 records, 33 boxes (`30` multi-segment with 2–7 `print(6)` segs interleaved with `wait(13)` / `chara(3)`, `3` single-segment: `#6`, `#21`, `#32`).
  - Speakers: `ヒヨリ` (15 boxes, no voice profile), `マツリ` (15 boxes, no voice profile), `ナレーション` (2), `？？？` (1) -> **0 voices**, rich Tier 2 cast (`Hiyori`, `Matsuri`, `Yuuki`, `Yui`, `Rei [avoid: Ray]`, `Tomo`, `Luna`) + Tier 3 hints (`Nightmare`, `Landosol`, `Kishi-kun [avoid: Knight-kun]`), 26 dialogue ledger items + 6 metadata ledger items.
  - Confirmed live `DEF-01` reopen behavior on Box #4: `clean_text` gained 6 trailing `" "` spaces after `from_binary(to_binary())` (`clean_text ==` was `False`), while `to_binary()` was an exact fixed point (`True`) and `Record.uid` jumped (`1..3` → `475..477`) across loads.

---

## User Review Required

> [!IMPORTANT]
> **Ready for final Owner GO on PR 1 (`Phase A2 / GLOSS-02`)** — all peer synthesis items (`94f203e7`) and GPT Revision 3 (`c2989b5b`) items are reconciled above. Confirm if you want any of the 4 pushback defaults changed before execution:
> 1. Multi-`TextAsset` bundles fail closed by default, single readable parseable `TextAsset` accepted without `storydata_` prefix restriction, and `--asset-name` supported as an explicit selector.
> 2. Single outer Markdown code fence (` ``` ` / `~~~`) accepted in CLI responses (matching `GLOSS-01` GUI `extract_glossary_envelope()`), while preamble/multi-fence/JSON remain hard-rejected.
> 3. Atomic create-if-absent publish by default (stdlib `os.rename` on Windows, `os.link`+`os.unlink` on POSIX), with opt-in `--overwrite` for deliberate destination retries.
> 4. Sparse `--locked-boxes` sidecar allowed for directory batches (rejecting unmatched/extra rows, duplicates, stale hashes/asset IDs, booleans, and invalid ordinals).

---

## Shared Pure-Python Architecture (Zero-Tk Boundary)

```mermaid
flowchart TD
    subgraph PureStdlib["core/glossary_plugin/ (PR 1 · Pure stdlib · Zero Tk · Zero StoryDocument)"]
        L["loader.py / validation.py<br/>ImmutableCatalogue (read-only)"]
        C["context.py<br/>resolve_speaker_evidence() [DL-03 intact]<br/>resolve_story_speaker_evidence() [identity != voice]<br/>collect_active_cast_briefing() [NEW]"]
        E["engine.py<br/>GlossaryEngine.substitute() / verify_and_restore()<br/>[self-ref waiver stays source=='verified' only]"]
        P["prompt_builder.py<br/>build_glossary_micro_prompt()<br/>[exact protocol reserve · 3-tier 50/25/25 · rollover 3->1->2]"]
        S["session.py<br/>ExportGeneration / verify_and_restore_response()<br/>parse_canonical_sparse_csif_with_metadata() [PR 2]"]
        G["guardrails.py<br/>scan_story_doc_xu003() / XU003_LEAK_RE"]
    end

    subgraph StoryBridge["core/story_glossary.py (PR 1 · Zero Tk · Lean Pure-Function Bridge)"]
        B1["prepare_story_glossary_export()<br/>DurableTargetDescriptor + raw-seg digest + dynamic prompt"]
        B2["build_live_target_snapshots()<br/>Runtime UID + ordered segment UIDs + lock/continuation"]
        B3["stage_glossary_candidates()<br/>Clone + strict UID/ordinal resolve + DEC-17 + XU003 check"]
    end

    subgraph GUI["Misora GUI Host (PR 1 only — ZERO touches in PR 2)"]
        M["misora.py<br/>Owns GlossarySessionStore, clipboard, Undo, hooks"]
    end

    subgraph HeadlessBatch["core/story_batch/ (PR 2 · Zero Tk · Zero bundle_io.py edits)"]
        W1["extract.py<br/>env.objects strict single/selected TextAsset guard + SHA-256"]
        W2["workpack.py<br/>Chunking + durable manifest + pinned glossary snapshot<br/>+ Box 0 metadata + sparse --locked-boxes + prompt.md"]
        W3["verify.py<br/>Anti-drift + re-derived verification + fresh UID rebind<br/>+ typed diagnostics + per-bundle review_sha256"]
        W4["rebuild.py<br/>Private scratch copy -> unmodified save_bundle_story()<br/>-> DEF-01 binary fixed-point reopen -> atomic publish"]
        CLI["__main__.py / cli.py<br/>python -B -m core.story_batch {extract,export,verify,rebuild}"]
    end

    L --> C --> P
    L --> E --> S
    PureStdlib --> StoryBridge
    StoryBridge --> GUI
    StoryBridge --> HeadlessBatch
    CLI --> W1 & W2 & W3 & W4
```

---

## Proposed Changes — PR 1: Phase A2 (`GLOSS-02` Dynamic Glossary-Driven AI Prompts)

### Component 1: `core/glossary_plugin/` (Pure Stdlib Core)

#### [MODIFY] `core/glossary_plugin/models.py`
- Add frozen immutable dataclasses:
  - `CastBriefingItem(entity_id, jp, en, pronoun=None, number="singular", self_ref_style="first_person", has_explicit_self_ref_style=False, avoid=(), notes="", role="referenced", occurrences=1)`
  - `WithheldSpeakerNote(speaker_label, reason, entity_id=None)` where `reason` distinguishes `"narration"`, `"unknown"`, `"composite"`, `"parenthetical"`, `"non_jp_or_mixed"`, `"ambiguous"`, `"context_gated"`, `"ineligible_context"`, `"voice_missing"`, `"voice_exclusion_unverified"`, `"excluded_unit"`.
- Extend `PromptBuildResult` with backward-compatible defaults: `included_cast=0`, `omitted_cast=0`, `resolved_speaker_ids=()`, `withheld_speakers=()`.

#### [MODIFY] `core/glossary_plugin/context.py`
- **Keep `resolve_speaker_evidence()` 100% unchanged** (`v3-safe-external-1` `display-is-not-identity` vector stays intact).
- Add **`resolve_story_speaker_evidence()`** separating three decisions cleanly:
  1. **Cast identity (fail-closed):** Reject narration, blank labels, unknown markers (`_`, `?`, `??`, `???`, `？`, `？？`, `？？？`, `ナレーション`, `narration`), player placeholders (`{playername}`, `{0}`), composite markers (`&`, `＆`), parenthesized qualifiers (`(...)` / `（...）`), and non-exact/translated EN labels BEFORE lookup. Never strip suffixes, split speakers, reverse-match EN, or infer units from sprite IDs. Match full `normalize_jp_key(clean_label)` across ALL active `category == "character"` entries' JP names and aliases; detect cross-entity ambiguity BEFORE filtering by eligibility; require unique canonical entity, applicable `"dialogue"` context (`"all"` or `"dialogue"` in `contexts`), and `mode == "auto"` on BOTH matching and canonical rows. Drop `unit_overrides` veto completely.
  2. **Voice authorization (independent of cast identity):** Only a resolved speaking character (`source="unambiguous_story_speaker"` or explicit `"verified"`) with a `CharacterVoice` profile and empty `exclude_unit_ids` (when `unit_id is None`, else `unit_id not in exclude_unit_ids`) receives `voice_allowed=True`. A future excluded auto voice withholds voice (`voice_exclusion_unverified`) while retaining Tier 2 cast identity. Mentioning a character in dialogue NEVER authorizes that character's voice.
  3. **Restoration waivers (`DL-03`):** `source="unambiguous_story_speaker"` is briefing-only; `verify_and_restore()` self/group drop waivers remain strictly on `source == "verified"` (and never pass inferred IDs to the legacy `speaker_id` fallback or promote them to `ReferentEvidence`).
- Add **`collect_active_cast_briefing()`** merging speakers (`role="speaker"`) and winning ledger character references (`role="referenced"`), deduplicated by canonical entity with occurrence counts, ranked by frequency descending -> first appearance -> canonical ID.

#### [MODIFY] `core/glossary_plugin/prompt_builder.py`
- Upgrade `build_glossary_micro_prompt()` (backward-compatible signature; new optional kwargs `cast_items=()`, `withheld_speakers=()`, `include_metadata_directives=False`, `metadata_fields=()`):
  - **Exact Protocol Reservation (No Final Slicing):** Compute exact length of core rules, nonce/envelope, tag/slot rules, metadata directive instruction (only when `include_metadata_directives=True` for requested fields), footer `=========================`, `\n\n` separators, and worst-case per-tier omission summary up front. Raise `GlossaryLimitError` before publication if mandatory protocol cannot fit `max_chars` (remove final string slicing!).
  - **One Bounded Sanitizer Across All Data Fields (`DL-04`/`DL-05`):** Pass every scalar and tuple/list member (`jp`, `en`, `first_person_jp`, `speech_markers_jp`, `calls_yuuki`, `tone`, `tl_guidance`, `avoid`, `speaker_hint`, `target_hint`, stutter `surface`/`snippet`, and bounded `notes`) through `_sanitize_prose_field()` (stripping control chars and Unicode line separators `\u2028`/`\u2029`, defanging `@@`, `GLOSS-SESSION:`, `=====`, fences, and `[[G_` placeholder lookalikes, bounding item count and per-field length). Keep protocol literals outside the sanitizer.
  - **Starvation-Resistant 3-Tier Allocation (`50% / 25% / 25%` + Rollover `3 -> 1 -> 2`):**
    - Tier 1 (`[AUTHORIZED SPEAKER VOICE GUIDANCE — DATA ONLY]`): 50% initial share (`en (jp)`, `pronoun`, non-default `self_ref_style`, `first_person_jp`, `calls_yuuki`, `speech_markers_jp`, `tone`, `tl_guidance`).
    - Tier 2 (`[ACTIVE CAST & PRONOUNS — DATA ONLY]`): 25% initial share (non-voiced speakers + referenced characters: `en (jp)`, pronoun/number, non-default `self_ref_style`, `avoid`, role).
    - Tier 3 (`[CHAPTER GLOSSARY HINTS — DATA ONLY]`): 25% protected initial share (`prompt_only` terms, guilds, nickname usage/avoid/speaker hints, winning stutter skips).
    - Pack whole fitting rows within initial shares (skipping an oversized row without halting the scan), pool unused space, and perform one deterministic rollover pass in priority order **Tier 3 -> Tier 1 -> Tier 2**. Omit empty headings, report per-tier included/omitted counts cleanly, and assert `len(final_text) <= max_chars`.

#### [MODIFY] `core/glossary_plugin/__init__.py`
- Export `CastBriefingItem`, `WithheldSpeakerNote`, `resolve_story_speaker_evidence`, `collect_active_cast_briefing`.

---

### Component 2: Lean Shared Pure-Python Bridge (`core/story_glossary.py`)

#### [NEW] `core/story_glossary.py`
- **Zero Tk, zero `misora` imports, zero session store, zero disk/clipboard/Undo ownership.** Depends ONLY on `core.story_ast`, `core.script_codec`, `core.continuation_box`, and `core.glossary_plugin`.
- `MULTISEGMENT_POLICY_FLAT_FIRST = "dec17_flat_first"`
- `DurableTargetDescriptor` (frozen dataclass): actual 1-based `sparse_address` (never renumbered across skips/parts), `box_index`, `kind`, `original_speaker`, `normalized_header`, `source_sha256` (UTF-8 `clean_text`), `segment_signature` (`len(segs)` + ordered `cmd_id` tuple), `raw_segments_sha256` (unambiguous length-prefixed SHA-256 over ordered `[s.raw for s in box.segs]`), `voice_cue`, plus masking/briefing payloads. **Zero persisted `Record.uid`.**
- Pure functions:
  - `prepare_story_glossary_export(...)`: enumerates eligible `len(segs) >= 1` boxes (skipping locked & `PA-04` continuation boxes), masks with `GlossaryEngine`, resolves story speakers/cast, folds optional PR-2 `extra_ledger_items` / `extra_unmasked_terms` / `extra_stutters` / `include_metadata_directives`, serializes explicit sparse CSIF, runs dual round-trip preflight, and returns `StoryExportPlan` (`generation`, `durable_targets`, `sparse_csif`, `prompt_result`, `full_payload`, exclusion counts, `multisegment_count`, `multisegment_policy`).
  - `build_live_target_snapshots(doc, *, locked_indices=None)`: validates unique primary & ordered segment UIDs, rejects removed/foreign/duplicate segment records, returns `Dict[int, LiveTargetSnapshot]` + ordered segment UID map.
  - `stage_glossary_candidates(doc, vres, *, locked_indices=None, allow_multisegment=True, after_target_hook=None)`: stages on private `StoryDocument` clone, resolves by live UID + `sparse_address`, skips no-ops (preserving unchanged boxes' original segment split!), applies changed boxes via `inject_box(..., new_speaker=None, new_text=..., seg_texts=None)` (`DEC-17` flat-first), asserts unchanged Box 0 metadata, unchanged untargeted boxes, exact `segment_signature` (`len(segs)` + `cmd_id`s), and `scan_story_doc_xu003(staged_doc) == ()`.

---

### Component 3: Thin Misora GUI Wiring, Governance & Tests (PR 1)

#### [MODIFY] `misora.py`
- Wire `core.story_glossary` in **both** `try: from misora.core... except ImportError: from core...` branches.
- Delegate `_build_live_glossary_snapshots()`, `on_copy_ai_prompt()` preparation, and `_apply_glossary_candidates_atomically()` staging to `core/story_glossary.py` with `allow_multisegment=True` (replacing both `len(segs) != 1` gates at `misora.py:13774` and `14247`).
- Preserve all GUI ownership & invariants: `GlossarySessionStore`, `allow_metadata=False`, default-OFF parity, clipboard `is True` check, post-clipboard revalidation, `_glossary_test_hook` seams, atomic `DocumentRecordsDelta` Undo/rollback, `55/26/13` mixin callable locks, and 5 Options categories.
- Show compact dynamic counts (`voices`, `cast`, `hints`, omissions) + transparent `dec17_flat_first` multi-segment count in GUI toast/status.

#### [NEW] / [MODIFY] Tests, CI Pins & Docs (PR 1)
- `[NEW]` `tests/test_glossary_v3_dynamic_prompt_contract.py`
- `[MODIFY]` **All 5 CI suite-count pins (`37 -> 38`)** (keeping `__version__ = "1.4.15.38"` UNTOUCHED):
  1. `.github/workflows/ci-headless.yml`
  2. `tests/test_pa04_headless_contract.py` (`len(registered), 38`)
  3. `tests/test_pa05b_headless_contract.py` (`38`)
  4. `tests/test_mecab_ruby_headless_contract.py` (`len(ci_suites), 38` AND `"len(registered), 38"`)
  5. `tests/test_glossary_v3_headless_contract.py` (`len(ci_suites), 38`)
- `[MODIFY]` `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md` (surgical updates: `GLOSS-02` dynamic prompt contract, `core/story_glossary.py`, transparent `DEC-17` flat-first pacing disclosure; keep `PROJECT_STATE.md` <= `15,360` bytes).
- `[REGENERATE]` `docs/architecture/MISORA_SYMBOL_INDEX.md` (`tools/generate_symbol_index.py` + `--check`).

---

## Proposed Changes — PR 2: Phase A3 (Zero-Tk Headless Story Batch CLI/API in `core/`)

> **Zero changes to `misora.py`, `ui/`, or `core/bundle_io.py` in PR 2.**

### Component 1: Shared Sparse-CSIF Metadata & Typed Diagnostics Hook (`core/glossary_plugin/session.py`)

#### [MODIFY] `core/glossary_plugin/session.py`
- Factor block-level verification cleanly out of `verify_and_restore_response()` so CLI and GUI share one verification pass without double-parsing.
- Add `ParsedSparseDocument(metadata: Mapping[str, str], blocks: Tuple[ParsedSparseBlock, ...])` and `parse_canonical_sparse_csif_with_metadata(csif_body, *, allow_metadata=False)`:
  - Existing `parse_canonical_sparse_csif()` stays 100% unchanged (`allow_metadata=False`) for GUI `GLOSS-01`.
  - When `allow_metadata=True`: accept optional leading `@@!title`, `@@!subtitle`, `@@!summary` strictly before the first `@@#N|...` block (rejecting duplicates, inline/reordered/unrequested directives, or indented headers).
- Preserve typed `GlossaryDiagnostic` entries from `IntegrityReport.diagnostics` on `ResponseVerificationResult` (never parsing English strings for soft-flag codes!).

---

### Component 2: Headless Story Batch Package (`core/story_batch/`)

Pure Python, zero Tk, lazy UnityPy via unmodified `core/bundle_io.py`:

- `[NEW]` `core/story_batch/__init__.py` — public Python API exports for Option B (`extract_bundles`, `export_workpacks`, `verify_workpacks`, `rebuild_bundles`, `StoryBatchError`, etc.).
- `[NEW]` `core/story_batch/models.py` — schema constants (`WORKPACK_SCHEMA_VERSION = 1`, `BATCH_MANIFEST_SCHEMA_VERSION = 1`, `LOCK_SCHEMA_VERSION = 1`), frozen dataclasses (`ExtractedBox`, `StoryExtract`, `WorkpackMetadataTarget`, `WorkpackBoxTarget`, `StoryWorkpackManifest`, `SoftFlagFinding`, `BundleVerifyReport`, `RebuildReport` — zero persisted `Record.uid`, `asset_path_id: str` canonical signed decimal, `multisegment_policy = "dec17_flat_first"`, `glossary_snapshot_file` basename-only + full `glossary_sha256`), strict bounded UTF-8 JSON parser, canonical `compute_binding_sha256()` (corruption/consistency digest, never authenticity signature), `compute_review_sha256()`, atomic same-dir temp writer, and reparse/symlink/aliasing guards (`normcase(realpath)` + `os.path.samefile`).
- `[NEW]` `core/story_batch/extract.py` — reparse-safe sorted `.unity3d` discovery, strict `TextAsset` inspection immediately after unmodified `load_bundle_story_with_fingerprint()` (`dispose_unity_env(env)` in `finally:`: counts ALL `TextAsset`s including unreadable ones, requires unique integral `path_id`s, accepts single readable parseable `TextAsset` or exact `--asset-name` match, fails closed on every ambiguous multi-`TextAsset` bundle listing all `(m_Name, path_id)` pairs), verifies raw script round-trip (`extract_raw_story_bytes == doc.to_binary()`), writes atomic `.extract.json` (+ optional `.jp.csif.txt` / `.v2.txt`).
- `[NEW]` `core/story_batch/workpack.py` — reads glossary once and writes deduplicated read-only `glossary_snapshot.<sha12>.json`, parses sparse `--locked-boxes FILE` (strictly rejecting unmatched/extra rows, duplicates, stale hashes/asset IDs, booleans, Box 0, out-of-range ordinals; `--preserve-dir` deferred to Option B), default-ON Box 0 metadata (`--no-metadata` opt-out, unique nonblank `cmd_id=0/32/1` in part 1 only, supports metadata-only bundles/parts), deterministic chunking (`--max-boxes 60`, `--max-chars 12000`, enforcing plugin limits across dialogue + metadata combined per part), calls PR 1's shared `core.story_glossary.prepare_story_glossary_export()`, round-trips generated input before writing, publishes complete part files before `batch_manifest.json`.
- `[NEW]` `core/story_batch/verify.py` — loads pinned `<pack_dir>/<glossary_snapshot_file>` by default (or explicit `--glossary` matching full `glossary_sha256`; never falls back to drifted live file), re-loads source bundle with strict `TextAsset` check, re-derives/compares target descriptors & `binding_sha256`, binds verified durable ordinals to **fresh** runtime `Record.uid`s, parses each response once via `extract_glossary_envelope()` (single clean outer Markdown fence allowed; preamble/multi-fence/JSON rejected) + `parse_canonical_sparse_csif_with_metadata()`, requires strict complete coverage & ascending exported order, collects typed `SoftFlagFinding`s from `IntegrityReport.diagnostics` and emits per-bundle `review_sha256`.
- `[NEW]` `core/story_batch/rebuild.py` — preflights non-overlapping/non-aliased/non-reparse paths (refuses existing output unless explicit `--overwrite`), re-verifies from inputs in-process (never trusts a prior PASS report), enforces default soft-flag rejection with `--accept-soft-flag-codes CODE,... --review-sha256 DIGEST` (single bundle via `--only` for directory packs; recorded in `RebuildReport.accepted_soft_flags`; hard errors/`XU003`/drift non-bypassable), copies source to a private scratch dir on the destination filesystem, stages dialogue (`stage_glossary_candidates()`, preserving unchanged boxes' splits) + Box 0 metadata (`set_metadata()` once, validating `0..3` inserted records and locked records), runs `scan_story_doc_xu003()` on staged AST + v2 text, writes via unmodified `save_bundle_story(..., expected_source_sha256=source_bundle_sha256)`, runs independent `DEF-01`-safe reopen verification (`raw_script == B == reopened.to_binary()` + record/argument equality to `StoryDocument.from_binary(B)` + `XU003` clean), re-checks original source independently, and publishes atomically (default create-if-absent via stdlib `os.rename` on Windows / `os.link`+`os.unlink` on POSIX; opt-in `--overwrite` via pre-replace stat check + `os.replace`). Serial per-bundle processing with exit codes `0` clean, `2` validation/review rejection, `1` I/O/runtime failure (takes precedence).
- `[NEW]` `core/story_batch/cli.py` & `core/story_batch/__main__.py` — `python -B -m core.story_batch {extract,export,verify,rebuild}`.

---

### Component 3: Hosted CI Tests, Governance & Docs (PR 2)

- `[NEW]` `tests/test_story_batch_headless_contract.py` (**100% pure-stdlib/mocked — zero `UnityPy` or `.unity3d` fixtures on Hosted CI**).
- `[MODIFY]` **All 5 CI suite-count pins (`38 -> 39`)**, keeping `__version__ = "1.4.15.38"` UNTOUCHED.
- `[MODIFY]` `docs/project/DECISIONS.md`: mint narrow **`DEC-29`** (Headless Story Batch CLI & Local Workpack Persistence, keeping `DEC-27` GUI in-memory-only intact and clarifying user-directed external prompt sharing vs. local snapshots/manifests; clean up the two stray blank lines around `DEC-27`/`DEC-28`).
- `[MODIFY]` `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md` (surgical updates; keep `PROJECT_STATE.md` <= `15,360` bytes).
- `[REGENERATE]` `docs/architecture/MISORA_SYMBOL_INDEX.md` (`tools/generate_symbol_index.py` + `--check`).

---

## Verification Plan

All Python commands run with `python -B -W error::SyntaxWarning` (BOM-safe in-memory `compile()` check only — never `py_compile`, zero `.pyc` creation).

### PR 1 (`Phase A2 / GLOSS-02`)
1. `tests.test_glossary_v3_dynamic_prompt_contract` + `tests.test_glossary_v3_headless_contract` covering: gated aliases, collisions, composites (`&`/`＆`), parentheticals, narrator, partial EN, `unit_overrides` non-regression, excluded auto voice with retained cast, verified-only waivers, hostile tuple/prose sanitization, 3-tier saturation & rollover (`3 -> 1 -> 2`), strict protocol overflow failure (no slicing), fresh-process zero-Tk bridge import, multi-segment `DEC-17` flat-first + no-op preservation + leading blank segment + trailing breaks + Undo/rollback, and GUI-vs-headless prompt parity.
2. Full 38-suite headless CI matrix (Windows + Ubuntu) + BOM-safe in-memory `compile()` + `tools/generate_symbol_index.py --check` + zero `.pyc`.
3. Local read-only verification on `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` + `D:\A\Misora\sample\7023000.unity3d` (26/27 voice reach, 33/33 boxes, 0 voices + full cast/hints on `7023000`, GUI Copy spot-check).

### PR 2 (`Phase A3 / STORY-BATCH-01`)
1. Pure-stdlib/mocked `tests.test_story_batch_headless_contract` (Hosted CI compatible: zero `UnityPy`, real `StoryDocument.to_binary()`/`from_binary()` `DEF-01` fixed-point, `set_metadata()` 0..3 insertions, metadata-only parts, single-outer-fence accepted vs preamble/multi-fence/JSON rejected, cross-process fresh UID rebinding, multi-`TextAsset` fail-closed + `--asset-name` selector, signed 64-bit string `path_id`, pinned glossary snapshot surviving live edits, sparse `--locked-boxes`, `review_sha256`-bound soft-flag acceptance vs stale/changed response rejection, create-if-absent publish + `--overwrite`, aliasing/hardlink/reparse guards, fresh-process zero-Tk/zero-UnityPy `--help` check).
2. Full 39-suite headless CI matrix (Windows + Ubuntu) + BOM-safe in-memory `compile()` + `tools/generate_symbol_index.py --check` + zero `.pyc`.
3. **Local Merge Gate with Real `UnityPy`** on disposable scratch copies of `7023000.unity3d` and `glossary.json`: fresh-process `extract` -> `export --max-boxes 20` (20 + 13 dialogue boxes + 3 metadata fields in part 1, pinned snapshot, zero `Record.uid`) -> mutate disposable live glossary -> `verify` passes via snapshot -> `rebuild` to fresh path -> independent reopen confirms `raw_script == B == reopened.to_binary()`, non-target hashes intact, `xu003_clean=True`, source unchanged -> repeat with `--locked-boxes` and `--no-metadata` + full negative red-team suite (XU003 leak, missing target, tampered manifest, source race, pre-existing destination without `--overwrite`, stale `review_sha256`). Record exact UnityPy version and `2021.3.20f1` fallback warning.
