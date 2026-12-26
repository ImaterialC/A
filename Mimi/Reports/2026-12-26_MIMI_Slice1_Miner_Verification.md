# Mimi Slice 1 · `mine-patterns` verification report

**Verdict: PASS.** Read-only live reconciliation matches every v3.1 reference target, the frozen window count is fully accounted, the lean regression file passes, Ruff is clean, and the full suite is green. `Leave-it-to-Mimi` commit `64c3783d067b6639a5dfeed9ad9beff97ced7ad4` was pushed to `origin feat/slice1-mine-patterns` (base `9819c5d272659c8b156ff23daed01b80e0067132`). No PR opened or merged.

- Repo: `ImaterialC/Leave-it-to-Mimi`, branch `feat/slice1-mine-patterns`
- Commit: `64c3783d067b6639a5dfeed9ad9beff97ced7ad4` — 10 files, +1262/−54 (9 `src/mimi/` files + `tests/test_slice1_mine_patterns.py`)
- Spec: [Baseline v3.1 Slice 1](https://github.com/ImaterialC/A/blob/77a93c83ad0bccad4288b082d38aa128175bd007/Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md)
- Handoff: [Slice 1 miner handoff](https://github.com/ImaterialC/A/blob/85a7658a20b72e85c8e9ff04c2343fab28816099/Mimi/Reports/2026-12-26_MIMI_Slice1_Miner_Handoff.md)

## Live read-only run

Command (run 4×, all exit 0, byte-identical stdout):

```
PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 py -3.12 -P -m mimi mine-patterns --json
PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 py -3.12 -P -m mimi mine-patterns
```

| Metric | Value |
|---|---|
| JSON stdout | 112,373,060 bytes, SHA-256 `5116c8fc2c60bd871007165329fe0baf2a968b6099c20827420cfc8df4bfa1cc` (identical across 4 runs) |
| Markdown stdout | 73,958 bytes, exit 0 |
| Report input SHA-256 | `cb2bd5d85b94668b1bb4b7537d36030f97cb4b14493c4214565fef54ca063ff5` |
| Report policy SHA-256 | `54cd0254f0ad649a39d14a70ac931037e0f24e96398a8d13c2532f243d6b7505` |
| Peak RSS / runtime | ~497.7 MB working set / ~22 s (Windows `PeakWorkingSet64`, `python.exe -P -m mimi mine-patterns --json`) |

## Reconciliation vs v3.1 targets

| Check | Target | Live result | Status |
|---|---|---|---|
| Physical tables | 380 (342 translation / 3 support / 35 outside) | 380 (`{'translation': 342, 'support': 3, 'outside': 35}`) | MATCH |
| Configured fields | 490 | 490 | MATCH |
| Missing tables / fields / PK cols | explicit counts | 0 / 0 / 0 | clean |
| Preserved / undecodable / raw-only | explicit counts | 0 / 0 / 0 | clean |
| Active field rows scanned | 200,796 | `configured_cells.matched` = 200,796 | MATCH |
| Distinct decoded strings | 74,569 | 74,569 | MATCH |
| Pending census | 24,357 rows / 6,664 keys | `pending_entries` 24,357, `pending_unique_keys` 6,664 | MATCH |
| Post-deferral ordinary reps | 4,525 | `linked_owners` = 4,525, `ordinary.distinct_slots` = 4,525 | MATCH |
| Post-deferral JP characters | 275,198 | `ordinary_jp_chars` = 275,198 | MATCH |
| Already-deferred bases | 2,138 | `deferred` = 2,138 | MATCH |
| Skill regex skipped | 11,041 | `skipped.skill_regex` = 11,041 (+ warning line) | MATCH |

Queue-count note: the spec's "6,663 first representatives" is the post-adjustment splitter figure after removing five literal rows covered by reviewed siblings; the pending census intentionally reports the raw 6,664 unique keys / 24,357 entries, matching the spec's own pre-adjustment row. The authoritative post-deferral result — 4,525 representatives / 275,198 JP chars — reconciles exactly.

## Frozen baseline window count (first ever measurement)

Control policy: `standard` preset, 1 worker per type, unit-first ordering, no dispatch priorities, `dispatch_limit=0`, uncapped ordinary selection, separate skill state, no A/B replay.

| Lane | Slots | Windows | Wire bytes | Oversized singles | Status |
|---|---:|---:|---:|---:|---|
| ordinary | 4,525 | 201 | 1,169,692 | 0 | available |
| skill | 0 | 0 | 0 | 0 | available (state synced to master `de49cfe1…`, nothing pending) |

- Every projected slot accounted for exactly once: `count_windows` enforces distinct `(pid,eid)` coverage and raises on duplicates/gaps; 4,525 window slots == 4,525 distinct slots. Window size range 1–56 slots (min 1,151 B / max 7,494 B wire).
- `pending_grammar_hits` = 14; `excluded_from_savings` = 0.
- Scan scale: 45,183 retained families, 14,908 pairwise overlap pairs, 23 collision groups, 2,730 unknown quoted spans, 17,668 weak suffix observations. Family `residual_chars` are independent ceilings — overlaps must not be summed.

### Top 10 families (aggregate only; ceilings overlap)

| # | Family id | Span | Class | Support | Reps | Residual JP chars |
|---:|---|---|---|---:|---:|---:|
| 1 | `2c4928dbfd6863d7b887ae09` | bullet | 5 | 125 | 75 | 6,150 |
| 2 | `3d4d90b94a44ad65fe5320d4` | bullet | 5 | 119 | 59 | 4,838 |
| 3 | `8e8c5a9d5d11c9824439b642` | sentence | 3 | 289 | 146 | 3,212 |
| 4 | `e553d89b1bd8367fb88a851c` | line | 3 | 289 | 146 | 3,212 |
| 5 | `79af68047173c5a872c04e03` | line | open | 261 | 146 | 3,066 |
| 6 | `cfc61009d73a4d0d7fa1954b` | sentence | open | 261 | 146 | 3,066 |
| 7 | `0501ed4a84f3bc42034492c7` | sentence | 1 | 1,237 | 241 | 2,880 |
| 8 | `349080e90e0de3e6a48cec6f` | heading | 5 | 1,237 | 241 | 2,880 |
| 9 | `45495f7f96d5ed4cb03b22a0` | line | 1 | 1,237 | 241 | 2,880 |
| 10 | `3e2df6e9c608c92ca75470e3` | line | 3 | 314 | 115 | 2,530 |

(Top families concentrate in `unit_enemy_data.comment` / `enemy_comment_override.comment` — consistent with the spec's boss-comment dominance finding. Raw JP evidence stays in the local JSON only.)

## Input identity (unchanged, matches spec snapshot)

| Input | SHA-256 / identity |
|---|---|
| `master_cdb_derived.db` | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` (19,812,352 B, no sidecars → `immutable=1` reads) |
| `data/mimi.db` | `7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4` (380,547,072 B, no sidecars) |
| Extraction schema | `284374ede0b5cf7047d701ae5db91ee3683a952cf26bcb016169a21b6a5d93b3` |
| Glossary tree | `fb229410cb1abf4204fc140ec8a8bd5037cc03d1a5e7269388d736f63238e143` (rev `093d66d4`), resolved units `493b01388f17d8f0c449cae52bdeafe4b488eae6fec45512d3fc5676a973909b` |
| Pattern rules | `68be5032fdfff1d78ff8f9b1e16f3baa69155e0125cef7a0b4335afc29bb503d` |
| Workspace snapshot | id 1, game_version `10071910`, db_sha matches master |

## Mutation audit

Pre/post SHA-256 + mtime + size + sidecar (`-wal`/`-shm`/`-journal`) sweep over both DBs and full inventories of `data/glossary_v4/` (25 files), `workspace/` (10,163), `reports/` (16), `D:\Mimi\jobs` (42,866) and `C:\[Gacha]\PriconneRe-TL\docs\glossary` (14): **zero mutations to DBs, sidecars, jobs, workpacks, workspace state, reports and the PriconneRe-TL glossary.**

One explained exception: `data/glossary_v4/active.json` (the glossary activation pointer, not content) was rewritten once at 21:36 local during the *first full pytest run* — the pre-existing `load_active_glossary` staging path refreshing a stale pointer to the same tree `fb22941…`; revision payloads untouched since Dec 23. Proven unrelated to Slice 1: `mine-patterns` was re-run immediately before/after with `active.json` SHA-256 `ff8d3617…` identical across the run, and a second full pytest run produced no further writes. `src/mimi/ops/protocol.py` still has zero `mimi.*` imports (verified by grep).

## Regression & lint

New `tests/test_slice1_mine_patterns.py` (9 tests, all pass) covers: committed live-WAL read-only snapshot, rollback-journal / unmatched WAL-SHM refusal, concurrent-drift fingerprint check, physical census + malformed TEXT/undecodable cells, alias-shape merging, shuffled-input byte-stable JSON determinism, collision flagging, pairwise overlap accounting, preserved/raw-only flags, multiline bullets, `{N:…}` slots, `plan_workpacks`↔`split_workpacks` persisted parity (entries, linked bindings, counters), missing-base deferral, capped `limit=1` selection.

| Command | Exit |
|---|---:|
| `py -3.12 -m ruff check --no-cache tests/test_slice1_mine_patterns.py <9 changed src files>` | 0 (all checks passed) |
| `py -3.12 -m pytest -q --tb=short` (full suite, `PYTEST_ADDOPTS="-p no:cacheprovider"`) | 0 — **353 passed** in ~61 s (run twice, identical) |
| `git diff --check` | 0 |

## Pushed artifacts

- `ImmaterialC/Leave-it-to-Mimi` `feat/slice1-mine-patterns` @ `64c3783d067b6639a5dfeed9ad9beff97ced7ad4` (only the 10 intended Slice 1 files; workspace/reports/FETCH_HEAD/`git`/`py` strays left untracked and uncommitted).
- This report on `ImaterialC/A` `main`.
