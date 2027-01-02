# Misora Installation Integrity & Global Repair — Complete UX & Architecture Redesign (Rev 4 · Forensic Bug & UX Specification)

- **Date:** 2027-01-02
- **Author:** Lead Web AI (line-by-line code audit & UX architecture blueprint for Smart Agent verification, critique, and finalization)
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 82586e47ed175747daddc8e3086d695ff18ffece`)
- **Status:** `PLANNING / READY FOR SMART AGENT CRITIQUE` — grants no coding, commit, or merge authority.
- **Supersedes:** `Misora/Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md` (Indonesian Rev 3 draft that introduced leaked strings, dual classifiers, and a 1-by-1 review maze).

---

## 1. Forensic Bug & UX Audit (13 Verified Defects at `main @ 82586e47`)

Every item below was verified directly against `8d9bd2d3`, `82586e47`, and the owner's live `3,019`-file / `2,971`-episode scan (`TruthVersion 10072000`):
- `bundle_integrity` totals (`= 3,019`): `OK=168`, `GLOBAL_OK=5`, `REGIONAL_DIFFERENCE=2341`, `HEALTH_ISSUE=147` (only `86` revertable), `DUPLICATE_CONFLICT=96`, `MISSING_CONTENT=19`, `CONTENT_WARNING=4`, `REVIEW=239`.
- `Origins` totals (`= 3,019`): `Global=2713`, `JP-compatible=257`, `JP layout / Global overlap=48`, `Unknown=1`; **`protected=2763`** (`2713 + 48 + 1 + 1`).
- `repair_plan` totals (`= 3,019`): `Healthy=688`, `Review=2320`, `Translate=6`, `Empty=4`, `Replace=1`; `Compare & Resolve · Export/Pratinjau = 1963`.

| ID | Sev | Verified Location | Concrete Bug / UX Defect | Impact Observed / Mechanism |
|---|---|---|---|---|
| **BUG-01** | **P0** | `core/repair_session.py:151,214` | **`self.by_key` & `anchors` collide on duplicate `family/sid` keys** (`{d.key: d for d in self.decisions}`). | With `96` duplicate paths (~48 pairs), the second path **silently overwrites** the first in `self.by_key` and HTML `anchors`, dropping 48 files from session lookup while `len(self.decisions) == 3019`. |
| **BUG-02** | **P0** | `core/repair_state.py:24-36`, `core/story_workflow.py:472` | **Unwrapped `records()` bricks `story.bat` Main Menu on corrupt journal or Windows drive-letter case drift.** | `folder()` hashes `str(resources).casefold()`, but `records()` compares `r["root"] != str(resources)` **case-sensitively** and raises `ValueError` directly inside `Library.scan()` (`exclusions()`). One bad `.json` or `c:\` vs `C:\` crashes the entire Story CLI. |
| **BUG-03** | **P1** | `core/global_reference.py:44-51` | **Over-broad `protect()` locks out all `Auto/Misora/` JP-layout translations whose ID existed in Global.** | `protect()` returns `True` whenever `item.global_sha` exists and `sha != cdn_sha`. Every translated JP bundle has `sha != cdn_sha`, falsely locking all `48` `JP layout / Global overlap` files out of `Revert Auto-Wrap`, `Container Repair`, and `TranslationInspectorDialog`. |
| **BUG-04** | **P1** | `core/bundle_integrity.py:356-375` | **`HEALTH_ISSUE` runs before `GLOBAL_OK`/`REGIONAL_DIFFERENCE`.** | Untouched official Global bundles whose English wraps differently from JP get flagged `HEALTH_ISSUE`, then blocked from `can_revert_wrap` by `protected=True` (causing the `147 HEALTH_ISSUE` vs `86` batch-revertable split). |
| **BUG-05** | **P1** | `core/repair_plan.py:15-34,137` | **Untouched JP CDN lines with Latin loanwords (`OK`, `HP`, `VS`, `MP`, `A`) crash `_select_parts()` into `Review`.** | `language()` returns `"mixed"` for any JP line containing an ASCII word; `_select_parts()` requires `language(text) == "JP"` **even when `text == source[offset]`** (100% untouched original CDN text), falsely rejecting valid JP episodes into `Review`! Also, single-word English or non-ASCII symbols (`★`, `♥`, `é`) are misclassified as `"uncertain"`. |
| **BUG-06** | **P1** | `core/repair_plan.py:155-238`, `core/repair_session.py:165` | **False-alarm `Review (2,320)` & ghost `Compare & Resolve · Export/Pratinjau (1,963)` + double parsing.** | `assess()` re-parses all `3,019` bundles a second time and runs `preview_merge()` on untouched 100%-English `OFFICIAL_GLOBAL` files. Normal Global-vs-JP structural drift triggers `preview.blocked` -> dumps `1,963` healthy files into Export **and** `Pratinjau` (even when `0` review JSONs exist on disk -> clicking `Pratinjau` fails with `FileNotFoundError`!). |
| **BUG-07** | **P1** | `ui/dialogs/bundle_audit_common.py:51-58,554-638` | **Desktop thread-safety race, unsolicited browser popup on Scan, and Wave 5 `acquire_modal()` regression.** | Desktop `scan` instantiates `Session(..., auto=True)` on the **worker thread**, unexpectedly popping Chrome open on every GUI scan. `global_repair` mutates `self.repair_session` in-place on the worker thread. `_global_repair()` uses raw `dialog.grab_set()` without `ui/modal_grab.py:acquire_modal()`, `safe_grab_release()`, `<Escape>`, or `WM_DELETE_WINDOW`. |
| **BUG-08** | **P1** | `ui/dialogs/bundle_integrity_dialog.py:35-44` | **Wave 5 `glued_multiseg_boxes` (`youagain`) regression.** | Commit `82586e47` deleted the `HEALTH_ISSUE` and `glued_multiseg_boxes` (`boxes missing spaces`) counters from `BundleIntegrityDialog.counts()`, hiding Wave 0/5 live-game defect visibility in Desktop GUI. |
| **BUG-09** | **P1** | `core/repair_session.py`, `core/repair_plan.py`, `ui/dialogs/bundle_audit_common.py`, `AGENTS.md` | **Indonesian language leakage across CLI, Desktop GUI, and HTML reports + missing English-only rule.** | Hardcoded Indonesian strings (`Integritas instalasi`, `Buang Global & gunakan CDN`, `Bukti teknis`, `Pilih semua`, `Lanjutkan…`, `Nanti`, etc.) mixed with English labels; `AGENTS.md` has no English-only policy. |
| **BUG-10** | **P1** | `core/story_launcher.py:2225-2285`, `core/repair_session.py:345-392` | **Stacked 2-layer menu, 4x redundant full-3,019 rescan loop, 3-hop bureaucracy, and passive noise menus.** | Exiting `Session.cli()` bounces back to the outer loop and rescans all `3,019` bundles again (4 full parses for 1 action + duplicate banner print). Replacing 1 JP-only file & dispatching takes 3 separate menu hops. `Audio diagnostics (2608)` and `Compare regional differences (2341)` clutter top-level actions. |
| **BUG-11** | **P2** | `core/story_launcher.py:1777-1828`, `core/bundle_integrity.py` | **No grouped resolution for `DUPLICATE_CONFLICT` (`96` paths = 48 pairs).** | Dumped into a flat 504-item 50-per-page browser forcing 1-by-1 manual inspection instead of grouped `(family, sid)` pairs with safe pattern-based batch actions + `.bak`/Undo. |
| **BUG-12** | **P2** | `core/repair_session.py:194-253` | **Unreadable, slow, non-CSP HTML report with raw Python dict & `<pre>` JSON dumps.** | Header prints raw Python `{'Healthy': 688, ...}`; cards sort alphabetically so `Healthy` floods the top; every file renders a 10-row `<pre>` table + raw JSON dump; missing strict CSP hygiene; invalid `via` input in CLI is only rejected after confirmation. |
| **BUG-13** | **P2** | `core/story_dispatch.py`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | **Latent `F821` (`note`) lint issue & stale N-4 symbol index.** | Commit `82586e47` pushed 8 new modules (`core/repair_*.py`, `core/global_reference.py`, `core/regional_*.py`, `core/voice_evidence.py`) directly to `main` without regenerating `docs/architecture/MISORA_SYMBOL_INDEX.md`. |

---

## 2. Canonical Provenance & Single-Pass Triage Architecture

Eliminate the split-brain double-scan (`check_integrity` + `repair_plan.assess` re-parsing the same 3,019 bundles) by adopting **one shared immutable scan snapshot** keyed by canonical physical path (`Path`), with episode-level grouping kept explicitly separate from physical-file identity (fixing **BUG-01** and **BUG-06**):

### A. 4-Way File Provenance (Fixes BUG-03 & BUG-04)

| Provenance | Exact Rule | Protection & Eligibility |
|---|---|---|
| **`OFFICIAL_GLOBAL`** | `item.global_sha` exists and `view.sha == item.global_sha` (untouched official Global binary) | Protected from JP container overwrite & auto-wrap revert; **NEVER** tagged `HEALTH_ISSUE`; bypasses `preview_merge()` when 100% English with zero defects |
| **`GLOBAL_DERIVATIVE`** | Inside `Legacy_Global/` (`sha != global_sha`), OR `item.global_sha` exists and `view.layout != jp.layout` (Global-layout local edit) | Protected from blind JP container overwrite; inspected for untranslated JP, `MISSING_CONTENT`, and hazards |
| **`JP_TRANSLATION`** | Outside `Legacy_Global/`, `sha != item.global_sha`, and `view.layout == jp.layout` (e.g., all `48` `Auto/Misora/` JP-layout overlaps) | **NOT Global-protected.** Fully eligible for `Revert Auto-Wrap`, `Auto-Rename`, `Container Repair`, and `TranslationInspector` recovery |
| **`UNCATALOGUED`** | No `item.global_sha` (JP-only era episodes) | Standard JP integrity, auto-wrap revert, auto-rename, and container repair |

*(Duplicate paths, unreadable/corrupt containers, and catalog-error items remain safely protected from blind overwrites until resolved.)*

### B. Fixed Language & Untouched-JP Selection Rule (Fixes BUG-05)
- **Untouched CDN JP rule:** In `_select_parts()`, when `text == source[offset]` (byte-identical to the verified JP CDN source segment) AND `japanese(text)` is `True`, it is **ALWAYS** an eligible untouched JP segment—even if the JP source contains ASCII/Latin loanwords (`OK`, `HP`, `MP`, `VS`, `A`, `B`, `Guild`, etc.)! Reserve `"edited or inseparable mixed text"` strictly for cases where `text != source[offset]` (i.e., partial local edit mixed with remaining JP).
- **Improved display-text English classifier (`language()`):** Recognize common Latin/English words, punctuation, contractions, and accented Latin/symbol characters (`é`, `★`, `☆`, `♥`, `♪`, `~`, etc.) without false-classifying normal short English lines (`"Huh?"`, `"Sure!"`, `"Master!"`, `"Right."`) as `"uncertain"`.

### C. Canonical 4-Tier Single-Bucket Taxonomy (100% Reconciled)

Every scanned physical file maps to **EXACTLY ONE primary bucket** (`Sum(All Buckets) == Total Scanned Files`), while passive metadata (`regional_difference`, `audio_unverified`, `glued_multiseg_boxes`) attaches orthogonally without inflating problem counts:

| Tier | Bucket ID | Criteria | Batch Action & Safety |
|---|---|---|---|
| **Tier 1 · Safe Auto-Fix** | `AUTO_WRAP` | Non-duplicate, non-corrupt `JP_TRANSLATION` or `UNCATALOGUED` ADV with wrap, PA-04 split, illegal break, or glued multi-seg (`youagain`) | **1-click Batch** `Revert Auto-Wrap & Spacing` (`.bak` per file) |
| **Tier 1 · Safe Auto-Fix** | `MISNAMED` | Non-duplicate, non-protected bundle with non-canonical filename | **1-click Batch** `Auto-Rename` |
| **Tier 1 · Safe Auto-Fix** | `CONTAINER_REPAIR` | `JP_TRANSLATION` / `UNCATALOGUED` with non-target container drift (`can_repair`) | **1-click Batch** `Container Repair vs CDN` (`.bak` per file) |
| **Tier 1 · Safe Auto-Fix** | `VERIFIED_NO_TEXT` | Proven zero displayable text across G, L, AND verified JP CDN | **1-click Batch** `Remove & Remember` (`.bak` + `verified_no_text` proof + Undo) |
| **Tier 2 · Translation Queue** | `JP_ONLY_GLOBAL` | Official Global has zero useful English while JP CDN has translatable JP | **1-flow Batch** `Replace JP-Only Global` -> detach + `.bak` + immediate prompt `Queue to Auto Story now? [Y/n]` |
| **Tier 2 · Translation Queue** | `UNTRANSLATED_JP` | Valid installed file with verified untranslated JP segments safe to patch | **1-flow Batch** `Queue / Dispatch Untranslated JP` -> `[1] Dispatch Now | [2] Queue for Later` (1 combined job) |
| **Tier 3 · Grouped Decisions** | `DUPLICATE_PAIR` | `DUPLICATE_CONFLICT` grouped by `(family, sid)` into **pairs/groups**, sub-grouped into:<br>1. `Byte-Identical` (same SHA)<br>2. `Auto/Misora vs Legacy_Global` (clean translation vs legacy)<br>3. `Ambiguous / Other` | **Grouped Resolution:** Safe batch for `Byte-Identical` (keep canonical + `.bak`) and explicit batch policy for `Auto/Misora vs Legacy_Global` (keep chosen source + archive redundant copy to `.bak` + Undo receipt); pair-by-pair for `Ambiguous`. |
| **Tier 3 · Grouped Decisions** | `NEEDS_REVIEW` | **ONLY genuine unresolved defects**, sub-grouped by exact cause:<br>• `Missing CDN` (batch `Sync Missing CDN`)<br>• `Corrupt / Parse Error`<br>• `Content Hazard` (`CONTENT_WARNING`)<br>• `Missing Content (Blank)`<br>• `Genuine Mapping Conflict` (ONLY when untranslated JP / missing text is blocked by layout conflict) | **Grouped Inspector:** `Export Manual Mapping JSON` appears **only** inside `Genuine Mapping Conflict`; `Preview / Apply JSON` appears **only** when an exported JSON file actually exists on disk (zero ghost 1,963 menus!). |
| **Tier 4 · Healthy & Info** | `HEALTHY` | `OK`, `GLOBAL_OK`, and `REGIONAL_DIFFERENCE` (100%-English official Global with 0 untranslated JP, 0 `MISSING_CONTENT`, 0 hazards) | **Hidden from Action Menu** (1-line green summary; viewable via filter in Desktop & HTML). `AUDIO_UNVERIFIED` shown strictly as 1-line passive footnote. |

---

## 3. Unified UX Flows (CLI, Desktop GUI & HTML Reports — 100% English)

### A. CLI Option 7 — One Flat Hub, Zero Double-Bouncing, Zero Empty Buckets
- Single loop in `story_launcher.py` consuming the canonical `IntegritySnapshot` directly (NO nested `Session.cli()` inside `installed_tools()`, NO automatic outer-loop rescan on return, NO duplicate status banners — fixes **BUG-10**).
- Compact English header showing: `Scanned`, `Healthy`, `Actionable` (with exact per-bucket counts incl. `glued_multiseg_boxes` when > 0), 1-line passive `Info` (`Audio banks absent locally`), and report path.
- Flat numbered menu showing **ONLY non-empty buckets** (plus `Active Repair Jobs` when any exist, `R` to open HTML Report/Technical Log, `S` for explicit Rescan, `0` Back).
- Inside any batch action: display count + up to 10 sample IDs + impact, then `[A] All (default) | [S] Select specific IDs | [0] Cancel`, followed by explicit `[y/N]` confirmation. Validate `via` (`agent`/`zip`/`hybrid`/`web`) immediately before confirmation.
- For `Replace JP-Only Global` and `Queue Untranslated JP`: offer seamless 1-flow progression (`Detach -> Queue now? [Y/n] -> Dispatch now or Later?`) while keeping every destructive/network confirmation explicit.

### B. Desktop `BundleIntegrityDialog` — True Parity & Wave 5 Modal Discipline
- **Zero unsolicited browser popup on Scan:** Desktop `Scan` builds the HTML report quietly on disk (`auto=False`) and provides direct `Open HTML Report` / `Open Technical Log` buttons (fixes **BUG-07**).
- **Thread-safe snapshot handoff:** Worker returns an immutable new snapshot/session object to the UI thread in `_complete()` rather than mutating a live UI-owned session in-place (fixes **BUG-07**).
- **Restore Wave 5 `glued_multiseg_boxes` & `HEALTH_ISSUE` visibility** in `BundleIntegrityDialog.counts()` (fixes **BUG-08**).
- **Default filter = `Actionable`** with presets (`Actionable`, `Auto-Wrap`, `Duplicates`, `Translation Queue`, `Needs Review`, `Healthy`, `Regional Info`, `All`) and 100% English modals using **`ui/modal_grab.py:acquire_modal()`**, `safe_grab_release()`, `<Escape>`, and `WM_DELETE_WINDOW` (fixes **BUG-07**, **BUG-09**).
- **Option 8 (`TranslationInspectorDialog`) parity:** Inherits fixed 4-way provenance so `Auto/Misora/` JP-layout translations are no longer locked out (fixes **BUG-03**).

### C. HTML Reports (`integrity_report.html` & `integrity_log.html`) — Action-First & Fast
- **100% English**, zero raw Python dicts, zero Indonesian, strict HTML escaping, CSP-safe (no inline `style=` / `on*=` attributes).
- **`integrity_report.html` (User Decision View):**
  - Clean KPI summary strip with clickable bucket pills (**`Actionable`** active by default; `Healthy` / `Regional Info` filtered out until clicked).
  - Priority-sorted sections (`Needs Review` -> `Auto-Wrap` -> `Duplicates` -> `JP-Only Global` -> `Untranslated JP` -> `Verified No-Text`, then collapsed `Healthy`).
  - Compact human-readable episode cards (Bucket Badge, `family/sid`, relative path, plain-English verdict & recommended action, compact 3-column `Global | Installed | JP CDN` counts, and `Technical Log →` anchor). **No raw `<pre>` JSON dumps in the user report.**
  - Duplicate episodes rendered as **paired cards** (showing both paths side-by-side under one episode group — fixing **BUG-01** & **BUG-11**).
- **`integrity_log.html` (Technical Audit View):**
  - Session metadata (`TruthVersion`, manifest, timestamp, revision), chronological timeline with back-links to `integrity_report.html`, full SHA-256 digests (`G`/`L`/`J`), passive audio diagnostics, and raw structured JSON evidence per physical file path.

---

## 4. Resilience, Safety & Governance Invariants

1. **Bulletproof Journal Loading (`core/repair_state.py` — Fixes BUG-02):**
   - Compare `r["root"]` using normalized case-insensitive path identity on Windows (`os.path.normcase(os.path.normpath(...))`) matching `folder()`.
   - In `exclusions()` (called by `Library.scan()`), isolate corrupt/unreadable repair journals into explicit warnings rather than crashing `story.bat` startup; fail closed only on the affected SID.
2. **Transactional Duplicate Resolution (Fixes BUG-11):**
   - Archive every removed duplicate to `audit.backups` (verified `.bak` + SHA-256 preimage check under `story_config.lock`) and write a compact Undo receipt so any resolved duplicate pair can be restored cleanly without overwriting later user edits.
3. **Preserve All Proven Safety Guarantees:**
   - Keep `recover_install`, `_reconcile_web`, `verified_no_text` proof persistence & invalidation, `Undo`, Rule 22 (`core/**` zero `tkinter`), zero module-scope `import misora` in `ui/**`, standalone `core/story_worker.py`, `0 .pyc`.
4. **Repository Hygiene & English-Only Lock (Fixes BUG-09 & BUG-13):**
   - Add an explicit English-only policy to `AGENTS.md` (keeping `AGENTS.md <= 8,192 B` and `PROJECT_STATE.md <= 15,360 B`).
   - Fix latent `F821` (`note`) in `core/story_dispatch.py` if confirmed live.
   - Add lean headless regressions in existing suites covering BUG-01..BUG-12 (including an automated scan asserting zero leaked Indonesian UI phrases in `core/repair_*.py` & `ui/dialogs/bundle_*.py`), and refresh `docs/architecture/MISORA_SYMBOL_INDEX.md` in a separate N-4 commit at delivery.
