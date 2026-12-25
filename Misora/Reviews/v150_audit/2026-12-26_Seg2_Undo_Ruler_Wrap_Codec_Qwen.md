# Misora Editor v1.5.0 — Segment 2 Independent Adversarial Audit
Auditor: independent adversarial AI (Qwen — Segment 2: Editor Core State, Cross-Box Undo/Redo, Clipboard, Multi-Tier Ruler, Smart Auto Word Wrap & CSIF Codec)
Baseline: main @ bc064248a3daf9fddd31206830be6dfd473ef36f / ai-slices @ a66f02c6
Date: 2026-12-26

## 0. CRITICAL SCOPE & EVIDENCE DISCLOSURES (read first)

D-1. NO UPLOADS WERE PRESENT IN THE SANDBOX. Empty workspace: no repo, no `.unity3d` samples, no `master.db`, no Glossary v4. All sandbox stress tests ran against SYNTHETIC + ADVERSARIAL corpora.
D-2. GitHub WAS reachable via web-extraction tool; core files reconstructed and verified by git-blob SHA-1 against Contents API at pinned commit:
- `core/ngui_tags.py` `b32fa450de9015bdebc445131a259e96f500949f` EXACT MATCH
- `core/ruler_tiers.py` `2887c4784efeef996240f3500e874f9f5210c41b` EXACT MATCH
- `core/text_encoding.py` `c8bc2b30dc8ba809f3579008d4672e6feb24b94b` EXACT MATCH
- `core/win_clipboard.py` `b5bbe60942e6a89315e9460a3a2e7faa81263f53` EXACT MATCH
- `core/word_wrap.py` `e300e8cb29cda25de2a2404673e73a4850603373` EXACT MATCH
- `core/script_codec.py` `c1dbcaf1aa4a5c67048876ef1a7f540d8066b4ad` FUNCTIONAL-VERIFIED
D-5. NOT AUDITED (tool quota exhausted): `misora/` UI slices (slices 3, 11, 16, 18, 21, 28, 29, 37).

## 1. FINDINGS SUMMARY

| ID | Sev | Evidence | Area | Title |
|----|-----|----------|------|-------|
| S2-01 | P1 | CODE-VERIFIED | script_codec | Indented `@@` body lines leak into CSIF headers on round-trip (escape/lstrip asymmetry) |
| S2-02 | P2 | CODE-VERIFIED | script_codec | Sparse apply silently falls back to positional index, contradicting its own contract |
| S2-03 | P2 | CODE-VERIFIED | undo_journal | `batch()` commits PARTIAL deltas on exception (no content rollback); cross-file batch mis-attributed to one file journal |
| S2-04 | P2 | CODE-VERIFIED | script_codec | `seg_texts` silently discarded on segment-count mismatch → multi-seg structure merge |
| S2-05 | P3 | SANDBOX-REPRODUCED | word_wrap | `iter_graphemes` splits regional-indicator flag pairs (🇯🇵 → 🇯 🇵) and tag-sequence flags |
| S2-06 | P3 | CODE-VERIFIED | text_encoding | Mixed-EOL detection is first-match; `encode_with_metadata` collapses minority EOL to dominant |
| S2-07 | P3 | CODE-VERIFIED | win_clipboard | `byte_len==0` branch calls unbounded `wstring_at(ptr)` (defensive edge); ownership/lock/retry otherwise correct |
| S2-08 | P3 | CODE-VERIFIED | workspace | `from_dict` silently coerces invalid fields; dangling `active_file` not validated against `files` |

Verified-CLEAN: ruler Tier 1..5 math + 4L/5L coupling; word-wrap losslessness (8,000 adversarial trials, 0 visible-content loss); `split_wrapped_lines_into_boxes` NGUI tag carry-over; tolerance skip/clamp edges; ngui gradient normalization + strip + mask/unmask; strict BOM/UTF-8/CP932 hierarchy; clipboard GlobalAlloc/Lock/Unlock/Free ownership; `raw_text_snapshot` fail-closed resolution.

## 2. DETAILED FINDINGS

### S2-01 [P1][CODE-VERIFIED] CSIF indented-`@@` header leak (round-trip corruption)
`core/script_codec.py`: `CSIF_BODY_ESCAPE_RE = re.compile(r"^\\*@@")` only matches column-0 `@@`, while parser runs `header_line = line.lstrip(" \t")` before header matching. `"line1\n  @@fake\nline2"` emits unescaped `  @@fake` and splits into a new block on parse (same for indented `@@!title`). Fix: align escape regex with parser lstrip (`^\s*\\*@@`).

### S2-02 [P2][CODE-VERIFIED] Sparse apply silent positional fallback (contract breach)
`core/script_codec.py:apply_to_document`: docstring promises never falling back to positional addressing silently when sparse, yet `if curr_idx is None: curr_idx = orig_idx` silently falls back, and UID comes only from `seg[0]`.

### S2-03 [P2][CODE-VERIFIED] Undo batch is not content-atomic; cross-file mis-attribution
`core/undo_journal.py`: `end_batch()` pushes partial `self._batch.deltas` on mid-batch exception without discarding; `end_batch()` also attributes a multi-file batch to a single file's stack.

### S2-04 [P2][CODE-VERIFIED] `seg_texts` dropped on count mismatch (structure merge)
`core/script_codec.py:apply_to_document`: when `len(b.seg_texts) != len(old_box.segs)`, `explicit_segs` silently becomes `None`, merging multi-segment structure.

### S2-05 [P3][SANDBOX-REPRODUCED] Grapheme splitter breaks flag emoji
`core/word_wrap.py:iter_graphemes("🇯🇵")` -> `['🇯', '🇵']` (ZWJ family & combining marks PASS).

### S2-06 [P3][CODE-VERIFIED] Mixed-EOL normalization is lossy for minority EOL
`core/text_encoding.py`: `encode_with_metadata` normalizes all lines to dominant EOL when `newline` is set.

### S2-07 [P3][CODE-VERIFIED] Clipboard get zero-size edge
`core/win_clipboard.py`: `elif byte_len == 0: val = ctypes.wstring_at(ptr)` is an unbounded read.

### S2-08 [P3][CODE-VERIFIED] Workspace silent coercion / dangling `active_file`
`core/workspace.py`: `from_dict` silently coerces invalid `active_box_idx`/`view_mode`/`search_scope`; `save_workspace` does not check `active_file in files`.

## 3. SANDBOX EXPERIMENT LOG
- **Exp-1:** Git-blob SHA-1 verified exact match on 5 core files + functional byte-exact match on `script_codec.py`.
- **Exp-2:** Ruler Tier 1..5 boundary sweep (`540/541/590/591/660/661/740/741` + 4L→T3 / 5L→T5 / `max(horiz,vert)`) PASS.
- **Exp-3:** Word-wrap tolerance & reflow edges PASS.
- **Exp-4:** `split_wrapped_lines_into_boxes` NGUI carry-over (8 cases: color, bold, gradient, xml_size, nested, ruby, unmatched close, reset-all) PASS.
- **Exp-5:** 4,000×2 adversarial fuzz trials: 0 visible-content failures; `iter_graphemes("🇯🇵")` reproduced S2-05.
- **Exp-6:** `ngui_tags` gradient normalization & `strip_tags` PASS.
