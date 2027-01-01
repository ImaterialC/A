# Misora `v1.6.9` — Master Cross-Audit Recapitulation (Rev 4 FINAL: 100% Unbundled 1-to-1 + Direct Live-Source Adjudication Across All 31 Reports · 488,354 B + Live Game)

- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Pinned Source Baseline:** `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Pinned AI Slices Mirror:** `ai-slices @ 83794b7d0d3e3dced41b12b1842a7c2a9c6a4187`
- **Total Audited Corpus Accounted For:** **31 report files = 488,354 bytes (476.9 KiB)** + **1 Owner Live In-Game Bug (`youagain`)**
  - **15 GPT Web Reports:** `174,313 B` (`2027-01-01_Seg01..Seg15_*_GPT.md`)
  - **15 Qwen Reports:** `306,981 B` (`Qwen_markdown_20270101_*.md`)
  - **1 Track 0 Hardware Report:** `7,060 B` (`2027-01-01_Track0_Windows_LiveTk_UnityPy_Report.md`)
- **100% Lossless, Zero-Range-Bundling Traceability Pack (Rev 4 Verified):**
  - **Ledger A (Seg 01–06 — 108 BUG / 52 OE / 73 OP):** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md`
  - **Ledger B (Seg 07–11 + Live `youagain` — 60 BUG / 32 OE / 51 OP):** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md`
  - **Ledger C (Seg 12–15 + Track 0 — 46 BUG + 4 H / 26 OE / 52 OP):** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md`
- **Lead Implementation Plans (6-Wave Single-Branch `v1.6.10` Pack):**
  - `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
  - `Misora/Plans/2027-01-01_Wave0_v1610_Implementation_Plan.md` .. `Wave5_Desktop_GUI_And_Final_Gate_Plan.md`
- **No Premature Fix Claims:** Every item below reflects the audited baseline `8ced16c5a67a` — zero production code fixes have been merged yet.

---

## 0. Complete Corpus Checksum & Mathematical Reconciliation Table (Zero Remainder, Zero Range-Bundling)

| Seg | GPT File (Bytes) | Qwen File (Bytes) | GPT Raw (BUG / OE / OP) | Qwen Raw (BUG / OE / OP) | BUG Overlaps | OE Overlaps | Mapped 1-to-1 in Ledger (BUG / OE / OP) | Ledger File |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **01** | `Seg01_GPT` (11,382) | `9kg0kcczd` (20,626) | 2 / 1 / 3 | 13 / 7 / 8 | -2 | 0 | **13 / 8 / 11** (`S01-*`) | Ledger A |
| **02** | `Seg02_GPT` (10,665) | `edi1ea8sp` (17,729) | 5 / 2 / 6 | 19 / 6 / 6 | -2 | -1 | **22 / 7 / 12** (`S02-*`) | Ledger A |
| **03** | `Seg03_GPT` (8,316) | `utkbgzz0v` (16,856) | 3 / 2 / 4 | 19 / 8 / 9 | -2 | 0 | **20 / 10 / 13** (`S03-*`, incl. 1 adj.) | Ledger A |
| **04** | `Seg04_GPT` (13,333) | `z1fjxjm4p` (30,503) | 7 / 1 / 3 | 18 / 7 / 9 | -2 | 0 | **23 / 8 / 12** (`S04-*`) | Ledger A |
| **05** | `Seg05_GPT` (8,834) | `n5ez36th7` (24,464) | 2 / 2 / 3 | 10 / 8 / 7 | 0 | -1 | **12 / 9 / 10** (`S05-*`, incl. 1 adj.) | Ledger A |
| **06** | `Seg06_GPT` (11,443) | `11xl4msxu` (26,064) | 3 / 4 / 5 | 16 / 6 / 10 | -1 | 0 | **18 / 10 / 15** (`S06-*`) | Ledger A |
| **07** | `Seg07_GPT` (11,265) | `lijxmvean` (22,746) | 5 / 1 / 4 | 11 / 6 / 7 | -3 | 0 | **13 / 7 / 11** (`S07-*`) | Ledger B |
| **08** | `Seg08_GPT` (14,461) | `5x3g6rz2n` (22,876) | 4 / 0 / 3 | 16 / 6 / 7 | -4 | 0 | **16 / 6 / 10** (`S08-*`, incl. 2 adj.) | Ledger B |
| **09** | `Seg09_GPT` (9,790) | `f7q5cpqfj` (15,085) | 2 / 3 / 3 | 5 / 6 / 6 | -1 | -2 | **6 / 7 / 9** (`S09-*`, incl. 1 adj.) | Ledger B |
| **10** | `Seg10_GPT` (10,406) | `zveed7cbj` (16,629) | 4 / 1 / 3 | 7 / 4 / 7 | -2 | 0 | **9 / 5 / 10** (`S10-*`) | Ledger B |
| **11** | `Seg11_GPT` (16,406) | `69d0ord17` (17,017) | 5 / 1 / 3 | 11 / 6 / 8 | -1 | 0 | **15 / 7 / 11** (`S11-*`) | Ledger B |
| **12** | `Seg12_GPT` (11,830) | `a4aavgiha` (26,138) | 7 / 1 / 8 | 15 / 6 / 7 | -2 | -1 | **20 / 6 / 15** (`S12-*`, incl. 1 adj.) | Ledger C |
| **13** | `Seg13_GPT` (11,218) | `pa4jujk4k` (20,678) | 4 / 3 / 5 | 4 / 6 / 5 | 0 | 0 | **8 (+4 H) / 9 / 10** (`S13-*`) | Ledger C |
| **14** | `Seg14_GPT` (11,561) | `cymvlawbe` (13,711) | 2 / 0 / 4 | 5 / 4 / 6 | -1 | 0 | **6 / 4 / 10** (`S14-*`) | Ledger C |
| **15** | `Seg15_GPT` (13,403) | `mekfemn5k` (15,859) | 3 / 1 / 5 | 12 / 7 / 12 | -3 | -1* | **12 / 7 / 17** (`S15-*`, incl. 1 adj.) | Ledger C |
| **Live** | Owner Screenshot + Raw | — | — | — | — | — | **1 P1** (`LIVE-B01` `youagain`) | Ledger B |
| **Track 0** | `Track0_Report` (7,060) | — | — | — | — | — | Hardware Pass + Deferred Queue | Ledger C |
| **TOTAL** | **181,373 B** *(GPT 174,313 + T0 7,060)* | **306,981 B** | **58 / 23 / 62** | **181 / 93 / 114** *(+4 H)* | **-26** | **-6** | **214 BUG / 110 OE / 176 OP** | **488,354 B** |

*\*Seg 15 `-1` OE overlap: GPT `OVERENG-15-01` merges into BUG `S15-B05` alongside Qwen `P2#4`.*
*Exact Accounting Proof (Rev 4 — Every Single BUG, OVERENG, and OPINION Bullet Now 1-to-1 With Zero Compressed Ranges):*
- **BUG (`214` rows):** `58 (GPT) + 181 (Qwen) + 1 (Live) - 26 (BUG-BUG overlaps) = 214`:
  - **1 Confirmed P0** (`S15-B01`)
  - **23 Confirmed P1** (`LIVE-B01` + 22 code P1s; `S09-B01` downgraded from P1 -> P2 under `ADJ-09`)
  - **1 Design Trade-Off (`S01-B04` / `ADJ-03`)**
  - **5 Quarantined False-Positive / Overstated / Style-Nit Rows** (`S08-B02`, `S12-B01` [`ADJ-01`], `S08-B03` [`ADJ-02`], `S15-B08` [`ADJ-06`], `S03-B07` [`ADJ-08`])
  - **184 Confirmed P2 / P2-lite / P3** (including `S09-B01` downgraded from P1 -> bare-name `.v2.txt` P2, and `S05-B06` narrowed under `ADJ-07`)
- **OVERENG (`110` individual bullets):** `23 (GPT) + 93 (Qwen) - 6 = 110`.
- **OPINION (`176` individual bullets — ZERO compressed ranges):** `62 (GPT) + 114 (Qwen) = 176` (`73` in Ledger A + `51` in Ledger B + `52` in Ledger C = **`176`**).
- **Grand Total Raw Entries Reconciled:** `532` (+ 4 unread hypotheses `S13-H1..H4`), **0 unmapped, 0 range-compressed**.

---

## 1. Direct Live-Source Adjudication Table (`ADJ-01` .. `ADJ-09`)

Every contested or high-severity claim below was directly checked against canonical `ImaterialC/Misora-Editor @ 8ced16c5a67a` (not taken on faith from either auditor):

| ID | Source Claims | Lead Verdict | Exact Live-Code Verification Evidence |
|---|---|---|---|
| **ADJ-01** | Qwen Seg 08 `B1` (`S08-B02`), Qwen Seg 12 `B1` (`S12-B01`) | **FALSE POSITIVE on CPython 3.8+** | Claimed `stat.FILE_ATTRIBUTE_REPARSE_POINT` crashes Linux on `core/tier2_backup.py:61-63` & `core/story_worker.py:594-598`. Disproven by Qwen Seg 10 (`OPINION-06`) live Linux run (`hasattr == True`). Keep `getattr(..., 0x0400)` as P3 hygiene only. |
| **ADJ-02** | Qwen Seg 08 `B2` (`S08-B03`) | **OVERSTATED FOR SHIPPED CALLER** | `ui/kernels/tier2_kernel.py` `capture()` explicitly runs `doc._tier2_verified_sha = None` before every save attempt, fulfilling the comment in `bundle_io.py:582`. Downgrade to P3 defensive reset at entry of `save_bundle_story`. |
| **ADJ-03** | GPT Seg 01 `#2` + Qwen Seg 01 `BUG-04` (`S01-B04`) | **INTENTIONAL `v1.6.9` GUARD — OWNER CALL** | `ui/live_preview.py:525-534` early return while typing in Split preview was added deliberately in `6ec7f0ab` so typing line 4 does not yank user into read-only Legacy mid-sentence. Do NOT delete without owner UX call. |
| **ADJ-04** | GPT Seg 01 `#1` vs Qwen Seg 01 `BUG-03` (`S01-B03`) | **CONFIRMED — GPT DIRECTION EXACT** | Verified in `misora.py` init & `ui/mixins/side_drawer.py:203-209`: real host attr is `self._ai_prompt_panel`. Typo is ONLY in `misora.py:1920` (`_is_auxiliary_input_widget` reading `ai_prompt_panel`). |
| **ADJ-05** | Qwen Seg 02/03/07/10/15 extractor artifacts | **SELF-RETRACTED / NON-ISSUES** | `misora_announce.py` `footer`, `GRADIENT_RE`, `inactiveslectbackground`, `side_drawer.py` `\\n`, `UNIT_VARIANT_RE`, `_directory` UNC tuple verified intact on raw git blobs. |
| **ADJ-06** | Qwen Seg 15 `P2#3` (`S15-B08`) | **FALSE POSITIVE (LIVE-CODE DISPROVEN)** | Verified verbatim in `.github/workflows/backup-to-gdrive.yml` (`6176c162`, lines 41–42): `COMMIT_SHA: ${{ github.sha }}` and `COMMIT_MSG: ${{ github.event.head_commit.message }}` are already distinct and correct. Skip completely. |
| **ADJ-07** | Qwen Seg 05 `B4` (`S05-B06` `AutoWordWrapDialog` grab order) | **PARTIALLY OVERSTATED (NARROWED)** | Verified verbatim in `ui/dialogs/common.py` (`dce3faa0`, lines 908–916): `AutoWordWrapDialog` DOES call `self._build_ui(...)` -> `self.update_idletasks()` -> `self.grab_set()` in order. The genuine remaining issue is silent `try/except: pass` modality degradation across dialogs, NOT missing `update_idletasks` before `_build_ui`. |
| **ADJ-08** | Qwen Seg 03 `P2-C` (`S03-B07`) vs GPT Seg 03 `OVERENG #1` (`S03-OE01`) | **FALSE POSITIVE / STYLE-NIT ONLY** | Positional `tk.StringVar(self)` / `tk.BooleanVar(self)` is 100% valid Tkinter (`Variable.__init__(self, master=None, ...)`). GPT Seg 03 is right; downgrade `S03-B07` from P2 BUG to `NON-BUG / STYLE-NIT`. |
| **ADJ-09** | GPT Seg 09 `P1`+`P2` vs Qwen Seg 09 `P2-5` (`S09-B01`, `S09-B02`) | **OVERSTATED FOR REAL BINARIES — DOWNGRADE TO `.v2.txt`-ONLY P2** | Verified against `core/adv_commands.py`, `v1.5.3` Assembly-CSharp research (`8fbd32fe`), and the owner's own live Priconne screenshot (`[349] bloom 'false' \| 41 WINDOW_VISIBLE`): real `.unity3d` binaries ALREADY emit official Cygames `Elements.CommandNumber` (`7=TAG, 8=GOTO, 11=CHOICE, 41=WINDOW_VISIBLE, 85=CHANGE_WINDOW`), and `story_ast._CMD_MAP` only attaches legacy cosmetic display names (`41 -> "bloom"`). Real bundles are NOT broken! The genuine bug is ONLY hand-authored bare-name `.v2.txt` lines without `#id` (`bgm`/`se`/`wait`/`choice`/`window_visible`) resolving via `_INV_CMD_MAP` to conflicting IDs. |

---

## 2. Executive Priority Queue (1 Confirmed P0 + 23 Confirmed P1 — ALL 24 Directly Live-Source Verified)

### P0 — Release & CI Deadlock (1 — `LIVE-CODE VERIFIED`)
1. **`S15-B01` (`BOTH` · `LIVE-VERIFIED`):** `AGENTS.md` (`6,250 B`) exceeds `.github/workflows/ci-headless.yml:92-96` (`6,144 B` hard assert) -> Step B fails on Ubuntu & Windows, deadlocking `release.yml` (`#53057041631` / `#53057074145`).

### P1 — Live Game, Data Integrity, Security, Core & GUI (23 Confirmed — ALL `LIVE-CODE VERIFIED`)
1. **`LIVE-B01` (`LIVE-GAME` · `LIVE-VERIFIED`):** Multi-segment ADV dialogue `youagain` missing inter-segment space in `bundle_integrity.revert_autowrap`/`word_wrap.unwrap_text` & `story_apply.inject`/`story_qc`.
2. **`S15-B02` (`QWEN` · `LIVE-VERIFIED`):** `__init__.py` is in `_TIER0_EXACT` (`tests/run_tier.py:97`), letting version-bump release commits pass CI and publish EXE with **0 unit tests**.
3. **`S15-B03` (`BOTH` · `LIVE-VERIFIED`):** `tests/run_tier.py:121` typo `"core/mecab_"` misses `core/mecab/`, dead `"core/atlas_"`, and `misora.py`/`search_engine.py`/`inject_workflow.py` fall to Tier 1.
4. **`S08-B01` (`BOTH` · `LIVE-VERIFIED`):** `core/bundle_io.py:147-164` `replace_file_with_retry()` checks only `(st_mtime_ns, st_size)` and discards SHA-256 -> same-size external replacements silently overwritten.
5. **`S04-B01` (`GPT` · `LIVE-VERIFIED`):** `ui/kernels/undo_kernel.py:959-1049` `_apply_bulk_file_delta` writes Replace-All snapshots without live-disk SHA divergence check.
6. **`S04-B02` (`BOTH` · `LIVE-VERIFIED`):** `ui/kernels/undo_kernel.py:243-466,671-941` delta appliers leave side effects (`sync_manager`, locks, metadata, `_widget_owners`) outside rollback guards & outer batch never reverses failing delta.
7. **`S04-B03` (`BOTH` · `LIVE-VERIFIED`):** `ui/kernels/document_io_kernel.py:875-883` `_update_views` `except` handler still sets `state="normal"` and stamps `"dialogue"` owner after partial/empty `insert`.
8. **`S04-B04` (`QWEN` · `LIVE-VERIFIED`):** `ui/kernels/persistence_kernel.py:959-1046` `_sync_open_bundle_after_disk_restore` indexes `b_doc.boxes` on `SubtitleDocument` (which has `.rows`), crashing after mutating `entry["doc"]/env/obj`.
9. **`S13-B01` (`GPT` · `LIVE-VERIFIED`):** `core/story_reset.py:354-361` `execute_reset` passes `all_runs=(preview.scope == "all")` to `prune_remote_misora_runs` without comparing remote preview, deleting newly pushed remote runs outside the preview.
10. **`S11-B01` (`GPT` · `LIVE-VERIFIED`):** `core/mtl_engine.py:165-185` `_validate_llm_endpoint_url` rejects plaintext non-loopback HTTP only when separate `api_key.strip()` is non-empty, allowing URL userinfo / `?api_key=SECRET`.
11. **`S10-B01` (`BOTH` · `LIVE-VERIFIED`):** `core/search_engine.py:488-583` `validate_safe_regex_pattern` checks `len(unbounded_run) >= 3`, admitting quadratic `a*a*Z`/`a*a*b` with no intra-line timeout/cancel.
12. **`S10-B02` (`QWEN` · `SANDBOX-PROVEN` + `LIVE-VERIFIED`):** `core/xunity_sync.py:788-829` `batch_sync` reports token `io_failed` while leaving earlier modified files un-rolled-back on disk.
13. **`S07-B01` (`QWEN` · `LIVE-VERIFIED`):** `core/continuation_box.py:358-364` `delete_artificial_box` mutates `doc.records`/`removed_records` and rebuilds boxes before raising `RuntimeError` without rollback.
14. **`S12-B02` (`QWEN` · `LIVE-VERIFIED`):** `core/story_qc.py:175-182` `choice_length_mismatch` hard-errors valid short `"Yes"`/`"No"`/`"OK"` choices (`jp_n >= 14 and en_n < 4`).
15. **`S01-B01` (`QWEN` · `LIVE-VERIFIED`):** `misora.py:2046-2050,2365-2366` read-only viewer guard checks `not is_shift`, leaking `Ctrl+Shift+V` to `on_paste_cross_box`.
16. **`S01-B02` (`QWEN` · `LIVE-VERIFIED`):** `ui/live_preview.py:242-264` `_ensure_txt_dialogue_editable` unconditionally sets `state="normal"` without checking `is_box_locked`.
17. **`S06-B01` (`QWEN` · `LIVE-VERIFIED`):** `ui/dialogs/mtl_batch_dialog.py:151-160,259-306` `_begin_batch` failure after `_is_running=True` causes unclosable modal (first run) or invisible Toplevel holding app grab forever (later run).
18. **`S02-B01` (`QWEN` · `LIVE-VERIFIED`):** `ui/preview_ruby.py:105-158` & `ui/kernels/theme_style_kernel.py:1493-1626` emit `[color=...]`, `[/color]`, `[c]hex[/c]` as literal text.
19. **`S02-B02` (`QWEN` · `LIVE-VERIFIED`):** `ui/preview_ruby.py:142-143` & `theme_style_kernel.py` `[/]` resets `Style()` without clearing `colors`/`color_stack`.
20. **`S03-B01` (`QWEN` · `LIVE-VERIFIED`):** `ui/dialogs/debug_console.py:125-150` `_broadcast` permanently calls `self.detach(view)` on any single transient render exception.
21. **`S03-B02` (`BOTH` · `LIVE-VERIFIED`):** `ui/dual_view.py:605-660` `_snapshot_for_index` rebuilds `O(document)` tuple on every cache lookup (`~40 ms`/scroll frame).
22. **`S03-B03` (`QWEN` · `LIVE-VERIFIED`):** `ui/mixins/side_drawer.py:166-209,457-462` `_side_drawer_pinned` has zero readers anywhere in repo (dead placebo button + inverted icon).
23. **`S14-B01` (`QWEN` · `LIVE-VERIFIED`):** `core/story_dashboard.py:84-105,364-385` CSP `style-src 'nonce-...'` blocks all 5 inline `style="..."` attributes (auto-refresh checkbox expands to `340px`).

---

## 3. High-Impact Actionables Surfaced in `OPINION` / `OVERENG` & Pending Owner Decisions

Not every high-value finding sits in the `BUG` lens. The following items from `OPINION` / `OVERENG` require explicit owner disposition (include in `v1.6.10` Waves 0–5 vs defer to Wave 6 / backlog):

1. **Pending Owner Product Decisions (6 Questions):**
   - **D1 (`S09-OE05` / `S09-OP04`):** Relax monotonic branch taint & global branch veto in CAT ADV (`adv_commands.py:301`, `adv_edits.py:238-240`) so ruler/inspector work on branching scripts, OR keep conservative `"Unknown"`?
   - **D2 (`S03-B03` / `S03-B06`):** Wire side-drawer Pin button into `pa01_layout.py` narrow-layout collapse, OR remove the button?
   - **D3 (`S01-B04` / `ADJ-03`):** Keep focused Split-typing guard (`live_preview.py:525-534`) and re-eval on `<FocusOut>`, OR auto-switch immediately to read-only Legacy on line 4?
   - **D4 (`S04-B14` & `S04-B12`):** Keep separate-destination Inject marking source `dirty=False` + prune story Undo on Reload, OR introduce distinct `injected` state?
   - **D5 (`S15-OP01..03`, `S11-OE01`, `S05-OP06`):** Include `backup-to-gdrive.yml` hardening (pin Action SHAs, remove `curl | sudo bash`, add `permissions: contents: read`), release `.exe` boot smoke test, Custom CLI opt-in env allowlist, and Options Cancel consistency in `v1.6.10`, OR defer to Wave 6?
   - **D6 (`S07-OP08`):** Leave historical `misora_artificial_boxes.json` local Windows paths in git history (file already removed at `8ced16c5`), OR schedule a separate `git filter-repo` history scrub?
2. **Concrete Code Leaks/Gaps Found in `OPINION` (Recommended to Pull Into Waves 1–5):**
   - `S06-OP07`: XU003 `[[G_...]]` leak guards only fire while glossary is armed (`glossary_host_kernel.py:352,380`) — scan regardless of arming!
   - `S03-OP01`: Box 0 `<Double-Button-1>` `"break"` overwritten by generic loop (`all_script_view.py:485,558`).
   - `S03-OP03`: MeCab callback captures `dispatch_epoch` in key but never checks it on completion (`dual_view.py:1273`, `bottom_dock.py:931`).
   - `S03-OP12` & `S06-OP09`: `subtitle_editor.py:818` and `mtl_drawer.py:1114` check `path.resolve() in open_documents` instead of `_find_open_doc_key`.
   - `S06-OP08..14`: Aborted glossary copy leaves masked clipboard; F8 drops `uid=0/None` boxes; Assistant ignores `translate_cancelled`; `sync_cards` `KeyError`; `glossary_preview.py:410` single-try `grab_set`+`wait_window`.
   - `S08-OP02`: `bundle_io.py:312-357` `tier3` TextAsset fallback can pre-empt MonoBehaviour LipSync/Subtitle in `bundle_import.py`.
   - `S08-OP04` / `S12-OP13`: Unbounded `misora_artificial_boxes.json` growth (retired SHAs never GC'd).
   - `S12-OP12`: `story_worker.main()` catches `KeyError/TypeError/AttributeError` as exit 5.
   - `S14-OP01..04`: Permissive `json.loads` in `story_config.py`, non-namespaced `file://` `localStorage`, ambiguous `"Check Batch Health"` label, CP1252-as-corrupt prompt wording.
   - `S15-OP03/04`: Tautological `test_release.py` `test_contexts` (`date(2027, 4, 5)` hits Yui's birthday — already in Wave 0); `test_architecture_guard.py` MRO lock checks `bases[:9]` only.

---

## 4. Remaining Coverage Blind Spots (Honest Inventory)
1. **No Live Windows Tk Execution (Phase 2 of Track 0):** Modal grabs, selection/scroll yank, tag stacking, `<B1-Motion>`, All Script/Dual borders, `RubyCanvasView`, `DarkMenuBar` hops/outside-click, Preview Split/Legacy focus, `txt_box0_summary` Cut/Paste, AST/dirty/Undo commit.
2. **No Real `UnityPy` Execution for 3 Bundle Flows (Phase 2 of Track 0):** Movie Subtitle `.rows` round-trip, non-dummy LipSync (`love`/`shiori`/`gacha`), and `check_integrity` + `revert_autowrap` (including multi-segment `youagain`).
3. **Single-Auditor-Only Body Reads (where Qwen hit sandbox quota — covered by GPT Web only):** `core/story_{workflow,dispatch,web,parallel,resilience,progress}.py`, `ui/kernels/{replace_kernel,word_wrap_kernel,box_clipboard_raw_kernel}.py`, `ui/mixins/{search_replace,shell_integration}.py`, `ui/dialogs/options_tabs/paths_tab.py`, `ui/dialogs/{mtl_settings_dialog,xuat_cleanup_dialog}.py`, `core/subtitle_{codec,scripts,session}.py`, `core/bundle_import.py`, `ui/widgets.py`, `assets/preview_frames.py`.
4. **No Real Glossary v4 / `master_cdb_derived.db` Attached in Web Sandboxes:** `units.resolve()` census and real DB-backed glossary fixtures were not executed in GPT/Qwen sandboxes.
5. **P2 Live-Code Spot-Check Status:** All **1 P0 + 23 P1** items + all **9 adjudications (`ADJ-01..09`)** are directly verified against live `8ced16c5a67a` source. The remaining ~180 P2 items carry auditor-supplied file:line anchors and will be verified at edit time inside Waves 0–5.
