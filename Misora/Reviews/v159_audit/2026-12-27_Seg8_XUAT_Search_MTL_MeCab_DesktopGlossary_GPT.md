# Segment 8 — XUAT, Search, MTL, MeCab & Desktop Glossary Audit

- Repository: ImaterialC/Misora-Editor
- Audited revision: v1.5.9, main@24380f09d8db820cfea581655af3e73e7e49800a
- Audit date: 2026-12-28 (Asia/Jakarta)
- Scope: the 22 backend modules enumerated in the Segment 8 request
- Method: pinned-source review, headless pytest, and focused sandbox reproductions

## Executive verdict

Four actionable findings were established:

| ID | Lens | Severity | Status | Area |
|---|---|---:|---|---|
| SEG8-01 | BUG / DATA CORRUPTION / CRASH | P1 | PROVEN-IN-SANDBOX | XUAT cleanup can write through a swapped symlink parent outside the indexed root |
| SEG8-02 | BUG / DATA CORRUPTION / CRASH | P2 | PROVEN-IN-SANDBOX | Search span normalizer does not normalize all Unicode combining marks consistently |
| SEG8-03 | BUG / DATA CORRUPTION / CRASH | P2 | PROVEN-IN-SANDBOX | Non-Windows secure serialization persists DeepL and LLM keys in plaintext |
| SEG8-04 | OPERATIONAL / UX BLOCKER | BLOCK | PROVEN-IN-SANDBOX | A blocked in-process Python MeCab call can block application shutdown |

No P0 finding was established. No high-confidence OVERENG finding was established. The findings below are limited to the requested backend scope; the application call sites are cited only where needed to establish persistence or lifecycle consequences.

## Findings

### SEG8-01 — Cleanup trusts a stale lexical path after discovery

**P1 — BUG / DATA CORRUPTION / CRASH**  
**Status: PROVEN-IN-SANDBOX**

**Locations**
- core/xuat_cleanup.py:945-968 — preflight fingerprint check and source read
- core/xuat_cleanup.py:1033-1097 — per-file pre-commit checks and replacement
- core/xuat_cleanup.py:704-738 — same-directory temporary write and os.replace
- Contrast: core/xuat_index.py:482-527 — index-time reparse checks and opened-file identity verification
- Contrast: core/xuat_cleanup.py:1160-1175 — delete-empty path explicitly calls assert_no_reparse_in_path

**Trigger**

1. Create a normal XUAT file under BepInEx/Translation/en/Text/zone and build an index. The file is indexed as an ordinary regular file and its SHA-256 fingerprint is captured.
2. After indexing, rename the real zone directory and replace the original zone path with a directory symlink/junction pointing outside the XUAT root. Put a same-content victim file at the symlink target so the captured fingerprint still matches.
3. Execute cleanup with the candidate and fingerprint produced before the path swap.

The sandbox reproduction returned success, listed the lexical XUAT path as modified, and changed the victim file in the external directory. This is a post-discovery parent substitution: the index's reparse protections do not protect the later cleanup write.

The cleanup path verifies bytes but does not revalidate that the source path still has ordinary directory ancestors, resolves to the indexed file, and remains under one of the supplied XUAT roots. The same module's delete_empty_xuat_files path does perform a reparse check, so the protection is inconsistent across destructive operations.

**Minimal fix**

Before the initial read and again immediately before replacement, reject reparse/symlink ancestors and prove that the resolved source remains within one of the supplied XUAT roots. Compare the opened file identity with the path identity. For race-resistant replacement, anchor the operation to a verified directory handle / directory-relative operation (and use the Windows equivalent where applicable); a lexical path check alone still leaves a check-to-replace race.

### SEG8-02 — Unicode combining-mark normalization diverges between query and target

**P2 — BUG / DATA CORRUPTION / CRASH**  
**Status: PROVEN-IN-SANDBOX**

**Locations**
- core/search_engine.py:37-40 — _TOKEN_RE combining-mark whitelist
- core/search_engine.py:612-629 — target normalization performed token by token
- core/search_engine.py:732-752 — query uses norm_search while target uses _norm_search_with_spans

**Trigger**

The target tokenizer only attaches marks from U+0300–U+036F, U+3099/U+309A, and U+FF9E/U+FF9F to the preceding character. A base character followed by another Unicode combining mark is split into separate tokens. NFKC is then applied separately to each token, preventing compositions that the query-side whole-string normalizer performs.

Reproduced examples:
- query U+0622 ARABIC LETTER ALEF WITH MADDA ABOVE; target U+0627 ARABIC LETTER ALEF + U+0653 COMBINING MADDA ABOVE
- the corresponding U+0623 / U+0654 and U+0625 / U+0655 pairs

For each pair, core.story_ast.norm_search() produced equal normalized strings, while ProjectSearchEngine._norm_search_with_spans() produced different target text and the matcher returned no match in the composed-query/decomposed-target direction.

This is a false negative in whitespace-insensitive search. Regex mode is a separate raw-regex path and is not implicated by this reproduction.

**Minimal fix**

Replace the fixed combining-mark whitelist with Unicode-aware cluster grouping (at minimum, attach characters whose Unicode general category begins with M to the preceding base, with explicit handling for leading marks). Normalize each complete cluster and preserve the original source span for every output code point. Add a property test asserting parity with norm_search() for representative Unicode combining sequences.

### SEG8-03 — secure=True stores two API-key fields as plaintext off Windows

**P2 — BUG / DATA CORRUPTION / CRASH (security-at-rest gap)**  
**Status: PROVEN-IN-SANDBOX**

**Locations**
- core/security.py:33-44 — protect_secret explicitly returns plaintext when DPAPI is unavailable
- core/mtl_engine.py:225-237 — MTLConfig.to_dict(secure=True)
- misora.py:2198-2203 — persisted MTL configuration is serialized with secure=True (call-site context)

**Trigger**

On the Linux sandbox:
- protect_secret("sk-test-secret-12345") returned the input unchanged.
- MTLConfig(...).to_dict(secure=True) retained the supplied DeepL API key and LLM API key verbatim.
- In the same result, custom_offline_http_token was intentionally blanked unless it was already a DPAPI blob.

Consequently, secure=True does not mean encrypted-at-rest for the DeepL and LLM key fields on non-Windows platforms, even though the persistence call-site comment describes the stored MTL secrets as DPAPI-encrypted. This behavior is explicitly documented in protect_secret as a plaintext fallback, so the finding is the security-policy and UX mismatch rather than an accidental failure of DPAPI itself.

**Minimal fix**

Use an OS credential store on supported non-Windows platforms, or refuse persistent secure serialization of unprotected keys and require an explicit plaintext opt-in. The settings UI and persistence comments should state the actual platform behavior. Keep the custom HTTP token's existing fail-closed non-Windows behavior.

### SEG8-04 — Python MeCab shutdown waits indefinitely for an in-flight native call

**BLOCK — OPERATIONAL / UX BLOCKER**  
**Status: PROVEN-IN-SANDBOX (blocking tagger test double)**

**Locations**
- core/mecab/python_backend.py:85-119 — the backend lock remains held while invoking tagger(line) / tagger.parse(line)
- core/mecab/python_backend.py:121-125 — shutdown needs that same lock
- core/mecab/runtime.py:339-343 — cancellation is checked before entering tokenize_line, not during the native call
- core/mecab/runtime.py:594-624 — runtime shutdown calls python_backend.shutdown synchronously before its worker-thread join

**Trigger**

I substituted a blocking tagger whose parse() method waits on an event. While tokenize_line held PythonMecabBackend._lock inside parse(), a concurrent shutdown() call remained blocked waiting for the same lock. It returned only after the test released parse().

The runtime's shutdown sequence invokes this blocking shutdown method before reaching its bounded worker-thread join. Thus, if the in-process fugashi/MeCab native call wedges, cancellation cannot interrupt it and application teardown can hang on the caller thread. The supervised mecab.exe route is separately killable; this finding concerns the optional in-process Python backend.

**Minimal fix**

For a deterministic shutdown contract, run the Python/native backend in a supervised child process and terminate it on cancellation or shutdown. A lock/event refactor can prevent the shutdown caller from waiting on the same lock, but cannot safely stop a wedged native call; do not describe that as full cancellation.

## Mandatory experiment results

### 1. XUAT index, sync and cleanup

| Experiment | Result |
|---|---|
| Mixed CRLF + LF + CR input | Splitter retained each physical line ending; mixed-EOL policy selected preservation rather than coercing to one newline |
| UTF-8 BOM, UTF-16 LE BOM, UTF-16 BE BOM | All three decoded with BOM metadata preserved |
| One corrupt file among valid files | ScanHealth.PARTIAL; valid file remained indexed, corrupt file was decode-skipped and non-blocking |
| Injected read/sharing error | ScanHealth.ERROR; blocking skip recorded and complete became false |
| PARTIAL completeness semantics | XuatIndex.complete remains true for PARTIAL; CacheSnapshot/MTL may use the valid subset. UI summary reports the corrupt-skip count. This appears to be the intended non-fatal partial-cache policy and is not counted as a defect here |
| Disguised cleanup archive header in an active .txt file | Scanner classified it as excluded and did not index its contents |
| Symlink file present during indexing | Excluded by index path validation |
| Parent directory swapped to symlink after indexing | Cleanup followed the new parent and modified an external victim; SEG8-01 |
| escape_xuat_value / unescape_xuat_value backslash parity | Existing parity cases passed; literal backslash-n content remains distinct from a real newline |
| Injected failure after the second file replacement | The second file was rolled back to original bytes; the earlier file remained committed. This is consistent with the implementation's per-file transaction model, not a whole-batch atomic transaction |

### 2. Security, network and process boundaries

| Experiment | Result |
|---|---|
| HTTPS to HTTP redirect | Rejected by _SafeRedirectHandler |
| Cross-origin redirect | Authorization, Proxy-Authorization and Cookie headers stripped; unrelated header preserved |
| Offline HTTP loopback URLs | 127.0.0.1 and [::1] accepted |
| Noncanonical IPv4 forms | Decimal integer, short dotted, and hex forms rejected |
| Offline URL userinfo / whitespace / zone ID | Rejected by validate_offline_loopback_url |
| IPv6-mapped loopback | Accepted by Python's ipaddress loopback check; no non-loopback route was demonstrated |
| TagMasker marker collision | Existing literal __M_0__ survived mask/unmask unchanged; generated marker IDs did not collide |
| DPAPI on non-Windows | Plaintext return reproduced; SEG8-03 |
| ATLAS / mecab.exe cancellation and shutdown | Static review only on this Linux host. Both process launchers configure KILL_ON_JOB_CLOSE and attach the child to the Job Object before resuming it; both use generation/shutdown fences and terminate detached workers. No orphan-process defect was established from source |
| Python MeCab shutdown | Blocking native-call lock contention reproduced with a controlled tagger; SEG8-04 |

The strict offline transport's URL checks are in core/mtl_plugins/http_transport.py:93-172 and reject hostnames, userinfo, whitespace/control characters, backslashes, fragments, zone IDs, unsupported schemes, invalid ports and non-loopback literals. The MTL redirect guard is in core/mtl_engine.py:62-91. I did not reproduce an off-loopback credential leak in the tested paths.

### 3. Search and Desktop Glossary

| Experiment | Result |
|---|---|
| Search story → subtitle → lipsync fallback | Source order is present at core/search_engine.py:929-960. Runtime execution against the four staged Unity bundles was blocked before parsing because UnityPy is not installed in the sandbox. No claim of successful bundle parsing is made |
| Bundle samples present in workspace | storydata_5012006.unity3d, storydata_movie_501200601.unity3d, lipsyncothers_lipsync_gacha_1810.unity3d, lipsyncothers_lipsync_love_1810.unity3d |
| Unicode combining marks | Arabic combining sequences reproduced the false-negative search result; SEG8-02 |
| Real Glossary v4 directory | Manifest schema_version 4; load_directory and GlossaryConfig.validate succeeded. Snapshot digest: fb576e748c908886b454631bc9d5d211daeac92b2b50da2e1043d7ef1a5463f9 |
| Nonce-bound CSIF session | Matching 32-character nonce and exact sparse header accepted; wrong nonce rejected |
| Consumed/replayed target | Store.consume_targets removes exhausted sessions; host call site checks that the session store still contains the exact current Generation before verification (misora.py:16589-16614) |
| XU003 source / staged checks | [[G_F_1001]] detected by the glossary leak scanner; export rejected an XU003 source; staging rescans its completed private document at core/glossary_v4/desktop_story.py:147-149 |
| Armed save guard integration | Source-observed at misora.py:16202-16248 and save call sites. Full Tk save-guard interaction was not run because this environment has no display |

## Test and environment record

- All 22 scoped Python modules were fetched at the pinned GitHub commit and their Git blob SHA-1 values matched the supplied repository ZIP.
- Headless focused suite: 75 passed, 2 skipped, 42 subtests passed in 7.10 seconds:
  - tests/test_stab_w1_06_xuat_mixed_eol_safety.py
  - tests/test_stab_w1_07_xuat_norm_escape_index.py
  - tests/test_s9a_search_unicode.py
  - tests/test_mecab_ruby_headless_contract.py
  - tests/test_glossary_v4_core.py
- Broader UI-facing suite attempt: 21 passed, 3 skipped; 16 failed and 16 errored during Tk setup because the sandbox could not connect to display :0. These setup failures are environmental and are not treated as product defects.
- UnityPy was unavailable; the staged Unity3D samples could not be parsed at runtime.
- Windows Job Object behavior was inspected in source but could not be executed on this Linux sandbox.
- The blocking MeCab experiment used a deterministic test double to prove the backend lock/shutdown interaction; it did not simulate an actual native-library deadlock.

## Additional source review — no extra finding established

The following scoped modules were reviewed beyond the four findings. No additional high-confidence defect was established during this segment:

- core/xunity_sync.py
- core/mtl_engine.py (apart from the serialization finding)
- core/ai_prompt_presets.py
- core/mtl_plugins/__init__.py
- core/mtl_plugins/atlas_plugin.py
- core/mtl_plugins/atlas_supervisor.py
- core/mtl_plugins/atlas_worker.py
- core/mtl_plugins/custom_http_plugin.py
- core/mtl_plugins/http_transport.py
- core/mtl_plugins/sugoi_plugin.py
- core/mecab/__init__.py
- core/mecab/config.py
- core/mecab/formatter.py
- core/mecab/runtime.py (apart from SEG8-04)
- core/mecab/supervisor.py
- core/glossary_v4/desktop.py
- core/glossary_v4/desktop_story.py

The regex validator rejects multiple common catastrophic-backtracking constructs; MTL's offline adapters re-check saved consent immediately before I/O; ATLAS and mecab.exe process routes use Windows Job Objects and generation fencing; the Glossary session store binds a nonce to a document lifetime and remaining target UIDs. These source observations do not replace the Windows or UnityPy runtime tests listed above.

## Recommended remediation order

1. Fix SEG8-01 before enabling destructive cleanup on paths that may be modified concurrently.
2. Resolve SEG8-03's non-Windows credential-storage policy and user-facing claims.
3. Fix SEG8-02 to make query and span normalization equivalent for Unicode combining marks.
4. Decide whether the Python MeCab backend must meet the same deterministic shutdown contract as the supervised executable backend; if yes, isolate it in a killable process.
