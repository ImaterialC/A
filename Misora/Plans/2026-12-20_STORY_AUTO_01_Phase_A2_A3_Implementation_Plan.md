# STORY-AUTO-01 implementation plan for Phase A2 and Phase A3

**Revision 3 · 2026-12-20 WIB · Proposed for owner approval**

[Issue #55](https://github.com/ImaterialC/Misora-Editor/issues/55) · [Option A roadmap](./2026-12-19_Next_Priority_Batch_Story_Pipeline_And_Dynamic_Glossary_Prompt.md) · [Misora-Editor baseline `f6677cdc`](https://github.com/ImaterialC/Misora-Editor/tree/f6677cdc00e8f6143095737aeb2e36fb64e90ce5)

Translators should get a short briefing drawn from the speakers and terms actually in their selection. A batch operator should be able to close Misora, return days later with translations, and produce a separate, verified bundle while protecting human edits in the input.

This revision reconciles the [original plan](https://github.com/ImaterialC/A/blob/884b0c8c859d8344ec26213663598cc3bc4e2f28/Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md), [lead review](../Reviews/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Plan_Lead_Review.md), [peer synthesis at `94f203e7`](https://github.com/ImaterialC/A/blob/94f203e7d1eef84aa251f8065cc6c8ee78dc27d5/Misora/Reviews/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Peer_Synthesis.md) and [revision 2](https://github.com/ImaterialC/A/blob/35740d9022c8827f1d393cac27770a7ad89dc076/Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md). The measurements below describe the baseline. All implementation and acceptance checks remain ahead.

## Delivery order and scope

| Pull request | User-visible change | Boundary |
| --- | --- | --- |
| 1 · A2 / `GLOSS-02` · `feature/gloss-02-dynamic-prompt` | GUI Glossary Copy briefs the active cast and accepts eligible boxes with one or more segments. Both clients will use the same dialogue preparation and staging functions. | Keep GLOSS-01 opt-in, clipboard sessions in memory and Box 0 excluded. Merge and verify before branching PR 2. |
| 2 · A3 / `STORY-BATCH-01` · `feature/story-batch-cli` | A local API and four CLI commands extract, export, verify and rebuild single bundles or directories. Include existing Box 0 text by default. Accept only Canonical Sparse CSIF responses. | Branch from merged PR 1. Zero changes to `misora.py`, `ui/` or other GUI code. No Tk import, network, model execution or external orchestrator. |

Keep `__version__ = "1.4.15.38"` throughout. The following v1 scope choices narrow revision 2 where its failure behavior was unclear.

| Recommendation | Consequence for the operator |
| --- | --- |
| Accept exactly one readable story `TextAsset` and reject every multi-`TextAsset` bundle. | Some legitimate bundles will need a future selector. The existing loader and writer can stay unchanged. |
| Rebuild through a private copy and publish only to a **new** path. | Choose a fresh destination for retries. Even an output created during validation survives. |
| Keep source-bound `--locked-boxes`. Leave `--preserve-dir` for a separately designed Option B merge. | Start from the bundle containing the human work. Skipping a Japanese box cannot recover an English translation stored elsewhere. |
| Allow explicit review of named soft flags for one specific result. Omit blanket acceptance. | A reviewed natural first-person omission need not block a chapter forever. New responses require fresh review. |

## What the live inputs establish

**Voice coverage.** Read `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` through the v3 loader. The 156,725-byte file has SHA-256 `0c2777a8efa51f9c2efeb115023217e0c1f1f50fec6d6028b70d47505e8864e3`. Of 348 entries, 157 are active character rows (150 auto, 7 context-gated) representing 144 canonical identities. Indexing JP names and aliases yielded 161 distinct normalized surfaces and no cross-identity collisions in that set. Four surfaces contain a normalized `&`. A unique lookup alone would admit composite labels.

| Read-only check | Observed result | Design implication |
| --- | --- | --- |
| Resolve each voice owner's primary JP label, with no trusted unit | **26/27** eligible (96.3%), including Pecorine, Kokkoro and Kyaru | This measures catalogue reach, independent of chapter selection or prompt space. |
| Inspect `voice.exclude_unit_ids` | Only Maho (1108) excludes 139301. Maho is already context-gated. | Requiring empty excludes costs **zero additional eligible voices** today. A future excluded auto voice must leave cast identity available. |
| Inspect `unit_overrides` | Only 112501 → Rin (1130) and 139301 → Maho. Rin is gated and has no voice. | A blanket owner veto also loses zero eligible voices today. It conflates unit-specific display data with speaker evidence and could suppress future variants. Drop it. |

**Chapter coverage.** Read [`7023000.unity3d`](../sample/7023000.unity3d) with the baseline loader and dispose the environment. SHA-256 is `2b601d303dc5cf6909259d6987fa9fa07bb9301d7de0b4c2d6fda4e36dbfe0f2`. Its sole `storydata_7023000` script hashes to `a62d09c543e6293b76c1ba09e8a616952d4bb9058e2499bb6968bf5404d057f2`, matching the input document's serialization. UnityPy warned that it fell back to Unity `2021.3.20f1`. Record that warning and the installed version again at the native gate.

- There are 474 records and 33 nonblank boxes. Only #6, #21 and #32 are single-segment. The other **30** have 2–7 segments. Lifting the single-segment gate makes 33 available before locks and continuation checks.
- Hiyori and Matsuri have 15 boxes each and neither has a voice profile. Two boxes are narration and one is unknown. Expect **zero** eligible voices here. Baseline dialogue substitution produced 26 ledger occurrences, including three references to Yuuki via a nickname, and hints including Nightmare and Landosol. The three metadata fields contributed six further occurrences when masked separately in dialogue context.
- The asset path ID is `-839459561337789838`. Store signed IDs as canonical decimal **strings** to survive JSON tools with limited integer precision.

## PR 1 · Dynamic briefing and shared dialogue handling

### 1. Separate three decisions

Keep [`resolve_speaker_evidence()`](https://github.com/ImaterialC/Misora-Editor/blob/f6677cdc00e8f6143095737aeb2e36fb64e90ce5/core/glossary_plugin/context.py) and the `v3-safe-external-1` display-is-not-identity vector intact. Add a separate immutable story briefing result in `core/glossary_plugin/models.py`, resolve it in `context.py` and export the small public surface via `__init__.py`.

1. **Cast identity.** Reject narration, blanks, unknown markers, player placeholders, composites, parenthesized qualifiers and translated or mixed labels before lookup. Keep the exact header. Never strip suffixes, split speakers, reverse-match EN or infer units from sprites or ID arithmetic. Match the entire `normalize_jp_key` value against active character JP names and aliases. Detect ambiguity before filtering by eligibility. Require a unique canonical entity, applicable dialogue context and auto mode on both matching and canonical rows. A gated alias can point to an auto canonical row. Record withheld reasons.
2. **Voice.** Only a resolved speaking character with a profile and empty exclusions gets voice guidance in story mode. No trusted unit is available. Distinguish missing profile and unverified exclusion from unknown, ambiguous and gated identity. Collect cast independently from speakers and winning ledger references. Resolve the canonical entity while retaining source entry and nickname usage. Merge repeated roles and count occurrences. Mentioning a character never authorizes that voice.
3. **Restoration.** Use `unambiguous_story_speaker` only as a briefing label. Preserve `DL-03` self/group waivers exclusively for independently verified evidence with `source == "verified"`. The [engine](https://github.com/ImaterialC/Misora-Editor/blob/f6677cdc00e8f6143095737aeb2e36fb64e90ce5/core/glossary_plugin/engine.py#L424-L429) has a legacy `speaker_id` fallback. Never pass inferred IDs there, promote them to referent evidence, or accept verification authority from a workpack. Keep generic display-only behavior unchanged.

### 2. Budget the whole micro-prompt

Extend `build_glossary_micro_prompt()` in `prompt_builder.py` with optional briefing inputs and defaulted result counts. Build per selection or part. Keep the surrounding prompt and masked CSIF outside the **8,192-character micro-prompt** limit.

| Tier | Eligible data | Initial share of space left after protocol |
| --- | --- | --- |
| 1 · Speaking voices | Tone, TL guidance, `first_person_jp`, `speech_markers_jp` and `calls_yuuki` | 50% |
| 2 · Active cast | Canonical JP/EN, pronouns, self-reference style, avoid terms and roles | 25% |
| 3 · Chapter hints | Active `prompt_only` terms, guilds, nickname usage, speaker/target hints and winning stutter skips | 25% |

- Reserve the actual nonce/envelope, exact sparse headers and escaping rules, tokens, used tags, slots and honorifics, applicable metadata instructions, footer, separators and worst-case per-tier omission counts **first**. Calculate with final newlines. Fail before publication if mandatory content cannot fit. Remove final string slicing.
- Apply one bounded data formatter to every scalar and each tuple/list member, including names, JP fields, examples, hints, snippets and any notes. Bound item counts and lengths, collapse control and Unicode line separators, neutralize directive, fence and placeholder lookalikes, and label sections as data (`DL-04/05`). Omit unused free-form notes. Keep protocol literals and source CSIF out of this formatter.
- Deduplicate by stable identity. Rank by frequency descending, first occurrence, then stable key. Cap compact rows so one fits each populated tier's normal share including its heading. Allocate whole rows within shares, then pool unused space and scan remaining fitting rows in tier order 3, 1, 2. Skip oversized rows without stopping the scan. Omit empty headings. Report included and omitted counts separately from withheld reasons. For a smaller caller cap, report any tier that cannot fit. Assert final length.

### 3. Extract one narrow bridge in `core/story_glossary.py`

Keep the plugin stdlib-only and independent of `StoryDocument`. The bridge understands the AST, continuation helper, codec and plugin. Hosts supply explicit selections and locks. The bridge owns no files, clipboard, Tk, session store, batch manifests or Undo.

| Function | Contract shared by GUI and CLI |
| --- | --- |
| `prepare_story_glossary_export()` | Enumerate eligible targets, mask with existing engine and ledger, assemble briefing inputs and serialize explicit sparse CSIF. Accept optional extra briefing data and metadata instructions so PR 2 can supply its own typed prefix. |
| `build_live_target_snapshots()` | Recompute descriptors and ephemeral bindings. Reject missing, duplicated, removed or foreign segment records and any stale identity. |
| `stage_glossary_candidates()` | Validate the complete change set on a clone, resolve by live UID and ordinal, skip no-ops, apply dialogue only and verify allowed differences. Return the staged document and change summary. Preserve the host's per-target test hook through an optional observer. |

**Two forms of identity.** A durable dialogue descriptor holds actual 1-based box ordinal (never renumber across skips or parts), kind, original speaker, normalized header, SHA-256 of UTF-8 clean source, `segment_signature` (count and ordered command IDs) and digest of the ordered raw segment strings with unambiguous boundaries. This catches redistribution with identical joined text. Bind it in memory to the primary and ordered segment UIDs. Recheck eligibility, descriptor and live UIDs after review and immediately before mutation. Never persist `Record.uid`. The CLI supplies the enclosing bundle and asset identity.

**Pacing.** Replace both `len(segs) != 1` gates in [Copy](https://github.com/ImaterialC/Misora-Editor/blob/f6677cdc00e8f6143095737aeb2e36fb64e90ce5/misora.py#L13774) and [staged Apply](https://github.com/ImaterialC/Misora-Editor/blob/f6677cdc00e8f6143095737aeb2e36fb64e90ce5/misora.py#L14247). Require at least one segment, skip locked boxes and any box containing a PA-04 continuation. Report exclusions and empty sources. Use `inject_box(..., new_speaker=None, new_text=..., seg_texts=None)` for changed boxes. Under `DEC-17` the first nonblank raw segment (fallback index 0) gets the body, siblings get empty fill and trailing breaks go on the last segment. Preserve speaker, kind, segment positions, extra arguments, cues, waits and interleaved commands. **The full line may appear before an original pause.** Name `dec17_flat_first`, show the affected count and explain this consequence in GUI status, specification and CLI manifest/report. Unchanged text must retain its original split.

**GUI integration.** Wire both `misora.core` and `core` import branches, including missing helper imports. Delegate preparation, live snapshots and staging from `misora.py`. Use `script_codec.serialize(explicit_sparse=True, include_metadata=False, body_overrides=...)` and round-trip addresses, headers and escaped bodies through both parsers before Copy. Keep `allow_metadata=False` and assert unchanged metadata. Retain the default-off path, lifetime/config epoch and session capacity checks, clipboard success requirement, `_glossary_test_hook` events, review and stale-state checks. Publish a generation only after success. Preserve atomic `DocumentRecordsDelta` Undo, rollback, dirty/modified UID accounting and consume-on-success semantics. Show voice/cast/hint counts and omissions alongside the pacing warning.

## PR 2 · Local story batch API and CLI

Expose `python -B -m core.story_batch` through thin `__main__.py` and `cli.py` wrappers over importable functions. Keep schema types in `models.py`, path and publishing checks shared within the package, and one module per command. Import UnityPy lazily only for real bundle I/O. No GUI settings, workspace discovery, clipboard, session cache or provider dependency.

| Command | Inputs and outcome |
| --- | --- |
| `extract SOURCE --out DIR` | Inventory a bundle or sorted tree of `.unity3d` files. Write per-bundle identity, box/metadata inventory and inspectable v2/CSIF extracts. Treat extracts as review material only. |
| `export SOURCE --glossary FILE --out PACK` | Load original bundles. Emit `batch_manifest.json`, one pinned catalogue snapshot and per-bundle/part `workpack.json`, `prompt.md` and masked sparse CSIF. Publish complete parts before their manifest. |
| `verify SOURCE --pack PACK --responses DIR` | Recompute the export and check all responses. Emit a structured report with target-level findings. Never write a bundle. |
| `rebuild SOURCE --pack PACK --responses DIR --out DEST` | Repeat verification from inputs in this process, stage all parts for one bundle together, reopen and publish to a fresh destination. Never trust a previous PASS report. |

### Source selection and human edits

- Use [`load_bundle_story_with_fingerprint()`](https://github.com/ImaterialC/Misora-Editor/blob/f6677cdc00e8f6143095737aeb2e36fb64e90ce5/core/bundle_io.py#L202-L225) and immediately inspect the entire environment before accepting its heuristic result. Count all `TextAsset` objects, even unreadable ones. Require exactly one, a story name (`storydata_` prefix for v1), successful binary parse and exact selected-object match. Require a stable container name and unique integral path IDs across objects because the writer also compares IDs independently. Fail on missing or ambiguous identity. Apply this rule again on reopen. Always `dispose_unity_env()` in `finally` after ownership transfers, including rejected loads and failed saves.
- Bind normalized input-relative path, original bundle SHA-256, container, exact asset name, decimal path ID and SHA-256 of **raw** script bytes. Require the raw script to round-trip to its original bytes before editing. Reject unsupported normalization with a reason.
- Optional `--locked-boxes FILE` uses versioned JSON with exactly one row per input when supplied. Each row contains the relative path, source bundle hash, asset identity and unique in-range positive integer ordinals. Permit an explicit empty list. Reject booleans, duplicate rows, missing/extra files, stale hashes and Box 0. Retain the normalized selection and its digest. Require the same sidecar at verify/rebuild for a locked export. Refuse changes and responses targeting locked boxes. Compare their underlying records against source after staging and reopening.
- GUI locks and PA-04 markers are ephemeral. The CLI honors any present continuation marker and the supplied sidecar. It cannot recover lost GUI state or detect human authorship. Print the lock count at export. Use `--no-metadata` to protect all Box 0 text. A future cross-directory overlay needs explicit lineage, conflict and carry-forward rules.

### Workpack contract and drift

1. Read the glossary once, validate those exact bytes and store one local read-only `glossary_snapshot.<sha12>.json` per batch. Bind the full SHA-256. Use it by default days later. An explicit `--glossary` must match the full digest and can replace a missing snapshot. Never fall back to the current live file. If neither copy matches, re-export.
2. Use deterministic source order, whole boxes, `--max-boxes 60` and `--max-chars 12000` by default. Count dialogue boxes and total original body characters including metadata. Put the metadata group first in part 1 only. Split before overflow, fail on an individually oversized unit, and allow a metadata-only part via the typed path without building an empty dialogue generation. Report a bundle with no targets as skipped. Generate a fresh session nonce per part. Enforce plugin limits across dialogue **and** metadata together per part, including 1,024 targets, 1 MiB each aggregate source and response, 16,384 ledger occurrences, per-body limits and work budgets.
3. Bind schema v1, policy revision, identity, options, lock digest, exclusions, `multisegment_policy`, part index/count, nonce, descriptors, masked payload, occurrence ledgers, protected signatures and prompt digest. Use strict bounded UTF-8 JSON, reject duplicate/unknown keys, invalid types, nonfinite numbers, path escapes and unsupported versions. Compute `binding_sha256` over canonical JSON (sorted keys, compact separators, UTF-8, no floats, digest field excluded). Bind ordered part digests in the batch manifest. This detects inconsistency. Anyone able to edit all files can recompute it.
4. At both verification points reload the selected source and pinned catalogue. Re-derive selection, splits, masks, signatures, ledgers and instructions using stored nonces and compare all bindings. Require exact disjoint coverage, unique nonces, one response per expected part and no foreign parts. Bind each verified ordinal to **fresh** runtime UIDs and construct the in-memory generation. Reject drift before staging. Read each response once per invocation and stage the verified bytes' candidates.

### Canonical responses and Box 0

Use a single strict parser in `core/glossary_plugin/session.py`. Factor the block-level verifier out of `verify_and_restore_response()` so the CLI can pass parsed dialogue through the same checks exactly once. Keep GUI wrappers and their existing fence handling, dialogue requirements and `allow_metadata=False` behavior. CLI responses are UTF-8 Canonical Sparse CSIF only. A shortened example for a part containing a title and two noncontiguous dialogue boxes follows.

```text
GLOSS-SESSION: bVjGxFxt6KZDL7zltpN2aQ
@@!title
An Unexpected Visitor
@@#6|_
The door opened.
@@#21|_
\@@This line begins with a literal marker.
```

The nonce and each header must match the actual export. Reject fences, preambles, JSON responses, inline or reordered metadata, dense addressing, duplicate, extra, missing, blank or out-of-part targets and altered speaker headers. Require the exported header sequence. Enforce body escaping including runs of backslashes before `@@`. Round-trip generated input before publication. Structural checks cannot detect every mistranslation or exchange of prose under intact headers.

- **Export.** Default to existing, unique, nonblank title (command 0), subtitle (32) and summary (1), in that directive order. Reject ambiguous duplicate active records when enabled. `--no-metadata` emits none and forbids all returned directives. Bind field key, command, source hash, masked body, own ledger and protected signature per field. Give each field the existing dialogue glossary context with no speaker evidence and require its placeholder counts exactly. Include its terms in the briefing. No fake dialogue address or UID.
- **Encode.** `script_codec.serialize()` body overrides affect dialogue only. Build an escaped masked `@@!title` / `@@!subtitle` / `@@!summary` prefix separately. Preserve multiline summaries and `\@@` literals. Replace the GUI prohibition in the CLI prompt only for requested fields. Keep metadata exempt from dialogue wrap (`DEC-08`). Use restored dialogue as supplied in CLI v1, without automatic wrapping.
- **Stage.** After dialogue succeeds, call `set_metadata()` once for changed fields, passing `None` for the rest. Recheck the rebuilt box projection and untouched arguments. The general count invariant is **source active records + explicitly supplied previously missing commands**. Validate exact inserted IDs and positions (title at start, summary after a leading title or at start, subtitle at end), recording `inserted_metadata_records` from 0 to 3. A3 v1 never synthesizes absent targets, so its expected delta is zero even on metadata-less bundles. Test positive insertions directly on the helper.

### Review and hard failures

Preserve typed `IntegrityReport.diagnostics` through the shared verifier alongside existing GUI strings. Group by severity, code, part and target with occurrence counts and review detail. Never infer a code by parsing English messages. Report advisories separately.

- Default to rejection on any soft flag. For each bundle, `verify` returns a review digest covering the ordered part bindings, response byte hashes and complete soft findings. After inspecting the affected text, select that bundle by its bound relative path (`--only` for directory packs) and rerun with `--accept-soft-flag-codes TOKEN_DROP,... --review-sha256 DIGEST`. Recompute on verify or rebuild. Require exact coverage of present, recognized soft codes and the same digest. Record codes, digest and affected findings under `RebuildReport.accepted_soft_flags`. Reject unknown, stale, unclassified or batch-wide approvals. No `--accept-all-soft-flags`.
- Hard errors, malformed or foreign tokens, metadata count mismatches, protected markup drift, `TL_NOTE_LEAK`, XU003, incomplete coverage and source/catalogue/manifest drift always block. Run `scan_story_doc_xu003()` on the whole staged AST plus its serialized v2 text and repeat after reopen. A clean response alone cannot clear a leak in untouched data.

### Rebuild and publish per bundle

1. **Preflight paths.** Resolve the complete input/output mapping before writing. Reject overlapping trees, escaping relative paths, duplicate or case-equivalent destinations, symlinks and Windows reparse points in paths or ancestors. Check resolved names and existing file identity (`samefile`, including hardlinks). Reserve separate locations for responses, source, workpacks, reports and outputs. Refuse any existing final bundle. Recheck paths at use.
2. **Stage independently.** Compare source file identity and SHA-256 to the verified input. In a private directory on the destination filesystem, make a byte copy and verify its digest. Load that copy, check identity, rebind and stage against it. Call [`save_bundle_story()`](https://github.com/ImaterialC/Misora-Editor/blob/f6677cdc00e8f6143095737aeb2e36fb64e90ce5/core/bundle_io.py) on the copy with `expected_source_sha256` equal to the original hash. The writer's preflight and Gate 7 now guard the same file. Keep original packing, object count and non-target byte checks. Serialize saves under the existing process-wide guard.
3. **Verify intent and bytes.** Before writing, compare the staged record sequence to source, allowing only expected text slots and typed metadata changes. Check exact expected per-segment redistribution, command order, arity, untouched arguments and locked records. Set `B = staged.to_binary()`. Reopen the saved copy independently and require the same asset identity, `raw_script == B == reopened.to_binary()` and record/argument structure equal to `StoryDocument.from_binary(B)`. Under `DEF-01` an empty sibling serializes as one ASCII space. Comparing joined `clean_text` to the translation would falsely reject valid output. Trimming would hide real whitespace changes.
4. **Install once.** Close environments, confirm the verified scratch hash, recheck original source identity and hash independently, then publish with atomic create-if-absent semantics. Use same-volume no-overwrite rename on Windows or a same-filesystem hard link followed by unlinking the private name on POSIX. Fail closed on unsupported filesystems. A last-second destination must survive. Never use an unchecked final `os.replace`. Clean only owned scratch files. Source rechecks detect observed drift and do not lock other programs out of the source.
5. **Report.** Process bundles serially. A failed bundle publishes nothing for that bundle. Retain earlier successes and identify skips, validation failures, I/O errors, hashes, counts, accepted findings and reopen status in per-bundle JSON. Fail the whole preflight for shared path or manifest ambiguity. Exit 0 for success, 2 for validation/review rejection, 1 for runtime or I/O failure (takes precedence). No directory-wide rollback.

## Merge gates and governance

| Registration or assertion | Baseline | PR 1 | PR 2 |
| --- | ---: | ---: | ---: |
| `.github/workflows/ci-headless.yml` Step D, enumerated modules | 37 | 38 | 39 |
| `tests/test_pa04_headless_contract.py` | 37 | 38 | 39 |
| `tests/test_pa05b_headless_contract.py` | 37 | 38 | 39 |
| `tests/test_mecab_ruby_headless_contract.py` including literal `"len(registered), 37"` against PA-04 | 37 | 38 | 39 |
| `tests/test_glossary_v3_headless_contract.py` | 37 | 38 | 39 |

Add one module per PR. Update the MeCab literal and its own count together. Retain the six version checks in PA-02A, PA-03, PA-04, PA-05B, MeCab Ruby and glossary v3. Preserve 55/26/13 mixin callable counts, five Options categories and pinned conformance vectors. Reconcile any upstream suite additions against Step D before editing counts.

**PR 1**

- [ ] Add `tests/test_glossary_v3_dynamic_prompt_contract.py`. Cover gated aliases, collisions, composites, narrator, partial EN, excluded auto voice with retained cast, referenced-only names and unchanged verified-only waivers. Exercise hostile tuple fields, dense three-tier saturation, small caps, omission arithmetic and repeatability with a fixed nonce.
- [ ] Cover both import paths, fresh-process zero-Tk bridge import, sparse escaping, locks, continuation markers, 1,024/1,025 capacity, stale secondary UIDs, changed splits, no-op preservation, leading blank segment, trailing breaks, interleaved commands and rollback on hook or clipboard failure. Include GUI Undo and metadata immutability.
- [ ] Locally repeat the 27-label census and inspect a real GUI Copy using disposable inputs. Check the sample's 30 multi-segment targets, zero voices and expected cast/hints separately from a voiced fixture. Review an original pause beside its staged result. Record any input hash changes before comparing counts.

**PR 2**

- [ ] Add `tests/test_story_batch_headless_contract.py`. Hosted CI uses only stdlib, synthetic stories and mocked Unity boundaries. Exercise real AST binary round-trips, all metadata presence/insert combinations, multiline escaping, disabled and metadata-only parts, strict coverage, snapshot drift, re-derived manifests, fresh UID allocation and reviewed versus changed responses. Prove imports and `--help` work in a fresh process without Tk or UnityPy.
- [ ] Inject ambiguous/unreadable assets, large negative IDs, locked edits, altered non-target bytes, XU003, save/reopen failures, source races, hardlinks, symlink/reparse aliases and a destination appearing just before install. Check cleanup, disposal, exit precedence and mixed-batch outcomes. Exercise platform-specific cases natively where hosted permissions prevent them.
- [ ] **Local merge gate with real UnityPy.** Use disposable copies of the pinned sample and glossary. Run each command in a fresh process. Export with `--max-boxes 20`, expect 20 + 13 dialogue targets and three metadata fields only in part 1. Change the disposable live glossary, verify using the snapshot, rebuild changed multi-segment and metadata text to a new file, independently reopen and compare script and non-target bytes. Repeat with locks and `--no-metadata`. Demonstrate rejection of tampered inputs and preservation of source and prior outputs by hash. Record UnityPy version, warnings and actual results. Hosted mocks cannot establish this gate.

**Both PRs.** Run focused checks and the full registered headless matrix on Windows and Ubuntu for each PR head. Use Python 3.12 with `-B -W error::SyntaxWarning`, BOM-safe in-memory compilation of changed Python files and no new bytecode. Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` via `tools/generate_symbol_index.py` and pass N-4 `--check`. Record commands, counts, skips and unresolved gates against the tested commit.

Keep `docs/specs/TECHNICAL_SPEC.md` and `docs/architecture/ARCHITECTURE.md` edits local to the changed contracts. PR 1 updates the single-segment restriction and pacing disclosure. PR 2 adds **DEC-29** in `docs/project/DECISIONS.md` for local CLI persistence, explicit external handoff and operator responsibility for workpacks, snapshots and responses. Only the intended prompt and masked input are for user-directed external sharing. Keep **DEC-27** GUI sessions memory-only and preserve its literal pins. Keep `PROJECT_STATE.md` within 15,360 bytes. Leave unrelated cleanup, network automation, provider integration and Option B outside these PRs.
