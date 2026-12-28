# Misora Editor — Lead Project AI Context Handover (`v1.6.0` Merged -> Full Marathon Execution)

- **Date:** 2026-12-28 (Asia/Jakarta)
- **Active Role:** Lead Project AI (active orchestrator; `@web-ai`, `@task-delegator`, `@agent-delegator`, `@context-handover`)
- **Language Policy:** Communicate with Owner (`ImaterialC`) in Indonesian; write concise technical prompts and Agent instructions in English.
- **Execution Mandate (EXPLICIT OWNER AUTHORIZATION — 2026-12-28):**
  - Owner explicitly ordered: **"segera jalankan semuanya secara maraton tanpa test seperti tadi baru melakukan test"** — immediately run ALL remaining work (`v1.6.1+` UI/UX Overhaul + remaining open wishlist/backlog items) in a **code-first Smart Agent marathon** (like `v1.6.0` Batches A–D + Waves E1–E4: fast in-memory UTF-8-SIG compile + AST zero-runtime-`import misora` + fresh-process Rule 22 + `0 .pyc` per batch; **NO full unittest matrix between batches**), followed by **ONE consolidated Checkpoint verification, N-4 regen, Live Windows Tk, Hosted CI (Ubuntu + Windows + publish), PR, and merge at the end**.
  - Start the next session by immediately producing the concise Marathon Batch Plan in `ImaterialC/A` and dispatching **Batch 1** to Smart Agent right away (no repetitive planning stalls unless a concrete external input is genuinely missing).

---

## 1. Critical Standing Rules & Non-Negotiable Guardrails

1. **NEVER Delete User Datamine / Research Assets:**
   - Do **NOT** delete, move, or refuse user research/datamine files or invoke copyright excuses. Owner is strongly frustrated by an earlier incident where datamine research assets were deleted. Treat all local/user-provided assets and references (`AtlasAdv [48D3C5B6AD].jpg`, etc.) as protected research material.
2. **NO Aggressive/Paranoid UI Locks:**
   - Never add loud lock status strips or `ADV unlocked` buttons. Default to calm, unobtrusive controls (like `Actor`) where **double-click** opens inline edit + narrow dropdown.
3. **Repository & Architecture Invariants:**
   - Single `tk.Tk()` root (`MisoraApp`); dialogs use `Toplevel(parent=...)`.
   - Preserve exact 9-mixin MRO (`ChromeMixin`, `PanelsMixin`, `BottomDockMixin`, `SideDrawerMixin`, `SpeakerAutocompleteMixin`, `AllScriptViewMixin`, `ShellIntegrationMixin`, `MtlDrawerMixin`, `SearchReplaceMixin`, `tk.Tk`) and existing `MOD-01..13` callable-count locks (`ui/mixins/*`).
   - Zero runtime module-scope `import misora` inside `ui/**`; use `ui/legacy_seam.py` for mockable host symbols.
   - Standalone pure-stdlib `core/story_worker.py` (0 `core.*` imports) and Rule 22 (`core` imports neither `tkinter` nor `UnityPy`).
   - Python 3.12 with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning` (`0` new `.pyc` files).
   - Versioning (`DEC-31`): compact 3-segment `+1` per code merge (`1.6.0` -> `1.6.1` ...); docs-only and N-4 commits do not bump `__version__`.
   - Never touch `D:\Misora-Editor` destructively; use an isolated release worktree (e.g., `D:\Misora-Editor-v161`) or pull `origin/main` cleanly first after confirming clean tree.

---

## 2. Exact Pinned Repository State

- **Target Repo:** `https://github.com/ImaterialC/Misora-Editor`
  - **`main` HEAD:** `56a836181a42d3d1b2bb2f7ecb017508a12494a0` (`Merge PR #81: v1.6.0 audit remediation and monolith decomposition`, `__version__ = "1.6.0"`)
  - **PR #81 Tested Head:** `3bd9a0fde53907d7763b6c42da9f3f03c0f6fa09` (Hosted CI 3/3 GREEN: `ubuntu-latest`, `windows-latest`, `publish / publish`)
  - **`ai-slices` Mirror:** `61cbb0da93f1d8e747f9e978829ab60b86941538` (`misora.py` = 6 slices / 3,140 lines)
  - **Open GitHub Issues:** `#40` (`PA-05b2` / `PA-05c`), `#25` (end-to-end game localization CAT workstation)
  - **Local Windows Checkout (`D:\Misora-Editor`):** Untouched at `d9715499` prior to PR #81 merge — needs `git pull --ff-only origin main` (or branch new worktree off `origin/main` `56a83618`).
- **Coordination Repo:** `https://github.com/ImaterialC/A` (`branch: main`)
  - **Final `v1.6.0` Verification Report:** `Misora/Reports/2026-12-28_V160_Audit_Remediation_And_Decomposition_Verification_Report.md` (`73ad28c731f21051079167907fe0badb85e22e8f`)
  - **`v1.6.0` Closeout Summary:** `Misora/Reviews/v159_audit/99_V160_CLOSEOUT_SUMMARY.md` (`43ee7045a229a518058ce15957dc3e16d4145429`)
  - **Stale Roadmap Ledger (sync during marathon):** `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (still stops at `v1.5.9 ACTIVE`; update to `v1.6.0 COMPLETE` + new marathon batches).

---

## 3. Completed Milestones (Do NOT Re-Run)

- **`v1.5.0` Tracks 1–5 (`WISH-01..WISH-11`):** ALL 11 original wishlist items shipped and merged on `main` (5-tier ruler, Safe Inject `T-06`/`T-20`/`T-21`, Setup Wizard, Opened Files keyboard nav, `.unity3d` cross-import, Smart Auto Word Wrap, PA-04 graduation `T-09`, All Script range selection `T-10`, DWM dark title bar + flat `ttk.Scrollbar`, right-aligned window title version).
- **`v1.5.3`–`v1.5.5` CAT ADV Track (Steps 1–3):** Calibrated `s23-normal` ruler, opt-in `36 TEXT_SIZE` & `85 CHANGE_WINDOW` editing, local 1-box `This box only` overrides.
- **`v1.5.6`–`v1.5.9` Auto Story Phases 1–4:** Kyouka `v1.0.148` sync, standalone pure-stdlib `core/story_worker.py`, 4-mode dispatch, full-queue HTML dashboard, token budgets, zero-merge Web worker branches, direct `.txt` replies.
- **`v1.6.0` Audit Remediation & 4-Wave Monolith Decomposition (`main@56a83618`, PR #81):**
  - 20-report Dual-AI Audit Remediation (Batches A–D) + `Audit_2026-12-27/` deleted.
  - Monolith splits (Waves E1–E4): `misora.py` (`18,630 -> 3,140 L`, 13 kernels in `ui/kernels/`), `core/story_workflow.py` (`3,181 -> 944 L` + `story_{config,web,dispatch,launcher}.py`), `core/win32_process.py`, `ui/dialogs/options_modal.py` (`3,641 -> 797 L` + `options_tabs/`), `mtl.py` (`42 L` facade + 3 modules), `xuat.py` (`34 L` facade + 3 modules).
  - Verified: 46 registered CI suites / 620 tests (`614 PASS / 6 SKIP / 0 FAIL / 0 ERROR`), Hosted CI 3/3 GREEN, isolated Live Tk (`test_pa02b_live_tk` 7/7, `test_v15_track5_live_tk` 8/8), N-4 `CHECK PASS`, `0 .pyc`.

---

## 4. Marathon Scope To Execute Next (Code-First Batches -> Single Final Test Gate)

### Track 1 (Highest Priority — `v1.6.1` UI/UX Overhaul, Direct User Feedback)
1. **Remove cluttered ADV UI:** Remove the separate ADV status strip (`Size Default (~23) | Window Default (~Normal)`), remove the loud blue `ADV unlocked` button, and remove the full-width detail panel (`Segment 1 · UID ...` + `Close`). Move all technical details (segment/UID/script/inherited/source setter) into hover **tooltips** and move advanced ADV settings/scope (`This box only` / `Shared`) into **Options & Settings**.
2. **Inline Compact Metadata beside `Actor`:** On the `Actor:` metadata row (beside `Actor` and `vo_adv_...`), add:
   - `Size` `[ 23 ▼ ]` — MS Word-style combobox/narrow dropdown (pick preset or type integer `4..100`), matching the narrow dropdown style of `Actor`.
   - `Type:` `[ Normal ▼ ]` — narrow dropdown (`Normal`, `Emphasis`, `Feeling`) with hover tooltip explaining this is the dialogue message-box frame type.
3. **Calm Double-Click Editing (No Aggressive Lock):** By default, `Size` and `Type` sit calmly without aggressively offering edits or showing lock banners; **double-click** activates editing and opens the narrow dropdown (identical UX philosophy to `Actor`).
4. **Preview Mode Adapts to Box Type (`Normal` / `Emphasis` / `Feeling`):**
   - Update `assets/preview_frames.py` (and Preview rendering) so active Preview automatically renders the frame matching the box's effective `Type` (`1 = Normal` rounded white/light-gray box with thin gold border & corner ornaments, `2 = Emphasis` spiky/jagged white bar with lightning tail, `3 = Feeling` wavy/scalloped cloud-like bar with callout tail), modeled accurately on user-supplied `AtlasAdv [48D3C5B6AD].jpg` (and optionally supporting user-provided local texture overlay if clean/non-breaking — never delete user assets!).
5. **Tier Ruler Tooltips:** Add clear hover tooltips to `ui/dialogue_ruler.py` explaining digit thresholds (`57d / 60 / 67 / 72 / 96 / 115 / 144`), line limits (`3L–6L`), and yellow/red overflow meaning.
6. **`Ctrl + Scroll Wheel` Box Navigation (Including Box 0):** Bind `Ctrl + MouseWheel` in editor areas to navigate `Prev / Next` box smoothly, including entering/leaving **Box 0**.
7. **Dark Mode Polish:** Replace the bright white Win32 native menubar (`File / Edit / View / Tools / Help`) with a custom dark-themed menubar in Dark Mode, and tone down garish/over-saturated active button/tab accents in Dark Mode so the overall dark palette looks cohesive and calm.

### Track 2 (Remaining Open Wishlist & Backlog Items — Organize into Sequential Marathon Batches)
- **Batch M1 — `MECAB-02` & `Q-18` (MeCab + Preview Ruby):**
  - Separate `Wakati` toggle so it works independently alongside Ruby/Inline readings.
  - Add optional full Japanese-text Romaji Ruby scope (Kanji + Hiragana + Katakana), preserving Kanji-only Furigana as an option.
  - `Q-18`: Render game-style above-kanji Ruby in Dialogue Preview.
- **Batch M2 — `PA-06` (`T-17`, `T-18`, `T-19`) & Ergonomics (`T-05`, `T-06b`, `T-07`, `T-08`, `T-22`):**
  - 4-scope symmetric Find & Replace bar, pre-scan confirmation warning before wide Replace All (`T-17`), explicit Current File scope (`T-18`), and Select All including Box 0 by default (`T-19`).
  - Selective 350 ms tooltip coverage (`T-07`), narrow-screen ribbon polish (`T-08`), path auto-detect validation (`T-05`), close-window Save Project UX (`T-06b`), and Project vs Game Folder terminology (`T-22`).
- **Batch M3 — `PA-05c` (`T-11` / `T-13`) & `PA-05b2` (Issue #40):**
  - Implement `docs/specs/TIER2_BACKUP_CONTRACT.md`: read-only Original Data panel (`T-11`), Tier-2 `BackUp Translation` sidecar (`misora.pristine`) + human-readable XUAT backup/revert (`T-13`) via `BoxSnapshotReplaceDelta`.
  - Optional Custom Offline CLI runner (`PA-05b2`) reusing `core/win32_process.py` (`shell=False`, Win32 Job Object lifecycle containment, explicit S1 consent).
- **Batch M4 — `PERF-01` / `T-12` (Async/Parallel Scan Optimization):**
  - Non-blocking/multicore or incremental-cache speedup for text scanning, XUAT indexing, and bundle search while strictly preserving the Tk main-thread boundary and immutable snapshots.
- **Final Consolidated Gate (Chores Agent — ONE Pass After All Coding Batches Complete):**
  - Reconcile/add focused tests, sync docs (`CHANGELOG.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, `TECHNICAL_SPEC.md`, `MILESTONES.md`, `FEATURES.md`, `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md`), regenerate N-4 (`MISORA_SYMBOL_INDEX.md`), run full **46+ headless CI suites** + isolated Live Windows Tk suites (1 process per suite to avoid Win32 Tk focus interference!) + Hosted CI (Ubuntu + Windows + publish) -> Merge to `main`.

---

## 5. Verified vs. `UNVERIFIED` / Still External

- **Verified:** `v1.6.0` is merged and green on `main@56a836181a42d3d1b2bb2f7ecb017508a12494a0`.
- **UNVERIFIED / Manual-Only (cannot be replaced by headless CI):**
  - Exact sprite UV crop coordinates for `AtlasAdv [48D3C5B6AD].jpg` (only the combined JPG was uploaded in chat; code-drawn replicas of the Normal/Emphasis/Feeling silhouettes or user-supplied local crop/overlay path can be used cleanly).
  - Native Windows **125% OS DPI (`GetDpiForWindow == 120`)** visual sign-offs (`MANUAL_QA.md`), live game-client `SUB-02` playback, `T-08b` M-1/M-2 operator sign-off, `T-16` live repro, and deferred `T-14` automated ZIP/EXE release pipeline.
