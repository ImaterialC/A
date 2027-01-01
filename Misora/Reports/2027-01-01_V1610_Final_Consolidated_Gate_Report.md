# Misora v1.6.10 Final Consolidated Gate — Verification Report

Date: 2027-01-01  
Runbook: [8755f105](https://github.com/ImaterialC/A/commit/8755f1059b58f4aab0b6b5b99b051aa8e4559680)  
Source: `fix/v1610-wave0-ci-youagain-hygiene` at `f39ad886e2c800548d531cdf881ccca6edb3f36b`

## Outcome

**INCOMPLETE. No source push or PR.** G0 passed, G1 compile/hygiene passed, G2 was partially exercised, and all four G3 disposable bundle checks passed. The complete Tier 2 and browser security checks could not be executed in this session. G4 was not performed. No production-logic failure was established. No merge, tag, or release workflow was initiated.

| Gate | Result |
|---|---|
| G0 | PASS |
| G1 | PARTIAL — compile and hygiene passed; full Tier 2 unverified |
| G2 | PARTIAL — selected live Tk checks passed; full matrix unverified |
| G3 | PASS — four disposable checks; original hashes unchanged |
| G4 | NOT RUN — no source commits, index generation, push or PR |

## G0 and G1

- Branch and HEAD matched the requested values. `git status --porcelain=v1 --untracked-files=all` was empty at start and finish. Windows Python 3.12.10; root version, `core.mtl_engine.APP_VERSION`, and `tools.release.read_repo_version()` all returned `1.6.10`.
- With `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1` and `py -3.12 -B -W error::SyntaxWarning`, in-memory UTF-8-SIG compilation passed for all 208 tracked Python files from `git ls-files -z`, including `.github/scripts/build_gemini_index.py`.
- `AGENTS.md` 5,880 / 8,192 bytes; `PROJECT_STATE.md` 13,969 / 15,360 bytes. `misora_config.default.json` parsed as a JSON object. Both initial and final source scans found 0 `.pyc` and 0 `__pycache__` directories.
- The prescribed `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v` was not run. The 37/37 suite load and total pass/skip/fail/error counts are **unknown**.
- A focused, non-security unittest run on a disposable tracked copy used `-B -W error::SyntaxWarning -m unittest tests.test_sub01_subtitle_model_and_codecs tests.test_lipsync_others_io -v`. Results were 42 run, 39 pass, 3 skip, 0 fail, 0 error. The three `TestBundleIOIntegration` skips were `test_inspect_translatable_bundles`, `test_roundtrip_edit_preserves_structure`, and `test_roundtrip_noop_logical_identity`, each because `MISORA_CDN_ROOT` was unset. This is not a Tier 2 total.

## G2 live Tk evidence

A disposable tracked copy and separate temporary application data directories were used on Windows. Tk 8.6.15 reported scaling 1.3333333333333333 and 96.0 pixels/inch. OS display scaling was not independently measured. A disposable ADV opened with three boxes.

- 34 selected shortcut dispatcher cases passed using synthetic events and mocked action callbacks. Coverage included 14 Ctrl, 9 Ctrl+Shift, 6 Ctrl+Alt, 4 native and AltGr+Q cases. State masks included NumLock 0x8, ScrollLock 0x20, CapsLock 0x2 and Alt 0x20000.
- Seven auxiliary entry shortcut cases passed, with two real entries reporting `exportselection=0`. This does not establish native clipboard behavior or coverage across all Entry/TEntry widgets.
- The locked dialogue remained disabled in Preview Off, Split and Legacy, and returned to normal when unlocked. Empty AutoWordWrapDialog Apply was disabled and its grab was released.
- Preview color parsing was checked for the exercised tag forms and reset behavior. This was parser evidence only, without a complete visual rendering assessment. No callback errors were recorded in the corrected probe.
- An initial probe asserted the wrong widget (`txt_box0_summary`) and reported `AssertionError ('off', 'normal')`. The corrected probe checked `txt_dialogue` after the actual lock action and passed. This was a probe error.
- Remaining Phase 2, focus/selection, full preview rendering, console, dual-view, menu and nested-modal cases and the real-browser dashboard matrix remain unverified. Temporary probe directories were removed after processes exited.

## G3 real bundle evidence

UnityPy 1.25.0 emitted a Unity version fallback warning for 6000.0.58f2. All reads and writes for round-trips used disposable temporary copies. SHA-256 values below matched before and after on the originals.

| Original | SHA-256 | Result |
|---|---|---|
| `D:\CDN\shortcut\Storydata\storydata_0000012.unity3d` | `d96406572a369cfb3048a266a297684f344f7bf907330dcd023130b6f9a79e8e` | PASS — 49 records, 3 boxes; save/reopen preserved command arguments and wire data. |
| `D:\CDN\a\storydata\assetbundle\storydata_movie_180100301.unity3d` | `54abe0f862338310d1f803a51456bf69cf3f03b466037f82dc4169ebffd9367d` | PASS — 1 subtitle row; order, float32 timings and extras preserved. Staging a cue left the source unchanged and a new session restored the baseline. |
| `D:\CDN\a\lipsyncothers\assetbundle\lipsyncothers_lipsync_gacha_1001.unity3d` | `d11a232d67a1e2e5611c20d1a66d966db17d7ad47db71840e5da1f39b73ee596` | PASS — populated non-dummy bundle, 1 translatable row; full type tree preserved. `m_Name` was `lipsync_gacha_1001`; `disabled` was absent and `is_enable` was an integer. This single sample does not establish all variants. |

The fourth check reconstructed the multi-segment ADV fixture on a disposable copy with separate temporary audit, backup and state directories. The fixture used PRINT at 345, SE at 346, PRINT at 347, TOUCH at 348 and PRINT at 349. Integrity reported one glued box. Revert reported `fixed_glued_boundaries=1` and `fixed_glued_boxes=1`; the backup hash matched the pre-revert copy. Reopen preserved the separated text and control commands. A second integrity scan returned OK with zero issues. A second revert reported no eligible changes and left file hash and modification time unchanged. Reverted disposable SHA-256 was `d69c9c0361907304b9c8125006970045f3b7157ef440522bc7867370303315c6`. The ADV original retained the hash above. Temporary copies and state were removed.

## Runbook dispositions

The following table is reproduced from the runbook. The LipSync observation above is limited to the tested sample.

| Status | IDs | Disposition | Release Impact |
|---|---|---|---|
| **P1 HOLD (`D2`)** | `S03-B03`, `S03-B06` | Side-drawer Pin button held pending Lead UX decision (narrow-collapse pin vs removal). | **Blocks release merge** unless Lead explicitly accepts residual risk for `v1.6.10` (or approves a focused pre-merge closure). Does NOT block running `G0`–`G3` verification now. |
| **Policy HOLD** | `S06-OP07`, `S11-B09`, `S11-B12`, `S08-B15`, `S08-B16` | XU003 stays armed-only; non-Windows DPAPI fallback stays Ubuntu-CI-compatible; `atlas_worker.py` stays untouched pending licensed Windows ABI check; LipSync `disabled`/case expansion pending real-bundle inspection in `G3`. | Non-blocking with explicit residual-risk record (`G3` step 3 gathers real LipSync evidence for `S08-B15/B16`). |
| **Quarantine / Design** | `S08-B02`, `S12-B01` (`ADJ-01`), `S08-B03` (`ADJ-02`), `S01-B04` (`ADJ-03`/`D3`), `S15-B08` (`ADJ-06`), `S03-B07` (`ADJ-08`), `S02-B21/B22` | Disproven false positives or intentional UX/compat guards preserved by design. | Closed. |
| **Hypotheses** | `S13-H1..H4` | Separate unread Seg 13 hypotheses (`story_reset.py` new dir child, `checked()`, push/fetch drift, non-destructive partial collect). | Record observed evidence separately if exercised; never conflate with the 214 ledger rows. |

## Delivery and residuals

No W0f documentation changes, Commit A, Commit B, source push or PR were made. Source remains clean at the pinned SHA. The incomplete G1/G2 checks must be resolved before the requested green-gate delivery. D2 remains a release-merge hold.
