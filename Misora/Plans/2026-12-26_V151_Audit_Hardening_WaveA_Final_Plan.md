# Finalized Implementation Plan — `v1.5.1` (+ Optional Split `v1.5.2`): Post-`v1.5.0` Audit Hardening Wave A

- **Audited & Expanded By:** Senior Smart Agent (local codebase verification against `D:\Misora-Editor`)
- **Lead Plan Audited:** `ImaterialC/A` `Misora/Plans/2026-12-26_V151_Audit_Hardening_WaveA_Lead_Plan.md` (`83ea7720`)
- **Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.0` (`main@bc064248a3daf9fddd31206830be6dfd473ef36f`, clean working tree, Hosted CI pinned at **43 suites**)
- **Governance Locks Verified:**
  - `DEC-31` (`+1` compact 3-segment version bump per code merge; docs-only / N-4 index commits do not bump `__version__`).
  - `DEC-04` (`assets/icons/**` untouched), `DEC-07` (single-space empty arg sentinel), `DEC-17` (`inject_box` strict `seg_texts` arity), `DEC-18`/`DEC-21` (bundle fingerprint & stale-disk guards), `DEC-20` (preserve `find_and_update` & `clone_boxes` public contracts), `DEC-25` (ATLAS CP932 & `__M_<n>__` marker integrity).
  - Step B CI size caps: `AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`, zero `.pyc` files (`-B -W error::SyntaxWarning`), Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`), and all `test_mod_*` AST locks.

---

## Executive Recommendation — Split Wave A into Two `+1` Merges (`v1.5.1` + `v1.5.2`)

The 13 audit IDs in Wave A span 15 production modules and 7 test suites, yet partition cleanly into **two disjoint sets with zero overlapping production code files** (other than `__init__.py`):

| Merge | Track | Scope (Audit IDs) | Production Files | Risk Profile |
|---|---|---|---|---|
| **`v1.5.1`** | **Wave A1 — Document Model, Serialization, Inject & Undo Atomicity** | `DEC-31`, `AUD-01`, `AUD-06`, `AUD-08`, `AUD-09`, `AUD-10`, `AUD-11`, `AUD-12`, `AUD-19` (**8 IDs**) | `__init__.py`, `docs/project/DECISIONS.md`, `core/story_ast.py`, `core/script_codec.py`, `core/bundle_io.py`, `core/subtitle_doc.py`, `core/subtitle_session.py`, `core/story_files.py`, `core/inject_workflow.py`, `core/undo_journal.py`, `misora.py` | High-value core AST/persistence/undo kernel; warrants focused real-`UnityPy` & Tk verification |
| **`v1.5.2`** | **Wave A2 — MTL Security, XUAT Freshness, Logger, Workspace & Clipboard** | `AUD-02`, `AUD-15`, `AUD-16`, `AUD-17`, `AUD-18` (**5 IDs**) | `__init__.py`, `core/ngui_tags.py`, `core/mtl_engine.py`, `core/xunity_sync.py`, `core/xuat_cleanup.py`, `core/logger.py`, `core/workspace.py`, `core/win_clipboard.py` | 100% pure-Python `core/` leaf modules; zero `misora.py` edits; ultra-fast review & CI |

**Why split:** `DEC-31` was introduced specifically for short, distinct `+1` builds per code merge. Splitting cuts blast radius in half, keeps git bisect surgical, avoids mixing `misora.py` undo/inject edits with HTTP redirect / Win32 clipboard / logger threading changes, and lines up cleanly with Wave B (GUI) as `v1.5.3` and Misora Auto Story as `v1.5.4+`. Both tracks are fully specified below and can still be executed as a single `v1.5.1` PR if the Project Lead prefers.

---

## 1. Local Codebase Audit: 8 Critical Catches & Corrections to the Lead Plan

Direct inspection and read-only execution against `D:\Misora-Editor@bc064248` exposed **8 concrete defects or blind spots** in the Lead Plan that would have caused silent bugs or broken existing tests if implemented as drafted:

| # | Audit ID | Live Code Evidence | Defect in Lead Plan | Tempered Final Design |
|---|---|---|---|---|
| **1** | **`AUD-12`** | `core/story_ast.py:125-127, 685-696` | **Hidden `re.sub` bug in `xuat_to_game()`:** `BREAK_RE.sub(chr(92) + "n", s)` passes `r"\n"` as a regex replacement template, which Python `re.sub` expands to **real LF `0x0A`**! Verified live via `py -3.12 -B`: `xuat_to_game("a\nb", r"\n")` currently returns `'a\nb'`, NOT `'a\\nb'`! Also `inject_box()` lines 685–687 (`rstrip` + `BREAK_TAIL_RE`) fail to preserve trailing literal `r"\n"` in multi-seg fallback, and `_LITERAL_N_RE` matches `\\\n` with 3 backslashes so counting `m.group()` would pollute `counter`. | Fix `xuat_to_game()` to `BREAK_RE.sub(lambda _: br, s)`. In `_rebuild_boxes()`, count `_LITERAL_N_RE` matches under the constant key `r"\n"` on text/summary records (`DEFAULT_TEXT_CMDS` + `cmd_id == 1`). In `inject_box()` multi-seg fallback, strip/preserve trailing literal `r"\n"` using backslash-parity scanning when `self.break_char == "\\n"`. |
| **2** | **`AUD-11`** | `core/story_ast.py:732-759, 791-814` | **`new_records[0].uid` breaks voiced boxes & prepended breakers:** `_records_from_snapshot()` puts `voice` (`cmd_id=9`) or `touch#12` (`vo_*`) at `new_records[0]` when `snap.voice_cue` is set, and prepending `touch#10` shifts index 0 again. `Box.uid` is always `box.segs[0].record.uid` (first `print`/`tag`). Matching `new_records[0].uid` would raise `RuntimeError` on every voiced clone/insert! | Capture `first_text_uid = next(r.uid for r in new_records if r.cmd_name in DEFAULT_TEXT_CMDS)` **before** prepending any breaker, then match `b.uid == first_text_uid` after `_rebuild_boxes()`. |
| **3** | **`AUD-06`** | `core/undo_journal.py:215-265`; `tests/test_stab_w1_08_state_undo_lifecycle_safety.py:323` | **Existing test conflict + nested-batch leak:** (a) Existing `test_stab_w1_08` line 323 intentionally runs `with app.undo_journal.batch("Cross-doc", file_path=str(path_a)): app.undo_journal.record(BoxEditDelta(..., file_path=str(path_b)))` to simulate a failed cross-file target switch on `on_undo()`. (b) Lead Plan's `discard_batch()` only drops deltas at outermost depth — a caught exception inside a nested `with journal.batch(...):` would leak the inner failed deltas into the outer batch! | Add `_batch_checkpoints: List[int]` recording `len(self._batch.deltas)` per depth; `discard_batch()` truncates `self._batch.deltas` back to the checkpoint and clears `_batch`/`_batch_file` at depth 0. Enforce single-file ownership on both `begin_batch()` and `record()`, and update `test_stab_w1_08:323` to construct the simulated `UndoOperation` directly onto `undo_stack`. |
| **4** | **`AUD-17`** | `core/mtl_engine.py:363,396,440,461`; 5 test suites (`test_bugfix_w2b`, `test_bugfix_w3b`, `test_p3_s02_hygiene`, `test_pa05b_headless_contract`, `test_phase5_mtl_security_preview`) | **`opener.open()` breaks 5 existing test suites + misses `_test_deepl_usage()`:** All 5 suites mock `urllib.request.urlopen` / `core.mtl_engine.urllib.request.urlopen`. Calling `opener.open()` directly bypasses those patches (failing CI and risking live outbound HTTP calls!). Also `_test_deepl_usage()` (L446) sends `DeepL-Auth-Key` via `urlopen` and was omitted. | Bind `_STDLIB_URLOPEN = urllib.request.urlopen` at module load and add `_open_url_safe(req, timeout=..., ssl_ctx=..., redirect_validator=...)`: if `urllib.request.urlopen is not _STDLIB_URLOPEN`, delegate to `urllib.request.urlopen` (preserving all 5 legacy mock suites); otherwise open via `build_opener(HTTPSHandler(context=ssl_ctx), _SafeRedirectHandler(...))`. Use across `_translate_deepl`, `_test_deepl_usage`, `_translate_llm`, and `_translate_google` (downgrade guard). |
| **5** | **`AUD-02`** | `core/ngui_tags.py:136-161`; `core/mtl_engine.py:306`; `core/mtl_plugins/atlas_plugin.py:24`; `tests/test_pa05b_headless_contract.py:628` | **Sentinel prefix churn unnecessary & ATLAS lock:** `test_pa05b_headless_contract.py:628` explicitly asserts `MTLEngine(atlas_cfg).translate("literal __M_4__")` raises `ValueError("... collides ...")`, and `atlas_plugin.py` hardcodes `__M_\d+__`. Changing `TagMasker`'s return signature or marker format adds friction for zero gain. | Keep ATLAS's fail-closed `ValueError("... collides ...")` intact. In `TagMasker.mask(text)`, scan `text` for existing `_MARKER_COLLISION_RE` numeric IDs (`used_ids`) and skip them when assigning `tag_id`s; upgrade `TagMasker.unmask(text, tag_map)` to a single-pass regex substitution. Zero signature change, protects literal `__M_n__` on all non-ATLAS engines + direct callers, AND prevents cross-tag re-substitution (`[url=.../__M_1__]`). |
| **6** | **`AUD-15`** | `core/logger.py:88-146`; `tests/test_v15_s01_stability_remediation.py:352-383` | **Sentinel-only writer exit breaks `test_probe_6`:** `test_probe_6` stuffs **10,000** entries into `_file_queue` and calls `logger.close()`, asserting `logger._writer_thread is None` and `logger._file_queue.empty()`. On Windows NTFS, 10,000 per-entry `open/write/close` syscalls take >3s; if `_file_writer_loop()` refuses to exit on `_stop_event`, `t.join(1.0)` times out with thread alive and queue non-empty! | Implement **two-phase loss-aware `close(self, timeout: float = 2.0) -> bool`** + `self.dropped_on_close_count: int = 0`: Phase 1 sets `_closed = True` (does **not** set `_stop_event`), waits `self.flush(timeout=timeout)` so normal/slow writers drain 100%, then sends `None` sentinel and joins cleanly (`True`, `dropped == 0`). Phase 2 triggers **only** if `unfinished_tasks > 0` after `timeout`: sets `_stop_event`, joins, drains remaining entries into `dropped_on_close_count`, emits null-safe stderr diagnostic (`DEC-05`), and returns `False`. |
| **7** | **`AUD-09`** | `misora.py:17347-17525`; `core/lipsync_others.py:424-431` | **`LipSyncOthersDocument` has read-only `.records` + `pending_deltas` lacks journal-failure rollback:** `LipSyncOthersDocument.records` is a `@property` returning `()` with no setter; it uses `snapshot_state()`/`restore_state()`. Also `elif pending_deltas:` (L17516) has no rollback if `undo_journal.record()` raises, and `self._modified_boxes` is mutated in-loop without rollback. | Mirror `core/script_codec.py:478-484`: detect `snapshot_state`/`restore_state` for `LipSyncOthersDocument`, else deepcopy `doc.records` + `doc.removed_records` unconditionally for both `auto_insert_boxes` modes. Snapshot `_modified_boxes`, `_modified_box_uids`, `_selected_boxes`, and wrap **both** the wrap loop and `elif pending_deltas:` recording in rollback recovery. |
| **8** | **`AUD-19`** | `core/bundle_io.py:265-282, 430-505`; `core/subtitle_doc.py:368-375`; `core/subtitle_session.py:106-110` | **Partial rollback scope & `NoTextAssetBundleError` semantics:** (a) In `save_bundle_story()`, rollback must cover post-verification backup/`os.replace` failures too, not only verification failures. (b) In `load_bundle_story_with_fingerprint()`, unreadable `TextAsset`s must raise `BundleIOError` (NOT `NoTextAssetBundleError`, which triggers MonoBehaviour fallback!). (c) In `SubtitleSession.replay()`, skipping `set_row_timing` on unchanged timings wouldn't fix undoing a timing edit back to an original negative CDN timestamp. | (a) Wrap the entire post-`d.save()` section in `save_bundle_story()` with in-memory rollback (`setattr(d, attr, cur_val); d.save()`) and reuse `replace_file_with_retry()`. (b) Raise `NoTextAssetBundleError` ONLY when zero `TextAsset` objects exist; raise `BundleIOError` on read failures or ambiguous tier ties. (c) Add `SubtitleDocument.restore_row_timing(index, start_time, end_time)` enforcing finite `canonical_f32` without `< 0.0` rejection, and use it in `SubtitleSession.replay()`. |

---

## 2. Direct Answers to the Lead Plan's 6 Open Questions

1. **Split vs Single PR:** **Split into `v1.5.1` (Wave A1) + `v1.5.2` (Wave A2)** — zero shared production files, cleaner `DEC-31` `+1` cadence, lower review/bisect risk.
2. **`AUD-12` Impact on Existing Tests:** Grepped all `break_char` / `xuat_to_game` / `game_to_xuat` references across `tests/`. Only `test_stab_w1_02_singlefile_replace_undo.py:303` and `test_stab_w1_03_speaker_paste_undo.py:172,242,323,515` touch literal `\n` (`doc.break_char = "\\n"`), and both compare via `game_to_xuat(...)`, so zero existing tests break — and fixing `xuat_to_game()` makes those literal-`\n` tests verify actual literal `\n` bytes for the first time!
3. **`AUD-02` Sentinel Strategy:** Neither a brand-new nonce-prefix API nor universal rejection is needed. **Skip colliding IDs in `TagMasker.mask()` + single-pass `TagMasker.unmask()`** preserves `__M_<n>__` compatibility, zero signature changes, allows translating text containing literal `__M_0__` cleanly on all non-ATLAS engines, and keeps ATLAS's `DEC-25` strict `ValueError("... collides ...")` lock (`test_pa05b_headless_contract.py:628`).
4. **`AUD-15` Logger Shutdown Contract:** Verified both `test_v15_s01_stability_remediation.py::test_probe_6` (10,000-entry full queue expecting dead thread & empty queue on return) and `test_p3_s12_lifecycle_security.py::test_01` (`flush()` completion barrier before `clear_log_file()`). The two-phase `close(timeout=2.0) -> bool` + `dropped_on_close_count` satisfies both tests AND GPT Seg3 S3-03's loss-awareness requirement.
5. **`AUD-19a` Strict Base64 vs Real Bundles:** Verified live on `D:\CDN\a\storydata\assetbundle\5012006.unity3d`: **1,621 / 1,621** ADV arguments pass `base64.b64decode(inv, validate=True)` (`ws_ok=0`, `bad=0`). Stripping ASCII whitespace (`re.sub(rb"[\r\n\t ]+", b"", inv)`) then `validate=True` is 100% safe for real assets while failing closed on invalid bytes like `!`.
6. **`DEC-31` Governance Locks:** Grepped `tests/` and `.github/` for `DEC-30`, `DEC-16`, `__version__`, and `APP_VERSION`. Zero tests pin `DEC-30` prose or `"1.5.0"` literally; all version parity tests derive dynamically from root `__init__.py`. Step B CI enforces `AGENTS.md <= 6,144 B` and `PROJECT_STATE.md <= 15,360 B` (not `DECISIONS.md`).

---

## 3. Detailed Design — Track A1 (`v1.5.1`: Core Model, Serialization, Inject & Undo Atomicity)

### 3.1 Version Authority & Governance (`__init__.py`, `docs/project/DECISIONS.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.0"` -> `__version__ = "1.5.1"`.
2. **`docs/project/DECISIONS.md`:**
   - Add **`DEC-31`** (`2026-12-26`, `ACTIVE`, *Post-`v1.5.0` compact `+1` versioning*): amends `DEC-30`'s intermediate-flat-version sentence; codifies compact 3-segment `+1` patch increment per code merge (`1.5.0 -> 1.5.1 -> 1.5.2 -> ...`) so every merged build displays a distinct short version in the right-aligned title bar (`Misora: Story Editor v1.5.x`); docs-only and N-4 symbol-index regeneration commits never increment `__version__`; feature tracks (e.g. Misora Auto Story) follow the live `+1` sequence.
   - Update `DEC-30` row note to cross-reference `DEC-31` (preserving `v1.5.0` release authorization and Feature Freeze).

---

### 3.2 Story AST & Binary Integrity (`core/story_ast.py`)

Covers **`AUD-11`**, **`AUD-12`**, and **`AUD-19a`**.

1. **`AUD-19a` — Strict Base64 validation in `decode_arg()` (`core/story_ast.py:93-100`):**
   ```python
   _B64_WS_RE = re.compile(rb"[\r\n\t ]+")

   def decode_arg(raw: bytes) -> str:
       """Decode raw binary argument: invert -> strict base64 decode -> utf-8 text."""
       inv = _invert3(raw)
       cleaned = _B64_WS_RE.sub(b"", inv)
       try:
           payload = base64.b64decode(cleaned, validate=True)
       except (binascii.Error, ValueError) as exc:
           raise ValueError(f"Invalid Base64 in ADV argument payload: {exc}") from exc
       return payload.decode("utf-8", "surrogateescape")
   ```

2. **`AUD-12` — Literal `\n` break detection, `xuat_to_game()` fix, and multi-seg tail handling (`core/story_ast.py:27-28, 120-127, 350-401, 685-696`):**
   - Add `LITERAL_BREAK_RE = re.compile(r"(?<!\\)(?:\\\\)*\\n")`.
   - Fix `xuat_to_game()` (critical `re.sub` escape expansion bug!):
     ```python
     def xuat_to_game(s: str, br: str = "\n") -> str:
         """Convert XUAT translation to game engine format, replacing {playername} with {0}."""
         if not s:
             return s
         s = PLAYER_PLACEHOLDER_RE.sub("{0}", s)
         return BREAK_RE.sub(lambda _m: br, s)
     ```
   - In `StoryDocument._rebuild_boxes()` (L359-362): keep counting physical breaks via `BREAK_RE` across active record args, AND count literal `\n` in text/summary records (`r.cmd_name in DEFAULT_TEXT_CMDS or r.cmd_id == 1`) into `counter` under the fixed 2-char key `"\\n"`:
     ```python
     for a in r.args:
         for m in BREAK_RE.finditer(a):
             counter[m.group()] += 1
         if r.cmd_name in DEFAULT_TEXT_CMDS or r.cmd_id == 1:
             lit_hits = len(LITERAL_BREAK_RE.findall(a))
             if lit_hits:
                 counter["\\n"] += lit_hits
     ```
   - In `StoryDocument.inject_box()` multi-segment flat-text fallback (L685-696): when `self.break_char == "\\n"`, strip trailing unescaped literal `\n` tokens via backslash-parity scan so trailing literal `\n` stays on the last segment without eating preceding `\\` pairs:
     ```python
     if self.break_char == "\\n":
         tail_count = 0
         probe = converted_text
         while probe.endswith("\\n"):
             bs = 0
             k = len(probe) - 2
             while k >= 0 and probe[k] == "\\":
                 bs += 1
                 k -= 1
             if bs % 2 == 1:
                 tail_count += 1
                 probe = probe[:-2]
             else:
                 break
         core = probe
         tail = "\\n" * tail_count
     else:
         core = converted_text.rstrip("\r\n\v\f\x85\u2028\u2029")
         m = BREAK_TAIL_RE.search(converted_text)
         tail = m.group() if m else ""
     ```
   - Confirmed: `core/story_apply.py:48` (`wrap(value).replace("\n", doc.break_char)`) and `core/story_packet.py:29` (`BREAK = re.compile(r"(\\n|" + BREAK_RE.pattern + ")")`) inherit `doc.break_char == "\\n"` cleanly with zero changes required in those modules.

3. **`AUD-11` — Preceding same-speaker breaker guard & `first_text_uid` lookup in `insert_box()` (`core/story_ast.py:762-814`):**
   - Unpack `new_records, target_kind, target_sp = self._records_from_snapshot(snap)`.
   - Capture `first_text_uid = next(r.uid for r in new_records if r.cmd_name in DEFAULT_TEXT_CMDS)` **before** prepending any breaker (handling voiced boxes where `new_records[0]` is `voice` / `touch#12`).
   - In the `0 < index < len(self.boxes)` branch (inserting at `dest_start`): scan backward from `dest_start - 1` down to `0`, skipping `self.removed_records`, stopping at `DEFAULT_BREAKER_IDS` (breaker present -> safe) or `DEFAULT_TEXT_CMDS`. If a preceding active text record exists with no intervening breaker AND `(prec.cmd_name, prec_sp) == (target_kind, target_sp)`, prepend `Record(cmd_id=10, cmd_name="touch", args=[])` ahead of `new_records`.
   - After `self._collapse_duplicate_breakers()` and `self._rebuild_boxes()`, locate and return the inserted box by UID:
     ```python
     inserted = next((b for b in self.boxes if b.uid == first_text_uid), None)
     if inserted is None:
         raise RuntimeError(f"Inserted box (uid={first_text_uid}) not found after rebuild.")
     return inserted
     ```

---

### 3.3 CSIF Indented `@@` Escape Symmetry (`core/script_codec.py`)

Covers **`AUD-01`**.

- Update regexes (L34-35) and introduce two pure helpers:
  ```python
  CSIF_BODY_ESCAPE_RE = re.compile(r"^([ \t]*)(\\*@@)")
  CSIF_BODY_UNESCAPE_RE = re.compile(r"^([ \t]*)\\(\\*@@)")

  def _escape_csif_body_line(line: str) -> str:
      m = CSIF_BODY_ESCAPE_RE.match(line)
      if not m:
          return line
      return f"{m.group(1)}\\{m.group(2)}{line[m.end():]}"

  def _unescape_csif_body_line(line: str) -> str:
      m = CSIF_BODY_UNESCAPE_RE.match(line)
      if not m:
          return line
      return f"{m.group(1)}{m.group(2)}{line[m.end():]}"
  ```
- Use `_unescape_csif_body_line(...)` at **both** `_parse_csif()` unescape sites: inline metadata (`L229`: `inline_val`) and ordinary body lines (`L279`: `line`).
- Use `_escape_csif_body_line(...)` at **all 4** `serialize()` sites: metadata `title` (L404), `subtitle` (L408), `summary` (L412), and dialogue body lines (L456).

---

### 3.4 Bundle I/O & Subtitle Negative-Timing Undo (`core/bundle_io.py`, `core/subtitle_doc.py`, `core/subtitle_session.py`)

Covers **`AUD-19b/c/d`**.

1. **`AUD-19c` — Priority-tiered `TextAsset` disambiguation & non-swallowed read errors (`core/bundle_io.py:265-282`):**
   - Scan all `TextAsset` objects, counting `seen_text_assets`, recording any `obj.read()` failures in `read_errors`, and bucketing readable candidates into Tier 1 (`nm.startswith("storydata")`), Tier 2 (`"story" in nm.lower()`), and Tier 3 (other readable `TextAsset`s).
   - If `seen_text_assets == 0`: raise `NoTextAssetBundleError(...)` (preserving MonoBehaviour fallback!).
   - If no readable candidates (`seen_text_assets > 0` and all failed `read()`): raise `BundleIOError(...)` (NOT `NoTextAssetBundleError`!).
   - Pick the highest non-empty tier; if `len(winning_tier) > 1` (or if `read_errors` is non-empty and no unambiguous Tier-1/Tier-2 match exists), fail closed with `BundleIOError`.
2. **`AUD-19b` — Full in-memory rollback on `save_bundle_story()` failure (`core/bundle_io.py:430-505`):**
   - Save `orig_val = cur_val` and track `wrote_in_memory = False`.
   - Wrap the entire write + verification + backup + replace sequence in `try ... except:` so if **any** step raises after `d.save()` (verification failure, backup copy error, concurrent disk modification, or `os.replace` failure), restore `setattr(d, attr, orig_val); d.save()` before re-raising.
   - Delegate the final replace retry loop (L491-505) to `replace_file_with_retry(tmp_path, out_path, source_fingerprint)`.
3. **`AUD-19d` — Negative-timing subtitle undo (`core/subtitle_doc.py`, `core/subtitle_session.py`):**
   - Add `SubtitleDocument.restore_row_timing(self, index: int, start_time: float, end_time: float) -> None` enforcing index bounds and finite `canonical_f32` without rejecting pre-existing negative CDN timestamps (`set_row_timing()` remains strict `>= 0.0` for interactive edits).
   - Use `draft.restore_row_timing(...)` in `SubtitleSession.replay()` (`subtitle_session.py:106-110`).

---

### 3.5 Destination Inject TOCTOU & Path Parity (`core/story_files.py`, `core/inject_workflow.py`, `misora.py`)

Covers **`AUD-08`**.

1. Export `is_windows_reserved_name(segment: str) -> bool` from `core/story_files.py`.
2. In `core/inject_workflow.py:validate_inject_destination_dir()`: on `os.name == "nt"`, also reject segments ending with `" "` or `"."` and reserved Windows device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`).
3. In `misora.py:_inject_document_entry()` (L11048-11085): keep pre-`XU003` validation, then immediately **after** `_guard_save_story_xu003()` passes, replace bare `safe_dest.parent.mkdir(...)` with:
   ```python
   safe_parent = _ensure_safe_directory(safe_dest.parent)
   safe_dest = _assert_no_reparse_in_path(safe_parent / target_dest.name, must_exist=False)
   if safe_dest.exists() and not safe_dest.is_file():
       raise _StoryPathError(f"Inject destination is not a regular file: '{safe_dest}'")
   if safe_parent.resolve(strict=True) != safe_parent:
       raise _StoryPathError(f"Inject destination directory resolved outside validated path: '{safe_parent}'")
   ```

---

### 3.6 Transactional Auto Word Wrap, `_apply_delta()` Atomicity & Undo Batch Isolation (`core/undo_journal.py`, `misora.py`)

Covers **`AUD-06`**, **`AUD-09`**, and **`AUD-10`**.

1. **`AUD-06` (`core/undo_journal.py:215-265`):**
   - Add `self._batch_checkpoints: List[int] = []` in `__init__()` (cleared in `clear()`).
   - Enforce single-file ownership in both `begin_batch()` (nested check) and `record()` (reject non-`BulkFileDelta` delta whose normalized `file_path` disagrees with `self._batch_file` by raising `ValueError`; bind `_batch_file` on first non-empty `delta.file_path` if unset).
   - Add `discard_batch(self) -> None`: decrements `_batch_depth`, truncates `del self._batch.deltas[self._batch_checkpoints.pop():]`, and clears `self._batch = None; self._batch_file = ""` when `_batch_depth == 0`.
   - In `batch()` context manager: call `self.discard_batch()` on `except BaseException:` and `self.end_batch()` in `else:`.
   - Update `tests/test_stab_w1_08_state_undo_lifecycle_safety.py:322-326` to push the simulated cross-doc `UndoOperation` directly onto `undo_stack`.
2. **`AUD-09` (`misora.py:apply_auto_word_wrap()`, L17333-17535):**
   - Unconditionally snapshot pre-wrap state for both `effective_auto_insert=True` and `False`: `doc.snapshot_state()`/`doc.restore_state()` for `LipSyncOthersDocument`, else `copy.deepcopy(doc.records)` + `set(doc.removed_records)` for `StoryDocument`, plus `_modified_boxes`, `_modified_box_uids`, `_selected_boxes`.
   - Restore the snapshot on exception in **both** the wrap loop AND the `elif pending_deltas:` journal-recording block (`with self.undo_journal.batch("Auto Word Wrap", file_path=str(self.current_file_path or "")): ...`).
3. **`AUD-10` (`misora.py:_apply_delta()`, L13381-13564):**
   - `DocumentRecordsDelta`: save `prev_records = self.current_doc.records` and `prev_removed = self.current_doc.removed_records`; wrap replacement + `_rebuild_boxes()` in `try ... except:` restoring both + `_rebuild_boxes()` before re-raising.
   - `BoxStructuralDelta`: snapshot `(copy.deepcopy(self.current_doc.records), set(self.current_doc.removed_records), current_box_idx, is_box0_active, _original_jp_by_uid, _modified_box_uids, _locked_box_uids)` before insert/delete; defer `sync_manager` register/unregister calls until after AST mutations succeed; on any exception, restore all state + `_rebuild_boxes()` + `_resync_box_indices_from_uids()` before re-raising.

---

## 4. Detailed Design — Track A2 (`v1.5.2`: MTL Security, XUAT Freshness, Logger, Workspace & Clipboard)

> *(If split as recommended, bump `__init__.py` `"1.5.1"` -> `"1.5.2"` in Track A2; if merged as a single `v1.5.1` PR, skip the second bump.)*

### 4.1 Universal `TagMasker` Collision Protection (`core/ngui_tags.py`, `core/mtl_engine.py`)

Covers **`AUD-02`**.

- Add `_EXISTING_MARKER_ID_RE = re.compile(r"__\s*[Mm]_\s*(\d+)\s*__")` in `core/ngui_tags.py`.
- In `TagMasker.mask(text)`: collect `used_ids = {int(m.group(1)) for m in _EXISTING_MARKER_ID_RE.finditer(text)}` and skip any integer already in `used_ids` when issuing `__M_{id}__` tokens.
- In `TagMasker.unmask(text, tag_map)`: perform a single-pass regex substitution (`re.compile(r"__\s*[Mm]_\s*(" + "|".join(...) + r")\s*__")`) so restored tag bodies (e.g., `[url=.../__M_1__]`) are never re-scanned by later keys.
- In `core/mtl_engine.py:306`: retain ATLAS's strict `ValueError("... collides ...")` pre-check (`DEC-25` & `test_pa05b_headless_contract.py:628`).

---

### 4.2 Safe Redirect Handler (`core/mtl_engine.py`)

Covers **`AUD-17`**.

- Bind `_STDLIB_URLOPEN = urllib.request.urlopen` at module load.
- Implement `_url_origin(url: str) -> Tuple[str, str, int]` (normalizing default ports 80/443) and `_SafeRedirectHandler(urllib.request.HTTPRedirectHandler)`:
  - Rejects `https -> http` scheme downgrade (`URLError`).
  - Runs per-provider validator (`_validate_llm_endpoint_url(newurl, api_key)` for LLM; `https`-only for DeepL & Google).
  - Strips `authorization`, `proxy-authorization`, and `cookie` (case-insensitive) from both `new_req.headers` and `new_req.unredirected_hdrs` whenever `_url_origin` changes.
- Implement `_open_url_safe(req, *, timeout, ssl_ctx, validator)`: delegates to `urllib.request.urlopen` when patched (`urllib.request.urlopen is not _STDLIB_URLOPEN`), else uses `build_opener(HTTPSHandler(context=ssl_ctx), _SafeRedirectHandler(validator)).open(req, timeout=timeout)`.
- Apply across `_translate_deepl`, `_test_deepl_usage`, `_translate_llm`, and `_translate_google`.

---

### 4.3 XUAT Sync SHA-256 Freshness, Containment & Empty-Delete TOCTOU (`core/xunity_sync.py`, `core/xuat_cleanup.py`)

Covers **`AUD-16`**.

1. **`core/xunity_sync.py`:**
   - Add `sha256: str = ""` to `FileSnapshot`.
   - Replace `root.rglob("*.txt")` and plain `os.walk` with `_iter_safe_txt_files()` using `os.walk(root, followlinks=False)`, pruning symlink/reparse directories and checking `assert_no_reparse_in_path(tf, must_exist=True)` across `preview_matches()`, `find_and_update()`, and `batch_sync()`.
   - In `batch_sync()` Stage 1: single-FD `os.fstat` + `fh.read()`, computing `sha256` only when `file_had_match` is `True` (preserving `DEC-06` scan speed).
   - In `batch_sync()` Stage 4: verify `assert_no_reparse_in_path`, stat (`mtime_ns`, `size`, `ino`, `dev`), AND live `sha256 == snap.sha256` before backup/write.
   - In `find_and_update()` (exact `DEC-20` signature preserved): capture `orig_sha`, re-verify `assert_no_reparse_in_path` + live `sha256 == orig_sha` immediately before backup/`write_atomic_encoded`, skipping and logging to `last_scan_errors` on mismatch.
2. **`core/xuat_cleanup.py:delete_empty_xuat_files()`:**
   - Add optional keyword `expected_sha256: Optional[Mapping[Path, str]] = None`.
   - Reject symlink/reparse paths; never append non-existent paths to `deleted` (record error instead); re-read bytes, verify optional `expected_sha256`, and re-verify `is_xuat_file_meaningfully_empty(decoded.text)` before `lp.unlink()`; append to `deleted` only after `lp.unlink()` succeeds.

---

### 4.4 Loss-Aware Logger Shutdown, Workspace Validation & Win32 Clipboard Alloc Order (`core/logger.py`, `core/workspace.py`, `core/win_clipboard.py`)

Covers **`AUD-15`** and **`AUD-18`**.

1. **`AUD-15` (`core/logger.py`):**
   - Add `self.dropped_on_close_count: int = 0`.
   - Two-phase `close(self, timeout: float = 2.0) -> bool`:
     - Phase 1: set `self._closed = True` (without setting `_stop_event`), run `self.flush(timeout=timeout)`. If `unfinished_tasks == 0`, enqueue `None` sentinel, `t.join(timeout=1.0)`, clear `_writer_thread = None`, return `True`.
     - Phase 2 (only on timeout): set `_stop_event`, best-effort `put_nowait(None)`, `t.join(timeout=1.0)`, drain remaining entries counting non-`None` drops into `self.dropped_on_close_count`, emit null-safe stderr warning (`DEC-05`), clear `_writer_thread = None` if stopped, return `False`.
2. **`AUD-18a` (`core/workspace.py:WorkspaceSession.from_dict()`):**
   - Reject non-`int` or `bool` `schema_version` (`type(schema_ver) is not int or schema_ver != WORKSPACE_SCHEMA_VERSION`).
   - Require `isinstance(raw_box0, bool)` for `is_box0_active` (raise `WorkspaceError` on `"false"` / `1` / `[]`).
   - Require `isinstance(raw_vm, str)` and `isinstance(raw_ss, str)` for `view_mode` and `search_scope` before set membership (raising `WorkspaceError` instead of `TypeError` on list/dict; unknown valid strings still default safely).
3. **`AUD-18b` (`core/win_clipboard.py:win32_clipboard_set()`):**
   - Run `GlobalAlloc` -> `GlobalLock` -> `ctypes.memmove` -> `GlobalUnlock` **before** `OpenClipboard` / `EmptyClipboard`.
   - Free `hmem` in `finally` unless `SetClipboardData` succeeds (`transferred = True`). Guarantees `GlobalAlloc`/`GlobalLock` failure never touches the user's pre-existing clipboard and never leaks `HGLOBAL`.

---

## 5. Test Placement Matrix (Hosted CI Pinned at Exactly 43 Suites)

| Track | Registered CI Suite | New Regression Coverage |
|---|---|---|
| **A1 (`v1.5.1`)** | `tests/test_script_codec.py` | `AUD-01`: indented `@@Injected`, `\t@@Speaker`, indented `@@!title`, indented `\@@escaped`, metadata + body round-trips |
| **A1 (`v1.5.1`)** | `tests/test_stab_w1_04_v2_empty_and_inject_contract.py` | `AUD-11` (preceding same-speaker guard + voiced-box `first_text_uid` return), `AUD-12` (literal `\n` detection + `xuat_to_game("a\nb", r"\n") == "a\\nb"` + multi-seg literal-`\n` tail + no-op/real edit parity), `AUD-19a` (malformed Base64 `!` fail-closed + ASCII whitespace tolerated) |
| **A1 (`v1.5.1`)** | `tests/test_sub01_subtitle_io_and_search.py` | `AUD-19d` (Undo text-only edit AND Undo timing edit back to negative CDN timestamp) |
| **A1 (`v1.5.1`)** | `tests/test_bugfix_w1b_replace_undo_save_kernel.py` | `AUD-06` (cross-file batch rejection + nested/outer exception discard), `AUD-08` (post-`mkdir` reparse TOCTOU rejection + reserved Windows device-name parity), `AUD-09` (Auto Word Wrap failure rollback for `auto_insert_boxes=False`, `LipSyncOthersDocument`, and `undo_journal.record` failure), `AUD-10` (per-delta `_apply_delta` rollback on `BoxStructuralDelta` & `DocumentRecordsDelta`), `AUD-19b/c` (`save_bundle_story` in-memory rollback on verify & replace failure; tiered `TextAsset` disambiguation & non-`NoTextAssetBundleError` on read error) |
| **A1 (`v1.5.1`)** | `tests/test_stab_w1_08_state_undo_lifecycle_safety.py` | Update line 323 cross-doc `on_undo` test to construct simulated `UndoOperation` directly |
| **A2 (`v1.5.2`)** | `tests/test_bugfix_w3b_audit_hardening.py` | `AUD-02` (`TagMasker` preserves literal `__M_0__` across Google/DeepL/LLM/Sugoi/Custom HTTP & cross-tag `[url=.../__M_1__]`; ATLAS still raises `ValueError("collides")`), `AUD-17` (`_SafeRedirectHandler` strips auth cross-origin & blocks `https -> http` across DeepL/LLM/usage while preserving `urlopen` mocks), `AUD-15` (slow-writer `close(timeout=...)` clean drain + timeout `False` & `dropped_on_close_count > 0`) |
| **A2 (`v1.5.2`)** | `tests/test_stab_w1_06_xuat_mixed_eol_safety.py` | `AUD-16` (`batch_sync` same-size/same-mtime SHA-256 freshness abort, `find_and_update` freshness + symlink skip, `delete_empty_xuat_files` repopulated-file refusal, stale-SHA refusal & absent-file reporting) |
| **A2 (`v1.5.2`)** | `tests/test_bugfix_w3a_ui_shell_codec.py` | `AUD-18a` (`WorkspaceSession.from_dict` rejects `schema_version=True`, `is_box0_active="false"`, `view_mode=[]`, `search_scope={}` with `WorkspaceError`), `AUD-18b` (`win32_clipboard_set` mock `GlobalAlloc`/`GlobalLock` failure never calls `OpenClipboard`/`EmptyClipboard` and frees `HGLOBAL` on `SetClipboardData` failure) |

---

## 6. Verification Checklist (Post-Implementation)

1. **Hosted CI Parity (Windows + Ubuntu, Python 3.12 `-B -W error::SyntaxWarning`):** Step A BOM-safe compile, Step B hygiene (`AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`, 0 `.pyc`), Step C N-4 `tools/generate_symbol_index.py --check`, Step D **43/43** suites GREEN, Step E 0 `.pyc`.
2. **Live Windows Tk Regression Suites:** `test_v15_s01_stability_remediation`, `test_v15_s06_tools_word_wrap`, `test_v15_s11b2_xuat_batch_sync`, `test_v15_s07_xuat_cleanup_archive`, `test_v15_track1_core_bugfixes`, `test_stab_w1_02_singlefile_replace_undo`, `test_stab_w1_03_speaker_paste_undo`, `test_stab_w1_08_state_undo_lifecycle_safety`, `test_p3_s12_lifecycle_security`.
3. **Real Windows `UnityPy` Scratch Round-Trip (`AUD-12` + `AUD-19a`):** Scratch copy of `5012006.unity3d` in `TemporaryDirectory()`: assert `doc.break_char == "\\n"`, multi-line `inject_box()` edit saves/reopens with 0 real LF bytes and preserved literal `\n`, zero repo/asset writes, zero new `.pyc` files.
