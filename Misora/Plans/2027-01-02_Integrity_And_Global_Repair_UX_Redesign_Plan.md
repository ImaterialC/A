# Misora Installation Integrity & Global Repair — Complete UX & Architecture Redesign (Rev 6 · Smart Agent Audit & Finalized Blueprint)

- **Date:** 2027-01-02
- **Authors:** Lead Web AI (Rev 5 Deep Forensic Audit) → Audited, Challenged & Finalized by Smart Agent (Rev 6)
- **Target Repository:** `ImaterialC/Misora-Editor`
  - `origin/main @ 82586e47ed175747daddc8e3086d695ff18ffece`
  - Local unpushed `main @ 703bd8589a08ee18dd557a63394a8e59258b848a` (`+2` commits ahead: `01a77e6a` English localization + `AGENTS.md` rule; `703bd858` `MISORA_SYMBOL_INDEX.md` refresh — see §1.1)
- **Status:** `FINALIZED IMPLEMENTATION PLAN / AWAITING OWNER APPROVAL` — grants no coding, commit, or merge authority in `D:\Misora-Editor`.
- **Supersedes:** Rev 5 (`62c061549260a76f4abad0916d6fd4f2d0597809`) and `Misora/Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md`.

---

## 1. Executive Reality Check & Smart Agent Forensic Audit

### 1.1 Repo Baseline Nuance (`origin/main` vs Local `main`)
Direct inspection of `D:\Misora-Editor` revealed that local `main` is **2 unpushed commits ahead** of `origin/main @ 82586e47`:
1. `01a77e6a` — `chore: translate Indonesian repair UI/CLI/HTML strings to English and add English-only rule`: already translated the Indonesian literals in `core/repair_plan.py`, `core/repair_session.py`, and `ui/dialogs/bundle_audit_common.py`, and appended the English-only rule to `AGENTS.md` (`5,980 B <= 8,192 B`). Zero hits remain for `Integritas|Buang|Bukti|Pratinjau|Lanjutkan|Nanti|Pilih semua|Terpasang|Hapus`.
2. `703bd858` — `docs: refresh MISORA_SYMBOL_INDEX.md for English localization`: already regenerated `docs/architecture/MISORA_SYMBOL_INDEX.md`.

> [!IMPORTANT]
> **Baseline Handling:** Implementation should branch cleanly from the owner's chosen base (`703bd858` if those two local commits are kept, or `82586e47` if folded into one clean PR). Regardless of base, we **must still add an automated English-only regression guard test** (`BUG-12`) and run a fresh N-4 `generate_symbol_index.py` + `--check` commit at delivery (`BUG-20`).

### 1.2 Audit Verdict on Rev 5 (`BUG-01..BUG-20`) + 5 Newly Discovered Defects (`BUG-21..BUG-25`)
Every claim in Rev 5 was verified directly against live source code across all 19 referenced files plus `core/installed_bundles.py`, `core/story_apply.py`, `core/story_qc.py`, `core/story_packet.py`, `core/story_web.py`, and `ui/kernels/bundle_tools_kernel.py`.

**Summary of Audit Corrections & Additions:**
- **18 of 20 Rev 5 findings are 100% confirmed as-is.**
- **2 Rev 5 findings required surgical precision adjustments:**
  - **BUG-03 (`PROMPT.txt`):** `repair_story.py:114-120` *does* emit a `PROMPT.txt` via `dispatch._write_job()` / `_write_zip()`, **but** it dumps the raw multi-KB `AGENTS.md` worker rules into `PROMPT.txt` instead of a short paste-ready user prompt, never copies it to the Windows clipboard, never prints the `PROMPT.txt` or `.results.zip` return path clearly, and uses opaque 24-hex filenames (`<sha24>.json`).
  - **BUG-04 (QC Slot Index):** `repair_story.py:314` (`if issue.slot not in lines:`) prevents a raw `ValueError` on non-numeric `issue.slot`, **but** triggers a worse failure (**BUG-22**): it transitions `r["phase"] = "Review"`, which has **zero handler** in `repair_session.py:groups()`, permanently deadlocking the episode! Meanwhile, the `youagain` Wave 0 spacing bypass in `repair_state.stage()` / `regional_merge.stage_values()` is **100% confirmed**.
- **5 critical hidden defects were uncovered beyond Rev 5 (`BUG-21..BUG-25`):**
  1. **BUG-21 (`core/global_reference.py:48`):** `regional = item.global_sha or item.family.name == "lipsync"` locks out **every translated LipSync bundle in the entire installation** (`protected=True`), even JP-only episodes absent from the 850-entry Global LipSync catalog!
  2. **BUG-22 (`core/repair_story.py:315`):** Episode/box-level QC failures set `r["phase"] = "Review"` (unhandled in `repair_session.groups()`) and overwrite prior episode errors in `r["defects"]["episode"]`.
  3. **BUG-23 (`core/repair_story.py:300-318`):** `collect()` runs `story_qc.check_translation_qc()` only over the repaired `r["parts"]` subset, blind to neighboring already-translated English segments in the same ADV box (`glued_adv_boundaries` & `>3L` box overflow checks miss adjacent segments!).
  4. **BUG-24 (`core/repair_state.py:21,31,39`):** Journal filenames use `{sid}.json` without family prefix in one flat per-root directory, creating a latent cross-family collision and inconsistency with `family/sid` keys.
  5. **BUG-25 (`core/repair_session.py:296-304`, `core/story_launcher.py:2174`):** `Session.run()` triggers a full 3,019-file rescan + double-parse even after metadata-only actions (`EXPORT`, `IMPORT`, `STOP`, `CHECK`, `SEND`), and `story_launcher.py:2174` replaces the progress-bar `Audit` with a silent `progress=lambda _m: None` right before `Session(...)` parses all 3,019 files on a frozen blank terminal.

---

## 2. Complete Verified Defect Registry (`BUG-01..BUG-25`)

### P0 — Data Integrity, Startup Crashes, Deadlocks & Broken Architecture

| ID | Verified Location | Audit Status | Concrete Bug / Architectural Failure |
|---|---|---|---|
| **BUG-01** | `core/repair_session.py:151,214` | Confirmed | **Silent overwrite on duplicate episodes (`self.by_key` & HTML `anchors`).** Keying by `family/sid` drops the first file of every duplicate pair (48 files lost while `len(decisions) == 3,019`). |
| **BUG-02** | `core/repair_state.py:24-36`, `core/story_workflow.py:472` | Confirmed | **Unwrapped `records()` can brick `story.bat` startup.** `folder()` hashes `str(resources).casefold()`, but `records()` compares `r["root"] != str(resources)` case-sensitively and raises `ValueError` inside `Library.scan()`. One corrupt journal or Windows drive-letter case difference (`c:\` vs `C:\`) crashes all 3 families. |
| **BUG-03** | `core/repair_story.py:16-134`, `core/story_reset.py`, `core/story_dashboard.py`, `core/story_launcher.py` | Confirmed + Refined | **Shadow Auto Story Pipeline + 3,019-File Rescan Tax.** `RepairJobs/` and `global_repair/` are invisible to Main Menu, Dashboard (`D`), `Watch Live` (`W`), `Collect & Apply` (`2`), `Undo` (`3`), `Retry` (`6`), `Manage Run` (`9`), and `Reset` (`11`). Users must rescan 3,019 bundles just to manage 1 pending repair job. `PROMPT.txt` dumps raw `AGENTS.md` instead of a short paste prompt, omits clipboard copy, uses opaque 24-hex filenames, and expects an undocumented `.results.zip` path separate from `inbox/`. |
| **BUG-04** | `core/repair_state.py:143-163`, `core/regional_merge.py:258-286`, `core/repair_story.py:313-319` | Confirmed + Refined | **Wave 0 `youagain` spacing bypass on install.** `repair_state.stage()` writes via `regional_merge.stage_values()` without running `glued_adv_boundaries` / `needs_inter_segment_space` protection (unlike `story_apply.inject():83-88`), causing newly translated segments to glue onto existing English neighbors and immediately trigger `HEALTH_ISSUE`. |
| **BUG-22** *(NEW)* | `core/repair_story.py:313-319`, `core/repair_session.py:173-177` | Confirmed (NEW) | **Terminal `"Review"` phase deadlock.** Non-slot QC errors set `r["phase"] = "Review"`, which has no handler in `repair_session.groups()` — stranding the episode with only `Undo` available and overwriting multiple episode-level defects. |

### P1 — Core Classification Defects, False Alarms, Lockouts & Wave 5 Regressions

| ID | Verified Location | Audit Status | Concrete Bug / UX Defect |
|---|---|---|---|
| **BUG-05** | `core/global_reference.py:44-51` | Confirmed | **False lockout of `Auto/Misora/` JP-layout translations.** `protect()` returns `True` whenever `item.global_sha` exists and `sha != cdn_sha`, locking all 48 `JP layout / Global overlap` translations out of `Revert Auto-Wrap`, `Container Repair`, and `TranslationInspectorDialog`. |
| **BUG-21** *(NEW)* | `core/global_reference.py:48` | Confirmed (NEW) | **Total lockout of ALL translated LipSync bundles.** `regional = item.global_sha or item.family.name == "lipsync"` combined with `sha != cdn_sha` marks every translated LipSync bundle `protected=True`, even JP-only episodes absent from the 850-entry Global LipSync catalog. |
| **BUG-06** | `core/bundle_integrity.py:356-375` | Confirmed | **`HEALTH_ISSUE` evaluated before `GLOBAL_OK` / `REGIONAL_DIFFERENCE`.** Untouched official Global bundles whose English wraps differ from JP CDN get misclassified as `HEALTH_ISSUE`, then blocked by `protected=True`. |
| **BUG-07** | `core/regional_integrity.py:97,140,156,163`, `core/installed_bundles.py:165-190`, `core/bundle_integrity.py:338`, `core/repair_plan.py:173` | Confirmed + Deepened | **239+ untouched Official Global binaries falsely flagged `REVIEW`.** Official Cygames script quirks (`cmd 35`, repeated voice cues, unbound/multi VO, JP speaker nameplates) propagate through `view.warnings` / `jp.warnings` / `comparison.review`, triggering `REVIEW` in **three** independent places (`regional_integrity`, `bundle_integrity`, `repair_plan`). |
| **BUG-08** | `core/repair_plan.py:15-34,137,176` | Confirmed + Deepened | **Broken `language()` & `_select_parts()` classifier.** Exact untouched JP CDN segments with ASCII loanwords (`OK`, `HP`, `MP`, `VS`, `A`) are labeled `"mixed"` and rejected even when `text == source[offset]`. Short 1-word English (`"Huh?"`, `"Sure!"`, `"Master!"`), accented/symbol lines (`é`, `★`, `♥`), and punctuation-only lines (`"..."`, `"!?"`) are labeled `"uncertain"` — which also breaks `JP-Only Global` detection on line 176! |
| **BUG-09** | `core/repair_plan.py:155-238`, `core/repair_session.py:165-169,268-279` | Confirmed | **False-alarm `Review (2,320)` + ghost `Compare & Resolve · Preview (1,963)` + double parsing.** `assess()` re-parses all 3,019 bundles and runs `preview_merge()` on healthy 100%-English official Global files; `Preview (1,963)` appears when 0 JSON files exist (clicking crashes with `FileNotFoundError`), and clicking `Export` twice crashes with `FileExistsError` (`overwrite=False`). |
| **BUG-10** | `ui/dialogs/bundle_audit_common.py:51-58,554-638,789-796,878` | Confirmed + Deepened | **Desktop thread-safety race, unsolicited Chrome popup, modal grab & theme regressions, detached reservation gap.** Worker thread runs `Session(..., auto=True)` (popping browser open on every Scan) and mutates UI-owned `self.repair_session` in place; `_global_repair()` uses raw `grab_set()` (bypassing `acquire_modal()`), lacks `<Escape>` / `WM_DELETE_WINDOW` / dark theme styling; detached episodes produce empty `rows=()`, bypassing `reserve_many` open-tab guards. |
| **BUG-11** | `ui/dialogs/bundle_integrity_dialog.py:35-44` | Confirmed | **Wave 5 `glued_multiseg_boxes` (`youagain`) regression.** Commit `82586e47` dropped `HEALTH_ISSUE` and `boxes missing spaces` counters from `BundleIntegrityDialog.counts()`. |
| **BUG-12** | `core/repair_*.py`, `ui/dialogs/bundle_audit_common.py`, `AGENTS.md` | Patched locally (`01a77e6a`); needs test lock | **Indonesian leakage.** Fixed in local unpushed `01a77e6a` + `AGENTS.md` rule; still needs automated English-only test guard and clean delivery to `origin/main`. |
| **BUG-13** | `core/story_launcher.py:2225-2285`, `core/repair_session.py:345-392` | Confirmed | **Stacked 2-layer menu, rescan bounce loop, 3-hop friction & passive noise.** Returning from `Session.cli()` triggers outer rescan of all 3,019 bundles; replacing + queueing + dispatching 1 JP-only Global file takes 3 menu hops; `Audio diagnostics (2608)` and `Compare regional differences (2341)` clutter primary choices. |
| **BUG-14** | `tests/` | Confirmed | **Zero dedicated unit tests** for all 8 new modules (`global_reference`, `regional_integrity`, `regional_merge`, `voice_evidence`, `repair_plan`, `repair_session`, `repair_state`, `repair_story`). |
| **BUG-23** *(NEW)* | `core/repair_story.py:300-318` | Confirmed (NEW) | **Blind partial-box QC in `collect()`.** Synthetic `fields`/`lines` only include `r["parts"]`, omitting already-translated sibling segments in the same ADV box so `glued_adv_boundaries` and `>3L` box checks miss cross-segment defects. |

### P2 — Usability, Performance, & Repo Hygiene

| ID | Verified Location | Audit Status | Concrete Bug / UX Defect |
|---|---|---|---|
| **BUG-15** | `core/story_launcher.py:1777-1828`, `core/bundle_integrity.py` | Confirmed | **No grouped duplicate resolution (96 paths = 48 pairs).** Flat 504-item 1-by-1 list with no side-by-side comparison, no shadowing warning, and no safe transactional batch archive (`.bak` + Undo receipt). |
| **BUG-16** | `core/repair_session.py:194-253` | Confirmed | **Bloated, slow, non-CSP HTML report.** Raw Python dict in header; `Healthy` sorted to top; 30 `<pre>` cells + full `mapping` JSON per file for all 3,019 files (tens of MB of DOM); non-CSP inline `<script>`; rewrites both multi-MB files on every action. |
| **BUG-17** | `core/repair_session.py:368-378` | Confirmed | **Late CLI validation & awkward selection UX.** Typo in `via` fails only after `[y/N]` confirmation + lock acquisition; forces typing `*` instead of defaulting to `[A] All`. |
| **BUG-18** | `core/repair_story.py:290`, `core/repair_state.py:153`, `core/story_packet.py:430` | Confirmed | **Over-strict break rejection & stripped Box 0 context.** `BREAK.search(text)` rejects legitimate multi-line translations when `slot` permits native breaks (only single-segment parts split by `BREAK` must forbid extra breaks unless allowed); `story_packet.py:430` pops `meta` / `arc_overview`, removing episode title/context for translators. |
| **BUG-19** | `core/story_launcher.py`, `ui/dialogs/translation_inspector_dialog.py` | Confirmed | **Option 7 / Option 8 parity & lockout.** `TranslationInspectorDialog` inherits `BUG-05` & `BUG-21` (`protected=True` locks out `Auto/Misora/` overlaps and all translated LipSync bundles). |
| **BUG-20** | `core/story_dispatch.py:1384`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | Confirmed (`story_dispatch`); local index updated (`703bd858`) | **`F821` / latent `UnboundLocalError` on `note` & `kind`** in `core/story_dispatch.py:1384,1405` (missing pre-loop initialization `kind, note = "missing", ""`). Symbol index requires fresh N-4 pass after redesign. |
| **BUG-24** *(NEW)* | `core/repair_state.py:21,31,39` | Confirmed (NEW) | **Family-less journal filenames (`{sid}.json`).** Should migrate cleanly to `{family}_{sid}.json` with read fallback for legacy `{sid}.json`. |
| **BUG-25** *(NEW)* | `core/repair_session.py:296-304`, `core/story_launcher.py:2174` | Confirmed (NEW) | **Unnecessary full 3,019-file rescan on metadata-only actions (`EXPORT`/`IMPORT`/`STOP`/`CHECK`/`SEND`)** and silent unbar'd `Session(...)` rescan in `story_launcher.py:2174`. |

---

## 3. Target System Architecture (Consolidated Single-Pass + Fast-Path Design)

### 3.1 Architectural Decisions (Answering Rev 5 §5)

1. **Consolidate Scan + Triage into ONE Single-Pass Pipeline (Eliminate Two-Brain Drift Permanently):**
   - Introduce `IntegritySnapshot` + `TriageEntry` + `DuplicateGroup` built in **one single pass** over installed bundles (`core/bundle_integrity.py` + `core/repair_plan.py`).
   - Each physical `.unity3d` file is opened **once** via UnityPy -> produces `(view, original, global_base)` -> computes `Provenance` (4-way), `Health` (backward-compatible for existing `v1.6.2` tests & desktop columns), `Decision` (via `assess_from_views(...)` with zero re-opening from disk), and exactly **one canonical `TriageBucket`**.
   - Key per-file records by **canonical normalized `Path`**, NEVER by `family/sid` (fixes `BUG-01`). Maintain `duplicate_groups: dict[tuple[str, str], DuplicateGroup]` separately so every physical file is preserved and reconciled (`sum(bucket counts) == total_physical_files`).
   - Keep `regional_merge.preview_merge()` **strictly lazy/on-demand** — NEVER invoked during a scan for healthy `OFFICIAL_GLOBAL` bundles!
2. **Keep `RepairJobs/` Isolated on Disk, Surface It First-Class Everywhere:**
   - **Why keep on-disk isolation:** Regular Auto Story runs overwrite/install whole episodes in `Auto/Misora/` with run-level receipts (`story_apply.py`), whereas repair jobs patch occurrence-addressed partial slots in-place at arbitrary paths (including `Legacy_Global/` or detached bundles) with per-episode rollback journals (`repair_state.py`). Separating storage prevents `story_reset.py` cross-contamination.
   - **First-class visibility:**
     - **Fast-path (<50 ms):** `repair_state.summarize_jobs(state, resources)` reads only `global_repair/<hash>/*.json` (fail-soft per file -> fixes `BUG-02`).
     - **Main Menu (`_show_runs`):** 1-line summary whenever any repair job is active/pending/ready/blocked.
     - **Option 7 Entry:** When repair jobs exist, show instant `[1] Manage Active Repair Jobs (no scan)` vs `[2] Run Full Integrity Scan`.
     - **Dashboard (`story_dashboard.py`):** Append read-only `repair_story.dashboard_views(paths)` into `_collect_active_views()` so active repair jobs appear in the live HTML dashboard (`D`) with copyable paste prompts.
     - **`RepairJobs` UX:** Emit concise paste-ready `PROMPT.txt` + Windows clipboard copy (`copy_to_clipboard`), human-readable packet filenames (`adv_1001001.json`), read-only Box 0 `context_meta` (`title`/`summary`), and accept ZIP returns from BOTH `<run>.results.zip` AND `work_dir/inbox/<run>*.zip`.
     - **`story_reset.py` Safety Contract (Crucial Improvement over Rev 5):**
       - `scope="work"`: clean `IntegrityReports/`, `repair_reviews/`, and `RepairJobs/` whose journals are `Undone`/`Installed` — **PRESERVING** `verified_no_text` proofs, `duplicate_resolutions/` receipts, and any `global_repair/` journal that owns a `.bak` or removed Global file (with a clear notice, matching `cdn_non_translatable.json` policy!).
       - `scope="all"`: clean `RepairJobs/`, `IntegrityReports/`, `repair_reviews/`, `global_repair/`, `duplicate_resolutions/`, and optionally `verified_no_text` (refusing or warning clearly if active un-undone backup/removed-Global journals exist).
3. **Incremental Targeted Refresh After Actions (Zero 3,019-File Rescan Tax):**
   - Metadata-only actions (`EXPORT`, `IMPORT`, `STOP`, `CHECK`, `SEND`): **0 bundle rescans** — reload `repair_state.records()` and re-render HTML in `<50 ms`.
   - File-mutating actions (`Revert Auto-Wrap`, `Auto-Rename`, `Container Repair`, `Remove No-Text`, `Detach JP-Only Global`, `Resolve Duplicate`, `Collect & Apply`, `Undo`): re-inspect **only the affected `(family, sid)` groups** via `snapshot.refresh_sids(audit, affected_sids)` (`<1 s`), re-bucket, and re-render! Offer `[F] Full Re-scan` explicitly in CLI & `Re-scan` in Desktop GUI.

### 3.2 System Dataflow Diagram

```mermaid
flowchart TD
    Entry["story.bat Option 7 / Desktop Integrity Dialog"] --> CheckJobs{"Active Repair Jobs?\n(<50ms journal read)"}
    CheckJobs -->|Yes & CLI Fast-Path| JobMgr["Instant Repair Job Manager\n(Dispatch · Collect · Recover · Undo)"]
    CheckJobs -->|Scan Selected| SinglePass["Single-Pass Scan (1 UnityPy open/file)\nKeyed by Canonical Path"]
    SinglePass --> Prov["4-Way Provenance\nOFFICIAL_GLOBAL · GLOBAL_DERIVATIVE\nJP_TRANSLATION · UNCATALOGUED"]
    Prov --> Triage["Canonical 4-Tier Triage Snapshot\n(Sum of Buckets == Total Physical Files)"]
    Triage --> T1["Tier 1 · Safe Auto-Fix\nAUTO_WRAP · MISNAMED\nCONTAINER_REPAIR · VERIFIED_NO_TEXT"]
    Triage --> T2["Tier 2 · Translation Queue\nJP_ONLY_GLOBAL · UNTRANSLATED_JP\n+ Active Repair Jobs"]
    Triage --> T3["Tier 3 · Grouped Decisions\nDUPLICATE_PAIR (by family/sid)\nNEEDS_REVIEW (grouped by defect)"]
    Triage --> T4["Tier 4 · Healthy & Passive Info\nHEALTHY · AUDIO_UNVERIFIED footnote"]
    Triage --> CLI["Unified Flat CLI Hub\n(1-step batch + targeted refresh)"]
    Triage --> GUI["Desktop BundleIntegrityDialog\n(Immutable snapshot · Actionable default)"]
    Triage --> HTML["CSP-Safe Fast HTML Reports\nintegrity_report.html (<500KB)\nintegrity_log.html (audit evidence)"]
    T2 --> RepairJobs["RepairJobs/ (Isolated On-Disk)\nPROMPT.txt + Clipboard + Human Filenames"]
    RepairJobs --> Dash["Main Menu 1-Liner & Dashboard (D)"]
```

---

## 4. Detailed Technical Specification & Proposed Changes

### Component A — Provenance, Classification & Single-Pass Integrity Engine (`core/`)

#### [MODIFY] `core/global_reference.py`
- **Fix `BUG-05` & `BUG-21`:** Replace over-broad `protect(item, sha, cdn_sha=None)` with `classify_provenance(item, view, jp=None)` + backward-compatible `protect(item, sha, cdn_sha=None, *, view=None, jp=None)`:
  ```python
  PROVENANCE_OFFICIAL_GLOBAL = "OFFICIAL_GLOBAL"
  PROVENANCE_GLOBAL_DERIVATIVE = "GLOBAL_DERIVATIVE"
  PROVENANCE_JP_TRANSLATION = "JP_TRANSLATION"
  PROVENANCE_UNCATALOGUED = "UNCATALOGUED"

  def classify_provenance(item, view, jp=None) -> str:
      legacy = any(p.casefold() == "legacy_global" for p in item.relative.parts)
      if item.global_sha and view is not None and view.sha == item.global_sha:
          return PROVENANCE_OFFICIAL_GLOBAL
      if legacy:
          return PROVENANCE_GLOBAL_DERIVATIVE
      if item.global_sha:
          # Outside Legacy_Global with sha != global_sha:
          # If layout matches JP CDN (e.g. Auto/Misora overlap), it is a JP translation!
          if jp is not None and view is not None and view.layout == jp.layout:
              return PROVENANCE_JP_TRANSLATION
          return PROVENANCE_GLOBAL_DERIVATIVE
      return PROVENANCE_UNCATALOGUED

  def protect(item, sha, cdn_sha=None, *, view=None, jp=None) -> bool:
      if item.catalog_error or item.duplicate:
          return True
      legacy = any(p.casefold() == "legacy_global" for p in item.relative.parts)
      if legacy:
          return True
      if not item.global_sha:
          # Fixes BUG-21: uncatalogued LipSync/ADV/Movie JP bundles are NOT Global-protected!
          return False
      if sha == item.global_sha:
          return True
      if cdn_sha and sha == cdn_sha and item.source and item.source.md5 and item.source.listed:
          return False
      if view is not None and jp is not None and view.layout == jp.layout:
          # Fixes BUG-05: Auto/Misora JP-layout translations overlapping Global IDs are NOT protected!
          return False
      return True
  ```
- **Invariant Check:** `Legacy_Global/` is ALWAYS protected; exact `sha == item.global_sha` is ALWAYS protected; Global-layout derivatives (`view.layout != jp.layout` when `item.global_sha` exists) remain protected; `Auto/Misora/` JP-layout overlaps and non-Global translated LipSync bundles are cleanly unlocked for `Revert Auto-Wrap`, `Container Repair`, and `TranslationInspector`.

#### [MODIFY] `core/installed_bundles.py`
- **Separate Structural Hazards vs Benign Cygames Script Quirks (Supports `BUG-07`):**
  - Keep `View.hazards` strictly for true defects (`XU003`, broken ruby, unbalanced NGUI markup).
  - Keep `View.warnings` for parser/script notices, and add `View.benign_quirks(other=None)` (or split `View.quirks` vs `View.warnings` — preserving `View.warnings` compatibility so no existing test breaks!) classifying official Cygames ADV quirks (`cmd 35` legacy narration/SHAKE_TEXT, unbound VO, multi-VO at PRINT) as **non-blocking quirks** when `view.sha == item.global_sha` or when identical warnings also exist on pristine `jp`!

#### [MODIFY] `core/regional_integrity.py`
- **Fix `BUG-07`:** In `compare(audit, item, view, jp, inspection)`:
  - Compute `exact = bool(item.global_sha and view.sha == item.global_sha)`.
  - For untouched `OFFICIAL_GLOBAL` (`exact is True`):
    - Repeated cues, `cmd 35`, unbound VO, JP speaker nameplates (`inspection.jp_labels`), and `audio_unverified` are recorded in `details` as **passive diagnostics**, NEVER setting `review = True`!
    - `review` is set `True` on `exact` ONLY if: `view.hazards` is non-empty, `inspection.findings` has real `UNTRANSLATED_JP` or `MISSING_CONTENT`, or `jp` is missing/corrupt AND needed for verification.
  - For `JP_TRANSLATION` (non-`Legacy_Global`, `view.layout == jp.layout`, `sha != global_sha`):
    - Do NOT set `review = True` merely because `item.global_sha` exists (`if item.global_sha and not exact and not same_jp: review = True` at line 133 was another root cause of false `REVIEW`!). Set `origin = "JP translation (Global overlap)"` and let normal JP integrity rules govern it.

#### [MODIFY] `core/bundle_integrity.py`
- **Fix `BUG-06` (Evaluation Order):**
  - Pass `view=view, jp=original` into `global_reference.protect(...)` and attach `provenance: str = ""` on `Health` (default `""` for backward compatibility).
  - Resolve `OFFICIAL_GLOBAL` (`sha == item.global_sha` with zero `view.hazards` and zero `MISSING_EMPTY` findings) to `GLOBAL_OK` or `REGIONAL_DIFFERENCE` **BEFORE** `_adv_health_metrics()` can promote `status == "OK"` to `"HEALTH_ISSUE"`!
  - Only run `_adv_health_metrics()` promotion (`status = "HEALTH_ISSUE"`) when `not protected` (i.e., `JP_TRANSLATION` and `UNCATALOGUED` ADV bundles — now cleanly including unlocked `Auto/Misora/` overlaps!).
- **Fix `BUG-07` in `check_integrity()`:** Do not set `protected |= bool(original.warnings or view.warnings)` for shared/benign Cygames quirks (`cmd 35`, unbound VO, multi-VO); only structural `view.hazards`, missing/unreadable `original`, or real `set(drift) - {"others"}` protect against blind rebuild.
- **Single-Pass Support:** Add `check_integrity_with_views(audit, **selection)` (or internal callback/hook) returning `(Health, view, original, global_base)` during a single scan so `repair_plan.assess_from_views(...)` reuses the already-parsed views with **zero duplicate UnityPy reads**! Keep `check_integrity(audit, **selection) -> list[Health]` signature 100% intact for all existing callers and tests.
- **Fix `BUG-19` (`core/translation_inspector.py`):** Update `classify()` and `_inspect()` to pass `view=view, jp=original` into `global_reference.protect(...)` so `Auto/Misora/` overlaps and non-Global translated LipSync bundles are no longer locked out in Option 8 / `TranslationInspectorDialog`!

#### [MODIFY] `core/repair_plan.py`
- **Fix `BUG-08` (`language()` & `_select_parts()`):**
  - Refine `language(value)`:
    - Strip format/markup/breaks; if remaining text is pure punctuation, digits, or game symbols (`…`, `—`, `–`, `~`, `!?`, `★`, `☆`, `♥`, `♡`, `♪`, `%`, `+`, `-`, `/`, numbers) with no letters and no JP -> return `"format"` (neutral, never `"uncertain"`!).
    - If `japanese(plain)` -> `"mixed"` if Latin words exist, else `"JP"`.
    - Allow standard accented Latin & game punctuation (`À-ÖØ-öø-ÿ`, `…’“”–—♪♡♥★☆~!?.,:;'"()-`) without triggering `"uncertain"`.
    - Treat any clean Latin-only utterance with `>= 1` ASCII/Latin word (no path/code tokens like `_`, `\`, `{`, `}`, `<`, `>`) as `"EN"` — eliminating false `"uncertain"` on `"Huh?"`, `"Sure!"`, `"Master!"`, `"Kokkoro!"`, `"Hmph..."`.
  - In `_select_parts(d, eligible=None)`:
    - When `text == source[offset]` and `japanese(text)` is True -> **always accept as untouched JP**, even if `language(text) == "mixed"` (e.g., `"HPが回復した"`, `"OKです！"`). Only reject edited/inseparable mixed text when `text != source[offset]`.
  - In `assess()` JP-Only Global check (`not (kinds["G"] | kinds["L"]) - {"JP"}`):
    - Because neutral punctuation/symbols now map to `"format"`, JP-only Global files containing `"..."` or `"HP 100"` won't falsely escape JP-only detection! Also check `"JP" in kinds["G"] or "JP" in kinds["L"]` with zero `"EN"` slots across `G` and `L`.
- **Fix `BUG-09` (Short-Circuit Healthy `OFFICIAL_GLOBAL` — Never Call `preview_merge()` on Healthy Global):**
  - Add `assess_from_views(audit, row, *, view=None, jp=None, base=None, review=None)` (with `assess(audit, row, review=None)` delegating cleanly):
  - When `provenance == PROVENANCE_OFFICIAL_GLOBAL` (`d.local.sha == g.sha`), zero `view.hazards`, zero `MISSING_CONTENT`, zero untranslated JP dialogue/subtitle slots (`not any(s.role in ROLES and japanese(s.text) for s in d.local.slots)`), and `not item.duplicate`:
    - Immediately return `d.action = "Healthy"`, `d.reason = "Verified official Global (no repair needed)"` **WITHOUT calling `regional_merge.preview_merge()`**!
    - Result: `2,320` false-alarm `Review` and `1,963` ghost `Compare & Resolve` collapse to strictly genuine conflicts!
  - Only populate `d.review` when `preview.blocked` actually contains **review-resolvable blockers** (unmapped unvoiced slots, conflicting edits/deletions, or untranslated JP) — NEVER populate `d.review` when the only blockers are unfixable structural/audio notes (`repeated cues`, `disabled rows`, `AUDIO_UNVERIFIED`).

---

### Component B — Transactional Duplicate Resolution, Repair State & Story Pipeline (`core/`)

#### [NEW] `core/repair_duplicates.py` (or clean cohesive module under `core/`)
- **Fix `BUG-01` & `BUG-15`:** Dedicated pure-stdlib + `bundle_integrity` transactional duplicate-group resolver:
  - `group_duplicates(rows) -> tuple[DuplicateGroup, ...]` keyed by `(family.name, sid)`.
  - Classifies each group into:
    - `BYTE_IDENTICAL` (all copies share identical `sha256` & valid view -> safe batch keep canonical, archive copies to `.bak`).
    - `AUTO_MISORA_VS_LEGACY_GLOBAL` (2 valid copies: one `JP_TRANSLATION` under `Auto/Misora/`, one under `Legacy_Global/` -> explicit batch choice: *Keep Auto/Misora & archive Legacy_Global* OR *Keep Legacy_Global & archive Auto/Misora* OR *Inspect pair-by-pair*).
    - `AMBIGUOUS` (3+ copies, both modified, or corrupt/hazard copy -> explicit pair-by-pair inspection only).
  - `resolve_duplicate_group(audit, group, keep_path)` under `story_config.lock(audit.state)`:
    - Re-verifies SHA-256 preimages & `st_nlink == 1` for kept and archived files.
    - Writes verified `.bak` copy outside `RedirectedResources` (`audit.backups`).
    - Writes checksummed receipt to `audit.state / "duplicate_resolutions" / f"{tag}_{family}_{sid}.json"`.
    - Invalidates `Ledger(audit)` for all paths in the group, unlinks archived paths atomically, and rolls back if post-check fails.
  - `undo_duplicate_resolution(audit, receipt_path)` restores exact `.bak` bytes (`overwrite=False`), marks receipt `Undone`, and invalidates the ledger.

#### [MODIFY] `core/repair_state.py`
- **Fix `BUG-02` (Bulletproof Journal Loading):**
  - Normalize root comparison with `Path(r["root"]).as_posix().casefold() == str(resources).replace("\\", "/").casefold()` (or `os.path.normcase(os.path.abspath(...))`), matching `folder()`'s `.casefold()` hash!
  - Add `records(state, resources, *, strict=True, warnings=None)`: when `strict=False` (used by `exclusions()` in `Library.scan()` and Main Menu fast-path `summarize_jobs()`), isolate corrupt/unreadable journal files into `warnings` instead of crashing `story.bat` startup!
  - Add `summarize_jobs(state, resources) -> RepairJobSummary` (<50 ms zero-bundle-scan helper returning counts by phase: `Pending`, `Running`, `Ready`, `Installing`, `NeedsReview`, `PendingCDN`, `VerifiedNoText`, `Undoable`, plus any `warnings`).
- **Fix `BUG-24` (Self-Describing Journal Filenames):**
  - Save new journals as `{family}_{sid}.json`; read both `{family}_{sid}.json` and legacy `{sid}.json` seamlessly.
- **Fix `BUG-04` (Wave 0 `youagain` Spacing Guard on Install):**
  - In `stage(audit, r, *, final=False)` / `regional_merge.stage_values()`: for `ADV` bundles, track `source_by_slot` for every modified dialogue/narration slot and run `story_qc.glued_adv_boundaries(doc, source_by_slot)` BEFORE saving — automatically inserting the missing inter-segment space on the modified side (exact parity with `core/story_apply.py:83-88`!) so patched translations never introduce `youagain` glitches!
- **Fix `BUG-18` (Line-Break Policy):**
  - Keep `BREAK.search(text)` strict ONLY on single-segment parts split around existing native breaks where an embedded break would alter segment count; allow intentional single-slot native `\n` when the part is the whole slot and validated by `worker.check_line` + `story_qc`.

#### [MODIFY] `core/repair_story.py` & `core/story_packet.py`
- **Fix `BUG-03` (`RepairJobs` First-Class UX & Dashboard Adapter):**
  - Use human-readable safe packet filenames (`f"{r['family']}_{r['sid']}"`) instead of opaque 24-hex `<sha24>` hashes (retaining full cryptographic digest binding in `private/<fid>.json` and `ASSIGNMENT.json`).
  - Write a concise, paste-ready `PROMPT.txt` (matching `story_dispatch.py` style, referencing `AGENTS.md` + `packets/` + `results/`) and auto-copy it to the clipboard on Windows via `story_dashboard.copy_to_clipboard()`, printing exact folder / `PROMPT.txt` / ZIP return instructions.
  - Accept ZIP returns from BOTH `<run>.results.zip` AND `work_dir/inbox/<run>*.zip` in `_answers()`.
  - Add `dashboard_views(paths) -> list[dict]` returning lightweight `story_dashboard`-compatible view dicts for active `RepairJobs` so they appear natively in Dashboard (`D`).
- **Fix `BUG-18` (`story_packet.py:430`):**
  - When `selected is not None`, preserve read-only episode `context_meta` (`title`/`summary` from Box 0 when present) in the repair packet without making Box 0 editable — restoring narrative context for translators!
- **Fix `BUG-22` & `BUG-23` (`collect()` Full-Box QC & Non-Deadlocking Error Recovery):**
  - Run `story_qc.check_translation_qc()` against the **complete staged box context** (all sibling segments of every touched ADV box, using `r["expected"]` + `r["accepted"]`) so `glued_adv_boundaries` and `>3L` checks see adjacent English lines!
  - Never set `r["phase"] = "Review"` as a dead-end state: store all episode-level QC messages as a list (`r["defects"]["episode"] = [...]`), keep `r["phase"] = "Pending"` (or a first-class `"QC Blocked"` phase explicitly handled in `groups()` with `[Retry / Re-dispatch]` and `[Undo]` actions!) so an episode is NEVER marooned.

#### [MODIFY] `core/story_dispatch.py`
- **Fix `BUG-20` (`F821` / `UnboundLocalError`):** Initialize `kind, note = "missing", ""` before `for label, data, checkpoint in candidates[sid]:` (around line 1378).

#### [MODIFY] `core/story_reset.py`
- **Fix `BUG-03` (Reset Awareness Without Orphaning Rollback Journals):**
  - Recognize `RepairJobs/`, `.local/IntegrityReports/`, `.local/repair_reviews/`, `.local/global_repair/`, and `.local/duplicate_resolutions/`.
  - `scope="work"`: clean `IntegrityReports/`, `repair_reviews/`, and completed/undone `RepairJobs/`; **preserve** `verified_no_text`, `duplicate_resolutions/`, and active/backup-owning `global_repair/` journals (adding an explicit informational warning so the user knows rollback proofs were protected).
  - `scope="all"`: clean `RepairJobs/`, `IntegrityReports/`, `repair_reviews/`, and non-disputed `global_repair/` + `duplicate_resolutions/` (blocking/warning if active un-restored removed-Global journals exist unless acknowledged, and clearing `verified_no_text` proofs on `scope="all"`).

---

### Component C — Unified 4-Tier Triage, Flat English CLI Hub, Fast HTML & Desktop GUI

#### [MODIFY] `core/repair_session.py`
- **Unified `IntegritySnapshot` + 4-Tier Single-Bucket Triage (Fixes `BUG-01`, `BUG-09`, `BUG-13`, `BUG-16`, `BUG-17`, `BUG-25`):**
  - Key every scanned file by canonical `Path` (never `family/sid`!), plus `duplicate_groups` by `(family, sid)`.
  - Compute exact mutually exclusive primary buckets (`sum == len(rows)`):
    - **Tier 1 (Safe Auto-Fix):** `AUTO_WRAP`, `MISNAMED`, `CONTAINER_REPAIR`, `VERIFIED_NO_TEXT`
    - **Tier 2 (Translation Queue):** `JP_ONLY_GLOBAL`, `UNTRANSLATED_JP` (+ active repair jobs from `repair_state`)
    - **Tier 3 (Grouped Decisions):** `DUPLICATE_PAIR` (grouped by `(family, sid)`), `NEEDS_REVIEW` (sub-grouped: `Missing CDN`, `Corrupt / Parse Error`, `Content Hazard`, `Missing Content`, `Genuine Mapping Conflict`)
    - **Tier 4 (Healthy & Info):** `HEALTHY` (`OK` + `GLOBAL_OK` + clean `REGIONAL_DIFFERENCE`), plus passive `AUDIO_UNVERIFIED` footnote.
  - **Fix `EXPORT` / `IMPORT` bugs (`BUG-09`):**
    - `EXPORT` lives ONLY under `Genuine Mapping Conflict` and safely updates/overwrites its own existing template file (no `FileExistsError` crash).
    - `IMPORT` (`Preview / Apply JSON`) is offered **ONLY** for keys whose exported `.json` file actually exists on disk (no `FileNotFoundError` ghost option!).
  - **Fix `BUG-25` (Targeted Refresh):**
    - Metadata-only actions (`EXPORT`, `IMPORT`, `STOP`, `CHECK`, `SEND`) reload only `repair_state.records()` and re-render HTML (**0 bundle scans**).
    - File-mutating actions call `refresh_sids(audit, affected_sids)` to re-inspect **only changed episodes** (<1 s!).
  - **Fix `BUG-16` (Fast, CSP-Safe, Action-First HTML Reports):**
    - Follow `core/story_dashboard.py`'s exact CSP pattern (`Content-Security-Policy` with per-render `nonce`, zero inline `style=` / `on*=` handlers, strict HTML escaping).
    - `integrity_report.html` (<500 KB for 3,019 files):
      - Clean KPI cards with clickable bucket filter tabs (`Actionable` active by default; zero raw Python dict text!).
      - Human-readable cards for **Actionable** items only (paired side-by-side cards for `DUPLICATE_PAIR`), compact 3-column `Global | Installed | JP` metrics, plain-English verdict & recommended action, and `Technical Log →` link. **Zero `<pre>` JSON dumps!**
      - `Healthy` items embedded as a compact JSON array (path, family, sid, provenance, status) and rendered lazily into a paginated/searchable table ONLY when the user clicks the `Healthy` tab!
    - `integrity_log.html`:
      - Session metadata, action timeline with deep-links, full `G`/`L`/`J` SHA-256 digests, audio diagnostics, and full structured JSON evidence for non-healthy items (compact 1-line digest entries for healthy items).

#### [MODIFY] `core/story_launcher.py`
- **Fix `BUG-03`, `BUG-13`, `BUG-15`, `BUG-17`, `BUG-25`:**
  - **Main Menu (`_show_runs`):** Call `repair_state.summarize_jobs(lib.state, lib.resources)` (<50 ms) and print 1 concise line whenever active/pending/ready/undoable repair jobs exist.
  - **Dashboard (`_collect_active_views`):** Append `repair_story.dashboard_views(paths)` so active repair jobs appear in Dashboard (`D`).
  - **Option 7 Fast-Path & Single Flat Hub (`installed_tools`):**
    - If `action == "check-integrity"` and active repair jobs exist -> prompt `[1] Manage Active Repair Jobs (instant, no scan)` vs `[2] Run Full Integrity Scan`.
    - Run **one** single-pass scan with a live progress bar (never constructing a silent unbar'd `Audit` before `Session` — fixes `BUG-25`).
    - Display **one flat English hub** (hiding all `0`-count buckets; showing `Audio unverified` strictly as a 1-line passive footnote; never dumping `2,341` regional differences or `2,608` audio items into top-level choices!).
    - Smart batch defaults: `[A] All (default) | [S] Select specific IDs | [0] Cancel`, upfront validation of `via` (`agent`/`zip`/`hybrid`/`web`) BEFORE confirmation/locking (`BUG-17`), and 1-flow compound prompts:
      - `Replace JP-Only Global` -> `"Queue detached episode(s) to Auto Story now? [Y/n]"` -> `"Dispatch N queued episode(s) now? [y/N]"`.
    - Stay in the **same single hub** using targeted `refresh_sids` after every action (plus `[F] Full Re-scan`, `[R] Open HTML Report / Technical Log`, `[0] Back to Main Menu`).
  - **Keep non-interactive CLI flags (`--repair-all`, `--revert-wrap`, `--fix-names`, `--yes`, `--no-open`, `--ids`, `--type`) 100% backward-compatible!**

#### [MODIFY] `ui/dialogs/bundle_audit_common.py` & `ui/dialogs/bundle_integrity_dialog.py` & `ui/dialogs/translation_inspector_dialog.py`
- **Fix `BUG-10`, `BUG-11`, `BUG-12`, `BUG-19`:**
  - **Never pop Chrome open on Desktop Scan:** Pass `auto=False` when constructing `Session` in `_execute("scan", ...)`; add explicit `Open HTML Report` and `Open Technical Log` buttons in the dialog!
  - **Eliminate worker-thread mutation race:** `_execute("global_repair", ...)` returns a **fresh immutable `IntegritySnapshot` / `SessionState`** from the worker thread; UI thread replaces `self.repair_session` only inside `_complete()`!
  - **Restore Wave 5 counters (`BUG-11`):** In `BundleIntegrityDialog.counts()`, restore `HEALTH_ISSUE` and `boxes missing spaces` (`glued_multiseg_boxes`) alongside `Actionable` / `Healthy` / `Audio info`!
  - **Default filter & presets:** Default `BundleIntegrityDialog` filter to `Actionable` with crisp English presets: `Actionable`, `Auto-Wrap`, `Duplicates`, `Translation Queue`, `Manual Review`, `Healthy`, `All`.
  - **Fix `_global_repair()` modal + add Duplicate Resolution modal (`BUG-10`, `BUG-15`):**
    - Use `ui/modal_grab.py:acquire_modal(dialog)` (never raw `dialog.grab_set()`), bind `<Escape>` and `WM_DELETE_WINDOW`, apply dark/light theme + Windows DWM dark title bar (`app._apply_windows_title_bar_theme(dialog)` + themed `Listbox` colors with WCAG `>= 4.5`!).
    - Support **detached-path reservation**: pass target `Path`s (from `session.history[key]["path"]` as well as `session.decisions`) into `host.reserve_paths()` / `reserve_many()` so restoring or detaching a file that is currently open/dirty in Misora is always safely blocked!
  - **Keep `TranslationInspectorDialog` (`BUG-19`) in sync:** Automatically benefits from `BUG-05` & `BUG-21` fixes in `global_reference.protect()` and `translation_inspector.py`.

---

## 5. Phased Execution Plan (Lean, Reviewable & Test-First)

| Phase | Scope & Files | Exit Criteria |
|---|---|---|
| **Phase 1: Core Engine, Provenance, Safety & Lifecycle** | `core/global_reference.py`, `core/installed_bundles.py`, `core/regional_integrity.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`, `core/repair_plan.py`, `core/repair_duplicates.py` *(NEW)*, `core/repair_state.py`, `core/repair_story.py`, `core/story_packet.py`, `core/story_reset.py`, `core/story_dispatch.py` | Fixes `BUG-01..BUG-09`, `BUG-15`, `BUG-18`, `BUG-20..BUG-24`. Single-pass scan, 4-way provenance, lazy `preview_merge`, `youagain` install guard, non-deadlocking QC, fail-soft `records()`, fast-path `summarize_jobs()`, duplicate resolver + Undo, `story_reset.py` safety. |
| **Phase 2: Unified English UX (CLI Hub, Desktop Dialogs, Fast HTML & Tests)** | `core/repair_session.py`, `core/story_launcher.py`, `ui/dialogs/bundle_audit_common.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/kernels/bundle_tools_kernel.py`, `tests/test_integrity_global_repair_redesign.py` *(NEW)* | Fixes `BUG-10..BUG-17`, `BUG-19`, `BUG-25`. Flat English CLI hub + Option 7 fast-path + Main Menu 1-liner + Dashboard adapter; CSP-safe `<500 KB` HTML report + Technical Log; thread-safe themed Desktop dialogs (`auto=False`, `acquire_modal`, restored Wave 5 counters, detached reservation); lean headless test suite covering all 8 repair modules + English-only guard. |
| **Phase 3: Consolidated Gate, Docs & N-4 Index** | `docs/architecture/ARCHITECTURE.md`, `PROJECT_STATE.md`, `docs/architecture/MISORA_SYMBOL_INDEX.md` (separate commit), `__init__.py` (per owner version choice) | Full Tier 1 & Tier 2 verification, live Windows CLI/Tk/Chrome smoke on disposable copy, zero `.pyc`, clean lint, N-4 `--check` PASS, PR ready. |

---

## 6. Verification Plan

### 6.1 Automated Tests (Headless — Windows Python 3.12, `-B -W error::SyntaxWarning`)
1. **New Dedicated Regression Suite (`tests/test_integrity_global_repair_redesign.py`):**
   - `BUG-01`: Duplicate `(family, sid)` paths never overwrite each other in snapshot, `Triage`, or HTML anchors.
   - `BUG-02`: Mixed-case Windows root (`c:\...` vs `C:\...`) and corrupt `.json` journal never crash `Library.scan()` / `exclusions()` / `summarize_jobs()`.
   - `BUG-04` / `BUG-22` / `BUG-23`: Patched ADV multi-segment boxes trigger `glued_adv_boundaries` spacing protection; full-box QC sees neighboring segments; episode-level QC errors never strand `phase == "Review"`.
   - `BUG-05` / `BUG-06` / `BUG-07` / `BUG-21`: 4-way provenance matrix (`OFFICIAL_GLOBAL` with `cmd 35`/repeated cues/different wraps -> `HEALTHY`, never `HEALTH_ISSUE`/`REVIEW`; `Auto/Misora` JP-layout overlap -> `JP_TRANSLATION`, `protected=False`; non-Global translated LipSync -> `UNCATALOGUED`, `protected=False`; `Legacy_Global` -> `protected=True`).
   - `BUG-08`: `language()` & `_select_parts()` on `"HP 100"`, `"OKです"`, `"Huh?"`, `"Sure!"`, `"Master!"`, `"★Victory!★"`, `"..."` and exact-CDN copies.
   - `BUG-09`: Healthy `OFFICIAL_GLOBAL` skips `preview_merge()` completely; `IMPORT` hidden when 0 JSON files exist; repeated `EXPORT` succeeds without `FileExistsError`.
   - `BUG-10` / `BUG-11`: Desktop `BundleIntegrityDialog` scan passes `auto=False`, restores `HEALTH_ISSUE` & `glued_multiseg_boxes` counters, uses `acquire_modal()`, reserves detached paths.
   - `BUG-12`: Automated English-only scan over `core/repair_*.py`, `core/global_reference.py`, `core/regional_*.py`, `ui/dialogs/bundle_*.py`.
   - `BUG-15`: `DUPLICATE_PAIR` grouping (`BYTE_IDENTICAL`, `AUTO_MISORA_VS_LEGACY_GLOBAL`, `AMBIGUOUS`), `.bak` + receipt creation, and `undo_duplicate_resolution()` round-trip.
   - `BUG-16`: CSP nonce presence, zero raw Python dicts, zero `<pre>` in `integrity_report.html` actionable view, lazy Healthy JSON array, strict HTML escaping.
   - `BUG-20`: `story_dispatch.py` `dry_run` conflict path without `UnboundLocalError` + `py_compile` clean.
   - `BUG-03` (`story_reset.py`): `scope="work"` preserves active backup-owning `global_repair/` journals and `verified_no_text`; cleans `IntegrityReports/` and `repair_reviews/`.
2. **Existing Tiered Suites:**
   - `python -B -W error::SyntaxWarning -m tests.run_tier --tier 1`
   - `python -B -W error::SyntaxWarning -m tests.run_tier --tier 2`
   - Focused: `python -B -W error::SyntaxWarning -m unittest tests.test_v162_integrity_and_translation_inspection tests.test_story_cli_resilience_and_ui tests.test_story_workflow_headless_contract tests.test_integrity_global_repair_redesign`
3. **Architecture & Hygiene Gates:**
   - `python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check`
   - Rule 22 check (zero `tkinter` in `core/**`, zero module-scope `import misora` in `ui/**`, zero `core.*` in `core/story_worker.py`).
   - `AGENTS.md <= 8,192 B`, `PROJECT_STATE.md <= 15,360 B`, `0` `.pyc` files.

### 6.2 Manual / Live Verification (Owner / Disposable Copy)
1. **Owner's Real 3,019-File Installation (Read-Only Scan Verification First):**
   - Run `story.bat` -> Option 7 -> Full Scan (`All`).
   - Confirm exact reconciliation (`Actionable + Healthy == 3,019`), `Review` false alarms collapsed from `2,320` -> genuine defects only, `48` duplicate pairs grouped cleanly (not 96 flat paths), `Audio unverified` shown only as a 1-line passive footnote, and `integrity_report.html` loads instantaneously in Chrome (`<500 KB`, `Actionable` tab active by default, zero `<pre>` JSON walls).
2. **Disposable Copy End-to-End Flow:**
   - Test 1-step `Replace JP-Only Global` -> `Queue` -> `Dispatch` (`PROMPT.txt` copied to clipboard, visible on Main Menu & Dashboard `D`) -> exit Option 7 -> re-enter Option 7 -> verify **instant (<50 ms) Fast-Path** -> `Collect & Apply` -> `Undo`.
   - Test grouped `DUPLICATE_PAIR` batch resolution + `Undo` restoration.
   - Open Desktop `BundleIntegrityDialog` in Dark & Light modes -> verify Scan does NOT auto-open Chrome, `Open HTML Report` works on click, `Global Auto Repair` modal is properly themed with `<Escape>` close and modal grab restore, and `Revert Auto-Wrap` works on unlocked `Auto/Misora` overlap files.

---

## 7. Open Questions Requiring Owner Decision Before Coding

> [!IMPORTANT]
> Please confirm these 4 quick decisions before Phase 1 execution begins:

1. **Git Base (`703bd858` vs `82586e47`):** Local `D:\Misora-Editor` `main` has 2 unpushed commits (`01a77e6a` English translation + `AGENTS.md`, `703bd858` symbol index). Should implementation build on top of `703bd858` (preserving those two commits), or target `origin/main @ 82586e47` directly? *(Recommended: build on `703bd858` or squash into the Phase 1–2 branch.)*
2. **Release Version (`v1.6.11` vs `v1.7.0`):** Under `DEC-31`, sequential code merges advance `+1` (`v1.6.11`). Do you want this redesign cut as **`v1.6.11`** *(Recommended)* or bumped to **`v1.7.0`** as a minor milestone?
3. **HTML Auto-Open Behavior in CLI Option 7:** In Desktop GUI, Scan will **never** auto-open Chrome (`auto=False`, explicit `Open HTML Report` button). In CLI Option 7, should finishing a scan **also** default to `auto=False` (printing the report path and offering `[R] Open HTML Report` in the hub so Chrome never steals terminal focus), or keep auto-opening Chrome unless `--no-open` is passed? *(Recommended: `auto=False` by default — open on `[R]` keypress so terminal focus is never stolen!)*
4. **`DUPLICATE_PAIR` Default Label for `Auto/Misora vs Legacy_Global`:** Do you want the batch prompt to offer both choices neutrally (*Keep `Auto/Misora` & archive `Legacy_Global`* vs *Keep `Legacy_Global` & archive `Auto/Misora`*), or highlight *Keep `Auto/Misora`* as `(Recommended)`? *(Recommended: highlight Keep `Auto/Misora` as `(Recommended)` ONLY when the `Auto/Misora` copy has 0 untranslated JP and 0 hazards, otherwise show neutrally.)*
