# Misora Editor `v1.6.2` — Bundle Integrity Checker, Translation Completeness Inspector & Canonical Kyouka Auto-Rename Plan (Rev 2)

- **Date:** 2026-12-29 (Asia/Jakarta)
- **Status:** AUTHORIZED FOR CODE-FIRST EXECUTION (Owner GO, 2026-12-29)
- **Target Repo:** `ImaterialC/Misora-Editor` (`main@9ef3dff03fedb76c9f1da420fb303fc33cb7c8e2`, `__version__ = "1.6.1"`)
- **Worktree & Branch:** Isolated worktree `D:\Misora-Editor-v162` on branch `release/v162-integrity-and-inspection` off `origin/main@9ef3dff03fedb76c9f1da420fb303fc33cb7c8e2`
- **Version Bump (`DEC-31`):** `1.6.1` -> `1.6.2` (Batch 1)

---

## 1. Two Distinct Yet Interrelated Tools + Kyouka Auto-Rename

Owner confirmed two **separate, purpose-built tools** that share common bundle/CDN/backup primitives and cross-link cleanly in both **Misora Auto Story (`story.bat`)** and **Desktop GUI (`Tools` menu)**:

| Dimension | Tool 1 — Bundle Integrity & Health Checker (`core/bundle_integrity.py`) | Tool 2 — Installed Translation Completeness Inspector (`core/translation_inspector.py`) |
|---|---|---|
| **Primary Question** | *"Is this installed `.unity3d` technically healthy, readable by the game, canonically named, and structurally valid vs CDN?"* | *"Is this already-installed `.unity3d` actually fully translated, or does it still have leftover Japanese or accidentally blanked dialogue boxes?"* |
| **Detects** | Corrupt/0-byte/truncated UnityFS, AST/TypeTree parse failure, `DEF-01` round-trip failure, non-target object/CAB/TruthVersion drift vs `D:\CDN`, leaked `[[G_...]]` (`XU003`), broken ruby/NGUI tags, duplicate conflicts, and **bare Kyouka filenames (`0000021.unity3d` -> `storydata_0000021.unity3d`)**. | Remaining untranslated Japanese (`UNTRANSLATED_JP` across dialogue, narration, Box 0 metadata, choices, locations, LipSync rows, Movie cues), **missing/blanked boxes (`MISSING_EMPTY`)** — verified against pristine JP CDN so genuinely empty JP boxes are NEVER falsely accused! |
| **CDN Interaction** | Auto-syncs missing CDN originals via Kyouka (`--mode skip --no-convert`) before comparing container, `path_id`, non-target hashes, and AST skeleton. | Lazy CDN lookup **ONLY** when an installed box is empty/blank AND not yet proven in Misora's persistent ledger (plus optional Kyouka sync for missing CDN IDs). |
| **Persistent Cache / Skip Ledger** | Shares canonical path/stat fingerprint utilities; focuses on active structural audit. | **Persistent Misora Inspection Ledger (`translation_inspection_ledger.json`):**<br>1. **Proven-Empty JP Cache** keyed by `(sid, cdn_sha256/md5)` — once a blank box is proven empty in JP CDN, future inspections never re-open CDN for it.<br>2. **Verified-Clean Bundle Cache** keyed by `(rel_path, size, mtime_ns, sha256)` — bundles already proven 100% clean are **never re-parsed** on subsequent runs unless the file on disk actually changes! |
| **Recovery Options** | 1. **Auto-Rename** (`0000021.unity3d` -> `storydata_0000021.unity3d`)<br>2. **Repair vs CDN** (rebuild onto pristine CDN container)<br>3. **Restore from Verified Backup** (`.unity3d` backup or Tier-2/XUAT rebuild)<br>4. **Quarantine & Re-translate** (Auto Story run or Open CDN in Editor) | 1. **Auto-Fill / Repair from XUAT / BackUp Translation** (if exact matches exist) or **Open in Editor** (jumping directly to first JP/blank box)<br>2. **Restore from Verified Backup** (if a cleaner/translated backup exists)<br>3. **Quarantine & Re-translate** (queue into Auto Story `story.bat` or open pristine CDN in Editor)<br>4. **Hand-off to Tool 1** if an installed file fails parsing (`CORRUPT`) or is `MISNAMED`. |

---

## 2. Detailed Specification by Component

### 2.1 Canonical Kyouka Bare-Filename Auto-Rename (`core/story_family.py` + `core/inject_workflow.py`)
- Add `canonical_install_filename(path_or_name, *, doc_kind=None, asset_name=None, doc=None) -> tuple[str, str | None]` in `core/story_family.py`:
  - `0000021.unity3d` (7-digit bare ADV) -> **`storydata_0000021.unity3d`** (cross-checked against `TextAsset.m_Name` / `doc_kind` when loaded so unrelated numeric files are never misrenamed).
  - `movie_900672401.unity3d` -> **`storydata_movie_900672401.unity3d`**.
  - `lipsync_love_1812.unity3d` / `love_1812.unity3d` (when `doc_kind == "lipsync_others"`) -> **`lipsyncothers_lipsync_love_1812.unity3d`**.
  - Already-canonical names return unchanged (`reason=None`).
- **Desktop GUI Inject Auto-Rename (`core/inject_workflow.py` + `ui/dialogs/inject_dialog.py`):**
  - When `mode == "destination"` targeting `RedirectedResources`, `build_inject_plan()` automatically computes the canonical destination filename (`storydata_0000021.unity3d`) and surfaces an explicit preview status (`Auto-renamed: 0000021.unity3d -> storydata_0000021.unity3d`).
  - Collision checks run on the **post-rename** canonical destination path so `0000021.unity3d` and `storydata_0000021.unity3d` never silently overwrite each other.
  - Preserve `in_place` mode as-is (in-place saves never rename the user's source file).
- **Installed Scanner Discovery (`core/bundle_integrity.py` & `core/translation_inspector.py`):**
  - Recursively discovers BOTH canonical (`storydata_<7d>.unity3d`, `storydata_movie_<9d>.unity3d`, `lipsyncothers_lipsync_<cat>_<id>.unity3d`) AND misnamed Kyouka bare-ID bundles (`<7d>.unity3d`, `movie_<9d>.unity3d`, `lipsync_<cat>_<id>.unity3d`) inside `RedirectedResources/` (honoring dot-dirs, `_disabled`, `_backup`, and symlink/reparse exclusions).

### 2.2 Tool 1 — Bundle Integrity & Health Checker (`core/bundle_integrity.py`, Rule 22)
- **Stage 0 — Pristine CDN Pre-Sync:** Check `cdn_root` (`D:\CDN`) for every installed bundle's ID; optionally invoke `core/story_kyouka.py::sync_story_bundles()` for missing IDs only (`--mode skip --no-convert`), degrading cleanly to `cdn_missing` if offline/unconfigured.
- **Stage 1 — 6-Layer Audit (Bounded `ThreadPoolExecutor` + Cooperative Cancellation):**
  - **L1 Filename & Duplicate Check:** Detect `MISNAMED` and `DUPLICATE_CONFLICT` across subfolders (`RedirectedResources/` root vs `Auto/Misora/`).
  - **L2 Container Check:** Non-0-byte, non-reparse regular file, `UnityPy.load()` decompression, expected `TextAsset` / `MonoBehaviour` present.
  - **L3 Binary / TypeTree Parse & Round-Trip:** Strict `StoryDocument.from_binary()` + `to_binary()` (`DEF-01`), `SubtitleData` exact `float32` timings, or `LipSyncOthersData` `m_Script` + TypeTree parity.
  - **L4 Pristine CDN Comparison:** Compare `asset_name`, `path_id`, non-target object SHA-256 hashes, and AST skeleton (box/segment counts, recognizing registered `PA-04` continuation boxes so valid continuations are not false-flagged).
  - **L5 Structural Content Sanity:** Unresolved `[[G_...]]` / `XU003` placeholder leaks or broken `[rub:...]` / NGUI tags.
  - **L6 Backup Discovery & Pre-Verification:** Locate and verify candidate backups (`backups/*.bak_*.unity3d`, Tier-2 `BackUp Translation` / XUAT, Auto Story receipts) so Misora never offers a corrupt backup.
- **Verdicts:** `OK`, `MISNAMED`, `REPAIRABLE`, `CORRUPT`, `DUPLICATE_CONFLICT` (plus `cdn_missing` advisory flag when CDN original unavailable).
- **3-Way Recovery (All Mutating Actions Backup Original First; Never Permanently Delete User Files):**
  1. **Auto-Rename / Repair vs CDN:** Atomic collision-safe rename for `MISNAMED`; for `REPAIRABLE`, transplant verified translations from installed bundle onto a fresh pristine CDN container, verify 7 atomic gates (`DEF-01` + non-target SHA-256), and replace atomically (`publish_file_atomic` / `os.replace` + fsync). Disabled on unreadable `CORRUPT` bundles with exact parse error.
  2. **Restore from Backup:** Restore user-selected verified `.unity3d` backup or rebuild from verified Tier-2 / XUAT `BackUp Translation` onto pristine CDN.
  3. **Quarantine & Re-translate:** Move broken file safely to `backups/corrupt_quarantine/<timestamp>/` (stopping game crashes without losing evidence) and queue a fresh Auto Story run or open pristine CDN in Misora Editor.

### 2.3 Tool 2 — Installed Translation Completeness Inspector (`core/translation_inspector.py`, Rule 22)
- **Purpose:** Strictly separate from structural health; inspects installed bundles in `RedirectedResources/` for **untranslated Japanese** or **genuinely missing/blanked translations**.
- **Smart Empty-Box Adjudication (Zero False Accusations):**
  - Whenever an installed box/segment/row is empty or whitespace-only (including `DEF-01` `" "` sentinel):
    1. Check **Misora Inspection Ledger (`pristine_empty_slots`)** first for `(sid, cdn_fingerprint)`: if that exact slot index was already proven empty in pristine JP, **immediately classify as `LEGIT_JP_EMPTY` (0 CDN parse, 0 warning!)**.
    2. Otherwise, open the pristine JP CDN bundle **once**, extract all empty/blank slots for that `sid` across the whole episode, and persist `pristine_empty_slots[sid] = {"cdn_sha256": ..., "empty_slots": [...]}` atomically into the ledger:
       - If the slot is ALSO empty in JP CDN -> `LEGIT_JP_EMPTY` (clean!).
       - If the slot has non-empty JP text in CDN while installed is empty -> flag as **`MISSING_EMPTY`** (includes original JP snippet for immediate review!).
    3. If CDN original is missing (and user hasn't synced CDN yet), classify conservatively as `UNVERIFIED_EMPTY_NO_CDN` (never blindly accuse as corrupt/missing!) and offer `Sync CDN via Kyouka` to prove it.
- **Persistent Verified-Clean Skip Cache (`verified_bundles` in Misora Inspection Ledger):**
  - Stored atomically (`write_bytes_atomic` + `fsync`, strict JSON) at `<work_dir>/.local/translation_inspection_ledger.json` (or `<app_dir>/misora_inspection_ledger.json` fallback when `work_dir` unset).
  - Entry key: canonical relative path under `RedirectedResources/`.
  - Entry fingerprint: `{"size": int, "mtime_ns": int, "sha256": str, "cdn_sha256": str | None, "status": "CLEAN", "verified_at": str, "schema_version": 1}`.
  - **Fast-Skip Rule:** On subsequent inspections, if an installed file's `(size, mtime_ns)` matches its cached `CLEAN` record (with optional `--deep` / `"Re-check All"` checkbox to force full re-parse, or SHA-256 check when `mtime_ns` is within 2 s), **skip `UnityPy.load()` and AST parsing completely** and report `CLEAN (Cached)`! Any edit, re-inject, or size/mtime change automatically invalidates that single file's cache entry and re-inspects it.
- **Japanese & Completeness Detection Rules (Reuse `core/story_worker.py` / `core/lipsync_others.py` Standards):**
  - Strip NGUI markup, `{playername}`, and protected tokens before checking for Japanese characters (`[ぁ-ゖァ-ヺ一-鿿㐀-䶿ｦ-ﾝ]`).
  - Inspect:
    - **ADV:** Dialogue/Narration boxes (`PRINT` / `TAG`), Box 0 metadata (`title`, `subtitle`, `summary`), `CHOICE` (`11`), `PLACE` (`100`), and optionally flag untranslated Japanese speaker nameplates separately (`untranslated_speakers` informational vs dialogue body).
    - **LipSyncOthers:** Translatable enabled rows (`love` / `shiori` / `gacha`, skipping dummy/placeholder rows per `inspect_lipsync_bundle`).
    - **Movie Subtitles:** All subtitle cues (`SubtitleDocument.rows`).
  - Skip registered synthetic `PA-04` continuation boxes with `DEF-01` `" "` only if intentional, or verify against actual text.
- **Verdicts:**
  - `CLEAN` (or `CLEAN_CACHED` when skipped via verified ledger) — 0 untranslated JP, 0 missing-empty boxes (all blank boxes proven `LEGIT_JP_EMPTY`).
  - `UNTRANSLATED_JP` — Contains `N` remaining Japanese box(es)/row(s) (reports exact box numbers & preview snippets).
  - `MISSING_EMPTY` — Contains `M` blanked box(es) that are non-empty in JP CDN (reports exact box numbers & original JP snippets).
  - `MIXED_INCOMPLETE` — Both `UNTRANSLATED_JP` and `MISSING_EMPTY`.
  - `UNVERIFIED_EMPTY_NO_CDN` — Has blank box(es) and CDN original is not yet locally available to confirm.
  - `PARSE_ERROR_OR_MISNAMED` — Hand-off link straight to **Tool 1 (Bundle Integrity Checker)**.
- **Recovery Options for Incomplete Installed Bundles:**
  1. **Repair / Auto-Fill from XUAT & Backups** (re-apply verified XUAT / `BackUp Translation` matches for the untranslated/blank boxes onto the bundle via safe atomic save) OR **Open in Misora Editor** (jumps straight to the first untranslated/blank box!).
  2. **Restore from Verified Backup** (lists backups that are healthier/more complete).
  3. **Quarantine & Re-translate** (quarantines the incomplete installed bundle cleanly and queues a fresh Auto Story run in `story.bat` — or opens pristine CDN in Editor).

---

## 3. Execution Schedule (2 Code-First Smart Agent Batches -> 1 Final Gate)

### Batch 1 — Core Engines, Kyouka Auto-Rename & Auto Story CLI (`story.bat`)
- **Version:** Bump `__init__.__version__` (`1.6.1` -> `1.6.2`).
- **Modules:**
  - `core/story_family.py`: `canonical_install_filename()` + bare-ID recognition helpers.
  - `core/inject_workflow.py` & `ui/dialogs/inject_dialog.py`: automatic canonical rename on `destination` Inject into `RedirectedResources` + post-rename collision guard + clear preview label.
  - `core/bundle_integrity.py` *(NEW, Rule 22)*: Tool 1 engine (6-layer parallel check, CDN Kyouka pre-sync, 3-way recovery: Auto-Rename, Repair vs CDN, Restore Backup, Quarantine + Re-translate).
  - `core/translation_inspector.py` *(NEW, Rule 22)*: Tool 2 engine (remaining JP + CDN-verified empty-box adjudication + persistent `translation_inspection_ledger.json` caching `pristine_empty_slots` and `verified_bundles` fast-skip + 3-way recovery).
  - `core/story_workflow.py` & `core/story_launcher.py`:
    - CLI actions: `check-integrity [--type adv|lipsync|movie|all] [--sync-cdn] [--fix-names]` and `inspect-translations [--type adv|lipsync|movie|all] [--sync-cdn] [--deep]`.
    - Launcher menu: **`7 Check Installed Integrity`** and **`8 Inspect Installed Translations`** (distinct options, cleanly cross-linked).
- **Checkpoint Commit:** `feat(v1.6.2): batch 1 — bundle integrity checker, translation completeness inspector with persistent skip ledger & Kyouka auto-rename`

### Batch 2 — Desktop GUI Modals & Menu Wiring (`Tools` Menu)
- **Modules:**
  - `ui/dialogs/bundle_integrity_dialog.py` *(NEW, zero `import misora`)*: Tool 1 GUI modal (scope selector, Kyouka CDN pre-sync toggle, cancellable background scan, filterable Treeview, CDN diff/error inspector, Auto-Rename / Repair vs CDN / Restore Backup / Re-translate / Open in Editor / cross-link to Tool 2).
  - `ui/dialogs/translation_inspector_dialog.py` *(NEW, zero `import misora`)*: Tool 2 GUI modal (cached-skip summary `"X skipped (already proven clean), Y inspected"`, `"Force full re-scan (--deep)"` toggle, `"Clear Proven Cache"` action, Kyouka CDN pre-sync toggle, filterable Treeview showing JP count / Missing-Empty count / Legit-JP-Empty count, preview pane showing box # + JP vs current text, Auto-Fill from XUAT / Restore Backup / Re-translate / Open & Jump to First Incomplete Box / cross-link to Tool 1).
  - `ui/kernels/document_io_kernel.py` / `ui/kernels/tool_host_kernel.py` *(NEW if cleaner)*, `ui/mixins/chrome.py` (add `Tools` menu commands ONLY — preserve `ChromeMixin` 16/16 AST lock!), `misora.py`.
  - Full Batch 1 Dark/Daylight theme parity (`TSpinbox`, `TCombobox`, `Treeview`, calm plum accents).
- **Checkpoint Commit:** `feat(v1.6.2): batch 2 — GUI dialogs for Bundle Integrity Checker & Installed Translation Inspector`

### Final Consolidated Gate (Chores Agent — 1× After Batch 2)
- Add pure-headless contract suite `tests/test_v162_integrity_and_translation_inspection.py` (registered as suite #48 in `.github/workflows/ci-headless.yml`) covering:
  - Kyouka bare-ID auto-rename (`0000021.unity3d` -> `storydata_0000021.unity3d`, `movie_...`, `lipsync_...`) across GUI Inject + collision refusal + Integrity Checker.
  - Tool 1 all 5 verdicts (`OK`, `MISNAMED`, `REPAIRABLE`, `CORRUPT`, `DUPLICATE_CONFLICT`), CDN repair transplant, verified backup restore, quarantine + re-translate, and Kyouka missing-CDN sync mock.
  - Tool 2 `UNTRANSLATED_JP`, `MISSING_EMPTY`, `LEGIT_JP_EMPTY` (verified vs JP CDN, zero false accusation), persistent `pristine_empty_slots` cache proving 2nd run does 0 CDN opens, persistent `verified_bundles` cache proving 2nd run does 0 `UnityPy` parses on unchanged clean files, cache invalidation on file edit, `--deep` override, and recovery actions.
- Update governance suite-count pins (`47 -> 48`), run all 48 headless CI suites + isolated Live Windows Tk checks, sync release docs (`CHANGELOG.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, `TECHNICAL_SPEC.md`, `MILESTONES.md`, `FEATURES.md`, `MANUAL_QA.md`), regenerate N-4 (`CHECK PASS`), push `release/v162-integrity-and-inspection` -> PR -> Hosted CI 3/3 GREEN -> merge!
