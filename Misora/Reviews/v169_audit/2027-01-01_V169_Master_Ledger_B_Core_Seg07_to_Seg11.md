# Misora `v1.6.9` — Master Ledger B: Core AST, Bundle I/O, Integrity, Media, CAT ADV, XUAT, Search, Glossary v4, MTL/MeCab & Win32 (Segments 07–11 + Live Game)

- **Baseline:** `ImaterialC/Misora-Editor` `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Parent Index:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Cross_Audit_Recapitulation.md` (Rev 4)
- **Completeness Guarantee (Rev 4 FINAL — Zero Range-Bundling):** **100% lossless 1-to-1 mapping** of every single `BUG` (60 rows incl. Live `youagain`), `OVERENG` (32 individual items), and `OPINION` (51 individual items — every single bullet expanded 1-to-1) from all 10 Segment 07–11 reports (5 GPT Web + 5 Qwen = **156,681 bytes**).

---

## Live In-Game Reproduction (Owner-Reported During Audit)
| Master ID | Sev | Origin | Evidence | File:Line & Symbol | Root Cause & Concrete Fix |
|---|---|---|---|---|---|
| **LIVE-B01** | **P1** | Owner live screenshot + Raw Commands | `LIVE-GAME` + `LIVE-VERIFIED` | `core/bundle_integrity.py:701-769` (`revert_autowrap`), `core/word_wrap.py:582` (`unwrap_text`), `ui/kernels/word_wrap_kernel.py:567`, `core/story_apply.py:53-77` (`inject`), `core/story_qc.py` | Multi-segment ADV dialogue (`[345] PRINT 'All Three' 'We\'re counting on you'` + `[346] SE` + `[347] PRINT 'All Three' 'again this year too♪'` -> `[348] TOUCH`) renders **`youagain`** with missing inter-segment space. Two gaps cause this: (1) `revert_autowrap` / `unwrap_text(..., preserve_blank_paragraphs=False)` discards leading/trailing `\n` per-slot via `if ln.strip()` without inserting `" "` at Latin inter-segment boundaries; (2) Auto Story `inject` / `story_qc` lacks a box-level inter-segment Latin-boundary space guard across same-box `print` records. Fix both paths + add existing-bundle health detection & 1-click repair in `bundle_integrity.py`. |

---

## Segment 07 — Story AST, Binary/v2 Codec, PA-04, Auto Word Wrap & Revert Unwrap
- **Sources:** `2027-01-01_Seg07_Story_AST_Wrap_PA04_Codec_GPT.md` (11,265 B) · `Qwen_markdown_20270101_lijxmvean.md` (22,746 B)
- **Raw Checksum:** GPT `5 BUG / 1 OVERENG / 4 OPINION` · Qwen `11 BUG (1 P1 + 10 P2) / 6 OVERENG / 7 OPINION` (Overlaps: `-3 BUG` -> **13 BUG / 7 OVERENG / 11 OPINION**).

### 7.1 BUG (13 Deduplicated — 100% Mapped)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S07-B01** | **P1** | Qwen `P1-01` | `LIVE-VERIFIED` | `core/continuation_box.py:254-368` (`delete_artificial_box` L358-364) | Reassigns `doc.records`, prunes `removed_records`, calls `_rebuild_boxes()`, and *only then* raises `RuntimeError` if `len(doc.boxes) != old_box_count - 1` with zero rollback (unlike `move_box` & `merge_artificial_continuation_boxes`). Capture `orig_records`/`orig_removed` and restore before re-raising. |
| **S07-B02** | **P2** | GPT `#1` | `SOURCE-OBSERVED` | `core/story_ast.py:264-289,367-409,491-508,764-803,901-1004` (`BoxSnapshot`) | `BoxSnapshot` omits `extra_voice_records` even though `_get_box_owned_record_indices` owns them -> `replace_box`/`delete_boxes` + Undo silently drop secondary mid-box voice cues. Carry all owned voice records + relative ordering in `BoxSnapshot`. |
| **S07-B03** | **P2** | GPT `#2` | `SOURCE-OBSERVED` | `core/continuation_box.py:631-699` (`merge_artificial_continuation_boxes`) | Infers parent from current `doc.boxes[idx - 1]` adjacency without validating parent UID -> after `move_box` or interposing a same-speaker box, Revert merges overflow into an unrelated box. Persist & validate explicit parent/root identity. |
| **S07-B04** | **P2** | **BOTH** (GPT `#3` + Qwen `P2-07`) | `SOURCE-OBSERVED` | `core/undo_journal.py:292-369` (`MasterUndoJournal.record` L331-338) | Coalescing updates `new_seg_texts` only when non-`None`, leaving stale segment list when a subsequent edit switches to `new_seg_texts=None`. Assign `prev_delta.new_seg_texts = delta.new_seg_texts` unconditionally (or refuse to coalesce across presence change). |
| **S07-B05** | **P2** | **BOTH** (GPT `#4` + Qwen `P2-09`) | `SOURCE-OBSERVED` | `core/word_wrap.py:64-106` (`iter_graphemes`) | Partial UAX #29: splits Indic GB9c conjuncts (`क्ष`), emoji tag sequences (`U+E0020-E007F`), Hangul jamo, prepend chars; ZWJ branch unconditionally consumes next codepoint (glues trailing space). |
| **S07-B06** | **P2** | **BOTH** (GPT `#5` + Qwen `P2-05`) | `SOURCE-OBSERVED` | `core/story_ast.py:1186-1190` (`from_v2_text`) | Header with `#` and non-digit suffix (`mystery#oops`) silently falls back to `_INV_CMD_MAP.get(cmd_name, 0)` (`cmd_id=0` `fade`), asymmetric with bare unknown name error. Reject non-digit explicit IDs. |
| **S07-B07** | **P2** | Qwen `P2-01` | `SOURCE-OBSERVED` | `core/word_wrap.py:357-381` (`_parse_open_tag_meta` L371) | Length gate `(8, 10, 15, 19)` excludes 17-char mixed-width hex gradients (`[RRGGBB-RRGGBBAA]`), making inner `len(p) in (6,8)` dead code -> drops carryover across box seams. Add `17` or remove length gate. |
| **S07-B08** | **P2** | Qwen `P2-02` | `SOURCE-OBSERVED` | `core/text_encoding.py:58-81` (`_is_plausible_cp932`) | Omits fullwidth Latin/digits/punct `U+FF01-FF60` & CJK Ext-A/B -> rejects valid CP932 files containing only fullwidth Latin (e.g. `ＡＢＣ１２３`). |
| **S07-B09** | **P2** | Qwen `P2-03` | `SOURCE-OBSERVED` | `core/text_encoding.py:160-184` (`encode_with_metadata`) | Normalizes only `_ -> -`; non-canonical aliases (`utf8`, `utf16le`) fail BOM checks and silently drop `has_bom=True`. Normalize via `codecs.lookup(encoding).name`. |
| **S07-B10** | **P2** | Qwen `P2-04` | `SOURCE-OBSERVED` | `core/story_ast.py:1132-1160` (`to_binary`) | Docstring claims "prevents arity changes" despite blank-speaker `print#6 -> tag#35` arity drop; `DEC-07` `"" -> " "` binary sentinel conflates empty string with genuine single space. Fix docstring only (preserve `DEC-07`). |
| **S07-B11** | **P2** | Qwen `P2-06` | `SOURCE-OBSERVED` | `core/word_wrap.py:504-686` (`wrap_text`, `unwrap_text`, `_join_unwrap_lines`) | `unwrap(wrap(x)) != x`: `_join_unwrap_lines` inserts space after `…` before Latin even when source had none; `wrap_text` splits only on `\n` while `unwrap_text` honors `break_char` + literal `\n` + CRLF/CR. |
| **S07-B12** | **P2** | Qwen `P2-08` | `LIVE-VERIFIED` | `core/continuation_box.py:335-355` (`delete_artificial_box`) | `lead_owner is None` / `is_duplicate_boundary` paths can delete a natural unowned `touch#10` between different-speaker boxes (where `_surviving_would_merge` returns False), altering original tap pacing. Protect unowned breakers. |
| **S07-B13** | **P2** | Qwen `P2-10` | `SOURCE-OBSERVED` (literal-reconstructed) | `core/script_codec.py:34-52,356-462` | Clean body line already beginning `\@@...` is not escaped by `serialize`, then unescaped to `@@...` by `parse` (1-char loss; verify on live bytes). |

### 7.2 OVERENG (7 Distinct — 100% Mapped)
- **S07-OE01 (GPT `#1`):** `core/text_encoding.py:209-221` `write_atomic_encoded` retries all `PermissionError`/`OSError` 5x with exponential backoff even for permanent errors (disk full, invalid path).
- **S07-OE02 (Qwen `OE-01`):** PA-04 artificial-box JSON sidecar (`continuation_box.py:371-599`) heavyweight for an experimental feature; privacy note: historical `misora_artificial_boxes.json` with local Windows paths remains in git history.
- **S07-OE03 (Qwen `OE-02`):** Two divergent line-join heuristics (`_join_paragraph_lines` vs `_join_unwrap_lines`, root of `S07-B11`).
- **S07-OE04 (Qwen `OE-03`):** `core/ngui_tags.py:169-230` `TagMasker._validate_pairs` is elaborate yet fails to catch an opener reordered after its closer.
- **S07-OE05 (Qwen `OE-04`):** Empty-argument sentinel zoo (`\e`, `\s`, `\S`, `\b64:`, `" "`) across v2 and binary.
- **S07-OE06 (Qwen `OE-05`):** `core/workspace.py:37-50` `normalize_search_scope` quirky legacy alias `"current file(s)" -> "opened"`.
- **S07-OE07 (Qwen `OE-06`):** 13 undo delta dataclasses in `core/undo_journal.py:38-157` (borderline / largely justified by distinct edit semantics).

### 7.3 OPINION (11 Individual Items — 100% Unbundled)
- **S07-OP01 (GPT `#1`):** AST explicit record-ownership model (`_get_box_owned_record_indices` + UID tracking) is strong; extend `BoxSnapshot` so secondary voices follow the same invariant.
- **S07-OP02 (GPT `#2`):** Binary/v2 empty-arg sentinel contract (`\e`/`\s`/`\S`/`\b64:` + `DEC-07`) is careful and well-documented.
- **S07-OP03 (GPT `#3`):** `resolve_raw_text_snapshot` fail-closed ambiguity policy is the right safety choice.
- **S07-OP04 (GPT `#4`):** Build property-based structural sequence tests (insert/move/delete/merge/undo/wrap/unwrap round-trips).
- **S07-OP05 (Qwen `OP-01`):** Honesty note on source-only limits & extractor backslash hazard (`S07-B13` needs live-byte confirmation).
- **S07-OP06 (Qwen `OP-02`):** Drop-in unittest repro snippets provided for all 10 Qwen Seg 07 findings.
- **S07-OP07 (Qwen `OP-03`):** Unify empty-arg and `break_char` contract across `wrap_text`, `unwrap_text`, and `to_binary` docstrings.
- **S07-OP08 (Qwen `OP-04`):** Privacy review: scrub git history (`git filter-repo`) if `misora_artificial_boxes.json` paths (`C:\[Gacha]\PriconneRe-TL\...`) are sensitive, and store salted hashes instead of raw `source_path`.
- **S07-OP09 (Qwen `OP-05`):** Make `delete_artificial_box` transactional and breaker-conservative (never delete unowned `touch#10`).
- **S07-OP10 (Qwen `OP-06`):** Tighten `sniff_format` (`script_codec.py:118`) so plain text containing `@@` lines isn't mis-sniffed as CSIF.
- **S07-OP11 (Qwen `OP-07`):** Credit verified-solid paths (`apply_to_document`, `move_box`/`replace_box`/`merge_artificial_continuation_boxes`, `raw_text_snapshot`, `split_lines_preserve_eol`).

---

## Segment 08 — Bundle I/O, Integrity/Health, Translation Inspector, Tier-2, LipSync & Subtitle Core
- **Sources:** `2027-01-01_Seg08_Bundle_Integrity_Tier2_Media_Core_GPT.md` (14,461 B) · `Qwen_markdown_20270101_5x3g6rz2n.md` (22,876 B)
- **Raw Checksum:** GPT `4 BUG (1 P1 + 3 P2) / 0 OVERENG / 3 OPINION` · Qwen `16 BUG (2 P1 + 14 P2) / 6 OVERENG / 7 OPINION` (Overlaps: `-4 BUG` -> **16 BUG / 6 OVERENG / 10 OPINION**). *(Qwen `bundle_import`, `subtitle_codec/scripts/session` index-only).*

### 8.1 BUG (16 Deduplicated — 100% Mapped, Including Adjudicated Dispositions)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S08-B01** | **P1** | **BOTH** (GPT `B1` + Qwen `B9`) | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `core/bundle_io.py:147-173,465-480,568-572`; `core/monobehaviour_io.py:299-319,422` | `replace_file_with_retry()` compares only `(st_mtime_ns, st_size)`, discarding SHA-256 preflight; same-size external replacements overwrite silently. Include `(st_dev, st_ino, st_ctime_ns)` + cooperative lock & digest recheck. |
| **S08-B02** | **FALSE-POS (P3)** | Qwen `B1` | **DISPROVEN (`ADJ-01`)** | `core/tier2_backup.py:61-63` (`checked_path`) | Claimed `stat.FILE_ATTRIBUTE_REPARSE_POINT` crashes Linux; Qwen Seg 10 (`OPINION-06`) proved `hasattr == True` on Linux CPython. Optional `getattr(..., 0x0400)` is P3 hygiene only. |
| **S08-B03** | **DOWNGRADED (P3)** | Qwen `B2` | **OVERSTATED (`ADJ-02`)** | `core/bundle_io.py:582-588` (`save_bundle_story`) | Shipped caller `tier2_kernel.capture()` already executes `doc._tier2_verified_sha = None` before every save. Defensive hardening: also reset at top of `save_bundle_story`. |
| **S08-B04** | **P2** | **BOTH** (GPT `B2` + Qwen `B11`) | `PROVEN-IN-SANDBOX` | `core/bundle_io.py:374-379,485-555` (`save_bundle_story`) | ADV non-target hashing/verification filters by numeric `path_id` instead of composite `(assets_file.name, path_id)` key (unlike `monobehaviour_io.py:337-415`); `elif` name fallback at `L519-526` accepts mismatched `path_id`. |
| **S08-B05** | **P2** | **BOTH** (GPT `B3` + Qwen `B10`) | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `core/bundle_io.py:113-136` (`_backup_bundle`) | Opens final `.bak` path directly via `"xb"` before copy completes (crash leaves truncated/0-byte `.bak`); copies live disk rather than verified bytes. Copy to temp, fsync, verify SHA, then atomic rename. |
| **S08-B06** | **P2** | **BOTH** (GPT `B4` + Qwen `B7`) | `PROVEN-IN-SANDBOX` | `core/installed_bundles.py:390-453` (`Audit.parallel`) | Calls `fut.result()` before sibling timeout scan; escaping exception leaves `aborted=False` so `pool.shutdown(wait=True)` blocks on stuck non-daemon workers (and hung threads can block interpreter exit). |
| **S08-B07** | **P2** | **BOTH** (Qwen `B4` + GPT `O1`) | `LIVE-VERIFIED` | `core/bundle_integrity.py:65-77,650-659,756-769` (`revert_autowrap`) | When offline (`original is None`), fallback branch calls `unwrap_text()` on ordinary slots without CDN evidence, flattening intentional hard breaks. Require CDN baseline or explicit `flatten_all=True`. |
| **S08-B08** | **P2** | Qwen `B3` | `SOURCE-OBSERVED` | `core/bundle_integrity.py:504-507` (`_translations`) | `parts[::2] = [...]` extended-slice assignment lacks local length assertion (relies solely on external `worker.check_line` equal-newline guarantee). Assert locally. |
| **S08-B09** | **P2** | Qwen `B5` | `SOURCE-OBSERVED` | `core/subtitle_doc.py:473-493` (`replace_rows`) | Does not enforce `row.uid` uniqueness -> duplicate UIDs silently collapse `capture_subtitle_snapshot.by_uid` and corrupt repeat/undo identity. Reject duplicate UIDs. |
| **S08-B10** | **P2** | Qwen `B6` | `SOURCE-OBSERVED` | `core/installed_bundles.py:163-192` (`hazards`) | `_COLOR` vs `_PAIRED` grammar inconsistency double-flags `[color=ff0000]hello[-]` as both `"unclosed NGUI tags"` and `"unbalanced NGUI color"`, blocking recovery on `Audit.pristine`. |
| **S08-B11** | **P2** | Qwen `B8` | `SOURCE-OBSERVED` (boundary-verify) | `core/bundle_integrity.py:449-458` (`quarantine`) | Cross-device quarantine parks corrupt file under `audit.resources / "_backup" / ...`. Confirm `iter_resource_bundles` & PrincessRedirector both ignore `_backup`. |
| **S08-B12** | **P2** | **BOTH** (Qwen `B12` + GPT `O3`) | `SOURCE-OBSERVED` | `core/inject_workflow.py:5,14-15,287,376-413` | Header claims zero misora imports but imports `core.story_files`/`story_family`; `build_inject_plan` propagates `stale_disk_diverged` without blocking `can_execute`. |
| **S08-B13** | **P2** | Qwen `B13` | `SOURCE-OBSERVED` | `core/installed_bundles.py:24-29,251-252` (`stamp`) | Includes `st_ctime_ns`; POSIX `chmod` triggers false "CDN file changed during scan" & cache invalidation. |
| **S08-B14** | **P2** | Qwen `B14` | `SOURCE-OBSERVED` | `core/subtitle_doc.py:68-85` (`canonical_f32`) | Accepts numeric strings (`float("1.5")`), more lenient than TypeTree float contract. |
| **S08-B15** | **P2** | Qwen `B15` | `SOURCE-OBSERVED` | `core/lipsync_others.py:152-157` (`_is_disabled`) | Treats only `bool False`/`int 0` as disabled (`0.0`/`"0"` treated as enabled). |
| **S08-B16** | **P2** | Qwen `B16` | `SOURCE-OBSERVED` | `core/lipsync_others.py:54` (`LIPSYNC_MNAME_RE`) | Lowercase-only regex without `re.I`; mixed-case `m_Name` falls back to filename. |

### 8.2 OVERENG (6 Distinct — 100% Mapped)
- **S08-OE01 (Qwen `O1`):** `core/tier2_backup.py:20,106-127` hand-rolled char-by-char JSON depth pre-scanner up to 64 MiB (~64M Python iterations).
- **S08-OE02 (Qwen `O2`):** `core/bundle_integrity.py:342-359` `_guard` runs full `audit.candidates()` tree rescan + CDN/installed reads **twice** per recovery op; Tier-2 `_atomic`/`revert_xuat` similarly re-read 2–3x.
- **S08-OE03 (Qwen `O3`):** `core/translation_inspector.py:179-188` + `installed_bundles.py:33,246-258` 2–3 full file reads per bundle per scan.
- **S08-OE04 (Qwen `O4`):** `core/monobehaviour_io.py:394-396` `verify_raw_noop` byte-stability canary (can false-fail if UnityPy re-serialization padding shifts; caller can skip no-op save).
- **S08-OE05 (Qwen `O5`):** `core/installed_bundles.py:390-453` complex thread watchdog that cannot kill stuck `ThreadPoolExecutor` threads.
- **S08-OE06 (Qwen `O6`):** `core/bundle_io.py:227-263` `dispose_unity_env` deep private attribute surgery coupled to UnityPy internals.

### 8.3 OPINION (10 Individual Items — 100% Unbundled)
- **S08-OP01 (GPT `O1`):** Make no-baseline `revert_autowrap` require CDN baseline or show explicit lossy preview before unwrapping ordinary slots.
- **S08-OP02 (GPT `O2`):** `core/bundle_io.py:312-357` `tier3` generic TextAsset fallback can pre-empt MonoBehaviour LipSync/Subtitle fallback in `core/bundle_import.py:115-148` on mixed bundles.
- **S08-OP03 (GPT `O3`):** Tie executor fresh-fingerprint check explicitly to `stale_disk_diverged` flag + positive verification ledger (Tier-2 provenance/replay, LipSync/Subtitle TypeTree & float32, codec smoke).
- **S08-OP04 (Qwen `OP1`):** Keep strong Tier-2 provenance discipline & add regression test for receipt reset on direct `save_bundle_story` callers.
- **S08-OP05 (Qwen `OP2`):** Verify C4a multi-segment box overflow grouping (`_adv_health_metrics`) matches per-tap display semantics in game.
- **S08-OP06 (Qwen `OP3`):** Document/extend `can_revert_wrap` blind spots (stripped-breaks-only & equal-count rewrap slots).
- **S08-OP07 (Qwen `OP4`):** Add garbage collection for retired SHAs in `misora_artificial_boxes.json` (currently grows indefinitely).
- **S08-OP08 (Qwen `OP5`):** Follow-up line audit needed for `subtitle_codec.py`, `subtitle_scripts.py`, `subtitle_session.py`, and `bundle_import.py` (Qwen index-only).
- **S08-OP09 (Qwen `OP6`):** Clarify Windows-only vs cross-platform POSIX support policy across `installed_bundles`/`tier2_backup`.
- **S08-OP10 (Qwen `OP7`):** Remove `__main__.__spec__.name == "core.story_workflow"` process-global UnityPy warning filter side effect in `core/bundle_io.py:41-45`.

---

## Segment 09 — CAT ADV State Machine, Local Overrides & Calibrated Ruler
- **Sources:** `2027-01-01_Seg09_CAT_ADV_Commands_Edits_Ruler_GPT.md` (9,790 B) · `Qwen_markdown_20270101_f7q5cpqfj.md` (15,085 B)
- **Raw Checksum:** GPT `2 BUG (1 P1 + 1 P2) / 3 OVERENG / 3 OPINION` · Qwen `5 BUG (5 P2) / 6 OVERENG / 6 OPINION` (Overlaps: `-1 BUG`, `-2 OE` -> **6 BUG / 7 OVERENG / 9 OPINION**).

### 9.1 BUG (6 Deduplicated — 100% Mapped, Including `ADJ-09`)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S09-B01** | **P2 (DOWNGRADED FROM P1 via `ADJ-09`)** | **BOTH** (GPT `P1` + Qwen `P2-5`) | **ADJUDICATED (`ADJ-09`)** + `LIVE-VERIFIED` | `core/story_ast.py:43-78,1186-1197` (`_CMD_MAP`, `from_v2_text`); `core/adv_commands.py:17-60` | **Real `.unity3d` binaries are NOT broken** (they emit official Cygames numeric IDs: `7=TAG, 8=GOTO, 11=CHOICE, 41=WINDOW_VISIBLE`). The actual bug is narrower: **hand-authored bare-name `.v2.txt` lines without `#id`** (`bgm`, `se`, `wait`, `choice`, `choice_jump`, `flag_jump`) resolve via legacy `_INV_CMD_MAP` to conflicting IDs (`7, 8, 11, 91, 92, 122`). Fix/normalize or warn fail-closed ONLY at bare-name `.v2.txt` import; never alter real binary official IDs. |
| **S09-B02** | **P2 (NARROWED via `ADJ-09`)** | GPT `P2` | **ADJUDICATED (`ADJ-09`)** + `LIVE-VERIFIED` | `core/story_ast.py:49-58`; `core/adv_commands.py:60,99` | Same root cause as `S09-B01`: bare-name `.v2.txt` `bloom` (without `#41`) or `window_visible` (without `#41`) maps to `41`/`80` via legacy `_INV_CMD_MAP`. Real binary `[349] bloom 'false' \| 41 WINDOW_VISIBLE` is already valid official `41`. |
| **S09-B03** | **P2** | Qwen `P2-1` | `SOURCE-OBSERVED` | `ui/kernels/adv_host_kernel.py:654` (`_on_quick_edit_changed`) | `self.logger.exception(f"Quick Edit inject_box failed for box {box_idx}:", exc)` passes stray positional arg to %-format logger (`TypeError` inside `logging`). |
| **S09-B04** | **P2** | Qwen `P2-2` | `SOURCE-OBSERVED` | `ui/kernels/adv_host_kernel.py:501-528,548-553` (`_refresh_quick_edit_pane`) | Raw-tab branch (`_bottom_tab != "quick_edit"`) clears `live_sess["dirty"]=False` without flushing to undo journal (unlike active-tab branch `L548-553`), risking dropped QE undo entry if external mutation lands mid-idle. |
| **S09-B05** | **P2** | Qwen `P2-3` | `SOURCE-OBSERVED` | `core/adv_commands.py:216-217` (`BoxAdvState.field`) | Emits `"Default (~Normal)"` for any command other than `TEXT_SIZE` (wrong for `WINDOW_VISIBLE` or future tracked commands). Gate explicitly on `(TEXT_SIZE, CHANGE_WINDOW)`. |
| **S09-B06** | **P2** | Qwen `P2-4` | `LIVE-VERIFIED` | `ui/kernels/adv_host_kernel.py:1557-1578` (`ensure_clean_editor_and_ruler_packed`) | If `dual_target_frame` differs from `clean_row.master`, `pack(before=clean_row)` raises `TclError` which is silently swallowed -> ruler stays unpacked with no retry. Verify shared parent. |

### 9.2 OVERENG (7 Distinct — 100% Mapped)
- **S09-OE01 (BOTH: GPT `O1` + Qwen `O-6`):** `ui/adv_inspector.py:173-194,240-288` coupled to private ttk `.popdown.f.l` internals + 10 per-digit bindings.
- **S09-OE02 (BOTH: GPT `O2` + Qwen `O-1`):** `core/adv_edits.py` + `adv_host_kernel.py:1102` repeats full-record detached deepcopy/re-simulation ~5x per single ADV edit.
- **S09-OE03 (GPT `O3`):** `adv_host_kernel.py:1476-1589,1760-1794` 4 overlapping ruler scheduling mechanisms (retry timer, Map hook, pack reconciliation, coalesced idle redraw).
- **S09-OE04 (Qwen `O-2`):** `core/ruler_tiers.py` maintains dual parallel ruler models (legacy 5-tier + calibrated 7-step `s23-normal`) + hardcoded palette constants.
- **S09-OE05 (Qwen `O-3`):** `core/adv_commands.py:301` monotonic branch taint + `adv_edits.py:238-240` global branch veto disables ruler/inspector for most real scripts after first branch.
- **S09-OE06 (Qwen `O-4`):** `adv_host_kernel.py:329-331` vs `356-364` duplicate `search_hit` removal on `_as_box0_card.txt_summary` + blanket `except Exception: pass`.
- **S09-OE07 (Qwen `O-5`):** `adv_host_kernel.py:1047-1050,1102` mega-token packs full `snapshot(doc)` and rebuilds/value-compares entire `AdvEditProposal` twice per apply.

### 9.3 OPINION (9 Individual Items — 100% Unbundled)
- **S09-OP01 (GPT `O4`):** Core edit transaction, tombstone handling, replay matching, and `_adv_flush` discipline are strong — preserve.
- **S09-OP02 (GPT `O5`):** `s23-normal` ruler arithmetic is coherent; keep `"assumed"`/`"estimated"` status labels honest.
- **S09-OP03 (GPT `O6`):** Add paired real-binary vs bare-name `.v2.txt` fixture matrix covering IDs `7/8/11/41/80/91/92/122`.
- **S09-OP04 (Qwen `#1`):** Show last-known setter with uncertainty badge after branches, and relax global branch veto when branch occurs *after* consumer range.
- **S09-OP05 (Qwen `#2`):** Add regression test for dirty QE session + Raw-tab switch (`S09-B04`).
- **S09-OP06 (Qwen `#3`):** Accept `"1"`/`"0"` alongside `"true"`/`"false"` for `WINDOW_VISIBLE` if legacy scripts emit numeric booleans.
- **S09-OP07 (Qwen `#4`):** Normalize bare-name `.v2.txt` IDs cleanly in `from_v2_text` (`S09-B01`).
- **S09-OP08 (Qwen `#5`):** Verified-solid praise: Probe 1 local override isolation/replay, `_dispose_picker` grab cleanup, `_on_dialogue_key_up/down` bounds.
- **S09-OP09 (Qwen `#6`):** Coverage note: Probe 3 rapid-switch UI race remains source-observed only (no live Tk loop in sandbox).

---

## Segment 10 — XUAT Stack, Search Engine & Glossary v4 Core/Desktop
- **Sources:** `2027-01-01_Seg10_XUAT_Search_GlossaryV4_Core_GPT.md` (10,406 B) · `Qwen_markdown_20270101_zveed7cbj.md` (16,629 B)
- **Raw Checksum:** GPT `4 BUG (1 P1 + 3 P2) / 1 OVERENG / 3 OPINION` · Qwen `7 BUG (1 P1 + 6 P2) / 4 OVERENG / 7 OPINION` (Overlaps: `-2 BUG` -> **9 BUG / 5 OVERENG / 10 OPINION**).

### 10.1 BUG (9 Deduplicated — 100% Mapped)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S10-B01** | **P1** | **BOTH** (GPT `S10-01` + Qwen `BUG-03`) | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `core/search_engine.py:488-583,858-878,1230-1245` (`validate_safe_regex_pattern`) | Rejects adjacent overlapping unbounded repeats only at `len >= 3`, admitting quadratic `a*a*Z`/`a*a*b` (`1.58s–7.39s` at 2k–4k chars, multi-minute hang at 65k line cap) with no intra-line cancellation/timeout. Lower threshold to 2 and add execution timeout/worker boundary. |
| **S10-B02** | **P1** | Qwen `BUG-01` | `PROVEN-IN-SANDBOX` | `core/xunity_sync.py:503-832` (`batch_sync` L788-829) | Multi-file token sync commits `a.txt`, fails on `b.txt`, reports token as `io_failed`, and never rolls back `a.txt` (next retry hits spurious C1 differing-old-value conflict). Track `written_files` and restore snapshots on failure. |
| **S10-B03** | **P2** | GPT `S10-02` | `PROVEN-IN-SANDBOX` | `core/xuat_index.py:160-171,311-317,481-493,550-582` (`resolve_xuat_text_roots._add`) | Dedupes by `p.resolve()` while retaining unresolved `p`; symlink alias listed before real root suppresses valid real root, then `_canonical()` rejects alias -> empty `EXCLUDED` (`complete=True`) cache. Validate before claiming dedupe key. |
| **S10-B04** | **P2** | **BOTH** (GPT `S10-03` + Qwen `BUG-07`) | `PROVEN-IN-SANDBOX` | `core/glossary_v4/masking.py:48-65,323-377` (`PROTECTED_SPAN_RE`, `substitute`) | Protects `[url=...]` markup but NOT bare `scheme://...` URIs containing Japanese glossary terms -> raw URLs get masked/translated. Add bare-URI protected span branch. |
| **S10-B05** | **P2** | GPT `S10-04` | `SOURCE-OBSERVED` | `core/glossary_v4/catalog.py:140-211` (`export_snapshot_bundle`, `load_snapshot_bundle`) | Export checks 4 MiB per file (9 files = up to 36 MiB+) without aggregate check, while loader rejects `> 32 MiB`. Enforce one consistent aggregate limit in both. |
| **S10-B06** | **P2** | Qwen `BUG-02` | `PROVEN-IN-SANDBOX` | `core/xunity_sync.py:25,217-236`; `core/xuat_index.py:48,90-101` (`escape_xuat_value`, `unescape_xuat_value`) | Non-bijective for literal `\n` (`C:\new` -> `C:\\new`) and odd backslashes before real LF (gains a backslash). *Caution:* preserve XUnity MAP-063 parity (`test_stab_w1_07`). |
| **S10-B07** | **P2** | Qwen `BUG-04` | `PROVEN-IN-SANDBOX` | `core/search_engine.py:265-289,319-485` (`_check_raw_folded_alternations`, `_check_branch_list_overlap`) | False-rejects linear disjoint alternations `(a|b)+c` and fixed `(a|a){2}` while allowing `[ab]+c`; misreports non-nullable overlaps as `"quantified nullable alternation"`. |
| **S10-B08** | **P2** | Qwen `BUG-05` | `PROVEN-IN-SANDBOX` | `core/search_engine.py:739-796` (`_norm_search_with_spans`) vs `story_ast.py:131-141` (`norm_search`) | Per-token NFKC diverges from whole-string NFKC on cross-token compositions (Hangul jamo `가` -> missed ignore-whitespace match). |
| **S10-B09** | **P2** | Qwen `BUG-06` | `PROVEN-IN-SANDBOX` | `core/text_encoding.py:83-157` (`detect_encoding_and_decode`) | BOM-less UTF-16LE mis-decoded as UTF-8 with embedded `\x00` NULs despite error claiming UTF-16 was tried. Add BOM-less UTF-16/NUL guard and fix error message. |

### 10.2 OVERENG (5 Distinct — 100% Mapped)
- **S10-OE01 (GPT `S10-OE01`):** `core/search_engine.py:43-49,511-526` `MAX_FINITE_REPEAT = 1000` rejects safe fixed-width `\d{1001}` as "unsafe regex".
- **S10-OE02 (Qwen `OVERENG-01`):** Two parallel regex parsers (~500 LOC) in `core/search_engine.py:71-583` (`sre_parse` + hand-rolled tokenizer) that still fail both ways (`S10-B01`/`S10-B07`).
- **S10-OE03 (Qwen `OVERENG-02`):** `core/xunity_sync.py:26,583-589` branches production read path on `Path.read_bytes is not _STDLIB_PATH_READ_BYTES` for test monkeypatching.
- **S10-OE04 (Qwen `OVERENG-03`):** Hardcoded game-data exceptions baked into engine logic (`core/glossary_v4/units.py` Yuni/Chieru/Djeeta/Lyrael/guests & `worker.py:246-250` Uzuki/BondStory_1124); move to versioned glossary exception table.
- **S10-OE05 (Qwen `OVERENG-04`):** `core/xuat_index.py:483-538` per-component `lstat` + double ctypes `_verify_open` per file read; cache ancestor checks per root.

### 10.3 OPINION (10 Individual Items — 100% Unbundled)
- **S10-OP01 (GPT `#1`):** Make regex safety a bounded execution contract rather than purely static heuristics.
- **S10-OP02 (GPT `#2`):** Separate XUAT candidate root discovery from accepted canonical root identity (`S10-B03`).
- **S10-OP03 (GPT `#3`):** Centralize protected-span inventory (including bare URLs) + parity tests across masking & desktop modules.
- **S10-OP04 (Qwen `OPINION-01`):** Document XUAT freshness checks honestly as best-effort TOCTOU guards (not cross-process file locks).
- **S10-OP05 (Qwen `OPINION-02`):** `XuatEntry.provenance` (`xuat_index.py:232`) stores filename-only; use root-relative path to disambiguate colliding basenames.
- **S10-OP06 (Qwen `OPINION-03`):** Fix misleading `utf-16` decode error (`text_encoding.py`) and `"quantified nullable alternation"` error (`search_engine.py`).
- **S10-OP07 (Qwen `OPINION-04`):** Align `batch_sync` with `execute_cleanup` per-file snapshot restore + explicit partial-success reporting.
- **S10-OP08 (Qwen `OPINION-05`):** Glossary v4 core (nonces, catalog limits, ruby `%3D`, XU003, honorifics) is solid — preserve.
- **S10-OP09 (Qwen `OPINION-06`):** Disproved 2 extraction artifacts (`UNIT_VARIANT_RE`, `_directory` UNC tuple) + live-proved `stat.FILE_ATTRIBUTE_REPARSE_POINT` exists on Linux CPython (`ADJ-01`).
- **S10-OP10 (Qwen `OPINION-07`):** Recommended fix priority order: `S10-B02` -> `S10-B01`/`B07` -> `S10-B06` -> `S10-B08`/`B09` -> `S10-B04`.

---

## Segment 11 — MTL Engine, Offline Plugins, MeCab Supervisor & Security/Win32
- **Sources:** `2027-01-01_Seg11_MTL_Plugins_MeCab_Security_Win32_GPT.md` (16,406 B) · `Qwen_markdown_20270101_69d0ord17.md` (17,017 B)
- **Raw Checksum:** GPT `5 BUG (1 P1 + 4 P2) / 1 OVERENG / 3 OPINION` · Qwen `11 BUG (8 P2 + 3 P3) / 6 OVERENG / 8 OPINION` (Overlaps: `-1 BUG` -> **15 BUG / 7 OVERENG / 11 OPINION**).

### 11.1 BUG (15 Deduplicated — 100% Mapped Individually)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S11-B01** | **P1** | GPT `BUG-11-01` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `core/mtl_engine.py:165-200,547-582` (`_validate_llm_endpoint_url`, `_translate_llm`) | Non-loopback plaintext HTTP rejected only when separate `api_key` is non-empty; URL userinfo or `?api_key=SECRET` bypasses guard (and redirect validator) when `llm_api_key == ""`. Reject URL userinfo & credential query params. |
| **S11-B02** | **P2** | **BOTH** (GPT `BUG-11-02` + Qwen `BUG-11.6`) | `PROVEN-IN-SANDBOX` | `core/logger.py:89-107,122-192` (`_file_writer_loop`, `close`) | Entry dequeued and skipped after `_stop_event` is never counted in `dropped_on_close_count`, letting `close()` return `True` while entries were silently lost. Count worker-discarded entries and return `False`. |
| **S11-B03** | **P2** | GPT `BUG-11-03` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `core/mecab/supervisor.py:50-60,967-970`; `core/mecab/formatter.py:157-187,536-557` | Formatter splits unencodable runs only for CP932 (`is_cp932`), not EUC-JP -> emoji/non-EUC-JP chars raise `UnicodeEncodeError` in strict supervisor encode. Generalize splitter to active non-UTF-8 charset. |
| **S11-B04** | **P2** | GPT `BUG-11-04` | `PROVEN-IN-SANDBOX` | `core/mtl_engine.py:354-356`; `core/mtl_plugins/atlas_supervisor.py:371-380,400-418` | `MTLConfig.from_dict` lacks `math.isfinite`/range check on timeouts (`1e309` -> `inf` disables ATLAS request deadline permanently). Validate finite bounded numbers on load and in supervisor. |
| **S11-B05** | **P2** | GPT `BUG-11-05` | `SOURCE-OBSERVED` | `core/mecab/python_backend.py:85-125`; `core/mecab/runtime.py:602-636` | Stuck native `fugashi`/`MeCab` call holds RLock; `MecabRuntime.shutdown` calls `python_backend.shutdown` synchronously *before* 1.5s join timeout -> blocks teardown indefinitely. Isolate in killable process or document limitation. |
| **S11-B06** | **P2** | Qwen `BUG-11.1` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `core/ngui_tags.py:128-166` (`TagMasker.TOKEN_REGEX`, `mask`) | Leaves orphan `[/rub]`, empty `[rub:]base[/rub]`, and bare `\r` unprotected (formatter already widened `[rub:[^\]]*\]` & `\r`). Align `TOKEN_REGEX` with formatter. |
| **S11-B07** | **P2** | Qwen `BUG-11.2` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `core/ngui_tags.py:199-228` (`TagMasker.unmask`); `core/mtl_engine.py:377-455` | `unmask(strict=True)` ignores foreign/engine-invented `__M_99__` markers not in `tag_map`, and LLM/Google/DeepL lack output marker post-check. Reject unknown markers in strict unmask. |
| **S11-B08** | **P2** | Qwen `BUG-11.3` | `PROVEN-IN-SANDBOX` | `core/mtl_plugins/__init__.py:29-52` (`_QUERY_SECRET_RE`, `scrub_secrets`) | Query redaction misses `apikey`, `api-key`, `password`, `secret`, `auth`, `client_secret` -> secrets leak in diagnostics. |
| **S11-B09** | **P2** | Qwen `BUG-11.4` | `PROVEN-IN-SANDBOX` | `core/security.py:33-77` (`protect_secret` L43-44) | Returns plaintext silently on non-Windows instead of failing closed or requiring explicit dev opt-in. |
| **S11-B10** | **P2** | Qwen `BUG-11.5` | `SOURCE-OBSERVED` | `core/mtl_engine.py:497-587` (`_translate_llm`, `_translate_deepl`) | Lack `dpapi:` unresolved-ciphertext send guard (unlike `custom_http_plugin`), risking transmitting raw `dpapi:...` ciphertext to third-party APIs on decrypt failure. |
| **S11-B11** | **P2** | Qwen `BUG-11.7` | `SOURCE-OBSERVED` | `core/logger.py` (`log`, `_start_writer_thread_if_needed`, `close`, `_write_entry_to_file`) | Lock-order inversion (`_lock` -> `_writer_lock` vs `close` holding `_writer_lock` across two 1s joins while writer error path needs `_lock`) can stall all producers (incl. UI thread) ~2 s. |
| **S11-B12** | **P2 / VERIFY-ABI** | **BOTH** (Qwen `BUG-11.8` + GPT `OPINION-11-02`) | `SOURCE-OBSERVED` | `core/mtl_plugins/atlas_worker.py:143-185` (`translate`) | Ignores `TranslatePair` `size` out-param and reads NUL-terminated `ctypes.string_at(outp.value)`. Confirm vendor `AtleCont.dll` ABI before using `size.value` as exact byte length (use NUL-bounded cap). |
| **S11-B13** | **P3** | Qwen `BUG-11.9` | `SOURCE-OBSERVED` | `core/setup_wizard.py:190-245` (`validate_glossary_v4_folder`, `_discover_glossary_v4_dir`) | Touches private `snapshot._index` without catching `AttributeError`; `child.resolve()` doesn't catch `RuntimeError` on symlink loops. |
| **S11-B14** | **P3** | Qwen `BUG-11.10` | `SOURCE-OBSERVED` | `core/mtl_plugins/custom_cli_plugin.py:91-95,153-158` (`_spawn.kill`, `_exchange`) | On POSIX `finally` block, `child.wait(timeout=2)` raising `TimeoutExpired` can mask the original `TimeoutError`/`ValueError`. Wrap kill/wait in `try/except`. |
| **S11-B15** | **P3** | Qwen `BUG-11.11` | `SOURCE-OBSERVED` | `core/win32_process.py:505-520` (`_poll_exit`) | `return res != _WAIT_FAILED` absent (`res != _WAIT_TIMEOUT` treats `WAIT_FAILED` as finished with `code=None`). Handle `WAIT_FAILED` explicitly. |

### 11.2 OVERENG (7 Distinct — 100% Mapped)
- **S11-OE01 (GPT `OVERENG-11-01`):** `core/win32_process.py:462-481` passes `SystemRoot`-only env to arbitrary user Custom Offline CLI tools (breaks tools needing `PATH`/`TEMP`/`USERPROFILE`). Allow opt-in env allowlist tied to consent.
- **S11-OE02 (Qwen `OVERENG-11.1`):** Near-duplicate supervisors (`atlas_supervisor.py` 888L + `mecab/supervisor.py` 1043L = ~1900L parallel machinery); extract shared `SingleFlightSupervisor`.
- **S11-OE03 (Qwen `OVERENG-11.2`):** `core/logger.py` over-engineered multi-lock/barrier state directly caused `S11-B02`/`S11-B11`; simplify to 1 lock + 1 queue + sentinel.
- **S11-OE04 (Qwen `OVERENG-11.3`):** `custom_cli_plugin.py:170-186` re-serializes `json.dumps` consent identity every 20 ms inside `_exchange.check`; cache & invalidate on config change.
- **S11-OE05 (Qwen `OVERENG-11.4`):** `win32_process.py` 1s `ActiveProcesses` polling teardown could be a single `WaitForSingleObject` on the Job handle.
- **S11-OE06 (Qwen `OVERENG-11.5`):** `core/mecab/formatter.py:26-33` `_WIDENED_PATTERN` string-replaces `TagMasker.TOKEN_REGEX.pattern` at import time (brittle coupling; share compiled constant).
- **S11-OE07 (Qwen `OVERENG-11.6`):** `core/mtl_engine.py:115-141` `_open_url_safe` disables redirect hardening whenever `urllib.request.urlopen` is monkeypatched; inject opener explicitly instead of sniffing globals.

### 11.3 OPINION (11 Individual Items — 100% Unbundled)
- **S11-OP01 (GPT `OPINION-11-01`):** Keep prominent disclosure that Custom CLI consent & Win32 Job containment != security sandbox.
- **S11-OP02 (GPT `OPINION-11-02`):** Verify vendor `AtleCont.dll` `size` out-parameter ABI on Windows before altering `ctypes.string_at(outp.value)`.
- **S11-OP03 (GPT `OPINION-11-03`):** Decide explicitly whether same-user post-consent executable swap race belongs in threat model (plus solid checks summary for offline HTTP loopback, Quick Launch, Custom CLI, Sugoi).
- **S11-OP04 (Qwen `OPINION-11.1`):** Enforce uniform fail-closed posture across DPAPI (`security.py`), `dpapi:` send guards (`mtl_engine.py`), and `strict` unmask.
- **S11-OP05 (Qwen `OPINION-11.2`):** Establish one `TagMasker` protection truth shared directly by `mecab/formatter.py`.
- **S11-OP06 (Qwen `OPINION-11.3`):** Simplify `core/logger.py` to single-lock + sentinel queue to eliminate lock inversion & dropped-count drift.
- **S11-OP07 (Qwen `OPINION-11.4`):** Unify `atlas_supervisor` & `mecab/supervisor` onto a shared base keeping MeCab's `validate_resolved_path_with_dotdot_no_reparse`.
- **S11-OP08 (Qwen `OPINION-11.5`):** Honor ATLAS `size` out-param safely after ABI check (`S11-B12`).
- **S11-OP09 (Qwen `OPINION-11.6`):** Drop `_open_url_safe` global monkeypatch detection in favor of explicit dependency injection.
- **S11-OP10 (Qwen `OPINION-11.7`):** Replace private `snapshot._index` access in `setup_wizard.py` with public API.
- **S11-OP11 (Qwen `OPINION-11.8`):** Retain solid Custom CLI / loopback HTTP / Quick Launch / Sugoi / ATLAS CP932 & PE header verification patterns.
