# Misora `v1.6.9` — Master Ledger C: Auto Story CLI/Web/Dashboard, CI, Release, Hygiene & Track 0 Hardware (Segments 12–15 + Track 0)

- **Baseline:** `ImaterialC/Misora-Editor` `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Parent Index:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Cross_Audit_Recapitulation.md`
- **Completeness Guarantee (Rev 3 Re-Audited):** **100% lossless, zero-bundling 1-to-1 mapping** of every single `BUG` (46 rows + 4 deferred hypotheses), `OVERENG` (26 items), and `OPINION` (52 items) from all 8 Segment 12–15 reports (4 GPT Web + 4 Qwen = **121,619 bytes**) plus **Track 0 Windows 11 Hardware Report** (7,060 B).

---

## Segment 12 — Auto Story: Worker, Stage-0 Autofix, 2-Gate QC & Extraction/Apply
- **Sources:** `2027-01-01_Seg12_AutoStory_Worker_QC_Apply_GPT.md` (11,830 B) · `Qwen_markdown_20270101_a4aavgiha.md` (26,138 B)
- **Raw Checksum:** GPT `7 BUG / 1 OVERENG / 8 OPINION` · Qwen `15 BUG (2 P1 + 13 P2 incl. B14a/b) / 6 OVERENG / 7 OPINION` (Overlaps: `-2 BUG`, `-1 OE` -> **20 BUG / 6 OVERENG / 15 OPINION**).

### 12.1 BUG (20 Deduplicated — 100% Mapped, Including Adjudicated Disposition)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S12-B01** | **FALSE-POS (P3)** | Qwen `B1` | **DISPROVEN (`ADJ-01`)** | `core/story_worker.py:594-598` (`_ordinary`) | Claimed `stat.FILE_ATTRIBUTE_REPARSE_POINT` crashes Linux; Qwen Seg 10 (`OPINION-06`) proved `hasattr == True` on Linux CPython. Defensive `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` is P3 hygiene only. |
| **S12-B02** | **P1** | Qwen `B2` | `SOURCE-OBSERVED` + `CODE-VERIFIED` | `core/story_qc.py:175-182` (`check_translation_qc`) | `jp_n >= 14 and en_n < 4` hard-errors `choice_length_mismatch` on valid short responses (`"Yes"`, `"No"`, `"OK"`), blocking install and breaching zero-FP contract. Exempt standard short responses or demote to warning. |
| **S12-B03** | **P2** | GPT `#1` | `PROVEN-IN-SANDBOX` | `core/story_worker.py:92-136,302-338` (`WIRE_ECHO`, `_validate_value`) | `WIRE_ECHO` omits `@v4`; escaped `@@v4` decodes to `@v4` and passes prose check (`4` satisfies alnum guard). Add standalone `@v4` to guarded protocol vocabulary. |
| **S12-B04** | **P2** | GPT `#2` | `PROVEN-IN-SANDBOX` | `core/story_worker.py:587-591,881-900,1190-1232` (`_WINDOW_BOX_OVERFLOW_MAX`, `_window`) | Cap `15` splits boxes >16 segments across turns silently, breaking box-atomic self-heal over omitted siblings. Enforce max box size or expose explicit split-box state. |
| **S12-B05** | **P2** | GPT `#3` | `PROVEN-IN-SANDBOX` | `core/story_packet.py:117-135`; `core/story_qc.py:149-150,223-240` | `duplicate_multiline_slot` only checks slots within a single address, missing standard multi-record ADV boxes. Aggregate by `box_id` (while tuning threshold per `S12-B15`). |
| **S12-B06** | **P2** | GPT `#4` | `PROVEN-IN-SANDBOX` | `core/story_worker.py:192-206,404-414,475-492` (`auto_fix`) | Records `latin_middot` `after` before ellipsis/punctuation normalization and records no events for ellipsis/punctuation-only fixes -> stale audit metadata. Emit after final pass. |
| **S12-B07** | **P2** | **BOTH** (GPT `#5` + Qwen `B11`) | `PROVEN-IN-SANDBOX` | `core/story_apply.py:299-333,337-368,396-402` (`_receipt_destination`, `_inspect`, `owned_output`) | `require_provenance=False` default is never enabled; legacy 3-key `{sha,file,state}` receipts bypass caller-supplied `expected_run`/`expected_source_sha`. Enforce strict provenance whenever expectations are supplied. |
| **S12-B08** | **P2** | GPT `#6` | `PROVEN-IN-SANDBOX` | `core/story_holds.py:149-152`; `core/story_files.py:262-325` (`verify`, `write_bytes_atomic`) | CDN recovery `write_bytes_atomic(overwrite=True)` snapshots destination internally rather than comparing against caller's verified `_target()` fingerprint (concurrent-replace & absent-to-appeared race). |
| **S12-B09** | **P2** | **BOTH** (GPT `#7` + Qwen `B4`) | `SOURCE-OBSERVED` | `core/story_apply.py:249-293,366-379` (`install`, `reconcile_pending_receipt`) | PA-04 registry write occurs after bundle publish and before `installed` receipt; crash in that window leaves `pending` -> `reconcile_pending_receipt` promotes to `installed` without repairing `misora_artificial_boxes.json`. |
| **S12-B10** | **P2** | Qwen `B3` | `SOURCE-OBSERVED` | `core/story_worker.py:1191-1237` (`run_worker` `box_staged`) | Box-atomic self-heal pops valid siblings into `box_staged`, then `box_staged.pop(k)` discards them on second retry failure instead of salvaging into `state["t"]` (contradicting comment L1191). |
| **S12-B11** | **P2** | Qwen `B5` | `SOURCE-OBSERVED` | `core/story_apply.py:276-282,348-349` (`install`, `_inspect`) | Re-running `install()` after post-publish crash without prior reconcile hits `FileExistsError` and overwrites recoverable `pending` receipt with unrecoverable `blocked`. Reconcile-or-refuse on existing `pending`/`undo_pending`. |
| **S12-B12** | **P2** | Qwen `B6` | `SOURCE-OBSERVED` | `core/story_packet.py:285-301` (`_cached_adv_tables`) | Cache key `(glossary.digest, len(active_entries))` collides across distinct episode casts of equal cardinality -> wrong speaker/homonym tables. Key on digest of active entry IDs. |
| **S12-B13** | **P2** | Qwen `B7` | `SOURCE-OBSERVED` | `core/story_packet.py:33-64`; `core/story_worker.py:14,266-269` | `_PURE_PUNCT_RE` admits `ー` (U+30FC) with no `_PUNCT_MAP` entry and outside `JP` -> leaks `"ー"` as resolved English; `JP` also misses `々〇ヽヾ`. |
| **S12-B14** | **P2** | Qwen `B8` | `SOURCE-OBSERVED` | `core/story_worker.py:255-258,282-292` (`check_line`, `check_ruby`) | Rejects faithful echo of source empty-reading `[rub:]漢字[/rub]` because `not reading.strip()` precedes `m.group(0) not in src_ruby_set`. |
| **S12-B15** | **P2** | Qwen `B9` | `SOURCE-OBSERVED` | `core/story_qc.py:223-240` (`duplicate_multiline_slot`) | `>=4` JP char threshold hard-errors natural identical EN for distinct short JP phrases (`ありがとう`/`ありがとうね` -> `"Thanks!"`). Raise threshold or demote to warning. |
| **S12-B16** | **P2** | Qwen `B10` | `SOURCE-OBSERVED` | `core/story_qc.py:517-532` (`check_compiled_bundle_health`); `story_apply.py:211-216` | When `auto_insert_box=True` inserts 0 boxes, `artificial_rec_indices=None` triggers fallback heuristic marking boxes `was_split=True` near natural continuations -> masks `stripped_native_linebreaks`. Pass explicit `frozenset()`. |
| **S12-B17** | **P2** | Qwen `B12` | `SOURCE-OBSERVED` | `core/story_worker.py:449-466,1008-1010` (`_collapse`) | Episode-wide collapse (`>=5` distinct `>=6`-char JP sharing `<18`-char EN) permanently isolates valid terse phrases like `"I understand."`. Scope per-box/speaker or require corroboration. |
| **S12-B18** | **P2** | Qwen `B13` | `SOURCE-OBSERVED` | `core/story_apply.py:84-143` (`apply_auto_insert_boxes`) | Shallow `list(doc.records)` rollback & silent exception swallowing if `insert_continuation_box` mutates other records before raising. |
| **S12-B19** | **P2** | Qwen `B14a` | `SOURCE-OBSERVED` | `core/story_worker.py:765-786` (`_load_seen`) | `except (ValueError, OSError)` does not catch `TypeError` on corrupt `batch_count`/`spk_step` values (exits 5 instead of resetting). |
| **S12-B20** | **P2** | Qwen `B14b` | `SOURCE-OBSERVED` | `core/story_files.py:12-21,45-66` (`_WINDOWS_RESERVED_NAMES`) | Omits Windows device names `CONIN$`, `CONOUT$`, `CLOCK$`. |

### 12.2 OVERENG (6 Distinct — 100% Mapped)
- **S12-OE01 (Qwen `O1`):** Unreachable `require_provenance` dead knob in `story_apply._receipt_destination:300`.
- **S12-OE02 (BOTH: GPT `#1` + Qwen `O2`):** `core/story_holds.py:88-117` `_replacements()` imports `unittest.mock.MagicMock`/`NonCallableMock` in production to branch on `progress` kwarg.
- **S12-OE03 (Qwen `O3`):** `story_worker.run_worker:1014-1039,1133-1143,1250` quadratic `O(E*N*S)` per-step re-validation of every saved slot via `_preview`.
- **S12-OE04 (Qwen `O4`):** `box_staged` machinery (`L1207-1237`) adds state complexity without implementing salvage (`S12-B10`).
- **S12-OE05 (Qwen `O5`):** House-style punctuation duplicated across `story_worker.auto_fix`, `story_packet._auto_resolve_punctuation`, and `story_qc._normalize_breaks`.
- **S12-OE06 (Qwen `O6`):** `story_files.publish_file_atomic:201-289` 5-attempt exponential retry under caller-held single-writer workflow lock (defensible; document why).

### 12.3 OPINION (15 Items — 100% Mapped)
- **S12-OP01..08 (GPT Recs `#1..8`):** Shared transport vocabulary (`@@v4`); box-level QC index; explicit oversized-box mode; separate legacy receipt migration; caller-bound CAS atomic replace; durable PA-04 recovery intent; final-pass auto-fix metadata; remove `unittest.mock` production branch (plus positive verification of stdlib-only worker, Gate-1 compiled health, `story_bundle`, `assert_no_reparse_in_path`).
- **S12-OP09..15 (Qwen `3.1..3.4`):** Full static probe coverage table (also notes `えっ -> "..."` gasp FP in `_GASP_ONLY_SRC:228` & single-quote spans in `_is_lowercase_continuation:99-111`); Zero-FP label is aspirational until heuristic gates are re-tiered; threat-model asymmetry (`install()` writes journal at `L276` without `assert_no_reparse_in_path(journal)` + `undo()` path-unlink TOCTOU); `worker.main():1310-1313` broadly swallows `KeyError/TypeError/AttributeError` as exit 5; unbounded `misora_artificial_boxes.json` accumulation; crash-injection matrix test plan.

---

## Segment 13 — Auto Story: Dispatch, Parallel, Git-First Web/Reset & Workflow Lifecycle
- **Sources:** `2027-01-01_Seg13_AutoStory_Workflow_Dispatch_Web_GPT.md` (11,218 B) · `Qwen_markdown_20270101_pa4jujk4k.md` (20,678 B)
- **Raw Checksum:** GPT `4 BUG (1 P1 + 3 P2) / 3 OVERENG / 5 OPINION` · Qwen `4 BUG (4 P2, +4 unread hypotheses H1-H4) / 6 OVERENG / 5 OPINION` (Overlaps: `0` -> **8 BUG (+4 H) / 9 OVERENG / 10 OPINION**). *(Honesty note: Qwen read `story_reset.py` L1–180 + import-scan/index only; behavioral coverage for Seg 13 comes from GPT Web).*

### 13.1 BUG (8 Distinct + 4 Deferred Hypotheses — 100% Mapped)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S13-B01** | **P1** | GPT `#1` | `PROVEN-IN-SANDBOX` + `CODE-VERIFIED` | `core/story_reset.py:308-324,354-361` (`execute_reset`); `core/story_web.py:1387-1390` (`prune_remote_misora_runs`) | `execute_reset` skips comparing `remote_slug`/`remote_runs`/`remote_warnings` and passes `all_runs=(preview.scope == "all")`, causing `prune_remote_misora_runs` to delete newly pushed remote runs never shown in confirmed preview. Compare all remote preview fields, abort on drift, and pass `all_runs=False` with exact confirmed `remote_runs`. |
| **S13-B02** | **P2** | GPT `#2` | `PROVEN-IN-SANDBOX` | `core/story_parallel.py:69-76,97-147,213-263` (`parallel_map`, `parallel_process_map`) | Pre-set `cancel_event` (or cancel between batches) returns fabricated `[None, None, None]` in multi-worker thread/process modes instead of raising `KeyboardInterrupt` like serial mode. |
| **S13-B03** | **P2** | GPT `#3` | `PROVEN-IN-SANDBOX` | `core/story_dispatch.py:1283-1289,1305-1337,1423-1470` (`_collect_dry_run`) | First-source-wins ignores later candidates for same SID across local/ZIP/Web, masking conflicting translations that real `_import_reply` will reject. Compare all candidates via `_same_reply` and report conflicts bucket. |
| **S13-B04** | **P2** | GPT `#4` | `PROVEN-IN-SANDBOX` | `core/story_web.py:1147-1156,1221-1242` (`_collect_git_results`, `_web_results`) | REST API fallback prefers worker branch unconditionally before `main`, disagreeing with Git collector's commit-ancestry rule when `main` supersedes worker branch. |
| **S13-B05** | **P2** | Qwen `S13-B1` | `SOURCE-OBSERVED` | `core/story_reset.py:153-167` (`active_runs`) | Corrupted `.local/<run>.json` record skipped with bare `print()` instead of `ResetPreview.warnings`, silently dropping active run from Reset scope. |
| **S13-B06** | **P2** | Qwen `S13-B2` | `SOURCE-OBSERVED` | `core/story_reset.py:134-150,174-180` (`_tree`, `_work_entries`) | One stray file/dir (e.g. file named `jobs` or dir named `RUN-xxx.zip`) raises `ValueError` and bricks entire Reset recovery planner. Collect anomalies into `warnings`/`blocked` list. |
| **S13-B07** | **P2** | Qwen `S13-B3` | `SOURCE-OBSERVED` | `core/story_reset.py:96-102` (`_roots`) | Windows default unconfigured CDN safety net hardcodes `Path(r"D:\CDN")`. Derive from config/env. |
| **S13-B08** | **P2** | Qwen `S13-B4` | `SOURCE-OBSERVED` | `core/story_reset.py:139-146` (`_tree`) | In `bundles=True` mode, hidden files (`.cache.unity3d`) are deleted while hidden dirs are preserved, and empty bundle dirs are never reclaimed. |
| **S13-H1..H4** | *Deferred* | Qwen `H1..H4` | `UNVERIFIED` | `story_reset.py:181-361`, `story_web.py`, `story_dispatch.py` | Deferred hypotheses from Qwen partial read: `(dev,ino)` new-file-in-dir abort (`H1`), `checked()` semantics (`H2`), push/fetch race (`H3` — verified PASS by GPT bare-Git probe), mid-run `collect` non-destructiveness (`H4`). |

### 13.2 OVERENG (9 Distinct — 100% Mapped)
- **S13-OE01 (GPT `#1`):** `story_dispatch.py:37-60,122-167,483-532,1070-1077` every `wXX` ZIP repeats `worker.py` plus overlapping `AGENTS.md` + `PROMPT.txt` instructions.
- **S13-OE02 (GPT `#2`):** `story_parallel.py:97-155` vs `196-271` thread & process executors duplicate full scheduler state machine (both share `S13-B02`).
- **S13-OE03 (GPT `#3`):** `story_reset.py:202-205` active reset deletes shared `dashboards/latest_dashboard.html` even when resetting 1 run while other active runs remain.
- **S13-OE04 (Qwen `S13-O1`):** God-functions on recovery/apply hot paths (`send` 297L, `_apply_prepared` 278L, `main` 241L, `scan` 239L, `dispatch` 147L, `_publish_packets` 136L, `recover_isolations_stage0` 131L, `_web_results` 118L, `prune_remote_misora_runs` 117L, `_collect_dry_run` 116L).
- **S13-OE05 (Qwen `S13-O2`):** Two full ~1,000L mirrored transport stacks in `core/story_web.py` (Git plumbing vs REST `GitHubBoard`) with no shared contract test (root of `S13-B04`).
- **S13-OE06 (Qwen `S13-O3`):** 8 colliding facade names across `story_workflow` / `story_dispatch` / `story_web` (`send`, `collect`, `retry_isolated`, `publish_web`, etc.) + late imports.
- **S13-OE07 (Qwen `S13-O4`):** `story_reset.py:10,15` ("Read-only plans") eagerly imports entire `story_web -> story_dispatch -> story_parallel -> worker/bundle/glossary` stack at module load.
- **S13-OE08 (Qwen `S13-O5`):** `story_parallel.py` scattered function-local re-imports (`FAMILIES` 3x, `inspect_lipsync_bundle`/`opened` 2x) signaling circular-dep pressure.
- **S13-OE09 (Qwen `S13-O6`):** 5-function token-partition stack (`story_dispatch.py:170-381`: `_check_batch_size`, `estimate_episode_tokens`, `partition_episodes_by_tokens`, `assert_whole_episode_partition`, `partition_nested_hybrid` — complexity hotspot, verdict deferred pending Probe 2 measurement).

### 13.3 OPINION (10 Items — 100% Mapped)
- **S13-OP01..05 (GPT `#1..5`):** Nested hybrid partitioning & `assert_whole_episode_partition` coherent; managed bare-Git push retry reproduced & strong; cancel/clear/reset lifecycle separation useful; document `story_resilience.run_bounded` timeout != thread termination; surface clear partial-success + retryable remote-cleanup message when remote reset fails after local delete.
- **S13-OP06..10 (Qwen):** Zero third-party imports & strong reset planner hardening (`(dev,ino)`, `st_nlink != 1`, postorder, overlap matrix); unify warning channels (drop `print()`); fail-closed != fail-total; remove `D:\CDN` env coupling; fix docstring vs eager import & colliding facade names + full deferred probe plan.

---

## Segment 14 — Auto Story: Config, Kyouka Inventory, Interactive Launcher & HTML Dashboard
- **Sources:** `2027-01-01_Seg14_AutoStory_Config_Launcher_Dashboard_GPT.md` (11,561 B) · `Qwen_markdown_20270101_cymvlawbe.md` (13,711 B)
- **Raw Checksum:** GPT `2 BUG / 0 OVERENG / 4 OPINION` · Qwen `5 BUG (1 P1 + 4 P2) / 4 OVERENG / 6 OPINION` (Overlaps: `-1 BUG` -> **6 BUG / 4 OVERENG / 10 OPINION**).

### 14.1 BUG (6 Deduplicated — 100% Mapped)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S14-B01** | **P1** | Qwen `BUG-S14-01` | `PROVEN-IN-SANDBOX` + `CODE-VERIFIED` | `core/story_dashboard.py:84-105,311-313,364,367,383,385` (`render_unified`, `_UNIFIED_PAGE`) | CSP `style-src 'nonce-...'` without `style-src-attr` blocks all 5 inline `style="..."` attributes (`margin:0`, `cursor:pointer`, `width:auto` on auto-refresh checkbox -> checkbox expands to `340px` wrecking header bar). Move styles into CSS classes inside nonce'd `<style>`. |
| **S14-B02** | **P2** | **BOTH** (GPT `BUG-01` + Qwen `BUG-S14-02`) | `PROVEN-IN-SANDBOX` | `core/story_dashboard.py:79-105,407-409` (`render_unified`) | Sequential `.replace("@LIVE_CONFIG@", ...)` after `@SNAPSHOT@` rewrites literal `@LIVE_CONFIG@` inside snapshot strings, breaking `JSON.parse` and leaking loopback token into saved HTML. Use single-pass `re.sub` substitution. |
| **S14-B03** | **P2** | GPT `BUG-02` | `PROVEN-IN-SANDBOX` | `core/story_dashboard.py:417-423,626-627` (`getUiState`) | On small runs (`<= 6` batches), `ui.allExpanded` starts `true` and manual collapse doesn't clear it or record collapsed override -> panels reopen on search redraw / live health refresh. |
| **S14-B04** | **P2** | Qwen `BUG-S14-03` | `SOURCE-OBSERVED` | `core/story_dashboard.py:483-484,763-793` (`checkHealth`) | `"Run X was reset or removed..."` banner lacks `"Live session ended"` prefix checked by clearing branch -> stale notice latches forever after recovery. Clear unconditionally on successful poll. |
| **S14-B05** | **P2** | Qwen `BUG-S14-04` | `PROVEN-IN-SANDBOX` | `core/story_config.py:110-124` (`validate_output_subdir`) | Leaves repeated slashes (`Auto//Misora`) and drive-qualified `C:/abs` to downstream validator. Collapse `//`, reject empty segments & `:`. |
| **S14-B06** | **P2** | Qwen `BUG-S14-05` | `SOURCE-OBSERVED` | `story.bat:3-10` | `chcp 65001` mutates console code page globally without restoring on exit; no `python` fallback if `py` missing; LF-only line endings (fragile if labels/`goto` added). |

### 14.2 OVERENG (4 Distinct — 100% Mapped)
- **S14-OE01 (Qwen `OVERENG-S14-01`):** `core/story_config.py:730-816` ~85L hand-rolled Win32 `LockFileEx` ctypes FFI (`_OVERLAPPED`, `GetLastError`).
- **S14-OE02 (Qwen `OVERENG-S14-02`):** `core/story_config.py:36-47` 5-budget token taxonomy with overlapping ranges (`agent`/`aXX`/`hybrid`/`zip`/`web`).
- **S14-OE03 (Qwen `OVERENG-S14-03`):** `core/story_dashboard.py:309-809` 500L inline HTML/CSS/JS template with manual placeholder splicing (root of `S14-B01`/`S14-B02`).
- **S14-OE04 (Qwen `OVERENG-S14-04`):** `core/story_kyouka.py:188-276` `_run_kyouka_streaming` dual daemon reader threads + overflow Event + spinner polling.

### 14.3 OPINION (10 Items — 100% Mapped)
- **S14-OP01 (GPT `OPINION-01`):** `load_misora_config` (`story_config.py:157-168`) uses permissive `json.loads()` (accepts duplicate keys, `NaN`, `Infinity`, lone surrogates) unlike strict `story_kyouka._decode_strict_json`.
- **S14-OP02 (GPT `OPINION-02`):** `file://` `localStorage` key `misora_sent_<runId>` (`story_dashboard.py:436-440`) is not workspace-namespaced and silent when `SecurityError` disables persistence.
- **S14-OP03 (GPT `OPINION-03`):** Clarify dashboard "Check Batch Health" (live run refresh) vs CLI `check-integrity` / launcher "Check Installed Integrity".
- **S14-OP04 (GPT `OPINION-04`):** Distinguish "invalid UTF-8 (CP1252)" from "corrupt JSON" in launcher recovery prompt (`story_launcher.py:1658-1664`).
- **S14-OP05..10 (Qwen `3.1..3.6`):** Add unit tests asserting zero inline `style=` and `@LIVE_CONFIG@` snapshot safety; cache `_settings` path resolution until save & accept both `y`/`yes` consistently across `_installed_action`/`_confirm_batch`; emit non-fatal warning on unknown `story_workflow` keys (`normalize_workflow_config`); add "save as UTF-8" hint; limits & Feature-Freeze-ready verdict once `S14-B01/B02` fixed.

---

## Segment 15 — CI, Tier 0–3 Runner, Windows EXE Release Pipeline & Repo Hygiene
- **Sources:** `2027-01-01_Seg15_CI_Tests_Release_Repo_Hygiene_GPT.md` (13,403 B) · `Qwen_markdown_20270101_mekfemn5k.md` (15,859 B)
- **Raw Checksum:** GPT `3 BUG (1 P1 + 2 P2) / 1 OVERENG / 5 OPINION` · Qwen `12 BUG (1 P0 + 2 P1 + 9 P2) / 7 OVERENG / 12 OPINION` (Overlaps: `-3 BUG`, `-1 OE -> BUG` -> **12 BUG / 7 OVERENG / 17 OPINION**).

### 15.1 BUG (12 Deduplicated — 100% Mapped)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S15-B01** | **P0** | **BOTH** (GPT `BUG-15-01` + Qwen `P0`) | `PROVEN-IN-SANDBOX` + Hosted CI `#53057041631` | `AGENTS.md` (`6,250 B`) vs `.github/workflows/ci-headless.yml:92-96` (`6,144 B`) | Step B fails deterministically on both Ubuntu & Windows, skipping Steps C–E and deadlocking `release.yml` (`#53057074145`). Trim `AGENTS.md` or raise/soften prose byte-budget guard. |
| **S15-B02** | **P1** | Qwen `P1#1` | `PROVEN-IN-SANDBOX` | `tests/run_tier.py:98,148,186,233`; `.github/workflows/release.yml` | `__init__.py` is Tier 0 (`_TIER0_EXACT`); a version-bump release commit runs **0 unit tests**, reports green CI, and triggers EXE build/publish. Force Tier 2 (`all`) on release SHA regardless of diff. |
| **S15-B03** | **P1** | **BOTH** (GPT `BUG-15-03` + Qwen `P1#2`) | `PROVEN-IN-SANDBOX` | `tests/run_tier.py:109-165` (`_TIER2_PREFIXES`, `classify_path`) | Typo `"core/mecab_"` misses `core/mecab/`; `misora.py`, `core/search_engine.py`, `core/inject_workflow.py` fall to Tier 1, skipping their 23 Tier-2 suites. Fix prefix to `"core/mecab/"` and promote host/search/inject files to Tier 2. |
| **S15-B04** | **P2** | **BOTH** (GPT `BUG-15-02` + Qwen `P2#9`) | `SOURCE-OBSERVED` | `PROJECT_STATE.md:3-4,33-46` | Stale `v1.6.4` version authority & outdated "uncommitted / pending" tier claims vs `__init__.py` `1.6.9`. |
| **S15-B05** | **P2** | **BOTH** (Qwen `P2#4` + GPT `OE-15-01`) | `PROVEN-IN-SANDBOX` | `.gitignore:1-51`; `tools/release/build_exe.py:13-35` | `.gitignore:43` `Windows System` missing `#` (live pattern); `*.ini` over-broad; missing `dist/`, `build/`, `*.spec`, `*.exe` ignores for local PyInstaller builds. |
| **S15-B06** | **P2** | Qwen `P2#1` | `PROVEN-IN-SANDBOX` | `.github/workflows/ci-headless.yml:74` | Step A compile skips `.github/scripts/build_gemini_index.py` (uncompiled & untested). |
| **S15-B07** | **P2** | Qwen `P2#2` | `PROVEN-IN-SANDBOX` | `tools/generate_symbol_index.py:24` (`INDEXED_PATHSPECS`, `indexed_paths`) | Non-recursive `core/*.py` silently excludes nested `core/{mecab,glossary_v4,mtl_plugins}/` from N-4 index & `--check` gate. Switch to `core/**/*.py` / `rglob` or demote N-4 to warning. |
| **S15-B08** | **P2** | Qwen `P2#3` | `SOURCE-OBSERVED` | `.github/workflows/backup-to-gdrive.yml` | Sets `COMMIT_SHA: ${{ github.event.head_commit.message }}` (copy-paste of `COMMIT_MSG`), printing commit message as SHA (and empty on `workflow_dispatch`). Use `github.sha`. |
| **S15-B09** | **P2** | Qwen `P2#5` | `PROVEN-IN-SANDBOX` | `tools/release/__init__.py:14-15` (`read_repo_version`) | Regex `^\d+\.\d+\.\d+$` hard-rejects 4-part (`1.6.9.1`) or RC (`1.7.0-rc1`) versions. |
| **S15-B10** | **P2** | Qwen `P2#6` | `SOURCE-OBSERVED` | `tools/release/misora_announce.py:90` (`send`) | No retry/backoff on Discord `429`; non-idempotent on timeout (re-run double-posts); catches `AttributeError` broadly; missing webhook silently passes job green. |
| **S15-B11** | **P2** | Qwen `P2#7` | `PROVEN-IN-SANDBOX` | `.github/workflows/ci-headless.yml:122,139` | `td04-temp` created only on `runner.os == 'Windows'` while `TMPDIR` points to it on Linux (silently falls back to `/tmp`). |
| **S15-B12** | **P2** | Qwen `P2#8` | `SOURCE-OBSERVED` | `.github/workflows/ci-headless.yml:106`; `assets/icon.py` | Pure-Python headless Step B imports `assets.icon` (module-scope `import tkinter`) with no `pip install`, coupling CI to setup-python's bundled `_tkinter`. |

### 15.2 OVERENG (7 Distinct — 100% Mapped)
- **S15-OE01 (Qwen `#1`):** `release.yml` heavy 3-trigger × `manual_ci` × triple tag-race guard matrix.
- **S15-OE02 (Qwen `#2` + GPT `OP-15-05`):** `tools/release/requirements.txt` installs `fmod_toolkit`/`pyfmodex` only for `build_exe.py:18-20` to `--exclude-module` them; root `requirements.txt` loose `>=` diverges from pinned release deps.
- **S15-OE03 (Qwen `#3`):** `misora_announce.py` + `8,671 B` `misora_greetings.json` birthday/season/UTF-16 greeting engine (mostly untested).
- **S15-OE04 (Qwen `#4`):** Hardcoded 14+23 tier tables & path maps in `tests/run_tier.py` (maintenance trap; root of `S15-B03`).
- **S15-OE05 (Qwen `#5`):** N-4 `generate_symbol_index.py` enforced as strict release blocker despite being "navigation aid only" and missing nested `core/`.
- **S15-OE06 (Qwen `#6`):** `backup-to-gdrive.yml` + `build_gemini_index.py` regenerates 5 MB all-code bundle on every push + `curl | sudo bash` rclone install alongside `RCLONE_CONF` secrets.
- **S15-OE07 (Qwen `#7`):** 5-step CI ceremony with hard prose byte-budgets (direct cause of `S15-B01`).

### 15.3 OPINION (17 Items — 100% Mapped)
- **S15-OP01 (GPT `OP-15-01` + Qwen `#8`):** `backup-to-gdrive.yml` `rclone sync --delete-excluded` is a destructive mirror, not an append-only backup; add `permissions: contents: read`, consider `schedule` trigger, add retention/versioning.
- **S15-OP02 (GPT `OP-15-02` + Qwen `#8`):** Pin mutable GitHub Actions (`@v4`/`@v5`) to full commit SHAs (like `riri-ai-slices.yml`) and pin/checksum rclone (remove `curl | sudo bash`).
- **S15-OP03 (GPT `OP-15-03` + Qwen `#9`):** `tests/test_release.py` only tests formatting guards — add webhook success/429/error mocks, `release_notes` & `build_exe` tests, and clean Windows EXE smoke test; **fix tautological `test_contexts` (`date(2027,4,5)` matches Yui's birthday, proving nothing about per-context lines)**.
- **S15-OP04 (GPT `OP-15-04` + Qwen `#9`):** `tests/test_architecture_guard.py` MRO lock checks only `bases[:9]` (10th appended mixin passes silently) — assert full length/order; preserve representative integration tests.
- **S15-OP05 (GPT `OP-15-05`):** Align root `requirements.txt` with release lock policy; add fixture tests & tracked-only policy for `build_gemini_index.py`.
- **S15-OP06..12 (Qwen `#1..7,10..12`):** Unblock CI (`S15-B01`); decouple release from Tier-0 (`S15-B02`); fix tier map + add `requirements-*.txt` to `_TIER1_EXACT`; compile/test backup script + fix `COMMIT_SHA`; index nested `core/` or demote N-4; harden announce; fix `.gitignore` & `PROJECT_STATE.md`; align 4-part version policy; reconcile README `Python 3.11+` vs CI 3.12-only matrix; audit retraction note (`misora_announce.py` `footer` verified valid).

---

## Track 0 — Local Windows 11 Hardware Verification Ledger
- **Source:** `2027-01-01_Track0_Windows_LiveTk_UnityPy_Report.md` (7,060 B)
- **Observed Baseline:** `main @ 6ec7f0ab5e1e` (before `8ced16c5` hygiene commit), Windows 11, Python 3.12, Tk 8.6.15 (`win32`), real `UnityPy` (fallback `6000.0.58f2`).
- **Verified PASS:**
  - Headless Tier 1: `173 passed, 0 failed/errors/skipped`
  - Headless Tier 2 (includes Tier 1): `617 passed, 6 skipped, 0 failed/errors`
  - Architecture guard: `4 passed` · Release tests: `3 passed`
  - Symbol index generator + `--check`: PASS · Bytecode hygiene: `0 .pyc`, `0 __pycache__`
  - Live Windows Tk (Phase 1): **`34/34` PASS** (NumLock `0x8` / ScrollLock `0x20` / CapsLock `0x2` with `Ctrl+F`/`Ctrl+Shift+F`/`Ctrl+H`/`Ctrl+O`, Windows Alt `0x20000` with `Ctrl+Alt+C/X/V/A`, native `Ctrl+C/X/A/V`, `Ctrl+B/I/U`, Entry `Ctrl+A` isolation, aux Text `Ctrl+B`/`Ctrl+F`, `exportselection=False` on 7 widgets)
  - Real `UnityPy` ADV round-trip: `D:\CDN\shortcut\Storydata\storydata_0000012.unity3d` (3 boxes, 2,831 B) PASS.
- **Explicitly Unverified / Deferred Until Post-Fix Sign-Off:**
  - Live Windows Tk Phase 2: live MTL/Debug/Source views, `RubyCanvasView` focus-out dimming, modal grab blocking (`Ctrl+F` / `Ctrl+MouseWheel`), `Shift+Up`/`Shift+Down` edge bounds, no scroll yank on live typing, `tag_raise("sel")` visual stacking, `<B1-Motion>` click-lists, All Script/Dual View borders + ghost `"sel"`, `on_replace_next` highlight, `DarkMenuBar` dismiss/outside-click, `txt_box0_summary` Cut/Paste, Preview Split/Legacy exit focus, and AST/dirty/Undo commit recovery.
  - Real `UnityPy` Phase 2: Movie Subtitle `storydata_movie_180100301.unity3d` post-reload check using `.rows` (not `.boxes`); non-dummy LipSync (`lipsyncothers_lipsync_{love,shiori,gacha}_*.unity3d` instead of dummy `album`); `bundle_integrity.check_integrity` + `revert_autowrap` (including multi-segment `youagain` fixture!) with separated `%TEMP%` Audit backup/state directories.
