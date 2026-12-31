# Coneshell V3 Reader — Hardened Phase B Research Package

**State: synthetic validation package only. Not integrated into Kyouka Asset Explorer.**

This package is a read-only Coneshell V3 VFS extraction prototype. It keeps V3 header preprocessing, publisher RSA verification, AES-GCM authentication, bounded raw-LZ4 decoding, SQLite validation, and output promotion as explicit stages. It contains no CDB writer, signer, repacker, 0004 reader, proprietary DLL, game sample, tally, certificate, or private key.

## Source parity retained

- V3 magic: `0x03007ADA`; fixed raw header: 316 bytes; ciphertext starts at byte 316.
- AES-128 key is derived from the four V3 header transform constants. No tally/certificate is used for AES key derivation.
- Nonce is 16 bytes; AAD is 8 bytes; GCM tag is 16 bytes; embedded RSA signature is 256 bytes.
- RSA input is exactly `tag[16] || LE32(ciphertext_length - 4)` (20 bytes) passed through `Prehashed(SHA1)`. It is not SHA-1 hashed a second time.
- Certificate transform accepts exactly 472 bytes; a tally must be exactly 524 bytes and only its first 472 bytes are used. The final certificate-output byte is removed exactly as the pinned C# source's `result[..^1]` does.
- Signed little-endian Int32 payload prefix: negative is rejected, zero means uncompressed, positive means bounded raw LZ4 block.

## Fail-closed / safety behavior

- Expected size, manifest MD5, input SHA-256, and output SHA-256 mismatches are hard failures. Output SHA-256 is computed from the staged file bytes after SQLite validation, not just from the in-memory plaintext.
- RSA verification is mandatory by default. Missing or invalid certificate/signature fails. Explicit `--skip-signature` returns `partial` (exit 2), never `complete`.
- A `complete` result requires all three source-identity inputs (`--expected-size`, `--expected-md5`, and `--expected-sha256`) to be supplied and match. If source identity is absent or incomplete, a valid extraction may still be promoted for research but is marked `partial` (exit 2), never `complete`.
- AES-GCM status is recorded independently from RSA; invalid RSA can still be reported alongside successful GCM authentication, but output is never promoted.
- Input and output sizes, output workspace, LZ4 expansion ratio, literals, and match appends are bounded.
- Only a valid SQLite 3 file with `PRAGMA quick_check` exactly `ok` is accepted.
- Existing destinations require `--overwrite`; writes are staged in the destination directory and atomically promoted only after all data gates pass.
- Symlinks/reparse points, path collisions, and hard-linked destination files are rejected.
- A complete bounded table/schema inventory is included in the JSON report, including SQLite internal tables such as `sqlite_stat1`; schema-object count and total SQL text are capped and the scan fails as a whole rather than returning a partial inventory. No table-count equality is treated as content equality.

## Run

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Example for a locally acquired Windows CDB (identity values below remain Qwen-reported until independent replay):

```bash
python coneshell_v3.py \
  --input win_0003.cdb \
  --output win_0003.decrypted.sqlite \
  --tally local_tally.bin \
  --platform Windows \
  --truth-version 10071800 \
  --manifest-name masterdata_assetmanifest \
  --raw-path a/masterdata_master_0003.cdb \
  --pool-token d2bfbf1836a4f5bb \
  --expected-size 30506739 \
  --expected-md5 94cbee8de322e37c14764107de642741 \
  --expected-sha256 6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473 \
  --expected-output-sha256 e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d \
  --report win_0003.report.json
```

This package has not been run against the proprietary Windows sample or tally. The values above are expected identifiers from Qwen's report, not independent verification. GitHub Actions exact-head validation passed on Ubuntu and Windows in exact PR head `528bbf3107b657e8790e36c8f819bb2ce73e371c` in run [47189624857](https://github.com/ImaterialC/Kyouka-Reference/actions/runs/47189624857): Ubuntu reported 35 passed; Windows reported 34 passed and 1 platform-specific FIFO test skipped. On both platforms the seven SHA-256 manifest entries and source compilation passed. The tests remain synthetic; no retail CDB/tally replay or independent certificate golden vector is included. Do not treat this as source/security sign-off or Phase C approval.

## License/provenance

The reader is an independent Python implementation based on source behavior documented in MIT-licensed LukeFZ/LibConeshell, pinned commit `d73320b1183b6e6b7c5535734f0498bbcc7dc0e1`. Retain the upstream MIT notice. No PCRCalculator/MZQ source is copied. No game binaries or proprietary Cygames components are included. See `LICENSE`.

This is a Phase B research artifact only. It is not approved for integration into Kyouka Beta. The exact Windows CDB/tally replay, an independent certificate golden vector, a separate independent review of the exact revised head, full SQLite/SQL-export reconciliation, and explicit GPT-6 Phase C authorization are still required. See `PHASE_B_STATUS.md`.
