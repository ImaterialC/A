# Blind Adversarial Audit — Segment 10
**Repository:** ImaterialC/Misora-Editor  
**Pinned revision:** main@8ced16c5a67a0bab8b144685a136009941e8a8e9 (v1.6.9)  
**Audit date:** 2027-01-01  
**Scope:** core/xuat_index.py, core/xunity_sync.py, core/xuat_cleanup.py, core/search_engine.py, and all requested core/glossary_v4/*.py modules.

## 1. BUG (P0/P1/P2)

### [P1] S10-01 — Two overlapping unbounded quantifiers bypass the ReDoS guard; a single line is not cancellable

**Evidence — SOURCE-OBSERVED; PROVEN-IN-SANDBOX for CPython re runtime**

- core/search_engine.py:488-532 — validate_safe_regex_pattern(), nested _check_seq().
- core/search_engine.py:858-878 — ProjectSearchEngine._compile_matcher(), regex_matcher().
- core/search_engine.py:1230-1245 — ProjectSearchEngine._search_text_lines().

The validator accumulates adjacent overlapping unbounded repeats in unbounded_run, but rejects only at len(unbounded_run) >= 3. Thus two repeats with the same first-character signature are accepted. The simple pattern a*a*Z is the minimal example: it can partition a long run of a characters between two independently backtracking quantifiers, then fail the trailing Z.

A source-faithful check of the relevant _check_seq path accepted a*a*Z. The actual CPython regular-expression engine was separately timed against "a" * n + "X":

| n | re.search(r"a*a*Z", ...) |
|---:|---:|
| 500 | 0.0235 s |
| 1,000 | 0.1751 s |
| 1,500 | 0.6454 s |
| 2,000 | 1.5844 s |

The search matcher permits lines up to MAX_REGEX_LINE_LEN = 65536; it does not impose a regex execution deadline. Cancellation is checked before each line in _search_text_lines(), then matcher(line) runs synchronously. Setting the cancellation event while a pathological line is being matched cannot interrupt that call.

**Impact:** a short, accepted user regex can monopolize a search worker for a long time. The UI's cancellation request cannot stop the active line. The line-length cap is not a sufficient runtime bound.

**Minimal correction:** reject two or more adjacent overlapping unbounded repeats unless the engine can prove the combination safe; add adversarial near-miss suffix tests. Run user regexes under a hard execution deadline or in a killable worker process. A cooperative cancellation callback outside re.finditer() is not a timeout.

### [P2] S10-02 — A rejected symlink root can suppress a later valid root through resolved-path deduplication

**Evidence — PROVEN-IN-SANDBOX (source-faithful helper with temporary directories); SOURCE-OBSERVED**

- core/xuat_index.py:160-171 — resolve_xuat_text_roots() / nested _add().
- core/xuat_index.py:481-493 — _canonical() rejects symlink/reparse ancestors.
- core/xuat_index.py:550-582 — _files() / nested walk() records an unsafe path as excluded.
- core/xuat_index.py:311-317 — XuatIndex.complete.
- core/xuat_index.py:920-944 — CacheSnapshot.complete and CacheSnapshot.state.

_add() computes its deduplication key from p.resolve(), but appends the original, unresolved p. With a symlinked game-root alias listed before the real game root, both candidate Text roots resolve to the same key. The first (alias-based) spelling is retained; the later safe spelling is discarded. The scanner then rejects the retained path because one of its ancestors is a symlink/reparse point. The valid root is no longer in the input set.

A temporary-directory probe reproduced the order dependency: [alias_root, real_root] returned one alias-based Text path and suppressed the real Text path. The source's _canonical() check rejects that retained path. The comment in build_xuat_index() explicitly promises that a rejected alias must not suppress a later legitimate root, but the resolver's resolved-key deduplication violates that promise.

The resulting index is marked EXCLUDED, not ERROR; XuatIndex.complete treats every state other than ERROR or CANCELLED as complete. The caller can therefore receive an empty/partial usable cache even though a later supplied root was valid.

**Impact:** when overlapping roots include a symlink/junction alias before its real path, valid XUAT rows disappear from the index. Ordering the inputs differently changes the result.

**Minimal correction:** canonicalize and validate each candidate before it can claim a deduplication key, or use a lexical identity for pre-validation deduplication and perform canonical deduplication only after acceptance. Keep the original alias out of the accepted-root set.

### [P2] S10-03 — Bare URLs are not protected during glossary masking

**Evidence — PROVEN-IN-SANDBOX (source-faithful protected-span regex); SOURCE-OBSERVED**

- core/glossary_v4/masking.py:48-62 — _PROTECTED_SPAN_RE_V1 and PROTECTED_SPAN_RE.
- core/glossary_v4/masking.py:323-377 — GlossaryPlaceholderEngine.substitute().
- core/glossary_v4/desktop.py:257-281 — prepare_story_glossary_export().

The protected-span expression recognizes Unity [url=…] markup and its closing tag, but contains no branch for an ordinary https://… / http://… URI. substitute() builds its protected intervals solely from self.protected_span_re.finditer(jp_text); the subsequent glossary surface scan skips only those intervals and explicit jp_exclude intervals.

A focused fixture using the source regex confirmed that [url=https://…] is protected while a bare URL containing the same Japanese path component produces no protected interval. In that latter case, a maskable glossary surface inside the URL remains a candidate and can be replaced by a glossary token, then restored to English.

**Impact:** a literal URL embedded in story text can be rewritten when a Japanese glossary surface occurs in its path or query. This is a data-integrity issue for pasted links and URL-like text, even though tagged Unity links are handled.

**Minimal correction:** protect bare URI spans before surface matching (including Unicode path/query text); test URL path and query components containing glossary surfaces, alongside bracketed [url=…] markup. Preserve punctuation outside the URI span deliberately rather than using an over-greedy end-of-line match.

### [P2] S10-04 — Snapshot export can emit a bundle that its own loader rejects

**Evidence — SOURCE-OBSERVED**

- core/glossary_v4/catalog.py:140-174 — _read_raw_domain_files() applies a 4 MiB limit independently to each input file.
- core/glossary_v4/catalog.py:184-198 — export_snapshot_bundle() serializes all accepted files without checking the aggregate serialized size.
- core/glossary_v4/catalog.py:200-211 — load_snapshot_bundle() rejects any bundle larger than 32 MiB.

There are nine entries in FILES, each accepted independently up to 4 MiB. The export path does not apply a total-byte cap before returning the bundle, while the paired loader has a 32 MiB cap. A valid directory whose accepted files collectively serialize above 32 MiB can therefore export successfully but fail when that exact bundle is loaded.

This is an API round-trip mismatch, not a claim that the currently deployed glossary has this size. The code allows per-file limits without proving the aggregate output is within the loader's limit.

**Minimal correction:** define one aggregate bundle limit and enforce it during export (including JSON escaping/serialization overhead), or raise the loader's bound to a documented maximum consistent with all per-file limits. Add a boundary test that exports and reloads the largest accepted aggregate.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### S10-OE01 — The regex guard rejects safe fixed-width repeats under the same cap used for dangerous repeats

**Evidence — SOURCE-OBSERVED; PROVEN-IN-SANDBOX for the fixed-width match**

- core/search_engine.py:43-49 — MAX_FINITE_REPEAT = 1000.
- core/search_engine.py:511-526 — validate_safe_regex_pattern._check_seq() rejects a repeat whenever its minimum or finite maximum exceeds that cap.

The policy rejects \d{1001}, although it is a fixed-width, non-ambiguous repetition. A separate CPython re.fullmatch() probe successfully matched 1,001 digits against that pattern. This is not a ReDoS case; it is a coarse usability ceiling that conflates repeat size with backtracking risk.

Keep a finite resource cap if desired, but distinguish fixed-width deterministic repeats from variable/nested or overlapping repeats. At minimum, surface the cap as an explicit documented search limitation rather than an error described as an unsafe regex.

## 3. OPINI / KRITIK / SARAN (OPINION)

1. **Make regex safety a bounded execution contract, not only a parser heuristic.** The validator has grown into a custom partial parser layered over CPython's private re._parser API and a second raw-pattern scanner. It still misses a simple quadratic case, and a caller cannot cancel a running match. Use a deliberately restricted safe grammar or an engine with enforceable timeouts; retain regression cases for a*a*Z, .*.*Z, nested repeats, overlapping alternations, and safe fixed-width repeats.

2. **Separate XUAT candidate discovery from accepted-root identity.** The source already has strong canonical-path, file-handle, hard-link, and provenance controls. Root deduplication should not let a path that will later be rejected reserve the identity of a valid root. A small two-root regression (alias first, real path second) should be a permanent guard.

3. **Keep protected-span policy centralized and testable.** The current regex handles several Unity/NGUI forms, %3D, placeholders and line breaks, but its advertised URI coverage is incomplete. Prefer a single documented protected-span inventory with paired source/translated-span parity tests for rich text, ruby, bracket URL tags, bare URLs, escaped equals, and format placeholders.

**Audit limitations / verification record:** All requested canonical source files were read from the exact GitHub commit above. No real Glossary v4 directory or master_cdb_derived.db was attached in the current conversation or found in the Library, so no DB-backed units.resolve() census or live Glossary v4 fixture run is claimed. A local bare clone was attempted but the container could not resolve github.com; accordingly, this was not a full local repository test run. The labeled sandbox probes were focused source-faithful Python/temp-directory checks, not an import of the complete application. No UnityPy or Windows GUI was used.