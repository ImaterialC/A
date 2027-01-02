# Misora Installation Integrity & Global Repair — Complete UX & Architecture Redesign (Rev 2)

- **Date:** 2027-01-02
- **Author:** Lead Web AI (sharpened UX & architecture blueprint for Smart Agent review, critique, and finalization)
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 82586e47ed175747daddc8e3086d695ff18ffece`)
- **Status:** `PLANNING / READY FOR SMART AGENT CRITIQUE` — grants no coding, commit, or merge authority.
- **Supersedes:** `Misora/Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md` (Indonesian Rev 3 draft that caused UI language leakage and workflow over-complexity).

---

## 1. Root-Cause Audit (Verified Against Live Code `8d9bd2d3` + `82586e47` & Real 3,019-File Scan)

Live execution of Option 7 on the owner's `3,019`-file / `2,971`-episode installation (`TruthVersion 10072000`) plus source inspection revealed **six concrete architectural causes** behind the broken UX:

1. **Indonesian Language Leakage:**
   - `core/repair_session.py`, `core/repair_plan.py`, and `ui/dialogs/bundle_audit_common.py` hardcode Indonesian UI/CLI/HTML text (`Integritas instalasi`, `Buang Global & gunakan CDN`, `Bukti teknis`, `Pilih semua`, `Lanjutkan…`, `Nanti`, etc.) mixed with English strings.
   - `AGENTS.md` has no explicit English-only repository rule.
2. **False-Alarm `Review (2,320)` & `Compare & Resolve (1,963)` on Healthy Official Global Files:**
   - In `core/repair_plan.py:assess()`, every file with `item.global_sha` is unconditionally pushed through `regional_merge.preview_merge()`, **even when it is an untouched 100%-English official Global file (`REGIONAL_DIFFERENCE` / `GLOBAL_OK`) with zero untranslated JP and zero missing content**.
   - Normal Global-vs-JP structural differences (different `PRINT` segmentation, unvoiced lines, repeated cues, disabled rows) trigger `preview.blocked` -> `d.action = "Review"` while `d.review` is already populated -> `repair_session.py:groups()` dumps **1,963 healthy files** into BOTH `Compare & Resolve · Export (1963)` and `Compare & Resolve · Pratinjau (1963)` (even when 0 JSON files were ever exported!).
3. **`147 HEALTH_ISSUE` vs `86` Batch Revert Split + Misora `Auto/Misora` False Lockout:**
   - **Bug A (Evaluation order in `core/bundle_integrity.py:inspect()`):** `_adv_health_metrics()` promotes `status = "OK"` to `"HEALTH_ISSUE"` *before* the `sha == item.global_sha` -> `GLOBAL_OK` / `REGIONAL_DIFFERENCE` branch runs. Untouched official Global bundles whose English lines wrap differently from JP get misclassified as `HEALTH_ISSUE`, then blocked from `can_revert_wrap` by `protected=True`.
   - **Bug B (Over-broad `core/global_reference.py:protect()`):** `protect()` returns `True` whenever `item.global_sha` exists and `not proven_jp` (`sha == cdn_sha`). Because **every translated JP bundle in `Auto/Misora/`** has `sha != cdn_sha`, any Misora-translated JP episode whose ID also existed in Global (`48` `JP layout / Global overlap` files in the live scan!) is wrongly flagged `protected=True` and locked out of `Revert Auto-Wrap` and `Container Repair` even when its layout matches JP CDN!
4. **Split-Brain Status System & Stacked Two-Layer Menu:**
   - Option 7 runs two competing classifiers (`bundle_integrity` statuses vs `repair_plan` actions), printing contradictory counts back-to-back (`REVIEW=239` vs `Review=2320` vs `Problems=505` vs `AUDIO_UNVERIFIED=2608`), then nests `repair_session.Session.cli()` (8 options) inside `story_launcher.py`'s menu (5 options).
   - Non-problems (`Compare regional differences (2341)`, `Audio diagnostics (2608)`, `Compare & Resolve · Pratinjau (1963)`) dominate top-level choices.
5. **Multi-Hop Chore Friction & Flat 1-by-1 Trap:**
   - Replacing 1 JP-only Global file and queueing it for translation takes 3 separate menu hops and 6 confirmations (`Discard Global` -> `Prepare Auto Story` -> `Dispatch`).
   - `96` `DUPLICATE_CONFLICT` paths (~48 episode pairs, e.g., `Legacy_Global/` vs `Auto/Misora/`) and `504` `Problems requiring review` are dumped into a flat 50-per-page 1-by-1 list with zero grouping by episode pair or defect category.
6. **Unreadable HTML Report & Stale Symbol Index:**
   - `integrity_report.html` sorts alphabetically (`Empty`, `Healthy`, `Replace`, `Review`, `Translate`), flooding the top of the page with `Healthy` cards and raw `<pre>` JSON dumps in mixed Indonesian/English.
   - `docs/architecture/MISORA_SYMBOL_INDEX.md` on `main @ 82586e47` is stale (missing `core/repair_*.py`).

---

## 2. Target UX Architecture — Single Triage Model (CLI, Desktop GUI & HTML Parity)

### Principle: "Silence What Works · Group What Needs Action · One-Step Batch by Default"

Replace the dual-classifier split-brain with **one canonical 4-tier triage model** computed once per scan and consumed identically by:
- `story.bat` Option 7 (`core/story_launcher.py`)
- Desktop `BundleIntegrityDialog` (`ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/bundle_audit_common.py`)
- Offline HTML reports (`integrity_report.html` + `integrity_log.html`)

Every scanned physical file maps to **EXACTLY ONE primary bucket**, so the total always reconciles 100% cleanly (`Actionable + Healthy == Total Scanned Files`):

```text
ALL SCANNED INSTALLED FILES (e.g. 3,019 files / 2,971 episodes)
│
├── [TIER 1 · SAFE AUTO-FIX] (1-Click Batch, Verified .bak, Zero 1-by-1)
│   ├── 1. Revert Auto-Wrap / Spacing     — ADV wrap, verified PA-04 splits, illegal breaks, glued multi-seg (`youagain`)
│   ├── 2. Auto-Rename Misnamed           — Verified bare bundles -> canonical filename
│   ├── 3. Container Repair (vs CDN)      — Structurally aligned JP-layout bundles with container drift
│   └── 4. Remove Verified No-Text        — Proven zero displayable text on G, L, AND JP CDN (backup + remove + remember proof)
│
├── [TIER 2 · TRANSLATION QUEUE] (Batch -> 1 Combined Auto Story Job)
│   ├── 5. Replace JP-Only Global         — Zero English in Global, JP CDN has text -> 1-step: [Detach + Queue Now] or [Detach Only]
│   ├── 6. Queue Untranslated JP          — Valid installed files with verified remaining JP lines/boxes -> 1-step Queue (+ optional immediate Dispatch)
│   └── 7. Active Repair Jobs             — Shown ONLY when repair jobs exist: [Dispatch Pending] · [Collect & Apply] · [Recover Interrupted] · [Undo]
│
├── [TIER 3 · NEEDS DECISION] (Grouped by Pattern/Defect — Never a 1,963-Item Noise Wall)
│   ├── 8. Duplicate Episodes (Grouped)   — Grouped by `(family, sid)` pairs (e.g. 48 pairs, NOT 96 flat paths), sub-grouped by pattern
│   │                                       (e.g. `Auto/Misora vs Legacy_Global`, `Byte-Identical`, `Other`), with safe batch resolution + `.bak`
│   └── 9. Needs Manual Review (Grouped)  — ONLY real defects that cannot be auto-fixed, sub-grouped by cause:
│                                           • Missing CDN Originals (1-click `Sync Missing CDN`)
│                                           • Corrupt / Unreadable Container (`CORRUPT`, `PARSE_ERROR`)
│                                           • Content / Markup Hazards (`CONTENT_WARNING`)
│                                           • Missing / Blank Text Regressions (`MISSING_CONTENT`)
│                                           • Genuine Mapping Conflicts (ONLY when untranslated JP / missing content exists;
│                                             `Export JSON` lives here, and `Preview / Apply JSON` appears ONLY if exported JSON exists!)
│
└── [TIER 4 · HEALTHY & PASSIVE INFO] (Collapsed by Default — Zero Action Noise)
    ├── Healthy / OK                      — `OK` + `GLOBAL_OK` + `REGIONAL_DIFFERENCE` (100% English official Global with no defects)
    └── Passive Diagnostics (Footnote)    — `Audio unverified: N (local voice banks not downloaded — info only, never blocks)`
```

---

## 3. Clean Interaction Flows (CLI Option 7, Desktop GUI, & HTML Reports)

### A. CLI Option 7 — One Flat Hub (No Nested Two-Layer Menu)
Immediately after scan finishes, display **one compact summary + one flat menu** (showing ONLY non-empty actionable buckets, plus `R` for HTML reports and `0` to go back):

```text
==================================================================
  INSTALLATION INTEGRITY · TruthVersion 10072000
==================================================================
  Scanned:    3,019 files (2,971 episodes)
  Healthy:    2,7xx OK (2,3xx official Global · 4xx JP-layout)
  Actionable: 1xx Auto-Wrap · 48 Duplicate Pairs · 4 No-Text · 1 JP-Only Global · 6 Untranslated JP · XX Review
  Info:       Audio banks absent locally for 2,608 files (voice check skipped; not an error)
  Report:     ...\IntegrityReports\<session>\integrity_report.html
------------------------------------------------------------------
  Auto-Fix (Safe Batch — Automatic .bak Backups)
   1  Revert Auto-Wrap & Spacing (N ADV bundles)         — Unwrap soft breaks, merge PA-04 & fix glued spaces
   2  Remove Verified No-Text (4)                        — Backup, remove empty files & record proof
   3  Replace JP-Only Global & Queue Auto Story (1)      — Backup/detach JP-only Global & queue JP CDN
   4  Queue Untranslated JP to Auto Story (6)            — Add verified JP segments to one combined job

  Grouped Decisions
   5  Resolve Duplicate Conflicts (48 pairs / 96 files)  — Grouped by episode pair; batch or inspect
   6  Review Unresolved Issues (XX files in K groups)    — Grouped by defect type (Corrupt, Missing, Conflict)

  Repair Jobs & Reports
   7  Pending / Active Repair Jobs (M queued)            — Dispatch, Collect & Apply, Recover, or Undo
   R  Open HTML Integrity Report / Technical Log
   0  Back to Main Menu
==================================================================
```

**UX Ergonomics Rules for CLI Actions:**
- **Smart Selection Default:** Inside any batch action (`1`–`4`), show concise preview counts + sample IDs, then offer `[A] All (default)  |  [S] Select specific IDs  |  [0] Cancel` instead of forcing users to type `*` and answer multiple redundant prompts.
- **Single-Flow Compound Actions:**
  - Option `3` (`Replace JP-Only Global`): after confirmation, ask once `"Queue detached episode(s) to Auto Story now? [Y/n]"` (default `Y`) so the user doesn't have to exit and re-enter another menu just to queue it.
  - After queueing into Auto Story (`3` or `4`), offer a direct one-key prompt `"Dispatch N queued episode(s) now? [y/N]"` (or stay in hub where Option `7` is immediately ready).
- **Stay in Hub:** Finishing any action refreshes affected state and returns cleanly to the **same single hub** without dumping duplicate banners or bouncing between two menus.
- **Zero Empty/Ghost Actions:** Hide any bucket with count `0` (except a single muted line if all buckets are `0`: `"All installed bundles are healthy. No repairs needed."`). Never show `Preview / Apply JSON` unless at least one exported review file exists on disk.

### B. Desktop `BundleIntegrityDialog` — True Parity with CLI
- Replace the current crowded bottom bar + Indonesian `_global_repair()` modal with the **same unified English triage model**:
  - **Default filter:** `Actionable` (sorted by severity/bucket), with quick filter presets: `Actionable`, `Auto-Wrap`, `Duplicates`, `Translation Queue`, `Manual Review`, `Healthy`, `All`.
  - **Summary strip:** Single English line (`Healthy: N · Actionable: M · Audio info: K`).
  - **Grouped Action Toolbar / Drawer:** Clean English batch buttons matching the non-empty buckets (`Revert Auto-Wrap (N)`, `Global Repair & Queue…`, `Resolve Duplicates…`, `Open HTML Report`).
  - **Remove all Indonesian strings** from `ui/dialogs/bundle_audit_common.py` and `ui/dialogs/bundle_integrity_dialog.py`.

### C. HTML Reports (`integrity_report.html` & `integrity_log.html`) — Action-First & Human-Readable
- **100% English**, offline, CSP-safe (no inline event handlers/styles that violate strict policies if served, strict HTML escaping for all paths/texts/errors).
- **`integrity_report.html` (User Decision View):**
  - Header KPI cards: **Needs Action** (total + per-bucket clickable filter pills), **Healthy / Official Global** (collapsed/filtered out by default so the user sees real problems immediately!), and **Info** (`Audio banks absent locally`, TruthVersion, session timestamp).
  - Clean human-readable cards for each episode: **Bucket Badge · `family/sid` · Status · Plain-English Verdict & Recommended Action**, concise `Global / Installed / JP` comparison counts (boxes/rows/VO/language), and link to `Technical Log`.
  - **No raw `<pre>` Python/JSON dumps** cluttering the user report!
- **`integrity_log.html` (Technical & Audit Evidence View):**
  - Full timeline of scan/action events, hashes (`G`/`L`/`J`), manifest/TruthVersion metadata, exact `preview_merge` diagnostics, and raw structured JSON evidence linked bidirectionally from `integrity_report.html`.

---

## 4. Core Classification & Safety Invariants to Resolve & Verify

1. **Fix `global_reference.protect()` for JP-Layout `Auto/Misora/` Files:**
   - A file under `Auto/Misora/` (or any non-`Legacy_Global` folder) whose SHA != `global_sha` AND whose `view.layout == jp.layout` (verified JP-compatible layout, e.g., the `48` `JP layout / Global overlap` bundles) is a **JP-based translation**, NOT a protected Global bundle — it must be eligible for `Revert Auto-Wrap` and `Container Repair`.
   - True `protected=True` should apply strictly to: `Legacy_Global/` files, exact `sha == item.global_sha` Global bundles, Global-layout derivatives (`view.layout != jp.layout` when `item.global_sha` exists), duplicates, or unreadable/catalog-error files.
2. **Fix `HEALTH_ISSUE` vs `GLOBAL_OK` / `REGIONAL_DIFFERENCE` Ordering:**
   - In `core/bundle_integrity.py:inspect()`, untouched official Global files (`sha == item.global_sha` with zero hazards and zero `MISSING_CONTENT`) must resolve directly to `GLOBAL_OK` or `REGIONAL_DIFFERENCE` (Healthy) and MUST NOT be tagged `HEALTH_ISSUE` just because Global's official linebreaks differ from JP CDN.
3. **Fix `core/repair_plan.py:assess()` Short-Circuit for Healthy Global Files:**
   - When a Global file (`item.global_sha`) has readable English translation, **zero untranslated JP lines**, **zero `MISSING_CONTENT`**, **zero hazards**, and **no duplicate conflict**:
     - If `d.local.sha == g.sha` (untouched official Global): classify directly as **`Healthy`** (`"Verified official Global (no repair needed)"`) **without** running `regional_merge.preview_merge()`.
     - Only invoke `preview_merge()` when there is an **actual reason to repair or merge** (e.g., untranslated JP lines present, `MISSING_CONTENT`, local edit with gaps, or explicit user-requested Compare with JP).
4. **Safe Grouped `DUPLICATE_CONFLICT` Resolution:**
   - Group duplicates by `(family, sid)` and classify each pair transparently:
     - **Identical bytes** (same SHA in two paths) -> safe batch keep-canonical (backup + remove redundant copy).
     - **Clean `Auto/Misora` translation vs `Legacy_Global`** -> clear side-by-side summary showing origin, translation completeness, and date/path; allow explicit batch choice (*Keep `Auto/Misora` & archive `Legacy_Global` copies to backup* OR *Keep `Legacy_Global` & archive `Auto/Misora`* OR *Inspect pair-by-pair*).
     - **Ambiguous / both modified / corrupt** -> keep in explicit pair-by-pair review.
   - Every removal uses verified `.bak` backup outside `RedirectedResources` + atomic checks + `Undo` support (never silent deletion).
5. **Preserve All Existing Durability & Repo Contracts:**
   - Keep `core/repair_state.py` & `core/repair_story.py` transactional safety (`story_config.lock`, verified `.bak`, SHA preimage/postimage checks, `recover_install`, `_reconcile_web`, `Undo`, `verified_no_text`).
   - Keep Rule 22 (`core/**` zero `tkinter`), zero module-scope `import misora` in `ui/**`, standalone `core/story_worker.py` (zero `core.*`), `AGENTS.md <= 8,192 B` (adding explicit English-only policy), `PROJECT_STATE.md <= 15,360 B`, `0 .pyc`, clean lint (including checking `story_dispatch.py` `F821`), and N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md` parity at delivery.
