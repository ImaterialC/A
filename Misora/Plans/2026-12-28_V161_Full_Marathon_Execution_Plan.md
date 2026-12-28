# Misora Editor — `v1.6.1` Full Marathon Execution Plan (Batches 1–5 + Single Final Gate)

- **Date:** 2026-12-28 (Asia/Jakarta)
- **Status:** AUTHORIZED FOR CODE-FIRST MARATHON EXECUTION (Explicit Owner Mandate, 2026-12-28)
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main@34f6521945f2398203b51a0d2f1e9a69b9cc3597` (post-PR #81 `56a836181a42d3d1b2bb2f7ecb017508a12494a0`, `__version__ = "1.6.0"`, `ai-slices@3843fb90`)
- **Worktree & Branch:** Isolated worktree `D:\Misora-Editor-v161` on branch `release/v161-marathon` created from `origin/main` (`34f6521945f2398203b51a0d2f1e9a69b9cc3597`)
- **Versioning (`DEC-31`):** Single 3-segment bump `1.6.0` -> `1.6.1` in Batch 1 (one consolidated release PR to `main`)

---

## 1. Execution Model & Non-Negotiable Guardrails

1. **Code-First Marathon, Single Final Verification Gate:**
   - Execute **Batches 1–5** sequentially with **Smart Agent** (`Tidak perlu Plan`, `New Tab`) on `D:\Misora-Editor-v161` (`release/v161-marathon`).
   - Each batch creates **ONE local checkpoint commit** (no push between batches) and runs **ONLY** fast checks:
     - BOM-safe UTF-8-SIG in-memory compile (`py -3.12 -B -W error::SyntaxWarning` with `PYTHONDONTWRITEBYTECODE=1`)
     - AST check: zero runtime module-scope `import misora` inside `ui/**`
     - Fresh-process Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`, and `core/story_worker.py` has 0 `core.*` imports)
     - `0` new `.pyc` files
   - **NO full unittest matrix between coding batches.** All comprehensive tests, Live Windows Tk runs, N-4 regen, doc/ledger sync, push, Hosted CI, PR, and merge execute in **ONE Consolidated Final Gate** (Chores Agent) after Batch 5.
2. **Absolute File Safety:**
   - **NEVER** delete, move, or reject user datamine, research, or local asset files (including `Audit_2026-12-27/` or any local reference assets such as `AtlasAdv [48D3C5B6AD].jpg`).
   - Never touch `D:\Misora-Editor` destructively; all marathon commits happen in `D:\Misora-Editor-v161`.
3. **Architecture & Contract Invariants:**
   - Single `tk.Tk()` root (`MisoraApp`); dialogs use `Toplevel(parent=...)`.
   - Preserve exact 9-mixin MRO (`ChromeMixin`, `PanelsMixin`, `BottomDockMixin`, `SideDrawerMixin`, `SpeakerAutocompleteMixin`, `AllScriptViewMixin`, `ShellIntegrationMixin`, `MtlDrawerMixin`, `SearchReplaceMixin`, `tk.Tk`) and existing `MOD-01..13` callable-count / `tk.*Var` AST locks inside `ui/mixins/*` (host new helpers/widgets in dedicated `ui/` or `ui/kernels/` modules where needed).
   - Zero runtime module-scope `import misora` inside `ui/**`; route mockable host symbols through `ui/legacy_seam.py`.
   - Preserve `DIALOGUE_MAX_DIGITS = 54`, Rule 22, `DEC-25` / `DEC-26` render-only & non-sandbox disclosures, and `BUGFIX-W1B` / `BUGFIX-W2A` safety contracts.

---

## 2. Sequential Marathon Batches

### Batch 1 — `v1.6.1` Desktop UI/UX Overhaul (Direct Owner Feedback — Highest Priority)
- **Version:** Bump `__init__.__version__` (`1.6.0` -> `1.6.1`).
- **Scope:**
  1. **Remove Cluttered ADV Chrome:** Remove the separate ADV status strip (`Size Default (~23) | Window Default (~Normal)`), remove the loud blue `ADV unlocked` button, and remove the full-width detail panel (`Segment 1 · UID ...` + `Close`) from the editor workspace. Move all technical provenance/metadata (Segment, UID, Script/Inherited/Default, source setter, reach/branch uncertainty) into hover tooltips, and move advanced ADV scope/edit settings (`This box only` / `Shared` default & opt-in preferences) into `Options & Settings`.
  2. **Compact Inline Metadata Beside `Actor`:** On the `Actor:` metadata row beside `Actor` and `vo_adv_...`, add:
     - `Size` `[ 23 ▼ ]` — MS Word-style narrow combobox/dropdown (pick preset or type integer `4..100`), matching `Actor`'s narrow dropdown footprint.
     - `Type:` `[ Normal ▼ ]` — narrow dropdown (`Normal`, `Emphasis`, `Feeling`) with hover tooltip explaining this is the dialogue message-box frame type.
  3. **Calm Double-Click Editing (No Aggressive Lock):** By default, `Size` and `Type` rest calmly without accidental single-click/scroll edits or loud lock banners; **double-click** activates inline edit + opens the narrow dropdown (matching `Actor` UX). Preserve atomic undo (`DocumentRecordsDelta`) and command-only save XUAT guards.
  4. **Adaptive Preview Frames (`Normal` / `Emphasis` / `Feeling`):** Update `assets/preview_frames.py` and Dialogue Preview rendering so active Preview automatically renders the frame matching the box's effective `Type` (`1 = Normal` rounded white/light-gray box with thin gold border & corner ornaments, `2 = Emphasis` spiky/jagged white bar with lightning tail, `3 = Feeling` wavy/scalloped cloud-like bar with callout tail), modeled on `AtlasAdv [48D3C5B6AD].jpg` (optional non-breaking local texture overlay support allowed; never delete assets).
  5. **Tier Ruler Hover Tooltips:** Add clear dynamic hover tooltips to `ui/dialogue_ruler.py` explaining digit thresholds (`57d / 60 / 67 / 72 / 96 / 115 / 144`), line limits (`3L–6L`), and amber/red overflow states.
  6. **`Ctrl + Scroll Wheel` Box Navigation (Including Box 0):** Bind `Ctrl + MouseWheel` across editor areas to step `Prev / Next` box smoothly, including entering and leaving **Box 0**.
  7. **Dark Mode Polish:** Replace the bright white Win32 native menubar in Dark Mode with a cohesive custom dark-themed menubar (preserving keyboard mnemonics/accelerators and Light Mode parity) and tone down over-saturated/garish active button and tab accents in Dark Mode.
- **Primary Modules:** `__init__.py`, `ui/adv_inspector.py`, `ui/mixins/panels.py` (respect AST locks), `ui/mixins/chrome.py` (respect AST locks), `ui/dialogue_ruler.py`, `assets/preview_frames.py`, `ui/kernels/adv_host_kernel.py`, `ui/kernels/theme_style_kernel.py`, `ui/dialogs/options_tabs/appearance_tab.py`, `misora.py`.
- **Checkpoint Commit:** `feat(v1.6.1): batch 1 — compact inline ADV metadata, adaptive preview frames, ruler tooltips, Ctrl+wheel nav & dark menubar`

### Batch 2 — `MECAB-02` & `Q-18` (Independent Wakati, Full-JP Romaji Ruby & Preview Ruby)
- **Scope:**
  1. **Independent `Wakati` Toggle (`MECAB-02`):** Decouple `Wakati` word spacing from `reading_target` (`none` / `hiragana` / `katakana` / `romaji`) so Wakati works standalone or combined with above-text Ruby or Inline readings, without inserting real spaces into underlying document text or clipboard clean-copy.
  2. **Optional Full-Japanese Romaji Ruby Scope (`MECAB-02`):** Add Ruby scope (`Kanji Only` vs `All Japanese Text` covering Kanji + Hiragana + Katakana) while keeping Kanji-only Furigana as an option and preserving `DEC-26` render-only invariants, protected NGUI/placeholder spans, surface parity, and backward-compatible config loading.
  3. **Game-Style Dialogue Preview Ruby (`Q-18`):** Render above-kanji/above-text Ruby cleanly in Dialogue Preview when MeCab Ruby / NGUI ruby tags are present, preserving wrap="none" bleed semantics and `cstyle_*` tag sweeps.
- **Primary Modules:** `core/mecab/config.py`, `core/mecab/formatter.py`, `core/mecab/runtime.py`, `ui/ruby_layout.py`, `ui/ruby_view.py`, `ui/dual_view.py`, `ui/mixins/bottom_dock.py`, `ui/dialogs/options_tabs/mecab_glossary_tab.py`, `ui/kernels/*`, `misora.py`.
- **Checkpoint Commit:** `feat(v1.6.1): batch 2 — MECAB-02 independent Wakati/full-JP Romaji Ruby and Q-18 Dialogue Preview Ruby`

### Batch 3 — `PA-06` (`T-17`, `T-18`, `T-19`) & Desktop Ergonomics (`T-05`, `T-06b`, `T-07`, `T-08`, `T-22`)
- **Scope:**
  1. **Symmetric 4-Scope Find & Replace (`PA-06`, `T-18`):** Align Find and Replace scopes across `Current File` (default), `Opened Files`, `Selected Folder`, and `Whole Game`, keeping Find strictly read-only.
  2. **4-Stage Pre-Scan Broad Replace All Warning (`T-17`):** Fast candidate enumeration -> confirmation/scope-narrowing warning dialog for broad scopes -> cancellable background content scan/preview on immutable snapshots (`test_bugfix_w2a`) -> explicit confirmation before disk writes, with fail-closed stale-disk conflict skip + provenance summary (`DEC-18`, `DEC-21`).
  3. **Select All Box 0 Default Inclusion (`T-19`):** Include Box 0 in Select All selection/navigation by default while strictly preserving `BUGFIX-W1B` Box 0 Replace protection (ordinary Replace Next/All must not mutate Box 0 metadata).
  4. **Ergonomics & Terminology (`T-05`, `T-06b`, `T-07`, `T-08`, `T-22`):** Selective 350 ms tooltip coverage with `ToolTip.on_destroy()` safety (`DEC-03`), narrow-screen ribbon/Prev-Next stability (`T-08`), cross-framework path auto-detect validation (`T-05`), closing last file/window Save Project prompt UX (`T-06b`), and standardized `Project` vs `Game / Game Folder` wording (`T-22`).
- **Primary Modules:** `ui/mixins/search_replace.py`, `ui/kernels/replace_kernel.py`, `ui/kernels/persistence_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py`, `ui/pa01_layout.py`, `ui/dialogs/options_tabs/paths_tab.py`, `core/search_engine.py`, `core/workspace.py`, `misora.py`.
- **Checkpoint Commit:** `feat(v1.6.1): batch 3 — PA-06 4-scope Find & Replace, T-17/T-18/T-19 and T-05/T-06b/T-07/T-08/T-22 ergonomics`

### Batch 4 — `PA-05c` (`T-11` / `T-13`) & `PA-05b2` (Open Issue #40)
- **Scope:**
  1. **Tier-2 Backup & Original Data (`PA-05c`, `T-11`, `T-13`):** Implement `docs/specs/TIER2_BACKUP_CONTRACT.md`: read-only Original Data panel (`T-11`), Tier-2 `BackUp Translation` sidecar (`misora.pristine` manifest verification + fail-closed identity matching, excluding synthetic PA-04 continuation boxes), and human-readable XUAT backup/revert (`T-13`) executing restore via undoable `BoxSnapshotReplaceDelta` through `_apply_delta`.
  2. **Optional Custom Offline CLI Runner (`PA-05b2`):** Add supervised custom offline CLI adapter in `core/mtl_plugins/` reusing `core/win32_process.py` (`shell=False`, Win32 Job Object lifecycle containment, explicit S1 live trust/consent on canonical executable identity, non-sandbox disclosure, zero bundled binaries) wired into `Options -> MTL & XUAT Settings`.
- **Primary Modules:** `core/tier2_backup.py` (new, pure-stdlib / Rule 22), `core/mtl_plugins/custom_cli_plugin.py` (new), `core/mtl_plugins/__init__.py`, `core/win32_process.py`, `core/xuat_index.py`, `ui/xuat_cache.py`, `ui/dual_view.py`, `ui/dialogs/options_tabs/mtl_xuat_tab.py`, `ui/kernels/mtl_host_kernel.py`, `misora.py`.
- **Checkpoint Commit:** `feat(v1.6.1): batch 4 — PA-05c Tier-2 backup/Original Data (T-11/T-13) and PA-05b2 custom offline CLI plugin`

### Batch 5 — `PERF-01` / `T-12` (Async/Parallel Scan & Incremental Cache Optimization)
- **Scope:**
  1. Incremental mtime/size-keyed cache and bounded concurrent I/O/CPU scanning for XUAT discovery/indexing (`core/xuat_index.py`) and multi-file text/bundle search (`core/search_engine.py`).
  2. Strictly preserve Tk main-thread boundary (worker threads return immutable payloads only), `test_bugfix_w2a` immutable snapshot & cancellation safety, fail-closed `ScanHealth` / error provenance reporting, and Rule 22.
- **Primary Modules:** `core/xuat_index.py`, `core/search_engine.py`, `ui/kernels/xuat_host_kernel.py`, `ui/mixins/search_replace.py`.
- **Checkpoint Commit:** `perf(v1.6.1): batch 5 — PERF-01 / T-12 incremental cache and bounded parallel XUAT & search scanning`

---

## 3. Consolidated Final Gate (Chores Agent — ONE Pass After Batch 5)

1. Reconcile existing test expectations affected by intentional `v1.6.1` UX upgrades and add lean, real-behavior-focused tests covering Batches 1–5 (no bloated brittle synthetic test churn).
2. Sync documentation & ledgers: `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/architecture/ARCHITECTURE.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/project/MILESTONES.md`, `docs/project/FEATURES.md`, and `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md`.
3. Regenerate N-4 symbol index (`docs/architecture/MISORA_SYMBOL_INDEX.md`) and verify `CHECK PASS`.
4. Run full verification once:
   - All registered headless CI suites (`tests/`)
   - Isolated Live Windows Tk suites (**1 process per suite** to avoid Win32 Tk focus interference)
   - `0` new `.pyc` files, Rule 22, AST zero-`import misora` in `ui/**`
5. Push `release/v161-marathon`, open PR to `main`, confirm Hosted CI (`ubuntu-latest`, `windows-latest`, `publish`) 3/3 GREEN, and merge.

---

## 4. Explicitly `UNVERIFIED` / Manual-Only Items (Retained Honestly)

- Exact pixel UV crop coordinates from `AtlasAdv [48D3C5B6AD].jpg` (code-drawn faithful vector/canvas replicas used unless local crop coordinates/assets are supplied).
- Native Windows **125% OS DPI (`GetDpiForWindow == 120`)** visual QA (`docs/project/MANUAL_QA.md`).
- Live *Princess Connect! Re:Dive* client playback (`PA-04`, `SUB-02`), `T-08b` M-1/M-2 operator sign-off, `T-16` live repro, and deferred `T-14` automated ZIP/EXE release pipeline.
