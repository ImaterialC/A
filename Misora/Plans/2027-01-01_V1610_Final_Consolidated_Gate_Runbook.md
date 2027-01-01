# Misora `v1.6.10` — Sharpened Final Consolidated Gate Runbook (`G0`–`G4`)

- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`)
- **Integration Branch:** `fix/v1610-wave0-ci-youagain-hygiene`
- **Verified Coding Chain (All 6 Coding Waves Complete — ZERO Runtime/Test Execution Yet):**
  - Base `main`: `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
  - Wave 0 + Wave 1: `809752c45fe94c472f4a0be3db2d3b44acd6db7f` (pushed; handoffs `6e3b3add`, `31496951`)
  - Wave 1 Compat Fix: `96f8f5f997bd8f1c0185e7bdb8f773a5960d93de` (pushed)
  - Wave 2: `d59f685e93b7278860380225ffab9f7ad5079d62` (pushed; handoff `bc977dcc`)
  - Wave 3: `c46e579c00e3295c6ee6fde0f04860d687198957` (pushed; handoff `a8afd623`)
  - Wave 4: `e138374c78e830dfc6caac8ed817837f9ef8de64` (local commit; handoff `f761d0fc`)
  - Wave 5: `f39ad886e2c800548d531cdf881ccca6edb3f36b` (local commit; handoff `de2ef0e8`)
- **Parent Plans:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md` (`bb6d0889`) · `Misora/Plans/2027-01-01_Wave5_Desktop_GUI_And_Final_Gate_Plan.md` (`ffc25822`)

---

## 0. Open Dispositions & Release-Blocker Check (Before Merge to `main`)

All 214 unique audit findings are accounted for across Waves 0–5. The following items remain intentionally held/quarantined and MUST be recorded verbatim in the final gate report:

| Status | IDs | Disposition | Release Impact |
|---|---|---|---|
| **P1 HOLD (`D2`)** | `S03-B03`, `S03-B06` | Side-drawer Pin button held pending Lead UX decision (narrow-collapse pin vs removal). | **Blocks release merge** unless Lead explicitly accepts residual risk for `v1.6.10` (or approves a focused pre-merge closure). Does NOT block running `G0`–`G3` verification now. |
| **Policy HOLD** | `S06-OP07`, `S11-B09`, `S11-B12`, `S08-B15`, `S08-B16` | XU003 stays armed-only; non-Windows DPAPI fallback stays Ubuntu-CI-compatible; `atlas_worker.py` stays untouched pending licensed Windows ABI check; LipSync `disabled`/case expansion pending real-bundle inspection in `G3`. | Non-blocking with explicit residual-risk record (`G3` step 3 gathers real LipSync evidence for `S08-B15/B16`). |
| **Quarantine / Design** | `S08-B02`, `S12-B01` (`ADJ-01`), `S08-B03` (`ADJ-02`), `S01-B04` (`ADJ-03`/`D3`), `S15-B08` (`ADJ-06`), `S03-B07` (`ADJ-08`), `S02-B21/B22` | Disproven false positives or intentional UX/compat guards preserved by design. | Closed. |
| **Hypotheses** | `S13-H1..H4` | Separate unread Seg 13 hypotheses (`story_reset.py` new dir child, `checked()`, push/fetch drift, non-destructive partial collect). | Record observed evidence separately if exercised; never conflate with the 214 ledger rows. |

---

## 1. Execution Sequence (`G0` → `G4`, Stop-on-First-Failure)

### `G0` — Pre-Check & Candidate Integrity
1. Confirm branch `fix/v1610-wave0-ci-youagain-hygiene`, `git rev-parse HEAD == f39ad886e2c800548d531cdf881ccca6edb3f36b`, clean working tree (`git status --short` empty), and `0 .pyc` / `0 __pycache__`.
2. Confirm version parity: root `__init__.__version__ == "1.6.10"`, `core.mtl_engine.APP_VERSION == "1.6.10"`, and `tools.release.read_repo_version() == "1.6.10"`.

### `G1` — Headless Compile, Hygiene, Architecture & Full 37-Suite Tier 2
Use Windows Python 3.12 with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUTF8=1`:
1. BOM-safe UTF-8-SIG in-memory `compile()` across ALL tracked `.py` files from `git ls-files -z` (including root, `core/`, `ui/`, `assets/`, `tools/`, `tests/`, `.github/scripts/build_gemini_index.py`) with `py -3.12 -B -W error::SyntaxWarning`.
2. Hygiene assertions: `AGENTS.md <= 8,192 B`, `PROJECT_STATE.md <= 15,360 B`, `misora_config.default.json` parses as a JSON `dict`, `0 .pyc` files.
3. Full Tier-2 regression run (all 37 registered suites + all Wave 0–5 additions):
   ```text
   py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v
   ```
   - Verify all **37/37** registered suites loaded and record exact `PASS / SKIP / FAIL / ERROR` counts + skip reasons.
   - **High-watch regression seams from Waves 0–5:** `test_architecture_guard` (exact MRO `(*EXPECTED_MIXIN_MRO, "Tk")` & 72 UI files incl. new `ui/modal_grab.py`), `test_bugfix_w1b_replace_undo_save_kernel` (W4 `test_05` quarantine & conditional text writers), `test_stab_w1_11_bundle_external_fingerprint` (W1/W4 `BulkFileDelta` + backup rename), `test_pa05a_headless_contract` / `test_pa05b_headless_contract` / `test_bugfix_w2b_mtl_concurrency_drawer` (W5 edited vs unedited scratchpad rules), `test_story_workflow_headless_contract` / `test_story_cli_resilience_and_ui` (W3 PA-04 crash recovery, `box_staged`, remote reset CAS, dashboard CSP).
4. **Single-Pass Mechanical Autonomy vs Smart Agent Escalation:**
   - Trivial mechanical lint nits (`F401`/`B007`/whitespace) or obvious test-fixture typos may be fixed in **one** local pass and re-run immediately.
   - On any **genuine production-logic bug** in `core/` or `ui/`, STOP immediately without pushing, preserve exact failing tracebacks, and publish the diagnostic report to `ImaterialC/A` for Smart Agent repair.

### `G2` — Windows 11 Live Tk & Browser Runtime Matrix (Disposable `%TEMP%` Probes Only)
Run from disposable `%TEMP%` scripts/profiles (zero files left in repo), recording OS display scaling / DPI, Tk build, and per-case results:
1. **Track 0 Phase 1 Replay (34/34 shortcuts):** NumLock (`0x8`), ScrollLock (`0x20`), CapsLock (`0x2`), Windows Alt (`0x20000`), `Entry` & `ttk.Entry` (`TEntry`) `Ctrl+A`, `Ctrl+C/X/V/A`, `Ctrl+B/I/U`, `exportselection=False` across all editors/entries/viewers.
2. **Track 0 Phase 2 + Wave 4/5 Live GUI Matrix:**
   - Read-only viewer `Ctrl+Shift+V` blocked (zero AST/clipboard/journal mutation); `_ai_prompt_panel` shortcut isolation; `txt_box0_summary` AltGr + Cut/Paste.
   - Locked box stays `disabled` across Preview Off/Split/Legacy; Split line-4 typing stays editable while focused and re-evaluates only on confirmed `<FocusOut>` for same live doc/box; Legacy exit restores focus cleanly.
   - Both preview renderers (`preview_ruby` Canvas & compiled `Text`) render `[color=...]`, `[/color]`, `[c]hex[/c]`, `[-]` and clear color stack on `[/]`; `search_hit`/`sel` stay raised above `cstyle_*`; `RubyCanvasView` focus-out dimming & wide-token reachability.
   - `DebugConsole` survives transient render exception without detaching and preserves scroll position when scrolled up.
   - `DualViewController` 10-card scroll responsiveness + fresh source display after edit/Undo; `All Script` ghost `"sel"` sweep on keyboard nav & active caret restore on exit; `DarkMenuBar` header hops (File→Edit→Esc) & non-focusable outside-click focus restore.
   - Modal grabs (`AutoWordWrapDialog` disabled Apply at 0 boxes across wrap/revert, `BatchTranslateDialog` invalid spinbox closes cleanly before poll, nested modal grab restore, `ReplacePrescanDialog` grab-failure cleanup, modal blocking of `Ctrl+F` and `Ctrl+MouseWheel`).
   - **W3 Dashboard Real-Browser Check:** Render unified HTML dashboard to `%TEMP%` and verify zero CSP `style-src` inline violations, `@LIVE_CONFIG@` literal safety, small-run (`<= 6` batches) manual collapse surviving filter redraw, and `staleNotice` clearing on healthy poll.

### `G3` — Real `UnityPy` 4-Bundle Matrix (Read-Only Originals + `%TEMP%` Copies & Audit Roots)
Hash every read-only original BEFORE and AFTER (must be byte-identical). Record `UnityPy` version and per-bundle results:
1. **ADV Round-Trip:** `D:\CDN\shortcut\Storydata\storydata_0000012.unity3d` (verify command IDs, voices, text, non-target objects preserved).
2. **Movie Subtitle:** `D:\CDN\a\storydata\assetbundle\storydata_movie_180100301.unity3d` (verify `.rows`, order, float32 timings, subtitle session restore).
3. **Non-Dummy LipSync:** Select a populated `lipsyncothers_lipsync_{love,shiori,gacha}_*.unity3d` (reject dummy `album`); verify round-trip, non-target preservation, AND record observed `disabled` field types & `m_Name` casing (empirical evidence for held `S08-B15/B16`).
4. **Integrity & Revert (`youagain` Multi-Segment ADV):** On a disposable copy with separated `%TEMP%` Audit/backup/state dirs, reproduce `[345] PRINT` + `[346] SE` + `[347] PRINT` + `[348] TOUCH` (`youagain`), verify `check_integrity` reports `glued_multiseg_boxes`, `revert_autowrap` repairs `"you again"` with `fixed_glued_boundaries` & `fixed_glued_boxes` + verified `.bak`, reopen confirms wire integrity, and 2nd pass is a zero-write no-op.

### `G4` — Final Docs (`W0f`), Two-Commit N-4, Push & PR (STOP BEFORE MERGE)
1. **Commit A — Final `W0f` Docs Sync (only if changed):** Update `CHANGELOG.md` (summarize Waves 0–5 under `## [1.6.10] — 2027-01-01`), `PROJECT_STATE.md` (actual `v1.6.10` verification counts & open holds), `AGENTS.md` (if needed, staying `<= 8,192 B`), and `docs/project/TEST_DEBT.md`. Re-verify `AGENTS.md <= 8,192 B` and `PROJECT_STATE.md <= 15,360 B`. Commit cleanly on `fix/v1610-wave0-ci-youagain-hygiene`.
2. **Commit B — N-4 Symbol Index Regeneration (must be its own clean commit after Commit A):**
   ```text
   py -3.12 -B tools/generate_symbol_index.py
   py -3.12 -B tools/generate_symbol_index.py --check
   ```
   Verify `CHECK PASS` (covers nested `core/**/*.py` and new `ui/modal_grab.py`), inspect diff, and commit ONLY `docs/architecture/MISORA_SYMBOL_INDEX.md`.
3. **Bytecode & Push + PR (NO AUTO-MERGE):**
   - Confirm `0 .pyc`, `0 __pycache__`, and clean `git status`.
   - Push `fix/v1610-wave0-ci-youagain-hygiene` to `origin` and open **1 PR** targeting `main` (recording exact head SHA, `G0`–`G4` results, and held items incl. `D2`).
   - **STOP BEFORE MERGE:** Merging to `main` automatically triggers `.github/workflows/release.yml` (EXE build, `v1.6.10` tag, GitHub Release, Discord announcement). Wait for Hosted CI (`ubuntu-latest` + `windows-latest` all 5 steps GREEN) AND explicit owner/Lead release authorization (including `D2` sign-off) before merging!
4. **Evidence Report:** Publish the complete dated report to `ImaterialC/A` `main` at `Misora/Reports/2027-01-01_V1610_Final_Consolidated_Gate_Report.md` with exact SHAs, commands, counts, skips, real-bundle hashes, and residuals.
