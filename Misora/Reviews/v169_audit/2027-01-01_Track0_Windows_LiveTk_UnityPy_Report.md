# v1.6.9 Track 0 Windows Live Tk / UnityPy Verification

Date: 2027-01-01 (UTC)
Requested source: `main@6ec7f0ab5e1ea1d9d7e9cc518c96e659440fe4e6`, `v1.6.9`
Observed source: `main@6ec7f0ab5e1ea1d9d7e9cc518c96e659440fe4e6`, `v1.6.9`
Environment: Windows, Python 3.12, Tk 8.6.15 (`win32`), UnityPy installed.

Scope: read-only verification of production inputs. In `D:\Misora-Editor`, only the three requested hygiene paths were changed: `.gitignore`, the tracked removal of `misora_artificial_boxes.json` (local file retained), and regenerated `docs/architecture/MISORA_SYMBOL_INDEX.md`. `AGENTS.md` remained modified and unstaged exactly as supplied by the user. No production `.py` source was changed. The source commit was not published because the entire required Live Tk and UnityPy matrix did not pass; this is a verification coverage stop, not a confirmed production bug.

## (1) BUG

- **Confirmed production bugs: 0.** No failure from the executed headless tests or 34 Tk assertions established a production-logic defect.
- No source push was made. The requested publish condition requires all checks in steps 2–5 to pass. The broad Tk matrix, UnityPy integrity check and `revert_autowrap` check were not completed, so that condition is false.
- **Headless Tier 1 — PASS:** `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1`; 173 passed, 0 skipped, 0 failed, 0 errors; exit 0.
- **Headless Tier 2 — PASS:** same environment, `-m tests.run_tier --tier 2`; 617 passed, 6 skipped, 0 failed, 0 errors (623 total); exit 0.
- **Architecture guard — PASS:** `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -m tests.test_architecture_guard`; 4 passed, 0 skipped, 0 failed, 0 errors; exit 0.
- **Release tests — PASS:** `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_release`; 3 passed, 0 skipped, 0 failed, 0 errors; exit 0.
- **Symbol index — PASS:** generator ran with `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B tools/generate_symbol_index.py`, then `--check`; output `WROTE: docs/architecture/MISORA_SYMBOL_INDEX.md` and `CHECK PASS`.
- **Bytecode hygiene — PASS at final postcheck:** 0 filesystem `.pyc` files and 0 `__pycache__` directories under the repository, excluding `.git` and virtualenv directories. A post-test cleanup removed bytecode created by exploratory Python commands.
- **Live Tk — PARTIAL, 34/34 executed assertions passed; broader matrix UNVERIFIED.** Real `MisoraApp(show_splash=False, restore_session=False, allow_first_run_wizard=False)` started on Win32 Tk 8.6.15 with temp config/log paths. Assertions covered runtime platform, Ctrl+F and Ctrl+Shift+F under NumLock (`0x8`), ScrollLock (`0x20`), CapsLock (`0x2`), combined lock bits, Ctrl+H/O, Ctrl+Alt+C/X/V/A with Windows Alt (`0x20000`), native Ctrl+C/X/A/V, Ctrl+B/I/U routing, Entry Ctrl+A isolation, auxiliary Text Ctrl+B isolation and Ctrl+F global routing, and `exportselection=False` on seven instantiated widgets (`txt_dialogue`, `txt_raw`, `txt_quick_edit`, `txt_results`, `txt_opened_files`, `txt_mtl_all_list`, `txt_glossary`). Failures: 0. Unverified requested cases include live auxiliary MTL/debug/source views, RubyCanvas, modal grabs, selection edge/scroll behavior, tag stacking, click-list drag, All Script/Dual View, replacement highlighting, focus recovery, toolbar targeting, Preview Split/Legacy, and AST/dirty/Undo commit behavior. Temporary probe script and temp app files were removed.
- **UnityPy — PARTIAL.** Original bundles were not written. Exact files loaded from temp copies:
  - ADV: `D:\CDN\shortcut\Storydata\storydata_0000012.unity3d`. Real `core.bundle_io` load, no-op save to the temp copy, and reload succeeded; reloaded document had 3 boxes, output size 2,831 bytes, SHA-256 `abdf53a1823a51606e9e996e50fe14f28e5060b4163cbe28e9e8400f10c798ab`.
  - Movie Subtitle: `D:\CDN\a\storydata\assetbundle\storydata_movie_180100301.unity3d`. `core.subtitle_io` load, no-op save to temp copy, and reload completed, but the probe's final count assertion raised `AttributeError: 'SubtitleDocument' object has no attribute 'boxes'`. This was a probe assumption error; it does not establish a production bug. Re-run with the document's actual model fields is needed for a complete assertion.
  - LipSync: scan of `D:\CDN\a\lipsyncothers\assetbundle\lipsyncothers_*.unity3d` returned 2,526 candidates, classified as `dummy_category`; first tested file was `D:\CDN\a\lipsyncothers\assetbundle\lipsyncothers_lipsync_album_1058.unity3d`. Loader correctly raised `DummyLipSyncBundleError` for dummy data. No non-dummy LipSync fixture was verified.
  - `D:\A\Misora\sample\7023000.unity3d` was present but not used in the final class-specific probe. Configured roots checked included `D:\CDN\shortcut\Storydata`, `D:\CDN\a\storydata\assetbundle`, and `D:\CDN\a\lipsyncothers\assetbundle`.
  - `core.bundle_integrity.check_integrity` and `revert_autowrap` did not run to completion. The temp Audit setup failed its path-separation precondition; no source bundle was affected. UnityPy emitted fallback-version warnings (`6000.0.58f2`) during bundle reads.

## (2) OVERENGINEERED / UNPRACTICAL (OVERENG)

- No confirmed overengineering finding from the executed checks.

## (3) OPINI / KRITIK / SARAN (OPINION)

- Coverage is insufficient for a clean-baseline sign-off. Complete the unverified Tk cases, use an actual non-dummy LipSync bundle, and rerun the integrity and autowrap probes with an Audit configuration whose backup/state directories are separate from the temp installation root.
- The Movie Subtitle loader and no-op save/reload completed; the probe's `.boxes` assumption prevented a post-load model comparison. Use fields exposed by `SubtitleDocument` on the next pass.

## Raw commands and state

- `git fetch origin && git checkout main && git pull --ff-only origin main`: succeeded; observed HEAD `6ec7f0ab5e1ea1d9d7e9cc518c96e659440fe4e6`.
- `git status --short --branch` final source state: `## main...origin/main`, `.gitignore` modified, `AGENTS.md` modified, symbol index modified, `misora_artificial_boxes.json` staged for deletion. Local runtime JSON exists. Source branch has **no new commit and no push**.
- `git diff -- AGENTS.md` matched the user-supplied diff; it was never staged.
- `git ls-files '*.pyc'`: 0 tracked. Final filesystem count: 0 `.pyc`, 0 `__pycache__` dirs.
- `.gitignore` contains `misora_artificial_boxes.json`; symbol generator and check passed.
- Test totals (non-additive because Tier 2 includes Tier 1): Tier 1 173 passed; Tier 2 617 passed + 6 skipped; architecture 4 passed; release 3 passed. Every suite had 0 failures and 0 errors.
- Live Tk: 34 executed, 34 passed, 0 failed; requested broader matrix not run.
- UnityPy: ADV round-trip 1 passed; Movie Subtitle load/save/reload completed but assertion errored in probe; LipSync selected file was dummy; integrity 0 completed; autowrap 0 completed; original bundle writes 0.
- Production source edits: 0. User `AGENTS.md` diff preserved and unstaged.
