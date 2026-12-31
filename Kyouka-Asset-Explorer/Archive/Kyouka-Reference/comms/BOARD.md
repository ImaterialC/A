# Active Research Status Board

**Last reconciled:** 2026-12-05  
**Repository:** `ImaterialC/Kyouka-Reference`  
**Companion application repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` — not modified by this cleanup.

This board is the active status summary. Detailed evidence remains in the dated reports and linked review records. Statuses are scoped and must not be promoted beyond the evidence listed.

## Current gates

| Workstream / gate | Status | Scope and evidence |
|---|---|---|
| M4A Stage A acquisition | **VERIFIED — Windows TruthVersion 10071800** | Live CDN acquisition scope documented in [the 2026-12-04 operator report](2026-12-04/2026-12-04_Operator_CDB-Acquisition-Stage-A.md). This verifies acquisition only; it does not establish CDB decode or runtime acceptance. |
| PR #130 Stage A safeguards | **MERGED** | F1–F6 closure work is merged in the Beta repository. Historical closure reports are preserved under `Archive/reports/2026-12-04/stage-a/`. |
| Gate 1 — synthetic vector | **VERIFIED — synthetic / differential vector** | Independent synthetic certificate-to-PEM golden vectors validate the tested transform semantics; this is synthetic differential evidence, not retail certificate material. |
| Gate 2 — dual implementation / replay | **PARTIAL MAINTAINER-REPRODUCED** | Windows AES-GCM/LZ4/SQLite/SHA-256 verified with `cryptography 46.0.4`; retail RSA remains `RSA_REPLAY_BLOCKED` because no local 524-byte tally / 472-byte certificate is available. |
| Gate 3 | **VERIFIED — 2,024 / 2,024 matched tables reconciled** | Cross-platform row-multiset reconciliation: 1,616 exact + 400 lossy-exporter-compatible + 8 PHP 14-significant-figure float-only tables; 6 named exports remain `export_only_sql_files`. |
| Gate 4 | **PASS — `GATE4_PASS_NO_BLOCKERS`** | Independent Qwen audit of the exact pinned Coneshell V3 head: 0 P0 / 0 P1; 5 non-blocking P2 notes (`QWEN-G4-01`..`QWEN-G4-05`) logged for any future authorized Phase C work. |
| CDB Phase C | **COMPLETE — Phase C1 (1.0.97, PR #143) & Phase C2 (1.0.98, PR #145) merged on Beta main** | Strictly read-only `0003.cdb` support: C1 integrates the Coneshell V3 reader; C2 adds standalone `--export-cdb-text` extraction of `homescreen`, `guildhouse`, `skill`, and `monster` using structural + SHA-256 anchors across twin pairs. Retail RSA replay remains optional and external-certificate/tally-dependent (`--cdb-skip-signature` yields `partial`, exit `2`). `0004.cdb` and detached `.sig` remain **UNKNOWN / unsupported**; CDB writer, signer, and repacker remain permanently outside Kyouka scope. |
| `0004.cdb` / detached `.sig` | **UNKNOWN / HYPOTHESIS ONLY** | Read-only 2026-12-05 probe: 112,844,800 B, exact 27,550 × 4,096-byte paging, plaintext SQLite Format 3 header fields at bytes [16:24] (`reserved_bytes_per_page=32`), entropy 7.99999829 bits/byte, and 0 repeated 16-byte blocks. An in-place page-encrypted SQLite 3 layout with a 32-byte per-page trailer is **HYPOTHESIS ONLY**; cipher/key and detached 256-byte `.sig` semantics remain UNKNOWN. No decoder or decryption is established. [Probe report](2026-12-05/2026-12-05_Antigravity_V1Hash-And-0004-Probe.md). |
| `v1_<hash>` deobfuscation | **RESEARCH-VERIFIED — SALTED_OR_UNKNOWN_HASH; 6 non-Story tables structurally mappable** | `0003.cdb` has 2,024 `v1_<64hex>` tables / 1,012 identical-data twin pairs with distinct table hashes, permuted column order, and disjoint 64-hex column hashes. Plain SHA-256/SHA3/BLAKE2/simple-HMAC candidates: 0 hits. Eight exact `(PK, JP text)` mappings are verified; Structural + Anchor Fingerprinting (historical anchors + `col_count >= expected` + twin deduplication) unambiguously maps the six non-Story target tables and text columns without Robo Ninon and is resilient to salt rotation. Hash formula remains unknown. [Probe report](2026-12-05/2026-12-05_Antigravity_V1Hash-And-0004-Probe.md). |
| IL2CPP sample inspection | **ARCHIVED / OUT OF SCOPE** | The 2026-12-04 inspection is preserved under `Archive/reports/2026-12-04/il2cpp/`; it is not evidence about CDB cryptography or `0004`. |

## Coneshell V3 research package

PR #8 is merged in Kyouka Reference. The candidate lives at [`sandbox/coneshell-v3/`](../sandbox/coneshell-v3/), with the cross-platform synthetic workflow at `.github/workflows/coneshell-v3-research.yml`.

The current package has synthetic Windows and Ubuntu CI evidence. This does not close the independent certificate golden-vector, maintainer replay of the actual Windows `0003.cdb`/tally/certificate, full SQLite-to-SQL-export reconciliation, or separate independent review requirements. Phase B remains a research gate; Phase C remains not authorized.

## Evidence vocabulary

- **VERIFIED:** confirmed for the specific scope stated; never generalize it automatically.
- **RESEARCHER-REPORTED:** reported evidence awaiting maintainer replay or independent reproduction.
- **OPEN:** incomplete gate.
- **UNKNOWN:** not established by the currently available evidence.
- **NOT AUTHORIZED:** explicit approval is absent.
- **ARCHIVED / OUT OF SCOPE:** preserved history, not active evidence for this workstream.

## Preservation notes

- Seven Beta-linked root compatibility files remain at their original paths.
- The `sample/` inputs remain unchanged; `sample/MANIFEST.md` records verified local MD5 and SHA-256 digests for all 18 files.
- Three historical ZIP snapshots remain in `Archive/`: member-by-member SHA-256 parity has not yet been independently verified, so cleanup does not delete them.
- Beta repository files and the historical review branch link have not been changed.
