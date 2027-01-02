# Misora Installation Integrity & Global Repair — Complete UX & Architecture Redesign (Rev 5 · Deep Forensic Audit & System Blueprint)

- **Date:** 2027-01-02
- **Author:** Lead Web AI (deep line-by-line code audit & end-to-end UX/architecture blueprint for Smart Agent critique and finalization)
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 82586e47ed175747daddc8e3086d695ff18ffece`)
- **Status:** `PLANNING / READY FOR SMART AGENT CRITIQUE` — grants no coding, commit, or merge authority.
- **Supersedes:** `Misora/Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md` (Indonesian Rev 3 draft that led to leaked UI strings, two-brain status contradictions, and a shadow pipeline).

---

## 1. Executive Reality Check — Why `8d9bd2d3` + `82586e47` Failed in Production

Immediately after `v1.6.10` (`PR #87`) shipped clean, two large unreviewed commits (`8d9bd2d3` `+4,527/-52` and `82586e47` `+1,828/-103`, totaling **+6,355 LOC across 8 new modules**) were pushed directly to `main` with:
- **Zero dedicated unit tests** for all 8 new modules (`global_reference.py`, `regional_integrity.py`, `regional_merge.py`, `voice_evidence.py`, `repair_plan.py`, `repair_session.py`, `repair_state.py`, `repair_story.py`).
- **Hardcoded Indonesian strings** across CLI menus, Desktop GUI dialogs, and HTML reports.
- **A parallel shadow Auto Story pipeline (`RepairJobs/` + `global_repair/`)** completely disconnected from `story.bat` Main Menu, HTML Dashboard (`D`), `Watch Live` (`W`), `Collect & Apply` (`2`), `Undo` (`3`), `Retry Isolated` (`6`), `Manage Active Run` (`9`), and `Delete / Reset` (`11`).
- **Mathematical proof from the owner's live `3,019`-file scan (`TruthVersion 10072000`) that ~90% of reported "problems" are false alarms:**
  - `bundle_integrity` (`= 3,019`): `OK=168`, `GLOBAL_OK=5`, `REGIONAL_DIFFERENCE=2341`, `HEALTH_ISSUE=147` (only `86` revertable), `DUPLICATE_CONFLICT=96`, `MISSING_CONTENT=19`, `CONTENT_WARNING=4`, `REVIEW=239`.
  - `Origins` (`= 3,019`): `Global=2713`, `JP-compatible=257`, `JP layout / Global overlap=48`, `Unknown=1`; **`protected=2763`** (`2713 + 48 + 1 + 1`, leaving only `256` non-protected files).
  - `repair_plan` (`= 3,019`): `Healthy=688`, `Review=2320`, `Translate=6`, `Empty=4`, `Replace=1`; `Compare & Resolve · Export/Pratinjau = 1963`; `AUDIO_UNVERIFIED = 2608`.
  - Notice the exact arithmetic:
    - `3,019 paths - 2,971 groups = 48` extra paths -> `DUPLICATE_CONFLICT = 96` is **exact 48 duplicate pairs** (matching `JP layout / Global overlap = 48` — verify on disk whether `Legacy_Global/` is actively shadowing `Auto/Misora/` under `PrincessRedirector` priority!).
    - `147 HEALTH_ISSUE - 86 revertable = 61` locked files -> explained by `48` falsely protected `Auto/Misora/` JP-layout overlaps + untouched `Global` bundles misclassified before `GLOBAL_OK`/`REGIONAL_DIFFERENCE`.
    - `4 + 96 + 147 + 19 + 239 = 505` -> dumped into a flat 1-by-1 list, while `2,320` files are falsely dumped into `Review` and `1,963` into non-functional `Compare & Resolve · Export/Pratinjau`.

---

## 2. Complete Forensic Defect Registry (20 Verified Bugs & UX Failures at `main @ 82586e47`)

### P0 — Data Integrity, Crashes & Broken Architecture

| ID | Verified Location | Concrete Bug / Architectural Failure |
|---|---|---|
| **BUG-01** | `core/repair_session.py:151,214` | **Silent overwrite on duplicate episodes (`self.by_key` & HTML `anchors`).** Keying by `family/sid` silently drops the first file of every duplicate pair (`48` files lost from session lookup while `len(decisions) == 3,019`). |
| **BUG-02** | `core/repair_state.py:24-36`, `core/story_workflow.py:472` | **Unwrapped `records()` can brick the entire `story.bat` Main Menu.** `folder()` hashes `str(resources).casefold()`, but `records()` checks `r["root"] != str(resources)` **case-sensitively** and raises `ValueError` directly inside `Library.scan()` (`exclusions()`). One corrupt `.json` or Windows drive-letter case difference (`c:\` vs `C:\`) crashes startup across all 3 families. |
| **BUG-03** | `core/repair_story.py:16-134`, `core/story_reset.py`, `core/story_dashboard.py`, `core/story_launcher.py` | **Isolated Shadow Auto Story Pipeline + 3,019-File Rescan Tax.** `RepairJobs/` and `global_repair/` are completely invisible to Main Menu (`Active Runs`), Dashboard (`D`), `Watch Live` (`W`), `Collect & Apply` (`2`), `Undo` (`3`), `Retry` (`6`), `Manage Run` (`9`), and `Reset` (`11` — `story_reset.py` has zero awareness of `RepairJobs/`, `global_repair/`, `IntegrityReports/`, `repair_reviews/`, or `verified_no_text`). Users must **rescan all 3,019 bundles** just to dispatch, collect, recover, or undo a 1-episode repair job. Furthermore, `RepairJobs` emit **no `PROMPT.txt`**, **no clipboard copy**, opaque 24-hex filenames (`<sha24>.json`), stripped `meta`/`arc_overview` context, and an undocumented `.results.zip` path separate from the main ZIP inbox. |
| **BUG-04** | `core/repair_story.py:317`, `core/repair_state.py:209-247` | **QC slot-index crash & Wave 0 `youagain` spacing bypass.** In `collect()`, `address = list(r["parts"])[int(issue.slot)-1]` throws `ValueError` or pops the wrong final entry (`[-1]`) on episode/box-level or non-numeric `issue.slot`. In `repair_state.install()`, patched ADV bundles are written directly via `regional_merge.stage_values()` bypassing Wave 0's `needs_inter_segment_space` (`youagain`) guard! |

### P1 — Core Classification Defects, UX Collapse & Wave 5 Regressions

| ID | Verified Location | Concrete Bug / UX Defect |
|---|---|---|
| **BUG-05** | `core/global_reference.py:44-51` | **False lockout of `Auto/Misora/` JP-layout translations.** `protect()` returns `True` whenever `item.global_sha` exists and `sha != cdn_sha`. Every translated JP bundle has `sha != cdn_sha`, locking all `48` `JP layout / Global overlap` translations out of `Revert Auto-Wrap`, `Container Repair`, and `TranslationInspectorDialog`. |
| **BUG-06** | `core/bundle_integrity.py:356-375` | **`HEALTH_ISSUE` evaluated before `GLOBAL_OK` / `REGIONAL_DIFFERENCE`.** Untouched official Global bundles whose English linebreaks differ from JP CDN are misclassified as `HEALTH_ISSUE` and then blocked from revert by `protected=True`. |
| **BUG-07** | `core/regional_integrity.py:97,140,156,163` | **`239` untouched Official Global binaries falsely flagged `REVIEW` for benign official Cygames script quirks.** Any official Global bundle containing a repeated voice cue, legacy `cmd 35` (`SHAKE_TEXT`), unbound VO, or a single JP speaker nameplate triggers `review = True` -> `REVIEW`, even though it is an untouched verified official English release with zero defects. |
| **BUG-08** | `core/repair_plan.py:15-34,137` | **Untouched JP CDN lines with Latin loanwords (`OK`, `HP`, `MP`, `VS`, `A`) rejected into `Review`.** `language()` labels them `"mixed"` and `_select_parts()` insists `language(text) == "JP"` *even when `text == source[offset]`* (100% untouched original CDN text). Short 1-word English lines (`"Huh?"`, `"Sure!"`, `"Master!"`) and accented/symbol lines (`é`, `★`, `♥`) are also misclassified as `"uncertain"`. |
| **BUG-09** | `core/repair_plan.py:155-238`, `core/repair_session.py:165-169` | **False-alarm `Review (2,320)` + impossible `Compare & Resolve · Export/Pratinjau (1,963)` + double parsing.** `assess()` re-parses all 3,019 bundles and runs `preview_merge()` on healthy 100%-English official Global files; `d.review` is populated even for blockers that `review.json` can NEVER solve (`repeated cues`, `AUDIO_UNVERIFIED`, `disabled rows`); `Pratinjau (1963)` is shown when `0` JSON files exist on disk (clicking it crashes with `FileNotFoundError`), and clicking `Export` twice crashes with `FileExistsError` (`overwrite=False`). |
| **BUG-10** | `ui/dialogs/bundle_audit_common.py:51-58,554-638` | **Desktop thread-safety race, unsolicited browser popup, Wave 5 `acquire_modal()` regression & detached-row reservation gap.** Desktop `Scan` runs `Session(..., auto=True)` on the worker thread, popping Chrome open on every GUI scan; `global_repair` mutates UI-owned `self.repair_session` off-thread; `_global_repair()` uses raw `dialog.grab_set()` without `ui/modal_grab.py:acquire_modal()`, `safe_grab_release()`, `<Escape>`, or `WM_DELETE_WINDOW`; detached episodes have empty `rows=()` bypassing open-tab reservation. |
| **BUG-11** | `ui/dialogs/bundle_integrity_dialog.py:35-44` | **Wave 5 `glued_multiseg_boxes` (`youagain`) regression.** Commit `82586e47` deleted `HEALTH_ISSUE` and `boxes missing spaces` counters from `BundleIntegrityDialog.counts()`. |
| **BUG-12** | `core/repair_session.py`, `core/repair_plan.py`, `ui/dialogs/bundle_audit_common.py`, `AGENTS.md` | **Indonesian language leakage across CLI, Desktop GUI, and HTML reports** + missing explicit English-only policy in `AGENTS.md`. |
| **BUG-13** | `core/story_launcher.py:2225-2285`, `core/repair_session.py:345-392` | **Stacked 2-layer menu, 4x full-3,019 rescan bounce loop, 3-hop bureaucracy & passive noise domination.** Returning from `Session.cli()` triggers an outer rescan of all 3,019 bundles and reprints banners; replacing + queueing + dispatching 1 JP-only Global file takes 3 separate menu hops; `Audio diagnostics (2608)` and `Compare regional differences (2341)` clutter primary choices. |
| **BUG-14** | `tests/` | **Zero automated unit tests** for all 8 new modules (`global_reference.py`, `regional_integrity.py`, `regional_merge.py`, `voice_evidence.py`, `repair_plan.py`, `repair_session.py`, `repair_state.py`, `repair_story.py`). |

### P2 — Usability, Performance, & Repo Hygiene

| ID | Verified Location | Concrete Bug / UX Defect |
|---|---|---|
| **BUG-15** | `core/story_launcher.py:1777-1828`, `core/bundle_integrity.py` | **No grouped duplicate resolution (`96` paths = 48 pairs).** Dumped into a flat 504-item 1-by-1 browser with no side-by-side comparison, no `PrincessRedirector` shadowing warning (`Legacy_Global` overriding `Auto/Misora`), and no safe batch archive (`.bak` + Undo). |
| **BUG-16** | `core/repair_session.py:194-253` | **Bloated, slow, unreadable HTML report.** Prints raw Python dict (`{'Healthy': 688, ...}`) in header; sorts `Healthy` cards to top; embeds 30 `<pre>` cells + entire per-slot `mapping` JSON dump for all 3,019 files (tens of MB of DOM); non-CSP inline `<script>`; rewrites both multi-MB HTML files on every single action. |
| **BUG-17** | `core/repair_session.py:368-378` | **Late CLI input validation.** Invalid transport `via` (typo) is only rejected *after* user confirms `[y/N]` and acquires the lock; no clear prompt for `[A] All` vs specific IDs. |
| **BUG-18** | `core/repair_story.py:290`, `core/repair_state.py:153` | **Over-strict line-break rejection & stripped narrative context.** `BREAK.search(text)` rejects any translation containing a break even where valid; `meta` and `arc_overview` are stripped from repair packets, lowering translation quality. |
| **BUG-19** | `core/story_launcher.py` (Option 7 vs Option 8), `ui/dialogs/translation_inspector_dialog.py` | **Option 7 / Option 8 overlap & lockout.** Option 7 re-runs `translation_inspector` classification while Option 8's Desktop dialog still inherits `BUG-05` (`protected=True` locks out `Auto/Misora/` overlaps). |
| **BUG-20** | `core/story_dispatch.py`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | **Latent `F821` (`note`)** in `story_dispatch.py` and stale N-4 symbol index missing all 8 new modules on `main @ 82586e47`. |

---

## 3. Target System & UX Architecture — Clean, Fast, Human-Centered

### Pillar 1 — Fast Path for Active Repair Jobs (Zero 3,019-File Scan Tax)
- **Instant Repair Job Inspection (<50 ms):** Reading `global_repair/*.json` does NOT require scanning 3,019 bundles!
  - Surface a compact 1-line indicator on `story.bat` Main Menu whenever active/pending/undoable repair jobs exist (e.g., `Repair Jobs: 1 Pending · 0 Running · 0 Ready (Option 7 -> Manage Repair Jobs)`).
  - Entering **Option 7** shows a lightweight entry choice when active repair jobs exist:
    - `1. Manage Active Repair Jobs (1 pending — instant, no scan)` -> Dispatch / Collect & Apply / Recover / Undo / Open Job Folder immediately!
    - `2. Run Full Integrity Scan (All / ADV / LipSync / Movie)`
  - When no active repair jobs exist, Option 7 goes straight to family scope -> single-pass scan -> unified hub.
- **First-Class Job UX (`RepairJobs` Parity):**
  - Emit a proper `PROMPT.txt` (with auto-clipboard copy on Windows, matching normal `story.bat`), human-readable packet filenames (`<family>_<sid>.json` instead of opaque 24-hex hashes), preserved Box 0 `meta` context where safe, clear ZIP inbox path instructions, and visibility in `core/story_dashboard.py` & `core/story_reset.py`.

### Pillar 2 — Single-Pass Provenance & 4-Tier Triage Engine (100% Reconciled)
- **One Scan, One Snapshot (Keyed by Canonical `Path`):** Parse each installed bundle **once** (no double parse between `bundle_integrity` and `repair_plan`). Store per-file records keyed by normalized physical `Path`, plus a separate `duplicate_groups: dict[tuple[str, str], tuple[Record, ...]]` keyed by `(family, sid)` so zero files are ever overwritten (**fixes BUG-01 & BUG-09**).
- **4-Way File Provenance (Fixes BUG-05, BUG-06, BUG-07):**
  1. **`OFFICIAL_GLOBAL`** (`item.global_sha` exists and `view.sha == item.global_sha`):
     - Protected from JP container overwrite & auto-wrap revert; **NEVER** tagged `HEALTH_ISSUE`.
     - Benign official Cygames quirks (repeated cues, legacy `cmd 35`, JP nameplates, unbound VO) are recorded as passive diagnostics—**NEVER** promoting an untouched 100%-English `OFFICIAL_GLOBAL` binary to `REVIEW` or running `preview_merge()`.
     - Actionable **only** if: `VERIFIED_NO_TEXT` (0 text on G/L/J), `JP_ONLY_GLOBAL` (0 English on G/L while J has text), `MISSING_CONTENT` (proven empty aligned slot), or genuine `UNTRANSLATED_JP` dialogue/subtitle slots.
  2. **`GLOBAL_DERIVATIVE`** (under `Legacy_Global/` with `sha != global_sha`, OR `item.global_sha` exists and `view.layout != jp.layout`):
     - Protected from blind JP container overwrite; checked for untranslated JP, missing content, or hazards.
  3. **`JP_TRANSLATION`** (outside `Legacy_Global/`, `sha != item.global_sha`, and `view.layout == jp.layout` — including all `48` `Auto/Misora/` overlap bundles):
     - **NOT Global-protected.** Fully eligible for `Revert Auto-Wrap`, `Auto-Rename`, `Container Repair`, and `TranslationInspector` recovery.
  4. **`UNCATALOGUED`** (no `item.global_sha`): standard JP integrity & auto-wrap rules.
- **Fixed Untouched-JP & Language Rules (Fixes BUG-08):**
  - If `text == source[offset]` (exact untouched JP CDN segment) and `japanese(text)` is True -> **always eligible JP**, even with ASCII loanwords (`OK`, `HP`, `MP`, `VS`, `A`).
  - Expand `language()` so ordinary short English (`"Huh?"`, `"Sure!"`, `"Master!"`, `"Right."`) and standard Unicode punctuation/symbols (`é`, `★`, `☆`, `♥`, `♪`, `~`) are never misclassified as `"uncertain"`.
- **Canonical 4-Tier Single-Bucket Taxonomy (`Sum(All Buckets) == Total Physical Files`):**
  1. **Tier 1 · Safe Auto-Fix (1-Click Batch, `.bak` per file):**
     - `AUTO_WRAP` (ADV soft-wrap, verified PA-04 splits, illegal breaks, glued multi-seg `youagain` — now including eligible `Auto/Misora/` overlaps!)
     - `MISNAMED` (Auto-Rename to canonical name)
     - `CONTAINER_REPAIR` (Non-Global aligned container rebuild vs CDN)
     - `VERIFIED_NO_TEXT` (Proven zero displayable text on G, L, AND J -> backup + remove + persist `verified_no_text` proof + Undo)
  2. **Tier 2 · Translation Queue (1-Flow Batch -> 1 Combined Job):**
     - `JP_ONLY_GLOBAL` (Detach + `.bak` + immediate `"Queue detached episode(s) to Auto Story now? [Y/n]"` + optional immediate Dispatch)
     - `UNTRANSLATED_JP` (Queue verified JP segments + immediate `[1] Dispatch Now | [2] Queue for Later | [0] Cancel`)
  3. **Tier 3 · Grouped Decisions (Zero 1,963-Item Noise Wall):**
     - `DUPLICATE_PAIR` (Grouped by `(family, sid)` into pairs, sub-classified into: `Byte-Identical`, `Auto/Misora vs Legacy_Global [Shadowed!]`, and `Ambiguous`; safe batch archive-to-`.bak` + Undo receipt for clear patterns, pair-by-pair for ambiguous)
     - `NEEDS_REVIEW` (**ONLY real defects**, sub-grouped by cause: `Missing CDN` with 1-click `Sync Missing CDN`, `Corrupt / Parse Error`, `Content Hazard`, `Missing Content`, and `Genuine Mapping Conflict` — `Export JSON` lives strictly here, `Preview / Apply JSON` appears **only** when an exported JSON exists on disk, and `Export` safely overwrites or updates its own stale template)
  4. **Tier 4 · Healthy & Passive Info (Hidden from Action Menu):**
     - `HEALTHY` (`OK` + `GLOBAL_OK` + clean `REGIONAL_DIFFERENCE`) -> 1-line green summary.
     - `AUDIO_UNVERIFIED` -> 1-line passive footnote (`Local voice banks absent — voice check skipped; not an error`).

### Pillar 3 — Unified Flat CLI Hub & Parity Desktop GUI (100% English)
- **CLI Option 7 (One Flat Hub):**
  - Eliminates nested `Session.cli()` inside `installed_tools()`, eliminates the 4x full-rescan bounce loop, omits all `0`-count buckets, defaults batch selection to `[A] All (default) | [S] Select IDs | [0] Cancel` + explicit `[y/N]` confirmation, validates `via` upfront, and refreshes only affected paths (or rescans once cleanly when needed).
- **Desktop `BundleIntegrityDialog` (`bundle_audit_common.py`, `bundle_integrity_dialog.py`):**
  - `auto=False` on Scan (never pops Chrome open automatically; provide explicit `Open HTML Report` & `Open Technical Log` buttons).
  - Immutable snapshot returned from worker -> UI thread (zero cross-thread mutation).
  - Default filter = `Actionable`; restore `HEALTH_ISSUE` & `glued_multiseg_boxes` counters in `counts()`.
  - 100% English dialogs using `ui/modal_grab.py:acquire_modal()`, `safe_grab_release()`, `<Escape>`, and `WM_DELETE_WINDOW`.
  - Clean open-tab reservation even for detached/duplicate episodes.

### Pillar 4 — Fast, Lightweight, Action-First HTML Reports
- **`integrity_report.html` (User Decision View — 100% English, CSP-Safe):**
  - KPI header bar with clickable bucket pills (`Actionable` active by default) — **zero** raw Python dicts (`{'Healthy': ...}`).
  - **Actionable items rendered as clean, compact cards** (priority order: `Needs Review` -> `Auto-Wrap` -> `Duplicate Pairs` -> `JP-Only Global` -> `Untranslated JP` -> `Verified No-Text`) showing verdict, concise 3-column `Global | Installed | JP` counts, recommended action, and `Technical Log →` anchor. Duplicate episodes render as **paired side-by-side cards**.
  - **Zero raw `<pre>` JSON dumps** in `integrity_report.html`; `Healthy / Regional Info` rendered as a compact collapsible index/table (or summary-only unless expanded) so a 3,019-file report loads instantaneously in Chrome instead of creating tens of MB of DOM bloat!
  - Strict HTML escaping, zero inline `style=` / `on*=` attributes.
- **`integrity_log.html` (Full Technical Audit View):**
  - Session metadata (`TruthVersion`, manifest, timestamp, revision), action timeline with back-links, full SHA-256 digests, audio diagnostics, and structured JSON technical evidence per physical path.

### Pillar 5 — Lifecycle Resilience, `Reset` Integration, Governance & Test Coverage
- **Bulletproof Journal Loading (`core/repair_state.py` — Fixes BUG-02):** Case-normalized root comparison matching `folder()`, plus graceful per-file warning isolation inside `exclusions()` so a corrupt repair journal can never crash `story.bat` startup.
- **Wave 0 `youagain` Spacing Guard (`core/repair_state.py` — Fixes BUG-04):** Apply `needs_inter_segment_space` check/guard on patched multi-segment ADV boxes and handle non-numeric/box-level QC findings safely in `repair_story.collect()`.
- **`story_reset.py` Integration (`Fixes BUG-03`):** Recognize `RepairJobs/`, `global_repair/`, `IntegrityReports/`, `repair_reviews/`, and `verified_no_text` cleanly (no false unexpected-anomaly errors; explicit reset/cleanup scope).
- **English-Only Governance Lock (`AGENTS.md` — Fixes BUG-12):** Add one crisp rule requiring English across all source code, UI/CLI strings, HTML reports, commit messages, and documentation (staying `<= 8,192 B`).
- **Focused Automated Test Suite (`Fixes BUG-14 & BUG-20`):** Add lean pure-headless tests covering all 8 new modules & `BUG-01..BUG-19` (including an automated guard rejecting leaked Indonesian UI strings in `core/repair_*.py` & `ui/dialogs/bundle_*.py`), fix `story_dispatch.py` `F821`, and refresh N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md` in a separate commit.

---

## 4. Recommended Implementation Phases (Lean & Reviewable)

1. **Phase 1 — Core Engine, Provenance, Safety & Lifecycle (`core/`):**
   - Fix `BUG-01..BUG-08`, `BUG-18`, `BUG-20` (`global_reference.py`, `bundle_integrity.py`, `regional_integrity.py`, `repair_plan.py`, `repair_state.py`, `repair_story.py`, `story_reset.py`, `story_dispatch.py`).
   - Introduce single-pass `IntegritySnapshot` + canonical 4-tier triage + transactional grouped duplicate resolver (`.bak` + Undo receipt) + fast-path active repair journal loader (<50 ms).
2. **Phase 2 — Unified English UX (CLI Hub, Desktop Dialogs & Fast HTML Reports):**
   - Replace 2-layer Option 7 menu in `story_launcher.py` + `repair_session.py` with the single flat English hub + Main Menu active-repair summary + `PROMPT.txt`/clipboard parity.
   - Fix Desktop `BundleIntegrityDialog` & `TranslationInspectorDialog` (`BUG-10`, `BUG-11`, `BUG-12`, `BUG-19`).
   - Redesign `integrity_report.html` + `integrity_log.html` (`BUG-16`).
   - Add English-only policy to `AGENTS.md` and lean headless regression suite (`BUG-14`).
3. **Phase 3 — Consolidated Gate & Delivery:**
   - Full Tier 2 (`tests.run_tier --tier 2`), live disposable Windows CLI/Tk/Chrome verification, docs sync, N-4 symbol index commit, and PR (`v1.6.11` or `v1.7.0` per owner decision).

---

## 5. Questions for Smart Agent Critique (`Plan` Mode)

1. **Keep vs Simplify `regional_merge.py` / `repair_*.py`:** Should we keep `repair_plan.py` + `repair_session.py` as streamlined modules around one shared `IntegritySnapshot`, or consolidate overlapping code in `bundle_integrity.py` + `repair_plan.py` to permanently eliminate two-brain drift?
2. **`RepairJobs` vs Main `exchange/` Integration:** Is it cleaner to keep `RepairJobs/` isolated on disk while surfacing it in Main Menu / Dashboard / Option 7 fast-path / `story_reset.py`, OR unify its packet/dashboard format directly with `story_dashboard.py`?
3. **Exact Empirical Check on the Owner's Live Ratios:** Verify on live `core/bundle_integrity.py` + `core/regional_integrity.py` whether fixing `BUG-05`, `BUG-06`, `BUG-07`, and `BUG-09` cleanly collapses `2,320 Review` + `239 REVIEW` + `61 locked HEALTH_ISSUE` down to strictly genuine actionable files without missing real untranslated JP or `MISSING_CONTENT`.
4. **Duplicate Resolution Policy:** Confirm the exact backup + Undo receipt schema for `DUPLICATE_PAIR` (`Byte-Identical`, `Auto/Misora vs Legacy_Global`, `Ambiguous`) and how `PrincessRedirector` folder priority shadowing should be displayed.
5. **Version & Scope Cut:** Should this ship as `v1.6.11` (post-`v1.6.10` stabilization/UX overhaul) or `v1.7.0`?
