# GPT-6 Review — Coneshell V3 Hardened Research Package

**Review date:** 2026-12-04  
**Reviewed upload:** \`main\` at \`213cc58b169b1900dd80b2d7917c1529ecb0b158\`  
**Reviewed source blob:** \`coneshell_v3.py\` — \`7f147e7e589514693ac78b54ee804fc13f7a001b\`  
**Reviewed tests blob:** \`test_coneshell_v3.py\` — \`06cda48f9245278c36a5374716a282485036697e\`

## Disposition

**The uploaded revision is a substantial improvement, but Phase B is not yet accepted and Phase C is not authorized.**

The initial upload's 31-test Linux result was reproduced. Static source comparison found the main V3 cryptographic layout consistent with pinned \`LukeFZ/LibConeshell\` commit \`d73320b1183b6e6b7c5535734f0498bbcc7dc0e1\`. This review also found four implementation gaps in the uploaded revision; candidate fixes and regressions have been prepared in branch \`review/coneshell-v3-phase-b-gpt6-r1\`.

This document is not a claim of Windows validation, real-binary reproduction, or final independent approval of the revised branch. A separate reviewer must review the exact candidate head after CI.

## What checked out

- V3 magic and 316-byte raw header; ciphertext begins at byte 316.
- The 16-byte AES key is derived from the four big-endian header constants using the source's unsigned 64-bit transform; tally/certificate bytes are not AES inputs.
- The nonce is 16 bytes, AAD is the two little-endian header words (8 bytes), GCM tag is 16 bytes, and embedded RSA signature is 256 bytes.
- RSA input is exactly \`tag[16] || LE32(ciphertext_length - 4)\` and is passed to PKCS#1 v1.5 SHA-1 through \`Prehashed(SHA1)\`; it is not SHA-1 hashed again.
- V3 certificate derivation uses the 472-byte certificate, the source-derived seeds, little-endian certificate words, and the source's final-byte trim (\`result[..^1]\`). A 524-byte tally is reduced to its first 472 bytes.
- Signed little-endian Int32 payload prefix, bounded raw-LZ4 expansion, RSA/GCM separation, SQLite \`quick_check\`, bounded schema inventory, and explicit output staging are present.
- No UnityPy dependency, CDB writer, signer, repacker, \`0004.cdb\` reader, proprietary DLL, game CDB, tally, certificate, or private key is present.

The static parity review follows the pinned source's \`PreprocessVfs\`, \`InternalVfsPreprocessLoop\`, V3 certificate transform, and shared VFS RSA/GCM path. It does not substitute for a real V3 sample run.

## Findings in the uploaded revision

| ID | Severity | Finding | Candidate correction |
|---|---|---|---|
| GPT6-CDB-01 | P1 | The reported output SHA-256 was computed from the in-memory decoded buffer, not by reading back the staged file that would be promoted. A staged write/corruption mismatch could therefore go undetected by the hash gate. | Hash the actual staged file after SQLite validation; compare its byte count and SHA-256 before promotion. |
| GPT6-CDB-02 | P1 | Workspace checks happened after loading the whole input and used \`3 * input_size\` before AES-GCM, while the live path can hold raw bytes, ciphertext slice, AES input copy, and plaintext concurrently. A caller-supplied workspace cap could be exceeded before rejection. | Preflight a conservative \`4 * st_size\` estimate before reading and reject before AES when over budget. |
| GPT6-CDB-03 | P1 | The input path was opened before checking whether the final path was a regular file. Opening a FIFO in read mode can block before the later \`fstat\` rejection. The original path check also did not bind the opened handle to the inspected file identity. | \`lstat\`/regular-file check before open; use \`O_NOFOLLOW\` where available; compare path and descriptor identity plus size/timestamps across the read. |
| GPT6-CDB-04 | P1 | RSA/GCM/SQLite success could be labelled \`complete\` with no expected source identity at all, while \`manifest_integrity\` was reported as \`skipped\`. That does not establish that the tested file is the intended platform/TruthVersion CDN object. | \`complete\` now requires expected size, manifest MD5, and input SHA-256 to be supplied and match; incomplete identity can still produce an explicitly \`partial\` research extraction. |

All four corrections have been applied to the separate candidate branch and regression tests added. They are not yet merged into \`main\`.

## Validation performed

### Uploaded base revision

- ZIP integrity: passed.
- All seven entries listed in \`SHA256SUMS.txt\`: matched.
- Git blob identities for all ten package files: matched the uploaded ZIP contents.
- \`compileall\`: passed.
- \`pytest\`: 31 passed on Linux, Python 3.13.5, cryptography 46.0.4, SQLite 3.46.1.

### Additional decoder cross-check

The bounded LZ4 decoder was compared with the installed \`lz4.block\` implementation over 924 generated valid blocks, covering random/incompressible input, repeated data, patterned data, and lengths from 1 byte through 200,000 bytes including boundary sizes. All decoded bytes matched. This is an ad-hoc reviewer cross-check, not a committed test suite or retail-game sample.

### Candidate corrections

The candidate branch adds tests for staged-file hash readback, pre-read workspace rejection, incomplete identity status, and FIFO rejection. The local candidate run passed **35 tests** and \`compileall\` on Linux. Windows CI is being added separately; no Windows pass is claimed here.

## Remaining blockers before Phase B acceptance

1. **Independent certificate golden vector:** the package test helper constructs a synthetic certificate by applying the same transform in reverse. That is useful for internal round-trip testing but is not an independent certificate-transform vector. Add a fixed certificate and expected PEM/public-key fingerprint generated by the pinned C# source or another independent implementation.
2. **Windows execution:** run the exact candidate revision on \`windows-latest\`, including atomic no-clobber promotion, \`os.link\` behavior, reparse points/junctions, Unicode paths, and all tests.
3. **Real Windows CDB replay:** obtain the exact Windows TruthVersion \`10071800\` \`0003.cdb\` bytes and actual certificate/tally; independently verify size, manifest MD5, input SHA-256, RSA status, GCM authentication, SQLite \`quick_check\`, and output SHA-256. Qwen's values remain researcher-reported until this succeeds.
4. **SQL export reconciliation:** compare the complete SQLite schema and full row multisets against the 2,024 hashed SQL exports and six named exports. Preserve NULLs, SQLite storage classes, and duplicate multiplicity. Do not infer table identity from counts.
5. **Separate independent review:** another reviewer must inspect and test the exact candidate commit after the corrections and Windows CI, not the pre-correction upload.

### Residual hardening notes

- File identity checks narrow path races, but path-component replacement by a concurrent local actor is not a complete descriptor-relative directory-handle design on every platform.
- SQLite schema-object count and SQL text are bounded; consider also bounding aggregate name bytes and query work/time before production integration.
- If a user explicitly asks for a JSON report and report persistence fails after a valid output is promoted, the current CLI returns the output's success/partial status and places \`report_write_error\` in stdout. Decide whether that should be a distinct nonzero ancillary-result code before GUI integration.

## Evidence not established

- No exact Windows retail \`0003.cdb\` or actual tally/certificate was replayed here.
- No equivalence between the six named SQL exports and hashed SQLite tables has been established.
- \`0004.cdb\` and its detached \`.sig\` remain opaque and unsupported.
- No CDB writer, signer, rebuild/edit path, client acceptance test, or Apply/Replace capability exists.

**Final review decision:** accept the direction and the four candidate corrections for further review; keep Phase B open. Do not add this reader or dependencies to \`Kyouka-Asset-Explorer-Beta\`, and do not authorize Phase C until the remaining blockers above are satisfied.


---

## Addendum — cross-platform candidate CI (2026-12-04)

The exact candidate source/test commit \`528bbf3107b657e8790e36c8f819bb2ce73e371c\` passed GitHub Actions run [47189624857](https://github.com/ImaterialC/Kyouka-Reference/actions/runs/47189624857):

- Ubuntu latest: all 7 SHA-256 entries passed, \`compileall\` passed, **35 tests passed**.
- Windows latest: all 7 SHA-256 entries passed, \`compileall\` passed, **34 tests passed and 1 skipped**. The skipped test is FIFO creation because \`os.mkfifo\` is unavailable on Windows.
- The Windows path-test failure during earlier runs was a fixture issue: a literal \`?\` is not a valid Windows filename (WinError 123). The fixture now tests Unicode + \`#\` on Windows and additionally tests \`?\` on POSIX. No production reader change was needed for that issue.

This closes the synthetic Windows/Ubuntu test requirement for this candidate revision. It does not close real-file acceptance, independent certificate-transform golden-vector proof, SQL export reconciliation, or the separate second-review gate. Qwen's retail Windows CDB result remains researcher-reported until actual CDB/tally bytes are independently replayed.
