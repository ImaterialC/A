# MTL-UX-01 verification — blocked

Issue #53 · 2026-12-19 · Windows 11 build 26100 · Python 3.12

## Surgical fix

PASS. Restored `CacheSnapshot._display_failure_path` verbatim from `7cdce410`. The reproduction returned PARTIAL, 284 entries, one warning, and a path with line 2 and byte 4. No AttributeError.

## Live runtime

| Check | Result |
| --- | --- |
| Disposable story and mixed XUAT | PASS. Opened 33 boxes, applied a healthy hit, clicked the amber warning and opened/closed ScanReportDialog. Next-box navigation worked. |
| Options categories and draft | PASS for five visible categories and draft retention across sidebar tabs. |
| Drawer Config jumps | FAIL. With Options open on Log, clicking the exposed drawer's XUAT and Local / Sugoi Config buttons left the modal on Log. The requested jump did not occur. No Python traceback was displayed. |
| Local / Sugoi Save & Test and translation | UNVERIFIED. End-to-end request and HTTP 500 count were not verified. |
| ATLAS V14 | PASS for Auto-Detect and inline validation with Trust unchecked. Pasting a bare folder showed normalization in validation. UNVERIFIED for explicit trust, Save & Test and drawer translation. |
| Theme and dimensions | PASS for light/dark display inspection. UNVERIFIED for native 125% DPI, exact 760×520 and 900×650 sizes, and full clipping/wrapping acceptance. Native window DPI was 96. |

The GUI ran from a disposable working copy with disposable story and XUAT fixtures. Originals were read only. To reproduce the navigation observation, open the drawer, click a card's Config, select Log in Options, then click the exposed drawer Config again. Options remained on Log. Returning to MTL & XUAT Settings retained the unsaved checkbox change.

## Tests and generation

Six stale DEC-28 assertion groups were reconciled. Added focused CR-only offset and Sugoi response formatting tests. Focused runs passed 2 and 12 tests respectively, with zero skips. The latter includes the layout module and two live-Tk tests. Security-focused checks were not run under the runtime's restrictions. The full 36-suite CI sweep and full live-Tk module were not run, so no 36-suite pass total is available.

Commands used for the reproduction and focused runs

```powershell
$env:PYTHONIOENCODING='utf-8'; py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; from core.xuat_index import build_xuat_index, CacheSnapshot, CacheSources; root=Path(r'C:\Users\Cornelia\AppData\Local\Temp\Misora-MTL-UX-01-2f02c56d951f46f692b05c518bf7c001\Translation\en\Text'); idx=build_xuat_index([root]); snap=CacheSnapshot.build(CacheSources(), idx); print('health:',idx.health.value,'entries:',idx.entries_read,'warnings:',len(idx.decode_skipped_files)); print(snap.first_warning_summary())"; exit $LASTEXITCODE
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_pa05a_headless_contract.TestProvenance.test_bom_aware_decode_error_diagnostics_logging_tooltip_and_zero_hit_review tests.test_pa05a_headless_contract.TestProvenance.test_per_engine_manual_override_four_tuple_bypass_and_bulk_fail_closed; exit $LASTEXITCODE
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_pa05a_headless_contract.TestProvenance.test_cr_only_decode_error_offset tests.test_pa05b_headless_contract.TestSugoiResponseFormatting tests.test_v15_s04_layout_drawer_controls tests.test_pa05a_live_tk.TestCacheTk.test_review_shutdown tests.test_pa05a_live_tk.TestCacheTk.test_cache; exit $LASTEXITCODE
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

N-4 generation and check both exited 2 because indexed Python sources are dirty. The index was not regenerated. `git diff --check` passed. Zero tracked or new .pyc files were observed, with 78 pre-existing files retained.

## Delivery

Source branch `fix/mtl-ux-01-policy-sugoi-atlas-ux` remains at `7cdce410341b520f704474ca1722bc1ad1c76e68`. Commit 1 and Commit 2 were not created. No source push, PR or merge. The navigation observation, incomplete runtime and CI gates, and N-4 refusal block delivery. The working tree remains available for review.
