# Mimi coverage and conflict recovery handoff

**Ready for Chores** · [Rev 2](../Plans/2027-01-02_MIMI_Overhaul_Coverage_Recovery.md) · `fix/coverage-conflict-recovery` · base `1f41785aa899c8acadca72926ec5aa97fd32085b`

Use `D:\Mimi-coverage-conflict-recovery`. Changes are uncommitted in this linked worktree. The original checkout had local changes in exporter, schema and inventory including overlapping exporter edits plus an untracked AGENTS.md. Leave those intact.

## Section 4 evidence and decisions

- Snapshot 10072000, ID 3. The requested Beta DB path was unavailable. The derived DB in `D:\Kyouka-Asset-Explorer` matched the snapshot SHA-256 `50477dfbf71678f3b3b4ddc6ac115336170299c15752ffb1af9c9611a60029ac`. Inspected sources read-only. All DB writes, worker artifacts and staged exports were disposable.
- [Rev 4](../Comms/2026-12-24_PriconneBossDescFixup_Rev4_To_Lead_Mimi.md) and the [DLL boundary](../../PriconneRe-TL/Reports/2026-12-24_PriconneRe-TL_BossDetail_MasterDB_Boundary.md) agree with local UpstreamCapture and the interop signature. The wrapper joins returned lines, sorting on separate `out int _dispOrder`. The client method body and traces for 302502/325900 were unavailable. **Stripping remains unverified.** Per owner instruction, emit both exact prefixed and stripped JP literals through collision checks. Require matching metadata and omit it from English. This covers six templates and two UBs.
- 3025022/3/4/6 map to main slots 1/2/3/5 with orders 2/3/4/5. 3259002/5 map to 1/4 with orders 2/3. Existing relation discovery handles positive suffixes. Live columns reach main 10 and sp 3. No nonempty slot-10 description proves the client spelling. Fullwidth JP decimal and ASCII EN extrapolate from lower slots. One canonical template before expansion covers both Mesarthim and Basilisk. No evidence justified per-slot wording for this shared JP key.
- 10,757 conflict rows comprised 9,675 agent, 1,078 GitHub and four empty rows. Of 87 literal groups, 46 shared channel and category, 16 crossed channels only and 25 crossed both. Distinct origin references support separate dispatches. Exact job boundaries are unavailable. Deduplication only saw selected pending rows within one split.
- **2 of 92 groups cost zero tokens** (18 rows). One nine-row physical skill differed by a bullet period. Glossary v4 requires “Labyrista (New Year)” over five “Labyrista (New Year's)” translations and fills four blanks. No further group had one clean donor. **90 groups** (10,739 rows, 86 literal and four caravan_buddy template regex) require one reply each under the safe normalization rules. The proposed mechanical majority would require choosing between competing wordings or changing case without authority. Even the 447-row case-only group stays with the worker.
- All 40 holds were untranslated. 34 had unexpected RHS newlines in room_unit_comments (22) and unit_comments (12). Revalidation recovered 33. One needed a fresh Assignment for two glossary tokens. Six had structured-token count errors, recovered from agreeing donors for Euros (5) and Wakana's Offering (1).

## Changed production files under src/mimi

- `xuat/exporter.py` expands positive main/sp slot indices and metadata variants. `xuat/ownership.py` ignores unlinked duplicates for slot inference and retains enemy descriptions without playable owners. `xuat/boss_desc.py` normalizes optional skill bullet stops. `audit/boss_coverage.py` checks concrete effective keys, exposes whitespace aliases, and flags raw placeholders, missing literals and unmapped templates.
- `ops/retry_isolated.py` separates export proof from ordinary retry, rechecks the export plan, normalizes safe values and binds group retry hints. `ops/isolation.py` deduplicates active export cases and fingerprints members. `ops/auto_flow.py` separates DB progress from export coverage, protects export cases during draft promotion and runs donor sync.
- `workpack/materialize.py` and `workpack/splitter.py` reuse a validated current sibling across waves before dispatch. `workpack/importer.py` rejects late conflicting siblings. Only matching host RESERVED dispatch, pack, source, context, prior translation, rank-4 worker and complete live membership authorize supersession. Validate every target and require one final value in the transaction. Incomplete validation reopens the group. `db/store.py` protects mimi_repair alongside human and APPROVED. Existing history and reconciliation origin references provide provenance. No schema, protocol, archive, undo or pruned-scope changes.

## Disposable verification

One `py -3.12 -m py_compile` passed on all 11 files. Used TemporaryDirectory copies and the local v4 glossary. The initial export planner lacked the worktree glossary cache. Staging and dispatch used the verified cache under the temporary root. No separate skill-effects state or unmanaged corpus scan was included.

| Check | Observed |
| --- | --- |
| 10,803 initially open | 63 resolved without workers (6 slots, 18 conflict rows, 39 holds). Physical Skill 2 emitted immediately. |
| Option 5 agent dispatch | 13 packs, 90 reconciliation items plus one hold. 10,740 reserved. The launcher reported copying its temporary prompt to the clipboard. |
| Simulated v2 import | Replayed selected candidates and a corrected hold with frozen Assignments and simulated host windows. After correcting the simulated receipt format, all 10,740 passed, zero flagged or left open. No real worker or live apply. |
| Final stage | 72,780 entries. Enemies.txt has 3,580 distinct literals, eight dual spellings, zero regex, malformed lines, conflicts, raw placeholders or missing effective keys. 32 whitespace aliases. One extra skill shared by enemy 9028003 and six unlinked rows moved from Skills_Shared. |
| Owner keys | Mesarthim 5 and Basilisk 3 share “Deals magic damage to the frontmost enemy”. Physical 2 and Sagittarius 301804/410111001 present. Simulated wording has no editorial authority. |
| Repeat | The first post-import convergence transferred five Labyrista and three Euros origins to deterministic v4 with eight history writes, identical English, statuses and staged files. Repeating convergence and staging then left translations, ledger, history (23,178 rows) and all 413 text files hash-identical. No reopenings. All 42 protected rows unchanged. |

## Remaining verification for Chores

- [ ] Add focused tests for multi-digit main/sp, exact metadata pairs, malformed headers, orphan/playable mixes, collisions and concrete audit omissions. Verify repeated failed exports stay open and recover on changed dependencies.
- [ ] Cover punctuation, v4, hold revalidation, cross-wave reuse, late siblings, rank-0 immunity, stale or partial bindings, invalid/isolated replies, real collector windows, history, undo and repeat stability.
- [ ] Run Ruff, full pytest and git diff --check. Check source docs and complete source commit, merge and push. Keep original local changes separate.
- [ ] After an authorized apply, capture the actual client keys for 302502 and 325900 and a two-digit slot, and verify all four owner cases in Monster Details.
