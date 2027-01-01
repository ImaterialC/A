# Wave 3 Implementation Plan — Auto Story CLI v4 Pipeline, QC, Web/Reset & HTML Dashboard (`Seg 12 + 13 + 14`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Shared Integration Branch:** `fix/v1610-v169-audit-remediation` (stacks directly on top of Wave 2 commit)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Source Ledger:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md`
- **Scope:** `S12-B02..B20`, `S13-B01..B08`, `S14-B01..B06`.
- **Excluded / Adjudicated:** `S12-B01` (`ADJ-01` POSIX `stat` false positive — optional 1-line `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` hygiene only).
- **Execution Discipline:** Coding + in-memory `compile()` + 1 local commit on `fix/v1610-v169-audit-remediation`. **ZERO** full Tier-2 runs, **ZERO** N-4 regeneration, **ZERO** push/PR.

---

## 0. Mandatory Guardrails & Agent Traps

1. **Standalone Worker Lock (`tests/test_architecture_guard.py:64-77`):** `core/story_worker.py` MUST remain 100% pure Python stdlib — **ZERO** imports from `core.*`!
2. **Rule 22:** ZERO `tkinter` imports anywhere in `core/story_*.py`.
3. **Backward Compatibility with Legacy Receipt Tests:** Before enforcing `require_provenance=True` in `core/story_apply.py` (`S12-B07`), read `tests/test_story_workflow_headless_contract.py:1790-1815` so unscoped legacy receipt read/migration behavior stays compatible while **any call passing `expected_run` or `expected_source_sha`** strictly enforces those fields!

---

## 1. Authorized File Allowlist (Wave 3)

`core/story_worker.py`, `core/story_qc.py`, `core/story_packet.py`, `core/story_apply.py`, `core/story_holds.py`, `core/story_files.py`, `core/story_reset.py`, `core/story_web.py`, `core/story_parallel.py`, `core/story_dispatch.py`, `core/story_dashboard.py`, `core/story_config.py`, `story.bat`, plus lean regression tests in `tests/test_story_workflow_headless_contract.py` & `tests/test_story_cli_resilience_and_ui.py`.

---

## 2. Surgical Implementation Specs

### Task W3-1 — Auto Story Worker, QC, Packet, Apply, Holds & Files (`Seg 12`: `S12-B02..B20`)
1. **`core/story_qc.py` (`S12-B02`, `S12-B05`, `S12-B15`, `S12-B16`):**
   - `choice_length_mismatch` (`L175-182`): exempt natural short affirmative/negative responses (`"yes"`, `"no"`, `"ok"`, `"okay"`, `"sure"`, `"fine"`, `"yep"`, `"nope"`, `"agreed"`, stripped of terminal `.!?`) from the `jp_n >= 14 and en_n < 4` hard error (`S12-B02`).
   - `duplicate_multiline_slot` (`L149-150,223-240`): aggregate spoken `slot_pairs` by **`box_id`** across multi-record ADV boxes (not just within one `field`), AND raise the minimum distinct-JP length guard from `< 4` to `< 7` JP chars (or demote short 4–6 char pairs like `ありがとう`/`ありがとうね` to `warning`) so multi-record duplicates are caught without false-erroring short gratitude/agreement pairs (`S12-B05`, `S12-B15`).
   - `check_compiled_bundle_health` (`L517-532`) + `core/story_apply.py:211-216`: pass explicit empty `frozenset()` (not `None`) for `artificial_rec_indices` when `auto_insert_box=True` ran and inserted 0 boxes, so natural continuations never trigger `was_split=True` and mask `stripped_native_linebreaks` (`S12-B16`).
2. **`core/story_worker.py` (`S12-B03`, `S12-B04`, `S12-B06`, `S12-B10`, `S12-B13`, `S12-B14`, `S12-B17`, `S12-B19`, `ADJ-01`):**
   - `WIRE_ECHO` (`L302-338`): include standalone `@v4` (`r'(?:^|\s)@v4(?:\s|$)'`) so escaped `@@v4` cannot leak as a translation (keeping the existing source-literal exception, `S12-B03`).
   - `auto_fix()` (`L192-206`): compute final transformed text first, then emit accurate post-pass fix events (recording `latin_middot`, `ellipsis`, and `punctuation` with final `after` value, `S12-B06`).
   - `run_worker` `box_staged` (`L1191-1237`): when a whole-box retry fails a second time, **salvage** still-valid staged sibling translations from `box_staged` back into `state["t"]` instead of silently discarding them, isolating ONLY the genuinely failing slot(s) (`S12-B10`).
   - `_window` overflow cap (`L587-591,881-900`): when a box exceeds `_WINDOW_BOX_OVERFLOW_MAX` (15), either complete the box up to a higher safe bound or flag `split_box` explicitly so `run_worker` does not claim atomic whole-box retry over split halves (`S12-B04`).
   - `check_line` (`L255-258`): allow empty-reading ruby `[rub:]` when the exact opening tag `m.group(0)` is in `src_ruby_set` (`S12-B14`).
   - `JP` regex (`L14`): include `々〇ヽヾ` (`\u3005\u3007\u30fd\u30fe`) (`S12-B13`).
   - `_collapse` (`L449-466`): raise short-phrase threshold (`< 18` chars) from 5 to e.g. 8 or require cross-speaker/non-terse evidence so valid repeated `"I understand."` doesn't permanently isolate (`S12-B17`).
   - `_load_seen` (`L765-786`): catch `(ValueError, OSError, TypeError)` and validate `spk_step` values as `int` (`S12-B19`).
   - `_ordinary` (`L596`): optional 1-line `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` (`ADJ-01`).
3. **`core/story_packet.py` (`S12-B12`, `S12-B13`):**
   - `_cached_adv_tables` (`L285-301`): key on `(glossary.digest, tuple(e["id"] for e in active_entries))` (or SHA-256 of active IDs) instead of `len(active_entries)` so equal-cardinality casts never collide (`S12-B12`).
   - `_auto_resolve_punctuation` (`L33-64`): map `ー` (U+30FC) -> `"—"` (or exclude bare `ー` from `_PURE_PUNCT_RE`) so raw katakana prolonged-sound mark is never returned as English (`S12-B13`).
4. **`core/story_apply.py` (`S12-B07`, `S12-B09`, `S12-B11`, `S12-B18`):**
   - `_receipt_destination` (`L299-333`): whenever a caller passes `expected_run` or `expected_source_sha`, require those fields to exist and match (disallow legacy 3-key `{sha,file,state}` bypass under scoped expectations; preserve unscoped legacy reads, `S12-B07`).
   - `install()` + `reconcile_pending_receipt()` (`L249-293,366-379`):
     - If an existing journal is already `pending`/`undo_pending`, reconcile or raise cleanly instead of hitting `FileExistsError` and overwriting it to `blocked` (`S12-B11`).
     - For `auto_insert_box`, include serializable PA-04 descriptor payload (or temp descriptor file path) with the `pending` receipt so `reconcile_pending_receipt()` idempotently repairs/verifies `misora_artificial_boxes.json` before promoting `pending -> installed` (`S12-B09`).
   - `apply_auto_insert_boxes` (`L84-143`): snapshot deep-copied mutable record state (or `doc.snapshot_state()`) for per-box rollback instead of shallow `list(doc.records)` (`S12-B18`).
5. **`core/story_holds.py` & `core/story_files.py` (`S12-B08`, `S12-B20`):**
   - `write_bytes_atomic` / `publish_file_atomic` (`story_files.py:262-325`): add optional `expected_dest_sha256: str | None = None` / `must_exist: bool | None = None` so `story_holds.verify()` (`L149-152`) binds CDN replacement to the verified original fingerprint and rejects concurrent replace or absent-to-appeared files (`S12-B08`).
   - `_WINDOWS_RESERVED_NAMES` (`story_files.py:12-21`): add `"CONIN$"`, `"CONOUT$"`, `"CLOCK$"` (`S12-B20`).

### Task W3-2 — Auto Story Reset, Parallel, Dispatch & Web (`Seg 13`: `S13-B01..B08`)
1. **`core/story_reset.py` (`S13-B01`, `S13-B05`, `S13-B06`, `S13-B07`, `S13-B08`):**
   - `execute_reset` (`L308-361`): include `remote_slug`, `remote_runs`, and `remote_warnings` in the preview-vs-replan equality guard (aborting on remote drift), and call `story_web.prune_remote_misora_runs(..., runs=preview.remote_runs, all_runs=False)` so Reset All NEVER deletes newly pushed remote runs outside the confirmed preview allow-list (`S13-B01`).
   - `active_runs` (`L153-167`): collect corrupt `.local/<run>.json` warnings into `ResetPreview.warnings` instead of bare `print()` (`S13-B05`).
   - `_tree` / `_work_entries` (`L134-150,174-180`): collect unexpected non-selected workspace anomalies into `warnings` instead of bricking the entire Reset planner (`S13-B06`); apply hidden-name policy uniformly to files & dirs and reclaim empty bundle dirs after `scope="installed"` (`S13-B08`).
   - `_roots` (`L96-102`): derive default CDN protection from config/env rather than hardcoding `D:\CDN` only (`S13-B07`).
2. **`core/story_parallel.py` (`S13-B02`):**
   - `parallel_map` (`L97-147`) & `parallel_process_map` (`L213-263`): if `cancel_event.is_set()` prevents submission or leaves `next_idx < total`, raise `KeyboardInterrupt` (matching serial mode `L75`) instead of returning `[None, ...]` placeholders (`S13-B02`).
3. **`core/story_dispatch.py` (`S13-B03`):**
   - `_collect_dry_run` (`L1305-1337`): retain all source candidates per SID across local, ZIP, and Web, compare differing submissions via `_same_reply`, and report conflicts in a dedicated `"conflict"` bucket instead of silently masking them via first-source-wins (`S13-B03`).
4. **`core/story_web.py` (`S13-B04`):**
   - `_web_results` REST fallback (`L1221-1242`): fetch/compare both worker-branch and `main` candidates when both exist, applying commit-ancestry (via GitHub compare API or explicit conflict refusal) matching `_collect_git_results` (`L1147-1156`) instead of unconditionally preferring the worker branch (`S13-B04`).

### Task W3-3 — HTML Dashboard, Config & `story.bat` (`Seg 14`: `S14-B01..B06`)
1. **`core/story_dashboard.py` (`S14-B01`, `S14-B02`, `S14-B03`, `S14-B04`):**
   - Remove ALL 5 inline `style="..."` attributes (`L364,367,383,385`) and replace them with CSS classes inside `<style nonce="@NONCE@">` (e.g. `.controls-flush{margin:0}`, `.auto-label{cursor:pointer}`, `#chkAuto{width:auto}`) so strict CSP `style-src 'nonce-...'` allows every rule (`S14-B01`).
   - Replace the sequential `.replace("@CSP@",...)...replace("@SNAPSHOT@",...)...replace("@LIVE_CONFIG@",...)` chain (`L100-105`) with **single-pass `re.sub`** over `r"@(?:CSP|NONCE|SNAPSHOT|LIVE_CONFIG)@"` using a lambda lookup dict so literal `@LIVE_CONFIG@` inside snapshot JSON can never be substituted (`S14-B02`).
   - In JS `getUiState` / `det.ontoggle` (`L417-423,626-627`): track `ui.collapsedBatches` (or clear `ui.allExpanded = false` + populate `expandedBatches` when a user manually toggles a panel) so manually collapsed panels stay closed across search redraws & live health refreshes on small runs (`<= 6` batches, `S14-B03`).
   - In JS `checkHealth` (`L763-793`): clear `staleNotice` cleanly on subsequent healthy polls when the selected run is present (`S14-B04`).
2. **`core/story_config.py` (`S14-B05`) & `story.bat` (`S14-B06`):**
   - `validate_output_subdir` (`story_config.py:110-124`): collapse repeated `/` (`re.sub(r"/+", "/", ...)`), reject empty segments and any segment containing `:` (drive letters) directly in config validation (`S14-B05`).
   - `story.bat`: preserve & restore prior console code page around `chcp 65001`, add `python` fallback if `py -3.12` is unavailable, and keep CRLF endings (`S14-B06`).

---

## 3. Wave 3 Stop Condition
1. Run BOM-safe in-memory `compile()` on all modified `.py` files + fresh-process Rule 22 check + standalone `core/story_worker.py` zero-`core.*`-import check.
2. Confirm `0 .pyc` files and create ONE local commit on `fix/v1610-v169-audit-remediation` (`fix(v1.6.10): Wave 3 — Auto Story worker, QC, apply, reset, parallel/web & dashboard CSP`).
3. Do NOT run full Tier-2, regenerate N-4, or push. Proceed directly to **Wave 4**.
