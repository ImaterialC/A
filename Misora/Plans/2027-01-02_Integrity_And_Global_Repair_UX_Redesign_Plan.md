# Misora Installation Integrity & Global Repair — Complete UX & Architecture Redesign (Rev 3 · Sharpened Blueprint)

- **Date:** 2027-01-02
- **Author:** Lead Web AI (sharpened UX & architecture specification for Smart Agent verification, critique, and implementation planning)
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 82586e47ed175747daddc8e3086d695ff18ffece`)
- **Status:** `PLANNING / READY FOR SMART AGENT CRITIQUE` — grants no coding, commit, or merge authority.
- **Supersedes:** `Misora/Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md` (Indonesian Rev 3 draft that introduced leaked Indonesian strings, two-brain status contradictions, and a 1-by-1 review maze).

---

## 1. Evidence-Backed Diagnosis (10 Concrete Defects at `main @ 82586e47`)

Verified directly against `8d9bd2d3`, `82586e47`, and the owner's live `3,019`-file / `2,971`-episode scan (`TruthVersion 10072000`):

1. **Indonesian Language Leakage:** `core/repair_session.py`, `core/repair_plan.py`, and `ui/dialogs/bundle_audit_common.py` hardcode Indonesian UI/CLI/HTML strings (`Integritas instalasi`, `Siap dikirim bersama`, `Buang Global & gunakan CDN`, `Bukti teknis`, `Pilih semua`, `Lanjutkan…`, `Nanti`, etc.), and `AGENTS.md` lacks an explicit English-only repository rule.
2. **Two-Brain Classifier & Double-Scan Waste:** `bundle_integrity.check_integrity()` parses all 3,019 bundles and emits one status vocabulary (`OK`, `GLOBAL_OK`, `REGIONAL_DIFFERENCE`, `HEALTH_ISSUE`, `REVIEW=239`, etc.), then `repair_session.Session.refresh()` re-parses and re-evaluates every file via `repair_plan.assess()` into a contradicting vocabulary (`Healthy: 688`, `Review: 2320`, `Translate: 6`, `Empty: 4`, `Replace: 1`) printed immediately underneath.
3. **False-Alarm Flood (`Review: 2,320` / `Compare & Resolve: 1,963`) on Healthy Global Files:** `repair_plan.assess()` unconditionally invokes `regional_merge.preview_merge()` on every file in the Global catalog—even untouched 100%-English official Global files (`REGIONAL_DIFFERENCE` / `GLOBAL_OK`) with zero untranslated JP and zero missing content. Normal Global-vs-JP structural differences trigger `preview.blocked`, dumping **1,963 healthy files** into both `Compare & Resolve · Export (1963)` and `Compare & Resolve · Pratinjau (1963)` (even when 0 JSON files exist on disk).
4. **False Lockout of `Auto/Misora` JP-Layout Translations (`core/global_reference.py:protect()`):** `protect()` returns `True` whenever `item.global_sha` exists and `sha != cdn_sha`. Because every translated JP bundle under `Auto/Misora/` has `sha != cdn_sha`, all `48` `JP layout / Global overlap` translations are falsely marked `protected=True` and locked out of `[BATCH] Revert Auto-Wrap` and `Container Repair`.
5. **`HEALTH_ISSUE` Misclassification of Untouched Official Global (`core/bundle_integrity.py:inspect()`):** `_adv_health_metrics()` promotes `status = "OK"` to `"HEALTH_ISSUE"` *before* the `sha == item.global_sha` -> `GLOBAL_OK` / `REGIONAL_DIFFERENCE` check runs, explaining the `147 HEALTH_ISSUE` vs `86` batch-revertable gap.
6. **Stacked Two-Layer Menu & Bounce-Rescan Loop:** `story_launcher.py` nests `repair_session.Session.cli()` (8 items) inside its own 5-item menu. Exiting the inner menu triggers an unnecessary outer-loop rescan and prints the entire summary + prior action message a second time. Passive diagnostics (`Audio diagnostics (2608)`, `Compare regional differences (2341)`) dominate top-level choices.
7. **3-Hop Bureaucracy for One Simple Intent:** Replacing 1 JP-only Global file (`movie/movie_210200501`) and dispatching it to Auto Story requires 3 separate menu entries (`Discard Global` -> `Prepare Auto Story` -> `Dispatch`) and 8+ prompts instead of one guided flow.
8. **Flat 1-by-1 Trap for `DUPLICATE_CONFLICT` (`96` paths = ~48 episode pairs):** Duplicate paths are dumped into a flat 504-item 50-per-page browser instead of grouped by `(family, sid)` pairs with pattern-based batch resolution.
9. **Unreadable HTML Report (`integrity_report.html`):** Displays a raw Python dict string (`{'Healthy': 688, ...}`) in the header, sorts alphabetically so `Healthy` cards flood the top of the page, renders bloated 10-row tables + raw `<pre>` JSON blobs per file in the user report, and leaks Indonesian copy.
10. **Desktop Modal Regression & Repo Hygiene Drift:** `_global_repair()` in `ui/dialogs/bundle_audit_common.py` calls raw `dialog.grab_set()` instead of Wave 5's centralized `ui/modal_grab.py:acquire_modal()`, `story_dispatch.py` still carries a latent `F821` (`note`) lint diagnostic, and `docs/architecture/MISORA_SYMBOL_INDEX.md` is stale at `82586e47`.

---

## 2. Canonical Provenance & Classification Model (Single Source of Truth)

Replace the competing classifiers with **one deterministic provenance + triage pipeline** shared identically across CLI Option 7, Desktop `BundleIntegrityDialog`, and the HTML reports.

### Step 1 — 4-Way File Provenance (Fixes `protect()` & `HEALTH_ISSUE`)

| Provenance | Exact Rule | Protection & Repair Eligibility |
|---|---|---|
| **`OFFICIAL_GLOBAL`** | `item.global_sha` matches `view.sha` (untouched official Global binary) | Protected from JP container overwrite & auto-wrap revert; **never** tagged `HEALTH_ISSUE`; only actionable if JP-only, Verified No-Text, `MISSING_CONTENT`, or proven untranslated JP |
| **`GLOBAL_DERIVATIVE`** | Inside `Legacy_Global/` (with `sha != global_sha`), OR `item.global_sha` exists and `view.layout != jp.layout` (Global-layout local edit) | Protected from blind JP container overwrite; inspected for real untranslated JP, missing content, or hazards |
| **`JP_TRANSLATION`** | Outside `Legacy_Global/`, `sha != item.global_sha`, and `view.layout == jp.layout` (e.g., `Auto/Misora/` JP-based translations, including the `48` overlap episodes) | **NOT Global-protected.** Fully eligible for `Revert Auto-Wrap`, `Auto-Rename`, and `Container Repair` |
| **`UNCATALOGUED`** | No `item.global_sha` (JP-only era episodes) | Standard JP integrity, auto-wrap revert, auto-rename, and container repair rules |

*(Duplicates, corrupt/unreadable containers, and catalog-error items always retain conservative protection until resolved.)*

### Step 2 — Single Canonical 4-Tier Triage Taxonomy

Every scanned physical file belongs to **EXACTLY ONE primary bucket** (reconciling `Sum(All Buckets) == Total Scanned Files`), with optional passive metadata badges (`audio_unverified`, `regional_difference`) kept strictly orthogonal:

| Tier | Primary Bucket | Inclusion Condition | Default UX Action |
|---|---|---|---|
| **Tier 1 · Safe Auto-Fix** | `AUTO_WRAP` | Eligible ADV (`JP_TRANSLATION` / `UNCATALOGUED`, non-duplicate, non-corrupt) with wrap, PA-04 split, illegal break, or glued multi-seg (`youagain`) | **1-click Batch** `Revert Auto-Wrap & Spacing` (`.bak` per file) |
| **Tier 1 · Safe Auto-Fix** | `MISNAMED` | Non-duplicate, non-protected bundle with non-canonical filename | **1-click Batch** `Auto-Rename` |
| **Tier 1 · Safe Auto-Fix** | `CONTAINER_REPAIR` | `JP_TRANSLATION` / `UNCATALOGUED` with container/non-target drift (`can_repair`) | **1-click Batch** `Container Repair vs CDN` (`.bak` per file) |
| **Tier 1 · Safe Auto-Fix** | `VERIFIED_NO_TEXT` | Proven zero displayable text across G, L, AND verified JP CDN | **1-click Batch** `Remove & Remember` (`.bak` + `verified_no_text` proof) |
| **Tier 2 · Translation Queue** | `JP_ONLY_GLOBAL` | Official Global has zero useful English while JP CDN has translatable JP | **1-flow Batch** `Detach Global & Queue for Auto Story` (with option `Detach Only`) |
| **Tier 2 · Translation Queue** | `UNTRANSLATED_JP` | Valid installed file (incl. Global/JP-layout) with verified untranslated JP segments safe to patch | **1-flow Batch** `Queue / Dispatch to Auto Story` (1 combined Agent/ZIP/Hybrid/Web job) |
| **Tier 3 · Grouped Decisions** | `DUPLICATE_PAIR` | `DUPLICATE_CONFLICT` grouped by `(family, sid)` into **pairs/groups**, sub-classified into: `Byte-Identical`, `Auto/Misora vs Legacy_Global`, or `Ambiguous` | **Grouped Resolution** (batch for identical or explicit `Auto/Misora` vs `Legacy_Global` policy; pair-by-pair for ambiguous; always `.bak` + Undo) |
| **Tier 3 · Grouped Decisions** | `NEEDS_REVIEW` | **ONLY real unresolved defects**, sub-grouped by concrete cause: `Missing CDN`, `Corrupt / Parse Error`, `Content Hazard`, `Missing Content (Blank)`, `Genuine Mapping Conflict` (ONLY when untranslated JP / missing text actually exists!) | **Grouped Inspector** (`Sync Missing CDN` batch where applicable; per-file Inspect / Restore / Compare / Expert JSON Mapping only for real conflicts) |
| **Tier 4 · Healthy & Info** | `HEALTHY` | `OK`, `GLOBAL_OK`, and `REGIONAL_DIFFERENCE` (100%-English official Global with 0 untranslated JP, 0 missing content, 0 hazards; structural Global-vs-JP differences recorded as passive `Regional Info`, **NEVER** `Review`!) | **Hidden from Action Menu** (1-line green summary; viewable via filter in Desktop & HTML) |

### Guardrail Against `Compare & Resolve` Spam
- `regional_merge.preview_merge()` is **NOT** run on `HEALTHY` official Global files during routine scans (also dramatically speeding up 3,000-file scans!).
- `Manual Mapping (Export JSON)` is available **only** inside `Needs Review -> Genuine Mapping Conflicts` (files that genuinely have untranslated JP or missing content blocked by layout conflict), **never** as a bulk 1,963-item menu item.
- `Preview / Apply Manual Mapping` is shown **only** when a matching review JSON actually exists under `repair_reviews/`.

---

## 3. Unified UX Specification Across All 3 Surfaces

### A. CLI Option 7 (`story.bat` — Single Flat Hub, Zero Double-Bouncing)

1. **One Compact Screen (100% English):**
   ```text
   ==================================================================
     INSTALLATION INTEGRITY · TruthVersion 10072000
   ==================================================================
     Scanned:    3,019 files (2,971 episodes)
     Healthy:    2,7xx OK (2,3xx Official Global · 4xx JP-layout)
     Actionable: 1xx Auto-Wrap · 48 Duplicate Pairs · 4 Verified No-Text
                 1 JP-Only Global · 6 Untranslated JP · XX Needs Review
     Info:       Audio banks absent locally (2,608 — voice check skipped, not an error)
     Report:     ...\IntegrityReports\<session>\integrity_report.html
   ------------------------------------------------------------------
     Safe Auto-Fix (Batch · Automatic .bak Backups)
      1  Revert Auto-Wrap & Spacing (N ADV)       — Unwrap soft breaks, merge PA-04 & fix glued spaces
      2  Remove Verified No-Text (4)              — Backup, remove empty files & remember proof

     Translation Queue (Combined Auto Story Job)
      3  Replace JP-Only Global (1)               — Backup/detach JP-only Global & optionally queue now
      4  Queue / Dispatch Untranslated JP (7)     — Combine verified JP segments into 1 Auto Story job

     Grouped Decisions
      5  Resolve Duplicate Episodes (48 pairs)    — Grouped by pattern (Identical / Misora vs Global / Ambiguous)
      6  Inspect Remaining Issues (XX in K types) — Corrupt, Missing CDN, Hazards, Missing Content, Conflicts

     Jobs & Reports
      7  Active Repair Jobs (M active / undoable) — Dispatch, Collect & Apply, Recover Interrupted, Undo
      R  Open HTML Report / Technical Log
      S  Full Rescan
      0  Back to Main Menu
   ==================================================================
   ```
   *(Empty buckets with count `0` are omitted automatically; if all actionable buckets are `0`, show `"All installed bundles are healthy. No repairs needed."`.)*

2. **Frictionless Interaction Rules:**
   - **No nested 2-layer menu:** `installed_tools()` runs ONE flat hub loop; completing any action refreshes only affected records (or rescans once cleanly) and returns directly to the same hub without duplicate banners.
   - **Batch-first selection:** Inside any batch action, show count + up to 10 sample IDs + impact, then prompt `[A] All (default)  |  [S] Select specific IDs  |  [0] Cancel` (pressing Enter picks `A`, followed by explicit `[y/N]` safety confirmation before mutating disk).
   - **Single-flow compound actions:**
     - `Replace JP-Only Global`: after detach succeeds, immediately ask `"Queue N detached episode(s) for Auto Story now? [Y/n]"` (default `Y`).
     - `Queue / Dispatch Untranslated JP`: shows unified total (`episodes · boxes · rows · segments -> 1 job`) and offers `[1] Dispatch Now (agent/zip/hybrid/web)  |  [2] Queue for Later  |  [0] Cancel` in one screen.
   - **Passive Audio Info:** Never turns into a 2,608-item top-level action menu; accessible only via `[R]` HTML report / technical log or single-file inspection.

### B. Desktop `BundleIntegrityDialog` (`ui/dialogs/bundle_audit_common.py`, `bundle_integrity_dialog.py`)
- **100% English**, sharing the exact same canonical triage model from `core/`.
- **Default filter:** `Actionable` (never burying defects under 2,300+ healthy rows). Filter presets: `Actionable`, `Auto-Wrap`, `Duplicates`, `Translation Queue`, `Needs Review`, `Healthy`, `Regional Info`, `All`.
- **Single-line English summary bar:** `Healthy: N · Actionable: M (Auto-Wrap / Duplicates / Queue / Review) · Audio info: K`.
- **Clean Toolbar & Modals:**
  - Replace the Indonesian `_global_repair()` modal with an English `Repair & Translation Queue` dialog using **`ui/modal_grab.py:acquire_modal()`** and `safe_grab_release()` (fixing the Wave 5 regression).
  - Add a grouped `Resolve Duplicates…` modal showing pairs side-by-side with safe batch options + `.bak` backup.
  - Place direct `Open HTML Report` and `Open Technical Log` buttons on the main dialog bar.
- **Keep Option 8 (`TranslationInspectorDialog`) aligned:** Same fixed `global_reference.protect()` provenance rule + 100% English strings.

### C. HTML Reports (`integrity_report.html` & `integrity_log.html`)
- **100% English**, zero raw Python dicts (`{'Healthy': ...}`), zero Indonesian.
- **`integrity_report.html` (Human Decision Report):**
  - **KPI Summary Bar** with clickable bucket pills (`Actionable` active by default; `Healthy` and `Regional Info` collapsed/filtered out until clicked).
  - **Actionable-First Grouped Layout:** Sections ordered by priority (`Needs Review` -> `Auto-Wrap` -> `Duplicates` -> `JP-Only Global` -> `Untranslated JP` -> `Verified No-Text`), then collapsed `Healthy` / `Regional Info`.
  - **Clean Compact Cards:** Summary line (`[Bucket Badge] family/sid · Verdict · Relative Path`), compact 3-column comparison (`Global | Installed | JP CDN` showing boxes/rows/VO/language only), plain-English explanation & recommended next step, and **`Technical Log →`** anchor link. **No raw `<pre>` JSON dumps in the user report.**
  - **CSP-Safe Offline HTML:** Strict HTML escaping on all paths/texts/errors, zero inline `style="..."` or inline `on*=` attributes, single clean `<style>` + `<script>` binding filters and hash-jump.
- **`integrity_log.html` (Full Technical & Audit Log):**
  - Session metadata (`TruthVersion`, manifest, timestamp, revision), chronological action timeline with anchor links back to `integrity_report.html`, full SHA-256 digests (`G`/`L`/`J`), audio diagnostics, and structured JSON technical evidence per episode.

---

## 4. Safety, Durability & Repository Governance Invariants

1. **Zero Regression in Transactional Safety (`core/repair_state.py`, `core/repair_story.py`, `core/bundle_integrity.py`):**
   - Preserve `story_config.lock`, verified `.bak` backups outside `RedirectedResources`, preimage/postimage SHA-256 checks, `recover_install` for interrupted `Installing`, `_reconcile_web` for Web publication recovery, `verified_no_text` proof persistence/invalidation, and `Undo`.
   - Extend duplicate resolution with the **same** transactional backup + receipt + Undo safety (never silently delete any copy).
2. **English-Only Governance Lock (`AGENTS.md`):**
   - Add one concise rule to `AGENTS.md` (keeping `AGENTS.md <= 8,192 B` and `PROJECT_STATE.md <= 15,360 B`): all code, UI/CLI labels, HTML reports, error messages, commit messages, and documentation must be written in English (game Japanese source data & JP test fixtures excepted).
3. **Architecture & Hygiene Invariants:**
   - Rule 22 (`core/**` zero `tkinter`), zero module-scope `import misora` in `ui/**`, standalone `core/story_worker.py` (zero `core.*`), `ui/modal_grab.py:acquire_modal()` for all new/updated modals, `0 .pyc` files (`PYTHONDONTWRITEBYTECODE=1`).
   - Fix latent `story_dispatch.py` `F821` (`note`) if confirmed live.
   - Add lean headless regressions covering: 4-way provenance (`Auto/Misora` JP-layout NOT locked, official Global NOT `HEALTH_ISSUE` / NOT `Review`), zero false `Compare & Resolve`, duplicate pair grouping & safe batch `.bak`/Undo, 1-flow JP-only Global detach+queue, English-only & CSP-safe HTML report output, and single-pass triage consistency.
   - Refresh `docs/architecture/MISORA_SYMBOL_INDEX.md` (`tools/generate_symbol_index.py --check`) in a separate N-4 commit at delivery.

---

## 5. Open Design Points for Smart Agent Critique (`Plan` Mode)

1. **Exact `HEALTH_ISSUE` Breakdown on Live Data:** Confirm on `core/bundle_integrity.py` whether all `61` locked `HEALTH_ISSUE` files are explained by the two verified bugs (`inspect()` ordering + `protect()` locking `48` `Auto/Misora` JP-layout overlaps), or if any genuine `GLOBAL_DERIVATIVE` bundles were also auto-wrapped and need a safe revert path.
2. **Incremental Refresh vs Full Rescan:** Confirm the cleanest way to avoid the double-rescan / duplicate-banner bounce in `story_launcher.py` + `repair_session.py` while guaranteeing fresh SHA/state verification before any mutation.
3. **Exact Duplicate-Pair Schema & Undo Storage:** Propose the minimal clean receipt format for grouped duplicate resolution (reusing `repair_state.py` or a compact sibling helper) so Undo restores any archived duplicate safely with SHA verification.
4. **Module Boundaries & Simplification:** Check if `core/repair_plan.py` + `core/repair_session.py` can be simplified cleanly (reducing code bloat while keeping `core/repair_state.py` and `core/repair_story.py` intact and tested).
5. **Version & Delivery Scope:** Confirm target version bump (`v1.6.11` vs `v1.7.0` per `DEC-31`) and final verification scope (focused suites + full Tier 2 + real Chrome HTML inspection + disposable copy live CLI/Desktop smoke).
