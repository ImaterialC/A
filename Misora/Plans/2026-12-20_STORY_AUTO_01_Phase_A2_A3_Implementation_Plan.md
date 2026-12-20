# Implementation Plan — Option A Phase A2 (`GLOSS-02` Dynamic Glossary-Driven AI Prompts) & Phase A3 (Zero-Tk Headless Story Batch CLI/API)

- **Date:** 2026-12-20 (WIB)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #55 (`STORY-AUTO-01`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@f6677cdc00e8f6143095737aeb2e36fb64e90ce5` (internal `1.4.15.38`, post-PR #50 `GLOSS-01` merge)
- **Roadmap Reference:** `ImaterialC/A` `Misora/Plans/2026-12-19_Next_Priority_Batch_Story_Pipeline_And_Dynamic_Glossary_Prompt.md`
- **Read-Only Live Data Audited:** `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` (v3, 348 entries, 157 active characters, 27 `character_voices`), `D:\A\Misora\sample\7023000.unity3d` (`storydata_7023000`, 474 records, 33 dialogue boxes), `ImaterialC/Leave-it-to-Mimi` (`binding.py`, `splitter.py`, `v3_batching.py`, `importer.py`, `validator.py`)

---

## Goal Description

Complete **Option A** inside `ImaterialC/Misora-Editor` ahead of Option B (the external `"Leave-it-to-Mimi"`-style full batch story orchestrator):

1. **Phase A2 (`GLOSS-02` — Dynamic Glossary-Driven AI Prompts):**
   - Close the `GLOSS-01` speaker/character gap so active unambiguous speakers and referenced cast in a story/chunk automatically receive compact, deterministic, fail-closed voice, pronoun, self-reference, avoid-term, guild, and nickname briefings synthesized from Canonical Glossary v3.
   - Share **one pure-Python story-export & dynamic-prompt synthesis path** between interactive Misora GUI (`AI Prompt` / `Copy AI Prompt`) and headless batch CLI exports, while preserving `core/glossary_plugin/`'s zero-Tk, zero-`StoryDocument` stdlib-only isolation (`DEC-27`).
2. **Phase A3 (`STORY-BATCH-01` — Zero-Tk Headless Story Batch CLI/API in `core/`):**
   - Provide a pure-Python, zero-Tk API and CLI (`python -m core.story_batch`) supporting single-bundle and directory-batch execution of the complete story localization loop:
     `extract` (`.unity3d` JP script + metadata + AST fingerprints) -> `export` (chunked, snapshot-bound immutable workpacks with Glossary v3 placeholders + Phase A2 dynamic prompts) -> `verify` / `putback` (anti-drift, completeness, placeholder restoration, `XU003` / protected-span / `DEC-17` segment-cardinality / locked-box validation) -> `rebuild` (atomic `.unity3d` repack with `packer="original"` + binary reopen verification).

---

## Empirical Findings & Architectural Criticisms (Live Data Audit)

Probing the live codebase, live Canonical Glossary v3 (`glossary.json`), and the real story bundle (`7023000.unity3d`) uncovered **four critical issues** that directly shape the design:

### 1. Major Blocker on Real Bundles: 91% of Real Story Boxes Are Multi-Segment
- Inspecting `D:\A\Misora\sample\7023000.unity3d` (`storydata_7023000`, 33 boxes) revealed **30 out of 33 boxes (90.9%) have `len(box.segs) > 1`** (2 to 7 `print(6)` segments interleaved with `wait(13)` and `chara(3)` expression commands). Only 3 boxes (`#6`, `#21`, `#32`) have `len(segs) == 1`.
- `GLOSS-01`'s current GUI export loop (`misora.py:13774`, `misora.py:14247`) excludes all `len(segs) != 1` boxes (`excluded_multiseg`). If left unchanged, **Glossary Copy / Headless Batch skips 30 of 33 boxes on `7023000.unity3d`**!
- **Why this is cleanly solvable under existing `DEC-17`:**
  - `StoryDocument.inject_box(idx, new_speaker=None, new_text=text)` (with `seg_texts=None`) ALREADY implements `DEC-17`'s approved 3-branch flat-text redistribution fallback: it writes the translated body into the first non-empty segment, fills sibling segments with `""` (serialized as `DEF-01` `" "` in binary), preserves the trailing break, and preserves every intervening `wait(13)`, `chara(3)`, `touch(12)` voice cue, unknown command, record UID, and exact `len(box.segs)` cardinality!
  - `ExportTarget.segment_signature = (len(segs), tuple(cmd_ids))` and `verify_and_restore_response()` ALREADY validate arbitrary multi-segment signatures!
- **Criticism / Fix:** Both Phase A3 (headless batch) and Phase A2 (unified story export, pending owner sign-off below) should support `len(segs) >= 1` dialogue/narration boxes via `DEC-17` `inject_box(..., seg_texts=None)`, while asserting exact pre/post `segment_signature` and all-segment UID preservation (and keeping `PA-04` continuation boxes and locked boxes excluded).

### 2. Dynamic Prompt Sparsity & `DL-03` Identity Safety (`GLOSS-02`)
- Live `glossary.json` has **157 active characters**, of which:
  - **150** have `mode == "auto"` with **zero surface collisions** across all active characters.
  - **7** have `mode == "context_gated"` (`1004 クリア`, `1108 マホ`, `1130 リン`, `1150 斜`, `1155 雪`, `1156 晶`, `1157 主人公`) — specifically capturing the `Maho` (`139301` GuP) and `Rin` (`112501` Deremas) collab collisions and common-word overlaps.
  - Only **27 of 157** characters currently have `character_voices` entries (`Pecorine`, `Kokkoro`, `Kyaru`, `Maho`, etc.). **Neither `ヒヨリ` (`1100`) nor `マツリ` (`1106`) in `7023000.unity3d` has a `character_voices` entry yet!**
  - Furthermore, `core/glossary_plugin/prompt_builder.py:128-135` currently omits `voice.first_person_jp` and `voice.speech_markers_jp` even when a `CharacterVoice` is authorized, despite `CharacterVoice` storing both fields.
- **Criticism / Fix:**
  1. **Never weaken `resolve_speaker_evidence(..., evidence_kind="display_only")`** — it is pinned by the upstream `v3-safe-external-1` vector `display-is-not-identity` in `tests/test_glossary_v3_headless_contract.py:192`.
  2. Add a dedicated fail-closed story speaker resolver (`resolve_story_speaker_evidence()`) that resolves a speaker label **only when** it uniquely matches one active `character` entry with `mode == "auto"`, zero surface collisions, zero `unit_overrides` conflict, and (when `unit_id` is absent) empty `voice.exclude_unit_ids`. It stamps `source="unambiguous_story_speaker"` (distinct from `"verified"`), which authorizes dynamic prompt briefing (`voice_allowed=True` when a voice exists) while keeping `verify_and_restore()`'s self-reference drop waiver strictly conservative (`source == "verified"` only, preserving `DL-03` unchanged!).
  3. Expand `build_glossary_micro_prompt()` into a **3-tier dynamic story briefing** (Voices -> Active Cast & Pronouns/Avoid -> Active Guilds/Terms/Nicknames/Stutters) and include `first_person_jp` + `speech_markers_jp`. That way `7023000.unity3d` immediately gets rich dynamic guidance (`Hiyori`, `Matsuri`, `Yuuki`/`Kishi-kun`, `Yui`, `Rei [avoid: Ray]`, `Tomo`, `Luna`, `Nightmare`, `Landosol`), while a Pecorine/Kokkoro/Kyaru/Maho story gets full voice profiles for Pecorine/Kokkoro/Kyaru and stays fail-closed on Maho!
  4. **Never infer identity from `chara` sprite IDs** (e.g., `chara(3) args=['100111', '2']` in `7023000.unity3d`): story sprite IDs are not MasterDB `unit_id`s and multiple characters share stage commands (`DL-03` explicitly forbids unit arithmetic).

### 3. Box 0 Metadata (`title`, `subtitle`, `summary`) in Zero-GUI Batch Workflows
- `7023000.unity3d` contains Japanese Box 0 metadata (`title='虎たちの邂逅'`, `subtitle='虎たちの邂逅'`, `summary='ルナの塔に挑む{playername}とヒヨリのもとへ...'`).
- `GLOSS-01` explicitly forbade `@@!title`/`@@!subtitle`/`@@!summary` in GUI glossary responses (`session.py:184`). In Option B ("user never opens Misora GUI"), omitting Box 0 metadata leaves story titles and episode summaries untranslated in rebuilt `.unity3d` bundles!
- **Criticism / Fix:** Add opt-in `allow_metadata: bool = False` to `parse_canonical_sparse_csif()` (default `False` so `GLOSS-01` GUI stays 100% unchanged). In Phase A3 workpacks, export Box 0 metadata (`title`, `subtitle`, `summary`) in part 1 when present (masked via `GlossaryEngine`, tracked with independent ledgers & `ProtectedSignature`s in `workpack.json`, restored & `XU003`-scanned before `staged_doc.set_metadata()`).

### 4. `save_bundle_story()` In-Place Assumption vs. Separate Output Path
- In `core/bundle_io.py:313-338`, passing `expected_source_sha256` to `save_bundle_story()` checks `out_path.is_file()` and hashes `out_path`, raising `ExternalBundleModifiedError` if `out_path` is a **new output path** (`out_path != src_path`).
- Headless batch CLI MUST default to writing rebuilt bundles to a **separate `--out` / `--out-dir`** (never mutating source bundles in-place unless `--in-place` is explicitly requested!).
- **Fix:** Add an optional backward-compatible `source_path: Optional[Union[str, Path]] = None` parameter to `save_bundle_story()` (default `None` -> checks `out_path`, 100% existing behavior; when provided -> validates `expected_source_sha256` against `source_path`, while writing atomically to `out_path` via same-dir `.tmp` + full UnityPy verification + `os.replace`, followed by headless post-write binary reopen verification!).

---

## PR Split Recommendation: Two Sequential PRs (Strongly Recommended)

| Dimension | Option 1: Single Combined PR (`A2 + A3`) | **Option 2: Two Sequential PRs (`PR 1 = A2`, `PR 2 = A3`) — RECOMMENDED** |
|---|---|---|
| **GUI (`misora.py`) Blast Radius** | Mixed with brand-new CLI, workpack schema, and bundle rebuild code | **PR 1** touches `core/glossary_plugin/`, `core/story_glossary.py`, and thin `misora.py` wiring only; **PR 2 touches ZERO GUI / `misora.py` / `ui/` files!** |
| **Review & Lead Audit Speed** | Large (~1,800+ LOC), couples `DL-03` prompt design debates with CLI/workpack schema debates | Two tight, focused PRs (~600–900 LOC each), matching Misora's proven `PA-02a/b` & `PA-05a/b` discipline |
| **Runtime Dependencies in CI** | UnityPy bundle tests mixed with pure-stdlib glossary contract tests | **PR 1** is 100% pure stdlib (zero UnityPy); **PR 2** cleanly isolates UnityPy lazy-load & disposable `.unity3d` round-trip tests |
| **Incremental Value** | Nothing ships until CLI + workpacks + rebuild are all audited | **PR 1** immediately upgrades Misora GUI Copy AI Prompt with live dynamic voices/cast & multi-segment support while PR 2 builds cleanly on its frozen pure-Python contract |
| **CI Suite Pin & N-4 Churn** | One pin bump (`37 -> 39`) | Clean monotonic bumps (`37 -> 38` in PR 1, `38 -> 39` in PR 2) with exact-HEAD verification per PR |

**Verdict:** Execute as **two sequential PRs**:
1. **PR 1 (`feature/gloss-02-dynamic-prompt`):** Phase A2 — Dynamic Glossary-Driven AI Prompts (`GLOSS-02`), fail-closed unambiguous story speaker/cast resolver, 3-tier `build_glossary_micro_prompt()`, shared zero-Tk `core/story_glossary.py` bridge (preserving `core/glossary_plugin/`'s zero-`StoryDocument` boundary), multi-segment eligibility (if approved), and thin `misora.py` wiring.
2. **PR 2 (`feature/story-batch-cli`):** Phase A3 — Zero-Tk Headless Story Batch CLI/API (`core/story_batch/`), `extract` / `export` / `verify` / `rebuild` pipeline, snapshot-bound immutable workpacks (`binding_sha256`), chunking, Box 0 metadata workpack support, locked/human-box preservation, and real disposable `7023000.unity3d` E2E verification.

---

## User Review Required

> [!IMPORTANT]
> **Please confirm these 4 architectural decisions before implementation begins:**
> 1. **PR Split:** Confirm **two sequential PRs** (`PR 1 = Phase A2 / GLOSS-02`, `PR 2 = Phase A3 / Headless Story Batch CLI`) rather than one combined PR.
> 2. **Multi-Segment Boxes (`len(segs) > 1`) in GUI Glossary Copy (PR 1):** Since 30/33 (90.9%) boxes in real story bundle `7023000.unity3d` are multi-segment, should **both** Phase A2 GUI Glossary Copy AND Phase A3 Headless Batch enable multi-segment boxes via `DEC-17` `inject_box(..., seg_texts=None)` (updating `TECHNICAL_SPEC.md` `DEC-27` accordingly), OR keep GUI Glossary Copy single-segment-only and enable multi-segment only in Phase A3? *(Recommended: enable in BOTH via the shared `core/story_glossary.py` bridge so GUI and CLI behave identically on real Priconne stories.)*
> 3. **Box 0 Metadata (`title`, `subtitle`, `summary`) in Phase A3 Workpacks:** Confirm including Box 0 metadata in Phase A3 headless workpacks by default (via opt-in `allow_metadata=True` on canonical sparse CSIF, leaving GUI `GLOSS-01` `allow_metadata=False` untouched), with `--no-metadata` flag to omit.
> 4. **Governance & Persistence Boundary (`DEC-27` / `DEC-29`):** Confirm:
>    - Keeping `verify_and_restore()` self-reference drop waivers strictly gated on `source == "verified"` (so `unambiguous_story_speaker` authorizes dynamic prompt voices/cast without weakening `DL-03` restoration verification).
>    - Documenting Phase A3's user-requested `--out-dir` immutable workpack JSON manifests as a headless CLI batch artifact (`DEC-29` / `DEC-27` addendum), strictly separate from Misora GUI's in-memory-only session store and `misora_config.json`.

---

## Open Questions

> [!NOTE]
> These secondary preferences have sensible defaults in the plan below; override any if you prefer differently:
> - **Default Chunk Size in `export`:** Default `--max-boxes 60` (and `--max-chars 12000`, or `--max-boxes 0` for single whole-story workpack up to `MAX_EXPORT_TARGETS = 1024`)?
> - **Response Format in Phase A3:** Plan uses **Canonical Sparse CSIF (`GLOSS-SESSION: <nonce>` + `@@#N|Speaker`)** to share 100% of `core/glossary_plugin/session.py` verification and avoid JSON quote/newline escaping failures in dialogue-heavy stories. Do you also want an optional JSON response adapter in A3, or keep A3 strictly Canonical Sparse CSIF and let Option B wrap it if ever needed? *(Recommended: Canonical Sparse CSIF only in A3.)*
> - **Soft-Flag Gating in `rebuild`:** Plan fails closed on both `hard_errors` AND `soft_flags` by default, requiring explicit `--accept-soft-flags` to proceed with soft flags (while `hard_errors` and `XU003` leaks are NEVER bypassable). Confirm this default?

---

## Shared Pure-Python Architecture (Zero-Tk Boundary)

```mermaid
flowchart TD
    subgraph PureStdlib["core/glossary_plugin/ (Pure stdlib · Zero Tk · Zero StoryDocument)"]
        L["loader.py / validation.py<br/>ImmutableCatalogue (read-only)"]
        C["context.py<br/>resolve_speaker_evidence() [DL-03 intact]<br/>resolve_story_speaker_evidence() [NEW]<br/>collect_story_cast_briefing() [NEW]"]
        E["engine.py<br/>GlossaryEngine.substitute()<br/>verify_and_restore()"]
        P["prompt_builder.py<br/>build_glossary_micro_prompt() [3-tier dynamic]"]
        S["session.py<br/>ExportGeneration / verify_and_restore_response()<br/>parse_canonical_sparse_csif(allow_metadata=...)"]
        G["guardrails.py<br/>scan_story_doc_xu003() / XU003_LEAK_RE"]
    end

    subgraph StoryBridge["core/story_glossary.py (Zero Tk · Shared GUI + CLI Bridge)"]
        B1["prepare_story_glossary_export()<br/>Eligibility + masking + speaker/cast resolution + dynamic prompt"]
        B2["build_live_target_snapshots()<br/>UID + segment_signature + lock/continuation capture"]
        B3["stage_and_apply_glossary_candidates()<br/>Staged StoryDocument copy + DEC-17 + XU003 verification"]
    end

    subgraph GUI["Misora GUI Host (PR 1)"]
        M["misora.py<br/>on_copy_ai_prompt() / on_paste_glossary_response()"]
        U["ui/ai_prompt_panel.py<br/>Status/toast summary (zero layout break)"]
    end

    subgraph HeadlessBatch["core/story_batch/ (PR 2 · Zero Tk · Lazy UnityPy)"]
        W1["extract.py<br/>Single/dir .unity3d -> JP extract + SHA-256"]
        W2["workpack.py<br/>Chunking + binding_sha256 + immutable workpack.json + prompt.md"]
        W3["verify.py<br/>Anti-drift + completeness + locked-box + verify_and_restore"]
        W4["rebuild.py<br/>Staged apply + atomic save_bundle_story() + binary reopen check"]
        CLI["__main__.py / cli.py<br/>python -m core.story_batch {extract,export,verify,rebuild}"]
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
- Add immutable briefing dataclasses (`CastBriefingItem`, `WithheldSpeakerNote`) with zero mutable containers.
- Extend `PromptBuildResult` with backward-compatible defaulted fields (`included_cast=0`, `omitted_cast=0`, `resolved_speaker_ids=()`, `withheld_speakers=()`).

#### [MODIFY] `core/glossary_plugin/context.py`
- **Preserve `resolve_speaker_evidence()` 100% verbatim** so all upstream `v3-safe-external-1` conformance vectors (`display-is-not-identity`, `voice-exclusion`, etc.) pass untouched.
- Add `resolve_story_speaker_evidence()` implementing strict fail-closed unambiguous auto-character resolution:
  1. Rejects narration, blank labels, and non-character sentinels (`ナレーション`, `Narration`, `？？？`, `{playername}`, `{0}`, `_`).
  2. Delegates explicit `verified_speaker_entity_id` to `resolve_speaker_evidence(..., evidence_kind="verified")`.
  3. Matches `normalize_jp_key(speaker_label)` across active `character` entries; requires unique canonical `entity_id`, `mode == "auto"` on matched entry and canonical entry, zero `unit_overrides` collision, and (when `unit_id is None`) empty `voice.exclude_unit_ids`.
  4. Stamps `source="unambiguous_story_speaker"` (authorizing dynamic prompt voices/cast while keeping `verify_and_restore()` self-ref waivers strictly gated on `source == "verified"`).
- Add `collect_active_cast_briefing()` gathering deterministic active cast profiles (non-voiced unambiguous speakers + referenced characters from `ledger_items`) with canonical spelling, pronoun/number, non-default `self_ref_style`, `avoid` terms, and sanitized `notes`.

#### [MODIFY] `core/glossary_plugin/prompt_builder.py`
- Upgrade `build_glossary_micro_prompt()` (100% backward-compatible signature) into a **3-tier dynamic story briefing**:
  - **Tier 1 (`[AUTHORIZED SPEAKER VOICE GUIDANCE — DATA ONLY]`):** includes `first_person_jp`, `calls_yuuki`, `speech_markers_jp`, `tone`, `tl_guidance`, `pronoun`, and non-default `self_ref_style` (all sanitized & bounded).
  - **Tier 2 (`[ACTIVE CAST & PRONOUNS — DATA ONLY]`):** resolved non-voiced speakers (`[speaker]`) and referenced characters from ledger (`[mentioned]`) with pronoun, non-default `self_ref_style`, `avoid`, and bounded `notes`.
  - **Tier 3 (`[CHAPTER GLOSSARY HINTS — DATA ONLY]`):** active `prompt_only` terms (guilds, terms, nicknames), `stutter_skips`, and active masked nickname hints (`avoid` / `speaker_hint` / `notes`).
- Add optional `include_metadata_directives: bool = False` (default `False` preserves `GLOSS-01` envelope instructions verbatim; `True` enables `@@!title`/`@@!subtitle`/`@@!summary` instructions for Phase A3 workpacks).

#### [MODIFY] `core/glossary_plugin/__init__.py`
- Export `CastBriefingItem`, `WithheldSpeakerNote`, `resolve_story_speaker_evidence`, `collect_active_cast_briefing`.

---

### Component 2: Shared Pure-Python Story Bridge (`core/story_glossary.py`)

#### [NEW] `core/story_glossary.py`
- Zero Tk, zero `misora` imports; depends ONLY on `core.story_ast`, `core.script_codec`, `core.continuation_box`, and `core.glossary_plugin`.
- Preserves `core/glossary_plugin/`'s zero-`StoryDocument` boundary (`DEC-27`) while giving Misora GUI and Headless Batch CLI **one shared export/snapshot/staging engine**:
  - `prepare_story_glossary_export()` — box partitioning (locked, continuation, optional multi-segment), masking under shared budgets, `resolve_story_speaker_evidence()`, dual sparse CSIF round-trip preflight, 3-tier dynamic prompt synthesis.
  - `build_live_target_snapshots()` — canonical `LiveTargetSnapshot` map by primary record UID.
  - `stage_glossary_candidates()` — staged `StoryDocument` copy, strict UID resolution, `inject_box(..., new_speaker=None, new_text=...)`, `DEC-17` `segment_signature` invariance check, and `scan_story_doc_xu003()` zero-leak check.

---

### Component 3: Thin Misora GUI Wiring & Governance (PR 1)

#### [MODIFY] `misora.py`
- Delegate `_build_live_glossary_snapshots()`, `on_copy_ai_prompt()`, and `_apply_glossary_candidates_atomically()` staging to `core/story_glossary.py`, preserving all clipboard revalidation, `_glossary_test_hook` seams, `DocumentRecordsDelta` Undo rollback, and Dormant/Unavailable behavior.
- Surface compact dynamic prompt counts (`voices`, `cast`, `hints`) in toast/status output.

#### [NEW] / [MODIFY] Tests, CI & Docs (PR 1)
- `[NEW]` `tests/test_glossary_v3_dynamic_prompt_contract.py`
- `[MODIFY]` `.github/workflows/ci-headless.yml`, `tests/test_glossary_v3_headless_contract.py`, `tests/test_pa05b_headless_contract.py` (CI suite count pin `37 -> 38`)
- `[MODIFY]` `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md`
- `[REGENERATE]` `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` PASS)

---

## Proposed Changes — PR 2: Phase A3 (Zero-Tk Headless Story Batch CLI/API in `core/`)

> **Zero GUI / `misora.py` / `ui/` changes in PR 2.**

### Component 1: Minimal Backward-Compatible Hooks
- `[MODIFY]` `core/bundle_io.py`: add optional `source_path: Optional[Union[str, Path]] = None` kwarg to `save_bundle_story()` so separate-output atomic rebuilds verify `expected_source_sha256` against `source_path` while writing atomically to `out_path`.
- `[MODIFY]` `core/glossary_plugin/session.py`: add `parse_canonical_sparse_csif_with_metadata()` (leaving `parse_canonical_sparse_csif()` default `allow_metadata=False` 100% unchanged for `GLOSS-01` GUI).

### Component 2: `core/story_batch/` Package
- `[NEW]` `core/story_batch/__init__.py` — clean Python API for direct Option B orchestration.
- `[NEW]` `core/story_batch/models.py` — immutable `StoryExtract`, `WorkpackMetadataTarget`, `StoryWorkpackManifest`, `WorkpackVerifyReport`, `RebuildReport`, canonical JSON + `binding_sha256` helpers (modeled after `Leave-it-to-Mimi/src/mimi/workpack/binding.py`).
- `[NEW]` `core/story_batch/extract.py` — fail-closed `.unity3d` discovery (rejects symlinks/reparse points), headless extraction (`load_bundle_story_with_fingerprint` + `dispose_unity_env`), JSON/CSIF/v2 read-only export.
- `[NEW]` `core/story_batch/workpack.py` — deterministic chunking (`--max-boxes 60`, `--max-chars 12000`), Glossary v3 masking + Phase A2 dynamic prompt synthesis, Box 0 metadata workpack support, locked/human-box preservation (`--locked-boxes`, `--preserve-dir`), immutable `workpack.json` + `prompt.md` + `batch_manifest.json` atomic emission.
- `[NEW]` `core/story_batch/verify.py` — strict anti-drift (`binding_sha256`, `source_bundle_sha256`, `story_binary_sha256`, `glossary_sha256`), `GLOSS-SESSION` nonce & sparse CSIF verification via `verify_and_restore_response()`, completeness gating (`--require-complete` default ON), optional pure-Python monospace word-wrap (`--wrap-max-chars`) with post-wrap `XU003`/protected-markup rescan, soft-flag reporting.
- `[NEW]` `core/story_batch/rebuild.py` — refuses in-place overwrite without `--in-place`, validates multi-part disjointness & completeness, fails closed on `hard_errors` and (unless `--accept-soft-flags`) `soft_flags`, stages mutations via `core/story_glossary.stage_glossary_candidates()`, runs `scan_story_doc_xu003()` on AST + v2 text, writes atomically via `save_bundle_story(..., packer="original")`, and runs post-write binary reopen round-trip verification (`reopen_verified=True`).
- `[NEW]` `core/story_batch/cli.py` & `core/story_batch/__main__.py` — `python -B -m core.story_batch {extract,export,verify,rebuild}` with structured JSON output and deterministic exit codes (`0` = clean pass, `2` = validation/drift/XU003/soft-flag rejection, `1` = I/O/runtime error).

### Component 3: Tests, CI & Docs (PR 2)
- `[NEW]` `tests/test_story_batch_headless_contract.py`
- `[MODIFY]` `.github/workflows/ci-headless.yml`, `tests/test_glossary_v3_headless_contract.py`, `tests/test_pa05b_headless_contract.py` (CI suite count pin `38 -> 39`)
- `[MODIFY]` `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md`, `docs/project/DECISIONS.md` (`DEC-29` headless story batch CLI/workpack contract)
- `[REGENERATE]` `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` PASS)

---

## Verification Plan

### PR 1 (`Phase A2 / GLOSS-02`)
- `python -B -W error::SyntaxWarning -m unittest tests.test_glossary_v3_dynamic_prompt_contract tests.test_glossary_v3_headless_contract -v`
- Zero-Tk import assertion on `core.glossary_plugin` and `core.story_glossary`.
- Full 38-suite headless CI test matrix + BOM-safe in-memory `compile()` check + `tools/generate_symbol_index.py --check` + zero `.pyc`.
- Live read-only check on `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` + `D:\A\Misora\sample\7023000.unity3d` (33/33 boxes, dynamic cast + terms, fail-closed Maho/Rin/narration).

### PR 2 (`Phase A3 / STORY-BATCH-01`)
- `python -B -W error::SyntaxWarning -m unittest tests.test_story_batch_headless_contract tests.test_glossary_v3_dynamic_prompt_contract tests.test_glossary_v3_headless_contract tests.test_bundle_io tests.test_script_codec -v`
- Zero-Tk import assertion on `core.story_batch` and `core.story_batch.cli`.
- End-to-end disposable `.unity3d` verification on a scratch copy of `D:\A\Misora\sample\7023000.unity3d`:
  - `extract` -> `export --max-boxes 20` (2 chunks + Box 0 metadata) -> `verify` -> `rebuild --out <scratch>/7023000_rebuilt.unity3d` (`reopen_verified=True`, 474 records, 33 boxes, multi-segment cardinality preserved, `xu003_clean=True`, source SHA-256 unchanged).
  - Negative red-team tests: `XU003` leak blockade, dropped box completeness rejection, source bundle SHA-256 drift, tampered `binding_sha256`, in-place overwrite refusal without `--in-place`.
- Full 39-suite headless CI test matrix + `tools/generate_symbol_index.py --check` + zero `.pyc`.
