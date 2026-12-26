# Misora Editor v1.5.3 Step 1 — CAT ADV Inspector + Calibrated Dialogue Ruler: Verification Report

**Date:** 2026-12-27 · **Repo:** `ImaterialC/Misora-Editor` · **Branch:** `feat/v153-cat-adv-ruler` (deleted after merge)
**Scope:** Step 1 only — read-only ADV command inspector + calibrated Dialogue ruler. Steps 2/3, tag work and release builds were explicitly out of scope. No story migration or settings changes.

## SHAs

| Item | SHA |
|---|---|
| Base (`origin/main` at start, verified unchanged after fetch) | `13038ba3ebdb009d03dd098677d65d59857742c8` |
| Source + tests + docs commit | `698ab0d598f5da2315d6eb025c9fb2d8e7020a1e` |
| N-4 symbol index commit | `b467fad86e8fd2287f6024bbd77ffb667a85f795` |
| Merge commit on `main` (remote verified) | `6581892c9d6a16bc524d518f9e5043fe1b07d3e2` |

## Changed-file contract

Seven modified source files + three new Python modules, matching the handoff table:

- Modified: `__init__.py` (→ `1.5.3`), `core/__init__.py`, `core/ruler_tiers.py`, `misora.py`, `ui/dialogs/common.py`, `ui/dual_view.py`, `ui/mixins/panels.py`
- New: `core/adv_commands.py` (327 lines), `ui/adv_inspector.py` (267), `ui/dialogue_ruler.py` (74)
- Tests updated/added: `test_pa01_layout_contract.py`, `test_pa01_layout_helpers.py`, `test_pa02b_live_tk.py`, `test_stab_w1_05_ast_voice_span.py`, `test_t04_overflow_line4_numerator.py`, `test_v15_s02_fonts_ruler_metrics.py`, `test_v15_s03_all_script_preview_paste.py`, `test_v15_s09_core_fixes_54d.py`
- Docs: `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/{DECISIONS,MANUAL_QA,MILESTONES,TEST_DEBT}.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/MISORA_SYMBOL_INDEX.md` (N-4)
- `misora_artificial_boxes.json` preserved untracked; SHA-256 `29032eca23d82f0a360be14055e6544a10a9660fe4941a0572b6414c5c5f760d` (224,124 bytes) identical before/after. Pre-existing 119 `.pyc` files untouched.

## What was verified

### Step 2 — audit & regressions
- Full diff audited including all three new modules; mixin order, Rule 22 (pure-stdlib core), BOM (`utf-8-sig`) and legacy API seams preserved.
- New headless regressions: 129-label table coverage (`-1..127`), Default/Script/Inherited purity (no record/arg/UID/v2 drift), Invalid/Mixed/Unknown, 36/85 reach ranges, branch uncertainty, ruler profile/step evaluation, fitted label formats.
- Stale-contract tests updated to the new calibrated labels (`~1/57d`, `~62/67d`, `4/3L`→fitted capacities, `70`-digit red boundary, ruler-on mapping check). One real Step-1 defect found and fixed: `/NL` denominator now uses the selected step's line capacity instead of hardcoded 3.

### Step 3 — ADV state semantics (live Tk probe, 38 checks)
- All field labels verified live: `Default (~23)`/`Default (~Normal)` muted gray, `38 · Script`, `38 · Inherited`, `Invalid`, `Mixed`; window `Mixed`/`Default (~Normal)`; non-Normal window suppression of fitted step confirmed via `reasons`.
- Single click focuses only; double-click / Enter / Space / `ADV locked ▾` menu open Details; Escape and Close restore focus to the field; Details lists `[row] UID args` provenance per segment.
- Locked even with `adv_command_editing=true` in config (flag is inert; menu reads `ADV locked ▾`, Details state "native editing unavailable").
- `_adv_projection` cache: reused on text-only `inject_box` writes (PRINT/narration UID check), rebuilt on structural change, document switch, and mode change; inspector hidden for Box 0, Preview, continuous/All Script and subtitle sessions.
- Raw view shows official `NN NAME` labels appended per record; inline `Inline size (Legacy)` insert + undo verified; Size menu structure = `Inspect native size…` (accelerator `… · Locked`) + separator + `Inline size (Legacy)` cascade (5 entries).

### Step 4 — ruler calibration
- `s23-normal` steps `57×3 / 60×3 / 67×4 / 72×4 / 96×5 / 115×5 / 144×6` exercised at exact and ±1px boundaries, 1–7 lines, invalid sizes, and 145×3 out-of-range via new headless tests; transitions 3→4→5→3 lines, first-line 60d, empty fourth line covered.
- Paint rules: amber beyond 57d boundary, red beyond 60d, independent line-4+ vertical marker, extension highlight 57d→cap, unmapped canvases skipped (legacy drew anyway — intentional change), gutter empty, selection/search priority, NGUI/ruby/placeholder/non-BMP handling covered by existing + new tests. Wrap stays 54d with 59d tolerance ≤3 lines; legacy Preview path unchanged.

### Step 5 — live Tk Windows
- Scripted probes on Windows Tk: all four themes (`Misora Purple & White`, `Misora Classic (Dark)`, `Midnight Violet`, `Clean Daylight`) — field/body contrast 14.4–16.9:1, labels and Details pack/unpack correct.
- Dual View geometry parity suite (`test_pa02b_live_tk`, 7 tests) green including inspector-aware spacer alignment; narrow/dual collapse covered by `test_pa02a/b` suites.
- Live suite batches: 41-test focused batch and a 136-test broad batch run; all failures investigated (below).

## Gate results

### Local gates on clean copy, Python 3.12.10 (`py -3.12 -B -W error::SyntaxWarning`)

Run twice: once on a file-copy candidate (`D:\Temp\misora-gate-clean`, needed an empty initial commit for `git diff HEAD`-dependent tests) and once on a `git worktree` of final SHA `b467fad8` (`D:\Temp\misora-gate-final`).

| Gate | Result |
|---|---|
| A — BOM-safe in-memory compile | PASS — 237 tracked Python files |
| B — hygiene (PROJECT_STATE 7,636B ≤15,360; AGENTS 5,125B ≤6,144; 0 .pyc) | PASS |
| C — `tools/generate_symbol_index.py --check` (strict, post-commit) | PASS |
| D — 43 registered unittest suites | PASS — 504 tests, 0 fail, 0 error, 2 intentional skips |
| E — post-run zero .pyc | PASS |

### Hosted CI (`.github/workflows/ci-headless.yml`)

| Run | Ref | Result |
|---|---|---|
| [52004718288](https://github.com/ImaterialC/Misora-Editor/actions/runs/52004718288) | `feat/v153-cat-adv-ruler` @ `b467fad8` (workflow_dispatch) | PASS — windows-latest + ubuntu-latest, Python 3.12, all steps A–E incl. strict C |
| [52004900660](https://github.com/ImaterialC/Misora-Editor/actions/runs/52004900660) | `main` @ `6581892c` (push) | PASS — both OS, all steps |

## Failures investigated (none caused by Step 1)

1. **`test_v15_s09_core_fixes_54d::test_probe_2`** — `_pinned_speaker_name` `'Pecorine'` vs `'Kokkoro'`; **reproduces identically at base `13038ba3`** in a clean worktree. Pre-existing defect; recorded in `docs/project/TEST_DEBT.md` §E.4.
2. **`test_stab_w2_03::test_06_map045`** — AST contract expects 4 `winfo_ismapped` call sites; file already has 8 at base. Stale contract predating Step 1; recorded in TEST_DEBT.
3. **Order-dependent live-Tk flakes** — `test_v15_track5_live_tk::test_aud13` (empty selection) and `test_misora_ui_integration::test_11` (ribbon reqwidth 615>550) failed once inside a 20-suite batch; **both pass in isolation on branch and at base**. Suspected cross-test state pollution; recorded in TEST_DEBT.
4. **Real Step-1 defect fixed in scope** — `/NL` overflow denominator hardcoded to 3; now uses the fitted step's line capacity (`tests/test_t04`, `test_v15_s02`, `test_pa02b`, `test_v15_s03`, `test_v15_s09` assertions updated to the new calibrated contract, not weakened).

## Cleanup status

- Removed: `D:\Temp\misora-gate-clean`, `D:\Temp\misora-gate-final` worktree, `…\Temp\misora-base` worktree, all probe scripts, `/tmp/probe_step5.py`.
- Deleted local + remote `feat/v153-cat-adv-ruler` after verified merge.
- `D:\Misora-Editor` on `main` @ `6581892c`, clean except preserved untracked `misora_artificial_boxes.json` (hash-verified). Pre-existing stashes and other worktrees untouched.

## Remaining risks / pending

- Native Windows 125% (120 DPI) visual sign-off for the inspector/ruler/Size menu pending — tracked in `docs/project/MANUAL_QA.md` (automated live-Tk does not cover native OS scaling).
- Two pre-existing live-Tk failures and two order-dependent flakes documented in TEST_DEBT §E.4; recommend separate triage.
- Steps 2/3 of the CAT ADV track, tag work and release builds remain out of scope; `v1.5.4+` is the next queued roadmap target.
- Rollback after merge: `git revert -m 1 6581892c` (revert the merge commit) per repo convention.
