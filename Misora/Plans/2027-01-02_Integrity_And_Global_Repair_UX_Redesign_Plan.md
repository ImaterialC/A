# Misora Integrity & Global Repair — Complete UX & Architecture Redesign (Initial Draft · Rev 1)

- **Date:** 2027-01-02
- **Author:** Lead Web AI (initial design for Smart Agent verification, critique, and sharpening)
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 82586e47ed175747daddc8e3086d695ff18ffece`)
- **Status:** `DRAFT / PLANNING ONLY` — grants no coding, commit, or merge authority.
- **Supersedes:** `Misora/Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md` (which was written in Indonesian and produced the leaked UI strings and over-complex workflow).

---

## 1. Problem Statement (Observed on Live 3,019-Bundle Installation)

Live execution of Option 7 (`Check Installed Integrity`) against the owner's real installation (`3,019` files / `2,971` episodes at `TruthVersion 10072000`) exposed six structural design failures in `8d9bd2d3` + `82586e47`:

1. **Indonesian language leakage across code, CLI, desktop GUI, and HTML reports:**
   - `core/repair_session.py`, `core/repair_plan.py`, and `ui/dialogs/bundle_audit_common.py` emit Indonesian text (`Integritas instalasi`, `Siap dikirim bersama`, `Buang Global & gunakan CDN`, `Bukti teknis`, `Pilih semua`, `Lanjutkan…`, `Nanti`, etc.) mixed with English labels.
   - `AGENTS.md` lacks an explicit English-only repository rule covering code, UI, CLI, HTML reports, commits, and documentation.
2. **False-alarm explosion (`Review: 2,320` and `Compare & Resolve: 1,963`) on healthy Global bundles:**
   - `bundle_integrity.py` already classifies `2,341` files as `REGIONAL_DIFFERENCE` (verified official Global files that naturally differ from JP structure and require no repair).
   - However, `core/repair_plan.py:assess()` runs `regional_merge.preview_merge()` on every Global catalog file regardless of whether it actually has untranslated Japanese text, empty/missing lines, or corruption.
   - Because official Global and JP scripts naturally differ in `PRINT` segmentation, unvoiced lines, animation commands, or repeated cues, `preview_merge()` blocks them -> `assess()` turns ~2,000+ healthy English files into `Review` and advertises `Compare & Resolve · Export (1963)` + `Compare & Resolve · Pratinjau (1963)` — implying the user must manually inspect/edit ~2,000 JSON files one by one.
3. **Stacked two-layer menu maze & fragmented multi-step workflows:**
   - Option 7 stacks the legacy `story_launcher.py` menu (5 items) above `repair_session.py:Session.cli()` (8 items), exposing non-actionable noise as top-level choices:
     - `Compare & Resolve · Pratinjau (1963)` is shown even when zero review JSONs have been exported.
     - `Audio diagnostics (2608)` dominates the menu when local `.acb`/`.awb` banks are simply not downloaded under `D:\CDN` (not a bundle integrity defect).
     - `Compare regional differences (2341)` competes with real repairs.
   - One logical user intent (e.g., replacing an empty/JP-only Global file and queueing it for translation) is split across multiple nested menu re-entries (`Discard Global` -> back -> `Prepare Auto Story` -> `Dispatch`), and pressing Enter bounces the user back out to the outer menu with a full summary reprint.
4. **Word-wrap defect split (`147 HEALTH_ISSUE` vs only `86` eligible for batch Revert Auto-Wrap):**
   - **Hypothesis to verify against live code (`core/bundle_integrity.py`):** `61` of the `147` `HEALTH_ISSUE` files are excluded from `[BATCH] Revert Auto-Wrap` because `protected=True`. Inspect whether untouched official Global bundles (`sha == item.global_sha`) are being misclassified as `HEALTH_ISSUE` before the `GLOBAL_OK`/`REGIONAL_DIFFERENCE` branch runs, vs. genuine locally auto-wrapped derivatives that lack safe revert support.
5. **Ungrouped duplicate conflicts (`DUPLICATE_CONFLICT = 96`):**
   - `96` duplicate paths (~48 episode pairs, e.g., same ID under `Legacy_Global/` and `Auto/Misora/`) are dumped into a flat 505-item 1-by-1 browser instead of grouped by `(family, sid)` with clear origin/status comparison and safe bulk resolution where unambiguous.
6. **Heavy, noisy HTML report (`integrity_report.html`):**
   - Dumps raw `<pre>` JSON blobs for all `3,019` files with healthy/informational entries mixed at the top and Indonesian copy.
   - Additionally, `main @ 82586e47` has an out-of-sync `docs/architecture/MISORA_SYMBOL_INDEX.md` (missing the 4 new `core/repair_*.py` modules).

---

## 2. Core Redesign Principles

1. **100% English Everywhere (Hard Rule):**
   - Every user-facing string in Python (`core/`, `ui/`, `tools/`), CLI menus, desktop dialogs, HTML reports, error messages, commit messages, and documentation must be idiomatic English.
   - Codify this explicitly in `AGENTS.md` (staying within the `8,192 B` budget).
2. **Action-First Classification (Silence Healthy Global Noise):**
   - Separate **Healthy / Informational** files from **Actionable Problems** at the classification root (`core/bundle_integrity.py` & `core/repair_plan.py`).
   - A verified official Global file (`sha == item.global_sha`) that contains readable English translation and has **zero** untranslated Japanese dialogue/subtitles, **zero** missing/empty regressions, and **zero** container/hazard defects is **`Healthy` (Informational)** — NEVER `Review`, NEVER `Compare & Resolve`, and NEVER a phantom un-revertable `HEALTH_ISSUE`.
   - Reserve `Review` / `Manual Mapping` strictly for files with a **concrete, proven defect or untranslated content** that cannot be fixed automatically.
   - Keep `AUDIO_UNVERIFIED` as a single passive diagnostic counter/link (not a primary action menu and never a blocker for healthy files).
3. **One Flat, Minimal, Batch-First Action Menu (CLI & Desktop Parity):**
   - Collapse the stacked 2-level menu under Option 7 into **one unified action hub** showing **only non-empty actionable buckets** + one clean `Reports & Diagnostics` entry.
   - Never show `Import / Preview JSON` unless at least one exported review file actually exists in `repair_reviews/` (or merge Export + Import into a single contextual `Manual Mapping (N)` sub-flow only when genuine conflicts exist).
   - Provide **one-step batch execution** for every safe deterministic category (e.g., `Revert Auto-Wrap`, `Auto-Rename`, `Container Repair`, `Remove Verified No-Text`, `Replace JP-Only Global & Queue for Auto Story` as a single opt-in flow with an option to queue immediately instead of 3 separate round-trips).
   - Group `DUPLICATE_CONFLICT` by `(family, sid)` so the user sees pairs side-by-side (`Legacy_Global` vs `Auto\Misora` vs custom) instead of 96 flat rows, and design a safe, explicit resolution policy (preserving backups and receipts).
4. **Preserve All Existing Safety & Durability Guarantees:**
   - Keep all proven transactional safety from `core/repair_state.py`, `core/repair_story.py`, and `core/bundle_integrity.py`: verified `.bak` before any mutation, SHA-256 preimage/postimage guards, `story_config.lock`, recoverable `Installing` phase (`recover_install`), Web publication reconciliation (`_reconcile_web`), `Undo`, and `verified_no_text` proof persistence.
   - Never silently overwrite user edits or delete files without explicit confirmation and verified backups.
   - Preserve Rule 22 (zero `tkinter` in `core/**`), zero module-scope `import misora` in `ui/**`, standalone `core/story_worker.py`, and existing `tests.run_tier` / architecture guard contracts.
5. **Clean, Actionable HTML Report (Offline, English, Fast):**
   - Default view shows a concise **KPI Summary** (`Actionable` vs `Healthy / Informational`) and displays **Actionable items first** (grouped by action bucket), with `Healthy / Regional Info` collapsed or behind a filter toggle instead of flooding the screen with 2,341 healthy cards.
   - Replace raw JSON dumps in the main user report with concise human-readable evidence (keep full technical JSON in `integrity_log.html`).
   - Keep strict HTML escaping and clean offline styling.

---

## 3. Proposed Target UX (Draft — Open for Smart Agent Critique)

### Unified Option 7 Summary & Menu (Illustrative Target)
After scanning `3,019` installed files, the terminal/GUI shows a single concise dashboard:

```text
Installation Integrity Summary (TruthVersion 10072000)
  Actionable:  86 Auto-Wrap · 48 Duplicate Pairs (96 files) · 4 Verified No-Text · 1 JP-Only Global · 6 Untranslated JP · X Needs Review
  Healthy:     2,xxx OK / Global (Informational) · Audio unverified: 2,608 (local audio banks absent — info only)
  Report:      ...\IntegrityReports\<session>\integrity_report.html

Actions (only non-empty buckets shown):
  1  [BATCH] Revert Auto-Wrap (86 ADV bundles)             — Unwrap soft breaks, merge verified PA-04, fix missing spaces
  2  [BATCH] Resolve Verified No-Text (4)                  — Backup, remove confirmed empty bundles & remember proof
  3  [BATCH] Replace JP-Only Global & Queue Auto Story (1) — Backup/detach JP-only Global & add to Auto Story queue
  4  [BATCH] Queue Untranslated JP to Auto Story (6)       — Queue verified JP segments into one combined Agent job
  5  [GROUPED] Resolve Duplicate Conflicts (48 pairs)      — Inspect side-by-side & keep one verified copy (with backup)
  6  [PENDING] Dispatch / Collect Auto Story Repair Jobs   — Send queued repair job, collect/apply, recover, or undo
  7  [REVIEW] Inspect Remaining Issues (X)                 — Only files with real unresolved defects/conflicts
  R  Open HTML Report / Technical Log
  0  Back
```

*(Note: exact bucket counts—especially the `61` protected `HEALTH_ISSUE` files, `19` `MISSING_CONTENT`, `4` `CONTENT_WARNING`, and `239` `REVIEW`—must be empirically classified by inspecting the real rules in `core/bundle_integrity.py` and `core/repair_plan.py`.)*

---

## 4. Open Questions & Verification Targets for Smart Agent (`Plan` Mode)

Before finalizing the implementation plan, Smart Agent should inspect the live codebase at `82586e47` (and optionally read-only diagnostics against the real logic) to resolve:

1. **The `147` vs `86` `HEALTH_ISSUE` Split:** Why are `61` `HEALTH_ISSUE` files excluded from `can_revert_wrap`? Are they untouched Global bundles misclassified before `GLOBAL_OK`/`REGIONAL_DIFFERENCE`, or locally modified/wrapped Global derivatives that legitimately need a safe revert path?
2. **Exact Classification Boundary for `Healthy` vs `Review`:** Under what exact conditions should a `protected` / Global file bypass `preview_merge()` and be classified as `Healthy (Informational)` vs genuinely needing `Review`? (e.g., zero untranslated JP slots + zero `MISSING_CONTENT` + zero container/hazard errors + exact `global_sha` or clean local edit).
3. **`DUPLICATE_CONFLICT` (`96` paths) Grouping & Safe Resolution:** How are duplicate pairs structured across `RedirectedResources` (`Legacy_Global/` vs `Auto/Misora/` vs other folders), and what safe grouped/batch actions can resolve obvious cases (e.g., identical hash, or healthy `Auto/Misora` vs older `Legacy_Global`) while keeping ambiguous pairs in explicit review?
4. **Menu & Module Simplification (`story_launcher.py`, `repair_session.py`, `bundle_audit_common.py`):** What is the cleanest shared state/view model between CLI Option 7 and the desktop `BundleIntegrityDialog` so both stay thin, consistent, 100% English, and free of duplicated menu/action logic?
5. **HTML Report Redesign (`core/repair_session.py`):** How to structure `integrity_report.html` + `integrity_log.html` so it stays fast and readable on 3,000+ files (actionable-first default filter, clean human summary vs technical log, safe escaping, zero Indonesian).
6. **Cleanup & Repo Hygiene:** Confirm `AGENTS.md` English-only rule wording (within `8,192 B`), any latent lint defect (e.g., `story_dispatch.py` `F821` noted in QA), test coverage updates, and final N-4 symbol index refresh.
