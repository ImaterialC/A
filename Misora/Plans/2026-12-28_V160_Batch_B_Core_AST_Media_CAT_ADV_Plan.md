# Tempered Execution Plan — `v1.6.0` Batch B: Core AST, Media, Wrap, Bundle IO & CAT ADV (Segments 6–7)

- **Status:** TEMPERED & EXECUTION-READY (v2 — Contract-Checked Against `DEC-07`/`DEC-08`/`DEC-17`/`DEF-01` & Existing Test Suites)
- **Branch / Worktree:** Continue on `release/v160-audit-remediation` (`D:\Misora-Editor-v160`) right on top of Batch A's local checkpoint commit.
- **Batch Rules:** Production fixes ONLY. NO test authoring, NO full test run, NO `__init__.py` bump, NO `Audit_2026-12-27/` deletion, NO N-4 regen, NO push. End with BOM-safe compile + fresh-process Rule 22 + 1 local checkpoint commit `fix(v1.6.0): batch B — Core AST, media, wrap, bundle IO & CAT ADV`.

---

## 1. Exact File Scope (12 Files)
`core/adv_edits.py`, `core/adv_commands.py`, `ui/adv_inspector.py`, `ui/dialogue_ruler.py`, `core/story_ast.py`, `core/script_codec.py`, `core/ngui_tags.py`, `core/word_wrap.py`, `core/bundle_io.py`, `core/monobehaviour_io.py`, `core/subtitle_codec.py`, `core/text_encoding.py`.

---

## 2. Surgical Line-by-Line Specifications & Existing-Test Guardrails

### B1. CAT ADV Track (`Seg 6` — `core/adv_edits.py`, `core/adv_commands.py`, `ui/adv_inspector.py`, `ui/dialogue_ruler.py`)
1. **`core/adv_edits.py:_ownership()` (`F-01` / `B4`, P2/BLOCK, `:154-173`):**
   - `build_artificial_box_descriptors()` outputs `d["record_idx"]` and `b["record_idx"]` in **physical `doc.records` coordinates**, while `active = [r for r in doc.records if r.uid not in doc.removed_records]` is compacted.
   - Replace `active[d["record_idx"]] is not doc.records[d["record_idx"]]` with:
     1. Bounds-check `0 <= idx < len(doc.records)`.
     2. Fetch `rec = doc.records[idx]`, resolve active position `pos = positions.get(rec.uid)`.
     3. Require `pos is not None` and `active[pos] is rec`.
     4. For predecessor/adjacency checks, index `active[pos - 1]` (using `pos`, NEVER physical `idx`!).
     5. Apply the identical physical -> `rec` -> `positions[rec.uid]` translation for `breakers`.
2. **`core/adv_edits.py:prepare_local_override()` (`B3`, P2, `:563-566`):**
   - After splicing and proving, assert that for every `(pos, uid, ..., prev_uid, next_uid)` spec in `specs`, the live neighbors of `uid` in the resulting record sequence match `prev_uid` and `next_uid`; raise `ValueError("Stale local override gap")` if mutated between plan and commit.
3. **`core/adv_commands.py` (`B8`, P3, `:302`):**
   - Order snapshot entries in script order (`tuple(sorted(current.values(), key=lambda s: s.row_index))` or equivalent sort field on `AdvSetting`) when building `SegmentAdvState`.
4. **`ui/adv_inspector.py` (`B1`, `B5`, `L3`, `O4`, P2):**
   - `ruler_help()` (`:70`): replace `if not any(s.get(WINDOW_VISIBLE) for s in state.segments):` with:
     ```python
     vis_settings = [s.get(WINDOW_VISIBLE) for s in state.segments]
     if any(v is not None and v.value is False for v in vis_settings):
         rows.append("Window hidden")
     elif not any(v is not None and v.value is True for v in vis_settings):
         rows.append("Visibility unknown")
     ```
   - `_context()` (`:413`): guard `None` path identically to `refresh()` (`raw_p = self.app.current_file_path; path = Path(raw_p).resolve() if raw_p else None`), caching resolved path on `(raw_p)` if appropriate to reduce syscalls.
   - `_apply()` (`:556-559`): add `and self._context() == self.edit_context` before delegating to host `_apply_native_adv`.
   - `_on_destroy()` (`:233-238`): wrap `trace_remove` in `try/except tk.TclError: pass`.
5. **`ui/dialogue_ruler.py` (`B6`, `L5`, P2/P3):**
   - At top of `draw_calibrated_ruler()`: early-return if `getattr(result, "profile_id", None) != "s23-normal"` or `cap not in positions` (guard `positions.get(digits)` / `tiers.get(digits)`).
   - At `:68-69` label-overlap check: include vertical overlap `(box[0] < b[2] + 2 and box[2] + 2 > b[0] and box[1] < b[3] + 2 and box[3] + 2 > b[1])`.

### B2. Core AST (`Seg 7` — `core/story_ast.py`)
1. **Mid-box voice cue ownership (`S7-02`, P1, `:361-398, 478-496, 958-959`):**
   - Add `extra_voice_records: List[Record] = field(default_factory=list)` to `Box` (default empty -> 100% backward compatible).
   - In `_rebuild_boxes()`: when a `voice` record (`cmd_id == 9` / `cmd_name == "voice"`) appears while `cur` is already an active box, hold it as `pending_mid_voice`; if the next printable segment extends `cur` (same speaker, no breaker), append `pending_mid_voice` to `cur.extra_voice_records` (and clear `cur_voice_rec` so it does NOT leak to the next box!). If a breaker or speaker-change arrives instead, let it remain `cur_voice_rec` for the next box as before!
   - Update `_get_box_owned_record_indices()` (and `_get_box_record_span()` if applicable) to include `id(v)` / `v.uid` for every `v in box.extra_voice_records` so `delete_boxes()` removes and `move_box()` moves mid-box voice cues cleanly!
2. **`break_char` election (`S7-03`, P1, `:370-376`):**
   - Count physical breaks (`BREAK_RE`) ONLY inside `rec.cmd_name in DEFAULT_TEXT_CMDS` (matching how literal `\\n` is counted for dialogue text, NOT scanning metadata `log#1`, bg/voice filenames, etc.) so metadata newlines never flip a literal-`\n` script into physical LF!
   - **Existing-test guardrail:** Check `tests/test_stab_w1_04_v2_empty_and_inject_contract.py` & `tests/test_p3_s03_binary_v2.py` to make sure empty/metadata-only docs still default `break_char` to `"\\n"` or `"\n"` as expected when both counts are 0!
3. **Protect PA-04 synthetic breakers from `_collapse_duplicate_breakers` (`S7-23`, P2, `:522-538`):**
   - In `_collapse_duplicate_breakers()`: skip dropping any record where `getattr(rec, "_pa04_owner_uid", None) is not None`, AND skip dropping an original breaker when the adjacent duplicate carries `_pa04_owner_uid`.
4. **Fix `BoxSnapshot.raw_breaks` silent edit drop (`S7-06`, P2, `:767-772`):**
   - In `_records_from_snapshot()`: if `rb` is a pure break token (or matches `seg_texts[k]` after stripping breaks), preserve exact raw round-trip; if `seg_texts[k]` differs from `rb`'s clean text, apply `seg_texts[k]` using the break style derived from `rb` (or `self.break_char`) instead of silently overwriting `seg_texts[k]` with stale `rb`!
5. **Fix `insert_box` on box-less doc with `end#125` (`S7-07`, P2, `:817-819`):**
   - When `not self.boxes`: find the first active record with `cmd_id == 125`; if found, insert before it, else append.
6. **Fix `move_box` half-move loss (`S7-08`, P2, `:1021-1033`):**
   - Snapshot `prev_records = list(self.records)` and `prev_removed = set(self.removed_records)` before mutating; if `not dest_box_in_doc`, restore both, call `self._rebuild_boxes()`, and `raise RuntimeError("move_box destination lost after rebuild")`.
7. **Fix v2 `\b64:` crash & unknown header coercion (`S7-09`, `S7-10`, P2, `:188-189, 1163-1169`):**
   - Wrap `base64.b64decode(s[5:], validate=True)` in `try/except (binascii.Error, ValueError) as exc: raise ValueError("Invalid \\b64 arg") from exc`.
   - **Existing-test guardrail for `S7-09`:** Check `tests/` read-only for `from_v2_text` unknown-command tests (`unknown_cmd`, `cmd_999`, etc.) before changing `:1169`! Known numeric syntax (`cmd_999` or `foo#999`) MUST keep working. Only bare non-numeric typos not in `_INV_CMD_MAP` should avoid silently mapping to `cmd_id == 0` (`fade` breaker/title) — either map to `-1` (non-breaker, non-metadata) or raise `ValueError` if no test expects bare unknown names to succeed.

### B3. Script Codec (`Seg 7` — `core/script_codec.py`)
1. **CRITICAL — Sparse CSIF fail-closed on vanished UID (`S7-01` Qwen, P1, `:536-545`):**
   - When applying sparse blocks (`result.is_sparse` / explicit `#N`), if captured primary `uid` is no longer matched by any box's primary UID (e.g. merged by an earlier block's speaker change):
     - First check if `uid` still exists inside a box's segments; if vanished/merged, **raise `ValueError(f"Sparse target block #{block.index} UID vanished (box merged); aborting apply")`** so the outer deepcopy rollback (`:624-631`) restores the untouched document cleanly! NEVER silently fall back to `curr_idx = orig_idx`!
2. **CSIF metadata creation on metadata-free ADV docs (`S7-01` GPT / `S7-B2`, P2, `:512-518`):**
   - Replace `and doc.has_metadata()` with `and callable(getattr(doc, "set_metadata", None)) and getattr(doc, "supports_metadata", True)` so importing `@@!title` / `@@!subtitle` / `@@!summary` into a metadata-free `StoryDocument` creates the records cleanly (while non-ADV docs with `supports_metadata=False` remain skipped).
3. **Reject typo'd `@@!` metadata headers (`S7-B3`, BLOCK, `:237-290`):**
   - In `_parse_csif()`: if a header starts with `@@!` and does NOT match `META_HEADER_RE`, raise `ValueError(f"Unknown metadata header: {line!r}")` instead of treating `!titel` as a dialogue speaker.

### B4. NGUI Tags & Word Wrap (`Seg 7` — `core/ngui_tags.py`, `core/word_wrap.py`)
1. **Atomic `[color=...]`/`[/color]` & `[c]RRGGBB[/c]` (`S7-04` GPT, `S7-12` Qwen, P2):**
   - Add `\[color=[^\]\r\n]*\]|\[/color\]` and `\[c\][0-9a-fA-F]{6,8}\[/c\]` to `NGUI_TAG_RE` and `NGUI_TOKEN_RE` in `core/ngui_tags.py`.
   - Update `_advance_tag_stack()` (`core/word_wrap.py:378-397`) to push/pop `[color=...]` / `[/color]` cleanly.
   - Emit unmatched `[rub:[^\]\r\n]*]` and `[/rub]` as atomic zero-width tokens in `_tokenize_line()` so multi-line ruby markup (`S7-13`) is never split mid-tag!
2. **UAX #29 regional-indicator flag emoji pairing (`S7-05` GPT, P2, `core/word_wrap.py:49-85`):**
   - In `iter_graphemes()`: track consecutive regional indicators (`0x1F1E6 <= ord(ch) <= 0x1F1FF`); pair odd-count preceding RI with the next RI so `🇯🇵` stays 1 grapheme cluster (and `🇯🇵🇺🇸` splits cleanly into `['🇯🇵', '🇺🇸']`).
3. **`TagMasker` adjacent-marker ID scan (`S7-14` Qwen, P2, `core/ngui_tags.py:135-140`):**
   - Use lookahead `re.compile(r"(?=(__\s*[Mm]_\s*(\d+)\s*__))")` when collecting existing marker IDs so `__M_0__M_1__` reserves both `0` and `1`!

### B5. Bundle IO, Subtitle Codec & Text Encoding (`Seg 7`)
1. **`core/bundle_io.py` (`S7-03`, `S7-07`, `S7-17`, P2):**
   - In `replace_file_with_retry()` (`:115-121`): when `source_fingerprint` is provided, if `not out_path.is_file()`, raise `BundleIOError(f"Target bundle '{out_path.name}' was deleted externally before save")` instead of silently recreating the deleted file!
   - Collision-safe backups (`:524-530` & `core/monobehaviour_io.py:424-430`): format timestamp with `%Y%m%d_%H%M%S_%f` + monotonic counter loop checking `not candidate.exists()` (never overwrite an existing `.bak` within 1 second!).
   - On rollback failure inside `save_bundle_story` (`:534-540`) and `_rollback_target` (`core/monobehaviour_io.py:245-257`): mark `env._misora_poisoned = True` (best-effort `setattr`) and include `"in-memory rollback failed; reload required"` in the raised `BundleIOError`.
   - In `core/monobehaviour_io.py:394-395`: reject any falsy non-`None` return from `verify_tree_fn` (`if verdict is not None and not verdict:`) so `0`/`""`/`False` fail closed while verifiers returning `None` or `True` keep working.
2. **`core/subtitle_codec.py` (`S7-02`, `S7-04`, `S7-06`, P2):**
   - `parse_subtitle_json()` (`:230-231`): require `type(schema_ver) is int and schema_ver == SUBTITLE_SCHEMA_VERSION` (reject `True`/`False`).
   - `parse_srt()` (`:151`): parse blocks anchored on timecode lines (`-->`) instead of splitting blindly on `\n{2,}`, so cues containing blank lines (`"a\n\nb"`) round-trip losslessly!
   - `parse_subtitle_prompt_script()` (`:324-336`):
     - **Existing-test guardrail:** Read `tests/test_sub01_subtitle_model_and_codecs.py` first! Preserve acceptance of any bare `#1` header format already tested, while fixing trailing-newline loss by stripping at most ONE inter-cue blank separator line between consecutive cues (not `while lines and lines[-1] == "": lines.pop()`) so `"x\n"` round-trips!
3. **`core/text_encoding.py` (`S7-22`, P2):**
   - In `encode_with_metadata()`: exclude `"utf-8-sig"` from the manual `b"\xef\xbb\xbf"` prepend check (`if has_bom and norm_enc == "utf-8":`, NOT `in ("utf-8", "utf-8-sig")`) so `encoding="utf-8-sig", has_bom=True` never emits a double BOM!
