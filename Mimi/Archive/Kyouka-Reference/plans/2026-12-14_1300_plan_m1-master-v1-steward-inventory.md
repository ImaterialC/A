# M1 implementation plan | Lean read-only steward foundation

- Timestamp 2026-12-14 13:00 UTC+07
- Agent Codex / GPT-6
- Branch feat/m1-master-v1-steward-inventory
- Issue ImaterialC/Leave-it-to-Mimi#14, PR pending
- Base SHA 7393a2f8099c5e0ff36628ba15a94ae41280c68f
- Head SHA 7393a2f8099c5e0ff36628ba15a94ae41280c68f at planning
- CI run 49050096154 SUCCESS on baseline. Implementation CI pending.
- Verification targets 5 upgrade paths, 76,954 common bindings, 2,996 context changes and 6,650 additional silent mechanics losses.
- Lead approved execution under DR-01 through DR-09 on 2026-12-14.

## Outcome and boundaries

Mimi will inventory existing translations without touching the corpus, preserve identity across providers and support audited rollback. Maintain Python 3.12 stdlib only. Preserve all five migrations, the derived profile, immutable Master guards and publication handshake. Keep M2 folder docs and ledger, M3 runtime parity and deployment proof, M4 migration and Stage 4B compiler deferred. No raw source text, binary assets, DBs or private reports in public code or CI.

## Implementation order and evidence

1. M1.1 Create an isolated worktree from the specified main SHA. Verify baseline and leave M0 untouched.
2. M1.2 Add 0006_recovery_steward_foundation.sql. Extend master_snapshots with provider, claimed locale, verification and versioned capability inventory. Extend work, batches and units for reviewed mechanics, generation and protected slugs. Add singleton active_snapshot, snapshot-scoped source_bindings with typed native locator, rule, status, non-emitting observed_display and separate mechanics evidence, legacy_corpus_fingerprints by stream and ordered sparse legacy_decisions. Keep mapping, migration, quality, runtime and provenance independent. Reuse state_events, revisions and links. Seed the pointer once from latest COMPLETE or null. Test clean initialization and upgrades 0001 through 0005, integrity and FKs.
3. M1.3 Make v_current_snapshot authoritative, including CLI, collision, status, export, transitions, seed, review, batch and delta. Recreate v_compiled preserving existing pins and adding mechanical eligibility. Keep explicit historical reads. Expose active_snapshot_id and active_generation, update parser labels, missing commands and CLI contract. Fresh publication selects with generation advance. Duplicate run_hash remains a no-op. For snapshot activate require ID and nonblank reason, compare expected generation under BEGIN IMMEDIATE, reject conflicts, preserve ARCHIVED and human decisions, select recorded ownership, compare removals only in positively complete common fields, invalidate stale reviews and write an immutable audit event atomically. Prove A to B to A, rollback and stale batch rejection. Approved legacy rule allows restoration with unknown evidence and conservative mechanical approval and routing holds.
4. M1.4 Select master-v1 explicitly. Verify 10071800 and mirror profile bytes. Canonicalize room_unit_comments by unit_id, trigger, voice_id, time and room_item_detail by room_item_id, level. Project four physical JP fields to unit names and skill name/description with no fallback. Keep OBSERVED_PROVIDER_UNAUTHENTICATED separate. Capture slots, dependencies, RF level windows, missing references and action values 1 to 7 separately from context. Never synthesize zeros. Distinguish NOT_OBSERVED_IN_D from DELETED_IN_SOURCE. Hold mechanical approval, automatic routing and seeding on loss without deleting revisions. Preserve approved slugs. Test handoff and private reference cohorts.
5. M1.5 Factor pure scanner shared with indexer. Audit via dedicated read-only query_only connection, no migration, quarantine, WAL omission or sidecar mutation. Fail closed on unsafe WAL. Partition plugin prefix, settings, configured output and special files. Record ordering limits and Git blob, checkout, decoded layers. Separate line accounting, distinct keys and field instances, literal, whitespace, r: fallback and sr: candidates. Report anomalies without implying runtime parity.
6. M1.6 Route level_up_disp through SKILL and require mechanical audit. Compose single-target omission and ordinal exceptions. Keep unverified budgets warning-only and require versioned UI evidence for hard limits. Preserve field-specific newlines. Hash only gate-affecting config, bump code and mirrors. Ignore .pytest-*/. Test both budget paths and digest invariants.
7. M1.7 Run synthetic regressions, hygiene, Ruff, full pytest and private isolated smoke checks, including 550 retained literals. Measure rather than assume counts. Keep inputs unchanged.
8. M1.8 Push only after local gates. Open Draft PR with Closes #14. Verify both Validate jobs at exact head. Publish private results and index. Independent APPROVED_FOR_MERGE plus Maintainer GO required before ready or merge.

No open design questions.
