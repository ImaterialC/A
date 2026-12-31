# Independent Red-Team Validation of Coneshell V3

**Project:** Kyouka Asset Explorer  
**Target:** Princess Connect! Re:Dive JP Master Data CDB  
**Project baseline:** `main`, application version **1.0.45**  
**Baseline commit:** [`20359c6f6011480fbd0b380a764c10cd72c5f7b5`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/20359c6f6011480fbd0b380a764c10cd72c5f7b5)  
**Synthesis reviewed:** [`docs/research/CDB_10071800_RESEARCH_SYNTHESIS.md`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/20359c6f6011480fbd0b380a764c10cd72c5f7b5/docs/research/CDB_10071800_RESEARCH_SYNTHESIS.md)  
**Audit date:** 3 December 2026  
**Reviewer:** GPT-6 — Independent Reverse-Engineering Red-Team Reviewer

---

## 1. Executive verdict

### Overall result

**The reported Coneshell V3 route for `masterdata_master_0003.cdb` is technically plausible and strongly supported by pinned source code, but Qwen1's specific Windows 10071800 binary result is not independently validated in this audit.** The exact Python script, its pinned dependencies, test vectors, and the Windows CDB bytes are not present in the current Kyouka repository or this review context.

The source audit supports the broad sequence Qwen reports: V3-specific header preprocessing, a derived AES-128-GCM key, authenticated decryption, a four-byte decompression-length prefix, and optional embedded RSA signature verification. There are, however, two details a Python port must get exactly right:

1. **The VFS AES key is derived from constants in the CDB header, not from the 524-byte tally's X25519 key or 20-byte version key.** The tally supplies a 472-byte certificate used to derive the RSA verification public key. Its X25519/version-key fields belong to the separate Coneshell message protocol.
2. **The RSA input is not passed to `RSA.VerifyHash` as ordinary message data.** LibConeshell constructs a 20-byte value as `GCM tag || little-endian (ciphertext_length - 4)` and passes it directly to `.NET RSA.VerifyHash(..., SHA1, PKCS1)`. `VerifyHash` expects an already-computed hash value. A Python port that computes `SHA1(tag || length)` and then verifies that digest is not equivalent to the inspected source.

The `0004.cdb` and `0004.cdb.sig` claims remain unvalidated at the binary level. A 256-byte manifest size does not establish a signature algorithm or a relationship to the embedded V3 signature. The reported `0004` magic, if accurate, is not the V3 VFS magic at offset zero, but it does not identify the format as Coneshell V4.

### Findings at a glance

| Topic | Assessment | Status |
|---|---|---|
| Kyouka baseline and synthesis location | Verified at commit `20359c6...`; application version 1.0.45 | **CONFIRMED** |
| V3 VFS header and preprocessing exist in LibConeshell | Directly observed in pinned source | **VERIFIED BY SOURCE ONLY** |
| Native wrapper contains matching V3 header transformation | Directly observed; it delegates VFS operations to a proprietary DLL | **VERIFIED BY SOURCE ONLY** |
| AES-GCM key, nonce, AAD, tag and ciphertext boundaries | Directly recoverable from the pinned reader | **VERIFIED BY SOURCE ONLY** |
| RSA signature construction and `VerifyHash` semantics | Directly recoverable from source and Microsoft API documentation | **VERIFIED BY SOURCE ONLY** |
| Qwen Windows input/output hashes and successful decryption | Present in the synthesis as Qwen's report; not re-run | **RESEARCHER-REPORTED** |
| Qwen RSA verification result | Reported; exact script and bytes unavailable | **RESEARCHER-REPORTED** |
| PCRCalculator independently proves RSA verification | Incorrect: its RSA verification block is commented out | **INCORRECT / UNSUPPORTED** |
| `0004` first-four-byte magic | Qwen-reported only | **RESEARCHER-REPORTED** |
| Detached `.sig` purpose | Not established | **UNKNOWN** |
| `2,024` hashed SQL exports are the complete table inventory | Incomplete as written: the same 10071800 SQL tree also has six named SQL exports | **INCORRECT / UNSUPPORTED** as a complete inventory |
| Full-table equality / byte-identical SQLite output | Not demonstrated | **UNKNOWN** |
| Game acceptance of a modified CDB | No retail runtime test | **UNKNOWN** |

**No test in this audit is labelled INDEPENDENTLY REPRODUCED.** That status is reserved for a successful execution against the exact Qwen input bytes, with hashes matching Qwen's reported hashes.

---

## 2. Scope, repository baseline, and evidence limits

The Kyouka `main` branch at the reviewed baseline points to commit `20359c6f6011480fbd0b380a764c10cd72c5f7b5`. Its commit message explicitly records CDB 10071800 research and application version 1.0.45. The named synthesis file is present at that commit.

The recursive Kyouka repository tree at this commit contains the synthesis document, but no Qwen1 executable Python script, script dependency lock, Qwen test-vector file, or actual CDB sample. The synthesis itself says the exact script was not checked in and calls for it before treating the output as a reproducible conformance baseline.

### Evidence labels used

- **CONFIRMED** — verified directly in an accessible repository artifact or independently inspected data source.
- **VERIFIED BY SOURCE ONLY** — the source code unambiguously implements the described behavior, but this audit did not execute it against the current game binary.
- **INDEPENDENTLY REPRODUCED** — executed against the same input bytes and independently matched the reported outputs. None of the current CDB claims reaches this level.
- **RESEARCHER-REPORTED** — reported by Qwen or the synthesis, without independent replay here.
- **HYPOTHESIS** — plausible interpretation requiring a discriminating experiment.
- **UNKNOWN** — evidence is insufficient to decide.
- **INCORRECT / UNSUPPORTED** — contradicted by inspected evidence or not justified by the evidence provided.

### What was not available

1. Qwen's exact Python source file and full command line.
2. Exact Python and package versions, including the AES-GCM and LZ4 implementations.
3. Qwen's intermediate values: parsed header fields, generated AES key, nonce, AAD, tag, signature input, and derived RSA public key.
4. Windows `10071800` `0003.cdb` bytes matching SHA-256 `6d93bf48...`.
5. Windows `10071800` `0004.cdb` and companion `.sig` bytes.
6. Qwen's decoded SQLite database and its full schema/row comparison output.
7. A live retail-client test of a modified database.

Accordingly, no reported SHA-256 was recomputed, no CDB was parsed, and no AES-GCM/RSA/LZ4 test was executed against the current game bytes.

---

## 3. Coneshell V3 source audit

### 3.1 Pinned implementation and test coverage

Primary source: [LukeFZ/LibConeshell](https://github.com/LukeFZ/LibConeshell), pinned commit [`d73320b1183b6e6b7c5535734f0498bbcc7dc0e1`](https://github.com/LukeFZ/LibConeshell/commit/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1), 16 June 2025.

Relevant source paths:

- [`LibConeshell/ConeshellV2.cs`](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV2.cs), especially VFS code around lines 266–370.
- [`LibConeshell/ConeshellV3.cs`](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV3.cs), especially `FromTally` lines 12–28, VFS magic and `DecryptVfs` lines 96–140, and `PreprocessVfs` lines 143–214.
- [`LibConeshell.Test/ConeshellV3Tests.cs`](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell.Test/ConeshellV3Tests.cs).

**VERIFIED BY SOURCE ONLY — V3 has a distinct VFS magic.** `ConeshellV2` uses VFS magic `0x02007ADA` (`ConeshellV2.cs:266`); `ConeshellV3` overrides it with `0x03007ADA` (`ConeshellV3.cs:96`). With the code's little-endian `ReadUInt32()`, the expected V3 bytes at offset zero are `DA 7A 00 03`. This is a VFS header, not the message-protocol magic `0x0300DEC0`.

**Test coverage caveat:** the pinned V3 test file tests message request/response operations and message compression/round trips. It does not contain a V3 `DecryptVfs` fixture, actual CDB sample, RSA VFS-signature fixture, or VFS AES-GCM tamper test. Thus the implementation is inspectable, but the repository's own V3 test suite does not independently validate the current CDB reader path.

### 3.2 Tally structure: three fields with different jobs

`ConeshellV3.FromTally()` requires exactly 524 bytes (`ConeshellV3.cs:12–28`) and slices them as follows:

| Tally byte range | Length | Source interpretation | Use in inspected implementation |
|---|---:|---|---|
| `[0x000, 0x1D8)` | 472 | VFS certificate material | Used to derive RSA public key for VFS signature verification |
| `[0x1D8, 0x1F8)` | 32 | X25519 public key, byte-reversed before construction | Used by message/request key exchange, not by `DecryptVfs` |
| `[0x1F8, 0x20C)` | 20 | V3 version key | Used by message-protocol `DeriveDeviceSecret`, not by VFS AES-key preprocessing |

The distinction is important. The V3 message derivation (`ConeshellV3.cs`, `DeriveDeviceSecret`) combines the X25519 shared secret, device UDID, and version key. `DecryptVfs()` does not call that method, does not compute an X25519 shared secret, and does not consume the V3 version key to derive its AES-GCM key. In the inspected VFS route, it uses the 472-byte certificate only when RSA signature verification is enabled.

**Correction required:** describing the CDB VFS AES key as being derived from the tally's X25519 key or `versionKey` is **INCORRECT** for this source implementation. The tally convenience constructor packages several protocol materials together; that does not mean all of them participate in VFS decryption.

### 3.3 V3 preprocessing sequence

`ConeshellV3.DecryptVfs()` (`ConeshellV3.cs:101–140`) performs these stages:

1. If RSA verification is requested, require the 472-byte VFS certificate.
2. Read and validate VFS magic `0x03007ADA`.
3. Run `PreprocessVfs()` on the bytes after the four-byte magic.
4. If RSA verification is requested, derive the public key from the certificate.
5. Pass the transformed data to the shared V2 `DecryptVfsInternal()` routine with `headerOffset: 4`.

The raw V3 header fields read by `PreprocessVfs()` are:

```text
offset 0x00  4 bytes    V3 VFS magic (DA 7A 00 03)
offset 0x04  8 bytes    transform constant 1 (big-endian u64)
offset 0x0C  8 bytes    transform constant 2 (big-endian u64)
offset 0x14  4 bytes    GCM AAD word 1
offset 0x18  8 bytes    transform constant 3 (big-endian u64)
offset 0x20  8 bytes    transform constant 4 (big-endian u64)
offset 0x28  4 bytes    GCM AAD word 2
offset 0x2C 16 bytes    GCM tag
offset 0x3C 256 bytes   embedded RSA signature
                           remainder: ciphertext
```

The source reads the four transform constants as big-endian 64-bit values. It uses the constant `0x5851F42D4C957F2D` in two related 64-bit state-update loops. Sixteen bytes are generated by XORing two 32-bit rotate-derived outputs, with state transitions performed by `InternalVfsPreprocessLoop()` (`ConeshellV3.cs:143–214`).

The transformation then builds the common decoder's expected header layout:

```text
GCM AAD word 1 (4 bytes)
derived AES key (16 bytes)
GCM nonce/IV (16 bytes)
GCM AAD word 2 (4 bytes)
GCM tag (16 bytes)
embedded RSA signature (256 bytes)
ciphertext
```

It does this by copying the original four-byte AAD word 1 into the beginning of the processed buffer and writing the 16-byte generated transform array immediately after it. The remaining raw bytes starting at the original offset `0x18` supply the nonce, AAD word 2, tag, signature, and ciphertext in the shared decoder's expected positions.

**VERIFIED BY SOURCE ONLY — the V3 preprocessor is not a standard “V3 key from tally” routine.** It is a header-field transform that derives a 16-byte GCM key from the four 64-bit constants embedded in the CDB itself. The certificate is used later for RSA verification.

### 3.4 AES-GCM parameters and payload boundaries

The shared decoder is `ConeshellV2.DecryptVfsInternal()` (`ConeshellV2.cs:298–365`). V3 calls it after preprocessing with a four-byte header offset because the magic has already been removed.

Observed source behavior:

| Item | Source behavior |
|---|---|
| AES key | 16 bytes (AES-128), generated by V3 preprocessing |
| GCM nonce/IV | 16 bytes read from the transformed header |
| GCM tag | 16 bytes; the source sets tag length from `gcmTag.Length * 8` (128 bits) |
| AAD | 8 bytes: `BitConverter.GetBytes(gcmAdd1)` concatenated with `BitConverter.GetBytes(gcmAdd2)` |
| Ciphertext | Bytes after the full 316-byte raw VFS header |
| GCM API input | `ciphertext || tag`; the code appends the stored tag to the ciphertext buffer before `DoFinal()` |
| GCM authentication | `gcm.DoFinal(...)`; source comment explicitly says this verifies the tag |
| Plaintext prefix | First four bytes interpreted as a little-endian signed 32-bit decompressed-length field |
| Compression | Nonzero length invokes `LZ4Codec.Decode()` on the remainder; zero length returns the remainder uncompressed |

The size arithmetic is consistent across V2 and V3:

- Full raw VFS header = `4 + 4 + 16 + 16 + 4 + 16 + 256 = 316` bytes.
- V3 passes a buffer with the four-byte magic removed, so the shared routine receives `headerOffset=4` and uses a 312-byte transformed-header size.
- The resulting ciphertext length is therefore `raw_file_length - 316`.

**Python-port requirements:**

- Preserve the 16-byte nonce. Do not silently replace it with a 12-byte nonce.
- Build the AAD as two little-endian 32-bit words on the Windows/x86 path inspected here. The transform constants are big-endian, but the AAD words are reconstructed using `BitConverter.GetBytes`.
- Preserve the tag/ciphertext boundary exactly. The signature is also in the header; it is not part of the GCM ciphertext.
- Use an LZ4 **block** decoder compatible with `LZ4Codec.Decode`, not an LZ4 frame decoder, unless Qwen demonstrates otherwise with a test vector.
- Treat a failed GCM `DoFinal()`/authentication as a hard failure. Do not emit a plaintext file from a tag-failed path.

**Robustness caveat:** the source validates the common decoder's minimum header size, but V3 preprocessing performs its 64-bit reads and buffer rewrites before that common size check. A defensive independent port should add explicit V3 preprocessor length checks and normalize malformed/truncated input to controlled parse errors. The script must not rely on arbitrary Python exceptions as its validation contract.

### 3.5 Embedded RSA publisher-signature verification

The embedded signature is parsed by `DecryptVfsInternal()` as `ReadBytes(0x100)` (`ConeshellV2.cs:306–313`). This is a 256-byte field inside the CDB, between the GCM tag and ciphertext.

For V3, the public key is derived in `ConeshellV3.DecryptVfs()` (`ConeshellV3.cs:115–137`):

1. Read the 472-byte certificate from the tally.
2. Skip its first four bytes.
3. Read two big-endian 64-bit transform constants.
4. Derive the seed/add values for `DeriveVfsPublicKey()`.
5. Read `0x1C4 / 4 = 113` 32-bit encoded-key words (452 bytes).
6. Run the LCG/rotate/XOR transform in `ConeshellV2.DeriveVfsPublicKey()` (around lines 368–384) to produce a PEM-formatted public key string.
7. Import the PEM with `RSA.ImportFromPem()`.

The shared VFS decoder constructs:

```csharp
var signedData = gcmTag.Concat(BitConverter.GetBytes(encryptedLength - 4)).ToArray();
var sigResult = rsa.VerifyHash(
    signedData,
    signature,
    HashAlgorithmName.SHA1,
    RSASignaturePadding.Pkcs1);
```

This is in `ConeshellV2.cs:326–332`.

**Critical cryptographic interpretation:** Microsoft's API documentation says `RSA.VerifyHash()` verifies a signature against a hash value that has already been computed. It is not the API that hashes arbitrary message bytes; that behavior belongs to `VerifyData()`. See [Microsoft Learn — RSA.VerifyHash](https://learn.microsoft.com/en-us/dotnet/api/system.security.cryptography.rsa.verifyhash?view=net-10.0).

Therefore, the source passes a 20-byte value directly as the SHA-1 hash value:

```text
16-byte GCM tag || 4-byte little-endian (ciphertext_length - 4)
```

Do **not** describe the inspected source as `SHA1(GCM_tag || length)` unless a matching signer implementation or a real verification vector proves that extra hashing occurs. A Python implementation should use a prehashed SHA-1 verification path (or an exactly equivalent PKCS#1 v1.5 DigestInfo construction), not a convenience `verify(data, SHA1)` call that hashes the 20 bytes again.

The code requests RSA PKCS#1 v1.5 with a SHA-1 digest identifier. The raw field is 256 bytes. Qwen reports RSA-2048; a 256-byte signature is consistent with a 2048-bit RSA modulus, but the actual certificate/public-key size and a successful signature verification remain **RESEARCHER-REPORTED** until the tally, script, and CDB are available for replay.

### 3.6 RSA and AES-GCM are separate checks

The source verifies RSA first when `skipVerification == false`, then performs AES-GCM authentication. These checks have different roles:

- **RSA signature:** checks the publisher-authentication claim represented by the embedded signature.
- **AES-GCM tag:** checks authenticated decryption against the key, nonce, AAD, and ciphertext.

The V3 method allows `skipVerification=true`. This bypasses the RSA certificate requirement and RSA check, but it does not bypass AES-GCM authentication: the shared decoder still calls GCM `DoFinal()`.

Consequences for Qwen's script and report:

- Report RSA and GCM outcomes separately.
- If RSA verification is skipped, report `RSA_SIGNATURE=NOT_CHECKED`, never `VALID`.
- A signature-only bit flip should make RSA fail while leaving GCM authentication able to succeed, because the embedded RSA field is not part of the GCM ciphertext/AAD buffer.
- A ciphertext/tag/AAD/nonce/key alteration should fail GCM unless all dependent authenticated values are coherently regenerated. A changed signature alone should not be used as the GCM tamper test.

---

## 4. Cross-checks against other implementations

### 4.1 PCRCalculator — useful 0003 route evidence, but not RSA validation

Repository: [cc004/PCRCalculator](https://github.com/cc004/PCRCalculator), pinned commit [`8dfb8221512fc6a6101b57940ffa2905c134962b`](https://github.com/cc004/PCRCalculator/commit/8dfb8221512fc6a6101b57940ffa2905c134962b), 29 November 2026.

Relevant files:

- [`Assets/Scrips/ConeshellV2.cs`](https://github.com/cc004/PCRCalculator/blob/8dfb8221512fc6a6101b57940ffa2905c134962b/Assets/Scrips/ConeshellV2.cs#L64-L122)
- [`Assets/Scrips/ConeshellV3.cs`](https://github.com/cc004/PCRCalculator/blob/8dfb8221512fc6a6101b57940ffa2905c134962b/Assets/Scrips/ConeshellV3.cs#L15-L136)
- [`Assets/Scrips/AssetManager.cs`](https://github.com/cc004/PCRCalculator/blob/8dfb8221512fc6a6101b57940ffa2905c134962b/Assets/Scrips/AssetManager.cs#L421-L434)
- [`Assets/Scrips/Elements/MasterDataManager.cs`](https://github.com/cc004/PCRCalculator/blob/8dfb8221512fc6a6101b57940ffa2905c134962b/Assets/Scrips/Elements/MasterDataManager.cs#L1477-L1481)
- [Repository license](https://github.com/cc004/PCRCalculator/blob/8dfb8221512fc6a6101b57940ffa2905c134962b/LICENSE)

**VERIFIED BY SOURCE ONLY — its JP `ResolveDatabase()` specifically resolves `a/masterdata_master_0003.cdb`, creates `ConeshellV3.FromTally(...)`, and calls `DecryptVfs()`** (`AssetManager.cs:421–434`). Decompiled game source in the same repository routes the same resource name through `OpenCustomVFS("manifest/master.mdb", ...)` (`MasterDataManager.cs:1477–1481`). This supports the `0003` Master DB role.

**INCORRECT / UNSUPPORTED — PCRCalculator does not prove RSA signature verification.** Its shared V2 VFS decoder has the entire RSA `VerifyHash` block commented out (`ConeshellV2.cs:90–100`). `gcm.DoFinal()` remains active (`ConeshellV2.cs:104–111`), so AES-GCM authentication is still performed. Calling `DecryptVfs(encrypted)` with the default `skipVerification=false` does not restore the commented RSA code.

**Licensing restriction:** PCRCalculator's repository uses the custom **MZQ Noncommercial and Source-Sharing License 1.0**, not MIT. It explicitly restricts commercial use and imposes source-sharing obligations. Use it as a read-only research reference; do not copy its code, hard-coded tally, or decompiled game code into Kyouka without separate license and rights review.

### 4.2 Native `Coneshell_call` — independent V3 preprocessor corroboration; proprietary DLL boundary

Repository: [esterTion/unity-texture-toolkit](https://github.com/esterTion/unity-texture-toolkit), pinned commit [`138aa6a9bda38a98dc247942cfb4ab1d4026619f`](https://github.com/esterTion/unity-texture-toolkit/commit/138aa6a9bda38a98dc247942cfb4ab1d4026619f).

Relevant file: [`redive/Coneshell_call/main.cpp`](https://github.com/esterTion/unity-texture-toolkit/blob/138aa6a9bda38a98dc247942cfb4ab1d4026619f/redive/Coneshell_call/main.cpp#L71-L215).

The wrapper independently contains the same style of V3 preprocessing:

- It declares native function pointers for `Pack`, `OpenCustomVFS`, and other operations around lines 79–85.
- In the `-cdb` mode, it detects `cdb[3] == 3` and performs the 64-bit transform over the header constants around lines 100–174.
- It copies the original AAD word into the normalized header, writes the 16-byte derived buffer, and changes the version byte from 3 to 2 before passing the bytes to the native VFS (`lines 167–178`).
- It calls `OpenCustomVFS()` and writes the extracted MDB bytes from the returned VFS structure (`lines 178–185`).

This is meaningful independent source corroboration that the V3 preprocessor transforms the header for the V2 common/native VFS path. It is not an independent clean-room decryptor because the wrapper delegates the actual VFS operation to the Cygames DLL.

**Not a writer:** although a pointer named `Pack` is declared, the `-cdb` path does not call it. The path returns immediately after writing the plaintext database around line 185; the SQLite-backup block below that return is unreachable in this mode. A declared `Pack` pointer is not a demonstrated CDB writer.

**Licensing restriction:** the wrapper repository's MIT license covers its source, not the separately loaded `coneshell.dll`. The wrapper comments identify that DLL as Cygames code. Do not bundle or redistribute the proprietary DLL or the old compressed DLL archives.

### 4.3 Reader test coverage and dependency boundary

The pinned LibConeshell V3 tests cover request/response message round trips and message compression, not CDB/VFS parsing. Its project file references `BouncyCastle.Cryptography 2.6.1` and `K4os.Compression.LZ4 1.3.8`; those packages have their own license notices. LibConeshell itself has an MIT `LICENSE.txt` at the pinned commit.

The key conclusion is not that LibConeshell has a fully validated present-day CDB reader, but that its VFS implementation is explicit and can be audited at source level. A future implementation should reproduce its behavior from the documented algorithm and lawful dependencies, not copy PCRCalculator code or ship the Cygames DLL.

---

## 5. Qwen1 Windows 10071800 `0003.cdb` claims

The current Kyouka synthesis records Qwen1's reported values at lines 56–78. These values are **RESEARCHER-REPORTED**, not independently reproduced here:

| Item | Qwen1 report | Red-team assessment |
|---|---|---|
| Windows input size | 30,506,739 bytes | Not re-measured; keep Windows platform identity distinct from iOS/Android |
| Input MD5 | `94cbee8de322e37c14764107de642741` | Not recomputed; Windows manifest row was not independently fetched here |
| Input SHA-256 | `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` | Not recomputed; exact input bytes unavailable |
| Header magic | `DA 7A 00 03` | Matches LibConeshell V3 VFS magic byte order, but actual bytes are not available to this reviewer |
| Decrypted size | 112,132,096 bytes | Not reproduced |
| Output SHA-256 | `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d` | Not recomputed; exact output unavailable |
| SQLite quick check | `ok`; 4096-byte pages; 27,376 pages | Reported; structurally plausible because `4096 × 27,376 = 112,132,096`, but not reproduced |
| Embedded RSA signature | RSA-2048 / PKCS#1 v1.5 / SHA-1 reported valid | Algorithm family is consistent with source; actual key size and verification result remain unverified |
| Table count | 2,024 hashed `v1_...` tables plus `sqlite_stat1` | Incomplete relative to the current public SQL export tree; see Section 6 |
| Table comparison | 13 row-count matches; full-table comparison incomplete | Row-count matches do not establish row equality or provenance |

### 5.1 What currently corroborates Qwen

- The source-level V3 algorithm is real and the V3 magic matches the reported `DA 7A 00 03` bytes.
- PCRCalculator's recent JP tool source uses V3 `DecryptVfs()` specifically for `masterdata_master_0003.cdb`.
- Its decompiled game-source file name maps `masterdata_master_0003.cdb` to `manifest/master.mdb`.
- The current 10071800 manifest snapshot lists `0003`, `0004`, and a `0004.sig` companion.
- Qwen's reported output page arithmetic is internally consistent: 27,376 pages at 4,096 bytes each equals the reported 112,132,096-byte output.

These points make the experiment plausible. They do not prove Qwen used the correct endianness, GCM nonce/AAD, raw-block LZ4 behavior, or prehashed RSA semantics.

### 5.2 What would falsify or weaken the Qwen result

- The input SHA-256 does not match the exact downloaded Windows CDB bytes.
- The script computes `SHA1(tag || length)` instead of verifying the 20-byte value directly as a precomputed SHA-1 hash, contrary to the pinned source.
- The script silently uses a 12-byte nonce, big-endian AAD words, or an LZ4 frame decoder.
- The script reports RSA as verified when its code path skips RSA, uses PCRCalculator's commented-out path, or catches a verification error and continues.
- The script outputs SQLite after GCM authentication failure or after an invalid decompression result.
- The output hash changes when run again on identical input and dependency versions.
- The output validates only selected rows/counts but not a reproducible full-table comparison.

---

## 6. Database comparison and table-inventory challenge

### 6.1 The 10071800 SQL export tree is not only 2,024 files

I independently inspected the recursive tree for [`esterTion/redive_master_db_diff`](https://github.com/esterTion/redive_master_db_diff/tree/3253b6b85f1cbccc61602fba174b51f1c05b7c3f) at the same 10071800 snapshot commit used by the synthesis.

**CONFIRMED:** the non-truncated recursive tree contains:

- **2,024** files matching `v1_*.sql`;
- **6** additional named `.sql` table exports;
- **2,030** `.sql` exports in total.

The six named files are:

| SQL file | Observed content | INSERT rows |
|---|---|---:|
| [`visual_customize.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/visual_customize.sql) | Title/profile/movie/voice visual customization values and time windows | 38 |
| [`voice_group.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/voice_group.sql) | Voice-group IDs, Japanese group names, unit IDs | 390 |
| [`voice_group_chara.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/voice_group_chara.sql) | Character-group mappings and unit IDs | 311 |
| [`vote_data.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/vote_data.sql) | Vote schedule and story IDs | 1 |
| [`vote_info.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/vote_info.sql) | Japanese vote titles/help text | 3 |
| [`vote_unit.sql`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/vote_unit.sql) | Vote IDs, unit IDs, rarity | 55 |

These are ordinary domain tables with `CREATE TABLE` statements and meaningful rows. They are not SQLite planner-statistics tables. `sqlite_stat1`, by contrast, is an SQLite statistics table and should be reported separately from game Master Data.

**Correction:** the phrase “2,024 tables plus `sqlite_stat1`” may be accurately describing the count of *hashed* `v1_` tables, but it is not a complete inventory of the public 10071800 SQL export tree. Qwen should check whether its decrypted output also contains the six named tables. If it truly contains only 2,024 game tables plus `sqlite_stat1`, that is a discrepancy requiring explanation.

The SQL export tree is not itself the original CDB binary. Its presence alongside the manifest does not establish byte-for-byte provenance from the exact Windows `0003.cdb` file. It is source evidence about the published 10071800 SQL dataset, not a substitute for the missing CDB-to-SQLite replay.

### 6.2 Similarity levels must not be conflated

The following claims are materially different:

1. **Matching row counts** — `COUNT(*)` is equal. This does not establish that any row's values match.
2. **Matching schema** — column count/order/types/constraints and relevant indexes match. This does not establish row equality.
3. **Exact record equality** — one or more complete tuples match, including types and values. This proves those records match, not that the complete table matches.
4. **Full-table equality** — every row matches with duplicate multiplicity accounted for. An order-insensitive multiset comparison is usually appropriate unless row order is a defined part of the data contract.
5. **Full database semantic equality** — all relevant tables, schema objects, indexes, triggers, views, and relevant metadata compare after a documented normalization policy.
6. **Byte-for-byte database equality** — SHA-256 of the SQLite files matches. This is stronger than semantic equality and may fail even for logically equivalent databases because page layout, freelists, write history, indexes, and SQLite metadata can differ.

Qwen reports 13 row-count matches and explicitly says the full-table comparison was not completed. That result is **not** evidence of full-table equality or binary provenance.

A few complete Japanese-text records matching SQL exports would be useful corroboration, but would still establish only those records. A SQL export and a CDB could also share common upstream data without the SQL files having been generated from the exact Windows CDB sample under test.

### 6.3 Required comparison protocol

When the actual output database is available:

- Record the complete table list, object types, `sqlite_master` entries, `PRAGMA table_info`, primary keys, indexes, and row counts.
- Separate the 2,024 hashed `v1_` tables, the six named tables, and SQLite auxiliary tables such as `sqlite_stat1`.
- Compare full row multisets for every matching table, not only counts or a few example rows. Preserve SQLite storage classes and NULL distinctions in the comparison.
- Record exact source SQL file path and hash for every table matched to a published SQL export.
- Run `PRAGMA quick_check` and `PRAGMA integrity_check`, but do not treat either as a semantic comparison against published SQL.
- If the claim is byte-identical SQLite output, compare the full file SHA-256. Do not infer it from equal file size, page count, or row counts.

---

## 7. `0004.cdb` and detached `.sig`

### 7.1 Manifest facts

The public iOS manifest snapshot at [`esterTion/redive_master_db_diff` commit `3253b6b85f1cbccc61602fba174b51f1c05b7c3f`](https://github.com/esterTion/redive_master_db_diff/commit/3253b6b85f1cbccc61602fba174b51f1c05b7c3f) contains:

```text
a/masterdata_master_0003.cdb,70030f0182609d42e5ed6981a2003c7c,09a0933e0a0055cd,every,30409188,
a/masterdata_master_0004.cdb,cb9938046b2f08303502fe1a3f177168,857a740bd1113507,every,112844800,
a/masterdata_master_0004.cdb.sig,3b049863334904e9cc6bfe7998eb768b,30abb23d2457dca9,every,256,
```

The previous 10071700 manifest snapshot lists only `masterdata_master_0003.cdb`; the 10071800 snapshot adds `0004` and `0004.cdb.sig`. This is **CONFIRMED as a manifest-layout change for the inspected snapshot**. It does not identify the second resource's payload format.

The synthesis gives platform-specific values for Windows and Android from Qwen's manifest retrieval. Those platform-specific hashes have not been independently fetched here. Keep iOS/Android/Windows identities separate; do not use the iOS MD5 as the Windows checksum.

### 7.2 Qwen's reported `0004` magic

The synthesis records that Qwen observed the first four bytes of Windows `0004.cdb` as `76 4E 6F B8`. This remains **RESEARCHER-REPORTED** because the bytes were not available for inspection.

If those bytes are correct, they do not equal the V3 VFS magic `DA 7A 00 03` or V2 VFS magic `DA 7A 00 02` at offset zero. That is sufficient to say the file should not be fed directly into the inspected V2/V3 VFS parser without understanding any outer wrapper or offset. It is not sufficient to identify the format as V4.

**Do not infer Coneshell V4 from the filename suffix `_0004`.** The LibConeshell README's V4 label refers to message-protocol support; the inspected `ConeshellV4.cs` does not provide a demonstrated V4 `DecryptVfs()`/CDB reader.

### 7.3 Detached `.sig` interpretation

**UNKNOWN:** the role of `masterdata_master_0004.cdb.sig` is not established.

The inspected V3 reader reads a 256-byte RSA signature from *inside the CDB header*. It does not request a separate `.sig` file in `DecryptVfs()`, and PCRCalculator's `0003` loader likewise fetches only `masterdata_master_0003.cdb` before calling V3 `DecryptVfs()`.

The existence of a separate 256-byte file is not enough to prove:

- it is RSA-2048 rather than another 256-byte object;
- it is a signature rather than a key, certificate fragment, digest container, or other metadata;
- it signs the complete `0004.cdb` bytes, a header, a manifest tuple, or another object;
- the client loads it, and if so, at what stage;
- its format or key is shared with the embedded V3 signature.

The V3 embedded signature and the separate 0004 `.sig` are two distinct observations and must remain separate until the `0004` client loading path and raw bytes are inspected.

---

## 8. Licensing and code-reuse boundaries

- **LibConeshell:** pinned repository includes an MIT `LICENSE.txt`. Its `LibConeshell.csproj` references `BouncyCastle.Cryptography 2.6.1` and `K4os.Compression.LZ4 1.3.8`; keep each dependency's license notice in any future lawful reuse.
- **PCRCalculator:** custom MZQ Noncommercial and Source-Sharing License 1.0. Do not copy its implementation, tally material, or decompiled game code into Kyouka. Treat it as source evidence only.
- **esterTion wrapper:** repository source is MIT-licensed, but its `Coneshell_call` loads a separate Cygames `coneshell.dll`. The wrapper's MIT license does not grant distribution rights to that DLL. Do not bundle it.
- **Qwen Python script:** its license and provenance are not yet known. Request that information along with the script before any code reuse.
- **Game samples/tally:** keep CDB bytes, decoded game data, and game-derived tally material outside public Kyouka artifacts unless the project obtains appropriate redistribution rights. Hashes and manifest metadata are sufficient for reproducibility records where the actual bytes cannot be redistributed.

---

## 9. Required Qwen script audit matrix

When Qwen provides the exact script, dependencies, and input bytes, audit the exact code path and run the following tests. Synthetic unit fixtures must be labelled as such and must never be presented as tests of a real game CDB.

| Test | Construction | Expected observation |
|---|---|---|
| Valid Windows V3 input | Exact Windows 10071800 input with reported SHA-256 | Input size/MD5/SHA-256 match; header parsed; RSA `VALID`; GCM `PASS`; decompression succeeds; SQLite checks succeed; output SHA-256 matches Qwen's report |
| Truncated magic | Cut at 0–3 bytes | Controlled parse failure; no output |
| Truncated V3 constants | Cut after magic and at each transform-constant boundary through byte 39 | Controlled parse failure; no unhandled index/buffer error or output |
| Truncated normalized VFS header | Raw V3 lengths that preprocess but remain below the 316-byte complete raw header | Controlled “too short”/parse failure; no output |
| Missing plaintext length prefix | Synthetic authenticated GCM plaintext shorter than four bytes | Controlled payload-format failure; no output |
| Invalid V3 magic | Change byte 0 or magic to V2/unknown | V3 parser rejects; it must not silently fall through to a different version |
| Altered preprocessing constants | Flip a bit in each of the four big-endian constants | Derived key changes; unchanged tag/ciphertext should fail GCM authentication |
| Altered AAD word | Change either four-byte AAD word while retaining tag/ciphertext | RSA check may remain valid if its signed 20-byte input is unchanged; GCM authentication must fail |
| Wrong GCM tag | Flip one tag bit | GCM authentication fails |
| Modified ciphertext | Flip one ciphertext bit without recomputing tag | GCM authentication fails |
| Invalid RSA signature while GCM remains valid | Flip only one byte of the embedded RSA signature | RSA reports `INVALID`; GCM still reports `PASS` because the signature field is not part of GCM ciphertext/AAD |
| Signature skipped | Run with explicit skip option | GCM is still evaluated; RSA reports `NOT_CHECKED`, never `VALID` |
| Invalid LZ4 payload | Synthetic test fixture with a valid GCM tag over a deliberately invalid raw LZ4 block | GCM passes, LZ4 fails cleanly; no truncated/partial database is reported as successful |
| Repeatability | Repeat exact same input and dependency versions | Exact same output SHA-256 and identical intermediate values |

### Required intermediate values

Qwen should expose, for the real input:

- Input path identity: TruthVersion, platform, manifest row, expected size, field-2 MD5, field-3 pool token.
- Input byte size, MD5, and SHA-256.
- Parsed raw V3 constants (with endianness identified), both AAD words, GCM nonce, stored tag, embedded signature, ciphertext offset and length.
- The 16-byte AES key derived by V3 preprocessing. If key disclosure is unsuitable for the public repo, provide it privately to the reviewer or provide a deterministic test harness that prints a comparison digest.
- The exact 8-byte AAD byte sequence.
- The 20-byte RSA prehash value (`tag || LE32(ciphertext_length - 4)`).
- Certificate-derived public key fingerprint and modulus size; do not publish secret/private material.
- RSA result and GCM result separately.
- Decrypted plaintext size, four-byte length prefix, LZ4 result/decoded size.
- Output SQLite size, SHA-256, `quick_check`, `integrity_check`, page size, page count, all table names, object types, and row counts.
- Python version and exact package versions, and the command line used.

### Independent replay acceptance rule

The report moves from **RESEARCHER-REPORTED** to **INDEPENDENTLY REPRODUCED** only if the same Windows input bytes are available and:

1. their SHA-256 equals Qwen's reported input SHA-256;
2. the exact script or a faithful independently implemented source-equivalent port runs successfully;
3. the output SHA-256 equals Qwen's reported output SHA-256;
4. RSA and GCM outcomes are separately evidenced; and
5. the mutation tests above demonstrate that the two authentication layers fail independently as expected.

If the exact binary is inaccessible, the result remains source-verified/researcher-reported even if synthetic unit tests pass.

---

## 10. Claims requiring correction or tighter wording

1. **“The tally derives the VFS AES key.” — INCORRECT for the inspected source.** The V3 preprocessor derives the AES key from four constants in the raw CDB header. The tally's certificate is for RSA public-key derivation; the X25519/version-key fields are message-protocol material.
2. **“The embedded signature is SHA1(GCM tag || length).” — INCORRECT if meant literally.** The source passes the 20-byte concatenation directly to `RSA.VerifyHash`, whose `hash` argument is an already-computed hash value. A second SHA-1 pass is not source-equivalent.
3. **“GCM authentication proves publisher authenticity.” — INCORRECT.** GCM tag validation and RSA signature verification are separate checks. Report each result independently.
4. **“PCRCalculator proves RSA signature verification.” — INCORRECT.** Its RSA verification block is commented out; it still performs GCM authentication.
5. **“The 256-byte `0004.cdb.sig` is the same signature used by V3.” — UNSUPPORTED.** V3 reads its 256-byte signature from inside the CDB. No evidence links the detached companion to that field.
6. **“`0004` means Coneshell V4.” — INCORRECT / UNSUPPORTED.** The suffix is only a resource filename. Qwen's reported magic is not the inspected V3 VFS magic, and V4 message-protocol support is not V4 CDB support.
7. **“The 2,024 `v1_` tables are the complete 10071800 table inventory.” — INCORRECT as a complete inventory of the published SQL export tree.** The same commit has 2,024 hashed exports plus six named SQL tables. Check whether Qwen's extracted DB contains the six named tables.
8. **“Thirteen matching table row counts establish database equality.” — INCORRECT.** Counts are weaker than schema equality, exact record equality, or full-table equality.
9. **“The output size equals the mirror size, therefore it is the same database.” — UNSUPPORTED.** Equal size/page count is not byte identity or provenance.
10. **“Qwen's experiment is independently reproduced.” — INCORRECT at present.** The script and exact Windows binary are not available in the reviewed repository/context, and no replay was executed here.
11. **“The retail game will accept/reject a modified CDB.” — UNKNOWN.** No actual modified file was tested in a retail runtime.

---

## 11. Recommended next experiments

Priority order:

1. **Obtain the exact Qwen Python script and dependencies.** Request a single runnable file or small source tree, full package lock/pip freeze, command line, and intermediate values. Require an explicit `rsa_verified`/`rsa_not_checked` result distinct from GCM.
2. **Replay the exact Windows input.** Acquire the exact 10071800 Windows `0003.cdb` from a network-capable machine; validate its size and field-2 MD5 against the Windows manifest, then compare SHA-256 to Qwen's `6d93...` input hash.
3. **Verify the prehash semantics first.** Use the derived public key and the exact 20-byte `tag || LE32(ciphertext_length - 4)` value as a precomputed SHA-1 hash, consistent with `RSA.VerifyHash`. Run a negative signature-only mutation while GCM remains valid.
4. **Verify the AES-GCM layout.** Dump key, 16-byte nonce, 8-byte AAD, 16-byte tag, ciphertext offset/length, and test negative mutations of AAD, nonce/key derivation input, tag, and ciphertext.
5. **Verify decompression separately.** Confirm the script uses a raw LZ4 block decoder and handles zero/nonzero output-size prefixes safely. Unit-test malformed LZ4 with a synthetic authenticated fixture, clearly separated from real-binary validation.
6. **Audit SQLite inventory.** Compare all 2,030 public SQL export tables, including six named tables, against Qwen's full `sqlite_master` inventory. Keep `sqlite_stat1` and other SQLite internals separate from game tables.
7. **Compare table content, not just counts.** Full-table multiset equality should be run for every table claimed as matched. Maintain a manifest from hashed source SQL filename to semantic table name and exact source row count.
8. **Inspect 0004 independently.** Acquire Windows `0004.cdb` and its companion `.sig`, hash each, inspect all header regions and any loader references, then test formats only after a defensible parser boundary has been identified. Do not try V2/V3 first merely because the filename is CDB.
9. **Find the actual retail load path for `0004`.** Determine whether it is passed to SQLite VFS, loaded as a separate resource, verified with the `.sig`, or handled by a new loader. Static name matches alone are not enough.
10. **Do not start a writer or Apply/Replace workflow.** A reader and a SQLite export do not establish a writer. Game runtime acceptance remains a separate experiment.

---

## 12. Final status and handoff

### Findings safe to carry into project planning

- **VERIFIED BY SOURCE ONLY:** the Coneshell V3 VFS reader and V3 header preprocessing are implemented in the pinned LibConeshell source.
- **VERIFIED BY SOURCE ONLY:** the V3 preprocessor derives a 16-byte AES-128-GCM key from raw CDB header constants, then routes the transformed header to a shared GCM/LZ4 decoder.
- **VERIFIED BY SOURCE ONLY:** the shared reader separates RSA signature verification from AES-GCM authentication; the RSA input is passed as a precomputed 20-byte hash value.
- **VERIFIED BY SOURCE ONLY:** PCRCalculator uses this route for `masterdata_master_0003.cdb`, but its inspected code does not enforce RSA verification.
- **VERIFIED BY SOURCE ONLY:** the native wrapper independently mirrors the V3 header transformation but relies on the proprietary Cygames DLL and exposes no demonstrated CDB writer.
- **CONFIRMED:** the public 10071800 iOS manifest lists both `0003`, `0004`, and a 256-byte `0004.sig`; the public SQL export tree has 2,024 hashed and six named table exports.
- **RESEARCHER-REPORTED:** Qwen successfully decrypted the exact Windows 10071800 `0003.cdb`, verified its embedded RSA signature, and produced the stated SQLite output hash.
- **UNKNOWN:** independent reproduction of that binary result, the meaning of `0004` and `.sig`, full table equality, and retail-client acceptance of any modified CDB.

### Project-level recommendation

Treat Qwen1 as a promising binary result that has not yet passed independent reproduction. Do not convert it into a Kyouka capability claim or implementation requirement until the exact script is audited and replayed against the identical Windows input bytes. Keep `0004` and `.sig` as separate unknowns. Do not infer writer feasibility or game acceptance from successful read-only V3 extraction.

**No repository files were modified. No PR was created. No PCRCalculator source was copied. No proprietary DLL or game data was bundled. No writer was implemented.**

---

## Evidence index

| Evidence | Pinned source / location | Status |
|---|---|---|
| Current Kyouka baseline | [commit `20359c6...`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/20359c6f6011480fbd0b380a764c10cd72c5f7b5) | CONFIRMED |
| Kyouka synthesis | [CDB_10071800_RESEARCH_SYNTHESIS.md](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/20359c6f6011480fbd0b380a764c10cd72c5f7b5/docs/research/CDB_10071800_RESEARCH_SYNTHESIS.md) | CONFIRMED as a record of reported results |
| LibConeshell V2/VFS | [ConeshellV2.cs](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV2.cs#L266-L370) | VERIFIED BY SOURCE ONLY |
| LibConeshell V3/VFS | [ConeshellV3.cs](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell/ConeshellV3.cs#L12-L214) | VERIFIED BY SOURCE ONLY |
| LibConeshell V3 tests | [ConeshellV3Tests.cs](https://github.com/LukeFZ/LibConeshell/blob/d73320b1183b6e6b7c5535734f0498bbcc7dc0e1/LibConeshell.Test/ConeshellV3Tests.cs) | CONFIRMED test scope; no VFS fixture observed |
| Microsoft `RSA.VerifyHash` semantics | [Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/api/system.security.cryptography.rsa.verifyhash?view=net-10.0) | CONFIRMED API semantics |
| PCRCalculator RSA block | [ConeshellV2.cs](https://github.com/cc004/PCRCalculator/blob/8dfb8221512fc6a6101b57940ffa2905c134962b/Assets/Scrips/ConeshellV2.cs#L64-L122) | VERIFIED BY SOURCE ONLY; RSA block commented |
| PCRCalculator `0003` loader | [AssetManager.cs](https://github.com/cc004/PCRCalculator/blob/8dfb8221512fc6a6101b57940ffa2905c134962b/Assets/Scrips/AssetManager.cs#L421-L434) | VERIFIED BY SOURCE ONLY |
| Native V3 wrapper | [Coneshell_call/main.cpp](https://github.com/esterTion/unity-texture-toolkit/blob/138aa6a9bda38a98dc247942cfb4ab1d4026619f/redive/Coneshell_call/main.cpp#L79-L185) | VERIFIED BY SOURCE ONLY; proprietary DLL dependency |
| 10071800 manifest | [`+manifest_masterdata.txt`](https://github.com/esterTion/redive_master_db_diff/blob/3253b6b85f1cbccc61602fba174b51f1c05b7c3f/%2Bmanifest_masterdata.txt) | CONFIRMED for inspected snapshot |
| Prior 10071700 manifest | [`+manifest_masterdata.txt`](https://github.com/esterTion/redive_master_db_diff/blob/7f3bbbb7eb129918ac492f5c18a136628b574149/%2Bmanifest_masterdata.txt) | CONFIRMED for inspected snapshot |
| Six named SQL tables | `visual_customize.sql`, `voice_group.sql`, `voice_group_chara.sql`, `vote_data.sql`, `vote_info.sql`, `vote_unit.sql` at [10071800 commit](https://github.com/esterTion/redive_master_db_diff/tree/3253b6b85f1cbccc61602fba174b51f1c05b7c3f) | CONFIRMED exports; not direct CDB binary provenance |
| Qwen Windows binary values | Kyouka synthesis, section 4 | RESEARCHER-REPORTED |
| Qwen `0004`/`.sig` observations | Kyouka synthesis, section 5 | RESEARCHER-REPORTED / UNKNOWN |

*End of report.*
