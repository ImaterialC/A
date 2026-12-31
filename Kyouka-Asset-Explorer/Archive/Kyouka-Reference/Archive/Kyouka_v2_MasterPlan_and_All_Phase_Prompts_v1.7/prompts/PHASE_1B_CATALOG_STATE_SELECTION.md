# CODEX PROMPT — PHASE 1B: StateStore, Full Manifest Catalog and Selection

**Prerequisite:** Phase 1A G8 PASS.  
**Load:** Core Rules, ANNEX_PHASE_1B, this prompt and Phase 1A G8.

**Allowed files:** core, CDN manifest/version modules, glossary reader, config JSON, Interface Ledger and Phase 1 tests. Do not edit DB/pipeline/delta/CLI/services/UI.

## Tasks

1. Use the accepted Phase 0 manifest/parser report. Do not hardcode a fixed list of submanifests.
2. Implement separate parser adapters for base index and each verified pool/submanifest schema.
3. Preserve md5_hash and url_hash separately. Implement validation only according to the accepted per-pool Phase 0 proof.
4. Add cdn_manifests registry rows for ready, empty, unavailable and error states. Preserve unrecognized manifests.
5. Implement StateStore full DDL, generic writer API and exact close order.
6. Create settings.default.json, tree_rules.json and presets.json from Annex 1B.
7. Implement Catalog Tree from manifest identity + path rules; DB Smart Views remain separate.
8. Implement frozen SelectionSpec/JobSpec, filter semantics, Convert stage cap and explicit Movie/Sound opt-in.
9. Create docs/build/INTERFACE_LEDGER.md and dynamic architecture boundary tests.

## Exit

All StateStore/parser/manifest registry/index/pagination/tree/Smart View/selection/Convert/media opt-in tests pass. No checksum behavior may differ from Phase 0 proof. G8 and stop before Phase 2A.
