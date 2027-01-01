# Wave 1 Implementation Plan — Pure-Python Core: AST, Word Wrap, PA-04, Encoding, Bundle I/O, Integrity, Media & CAT ADV (`Seg 07 + 08 + 09`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Shared Integration Branch:** `fix/v1610-v169-audit-remediation` (stacks directly on top of Wave 0 commit)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Source Ledger:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md`
- **Scope:** `S07-B01..B13`, `S08-B01`, `S08-B04..B16`, `S09-B01..B06`.
- **Excluded / Adjudicated:** `S08-B02` (`ADJ-01` POSIX `stat` false positive — optional 1-line `getattr(..., 0x0400)` hygiene only), `S08-B03` (`ADJ-02` `tier2_kernel.capture()` already resets `_tier2_verified_sha` — optional 1-line defensive reset at entry of `save_bundle_story`).
- **Execution Discipline:** Coding + in-memory `compile()` + 1 local commit on `fix/v1610-v169-audit-remediation`. **ZERO** full Tier-2 runs, **ZERO** N-4 regeneration, **ZERO** version bumps, **ZERO** push/PR (all deferred to Final Gate after Wave 5).

---

## 0. Mandatory Guardrails & Agent Traps

1. **Rule 22:** ZERO `tkinter` imports anywhere in `core/**`.
2. **Zero `import misora` in `ui/**`:** Applies to `ui/kernels/adv_host_kernel.py`.
3. **`TRAP-ADV-DIALECT` (`S09-B01`, `S09-B02`) — DO NOT BLIND-UNION:**
   - In official Priconne Assembly-CSharp (`core/adv_commands.py`), `7=TAG`, `8=GOTO`, `11=CHOICE`, `41=WINDOW_VISIBLE`, `80=EFFECT_ENV`, `91=SE_EFFECT`, `92=CHARACTER_UP_DOWN`, `122=TEXT_START`.
   - In legacy `core/story_ast.py` (`_CMD_MAP` / `_INV_CMD_MAP`), `7=BGM`, `8=SE`, `11=WAIT`, `41=bloom`, `80=window_visible`, `91=choice`, `92=choice_jump`, `122=flag_jump`.
   - **NEVER** blindly union `{7, 8, 11, 91, 92, 122}` into `BRANCH_COMMANDS` — that would falsely taint every official binary containing `91 SE_EFFECT` / `122 TEXT_START`!
   - Instead, inspect `StoryDocument.from_binary` vs `from_v2_text` and tests (`tests/test_pa04_headless_contract.py`, `tests/test_stab_w1_05_ast_voice_span.py`): distinguish explicit-ID binary/v2 records (`official`) from bare-name v2 records whose `cmd_name` belongs to legacy `_INV_CMD_MAP` (`bgm/se/wait/bloom/window_visible/choice/choice_jump/flag_jump`). Refuse/mark ambiguous dialect fail-closed in `adv_commands`/`adv_edits` rather than silently misinterpreting `bgm#7` as `TAG` or ignoring legacy `choice#91`.
4. **`DEC-07` Binary Empty-Arg Sentinel (`S07-B10`):** Do **NOT** change the binary `" "` empty-arg wire encoding (`DEC-07` forbids binary serialization changes without live game-client proof). Fix the misleading docstring in `to_binary` only.

---

## 1. Authorized File Allowlist (Wave 1)

`core/story_ast.py`, `core/continuation_box.py`, `core/word_wrap.py`, `core/text_encoding.py`, `core/script_codec.py`, `core/undo_journal.py`, `core/bundle_io.py`, `core/monobehaviour_io.py`, `core/bundle_integrity.py`, `core/installed_bundles.py`, `core/inject_workflow.py`, `core/subtitle_doc.py`, `core/lipsync_others.py`, `core/tier2_backup.py` (1-line `ADJ-01` hygiene only), `core/adv_commands.py`, `core/adv_edits.py`, `ui/kernels/adv_host_kernel.py`, plus lean regression additions in existing Tier-1/Tier-2 test files (`tests/test_stab_w1_04_v2_empty_and_inject_contract.py`, `tests/test_stab_w1_05_ast_voice_span.py`, `tests/test_stab_w1_11_bundle_external_fingerprint.py`, `tests/test_pa04_headless_contract.py`, `tests/test_sub01_subtitle_model_and_codecs.py`, `tests/test_v162_integrity_and_translation_inspection.py`).

---

## 2. Surgical Implementation Specs

### Task W1-1 — Story AST, PA-04 Continuation, Word Wrap, Encoding & Undo Journal (`Seg 07`: `S07-B01..B13`)
1. **`core/continuation_box.py` (`S07-B01`, `S07-B03`, `S07-B12`):**
   - `delete_artificial_box` (`L254-368`): capture `orig_records = list(doc.records)` and `orig_removed = set(doc.removed_records)` before mutation; if `len(doc.boxes) != old_box_count - 1`, restore `doc.records`, `doc.removed_records`, and `doc._rebuild_boxes()` before raising `RuntimeError` (`S07-B01`).
   - Protect natural unowned `touch#10` breakers (`S07-B12`): remove a leading/trailing `touch#10` ONLY when its `_pa04_owner_uid` matches the deleted artificial record (or is explicitly tracked in `synth_breakers`); never delete an unowned natural `touch#10` between different-speaker boxes.
   - `merge_artificial_continuation_boxes` (`L631-699`): persist optional `parent_uid` / `parent_record_uid` on artificial continuation records (when inserted via `insert_continuation_box` and in registry descriptors when available); at merge time, verify `doc.boxes[idx - 1]` matches the recorded parent/root chain when recorded, and refuse to merge across an interposed unrelated box (`S07-B03`).
2. **`core/story_ast.py` (`S07-B02`, `S07-B06`, `S07-B10`):**
   - Extend `BoxSnapshot` (`L264-289`) with an optional defaulted field `extra_voice_records: List[Tuple[int, List[str], Optional[str], int]] = field(default_factory=list)` (storing `(cmd_id, args, category, relative_seg_idx)`), populate in `BoxSnapshot.from_box()` from `box.extra_voice_records`, and restore at original relative positions in `_records_from_snapshot()` (`L764-803`) so `replace_box`/`delete_boxes`+Undo never drop secondary mid-box voice cues (`S07-B02`).
   - `from_v2_text` (`L1186-1190`): when a header contains `#`, reject any non-digit suffix after `#` with `ValueError(f"Invalid command ID in header: {header!r}")` instead of silently falling back to `cmd_id = 0` (`S07-B06`).
   - `to_binary` (`L1132-1160`): update docstring to honestly note blank-speaker `print#6 -> tag#35` normalization and `DEC-07` `" "` sentinel (zero binary wire change, `S07-B10`).
3. **`core/undo_journal.py` (`S07-B04`):**
   - In `MasterUndoJournal.record()` (`L331-338`), during `BoxEditDelta` coalescing, unconditionally assign `prev_delta.new_seg_texts = delta.new_seg_texts` (even when `None`), or refuse to coalesce when `(prev_delta.new_seg_texts is None) != (delta.new_seg_texts is None)`.
4. **`core/word_wrap.py` (`S07-B05`, `S07-B07`, `S07-B11`):**
   - `_parse_open_tag_meta` (`L371`): allow length `17` (or replace hardcoded `(8, 10, 15, 19)` gate with structural check) so mixed-width hex gradients `[RRGGBB-RRGGBBAA]` / `[RRGGBBAA-RRGGBB]` are tracked across box seams (`S07-B07`).
   - `iter_graphemes` (`L64-106`): add emoji tag characters `0xE0020 <= cp <= 0xE007F` to `_is_extending_codepoint`, handle Indic virama (`unicodedata.combining(ch) == 9` + next consonant) for GB9c conjuncts, and guard the ZWJ branch so ZWJ only glues non-whitespace/non-control characters (`S07-B05`).
   - `wrap_text` / `unwrap_text` (`L504-686`): accept optional `break_char: str = "\n"` in `wrap_text` (default `"\n"` for full compatibility) and normalize `_join_unwrap_lines` vs `_join_paragraph_lines` so `…`+Latin only inserts space when appropriate without breaking existing wrap tests (`S07-B11`).
5. **`core/text_encoding.py` (`S07-B08`, `S07-B09`):**
   - `_is_plausible_cp932` (`L58-81`): include fullwidth Latin/digits/punctuation `0xFF01 <= cp <= 0xFF60` and CJK Ext-A `0x3400 <= cp <= 0x4DBF` (`S07-B08`).
   - `encode_with_metadata` (`L160-184`): normalize `encoding` via `codecs.lookup(encoding).name` before BOM checks so `"utf8"`, `"utf16le"`, `"utf16be"` preserve `has_bom=True` (`S07-B09`).
6. **`core/script_codec.py` (`S07-B13`):**
   - Inspect live `_escape_csif_body_line` / `_unescape_csif_body_line` (`L34-52`): ensure lines already starting with `\@@` (or `\\@@`) escape symmetrically (`\@@` -> `\\@@` -> `\@@`) so CSIF round-trip is strictly idempotent.

### Task W1-2 — Bundle I/O, Integrity, Parallel Watchdog, Media & Inject (`Seg 08`: `S08-B01,B04..B16`)
1. **`core/bundle_io.py` & `core/monobehaviour_io.py` (`S08-B01`, `S08-B04`, `S08-B05`, defensive `S08-B03`):**
   - `replace_file_with_retry()` (`bundle_io.py:147-173`): accept optional `expected_stat` tuple `(st_mtime_ns, st_size, st_dev, st_ino, st_ctime_ns)` AND optional `expected_sha256: str | None = None`; immediately before `os.replace`, verify stat identity (including `st_dev`/`st_ino`) and re-verify `expected_sha256` when supplied (raising `ExternalBundleModifiedError` on mismatch). Pass full identity + `expected_source_sha256` from both `save_bundle_story` and `save_monobehaviour_typetree` (`S08-B01`). Remove redundant `(PermissionError, OSError)` -> `OSError`.
   - `save_bundle_story` (`bundle_io.py:485-555`): use composite `_obj_key(o) != target_key` (matching `monobehaviour_io.py:337-415`) for `non_target_hashes`, reopened target selection (rejecting mismatched `path_id` when `target_path_id` is set instead of silent `elif` name fallback), and post-save verification (`S08-B04`). Reset `doc._tier2_verified_sha = None` defensively at entry when `getattr(doc, "_tier2_tracking", False)` (`ADJ-02`).
   - `_backup_bundle` (`bundle_io.py:113-136`): copy source bytes into a hidden same-directory temp file (`.bak_tmp_<pid>_<hex>`), `flush()` + `os.fsync()`, verify byte length/SHA against stable source bytes, then publish atomically to final `.bak` name without overwrite (`os.link` / `os.replace` non-clobbering) so truncated/0-byte `.bak` files are never visible (`S08-B05`).
2. **`core/installed_bundles.py` (`S08-B06`, `S08-B10`, `S08-B13`):**
   - `Audit.parallel()` (`L390-453`): catch per-future exceptions inside the coordinator loop (emitting bounded error via `timeout_factory` or marking `aborted=True` so `finally` uses `wait=False, cancel_futures=True` instead of hanging on stuck sibling threads) and check expired running futures BEFORE blocking on `fut.result()` (`S08-B06`).
   - `hazards()` (`L163-192`): harmonize `_COLOR` and `_PAIRED` so `[color=...]...[-]` (valid NGUI mixed syntax) or `[color=...]...[/color]` is handled consistently without double-flagging valid original text (`S08-B10`).
   - `stamp()` (`L24-29`): use `(st.st_size, st.st_mtime_ns)` on POSIX (or keep `st_ctime_ns` Windows-only) so POSIX `chmod` does not trigger false "CDN file changed during scan" (`S08-B13`).
3. **`core/bundle_integrity.py` (`S08-B07`, `S08-B08`, `S08-B11`):**
   - `revert_autowrap()` (`L756-769`): when `original is None` and `not flatten_all`, do NOT unconditionally flatten ordinary slots lacking CDN evidence (only fix illegal breaks, merge verified PA-04 continuations, and repair glued multi-segment boundaries; require explicit `flatten_all=True` to unwrap ordinary slots without CDN baseline) (`S08-B07`).
   - `_translations()` (`L506-507`): assert `len(parts[::2]) == len(new_lines)` before extended-slice assignment, skipping/raising clean `ValueError` on mismatch (`S08-B08`).
   - `quarantine()` (`L449-458`): confirm `iter_resource_bundles` skips `_backup`; add an inline comment/assertion so quarantined bundles under `_backup` are never rescanned (`S08-B11`).
4. **`core/subtitle_doc.py`, `core/lipsync_others.py`, `core/inject_workflow.py`, `core/tier2_backup.py` (`S08-B09`, `S08-B12`, `S08-B14..B16`, `ADJ-01`):**
   - `SubtitleDocument.replace_rows()` (`subtitle_doc.py:473-493`): reject duplicate `row.uid` with `ValueError` (`S08-B09`); `canonical_f32()` (`L68-85`): reject `str` inputs (accept `int`/`float` non-bool only, `S08-B14`).
   - `lipsync_others.py`: handle `0.0`/`"0"` in `_is_disabled` (`L152-157`, `S08-B15`) and add `re.IGNORECASE` to `LIPSYNC_MNAME_RE` (`L54`, `S08-B16`).
   - `inject_workflow.py`: fix module header comment (`L5`) and document/check `stale_disk_diverged` in `build_inject_plan` (without breaking existing inject dialog tests that let user resolve stale warning at execution time — check `tests/test_v161_headless_contract.py` first!) (`S08-B12`).
   - `tier2_backup.py:61-63`: optional 1-line `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` (`ADJ-01` hygiene).

### Task W1-3 — CAT ADV Namespace Dialect, Quick Edit Symmetry & Ruler (`Seg 09`: `S09-B01..B06`)
1. **`core/adv_commands.py` & `core/adv_edits.py` (`S09-B01`, `S09-B02`, `S09-B05`):**
   - Add an explicit dialect check helper `detect_adv_opcode_dialect(doc)` in `core/adv_commands.py`:
     - Official binary/v2 records (`from_binary` or explicit `#id` matching official semantics) use official table (`7=TAG, 8=GOTO, 11=CHOICE, 41=WINDOW_VISIBLE, 80=EFFECT_ENV`).
     - If records carry bare legacy `story_ast._CMD_MAP` names with conflicting IDs (`bgm` with `cmd_id==7`, `se` with `cmd_id==8`, `wait` with `cmd_id==11`, `bloom` with `cmd_id==41` and non-boolean arg, `window_visible` with `cmd_id==80`, or `choice`/`choice_jump`/`flag_jump` with `91/92/122`), classify as `"legacy_v2"`: do NOT treat `bgm#7`/`se#8`/`wait#11` as branches, DO treat `choice#91`/`choice_jump#92`/`flag_jump#122` as branches, do NOT treat `bloom#41` as invalid `WINDOW_VISIBLE`, and refuse native 36/85 edits on ambiguous mixed-dialect documents (`S09-B01`, `S09-B02`).
   - `BoxAdvState.field()` (`adv_commands.py:216-217`): gate `"Default (~23)"` / `"Default (~Normal)"` explicitly on `command == TEXT_SIZE` and `command == CHANGE_WINDOW` (return `"Default"` for other tracked commands, `S09-B05`).
2. **`ui/kernels/adv_host_kernel.py` (`S09-B03`, `S09-B04`, `S09-B06`):**
   - Line 654: fix `self.logger.exception("Quick Edit inject_box failed for box %s:", box_idx)` (drop stray positional `exc` arg, `S09-B03`).
   - `_refresh_quick_edit_pane` (`L501-528`): in the `_bottom_tab != "quick_edit"` branch, flush a dirty `live_sess` (`sync_from_widget=False`) symmetrically with `L548-553` before resetting `live_sess["dirty"]=False` (`S09-B04`).
   - `ensure_clean_editor_and_ruler_packed` (`L1557-1578`): verify `clean_row.master == parent` before `ruler.pack(before=clean_row, ...)` (falling back to `clean_row.master` when `dual_target_frame` is not the actual parent, `S09-B06`).

---

## 3. Wave 1 Stop Condition
1. Run BOM-safe in-memory `compile()` on all modified `.py` files + fresh-process Rule 22 check (`import core` loads zero `tkinter`) + AST zero-`import misora` on `ui/kernels/adv_host_kernel.py`.
2. Confirm `0 .pyc` files and create ONE local commit on `fix/v1610-v169-audit-remediation` (`fix(v1.6.10): Wave 1 — core AST, wrap, PA-04, bundle IO/integrity, media & CAT ADV`).
3. Do NOT run full Tier-2, regenerate N-4, or push. Proceed directly to **Wave 2**.
