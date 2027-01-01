# Misora `v1.6.9` — Master Cross-Audit Recapitulation (30 Dual-AI Reports + Track 0 + Live Game)

- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Pinned Source Baseline:** `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Pinned AI Slices Mirror:** `ai-slices @ 83794b7d0d3e3dced41b12b1842a7c2a9c6a4187`
- **Audit Corpus Consolidated (32 Evidence Inputs):**
  - **15 GPT Web Reports:** `Misora/Reviews/v169_audit/2027-01-01_Seg01..Seg15_*_GPT.md`
  - **15 Qwen Reports:** `Misora/Audit/Qwen_markdown_20270101_*.md` (covering `Seg01..Seg15`)
  - **1 Local Windows Hardware Report:** `Misora/Reviews/v169_audit/2027-01-01_Track0_Windows_LiveTk_UnityPy_Report.md` (`main @ 6ec7f0ab5e1e`, pre-hygiene commit)
  - **1 Live In-Game Reproduction (Owner):** Multi-segment ADV dialogue `youagain` spacing loss (`[345] PRINT` + `[346] SE` + `[347] PRINT`)
- **Evaluation Standard:** Strict 3-lens separation (**`1. BUG`**, **`2. OVERENG`**, **`3. OPINION`**) plus Lead adjudication of cross-auditor disputes, false positives, and coverage gaps. Nothing in this document claims any fix has been applied yet.

---

## 0. Executive Summary & Coverage Scorecard

### 0.1 High-Level Totals (Post-Adjudication, Deduplicated)
- **Confirmed P0 (Release / CI Deadlock):** **1** (`AGENTS.md` `6,250 B > 6,144 B` blocks every push/PR CI & `release.yml`).
- **Confirmed P1 (Data Integrity / Security / Functional Break / Live Game):** **22** (including Live `youagain`, 6 dual-confirmed, 4 GPT-unique, 11 Qwen-unique).
- **Confirmed P2 (Edge Bugs / UX / Reliability / Consistency):** **~118** cataloged completely across all 15 segments (20 dual-confirmed).
- **Disproven / False Positives / Overstated Claims Quarantined:** **4** major items (including two Qwen P1 POSIX `stat` false positives disproven by Qwen Seg 10's own Linux sandbox, and one overstated Tier-2 receipt P1).
- **Design Trade-Off Requiring Explicit Owner Call:** **1** (`live_preview.on_dialogue_content_changed` early-return during active typing — intentional `v1.6.9` anti-lock guard vs Condition-2 `editor_full` auto-switch).
- **OVERENG Items Cataloged:** **48** distinct items grouped into High-Payoff Simplify, Medium-Payoff Refactor, and Justified Defense-in-Depth.

### 0.2 Segment-by-Segment Matrix & Coverage Honesty

| Seg | Domain | GPT Raw (P0/P1/P2 · OE · OP) | Qwen Raw (P0/P1/P2 · OE · OP) | Dual-Confirmed Bugs | Coverage Limitations / Caveats |
|---|---|---:|---:|---:|---|
| **01** | Shortcuts, Focus & Grabs | 0/0/2 · 1 · 3 | 0/2/11 · 7 · 8 | 2 | No live Win32 Tk event loop in either web sandbox; Track 0 ran 34/34 shortcut/exportselection assertions (broader Tk matrix pending). |
| **02** | Highlights, WCAG, Ruler & Ruby | 0/0/5 · 2 · 6 | 0/2/12 · 6 · 6 | 3 | Qwen skipped body-level audit of `ui/widgets.py` & `assets/preview_frames.py`; no live `_tkinter` display. |
| **03** | Workspace Mixins, Dual & Subtitle | 0/0/3 · 2 · 4 | 0/3/12 · 8 · 9 | 2 | Source/AST/stub-only; no live Tk. |
| **04** | Desktop Core Kernels & Search | 0/1/6 · 1 · 3 | 0/3/15 · 7 · 9 | 3 | GPT source-only (no container DNS); Qwen body-audited 4/9 files (`replace_kernel`, `search_replace`, `word_wrap_kernel`, `box_clipboard_raw_kernel`, `shell_integration` index-only). |
| **05** | Options, Dialogs, Integrity & Lifecycle | 0/0/2 · 2 · 3 | 0/0/10 · 8 · 7 | 1 | GPT source-only; Qwen `paths_tab.py` index-only, `mecab_glossary_tab` slice 1 index-only. |
| **06** | MTL, XUAT, Glossary UI & Hosts | 0/0/3 · 4 · 5 | 0/1/15 · 6 · 10 | 2 | Both source-only (no Tk/thread harness); Qwen `mtl_settings_dialog.py` & `xuat_cleanup_dialog.py` index-only. |
| **07** | Story AST, Wrap, PA-04 & Codec | 0/0/5 · 1 · 4 | 0/1/10 · 6 · 7 | 3 | Both source-only (GPT no DNS, Qwen sandbox down). |
| **08** | Bundle I/O, Integrity, Tier-2 & Media | 0/1/3 · 0 · 3 | 0/2/14 · 6 · 7 | 4 | No `UnityPy` in web sandboxes; Qwen `subtitle_codec/scripts/session` & `bundle_import` index-only; Track 0 verified ADV load/save only (Movie `.rows` / non-dummy LipSync / `check_integrity` / `revert_autowrap` pending). |
| **09** | CAT ADV Commands, Edits & Ruler | 0/1/1 · 3 · 3 | 0/0/5 · 6 · 6 | 1 | GPT source-only; Qwen executed Probes 1–2 + `_dispose_picker` in sandbox (UI rapid-switch races source-only). |
| **10** | XUAT Stack, Search & Glossary v4 | 0/1/3 · 1 · 3 | 0/1/6 · 4 · 7 | 2 | No attached real Glossary v4 / `master_cdb_derived.db` in web sandboxes; CPython 3.10 in Qwen sandbox. |
| **11** | MTL Plugins, MeCab, Security & Win32 | 0/1/4 · 1 · 3 | 0/0/8 (+3 P3) · 6 · 8 | 2 | Linux headless; Win32 Job/DPAPI/ATLAS DLL/MeCab native binaries source-observed only. |
| **12** | Auto Story Worker, QC & Apply | 0/0/7 · 1 · 8 | 0/2/12 · 6 · 7 | 2 | GPT ran synthetic probes; Qwen sandbox unavailable (desk-checks only); no `UnityPy`. |
| **13** | Auto Story Workflow, Dispatch & Web | 0/1/3 · 3 · 5 | 0/0/4 · 6 · 5 | 0 | GPT ran bare-Git & ZIP probes; **Qwen ~94% unread** (only `story_reset.py` L1–180 read due to sandbox egress/quota). |
| **14** | Auto Story Config, Launcher & Dashboard | 0/0/2 · 0 · 4 | 0/1/4 · 4 · 6 | 1 | GPT ran Node 22 mock-DOM + loopback probes; Qwen ran Python CSP/loopback probes (no JS runtime). |
| **15** | CI, Tests, Release & Repo Hygiene | 0/1/2 · 1 · 5 | 1/2/9 · 7 · 12 | 3 | GPT checked hosted Actions run `#53057041631` (failed Step B on both OSes); Qwen re-executed `run_tier`/`gitignore`/`generate_symbol_index` in Python 3.12 sandbox. |
| **Track 0** | Local Windows 11 Hardware | — | — | — | Headless Tier 1 (`173/173`), Tier 2 (`617/617 + 6 skip`), Arch (`4/4`), Release (`3/3`), N-4 `--check`, `0 .pyc`, Live Tk `34/34` partial, ADV UnityPy `1/1` PASS. Broader Live-Tk & Movie/LipSync/Integrity probes deferred until post-audit. |

---

## 1. Lead Adjudication: Disproven Claims, False Positives & Design Trade-Offs

Before scheduling a single fix, cross-auditing caught **4 false/overstated claims** and **1 intentional design trade-off** that must NOT be blindly acted on:

| ID | Claimed By | Claim Summary | Lead Verdict | Exact Verification Evidence |
|---|---|---|---|---|
| **ADJ-01** | Qwen Seg 08 (`B1`), Qwen Seg 12 (`B1`) | `stat.FILE_ATTRIBUTE_REPARSE_POINT` raises `AttributeError` on Linux, bricking `core/tier2_backup.py:61-63` and `core/story_worker.py:594-598` on POSIX. | **FALSE POSITIVE (on CPython 3.8+)** | Qwen Seg 10 (`OPINION-06`) executed `hasattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT")` on Linux CPython and proved it returns **`True`** (CPython `Lib/stat.py` defines `FILE_ATTRIBUTE_*` constants unconditionally). Both Seg 08 and Seg 12 had no sandbox execution and misread the Windows doc note. Defensive `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` is harmless hygiene (P3), NOT a P0/P1 outage. |
| **ADJ-02** | Qwen Seg 08 (`B2`) | `core/bundle_io.py:582-588` comment `# Capture resets the receipt before each attempt` is false, leaving stale `doc._tier2_verified_sha` on failed save. | **OVERSTATED / DISPROVEN FOR SHIPPED CALLER** | Verified directly in `ui/kernels/tier2_kernel.py`: `capture()` explicitly executes `doc._tier2_verified_sha = None` before returning `Pending` (literally fulfilling the comment). Only hypothetical direct callers bypassing `tier2_kernel.capture()` could see stale state. Downgrade from P1 to low-priority defensive hardening (`doc._tier2_verified_sha = None` at top of `save_bundle_story`). |
| **ADJ-03** | GPT Seg 01 (`P2`), Qwen Seg 01 (`BUG-04`) | `ui/live_preview.py:525-534` (`on_dialogue_content_changed`) returns early after `render_now(app)` when `prev_eff == "split"` and focus is on `txt_dialogue`, bypassing `evaluate_effective_mode` (`editor_full` Split -> Legacy switch). | **INTENTIONAL `v1.6.9` GUARD — NEEDS OWNER CALL** | Added deliberately in `v1.6.9` (`6ec7f0ab`) so typing a 4th line in Split preview does NOT suddenly destroy `txt_dialogue` and yank the user into read-only Legacy mid-sentence. **Do NOT blindly delete this early return** without deciding the UX policy (recommended: keep editor editable while focused, show an overflow badge/toast, and switch to Legacy only on explicit toggle or focus-out; update docstring to match). |
| **ADJ-04** | Qwen Seg 01 (`BUG-03` direction) | Qwen assumed host stores public `app.ai_prompt_panel` while `_get_active_text_widget` checks `_ai_prompt_panel`. | **ROOT BUG CONFIRMED, DIRECTION INVERTED** | Verified in `misora.py` init and `ui/mixins/side_drawer.py:203-209`: the real host attribute IS **`self._ai_prompt_panel`**. Therefore GPT Seg 01's direction is exact: `_is_auxiliary_input_widget` (`misora.py:1920`) has the typo (`ai_prompt_panel`), breaking `block_auxiliary=True` guards for `Ctrl+L`/`Ctrl+Shift+V`/`Ctrl+Alt+*` while focused in AI Prompt. |
| **ADJ-05** | Qwen Seg 02/03/07/10/15 | Extractor-induced artifacts (`misora_announce.py` `footer`, `GRADIENT_RE`, `inactiveslectbackground`, `side_drawer.py` `\n`, `UNIT_VARIANT_RE`, `_directory` UNC tuple). | **RETRACTED BY AUDITOR** | Properly self-caught and discarded by Qwen after byte-level GitHub API/tarball verification. Confirmed non-issues. |

---

## 2. Master Verified BUG Ledger (100% Complete, Grouped by Remediation Wave)

### Wave 0 — Immediate Release Unblock & Live Game Bug (`v1.6.10` Urgent)

| Master ID | Sev | Source | Evidence | File:Line & Symbol | Root Cause & Concrete Fix |
|---|---|---|---|---|---|
| **V169-B001** | **P0** | **BOTH** (Seg 15) | `CODE-VERIFIED` + Hosted CI `#53057041631` | `AGENTS.md` (`6,250 B`) vs `.github/workflows/ci-headless.yml:92-96` (`6,144 B` limit) | Hard byte-ceiling assertion fails Step B deterministically on both Ubuntu & Windows, skipping Steps C–E and deadlocking `release.yml` (`#53057074145`). Trim `AGENTS.md` or raise/soften the prose byte-budget guard so docs never deadlock releases. |
| **V169-B002** | **P1** | **LIVE-GAME** (Owner) | `LIVE-GAME` + `CODE-VERIFIED` | `core/bundle_integrity.py:701-769` (`revert_autowrap`), `core/word_wrap.py:582` (`unwrap_text`), `ui/kernels/word_wrap_kernel.py:567`, `core/story_apply.py:53-77` (`inject`), `core/story_qc.py` | Multi-segment ADV box (`[345] PRINT 'We\'re counting on you'` + `[346] SE` + `[347] PRINT 'again this year too♪'`) renders `youagain` with missing space. (1) `unwrap_text(..., preserve_blank_paragraphs=False)` strips trailing/leading `\n` on per-segment slots without inserting `" "` across Latin segment boundaries. (2) Auto Story `inject`/`story_qc` has no inter-segment Latin-boundary space guard across same-box records. Fix both paths with box-level inter-segment boundary awareness. |
| **V169-B003** | **P1** | **QWEN** (Seg 15) | `PROVEN-IN-SANDBOX` | `tests/run_tier.py:98,148,186,233`; `.github/workflows/release.yml` | `__init__.py` is classified Tier 0 (`_TIER0_EXACT`), so a version-bump release commit runs **0 unit tests** yet satisfies CI and triggers `release.yml`. Force Tier 2 (`--tier 2` / `all`) on release workflows and version bumps regardless of diff. |
| **V169-B004** | **P1** | **BOTH** (Seg 15) | `PROVEN-IN-SANDBOX` | `tests/run_tier.py:109-165` (`_TIER2_PREFIXES`, `classify_path`) | `_TIER2_PREFIXES` has typo `"core/mecab_"` (actual dir is `core/mecab/`), and `misora.py`, `core/search_engine.py`, `core/inject_workflow.py` fall through to Tier 1, skipping their 23 Tier-2 suites. Fix prefix to `"core/mecab/"` and promote `misora.py` + core search/inject kernels to Tier 2. |
| **V169-B005** | **P2** | **BOTH** (Seg 15) | `SOURCE-OBSERVED` | `PROJECT_STATE.md:3-4,33-46` | Stale version snapshot (`v1.6.4` vs `__init__.py` `1.6.9`) and outdated "uncommitted / pending" tier claims. Sync to `v1.6.9` / `v1.6.10`. |
| **V169-B006** | **P2** | **BOTH** (Seg 15) | `PROVEN-IN-SANDBOX` | `.gitignore:1-51`, `tools/release/build_exe.py:13-35` | Line 43 `Windows System` missing leading `#` (live pattern); `*.ini` over-broad; missing `dist/`, `build/`, `*.spec`, `*.exe` ignores for local PyInstaller builds. |
| **V169-B007** | **P2** | **QWEN** (Seg 15) | `SOURCE-OBSERVED` | `.github/workflows/backup-to-gdrive.yml`, `.github/workflows/ci-headless.yml:74`, `tools/generate_symbol_index.py:24` | (a) `backup-to-gdrive.yml` sets `COMMIT_SHA: ${{ github.event.head_commit.message }}` instead of `github.sha`. (b) Step A compile skips `.github/scripts/build_gemini_index.py`. (c) `generate_symbol_index.py` uses non-recursive `core/*.py`, silently missing nested `core/{mecab,glossary_v4,mtl_plugins}/`. |

---

### Wave 1 — Core Data Integrity, Atomicity, Security & Pipeline Correctness (`P1` Priority)

| Master ID | Sev | Source | Evidence | File:Line & Symbol | Root Cause & Concrete Fix |
|---|---|---|---|---|---|
| **V169-B010** | **P1** | **BOTH** (Seg 08) | `PROVEN-IN-SANDBOX` | `core/bundle_io.py:147-164,465-480,568-572`; `core/monobehaviour_io.py:299-319,422` | `replace_file_with_retry()` checks only `(mtime_ns, size)`, discarding the SHA-256 preflight; same-size external replacements overwrite silently. Include `(st_dev, st_ino, st_ctime_ns)` + cooperative writer lock & digest revalidation before replace. |
| **V169-B011** | **P1** | **GPT** (Seg 04) | `SOURCE-OBSERVED` | `ui/kernels/undo_kernel.py:130-161,959-1049` (`_apply_bulk_file_delta`) | Bulk-file Undo/Redo writes before/after snapshots directly without checking whether the live disk file diverged after Replace All; silent loss of post-operation external edits (and rollback restores Replace-All opposite snapshot, not live disk). Store expected SHA-256 for both sides and abort whole op on mismatch. |
| **V169-B012** | **P1** | **BOTH** (Seg 04) | `SOURCE-OBSERVED` | `ui/kernels/undo_kernel.py:243-466,671-755,758-803,806-941,1056-1098` | Delta appliers (`_apply_document_records_delta`, `_apply_box_structural_delta`, `_apply_box_snapshot_replace_delta`) leave post-mutation side effects (`sync_manager`, locks, metadata, `_widget_owners`) outside rollback guards; outer batch loop never rolls back the failing delta and puts the op back on the stack when `applied_deltas` is empty. Make each applier transactional through all side effects and return structured mutation/rollback status. |
| **V169-B013** | **P1** | **BOTH** (Seg 04) | `SOURCE-OBSERVED` | `ui/kernels/document_io_kernel.py:851-885` (`_update_views`) | Page-view render `except` handler still sets `state="normal"` and stamps `"dialogue"` widget ownership even if `insert` failed partway, turning partial/empty widget text authoritative for next flush/save. Clear owner (or verify widget text == `box.clean_text` and reset `edit_modified(False)`) on recovery. |
| **V169-B014** | **P1** | **QWEN** (Seg 04) | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:959-1046` (`_sync_open_bundle_after_disk_restore`) | Does not special-case movie subtitle entries (`entry["doc"] is None`, `entry["subtitle"] = SubtitleSession`). Mutates `entry["doc"]/env/obj` before crashing on `b_doc.boxes`, pairing fresh Unity env/obj with stale `SubtitleSession`. Mirror `_reload_diverged_entry_from_disk` (`document_io_kernel.py:1210-1214`). |
| **V169-B015** | **P1** | **GPT** (Seg 13) | `PROVEN-IN-SANDBOX` + `CODE-VERIFIED` | `core/story_reset.py:308-361` (`execute_reset`), `core/story_web.py:1387-1390` (`prune_remote_misora_runs`) | `execute_reset` skips comparing `remote_slug`/`remote_runs`/`remote_warnings` and passes `all_runs=(preview.scope == "all")`, causing `prune_remote_misora_runs` to delete newly pushed remote runs never shown in the confirmed preview. Enforce `preview.remote_runs` as an exact allow-list (`all_runs=False`) and abort on remote drift. |
| **V169-B016** | **P1** | **GPT** (Seg 11) | `PROVEN-IN-SANDBOX` | `core/mtl_engine.py:175-200,547-582` (`_validate_llm_endpoint_url`, `_translate_llm`) | Plaintext non-loopback HTTP is rejected only when separate `api_key` is non-empty; URL userinfo (`user:pass@host`) or query secrets (`?api_key=SECRET`) bypass the guard when `llm_api_key == ""`. Reject URL userinfo and credential query params on non-loopback HTTP (or ban URL credentials outright). |
| **V169-B017** | **P1** | **BOTH** (Seg 10) | `PROVEN-IN-SANDBOX` | `core/search_engine.py:488-583,858-878,1230-1245` (`validate_safe_regex_pattern`) | Threshold `len(unbounded_run) >= 3` allows two overlapping unbounded quantifiers (`a*a*Z` / `a*a*b`), causing quadratic backtracking (`1.58s` at 2k chars, multi-minute hang at 65k `MAX_REGEX_LINE_LEN`) with no intra-line cancellation/timeout. Lower threshold to 2 for overlapping unbounded repeats and add match timeout or worker isolation. |
| **V169-B018** | **P1** | **QWEN** (Seg 10) | `PROVEN-IN-SANDBOX` | `core/xunity_sync.py:503-832` (`batch_sync` L788-829) | Multi-file token sync writes `a.txt`, fails on `b.txt`, reports token as `io_failed`, and leaves `a.txt` mutated with zero cross-file rollback (next retry triggers spurious C1 conflict). Track written files and restore prior snapshots on failure, or explicitly report partial commit. |
| **V169-B019** | **P1** | **QWEN** (Seg 07) | `SOURCE-OBSERVED` | `core/continuation_box.py:254-368` (`delete_artificial_box`) | Mutates `doc.records`/`removed_records` and calls `_rebuild_boxes()`, then raises `RuntimeError` if `len(doc.boxes) != old_box_count - 1` **without rolling back**. Capture `orig_records`/`orig_removed` and restore on invariant failure (matching `move_box` & `merge_artificial_continuation_boxes`). |
| **V169-B020** | **P1** | **BOTH** (Seg 09) | `SOURCE-OBSERVED` | `core/adv_commands.py:17-60,157,295-315`; `core/story_ast.py:43-78,1186-1197`; `core/adv_edits.py:227-245,343-400` | Official IDs (`7=TAG`, `8=GOTO`, `11=CHOICE`, `41=WINDOW_VISIBLE`, `80=EFFECT_ENV`) conflict with `story_ast._CMD_MAP` (`7=BGM`, `8=SE`, `11=WAIT`, `41=bloom`, `80=window_visible`, `91/92/122=choice/jump`). Hand-authored bare-name v2 lines (`bgm`/`se`/`wait`) get misclassified as branches, legacy `41 bloom` invalidates the `s23-normal` ruler, and legacy `91/92/122` bypass branch protection. Establish explicit opcode dialect normalization / fail-closed validation at parse/import boundary. |
| **V169-B021** | **P1** | **QWEN** (Seg 12) | `SOURCE-OBSERVED` + `CODE-VERIFIED` | `core/story_qc.py:175-182` (`check_translation_qc`) | `jp_n >= 14 and en_n < 4` hard-errors `choice_length_mismatch` on valid short affirmative/negative choices (`"Yes"`, `"No"`, `"OK"`), violating the zero-false-positive contract and blocking install. Exempt standard short responses or demote to warning. |

---

### Wave 2 — GUI Shortcuts, Preview, Highlights, Mixins, MTL & Dashboard (`P1` Priority)

| Master ID | Sev | Source | Evidence | File:Line & Symbol | Root Cause & Concrete Fix |
|---|---|---|---|---|---|
| **V169-B030** | **P1** | **QWEN** (Seg 01) | `PROVEN-IN-SANDBOX` | `misora.py:1961-1991,2046-2050,2365-2366` | Read-only viewer guard in `_on_misora_shortcut` checks `not is_shift`, letting `Ctrl+Shift+V` leak into `on_paste_cross_box` (story mutation) while reading `txt_results`/`txt_raw_text`; `_guard_root_shortcut` also lacks a read-only viewer check. Block mutating Shift shortcuts on read-only viewers in both places. |
| **V169-B031** | **P1** | **QWEN** (Seg 01) | `PROVEN-IN-SANDBOX` + `CODE-VERIFIED` | `ui/live_preview.py:242-264` (`_ensure_txt_dialogue_editable`) | Unconditionally sets `txt_dialogue.state = "normal"` without checking `is_box_locked(idx)` (unlike `box_edit_kernel.ensure_dialogue_workspace_ready:1052`), unlocking a locked box whenever Preview toggles off/split or exits Legacy. Add `is_box_locked` guard. |
| **V169-B032** | **P1** | **QWEN** (Seg 06) | `SOURCE-OBSERVED` + `CODE-VERIFIED` | `ui/dialogs/mtl_batch_dialog.py:43,91-93,151-160,259-306,538-542` | `_begin_batch` sets `_is_running=True` before fallible `var_delay.get()` (free-text Spinbox) / engine build and before creating `_worker_cancel` or starting poller. On first-run error `_on_close` raises `AttributeError` (modal unclosable); on later-run error `_on_close` calls `withdraw()` without poll -> **invisible Toplevel holds app grab forever**. Validate before setting `_is_running`, wrap in `try/except`, and release grab + destroy when no poll runs. |
| **V169-B033** | **P1** | **QWEN** (Seg 02) | `PROVEN-IN-SANDBOX` | `ui/preview_ruby.py:105-158`; `ui/kernels/theme_style_kernel.py:1493-1626` | Both preview renderers emit `[color=...]`, `[/color]`, and `[c]hex[/c]` as literal text, and `[/]` fails to clear the color stack (only resets style flags). Align both renderers with `core/ngui_tags.py` via one shared tag-semantics handler. |
| **V169-B034** | **P1** | **QWEN** (Seg 03) | `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py:125-150` (`_broadcast`, `set_paused`) | Any transient render exception permanently calls `self.detach(view)` on a live docked console, killing the log feed with no re-attach. Detach only when `not view.winfo_exists()`. |
| **V169-B035** | **P1** | **BOTH** (Seg 03) | `PROVEN-IN-SANDBOX` | `ui/dual_view.py:605-660` (`_snapshot_for_index`) | Cache key rebuilds a full nested tuple of every box, segment text, and record args on every cache hit (`~3.98 ms/call`, `~40 ms` per 10-card All Script scroll frame). Replace with an `O(1)` monotonic document/snapshot revision counter. |
| **V169-B036** | **P1** | **QWEN** (Seg 03) | `CODE-VERIFIED` | `ui/mixins/side_drawer.py:166-209,457-462`; `misora.py` | `_side_drawer_pinned` has zero readers anywhere in the codebase (placebo button), and initial icon `📌` is inverted (`pinned=False`), making the first click a visual no-op. Either wire into `ui/pa01_layout.py` narrow-layout collapse or remove the dead control. |
| **V169-B037** | **P1** | **QWEN** (Seg 14) | `PROVEN-IN-SANDBOX` + `CODE-VERIFIED` | `core/story_dashboard.py:84-105,311-313,364-385` | CSP `style-src 'nonce-...'` without `style-src-attr` blocks all 5 inline `style="..."` attributes (`margin:0`, `cursor:pointer`, `width:auto` on auto-refresh checkbox -> checkbox expands to `340px`). Move the 5 inline styles into CSS classes inside the nonce'd `<style>` block. |

---

### Wave 3 — Complete P2 Bug Catalog (All 15 Segments — Nothing Dropped)

#### Segment 01 — Shortcuts, Focus & Grabs (P2)
- **V169-B101 (`BOTH`, `PROVEN-IN-SANDBOX`):** `misora.py:1910-1925` `_is_auxiliary_input_widget` looks up `self.ai_prompt_panel` instead of `self._ai_prompt_panel` -> `Ctrl+L`/`Ctrl+Shift+V`/`Ctrl+Alt+*` leak to root from AI Prompt editor.
- **V169-B102 (`QWEN`, `PROVEN-IN-SANDBOX`):** `ui/mixins/speaker_autocomplete.py:375-417` `_restore_speaker_entry_focus` whitelist only covers 5 editors; `focus_force()` + nested `update()` can steal focus from All Script cards, AI Prompt, Raw edit, QE segments, and MTL scratchpads.
- **V169-B103 (`QWEN`, `PROVEN-IN-SANDBOX`):** `ui/dark_menubar.py:103-106` `show()` captures `previous_focus` *after* internal `dismiss()`, losing originating editor focus across header hops.
- **V169-B104 (`QWEN`, `PROVEN-IN-SANDBOX`):** `ui/dark_menubar.py:225-253` outside-click on non-focusable widget (`takefocus="0"` Label/Frame) dismisses with `restore=False` and drops focus completely.
- **V169-B105 (`QWEN`, `PROVEN-IN-SANDBOX`):** `misora.py:1787-1799` `on_insert_ruby._commit` ignores user-edited `b_txt` (Base Text) whenever `selected_base` was non-empty.
- **V169-B106 (`QWEN`, `PROVEN-IN-SANDBOX`):** `misora.py:2251-2272` `_on_entry_select_all` only binds `"Entry"` and checks `isinstance(w, tk.Entry)`, missing `ttk.Entry` (`TEntry`).
- **V169-B107 (`QWEN`, `PROVEN-IN-SANDBOX`):** `misora.py:2332-2359` root `<Control-s>`, `<Control-q>`, `<Control-t>` lack uppercase `<Control-S>/<Control-Q>/<Control-T>` twins -> dead with CapsLock on untagged focus targets.
- **V169-B108 (`QWEN`, `PROVEN-IN-SANDBOX`):** `misora.py:2094` CSIF `Ctrl+V` passes any `tk.Widget` (e.g. Button/Label/Canvas) instead of restricting to `tk.Text` before falling back to `_get_active_text_widget()`.
- **V169-B109 (`QWEN`, `SOURCE-OBSERVED`):** `ui/kernels/box_edit_kernel.py:1107` `_on_dialogue_edited` indexes `self.current_doc.boxes[idx]` without `0 <= idx < len(boxes)` guard.
- **V169-B110 (`QWEN`, `PROVEN-IN-SANDBOX`):** `ui/live_preview.py:558-607` `install_box_wheel` drops multi-notch overshoot (`delta=240` -> 1 box) on Windows and skips accumulation on non-Windows.

#### Segment 02 — Highlights, WCAG, Ruler, Preview & Ruby (P2)
- **V169-B111 (`BOTH`, `PROVEN-IN-SANDBOX`):** `ui/pa01_layout.py:841-867` `get_pa01_box_cluster_palette()` + `ui/theme_utils.py:162-172` `best_contrast_fg()` (`#14141a` dark default / 2-candidate picker without `#000000` floor) fail WCAG `< 4.5:1` on custom/mid-gray (`#7a7a7a`/`#888888`) and neon themes.
- **V169-B112 (`GPT`, `PROVEN-IN-SANDBOX`):** `ui/kernels/theme_style_kernel.py:601-626` `compiled_ruby`/`compiled_player` tags fall to `3.545:1` on `#888888`; lines `192-197,714-717` (`Header.TLabel`, `Muted.TLabel`, `label_accent`, `label_voice`) bypass contrast correction (`1.00:1` on neon); lines `133-138,202-208` `ribbon_primary_btn` reuses base `accent_fg` on `action_hover` (`3.545:1`).
- **V169-B113 (`BOTH`, `PROVEN-IN-SANDBOX`):** `ui/pa01_layout.py:1235-1281` `measure_box0_summary_metrics()` drops leading/trailing spaces and undercounts whitespace-only paragraphs (suppresses overflow warning).
- **V169-B114 (`QWEN`, `PROVEN-IN-SANDBOX`):** `ui/theme_utils.py:248-315` `get_all_script_card_palette()` returns no `fg` token (fails contrast on adversarial themes) and 1-retry rail distinctness guard can collide.
- **V169-B115 (`QWEN`, `PROVEN-IN-SANDBOX`):** Light/dark classification splits across 3 surfaces (`bg_dark`, `bg_editor`, `bg_panel`) across `theme_utils.py` & `theme_style_kernel.py`.
- **V169-B116 (`QWEN`, `SOURCE-OBSERVED`):** `theme_style_kernel.py:1246-1490` dynamically created `cstyle_*` tags outrank `search_hit`/`sel` in non-ruby preview Text; nameplate width measured regular-weight while drawn bold; `ngui_tag` fallback silent on mixed themes.
- **V169-B117 (`QWEN`, `SOURCE-OBSERVED`):** Incomplete `inactiveselectbackground`/selection theming on `entry_box0_title/subtitle`, `entry_speaker`, `txt_results`, `txt_opened_files`, `txt_glossary` (`theme_style_kernel.py:154-520`).
- **V169-B118 (`QWEN`, `PROVEN-IN-SANDBOX`):** `ui/ruby_layout.py` + `ui/ruby_view.py`: oversized single token overflows right edge with no horizontal scroll; hidden Text mirror (`ui/preview_ruby.py:237`) concatenates `漢字かんじ` without separator; nested `[rub:outer][rub:inner]AB[/rub][/rub]` leaks inner tag.
- **V169-B119 (`QWEN`, `SOURCE-OBSERVED`):** `ui/dialogue_ruler.py:7-28` + `adv_host_kernel.py:1796-1816` ruler ignores `txt_dialogue.xview()` horizontal scroll while docstring claims scroll sync; `ui/pa01_layout.py:557-612` `bind_editor_reflow` accumulates `<Configure>` bindings with `add="+"`; `assets/icon.py` fallback icon hardcodes 32px geometry.

#### Segment 03 — Workspace Mixins, Dual View & Subtitle UI (P2)
- **V169-B120 (`GPT`, `SOURCE-OBSERVED`):** `ui/mixins/all_script_view.py:1484-1490` slices full `_as_slot_offsets[dlg_start_slot:]` (`O(N)`) before `bisect_right` instead of passing `lo=dlg_start_slot`.
- **V169-B121 (`BOTH`, `PROVEN-IN-SANDBOX`):** Missing `exportselection=False` on interactive entries: `entry_box0_title/subtitle` (`panels.py:1619,1653`), `ent_glossary_filter` (`side_drawer.py:223`), `source_box0_title/subtitle` (`dual_view.py:142,165`), `_search_entry` (`debug_console.py:316`), and subtitle `find`/timing `ttk.Entry` (`subtitle_editor.py:49-149`).
- **V169-B122 (`QWEN`, `SOURCE-OBSERVED`):** `all_script_view.py:1863-1926` `_focus_continuous_box` does not clear ghost `"sel"` on non-active cards during keyboard navigation; `_on_toggle_continuous_view` (`L624-692`) caret restore checks `not self.current_doc`, losing caret offset when leaving All Script with a doc open.
- **V169-B123 (`QWEN`, `PROVEN-IN-SANDBOX`):** `<Shift-Button-1>` unguarded on disabled click lists (`txt_glossary`, `txt_results`, `txt_opened_files`).
- **V169-B124 (`QWEN`, `PROVEN-IN-SANDBOX`):** `debug_console.py`: `_render` (`L482-509`) unconditionally calls `see("end")` (yanks user reading history) and rebuilds all 2000 lines every 200 ms; `open_popout` (`L161-202`) lacks `_stopped` guard after `shutdown()`; `_append` broadcasts empty generators; `attach` leaves throwing view registered; `start` dedupes identical queued events.
- **V169-B125 (`QWEN`, `SOURCE-OBSERVED`):** `ui/dual_view.py`: `_set_active` (`L481-546`) desyncs `requested=True` when `split.add` fails; `populate_pool_card_source` (`L1160-1341`) still formats & inserts hidden source widgets when Dual is off.
- **V169-B126 (`QWEN`, `SOURCE-OBSERVED`):** `ui/subtitle_editor.py`: `restore_original` (`L512-521`) unguarded `by_uid[uid]` lookup for added cues; `populate` (`L296-323`) unguarded `passes[s.filter]` for stale persisted filter.

#### Segment 04 — Desktop Core Kernels & Search (P2)
- **V169-B130 (`GPT`, `SOURCE-OBSERVED`):** `persistence_kernel.py:498-637` plain-text and v2-script Save have no external-disk conflict preflight (only bundles do).
- **V169-B131 (`GPT`, `SOURCE-OBSERVED`):** `box_clipboard_raw_kernel.py:19-31` `on_enter_raw_edit_mode` ignores `_flush_active_widget()` return; `persistence_kernel.py:1206-1215` `save_project` unconditionally exits raw edit mode and silently discards dirty Raw Commands buffer.
- **V169-B132 (`GPT`, `SOURCE-OBSERVED`):** `box_clipboard_raw_kernel.py:130-227,704-775` `on_apply_raw_commands` and `on_box_cut` mutate AST & call `sync_manager` before committing Undo delta without rollback guard.
- **V169-B133 (`GPT`, `SOURCE-OBSERVED`):** `replace_kernel.py:918-934` Replace All text/v2 write has final check-to-`write_atomic_utf8` TOCTOU window (unlike bundle path which passes `expected_source_sha256`).
- **V169-B134 (`QWEN`, `SOURCE-OBSERVED`):** `persistence_kernel.py:208-216` speaker flush swallows exceptions and returns `True`; `L153-163` same-document owner fallback can commit box A's text into box B; `L184-206` plain-text continuous view flushes compiled preview without `var_preview_compiled` guard; `L99-102` subtitle owner lacks bounds check; `L444-446,1176` raw path equality bypasses `_find_open_doc_key` (BUG-24); `L504-515` save preflights outside try-block; `L662-666` post-write bookkeeping inside save try-block reports "Save Failed" after successful write; `L633-643` absent cache entry defaults to UTF-8.
- **V169-B135 (`QWEN`, `SOURCE-OBSERVED`):** `document_io_kernel.py:521-537` reload prunes undo journal only for subtitles (story reload leaves stale deltas able to resurrect pre-reload text); `L1184-1229` `_reload_diverged_entry_from_disk` bundle branch skips `original_metadata`, glossary lifetime, and tier-2 re-attach; `L1692-1697` separate-destination Inject marks source file clean (disarms reload/close guards); `L93-105` `_process_opened_folder` counts failed opens and forces scope to `"current"` even when 0 files opened.
- **V169-B136 (`QWEN`, `SOURCE-OBSERVED`):** `undo_kernel.py:243-466` non-subtitle flush unchecked; rollback failure leaves journal `saved_revision` desynced; `ui/replace_prescan_dialog.py:28-43,74-115` `grab_set()` error leaks visible non-modal window + timer, and non-`Exception` worker death hangs `SimpleQueue.get()`.

#### Segment 05 — Options Modal, Dialogs, Integrity UI & Lifecycle (P2)
- **V169-B140 (`GPT`, `SOURCE-OBSERVED`):** `ui/dialogs/options_tabs/ai_log_tab.py:253-277` `_save_quick_launch_urls()` ignores `_save_user_prefs()` returning `False` and reports "saved".
- **V169-B141 (`GPT`, `SOURCE-OBSERVED`):** `ui/kernels/lifecycle_prefs_kernel.py:195-212` exit-time preference-save failure only sets status label immediately before `destroy()` (invisible to user, contradicts docstring).
- **V169-B142 (`QWEN`, `PROVEN-IN-SANDBOX`):** `ui/dialogs/continuation_warning.py:333-358` `_fit_and_center` clamps against primary screen width/height instead of monitor work area (jumps off secondary monitors).
- **V169-B143 (`BOTH`, `PROVEN-IN-SANDBOX`):** `ui/kernels/bundle_tools_kernel.py:212-231` `finish_many` silently drops all closed tabs if active tab changed or editing mid-job; `L201-210` `reserve_many` rollback reopen loop is unguarded (first failure strands remaining tabs and masks original error).
- **V169-B144 (`QWEN`, `SOURCE-OBSERVED`):** `ui/tier2_restore_dialog.py:98,274` unguarded `grab_set()` without `update_idletasks` can leave orphan non-modal dialog; `ui/dialogs/common.py:881-884` `AutoWordWrapDialog` attempts `grab_set()` before `_build_ui`/`update_idletasks` (silent non-modal re-entrancy allows doc switch before `_on_apply`), Apply stays enabled at `total_boxes == 0`, and wrap prefs mutate before apply succeeds.
- **V169-B145 (`QWEN`, `SOURCE-OBSERVED`):** `ui/dialogs/bundle_audit_common.py:728-753` `close(shutdown=True)` clears `_bundle_mutating` while non-daemon writer thread may still be writing; `lifecycle_prefs_kernel.py:134-215` sets `completed_destroy=True` before `self.destroy()` (wedges `_exit_in_progress` if destroy raises); `L623-824` `_load_user_prefs` corrupt-config recovery leaves partially applied fields instead of clean reset.
- **V169-B146 (`QWEN`, `SOURCE-OBSERVED`):** `ui/dialogs/options_modal.py:377-409` category-switch draft preservation only covers `("mtl", "appearance")`, silently discarding unsaved Quick Launch / Paths / Debug drafts.

#### Segment 06 — MTL Drawer, XUAT Dialogs & Host Kernels (P2)
- **V169-B150 (`BOTH`, `SOURCE-OBSERVED`):** `ui/mixins/mtl_drawer.py:497-520,847-868,1237-1244,1377-1388` + `ui/mtl_drawer_helpers.py:293-343`: dialogue scratchpad drafts are silently lost on box navigation & Dialogue->All Script mode switch, and late *manual* results unconditionally overwrite user-typed drafts + call `edit_reset()`.
- **V169-B151 (`GPT`, `SOURCE-OBSERVED`):** `ui/kernels/mtl_host_kernel.py:408-429,543-568,1135-1176`: 3 single-result MTL apply paths (drawer Apply, All Script Apply Selected, F8 poll) mutate AST without rollback if `undo_journal.record()` raises.
- **V169-B152 (`GPT`, `SOURCE-OBSERVED`):** `ui/kernels/xuat_host_kernel.py:244-260` `_supersede_xuat_build()` clears `_xuat_index_callbacks` and invokes only singleton `_xuat_on_superseded`, silently dropping joined live-auto waiters.
- **V169-B153 (`QWEN`, `SOURCE-OBSERVED`):** `ui/kernels/xuat_host_kernel.py:264,309,387,459` `_publish_xuat` requires keyword-only `unavailable` without default, omitted by 3 internal calls (masked only by `misora.py:3229` wrapper); `L486-521` `on_import_from_xuat` runs blocking sync rebuild and drops 3-category snapshot *before* checking if Import dialog is already open.
- **V169-B154 (`QWEN`, `SOURCE-OBSERVED`):** `ui/mixins/mtl_drawer.py:1310-1322` `_flush_mtl_all_scratchpad` drops user text when XUAT is transiently loading; `L976-1022` blocked dispatches leak `req_revs` and cancel prior in-flight request; `core/mtl_engine.py:747` synchronous `t.start()` error leaks `_mtl_single_pending` (50 ms poll forever).
- **V169-B155 (`QWEN`, `SOURCE-OBSERVED`):** `ui/dialogs/mtl_assistant_dialog.py`: `_on_apply` (`L969-988`) omits `old_seg_texts`/`new_seg_texts` & uses raw `old_box.uid`; `_on_fetch_all` (`L862`) queries paid DeepL/LLM with no consent prompt; `_on_engine_change` (`L689-693`) mutates `app.mtl_config.active_engine` in place bypassing transaction.
- **V169-B156 (`QWEN`, `SOURCE-OBSERVED`):** `ui/kernels/glossary_host_kernel.py`: `L1154` bare `IndexError` escapes to Tk on out-of-range sparse paste; `L1387-1412` ordinary-paste rollback fails to restore `_modified_boxes`/`_modified_box_uids`/`current_box_idx` (and lipsync merged branch risk `old_records=None`).
- **V169-B157 (`QWEN`, `SOURCE-OBSERVED`):** `ui/xuat_cache.py:464-468,528-551` `invalidate_engines` resets previously `"stale"` card to fresh draft; `L667-671` editable XUAT scratchpad wiped on every publish/navigation; `mtl_host_kernel.py:890` Apply All skips manual-override rows shown ✓ ready; `mtl_batch_dialog.py:235-253` miscounts skipped/fallback stats and wrong re-entrancy message.

#### Segment 07 — Story AST, Word Wrap, PA-04 & Codec (P2)
- **V169-B160 (`GPT`, `SOURCE-OBSERVED`):** `core/story_ast.py:264-289,367-409,764-803,901-1004` `BoxSnapshot` omits `extra_voice_records`, silently dropping secondary mid-box voice cues on `replace_box`/`delete_boxes` + Undo.
- **V169-B161 (`GPT`, `SOURCE-OBSERVED`):** `core/continuation_box.py:631-699` `merge_artificial_continuation_boxes` infers parent from current `idx - 1` adjacency instead of persisted parent UID — after `move_box` or interposing a same-speaker box, Revert can merge overflow into an unrelated box.
- **V169-B162 (`BOTH`, `SOURCE-OBSERVED`):** `core/undo_journal.py:331-338` coalescing updates `new_seg_texts` only when non-`None`, retaining stale segment lists across list->`None` transitions.
- **V169-B163 (`BOTH`, `SOURCE-OBSERVED`):** `core/story_ast.py:1186-1190` `from_v2_text` silently maps malformed `mystery#oops` to `cmd_id = 0` (`fade`) instead of failing closed.
- **V169-B164 (`BOTH`, `SOURCE-OBSERVED`):** `core/word_wrap.py:64-106` `iter_graphemes()` is partial UAX #29 (splits Indic GB9c conjuncts like `क्ष`, emoji subdivision tag sequences, Hangul jamo, and glues space after ZWJ).
- **V169-B165 (`QWEN`, `SOURCE-OBSERVED`):** `core/word_wrap.py:371` `_parse_open_tag_meta` length gate `(8, 10, 15, 19)` excludes 17-char mixed-width hex gradients (`[RRGGBB-RRGGBBAA]`); `L504-686` `wrap_text` splits only on `\n` (asymmetric with `unwrap_text`'s `break_char`) and `…`+Latin join heuristic makes `unwrap(wrap(x)) != x`.
- **V169-B166 (`QWEN`, `SOURCE-OBSERVED`):** `core/text_encoding.py:58-81` `_is_plausible_cp932` omits fullwidth Latin/digits `U+FF01-FF60` & Ext-A; `L160-184` `encode_with_metadata` drops BOM for non-canonical aliases (`utf8`, `utf16le`).
- **V169-B167 (`QWEN`, `SOURCE-OBSERVED`):** `core/continuation_box.py:254-368` `delete_artificial_box` may delete natural unowned `touch#10` between different-speaker boxes; `core/script_codec.py:38-52` CSIF escape non-idempotent for clean body lines already starting with `\@@` (needs live verification); `core/story_ast.py:1132-1160` docstring arity claim contradicts blank-speaker `print#6 -> tag#35`.

#### Segment 08 — Bundle I/O, Integrity, Tier-2, LipSync & Subtitle Core (P2)
- **V169-B170 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/bundle_io.py:485-555` ADV `save_bundle_story` excludes/verifies non-target objects by numeric `path_id` instead of composite `(assets_file.name, path_id)` key (unlike `monobehaviour_io.py:337-415`), plus `elif` name fallback at `L519-526` (Qwen B11).
- **V169-B171 (`BOTH`, `PROVEN-IN-SANDBOX`):** `core/bundle_io.py:113-136` `_backup_bundle` opens final `.bak` path directly with `"xb"` before copy finishes (crash leaves truncated/0-byte `.bak` under final name). Stage to temp + fsync + atomic rename.
- **V169-B172 (`BOTH`, `PROVEN-IN-SANDBOX`):** `core/installed_bundles.py:390-453` `Audit.parallel()` calls `fut.result()` before sibling timeout scan and blocks on `pool.shutdown(wait=True)` on ordinary future exceptions; running stuck threads are non-daemon and can hang process exit.
- **V169-B173 (`BOTH`, `SOURCE-OBSERVED`):** `core/bundle_integrity.py:65-77,650-659,756-769` offline `revert_autowrap` (when `original is None`) unwraps all lines in ordinary slots without CDN evidence, flattening intentional line breaks.
- **V169-B174 (`QWEN`, `SOURCE-OBSERVED`):** `core/installed_bundles.py:163-192` `hazards()` has inconsistent `_COLOR` vs `_PAIRED` grammars -> double-flags mixed `[color=ff0000]hello[-]` and blocks recovery; `L24-29` `stamp` includes `st_ctime_ns` (POSIX `chmod` causes false CDN-changed errors).
- **V169-B175 (`QWEN`, `SOURCE-OBSERVED`):** `core/subtitle_doc.py:473-493` `replace_rows` does not reject duplicate `uid`s (silently collapses snapshot map); `L68-85` `canonical_f32` accepts string timestamps.
- **V169-B176 (`QWEN`, `SOURCE-OBSERVED`):** `core/bundle_integrity.py:506-507` `_translations` extended-slice `parts[::2]` assignment lacks local length assertion; `L449-458` cross-device `quarantine` parks copy under `resources/_backup` (verify game redirector skips `_backup`); `core/lipsync_others.py:54,152-157` minor `_is_disabled` / case-sensitive `LIPSYNC_MNAME_RE`; `core/inject_workflow.py:388-402` `stale_disk_diverged` not blocked in `build_inject_plan`.

#### Segment 09 — CAT ADV Commands, Edits & Ruler (P2)
- **V169-B180 (`QWEN`, `SOURCE-OBSERVED`):** `ui/kernels/adv_host_kernel.py:654` `self.logger.exception(f"...", exc)` passes stray positional arg to %-format logger (same pattern in `box_edit_kernel.py:1237`).
- **V169-B181 (`QWEN`, `SOURCE-OBSERVED`):** `ui/kernels/adv_host_kernel.py:501-528` `_refresh_quick_edit_pane` Raw-tab branch clears dirty QE session without flushing to undo journal (asymmetric with active-tab branch at `L548-553`).
- **V169-B182 (`QWEN`, `SOURCE-OBSERVED`):** `core/adv_commands.py:216-217` `BoxAdvState.field()` returns `"Default (~Normal)"` for non-36/85 commands; `adv_host_kernel.py:1557-1572` `ensure_clean_editor_and_ruler_packed` swallows `TclError` when `dual_target_frame` differs from `clean_row.master`.

#### Segment 10 — XUAT Stack, Search Engine & Glossary v4 Core (P2)
- **V169-B190 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/xuat_index.py:160-171,481-493,550-582` `resolve_xuat_text_roots._add()` dedupes by `p.resolve()` while retaining unresolved `p`, so a rejected symlink alias listed first suppresses the later valid real root and returns `complete=True` empty/partial cache.
- **V169-B191 (`BOTH`, `PROVEN-IN-SANDBOX`):** `core/glossary_v4/masking.py:48-65` `PROTECTED_SPAN_RE` shields `[url=...]` markup but NOT bare URIs (`scheme://...`) containing Japanese glossary surfaces.
- **V169-B192 (`GPT`, `SOURCE-OBSERVED`):** `core/glossary_v4/catalog.py:140-211` `export_snapshot_bundle()` enforces 4 MiB per file (9 files = up to 36 MiB+) without checking the 32 MiB aggregate cap enforced by `load_snapshot_bundle()`.
- **V169-B193 (`QWEN`, `PROVEN-IN-SANDBOX`):** `core/xunity_sync.py:217-236` + `core/xuat_index.py:90-101` `escape_xuat_value`/`unescape_xuat_value` not bijective for literal `\n` (`C:\new` -> `C:\\new`) or odd backslashes before real LF; *(verify carefully against XUnity MAP-063 parity contract before touching!)*.
- **V169-B194 (`QWEN`, `PROVEN-IN-SANDBOX`):** `core/search_engine.py:265-485` ReDoS validator false-rejects linear disjoint alternations `(a|b)+c` and fixed `(a|a){2}` while allowing `[ab]+c`, with inaccurate `"nullable alternation"` message; `L739-796` `_norm_search_with_spans` runs per-token NFKC diverging from whole-string `norm_search` on Hangul jamo; `core/text_encoding.py:83-157` BOM-less UTF-16LE mis-decoded as UTF-8 with embedded NULs despite error claiming UTF-16 was tried.

#### Segment 11 — MTL Plugins, MeCab, Security & Win32 (P2)
- **V169-B200 (`BOTH`, `PROVEN-IN-SANDBOX`):** `core/logger.py:89-192` `close()` fails to count entries popped and discarded by `_file_writer_loop` after `_stop_event`, returning `True` despite dropped entries; lock-order inversion `_lock` vs `_writer_lock` (`L122-192`) can stall producers up to ~2 s.
- **V169-B201 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/mecab/formatter.py:157-187,536-557` splits unencodable runs only for CP932, not EUC-JP -> emoji/non-EUC-JP chars raise `UnicodeEncodeError` in `MecabSupervisor.tokenize_line`.
- **V169-B202 (`GPT`, `SOURCE-OBSERVED`):** `core/mtl_engine.py:354-356` + `atlas_supervisor.py:400-418` `MTLConfig.from_dict` lacks `math.isfinite`/range validation on timeouts (`1e309` -> `inf` disables deadline).
- **V169-B203 (`GPT`, `SOURCE-OBSERVED`):** `core/mecab/python_backend.py:85-125` + `runtime.py:602-636` stuck native `fugashi`/`MeCab` call holds RLock, blocking `MecabRuntime.shutdown()` indefinitely before join timeout.
- **V169-B204 (`QWEN`, `PROVEN-IN-SANDBOX`):** `core/ngui_tags.py:128-166,199-228` + `core/mtl_engine.py:377-455`: `TagMasker.mask` leaves orphan `[/rub]`, empty `[rub:]...[/rub]`, and bare `\r` unprotected; `unmask(strict=True)` fails open on foreign/invented `__M_99__` markers (no output check for LLM/Google/DeepL).
- **V169-B205 (`QWEN`, `PROVEN-IN-SANDBOX`):** `core/mtl_plugins/__init__.py:29-52` `scrub_secrets` misses `apikey`, `password`, `secret`, `auth` query params; `core/security.py:33-131` `protect_secret` returns plaintext on non-Windows; `core/mtl_engine.py:497-587` LLM/DeepL lack `dpapi:` unresolved-ciphertext send guard (unlike `custom_http_plugin`).
- **V169-B206 (`BOTH`, `SOURCE-OBSERVED`):** `core/mtl_plugins/atlas_worker.py:143-185` ignores `TranslatePair`'s `size` out-param (`ctypes.string_at(outp.value)` without length — verify vendor DLL ABI first); plus P3s in `setup_wizard.py` (`snapshot._index`), `custom_cli_plugin.py` (`finally` `wait` masking), and `win32_process.py` (`WAIT_FAILED` reported as finished).

#### Segment 12 — Auto Story Worker, QC & Apply (P2)
- **V169-B210 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/story_worker.py:92-136,302-338` `WIRE_ECHO` omits `@v4`, allowing escaped `@@v4` to pass as a translation; `L192-206` `auto_fix()` records stale intermediate `after` value for `latin_middot` and omits ellipsis/punctuation fix events; `L587-591,881-900` `_WINDOW_BOX_OVERFLOW_MAX = 15` splits huge boxes across turns, contradicting box-atomic self-heal.
- **V169-B211 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/story_qc.py:149-150,223-240` `duplicate_multiline_slot` only checks slots within one address (misses multi-record ADV boxes); meanwhile (`QWEN`) `L228` threshold `>=4` JP chars hard-errors valid short pairs (`ありがとう` / `ありがとうね` -> `"Thanks!"`).
- **V169-B212 (`BOTH`, `SOURCE-OBSERVED` / `PROVEN-IN-SANDBOX`):** `core/story_apply.py:249-390`: (a) PA-04 registry write occurs outside crash-recovery transaction (`reconcile_pending_receipt` promotes `pending -> installed` without repairing `misora_artificial_boxes.json`); (b) `_receipt_destination` `require_provenance=False` default lets legacy 3-key receipts bypass caller-supplied `expected_run`/`expected_source_sha`; (c) `install()` overwrites recoverable `pending` receipt with `blocked` on re-run without prior reconcile.
- **V169-B213 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/story_holds.py:149-152` + `core/story_files.py:262-325` CDN recovery `write_bytes_atomic` has no caller-bound expected fingerprint (absent-to-appeared & concurrent-replace race).
- **V169-B214 (`QWEN`, `SOURCE-OBSERVED`):** `core/story_worker.py:1207-1237` box-atomic self-heal discards valid `box_staged` siblings on second retry failure; `L255-258` `check_line` rejects faithful source empty-reading `[rub:]`; `L449-466` episode-wide `_collapse` can isolate valid repeated short English (`"I understand."`); `L765-786` `_load_seen` doesn't catch `TypeError` on corrupt seen JSON.
- **V169-B215 (`QWEN`, `SOURCE-OBSERVED`):** `core/story_packet.py:285-301` `_cached_adv_tables` keys on `(glossary.digest, len(active_entries))` (same-cardinality cast collision); `L33-64` `_auto_resolve_punctuation` leaks `ー` (U+30FC) as "English" and `JP` misses `々〇ヽヾ`; `core/story_qc.py:517-532` `was_split` heuristic masks `stripped_native_linebreaks` near natural continuations; `core/story_apply.py:84-143` shallow rollback in `apply_auto_insert_boxes`; `core/story_files.py:12-21` omits `CONIN$`/`CONOUT$`/`CLOCK$`.

#### Segment 13 — Auto Story Workflow, Dispatch & Web (P2)
- **V169-B220 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/story_parallel.py:69-76,97-147,213-263` pre-set `cancel_event` returns fabricated `[None, None, None]` in thread/process modes instead of raising `KeyboardInterrupt` like serial mode.
- **V169-B221 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/story_dispatch.py:1305-1337` `_collect_dry_run` uses first-source-wins and masks conflicting submissions for the same episode across local/ZIP/Web (unlike real `_import_reply`).
- **V169-B222 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/story_web.py:1147-1156,1221-1242` REST fallback unconditionally prefers worker branch over `main`, disagreeing with Git collector's commit-ancestry preference when `main` supersedes the worker branch.
- **V169-B223 (`QWEN`, `SOURCE-OBSERVED`):** `core/story_reset.py`: `L153-167` corrupted active-run record silently dropped with `print()` outside `ResetPreview.warnings`; `L134-150,174-180` single stray file/dir bricks entire Reset plan; `L96-102` hardcodes `D:\CDN` default protection; `L139-146` hidden files deleted while hidden dirs preserved and empty bundle dirs not reclaimed.

#### Segment 14 — Auto Story Config, Launcher & Dashboard (P2)
- **V169-B230 (`BOTH`, `PROVEN-IN-SANDBOX`):** `core/story_dashboard.py:79-105,407-409` sequential `.replace("@LIVE_CONFIG@", ...)` after `@SNAPSHOT@` corrupts JSON (and leaks loopback token) if any snapshot string contains literal `@LIVE_CONFIG@`. Use single-pass regex substitution.
- **V169-B231 (`GPT`, `PROVEN-IN-SANDBOX`):** `core/story_dashboard.py:417-423,626-627` manually collapsed nested panels reopen on redraw/health-refresh for small runs (`<= 6` batches) because `ui.allExpanded` stays `true`.
- **V169-B232 (`QWEN`, `SOURCE-OBSERVED` / `PROVEN-IN-SANDBOX`):** `core/story_dashboard.py:763-793` `checkHealth` stale-run notice latches after recovery; `core/story_config.py:110-124` `validate_output_subdir` leaves `Auto//Misora` & `C:/abs` to downstream validator; `story.bat` leaves `chcp 65001` changed on exit and is LF-only.

#### Segment 15 — CI, Tests, Release & Repo Hygiene (Remaining P2)
- **V169-B240 (`QWEN`, `PROVEN-IN-SANDBOX` / `SOURCE-OBSERVED`):** `tools/release/__init__.py:14-15` `read_repo_version()` rejects 4-part/RC versions; `tools/release/misora_announce.py:90` no `429` retry, non-idempotent on timeout, catches `AttributeError` broadly; `ci-headless.yml:106,122,139` `td04-temp` not created on Linux & Step B imports `assets.icon` (tkinter) with zero deps installed.

---

## 3. Master OVERENGINEERED / UNPRACTICAL (`OVERENG`) Ledger

### 3.1 High-Payoff Simplifications (Actively Causing Bugs or Drag)
1. **Hard-failing prose byte-budgets in CI** (`ci-headless.yml:92`) — directly caused the `v1.6.9` P0 release deadlock. Convert to soft warning.
2. **Hardcoded tier-routing tables** (`tests/run_tier.py`) — duplicated counts & already misrouting `core/mecab/`, `misora.py`, `core/search_engine.py`.
3. **Dual ~500-LOC ReDoS regex parsers** (`core/search_engine.py:71-583`) — still misses `a*a*Z` while blocking `(a|b)+c`. Replace with simpler conservative rule + execution deadline.
4. **Production code branching on test mocks / bypass flags** (`story_holds.py:95-114` `unittest.mock`, `xunity_sync.py:583` `Path.read_bytes`, `glossary_host_kernel.py:790` `askyesno.__module__`, `search_replace.py:360-399` runtime signature negotiation, `replace_prescan_dialog.py:47` `_test_bypass_dialogs`). Replace with clean dependency injection.
5. **Copy-pasted 450-line theme/selection configurer** (`theme_style_kernel.py:121-573`) & **9-way duplicated `inactiveselectbackground`** — directly caused missed widgets (`V169-B117`). Table-drive widget roles.
6. **O(N) snapshot/lineage cache keys** (`dual_view.py:605-660`, `tier2_kernel.py:176-194`) — cache validation costs more than the work it caches. Use monotonic revision counters.
7. **Four divergent modal-grab lifecycles & three geometry clampers** across dialogs (`options_modal`, `common`, `continuation_warning`, `setup_wizard`, `inject_dialog`, `tier2_restore_dialog`) — directly caused `V169-B142/B144`. Unify on one modal-grab helper + `ui.geometry.sanitize_window_geometry`.
8. **Three hand-rolled worker/supervisor pools** (`atlas_supervisor.py` 888L + `mecab/supervisor.py` 1043L; `_DaemonMTLPool` in `mtl_host_kernel.py:716-858`; duplicated thread/process schedulers in `story_parallel.py:97-271`). Consolidate shared scheduler/supervisor bases.
9. **Monotonic branch taint + global branch veto** (`core/adv_commands.py:301`, `core/adv_edits.py:238-240`) — disables CAT ADV ruler/inspector for most real scripts after the first `CHOICE`/`TAG`/`GOTO`.

### 3.2 Medium-Payoff Structural Refactors (Maintenance Debt)
- **God-functions & facade collisions in Auto Story** (`story_dispatch.send` 297L, `story_workflow._apply_prepared` 278L / `main` 241L / `scan` 239L; 8 colliding facade names; `story_reset.py` importing full web/worker stack at module load; mirrored Git vs REST stacks in `story_web.py` with no shared contract tests).
- **`xuat_cache.py` mixing pure provenance policy + async orchestration + Tk dialogs**, plus 5 overlapping provenance validators and positional 5/6/7/8/10-tuple `req_meta` algebra in `mtl_drawer.py` / `mtl_host_kernel.py`.
- **Repeated full-AST deepcopies & full-tree rescans** (`adv_edits.py` 5× per edit, `glossary_host_kernel.py` 3× deepcopy, `bundle_integrity._guard` 2× full `audit.candidates()` rescan, `tier2_restore_dialog` 3× full evidence chain + per-box lineage, `story_worker.run_worker` quadratic per-step checkpoint re-validation, `tier2_backup.parse_json` char-by-char 64 MiB depth pre-scanner).
- **Duplicate verbatim `on_undo`/`on_redo` (~110L twins)** (`undo_kernel.py`), **tautological `_snapshot_and_remap_doc_metadata`** when passed `expected_doc=new_doc` (`persistence_kernel.py:976`), **duplicate `apply_ngui_wrapper` All Script exit check** (`misora.py:1469-1474`), **duplicate global Tk timer sweeps & reflective teardown** (`lifecycle_prefs_kernel.py:178-186,335-477`), **86-method delegation boilerplate** (`options_modal.py:432-751`), **idle 20 Hz polling** (`mtl_assistant_dialog.py:643`), **FMOD installed-then-excluded** (`tools/release/requirements.txt` vs `build_exe.py`).
- **Custom `DarkMenuBar` listbox engine** (`ui/dark_menubar.py`), **private ttk `.popdown.f.l` reach-in** (`ui/adv_inspector.py:240-288`), **per-char gradient tag churn** (`theme_style_kernel.py:1513-1544`), **duplicated bounded image caches & palette constants** (`assets/{icon,preview_frames}.py`), **duplicated house-style punctuation tables** across `story_worker`/`story_packet`/`story_qc`, **Win32 `Custom CLI` environment stripped to `SystemRoot` only** (`win32_process.py:462-481`).

### 3.3 Justified Defense-in-Depth (Do NOT Strip)
- Tier-2 Ed25519 manifest/sidecar provenance & fail-closed signature validation (`core/tier2_backup.py`).
- Offline HTTP loopback validator, Quick Launch URL validator, and Custom CLI `shell=False` + `killpg` + consent-identity binding (`http_transport.py`, `ai_prompt_presets.py`, `custom_cli_plugin.py`).
- `story_ast` UID-based record ownership & `raw_text_snapshot` fail-closed ambiguity rejection.
- `story_reset` postorder `(dev, ino)` enumeration, `st_nlink != 1` guard, and protected-root overlap matrix.
- `story_web` managed bare-Git push retry with fresh fetch/rebase-parenting.
- `story_dashboard` loopback token auth (`compare_digest`, `Host` allowlist, `Sec-Fetch-Site`), XSS JSON escaping, and 160-batch pagination.

---

## 4. Master OPINI / KRITIK / SARAN (`OPINION`) Synthesis

1. **Unify `fail-closed` & widget-taxonomy contracts (Single Source of Truth):**
   - One widget taxonomy registry (`editable_workspace` / `auxiliary_input` / `readonly_viewer`) shared by `_on_misora_shortcut`, `_guard_root_shortcut`, `_get_active_text_widget`, and `speaker_autocomplete` kills Seg 01 bugs as a class.
   - One flush/error contract across dialogue, speaker, raw edit, undo, and save preflights kills half of Seg 04's P2s.
   - One `dpapi:` / unresolved-secret / foreign-marker fail-closed rule across all MTL engines & platforms kills Seg 11's asymmetry.
   - One WCAG contrast resolver with `#000000`/`#ffffff` floor + single light/dark classification surface kills Seg 02's contrast leaks.
2. **Separate hard integrity gates from statistical heuristics in Auto Story QC:**
   - Keep Gate 1 binary/layout/path_id/markup/mask-ownership checks strictly hard-fail.
   - Demote single-signal heuristics (`choice_length_mismatch` on short `"Yes"/"No"`, intra-box duplicate on 4–5 char JP, episode-wide `_collapse` on terse phrases) to warnings or multi-signal checks so the zero-false-positive promise holds.
3. **Clarify workflow semantics visibly in UI:**
   - Separate "Injected to Destination" from "Source File Saved" so users know the original CDN/source bundle is still untouched (`Seg 04`).
   - Label immediate-save vs Apply-required controls clearly inside `Options & Settings` (`Seg 05`).
   - Require pristine CDN baseline (or explicit lossy preview) before `revert_autowrap` flattens ordinary multi-line slots (`Seg 08`).
   - Distinguish live dashboard "Check Batch Health" from CLI "Check Installed Integrity" (`Seg 14`), and clarify `backup-to-gdrive.yml` is a destructive `rclone sync` mirror rather than an append-only backup (`Seg 15`).
4. **Close Remaining Verification Debt (Post-Fix Hardware Gate on Windows 11):**
   - **Track 0 Live Windows Tk remainder:** modal grab blocking, selection/scroll/tag-stacking/`<B1-Motion>`, All Script/Dual View/`RubyCanvasView`, `DarkMenuBar` hops/outside-click, focus/edit/Undo commit, Preview Split/Legacy, and `txt_box0_summary` Cut/Paste.
   - **Track 0 Real `UnityPy` remainder:** Movie Subtitle assertion using `.rows`, non-dummy LipSync (`lipsyncothers_lipsync_{love,shiori,gacha}_*.unity3d`), and `bundle_integrity.check_integrity` + `revert_autowrap` (including a multi-segment `youagain` fixture!) with separated `%TEMP%` Audit directories.
   - **Targeted code-read debt left by Qwen quota limits:** `core/story_workflow.py` / `story_dispatch.py` / `story_web.py` (covered by GPT Seg 13), `ui/dialogs/options_tabs/paths_tab.py`, `ui/dialogs/mtl_settings_dialog.py`, `ui/dialogs/xuat_cleanup_dialog.py`, and `core/subtitle_{codec,scripts,session}.py` (covered by GPT Seg 05/06/08).

---

## 5. Recommended Execution Roadmap (Next Steps)

1. **`v1.6.10` (Wave 0 — Fast Unblock + Live Game Fix):** Fix `V169-B001..B007` (`AGENTS.md` CI unblock, Live `youagain` multi-segment spacing in `revert_autowrap` + `story_apply`/`story_qc`, `run_tier.py` release/MeCab/`misora.py` routing, `PROJECT_STATE.md`, `.gitignore`, `backup-to-gdrive.yml` `COMMIT_SHA`).
2. **`v1.6.11` (Wave 1 — Core Data Integrity & Security):** Fix `V169-B010..B021` (SHA-256 save replace + atomic `.bak`, bulk Undo divergence + transactional delta replay, `_update_views` recovery + subtitle disk-restore, `Reset All` remote allow-list, LLM URL credential guard, ReDoS `a*a*Z`, `batch_sync` rollback, `delete_artificial_box` rollback, ADV opcode dialect normalization, `choice_length_mismatch`).
3. **`v1.6.12` (Wave 2 — Desktop GUI, Preview, MTL & Dashboard):** Fix `V169-B030..B037` + top P2s (unified widget taxonomy + `ai_prompt_panel` + viewer `Ctrl+Shift+V` + locked box preview guard, `BatchTranslateDialog` grab wedge, preview `[color=...]`/`[/]`, `DebugConsole` detach, Dual View `O(1)` cache, side-drawer pin, dashboard CSP inline styles + `@LIVE_CONFIG@` single-pass template, unified WCAG floor, modal-grab helper) + run full deferred **Track 0 Live Windows Tk & Real `UnityPy`** sign-off.
