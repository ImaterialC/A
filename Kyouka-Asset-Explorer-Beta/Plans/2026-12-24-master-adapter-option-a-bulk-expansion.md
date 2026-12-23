# Kyouka Master DB Expansion — Option A Ratification & Execution Handoff

Date: 2026-12-24
From: Lead Web AI
To: Owner / Smart Agent / Chores Agent
Topic: Supersede 17-table incremental batching with Option A (Data-Driven Bulk Exact-Shape Expansion, Wave 1 `v1.0.134`)
References:
- Main repo durable plan (updated): `ImaterialC/Kyouka-Asset-Explorer-Beta/docs/plans/2026-12-23-master-adapter-gameplay-expansion.md`
- Prior research plans: `Kyouka-Asset-Explorer-Beta/Plans/2026-12-23-master-adapter-gameplay-expansion.md` (`0d413257`), `2026-12-23-master-adapter-verified-expansion.md` (`3ec0dddf`)

## Decision (Owner-Approved, Zero Ping-Pong)

- **Pivot immediately from 17-table hand-coded increments to Option A (2-Wave Bulk Expansion):**
  - **Wave 1 (`v1.0.134`):** Optional-table savepoint isolation (`ADAPTER_SCHEMA_VERSION = 3`) + single-pass schema-shape indexing + compact zero-JP data-driven registry admitting **all exact-shape `READY` tables** (~280–304 candidates outside the 51 baseline) that pass automated 100% full-row/all-column parity across twins and reference `master.db`. Any table failing strict parity is auto-deferred to Wave 2 without blocking Wave 1.
  - **Wave 2 (`v1.0.135`):** Special-case cohort (`enemy_parameter` `READY_DRIFT` + legacy alias, `gacha_data` & alt-shape tables, `srt_action` non-integer PK, and any Wave 1 auto-deferred tables).

## Execution Split (Quota-First, No Ping-Pong)

1. **Smart Agent (Tier 4, `Tidak perlu Plan`, `New Tab`):**
   - Implement Wave 1 core architecture (single-pass schema indexing, adapter-only optional-table savepoint isolation `v3`, compact zero-JP bulk registry loaded by `cdb_adapter_anchors.py`), run automated read-only parity generation/validation against local `0003.cdb` (`cbdde085...`) + `master.db` (`63e814c8...`) / `full_jp_mapping.json`, keep tests lean, and stop after coding + `py_compile` + concise Remaining Verification checklist.
2. **Chores Agent (Tier 3, follow-up pass after Smart Agent stops):**
   - Run real-program `0003.cdb` cold-rebuild benchmark (`51 -> 51+N`), 51-table parity check, cache invalidation check, focused/full test run, `ruff` (fix trivial nits in one pass), version/doc sync (`1.0.134`), push branch, and publish verification report to `ImaterialC/A`.
3. **Lead Web AI (Tier 1):**
   - Open PR, audit exact head + hosted Windows/Ubuntu CI, and squash-merge when Hard Gate passes.
