# Misora Installation Integrity & Global Repair — Complete UX & Architecture Redesign (Rev 7 · Execution-Ready Surgical Blueprint)

- **Date:** 2027-01-02
- **Authors:** Lead Web AI (Rev 5) → Smart Agent Forensic Audit (Rev 6) → Red-Team Hardening & Execution-Ready Contracts (Rev 7)
- **Target Repository:** `ImaterialC/Misora-Editor`
  - `origin/main @ 82586e47ed175747daddc8e3086d695ff18ffece`
  - Local unpushed `main @ 703bd8589a08ee18dd557a63394a8e59258b848a` (`+2` commits ahead: `01a77e6a` English localization + `AGENTS.md` rule; `703bd858` `MISORA_SYMBOL_INDEX.md` refresh)
- **Status:** `EXECUTION-READY PLAN / AWAITING OWNER APPROVAL` — grants no coding, commit, or merge authority in `D:\Misora-Editor`.
- **Supersedes:** Rev 5 (`62c06154`) & Rev 6 (`0c3ec214`).

---

## 1. Executive Reality Check & Two-Pass Forensic Audit Summary

Two independent line-by-line audit passes across all 19 referenced modules plus `core/installed_bundles.py`, `core/story_apply.py`, `core/story_qc.py`, `core/story_packet.py`, `core/story_web.py`, and `ui/kernels/bundle_tools_kernel.py` verified **all 20 Rev 5 findings (`BUG-01..BUG-20`)** and uncovered **9 additional P0/P1 defects (`BUG-21..BUG-29`)** — including **4 lethal traps** that would have caused post-deduplication crashes, mutation lockouts, or silent missed translations if Rev 5/6 were coded naively:

1. **BUG-26 (P0 — Post-Deduplication `MISORA_GLOBAL_*` Crash):** After resolving the 48 `Auto/Misora vs Legacy_Global` duplicate pairs by keeping `Auto/Misora/` and archiving `Legacy_Global/`, `item.siblings` becomes empty while `item.global_sha` stays non-empty. Both `regional_integrity.compare():108` and `repair_plan.assess():160` then call `global_reference.baseline(item, view, (), audit)` -> **crash with `ValueError("Set MISORA_GLOBAL_STORYDATA...")`** -> flipping all 48 cleanly deduplicated files straight into `REVIEW`!
2. **BUG-21 (P1 — Total Lockout of ALL Translated LipSync Bundles):** `core/global_reference.py:48` (`regional = item.global_sha or item.family.name == "lipsync"`) marks every translated LipSync bundle `protected=True`, even JP-only episodes absent from the 850-entry Global LipSync catalog.
3. **Call-Site Trap in `bundle_integrity._guard():426` & `translation_inspector._inspect():195`:** Even after fixing `protect()` in `check_integrity()`, `_guard()` calls `global_reference.protect(fresh, result.sha, ...)` **without `view` or `jp`**, which would reject every `Revert Auto-Wrap` / `Container Repair` / `Auto-Rename` on unlocked `Auto/Misora/` overlap bundles! Similarly, `translation_inspector._inspect():195` checks `protect(item, sha)` before loading `view` and must recompute `regional` after `view` & `original` are loaded.
4. **BUG-27 (P1 — Non-Global & `JP_TRANSLATION` Untranslated JP Silently Marked `Healthy` + `repair_state.verify()` `None != ""` Trap):** `bundle_integrity.py:349` only flags `MISSING_EMPTY` (not `UNTRANSLATED_JP`), and `repair_plan.py:161` returns `"Healthy"` for `not item.global_sha` whenever `row.status == "OK"`. Non-Global files with leftover JP lines are silently reported as `Healthy` in Option 7! Moreover, `repair_state.verify():95` compares `load_catalog().get(...) != r["G"]`, which fails with `None != ""` for non-Global files unless normalized.

> [!NOTE]
> **Baseline Nuance:** Local `D:\Misora-Editor` `main @ 703bd858` already contains `01a77e6a` (English strings + `AGENTS.md` English rule, `5,980 B <= 8,192 B`) and `703bd858` (`MISORA_SYMBOL_INDEX.md`). Zero Indonesian literals remain locally; Rev 7 still adds an automated English-only regression guard test and a fresh N-4 symbol index commit after redesign.

---

## 2. Complete Verified Defect Registry (`BUG-01..BUG-29`)

### P0 — Crashes, Data Integrity, Deadlocks & Post-Dedup Explosions

| ID | Exact File & Line(s) | Defect |
|---|---|---|
| **BUG-01** | `core/repair_session.py:151,214` | Silent overwrite on duplicate episodes (`self.by_key` & HTML `anchors` keyed by `family/sid` drop 48 files). |
| **BUG-02** | `core/repair_state.py:24-36`, `core/story_workflow.py:472` | `records()` compares `r["root"] != str(resources)` case-sensitively (unlike `folder()`'s `.casefold()`) and raises unwrapped `ValueError` inside `Library.scan()`, bricking `story.bat` startup on drive-letter case change or 1 corrupt journal. |
| **BUG-03** | `core/repair_story.py:16-134`, `core/story_reset.py`, `core/story_dashboard.py`, `core/story_launcher.py` | Shadow `RepairJobs/` pipeline invisible to Main Menu, Dashboard (`D`), Watch (`W`), Collect (`2`), Undo (`3`), Reset (`11`); 3,019-file rescan tax to manage 1 job; `PROMPT.txt` dumps raw `AGENTS.md` (no short prompt, no clipboard copy), opaque 24-hex filenames, undocumented `.results.zip` path. |
| **BUG-04** | `core/repair_state.py:143-163`, `core/regional_merge.py:258-286` | Wave 0 `youagain` spacing bypass: patched ADV bundles skip `story_qc.glued_adv_boundaries` / `needs_inter_segment_space` protection (`story_apply.inject():83-88`). |
| **BUG-22** | `core/repair_story.py:313-319`, `core/repair_session.py:173-177` | Terminal `"Review"` phase deadlock: non-slot QC errors set `r["phase"] = "Review"` (unhandled in `groups()`) and overwrite prior `r["defects"]["episode"]` messages. |
| **BUG-26** | `core/global_reference.py:54-79`, `core/regional_integrity.py:108`, `core/repair_plan.py:160` | **Post-dedup crash:** Removing `Legacy_Global/` sibling from an `Auto/Misora/` overlap leaves `item.global_sha` set and `siblings=()`, causing `baseline()` to throw `ValueError("Set MISORA_GLOBAL_*...")` -> all 48 deduplicated files turn into `REVIEW`! |

### P1 — Classification False Alarms, Lockouts, Missing Coverage & GUI Races

| ID | Exact File & Line(s) | Defect |
|---|---|---|
| **BUG-05** | `core/global_reference.py:44-51`, `core/bundle_integrity.py:328,426`, `core/translation_inspector.py:69,195` | `Auto/Misora/` JP-layout translations overlapping Global IDs (`48` files) are marked `protected=True`, locked out of `Revert Auto-Wrap`, `Container Repair`, `TranslationInspector`, AND rejected inside `_guard():426` unless `view` & `jp` are passed everywhere. |
| **BUG-21** | `core/global_reference.py:48` | `regional = item.global_sha or item.family.name == "lipsync"` locks out **every translated LipSync bundle** even when absent from Global catalog. |
| **BUG-06** | `core/bundle_integrity.py:356-375` | `_adv_health_metrics()` promotes `OK` -> `HEALTH_ISSUE` *before* `sha == item.global_sha` -> `GLOBAL_OK` / `REGIONAL_DIFFERENCE`. |
| **BUG-07** | `core/regional_integrity.py:97,140,156,163`, `core/installed_bundles.py:165-190`, `core/bundle_integrity.py:338`, `core/repair_plan.py:173` | Benign official Cygames script quirks (`cmd 35`, repeated voice cues, unbound/multi VO, JP nameplates) trigger `REVIEW` in 3 separate places on untouched `OFFICIAL_GLOBAL` binaries (`239+` false alarms). |
| **BUG-08** | `core/repair_plan.py:15-34,137,176` | `language()` labels exact JP CDN lines with ASCII loanwords (`OK`, `HP`, `MP`, `VS`) as `"mixed"` (rejected even when `text == source[offset]`), labels 1-word EN (`"Huh?"`, `"Sure!"`, `"Master!"`), accented/symbol lines (`é`, `★`, `♥`), and pure punctuation (`"..."`, `"!?"`) as `"uncertain"` — breaking both `_select_parts()` and `JP-Only Global` detection. |
| **BUG-09** | `core/repair_plan.py:155-238`, `core/repair_session.py:165-169,268-279` | Re-parses all 3,019 bundles and runs `preview_merge()` on healthy `OFFICIAL_GLOBAL` (`2,320` false `Review`, `1,963` ghost `Compare & Resolve`); `Preview` shown when 0 JSON files exist (`FileNotFoundError`); repeated `Export` crashes (`FileExistsError`). |
| **BUG-10** | `ui/dialogs/bundle_audit_common.py:51-58,554-638,789-796,878` | Worker runs `Session(..., auto=True)` (pops Chrome open on every GUI scan) and mutates UI-owned `self.repair_session` off-thread; `_global_repair()` uses raw `grab_set()` without `acquire_modal()`, `<Escape>`, `WM_DELETE_WINDOW`, or theme; detached episodes have `rows=()`, bypassing open-tab reservation. |
| **BUG-11** | `ui/dialogs/bundle_integrity_dialog.py:35-44` | Wave 5 regression: `82586e47` deleted `HEALTH_ISSUE` and `boxes missing spaces` (`glued_multiseg_boxes`) counters from `counts()`. |
| **BUG-12** | `core/repair_*.py`, `ui/dialogs/bundle_audit_common.py`, `AGENTS.md` | Indonesian UI/CLI/HTML leakage (patched in local `01a77e6a`; needs automated test guard). |
| **BUG-13** | `core/story_launcher.py:2225-2285`, `core/repair_session.py:345-392` | Nested 2-layer menu, 4x full-3,019 rescan bounce loop, 3-hop `Replace -> Queue -> Dispatch` friction, passive `Audio (2608)` / `Regional (2341)` cluttering top choices. |
| **BUG-14** | `tests/` | Zero dedicated unit tests for all 8 new modules (`global_reference`, `regional_integrity`, `regional_merge`, `voice_evidence`, `repair_plan`, `repair_session`, `repair_state`, `repair_story`). |
| **BUG-23** | `core/repair_story.py:300-318` | `collect()` builds synthetic QC inputs only from `r["parts"]`, blind to untouched English sibling segments in the same ADV box (`glued_adv_boundaries` & `>3L` misses). |
| **BUG-27** | `core/repair_plan.py:161-164`, `core/repair_state.py:95` | Non-Global & `JP_TRANSLATION` files with `UNTRANSLATED_JP` are silently marked `Healthy` in Option 7; `repair_state.verify()` fails `None != ""` for non-Global catalog lookup. |
| **BUG-28** | `core/repair_session.py` | Missing deterministic multi-issue bucket precedence & `secondary_flags` contract (can cause CLI/GUI/HTML count drift). |
| **BUG-29** | `core/story_dashboard.py:513-768`, `core/story_dispatch.py:82-84` | `RepairJobs` dashboard integration must satisfy exact JS schema (`episodes`, `batches[].counts`, `*_prompt`, `first_id`/`last_id`) and reuse `story_dispatch._batch_prompts` safely for `MIXED`. |

### P2 — Usability, Performance & Hygiene

| ID | Exact File & Line(s) | Defect |
|---|---|---|
| **BUG-15** | `core/story_launcher.py:1777-1828`, `core/bundle_integrity.py` | No grouped duplicate resolution (`96` paths = `48` pairs), no side-by-side comparison or shadowing warning, no transactional `.bak` + Undo receipt. |
| **BUG-16** | `core/repair_session.py:194-253` | Bloated multi-MB non-CSP HTML report: raw Python dict in header, `Healthy` sorted to top, 30 `<pre>` cells + full `mapping` JSON per file for all 3,019 files. |
| **BUG-17** | `core/repair_session.py:368-378` | Late `via` validation (after `[y/N]` & lock); forces typing `*` instead of `[A] All` default. |
| **BUG-18** | `core/repair_story.py:290`, `core/repair_state.py:153`, `core/story_packet.py:430` | Over-strict break rejection on whole-slot translations; `meta`/`arc_overview` popped from repair packets. |
| **BUG-19** | `ui/dialogs/translation_inspector_dialog.py`, `core/translation_inspector.py` | Option 8 inherits `BUG-05` & `BUG-21` lockouts. |
| **BUG-20** | `core/story_dispatch.py:1384,1405`, `docs/architecture/MISORA_SYMBOL_INDEX.md` | Latent `F821` / `UnboundLocalError` on `note` & `kind` before loop; N-4 index requires refresh after redesign. |
| **BUG-24** | `core/repair_state.py:21,31,39` | Family-less journal filenames (`{sid}.json`); migrate to `{family}_{sid}.json` with legacy fallback. |
| **BUG-25** | `core/repair_session.py:296-304`, `core/story_launcher.py:2174` | Full 3,019-file rescan after metadata-only actions (`EXPORT`/`IMPORT`/`STOP`/`CHECK`/`SEND`); silent unbar'd `Audit` during `Session(...)` parse. |

---

## 3. Exact Behavioral Contracts (Zero-Ambiguity Specification)

### 3.1 4-Way Provenance & Call-Site Matrix (Eliminating `BUG-05`, `BUG-21`, `BUG-26`)

Every inspected file is classified into **one** provenance constant in `core/global_reference.py`:

| Provenance | Exact Predicate | `protect()` | Needs `global_reference.baseline()`? | Eligible for Auto-Wrap / Container Repair / Inspector Fill? |
|---|---|---|---|---|
| `OFFICIAL_GLOBAL` | `item.global_sha` and `view.sha == item.global_sha` | `True` | Instant self-match (`base = view`) | **No** (untouched official English; benign quirks -> `HEALTHY`) |
| `GLOBAL_DERIVATIVE` | Under `Legacy_Global/` (`sha != global_sha`), OR (`item.global_sha` and `view.sha != item.global_sha` and (`jp is None` or `view.layout != jp.layout`)) | `True` | Best-effort (sibling / receipt / `MISORA_GLOBAL_*`; if unset, degrade gracefully to info note — never crash JP files!) | **No** (must use reviewed merge or replace) |
| `JP_TRANSLATION` | Outside `Legacy_Global/`, `item.global_sha` non-empty, `view.sha != item.global_sha`, `jp is not None`, `view.layout == jp.layout` | `False` *(unless `duplicate` or `catalog_error`)* | **NEVER** (`base = None`) | **YES** (full JP rules!) |
| `UNCATALOGUED` | `not item.global_sha` and not under `Legacy_Global/` *(covers ADV, LipSync, Movie!)* | `False` *(unless `duplicate` or `catalog_error`)* | **NEVER** (`base = None`) | **YES** (full JP rules!) |

**Mandatory Call-Site Audit (ALL 7 call sites MUST be updated together):**
1. `core/bundle_integrity.py:328` (`check_integrity`): pass `view=view, jp=original`.
2. `core/bundle_integrity.py:426` (`_guard`): when `fresh.global_sha` is present and `view` is not yet loaded, load `installed = inspect_file(fresh, fresh.path, audit.registry, expected=result.sha)` and pass `view=installed, jp=original` so unlocked `Auto/Misora/` overlaps NEVER crash during mutation!
3. `core/translation_inspector.py:69` (`classify`): pass `view=view, jp=original`.
4. `core/translation_inspector.py:195` (`_inspect`): initial pre-parse `may_be_regional = global_reference.protect(item, sha) or item.misnamed` skips cache safely, then **recompute** `regional = global_reference.protect(item, sha, original.sha if original else None, view=view, jp=original) or item.misnamed` after `view` & `original` load!
5. `core/regional_integrity.py:74` (`variants`): accept optional `jp=None` and skip `baseline()` for `JP_TRANSLATION` / `UNCATALOGUED`.
6. `core/regional_integrity.py:108` (`compare`): compute `provenance = classify_provenance(item, view, jp)` FIRST; skip `baseline()` whenever `provenance in (JP_TRANSLATION, UNCATALOGUED)`.
7. `core/repair_plan.py:160` (`assess_from_views`): compute `provenance` FIRST; route `JP_TRANSLATION` and `UNCATALOGUED` through the JP-origin path (zero `baseline()` call; detect `UNTRANSLATED_JP` cleanly via `d.base = "L"`!).

### 3.2 Canonical 8-Bucket Triage Precedence Table (100% Reconciliation)

Every physical file in `IntegritySnapshot.entries` (keyed by canonical `Path`) is assigned **EXACTLY ONE `primary_bucket`** using strict top-down precedence, plus a `secondary_flags: tuple[str, ...]` list so multi-issue files are never silently hidden and **always** reconcile (`sum(bucket counts) == len(physical_files)`):

| Priority | Tier | `primary_bucket` | Exact Trigger Condition | Default Batch / Group Action |
|---:|---|---|---|---|
| **1** | Tier 3 | `DUPLICATE_PAIR` | `item.duplicate is True` | Grouped by `(family, sid)` into `DuplicateGroup` (`BYTE_IDENTICAL` / `AUTO_MISORA_VS_LEGACY_GLOBAL` / `AMBIGUOUS`) -> `.bak` archive + Undo receipt |
| **2** | Tier 3 | `NEEDS_REVIEW` | Sub-grouped by first matching defect: `CORRUPT` (`CORRUPT`/`UNVERIFIED`/`PARSE_ERROR`), `CONTENT_HAZARD` (`CONTENT_WARNING` or `view.hazards`), `MISSING_CDN` (`row.cdn_missing` and not healthy `OFFICIAL_GLOBAL`), `MISSING_CONTENT` (`status == "MISSING_CONTENT"`), `MAPPING_CONFLICT` (`d.action in ("Review", "Independent")`) | Grouped by sub-cause: `Sync Missing CDN` (1-click), `Restore Backup` / `Quarantine`, or `Export / Preview JSON` (strictly for `MAPPING_CONFLICT` with resolvable blockers!) |
| **3** | Tier 1 | `MISNAMED` | `item.misnamed is True` and `not row.protected` | 1-click Batch Auto-Rename (`.bak`) |
| **4** | Tier 1 | `CONTAINER_REPAIR` | `row.can_repair is True` | 1-click Batch Container Repair vs CDN (`.bak`) |
| **5** | Tier 1 | `VERIFIED_NO_TEXT` | `d.action == "Empty"` (proven 0 text on G, L, AND J) | 1-click Batch Backup + Remove + persist `verified_no_text` proof |
| **6** | Tier 2 | `JP_ONLY_GLOBAL` | `d.action == "Replace"` (0 English on G/L, JP CDN has text) | 1-flow Batch Detach (`.bak`) + `"Queue now? [Y/n]"` + optional Dispatch |
| **7** | Tier 1 | `AUTO_WRAP` | `row.can_revert_wrap is True` *(placed before `UNTRANSLATED_JP` so PA-04/breaks are cleaned deterministically before extracting JP segments; if JP also remains, record `"UNTRANSLATED_JP"` in `secondary_flags`!)* | 1-click Batch Revert Auto-Wrap & Glued Spaces (`.bak`) |
| **8** | Tier 2 | `UNTRANSLATED_JP` | `d.action in ("Translate", "Repair")` with `d.parts` (or zero-part `Repair` merge) — covers **BOTH** Global AND JP-origin (`JP_TRANSLATION`/`UNCATALOGUED`) files! | 1-flow Batch Queue into 1 combined RepairJob + `[1] Dispatch Now | [2] Queue Later` |
| **9** | Tier 4 | `HEALTHY` | Everything else (`OK`, `GLOBAL_OK`, clean `REGIONAL_DIFFERENCE`) | Collapsed by default; 1-line green summary |

**Passive Footnote (Never a Bucket):** `AUDIO_UNVERIFIED` is recorded in `secondary_flags` and displayed ONLY as a 1-line passive info note (`Audio banks absent locally for N files — voice check skipped; not an error`).

### 3.3 Repair Journal State Machine & Valid Actions (Fixing `BUG-02`, `BUG-22`, `BUG-24`)

Journal path: `audit.state / "global_repair" / sha256(str(resources).casefold()) / f"{family}_{sid}.json"` (with seamless read fallback for legacy `{sid}.json`).

```mermaid
stateDiagram-v2
    [*] --> Pending : Queue (UNTRANSLATED_JP / Repair)
    [*] --> PendingCDN : Detach (JP_ONLY_GLOBAL)
    [*] --> VerifiedNoText : Remove & Remember (VERIFIED_NO_TEXT)
    PendingCDN --> Pending : Queue CDN Translation (1-step default Y)
    Pending --> Running : Dispatch (agent / zip / hybrid / web)
    Running --> Pending : Stop Job (keep valid results) OR partial reply
    Running --> QCBlocked : Collect -> episode/box QC error (list of defects)
    QCBlocked --> Pending : Retry / Re-queue failed slots
    Running --> Ready : Collect -> all parts accepted & full-box QC pass
    Ready --> Installing : Atomic write + .bak + ledger invalidate
    Installing --> Ready : Recover Installation (write never landed)
    Installing --> Installed : Write verified + merge receipt saved
    Pending --> Undone : Undo (cancel queue)
    PendingCDN --> Undone : Undo (restore detached Global .bak)
    Running --> Undone : Undo (cancel + restore .bak if removed)
    QCBlocked --> Undone : Undo (restore .bak if removed)
    Ready --> Undone : Undo (restore .bak if removed)
    Installed --> Undone : Undo (restore exact preimage .bak)
    VerifiedNoText --> Undone : Undo (restore .bak + revoke proof)
```

- **Zero Deadlocks:** Every active phase maps to explicit actions in the Fast-Path Manager & Unified Hub (`Pending` -> `Dispatch`, `Undo`; `Pending CDN Translation` -> `Queue`, `Undo`; `Running` -> `Collect & Apply`, `Stop`, `Undo`; `QC Blocked` -> `Retry / Re-queue`, `Inspect Defects`, `Undo`; `Ready` -> `Collect & Apply`, `Undo`; `Installing` -> `Recover Installation`, `Undo`; `Verified No Text` -> `Re-check Proof`, `Undo`; `Installed` -> `Undo`).
- **Root Normalization (`BUG-02`):** Normalize root paths via `os.path.normcase(os.path.abspath(str(p)))` when comparing `r["root"]` against `resources`. Inside `Library.scan()` (`exclusions()`) and `summarize_jobs()`, pass `strict=False` so any corrupt `.json` is reported as a warning instead of crashing startup.

### 3.4 Duplicate Group Resolution Schema (`core/repair_duplicates.py` — Fixing `BUG-01`, `BUG-15`)

- **Grouping:** `group_duplicates(entries) -> tuple[DuplicateGroup, ...]` keyed by `(family.name, sid)`.
- **Pattern Classifier:**
  1. `BYTE_IDENTICAL`: all copies readable, zero hazards, identical `sha256`. Canonical preference: `Auto/Misora/` > non-`Legacy_Global/` > shortest relative path.
  2. `AUTO_MISORA_VS_LEGACY_GLOBAL`: exactly 2 readable copies — one under `Auto/Misora/` (`JP_TRANSLATION`, 0 hazards) and one under `Legacy_Global/` (`OFFICIAL_GLOBAL` or `GLOBAL_DERIVATIVE`). Display side-by-side counts (JP remaining, wrap issues, size, SHA-8) and shadowing warning (*"PrincessRedirector loads only one file per ID — duplicate paths cause shadowing."*). Mark *Keep `Auto/Misora` & archive `Legacy_Global`* as `(Recommended)` ONLY when the `Auto/Misora` copy has `0` untranslated JP and `0` hazards; otherwise neutral.
  3. `AMBIGUOUS`: 3+ copies, both locally edited, or any copy is `CORRUPT` / has hazards -> pair-by-pair interactive selection only.
- **Transactional Execution & Undo Receipt (`audit.state / "duplicate_resolutions" / f"{tag}_{family}_{sid}.json"`):**
  ```json
  {
    "schema_version": 1,
    "kind": "duplicate_resolution",
    "root": "D:\\...\\RedirectedResources",
    "family": "adv",
    "sid": "1001001",
    "pattern": "AUTO_MISORA_VS_LEGACY_GLOBAL",
    "kept_path": "D:\\...\\Auto\\Misora\\storydata_1001001.unity3d",
    "kept_sha": "<64-hex>",
    "archived": [
      {
        "path": "D:\\...\\Legacy_Global\\storydata_1001001.unity3d",
        "relative": "Legacy_Global/storydata_1001001.unity3d",
        "sha": "<64-hex>",
        "backup": "D:\\...\\backups\\storydata_1001001.bak_<tag>.unity3d"
      }
    ],
    "created": "2027-01-02T10:00:00+00:00",
    "phase": "Archived",
    "checksum": "<64-hex>"
  }
  ```
  - Under `story_config.lock(audit.state)`: verify SHA-256 preimage & `st_nlink == 1` on kept & archived paths -> write & SHA-verify `.bak` outside `RedirectedResources` -> write checksummed receipt -> invalidate `Ledger(audit)` for all paths -> unlink archived copy (auto-rollback from `.bak` on error).
  - `undo_duplicate_resolution(audit, receipt_path)` verifies `.bak` SHA-256, ensures destination does not exist, restores bytes via `write_bytes_atomic(..., overwrite=False)`, marks receipt `phase = "Undone"`, and invalidates `Ledger(audit)`.

### 3.5 `story_dashboard.py` & `story_reset.py` Integration Contracts (Fixing `BUG-03`, `BUG-29`)

**A. `repair_story.dashboard_views(paths) -> list[dict]` (Verified against `core/story_dashboard.py:513-768`):**
Group active `global_repair` records by `attempt["run"]` (and a synthetic `"pending-local"` card only if `Pending` episodes exist without a run). Emit the exact fields consumed by `render_unified`:
- Top-level: `run`, `family="Global Repair (Mixed)"`, `mode` (`"Agent"`/`"ZIP"`/`"Hybrid"`/`"Web"`), `db="repair"`, `path`, `prompt`, `episodes`, `batches`, `open_isolations` (`QC Blocked` count), `complete`, `web_configured`, `web_publish_state`, `dashboard_path`.
- Each `episodes[]` item: `{"id": key, "status": mapped_status, "batch": "b01", "file": fid, "reason": ...}` where `mapped_status` maps `Installed` -> `"Installed"`, `Ready` -> `"Ready"`, `Running` -> `"Translating"`, `Pending`/`Pending CDN Translation` -> `"Pending"`, `QC Blocked` -> `"Isolated"`.
- Single `batches[0]` card (`id="b01"`): `count`, `first_id`, `last_id`, `est_tokens`, `slots`, `oversized=False`, `folder`/`zip`/`web_url`, `agent_prompt`/`zip_prompt`/`web_prompt` (generated by reusing `story_dispatch._batch_prompts` with safe `FAMILY_LABEL.get(family.name, "Global Repair")`!), and `counts` dict with all 6 keys (`Installed`, `Ready`, `Translating`, `Pending`, `Isolated`, `Held`).

**B. `story_reset.py` Safety Matrix (4 Scopes × 6 Repair Artifacts):**

| Artifact | `scope="active"` | `scope="work"` | `scope="installed"` | `scope="all"` |
|---|---|---|---|---|
| `work_dir/RepairJobs/<run>` | Untouched (unless future `--repair-run`) | Delete runs with NO live `Pending`/`Running`/`Ready`/`Installing`/`QC Blocked` journal | Untouched | Delete all (blocked if un-undone removed-Global/disputed journals exist unless reconciled) |
| `.local/IntegrityReports/` | Untouched | **Delete** | Untouched | **Delete** |
| `.local/repair_reviews/` | Untouched | **Delete** | Untouched | **Delete** |
| `.local/global_repair/` | Untouched | **PRESERVE** active/backup-owning journals (warn clearly); delete `Undone` journals only | Untouched | Delete non-disputed; warn/block if active backup/removed-Global journals remain |
| `.local/duplicate_resolutions/` | Untouched | **PRESERVE** active `Archived` receipts (so Undo stays intact); delete `Undone` receipts | Untouched | Delete non-disputed receipts (warn clearly) |
| `config: verified_no_text` | Untouched | **PRESERVE** (matches `cdn_non_translatable.json`!) | Untouched | Clear (matches `cdn_non_translatable.json`!) |

### 3.6 Fast CSP-Safe HTML Reports & Targeted Refresh Budget (Fixing `BUG-16`, `BUG-25`)

- **CSP Policy (Parity with `story_dashboard.py`):** `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'nonce-@NONCE@'; script-src 'nonce-@NONCE@'">`. Zero inline `style=` / `on*=` attributes; strict `html.escape()` on all strings + `_json_script_payload()` (`\u003c`/`\u003e`/`\u0026`) on embedded JSON.
- **`integrity_report.html` (User Decision View — Target `<500 KB` & `<2,000` initial DOM nodes for 3,019 files):**
  - **KPI Header:** Total Scanned · Actionable (clickable bucket pills, active by default) · Healthy (lazy tab) · Passive Audio Info pill · TruthVersion & timestamp. Zero raw Python dicts (`{'Healthy': ...}`).
  - **Actionable Cards (Priority Order):** Compact cards showing Bucket Badge, `family/sid`, Provenance badge, concise 3-column `Global | Installed | JP` table (boxes/PRINT/VO/language only), plain-English verdict & recommended action, and `Technical Log →` anchor. Duplicate groups render as **side-by-side paired cards**. Zero `<pre>` JSON dumps!
  - **Healthy Tab (Lazy-Rendered):** Compact JSON array `[[rel, family, sid, provenance, status], ...]` rendered into a paginated (100/page) searchable table ONLY when the user clicks the `Healthy` tab!
- **`integrity_log.html` (Audit Evidence View):** Session metadata, chronological action timeline with clickable anchors, full `G`/`L`/`J` SHA-256 digests, audio diagnostics, full structured JSON evidence for **non-healthy** items only, and compact 1-line digest rows for `Healthy` items.
- **Refresh Cost Contract (`BUG-25`):**
  - `EXPORT`, `IMPORT`, `STOP`, `CHECK`, `SEND` -> **0 bundle parses** (reload `repair_state.records()` + re-render HTML in `<50 ms`).
  - `Revert Auto-Wrap`, `Auto-Rename`, `Container Repair`, `Remove No-Text`, `Detach JP-Only Global`, `Resolve Duplicate`, `Collect & Apply`, `Undo` -> **`refresh_sids(audit, affected_sids)`** re-parses ONLY affected `(family, sid)` groups (`<1 s`!).
  - Explicit `[F] Full Re-scan` (CLI) / `Re-scan` (Desktop GUI) available anytime.

---

## 4. Surgical Code-Level Changes by Component

### Component 1 — Core Provenance, Single-Pass Integrity & Classification

#### [MODIFY] `core/global_reference.py`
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
        if jp is not None and view is not None and view.layout == jp.layout:
            return PROVENANCE_JP_TRANSLATION
        return PROVENANCE_GLOBAL_DERIVATIVE
    return PROVENANCE_UNCATALOGUED

def protect(item, sha, cdn_sha=None, *, view=None, jp=None) -> bool:
    if item.catalog_error or item.duplicate:
        return True
    if any(p.casefold() == "legacy_global" for p in item.relative.parts):
        return True
    if not item.global_sha:
        return False  # Fixes BUG-21: uncatalogued LipSync/ADV/Movie are NOT Global-protected
    if sha == item.global_sha:
        return True
    if cdn_sha and sha == cdn_sha and item.source and item.source.md5 and item.source.listed:
        return False
    if view is not None and jp is not None and view.layout == jp.layout:
        return False  # Fixes BUG-05: Auto/Misora JP-layout overlaps are NOT Global-protected
    return True
```

#### [MODIFY] `core/installed_bundles.py`
- Add helper `is_benign_cygames_quirk(warning: str) -> bool` matching official Cygames script quirks (`"Uncertain legacy narration / SHAKE_TEXT"`, `"Unbound VO"`, `"Unbound trailing VO"`, `"Multiple VO at PRINT"`) so `View.warnings` remains backward-compatible while `bundle_integrity`, `regional_integrity`, and `repair_plan` distinguish structural errors (`Unknown command`, `Malformed VO`, `Missing voice ID`) from benign official script quirks.

#### [MODIFY] `core/regional_integrity.py`
- Compute `provenance = global_reference.classify_provenance(item, view, jp)` at the start of `compare()`.
- Skip `global_reference.baseline()` entirely when `provenance in (PROVENANCE_JP_TRANSLATION, PROVENANCE_UNCATALOGUED)` (**fixes BUG-26**).
- For `PROVENANCE_OFFICIAL_GLOBAL` (`exact is True`): record benign quirks, repeated cues, `inspection.jp_labels`, and `audio_unverified` in `details` only — NEVER set `review = True` unless `view.hazards` is non-empty, `inspection.findings` has real `UNTRANSLATED_JP`/`MISSING_EMPTY`, or a non-benign warning exists (**fixes BUG-07**).
- For `PROVENANCE_JP_TRANSLATION`: set `origin = "JP translation (Global overlap)"` and do NOT force `review = True` merely because `item.global_sha` exists.

#### [MODIFY] `core/bundle_integrity.py` & `core/translation_inspector.py`
- Add `provenance: str = ""` to `Health` (default `""` preserves all existing test constructors).
- Fix `check_integrity()` evaluation order (**BUG-06**): resolve `OFFICIAL_GLOBAL` (`sha == item.global_sha`, zero `view.hazards`, zero `MISSING_EMPTY`) to `GLOBAL_OK` / `REGIONAL_DIFFERENCE` BEFORE `_adv_health_metrics()` can set `HEALTH_ISSUE`; only promote `OK` -> `HEALTH_ISSUE` when `not protected`.
- Filter benign Cygames quirks when computing `protected` for `OFFICIAL_GLOBAL` or quirks shared identically with pristine `original` (**BUG-07**).
- Fix `_guard():426`: when `fresh.global_sha` is set, inspect `installed` view if needed and pass `view=installed, jp=original` into `global_reference.protect(...)` (**call-site trap fix!**).
- Add `check_integrity_with_views(audit, **selection)` yielding `(Health, view, original, global_base)` in a single pass; keep `check_integrity()` returning `list[Health]` unchanged.
- In `core/translation_inspector.py`: pass `view=view, jp=original` in `classify()` and recompute `regional` after parsing `view` & `original` in `_inspect()` (**BUG-19** & cache fix).

#### [MODIFY] `core/repair_plan.py`
- Refine `language(value)` (**BUG-08**):
  - Strip `_FORMAT`, `BREAK`, `_MARKUP`.
  - If no JP and no Latin letters remain (pure digits/punctuation/symbols like `"..."`, `"!?"`, `"100%"`, `"♪"`, `"★"`) -> `"format"`.
  - If `japanese(plain)` -> `"mixed"` if Latin words exist, else `"JP"`.
  - Allow accented Latin (`\u00C0-\u024F`) and game symbols (`…’“”–—♪♡♥★☆~!?.,:;'"()-`) without triggering `"uncertain"`.
  - Any clean Latin-only text with `>= 1` word and no code/path tokens (`_`, `\`, `<`, `>`, `{`, `}`, `[`, `]`) -> `"EN"`.
- Refine `_select_parts(d, eligible=None)`: accept exact untouched CDN copy (`text == source[offset]` and `japanese(text)`) even if `language(text) == "mixed"` (**BUG-08**).
- Add `assess_from_views(audit, row, *, view=None, jp=None, base=None, review=None)` (**BUG-09**, **BUG-26**, **BUG-27**):
  - Compute `provenance = global_reference.classify_provenance(item, d.local, d.jp)`.
  - **`JP_TRANSLATION` / `UNCATALOGUED` path (no `baseline()` call!):**
    - If `row.can_repair` -> `"Container"`.
    - Else if `not item.duplicate` and `not item.misnamed` and `d.jp` aligned (`d.local.layout == d.jp.layout`) and any `s.role in ROLES and japanese(s.text)` -> populate `d.expected = local`, `d.base = "L"`, run `_select_parts(d)` -> `"Translate"` if `d.parts` else `"Review"`.
    - Else -> `"Healthy"` if `row.status in ("OK", "HEALTH_ISSUE")` else `"Review"`.
  - **`OFFICIAL_GLOBAL` fast-path (ZERO `preview_merge()` call!):**
    - Check `Empty` (0 text on G, L, J) and `Replace` (`JP-Only Global`: 0 `"EN"` across G & L, `"JP"` in J) first.
    - If zero `view.hazards`, zero `MISSING_CONTENT`, zero untranslated JP in `ROLES`, and `not item.duplicate` -> return `"Healthy"` (`"Verified official Global (no repair needed)"`) immediately!
  - **Lazy `preview_merge()`:** Called ONLY for `GLOBAL_DERIVATIVE` or `OFFICIAL_GLOBAL` that actually has untranslated JP / `MISSING_CONTENT` / explicit compare. Populate `d.review` ONLY when `preview.blocked` includes review-resolvable blockers (`no safe destination`, `conflicting edits or deletion`, or untranslated JP).

---

### Component 2 — Duplicate Resolver, Repair State, Story Pipeline & Reset

#### [NEW] `core/repair_duplicates.py`
- Implements `DuplicateGroup`, `group_duplicates()`, `resolve_duplicate_group()`, `list_duplicate_receipts()`, and `undo_duplicate_resolution()` per §3.4.

#### [MODIFY] `core/repair_state.py`
- Normalize `r["root"]` comparison (`os.path.normcase(os.path.abspath(...))`); add `records(..., strict=True, warnings=None)` and `<50 ms` `summarize_jobs(state, resources)` (**BUG-02**).
- Save journals as `{family}_{sid}.json`; read both `{family}_{sid}.json` and legacy `{sid}.json` (**BUG-24**).
- Fix `verify():95` catalog comparison: `(global_reference.load_catalog().get(family.filename(sid)) or "") != (r["G"] or "")` (**BUG-27**).
- Add Wave 0 `youagain` spacing guard in `stage()` / `regional_merge.stage_values()` for ADV bundles using `story_qc.glued_adv_boundaries(doc, source_by_slot)` (**BUG-04**).
- Relax `BREAK.search(text)` when the repaired part is the entire slot and validated by `worker.check_line` (**BUG-18**).

#### [MODIFY] `core/repair_story.py` & `core/story_packet.py`
- Human-readable packet filenames (`f"{r['family']}_{r['sid']}"`), concise paste-ready `PROMPT.txt` via `story_dispatch._batch_prompts` + Windows clipboard copy (`story_dashboard.copy_to_clipboard`), accept ZIP returns from BOTH `<run>.results.zip` AND `work_dir/inbox/<run>*.zip`, and add `dashboard_views(paths)` matching §3.5A (**BUG-03**, **BUG-29**).
- Preserve read-only Box 0 `context_meta` (`title`/`summary`) in `story_packet.build(..., selected=...)` (**BUG-18**).
- Full-box QC in `collect()` (feed all sibling segments of each touched ADV box from `r["expected"]` + `r["accepted"]`) and replace dead-end `r["phase"] = "Review"` with recoverable `r["phase"] = "QC Blocked"` storing `r["defects"]["episode"]` as a list (**BUG-22**, **BUG-23**).

#### [MODIFY] `core/story_dispatch.py` & `core/story_reset.py`
- Initialize `kind, note = "missing", ""` before the loop at `story_dispatch.py:1378` (**BUG-20**).
- Safely support `"mixed"` in `FAMILY_LABEL.get(...)` inside `_batch_prompts()` (**BUG-29**).
- Implement §3.5B `story_reset.py` matrix for `RepairJobs/`, `IntegrityReports/`, `repair_reviews/`, `global_repair/`, `duplicate_resolutions/`, and `verified_no_text` (**BUG-03**).

---

### Component 3 — Unified Session, Flat CLI Hub, Fast HTML & Desktop GUI

#### [MODIFY] `core/repair_session.py`
- Key `IntegritySnapshot` by canonical `Path` + `duplicate_groups` by `(family, sid)` (**BUG-01**); implement exact §3.2 8-bucket precedence + `secondary_flags` (**BUG-28**).
- Hide `IMPORT` unless exported `.json` exists on disk; allow `EXPORT` to overwrite its own template cleanly (**BUG-09**).
- Implement 0-scan metadata refresh & `<1 s` `refresh_sids(audit, affected_sids)` (**BUG-25**).
- Implement §3.6 fast `<500 KB` CSP-safe `integrity_report.html` + `integrity_log.html` (**BUG-16**).

#### [MODIFY] `core/story_launcher.py`
- Main Menu (`_show_runs`): 1-line active repair summary from `<50 ms` `summarize_jobs()`.
- Dashboard (`_collect_active_views`): append `repair_story.dashboard_views(paths)`.
- Option 7: Fast-Path entry when active repair jobs exist -> single-pass scan with live progress bar -> **one flat English hub** (omitting 0-count buckets, passive 1-line audio footnote, `[A] All (default) | [S] Select IDs | [0] Cancel`, upfront `via` validation, 1-flow `Replace -> Queue -> Optional Dispatch`, grouped `DUPLICATE_PAIR` flow, `<1 s` targeted refresh, `[F] Full Re-scan`, `[R] Open HTML Report / Log`). Preserve all non-interactive CLI flags (`--repair-all`, `--revert-wrap`, `--fix-names`, `--ids`, `--type`, `--yes`, `--no-open`).

#### [MODIFY] `ui/dialogs/bundle_audit_common.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/kernels/bundle_tools_kernel.py`
- Pass `auto=False` on Desktop Scan; expose explicit `Open HTML Report` & `Open Technical Log` buttons (**BUG-10**).
- Return fresh immutable session state from worker -> UI thread (**BUG-10**).
- Restore `HEALTH_ISSUE` and `boxes missing spaces` (`glued_multiseg_boxes`) counters in `BundleIntegrityDialog.counts()` (**BUG-11**).
- Default filter to `Actionable` with triage presets (`Actionable`, `Auto-Wrap`, `Duplicates`, `Translation Queue`, `Manual Review`, `Healthy`, `All`).
- Upgrade `_global_repair()` and add Duplicate Resolution dialog using `ui/modal_grab.py:acquire_modal()`, `<Escape>`, `WM_DELETE_WINDOW`, Light/Dark theme + DWM title bar, and path-based `reserve_paths()` covering detached/restored files (**BUG-10**, **BUG-15**).

---

## 5. Backward-Compatibility Locks (Must Stay 100% Green)

- `tests/test_v162_integrity_and_translation_inspection.py` (all 22 tests, including `Health` statuses, `check_integrity()` return type `list[Health]`, `ChromeMixin` 16-callable lock, Rule 22 zero `import misora` in `ui/**`).
- `core/story_worker.py` remains pure stdlib (zero `core.*`).
- `core/**` remains zero `tkinter`.
- All existing CLI flags (`check-integrity --sync-cdn --fix-names --revert-wrap --repair-all --keep-boxes --flatten-all --yes --no-open --ids --type`, `inspect-translations --deep --clear-cache`).
- Doc budgets: `AGENTS.md <= 8,192 B`, `PROJECT_STATE.md <= 15,360 B`.

---

## 6. Phased Execution Cut & Verification Plan

| Phase | Scope | Verification Gate |
|---|---|---|
| **Phase 1: Core Engine & Lifecycle** | `global_reference.py`, `installed_bundles.py`, `regional_integrity.py`, `bundle_integrity.py`, `translation_inspector.py`, `repair_plan.py`, `repair_duplicates.py` *(NEW)*, `repair_state.py`, `repair_story.py`, `story_packet.py`, `story_dispatch.py`, `story_reset.py` | Unit tests for `BUG-01..BUG-09`, `BUG-15`, `BUG-18`, `BUG-20..BUG-24`, `BUG-26..BUG-29` + `--tier 1`. |
| **Phase 2: Unified English UX, Fast HTML, Desktop GUI & Suite** | `repair_session.py`, `story_launcher.py`, `bundle_audit_common.py`, `bundle_integrity_dialog.py`, `bundle_tools_kernel.py`, `tests/test_integrity_global_repair_redesign.py` *(NEW)* | Full `test_integrity_global_repair_redesign` + `test_v162_integrity_and_translation_inspection` + English-only guard + CSP HTML check + `--tier 2`. |
| **Phase 3: Consolidated Gate, Docs & N-4 Index** | `ARCHITECTURE.md`, `PROJECT_STATE.md`, `__init__.py` (per owner choice), separate N-4 `MISORA_SYMBOL_INDEX.md` commit | Tier 2 PASS, `generate_symbol_index.py --check` PASS, 0 `.pyc`, live Windows CLI/Tk/Chrome verification on owner's 3,019-file scan (read-only) + disposable E2E copy. |

### Exact Automated Commands
```powershell
python -B -W error::SyntaxWarning -m unittest tests.test_integrity_global_repair_redesign tests.test_v162_integrity_and_translation_inspection tests.test_story_cli_resilience_and_ui tests.test_story_workflow_headless_contract
python -B -W error::SyntaxWarning -m tests.run_tier --tier 1
python -B -W error::SyntaxWarning -m tests.run_tier --tier 2
python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

---

## 7. Open Owner Decisions (Confirm Before Phase 1 Begins)

1. **Git Base:** Build on top of local unpushed `main @ 703bd858` *(Recommended)* or branch from `origin/main @ 82586e47`?
2. **Version Cut:** Ship as **`v1.6.11`** *(Recommended under `DEC-31`)* or **`v1.7.0`**?
3. **CLI Option 7 HTML Auto-Open:** Default to `auto=False` (print path and open Chrome only on `[R]` keypress so terminal focus is never stolen — *Recommended*) or keep auto-opening Chrome unless `--no-open` is passed?
4. **`DUPLICATE_PAIR` Recommendation Hint:** Highlight *Keep `Auto/Misora` & archive `Legacy_Global`* as `(Recommended)` ONLY when the `Auto/Misora` copy has 0 untranslated JP and 0 hazards *(Recommended)*, or always present both neutrally?
