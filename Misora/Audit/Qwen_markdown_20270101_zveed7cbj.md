Misora/Reviews/v169_audit/2027-01-01_Seg10_XUAT_Search_GlossaryV4_Core_Qwen.md

# Blind Adversarial Audit — Segment 10 (XUAT stack / search_engine / glossary_v4 core)

Target: `ImaterialC/Misora-Editor` @ `main` `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`).
Method: full source tarball fetched at the exact SHA; the five monoliths were byte-verified against the Riri slice indexes (`sha256-lf` prefixes `74e589eb3927 / ac42cd67b088 / d919820e4ef1 / 5446f3bf87d2 / 193b0897aa57` all MATCH, base `8ced16c`), so slice line numbers == canonical line numbers. Probes executed in a Python sandbox. No UnityPy exercised.
Caveats: sandbox CPython is 3.10.9 (target 3.12) — atomic groups `(?>…)` / possessive quantifiers cannot be exercised here and are excluded from verdicts. Raw-text web extraction was found to corrupt backslashes and `](` sequences (e.g. it mangled `UNIT_VARIANT_RE` and `_directory`); all citations below use the byte-exact tarball, and two such suspected "bugs" were disproven in-sandbox (see OPINION-06).

## 1. BUG (P0/P1/P2)

### BUG-01 (P1) — `batch_sync` reports a token as failed after partially committing it to disk; no cross-file rollback — PROVEN-IN-SANDBOX
`core/xunity_sync.py` `XUnitySyncManager.batch_sync` L503-832; per-file write loop L788-819; cross-file classification L821-829.
Stage 5 writes each matched file independently and catches failures per file (L816-819). A token whose matches span several files is classified `succeeded` only if **all** its files were written (L826); otherwise it is pushed to `io_failed_tokens` (L829). There is no undo of files already written earlier in the loop.
Repro (sandbox): two dictionaries `a.txt`, `b.txt` under `BepInEx/Translation/en/Text`, both `ミラ=Old`; one `BatchSyncTarget` (`tok1`, `new_english="Mira"`); `write_atomic_encoded` monkeypatched to raise `OSError` on `b.txt`. Result:
- `write calls = ['a.txt','b.txt']`, `io_failed_tokens = {'tok1'}`, `io_failed_files = ['b.txt']`, `synced_files = {'a.txt']`
- `a.txt` on disk becomes `ミラ=Mira` (changed from original), `b.txt` unchanged.
- `tok1` is reported FAILED while `a.txt` was mutated and NOT rolled back.
Impact: the API contract ("failed") diverges from disk state. A retry then sees `a.txt=Mira` vs `b.txt=Old` → spurious C1 differing-old-value conflict, or divergent dictionaries if the user trusts the failure report. Per-file `.bak_*` backups exist (mitigation), and per-file writes are atomic, but the batch is neither all-or-nothing nor rolled back. Contrast with `xuat_cleanup.execute_cleanup`, which does implement per-file restore (OPINION-04).
Fix: track `written_files` and, on any failure, restore already-written files from their snapshots/backups (or stage all replacements and publish only after every write succeeds), and only then classify tokens.

### BUG-02 (P2) — `escape_xuat_value` / `unescape_xuat_value` are not round-trip safe for literal `\n` and odd-backslash-before-newline — PROVEN-IN-SANDBOX
`core/xunity_sync.py` `escape_xuat_value` L217-236, `_ESCAPE_NL_PARITY_RE` L25 (`(\\*)(\r\n|\r|\n|n)`); `core/xuat_index.py` `unescape_xuat_value` L90-101, `_PARITY_NL_RE` L48 (`(\\+)n`).
`unescape(escape(v)) != v` for inputs containing a literal backslash+`n`, or an odd number of backslashes immediately before a real newline:
- `r"a\nb"` (1 backslash + n) → escape `a\\nb` (2 backslashes) → unescape `a\\nb` (2 backslashes). The single backslash is permanently doubled (e.g. a path `C:\new` → `C:\\new`).
- `"a\\\nb"` (1 backslash + real LF) → escape `a\\\nb` (3 backslashes + n) → unescape yields 2 backslashes + LF (gained one backslash).
- `"a\\\r\nb"` likewise gains a backslash.
Root cause: escape maps literal `\n`(odd)→`\\n`(even) to "preserve" it, but unescape treats even runs as inert, so no encoding decodes back to a single backslash+`n`; the pair is not a bijection. (CR/CRLF→LF normalization on real newlines is by-design and not counted here.)
Impact: translation values containing stray backslashes (Windows paths, regex-like text, literal `\n`) are corrupted on sync round-trip; the docstrings claim parity compatibility. Moderate real-world frequency.
Fix: define a single canonical escaping contract shared by both functions (and aligned with XUnity's own `\\`/`\n` semantics) and add round-trip property tests over backslash/newline combinations.

### BUG-03 (P2) — ReDoS validator admits quadratic patterns (`a*a*b`) — PROVEN-IN-SANDBOX
`core/search_engine.py` `validate_safe_regex_pattern` L488-583; chained-unbounded rule L531-541 (raises only at `len(unbounded_run) >= 3`); `MAX_REGEX_LINE_LEN = 65536` L46.
`validate_safe_regex_pattern("a*a*b")` → ALLOW (two overlapping unbounded runs are under the threshold of 3). Timing on `"a"*N` with `re.compile("a*a*b").search`:
- N=1000 → 131 ms; N=2000 → 948 ms; N=4000 → 7389 ms (clean ×4 per doubling = O(N²)).
At the permitted line ceiling (65536) this is ~4.3×10⁹ steps → multi-minute hang per line, on a user-supplied regex that passed validation. `a*a*` is also ALLOWED.
Impact: denial-of-service via an "approved" regex; the threshold of 3 is arbitrary and misses the quadratic case.
Fix: reject any pair of adjacent overlapping unbounded quantifiers (threshold 2) when a consuming suffix/anchor can force backtracking, or enforce a match-time budget/timeout instead of relying solely on static analysis.

### BUG-04 (P2) — ReDoS validator false positives + inconsistent treatment of equivalent patterns — PROVEN-IN-SANDBOX
`core/search_engine.py` `_check_raw_folded_alternations` L319-485 (unanchored-suffix rule L447-449); `_check_branch_list_overlap` L265-289.
Verdicts (sandbox):
- `(a|b)+c` → REJECT ("unbounded alternation with a required suffix"); `(a|b)*abb` → REJECT; but the semantically identical `[ab]+c` → ALLOW (no `|`, so the raw scanner returns early at L321). Disjoint-branch alternations are linear, yet rejected when unanchored with a suffix.
- `(a|a){2}` (fixed 2 repetitions, O(1)) → REJECT; `(a|ab)+c` → REJECT. Bounded/overlapping-but-small cases are over-rejected.
- Error text is also inaccurate: `(a|a)+` and `(a|ab)+c` report "quantified **nullable** alternation" although neither branch is nullable (`_is_nullable_seq(parse("a")) == False`, verified).
Impact: legitimate translator regexes (disjoint alternation + literal suffix) are blocked, and equivalent patterns get different verdicts depending on spelling — confusing and over-broad.
Fix: restrict the unanchored-suffix rule to genuinely ambiguous (overlapping/nullable) alternations; exempt disjoint first-character signatures and bounded repeats; correct the "nullable" message path.

### BUG-05 (P2) — `_norm_search_with_spans` normalizes per-token, diverging from `norm_search` (missed ignore-whitespace matches) — PROVEN-IN-SANDBOX
`core/search_engine.py` `ProjectSearchEngine._norm_search_with_spans` L739-796 (per-token NFKC at L770); `core/story_ast.py` `norm_search` L131-141 (whole-string NFKC at L139). Docstring L742 claims "Normalize text identically to story_ast.norm_search()".
The query side uses `norm_search(q)` (whole-string NFKC) while the text side uses per-token NFKC. NFKC is not compositional across token boundaries: Hangul jamo `가` → `norm_search` = `가` (composed) but `_norm_search_with_spans` = `가` (decomposed). Corpus scan: 1/21 divergences (the jamo case); Japanese cases agreed.
Impact: an ignore-whitespace search for a composed form fails against decomposed-jamo text (and any cross-token NFKC composition), contradicting the "identical" contract. Low impact for a JP-focused tool, but a real correctness gap in span mapping.
Fix: build the span map from the same whole-string normalization pipeline (normalize first, then map), or document and test the exact equivalence boundary.

### BUG-06 (P2) — BOM-less UTF-16LE is silently mis-decoded as UTF-8 with embedded NULs — PROVEN-IN-SANDBOX
`core/text_encoding.py` `detect_encoding_and_decode` L83-157 (UTF-8 attempt L112-116, CP932 fallback L118-141, error text L140).
Only UTF-8 and CP932 are attempted without a BOM; UTF-16 is never tried despite the error message "Strict decoding failed for utf-8, utf-16, and cp932". Sandbox: `"k=v\n".encode("utf-16-le")` (no BOM) → decoded as `utf-8`, text `k\x00=\x00v\x00\n\x00`. Downstream `split_xuat_line` then yields key `k\x00` / value `\x00v\x00` (NUL contamination); glossary/worker paths reject NULs, so such files fail inconsistently.
Impact: BOM-less UTF-16 dictionaries are corrupted/misparsed rather than detected or cleanly rejected; misleading diagnostic.
Fix: add a BOM-less UTF-16 heuristic (null-byte parity / ASCII-alternation) or reject NUL-containing decodes explicitly; correct the error message.

### BUG-07 (P2) — Bare URLs are not protected spans; a name inside a raw URL is masked/translated — PROVEN-IN-SANDBOX
`core/glossary_v4/masking.py` `PROTECTED_SPAN_RE` L62-65 (protects `[url=…]`/`[/url]` markup only); `substitute` L323-541.
Sandbox: `[url=https://x.co/ミラ]link[/url]` → fully protected (no token); but bare `https://x.co/ミラ` → `https://x.co/[[G_F_1001]]`, i.e. the URL path is rewritten to `…/Mira` on restore.
Impact: raw URLs embedded in dialogue are altered (broken links / changed paths). Only bracketed NGUI `[url]` markup is shielded.
Fix: optionally protect bare URL tokens (scheme://… runs) in `PROTECTED_SPAN_RE`, or document that only markup URLs are protected.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### OVERENG-01 — Two parallel regex parsers for ReDoS validation (~500 LOC) that is both incomplete and over-broad — SOURCE-OBSERVED (behaviors PROVEN in BUG-03/04)
`core/search_engine.py` L71-583: an `sre_parse`-based first-character-signature/overlap analyzer (`_item_sig`, `_seq_first_sig`, `_is_nullable_seq`, `_check_branch_list_overlap`, `_quantifier_is_repeated`) **plus** a second hand-rolled character-by-character regex tokenizer `_check_raw_folded_alternations` L319-485 (re-parses groups, flags, char classes, conditionals, lookarounds). The dual machinery still misses quadratic `a*a*b` (BUG-03) and rejects safe disjoint alternations (BUG-04). Maintaining a bespoke regex parser to approximate a property that is undecidable in general is high-cost/low-yield; a bounded-backtracking execution budget or a conservative "no nested/adjacent unbounded quantifiers" rule would be simpler and more predictable.

### OVERENG-02 — Production branch keyed on test monkeypatching — SOURCE-OBSERVED
`core/xunity_sync.py` `_scan_file` L583-589 with `_STDLIB_PATH_READ_BYTES = Path.read_bytes` L26: `if Path.read_bytes is not _STDLIB_PATH_READ_BYTES: … else: open+fstat`. The production read path changes shape specifically so tests that patch `Path.read_bytes` still work. Test-awareness leaking into production logic is a smell; prefer injecting a reader callable or patching `open` in tests.

### OVERENG-03 — Hardcoded game-data anomalies embedded in engine logic — SOURCE-OBSERVED
`core/glossary_v4/units.py` `comment_sources` (Yuni `111031` slot-10 omission; Chieru `116331` slots 7/8 swap) and `_resolve` (Djeeta `105702` job-change rewrite; Lyrael `132803/132804` furniture reactions; guildhouse guests `190901` ネビア / `192101` なかよしＸ Ｍｋ―Ⅱ / `192501` ピップル with exact line-count + cue matching); `core/glossary_v4/worker.py` `Assignment.add` L246-250 (Uzuki speaker `1060`, mentions `1130`, adds address `2100` for BondStory_1124 on exact cue strings). These are reviewed, intentional patches, but they bake specific card IDs / literal Japanese lines into the engine. They are brittle across game revisions and inflate the trusted code path; a data-driven exception table (loaded with the glossary, versioned) would isolate them from logic.

### OVERENG-04 — Defensive Windows-only handle verification with ctypes in the hot read path — SOURCE-OBSERVED
`core/xuat_index.py` `_verify_open` L505-528 (`GetFinalPathNameByHandleW`, `GetFileInformationByHandleEx`, FILE_BASIC_INFO ChangeTime) and `_canonical` L483-502 (8.3/device-namespace/hardlink/reparse ancestor walk on every component). Thorough, but heavy and Windows-centric; on POSIX most branches are inert. Reasonable for a Windows tool, yet the per-component `lstat` + double `_verify_open` per read (L534/L538) is a lot of syscall overhead for dictionary scanning; consider caching ancestor checks per root.

## 3. OPINI / KRITIK / SARAN (OPINION)

### OPINION-01 — XUAT freshness checks are TOCTOU, not locks — SOURCE-OBSERVED
`core/xunity_sync.py` `find_and_update` L457-467 and `batch_sync` Stage 4 L758-782 re-hash/re-stat before writing, but there is no lock between check and `os.replace`; `_default_backup_path` L118 uses a `while candidate.exists()` loop. Concurrent writers can still slip through. Acceptable for a single-user desktop editor, but document the guarantee as "best-effort freshness", not atomicity across processes.

### OPINION-02 — `XuatEntry.provenance` is filename-only — SOURCE-OBSERVED
`core/xuat_index.py` L232-234 returns `file_path.name:line_number`; same-named files in different directories collide in the displayed provenance. `lookup_provenance` L403-415 correctly dedups by full `(file_path, line_number)`, so this is a display-only ambiguity — consider showing the relative path.

### OPINION-03 — Misleading diagnostics — SOURCE-OBSERVED
`core/text_encoding.py` L140 claims utf-16 was attempted (it is not; see BUG-06); `core/search_engine.py` `_check_branch_list_overlap` L269 emits "nullable alternation" for non-nullable overlaps (BUG-04). Tighten messages to match actual behavior to avoid misleading users during regex/encoding troubleshooting.

### OPINION-04 — Cleanup is per-file transactional but batch-partial; sync is neither — SOURCE-OBSERVED (rollback path read; sync partial-commit PROVEN in BUG-01)
`core/xuat_cleanup.py` `execute_cleanup` L994-1249: archive-first (L1115-1132), per-file restore on failure (L1186-1230), then `break` leaving earlier files committed and later ones untouched (L1231-1233). This is a coherent, recoverable design (archives + safety backups). `batch_sync` should adopt at least the same per-file restore discipline; ideally both expose an explicit "partial success" report rather than collapsing a partially-applied token into `io_failed`.

### OPINION-05 — Glossary v4 core is solid; keep the invariant tests — SOURCE-OBSERVED + PROVEN-IN-SANDBOX
Probed and found correct: desktop session nonce consumption (`GlossarySessionStore.consume_targets` L158-167 — partial apply, replay rejection, stale-nonce/unknown-uid/empty-uid rejection, auto-close); catalog symlink + 4 MiB domain / 32 MiB bundle limits (`_checked_lstat`, `_read_raw_domain_files`, `load_snapshot_bundle`); worker ruby protected-span parity (`_protected_spans_match` L32-60 — empty body/empty reading rejected, `%3D`↔`=` prose allowed via `STRUCTURAL_PROTECTED_RE`); `split_xuat_line` backslash parity L189-214; `_select_write_newline` mixed-EOL preservation L176-186; honorific slotting, duplicate-suffix dedup, self-reference elision, XU003 leak scanning (`desktop_story.scan_xu003_text`). These are well-guarded; the versioned adapter (`ADAPTER_V1`/`ADAPTER`) and `[color\ue000…]` equals-protection scheme are clever and tested.

### OPINION-06 — Two extraction-artifact "bugs" disproven; audit hygiene note — PROVEN-IN-SANDBOX
Raw-text extraction corrupted `UNIT_VARIANT_RE` (appeared as `…（(]+)…`) and `_directory`'s UNC tuple (appeared as `("", "//")`). Byte-exact source shows `r"^([^（）()]+)[（(]([^（）()]+)[）)]$"` (composer works: `compose("ミラ")=="Mira"`, unknown variant raises `KeyError`) and `("\\\\", "//")` (correct UNC rejection). Also, `stat.FILE_ATTRIBUTE_REPARSE_POINT` **does** exist on POSIX CPython (verified `hasattr == True`), so `xuat_index._canonical` L493 and `desktop.load_directory` L46 do **not** crash on Linux — an earlier hypothesis disproven in-sandbox. Lesson: never trust markdown-rendered raw code for backslash/bracket-heavy lines; verify against bytes (GitHub API base64 or tarball) before reporting.

### OPINION-07 — Suggested priorities
1) BUG-01 (batch_sync rollback/partial-commit reporting) — highest user impact. 2) BUG-03/04 (ReDoS validator: add a match-time budget and relax disjoint/bounded false positives; this also retires much of OVERENG-01). 3) BUG-02 (escape round-trip contract + property tests). 4) BUG-05/06/07 (normalization parity, UTF-16 detection, bare-URL protection) — lower frequency but cheap to harden.