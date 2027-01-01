# Marathon Track 4 of 6 | S02 and S04

Local checkpoint `1f1174f8cbc8e56ed2a84a65910e8a0c3b0d1761` on `fix/v1-1-7-audit-remediation-marathon` directly follows `00e1ef520c49c9887de7f84af786234ae28fda24` in `D:/Kyouka-audit-marathon`. Rev 3 and coordination map matched `d58dee3d`. Clean at start and after commit. No source push, PR, merge, version change, source docs or test changes.

## Changes under src/

- `translation_export.py`, `master_db_translation.py` and `db_browser.py` share stdlib destination validation and no-clobber promotion. Windows uses rename. POSIX uses link or exclusive creation and fsynced copy. Exclusive creation prevents replacement but readers may see an incomplete copy. Both CSV writers fsync.
- Unit JSONL separates display values from typed keys, orders PK-less rows by accessible rowid even with an ordinary id column, and disambiguates nullable PKs with rowid where available. BLOB identity uses length and full SHA-256 instead of 16 hex digits. This is collision resistant, not mathematically injective. All three rowid aliases shadowed leaves the legacy fallback. Story status matches Character Map.
- `db_browser.py`, `ui/db_browser_tab.py` and `gui.py` cover trusted schema, time and tick limits, skill/action variants, default ordering, exact Follow Value, full-column CSV and Quick Find cleanup. GUI dispatch gained only two keyword forwards.
- `asset_bundle.py`, `parser_lab.py` and `unity_text_export.py` gate declared TextAsset sizes before reads. Inspection raises, the other readers report partial. ParserLab adds G-07. Discovery uses bounded scandir and tracks stages through verification failures.
- `story_deserializer.py` and `files/bundle_file.py` bound commands and arguments, reject negative lengths, classify by payload during extraction and verify raw collisions.
- `bundle_content_index.py`, `asset_inventory.py`, `derivative_layout.py` and `typetree_provider.py` enforce supplied SHA-256 under v6, optional local-only path matching, locked claims with delimiter boundaries and fingerprinted generator reuse. Partial inventory scans stay stale. Path matching does not change uniqueness or allow duplicate stored identities.

## Rev 3 section 2 decisions

1. Keep SQL Console string results. Only plain finite negative decimal strings bypass formula escaping there. Table CSV preserves finite numeric cells and sanitizes strings.
2. Keep nonblank values untrimmed. Reference counts, paging and export share bound comparisons, including dual integer/text binding for untyped columns. Editing the preview clears exact mode.
3. Name-based preclaims and extraction already agree on .json for storydata_* JSON. Payload sniffing selects the writer. No extension change.
4. Both dataminer batch stores already pass persist=False. Preview saves after its loop, pipeline saves periodically and at shutdown. No blanket finally guarantee or caller change.
5. A-11 digest verification remains at provider load. Held providers can reuse their fingerprinted generator snapshot across a same-stamp rewrite. Reload for fresh bytes. Cache misses verify bytes before generation. The adapter reports the effective Unity version.
6. Leave CommandId._missing_ unchanged. Its locked value cache is bounded by 16-bit IDs and does not grow the name map. Dynamic UNKNOWN_300 name lookup stays unsupported.

## Verification

Passed on the committed tree before commit: `py -3.12 -m py_compile` over 14 files, AST import checks (zero internal imports in translation_export, G-09 UI limited to stdlib plus .palette and .tooltips with no sqlite3), zero added raw Japanese lines and `git diff --check`. Parent CI had a failure. Local checkpoint CI and runtime behavior remain unverified.

## Remaining Verification for Final Chores

- [ ] Restore selected headless suites from 399f91a9 and add lean regressions. Exercise Windows and POSIX races, redirects, fsync and copy failures, formula prefixes, typed keys, NULLs, shadowed aliases, BLOB isolation and story status.
- [ ] Verify SQL restrictions, cancellation and timeouts, duplicate variants, pagination and untyped references. Run native Tk Follow Value, manual edits, CSV completeness and Quick Find teardown.
- [ ] Check real UnityPy inputs, G-07, missing/mock/oversized declarations and aggregate limits, strict Story bounds, JSON routing, double raw collisions, scan caps and failed-stage cleanup.
- [ ] Verify v6 digest mismatches, local paths, partial scans, concurrent claim ownership, A-11 same-stamp reload and held-provider behavior, effective versions and CP932.
- [ ] Complete marathon Ruff, compileall, Tier 2, documentation and version reconciliation. Resolve CI failures and verify exact-head Windows, Ubuntu and windows-exe gates before release.

[HANDOFF: READY FOR TRACK 5 (S06+S07) — TESTS DEFERRED]
