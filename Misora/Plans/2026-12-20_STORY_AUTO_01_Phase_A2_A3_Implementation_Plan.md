# Implementation Plan (v2 — Post-Peer-Review) — Option A Phase A2 (`GLOSS-02` Dynamic Glossary-Driven AI Prompts) & Phase A3 (Zero-Tk Headless Story Batch CLI/API)

- **Date:** 2026-12-20 (WIB)
- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #55 (`STORY-AUTO-01`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@f6677cdc00e8f6143095737aeb2e36fb64e90ce5` (internal `__version__ = "1.4.15.38"`, kept unchanged across PR 1 & PR 2)
- **Roadmap Reference:** `ImaterialC/A` `Misora/Plans/2026-12-19_Next_Priority_Batch_Story_Pipeline_And_Dynamic_Glossary_Prompt.md`
- **Peer Synthesis Addressed:** `ImaterialC/A` `Misora/Reviews/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Peer_Synthesis.md` (`94f203e7`)
- **Read-Only Live Data Audited:** `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` (v3, 348 entries, 157 active characters, 27 `character_voices`), `D:\A\Misora\sample\7023000.unity3d` (`storydata_7023000`, 474 records, 33 dialogue boxes), `ImaterialC/Leave-it-to-Mimi` (`binding.py`, `splitter.py`, `v3_batching.py`, `importer.py`, `validator.py`)

---

## Goal Description

Complete **Option A** inside `ImaterialC/Misora-Editor` as **two sequential PRs** ahead of Option B (the external `"Leave-it-to-Mimi"`-style full batch story orchestrator):

1. **PR 1 — Phase A2 (`GLOSS-02` Dynamic Glossary-Driven AI Prompts + Shared Zero-Tk Story Bridge):**
   - Separate canonical story speaker identity, voice authorization, and `DL-03` restoration waiver authority cleanly in `core/glossary_plugin/`.
   - Synthesize a compact, deterministic, starvation-resistant 3-tier dynamic prompt briefing (Voices, Active Cast & Pronouns/Avoid, Active Guilds/Terms/Nicknames/Stutters) sanitized uniformly across all prose/tuple fields.
   - Introduce a lean, zero-Tk `core/story_glossary.py` bridge (preserving `core/glossary_plugin/`'s zero-`StoryDocument` stdlib-only isolation under `DEC-27`) with durable target descriptors ready for PR 2, enabling multi-segment boxes (`len(segs) >= 1`) in both GUI Glossary Copy and CLI with transparent disclosure of the `DEC-17` flat-first pacing tradeoff.
2. **PR 2 — Phase A3 (`STORY-BATCH-01` Zero-Tk Headless Story Batch CLI/API in `core/`):**
   - **Zero `misora.py` or `ui/` changes.**
   - Expose a pure-Python API and CLI (`python -B -m core.story_batch {extract,export,verify,rebuild}`) using durable cross-process target identity (zero persisted ephemeral `Record.uid`), strict multi-`TextAsset` selection guards, Box 0 metadata support (default ON, `--no-metadata` opt-out, exempt from dialogue word-wrap per `DEC-08`), pinned read-only glossary snapshots against multi-day drift, class-scoped soft-flag operability, separate-output staging atomic rebuilds, and `DEF-01`-safe binary fixed-point reopen verification.

---

## Peer Review Disposition & Empirical Live-Repo Proofs

Every point from `94f203e7` was verified directly against `D:\Misora-Editor`, `7023000.unity3d`, and `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json`:

| Peer Review Finding (`94f203e7`) | Empirical Proof on Live Repo / Data | Plan v2 Disposition |
|---|---|---|
| **1. `unit_overrides` vs `voice.exclude_unit_ids` coverage** | Measured on live `glossary.json`: **26 / 27 (96.3%)** voices are `mode="auto"` with `exclude_unit_ids=()` (all flagship voices: Pecorine, Kokkoro, Kyaru, Kyouka, Kuuka, Miyako, Kaori, Makoto, Kasumi, Tamaki, Ninon, Suzuna, Anna, Nanaka, Illya, Shizuru, Rino, Chieru, Yuni, Chloe, Akino, Hatsune, Christina, Labyrista, Nephi Nela, Kaiser Insight). Only **1 / 27** (`Maho`, `1108`) is `context_gated` + `exclude_unit_ids=(139301,)`. `unit_overrides` holds only `112501` (Rin) and `139301` (Maho), both already `context_gated`. | **ADOPTED & REFINED:** Drop naive `unit_overrides` rejection completely (future alt-unit display overrides must not silence a character!). Separate **canonical speaker identity** (`mode == "auto"` + exact unique surface match) from **voice authorization** (requires `exclude_unit_ids == ()` when `unit_id is None`, else `unit_id not in exclude_unit_ids`), keeping `DL-03` restoration waivers strictly on `source == "verified"`. **Result: 26/27 flagship voices active, Maho/Rin fail closed, zero future `unit_overrides` breakage.** |
| **2. Tier 3 starvation inside `MAX_MICRO_PROMPT_CHARS = 8,192` + full field sanitization** | Dense chunks with 6–8 voiced speakers can fill ~7 KB and starve `prompt_only` guilds/terms/stutters. | **ADOPTED:** Protected reserve allocation (`Tier 3 >= 25%` floor / min 1,200 chars -> `Tier 1 <= 55%` -> `Tier 2` remainder, with deterministic surplus rollover `Tier 3 -> Tier 1 -> Tier 2`), frequency-then-appearance ranking, `_sanitize_prose_field()` on every prose/tuple field, and explicit per-tier omission summary. |
| **3. Keep `core/story_glossary.py` narrow & PR-2-ready** | Confirmed `misora.py` dual `misora.core`/`core` import seam and `55/26/13` mixin callable locks. | **ADOPTED:** Pure-function bridge only (zero session store, zero undo/clipboard/disk policy); emit durable process-independent target descriptors alongside runtime `Record.uid`s; preserve `misora.py` dual imports, locks, and `_glossary_test_hook` seams. |
| **4. Multi-segment `DEC-17` pacing tradeoff** | Confirmed `7023000.unity3d`: 30/33 (90.9%) boxes are multi-segment (2–7 `print(6)` segs interleaved with `wait(13)` / `chara(3)`). | **ADOPTED:** Support `len(segs) >= 1` in both GUI and CLI via `DEC-17` `inject_box(..., seg_texts=None)` and transparently label the policy `"dec17_flat_first"` (structural commands & segment count preserved; mid-box incremental text pauses collapse onto the first non-empty segment). |
| **5. Ephemeral `Record.uid` across CLI processes** | Proved in-memory: `doc1.records[0].uid == 1`, reloaded `doc2.records[0].uid == 475` (`_NEXT_UID` monotonic counter). | **ADOPTED:** Never persist `Record.uid` in `workpack.json`. Persist durable identity (`source_bundle_sha256`, `story_binary_sha256`, `asset_name`, `asset_path_id`, 1-based `sparse_address`, `kind`, `original_speaker`, `normalized_header`, `segment_signature`, `source_sha256`) and rebind live UIDs fresh on reload. |
| **6. Ambiguous multi-`TextAsset` bundles** | Confirmed `core/bundle_io.py:202-214` silently picks last story-like or first TextAsset. | **ADOPTED:** Add `select_story_text_asset()` + optional `asset_name` / `asset_path_id` / `strict_asset_selection=False` on `load_bundle_story_with_fingerprint()`. Batch CLI always passes `strict_asset_selection=True` (fail closed if 0 or >1 ambiguous story TextAssets unless `--asset-name` is supplied) and pins `(asset_name, asset_path_id)` in manifests. |
| **7. `DEF-01` reopen mismatch & `set_metadata()` record insertions** | **Proved live on `7023000.unity3d` Box #4:** `clean_text` before `to_binary()` was `'...too!'`, after `from_binary()` was `'...too!      '` (6 trailing `DEF-01` spaces -> `clean_text ==` was `False`!), while `raw1 == raw2` (`to_binary()` fixed-point) was `True`! Also confirmed `set_metadata()` inserts `Record(cmd_id=0/1/32)` when absent (`story_ast.py:450,460,468`). | **ADOPTED:** Verify reopened bundle via **binary fixed-point** (`reopened_raw == staged_binary == reopened_doc.to_binary()`), exact `DEF-01` per-segment normalization (`reopened_seg == (staged_seg or " ")`), exact `segment_signature` & `get_metadata()`, exact `len(reopened.records) == len(staged.records)` (explicitly accounting for `0..3` metadata record insertions), and `scan_story_doc_xu003(reopened) == ()`. |
| **8. Separate-output rebuild & aliasing without touching `save_bundle_story()` Gate 7** | Confirmed `save_bundle_story()` assumes in-place `out_path` for `expected_source_sha256`. | **IMPROVISED CLEANER ARCHITECTURE:** **Do NOT alter `save_bundle_story()` at all!** For separate-output rebuilds, write to a unique sibling staging file in `out_path.parent` using `save_bundle_story(..., staging_path, expected_source_sha256=None)`, run our `DEF-01`-safe reopen verification on `staging_path`, independently re-verify source SHA-256 & destination pre-replace stat, then atomically `os.replace(staging_path, out_path)`. Full `realpath`/`samefile`/hardlink/reparse aliasing guards. |
| **9. Glossary drift, soft-flag operability, and `--preserve-dir` vs `--locked-boxes`** | Confirmed `--preserve-dir` without a merge overlay risks reverting skipped boxes to JP; confirmed multi-day edits to live `glossary.json` would orphan workpacks without pinning. | **ADOPTED & SIMPLIFIED:** (a) Pin read-only raw bytes copy `glossary_snapshot.<sha12>.json` in workpack dir (default source for `verify`/`rebuild`, SHA-256 checked; explicit `--glossary` overrides and still enforces hash match); (b) add class-scoped `--accept-soft-flag-codes` + `--accept-all-soft-flags` (logged in `RebuildReport.accepted_soft_flags`; hard errors/XU003/drift NEVER bypassable); (c) **defer `--preserve-dir` to Option B** and keep only clean, self-contained `--locked-boxes <json>` (durable 1-based sparse addresses). |
| **10. All 5 CI suite pins, `__version__ = "1.4.15.38"`, hosted CI vs local gate, `DEC-29`** | Verified all 5 suite pins (`ci-headless.yml`, `test_pa04`, `test_pa05b`, `test_mecab_ruby` incl. literal `"len(registered), 37"`, `test_glossary_v3`) and 6 `__version__` pins directly in repo. | **ADOPTED:** Keep `__version__ = "1.4.15.38"` untouched; update all 5 CI suite pins (`37 -> 38` in PR 1, `38 -> 39` in PR 2); keep PR 2's hosted CI suite 100% pure-stdlib/mocked (real UnityPy `7023000.unity3d` E2E is local merge gate); keep `DEC-27` GUI in-memory-only intact and mint narrow `DEC-29` in PR 2. |

---

## User Review Required

> [!IMPORTANT]
> **All 4 initial questions now have consensus direction from Lead + both independent peers. Please confirm GO on these final refined design choices before PR 1 coding begins:**
> 1. **Two Sequential PRs (`PR 1 = Phase A2`, `PR 2 = Phase A3`):** Keep `__version__ = "1.4.15.38"` unchanged across both PRs; PR 2 touches zero `misora.py`/`ui/` files.
> 2. **Separate-Output Rebuild Architecture (PR 2):** Use the **staging-file-then-verify-then-`os.replace`** pattern in `core/story_batch/rebuild.py` so `core/bundle_io.py:save_bundle_story()` requires **zero modifications** to its existing Gate 7 in-place contract.
> 3. **Pinned Glossary Snapshot + Lean Lock Scope (PR 2):** Pin a read-only `glossary_snapshot.<sha12>.json` inside the workpack directory to prevent multi-day glossary drift orphaning; **defer `--preserve-dir` to Option B** and ship only `--locked-boxes <json>` (durable 1-based sparse addresses) in Phase A3 v1.
> 4. **Class-Scoped Soft-Flag Acceptance (PR 2):** Fail closed on all soft flags by default; allow explicit `--accept-soft-flag-codes TOKEN_DROP,...` (or `--accept-all-soft-flags`) recorded verbatim in `RebuildReport.accepted_soft_flags`, while hard errors, `XU003`, `TL_NOTE_LEAK`, protected markup drift, completeness, and source/manifest drift remain non-bypassable.

---

## Shared Pure-Python Architecture (Zero-Tk Boundary)

```mermaid
flowchart TD
    subgraph PureStdlib["core/glossary_plugin/ (PR 1 · Pure stdlib · Zero Tk · Zero StoryDocument)"]
        L["loader.py / validation.py<br/>ImmutableCatalogue (read-only)"]
        C["context.py<br/>resolve_speaker_evidence() [DL-03 intact]<br/>resolve_story_speaker_evidence() [identity != voice]<br/>collect_active_cast_briefing() [NEW]"]
        E["engine.py<br/>GlossaryEngine.substitute() / verify_and_restore()<br/>[self-ref waiver stays source=='verified' only]"]
        P["prompt_builder.py<br/>build_glossary_micro_prompt()<br/>[3-tier dynamic · Tier 3 reserve · full sanitization]"]
        S["session.py<br/>ExportGeneration / verify_and_restore_response()<br/>parse_canonical_sparse_csif_with_metadata() [PR 2]"]
        G["guardrails.py<br/>scan_story_doc_xu003() / XU003_LEAK_RE"]
    end

    subgraph StoryBridge["core/story_glossary.py (PR 1 · Zero Tk · Lean Pure-Function Bridge)"]
        B1["prepare_story_glossary_export()<br/>Durable descriptors + masking + dynamic prompt<br/>(multisegment policy: dec17_flat_first)"]
        B2["build_live_target_snapshots()<br/>Runtime UID + segment_signature + lock/continuation"]
        B3["stage_glossary_candidates()<br/>Staged StoryDocument + DEC-17 + XU003 invariants"]
    end

    subgraph GUI["Misora GUI Host (PR 1 only — ZERO touches in PR 2)"]
        M["misora.py<br/>Owns GlossarySessionStore, clipboard, Undo, hooks"]
    end

    subgraph HeadlessBatch["core/story_batch/ (PR 2 · Zero Tk · Lazy UnityPy)"]
        W1["extract.py<br/>Strict multi-TextAsset guard + SHA-256 extract"]
        W2["workpack.py<br/>Chunking + durable manifest + pinned glossary snapshot<br/>+ Box 0 metadata + dynamic prompt.md"]
        W3["verify.py<br/>Anti-drift + live UID rebinding + completeness<br/>+ class-scoped soft flags + Box 0 verify"]
        W4["rebuild.py<br/>Staging-file save_bundle_story() + DEF-01 binary<br/>fixed-point reopen check + aliasing-safe os.replace"]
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
- Add immutable frozen dataclasses `CastBriefingItem` (with `occurrences: int = 1`) and `WithheldSpeakerNote` (`reason`: `"narration" | "unknown" | "context_gated" | "ambiguous" | "voice_exclusion_unverified" | "excluded_unit"`).
- Extend `PromptBuildResult` with backward-compatible defaulted fields (`included_cast=0`, `omitted_cast=0`, `resolved_speaker_ids=()`, `withheld_speakers=()`).

#### [MODIFY] `core/glossary_plugin/context.py`
- **Preserve `resolve_speaker_evidence()` 100% unchanged** (`v3-safe-external-1` `display-is-not-identity` vector stays intact).
- Add **`resolve_story_speaker_evidence()`** separating canonical identity from voice authorization:
  1. Reject narration, blank labels, and non-character sentinels (`_`, `?`, `??`, `???`, `？`, `？？`, `？？？`, `ナレーション`, `narration`, `{playername}`, `{0}`). **Never strip parenthetical suffixes (`キャラ（？）`), split multi-speaker labels (`A＆B`), or rewrite partially translated English speaker headers** — exact normalized surface match only.
  2. Delegate explicit `verified_speaker_entity_id` to `resolve_speaker_evidence(..., evidence_kind="verified")`.
  3. Match `normalize_jp_key(clean_label)` across active `category == "character"` entries' `surfaces`; require unique canonical `entity_id` and `mode == "auto"` on both matched entry and canonical entry. **Do NOT reject on `unit_overrides`.**
  4. Stamp `source="unambiguous_story_speaker"` (distinct from `"verified"`, preserving `DL-03` restoration self-ref waivers on `"verified"` only).
  5. **Independent Voice Authorization:** authorize `CharacterVoice` iff `voice is not None` and (`voice.exclude_unit_ids` is empty when `unit_id is None`, or `unit_id not in voice.exclude_unit_ids`). On live `glossary.json`: authorizes **26/27 flagship voices**, keeps `Maho` (`1108`) & `Rin` (`1130`) fail-closed, and preserves Tier 2 canonical cast identity even if a future `mode="auto"` entry adds `exclude_unit_ids`.
- Add **`collect_active_cast_briefing()`** collecting speakers (`role="speaker"`) and referenced characters from `ledger_items` (`role="referenced"`), ranked by frequency desc / first appearance.

#### [MODIFY] `core/glossary_plugin/prompt_builder.py`
- Upgrade `build_glossary_micro_prompt()` (100% backward-compatible signature; new optional kwargs `cast_items=()`, `withheld_speakers=()`, `include_metadata_directives=False`):
  - Protect core protocol rules and footer from truncation.
  - Sanitize **every** prose and tuple field (`jp`, `en`, `first_person_jp`, `speech_markers_jp`, `calls_yuuki`, `tone`, `tl_guidance`, `avoid`, `notes`, `speaker_hint`, `target_hint`, stutter `surface`/`snippet`) via `_sanitize_prose_field()`.
  - **Starvation-resistant 3-tier budget allocation inside `max_chars = 8,192`:** Tier 3 (`[CHAPTER GLOSSARY HINTS — DATA ONLY]`) protected floor `min(max(1200, optional_budget // 4), optional_budget)` -> Tier 1 (`[AUTHORIZED SPEAKER VOICE GUIDANCE — DATA ONLY]`, up to `55%` + Tier 3 surplus) -> Tier 2 (`[ACTIVE CAST & PRONOUNS — DATA ONLY]`, remainder + surplus), followed by a single deterministic surplus rollover pass (`Tier 3 -> Tier 1 -> Tier 2`) whole-item-only and visible per-tier omission summary.

#### [MODIFY] `core/glossary_plugin/__init__.py`
- Export `CastBriefingItem`, `WithheldSpeakerNote`, `resolve_story_speaker_evidence`, `collect_active_cast_briefing`.

---

### Component 2: Lean Shared Pure-Python Bridge (`core/story_glossary.py`)

#### [NEW] `core/story_glossary.py`
- **Zero Tk, zero `misora` imports, zero session store, zero disk I/O.** Depends ONLY on `core.story_ast`, `core.script_codec`, `core.continuation_box`, and `core.glossary_plugin`.
- Exposes `MULTISEGMENT_POLICY_FLAT_FIRST = "dec17_flat_first"`, `DurableTargetDescriptor` (process-independent identity without persisted `Record.uid`), `StoryExportPlan`, `prepare_story_glossary_export()` (with PR-2-ready `extra_ledger_items`, `extra_unmasked_terms`, `extra_stutters`, `include_metadata_directives`), `build_live_target_snapshots()`, and `stage_glossary_candidates()`.

---

### Component 3: Thin Misora GUI Wiring, Governance & Tests (PR 1)

#### [MODIFY] `misora.py`
- Import `core.story_glossary` in both `misora.core` and `core` fallback branches.
- Delegate `_build_live_glossary_snapshots()`, `on_copy_ai_prompt()` target/masking/preflight/prompt assembly, and `_apply_glossary_candidates_atomically()` staging to `core/story_glossary.py` (`allow_multisegment=True`), preserving all GUI session store, clipboard, `_glossary_test_hook`, `DocumentRecordsDelta` Undo rollback, `55/26/13` mixin callable, and 5 Options category locks.
- Surface compact dynamic prompt counts (`voices`, `cast`, `hints`) and transparent `DEC-17` flat-first multi-segment count in status/toast.

#### [NEW] / [MODIFY] Tests, CI Pins & Docs (PR 1)
- `[NEW]` `tests/test_glossary_v3_dynamic_prompt_contract.py`
- `[MODIFY]` **All 5 CI suite-count pins (`37 -> 38`)**, keeping `__version__ = "1.4.15.38"` UNTOUCHED:
  1. `.github/workflows/ci-headless.yml`
  2. `tests/test_pa04_headless_contract.py` (`len(registered), 38`)
  3. `tests/test_pa05b_headless_contract.py` (`38`)
  4. `tests/test_mecab_ruby_headless_contract.py` (`len(ci_suites), 38` and `"len(registered), 38"`)
  5. `tests/test_glossary_v3_headless_contract.py` (`len(ci_suites), 38`)
- `[MODIFY]` `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md` (surgical updates; keep `PROJECT_STATE.md` <= `15,360` bytes)
- `[REGENERATE]` `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` PASS)

---

## Proposed Changes — PR 2: Phase A3 (Zero-Tk Headless Story Batch CLI/API in `core/`)

> **Zero GUI / `misora.py` / `ui/` changes in PR 2.** `core/bundle_io.py:save_bundle_story()` is also left **100% untouched**.

### Component 1: Minimal Backward-Compatible Hooks
- `[MODIFY]` `core/bundle_io.py`: add `select_story_text_asset()` and backward-compatible `asset_name` / `asset_path_id` / `strict_asset_selection=False` kwargs on `load_bundle_story_with_fingerprint()`. Fail closed on ambiguous multi-`TextAsset` bundles when `strict_asset_selection=True`.
- `[MODIFY]` `core/glossary_plugin/session.py`: add `ParsedSparseDocument` and `parse_canonical_sparse_csif_with_metadata(..., allow_metadata=False)`, leaving `parse_canonical_sparse_csif()` (`allow_metadata=False`) 100% unchanged for GUI `GLOSS-01`.

### Component 2: `core/story_batch/` Package
- `[NEW]` `core/story_batch/__init__.py` — clean pure-Python API for Option B.
- `[NEW]` `core/story_batch/models.py` — immutable schemas (`WORKPACK_SCHEMA_VERSION = 1`), zero persisted `Record.uid`, explicit `"multisegment_policy": "dec17_flat_first"`, `"glossary_snapshot_file"`, canonical JSON + `binding_sha256` (documented as corruption/consistency digest, never authenticity signature), strict JSON parser, atomic write helper, and reparse/aliasing guards (`realpath` + `os.path.samefile`).
- `[NEW]` `core/story_batch/extract.py` — reparse-safe `.unity3d` discovery, strict multi-`TextAsset` load + `dispose_unity_env()` in `finally:`, pinned `(asset_name, asset_path_id)`, raw `story_binary_sha256`, atomic extract artifacts.
- `[NEW]` `core/story_batch/workpack.py` — deduplicated read-only `glossary_snapshot.<sha12>.json` pinning in `out_dir`, deterministic chunking (`--max-boxes 60`, `--max-chars 12000`), Box 0 metadata default ON (`--no-metadata` opt-out, exempt from dialogue word-wrap per `DEC-08`), lean `--locked-boxes <json>` (durable 1-based sparse addresses; `--preserve-dir` deferred to Option B), shared `prepare_story_glossary_export()`, atomic `workpack.json` + `prompt.md` + `batch_manifest.json`.
- `[NEW]` `core/story_batch/verify.py` — pinned snapshot default (or explicit `--glossary` hash-checked), strict anti-drift (`binding_sha256`, `source_bundle_sha256`, `story_binary_sha256`, `glossary_sha256`, `(asset_name, asset_path_id)`), fresh cross-process live UID rebinding, completeness gating (`--require-complete` default ON), Box 0 metadata verification, structured per-class `SoftFlagEntry` diagnostics.
- `[NEW]` `core/story_batch/rebuild.py` — aliasing/reparse guards, multi-part coverage/disjointness checks, class-scoped `--accept-soft-flag-codes` / `--accept-all-soft-flags` (logged in `RebuildReport.accepted_soft_flags`; hard errors/XU003/drift non-bypassable), `stage_glossary_candidates()` + `set_metadata()` (explicitly tracking `inserted_metadata_records` `0..3`), `scan_story_doc_xu003()` on AST + v2 text, **separate-output staging-file atomic write via unmodified `save_bundle_story()` + `DEF-01`-safe binary fixed-point reopen check on staging file BEFORE independent source/dest recheck and `os.replace`**.
- `[NEW]` `core/story_batch/cli.py` & `core/story_batch/__main__.py` — `python -B -m core.story_batch {extract,export,verify,rebuild}` with deterministic exit codes (`0` clean, `2` validation/drift/XU003/soft-flag rejection, `1` I/O/ambiguous-asset/runtime error) and per-bundle fail-isolated batch JSON summaries.

### Component 3: Hosted CI Tests, Governance & Docs (PR 2)
- `[NEW]` `tests/test_story_batch_headless_contract.py` (**100% pure-stdlib/mocked — zero `UnityPy` or `.unity3d` fixture needed on Hosted CI**, covering real `StoryDocument.to_binary()`/`from_binary()` `DEF-01` fixed-point, `set_metadata()` record insertions, cross-process UID rebinding, multi-`TextAsset` ambiguity, pinned glossary snapshots, class-scoped soft flags, aliasing/staging protection, fresh-process zero-Tk guard).
- `[MODIFY]` **All 5 CI suite-count pins (`38 -> 39`)**, keeping `__version__ = "1.4.15.38"` UNTOUCHED.
- `[MODIFY]` `docs/project/DECISIONS.md` — mint narrow **`DEC-29`** (Headless Story Batch CLI & Local Workpack Persistence) keeping `DEC-27` GUI in-memory-only intact, and clean up the two stray blank lines around `DEC-27`/`DEC-28`.
- `[MODIFY]` `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md` (surgical updates).
- `[REGENERATE]` `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` PASS).

---

## Verification Plan

All Python commands run with `python -B -W error::SyntaxWarning` (zero `.pyc`; BOM-safe in-memory `compile()` check only — never `py_compile`).

- **PR 1 (`Phase A2 / GLOSS-02`):** `test_glossary_v3_dynamic_prompt_contract` + `test_glossary_v3_headless_contract`, fresh-process zero-Tk guard, full 38-suite headless CI matrix, BOM-safe in-memory `compile()`, N-4 `--check`, zero `.pyc`, plus local read-only verification on `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` + `D:\A\Misora\sample\7023000.unity3d` (33/33 boxes, 26/27 flagship voices, Maho/Rin fail-closed).
- **PR 2 (`Phase A3 / STORY-BATCH-01`):** Pure-stdlib/mocked `test_story_batch_headless_contract` + related suites, fresh-process zero-Tk guard, full 39-suite headless CI matrix, BOM-safe in-memory `compile()`, N-4 `--check`, zero `.pyc`, PLUS **local merge-gate real `UnityPy` E2E on disposable scratch copy of `7023000.unity3d`** (`extract` -> `export --max-boxes 20` -> `verify` with pinned snapshot -> `rebuild --out <scratch>` with `DEF-01` binary fixed-point reopen check + full red-team negative matrix).
