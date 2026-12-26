# Kyouka Implementation Plan — Hardening PR 2: Unity/G-07, Parser, CYSP & CDB Safety (`v1.0.146`)

- **Date:** 2026-12-26
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer) & Chores Agent
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `cf4348af7ad53574865873db82ceeb6b62458919` (`v1.0.145`, post Hardening PR 1 `#200`)
- **Audit References (All in `ImaterialC/A`):**
  - Adjudication & Remediation Plan: `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-26-dual-ai-audit-adjudication-v1-0-142.md` (`20df6759`)
  - Segment 1 GPT Reproducers (A-06, A-07): `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-25-audit-seg1-cdb-masterdb-gpt.md` (`1277d7ed`)
  - Segment 3 GPT Reproducers (A-01, A-02, A-11, A-12): `Kyouka-Asset-Explorer-Beta/Reviews/2026-12-25-audit-seg3-unity-extractors-gpt.md` (`01bb7036`)
- **Target Version:** `1.0.146` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)
- **Status:** **Ready for Smart Agent critique & one-pass execution** — every finding, reproducer, and compatibility constraint below is verified against the dual-AI audit reports and live source contracts. Smart Agent is invited to inspect live files and refine or push back on any seam where live code suggests a cleaner approach.

---

## 1. Objective & Strict Scope Boundary

Resolve **Hardening PR 2** (`v1.0.146`) covering all 8 adjudicated Unity/G-07/Parser/CYSP/CDB safety findings (**A-01, A-02, A-06, A-07, A-08, A-11, A-12, A-13**) plus 2 zero-risk co-located **A-23** nits in the exact same files:
- **A-01 (P1 High, Dual-confirmed):** Enforce G-07 non-Unity isolation at the shared `AssetBundle` `UnityPy.load()` boundary (`src/asset_bundle.py`) and route all `*.cdb` / `*.sig` / `*.cdb.sig` manifest rows away from `AssetBundle` (`src/manifests/manifest.py`).
- **A-02 (P1 High, Reproduced):** Guard JSON TextAsset parsing against `RecursionError` (and excessive nesting depth before `json.loads()` materializes the tree) in `src/unity_text.py`, `src/asset_bundle.py`, and `src/unity_text_export.py`.
- **A-06 (P2 Med, Reproduced):** Replace direct `shutil.copy2(self.db_path, self.backup_path)` in `src/db_updater.py` with exclusive `mkstemp` staging + `fsync` + atomic `os.replace()` so `.bak` writes cannot clobber planted symlinks or hardlinks.
- **A-07 (P2 Med, Dual-confirmed):** Bind `cdb_master_adapter.py` source identity to the exact SHA-256 read by `inspect_cdb_v3()` (`cdb_report["input"]["sha256"] == input_sha256_before`), and bind `validate_obfuscated_sqlite()` in `src/coneshell_v3.py` to `_hash_staged_file()` via link-safe open (`O_NOFOLLOW` + `samestat` + stat-identity check).
- **A-08 (P2 Med) + A-23 (`LIKE` escape):** Preserve SQLite §3.1 affinity by mapping typeless SQLite columns to `BLOB` instead of `TEXT` (`src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`), and escape `_` in `LIKE 'v1!_%' ESCAPE '!'` (`src/cdb_anchor_map.py`).
- **A-11 (P2 Med, Dual-confirmed):** Verify content SHA-256 digests on `TypeTree` provider cache hits (`src/typetree_provider.py`) so same-size/same-mtime in-place swaps never return stale definitions or stale `typetree_fingerprint` values.
- **A-12 (P2 Med, Reproduced):**
  - **(a) Story parser (`src/story_deserializer.py`):** Enforce per-command and total argument-count caps inside the binary parsing loop and avoid retaining unbounded `decoded_args` when `collect_commands=False` / `max_fields` is hit.
  - **(b, c) CYSP assembler (`src/cysp2skel.py`):** Route all 7 base-part files inside `_get_base()` through `_resolve_cysp_input_path()` (blocking symlink escapes), enforce per-file and aggregate byte ceilings before reading/allocating, and fail early on invalid animation counts (`> 255`).
- **A-13 (P2 Med) + A-23 (`usedforsecurity=False`):**
  - **(a) `src/asset_inventory.py`:** Include `object_index` in `iter_japanese_text_entries()` record identity so distinct CABs sharing a `path_id` within one bundle cannot collide on `entry_id`; add `usedforsecurity=False` to `hashlib.md5()`.
  - **(b) `src/monobehaviour_extractors.py`:** Scope `UIAtlas` `m_FileID == 0` PPtr resolution to the object's own SerializedFile instead of falling back to cross-SerializedFile `("", path_id)`.

### Files Strictly In Scope
1. `src/asset_bundle.py` (A-01, A-02)
2. `src/manifests/manifest.py` (A-01)
3. `src/unity_text.py` (A-02)
4. `src/unity_text_export.py` (A-02 — reuse shared safe JSON helper if `json.loads` is called directly)
5. `src/db_updater.py` (A-06)
6. `src/cdb_master_adapter.py` (A-07, A-08)
7. `src/coneshell_v3.py` (A-07)
8. `src/cdb_anchor_map.py` (A-08, A-23 `LIKE` escape)
9. `src/typetree_provider.py` (A-11)
10. `src/story_deserializer.py` (A-12a)
11. `src/cysp2skel.py` (A-12b, A-12c)
12. `src/asset_inventory.py` (A-13a, A-23 `usedforsecurity=False`)
13. `src/monobehaviour_extractors.py` (A-13b)
14. Lean focused regressions reusing existing fixtures in:
    - `tests/test_bundle_content_filter.py` or `tests/test_unity_text_export.py` (A-01, A-02)
    - `tests/test_db_updater.py` (A-06)
    - `tests/test_cdb_master_adapter.py` & `tests/test_coneshell_v3.py` (A-07, A-08)
    - `tests/test_typetree_provider.py` (A-11)
    - `tests/test_story_deserializer.py` & `tests/test_cysp2skel.py` (A-12)
    - `tests/test_asset_inventory.py` & `tests/test_monobehaviour_extractors.py` (A-13)

### Files Strictly Out of Scope
- `src/gui.py`, `src/ui/*`, `src/cdn_explorer_tree.py`, `src/intent_resolver.py`, `src/metadata_catalog.py`, `src/cli.py`, `pae_gui.py`. (Those belong to Hardening PR 3.)
- Do NOT modify `src/cdb_wave1_data.py`, `src/cdb_wave2_data.py`, `src/cdb_adapter_anchors.py`, or any CDB writer/repacker scope.

---

## 2. Source-Verified Design Details

### 2.1 A-01 — Shared G-07 Pre-`UnityPy.load()` Guard & Manifest Dispatch (`src/asset_bundle.py`, `src/manifests/manifest.py`)

1. **`src/asset_bundle.py`:**
   - Add one shared validator helper `_validate_unity_bundle_input(path: Path, raw_path: str = "") -> None`:
     - Check case-folded filename/suffix on BOTH `path.name` and `PurePosixPath(raw_path.replace("\\", "/")).name` (if provided): reject `.cdb`, `.sig`, `.cdb.sig`, `.db`, `.sqlite`, `.sqlite3`, `.db3` regardless of basename.
     - Note: Do **NOT** require `.unity3d` / `.asset` strictly via an allowlist if legitimate extensionless CDN bundles or temp test files exist — use the explicit non-Unity denylist PLUS magic-byte sniffing!
     - If `path.is_file()` (real file on disk), read up to 16 leading bytes and reject known non-Unity magic headers:
       - `SQLITE_MAGIC` (`b"SQLite format 3\x00"`)
       - Coneshell little-endian 4-byte magics: `0x02007ADA` (V2), `0x03007ADA` (V3), `0x04007ADA` (V4), and `0xB86F4E76` (retail `0004.cdb`).
     - Raise `ValueError(f"Refusing to load non-Unity file with UnityPy ({reason}): {path.name}")`.
   - Call `_validate_unity_bundle_input(self.path, getattr(self, "raw_path", ""))` immediately BEFORE **every** `UnityPy.load(...)` call in `AssetBundle` (`_read()`, `inspect_bundle_details()`, `extract_matching()`), and in `AssetBundle.from_local()` reject forbidden `.cdb`/`.sig`/`.cdb.sig`/SQLite extensions right at construction if appropriate (check existing tests in `tests/test_bundle_content_filter.py` / `tests/test_wave1_skel_and_flatten.py` so mocked `FakeUnityEnvironment` tests with fake `.unity3d` bytes like `b"fake-bundle"` keep passing seamlessly!).
2. **`src/manifests/manifest.py`:**
   - Currently `_CDB_RAW_TARGET = re.compile(r"^masterdata_master_.*\.cdb(?:\.sig)?$", re.IGNORECASE)` only catches `masterdata_master_*`, letting any other `*.cdb`, `*.cdb.sig`, or `*.sig` row fall through to `AssetBundle(...)`!
   - Broaden detection to catch ALL `*.cdb`, `*.cdb.sig`, and `*.sig` basenames (e.g., `_NON_UNITY_CDB_OR_SIG_TARGET = re.compile(r"\.(?:cdb(?:\.sig)?|sig)$", re.IGNORECASE)`):
     - Route matching rows to `CdbFile(...)` inside the existing `try ... except ValueError` (logging a warning and skipping if malformed, never falling through to `AssetBundle`).
     - Confirm `tests/test_cdb_acquisition.py` and `tests/test_manifest_integrity.py` stay 100% green.

---

### 2.2 A-02 — Bounded JSON TextAsset Parsing (`src/unity_text.py`, `src/asset_bundle.py`, `src/unity_text_export.py`)

Current verified defect (`01bb7036` S3-02):
- `extract_text_asset_fields_detailed()` calls `json.loads(decoded)` catching only `(json.JSONDecodeError, UnicodeError, ValueError)`.
- A 20 KB payload of 10,000 nested `[` raises `RecursionError`, which escapes both `extract_text_asset_fields_detailed()` and `asset_bundle.py` (which also has a separate `json.loads()` check!) and aborts the entire bundle inspection.

Required fix:
1. In `src/unity_text.py`, add a lightweight, linear-time safe JSON parser helper `safe_parse_json_text(decoded: str, *, max_depth: int) -> tuple[Any | None, str]`:
   - Returns `(parsed_obj, failure_reason)` where `failure_reason` is `""` on success, `"json_depth_limit"` when nesting exceeds `depth_cap` (e.g., `max(max_depth + 4, 64)` or `max_depth` — note: check whether a JSON object nested to `max_depth + 1` should still parse via `json.loads` and let the walker report `truncated=True, truncation_reasons=("max_depth",)` cleanly for small depths like `max_depth=4` in unit tests! Using `parse_depth_cap = max(64, max_depth + 8)` keeps all normal unit tests expecting `max_depth` walker truncation identical while stopping deep 1,000+ bracket payloads long before CPython's ~1,000 recursion limit!).
   - Scan `decoded` in a single flat loop (respecting `"..."` string literals and `\"` escapes) tracking bracket/brace nesting depth; if depth exceeds `parse_depth_cap`, return `(None, "json_depth_limit")` without ever calling `json.loads()`.
   - Wrap `json.loads(decoded)` in `except (json.JSONDecodeError, UnicodeError, ValueError): return None, "malformed_json"` AND `except (RecursionError, MemoryError): return None, "json_depth_limit"`.
2. In `extract_text_asset_fields_detailed()`:
   - Use `safe_parse_json_text(decoded, max_depth=bounds.max_depth)`.
   - If `failure_reason == "json_depth_limit"`: fall back to bounded raw-text extraction (`{"m_Script": decoded}`) AND set `truncated=True` with `"json_depth_limit"` included in `truncation_reasons` so callers know JSON flattening was skipped due to excessive nesting!
3. In `src/asset_bundle.py` AND `src/unity_text_export.py`:
   - Replace the duplicate bare `json.loads(decoded_payload)` check with `safe_parse_json_text(...)`, setting `content_parse_status = "partial"` (and bounded warning note) on either `"malformed_json"` or `"json_depth_limit"` — never letting `RecursionError` escape bundle inspection or corpus export!

---

### 2.3 A-06 — Link-Safe Atomic `.bak` Staging (`src/db_updater.py`)

Current verified defect (`1277d7ed` F-01):
- Both `_install_official_cdb_from_local_with_outcome_locked` (official CDB path) and `_download_and_install_locked` (third-party/custom path) call `shutil.copy2(self.db_path, self.backup_path)` directly on fixed `self.backup_path`, following a planted symlink or overwriting a hardlink victim's inode.

Required fix:
- Add a focused internal helper `_write_atomic_backup(source: Path, backup_path: Path) -> None` in `src/db_updater.py`:
  - Reject if `backup_path` is an existing directory.
  - Create an exclusive same-directory staging file via `_create_unique_staging_path(backup_path, suffix=".bak.tmp")` (already backed by `tempfile.mkstemp`).
  - Open `source` read-only and copy bytes in 1 MiB chunks into the staging file, `flush()` + `os.fsync(dst.fileno())`, close, then atomically `os.replace(staged, backup_path)` (which atomically replaces a planted symlink entry without touching its target AND detaches any existing hardlink without touching the victim inode!).
  - Unlink `staged` (`missing_ok=True`) in `finally`.
- Use `_write_atomic_backup(self.db_path, self.backup_path)` at BOTH backup call sites in `src/db_updater.py`.

---

### 2.4 A-07 — CDB Source & Staged-SQLite Identity Binding (`src/cdb_master_adapter.py`, `src/coneshell_v3.py`)

1. **`src/cdb_master_adapter.py` (GPT S1 F-02):**
   - Right after `cdb_report = inspect_cdb_v3(...)`:
     - Extract `reader_input_sha256 = str((cdb_report.get("input") or {}).get("sha256") or "").strip().casefold()`.
     - Require `reader_input_sha256 == input_sha256_before`; if not equal, raise `CdbMasterAdapterError("CDB source file changed between initial hash and V3 reader open.", stage="input_immutability")` BEFORE any anchor resolution, table projection, or promotion!
     - Keep the final post-build `input_sha256_after == input_sha256_before` check as well.
   - *(Note: check `tests/test_cdb_master_adapter.py` before deciding whether to also forward `expected_sha256=expected_sha256 or input_sha256_before` into `inspect_cdb_v3`; forwarding it rejects the swapped file even earlier at `manifest_integrity`, provided no test expects `manifest_integrity == "skipped"`.)*
2. **`src/coneshell_v3.py` (Qwen S1 F2):**
   - In `validate_obfuscated_sqlite(path: Path, limits: ReadLimits)`:
     - Call `_reject_link_components(path)`.
     - Inspect `before_stat = path.lstat()`, rejecting symlinks/reparse points and non-regular files (`_is_reparse_or_symlink(path) or not stat.S_ISREG(before_stat.st_mode)`).
     - Open the magic-prefix check using `os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)` and verify `os.path.samestat(before_stat, os.fstat(fd))`.
     - After closing the read-only SQLite connection, verify `after_stat = path.lstat()` still satisfies `os.path.samestat(before_stat, after_stat)` and `(before_stat.st_size, before_stat.st_mtime_ns, before_stat.st_ctime_ns) == (after_stat.st_size, after_stat.st_mtime_ns, after_stat.st_ctime_ns)`.
   - In `inspect_cdb_v3()`:
     - Capture `written_stat = staged_output.lstat()` immediately after `fsync()` of the staged SQLite file.
     - After `validate_obfuscated_sqlite()` and `_hash_staged_file()`, verify `staged_stat` still matches `written_stat` via `os.path.samestat` + `(st_size, st_mtime_ns, st_ctime_ns)` before `_atomic_promote(...)`.

---

### 2.5 A-08 & Co-located A-23 — Typeless SQLite `BLOB` Affinity & Escaped `LIKE` (`src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`)

1. **`src/cdb_anchor_map.py`:**
   - In `_load_v1_schemas()`:
     - Escape the underscore wildcard in `sqlite_master` table query: `WHERE type = 'table' AND name LIKE 'v1!_%' ESCAPE '!'` (co-located A-23).
     - Change typeless column fallback from `str(r[2] or "TEXT").upper() or "TEXT"` to `str(r[2] or "").strip().upper() or "BLOB"` (SQLite §3.1: empty declared type has `BLOB`/`NONE` affinity, never `TEXT`, so integer/real values stored in typeless columns are never silently coerced to text).
2. **`src/cdb_master_adapter.py`:**
   - In `_copy_resolved_tables_to_derived()` (or DDL helper): change fallback `col_types.get(col) or 'TEXT'` to `col_types.get(col) or 'BLOB'`.
   - Note: Real game columns already carry explicit `INTEGER`/`REAL`/`TEXT` declared types, so existing 380 tables remain unaffected while typeless columns obey SQLite affinity rules cleanly.

---

### 2.6 A-11 — Content-Digest Verified TypeTree Cache Hits (`src/typetree_provider.py`)

Current verified defect (`01bb7036` S3-04):
- `load_typetree_provider()` keys its in-memory cache purely on `_stat_stamps_for_paths()` (`path, dev, ino, size, mtime_ns`). Replacing a JSON/DLL provider file in place with same-length bytes and restored `mtime_ns` returns stale TypeTree definitions and a stale `typetree_fingerprint`.

Required fix:
- Compute lightweight streaming SHA-256 content digests for the discovered provider files (or store `(path, sha256)` tuples alongside the cached provider) and verify the live file digests on **every** cache lookup BEFORE returning the cached provider!
- If any file's digest differs from the cached entry's recorded digests (even if `dev/ino/size/mtime_ns` are identical), invalidate that cache hit, re-parse the provider, recompute `typetree_fingerprint` from the live bytes, and update the cache.
- Keep `stat` stamps if useful for quick miss detection, but NEVER return a cached provider without verifying content digests match.

---

### 2.7 A-12 — Story Parser Argument Caps & CYSP Base Containment + Byte Caps

1. **A-12a — `src/story_deserializer.py`:**
   - Add explicit optional bounds to `extract_story_command_texts()` (with generous backward-compatible defaults far above any legitimate PriConne story command):
     - `max_arguments_per_command: int | None = 1_024`
     - `max_total_arguments: int | None = 2_000_000`
   - Enforce both inside the binary `while fs + 4 <= total_len:` argument loop BEFORE copying/decoding bytes:
     - When exceeded, record `truncation_reasons.add("max_arguments")`, set `total_commands_exact = False`, and stop parsing promptly.
   - **Streaming when `collect_commands=False`:**
     - Instead of retaining every decoded argument in `decoded_args` and checking `field_limit` only after the command's argument loop finishes, evaluate `contains_japanese_text` / `include_non_japanese`, `max_text_length`, and `field_limit` **as each argument is decoded** when `collect_commands=False`!
     - As soon as `field_limit` is reached (when another matching field would exceed `field_limit`), record `truncation_reasons.add("max_fields")`, set `total_commands_exact = False`, stop decoding further arguments/commands immediately, and return cleanly (keeping exact semantics for `exact == limit` -> `truncated=False`, `limit + 1` -> `truncated=True`, and preserving `total_commands` / `commands` consistency when `collect_commands=True`!).
     - Double-check all tests in `tests/test_story_deserializer.py` and `tests/test_unity_text_export.py` (especially `test_story_deserializer_mid_command_max_fields_unknown_cap_and_arg_size_skip` and exact-limit tests!).

2. **A-12b & A-12c — `src/cysp2skel.py`:**
   - **Constants:** Define documented limits `MAX_CYSP_FILE_BYTES = 32 * 1024 * 1024` (32 MiB) and `MAX_CYSP_TOTAL_BYTES = 64 * 1024 * 1024` (64 MiB) (allow optional constructor overrides if helpful for lean unit testing, defaulting to those constants!).
   - **Containment on all 7 base files (`_get_base`):**
     - Resolve EVERY base-part file (`_CHARA_BASE.cysp`, `_DEAR.cysp`, `_NO_WEAPON.cysp`, `_POSING.cysp`, `_RACE.cysp`, `_RUN_JUMP.cysp`, `_SMILE.cysp`) through `self._resolve_cysp_input_path(str_id, suffix, field_name=...)` before checking `.exists()` or opening it!
     - Inside `_resolve_cysp_input_path()`, also reject symlinks/reparse points that resolve outside `self._cysp_dir.resolve()` (already checks `candidate.relative_to(root)`, and verify non-regular files are rejected before reading).
     - Note: check `tests/test_cysp2skel.py` to see what `str_id` values are passed to `_get_base()` (e.g., `"000000"`, `base_unit_id` — all ASCII decimal!).
   - **Per-file and aggregate byte caps + early animation-count check:**
     - Add a bounded reader helper `_read_bounded_cysp_bytes(path: Path, *, max_file_bytes: int, remaining_total_bytes: int) -> bytes` that checks `lstat()`/`stat().st_size` AND reads at most `min(max_file_bytes, remaining_total_bytes) + 1` bytes, raising a clear `ValueError` BEFORE allocating unbounded buffers if either cap is exceeded.
     - Track cumulative assembled bytes across base + battle files in `_get_base()` and `get_skeleton_buffer()`, and check `animation_count > 255` immediately after reading the 12-byte header/table before copying the trailing payload!

---

### 2.8 A-13 & Co-located A-23 — Multi-CAB Provenance Isolation (`src/asset_inventory.py`, `src/monobehaviour_extractors.py`)

1. **A-13a + A-23 (`src/asset_inventory.py`):**
   - Add `usedforsecurity=False` to `hashlib.md5()` in `_local_file_integrity()`.
   - In `iter_japanese_text_entries()`:
     - Select `o.object_index` in the SQL query alongside `o.path_id`.
     - Include `object_index` in `record_key` (e.g., `f"{raw_path}#{values['object_index']}:{values['path_id']}"` OR include `object_index` in `context` + `record_key` — **check `tests/test_asset_inventory.py` first** to see if any existing test asserts an exact `record_key` string! If a test pins exact `record_key` format, keep `record_key` unambiguous or include `object_index` cleanly and update only if needed; ensure two objects in one bundle with different `object_index` and identical `path_id` + `field_path` produce **distinct `entry_id` values**!).
2. **A-13b (`src/monobehaviour_extractors.py`):**
   - Inspect live `UIAtlas` `raw_objects` lookup around `("", path_id)` fallback (and `_resolve_material_texture` / `_read_linked_gameobject_meta` if applicable).
   - When `m_FileID == 0` (same-SerializedFile Unity PPtr), resolve strictly against `(sf_name, target_pid)` when `sf_name` is non-empty; ONLY fall back to `("", target_pid)` when `sf_name == ""` (or when `len(distinct_sf_names) <= 1` in synthetic single-file fixtures without `assets_file.name` — verify `tests/test_monobehaviour_extractors.py`!). A multi-CAB bundle (`CAB-A`, `CAB-B`) must NEVER resolve a dangling `CAB-A` `m_FileID == 0` PPtr to an object in `CAB-B`!

---

## 3. Lean Verification & Test Plan

Add concise, zero-JP, zero-network regressions reusing existing fixtures in the owning test files:
1. **A-01:** `AssetBundle.from_local()` / `_read()` / `inspect_bundle_details()` / `extract_matching()` reject `.cdb`, `.sig`, `.cdb.sig`, and SQLite/Coneshell-magic disguised `.unity3d` BEFORE calling `UnityPy.load()`; `Manifest` routes non-`masterdata_master_*` `*.cdb` / `*.sig` rows to `CdbFile` (not `AssetBundle`).
2. **A-02:** Deeply nested 20 KB JSON (`"[" * 10000 + "0" + "]" * 10000`) in `extract_text_asset_fields_detailed()` and `AssetBundle.inspect_bundle_details()` does NOT raise `RecursionError`, marks `truncated=True` / `content_parse_status="partial"`, and completes inspection of sibling objects cleanly.
3. **A-06:** Symlink and hardlink planted at `master.db.bak` / `master_cdb_derived.db.bak` pointing to `victim.txt` (`"KEEP-ME"`) across both custom and official CDB update paths leave `victim.txt` byte-identical (`"KEEP-ME"`).
4. **A-07:** Replace-and-restore CDB source test (alternate 1-byte-modified RSA signature swapped during `inspect_cdb_v3` then restored before final hash) fails closed at `input_immutability` before table projection; staged SQLite swap between write/validation/hash in `coneshell_v3` fails closed at `output_integrity`.
5. **A-08 + A-23:** Typeless column (`CREATE TABLE v1_... (id INTEGER PRIMARY KEY, val)`) derives with `BLOB` affinity (preserving integer `42` as `int`, not `'42'`), and non-`v1_` table named `v1X_foo` is NOT matched by `_load_v1_schemas()`.
6. **A-11:** Same-size, same-`mtime_ns` in-place rewrite (`"old"` -> `"new"` + `os.utime`) invalidates `load_typetree_provider()` cache, returning updated definitions and a new `typetree_fingerprint`.
7. **A-12:** (a) Story payload with 1 command + 5,000 short args and `max_arguments_per_command=64` (or `max_fields=1, collect_commands=False`) truncates early with `max_arguments` / `max_fields` without decoding the rest; (b) symlinked `000000_DEAR.cysp` pointing outside CYSP root is rejected by `_get_base()` / `get_default_base()`; (c) oversized CYSP file exceeding `MAX_CYSP_FILE_BYTES` / `MAX_CYSP_TOTAL_BYTES` is rejected before reading full payload.
8. **A-13:** (a) Two `AssetInventory` objects in one bundle with identical `path_id` and `field_path` (different `object_index`) emit distinct `entry_id` values in `iter_japanese_text_entries()`; (b) multi-CAB `UIAtlas` with dangling `m_FileID == 0` PPtr in `CAB-A` does NOT resolve to a `Material`/`Texture2D` with the same `path_id` in `CAB-B`.

---

## 4. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create a clean worktree/branch `fix/hardening-pr2-unity-parser-cysp-cdb-safety` from `cf4348af7ad53574865873db82ceeb6b62458919` (`v1.0.145`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched).
  - Critically review this plan against live source, implement Sections 2–3 cleanly in one pass, run `py -3.12 -m py_compile` + targeted `unittest` on the modified test modules only (do NOT run full discovery, Ruff, version/doc bumps, commit, or push — leave those to Chores Agent).
  - Publish implementation handoff report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-26-hardening-pr2-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run all focused suites (`test_bundle_content_filter`, `test_unity_text_export`, `test_db_updater`, `test_cdb_master_adapter`, `test_coneshell_v3`, `test_cdb_anchor_map`, `test_typetree_provider`, `test_story_deserializer`, `test_cysp2skel`, `test_asset_inventory`, `test_monobehaviour_extractors`, `test_cdb_acquisition`, `test_manifest_integrity`), Ruff, zero-JP scan, `compileall`, import gates, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Sync version to `1.0.146` (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/UNITY_PIPELINE.md`, `docs/ledger/MASTER_DB.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + hosted Windows/Ubuntu CI, squash-merge `v1.0.146`, and immediately proceed to Hardening PR 3 (`v1.0.147`).
