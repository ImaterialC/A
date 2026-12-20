# M-SKILL-01 Slice 0 implementation handoff

[HANDOFF: READY FOR TESTING & CHORES]

Local Kyouka branch `codex/m-skill-01-native-skill-columns` starts at [266ad448](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/266ad448a62965ab39aa3a31ab85f1730578c20d). No overlapping open PR was identified at kickoff. Source changes remain uncommitted. The [plan](../../Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md) and [review amendments](../../Mimi/Reviews/2026-12-20_M-SKILL-01_Peer_Review_Synthesis.md) govern acceptance.

## Changes

- `src/cdb_skill_anchors.py` isolates 46 sets of scalar fingerprints for the future M-09 split. The named 10071800 reference supplied anchor values, including distinguishing zeros. No runtime reference DB is needed.
- `src/cdb_anchor_map.py` extends only the derived adapter specs. The resolver omits missing, ambiguous or competing sparse mappings with explicit warnings when both copies agree. This covers 33 action and dependency fields and four value fields. Both copies must resolve consistently. Required anchors, including nine new unit links, remain mandatory. The per-copy census stops promotion for mapping review if the remaining unit fields differ from exactly 13 numeric all-zero columns.
- `src/cdb_master_adapter.py` fingerprints the spec policies and records unavailable fields and the census in provenance. Schema version stays at 2. Standalone text export is unchanged.
- `tests/test_cdb_master_adapter.py` extends the existing synthetic twin and native parity coverage.

## Test Focus

Check both copies independently, including non-anchor rows. Exercise stale five-slot cache replacement and reuse, one-sided divergence, sparse drift and ambiguity, unit-slot activation and byte preservation of the previous DB and provenance on required failure.

## Remaining Chores

### Remaining Verification

Only `py -3.12 -m py_compile` on the four files above ran and passed. Runtime behavior and Slice 0 exit evidence remain unverified.

1. Rebuild the real 10071810 `masterdata_master_0003.cdb` into a fresh private destination. Preserve the installed DB and provenance. Verify all 46 distinct additions in each physical copy, unchanged prior values, row counts and primary keys, and 13 unused zero columns per unit copy.
2. Run pytest and Ruff first in the verification pass. Include anchor-map and adapter regressions and the separate pinned 10071800 native parity fixture. Record any skips.
3. Check DatabaseUpdater validation, metadata searches, skill links, delta snapshots, cache behavior and failed promotion. Record source, contract and output hashes, truth version and results before clearing Slice 0. Leave patch version and ROADMAP for publication review.
