# Hardening PR 2 implementation handoff

Target `1.0.146` · [Plan 219eb2e1](../Plans/2026-12-26-hardening-pr2-unity-parser-cysp-cdb-safety-plan.md)

Continue in `D:\Kyouka-pr2` on `fix/hardening-pr2-unity-parser-cysp-cdb-safety`. The changes are uncommitted on `cf4348af7ad53574865873db82ceeb6b62458919` (origin/main, 1.0.145). The original checkout is untouched. Hosted checks on the base do not cover these edits.

## Changes and refinements

All source paths below are relative to `src/`.

- A-01 and A-02 — `asset_bundle.py`, `manifests/manifest.py`, `unity_text.py`, `unity_text_export.py`. Share the extension and header guard at local construction and all three UnityPy loads. Route CDB and signature rows separately. A single bounded JSON parse provides fallback and partial status to inspection and export.
- A-06 through A-08 and A-23 — `db_updater.py`, `cdb_master_adapter.py`, `coneshell_v3.py`, `cdb_anchor_map.py`. Keep the temporary backup descriptor through flush and sync, then replace the link itself. Compare the reader's input digest with the initial hash independently of manifest checks. Bind staged file identity across validation, hashing and promotion, and compare disk bytes against the decoded digest. Preserve typeless BLOB affinity and match the literal v1_ prefix.
- A-11 and A-12 — `typetree_provider.py`, `story_deserializer.py`, `cysp2skel.py`. Recheck provider content before cache reuse. Cap Story arguments per command and in total, stopping streaming extraction on the first excess field. Resolve CYSP bases under the same root as parts and charge full file sizes including cached bases. Check animation counts before reading payloads.
- A-13 and A-23 — `asset_inventory.py`, `monobehaviour_extractors.py`. Include object index in inventory identity and context, flag MD5 as non-security use, and scope UIAtlas pointers, name matching and sole-texture fallback to the serialized file.

## Test Focus

Exercise disguised and extensionless bundles, deep JSON with a valid sibling, linked backups on both update paths, replace-and-restore input and identical-byte staging swaps, typeless integer projection, same-stamp provider changes, exact and excess Story limits, CYSP containment and byte budgets, duplicate path IDs and cross-CAB atlas resolution.

Modified modules under `tests/` are `test_asset_inventory.py`, `test_cdb_master_adapter.py`, `test_coneshell_v3.py`, `test_cysp2skel.py`, `test_db_updater.py`, `test_monobehaviour_extractors.py`, `test_story_deserializer.py`, `test_typetree_provider.py` and `test_unity_text_export.py`.

- `py -3.12 -m py_compile` passed for all 22 touched files. No raw Han, Hiragana or Katakana matches.
- Adapter-only reproduction ran 29 tests with two failures and 22 errors. Full tracebacks are in `D:\kyouka-pr2-adapter.log`.
- Windows path and descriptor stats can report different ctime values for the same file. SQLite validation now checks ctime within each stat view and verifies identity, size and mtime across both views. The UIAtlas naming fixture places both outputs in the bundle directory to preserve the collision test under CAB isolation.
- Final `py -3.12 -m unittest -v` run across all nine modified modules passed with six skips across 216 tests, including a pass for real 0003 CDB parity. The skips were for FIFO or symlink availability. Full output is in `D:\kyouka-pr2-nine-final.log`.

## Remaining Chores and Verification

- [ ] Run the nine modules plus `test_bundle_content_filter`, `test_cdb_anchor_map`, `test_cdb_acquisition` and `test_manifest_integrity`. Confirm all 380 adapter contracts, single-file UIAtlas and exact-limit behavior.
- [ ] Run Ruff, zero-JP, compileall, imports and full discovery with `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`. Record skips and separate real-file evidence.
- [ ] Recheck main before allocating 1.0.146. Sync `src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/UNITY_PIPELINE.md` and `docs/ledger/MASTER_DB.md`.
- [ ] Commit and push the source branch and publish the verification report to A. Lead owns PR review, exact-head Windows and Ubuntu CI and merge.
