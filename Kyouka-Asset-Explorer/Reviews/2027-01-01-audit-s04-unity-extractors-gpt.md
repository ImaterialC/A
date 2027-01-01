# Independent Adversarial Audit — S04: Unity Pipeline, Story / MonoBehaviour Extractors, TypeTree & Asset Inventory

**Target:** Kyouka Asset Explorer v1.1.6  
**Source repository:** ImaterialC/Kyouka-Asset-Explorer  
**Pinned source:** main at 81fcce33c4fa2f508e6f746d76a61c97ddfa2016  
**Pinned commit date:** 2026-12-31  
**Audit date:** 2027-01-01  
**Destination:** ImaterialC/A, main  
**Scope:** asset_bundle.py, story_deserializer.py, unity_text.py, unity_text_export.py, monobehaviour_extractors.py, typetree_provider.py, asset_inventory.py, bundle_content_index.py, parser_lab.py, derivative_layout.py, files/bundle_file.py, files/cdb_file.py, files/file_container.py

## Executive assessment

I found **six actionable defects**: four Medium and two Low. No Critical or High issue was substantiated in this scope. The most important correctness/security boundary issue is that Parser Lab dispatches .unity3d/.asset files directly to UnityPy without the forbidden-magic preflight used by the normal AssetBundle and corpus-export paths. The most important resource-control weakness is that several advertised byte/object bounds are applied only after UnityPy has already read or constructed the payload they are intended to constrain.

The legacy Story conversion route also remains materially weaker than the newer streaming parser: it accepts negative argument lengths as if they were terminators and builds full intermediate command collections without its own command/argument budget. The standalone corpus directory walker has no independent cap on the number of filesystem entries examined when most entries are skipped.

The v8 SQLite inventory migration and v6 JSON content-index invalidation strategy are generally conservative. I did not reproduce a normal-path migration data-loss or stale-cache defect. One narrower cache-identity flaw remains: BundleContentIndex ignores a provided local SHA-256 when a manifest MD5 is present. TypeTree validation/alignment and derivative path ownership are comparatively strong; I did not establish a path traversal or ordinary collision defect there.

**Runtime limitation:** UnityPy is not installed in the audit sandbox, and the pinned checkout could not be cloned into that sandbox. No UnityPy.load(), SerializedFile, AssetBundle decompression, or real DummyDll TypeTree-generator execution is claimed. Those paths are marked [UNVERIFIED-RUNTIME]. Source call order and guards can still be statically verified. Pure-Python/SQLite checks below are explicitly described as source-derived isolated harnesses, not as execution of the absent project package.

## Severity summary

| ID | Severity | Finding | Evidence tag |
|---|---|---|---|
| S04-01 | Medium | Parser Lab bypasses the G-07 pre-UnityPy magic guard | [STATIC-VERIFIED] |
| S04-02 | Medium | TextAsset / TypeTree / object bounds do not prevent initial materialization | [STATIC-VERIFIED] |
| S04-03 | Medium | Legacy Story deserializer accepts malformed negative lengths and has no parser budget | [SANDBOX-PROVEN] |
| S04-04 | Medium | Corpus discovery has no total filesystem-entry budget | [STATIC-VERIFIED] |
| S04-05 | Low | BundleContentIndex does not bind a manifest-MD5 cache hit to the supplied SHA-256 | [SANDBOX-PROVEN] |
| S04-06 | Low | Coverage/report stage files can be orphaned by a write/flush/fsync failure | [STATIC-VERIFIED] |

---

## Findings

### S04-01 — Parser Lab bypasses the G-07 forbidden-magic preflight

**Severity: Medium**  
**Evidence: [STATIC-VERIFIED]**  
**Runtime boundary: [UNVERIFIED-RUNTIME]**

**Affected code**

- src/parser_lab.py:266-304, _inspect_unity_bundle()
- src/parser_lab.py:1470-1485, run_parser_lab() Unity dispatch
- src/asset_bundle.py:45-80, _sniff_forbidden_magic() and _validate_unity_bundle_input()
- src/asset_bundle.py:262-263, AssetBundle._read()
- src/unity_text_export.py:424-581, _discover_unity_bundles()

**Observation**

run_parser_lab() routes files with the .unity3d/.asset suffix to _inspect_unity_bundle(). That function obtains UnityPy and calls unitypy.load(str(path)) at parser_lab.py:296. There is no call to _validate_unity_bundle_input() or _sniff_forbidden_magic() on this path.

This is inconsistent with the other inspected loaders. AssetBundle._read() validates at asset_bundle.py:262 immediately before UnityPy.load() at line 263. The standalone corpus exporter allowlists the extension and checks forbidden magic during _discover_unity_bundles() before it loads discovered files. The shared sniffer rejects SQLite, Coneshell V2/V3/V4, and CDB 0004 signatures, while the validator also rejects known non-Unity suffixes.

**Impact**

A CDB, SQLite, or Coneshell file renamed to an allowed Unity extension passes Parser Lab's extension dispatch and is handed directly to UnityPy. This bypasses the application's explicit format boundary and subjects the Unity parser to input that the other paths deliberately reject. The exact runtime reaction, crash mode, and memory footprint are not asserted because UnityPy was unavailable.

**Recommendation**

Move the preflight into a small shared input-validation entry point and call it from Parser Lab before UnityPy.load(). Do not duplicate the magic list. Add regression tests that rename known SQLite/Coneshell/CDB fixtures to .unity3d and .asset and assert that UnityPy.load is never invoked.

### S04-02 — Resource budgets are applied after the expensive read

**Severity: Medium**  
**Evidence: [STATIC-VERIFIED]**  
**UnityPy allocation behaviour: [UNVERIFIED-RUNTIME]**

**Affected code**

- src/asset_bundle.py:389-445, AssetBundle.inspect_bundle_details() object read and TextAsset budget
- src/unity_text_export.py:996-1035, export_unity_bundle_texts() TextAsset read and raw-byte budget
- src/unity_text.py:75-163, extract_japanese_text_fields_detailed()
- src/unity_text.py:667-715, read_monobehaviour_typetree_checked()
- src/parser_lab.py:266-305 and object enumeration later in _inspect_unity_bundle()

**Observation**

In AssetBundle.inspect_bundle_details(), TextAsset data is obtained with obj.read() at asset_bundle.py:400. Only after that does the code retrieve m_Script, calculate payload size, add it to the aggregate counter, and enforce max_japanese_text_bytes at lines 415-445.

The standalone corpus exporter has the same order: obj.read() at unity_text_export.py:1002, followed by raw TextAsset byte accounting and the max_raw_text_bytes_per_bundle check at lines 1011-1033. If m_Script is exposed as str, the code may also encode it to UTF-8 to calculate the budget after the string has already been materialized.

A related boundary exists for MonoBehaviour data. read_monobehaviour_typetree_checked() returns a complete mapping before extract_japanese_text_fields_detailed() applies depth/node/field/text limits. The latter's caps correctly bound its own recursive traversal, but cannot retroactively bound the cost of TypeTree construction. Likewise, max_objects checks happen after UnityPy.load() has returned an environment; they do not cap load-time parsing or decompression.

Parser Lab contains a more defensive Story-specific path using byte_size and peek_name() in selected circumstances, but this is not a general pre-read bound for all TextAssets and is not shared by normal inventory inspection or corpus export.

**Impact**

These limits are useful for preventing expensive downstream traversal, parsing, indexing, and output generation. They are not hard memory ceilings for a single hostile or unexpectedly large serialized object. One oversized payload can be read before the byte cap stops the scan. The static call ordering is clear; whether UnityPy internally allocates additional copies or decompresses eagerly is runtime-dependent and remains unverified.

**Recommendation**

Where supported by the pinned UnityPy API, inspect serialized object byte_size and peek_name() before full reads, reject/skip an oversized object before obj.read(), and record the skipped object as partial. Apply the same policy consistently in inventory, Parser Lab, and corpus export. Treat TypeTree traversal limits as post-read safety, not as parser isolation. For untrusted bundles, a subprocess with OS-enforced memory/CPU limits is the only credible containment boundary around UnityPy.load() and object decoding.

### S04-03 — Legacy Story conversion accepts a negative length and is unbounded

**Severity: Medium**  
**Evidence: [SANDBOX-PROVEN]**  
**Affected code**

- src/story_deserializer.py:150-167, deserialize_command()
- src/story_deserializer.py:169-205, deserialize_story_raw()
- src/story_deserializer.py:208-255, deserialize_story()
- src/story_deserializer.py:367-590, extract_story_command_texts()
- src/files/bundle_file.py:482-538, BundleFile._extract_text()

**Observation**

The legacy deserialize_story_raw() parser treats every length less than or equal to zero as a terminator at story_deserializer.py:185. A negative signed 32-bit argument length is therefore silently accepted as a valid record boundary. The newer extract_story_command_texts() parser correctly distinguishes zero-length terminators from negative lengths and records a negative_arg_length structural warning before stopping the malformed record.

The legacy parser also accumulates raw_commands and then a second commands list, without a max_commands or max_arguments parameter. deserialize_story() consumes that result and builds a nested story object. The newer parser streams with optional command/field/text limits and explicit argument caps, but BundleFile._extract_text() still calls the legacy deserialize_story() for normal Story asset conversion. A parse error triggers raw-byte preservation, but the negative-length case does not raise and therefore bypasses that fallback.

**Reproduction**

A source-derived isolated harness supplied a minimal command record with a negative signed argument length. The legacy framing branch returned a command with zero arguments and no structural warning; the newer parser's corresponding branch classifies a negative length as malformed. This check reproduced the branch behaviour without importing the application package or UnityPy.

**Impact**

Malformed Story data can be presented as successfully deserialized but truncated/incomplete output. Large inputs can also create multiple full-size intermediate collections. The upstream BundleFile payload is already materialized, so the legacy parser's additional memory use is avoidable amplification.

**Recommendation**

Retire the legacy binary framing loop or implement it as a compatibility adapter over the strict parser. Preserve the existing nested JSON shape if downstream consumers require it, but apply explicit maximum input bytes, commands, arguments, and text length. Negative lengths must be malformed, not terminators. Make raw preservation happen for structural warnings that compromise framing, not only thrown exceptions.

### S04-04 — Corpus directory discovery has no total-entry budget

**Severity: Medium**  
**Evidence: [STATIC-VERIFIED]**

**Affected code**

- src/unity_text_export.py:424-581, _discover_unity_bundles()
- src/unity_text_export.py:93-130, UnityExportLimits

**Observation**

During the directory walk, every regular file is added to source_canonicals and, where inode metadata is available, source_dev_inos at lines 537-539. Unsupported extensions and forbidden magic are skipped at lines 540-547. The max_files check occurs only at line 549, after a file has passed both filters and is about to be counted as a Unity bundle.

Thus max_files limits accepted Unity bundles, not the total number of filesystem entries visited or retained in the two tracking sets. A directory containing a very large number of ordinary files with unsupported extensions can be traversed and retained in memory without reaching the configured max_files limit.

**Impact**

A broad input directory can consume unbounded walk time and grow memory proportional to the number of regular files, even when almost all are skipped. This undercuts the otherwise explicit aggregate resource-limit model. It is an accidental/local denial-of-service and responsiveness risk; it is not a remote network attack.

**Recommendation**

Add a distinct max_scan_entries (and optionally max_skipped_entries) limit and check it before adding to collision-tracking collections. Keep the input/output alias protection, but avoid retaining canonical identities for irrelevant files unless they can collide with an output target. Report a partial discovery result when this bound is reached.

### S04-05 — BundleContentIndex ignores local SHA-256 when a manifest MD5 is present

**Severity: Low**  
**Evidence: [SANDBOX-PROVEN]**

**Affected code**

- src/bundle_content_index.py:348-382, BundleContentIndex._key()
- src/bundle_content_index.py:408-458, BundleContentIndex.lookup()
- src/dataminer.py:1295-1311 and 1974-1984, callers supplying both digest values (caller context inspected for integration)

**Observation**

When manifest_content_md5 is non-empty, _key() uses only the manifest MD5 as its freshness component at lines 360-365. The local SHA-256 is used only when no manifest MD5 exists. lookup() follows the same rule: it compares stored local_sha256 only inside the if not normalized_md5 branch at lines 437-440.

The dataminer callers calculate and pass local_sha256 even when manifest_content_md5 is present. That SHA value is persisted with the entry but is not part of its key or lookup validation in this case.

**Reproduction**

A source-derived harness stored an entry under a fixed manifest MD5 and local SHA-256, then looked it up with the same path/hash/size/manifest MD5 but a different supplied SHA-256. The same key was selected and the SHA comparison was skipped, so the old summary was returned.

**Impact**

This does not create an ordinary stale hit when a local file changes and the manifest MD5 check is honest: the surrounding download/integrity path also checks the manifest content MD5. The defect matters for adversarial MD5 collisions, inconsistent manifest metadata, or any future caller that treats local SHA as an independent stronger identity. Since SHA-256 is already available, discarding it at lookup is an unnecessary weakening.

**Recommendation**

When local_sha256 is available, include it in the cache freshness identity and validate it on lookup even when manifest MD5 is also present. Keep manifest MD5 as a separate field for provenance. A format-version bump is appropriate if the key encoding changes; old v6 entries can safely become cache misses.

### S04-06 — Coverage/report stage files can be orphaned on write failure

**Severity: Low**  
**Evidence: [STATIC-VERIFIED]**

**Affected code**

- src/unity_text_export.py:1659-1672, export_unity_bundle_texts() stage creation
- src/unity_text_export.py:1674 onward, promotion exception cleanup

**Observation**

The exporter creates coverage_stage at line 1659 and writes, flushes, and fsyncs it before adding it to staged_all at line 1664. The optional report_stage follows the same order at lines 1667-1672. The exception handlers later clean up the paths already recorded in staged_all.

If a write, flush, or fsync raises after _create_stage_file() has created the file but before staged_all.append(), that stage path is absent from the cleanup list and can be left in the export directory. The normal data-writer stage files are tracked earlier.

**Impact**

This is a temporary-file leak on disk-full or I/O failure, not a demonstrated loss of pre-existing output data.

**Recommendation**

Append each newly created stage path to the cleanup collection immediately after creation, before opening/writing it, or wrap each stage write in a local try/finally that unlinks it on failure.

---

## Cache, migration, TypeTree, and path-safety review

### AssetInventory v8 — no normal migration loss reproduced

**Evidence: [SANDBOX-PROVEN]**

AssetInventory uses schema version 8 and text-scan version 3. Its migration work is grouped inside a BEGIN IMMEDIATE transaction. The legacy objects table rebuild assigns a stable per-bundle object_index in deterministic order, carries forward object metadata and IDs, recreates the text table with foreign keys, and restores indexes before setting user_version.

A source-derived SQLite v7-to-v8 migration simulation included multiple objects sharing the same path_id in a bundle. It retained all three object rows and all three text rows, retained the pool token after the legacy content_hash rename, assigned object indexes 0/1/2, and returned an empty PRAGMA foreign_key_check result. No row-loss or broken-reference issue was reproduced.

The early return for user_version 8 checks the presence of the three expected tables but does not re-validate every column. That is acceptable for a normal database created by the atomic migration path; manually forged or externally corrupted v8 schemas remain outside the normal guarantee and will fail later when queried.

### BundleContentIndex v6 — migration strategy is conservative

**Evidence: [STATIC-VERIFIED]**

A missing, damaged, or different-format-version JSON index is treated as an empty cache. It is rebuilt by rescanning rather than migrated in place. Save merges only this instance's pending entries with the latest on-disk contents under a transaction lock and uses an atomic replacement. This is a sensible small-cache trade-off. The digest-selection issue is covered separately in S04-05; it does not imply that all v6 lookups are stale.

### TypeTree provider and header alignment — robust structure, runtime still unverified

**Evidence: [STATIC-VERIFIED]** for JSON validation and source checks; **[UNVERIFIED-RUNTIME]** for UnityPy and DummyDll integration.

The JSON provider validates root level, depth transitions, required node members, duplicate assembly/class definitions, per-type and aggregate node caps, and bounded file/scan sizes. Provider fingerprints bind file digests, provider mode, UnityPy version, effective Unity-version input, and API availability. File reads include regular-file and identity checks.

Generated MonoBehaviour trees are fail-closed when class metadata is missing or the generated node list does not expose the expected header ordering. read_monobehaviour_typetree_checked() requires base_data for generated trees, requests strict read checking, and validates m_Script and m_GameObject pointer alignment plus m_Name consistency before returning custom fields. A stub mapping harness rejected a mismatched m_Script PPtr as expected.

One provenance caveat deserves cleanup: several callers load/fingerprint the provider without supplying the actual bundle Unity version, while Parser Lab resolves the environment version separately for attachment. This can make the displayed/cache fingerprint describe the provider's fallback-version context rather than the exact effective version passed into generation. I did not establish a stale-cache consequence because bundle content identity remains part of the cache key. Prefer a single resolved effective-version value shared by provider fingerprinting, attachment, and inventory storage.

### Derivative layout — no traversal or ordinary collision defect found

**Evidence: [SANDBOX-PROVEN]** for isolated path/collision helpers; **[STATIC-VERIFIED]** for the transaction flow.

Path components are validated against traversal, absolute paths, Windows device names, invalid characters, and path-ceiling constraints. resolve_output_path() resolves the candidate and verifies containment beneath the selected root. Claim allocation uses case-folded relative keys, owner identity, digest-based disambiguation, and a lock around persisted registry updates. The main AssetBundle conversion path batches claims before writes, avoiding the most concerning interleaving.

Isolated tests rejected parent traversal and observed deterministic disambiguation for a conflicting filename. I found no substantiated path traversal or same-path overwrite defect in the inspected ordinary path. The session API has both direct and batch modes; keep direct calls behind one documented interface so callers cannot accidentally omit the batch reservation step when introducing new output types.

---

## Overengineered / impractical areas

These are maintainability and cost criticisms, not additional security findings.

1. **Repeated pipeline policy in multiple readers.** AssetBundle preview/inventory, Parser Lab, and the standalone corpus exporter each own object enumeration, TextAsset decoding, Story handling, TypeTree attachment, and status accounting. The different workflows justify different outputs and limits, but repeated policy creates drift: the G-07 gap in Parser Lab and the uneven pre-read Story budget are examples. A shared object visitor should emit normalized object facts and extraction events; each caller can retain its own reporting and persistence policy.

2. **The MonoBehaviour extractor is too broad for one module.** monobehaviour_extractors.py combines pointer helpers, hierarchy reconstruction, component classification, schema-specific parsers, texture/material linking, deduplication, output naming, layout claims, and filesystem writes in a 2,500-line file. The feature set is useful, but the file is difficult to review adversarially and expensive to modify. Split pure record extractors from Unity graph resolution and from output promotion. Keep schema extraction functions pure over mappings.

3. **Safety and provenance machinery is individually defensible but duplicated.** Hashes, scan statuses, cache fingerprints, truncation reasons, staged manifests, and path claims protect real workflows. Removing them would be a mistake. The overengineering is in having several partially independent ways to report and enforce the same concept. A shared scan-result structure (identity, parser version, effective TypeTree fingerprint, limits profile, status, warnings, fields) would reduce hand-maintained translation between layers.

4. **The derivative registry is complex relative to the opt-in feature.** Cross-process locks, atomic claim merges, preclaim batches, long-path shortening, and per-source identity are reasonable for flatten/prefix modes used on large data-mining runs. However, callers currently need to understand both prospective and persistent claims, plus a special skel extension decision. Hide that state machine behind a single batch writer/allocator API and add focused concurrency/failure-injection tests. Do not remove collision safety merely to reduce code.

5. **The two caches have different purposes and should not be collapsed blindly.** BundleContentIndex is a small summary cache for fast content-profile decisions. AssetInventory is a searchable object/text database. Keeping them separate is practical. The redundant bundle identity and scan-provenance columns should nevertheless be generated from one canonical identity model so that new digest or parser-version fields cannot be added to one store and omitted from the other.

## Extraction architecture and translator-workflow critique

The architecture has a strong foundation: Unity object identity is not reduced to path_id alone; TextAsset classification distinguishes Story and Spine payloads; TypeTree reads are guarded; Japanese field extraction records paths and truncation; and the corpus exporter emits row-oriented CSV/TSV/JSON with source text, target-language placeholder, record identity, category, field path, and context. This is materially more useful for translation work than dumping opaque serialized objects.

There is still a gap between extraction and a reliable translator round-trip:

- The corpus is an export, not yet a complete source-controlled translation interchange contract. A translator needs an explicit stable entry identity, immutable source digest, target text, review/approval state, and a defined import conflict policy. The existing hashed entry_id and source_text_sha256 are useful primitives; make them the canonical contract rather than inventing a second one.
- Story output has two shapes: the old BundleFile conversion path writes nested story JSON, while the corpus path emits individual argument rows. The row-oriented form is a better translation unit, but teams need a way to map edited rows back to the correct Story command/argument without reconstructing that mapping ad hoc.
- UI text context is valuable, particularly hierarchy path, component type, and script metadata. Keep it as metadata rather than part of the translator-editable cell set. The source and context fields should be read-only during merge.
- Non-Japanese inclusion should remain an explicit mode. It materially increases corpus volume and should not accidentally change the default Japanese translation scope.
- Do not silently export malformed Story rows as complete. The strict parser's warnings and truncation metadata should survive into each bundle's status and the translation import validation report.

**High-ROI workflow improvement:** define one versioned translation row schema shared by Story, TextAsset, MonoBehaviour, subtitle, ConstText, LipSync, and UI text. Generate preview/inventory/corpus exports from the same normalized extraction events. Keep source identity and source hash immutable; allow translators to edit only target/review fields. Add a dry-run importer that reports source drift, deleted fields, new fields, duplicate IDs, and edits against stale source hashes before any game-data write is attempted.

## Test and assurance record

### Sandbox status

- UnityPy import discovery returned no installed module. The repository itself was not mounted locally, and the shell could not clone GitHub in this environment.
- No claim is made that UnityPy.load(), SerializedFile reading, AssetBundle decompression, real object reads, or DummyDll generator attachment executed.
- Findings tagged [STATIC-VERIFIED] are established from the pinned source and call order, not by running those UnityPy paths.
- Findings tagged [UNVERIFIED-RUNTIME] identify behaviour that cannot be confirmed without the real dependency and representative bundle fixtures.

### Source-derived pure-Python / SQLite checks

**[SANDBOX-PROVEN]** An isolated harness derived from the inspected source contracts ran 11 checks with 11 passes and 0 failures:

1. Legacy Story normal framing and argument decode.
2. Legacy Story negative-length handling (the reproduced defect in S04-03).
3. Bounded Unity text traversal and depth truncation.
4. Field-limit and path-sensitive deduplication behaviour.
5. BundleContentIndex digest key / lookup behaviour (the reproduced defect in S04-05).
6. AssetInventory-shaped SQLite reindex transaction and dependent text replacement.
7. Valid JSON TypeTree hierarchy acceptance.
8. Invalid TypeTree depth jump rejection.
9. Stub MonoBehaviour mapping header-alignment rejection on a mismatched m_Script PPtr.
10. Derivative path traversal rejection.
11. Deterministic derivative collision suffix behaviour.

These tests were isolated reproductions of pure-Python/SQLite logic, not imports of the project modules. The SQLite migration simulation separately exercised the v7-to-v8 object-table rebuild with duplicate path_ids and verified preserved row counts and foreign-key integrity.

### UnityPy / SerializedFile paths

**[UNVERIFIED-RUNTIME]** The following remain unexecuted in this environment: UnityPy.load() in AssetBundle, Parser Lab, and corpus export; UnityPy object iteration and read(); SerializedFile object TypeTrees; UnityPy's peek_name()/byte_size semantics; embedded TypeTree decoding; generated DummyDll node generation; and actual Unity object pointer/header alignment. The report does not infer successful or failed runtime behaviour from the static review.

## File coverage register

| Scope file | Review result |
|---|---|
| src/asset_bundle.py | Pre-load guards and load order statically checked; TextAsset post-read budget defect found; UnityPy execution unverified |
| src/story_deserializer.py | Legacy and bounded parsers reviewed; negative-length/unbounded legacy path reproduced |
| src/unity_text.py | Traversal bounds and generated/embedded TypeTree read checks reviewed; no direct pure-Python defect substantiated |
| src/unity_text_export.py | Discovery limits, pre-read order, staged output promotion and cleanup reviewed; two defects found |
| src/monobehaviour_extractors.py | Extractor routing, mapping helpers, hierarchy, schemas, and output claims reviewed; stub header check passed; UnityPy graph integration unverified |
| src/typetree_provider.py | JSON normalization, caps, fingerprint composition, cache, and attachment boundaries reviewed; real DummyDll path unverified |
| src/asset_inventory.py | v8 schema, migration transaction, row/text replacement, identity and scan-current checks reviewed; SQLite migration simulation passed |
| src/bundle_content_index.py | v6 key/lookup/save/miss behaviour reviewed; SHA-256 omission reproduced |
| src/parser_lab.py | Unity dispatch, object budget, Story budget, TypeTree attachment, and reporting reviewed; G-07 bypass found |
| src/derivative_layout.py | Path validation, claim collision allocation, lock, preclaim, merge and flush reviewed; isolated traversal/collision probes passed |
| src/files/bundle_file.py | Deferred object reads, stable source identity, output layout, and Story raw fallback reviewed; legacy Story parser use found |
| src/files/cdb_file.py | Manifest token/size/MD5 validation and resolved local path checked; no defect substantiated |
| src/files/file_container.py | Regex/literal filtering, CDN-root filtering, and lazy file list checked; no defect substantiated |

## Prioritized remediation

**P0 — close correctness/safety boundaries**
1. Add the shared G-07 preflight to Parser Lab before UnityPy.load().
2. Make legacy Story conversion use the strict bounded parser and reject negative argument lengths.
3. Introduce pre-read object-size checks and an explicit process boundary for untrusted Unity parsing.

**P1 — make limits meaningful and caches unambiguous**
4. Add a total directory-entry budget to corpus discovery.
5. Include and validate local SHA-256 in BundleContentIndex keys when it is available, including when manifest MD5 is supplied.
6. Fix stage-file cleanup ordering and add injected write/fsync failure tests.

**P2 — reduce maintenance cost without removing safeguards**
7. Share one normalized extraction visitor and a versioned translation-row schema across preview, Parser Lab, inventory, and corpus export.
8. Split MonoBehaviour schema parsing from Unity graph resolution and filesystem output.
9. Pass one resolved effective Unity version into TypeTree fingerprinting, attachment, and cache persistence.
10. Add reproducible concurrency/failure-injection tests around derivative preclaims and rollback; preserve the existing path containment and atomic promotion guarantees.

**Bottom line:** the Unity extraction stack is thoughtfully defended in several important places, especially the JSON TypeTree validator, generated-header alignment checks, SQLite migration transaction, and derivative path allocator. The remaining weaknesses are concentrated at inconsistent boundaries: one loader bypasses the format guard, the legacy Story route does not share the strict parser, and some resource limits are enforced too late to act as true pre-allocation controls. Fixing those boundaries yields substantially more value than adding another layer of cache/provenance abstractions.
