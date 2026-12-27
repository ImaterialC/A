# Implementation Plan — `v1.6.0` Batch B: Core AST, Media, Wrap, Bundle IO & CAT ADV (Segments 6–7)

- **Branch / Worktree:** Continue on existing `release/v160-audit-remediation` (`D:\Misora-Editor-v160`) immediately on top of Batch A's local checkpoint commit.
- **Testing Mode:** **NO test authoring, NO full test run, NO push, NO N-4 index regen in this batch.** Run ONLY BOM-safe UTF-8-SIG compile on touched files + fresh-process Rule 22 check, then create **1 local checkpoint commit** (`fix(v1.6.0): batch B — Core AST, media, wrap, bundle IO & CAT ADV`).

---

## 1. Exact File Scope (12 Files Only)

1. `core/adv_edits.py`
2. `core/adv_commands.py`
3. `ui/adv_inspector.py`
4. `ui/dialogue_ruler.py`
5. `core/story_ast.py`
6. `core/script_codec.py`
7. `core/ngui_tags.py`
8. `core/word_wrap.py`
9. `core/bundle_io.py`
10. `core/monobehaviour_io.py`
11. `core/subtitle_codec.py`
12. `core/text_encoding.py`

*(Zero edits to `misora.py`, `core/xuat_*`, `core/mtl_*`, `core/search_engine.py`, `core/logger.py`, or `Audit_2026-12-27/`.)*

---

## 2. Detailed Line-Level Changes & Invariants

### B1. CAT ADV Track (`Seg 6` — `core/adv_edits.py`, `core/adv_commands.py`, `ui/adv_inspector.py`, `ui/dialogue_ruler.py`)
- **`core/adv_edits.py:_ownership()` (`F-01` / `B4`, P2/BLOCK, `:154-173`):**
  - `build_artificial_box_descriptors()` emits `record_idx` in physical `doc.records` coordinates, whereas `active` is compacted (tombstones removed).
  - Resolve each descriptor record via `rec = doc.records[d["record_idx"]]` (bounds-checked), then resolve its active position via `pos = positions.get(rec.uid)`. Verify `pos is not None` and check predecessor/adjacency via `active[pos - 1]` (NOT `active[d["record_idx"]]`!). Apply the exact same physical-to-UID-to-active translation for `breakers`.
- **`core/adv_edits.py:prepare_local_override()` (`B3`, P2, `:563-566`):**
  - Assert that the live neighbors of each inserted record UID match the planned `spec[6]` / `spec[7]` neighbors (fail closed with `ValueError` on stale gaps so un-undoable deltas can never be emitted).
- **`core/adv_commands.py` (`B8`, P3, `:302`):**
  - Sort snapshot rows in script order (`tuple(sorted(current.values()))` by row index) when constructing `SegmentAdvState` so details panes always list active setters chronologically.
- **`ui/adv_inspector.py` (`B1`, `B5`, `L3`, `O4`, P2):**
  - `ruler_help()` (`:70`): check parsed boolean value `(v is not None and v.value is True)` instead of dataclass truthiness `s.get(WINDOW_VISIBLE)` so `41 WINDOW_VISIBLE false` does NOT claim visibility is known! (Optionally note `"Window hidden"` when explicitly `False`.)
  - `_context()` (`:413`): guard `None` path identically to `refresh()` (`Path(p).resolve() if p else None`), avoiding `TypeError` on unsaved documents.
  - `_apply()` (`:556-559`): re-check `self._context() == self.edit_context` before delegating to host `_apply_native_adv`.
  - `_on_destroy()` (`:233-238`): wrap `trace_remove` in `try/except tk.TclError: pass`.
- **`ui/dialogue_ruler.py` (`B6`, `L5`, P2/P3):**
  - Guard `draw_calibrated_ruler()` (`:28, 58-59`) with early return if `result.profile_id != "s23-normal"` or `cap not in positions` (never `KeyError` on foreign profiles).
  - Add vertical overlap check (`box[1] < b[3] + 2 and box[3] + 2 > b[1]`) at `:68-69` so top-anchored decade labels are not hidden by vertically disjoint cursors.

### B2. Core AST (`Seg 7` — `core/story_ast.py`)
- **Fix mid-box voice cue ownership (`S7-02`, P1, `:361-398, 478-496, 958-959`):**
  - Add `extra_voice_records: List[Record] = field(default_factory=list)` on `DialogueBox` (default empty so all existing constructors/tests stay 100% compatible).
  - In `_rebuild_boxes()`: when a `voice` cue (`cmd_name == "voice"` / `cmd_id == 9`) arrives while `cur` is an active box and is followed by another segment of the same box (no breaker in between), attach that voice record to `cur.extra_voice_records` (and clear `cur_voice_rec` once consumed) instead of letting it sit orphaned in the stream.
  - Include `extra_voice_records` in `_get_box_owned_record_indices()` / `_get_box_record_span()` so `delete_boxes()` and `move_box()` own and move/remove mid-box voice cues cleanly instead of re-attributing them to the next speaker!
- **Fix `break_char` election (`S7-03`, P1, `:370-376`):**
  - Restrict the physical-break counter (`BREAK_RE`) to text commands (`rec.cmd_name in DEFAULT_TEXT_CMDS`) instead of scanning all arguments of all metadata/filename records (`log#1`, paths, etc.) so metadata newlines cannot outvote literal-`\n` dialogue scripts!
- **Protect PA-04 synthetic breakers from `_collapse_duplicate_breakers` (`S7-23`, P2, `:522-538`):**
  - Never collapse/drop any breaker record carrying `getattr(rec, "_pa04_owner_uid", None) is not None` or an original breaker immediately adjacent to a PA-04-owned synthetic breaker!
- **Fix `BoxSnapshot.raw_breaks` silent edit drop (`S7-06`, P2, `:767-772`):**
  - In `_records_from_snapshot()`: use `rb` ONLY to extract break style (trailing/internal break delimiter), NEVER to substitute old raw text over `seg_texts[k]`! (Wait: carefully preserve exact round-trip when `seg_texts[k]` equals `rb` stripped of breaks; if `seg_texts[k]` changed, inject the new text with the break style rather than ignoring `seg_texts[k]`!)
- **Fix `insert_box` on box-less doc with `end#125` (`S7-07`, P2, `:817-819`):**
  - When `not self.boxes`, insert before the first active `cmd_id == 125` record if present (append only if none).
- **Fix `move_box` half-move data loss (`S7-08`, P2, `:1021-1033`):**
  - Snapshot `records` and `removed_records` at entry to `move_box()`; if `not dest_box_in_doc`, restore the snapshot, rebuild boxes, and `raise RuntimeError("move_box destination lost after rebuild")` instead of silently returning with deleted records.
- **Fix v2 parser unknown header & `\b64:` (`S7-09`, `S7-10`, P2, `:188-189, 1163-1169`):**
  - Wrap `base64.b64decode(s[5:], validate=True)` in `try/except (binascii.Error, ValueError)` and raise `ValueError("Invalid \\b64 arg")`.
  - Keep existing `from_v2_text` valid-command handling intact; for unknown non-numeric command names that are NOT in `_INV_CMD_MAP`, do NOT silently coerce to `cmd_id == 0` (`fade`, which is both a breaker and title metadata!) — raise `ValueError(f"Unknown v2 command: {cmd_name!r}")` (verify no existing v2 test relies on arbitrary unknown command names mapping to 0; if any test constructs synthetic unknown names, map to non-breaker sentinel `-1` or check tests first in Batch B before choosing).

### B3. Script Codec (`Seg 7` — `core/script_codec.py`)
- **CRITICAL — Sparse CSIF fail-closed on vanished UID (`S7-01` Qwen, P1, `:536-545`):**
  - When applying a sparse CSIF block whose captured primary `uid` is no longer any box's first segment (e.g. merged by an earlier speaker change), do NOT silently fall back to `curr_idx = orig_idx`! Raise `ValueError("Sparse target box UID vanished after earlier edit; aborting apply")` so the existing snapshot rollback (`:624-631`) restores the document cleanly instead of overwriting the wrong box!
- **Allow CSIF metadata creation on metadata-free ADV docs (`S7-01` GPT / `S7-B2`, P2, `:512-518`):**
  - Gate on `apply_metadata and not result.metadata.is_empty() and callable(getattr(doc, "set_metadata", None))` (and `getattr(doc, "supports_metadata", True)` if non-ADV docs set it `False`) instead of requiring `doc.has_metadata()` to already be True.
- **Reject typo'd `@@!` metadata headers (`S7-B3`, BLOCK, `:237-290`):**
  - In `_parse_csif()`: if a header line starts with `@@!` and does NOT match `META_HEADER_RE`, raise `ValueError(f"Unknown metadata header: {line!r}")` instead of silently turning `!titel` into a dialogue speaker!

### B4. NGUI Tags & Word Wrap (`Seg 7` — `core/ngui_tags.py`, `core/word_wrap.py`)
- **Make `[color=...]`/`[/color]` and `[c]RRGGBB[/c]` atomic zero-width tokens (`S7-04` GPT, `S7-12` Qwen, P2):**
  - Add `\[color=[^\]\r\n]*\]|\[/color\]` and `\[c\][0-9a-fA-F]{6,8}\[/c\]` to `NGUI_TAG_RE` and `NGUI_TOKEN_RE` in `core/ngui_tags.py` (single source of truth), and handle `[color=...]` / `[/color]` in `_advance_tag_stack()` (`core/word_wrap.py:378-397`).
  - In `core/word_wrap.py`: emit unmatched `[rub:[^\]]*]` / `[/rub]` as atomic zero-width tokens so multi-line ruby spans (`S7-13`) can never be split mid-tag!
- **UAX #29 regional-indicator flag emoji pairing (`S7-05` GPT, P2, `core/word_wrap.py:49-85`):**
  - In `iter_graphemes()`: pair consecutive regional indicators (`0x1F1E6 <= cp <= 0x1F1FF`) in 2-codepoint pairs so `🇯🇵` stays a single grapheme cluster instead of splitting into `['🇯', '🇵']`.
- **`TagMasker` adjacent-marker ID scan (`S7-14` Qwen, P2, `core/ngui_tags.py:135-140`):**
  - Scan existing marker IDs with a lookahead pattern `(?=(__\s*[Mm]_\s*(\d+)\s*__))` so adjacent `__M_0__M_1__` registers BOTH ID `0` and ID `1`! *(Note: generic MTL `unmask()` strict marker-count/order verification will be added in Batch C alongside `core/mtl_engine.py`.)*

### B5. Bundle IO, Subtitle Codec & Text Encoding (`Seg 7` — `core/bundle_io.py`, `core/monobehaviour_io.py`, `core/subtitle_codec.py`, `core/text_encoding.py`)
- **External deletion fingerprint guard (`S7-03` GPT, P2, `core/bundle_io.py:115-121`):**
  - When `source_fingerprint` is provided to `replace_file_with_retry()`, require `out_path.is_file()` on every attempt — if the original file was deleted externally, raise `BundleIOError("Target bundle was deleted externally before save")` instead of silently recreating it!
- **Collision-safe backup filenames (`S7-07` GPT / `S7-19` Qwen, P2, `core/bundle_io.py:524-530` & `core/monobehaviour_io.py:424-430`):**
  - Include microsecond + counter/hex uniqueness (or `make_collision_resistant_backup_path`) and never overwrite an existing `.bak` file during rapid saves within 1 second.
- **Poison flag on failed rollback (`S7-17`, P2, `bundle_io.py:534-540`, `monobehaviour_io.py:245-257`) & strict `verify_tree_fn` (`S7-20`, `monobehaviour_io.py:394-395`):**
  - Log/append `"in-memory rollback failed; reload required"` if rollback itself raises, and treat any non-`True` verifier return (`verdict is not True` when verifier returns a value, or `if verdict is False or (verdict is not None and not verdict)`) cleanly without breaking existing verifiers that return `None` on success! *(Check existing `verify_tree_fn` callers — some may return `None` or `True`! Keep `None` accepted if callers return `None`, while rejecting `0`/`""`/`False`.)*
- **Subtitle codec fixes (`S7-02`, `S7-04`, `S7-06`, P2, `core/subtitle_codec.py`):**
  - `parse_subtitle_json()` (`:230-231`): enforce `type(schema_ver) is int and schema_ver == SUBTITLE_SCHEMA_VERSION` (reject `True`/`False`).
  - `parse_srt()` (`:151`): split SRT blocks anchored on timecode lines (`\d{2}:\d{2}:\d{2}[,\.]\d{3}\s*-->\s*...`) instead of `re.split(r"\n{2,}", ...)` so cues containing blank lines round-trip cleanly!
  - `parse_subtitle_prompt_script()` (`:324-336`): strip only the exact single separator blank line emitted between cues (not *all* trailing newlines!) so `row.text = "x\n"` round-trips losslessly, and require the `[... -> ...]` timecode bracket on cue headers when parsing multi-line cues so literal `#2` inside cue text doesn't split cues (preserve existing backward compatibility if any test uses bare `#1` headers — check `tests/test_sub01_subtitle_model_and_codecs.py` before tightening header regex!).
- **Double-BOM fix (`S7-22`, P2, `core/text_encoding.py:encode_with_metadata`):**
  - Exclude `"utf-8-sig"` from the manual UTF-8 BOM prepend branch so `encoding="utf-8-sig", has_bom=True` emits exactly ONE BOM (`b"\xef\xbb\xbf"`), never two!

---

## 3. End-of-Batch Check (Fast Only — No Full Tests Yet)
1. BOM-safe UTF-8-SIG in-memory compile on all 12 modified `.py` files (`py -3.12 -B -W error::SyntaxWarning`).
2. Fresh-process Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`).
3. Verify `0` new `.pyc` files and create local checkpoint commit: `git commit -m "fix(v1.6.0): batch B — Core AST, media, wrap, bundle IO & CAT ADV"` (DO NOT push).
