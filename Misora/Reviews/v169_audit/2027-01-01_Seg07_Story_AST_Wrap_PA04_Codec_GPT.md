# Blind adversarial audit — Segment 07

- **Source:** `ImaterialC/Misora-Editor`
- **Audited ref:** `main` at `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Scope:** `core/story_ast.py`, `core/continuation_box.py`, `core/word_wrap.py`, `core/ngui_tags.py`, `core/script_codec.py`, `core/undo_journal.py`, `core/raw_text_snapshot.py`, `core/text_encoding.py`, and `core/workspace.py`.
- **Method / verification boundary:** Canonical source files were fetched directly at the pinned SHA and read without UnityPy. Relevant regression tests and adjacent call sites were inspected. A local checkout/runtime was unavailable because the environment could not resolve `github.com`; consequently, the requested fuzz/unit probes were **not executed**. Every finding below is therefore **SOURCE-OBSERVED**; none is represented as PROVEN-IN-SANDBOX.

## 1. BUG (P0/P1/P2)

**No P0/P1 defect established. Five P2 findings are SOURCE-OBSERVED.**

### P2 — Snapshot-based structural edits drop secondary voice records inside a box — SOURCE-OBSERVED

`StoryDocument._rebuild_boxes()` deliberately attaches a voice command encountered while a box is already open to `Box.extra_voice_records` when the following text record continues the same speaker/kind (`core/story_ast.py:367-409`, especially `pending_mid_voice` and `extra_voice_records.append()` at lines 403-404). Those records are explicitly treated as owned by that box by `_get_box_owned_record_indices()` (`core/story_ast.py:491-508`, lines 505-507).

The snapshot is not complete for that ownership model. `BoxSnapshot` has fields for one `voice_cue`, segment text/raw payloads, and per-segment extra args, but no field for `extra_voice_records`; `BoxSnapshot.from_box()` copies only those fields (`core/story_ast.py:264-289`). Meanwhile `replace_box()` captures this snapshot and replaces all owned records (`core/story_ast.py:901-916`, `956-960`), and `delete_boxes()` returns the same snapshot while removing every owned record (`core/story_ast.py:974-980`, `999-1004`). Re-insertion from a snapshot can recreate only the single `voice_cue` handled by `_records_from_snapshot()` (`core/story_ast.py:764-803`).

**Failure case:** a same-speaker multi-segment box contains an additional `voice`/#9 cue between text segments. Delete/undo or Replace removes that cue as owned data, but the returned snapshot cannot represent it, so the cue is not restored. This is a silent loss of an ADV voice event during a nominally reversible structural operation.

**Recommendation:** extend the snapshot contract to carry every owned voice record (including ordering and unmanaged args/category), and make insert/replace restore those records at their original relative positions. Add a regression fixture with two voice cues in one projected box, including a cue between segments and interleaved staging commands.

### P2 — PA-04 merge infers continuation ancestry from current adjacency — SOURCE-OBSERVED

`merge_artificial_continuation_boxes()` builds `root_of` by assigning every artificial box to the root of the box immediately before it (`core/continuation_box.py:631-638`). The actual merge loop then unconditionally sets `parent = doc.boxes[idx - 1]` and checks only segment count, kind, and speaker before appending the continuation text and deleting the artificial box (`core/continuation_box.py:652-665`, `687-699`). No parent/root record UID or original insertion-boundary identity is validated at merge time.

That adjacency assumption is not stable under the document's own structural API: `StoryDocument.move_box()` permits moving a box and rebuilds the ordered projection (`core/story_ast.py:1006-1073)); it does not preserve or reject PA-04 parent/child relationship changes. Revert calls the merge operation with merging enabled by default (`ui/kernels/word_wrap_kernel.py:393-400`).

**Failure case:** after a continuation is moved, or another same-speaker/same-kind box is inserted between the source and its continuation, Revert can attach the continuation text to the new immediate predecessor and delete the continuation. The original source box is left without its overflow text, while an unrelated box receives it.

**Recommendation:** persist and validate an explicit parent/root identity for each synthetic continuation (and its chain), or refuse to merge when the recorded source relationship no longer resolves uniquely. Do not infer ancestry from ordinal adjacency alone.

### P2 — Coalescing can retain a stale segment-aware redo payload — SOURCE-OBSERVED

In `MasterUndoJournal.record()`, coalescing updates the previous delta's flat text and speaker, but updates `new_seg_texts` only when the incoming value is non-`None` (`core/undo_journal.py:331-338`, specifically lines 332-335). It never clears the old segment payload when the latest edit intentionally switches back to flat-text semantics (`new_seg_texts=None`).

Redo consumes that field directly: `_apply_box_edit_delta()` selects `delta.new_seg_texts` for forward replay (`ui/kernels/undo_kernel.py:595-598`) and rejects it when its length no longer matches the live box's segment count (`ui/kernels/undo_kernel.py:617-627`), before passing it to `inject_box()` (`ui/kernels/undo_kernel.py:628-632`).

**Failure case:** two same-box/same-source edits fall inside the coalescing window. The first records a segment list; the second produces a flat edit with `new_seg_texts=None` (for example, after a structural/segment-count transition). The coalesced delta retains the earlier list. Redo then either fails the segment-count guard or replays the earlier segmentation rather than the latest edit's intended flat payload.

**Recommendation:** assign `prev_delta.new_seg_texts = delta.new_seg_texts` on every coalescing update, including `None`. Add tests for list→None and None→list coalescing, then Undo/Redo across segment-count changes.

### P2 — `iter_graphemes()` is not a complete Unicode grapheme segmenter — SOURCE-OBSERVED

The implementation treats combining categories, variation selectors, emoji skin modifiers, regional-indicator pairs, and ZWJ sequences specially (`core/word_wrap.py:64-106`). It does not implement the Unicode grapheme-conjunct rule for Indic consonant/virama sequences (GB9c); a common conjunct such as Devanagari `क्ष` (KA + VIRAMA + SSA, without ZWJ) is split into separate clusters because the virama is attached to the first consonant and the following consonant starts a new cluster.

Those clusters become individual wrap tokens (`core/word_wrap.py:136-160`). For over-width content, fallback candidates are collected between tokens and can be selected as hard-wrap boundaries (`core/word_wrap.py:216-251`, `295-327`). The result can insert a line break inside a rendered conjunct, despite the function's stated grapheme-preservation contract.

**Impact:** non-Japanese text containing Indic conjuncts can be visually broken by Auto Word Wrap. This is not limited to malformed input; the sequence is ordinary Unicode text.

**Recommendation:** either use a maintained UAX #29 implementation or explicitly narrow the contract and implement the additional grapheme-break rules needed for supported scripts. Add conjunct, emoji tag-sequence, prepend, and regional-indicator-run tests using a reference grapheme-break implementation.

### P2 — Malformed explicit v2 command IDs silently fall back to command ID 0 — SOURCE-OBSERVED

`StoryDocument.from_v2_text()` accepts any header containing `#`, splits it once, and uses `_INV_CMD_MAP.get(cmd_name, 0)` whenever the suffix is not all digits (`core/story_ast.py:1186-1190`). Thus an unrecognized/malformed header such as `mystery#oops` is accepted as a record with `cmd_name="mystery"` and `cmd_id=0`, instead of raising a parse error. `Record.render_v2()` will serialize that record back as `mystery#0` (`core/story_ast.py:238-254`), and `to_binary()` writes the numeric ID directly (`core/story_ast.py:1132-1158`).

**Impact:** a damaged or hand-edited raw-v2 command header can be reinterpreted as command #0 (a real command) and survive validation/round-trip as a different binary command, rather than failing closed. The separate `cmd_123` form already provides an explicit numeric unknown-command representation.

**Recommendation:** reject a non-numeric suffix after an explicit `#`; preserve unknown numeric IDs through `cmd_N` or a validated `name#N` form only. Add malformed suffix cases for both known and unknown names.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- **LOW — Atomic-write retry policy retries permanent filesystem errors — SOURCE-OBSERVED.** `write_atomic_encoded()` retries every `PermissionError` or `OSError` five times with exponential sleeps (`core/text_encoding.py:209-221`), although the comment describes Windows sharing/lock contention. Errors such as a full disk, invalid path, or non-transient access denial are unlikely to improve after retry; they incur the full delay before reporting the same failure. Restrict retries to known transient Windows sharing/lock codes and fail other errors immediately. Keep the final cleanup of the temporary file.

## 3. OPINI / KRITIK / SARAN (OPINION)

- **The AST's explicit record-ownership model is a sound foundation.** `_get_box_owned_record_indices()` distinguishes voice records from interstitial staging commands, while `_get_box_record_span()` and the structural mutation methods use record UIDs rather than treating every record between two text segments as owned (`core/story_ast.py:491-532`, `886-1004`, `1006-1073`). Preserve that distinction; close the snapshot completeness gap rather than reverting to span-only deletion.

- **The binary/v2 empty-argument contract is unusually careful.** `escape_arg()`/`unescape_arg()` distinguish the empty sentinel `\\e`, a literal backslash sequence, and the binary single-space sentinel; the existing `test_stab_w1_04_v2_empty_and_inject_contract.py` probes empty, whitespace-only, control, and literal-`\\n` cases. Keep these formats separate and continue testing binary→v2→binary with exact argument/category parity.

- **Raw-text reconciliation correctly prefers ambiguity over guessing.** `resolve_raw_text_snapshot()` excludes synthetic continuation boxes, locks exact matches first, and fails closed for ambiguous duplicate structural candidates (`core/raw_text_snapshot.py:165-309`). That policy is preferable to ordinal fallback after edits/reorders. Extend its tests around real multi-segment voice ownership and continuation movement, but do not weaken the fail-closed remap.

- **Build a compact property-based matrix around operation sequences, not only isolated helpers.** The highest-value combinations are: multi-segment boxes with in-box voice cues → replace/delete/undo; insert continuation → move/interpose peer box → revert; coalesced segment-aware edits with `None` transitions → undo/redo; Unicode grapheme boundaries → wrap/unwrap; and malformed `name#id` headers → parse/serialize/binary. Assert record UID ownership, binary bytes, projected boxes, and dirty/undo state after every step. Keep NGUI seam cases (`[color=...]`, `[c]`, ruby, placeholders) in the same corpus so tag balancing and text segmentation are exercised together.
