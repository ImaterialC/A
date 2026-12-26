# Mimi Slice 1 · Pattern miner handoff

Local source branch `feat/slice1-mine-patterns` starts at `9819c5d272659c8b156ff23daed01b80e0067132`. Source changes remain uncommitted. Scope follows [Baseline v3.1, Slice 1](https://github.com/ImaterialC/A/blob/77a93c83ad0bccad4288b082d38aa128175bd007/Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md).

## Changes

Under `src/mimi/`, `cli.py` and `ops/mine_patterns.py` emit Markdown or full JSON on stdout. `ops/mining_inventory.py` reads pinned SQLite transactions, profiles physical columns and reconciles configured candidates. `glossary/units.py` exposes resolution on the same connection. `ops/pattern_scan.py` groups typed shapes, links decoded offsets to raw sources and sweeps pending intervals for coverage and pairwise overlaps. Family ceilings overlap and do not predict actual token savings.

`workpack/splitter.py` separates `plan_workpacks` from generation and persistence. `ops/mining_baseline.py` reuses `ops/manifest.py` assignment and projection plus `ops/protocol.py` window building through an in-memory reader. The control defaults to one worker per type, configured agent preset, unit-first ordering without live dispatch priorities, uncapped ordinary selection and separate skill state. No A/B replay.

## Test focus and remaining verification

1. Run real read-only `mimi mine-patterns --json` against the live Kyouka master and Mimi workspace. Reconcile 380 tables (342 translation, 3 support, 35 outside), 490 fields and 4,525 post-deferral ordinary representatives / 275,198 JP characters against matching inputs. Record actual windows, bytes, oversized singles and skill availability. Check every projected slot once. These figures are reference targets, unverified here.
2. Verify no input, sidecar, glossary, cache, job or workpack changes. Exercise a committed live WAL, absent or incomplete sidecars and concurrent drift. A rollback journal or unmatched WAL/SHM pair currently stops the run.
3. Check capped selection, missing bases, linked keys, shuffled inputs, malformed TEXT, aliases, protected slots, multiline bullets, collision and overlap accounting. Compare JSON and Markdown, measure memory on the full corpus and check legacy split and packet parity.
4. Run regression suite, lint and formatting checks. No tests added or run. Only `py -3.12 -m py_compile` on all nine changed Python files ran and passed. Runtime and live reconciliation remain unverified.
