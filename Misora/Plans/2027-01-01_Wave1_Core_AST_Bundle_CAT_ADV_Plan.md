# Wave 1 Implementation Plan (Rev 2 — Synced with `ADJ-09`) — Pure-Python Core: AST, Word Wrap, PA-04, Encoding, Bundle I/O, Integrity, Media & CAT ADV (`Seg 07 + 08 + 09`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Shared Integration Branch:** `fix/v1610-v169-audit-remediation` (stacks directly on top of Wave 0 commit)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Source Ledger:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md` (Rev 4)
- **Scope:** `S07-B01..B13`, `S08-B01`, `S08-B04..B16`, `S09-B01..B06`.
- **Excluded / Adjudicated:** `S08-B02` (`ADJ-01` POSIX `stat` false positive — optional 1-line `getattr(..., 0x0400)` hygiene only), `S08-B03` (`ADJ-02` `tier2_kernel.capture()` already resets `_tier2_verified_sha` — optional 1-line defensive reset at entry of `save_bundle_story`).
- **Execution Discipline:** Coding + in-memory `compile()` + 1 local commit on `fix/v1610-v169-audit-remediation`. **ZERO** full Tier-2 runs, **ZERO** N-4 regeneration, **ZERO** version bumps, **ZERO** push/PR (all deferred to Final Gate after Wave 5).

---

## 0. Mandatory Guardrails & Agent Traps

1. **Rule 22:** ZERO `tkinter` imports anywhere in `core/**`.
2. **Zero `import misora` in `ui/**`:** Applies to `ui/kernels/adv_host_kernel.py`.
3. **`ADJ-09` (`S09-B01`, `S09-B02`) — REAL `.unity3d` BINARIES ARE NOT BROKEN:**
   - Verified directly against `core/adv_commands.py`, `v1.5.3` Assembly-CSharp research, and live Priconne game bundles (`[349] bloom 'false' | 41 WINDOW_VISIBLE`): real `.unity3d` binaries ALREADY emit official Cygames `Elements.CommandNumber` (`7=TAG, 8=GOTO, 11=CHOICE, 41=WINDOW_VISIBLE, 85=CHANGE_WINDOW`), and `story_ast._CMD_MAP` only attaches cosmetic legacy display names (`41 -> "bloom"`).
   - **DO NOT** touch `core/adv_commands.py`'s official ID constants (`BRANCH_COMMANDS = {7, 8, 11}`, `WINDOW_VISIBLE = 41`) and **DO NOT** blind-union `{91, 92, 122}` (in official binaries, `91=SE_EFFECT`, `92=CHARACTER_UP_DOWN`, `122=TEXT_START`)!
   - Fix ONLY the genuine defect: in `StoryDocument.from_v2_text()`, when a hand-authored `.v2.txt` line omits `#id` and uses a conflicting bare legacy name (`bgm`, `se`, `wait`, `bloom`, `window_visible`, `choice`, `choice_jump`, `flag_jump`), either require explicit `#id` / mark legacy-v2 provenance so `adv_commands` never misinterprets bare-name `bgm` as official `7 TAG` or ignores bare-name `choice`. Keep all real binary files (`from_binary()`) 100% unchanged!
4. **`DEC-07` Binary Empty-Arg Sentinel (`S07-B10`):** Do **NOT** change the binary `" "` empty-arg wire encoding (`DEC-07`). Fix the misleading docstring in `to_binary` only.

---

## 1. Authorized File Allowlist (Wave 1)

`core/story_ast.py`, `core/continuation_box.py`, `core/word_wrap.py`, `core/text_encoding.py`, `core/script_codec.py`, `core/undo_journal.py`, `core/bundle_io.py`, `core/monobehaviour_io.py`, `core/bundle_integrity.py`, `core/installed_bundles.py`, `core/inject_workflow.py`, `core/subtitle_doc.py`, `core/lipsync_others.py`, `core/tier2_backup.py` (1-line `ADJ-01` hygiene only), `core/adv_commands.py`, `core/adv_edits.py`, `ui/kernels/adv_host_kernel.py`, plus lean regression additions in existing Tier-1/Tier-2 test files.

---

## 2. Surgical Implementation Specs

### Task W1-1 — Story AST, PA-04 Continuation, Word Wrap, Encoding & Undo Journal (`Seg 07`: `S07-B01..B13`)
1. **`core/continuation_box.py` (`S07-B01`, `S07-B03`, `S07-B12`):**
   - `delete_artificial_box` (`L254-368`): capture `orig_records = list(doc.records)` and `orig_removed = set(doc.removed_records)` before mutation; restore `doc.records`, `doc.removed_records`, and `doc._rebuild_boxes()` before raising `RuntimeError` if `len(doc.boxes) != old_box_count - 1` (`S07-B01`).
   - Protect natural unowned `touch#10` breakers (`S07-B12`): remove a leading/trailing `touch#10` ONLY when its `_pa04_owner_uid` is owned/orphaned (drop `or lead_owner is None` / `is_duplicate_boundary` on unowned natural breakers).
   - `merge_artificial_continuation_boxes` (`L631-699`): persist optional `parent_uid` on artificial continuation records when inserted; validate `doc.boxes[idx - 1]` belongs to the same parent/root chain when recorded (`S07-B03`).
2. **`core/story_ast.py` (`S07-B02`, `S07-B06`, `S07-B10`):**
   - Extend `BoxSnapshot` (`L264-289`) with optional defaulted `extra_voice_records` and restore in `_records_from_snapshot()` (`S07-B02`).
   - `from_v2_text` (`L1186-1190`): reject `#` headers with non-digit suffix (`mystery#oops`) via `ValueError` instead of falling back to `cmd_id = 0` (`S07-B06`).
   - `to_binary` (`L1132-1160`): fix docstring to document blank-speaker `print#6 -> tag#35` & `DEC-07` `" "` sentinel (zero wire change, `S07-B10`).
3. **`core/undo_journal.py` (`S07-B04`):** Unconditionally assign `prev_delta.new_seg_texts = delta.new_seg_texts` on coalescing (or skip coalesce when presence changes).
4. **`core/word_wrap.py` (`S07-B05`, `S07-B07`, `S07-B11`):** Allow 17-char mixed-width hex gradients in `_parse_open_tag_meta`; add emoji tag sequences (`U+E0020-E007F`), Indic virama conjuncts, and non-whitespace ZWJ guard to `iter_graphemes`; accept optional `break_char="\n"` in `wrap_text` and align unwrap join heuristic.
5. **`core/text_encoding.py` (`S07-B08`, `S07-B09`):** Add `U+FF01-FF60` & CJK Ext-A to `_is_plausible_cp932`; normalize encoding via `codecs.lookup(encoding).name` in `encode_with_metadata`.
6. **`core/script_codec.py` (`S07-B13`):** Verify live `_escape_csif_body_line`/`_unescape_csif_body_line` so lines starting with `\@@` round-trip idempotently.

### Task W1-2 — Bundle I/O, Integrity, Parallel Watchdog, Media & Inject (`Seg 08`: `S08-B01,B04..B16`)
1. **`core/bundle_io.py` & `core/monobehaviour_io.py` (`S08-B01`, `S08-B04`, `S08-B05`, `ADJ-02`):**
   - `replace_file_with_retry()`: verify full stat identity `(st_mtime_ns, st_size, st_dev, st_ino)` + optional `expected_sha256` right before `os.replace`, passed from both `save_bundle_story` and `save_monobehaviour_typetree` (`S08-B01`).
   - `save_bundle_story`: use composite `_obj_key(o) != target_key` (matching `monobehaviour_io.py`) and reject mismatched `path_id` instead of silent `elif` name fallback (`S08-B04`); defensively clear `doc._tier2_verified_sha = None` at entry (`ADJ-02`).
   - `_backup_bundle`: stage copy to hidden temp file + `fsync` + byte verify + atomic non-clobbering publish (`S08-B05`).
2. **`core/installed_bundles.py` (`S08-B06`, `S08-B10`, `S08-B13`):**
   - `Audit.parallel()`: catch per-future exceptions inside loop & scan timeouts before `fut.result()`, setting `aborted=True` so `finally` uses `wait=False` (`S08-B06`).
   - `hazards()`: harmonize `_COLOR` and `_PAIRED` so valid `[color=ff0000]hello[-]` is not double-flagged (`S08-B10`).
   - `stamp()`: drop `st_ctime_ns` on POSIX so `chmod` does not trigger false CDN-changed errors (`S08-B13`).
3. **`core/bundle_integrity.py`, `subtitle_doc.py`, `lipsync_others.py`, `inject_workflow.py`, `tier2_backup.py` (`S08-B07..B09`, `S08-B11..B12`, `S08-B14..B16`, `ADJ-01`):**
   - Offline `revert_autowrap` (`original is None`): do NOT unwrap ordinary slots unless `flatten_all=True` (`S08-B07`).
   - `_translations`: assert `len(parts[::2]) == len(new_lines)` locally (`S08-B08`).
   - `quarantine`: verify `_backup` skip invariant (`S08-B11`).
   - `SubtitleDocument.replace_rows`: reject duplicate `row.uid` (`S08-B09`); `canonical_f32`: reject `str` (`S08-B14`).
   - `lipsync_others.py`: handle `0.0`/`"0"` in `_is_disabled` (`S08-B15`) and `re.I` on `LIPSYNC_MNAME_RE` (`S08-B16`).
   - `inject_workflow.py`: fix stale header comment & reconcile `stale_disk_diverged` contract with `test_v161_headless_contract.py` (`S08-B12`).
   - `tier2_backup.py:61-63`: optional 1-line `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` (`ADJ-01`).

### Task W1-3 — CAT ADV Bare-Name `.v2.txt` Guard, Quick Edit Symmetry & Ruler (`Seg 09`: `S09-B01..B06`)
1. **`core/story_ast.py` & `core/adv_commands.py` (`S09-B01`, `S09-B02`, `S09-B05` per `ADJ-09`):**
   - Keep `core/adv_commands.py` official numeric IDs untouched for real `.unity3d` binaries!
   - In `StoryDocument.from_v2_text()`, track/flag documents containing bare-name (no `#id`) legacy conflicting names (`bgm`, `se`, `wait`, `bloom`, `window_visible`, `choice`, `choice_jump`, `flag_jump`) — or resolve bare `window_visible`/`choice` cleanly — so `adv_commands`/`adv_edits` fail closed on ambiguous hand-authored bare-name `.v2.txt` without ever breaking real binaries (`S09-B01`, `S09-B02`).
   - `BoxAdvState.field()` (`L216-217`): gate `"Default (~23)"` / `"Default (~Normal)"` explicitly on `TEXT_SIZE` and `CHANGE_WINDOW` (`S09-B05`).
2. **`ui/kernels/adv_host_kernel.py` (`S09-B03`, `S09-B04`, `S09-B06`):**
   - Line 654: fix stray positional `exc` arg in `logger.exception` (`S09-B03`).
   - `_refresh_quick_edit_pane` (`L501-528`): flush dirty `live_sess` in Raw-tab branch symmetrically with `L548-553` (`S09-B04`).
   - `ensure_clean_editor_and_ruler_packed` (`L1557-1578`): verify `clean_row.master == parent` before `ruler.pack(before=clean_row, ...)` (`S09-B06`).

---

## 3. Wave 1 Stop Condition
1. Run BOM-safe in-memory `compile()` on all modified `.py` files + Rule 22 check + AST zero-`import misora` on `ui/kernels/adv_host_kernel.py`.
2. Confirm `0 .pyc` files and create ONE local commit on `fix/v1610-v169-audit-remediation`.
3. Do NOT run full Tier-2, regenerate N-4, or push. Proceed directly to **Wave 2**.
