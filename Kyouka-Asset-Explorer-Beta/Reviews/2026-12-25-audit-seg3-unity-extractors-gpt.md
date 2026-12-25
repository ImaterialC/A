# Kyouka Asset Explorer — Segment 3 Adversarial Audit

**Scope:** Unity pipeline, Story/TextAsset and MonoBehaviour extractors, TypeTree providers, Spine CYSP assembly, AssetInventory, BundleContentIndex, derivative layout, and translation exports.  
**Target:** `ImaterialC/Kyouka-Asset-Explorer-Beta` — `v1.0.142`, commit `ef2ff663acd3c96d011829aa39386f44b18f6d2c`  
**Audit date:** 2026-12-25  
**Auditor:** Independent code audit  
**Result:** 6 actionable findings (2 High, 4 Medium). No confirmed CSV/TSV formula-injection bypass, derivative output traversal/collision defect, or schema-v8 migration defect was found in the reviewed paths.

---

## 1. Executive summary

The supplied ZIP was readable and its audited source files were byte-for-byte consistent with the GitHub target commit. The review found two High-severity defects and four Medium-severity defects:

| ID | Severity | Area | Finding |
|---|---|---|---|
| S3-01 | **High** | UnityPy boundary / G-07 | Direct/local `AssetBundle` paths and unmatched manifest rows can pass `.cdb` / `.sig` inputs to `UnityPy.load()`. |
| S3-02 | **High** | TextAsset JSON | Deeply nested JSON raises uncaught `RecursionError` before extraction bounds apply, aborting bundle inspection. |
| S3-03 | **Medium** | Story parser | Per-command arguments are fully decoded and retained before `max_fields` is checked; no argument-count budget exists. |
| S3-04 | **Medium** | TypeTree cache | Stat-only provider cache hits can return stale definitions and stale SHA-256 fingerprints after same-size, same-mtime content replacement. |
| S3-05 | **Medium** | Spine path safety | `_get_base()` follows base-part symlinks outside the CYSP asset root, bypassing the containment check used for battle files. |
| S3-06 | **Medium** | Spine resource limits | CYSP inputs are read fully into multiple in-memory buffers without per-file or aggregate byte ceilings. |

The two most urgent fixes are to enforce G-07 at the shared `AssetBundle` load boundary and to make JSON TextAsset parsing fail closed/partially rather than propagating recursion errors. The parser and Spine findings are resource/path hardening defects with straightforward fixes.

## 2. Baseline and method

### Source identity

The archive `Kyouka-Asset-Explorer-Beta-main(2).zip` contained the repository source, tests, a derived Master DB SQLite file, a bundled Master CDB, and glossary assets. All requested source files were checked against GitHub at the target ref. The following source blobs matched the target ref exactly (Git blob SHA values):

| File | Blob SHA |
|---|---|
| `src/asset_bundle.py` | `869b0c1ece9f251cfaaaace953ba00534d7fb4b7` |
| `src/story_deserializer.py` | `4ee3c970dcae712a487434ba00a343d5429263e8` |
| `src/unity_text.py` | `4d07c37885072ce0fbba0cdb3191ac7d39366bf5` |
| `src/unity_text_export.py` | `bde46a618431d1407df5a870e1245fd22b73b863` |
| `src/monobehaviour_extractors.py` | `4f16d74445135228bcb9d1e4f292c0f48a2d7bfe` |
| `src/typetree_provider.py` | `ccaa7f2212b5f82dbe182fe0db2d085a8cdd5d7b` |
| `src/asset_inventory.py` | `a8f9df977e74a9247ccedfd178cd8f0a3d16b7c4` |
| `src/bundle_content_index.py` | `c9bbdaf685227c98748a8389a64acdef4c2b1715` |
| `src/parser_lab.py` | `ac49ff8c11d588ce001d73a900c6fd7f4521f402` |
| `src/cysp2skel.py` | `1bef67753c1f1a1058cf0e77b5a5c421ac5ad6c2` |
| `src/derivative_layout.py` | `c1602a6cb4b0620d955cf49d69781f1fbc5e205f` |
| `src/translation_export.py` | `0bc6605be9d28d93d0de4f6de88aabc77b2c9174` |
| `src/master_db_translation.py` | `d16ae7a964ebea942ad8289e567451f735937e5e` |

The version module reports `1.0.142`. No local Git metadata was present in the ZIP; the full target commit was independently resolved from GitHub.

### Validation performed

- Read the full in-scope implementation files and relevant tests, including the manifest dispatch, path-safety helpers, and callers.
- Ran targeted pytest coverage for Story, TypeTree, TextAsset extraction/export, MonoBehaviour extraction, CYSP conversion, translation export, AssetInventory, and BundleContentIndex: **144 passed, 3 skipped, 4 failed**. All four failures were test-environment import failures because `UnityPy` is not installed in this runtime (`ModuleNotFoundError: No module named 'UnityPy'`); they were not assertion failures. The UnityPy-dependent paths were separately exercised with stubs where needed.
- Ran focused regression harnesses for the G-07 boundary, Story argument accumulation, TypeTree cache staleness, JSON recursion, and CYSP symlink behavior.
- Opened the supplied derived Master DB read-only and confirmed the schema contains 380 tables. The tables/columns used by `master_db_translation.py` (including `unit_data`, `unit_skill_data`, `skill_data`, `skill_action`, `unit_skill_data_rf`, `enemy_comment_override`, `enemy_parameter`, and `unit_enemy_data`) are present and align with the module's queried columns.
- Reviewed the supplied glossary package (schema version 4 and nine declared domains). No concrete mismatch with the reviewed code was established.

### Severity rubric

- **High:** A relatively small malformed or wrongly routed input can violate an explicit safety boundary or abort a normal bundle inspection.
- **Medium:** A valid but adversarial local input can cause significant resource use, stale cache/provenance, or read outside the selected asset root; exploitability requires control of the inspected inputs or filesystem.

---

## 3. Findings

### S3-01 — High — G-07 is not enforced at the `AssetBundle` UnityPy boundary

**Locations**

- `src/asset_bundle.py:99-106` — `AssetBundle.from_local()`
- `src/asset_bundle.py:203-228` — `AssetBundle._read()`; `UnityPy.load()` at line 220
- `src/asset_bundle.py:230-281` — `AssetBundle.inspect_bundle_details()`; `UnityPy.load()` at line 281
- `src/manifests/manifest.py:17-20,68-111` — `_CDB_RAW_TARGET` and manifest fallback to `AssetBundle`
- Contrast: `src/unity_text_export.py:182-214,442-565` has explicit extension and forbidden-magic checks before corpus-export loading.

**Defect**

`AssetBundle.from_local()` accepts any path and records its size without validating that it is a Unity bundle. Both `_read()` and `inspect_bundle_details()` then call `UnityPy.load(str(self.path))` directly. There is no `.cdb`/`.sig` suffix rejection or forbidden-header check at either boundary.

The manifest dispatcher only routes basenames matching `masterdata_master_.*\.cdb(?:\.sig)?$` to `CdbFile`. Every other row falls through to `AssetBundle`, including any non-MasterData `.cdb`, `.sig`, or `.cdb.sig` row. `parser_lab.py` correctly dispatches `.cdb` and `.sig` separately, and `unity_text_export.py` independently checks extension/magic, but neither protects the general `AssetBundle` methods.

**Reproduction**

1. Create opaque local files named `opaque.cdb`, `opaque.sig`, and `opaque.cdb.sig` containing arbitrary non-Unity bytes.
2. Construct each with `AssetBundle.from_local(path)`.
3. Stub `src.asset_bundle._get_unitypy()` with an object whose `load()` records the path.
4. Access `bundle.files` (or call `bundle.inspect_bundle_details()`).
5. The stub receives all three filenames at `UnityPy.load()`; no rejection occurs before the call.

This was reproduced for all three extensions. An analogous non-matching manifest row is also classified as `AssetBundle` by the fallback at `manifest.py:101-111`.

**Impact**

The explicit G-07 invariant is only enforced in individual front ends, not at the UnityPy boundary. A non-Unity binary may be handed to a complex Unity parser, producing parser exceptions or unnecessary CPU/memory consumption and making behavior depend on which entry point is used.

**Minimal fix**

Add one shared pre-load validator in `asset_bundle.py` and call it immediately before every `UnityPy.load()` invocation. It should reject `.cdb`, `.sig`, and `.cdb.sig` regardless of basename and sniff the known CDB/SQLite magic values already recognized by the export pipeline. Also make manifest dispatch classify/reject all `.cdb` and `.sig` suffixes, not only one MasterData basename pattern. Preserve legitimate extensionless CDN bundles by applying a denylist/magic guard rather than blindly requiring `.unity3d` if extensionless assets are supported.

---

### S3-02 — High — Deep JSON TextAssets escape extraction bounds and abort bundle inspection

**Locations**

- `src/unity_text.py:227-256` — `extract_text_asset_fields_detailed()`; `json.loads()` at line 240 and narrow exception handling at lines 241-242
- `src/asset_bundle.py:371-400` — raw TextAsset byte budget
- `src/asset_bundle.py:492-507` — uncaught call to `extract_text_asset_fields_detailed()`

**Defect**

`extract_text_asset_fields_detailed()` parses a JSON-shaped TextAsset with `json.loads()` before calling the bounded tree walker. The exception handler catches `JSONDecodeError`, `UnicodeError`, and `ValueError`, but not `RecursionError` (a `RuntimeError`). The configured `max_depth`, `max_nodes`, and `max_fields` bounds are applied only after `json.loads()` has already built the full Python object tree.

The normal inventory path calls this helper without a surrounding `try/except` at `asset_bundle.py:504-507`. A recursion error therefore escapes the TextAsset object-processing loop and aborts the whole bundle inspection. The separate post-parse validation at `asset_bundle.py:510-516` has the same narrow exception list.

**Reproduction**

1. Create a JSON TextAsset payload consisting of 10,000 opening brackets, `0`, then 10,000 closing brackets (20,001 characters).
2. Supply it as a TextAsset `m_Script` value during `AssetBundle.inspect_bundle_details()` with a mocked UnityPy environment.
3. The helper raises `RecursionError: maximum recursion depth exceeded while decoding a JSON array from a unicode string`; the inspection does not return a partial summary.

The payload is only about 20 KB, well below the 64 MiB aggregate raw TextAsset budget.

**Impact**

A tiny malformed/deep JSON payload can abort indexing of the containing bundle. The existing extraction bounds do not protect the expensive parse itself; sufficiently large JSON input can also allocate a full intermediate tree before post-parse node/field limits are enforced.

**Minimal fix**

At minimum, handle `RecursionError` (and defensive `MemoryError`) in the JSON parse path and return a bounded raw-text/partial result with explicit parse status rather than propagating. Prefer a bounded structural preflight or streaming JSON parser that enforces depth/node/byte limits before materializing the full tree. Make the second JSON validation in `asset_bundle.py` use the same shared safe parser/result so it cannot independently raise.

---

### S3-03 — Medium — Story parser materializes every argument before enforcing `max_fields`

**Locations**

- `src/story_deserializer.py:367-392` — parser contract and bound initialization
- `src/story_deserializer.py:428-487` — full `decoded_args` accumulation for one command
- `src/story_deserializer.py:518-548` — `max_fields` check happens after the argument loop
- `src/story_deserializer.py:569-581` — `collect_commands=False` only suppresses the final record
- `src/asset_bundle.py:42,371-400,427-433` — 64 MiB raw TextAsset budget and normal parser call

**Defect**

The parser's docstring says it enforces its resource bounds during byte parsing, but the per-command argument loop decodes every argument and appends it to `decoded_args` before checking `field_limit`. `collect_commands=False` only avoids creating a `StoryCommandRecord` after this list has already been retained. There is no per-command or total argument-count ceiling.

The 64 MiB raw TextAsset cap in `AssetBundle.inspect_bundle_details()` limits the source bytes but does not bound the number of tiny length-prefixed arguments or the Python objects created from them.

**Reproduction**

A synthetic payload with one opcode followed by 150,000 short length-prefixed arguments (payload size **1,200,006 bytes**) was passed to:

```python
extract_story_command_texts(
    payload,
    max_commands=1,
    max_fields=1,
    max_text_length=16,
    collect_commands=False,
    include_non_japanese=False,
)
```

The parser decoded and retained the complete argument list, took about 3.3 seconds in this runtime, peaked at approximately 7.7 MiB of traced allocations, and returned `truncated=False` with no text fields. At the normal 64 MiB raw-payload ceiling, the number of short arguments can be scaled substantially while keeping each argument below `max_text_length`.

**Impact**

An attacker-controlled Story TextAsset can force large Python list/string allocations and CPU work despite `max_fields=1` and `collect_commands=False`. The lack of an argument-count budget makes memory usage scale with the entire command payload, not the configured extraction bounds. The parser can also report a complete result despite processing an argument volume that was never represented in the output.

**Minimal fix**

Add `max_arguments_per_command` and `max_total_arguments` bounds and enforce them inside the binary loop before decoding/appending. When `collect_commands=False`, scan/emit fields incrementally instead of retaining all decoded arguments. Set `truncated=True`, record a dedicated reason such as `max_arguments`, and stop parsing as soon as the cap is reached.

---

### S3-04 — Medium — TypeTree provider cache can return stale data and stale SHA-256 fingerprint

**Locations**

- `src/typetree_provider.py:578-598` — `_stat_stamps_for_paths()` includes path/device/inode/size/mtime_ns, not content digest
- `src/typetree_provider.py:884-904` — `_compute_fingerprint()` correctly incorporates SHA-256 file digests
- `src/typetree_provider.py:1031-1052` — `load_typetree_provider()` cache lookup returns before hashing content
- `src/typetree_provider.py:1061-1071,1121-1149` — content is hashed only on a cache miss; provider is cached under stat-only key
- `src/asset_inventory.py:822-850` — inventory freshness compares the supplied TypeTree fingerprint
- `src/bundle_content_index.py:348-382,416-463` — content-index keys/lookup include the supplied TypeTree fingerprint

**Defect**

The provider cache key is built from stat stamps. If `(device, inode, size, mtime_ns)` is unchanged, `load_typetree_provider()` returns the cached provider at lines 1047-1052 without recomputing any file digest. The SHA-256 fingerprint is only recomputed on a cache miss. An in-place replacement with same-length content and a restored timestamp therefore reuses the old definitions and old fingerprint.

**Reproduction**

1. Clear TypeTree caches and load a JSON provider whose definition contains a string node named `old`.
2. Record the file stat.
3. Rewrite `old` to `new` in place (same byte length), then restore the original `atime_ns` and `mtime_ns` with `os.utime()`.
4. Verify inode, size, and `mtime_ns` are unchanged.
5. Call `load_typetree_provider()` again.

Observed: the second call returns the same cached provider object, its `typetree_fingerprint` is unchanged, and its in-memory definition still contains `old` although the file on disk contains `new`.

**Impact**

The TypeTree provider can use schema content that no longer matches the selected provider files while claiming the old SHA-256 identity. Since AssetInventory and BundleContentIndex use this fingerprint as a freshness/cache dimension, the stale provider can also cause an existing inventory/content-index entry to be treated as current under the wrong TypeTree schema.

**Minimal fix**

A stat tuple is an optimization hint, not a content identity. On a provider-cache hit, verify a content digest for every input file before returning the cached provider; alternatively, cache validated digest metadata but recompute and compare the digests before reusing the parsed definitions. The value used in downstream fingerprints must always derive from the bytes actually selected for the current load.

---

### S3-05 — Medium — CYSP base-part symlinks bypass asset-root containment

**Locations**

- `src/cysp2skel.py:36-58` — `_resolve_cysp_input_path()` performs resolved-root containment
- `src/cysp2skel.py:60-107` — `_get_base()` constructs and opens base-part paths directly
- `src/cysp2skel.py:191-204` — `get_skeleton_buffer()` uses `_get_base()` for `motion_type == "0"`
- `src/cysp2skel.py:109-120` — `get_default_base()` also uses `_get_base("000000")`
- Contrast: `tests/test_cysp2skel.py:264-295` verifies an escaping symlink is rejected for `01_COMMON_BATTLE.cysp`.

**Defect**

The new path resolver validates common-battle and unit-battle filenames, but `_get_base()` does not use it for any of the seven base files (`CHARA_BASE`, `DEAR`, `NO_WEAPON`, `POSING`, `RACE`, `RUN_JUMP`, `SMILE`). `Path.exists()` and `file.open()` follow symlinks, so a base-part symlink can point outside `_cysp_dir` and be read into the generated skeleton. This is an incomplete application of the containment policy and is not covered by the existing symlink test, which only targets the battle-file path.

**Reproduction**

1. Create an `assets/` CYSP directory and a sibling `outside/` directory.
2. Put a valid minimal `000000_CHARA_BASE.cysp` in `assets/`.
3. Put a valid minimal `000000_DEAR.cysp` containing a unique marker in `outside/`.
4. Create `assets/000000_DEAR.cysp` as a symlink to the outside file.
5. Call `Cysp2Skel(assets, fake_mdb)._get_base("000000").read()` (or use the public default-base path).

Observed: the returned skeleton buffer contains the marker from the outside file. The equivalent symlink in `01_COMMON_BATTLE.cysp` is rejected by the current test.

**Impact**

A crafted/local asset directory can cause the Spine converter to read arbitrary files reachable through a symlink rather than files contained in the selected CYSP asset root. This is a read-boundary escape, not an output write/traversal issue.

**Minimal fix**

Resolve every base-part filename through the same `_resolve_cysp_input_path()` containment check before opening it. Apply the same regular-file/reparse-point policy consistently to all CYSP inputs, and add a regression test for a symlinked `000000_DEAR.cysp` or equivalent base component.

---

### S3-06 — Medium — CYSP assembly has no per-file or aggregate input-byte budget

**Locations**

- `src/cysp2skel.py:85-107` — `_get_base()` reads all remaining bytes from up to seven files into a `BytesIO`
- `src/cysp2skel.py:217-235` — `get_skeleton_buffer()` copies the base buffer and reads each battle file fully
- `src/cysp2skel.py:260-272` — `_read_cysp_animation_table()` validates that the declared table fits, but does not cap total file size

**Defect**

CYSP files are read with unbounded `f.read()` calls and appended into `BytesIO` buffers. There is no per-file maximum or combined skeleton-byte budget. `_read_cysp_animation_table()` only verifies that `(count + 1) * 32` is within the file size; it does not cap the size of the file or remaining payload. The final one-byte animation-count validation occurs after the file data has already been read and copied into memory.

**Reproduction**

Create a syntactically minimal CYSP file with a valid 12-byte header, a count/table offset that fits, and a very large trailing payload. `_get_base()` reads the complete trailing payload into its `BytesIO` without a size rejection. `get_skeleton_buffer()` repeats the full-read/copy behavior for the base and both battle files. This was verified by inspection of the complete read paths; no size-budget argument or constant is present in this module.

**Impact**

A malformed or unexpectedly large local CYSP asset can consume memory proportional to the sum of all selected files, with additional copies during concatenation. Large sparse/oversized files can exhaust the process before a validation error is raised. This is especially wasteful when the eventual animation count is invalid and `_encode_animation_count()` rejects only after all data has been read.

**Minimal fix**

Define documented maximum file and aggregate skeleton sizes; use `stat()`/bounded reads to reject over-limit inputs before allocation. Track cumulative bytes across base and battle parts, and reject animation counts that cannot fit the one-byte output field as early as possible. If full assembly must remain in memory, ensure the aggregate cap accounts for temporary copy overhead.

---

## 4. Areas checked with no confirmed defect

These are negative audit results, not a claim that every possible input has been exhaustively tested.

### MonoBehaviour and UI text extraction

The reviewed extractors have explicit caps for atlas sprites, subtitle rows/text, ConstText rows/text, UI text rows/text, hierarchy depth, LipSyncOthers rows/text, and bundle-wide UI text records/bytes (`src/monobehaviour_extractors.py:50-64`, plus the corresponding pure extraction functions). Subtitle text clipping is surfaced through `clipped_text_count`, `truncated`, and `status="partial"` (`1212-1276`). ConstText skips overlong text and records `max_text_length` truncation (`934-1036`). UI hierarchy cycles/depth truncation and UI record/byte budgets are carried into output metadata (`2194-2365`). I did not find a silent truncation or duplicate-output identity collision that met the requested evidence threshold.

### Parser Lab

`parser_lab.py` uses a separate dispatch table for `.unity3d`/`.asset`, `.cdb`, and `.sig` (`44-49`, `1469-1518`). The observed G-07 issue is in the shared `AssetBundle` path, not the Parser Lab extension dispatch itself.

### BundleContentIndex v6 and AssetInventory v8

The v8 migration path runs schema creation, table rebuilds, index creation, and `PRAGMA user_version=8` in one transaction (`src/asset_inventory.py:167-187,252-469`). Tests include v1/v3/v5 migration coverage and rollback-on-copy-failure cases (`tests/test_asset_inventory.py:369-385,506-668,726-827,1206-1230`). The supplied test suite's migration tests passed in this environment. I found no verified schema-v8 migration/data-loss defect.

BundleContentIndex format v6 includes manifest MD5/local SHA-256/TypeTree fingerprint dimensions in its key and validates stored entries against the selected identity (`src/bundle_content_index.py:348-382,416-463,475-524`). The defect here is the upstream TypeTree fingerprint cache returning a stale value, not an independently demonstrated v6 index-key omission.

### Formula-hardened exports

`spreadsheet_safe_cell()` prefixes strings whose first meaningful characters are spreadsheet formula operators/control prefixes, including full-width operator variants (`src/translation_export.py:219-234`). The translation table applies it to all non-JSON fields (`251-289`), and the streaming Unity text CSV/TSV writer applies the same helper to every exported cell except `context_json` (`src/unity_text_export.py:383-411`). `context_json` is compact JSON serialization, so it begins as JSON syntax rather than a raw formula string. I did not reproduce a formula-injection bypass in the reviewed paths.

### Derivative output path safety, collision registry, and provenance

`resolve_output_path()` rejects absolute paths, `..`, invalid Windows components, and resolved destinations outside the output root (`src/path_safety.py:65-94`). The derivative registry runs `_prepare_claim_parts()` through that resolver and resolves collisions using deterministic source-identity SHA suffixes (`src/derivative_layout.py:306-374`); batch claims are serialized and atomically persisted (`451-520`). I found no verified output traversal or collision overwrite in the reviewed paths. Inventory integrity code streams local files while computing MD5/SHA-256 (`src/asset_inventory.py:87-145`); no independent SHA-256 verification bypass was established.

### Master DB translation adapter

The supplied derived Master DB contained the expected queried tables and columns, and the query builder in `master_db_translation.py` conditionally selects available fields from the actual schema. No concrete schema/query mismatch or translation-row data-loss issue was reproduced.

---

## 5. Recommended fix order

1. **S3-01 (G-07):** enforce a shared denylist/magic gate immediately before every `UnityPy.load()` in `AssetBundle`; classify all `.cdb`/`.sig` manifest inputs outside `AssetBundle`.
2. **S3-02 (JSON recursion):** make TextAsset JSON parsing depth/size bounded before materialization and ensure `RecursionError` results in a partial/fallback record, not a bundle-wide abort.
3. **S3-03 (Story parser):** enforce argument-count caps in the byte loop and avoid retaining all arguments when `collect_commands=False`.
4. **S3-05 (CYSP symlinks):** apply resolved-root containment to every base-part file and extend the current symlink regression test.
5. **S3-06 (CYSP size):** enforce per-file and total assembly byte budgets before allocating/copying.
6. **S3-04 (TypeTree cache):** make content digests part of cache-hit validation so the provider's declared fingerprint always matches current bytes.

After these changes, add regression tests for each exact reproducer and run the full UnityPy-enabled CI matrix; the current local test runtime could not execute four UnityPy-dependent test cases because the package is absent.

---

## 6. Scope limitations

- The audit was performed against the exact v1.0.142 source snapshot identified above. The ZIP itself did not include `.git`, so commit/source identity was established by fetching the GitHub target and matching all in-scope file blobs.
- UnityPy was unavailable in the runtime. Direct UnityPy integration tests that require the real library could not execute; mocked UnityPy integration and the non-Unity helper tests were used where possible.
- This was a focused Segment 3 audit, not a whole-repository security review, fuzz campaign, or full-game asset compatibility run.
- The supplied Master DB/glossary were cross-checked for adapter/schema alignment only; no translation correctness or glossary editorial review was performed.