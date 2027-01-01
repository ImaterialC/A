# Marathon Track 6 implementation handoff

Source worktree `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`. Clean Track 5 base. Local checkpoint only. [Rev 2](../Plans/2027-01-01-track6-gui-lifecycle-ui-plan.md) at `6b254a29` and [coordination map](../Plans/2027-01-01-v1-1-7-marathon-coordination.md). The map's status column predates the last three commits. Git history supplies the sequence below.

| Track | Local checkpoint | Scope |
|---|---|---|
| 1/6 | `07978947095c9a6552699a2997354c10f7727da6` | CI, release, launchers |
| 2/6 | `635000ac4474a279f794781db8c63468a71a0223` | CDB and master DB |
| 3/6 | `00e1ef520c49c9887de7f84af786234ae28fda24` | Pipeline, Delta and media |
| 4/6 | `1f1174f8cbc8e56ed2a84a65910e8a0c3b0d1761` | DB browser, JSONL and parser bounds |
| 5/6 | `c955e50b2b5f80711d64c11f4299dd09c47284ce` | Search, presets and CLI |
| 6/6 | `45a73c318e35039d9025123dd800d944eb9ab6c2` | GUI lifecycle and UI hygiene |

## Track 6 changes

- `assets/icon.py`
- `assets/splash.py`
- `src/gui.py`
- `src/ui/__init__.py`
- `src/ui/bundle_renamer_dialog.py`
- `src/ui/completion_dialog.py`
- `src/ui/delta_review_dialog.py`
- `src/ui/download_right_panel.py`
- `src/ui/explorer_tab.py`
- `src/ui/glossary_aliases_panel.py`
- `src/ui/metadata_dialogs.py`
- `src/ui/metadata_tab.py`
- `src/ui/palette.py`
- `src/ui/progress_telemetry.py`
- `src/ui/quick_guide_dialog.py`
- `src/ui/scroll_helper.py`
- `src/ui/spine_tab.py`

- Worker events carry a run token. Terminal dispatch retires it before callbacks. Direct callers retain raw payloads. Activity and logs have independent bounds and drop counts. Control delivery includes probe completion. Busy re-entry preserves saved states. Both close paths isolate disposal failures and retain automatic exit after the 15-second drain.
- Fixed Quick Download line breaks, coalesced probe retries, reset pending completion on new runs, cached output resolution and debounced inventory filtering. Kept both Track 4 exact-column forwards. Track 5 accepts keyword-only `reserved_names` after `preset_id`. GUI saves reserve built-ins and preserve mixed CDN unions.
- Added indexed Delta search, immediate through 1,000 targets and 140 ms above by default, with a configurable delay and screen bounds. Explorer keeps breadcrumb tails. Metadata clears only missing-DB placeholders and checks dialog lifetime. Renamer invalidates idle previews on outside work.
- Added DPI-aware completion wrapping, binary size switching, progress clamping, splash enumeration fallback and atomic icon cache repair with link/reparse checks. Removed redundant icon application.

## Rev 2 decisions

1. Skip every Toplevel subtree. Preserve independent Close, Escape and inspection controls. Manifest and metadata actions go through guarded launches, Delta has a confirmation guard, and the renamer owns its running state. Keep the shared single-worker gate.
2. Preserve UI exports and cache resolved names in module globals. The historical completion patches target the concrete submodule. Compatibility was reviewed statically only. Shared frame and size helpers live in palette. Annotation-only handoff imports are deferred.
3. Keep the Quick Guide's three wheel bindings and local cleanup to preserve routing and canvas fallback. Shared scroll cleanup tolerates missing fake APIs and prior Atlas deletion.
4. Limit layout to a fitting prefix and reserve space for a menu in each chip group. Hidden buttons remain invokable. The prior variant pool cap still applies.
5. A widget/tooltip cycle is collectible after Tk teardown. Registry values must not retain their weak keys. Store text directly and resolve widget-owned providers by weak reference.
6. Keep plain Download's warning and fresh resolution after preview invalidation so intentional preview skipping remains possible. Reviewed actions retain version checks.

## Verification on Track 6

- PASS — Python 3.12 py_compile on all changed Python files, GUI and three requested asset imports, module-level direct G-09 scan, git diff --check and zero raw Japanese characters on added lines. Optional function-local image and tray imports remain deferred.
- **FAIL — transitive G-09.** The requested fresh Python 3.12 Download assertion returned `AssertionError: ['src.config']`. Atlas yielded the same result. A separate fresh `import src` alone already loaded `src.config`. The parent `src/__init__.py` eagerly imports config, dataminer and parser_lab before the UI initializer runs. That file is outside the 17-file allowlist. No module cache manipulation was used. A scope extension for lazy parent exports preserving the version and public API is needed before rerunning these checks. The closing marker denotes the six coding checkpoints only.
- Unit suites, live Tk, packaging, lint and exact-head CI remain UNVERIFIED. No source push, PR, merge, version bump, test changes or source documentation edits.

## Remaining verification for Final Consolidated Chores

- [ ] Reconcile the coordination map's selected headless suites from `399f91a9a124543bb528dc2e0d2d1fba88ea8479`. Keep the excluded widget mock and AST suites out. Follow each earlier track's report for outstanding gates.
- [ ] Verify CI selection and release safeguards, CDB single-copy/lock and read-only DB behavior, pipeline cancellation/retry and Delta transactions, DB/JSONL identity and parser bounds, preset preservation, search and CLI contracts. Run risk-tier validation including Tier 2 on the consolidated revision.
- [ ] Exercise bursts above 80 events, log saturation, stale terminals and callback-started jobs, raw and partial app instances, repeated busy transitions, independent dialogs, cleanup faults, forced close and automatic timeout. Check probe contention, pinning, deferred adoption and preview invalidation.
- [ ] Inspect real Tk filter timing, Delta at 1,000/1,001 targets, narrow and high-DPI screens, overflow actions, metadata recovery, renamer state, repeated tooltip and wheel teardown, completion sizes and frozen asset fallbacks.
- [ ] Verify fresh imports and public exports, lint, packaging and documentation. Reconcile version with live main before promotion. Verify exact PR and post-merge CI when delivery is authorized.

[HANDOFF: ALL 6 TRACKS COMPLETE — READY FOR FINAL CONSOLIDATED TESTING & CHORES]
