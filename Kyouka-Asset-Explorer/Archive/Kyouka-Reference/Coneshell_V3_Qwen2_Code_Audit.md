# Coneshell V3 — Qwen2 Python Implementation: Independent Second-Pass Code Audit

**Audit date:** 2026-12-03  
**Target:** Princess Connect! Re:Dive JP, `masterdata_master_0003.cdb`, TruthVersion `10071800`  
**Scope:** Exact Python implementation and supporting artifacts embedded in `Kyouka-Reference/2Qwen.txt`; review of `2neon.txt`; comparison against pinned `LukeFZ/LibConeshell` source.  
**Disposition:** **NOT READY FOR INTEGRATION**  
**Exact-binary reproduction by this reviewer:** **NOT PERFORMED**

---

## 1. Executive verdict

The supplied Python implementation is a credible first working V3 reader, and its central V3 cryptographic layout is substantially consistent with the pinned LibConeshell implementation. In particular, the raw V3 header offsets, 16-byte AES key derivation, 16-byte nonce, 8-byte GCM AAD, 16-byte tag, embedded 256-byte signature, and ciphertext start at byte 316 are correctly represented. The RSA input is also constructed as the reference does: `tag || LE32(ciphertext_length - 4)`, passed as a 20-byte prehashed SHA-1 value. **It does not SHA-1-hash that 20-byte value a second time.**

That algorithmic agreement is not enough to approve the current implementation. The production CLI and file handling have several critical fail-open behaviors:

1. Expected input/output SHA-256 mismatches are recorded but do not fail the run.
2. An invalid RSA signature is reported as `INVALID`, but the CLI still writes the output and returns exit code `0`.
3. Omitting `--tally` and `--cert` silently skips RSA by default, even though the reference requires a certificate unless verification is explicitly skipped.
4. A non-SQLite plaintext is reported as `is_sqlite: false` but still returns exit code `0`.
5. The output file is written before RSA verification and before SQLite validation. A later failure can therefore leave an artifact that looks like a successful extraction.
6. The handwritten LZ4 decoder has no output-size cap and can expand data far beyond the declared length before checking the final length. The prefix is parsed as unsigned 32-bit, while the reference reads a signed 32-bit integer.
7. Output, report, input, certificate, and tally paths are not checked for collisions; existing files are overwritten; symlinks are followed; writes are not atomic.

There is also a smaller source-parity discrepancy in certificate-to-PEM derivation: the Python code decodes all 452 transformed bytes, while the pinned C# source removes the final byte before decoding. The cryptography PEM loader may tolerate a trailing byte, and Qwen reports a successful signature verification, so this is not established as the cause of a failure. It is nevertheless a source mismatch and is not covered by the eight tests.

The eight supplied tests are useful synthetic smoke tests for successful V3 AES-GCM/LZ4 decoding, basic GCM tampering, malformed magic/header handling, basic LZ4 rejection, a standalone RSA helper, and the explicit skip flag. They do **not** exercise most production CLI outcomes, certificate derivation, path safety, hash enforcement, real SQLite validation, decompression limits, or the Windows filesystem path.

**Recommendation:** retain the Python code as a research prototype only. Do not integrate it into Kyouka until the fail-open CLI behavior, unbounded decompression, signed-length handling, certificate parity, output safety, and required regression coverage are corrected. The `2neon.txt` staged architecture is a useful direction, but it needs the boundary corrections in §10 below.

---

## 2. Evidence discipline and reproduction status

The following labels are used throughout this report:

- **SOURCE-VERIFIED:** directly compared with the pinned LibConeshell C# code.
- **SCRIPT-STATIC:** established by reading the exact Python code embedded in `2Qwen.txt`; no runtime execution implied.
- **TEST-DEFINED:** the supplied test function contains the stated assertion.
- **QWEN-REPORTED:** a result or test pass reported by Qwen in `2Qwen.txt`; this reviewer did not reproduce it.
- **INDEPENDENTLY REPRODUCED:** reserved for an actual replay using the exact input bytes and matching output hash. This status was **not achieved**.

### 2.1 Supplied artifacts inspected

| Artifact | Inspected identity / scope |
|---|---|
| [`2Qwen.txt`](https://github.com/ImaterialC/Kyouka-Reference/blob/main/2Qwen.txt) | Git blob `fb6050f37b3e0f9e26e79db7febbce59084185d4`; contains the full reader, CLI, test file, dependencies, README, JSON report, helper and test vectors |
| [`2neon.txt`](https://github.com/ImaterialC/Kyouka-Reference/blob/main/2neon.txt) | Git blob `ca72b29f2315f872ca9c4d6ca6bfee3eb703bfcb`; design proposal for parser-lab integration and safety stages, not executable implementation |
| [`Coneshell_V3_Independent_RedTeam_Validation.md`](https://github.com/ImaterialC/Kyouka-Reference/blob/main/Coneshell_V3_Independent_RedTeam_Validation.md) | Prior source-level report; used as context, not substituted for this implementation-level review |
| [`LibConeshell/ConeshellV3.cs`](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV3.cs) | Pinned commit `d73320b1183b6e6b7c5535734f0498bbcc7dc0e1`, blob `98e91366655b9c0de6da7644313305ca1f6ee959` |
| [`LibConeshell/ConeshellV2.cs`](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV2.cs) | Same pinned commit, blob `156e8a6e60d363fcfc2218a3b9ff06b2db6b2a1f`; shared VFS decryptor, RSA, GCM, LZ4 and public-key derivation |

Line references to Qwen code below refer to line numbers inside `2Qwen.txt`.

### 2.2 Exact-binary reproduction: not performed

The supplied artifacts contain reported hashes, intermediate values, code and a report excerpt. They do **not** include the actual Windows `0003.cdb` bytes or the 524-byte tally / 472-byte VFS certificate. The embedded `fetch_sample.py` can attempt a network download, but a URL and a reported hash are not the same thing as having and replaying the exact input bytes in this audit environment.

Qwen reports:

- input size: `30,506,739` bytes;
- input MD5: `94cbee8de322e37c14764107de642741`;
- input SHA-256: `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473`;
- output size: `112,132,096` bytes;
- output SHA-256: `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`;
- `aes_gcm=AUTHENTICATED`, `rsa_signature=VALID`, `quick_check=ok`, page size `4096`, page count `27376`.

These remain **QWEN-REPORTED**, not independently reproduced. The report also says the final cleaned-up module could not be run through the full 30 MB sample a second time because the CDN download was throttled; only header-derived key/IV/tag re-verification was completed with that final module. The assertion that the final cryptographic core is identical to the earlier full-file experiment is plausible but is not itself a replay of the final file.

**No exact-binary reproduction, no actual CDB read, and no actual tally/certificate verification was performed in this second pass.**

---

## 3. Algorithm correctness against pinned LibConeshell

### 3.1 V3 header and preprocessing — SOURCE-VERIFIED, correct

The Python code has `V3_MAGIC = 0x03007ADA` and `FULL_HEADER = 316` (`2Qwen.txt` lines 29–30). For a V3 file whose raw bytes begin `DA 7A 00 03`, the layout it implements is:

| Raw offsets | Field | Python handling |
|---:|---|---|
| `0..3` | V3 magic | little-endian `0x03007ADA` |
| `4..11` | transform constant C1 | big-endian u64 |
| `12..19` | transform constant C2 | big-endian u64 |
| `20..23` | GCM AAD word 1 | copied to normalized header start |
| `24..31` | transform constant C3 / first half of nonce | big-endian u64 for key derivation; bytes retained for nonce |
| `32..39` | transform constant C4 / second half of nonce | big-endian u64 for key derivation; bytes retained for nonce |
| `40..43` | GCM AAD word 2 | retained |
| `44..59` | GCM tag | retained |
| `60..315` | embedded signature | retained |
| `316..end` | ciphertext | passed to AES-GCM |

`v3_derive_key()` (`2Qwen.txt` lines 55–74) reproduces the source transform: it reads C1–C4 as big-endian 64-bit values, uses the same `0x5851F42D4C957F2D` constant, applies 64-bit wraparound, and emits 16 transform bytes. The helper `pcg_loop()` (`lines 41–53`) masks to the low 32 bits for the loop condition, matching the source's `(uint)loopInput`. `rotr32()` also masks to 32 bits and the rotation count to 0–31.

The normalized-header operation in `decrypt_cdb()` (`lines 124–144`) is source-equivalent to the C# `PreprocessVfs()` operation:

- the raw magic is removed;
- raw bytes `[20:24]` are moved to normalized bytes `[0:4]` as AAD1;
- the derived 16-byte key is written to normalized bytes `[4:20]`;
- raw bytes `[24:40]` remain the 16-byte IV/nonce;
- raw bytes `[40:44]` remain AAD2;
- tag, 256-byte signature and ciphertext remain at their corresponding normalized positions.

This matches `ConeshellV3.cs` lines 96–140 and 143–185. The C# `PreprocessVfs()` specifically reads C1/C2, skips AAD1, reads C3/C4, derives the 16-byte transform array, then replaces the first four normalized bytes with AAD1 and the next 16 with the transform array.

**Finding:** no material offset or transform error was identified in the Python V3 preprocessing implementation by static comparison.

### 3.2 AES-GCM — SOURCE-VERIFIED, correct layout

`parse_v2_body()` (`2Qwen.txt` lines 106–122) receives the normalized body and reads:

- AAD1: 4 bytes;
- AES key: 16 bytes;
- IV/nonce: 16 bytes;
- AAD2: 4 bytes;
- tag: 16 bytes;
- signature: 256 bytes;
- ciphertext: remainder.

The AAD is formed as `LE32(AAD1) || LE32(AAD2)`, and `AESGCM.decrypt()` receives `ciphertext || tag` with the 8-byte AAD. This matches the shared source decoder in `ConeshellV2.cs` lines 298–320 and 335–343. For V3, the ciphertext boundary is raw byte 316 and its length is `len(raw_file) - 316`.

The reported sample vectors are arithmetically consistent with those boundaries: `30,506,739 - 316 = 30,506,423` ciphertext bytes. The key, nonce, AAD and tag values in the JSON report are internally consistent with the documented offsets, but remain Qwen-reported because the raw CDB is absent.

**Important security interpretation:** the AES key is derived from transform constants stored in the file, using public source logic. It is not a secret supplied by the tally. AES-GCM success therefore demonstrates internal consistency/authentication under a file-derived key; it is **not publisher authenticity** against an adversary who can construct a new file and recompute the tag. The RSA signature is the publisher-authentication layer and must not become optional by accident.

### 3.3 RSA input and `Prehashed(SHA1)` — SOURCE-VERIFIED, correct bytes and no double hash

`verify_publisher_signature()` (`2Qwen.txt` lines 161–168) constructs:

` signed_data = gcm_tag(16 bytes) || LE32(ciphertext_length - 4) `

This is 20 bytes for a normal V3 input. It passes those 20 bytes to:

`pub.verify(signature, signed_data, PKCS1v15(), Prehashed(SHA1))`

The pinned C# source does the same at `ConeshellV2.cs` lines 324–332: it concatenates the 16-byte tag and the four-byte little-endian `encryptedLength - 4`, then calls `RSA.VerifyHash(..., SHA1, PKCS1)`. The `encryptedLength` calculation is consistent for V3 because C# calls the shared decoder with `headerOffset=4`, so the post-magic normalized buffer's ciphertext length is raw file length minus 316.

`Prehashed(SHA1)` tells `cryptography` that the supplied bytes are already the digest input for the signature operation. It does **not** hash those 20 bytes a second time. This is the appropriate Python analogue of `.NET RSA.VerifyHash`, not `VerifyData`. The cryptography documentation describes `Prehashed` as the path for passing an already-computed digest to signing/verification. [Cryptography `Prehashed` documentation](https://cryptography.io/en/48.0.0/hazmat/primitives/asymmetric/utils/).

Wording should nevertheless remain exact: the 20-byte `tag || length` sequence is passed directly in the *prehashed SHA-1 slot*. It is not the conventional calculation `SHA1(tag || length)`. Calling it `SHA1(tag || length)` would be inaccurate.

The source verifies RSA **before** GCM decryption (`ConeshellV2.cs` lines 324–343). The Python implementation decrypts and writes the output before verifying RSA. The byte-level RSA calculation matches, but the processing order and fail-closed behavior do not. That difference is a serious integration issue; see §5.

### 3.4 Certificate-to-public-key derivation — PARTIAL SOURCE PARITY

`derive_pubkey_from_cert()` (`2Qwen.txt` lines 146–159) correctly follows the certificate transform through its core operations:

- requires a 472-byte certificate buffer;
- reads the two transform constants as big-endian u64 at offsets 4 and 12;
- reads 113 little-endian u32 words beginning at offset 20;
- derives the seed/add values and transforms each word;
- writes each transformed word little-endian.

This matches `ConeshellV3.cs` lines 122–136 and the shared `DeriveVfsPublicKey()` in `ConeshellV2.cs` lines 364–383.

**Parity discrepancy (LOW/MEDIUM):** C# returns `Encoding.UTF8.GetString(result[..^1])`, removing the final byte of the 452-byte output buffer. Python returns `bytes(out).decode('utf-8')` with all 452 bytes. The Python PEM parser may tolerate a trailing NUL or other trailing byte, which could explain how Qwen's reported sample verification succeeded, but the functions are not byte-for-byte equivalent. Strip/validate the terminator in a documented way and add a certificate-transform fixture before calling this implementation source-equivalent.

The supplied tests do not exercise `derive_pubkey_from_cert()` at all. Test 7 supplies a PEM generated directly from a synthetic RSA key, bypassing the certificate transformation entirely.

### 3.5 Decompression-size prefix — SOURCE MISMATCH

The reference reads the four-byte prefix using `BinaryPrimitives.ReadInt32LittleEndian()` (`ConeshellV2.cs` line 350). The Python parser uses `struct.unpack_from('<I', pt, 0)[0]` (`2Qwen.txt` line 115), which is unsigned.

For ordinary positive sizes below `0x80000000`, the interpretations are the same. At or above `0x80000000`, they diverge:

- C# interprets the value as a negative signed `Int32`; its subsequent array allocation cannot proceed as a normal positive output buffer.
- Python interprets the same bits as a value from 2 GiB through almost 4 GiB and tries to decode towards that target.

This creates a real memory-exhaustion risk and fails source parity. The parser must interpret the prefix as signed little-endian 32-bit and reject negative values, then apply a separate strict application-level maximum output limit. A zero value must continue to mean “payload is uncompressed”, matching the reference.

The Python decoder also insists that the final output length exactly equals `dst_len`. The reference allocates a destination of that size and returns the actual number of decoded bytes (`ConeshellV2.cs` lines 351–358); exact-length equality is a reasonable hardening rule if the format contract requires it, but it is stricter than the source's explicit check and should be documented and tested against a valid reference block.

---

## 4. Security and robustness findings

Severity definitions: **CRITICAL** means the CLI can report success for untrusted/unverified output or bypass core integrity gates; **HIGH** means likely resource exhaustion or destructive output behavior; **MEDIUM** means incomplete validation, platform risk or source mismatch; **LOW** means diagnostic or hardening concern.

### C-01 — Expected SHA-256 mismatches do not fail the run (**CRITICAL**)

**Code:** `main()` lines 187–204 and 207–213.

`--expect-sha256` only stores a boolean in `report['input']['sha256_match']`. When it is `False`, execution continues into decryption. `--expect-out-sha256` behaves the same way: it records `False` but does not change the return status. The function eventually returns `0` (`line 227`) if no uncaught exception occurs.

**Impact:** the README's acceptance command can print a mismatching hash and still exit successfully. Automation or a user relying on exit code `0` can accept the wrong sample or wrong output.

**Required correction:** validate hash syntax, compare before decrypting, stop immediately on input mismatch, and fail the run. Compare output hash before final promotion and fail without leaving a final output if it mismatches. A mismatch must be a failed stage and a non-zero exit code.

### C-02 — RSA invalid, skipped, or missing is not a success gate (**CRITICAL**)

**Code:** `main()` lines 214–225; `verify_publisher_signature()` lines 161–168.

- If `--tally` or `--cert` is supplied and RSA returns false, the report says `INVALID`; the CLI still writes its JSON report and returns `0`.
- If `--skip-signature` is supplied, it says `NOT CHECKED` and returns `0`.
- If neither certificate argument is supplied, it also says `NOT CHECKED` and returns `0`, even though the user did not explicitly request a skip.
- The pinned C# `DecryptVfs()` default is `skipVerification=false` and rejects a missing VFS certificate (`ConeshellV3.cs` lines 101–104). The shared VFS decoder verifies RSA before GCM when verification is enabled (`ConeshellV2.cs` lines 324–332).

**Impact:** the implementation treats the absence of publisher-authentication evidence as a normal successful run. Because the AES-GCM key is derived from public file-header constants, GCM alone is not a publisher-authentication substitute.

**Required correction:** make signature verification required by default. Missing/malformed certificate must fail the verification stage unless the caller explicitly selects a skip mode. Explicit skip must be reported as partial/incomplete, not complete. Invalid RSA must fail the overall result and must not publish an output artifact. Ensure RSA is evaluated before final output promotion; for independent diagnostic testing, it is acceptable to compute the GCM result on a disposable buffer while still keeping the overall outcome failed.

### H-01 — Unbounded LZ4 expansion and allocation (**HIGH**)

**Code:** `lz4_block_decode()` lines 76–104; `parse_v2_body()` lines 115–116.

The decoder grows a `bytearray` using literal copies and one-byte-at-a-time match expansion. `dst_len` is checked only once, after the entire block has been decoded. It is not used as an upper bound while literals or matches are appended. There is no maximum output limit, no compression-ratio limit, and no input-file ceiling before `open(...).read()`.

A malformed or adversarial authenticated payload can encode long match lengths with relatively little input. Since the key is derived from public header material and the CLI permits implicit signature skipping, a caller should not assume only publisher-signed input reaches this decoder. A 32-bit length prefix can also request multi-gigabyte output.

**Impact:** memory exhaustion, process termination, severe paging, and denial of service. Checking `len(dst) == dst_len` at the end does not protect the process from the allocation that happened first.

**Required correction:** parse the prefix as signed `Int32`; reject negative and zero/invalid compressed lengths appropriately; enforce a configurable maximum output size and maximum expansion ratio before decompression; enforce the bound before every literal append and every match expansion; check arithmetic/remaining-input bounds; and impose a maximum input size before reading the whole file. Prefer a maintained LZ4 block implementation with an explicit expected output size, while still validating exact output length and limits. If the manual decoder remains, add exhaustive malformed-sequence tests and a bounded append helper.

### H-02 — Output/report path collisions can destroy inputs or certificates (**HIGH**)

**Code:** `main()` lines 187–225; `fetch_sample.py` lines 604–635.

There are no collision checks, no existence checks, no explicit overwrite flag, and no symlink/reparse-point checks. `open(path, 'wb')` truncates an existing destination and follows symlinks. Important collision cases include:

| Collision | Consequence |
|---|---|
| `--input` equals `--output` | The CDB is overwritten with decrypted bytes after it has been read into memory. |
| `--input` equals `--report` | The original CDB is overwritten by JSON after the run. |
| `--output` equals `--report` | The SQLite output is overwritten by JSON at the end. |
| `--output` equals `--tally` or `--cert` | The output DB overwrites the certificate/tally before `main()` later reads that path for RSA verification. |
| `--report` equals `--tally` or `--cert` | The report overwrites the certificate/tally after its content has been read. |
| Any destination is a symlink | The write follows the link and may truncate a different file than the path text suggests. |

The same risks apply through relative-vs-absolute aliases, case-insensitive Windows paths, hard links, junctions and reparse points. The code does not stage output into a temporary sibling, validate the staged database, or atomically promote it. An interrupted write can leave a partial file; later failures do not clean up the output.

**Required correction:** resolve and compare all input/output/report/tally/certificate paths, including same-file checks where possible; reject collisions; reject symlink/junction/reparse destinations; refuse existing outputs by default; require explicit overwrite permission; write to a same-directory temporary file; validate it; close all handles; atomically promote; and clean temporary files in `finally`. Apply equivalent safe-write logic to the sample-fetch helper.

### H-03 — Output is published before RSA and SQLite acceptance (**HIGH**)

**Code:** `main()` lines 201–225.

The CLI writes the decrypted bytes to `--output` immediately after GCM/LZ4 (`line 204`). It only checks for the SQLite header and calls `validate_sqlite()` after writing. RSA verification happens after SQLite (`lines 214–225`). Thus:

- an invalid RSA signature leaves a decrypted output file;
- a missing certificate leaves an output file and then marks RSA `NOT CHECKED`;
- a malformed certificate path raises after output exists;
- a malformed SQLite file can remain on disk even if validation raises;
- a non-SQLite payload is left on disk as if it were a normal output.

**Required correction:** hold output in memory only within the configured size limit or in a private temporary file. Do not promote to the user-facing destination until all required stages have passed. Failed or partial outcomes must not leave a file at the final output path unless the user explicitly requested a forensic “keep failed artifact” option, which must be clearly named and default off.

### H-04 — Non-SQLite plaintext and failed SQLite checks can still return success (**HIGH**)

**Code:** `validate_sqlite()` lines 173–185; `main()` lines 205–227.

If the first 16 bytes do not match `SQLite format 3\0`, the program writes `is_sqlite: false` but still reaches `return 0`. If the SQLite magic is present, `validate_sqlite()` stores the first `PRAGMA quick_check` result but never asserts that it equals the string `ok`. A quick-check error row can therefore be placed in the report while the CLI still returns `0`. Some SQLite failures instead raise an exception; because the output was already written, the artifact remains even though the process exits with an unhandled exception.

**Required correction:** non-SQLite plaintext must be a failed validation stage for this database reader. Require `quick_check == 'ok'`; run `integrity_check` when full structural/index validation is required; treat SQLite exceptions and any non-`ok` result as failure; close the connection in `finally`/context-managed code; and validate a temporary file before promotion.

SQLite documents that `quick_check` does not verify UNIQUE constraints or that index content matches table content, unlike `integrity_check`. [SQLite PRAGMA documentation](https://www.sqlite.org/pragma.html).

### M-01 — Plaintext shorter than four bytes is not handled explicitly (**MEDIUM**)

**Code:** `parse_v2_body()` line 115.

After GCM succeeds, `struct.unpack_from('<I', pt, 0)` is called without verifying `len(pt) >= 4`. An authenticated empty, one-, two-, or three-byte plaintext raises `struct.error`, not the parser's documented `ValueError` style. No output is written for a fresh path because decryption happens before output writing, but a pre-existing output file is not cleared or identified as stale. There is no test for this boundary.

**Required correction:** check the plaintext prefix length explicitly, return a controlled payload-format failure, and ensure a pre-existing destination cannot be mistaken for output from the failed run.

### M-02 — Certificate parser parity and key size are not enforced (**MEDIUM**)

**Code:** `derive_pubkey_from_cert()` lines 146–159; RSA call lines 161–168.

The last transformed byte is not trimmed as in C#. The derived public key's type and `key_size == 2048` are not enforced by the helper. A 256-byte embedded signature is consistent with RSA-2048, but code should explicitly assert expected key type and modulus size rather than merely report `pub.key_size`. Also, the CLI accepts both `--tally` and `--cert`; when both are present it silently chooses `--tally` (`a.tally or a.cert`).

**Required correction:** make `--tally` and `--cert` mutually exclusive; validate supported exact input sizes (472-byte cert or expected tally structure); normalize the trailing certificate terminator exactly as source does; and reject non-RSA-2048 keys unless a different key size is independently established by source evidence.

### M-03 — SQLite URI path is not safely encoded for Windows/general paths (**MEDIUM**)

**Code:** `validate_sqlite()` line 174.

The connection string is built as `'file:%s?mode=ro' % path`. SQLite URI paths require reserved characters such as `?` and `#` to be percent-escaped; Windows backslashes and drive-letter paths also need the documented URI conversion. A filename containing URI metacharacters may be parsed as query/fragment content instead of the intended path. This was not exercised on Windows: Qwen's stated runtime was Linux x86_64, while the downloaded resource was the Windows platform variant.

**Required correction:** construct a proper absolute file URI with platform-correct encoding (or use a safely opened file descriptor/temporary path), and add Windows tests for drive paths, spaces, Unicode, `?`, `#`, `%`, UNC paths and symlink/reparse behavior. [SQLite URI filename documentation](https://www.sqlite.org/uri.html).

### M-04 — Error handling and exit outcomes are not stage-safe (**MEDIUM**)

**Code:** `main()` lines 187–229.

Most expected failures are uncaught exceptions (`InvalidTag`, `ValueError`, `struct.error`, `FileNotFoundError`, `sqlite3.DatabaseError`, PEM parse errors). They produce interpreter tracebacks rather than a stable JSON stage result. More importantly, the code's normal return value is always `0`; `argparse` errors return its standard `2`, while unhandled exceptions normally terminate non-zero. There is no deliberate mapping for failed, partial, unsupported, or complete outcomes.

**Required correction:** use explicit stage results and controlled exception boundaries. Recommended exit codes: `0=complete`, `1=failed`, `2=partial or operational/CLI error`, `3=unsupported`. A skipped RSA check must never be `complete`.

### M-05 — The output path is overwritten without confirmation and output is non-atomic (**MEDIUM/HIGH**)

This overlaps H-02/H-03 but is independently important for ordinary use: existing `--output` is always truncated, and `--report` is also opened directly in write mode. Low disk space, process termination, power loss, or antivirus/file-lock interference can leave a partial destination. There is no temporary cleanup path. Windows may also reject renames/promotions while a SQLite handle remains open; the current code does not stage or close through a controlled promotion lifecycle.

### M-06 — Sample-fetch helper writes bytes even when the manifest checksum fails (**MEDIUM**)

**Code:** `fetch_sample.py` lines 604–635.

The helper downloads the manifest and resource but does not call `raise_for_status()`. It uses `.content` to load the entire response in memory, does not cap content length, and writes the bytes to `--out` *before* returning `1` for size/MD5 mismatch. Thus a failed download can leave a corrupt file at the requested destination. It also overwrites existing files and follows symlinks. The helper prints SHA-256 but only checks the manifest MD5/size.

**Required correction:** check HTTP status, validate manifest fields/token, stream with an explicit byte ceiling, validate size and MD5 before promotion, compute SHA-256 after a complete validated download, and use the same collision/atomic/overwrite protections as the reader.

### L-01 — Sensitive-looking derivation values are emitted in report/stdout (**LOW**)

**Code:** `parse_v2_body()` lines 119–120 and `decrypt_cdb()` lines 130–141.

The JSON/console report includes the raw derived AES key as `gcmKey` and `derived_key`. Since it is derived from public CDB header material, this is not a secret key in the usual sense, but it is unnecessary to publish a working decryption key in routine logs. Prefer a short fingerprint or omit it from default reports; provide explicit verbose diagnostics when needed. Do not include raw tally/certificate bytes.

---

## 5. CLI stage outcomes — actual behavior

The table below reflects static control flow in `main()`; it is not a runtime replay.

| Condition | Current behavior | Exit/result consequence |
|---|---|---|
| Expected input SHA-256 mismatch | Records `sha256_match: false`; continues | Can return `0` |
| Expected output SHA-256 mismatch | Records `sha256_match: false`; continues | Can return `0` |
| RSA signature invalid | Reports `rsa_signature: INVALID`; does not delete/withhold output | Returns `0` |
| RSA skipped explicitly | Reports `NOT CHECKED` | Returns `0` |
| No certificate/tally argument | Silently reports `NOT CHECKED` | Returns `0` |
| Certificate/tally path supplied but file missing | `open()` raises after output has been written | Unhandled exception; output remains; no final JSON report |
| Malformed certificate / PEM | Exception after output has been written | Unhandled exception; output remains |
| AES-GCM authentication failure | `AESGCM.decrypt()` raises `InvalidTag` before a fresh output write | Unhandled exception; fresh destination not created, but any old destination remains |
| LZ4 malformed block | `ValueError` before a fresh output write | Unhandled exception; stale destination can remain |
| Plaintext shorter than 4 bytes | `struct.error` at prefix unpack | Unhandled exception; stale destination can remain |
| Non-SQLite plaintext | Writes file; records `is_sqlite: false` | Returns `0` |
| SQLite quick-check reports a non-`ok` result | Stores first string; does not compare it to `ok` | Can return `0` |
| SQLite open/query raises | Exception after output write | Unhandled exception; output remains |
| Successful run | Prints JSON and returns `0` | `0` |

This outcome table alone is sufficient to block integration: a caller cannot reliably distinguish an authenticated, signature-verified, validated database from a hash-mismatched, unsigned, invalid-signature or non-SQLite result using the process exit code.

---

## 6. Eight synthetic tests — exact coverage and gaps

Qwen states that the command `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest test_coneshell_v3.py -v` completed with `8 passed`. This reviewer inspected the exact eight test functions but did **not** execute them independently. Therefore the pass count is **QWEN-REPORTED**. The tests use static synthetic fixtures and synthetic RSA keys; they contain no retail CDB or game certificate.

| Test | What it actually asserts | What it does not assert |
|---|---|---|
| `test_1_valid_synthetic_v3_decrypts` (`2Qwen.txt` 396–399) | `decrypt_cdb()` returns the exact synthetic uncompressed payload; a second fixture traverses the LZ4 path | No RSA/certificate transform; no CLI; no SQLite; no file safety; no real sample |
| `test_2_one_bit_ciphertext_fails_gcm` (401–403) | Flipping the first raw ciphertext byte at offset 316 causes `InvalidTag` | No AAD, nonce, key-seed or alternate ciphertext-boundary mutation |
| `test_3_one_bit_tag_fails_gcm` (405–407) | Flipping a tag byte at offset 44 causes `InvalidTag` | No signature independence within one modified raw CDB; no CLI exit/output assertion |
| `test_4_invalid_v3_header_rejected` (409–411) | Changing a magic byte causes `ValueError` | Does not enumerate all invalid magic values or test V2 dispatch specifically |
| `test_5_truncated_header_rejected` (413–415) | A 100-byte and a 2-byte prefix are rejected | Does not test 0–3 bytes individually, every header boundary, or the 315/316-byte edge |
| `test_6_invalid_lz4_rejected` (417–419) | Rejects an invalid offset fixture and a final output-length mismatch | No decompression bomb, output cap, negative/signed prefix, huge match extension, literal extension truncation, off=0, or expansion-ratio check |
| `test_7_invalid_rsa_reported_separately_from_gcm_success` (424–434) | Calls `decrypt_cdb()` successfully; checks a zeroed signature fails under a newly generated RSA key; then verifies a positive synthetic prehashed signature | Does not alter the embedded signature and invoke the CLI; does not derive a public key from a synthetic 472-byte cert; does not test real cert/key; does not assert non-zero exit or output suppression |
| `test_8_skipped_signature_is_not_checked_never_valid` (436–444) | Invokes `main()` with `--skip-signature`; asserts exit `0`, GCM `AUTHENTICATED`, RSA `NOT CHECKED` | Does not check SQLite success. Its synthetic plaintext is **not SQLite**, yet the test expects return code `0`; it therefore leaves the non-SQLite-success behavior unchallenged. No path collision or overwrite test |

### 6.1 Missing mandatory coverage before integration

At minimum add tests for:

1. Input expected hash mismatch and output expected hash mismatch: both must fail and leave no final output.
2. RSA invalid while GCM would independently authenticate: overall failure, no promoted output; separate stage results remain correctly distinguished.
3. Default missing certificate: fail closed; explicit skip: partial and non-zero/partial exit code.
4. A 472-byte synthetic certificate derivation vector that compares Python output with the pinned source's exact 451-byte PEM payload (including terminator behavior), followed by a verified signature.
5. Plaintext lengths 0, 1, 2 and 3 bytes; compressed and uncompressed branches; negative signed `Int32` prefixes; `0x7fffffff`, `0x80000000`, and configured output limit boundaries.
6. LZ4 literal/match extension truncation, zero offset, invalid offset, output overrun, output underrun, huge expansion, compression-ratio limit, and memory cap.
7. Input sizes 0, 1–3, each raw header boundary, 315, 316, 317 and a normal ciphertext body; verify no output/stale artifact is reported on failure.
8. Valid SQLite, non-SQLite, corrupted page bytes, truncated database, non-`ok` `quick_check`, and `integrity_check` errors; final output must remain untouched on failure.
9. All path collisions described in §4, existing output with/without overwrite permission, symlinks/hardlinks/junctions, and simulated interrupted writes/failed promotion.
10. Windows execution tests for normal paths, Unicode, spaces, URI metacharacters, drive letters, UNC paths, and file locks.
11. End-to-end RSA test using a synthetic certificate encoded through the same certificate transform, not a directly supplied PEM only.
12. Repeatability for an independently generated valid synthetic V3 fixture and the exact real sample when it becomes available.

Synthetic tests validate the parser and crypto plumbing only. They do not establish retail game acceptance or a complete real-game database extraction.

---

## 7. Database inventory discrepancy: 2,024 vs 2,030

The Qwen JSON report says its decrypted SQLite contains:

- `table_count = 2025`;
- `v1_table_count = 2024`;
- `non_v1_tables = ["sqlite_stat1"]`.

Separately, the public `esterTion/redive_master_db_diff` tree at commit [`3253b6b85f1cbccc61602fba174b51f1c05b7c3f`](https://github.com/esterTion/redive_master_db_diff/tree/3253b6b85f1cbccc61602fba174b51f1c05b7c3f) contains **2,030 SQL export files**: 2,024 hashed `v1_*.sql` files plus six named SQL exports:

- [`visual_customize.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/visual_customize.sql)
- [`voice_group.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/voice_group.sql)
- [`voice_group_chara.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/voice_group_chara.sql)
- [`vote_data.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1c1ccc61602fba174b51f1c05b7c3f/vote_data.sql)
- [`vote_info.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1c1ccc61602fba174b51f1c05b7c3f/vote_info.sql)
- [`vote_unit.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1c1ccc61602fba174b51f1c05b7c3f/vote_unit.sql)

The six named files are not empty placeholders: each contains a `CREATE TABLE` statement with a domain table name and `INSERT INTO` statements. In the inspected snapshot they include 38 `visual_customize` insert statements, 390 `voice_group`, 311 `voice_group_chara`, 1 `vote_data`, 3 `vote_info`, and 55 `vote_unit` statements. The source tree itself therefore has six more SQL files than the 2,024 hashed export files.

### 7.1 What this proves

- The SQL export repository inventory is 2,030 files, not 2,024.
- Qwen's reported raw SQLite inventory contains 2,024 `v1_` tables plus `sqlite_stat1`, not six additional plainly named domain tables.
- `sqlite_stat1` is a SQLite planner-statistics table; it is not one of the six named game-domain SQL exports.
- The 6-file discrepancy is real at the **export-file inventory** level.

### 7.2 What this does not prove

It does **not** prove that six game tables are missing from the decrypted `0003.cdb`. The public SQL filenames are not guaranteed to map one-to-one to raw SQLite table names: a named export could map to a hashed `v1_` table, belong to a different resource/source stage, or have a different provenance from the Windows `0003` binary. No mapping is established by counts alone.

It also does not prove that `0004.cdb` contains these six tables. No `0004` interpretation is made here.

### 7.3 Required reconciliation

Before claiming the 2,024 hashed tables are the complete 10071800 master-data export:

1. Build a complete map from each named SQL export to the corresponding extracted table, including the hashed table name if one exists.
2. Compare column names and SQLite storage types; then compare every row as a multiset preserving duplicate multiplicity, NULLs and storage classes.
3. For each of the six named exports, record whether an exact table match exists among the 2,024 `v1_` tables. If none exists, mark it unresolved rather than missing from `0003` by assumption.
4. Record source commit, SQL blob SHA, extraction platform, TruthVersion and CDB hash for every comparison.
5. Keep the one Qwen-reported full-table match (`unit_comments`, 4,659 rows) separate from the other 2,023 table claims. The other 13 row-count matches do not establish full-table equality.

Qwen's “decoy” grouping—tables grouped by `(row_count, column_count)`—is evidence of repeated table *shapes*, not proof that rows are duplicates or that a group is decoy data. It remains a hypothesis until full content comparisons are performed.

---

## 8. Review of `2neon.txt` proposed integration direction

`2neon.txt` is a design proposal, not an implementation under test. It addresses several of the current script's weaknesses in the right direction:

- distinct stage outcomes and distinct RSA/GCM status fields;
- explicit manifest integrity validation;
- bounded input/output and decompression ratios;
- non-overwrite defaults and path-collision checks;
- temporary staged SQLite validation and atomic output promotion;
- explicit exit codes for complete, failed, partial and unsupported;
- synthetic coverage for certificates, RSA invalidity, LZ4 limits, corrupted SQLite and path collisions.

Adopt those controls in principle, with these corrections:

1. **Do not make V3 AES preprocessing depend on tally/certificate material.** The 16-byte AES key is derived from the four constants in the raw CDB header. The VFS certificate/tally prefix is needed for RSA public-key derivation, not for V3 AES key derivation. Missing certificate should fail the RSA stage when verification is required; it should not block the source-defined header preprocessing stage.
2. **Keep skip-signature explicitly partial.** `verify_signature=False` should not be reported as complete. The proposal already states this outcome rule; preserve it.
3. **Do not invent header fields.** The proposal's generic `flags` and `compressed` fields must not be populated until supported by the actual V3 layout. In the inspected V3 format, the compression decision is indicated by the decrypted 4-byte size prefix (`0` means no LZ4 decode; non-zero means decode), not an independently established V3 header flag.
4. **Use source-defined RSA material exactly.** Preserve the `tag || LE32(ciphertext_length - 4)` value and prehashed SHA-1 semantics. Do not turn it into `SHA1(tag || length)`.
5. **Make output promotion depend on all required gates.** A separate diagnostic GCM result can be recorded for an RSA-invalid test, but the final extraction must be failed and must not publish the database.
6. **Expand path checks beyond the three proposed paths.** Also check `--tally`/`--cert`, report-vs-certificate, output-vs-certificate, hard links, symlinks, junctions/reparse points, case-insensitive aliases, and existing destinations.
7. **Do not cap table inventory to 50 if the objective is completeness.** It is fine to cap a console preview, but write a complete table-name/object inventory (or a deterministic inventory hash plus a full optional file) so the six-export discrepancy can be conclusively reconciled.

The staged architecture is suitable as a Phase B design basis after these corrections. It does not itself validate the present Python implementation.

---

## 9. Required fixes before integration

### P0 — Must be corrected before any Kyouka code integration

1. Make expected input and output hash mismatches hard failures.
2. Require RSA verification by default; distinguish missing certificate, invalid signature, explicitly skipped verification and not-reached states. Invalid or skipped RSA must not produce a `complete` result.
3. Do not publish an output unless required RSA/GCM/decompression/SQLite gates pass. Use a private temporary file and atomic promotion.
4. Parse the decompressed-size prefix as signed little-endian `Int32`; reject negative values.
5. Put strict maximum input size, maximum output size and compression-ratio limits in place. Enforce the output cap during LZ4 decoding, not after it.
6. Reject non-SQLite plaintext and any SQLite check whose result is not exactly `ok`.
7. Protect input/output/report/certificate/tally paths from collisions, symlink traversal and accidental overwrite. Require explicit overwrite authorization.

### P1 — Must be completed before accepting the reader as robust

8. Add controlled error handling and deterministic exit-code/stage mapping; do not leak raw Python tracebacks as the user-facing result.
9. Add explicit handling for plaintext shorter than four bytes and every raw V3 header boundary.
10. Correct certificate PEM terminator parity; test 472-byte certificate transformation end-to-end and assert RSA-2048 key size.
11. Replace or harden the custom LZ4 decoder; test all malformed length/offset and expansion cases.
12. Use properly escaped SQLite URI handling or another safe read-only open strategy; validate on Windows and Linux.
13. Stage and atomically write both SQLite output and JSON report; guarantee cleanup on every exception.
14. Harden `fetch_sample.py`: HTTP status, token syntax, size limit, checksum-before-write, no-clobber by default, temporary download and atomic promotion.

### P2 — Evidence and release hygiene

15. Re-run the exact same code on Windows and Linux with pinned, current dependencies; record Python, cryptography, SQLite and LZ4 versions and wheel/platform details.
16. Preserve a source attribution/license record for the Python implementation and LibConeshell reference; keep PCRCalculator/MZQ source and proprietary Cygames DLL out of the implementation.
17. Keep the full CDB bytes and tally out of the public repository unless redistribution permission is established; hashes and deterministic vectors are sufficient for audit metadata.
18. Reconcile all 2,030 SQL exports with the 2,024 hashed tables; do not state that table inventory is complete until the six named files are accounted for.
19. Separate “synthetic parser tests passed”, “real sample researcher-reported”, “independently replayed binary”, and “retail game acceptance” as different evidence statuses in project documentation.

---

## 10. Final verdict and explicit status

| Claim | Audit status |
|---|---|
| V3 magic and 316-byte raw header boundary | **SOURCE-VERIFIED** |
| Four transform constants and 16-byte V3 preprocessing key | **SOURCE-VERIFIED; Python logic matches by static comparison** |
| Nonce, AAD, tag, signature and ciphertext offsets | **SOURCE-VERIFIED; Python layout matches** |
| AES-GCM ciphertext-plus-tag handling | **SOURCE-VERIFIED; Python layout matches** |
| RSA 20-byte input and prehashed SHA-1 semantics | **SOURCE-VERIFIED; Python does not double-hash** |
| Certificate-to-PEM transform | **PARTIAL SOURCE PARITY; final-byte trim differs and has no test** |
| Decompression length signedness | **MISMATCH; Python unsigned, reference signed** |
| LZ4 memory safety | **NOT ACCEPTABLE; no output bound or ratio limit** |
| CLI hash/RSA/SQLite exit outcomes | **NOT ACCEPTABLE; multiple fail-open paths return 0** |
| Path collision/overwrite/symlink/atomic-write safety | **NOT ACCEPTABLE; controls absent** |
| Eight synthetic tests | **TESTS INSPECTED; Qwen reports 8 passed; not independently rerun** |
| Windows runtime compatibility | **NOT VERIFIED; reported execution environment was Linux** |
| Windows `0003.cdb` input/output hashes | **QWEN-REPORTED only** |
| Exact-binary reproduction by this reviewer | **NOT PERFORMED** |
| `0004.cdb` or `.sig` interpretation | **NOT ADDRESSED; remains unknown** |
| CDB writer / game runtime acceptance | **NOT IMPLEMENTED / NOT TESTED** |

**Final decision: REJECT FOR INTEGRATION IN ITS CURRENT FORM; RETAIN AS A RESEARCH PROTOTYPE.** The cryptographic V3 layout is promising and mostly correct, but current CLI behavior can label unverified or invalid output as successful, and the decoder/file system handling is not safe enough for a desktop tool. Close all P0 items and add the P1 tests before requesting a new integration review.

**No code was implemented or modified in Kyouka-Asset-Explorer-Beta. No CDB writer was created. No `0004` format was inferred. No exact Windows CDB or tally was assumed to be available.**

---

## References

1. Qwen Python implementation and test suite: [`2Qwen.txt`](https://github.com/ImaterialC/Kyouka-Reference/blob/main/2Qwen.txt), especially lines 14–229 (reader/CLI), 396–444 (tests), and 604–638 (sample fetch helper).
2. Proposed integration architecture: [`2neon.txt`](https://github.com/ImaterialC/Kyouka-Reference/blob/main/2neon.txt).
3. Prior source-level audit: [`Coneshell_V3_Independent_RedTeam_Validation.md`](https://github.com/ImaterialC/Kyouka-Reference/blob/main/Coneshell_V3_Independent_RedTeam_Validation.md).
4. Pinned V3 source: [`ConeshellV3.cs`](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV3.cs#L96-L185).
5. Pinned shared VFS, RSA, GCM, LZ4 and public-key derivation source: [`ConeshellV2.cs`](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV2.cs#L298-L383).
6. Cryptography `Prehashed` semantics: [cryptography documentation](https://cryptography.io/en/48.0.0/hazmat/primitives/asymmetric/utils/).
7. SQLite `quick_check`/`integrity_check`: [SQLite PRAGMA documentation](https://www.sqlite.org/pragma.html).
8. SQLite URI path encoding: [SQLite URI filenames documentation](https://www.sqlite.org/uri.html).
9. Public 10071800 SQL export tree: [`esterTion/redive_master_db_diff` commit `3253b6b85f1cbccc61602fba174b51f1c05b7c3f`](https://github.com/esterTion/redive_master_db_diff/tree/3253b6b85f1cbccc61602fba174b51f1c05b7c3f).

*End of report.*
