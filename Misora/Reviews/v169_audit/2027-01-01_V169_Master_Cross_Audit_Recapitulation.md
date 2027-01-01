# Misora `v1.6.9` — Master Cross-Audit Recapitulation (Rev 3: Re-Audited & Mathematically Reconciled Across All 31 Reports · 488,354 B + Live Game)

- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Pinned Source Baseline:** `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Pinned AI Slices Mirror:** `ai-slices @ 83794b7d0d3e3dced41b12b1842a7c2a9c6a4187`
- **Total Audited Corpus Accounted For:** **31 report files = 488,354 bytes (476.9 KiB)** + **1 Owner Live In-Game Bug (`youagain`)**
  - **15 GPT Web Reports:** `174,313 B` (`2027-01-01_Seg01..Seg15_*_GPT.md`)
  - **15 Qwen Reports:** `306,981 B` (`Qwen_markdown_20270101_*.md`)
  - **1 Track 0 Hardware Report:** `7,060 B` (`2027-01-01_Track0_Windows_LiveTk_UnityPy_Report.md`)
- **100% Lossless Traceability Pack (Zero Bundling, Zero Skipped Findings, Zero Checksum Drift):**
  - **Ledger A (Seg 01–06 · GUI, Mixins, Kernels, Dialogs, MTL/XUAT/Glossary UI):** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md`
  - **Ledger B (Seg 07–11 + Live Game · Core AST, Wrap, Bundle/Integrity/Media, CAT ADV, XUAT/Search/Glossary, MTL/MeCab/Win32):** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md`
  - **Ledger C (Seg 12–15 + Track 0 · Auto Story Worker/QC/Apply/Workflow/Dashboard, CI/Release/Hygiene & Windows Hardware):** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md`
- **No Premature Fix Claims:** Every item below reflects the audited baseline `8ced16c5a67a` — zero production code fixes have been applied yet.

---

## 0. Complete Corpus Checksum & Mathematical Reconciliation Table (Zero Remainder)

| Seg | GPT File (Bytes) | Qwen File (Bytes) | GPT Raw (BUG / OE / OP) | Qwen Raw (BUG / OE / OP) | BUG-BUG Overlaps | OE Overlaps | Mapped in Ledger (Dedup BUG / OE / OP) | Ledger File |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **01** | `Seg01_GPT` (11,382) | `9kg0kcczd` (20,626) | 2 / 1 / 3 | 13 / 7 / 8 | -2 | 0 | **13 / 8 / 11** (`S01-*`) | Ledger A |
| **02** | `Seg02_GPT` (10,665) | `edi1ea8sp` (17,729) | 5 / 2 / 6 | 19 / 6 / 6 | -2 | -1 | **22 / 7 / 12** (`S02-*`) | Ledger A |
| **03** | `Seg03_GPT` (8,316) | `utkbgzz0v` (16,856) | 3 / 2 / 4 | 19 / 8 / 9 | -2 | 0 | **20 / 10 / 13** (`S03-*`) | Ledger A |
| **04** | `Seg04_GPT` (13,333) | `z1fjxjm4p` (30,503) | 7 / 1 / 3 | 18 / 7 / 9 | -2 | 0 | **23 / 8 / 12** (`S04-*`) | Ledger A |
| **05** | `Seg05_GPT` (8,834) | `n5ez36th7` (24,464) | 2 / 2 / 3 | 10 / 8 / 7 | 0 | -1 | **12 / 9 / 10** (`S05-*`) | Ledger A |
| **06** | `Seg06_GPT` (11,443) | `11xl4msxu` (26,064) | 3 / 4 / 5 | 16 / 6 / 10 | -1 | 0 | **18 / 10 / 15** (`S06-*`) | Ledger A |
| **07** | `Seg07_GPT` (11,265) | `lijxmvean` (22,746) | 5 / 1 / 4 | 11 / 6 / 7 | -3 | 0 | **13 / 7 / 11** (`S07-*`) | Ledger B |
| **08** | `Seg08_GPT` (14,461) | `5x3g6rz2n` (22,876) | 4 / 0 / 3 | 16 / 6 / 7 | -4 | 0 | **16 / 6 / 10** (`S08-*`, incl. 2 adj.) | Ledger B |
| **09** | `Seg09_GPT` (9,790) | `f7q5cpqfj` (15,085) | 2 / 3 / 3 | 5 / 6 / 6 | -1 | -2 | **6 / 7 / 9** (`S09-*`) | Ledger B |
| **10** | `Seg10_GPT` (10,406) | `zveed7cbj` (16,629) | 4 / 1 / 3 | 7 / 4 / 7 | -2 | 0 | **9 / 5 / 10** (`S10-*`) | Ledger B |
| **11** | `Seg11_GPT` (16,406) | `69d0ord17` (17,017) | 5 / 1 / 3 | 11 / 6 / 8 | -1 | 0 | **15 / 7 / 11** (`S11-*`) | Ledger B |
| **12** | `Seg12_GPT` (11,830) | `a4aavgiha` (26,138) | 7 / 1 / 8 | 15 / 6 / 7 | -2 | -1 | **20 / 6 / 15** (`S12-*`, incl. 1 adj.) | Ledger C |
| **13** | `Seg13_GPT` (11,218) | `pa4jujk4k` (20,678) | 4 / 3 / 5 | 4 / 6 / 5 | 0 | 0 | **8 (+4 H) / 9 / 10** (`S13-*`) | Ledger C |
| **14** | `Seg14_GPT` (11,561) | `cymvlawbe` (13,711) | 2 / 0 / 4 | 5 / 4 / 6 | -1 | 0 | **6 / 4 / 10** (`S14-*`) | Ledger C |
| **15** | `Seg15_GPT` (13,403) | `mekfemn5k` (15,859) | 3 / 1 / 5 | 12 / 7 / 12 | -3 | -1* | **12 / 7 / 17** (`S15-*`) | Ledger C |
| **Live** | Owner Screenshot + Raw | — | — | — | — | — | **1 P1** (`LIVE-B01` `youagain`) | Ledger B |
| **Track 0** | `Track0_Report` (7,060) | — | — | — | — | — | Hardware Pass + Deferred Queue | Ledger C |
| **TOTAL** | **181,373 B** *(GPT 174,313 + T0 7,060)* | **306,981 B** | **58 / 23 / 62** | **181 / 93 / 114** *(+4 H)* | **-26** | **-6** | **214 BUG / 110 OE / 176 OP** | **488,354 B** |

*\*Seg 15 `-1` OE overlap: GPT `OVERENG-15-01` (unignored PyInstaller build files) merges into BUG `S15-B05` alongside Qwen `P2#4`.*
*Exact Accounting Proof:*
- **BUG:** `58 (GPT) + 181 (Qwen) + 1 (Live) - 26 (BUG-BUG overlaps) = 214` individual rows across Ledgers A/B/C (`1 P0` + `24 Confirmed P1` + `1 Trade-Off P2 [S01-B04]` + `3 Adjudicated P3 [S08-B02, S08-B03, S12-B01]` + `185 P2/P2-lite/P3` = **`214`**).
- **OVERENG:** `23 (GPT) + 93 (Qwen) - 6 (overlaps/bug-merge) = 110` individual items across Ledgers A/B/C.
- **OPINION:** `62 (GPT) + 114 (Qwen) = 176` individual items across Ledgers A/B/C.
- **Grand Total Raw Entries Reconciled:** `(58+23+62) + (181+93+114) + 1 = 143 + 388 + 1 = 532` (+ 4 unread hypotheses `S13-H1..H4`), **0 unmapped**.

---

## 1. Lead Adjudication: False Positives, Overstatements & Design Trade-Offs

| ID | Source Claims | Lead Verdict | Verification Basis |
|---|---|---|---|
| **ADJ-01** | Qwen Seg 08 `B1` (`S08-B02`), Qwen Seg 12 `B1` (`S12-B01`) | **FALSE POSITIVE on CPython 3.8+** | Claimed `stat.FILE_ATTRIBUTE_REPARSE_POINT` crashes Linux on `core/tier2_backup.py:61-63` & `core/story_worker.py:594-598`. Disproven by Qwen Seg 10 (`OPINION-06`) live Linux sandbox (`hasattr == True`). Keep `getattr(..., 0x0400)` as P3 hygiene only, NOT P0/P1. |
| **ADJ-02** | Qwen Seg 08 `B2` (`S08-B03`) | **OVERSTATED FOR SHIPPED CALLER** | `ui/kernels/tier2_kernel.py` `capture()` explicitly sets `doc._tier2_verified_sha = None` before every save, fulfilling the comment in `bundle_io.py:582`. Downgrade to P3 defensive reset at top of `save_bundle_story`. |
| **ADJ-03** | GPT Seg 01 `#2` + Qwen Seg 01 `BUG-04` (`S01-B04`) | **INTENTIONAL `v1.6.9` GUARD — OWNER CALL** | `ui/live_preview.py:525-534` early-return while typing in Split preview was added intentionally in `v1.6.9` so typing line 4 does not suddenly yank user into read-only Legacy mid-sentence. Do NOT delete blindly; decide UX policy & update docstring. |
| **ADJ-04** | GPT Seg 01 `#1` vs Qwen Seg 01 `BUG-03` (`S01-B03`) | **CONFIRMED — GPT DIRECTION EXACT** | Verified real host attr is `self._ai_prompt_panel` (`side_drawer.py:203-209`). Typo is in `misora.py:1920` (`_is_auxiliary_input_widget` reading `ai_prompt_panel`), leaking `Ctrl+L`/`Ctrl+Shift+V`/`Ctrl+Alt+*` from AI Prompt. |
| **ADJ-05** | Qwen Seg 02/03/07/10/15 extractor artifacts | **SELF-RETRACTED / NON-ISSUES** | `misora_announce.py` `footer`, `GRADIENT_RE`, `inactiveslectbackground`, `side_drawer.py` `\\n`, `UNIT_VARIANT_RE`, `_directory` UNC tuple verified intact on raw git blobs. |

---

## 2. Executive Priority Queue (1 Confirmed P0 + 24 Confirmed P1 — Complete List)

### P0 — Release & CI Deadlock (1)
1. **`S15-B01` (`BOTH`):** `AGENTS.md` (`6,250 B`) exceeds `.github/workflows/ci-headless.yml:92-96` (`6,144 B` limit) -> Step B fails on Ubuntu & Windows, deadlocking `release.yml` (`#53057041631` / `#53057074145`).

### P1 — Live Game, Data Integrity, Security, Core & GUI (24 Confirmed — Zero Omissions)
1. **`LIVE-B01` (`LIVE-GAME`):** Multi-segment ADV dialogue `youagain` missing inter-segment space in `bundle_integrity.revert_autowrap`/`word_wrap.unwrap_text` & `story_apply.inject`/`story_qc`.
2. **`S15-B02` (`QWEN`):** `__init__.py` Tier-0 classification lets version-bump release commits pass CI and publish EXE with **0 unit tests**.
3. **`S15-B03` (`BOTH`):** `tests/run_tier.py` typo `"core/mecab_"` misses `core/mecab/`, and `misora.py`/`search_engine.py`/`inject_workflow.py` fall to Tier 1.
4. **`S08-B01` (`BOTH`):** `replace_file_with_retry()` drops SHA-256 and checks only `(mtime_ns, size)` -> same-size external replacements silently overwritten.
5. **`S04-B01` (`GPT`):** Bulk-file Undo/Redo (`_apply_bulk_file_delta`) overwrites post-Replace-All disk edits with no divergence check.
6. **`S04-B02` (`BOTH`):** Undo/Redo delta appliers (`_apply_document_records_delta`, `_apply_box_structural_delta`, `_apply_box_snapshot_replace_delta`) leave side effects outside rollback guards & outer batch never reverses failing delta.
7. **`S04-B03` (`BOTH`):** `_update_views` error recovery re-stamps `"dialogue"` owner even on partial/empty text after `insert` error.
8. **`S04-B04` (`QWEN`):** `_sync_open_bundle_after_disk_restore` crashes on movie subtitle `.boxes`, pairing stale `SubtitleSession` with fresh Unity env/obj.
9. **`S13-B01` (`GPT`):** `Reset All` passes `all_runs=True` to `prune_remote_misora_runs` without comparing remote preview, deleting remote runs never shown in preview.
10. **`S11-B01` (`GPT`):** `_validate_llm_endpoint_url` allows plaintext non-loopback HTTP with URL userinfo or `?api_key=...` when `llm_api_key == ""`.
11. **`S10-B01` (`BOTH`):** ReDoS validator allows quadratic `a*a*Z`/`a*a*b` (`len(unbounded_run) >= 3`) with no intra-line cancellation/timeout.
12. **`S10-B02` (`QWEN`):** `xunity_sync.batch_sync` reports token `io_failed` while leaving earlier files mutated on disk (no cross-file rollback).
13. **`S07-B01` (`QWEN`):** `continuation_box.delete_artificial_box` mutates `doc.records` before raising `RuntimeError` without rollback.
14. **`S09-B01` (`BOTH`):** Un-normalized command-ID namespace (`adv_commands` `7=TAG,8=GOTO,11=CHOICE` vs `story_ast` `7=BGM,8=SE,11=WAIT, 91/92/122=choice/jump`).
15. **`S12-B02` (`QWEN`):** `story_qc` `choice_length_mismatch` hard-errors valid short `"Yes"`/`"No"`/`"OK"` choices (`jp_n >= 14 and en_n < 4`).
16. **`S01-B01` (`QWEN`):** Read-only viewers leak `Ctrl+Shift+V` to `on_paste_cross_box` (both dispatcher and `_guard_root_shortcut`).
17. **`S01-B02` (`QWEN`):** `live_preview._ensure_txt_dialogue_editable` unlocks `txt_dialogue` on locked boxes without checking `is_box_locked`.
18. **`S06-B01` (`QWEN`):** `BatchTranslateDialog._begin_batch` failure after `_is_running=True` causes unclosable modal (first run) or invisible Toplevel holding app grab forever (later run).
19. **`S02-B01` (`QWEN`):** Preview renderers (`preview_ruby.py`, `theme_style_kernel.py`) display `[color=...]`, `[/color]`, `[c]hex[/c]` as literal text.
20. **`S02-B02` (`QWEN`):** `[/]` fails to clear color stack in both preview renderers.
21. **`S03-B01` (`QWEN`):** `DebugConsoleController._broadcast` permanently detaches live docked console on any single transient exception.
22. **`S03-B02` (`BOTH`):** `DualViewController._snapshot_for_index` recomputes `O(document)` tuple on every cache hit (`~40 ms`/scroll frame).
23. **`S03-B03` (`QWEN`):** `_side_drawer_pinned` Pin button is a dead placebo (zero readers) with inverted icon.
24. **`S14-B01` (`QWEN`):** Dashboard CSP `style-src 'nonce-...'` blocks all 5 inline `style="..."` attributes (auto-refresh checkbox expands to `340px`).

---

## 3. Remaining Coverage Blind Spots (Honest Inventory)
Even after 31 reports (488,354 B), the following areas remain **partially audited** and should be covered during post-fix verification:
1. **No Live Windows Tk Execution (Phase 2 of Track 0):** Modal grabs, selection/scroll yank, tag stacking, `<B1-Motion>`, All Script/Dual borders, `RubyCanvasView`, `DarkMenuBar` hops/outside-click, Preview Split/Legacy focus, `txt_box0_summary` Cut/Paste, AST/dirty/Undo commit.
2. **No Real `UnityPy` Execution for 3 Bundle Flows (Phase 2 of Track 0):** Movie Subtitle `.rows` round-trip, non-dummy LipSync (`love`/`shiori`/`gacha`), and `check_integrity` + `revert_autowrap` (including multi-segment `youagain`).
3. **Single-Auditor-Only Body Reads (where Qwen hit sandbox quota):** `core/story_workflow.py`, `core/story_dispatch.py`, `core/story_web.py`, `core/story_parallel.py`, `core/story_resilience.py`, `core/story_progress.py` (GPT Seg 13 audited); `ui/kernels/replace_kernel.py`, `ui/mixins/search_replace.py`, `ui/kernels/word_wrap_kernel.py`, `ui/kernels/box_clipboard_raw_kernel.py`, `ui/mixins/shell_integration.py` (GPT Seg 04 audited); `ui/dialogs/options_tabs/paths_tab.py`, `ui/dialogs/mtl_settings_dialog.py`, `ui/dialogs/xuat_cleanup_dialog.py` (GPT Seg 05/06 audited); `core/subtitle_{codec,scripts,session}.py` & `core/bundle_import.py` (GPT Seg 08 audited); `ui/widgets.py` & `assets/preview_frames.py` (GPT Seg 02 audited).
4. **No Real Glossary v4 / `master_cdb_derived.db` Attached in Web Sandboxes:** `units.resolve()` census and real DB-backed glossary fixtures were not run in GPT/Qwen sandboxes.

---

## 4. Recommended Multi-Wave Remediation Roadmap

| Wave | Target | Included Master IDs |
|---|---|---|
| **Wave 0 (`v1.6.10`)** | CI/Release Unblock + Live Game Bug + Hygiene | `S15-B01..B08`, `LIVE-B01` (multi-segment `youagain` in `bundle_integrity`/`word_wrap`/`story_apply`/`story_qc`) |
| **Wave 1 (`v1.6.11`)** | Core Data Integrity, Security & Pipeline P1s + Core P2s | `S08-B01,B04..B16`, `S04-B01..B23`, `S13-B01..B08`, `S11-B01..B15`, `S10-B01..B09`, `S07-B01..B13`, `S09-B01..B06`, `S12-B02..B20` |
| **Wave 2 (`v1.6.12`)** | Desktop GUI, Shortcuts, Preview, Highlights, MTL, Dialogs & Dashboard + Full Track 0 Windows Sign-Off | `S01-B01..B13`, `S02-B01..B22`, `S03-B01..B20`, `S05-B01..B12`, `S06-B01..B18`, `S14-B01..B06`, plus deferred Track 0 Live Tk & UnityPy matrix |
| **Wave 3 (Refactor / OVERENG)** | High-Payoff Structural Simplification | Unified widget taxonomy, table-driven theme applier, shared modal-grab helper, O(1) revision caches, single `TagMasker` truth, logger 1-lock simplification, shared supervisor/scheduler base, remove production mock-introspection branches |
