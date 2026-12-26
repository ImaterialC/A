# Mimi Slice 4 · Boss Decomposition — Chores verification & delivery report

**Verdict: DELIVERED (merged).** All local gates green; PR [#39](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/39) merged to `main` as `86b77d4d060263c000f160f6dad6399eb2e59796` after exact-head CI passed. Rev 4 **client checks remain UNVERIFIED** (require the live Unity game client); merge was explicitly authorized by Cornelia despite that gate.

- Repo: `ImaterialC/Leave-it-to-Mimi`
- Branch: `feat/slice4-boss-decomposition`, base `6f6ce0eda0bb848d90a369a652de3cd6a91d449a`
- Feature commit: `57a675cc8bd2763a7c565d490368da35bd058701` (11 files, +1,275/−120)
- Merge commit (`main`): `86b77d4d060263c000f160f6dad6399eb2e59796`
- PR head CI: `verify` pass (2m19s) + `publish` pass (1m3s) on `57a675c`; post-merge `main` CI + Publish both **success**
- Handoff: `ImaterialC/A@455702f` (`Mimi/Reports/2026-12-26_MIMI_Slice4_Boss_Decomposition_Handoff.md`)

## Scope verified

Nine source files (`cli.py`, `ops/boss_pilot.py`, `workpack/boss.py`, `workpack/boss_graph.py`, `xuat/boss_desc.py`, `xuat/exporter.py`, `xuat/ownership.py`, `xuat/patterns.py`, `audit/boss_coverage.py`) plus two test files. Schema version 2, stdlib-only runtime, safety defaults, and zero `mimi.*` imports in `ops/protocol.py` preserved (regression-tested).

## Gate results

| Gate | Command / check | Result |
|---|---|---|
| Compile | `py -3.12 -m py_compile` on all 9 source files | PASS (exit 0) |
| Real CLI | `mimi --config local_config.json pilot-boss` then `--details` (Python 3.12.10, `py -3.12 -P -m mimi`) | PASS — counts below |
| Bound replay | `pilot-boss --answers first.json` (+ `--details` variants, repair, negative envelopes) | PASS — details below |
| Disposable export | `export --stage` strict and `--isolate-defects` on temp-copy TL tree + SQLite-backup `mimi.db` | PASS — strict fails closed on 3 known divergent name conflicts (アカ/アオ/精霊); isolation staged 411 files / 65,581 entries / `partial_success` |
| Coverage audit | `audit-boss-coverage` on disposable copy | PASS — numbers below |
| Regression tests | new `tests/test_slice4_boss_decomposition.py` | **23 passed** |
| Updated legacy test | `test_pr8c_audit_hardening.py::test_xuat_percent3d_rejection_and_hazard_semantics` | PASS — now asserts strict `ExportValidationError` + isolation quarantine |
| Full suite | `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q --tb=short` | **476 passed**, 0 failed (~81 s) |
| Ruff | `py -3.12 -m ruff check --no-cache` on all 11 changed files | 0 errors |
| Whitespace | `git diff --check` | clean (LF→CRLF notices only) |
| Live-input parity | SHA-256 pre/post | **ZERO-MUTATION** (below) |
| Client (Rev 4) | cache / passthrough / spammer / scrolling / glyphs / reload in live game | **UNVERIFIED** — requires interactive Unity client; merge authorized by user |

## Pilot reconciliation (live read-only inputs)

`pilot-boss` and `--details` produced identical binding `43346c3f…d2e61e`; re-run after in-verification fixes was byte-identical.

- Managed literals: **2,204** ✓ (matches REVIEWED `0_MasterDB/Enemies.txt` registry, SHA `f9e07bf9…eb24`)
- REVIEWED: **1,651 rows / 1,348 keys** ✓; screens: **870** JP bullet keys, **461** equal-positive-count keys (409 unequal), `managed_equal_positive` 461 ✓
- Representatives: **493** ✓ → 136 retained parents, 357 fallback (`no_net_savings` 243, `unscoped_heading` 97, `whole_only` 8, `inline_mechanic` 3, `source_or_owner_drift` 6)
- Mining: 2,447 active comments; rejections reconciled (`no_lossless_bullets` 463, `missing_mechanic` 296, `heading_order` 98, `ambiguous_continuation` 99, `unalignable` 1,066 total, `conflicting` 23, `semantic_review_required` 587, `verified` **0** — no scoped heading/body pair matched an exact semantic witness; matched_spans 0 is therefore expected, not drift)
- Shared children: `s0`/`s1`/`s2` (中/大/小 battle-start defense effects) with **71 / 8 / 57 distinct consumers** (≥2 each); residual 173,058 B + fallback whole bytes ⇒ projected 483,383 B vs whole 504,328 B = **+20,945 B saved**, positive net after framing and fallbacks; `after > before` guard enforced in code
- Whole-only: all 8 `WHOLE_ONLY` record keys (incl. `unit_id=324602`, override `enemy_id=924331101`) rejected from decomposition → whole route ✓
- Boss 323402: falls back `unscoped_heading` (【回帰の薔薇】 lacks a scoped lexicon label) → stays whole-route; both Rose roles preserved by construction. Formatter idempotence and heading+inline role survival covered by regression test
- Donor-agreement / conflicting-evidence paths: `verified=0` on live data so no live donors exist; `align_reviewed`/`verified_wording` exact-match and conflict counting covered by unit tests

## Replay verification (real bound replies)

- `first.json` (binding `43346c3f…`, answers for `p102` slots + `s0`–`s2`): `complete=1`, emitted one literal for `p102` only; 135 requests still `missing`/blocked — defect isolation confirmed. Literal round-trips through `parse_xuat_line` (key=JP, value=EN with `[MODE 1]`, merged lore, `►` bullets); `jp_utf16=529`, `en_utf16=1123`, `verify_lookup=false`
- `badfirst.json` + `repair.json`: invalid `s0` attempt recorded as failure then cleared by single repair; `missing` shrank correctly (`s0` accepted, `s1`/`s2` still missing) — one-repair-per-request honored
- Negative envelopes all fail closed (exit 1, `error: ValueError`): stale binding, unknown/extra request IDs, duplicate accepted reply / retry exhaustion
- Byte estimates reported are measured `canonical_json_bytes` frame costs, not token estimates

## Export & coverage on disposable copies

- Strict `export --stage`: `EXPORT_CONFLICT` — 3 divergent `v4_manual_review_name_conflict` keys (アカ, アオ, 精霊), same set isolated by Slice 3; **no files written**
- `export --stage --isolate-defects`: `partial_success`, run `run_20261226_221710_076838_000001`, 411 files / 65,581 entries / 3 isolated (`CONFLICT_UNRESOLVABLE`), 0 codec skips, 2 expected warnings (291 withheld deterministic, skill_action_regex opt-in)
- **Base-vs-branch parity:** staged trees from base worktree `6f6ce0e` and feature head are byte-identical except `stage_manifest.json`; `Enemies.txt` identical 2,191 literal keys, 0 value diffs (the 13 managed-only Shadow literals absent at base too — pre-existing routing, not a Slice 4 regression)
- Staged `Enemies.txt`: 2,191 entries, all `parse_xuat_line` round-trip clean, **zero `r:`/`sr:` entries**
- `audit-boss-coverage`: `enemy_only.skill_data.description` 32 unique keys / 100% translated; DB census confirms **55 enemy-only rows / 32 keys / 17 `{0}` templates / 38 slot rows / 19 distinct expanded keys**; one key shared by 1 enemy-only + 6 non-enemy rows (routing guard verified); `lengths_utf16` 2,502 measurements; max comment UTF-16 JP 1,094 / EN 1,963; `over_limit_jp` 0
- UTF-16 boundaries (1,999/2,000/2,001 incl. non-BMP, EN length informational-only, `allows_queue` passthrough/spammer) covered by unit tests; Rev 4 client runtime checks UNVERIFIED (above)

## In-verification fixes (all within authorized scope)

1. **Circular import (real defect):** `xuat/patterns.py` top-level `from .boss_desc import parse_boss_context` broke `import mimi.xuat.boss_desc`/`patterns` in isolation (`boss_desc → mimi.extract → extractor → patterns`). Fixed with a lazy import inside `_is_enemy_protected_entry`; all 8 module entry points now import standalone (regression-tested via subprocess).
2. **`_content` parity-guard false rejection (real defect):** the formatter legitimately unwraps hyphenated continuations (`- ` → mid-line prose), but `_content` normalized line-initial `- ` to `► `, producing a mismatch → `format_boss_description_checked` returned `None` and legacy callers silently kept unformatted text (broke `test_pr5a` edge case). Fixed by normalizing mid-line ` - ` to the same bullet token before whitespace stripping.
3. **Legacy test alignment:** `%3D` hazard test updated — Slice 4 makes unencodable `Enemies.txt` literals a hard `ExportValidationError` under strict export and an isolated defect under `--isolate-defects` (verified live on disposable workspace).
4. New `tests/test_slice4_boss_decomposition.py` (23 tests): grammar lossless/offsets, all parse rejections, align/verified-wording exactness, `validate_answer`/`assemble` guards + literal round-trip, graph profitability (≥2 consumers, singleton exclusion, unprofitable drop), replay binding/duplicate/repair, preview blocking, strict-boolean context parsing, UTF-16 boundaries/non-BMP/queue gating, formatter idempotence + 323402-style repeated section, slot-expansion strictness, import-cycle + protocol/schema invariants.

No production-logic rewrites beyond the two defect fixes; no genuine data or safety regressions found.

## Commits & cleanup

- Feature: `57a675cc8bd2763a7c565d490368da35bd058701` on `feat/slice4-boss-decomposition` (pushed)
- Merge: `86b77d4d060263c000f160f6dad6399eb2e59796` on `main` (pushed; local `main` fast-forwarded to `origin/main`)
- Branches: remote `feat/slice4-boss-decomposition` deleted by merge; local branch deleted after confirming head `57a675c` == delivered head; base worktree `D:\slice4_scratch\base_wt` and all `D:\slice4_scratch` artifacts removed; stray `%TEMP%slice4_pilot.*` files removed
- Left intact: live `data/mimi.db`, derived DB, pre-rescue backups, PriconneRe-TL checkout, `D:\Mimi\jobs`, pre-existing untracked files (`FETCH_HEAD`, `_slice*_pre_hashes.json`, `git`, `nul`, `py`, `reports/*`, `workspace/dispatch` modifications)

## Live read-only inputs — SHA-256 (identical pre/post)

| Path | SHA-256 |
|---|---|
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` |
| `D:\Leave-it-to-Mimi\data\mimi.db` | `7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4` |
| `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak` | `76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f` |
| `…\Text\0_MasterDB\Enemies.txt` | `f9e07bf99cb4797652a64f74360725d1cc6f3719bc937bb9bb765a3f0464eb24` |

## Remaining / deferred

- **UNVERIFIED:** Rev 4 client runtime checks (cache, passthrough, spammer early-guard, scrolling, glyphs, reload) — need live game session; not a Slice 4 code gate per implementation handoff but listed in chores checklist; merge proceeded on explicit user authorization.
- Slice 5 owns comparative replay, cap tuning, and release gates. `verified=0` donor reuse means no shared-wording savings materialized yet; fresh defense sharing (+20.9 KB projected) is the only current gain.
