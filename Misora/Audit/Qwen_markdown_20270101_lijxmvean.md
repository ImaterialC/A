<!-- Misora/Reviews/v169_audit/2027-01-01_Seg07_Story_AST_Wrap_PA04_Codec_Qwen.md -->
# Seg07 — Blind Adversarial Audit · Story AST / Word Wrap / PA-04 Continuation / Codec & Support
Repo: ImaterialC/Misora-Editor · ref `main` @ `8ced16c5a67a0bab8b144685a136009941e8a8e9` (v1.6.9)
Commit verified via GitHub API: author Cornelia, 2026-12-31T23:42:07Z, msg "update", parent `6ec7f0ab`.
Monolith line anchors: Riri slice index @ `83794b7d0d3e` (Base `8ced16c`, `orig_line = slice_start + local_line - 1`).
Canonical line anchors: AST-generated `docs/architecture/MISORA_SYMBOL_INDEX.md` @ `8ced16c` (declaration lines).

## Methodology & Provenance (read first — affects every label below)
- **Sandbox unavailable.** `code_interpreter` returned an execution error on every attempt this session, including trivial `1+1` / `print("hi")` (7 tries). **No probe was executed.** Consequently **every finding is labelled `SOURCE-OBSERVED`** (static read + manual trace). **Nothing is labelled `PROVEN-IN-SANDBOX`** — doing so would be fabricated. Ready-to-run probe scripts that would upgrade each finding are listed in §3.
- **Fetch fidelity caveat.** The full 40-char SHA initially 404'd on raw.githubusercontent; the short ref `8ced16c` resolves and the API confirms it is the same commit. The web extractor systematically **drops backslashes** in regex/string literals (e.g. `\\n`→`n`, `\u00a0`→`u00a0`, `\@`→`@`) and once **compressed a repeated regex group**. I reconstructed affected literals from cross-channel agreement + internal usage. Concrete proof of reconstruction: `normalize_gradient_syntax` (ngui_tags L68–74) calls `m.group(1)` **and** `m.group(2)`, so `GRADIENT_RE` (L22–24) MUST have two capture groups — the extractor's one-group rendering is an artifact, **not** an import-time `re.error`. I therefore do **not** report `GRADIENT_RE`/`TOKEN_REGEX` as broken. Findings whose evidence depends on a reconstructed literal are flagged **[literal-reconstructed]** and down-weighted.
- Scope honoured: no UnityPy; files audited = ngui_tags, script_codec, undo_journal, raw_text_snapshot, text_encoding, workspace (canonical) + story_ast, continuation_box, word_wrap (monolith slices).

---

## 1. BUG (P0/P1/P2)

### P0 — none confirmed
No import-time crash or data-loss-on-every-save could be established from source. The apparent `GRADIENT_RE` imbalance is an extraction artifact (see Methodology), not a real defect.

### P1-01 · `delete_artificial_box` mutates the document, then raises without rollback — SOURCE-OBSERVED (high confidence)
`core/continuation_box.py` · `delete_artificial_box` **L254–368** (helpers `_surviving_would_merge` L293–320, `_is_empty_tap` L334–335).
The function reassigns `doc.records = [r for r in doc.records if r.uid not in uids_to_remove]`, prunes `doc.removed_records`, and calls `doc._rebuild_boxes()`; **only afterwards** does it test `if len(doc.boxes) != old_box_count - 1: raise RuntimeError(...)`. There is no `try/except` and no restoration of the pre-call record list. If the invariant fails (e.g. a breaker-removal decision lets two original boxes merge, or a multi-segment interaction shifts the count by ≠1), the caller receives an exception **while the document is already permanently mutated** — UI dirty-state/undo and the in-memory AST diverge from what the caller believes.
Contrast the sibling APIs that DO roll back: `story_ast.move_box` (L1006–1072) restores `prev_records`/`prev_removed` on destination-loss, and `merge_artificial_continuation_boxes` (L611–706) wraps each step in `try/except (ValueError, IndexError, RuntimeError)` restoring `orig_records`/`orig_removed`/`orig_parent_args`. `delete_artificial_box` is the odd one out.
Fix: capture `orig_records`, `orig_removed` before mutation; on invariant failure restore both + `_rebuild_boxes()` before re-raising (mirror `move_box`).

### P2-01 · Mixed-width hex gradients are invisible to the tag-carryover stack — SOURCE-OBSERVED (high confidence)
`core/word_wrap.py` · `_parse_open_tag_meta` **L357–381**, guard at **L371**, mixed-width branch **L376–380**.
L371 gates hex/gradient recognition on `len(tok) in (8, 10, 15, 19)` — i.e. `[6hex]`=8, `[8hex]`=10, `[6-6]`=15, `[8-8]`=19. A **mixed** gradient `[RRGGBB-RRGGBBAA]` / `[RRGGBBAA-RRGGBB]` has length **17**, which is excluded, so the function returns `None`. The inner loop at L376–380 explicitly accepts `len(p) in (6, 8)` per side (mixed widths) but is **dead code** for those tokens because the outer length gate already rejected them. `GRADIENT_RE` (ngui_tags L22–24) and `NGUI_TOKEN_RE` (L47–60) both match each side independently as 6-or-8, so mixed gradients are legal input.
Consequence: `split_wrapped_lines_into_boxes` (L424–449) will not reopen/close a mixed gradient across a box seam, and `strip_carryover_tag_seam` (L468–501) will not peel it → color bleed or a fused seam on multi-box wrap of mixed-width gradients.
Fix: replace the length gate with a structural check (or add 17), letting L376–380 actually run.

### P2-02 · CP932 plausibility test rejects valid fullwidth-Latin-only Japanese text — SOURCE-OBSERVED (high confidence)
`core/text_encoding.py` · `_is_plausible_cp932` **L58–81**, used by `detect_encoding_and_decode` **L83–157**.
`has_cjk` is set only for U+3000–30FF, U+4E00–9FFF, U+FF61–FF9F. **Fullwidth Latin/digits/punctuation U+FF01–FF60 is omitted** (as are CJK Ext-A U+3400–4DBF and Ext-B). A genuine CP932 file whose only non-ASCII content is fullwidth alphanumerics (e.g. "ＡＢＣ１２３", common in JP UI strings) fails UTF-8, decodes cleanly as CP932, then `has_cjk == False` → the codec raises `UnicodeDecodeError("...do not contain plausible Japanese...")` on **valid** text. Also U+3000–303F punctuation alone passes, but fullwidth forms do not — inconsistent.
Fix: extend the ranges (U+FF01–FF60, U+3400–4DBF, surrogate-pair Ext-B) or treat any decoded char ≥ U+0080 outside C1 as plausibility evidence.

### P2-03 · `encode_with_metadata` silently drops the BOM for non-canonical encoding aliases — SOURCE-OBSERVED (medium-high)
`core/text_encoding.py` · `encode_with_metadata` **L160–184**.
`norm_enc = encoding.lower().replace("_", "-")` only normalizes underscores. The BOM branches compare against `"utf-8"`, `"utf-16-le"`, `"utf-16-be"`. Callers passing `encoding="utf8"` (no separator) or `"utf16le"` get `norm_enc="utf8"`/`"utf16le"`, match nothing, and **`has_bom=True` is ignored** — bytes are written without the BOM that `detect_encoding_and_decode` (L83) recorded. Round-trip BOM loss for alias spellings. (Note `data = text.encode(encoding)` uses the raw alias, which Python resolves, so encoding itself succeeds — only the BOM is lost.)
Fix: normalize via `codecs.lookup(encoding).name` before the BOM comparison.

### P2-04 · `to_binary` is not lossless for empty args and contradicts its own arity contract — SOURCE-OBSERVED (high)
`core/story_ast.py` · `to_binary` **L1132–1160**; counterpart `from_binary` **L1097–1130**; v2 path `escape_arg`/`unescape_arg` **L144–224**.
(a) Docstring claims "prevents arity changes", yet the block `if cmd_name == "print" and len(args) >= 2 and args[0] == "": cid = 35; args = args[1:]` **drops the speaker argument** (print#6 → tag#35) — an arity change on every blank-speaker print.
(b) `encode_arg(a if a != "" else " ")` (DEC-07) maps `""`→`" "` because length-0 terminates the binary arg list. `from_binary`/`decode_arg` (L95–103) returns `" "` verbatim, so **binary round-trip turns `""` into `" "`**, and a *genuine* single-space argument is indistinguishable from an empty one after save/reload. The v2 path uses a different sentinel (`escape_arg("")=="\\e"`, `unescape_arg("\\e")==""`), so **the same logical empty value has two incompatible physical representations** (" " in binary, `\e` in v2). `continuation_box._canonical_arg_text` (L371–375) exists solely to paper over this when hashing descriptors.
This is documented design, but the docstring contradiction + the empty/space conflation are real correctness footguns for any "byte-exact round-trip" claim.

### P2-05 · `from_v2_text` silently coerces malformed `name#id` headers to command id 0 — SOURCE-OBSERVED (medium-high)
`core/story_ast.py` · `from_v2_text` **L1165–1213** (header parse ~L1183–1186); `Record.render_v2` **L238–254**.
For a header containing `#`: `cmd_id = int(cid_str) if cid_str.isdigit() else _INV_CMD_MAP.get(cmd_name, 0)`. A malformed/unknown header like `foo#bar` yields `cmd_id = 0` (**fade**) silently, whereas a bare unknown name `foo` raises `ValueError("Unknown command")`. Asymmetric fail-closed behavior: a typo'd v2 script can inject a wrong-id command instead of erroring. `render_v2` only ever emits `name#<digits>`, so the non-digit branch is reachable only from hand-edited/corrupt input — exactly where you want a hard error.
Fix: raise on non-digit explicit id (or on unknown name regardless of `#`).

### P2-06 · wrap → unwrap is not an identity (spacing heuristics + break_char asymmetry) — SOURCE-OBSERVED (high)
`core/word_wrap.py` · `wrap_text` **L598–686**, `unwrap_text` **L543–595**, `_join_unwrap_lines` **L504–540**, `_join_paragraph_lines` **L332–354**.
- `wrap_text` advertises "Losslessly wrap", and char preservation holds, but `unwrap_text` rejoins with `_join_unwrap_lines`, which **adds a space after `…` before Latin/placeholder** (L~525) and treats tag-hidden spaces differently from `_join_paragraph_lines`. If wrap breaks a line between `…` and a following Latin run (a legal kinsoku-compliant CJK break, `_collect_break_candidates` L202–251), unwrap reinserts a space that was never in the source → `unwrap(wrap(x)) != x`.
- Break handling is asymmetric: `wrap_text` splits **only on `"\n"`** (L~620), while `unwrap_text` honors `break_char` and additionally normalizes literal `\n` and CRLF/CR (L~560). For documents whose `break_char` is literal `\n` (story_ast `_rebuild_boxes` L354–418 can elect it), wrap and unwrap disagree on what a line is.
Net: the "0-token Revert Auto Word Wrap" guarantee is heuristic, not exact. At minimum document it; ideally make unwrap invert wrap's actual break decisions.

### P2-07 · Undo coalescing can leave `new_seg_texts` stale relative to `new_text` — SOURCE-OBSERVED (medium)
`core/undo_journal.py` · `MasterUndoJournal.record` **L292–369** (BoxEditDelta coalesce block ~L309–335).
On coalesce it unconditionally sets `prev_delta.new_text` / `new_speaker`, but updates `prev_delta.new_seg_texts` **only if `delta.new_seg_texts is not None`**. A first edit that carried explicit segment texts followed by a within-window edit with `new_seg_texts=None` produces a coalesced op whose `new_text` and `new_seg_texts` describe **different** segmentations. Undo/redo that trusts `new_seg_texts` (multi-segment pause boundaries, DEC-17) can restore an inconsistent box. The SubtitleEditDelta coalesce (~L337–360) has no analogous field but shares the window logic.
Fix: when coalescing, either clear `new_seg_texts` if the incoming delta lacks it, or refuse to coalesce across a seg-texts presence change.

### P2-08 · `delete_artificial_box` may remove ORIGINAL (unowned) tap breakers — SOURCE-OBSERVED (medium; runtime confirmation pending)
`core/continuation_box.py` · `delete_artificial_box` **L254–368**.
Leading-breaker removal fires on `(is_owned_lead or is_orphan_lead or lead_owner is None) and not _surviving_would_merge(...)`; trailing removal additionally fires on `is_duplicate_boundary = (not removed_leading) and _is_empty_tap(prev_active)`. The `lead_owner is None` / `is_duplicate_boundary` paths can delete a **natural, unowned** `touch#10`. `_surviving_would_merge` (L293–320) only blocks removal when the surviving neighbors share kind **and** speaker; between **different-speaker** boxes the neighbors stay separate, so the guard passes and the original tap-to-advance prompt is removed — altering original story pacing even though "original story boxes are strictly protected". Insertion always creates an *owned* leading breaker (`insert_continuation_box` L99–251), so deletion should preferentially target owned breakers and treat unowned ones as protected unless provably synthetic.

### P2-09 · `iter_graphemes` is a partial UAX #29 implementation — SOURCE-OBSERVED (medium; low JP-corpus impact)
`core/word_wrap.py` · `iter_graphemes` **L75–106**, `_is_extending_codepoint` **L64–72**.
Handles Mn/Mc/Me, VS1–16 (FE00–FE0F, E0100–E01EF), skin-tone modifiers, regional-indicator pairs, and ZWJ. Missing: **emoji tag characters U+E0020–E007F** (flag-subdivision sequences such as 🏴󠁧󠁢󠁥󠁮󠁧󠁿 get split), Hangul L/V/T jamo composition, and prepend characters. Also the ZWJ branch consumes the **next codepoint unconditionally** — a ZWJ followed by a space glues the space into the cluster. Docstring only claims combining marks/VS/ZWJ, so this is a scope limitation rather than a broken promise, but it can split clusters in mixed emoji text. [literal-reconstructed for the ZWJ codepoint check]

### P2-10 · CSIF body escape is not idempotent for already-escaped `\@@` lines — SOURCE-OBSERVED (medium-low) [literal-reconstructed]
`core/script_codec.py` · `_escape_csif_body_line` **L38–44**, `_unescape_csif_body_line` **L46–52**, `CSIF_BODY_ESCAPE_RE`/`CSIF_BODY_UNESCAPE_RE` ~L34–35, `serialize` **L356–462**.
Escape matches lines whose first non-horizontal-whitespace chars are `@@` and prefixes one `\`; unescape strips one leading `\` before `@@`. A clean-text body line that **already** begins `\@@…` does not match the escape pattern (it starts with `\`, not `@@`), so `serialize` leaves it unchanged; `parse` then unescapes it to `@@…` — a one-character loss on round-trip for that edge input. The exact regex literals were backslash-mangled by extraction, so confidence is reduced; the asymmetry follows from the match-anchor logic regardless. Recommend a probe (see §3) before treating as confirmed.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### OE-01 · PA-04 artificial-box registry sidecar is heavyweight for an EXPERIMENTAL feature — SOURCE-OBSERVED
`core/continuation_box.py` · `build_artificial_box_descriptors` **L382–437**, `save_artificial_box_registry_entry` **L457–495**, `restore_artificial_box_tags` **L498–599**, `_load_registry_payload` **L440–454**, `_canonical_arg_text` **L371–375**.
A SHA-256-keyed JSON sidecar with a 500-entry LRU (`MAX_ARTIFICIAL_BOX_REGISTRY_ENTRIES`), 100%-descriptor verification (box_idx + record_idx + kind + speaker + text_sha256 + extra_args + breaker ownership), `is_bundle` gating, and orphan/ownership transfer logic — all to re-tag ephemeral continuation boxes after reload. The module header itself tags this "EXPERIMENTAL (Issue #38)". The verification surface is large and every mismatch path returns 0 (fail-closed), which is safe but means the feature silently no-ops on any drift. For an experimental helper this is a lot of persistent state and invariant machinery.
**Privacy footnote (real):** commit `8ced16c` *removed* a previously committed `misora_artificial_boxes.json` (335 lines of real Windows absolute paths `C:\[Gacha]\PriconneRe-TL\...`, Japanese speaker names, sha256s) and added it to `.gitignore`. The data remains in git history. The registry design inherently persists user filesystem paths + content hashes; see §3.

### OE-02 · Two divergent line-join heuristics instead of one invertible join — SOURCE-OBSERVED
`core/word_wrap.py` · `_join_paragraph_lines` **L332–354** vs `_join_unwrap_lines` **L504–540**.
Near-duplicate token-walking joins with subtly different rules (the `…`+Latin space special-case exists only in unwrap; tag-hidden space handling differs). This duplication is the root of P2-06 and makes "lossless wrap / exact revert" harder to reason about. One canonical join parameterized by mode would be smaller and testable.

### OE-03 · `TagMasker` strict-mode validation is elaborate but incomplete — SOURCE-OBSERVED
`core/ngui_tags.py` · `TagMasker` **L121**, `mask` **L144**, `_validate_pairs` **L169–197**, `unmask` **L199–230**, `_EXISTING_MARKER_ID_RE` ~L139.
Lookahead marker discovery + per-name opener stacks + pair binding + order validation is a lot of machinery, yet `_validate_pairs` only raises for **closers** whose nesting order is wrong; an **opener reordered after its closer** by an MT engine is pushed to `active` and never checked, so strict mode does not actually guarantee balanced output. The complexity buys partial protection. Either document the precise guarantee or simplify to a full stack simulation.

### OE-04 · Empty-argument sentinel zoo across formats — SOURCE-OBSERVED
`core/story_ast.py` · `escape_arg` **L144–183** / `unescape_arg` **L186–224** (`\e`, `\s`, `\S`, `\b64:`, `\u2028`, `\u2029`, `\x85`, `\`+category) plus `to_binary`'s `" "` sentinel **L1132–1160**.
Losslessness genuinely needs escaping, but **two different empty representations** (`\e` in v2, `" "` in binary) plus the trailing-space `\s`/`\S` scheme is a cognitive and testing burden, and is the source of P2-04's conflation. A single canonical empty token normalized at the binary boundary would reduce the surface.

### OE-05 · `workspace.normalize_search_scope` legacy alias table — SOURCE-OBSERVED
`core/workspace.py` · `normalize_search_scope` **L37–50**.
Hand-maintained alias dict including the odd `"current file(s)" → "opened"` and `"current files" → "opened"`. Quirky legacy mapping embedded in a persistence normalizer; fine functionally, but the kind of thing that silently misroutes a scope label. Minor.

### OE-06 · Undo delta taxonomy breadth — SOURCE-OBSERVED (borderline / justified)
`core/undo_journal.py` · 13 delta dataclasses **L38–157** + per-file stacks + coalescing + native-adv rollback.
Heavy, but most of it maps to genuinely distinct edit semantics (box text vs structural vs snapshot-replace vs metadata vs raw-records vs subtitle). Listed for completeness; not recommending removal — the coalescing inconsistency (P2-07) is the actionable part.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

### OP-01 · Honesty about this audit's limits
Because the sandbox was down, this is a **source-only** audit. The P1 and the high-confidence P2s (P2-01/02/04/06) are readable directly from control flow and do not depend on regex literals; the medium/low ones (P2-08/09/10) need runtime confirmation. Treat severities as *triage*, not verdicts. The extractor's backslash loss is a tooling hazard for any future regex-heavy audit of this repo — fetch via a byte-faithful channel (GitHub API `contents` base64 + local decode) before asserting regex defects.

### OP-02 · Run these probes to upgrade labels to PROVEN-IN-SANDBOX
Drop-in unittest/property probes (stdlib only; run `py -3.12 -m unittest`):
- **P1-01:** build a doc where deleting an artificial box forces a neighbor merge (monkeypatch or craft records so `_surviving_would_merge` returns False but rebuild changes count by 2); assert that on `RuntimeError` the record list is unchanged. Current code fails this.
- **P2-01:** `split_wrapped_lines_into_boxes("[FF0000-00FF00FF]a\nb\nc\nd", max_lines=1)` → assert the mixed gradient is reopened/closed across chunks; `strip_carryover_tag_seam` inverse assert. Current code drops it.
- **P2-02:** `detect_encoding_and_decode("ＡＢＣ１２３".encode("cp932"))` → expect success; current code raises.
- **P2-03:** `encode_with_metadata("x", encoding="utf8", has_bom=True)` → assert starts with BOM_UTF8; current code does not.
- **P2-04:** property test `StoryDocument.from_binary(doc.to_binary())` vs `from_v2_text(doc.to_v2_text())` on args `["", " ", "a"]`; assert empty/space conflation and print→tag arity change.
- **P2-05:** `from_v2_text("foo#bar\n\\e\nOther\n\n")` → expect ValueError; current code yields cmd_id 0.
- **P2-06:** fuzz `unwrap_text(wrap_text(x, len_measure, w).wrapped_text) == x` over JP+Latin+`…`+NGUI corpora; collect counterexamples.
- **P2-07:** coalesce two BoxEditDeltas within 2s, first with `new_seg_texts`, second without; assert consistency.
- **P2-08:** insert continuation between two different-speaker boxes preceded by a natural touch; delete it; assert the natural touch survives.
- **P2-10:** CSIF round-trip on body line `"\\@@x"`; assert preserved.

### OP-03 · Unify the empty/break representation contract
Pick one canonical empty arg and one canonical break, normalize at the binary boundary, and delete `_canonical_arg_text`'s reason to exist. Centralize `break_char` handling so `wrap_text` and `unwrap_text` agree (P2-06). This shrinks OE-04 and removes a whole class of round-trip bugs.

### OP-04 · Registry privacy hygiene
The committed-then-removed `misora_artificial_boxes.json` still lives in git history with real user paths and content hashes. If those paths are sensitive, scrub history (filter-repo) and rotate; going forward keep the sidecar strictly out of VCS (the new `.gitignore` line is correct) and consider storing only salted hashes, not raw absolute paths.

### OP-05 · Make `delete_artificial_box` transactional and breaker-conservative
Wrap mutation in the same snapshot/restore pattern used by `move_box`/`merge` (fixes P1-01), and restrict unowned-breaker removal (P2-08): only delete a `touch#10` that is provably synthetic (`_pa04_owner_uid` resolves to a live artificial record) or whose removal cannot change tap pacing. The current `_surviving_would_merge` guard is necessary but not sufficient.

### OP-06 · Tighten fail-closed parsing
`from_v2_text` should reject non-digit explicit ids (P2-05); `sniff_format` (script_codec L118) treating *any* `@@`-leading line as CSIF will mis-sniff plain text containing an email/mention — consider requiring a header at line 1 or a density threshold.

### OP-07 · What is solid (give credit where due)
`apply_to_document` (script_codec L465) does pre-validation + UID-resolved sparse targeting + full rollback; `move_box`/`replace_box`/`merge` roll back correctly; `resolve_raw_text_snapshot` (raw_text_snapshot L191) fails closed on ambiguity and synthetic boxes; `write_atomic_encoded` (text_encoding L193) uses pid+ns tmp names with bounded Windows retry; `split_lines_preserve_eol` (L41) correctly avoids spurious trailing pairs and Unicode-separator splits. The architecture's fail-closed instinct is good — the gaps above are places where that instinct was applied inconsistently.

<!-- End of Seg07 report. All findings SOURCE-OBSERVED; sandbox unavailable this session. -->