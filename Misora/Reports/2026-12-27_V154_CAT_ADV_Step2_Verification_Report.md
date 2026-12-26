# V154 CAT ADV Step 2 — Implementation & Verification Report

Date: 2026-12-27 · Repo: `ImaterialC/Misora-Editor` · Branch: `feat/v154-cat-adv-editing` · Base: `6581892c9d6a16bc524d518f9e5043fe1b07d3e2`

## Verdict

**Implementation complete and locally gated; release BLOCKED.** `QUALIFIED_TRANSITIONS` in `core/adv_edits.py` is intentionally empty — no `36`/`85` transition has reproducible live-client evidence, so both commands remain View-only even with `adv_command_editing` enabled. Per the approved plan and handoff, the feature branch was committed, gated, and pushed for hosted CI, but **not merged to `main`**.

## Commits (exact SHAs)

| SHA | Subject |
|---|---|
| `fae0e10e` | feat: v1.5.4 step 2 gated native ADV command editing (17 files, +1860/−54) |
| `33040228` | docs: refresh v1.5.4 step 2 symbol index |

Branch head pushed: `330402283c7407577950031ec9e9ecd6321e29ae`.

## Changed paths

- Source: `__init__.py` (1.5.4), `core/__init__.py`, `core/adv_edits.py` (new, ~277 lines), `core/undo_journal.py` (`native_adv` + `record_native_adv`), `misora.py` (+306: pref persistence, baselines, proposal/consent/epoch state, `_adv_flush`/`_apply_native_adv`/`_adv_propose`/`_adv_availability`/`_adv_forecast`/`_refresh_native_adv`, native `_apply_delta` branch, Raw-mode undo guard, XUAT `native_only`/`uncertain`/`pending_uids` suppression), `ui/adv_inspector.py` (+240 inline picker/confirm/apply, unsaved markers), `ui/dialogs/options_modal.py` (+80 default-off checkbox, scrollable Appearance, `apply_and_save` single-write rollback, `focus_adv_editing`).
- Tests: `test_stab_w1_05_ast_voice_span.py` (+379, `TestV154AdvEdits`), `test_bugfix_w1b_replace_undo_save_kernel.py` (+422, `TestV154NativeAdvEditing` — 9 host tests on real journal/checkpoint/XUAT bindings), `test_pa02b_headless_contract.py` (+108, options truth table), `test_pa04_headless_contract.py` (+58, continuation/registry reopen).
- Docs: `DECISIONS.md` (DEC-08 Step 2 addition), `TECHNICAL_SPEC.md` (Step 2 contract section), `PROJECT_STATE.md`, `CHANGELOG.md`, `MILESTONES.md`, `MANUAL_QA.md` (client-qualification row), generated `MISORA_SYMBOL_INDEX.md`.

## Verification actually run (Windows, Python 3.12, `py -3.12 -B`)

### Focused headless (working tree)
- `test_stab_w1_05_ast_voice_span` + `test_bugfix_w1b_replace_undo_save_kernel` + `test_pa04_headless_contract` + `test_pa02b_headless_contract`: **87 tests, OK** (includes 27 pure-planner, 9 host-binding, 2 options-modal, 1 PA-04 cases added this session).

### Live Windows Tk (working tree)
- `test_pa02b_live_tk`: 7/7 OK · `test_v15_s02_fonts_ruler_metrics` + `test_p3_s13_ribbon_shortcuts`: 12/12 OK · `test_v15_track4_live_tk` + `test_v15_track5_live_tk`: 16/16 OK · `test_pa04_live_tk`: 4/4 OK.

### Section 6 gates A–E — isolated clean worktree at `33040228`
- **A** BOM-safe in-memory compile: PASS, 238 tracked Python files.
- **B** hygiene: `PROJECT_STATE.md` 8365 ≤ 15360, `AGENTS.md` 5125 ≤ 6144, 0 `.pyc`.
- **C** N-4: `tools/generate_symbol_index.py --check` → CHECK PASS.
- **D** all 43 headless suites: **525 tests, OK (skipped=2)** — both skips are `MISORA_CDN_ROOT not set` environment skips, same as CI.
- **E** post-suite bytecode: 0 `.pyc`.

### Static JP fixture trace (read-only, `load_bundle_story` + `assess_existing_adv_edit`)
Full detail in `2026-12-27_V154_CAT_ADV_Step2_Fixture_Trace_Evidence.md` (same folder). Summary:
- `9000003` (6916 B, sha256 `a4db1b0c…`): branch-free; `[7] 36 '50'` → box#1, restored by `[16]/[17]`; `[93]/[94]` → boxes 6–15 shared; `[497]/[498]` trailing setters have no consumers (EOF).
- `2102099` (16461 B, `7dd936e0…`): box#58 and all boxes 53–97 → `branch 'Branch path unknown'` — confirmed negative case.
- `4015001` (8000 B, `70ddc276…`): box#2 clean single-consumer assessment (`36 '28'`→boundary `[40] '23'`; `85 '3'`→boundary `[39] '1'`); boxes 3–21 branch-blocked — matches "refuse the second range".

## Blockers / not done

1. **Client evidence (release blocker).** No live game-client captures exist for any 36/85 transition. Required per transition: build + story/asset hashes, XUnity settings, timing, affected range, restored state. `QUALIFIED_TRANSITIONS` stays empty; Step 2 is not shippable.
2. **Hosted CI unverified from this environment.** `gh` is not authenticated (`gh auth status` → not logged in); push succeeded via git credential manager but CI status on `33040228` could not be checked. The branch is pushed; CI runs server-side.
3. **Merge to `main` not performed** — gated on client evidence + green hosted CI per handoff.
4. Live-client gameplay checks (playback, voice timing, progression) not run — no client access.

## Risks / notes

- `record_native_adv` raises inside batch/nested ops; `_apply_delta` validates lifetime token, `replay_matches`, exact arg swap and restores dirty state on failure — all covered by the 9 new host tests.
- `adv_command_editing` defaults off; Options save failure leaves the live flag untouched (truth-table tested).
- Untracked `_scratch/` probes, `_misora_diff.txt`/`_inspector_diff.txt`/`_options_diff.txt` and pre-existing `misora_artificial_boxes.json` were preserved and not committed.
- Pre-existing bytecode (~119 at intake) preserved; gates ran `-B`.

## Cleanup

Gate worktree `D:\Misora-Editor-gate` removed. Feature branch retained (not merged). No user files deleted.
