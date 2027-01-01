# Wave 2 · Search, XUAT, glossary and translation services

[Marathon rules](2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) · [Previous wave](2027-01-01_Wave1_Core_AST_Bundle_CAT_ADV_Plan.md) · [Next wave](2027-01-01_Wave3_AutoStory_CLI_Web_Dashboard_Plan.md) · [Ledger](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md)

2027-01-01 · Rev 5 · Misora v1.6.9 at `8ced16c5a67a` · Enter on the accepted Wave 1 checkpoint. Apply the roadmap's scope and stop rules. Cases below belong to the single final gate. This plan grants no execution authority.

## Sequence and boundaries

Carry W1's encoding, fingerprint and conditional publication rules into text operations. Keep service behavior UI-independent. Paths below are relative to `core/`. Handle the three P1 items first. W3 consumes adapter compatibility and W5 consumes cache, cancellation and error semantics.

| Package | Ledger IDs | Owner and acceptance at the final gate |
|---|---|---|
| W2a · Search | S10-B01, S10-B07, S10-B08 | `search_engine.py`. In `validate_safe_regex_pattern`, reject adjacent overlapping unbounded pairs with a failing suffix, including `a*a*Z` and `.*.*Z`. Keep `re.error` and existing protections. Explain the actual rejection. Check disjoint and small bounded examples independently before relaxing anything. Exercise normalization across decomposed Hangul, combining marks and tag boundaries. A hit maps to the exact original span and replacement preserves adjacent tags. |
| W2b · File sync | S10-B02, S10-B06 | `xunity_sync.py`. Use the failure model below. Preserve MAP-063 and XUnity C# key/value escaping. Compare literal backslash-n, real LF, odd backslash runs, equals and mixed EOL with known wire cases. Record non-bijective forms explicitly. A nicer Python round-trip alone cannot justify changing the wire format. |
| W2b · Input identity | S10-B03, S10-B09 | `xuat_index.py`, `text_encoding.py`. Check roots and ancestors before canonical deduplication. A rejected symlink listed first cannot suppress a valid root. Process BOM-bearing formats before NUL checks. Refuse ambiguous BOM-less NUL data as text without positive evidence. Name only encodings attempted. Preserve W1 CP932 and exact byte metadata. |
| W2c · Glossary | S10-B04, S10-B05 | `glossary_v4/masking.py`, `glossary_v4/catalog.py`, and adapter mapping in `glossary_v4/worker.py` if needed. Protect bare HTTP(S) URLs containing glossary surfaces while leaving surrounding prose and terminal punctuation eligible. Bind behavior to the adapter version. Verify frozen v1 and current packets against their original spans. Limit export and load by the same final serialized byte count, including escaping and envelope, at 32 MiB and one byte over. |
| W2d · Request boundary | S11-B01, S11-B04, S11-B08, S11-B09, S11-B10 | `mtl_engine.py`, `mtl_plugins/__init__.py`, `mtl_plugins/atlas_supervisor.py`, `security.py`. Apply the credential and configuration rules below before transport. No live endpoints. |
| W2e · Protected text | S11-B03, S11-B06, S11-B07 | `ngui_tags.py`, `mecab/formatter.py`, `mtl_engine.py`. Share the grammar without a fragile replacement of the old regex string. Preserve empty-reading ruby, orphan closing tag and CR, LF, CRLF exactly. Check all engines for missing, duplicated and foreign markers including spaced variants after restoration. Preserve recorded source literals and prevent generated-marker collisions. Split by selected backend charset, retain the CP932 wrapper and pass through unencodable EUC-JP characters verbatim. |
| W2f · Teardown | S11-B02, S11-B05, S11-B11, S11-B14, S11-B15 | `logger.py`, `mecab/runtime.py`, `mecab/python_backend.py`, `mtl_plugins/custom_cli_plugin.py`, `win32_process.py`. Use the lifecycle failure cases below. |
| W2g · ABI HOLD | S11-B12 | `mtl_plugins/atlas_worker.py` stays untouched until the native contract is established. Unknown units, buffer extent, terminator and ownership block a change. |
| W2g · Setup | S11-B13 | `setup_wizard.py`. Use a supported count interface or agree a catalog accessor first. Surface invalid snapshots, loader errors and path resolution loops without crashing discovery or silently accepting an invalid selection. |

## W2b · A truthful batch result

1. Map token → files and file → tokens before writing. When A touches x and y and B shares x, restoring x changes both outcomes. Prefer a single batch transaction or disjoint connected components with explicit outcome boundaries.
2. Capture exact preimages including absence, identity, BOM and mixed line endings. Validate every target, stage every output and recheck immediately on publication. Record each committed postimage. Never retry by silently adopting a changed baseline.
3. Fail y after x succeeds. Compensate in reverse only if x still matches our postimage. Verify recovered bytes. A racing external edit or failed restoration is a partial failure. Report affected paths, tokens including `io_failed_tokens`, and recovery evidence. Invalidate affected cache entries and suppress success notifications for every impacted token. Require reconciliation before retry. Exercise first-write failure, complete recovery, partial recovery and successful replay. Leave unrelated files intact.

## W2d · Service policy

Reject embedded userinfo and credential-bearing insecure URLs before dispatch, including mixed-case and encoded query names. Cover API key, auth key, token, access token, secret, client secret, auth and password aliases in validation and redaction. Preserve supported credential-free loopback use. An unresolved `dpapi:` value must never reach LLM, DeepL translation, usage checks, logs or fallback transport. Use sentinel credentials with fake requests and assert zero calls on rejection.

Reject non-finite timeouts and delays including overflow at configuration and supervisor boundaries. Distinguish Windows decryption failure from documented non-Windows behavior. HOLD any plaintext persistence policy change pending explicit compatibility and migration approval. No silent downgrade and no destructive config rewrite.

## W2f–g · Shutdown and native evidence

- Stop intake, release writer locks before joining, account exactly once for producer and worker drops, and pair queue completion with every dequeue. A dropped entry makes close unsuccessful. Simulate close racing with a writer error, late producer, repeated close and a dequeued item abandoned at stop.
- Test a blocked native MeCab call holding its lock. Shutdown must respect the existing 1.5 s budget including lock acquisition and cleanup. Preserve the original Custom CLI error if kill or wait also fails. Distinguish WAIT_FAILED, timeout and signaled process. Prevent late callbacks touching disposed owners.
- For ATLAS, establish vendor ABI and validate with licensed Windows fixtures before choosing a read. Reading an unchecked size and then splitting on NUL already touches all requested bytes. Require proven bounds, null/empty/error handling, CP932 decode and release on every return. Without evidence record HOLD and UNVERIFIED.

Use focused cases in `tests/test_s9a_search_unicode.py`, `tests/test_stab_w1_06_xuat_mixed_eol_safety.py`, `tests/test_stab_w1_07_xuat_norm_escape_index.py`, `tests/test_glossary_v4_core.py`, `tests/test_bugfix_w3b_audit_hardening.py`, `tests/test_mecab_ruby_headless_contract.py` and `tests/test_pa05b_headless_contract.py`. Keep regex cases small and deterministic. Static validation provides no general runtime guarantee.
