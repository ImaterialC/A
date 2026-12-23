# Verified Master DB expansion for Kyouka and Mimi

Draft for review, 2026-12-23. This extends the [gameplay plan](2026-12-23-master-adapter-gameplay-expansion.md) with audit admission rules and downstream safety. Source baseline 4081ece, v1.0.133. The earlier inventory remains evidence for individual projections. Never add its counts to the audit totals.

## What qualifies

The two local reports share CDB SHA-256 cbdde085fc62128fa3e12192463e33b26be936ce9125a7c93d7149131d3ef019 and decoded SHA-256 71031e77480cc43342b89dd097f58e397a88ec46d71eb2bcce6be35500228edf. Pin the reference DB hash too before regenerating evidence. Use immutable read-only inputs. Reconcile by logical table, ordered key and field, excluding the 51 live specs.

| Full mapping cohort | Count | Disposition |
|---|---:|---|
| Exact shape with supported anchor | 304 | Review 280 triples first within each domain, then 9 doubles and 15 singles |
| Alternate shape with anchor | 11 | Separate projection review even when READY |
| NO_UNIQUE_ANCHOR_FOUND | 6 | Investigate collisions |
| NON_INTEGER_PK | 1 | Separate typed-key design for srt_action |
| READY_DRIFT | 1 | Dedicated enemy_parameter review |
| AMBIGUOUS | 4 | Require independent identity evidence |
| ABSENT | 7 | Recheck on new inputs only |

These 334 explain why the narrower re-audit counts 311 READY and 19 ABSENT. The 12 additional matches require schema review. The 315 anchored READY candidates include 82 with multiple text fields and 10 composite keys. One anchored field cannot establish all fields. No release target depends on reaching a fixed count.

## Delivery sequence

1. **Protect consumers before enabling partial publication.** Keep the current strict defaults and existing 51 contracts. Add an explicit adapter-only policy for new optional specs. In cdb_anchor_map.py report structured per-spec outcomes without weakening the default resolver or cdb_full_extract.py. In cdb_master_adapter.py use a savepoint per projection, including DDL. On local absence, ambiguity, divergent copies or field mismatch discard that projection and record a reason. Abort on shared corruption, cancellation, unexpected exceptions, required failures or publication errors. Build in staging, validate and preserve the last good DB and matching provenance on failure.
2. **Ship Enemy/Boss and Dawn Labyrinth first.** Start with enemy_m_parts and labyrinth_enemy_parameter. Review the other Labyrinth projections in the earlier appendix, plus newly identified candidates such as labyrinth_enter_guild. Verify both ordered key parts of labyrinth_relic_mark_effect. Hold labyrinth_relic_mark_series until independent evidence distinguishes the four candidates. Route labyrinth_summon_unit through alternate-shape review. Keep the enemy_parameter exception independently reviewable in this phase. Both twins match name_jp at all 25,576 enemy_id values, versus 18,761 for name. Require unique logical resolution and equal projected rows. Store enemy_id and name_jp only. Alias in the legacy reader when name is absent. Test catalog, search, export and Mimi field config.
3. **Expand by domain.** Review Dungeon and Travel, then Missions and BattlePass, then verified Stadium, Dimension and Clan Battle gaps. Reconcile existing names including abyss_quest_data before adding specs. Treat translation hits as discovery only. Group remaining exact candidates by consumer and dependency, keeping simple projections first. Review weak anchors and composite costs separately. Each domain PR includes a field manifest, expected omissions, downstream smoke and ledger update.
4. **Resolve schema differences independently.** For gacha_data compare 1,504 keys across both copies, reference 40/23/17 versus physical 42/25/17 total/integer/text. Only tab_name has audit anchors. Verify every proposed field including nulls, duplicates and changed values. Expose only approved fields. Never infer offsets from added integers. Apply the same gate to all alternate shapes.
5. **Investigate resolver limits.** For six unresolved anchors test distinct keys, additional field evidence and independent relationships. Identical content under two logical identities stays quarantined. For srt_action specify typed length-delimited key encoding, exact string equality and versioned digests. Preserve existing integer vectors and avoid coercion. Require synthetic collision and round-trip tests before admission. Record a negative result when evidence cannot distinguish candidates.

## Publication decision for review

Mimi extract/extractor.py skips absent optional tables but compares all previous ACTIVE entries with seen_ids. A missing table can therefore produce false REMOVED entries. Until Mimi validates coverage, keep degraded builds separate from the normal consumer path. Allow explicit inspection in Kyouka. Never merge stale rows into fresh data.

Add per-table status, ordered keys, fields, counts and sanitized reason codes to provenance. Bind to DB hash, source hash, adapter version and registry fingerprint. Reject inconsistent pairs and prevent partial cache reuse from suppressing retries. In Mimi require matching coverage before delta processing. Restrict removal to successfully scanned table and field pairs. Preserve skipped entries and translations. Treat a verified complete empty scan separately from a missing scan. Test complete, skipped, recovered and genuine deletion in sequence using disposable state. Only then consider default partial publication.

## Implementation and release gates

- Keep cdb_adapter_anchors.py as deterministic registry composition over domain modules. Reuse cdb_anchor_specs.py types and shared definitions without expanding cdb_export_anchors.py implicitly. Reject duplicate names, invalid key order and conflicting ownership before reading data.
- Index schema and candidate shapes once per rebuild. Reuse bounded key lookups, prune composite permutations and stream full comparisons. Measure cold time, peak memory, candidate probes, output size and warm reuse on identical bytes at 51, first release and each domain increment. Investigate regressions before widening batches.
- Use existing digest helpers against all 2,024 physical tables. Verify full projected equality by ordered key across twins and against the reference before admission. Require explicit review for any mismatch. Keep raw text local to runtime data. Commit only identifiers, counts, digests and synthetic fixtures. Scan documentation, diagnostics, errors and CI artifacts for leakage.
- Exercise strict ambiguity, optional isolation, retry, cancellation, failed publication, cache invalidation and unchanged legacy projections. Run focused and full tests, disposable real rebuild and downstream checks. Update MASTER_DB.md and version per merged PR. Verify exact-head CI. Roll back a domain by removing its registration and rebuilding with a fresh fingerprint, preserving consumer state for missing coverage.

No implementation or rollout is authorized by this draft.
