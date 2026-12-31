# [Gemini 4 Neon] Kyouka Coneshell V3 Reader — Phase A Engineering Design (Revised)

**Model / Author:** Gemini 4 Neon (Engineering Executor)  
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`main` @ `20359c6f6011480fbd0b380a764c10cd72c5f7b5`, application `1.0.45`)  
**Supersedes:** `2neon.txt` (initial Phase A draft)  
**Audit Date:** 2026-12-03  
**Scope Status:** Phase A Design Revision ONLY — zero Kyouka source files edited, zero implementation branches created, zero CDB reader/writer code implemented. Blocked on Phase B gate and explicit GPT-6 authorization.

---

## Summary of Corrections Applied Against `2Qwen.txt` and Red-Team Audit

This revision aligns the Phase A design with pinned `LukeFZ/LibConeshell` (`d73320b1183b6e6b7c5535734f0498bbcc7dc0e1`), `2Qwen.txt`, and `Coneshell_V3_Independent_RedTeam_Validation.md`:

- **AES key independence:** V3 AES-key derivation and AES-GCM decryption do **not** require tally material; the 16-byte AES-128-GCM key is derived exclusively from four big-endian `u64` constants embedded in the raw 316-byte CDB header.
- **Tally/certificate isolation:** Only the 472-byte certificate (`tally[0x000:0x1D8]` from a 524-byte tally) is consumed by the separate RSA public-key derivation and verification stages. The trailing 32-byte X25519 key and 20-byte version key belong to the separate message protocol and are never used by the VFS reader.
- **Distinct pipeline stages:** `v3_preprocessing`, `certificate_key_derivation`, `rsa_signature_verify`, and `aes_gcm_decrypt` remain strictly separate stages with independent statuses.
- **Prehashed 20-byte RSA input:** The embedded RSA signature verifies the exact 20-byte value `gcm_tag (16 B) || LE32(ciphertext_length - 4)` as an already-computed SHA-1 hash (`utils.Prehashed(hashes.SHA1())` + `padding.PKCS1v15()`), matching `.NET RSA.VerifyHash` without hashing a second time.
- **Source-cited header vs. decrypted payload split:** Removed speculative raw-header fields (`flags`, `compressed`, `has_embedded_signature`, `payload_offset`) and moved the decrypted 4-byte `decompressed_length_prefix` into a separate post-decryption `CdbPayloadInfo` structure.
- **Fail-closed hash & signature acceptance gates:** Expected input hashes (`--expected-size`, `--expected-md5`, `--expected-sha256`) and expected output hash (`--expected-output-sha256`) are hard acceptance gates rather than report-only booleans; an invalid RSA signature can never produce `outcome = "complete"` or write an output file.
- **SQLite inventory separation:** Separates `v1_*` obfuscated tables, named game tables (accounting for the 6 named exports confirmed in the `10071800` SQL tree), and SQLite internal tables (`sqlite_stat1`).

---

## 1. Module Boundaries & Public API

### Architectural Separation
- **`src/coneshell_v3.py` (new, read-only):** Owns Coneshell V3 VFS binary parsing, V3 header preprocessing, 472-byte certificate public-key derivation, prehashed RSA-2048 verification, AES-128-GCM authenticated decryption, bounded LZ4 block decompression, obfuscated SQLite validation/inventory, and atomic output promotion.
- **Strict isolation from Unity & legacy DB layers:**
  - Zero imports of `UnityPy`, `src/asset_bundle.py`, `src/unity_text.py`, `src/gui.py`, `src/dataminer.py`, or `src/downloader.py`.
  - Does not call `src/db_updater.py::DatabaseUpdater.validate_database_file()`, which requires deobfuscated tables (`unit_data`, `unit_enemy_data`) absent from raw obfuscated `0003.cdb` output.
  - Zero CDB writer, SQLite-to-CDB repacker, publisher-signature generator, `0004.cdb` parser, detached `.sig` interpreter, or proprietary `coneshell.dll` bindings.
  - Zero `cc004/PCRCalculator` code copied (MZQ Noncommercial and Source-Sharing License 1.0); preserves full MIT copyright and license notice for `LukeFZ/LibConeshell` (`d73320b1183b6e6b7c5535734f0498bbcc7dc0e1`).
- **`src/parser_lab.py` (existing orchestrator):** Routes `.unity3d`/`.asset` exclusively to `_inspect_unity_bundle()` (unchanged), `.cdb` exclusively to `_inspect_cdb_sample()` (lazy-importing `src/coneshell_v3.py`, never invoking `_get_unitypy()`), and `.sig` exclusively to `format_candidate = "signature_companion"` with `outcome = "unsupported"`.

### Public API (`src/coneshell_v3.py`)

| Symbol | Contract |
| :--- | :--- |
| `CONESHELL_V3_VFS_MAGIC = 0x03007ADA` (`b"\xda\x7a\x00\x03"`) | Only VFS magic accepted by the V3 reader; `0x02007ADA` (V2) and `76 4E 6F B8` (`0004.cdb`) remain rejected/unsupported. |
| `CONESHELL_V3_RAW_HEADER_SIZE = 316` | Exact fixed raw V3 header length (`4 + 4 + 16 + 16 + 4 + 16 + 256` bytes). |
| `CONESHELL_V3_CERT_SIZE = 472`, `CONESHELL_V3_TALLY_SIZE = 524` | Exact lengths accepted for external certificate vs. full tally inputs; no other length is accepted. |
| `CdbSignatureStatus` | `Literal["verified", "invalid", "skipped_by_config", "missing_certificate", "invalid_certificate", "not_reached"]` |
| `CdbAuthStatus` | `Literal["authenticated", "failed", "not_reached"]` |
| `CdbProvenance` (frozen dataclass) | `platform` (`"windows" \| "ios" \| "android" \| "unknown"`), `truth_version`, `manifest_path`, `expected_size`, `expected_md5`, `expected_sha256`, `pool_token`, `actual_size`, `actual_md5`, `actual_sha256`. |
| `CdbReadOptions` (frozen dataclass) | `verify_signature: bool = True`, `certificate_bytes: bytes \| None = None`, `expected_output_sha256: str = ""`, `max_input_bytes: int = 128 * 1024 * 1024`, `max_output_bytes: int = 512 * 1024 * 1024`, `max_compression_ratio: float = 32.0`, `max_tables_sampled: int = 50`. |
| `CdbV3HeaderInfo` (frozen dataclass) | Source-cited raw 316-byte V3 header metadata only (Section 2). |
| `CdbPreprocessInfo` (frozen dataclass) | Post-preprocessing metadata (`normalized_header_size = 312`, `derived_key_sha256`, `gcm_aad_hex`, `gcm_nonce_hex`, `gcm_tag_hex`, `ciphertext_length`). Raw AES key bytes are excluded from default JSON reports. |
| `CdbPayloadInfo` (frozen dataclass) | Post-AES-GCM decrypted payload & decompression metadata (Section 2). |
| `CdbRsaVerificationInfo` (frozen dataclass) | `status: CdbSignatureStatus`, `prehash_hex` (20-byte `gcm_tag \|\| LE32(ct_len - 4)`), `key_size_bits`, `pubkey_der_sha256`. |
| `CdbSqliteSummary` (frozen dataclass) | `header_valid`, `quick_check_ok`, `quick_check_result`, `page_size`, `page_count`, `freelist_count`, `user_version`, `application_id`, `table_count`, `obfuscated_v1_table_count`, `named_game_table_count`, `named_game_tables`, `sqlite_internal_tables`, `sample_tables`. |
| `CdbReadResult` (dataclass) | `provenance`, `header`, `preprocess`, `rsa_info`, `payload`, `signature_status`, `aes_gcm_status`, `output_path`, `output_size`, `output_sha256`, `sqlite_summary`, `dependency_versions`, `stages`, `outcome`, `first_failed_stage`, `first_blocked_stage`. |
| `load_vfs_certificate_bytes(*, cert_path=None, tally_path=None) -> bytes` | Rejects supplying both paths; reads strictly 472 B from `cert_path` or slices `[:472]` from strictly 524 B `tally_path`. Never reads X25519 or version-key bytes. |
| `inspect_cdb_v3(sample_path, *, options, provenance_ref=None, output_sqlite_path=None, allow_overwrite=False, non_v3_as_unsupported=False) -> CdbReadResult` | Full staged read-only orchestrator with strict acceptance gates and optional atomic SQLite output. |
| Stage primitives | `parse_v3_header`, `preprocess_v3_container`, `derive_v3_public_key_pem`, `build_v3_rsa_prehash`, `verify_v3_rsa_signature`, `decrypt_v3_aes_gcm`, `decompress_v3_payload_bounded`, `validate_obfuscated_sqlite`. |

---

## 2. Validated Header & Payload Structures (Source-Cited Only)

Every offset below is cited directly from pinned `LukeFZ/LibConeshell` (`d73320b1183b6e6b7c5535734f0498bbcc7dc0e1`, `ConeshellV3.cs:96–214` and `ConeshellV2.cs:266–365`) and cross-checked against `2Qwen.txt`. Speculative raw-header fields (`flags`, `compressed`, `has_embedded_signature`, `payload_offset`) are removed.

### A. Raw V3 Header (`CdbV3HeaderInfo` — 316 Bytes Fixed)

| Raw Offset | Length | Type / Endianness | Source Field & Role |
| :--- | ---: | :--- | :--- |
| `0x000–0x003` | 4 B | `uint32` LE | V3 VFS magic `0x03007ADA` (`DA 7A 00 03`) |
| `0x004–0x00B` | 8 B | `uint64` BE | V3 transform constant `c1` |
| `0x00C–0x013` | 8 B | `uint64` BE | V3 transform constant `c2` |
| `0x014–0x017` | 4 B | `uint32` LE | `gcm_aad_word_1` |
| `0x018–0x01F` | 8 B | `uint64` BE | V3 transform constant `c3` (also bytes `0..7` of 16-byte `gcm_nonce`) |
| `0x020–0x027` | 8 B | `uint64` BE | V3 transform constant `c4` (also bytes `8..15` of 16-byte `gcm_nonce`) |
| `0x028–0x02B` | 4 B | `uint32` LE | `gcm_aad_word_2` |
| `0x02C–0x03B` | 16 B | raw bytes | `gcm_tag` (128-bit AES-GCM authentication tag) |
| `0x03C–0x13B` | 256 B | raw bytes | `embedded_signature` (256-byte embedded RSA publisher signature) |
| `0x13C–EOF` | `N - 316` B | raw bytes | `ciphertext` (must satisfy `ciphertext_length >= 4`) |

### B. Post-Preprocessing V2 Layout (`preprocess_v3_container` — No Tally Required)
- Strips the 4-byte magic (`headerOffset = 4`), derives the 16-byte AES-128 key from `(c1, c2, c3, c4)` using `TC = 0x5851F42D4C957F2D` and `InternalVfsPreprocessLoop`, and assembles the 312-byte normalized header: `gcm_aad_word_1 (4 B) || derived_aes_key (16 B) || gcm_nonce (16 B, raw[0x18:0x28]) || gcm_aad_word_2 (4 B) || gcm_tag (16 B) || embedded_signature (256 B)` followed by `ciphertext`.
- **AES-GCM inputs:** 16-byte `derived_aes_key`, 16-byte `gcm_nonce` (never truncated to 12 bytes), 8-byte `aad = LE32(gcm_aad_word_1) || LE32(gcm_aad_word_2)`, 16-byte `gcm_tag`, input `ciphertext || gcm_tag`.
- **Prehashed RSA input:** Exact 20 bytes `gcm_tag (16 B) || LE32(ciphertext_length - 4)` verified with `padding.PKCS1v15()` and `utils.Prehashed(hashes.SHA1())` (never hashed a second time).

### C. Decrypted Payload & Decompression Structure (`CdbPayloadInfo` — Post-GCM Only)
Populated strictly after `aes_gcm_decrypt` succeeds:
- `decrypted_plaintext_length: int` — total bytes returned by `AESGCM.decrypt` (fails if `< 4`).
- `decompressed_length_prefix: int` — `struct.unpack_from("<i", plaintext, 0)[0]` (signed 32-bit LE per `ConeshellV2.cs`; `< 0` fails cleanly; `0` returns `plaintext[4:]` uncompressed; `> 0` runs bounded raw LZ4 block decompression on `plaintext[4:]`).
- `compression_applied: bool` — `decompressed_length_prefix > 0`.
- `compressed_body_length: int` — `len(plaintext) - 4`.
- `decompressed_length: int` — final byte count after decompression (or passthrough when prefix is `0`).
- `compression_ratio: float | None` — `decompressed_length / compressed_body_length` when compressed and `compressed_body_length > 0`, else `None`.

### D. 472-Byte Certificate Layout (`derive_v3_public_key_pem` — RSA Stage Only)
- Exact 472 bytes (`tally[0x000:0x1D8]` when sourced from a 524-byte tally; bytes `[0x1D8:0x20C]` are discarded and never read into VFS crypto).
- Skips `cert[0:4]`, reads two big-endian `u64` constants (`cert[4:12]`, `cert[12:20]`), derives `m1 = ((2 * c2) | 1) & M64` and `m2 = (m1 + TC * (m1 + c1)) & M64`, transforms `113` little-endian `u32` words (`cert[20:472]`, 452 bytes), and decodes UTF-8 PEM for `serialization.load_pem_public_key()`.

---

## 3. Exact V3 Stage Pipeline & Dependencies

| # | Stage Name | External Material | Statuses | Gate & Execution Semantics |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `input_read` | None | `passed`, `failed` | Streaming `"rb"` pass; enforces `0 < size <= max_input_bytes`; records `actual_size`, `actual_md5`, `actual_sha256`. |
| 2 | `manifest_integrity` | None | `passed`, `failed`, `skipped` | **Hard acceptance gate:** verifies supplied `expected_size`, 32-hex `expected_md5`, and 64-hex `expected_sha256`. Records `platform`, `truth_version`, `manifest_path`, and separate 16-hex `pool_token`. Halts immediately on any mismatch. |
| 3 | `cdb_header_dispatch` | None | `passed`, `failed`, `unsupported` | Checks `>= 4` bytes; dispatches `0x03007ADA` only. Non-V3 magic (`0004.cdb` `76 4E 6F B8`, V2 `0x02007ADA`, unknown) → `unsupported` in `--validate-sample` (or `failed` in direct V3 calls). Enforces `len(raw) >= 316` and `ciphertext_length >= 4`. |
| 4 | `v3_preprocessing` | **None** (self-contained) | `passed`, `failed` | Parses `(c1, c2, c3, c4)` BE64, derives 16-byte AES key, constructs normalized 312-byte header, 8-byte AAD, 16-byte nonce, and 20-byte RSA prehash input. |
| 5 | `certificate_key_derivation` | 472 B cert (or `tally[:472]`) | `passed`, `failed`, `skipped` | `skipped` **only** if `verify_signature=False`. Fails closed on missing (`missing_certificate`) or malformed/non-PEM (`invalid_certificate`) cert when enabled. |
| 6 | `rsa_signature_verify` | Derived RSA public key | `passed`, `failed`, `skipped` | Verifies 256-byte embedded signature against precomputed 20-byte SHA-1 value (`Prehashed(SHA1)`, `PKCS1v15`). `passed` → `"verified"`; `skipped` → `"skipped_by_config"`; `failed` → `"invalid"`. |
| 7 | `aes_gcm_decrypt` | **None** (uses Stage 4 key) | `passed`, `failed` | Authenticates 128-bit GCM tag and decrypts ciphertext; requires `len(plaintext) >= 4`. Runs even if Stage 6 failed to report independent GCM vs. RSA status, then halts immediately if Stage 6 failed (no LZ4, SQLite, or output write). |
| 8 | `lz4_decompress` | None | `passed`, `failed`, `skipped` | Reads signed LE32 `decompressed_length_prefix` into `CdbPayloadInfo`. `0` → `skipped` (passthrough `plaintext[4:]`); `< 0` → `failed`; `> 0` → bounded `lz4.block.decompress` checking `max_output_bytes`, `max_compression_ratio`, and exact output length. |
| 9 | `sqlite_validation` | None | `passed`, `failed` | Writes staged temp SQLite, drops Python payload buffer, verifies 16-byte `SQLite format 3\x00` magic, opens `file:<uri>?mode=ro&immutable=1`, validates `PRAGMA quick_check == "ok"`, reads `page_size`, `page_count`, `freelist_count`, `user_version`, `application_id`. |
| 10 | `sqlite_schema_inventory` | None | `passed`, `failed` | Read-only `sqlite_master` scan separating `obfuscated_v1_table_count`, `named_game_table_count` / `named_game_tables`, and `sqlite_internal_tables` (`sqlite_stat1`); closes SQLite connection cleanly. |
| 11 | `output_integrity` | None | `passed`, `failed`, `skipped` | **Hard acceptance gate:** verifies `output_sha256` against supplied `expected_output_sha256`; mismatch deletes temp file and skips output promotion. |
| 12 | `atomic_output_write` | None | `passed`, `failed`, `skipped` | `skipped` in inspect-only mode (temp file deleted after recording `output_sha256`). Otherwise atomically promotes validated temp SQLite to `--output-sqlite` with overwrite protection. |

### Dependencies (Phase C)
- Add `cryptography>=42.0.0` (Apache-2.0 / BSD) and `lz4>=4.3.2` (BSD-3-Clause, explicit direct dependency independent of `UnityPy`, replacing unbounded manual LZ4 loops) to `requirements.txt`.
- Lazy-import both inside `src/coneshell_v3.py` so missing optional dependencies fail cleanly at their stage without breaking GUI or Unity workflows.
- Verify both imports on `ubuntu-latest` and `windows-latest` in `.github/workflows/quality.yml`.

---

## 4. Exact Outcome & Exit-Code Policy

1. Any `failed` stage → `outcome = "failed"`, exit code **`1`**, **zero** output written.
2. No `failed`, any `unsupported` stage → `outcome = "unsupported"`, exit code **`3`**, **zero** output written.
3. No `failed`/`unsupported`, any `partial` stage **OR** `rsa_signature_verify == "skipped"` (`signature_status == "skipped_by_config"`) → `outcome = "partial"`, exit code **`2`** (`first_blocked_stage = "rsa_signature_verify"`).
4. All executed stages `passed`, `signature_status == "verified"`, and `aes_gcm_status == "authenticated"` → `outcome = "complete"`, exit code **`0`**.

| Scenario | `signature_status` | `aes_gcm_status` | Output Written? | `outcome` | CLI Exit Code |
| :--- | :--- | :--- | :---: | :--- | :---: |
| Valid V3 + valid cert + RSA valid + GCM/LZ4/SQLite/hashes OK | `verified` | `authenticated` | Yes (if requested) | `complete` | `0` |
| Missing certificate (`verify_signature=True`) | `missing_certificate` | `not_reached` | **No** | `failed` | `1` |
| Malformed/wrong-size/non-PEM certificate | `invalid_certificate` | `not_reached` | **No** | `failed` | `1` |
| Explicit RSA skip (`--skip-rsa-verify`) + GCM/LZ4/SQLite/hashes OK | `skipped_by_config` | `authenticated` | Yes (if requested) | **`partial`** | `2` |
| Invalid RSA signature + valid GCM (signature-only bit flip) | `invalid` | `authenticated` | **No** | **`failed`** | `1` |
| Invalid RSA signature + invalid GCM | `invalid` | `failed` | **No** | **`failed`** | `1` |
| AES-GCM failure (ciphertext, tag, AAD, or V3 seed tamper) | `verified` / `skipped_by_config` | `failed` | **No** | `failed` | `1` |
| LZ4 failure (corrupt block, negative prefix, size/ratio cap, length mismatch) | `verified` / `skipped_by_config` | `authenticated` | **No** | `failed` | `1` |
| SQLite failure (non-SQLite magic, `quick_check != ok`, corrupt pages) | `verified` / `skipped_by_config` | `authenticated` | **No** | `failed` | `1` |
| Input size / MD5 / SHA-256 mismatch (`manifest_integrity`) | `not_reached` | `not_reached` | **No** | `failed` | `1` |
| Output SHA-256 mismatch (`output_integrity`) | `verified` / `skipped_by_config` | `authenticated` | **No** | `failed` | `1` |
| `0004.cdb` (`76 4E 6F B8`), V2 (`DA 7A 00 02`), or detached `.sig` | `not_reached` | `not_reached` | **No** | `unsupported` | `3` |
| CLI argument error or output path collision / existing file without `--overwrite` | `not_reached` | `not_reached` | **No** | `failed` / CLI error | `2` / `1` |

---

## 5. Output Safety, Input Immutability & Memory Bounds

- **Zero input mutation:** Raw `.cdb` and certificate/tally files are opened strictly `"rb"`. SQLite validation opens only the staged temp copy via `file:<uri>?mode=ro&immutable=1` (zero `-wal`/`-shm` sidecars).
- **Path & collision checks (preflight before decryption):** Validate output leaf filename via `src/path_safety.py::validate_output_path_component()`, reject directories/symlinks, forbid resolved and `os.path.samefile()` collisions across `input_path`, `output_sqlite_path`, `report_json_path`, and `cert_path`/`tally_path`, and reject pre-existing output when `allow_overwrite=False`.
- **Same-filesystem atomic promotion:** Stage via `tempfile.mkstemp(..., dir=destination.parent)`, close the `sqlite3.Connection` before promotion (Windows lock safety), promote with `os.link()` + unlink when `allow_overwrite=False` (fallback `lexists` + `os.replace()` only on `OSError`/`EXDEV`) or `os.replace()` when `allow_overwrite=True`, and clean up temp files in `finally:`.
- **Memory & decompression caps:** Input cap default `128 MiB` (hard cap `256 MiB`); LZ4 output cap default `512 MiB` (hard cap `1 GiB`) and ratio cap `max(64 MiB, compressed_body_length * 32.0)`; exact output-length verification; sequential release of intermediate byte buffers before SQLite `PRAGMA quick_check`; bounded error excerpts (50 × 500 chars) and sampled table lists (50 default, 500 cap); never serialize raw keys/cert/tally/rows into reports.

---

## 6. CLI & JSON Report Integration (`src/cli.py`, `src/parser_lab.py`)

Extends `--validate-sample` without loading `RuntimeSettings`:
- **Existing flags (unchanged):** `--validate-sample PATH`, `--expected-size N`, `--expected-md5 HEX32`, `--report-json PATH`, `--max-objects N`, `--max-text-samples N`.
- **New CDB & provenance flags (all require `--validate-sample`):** `--expected-sha256 HEX64`, `--expected-output-sha256 HEX64`, `--platform {windows,ios,android,unknown}`, `--truth-version INT`, `--manifest-path PATH_STR`, `--pool-token HEX16`, `--cdb-cert PATH` / `--cdb-tally PATH` (mutually exclusive), `--skip-rsa-verify`, `--output-sqlite PATH`, `--overwrite`, `--max-output-mb N`.
- **Report separation:** `ParserLabReport` retains all Unity fields and adds optional `provenance` and `cdb` dicts (populated only for `format_candidate == "cdb"`). `format_parser_lab_summary()` branches on `format_candidate` so CDB reports never display Unity object counters.

---

## 7. Synthetic Regression-Test Plan (`tests/test_coneshell_v3.py`)

Zero game binaries, real SQLite dumps, or game tally/certificate bytes committed. All fixtures are synthetic and confined strictly to `tests/` (never shipping encryption/writer helpers in `src/`).

1. **Valid V3 decoding** (compressed & uncompressed; inspect-only & `--output-sqlite`; `complete`, exit `0`, `verified`, `authenticated`, `quick_check=ok`, separated table counts, exact `output_sha256`, untouched input).
2. **Tally independence** (decryption without cert/tally under `--skip-rsa-verify`; mutating tally bytes `[472:524]` does not affect AES-GCM or RSA key derivation).
3. **Invalid magic & truncated headers** (`0` B, `3` B, truncated V3 constants `4..39` B, truncated header `40..315` B, `ciphertext_length < 4`, V2 magic, `0004.cdb` `76 4E 6F B8`, detached `.sig`).
4. **Altered V3 preprocessing constants** (1-bit flip in each of `c1..c4` → GCM failure, no output).
5. **Missing & invalid certificates** (`missing_certificate`, wrong cert/tally size, mutually exclusive flags, invalid PEM `invalid_certificate`, mismatched public key).
6. **Prehashed 20-byte RSA semantics** (`Prehashed(SHA1)` succeeds; double-hashed `SHA1(tag || len)` signature rejected).
7. **Invalid RSA with valid GCM** (1-bit signature flip → `rsa_signature_verify="failed"`, `aes_gcm_decrypt="passed"`, later stages skipped, `outcome="failed"`, exit `1`, no output).
8. **Explicit RSA skip** (`--skip-rsa-verify` → `skipped_by_config`, `authenticated`, `outcome="partial"`, exit `2`, never `complete`/`verified`).
9. **AES-GCM ciphertext, tag, and AAD tampering** (1-bit flips fail GCM, exit `1`, no output).
10. **Invalid LZ4 & decompression bounds** (`< 4` B plaintext, negative prefix, corrupt block, length mismatch, `> max_output_bytes`, ratio bomb).
11. **Corrupt SQLite output** (non-SQLite magic & corrupt SQLite pages → `sqlite_validation="failed"`, temp removed, destination untouched).
12. **Input & output hash acceptance gates** (mismatched size/MD5/input SHA-256/output SHA-256 fail closed; 16-hex pool token rejected in `--expected-md5`).
13. **Output-path collision & atomic-write failure** (input/report collisions, overwrite guard, Windows reserved names, mocked promotion error leaves zero `.tmp` residue).
14. **Repeatability** (identical hashes and intermediate fingerprints across runs).
15. **Unity & settings isolation** (existing Unity tests pass unchanged; CDB runs never import `UnityPy` or call `RuntimeSettings.load()`).

Synthetic tests validate parser/crypto plumbing only and do **not** constitute real-game sample acceptance.

---

## 8. Explicit Phase B Gate (Blocking Phase C Implementation)

No implementation branch or Kyouka source edit may start until GPT-6 clears all four gates:

1. **Revised Qwen package approved:** Updated `CDB_V3_REPRODUCTION` artifact addresses red-team gaps (fail-closed hash & RSA gates, bounded LZ4 decoder, complete `sqlite_master` audit checking for the 6 named SQL tables `visual_customize`, `voice_group`, `voice_group_chara`, `vote_data`, `vote_info`, `vote_unit`, and exact intermediate values).
2. **Second-pass red-team review passed:** Independent reviewer confirms the revised script against pinned `LukeFZ/LibConeshell` (`d73320b1...`), including certificate word ordering (`result.Reverse()` vs. forward LE word accumulation) and `ciphertext_length - 4` prehash construction.
3. **Independent real-sample reproduction achieved:** Independent replay against the exact Windows `10071800` `a/masterdata_master_0003.cdb` identity (`30,506,739` B, MD5 `94cbee8de322e37c14764107de642741`, input SHA-256 `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473`, output SHA-256 `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`) with independent RSA `VALID`, GCM `AUTHENTICATED`, and mutation tests.
4. **Explicit GPT-6 Phase C authorization:** Written go-ahead citing live `main` SHA and recalculated next `1.0.x` patch version.

### Planned Phase C Touchlist (Locked Until Authorized)
- **Add:** `src/coneshell_v3.py`, `tests/test_coneshell_v3.py`, `THIRD_PARTY_NOTICES.md` (MIT notice for `LukeFZ/LibConeshell`).
- **Modify:** `src/parser_lab.py`, `src/cli.py`, `tests/test_parser_lab.py`, `requirements.txt`, `.github/workflows/quality.yml`, `src/__init__.py` (next sequential patch from live `main`), `README.md`, `LEDGER.md`, `docs/ledger/UNITY_PIPELINE.md`, `docs/ledger/MASTER_DB.md`, `IMPLEMENTATION_STATUS.md`, `ACTIVE_AUDIT_HANDOFF.md`.
- **Untouched:** `src/gui.py`, `src/dataminer.py`, `src/db_updater.py`, `src/downloader.py`, `src/asset_bundle.py`, and all unrelated modules.
