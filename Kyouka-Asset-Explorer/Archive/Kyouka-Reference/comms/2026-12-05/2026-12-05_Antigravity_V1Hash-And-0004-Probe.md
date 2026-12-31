# Antigravity Read-Only Findings — `v1_<hash>` Mapping and `0004.cdb` Probe

**Date:** 2026-12-05  
**Track:** Sprint 4 — Track A (research evidence only)  
**Scope:** Read-only structural and row-content analysis of the supplied `0003.cdb` / `0004.cdb` observations and associated export / Master DB comparison. No source CDB, signature, or Coneshell artifact was modified.

## Executive disposition

- **`0003.cdb` `v1_<64hex>` tables:** 2,024 tables form 1,012 identical-data twin pairs. Twin tables have distinct table hashes, permuted column orders, and disjoint 64-hex column hashes. The table-hash formula remains **`SALTED_OR_UNKNOWN_HASH`**: plain SHA-256, SHA3, BLAKE2, and simple HMAC candidate computations produced 0 hits.
- **Eight exact table mappings:** all eight listed below achieved 100% row matching on the aligned primary-key and Japanese-text columns. This is a mapping result for these named tables, not a universal claim about every table or column.
- **Standalone non-Story feasibility:** deterministic hash reconstruction is not feasible without the client salt/key. However, **Structural + Anchor Fingerprinting** can identify all six non-Story target tables and their text columns without Robo Ninon: compare historical `(PK, JP text)` anchors, require `col_count >= expected`, and deduplicate identical-data twin pairs. This approach is resilient to future salt rotation because it does not attempt to reproduce the salted hash.
- **`0004.cdb`:** a plaintext SQLite 3 header fragment and per-page layout are visible, but the evidence does not establish a decoder, cipher, key, or signature semantics. Its format remains **UNKNOWN / HYPOTHESIS ONLY**.

## 1. `0003.cdb` — `v1_<hash>` structure

The inspected database contains **2,024** tables matching the `v1_<64hex>` naming form. They partition into **1,012 identical-data twin pairs**.

Observed twin-pair properties:

1. The two members of each pair contain identical row data.
2. The members have distinct 64-hex table hashes.
3. Column orders are permuted between twins.
4. Their 64-hex column hashes are disjoint.

### Hash formula verdict

**`SALTED_OR_UNKNOWN_HASH`**

The tested plain SHA-256, SHA3, BLAKE2, and simple HMAC candidate computations produced **0 hits**. This is a negative result for those tested constructions only; it does not identify the unknown input canonicalization, salt, key, or derivation. Without the client salt/key, deterministic table-hash computation is not currently feasible.

## 2. Eight exact table mappings

The mappings below were verified at **100% row match** on the aligned key and Japanese-text columns.

| Target table | Verified row count / comparison |
|---|---:|
| `unit_comments` | 4,659 |
| `room_unit_comments` | 9,373 |
| `skill_data` | 8,192 (Japanese text compared with `*_jp` columns) |
| `skill_action` | 24,925 |
| `unit_enemy_data` | 2,482 |
| `enemy_comment_override` | 261 |
| `unit_data` | 465 (Japanese text compared with `unit_name_jp`) |
| `story_detail` | 3,051; 30 columns in `0003.cdb` versus 29 in `master.db` |

The `story_detail` column-count difference is retained as a schema observation; it does not reduce the reported exact row match on the compared key and Japanese-text columns.

## 3. Standalone feasibility — six non-Story targets

A standalone mapper can identify the six non-Story target tables and their Japanese text columns without querying Robo Ninon by combining:

- **Historical anchors:** known `(primary key, Japanese text)` pairs from the reference dataset.
- **Structural constraint:** candidate tables must have `col_count >= expected` for the expected target shape.
- **Twin-pair deduplication:** identical-data twin tables are collapsed into one logical candidate before reporting.

This **Structural + Anchor Fingerprinting** procedure unambiguously maps:

- `unit_comments`
- `room_unit_comments`
- `skill_data`
- `skill_action`
- `unit_enemy_data`
- `enemy_comment_override`

It locates the relevant text columns without reproducing the unknown salted hash. Therefore a future salt rotation does not invalidate the anchor/structure method, provided the historical anchors and structural constraints remain available. The six-table feasibility statement does **not** claim a completed standalone Story-data extractor; `story_detail` is included above as an exact mapping observation only.

## 4. `0004.cdb` — read-only structural probe

**Observed file identity:** M4A SHA-256 prefix `7411135d...`  
**Observed file size:** **112,844,800 bytes**

The byte length is exactly **27,550 × 4,096 bytes**, consistent with fixed 4,096-byte paging.

Bytes **[16:24]** are the literal plaintext SQLite Format 3 header fields:

```text
10 00 01 01 20 40 20 20
```

Interpreted header fields:

- Page size: **4,096 bytes** (`0x1000`).
- File format write/read versions: `1 / 1`.
- Reserved bytes per page: **32**.
- SQLite payload fractions: `64 / 32 / 32`.

Additional whole-file observations:

- Shannon entropy: **7.99999829 bits/byte**.
- Repeated aligned 16-byte blocks: **0**.

The absence of repeated 16-byte blocks rules out the simple repeated-block ECB pattern in this examined byte stream; it does not identify the cipher or key.

### Decoder hypothesis — not established

**HYPOTHESIS ONLY:** the observations are consistent with an in-place page-encrypted SQLite 3 layout using a **32-byte per-page trailer**. This is a structural hypothesis, not a proven decoder or a decryption result.

Still **UNKNOWN**:

- Cipher and mode.
- Key derivation, key material, and any salt/client secret.
- Whether the 32-byte per-page trailer is an authentication tag, nonce/metadata, or another structure.
- The detached **256-byte `.sig`** format, authenticity role, and verification semantics.

No decryption, signature verification, database recovery, or runtime acceptance is claimed for `0004.cdb`.

## 5. Scope, constraints, and next evidence

This record is a read-only research report. It does not authorize a CDB reader, writer, signer, repacker, rebuild, Apply/Replace path, or production integration.

- `0003.cdb` mapping feasibility is limited to the six stated non-Story tables and their anchored text columns.
- The hash formula remains `SALTED_OR_UNKNOWN_HASH`.
- `0004.cdb` and its detached `.sig` remain `UNKNOWN / HYPOTHESIS ONLY`.
- **CDB Phase C remains NOT AUTHORIZED** pending explicit owner sign-off. No gate status or authorization is inferred from this probe.

