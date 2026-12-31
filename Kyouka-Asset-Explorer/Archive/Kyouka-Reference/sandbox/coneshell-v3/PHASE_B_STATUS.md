# Coneshell V3 reader — Phase B status

**Status:** hardened synthetic research prototype; **not approved for Kyouka integration**.

## Completed in this branch

- Read-only V3 parser with the 316-byte header boundary and source-defined AES preprocessing.
- Separate mandatory-by-default RSA publisher verification and AES-GCM authentication. Explicit signature skip is `partial` (exit 2); invalid/missing certificate/signature cannot produce `complete` or promote output.
- Exact 472-byte certificate / 524-byte tally handling; certificate transform follows the pinned source's final-byte trim. Synthetic end-to-end certificate/RSA test added.
- Expected size, manifest MD5, input SHA-256, and output SHA-256 are hard gates when supplied. A `complete` result now requires all three source-identity values (size, manifest MD5, input SHA-256); incomplete identity is reported as `partial` (exit 2).
- The output SHA-256 is calculated by streaming the actual staged file after SQLite validation and before promotion; it is not inferred only from the in-memory decoded buffer.
- Input file type and symlink/reparse status are checked before opening; regular-file identity and metadata are compared across the read. The workspace budget is preflighted before reading/decrypting.
- Signed little-endian Int32 prefix, raw LZ4 decoding with in-loop bounds, expansion-ratio limit, and conservative workspace estimate.
- SQLite read-only validation; `quick_check` must return exactly `ok`; schema inventory is bounded and includes internal tables such as `sqlite_stat1`.
- Input/output/report/certificate/tally path-alias checks; symlink/reparse rejection; existing destination safety; no-clobber atomic promotion when overwrite is disabled.
- Stable CLI outcomes: complete 0, failed 1, explicit partial 2, unsupported 3, usage 64.
- No UnityPy dependency, no CDB writer, no signature generation, no 0004 support, no game sample/certificate/tally/private key.

## Validation performed here

| Check | Result |
|---|---|
| Check | Ubuntu latest | Windows latest |
|---|---:|---:|
| Seven SHA-256 manifest entries | Passed | Passed |
| `python -m compileall -q coneshell_v3.py test_coneshell_v3.py` | Passed | Passed |
| `python -m pytest -q` | **35 passed** | **34 passed, 1 skipped** |

Exact PR head `528bbf3107b657e8790e36c8f819bb2ce73e371c` GitHub Actions run: [47189624857](https://github.com/ImaterialC/Kyouka-Reference/actions/runs/47189624857). Python 3.13 and pinned cryptography 46.0.4 were used on both platforms. The Windows FIFO test is skipped because `os.mkfifo` is unavailable there; the remaining suite passed.

The tests use synthetic V3 fixtures and synthetic RSA certificates. The fixture constructor exists only in the test file; there is no production writer or repacker. Added regressions cover staged-file readback hashing, pre-read workspace rejection, incomplete source-identity status, FIFO rejection, and platform-valid Unicode/URI-special output paths. Cross-platform synthetic CI does not reproduce or authenticate the retail CDB.

## Still blocked / not proven

1. The proprietary Windows TruthVersion 10071800 `0003.cdb` bytes and the actual 472-byte certificate / 524-byte tally were not available in this runtime. Therefore the Qwen-reported input SHA-256 `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` and output SHA-256 `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d` remain **RESEARCHER-REPORTED**.
2. Cross-platform synthetic CI now passes on Ubuntu and Windows. This does not replace a separate manual Windows filesystem review of reparse points/junction races or the exact retail CDB replay.
3. The synthetic certificate round-trip is self-generated; add an independent golden vector produced by pinned C# source or a separate implementation before claiming certificate-transform parity is test-proven. A separate reviewer must inspect this exact revised source and run its tests.
4. The discrepancy between 2,024 hashed SQLite tables and 2,030 SQL export files remains unresolved. This reader can produce the complete bounded schema inventory; it does not prove table equality.
5. `0004.cdb` and the detached `.sig` remain opaque. No writer, rebuild, publisher signature generation, or game/runtime acceptance path is demonstrated.

## Gate

This package is a research candidate for Phase B review only. The current revision addresses additional review findings around staged-file hashing, input workspace preflight, non-regular input handling, and incomplete source identity. Do not integrate it into `Kyouka-Asset-Explorer-Beta`, add it to the application dependency set, or expose a CDB edit/Apply/Replace command until the exact Windows binary replay, a separate independent source/security review with an independent certificate vector, SQLite/export reconciliation, and explicit GPT-6 Phase C approval are complete.
