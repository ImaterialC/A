# Misora Editor `v1.6.2` — Draft Implementation Plan: Bundle Integrity Checker, Installed Translation Inspector & Canonical Kyouka Auto-Rename (Rev 3)

- **Date:** 2026-12-29 (Asia/Jakarta)
- **Status:** GUIDING IMPLEMENTATION PLAN (Rev 3 — Live-Source Verified; Open for Senior AI Refinement & Expansion During Execution)
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `origin/main@0f818e3109186f630ce5b6cd44b72ec155fc2dff` (`__version__ = "1.6.1"`, 47 registered CI suites)
- **Worktree & Branch:** Isolated worktree `D:\Misora-Editor-v162` on branch `release/v162-integrity-and-inspection` branched from `origin/main@0f818e3109186f630ce5b6cd44b72ec155fc2dff`
- **Next Version (`DEC-31`):** `1.6.1` -> `1.6.2`

> **Execution Philosophy (Explicit Owner Mandate):** This Implementation Plan is a **guiding architecture and problem/outcome contract**, NOT a rigid line-by-line script. The executing Senior AI (Smart Agent) has **full engineering freedom** to spot hidden gaps, challenge assumptions in this plan, choose cleaner data structures/module boundaries, and expand edge-case protections during implementation while preserving the hard invariants in Section 1.

---

## 1. Hard Invariants (Non-Negotiable Boundaries)

1. **Zero Destructive Asset Deletion:** NEVER delete, move, or reject user datamine/research assets (including `assets/AtlasAdv [48D3C5B6AD].png` or any local CDN/reference files). Corrupted or incomplete installed bundles are **backed up / quarantined**, never permanently unlinked.
2. **Rule 22 & Standalone Worker Isolation:**
   - `import core` (and importing new core modules) must load **neither `tkinter` nor `UnityPy`** at module scope (lazy `UnityPy` inside functions only).
   - `core/story_worker.py` stays 100% pure stdlib (`0` `core.*` imports).
3. **UI Architecture & AST Locks:**
   - Single `tk.Tk()` root (`MisoraApp`); all dialogs use `tk.Toplevel(parent=...)`.
   - Zero runtime module-scope `import misora` inside `ui/**` (route host symbols through `ui/legacy_seam.py`).
   - Preserve exact 9-mixin MRO and all `MOD-01..13` `ui/mixins/*` callable-count / `tk.*Var` AST locks (especially `ChromeMixin` 16 callables / 16 Tk vars when adding entries to the `Tools` menu — route handlers via `MisoraApp` / `ui/kernels/` rather than adding methods to `ChromeMixin`).
   - Preserve Batch 1 (`v1.6.1`) Dark/Daylight theme parity (zero white glares in Dark Mode, zero sticky dark controls in Daylight) and `NO-02` (`assets/preview_frames.py` / `misora.py` guard).
4. **Python 3.12 & Zero-Bytecode Hygiene:**
   - Run checks with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning` (`0` new `.pyc` files).
   - Never touch `D:\Misora-Editor` destructively; all work lives in isolated `D:\Misora-Editor-v162`.

---

## 2. Verified Source Baseline & Gaps to Solve

| Area | Verified Current Behavior (`main@0f818e31`) | Concrete Gap for `v1.6.2` |
|---|---|---|
| **Installed Bundle Scanner** | `core/story_config.py::_scan_redirected_resources()` checks filename regex + `size > 0` (flags 0-byte separately). | Does not detect corrupted `UnityFS`/LZ4/LZMA containers, broken binary AST/TypeTree, `DEF-01` round-trip failures, CDN TruthVersion/non-target drift, leaked `[[G_...]]` (`XU003`), or misnamed Kyouka bare-ID files already sitting in `RedirectedResources/`. |
| **Kyouka Bare Filenames** | `core/story_family.py` accepts bare `0000021.unity3d` as CDN *input* (`ADV.source_names()`), and Auto Story outputs `storydata_0000021.unity3d`. | 1. Desktop GUI **Inject** (`core/inject_workflow.py::build_inject_plan`) writes `valid_dest_dir / d.path.name` -> opening Kyouka's bare `0000021.unity3d` and injecting to `RedirectedResources` writes unreadable `0000021.unity3d` instead of `storydata_0000021.unity3d`.<br>2. `_scan_redirected_resources()` ignores bare Kyouka dumps already sitting inside `RedirectedResources/`. |
| **Installed Translation Completeness** | No dedicated post-install audit exists to find already-installed bundles that still contain Japanese lines or accidentally blanked boxes. | Translators need a **separate** completeness inspector that (a) detects remaining JP, (b) adjudicates blank boxes against pristine JP CDN before accusing them, (c) records proven-empty JP slots permanently so CDN isn't re-parsed, and (d) caches proven-clean installed bundles so unchanged clean files aren't re-parsed on future runs. |

---

## 3. Pillar A — Canonical Kyouka Bare-Filename Resolver & Auto-Rename

### 3.1 Shared Resolver (`core/story_family.py`)
- Provide a pure helper (e.g., `canonical_install_filename(path_or_name, *, doc_kind=None, asset_name=None, doc=None) -> tuple[str, str | None]` and bare-filename classifier for installed discovery):
  - **ADV (`story`):** `0000021.unity3d` (7-digit bare dump) -> **`storydata_0000021.unity3d`** (cross-checked against `doc_kind` / `TextAsset.m_Name` when loaded so non-story numeric files are never misrenamed).
  - **Movie (`movie_subtitle`):** `movie_900672401.unity3d` -> **`storydata_movie_900672401.unity3d`**.
  - **LipSync (`lipsync_others`):** `lipsync_love_1812.unity3d` or `love_1812.unity3d` (when confirmed `lipsync_others` / translatable category) -> **`lipsyncothers_lipsync_love_1812.unity3d`**.
  - Already-canonical filenames pass through unchanged (`reason = None`).

### 3.2 Desktop GUI Inject Integration (`core/inject_workflow.py` + `ui/dialogs/inject_dialog.py`)
- In `build_inject_plan()` when `mode == "destination"` (and target is a `.unity3d` bundle):
  - Resolve the canonical game-readable destination filename automatically.
  - Perform filename collision detection on the **post-rename** canonical path (preventing `0000021.unity3d` and `storydata_0000021.unity3d` from clobbering each other).
  - Surface a clear visible notice in `InjectDialog` whenever auto-rename triggers (e.g., `Auto-renamed for game: 0000021.unity3d → storydata_0000021.unity3d`).
  - Keep `in_place` mode untouched (never silently rename the user's raw source file on in-place save).

### 3.3 Installed Discovery & Safe Auto-Rename
- Both Tool 1 and Tool 2 discover canonical AND misnamed bare-ID bundles recursively inside `RedirectedResources/` (honoring PrincessRedirector exclusions: dot-dirs, `_disabled`, `_backup`, symlinks/reparse points).
- Auto-renaming a `MISNAMED` installed bundle:
  - Verifies internal asset identity first (confirming it truly is that story/movie/lipsync asset).
  - If the canonical target filename does not exist: atomic rename in-place (preserving folder).
  - If the canonical target filename ALREADY exists: fail closed as `DUPLICATE_CONFLICT` and show both files' health/metadata instead of silently overwriting.

---

## 4. Pillar B — Tool 1: Installed Bundle Integrity & Health Checker (`core/bundle_integrity.py`)

**Core question:** *"Is every installed `.unity3d` in `RedirectedResources/` technically healthy, game-readable, canonically named, and structurally compatible with pristine CDN?"*

### 4.1 Stage 0 — Ensure Pristine CDN Originals (Auto-Download Missing Only)
- Map every discovered installed bundle to its expected pristine source in `cdn_root` (`D:\CDN\a\<group>\assetbundle\`).
- When `--sync-cdn` / GUI *"Ensure pristine CDN originals first"* is enabled and one or more installed IDs are missing locally from `D:\CDN`:
  - Call `core/story_kyouka.py::sync_story_bundles()` strictly for the missing IDs (`--mode skip --no-convert`).
  - If Kyouka is unconfigured or offline, degrade gracefully: still run L1/L2/L3/L5/L6 self-checks offline and mark CDN-dependent checks `cdn_missing`.

### 4.2 Stage 1 — 6-Layer Bounded Parallel Audit (`ThreadPoolExecutor` + Cooperative `cancel_event`)
1. **L1 Filename & Duplicates:** Canonical vs Kyouka bare-ID (`MISNAMED`) and duplicate IDs across subfolders (`DUPLICATE_CONFLICT`).
2. **L2 Container Health:** Regular non-reparse file, `size > 0`, `UnityPy.load()` decompression succeeds, expected `TextAsset` or `MonoBehaviour` (`SubtitleData` / `LipSyncOthersData`) exists without ambiguity.
3. **L3 Binary / TypeTree Parse & Round-Trip:**
   - ADV: `StoryDocument.from_binary()` + `to_binary()` round-trip (`DEF-01` empty-arg `" "` sentinel parity).
   - Movie: `SubtitleDocument` parse + exact IEEE-754 `float32` timing parity.
   - LipSync: `LipSyncOthersData` `m_Script` + TypeTree parity.
4. **L4 Pristine CDN Comparison (when CDN original present):**
   - Same `asset_name` & signed 64-bit `path_id`.
   - Non-target Unity objects raw-byte parity (detecting broken repacks or wrong-version containers).
   - Structural AST / row skeleton comparison vs pristine CDN (recognizing registered `PA-04` continuation boxes via `misora_artificial_boxes.json` so valid continuations are NOT false-flagged as corruption!).
5. **L5 Structural Content Sanity:** Unresolved `[[G_...]]` (`XU003`) placeholder leaks or broken `[rub:...]` / NGUI tag syntax.
6. **L6 Candidate Backup Discovery & Pre-Verification:** Locate candidate backups (`backups/*.bak_*.unity3d`, Tier-2 `BackUp Translation` / XUAT, Auto Story receipts/returns) and pre-verify backup container/parse health so Misora never offers a corrupt backup!

### 4.3 Verdicts & 3-Way Recovery Actions (Never Silent Overwrite; Always Backup First)
- **Verdicts:** `OK`, `MISNAMED`, `REPAIRABLE`, `CORRUPT`, `DUPLICATE_CONFLICT` (+ advisory `cdn_missing` flag).
- **Recovery Actions:**
  1. **Diperbaiki (`Repair vs CDN` / `Auto-Rename`):**
     - `MISNAMED` -> collision-guarded atomic rename to canonical filename.
     - `REPAIRABLE` -> use **pristine CDN `.unity3d`** as clean base container, transplant verified translations from the installed bundle (matching exact structural layout, or safe aligned transplant with preview summary if CDN `TruthVersion` shifted), run full atomic save verification (`DEF-01` + non-target SHA-256), backup original broken file, and atomically replace.
     - Unreadable `CORRUPT` -> disable Repair with exact parse error and steer user to Option 2 or 3.
  2. **Restorasi dari Backup (`Restore from Backup`):**
     - Present pre-verified healthy `.unity3d` backups newest-first (timestamp, folder, size, verified status).
     - Also support rebuilding onto the pristine CDN bundle from verified **Tier-2 / XUAT `BackUp Translation`** (`JP=EN`) when no `.unity3d` backup exists.
  3. **Terjemahkan Ulang (`Quarantine & Re-translate`):**
     - Move the corrupt bundle safely into `backups/corrupt_quarantine/<timestamp>/` (stopping game crashes while preserving the evidence).
     - **Auto Story CLI:** Directly queue a fresh v4 run (`lib.create(...)` + dispatch choice) from pristine CDN.
     - **Desktop GUI:** Offer either handoff to `story.bat new --ids <ids>` or opening the pristine CDN bundle(s) straight in Misora Editor.

---

## 5. Pillar C — Tool 2: Installed Translation Completeness Inspector (`core/translation_inspector.py`)

**Core question:** *"Which already-installed `.unity3d` files in the game still contain untranslated Japanese or accidentally blanked boxes — without falsely accusing legitimately empty JP boxes and without wasting time re-parsing already-proven clean files?"*

### 5.1 What Tool 2 Inspects (Cleanly Distinct from Tool 1)
- **Untranslated Japanese (`UNTRANSLATED_JP`):**
  - Strip NGUI tags, `{playername}`, and protected tokens before testing for Japanese characters (`[ぁ-ゖァ-ヺ一-鿿㐀-䶿ｦ-ﾝ]`).
  - Cover ADV (`PRINT`/`TAG` dialogue & narration, Box 0 `title`/`subtitle`/`summary`, `CHOICE` `11`, `PLACE` `100`; track untranslated speaker nameplates separately as informational or optional toggle so intentional JP honorifics/unvoiced names can be distinguished cleanly), LipSyncOthers (translatable enabled rows only), and Movie Subtitles (all cues).
- **Empty / Blank Box Adjudication (`MISSING_EMPTY` vs `LEGIT_JP_EMPTY` — Zero False Accusations):**
  - Whenever an installed box/segment/row is empty or whitespace-only (including `DEF-01` `" "` sentinel):
    1. **Check Misora's Persistent Ledger (`pristine_empty_slots`) FIRST:** If `(sid, cdn_fingerprint)` already proves this exact slot is empty in pristine JP, immediately mark `LEGIT_JP_EMPTY` (**0 CDN opens, 0 warning**).
    2. **Otherwise, check pristine JP CDN ONCE:** Open the pristine JP bundle in `D:\CDN`, extract ALL genuinely empty slots across that episode, and persist them into `pristine_empty_slots[sid]` atomically:
       - Empty in JP too -> `LEGIT_JP_EMPTY` (clean!).
       - Non-empty JP text in CDN while installed is blank -> flag **`MISSING_EMPTY`** (attaching the original JP snippet + slot/box #).
    3. **If CDN original is absent:** Conservatively report `UNVERIFIED_EMPTY_NO_CDN` (never falsely accuse!) and offer Kyouka CDN sync for that ID.
- **Cross-Tool Hand-Off:** If Tool 2 encounters an unreadable/corrupt or misnamed file during scanning, classify it as `PARSE_ERROR` / `MISNAMED` with a 1-click jump to **Tool 1 (Bundle Integrity Checker)**.

### 5.2 Persistent Misora Inspection Ledger (`translation_inspection_ledger.json`)
- **Storage:** Atomic `write_bytes_atomic` + `fsync` JSON (`schema_version = 1`) stored under `<work_dir>/.local/translation_inspection_ledger.json` (fallback `<app_dir>/misora_inspection_ledger.json` when `work_dir` is unset), strictly bounded and fail-closed on malformed JSON (resets cleanly with warning rather than crashing).
- **Two Persistent Tables:**
  1. **`pristine_empty_slots`:** Keyed by `sid`, storing `{"cdn_sha256": "...", "empty_slots": [...]}` (plus slot addressing invariant—Senior AI is encouraged to pick the most stable slot key across ADV/LipSync/Movie, e.g., box/segment or record-field index!). Invalidates automatically if `cdn_sha256` changes on a future CDN `TruthVersion` update.
  2. **`verified_bundles` (Verified-Clean Fast-Skip Cache):** Keyed by canonical relative path under `RedirectedResources/`, storing `{"size": int, "mtime_ns": int, "sha256": str, "cdn_sha256": str | None, "status": "CLEAN", "legit_empty_count": int, "verified_at": str}`:
     - On subsequent inspections, if `(size, mtime_ns)` matches a `CLEAN` entry (with optional SHA-256 tiebreak if `mtime_ns` is within 2 seconds of `now` to avoid clock-tick races), **skip `UnityPy.load()` and AST parsing completely** and report **`CLEAN_CACHED`**!
     - Any edit, re-inject, replacement, or CDN update invalidates that file's entry automatically.
     - Expose `--deep` / GUI `"Force full re-scan"` and `"Clear Proven Cache"` controls for explicit full re-audits.

### 5.3 Verdicts & Recovery Options for Incomplete Installed Bundles
- **Verdicts:** `CLEAN`, `CLEAN_CACHED`, `UNTRANSLATED_JP`, `MISSING_EMPTY`, `MIXED_INCOMPLETE`, `UNVERIFIED_EMPTY_NO_CDN`, `NEEDS_INTEGRITY_CHECK` (hand-off to Tool 1).
- **Recovery Options (Parallel to Tool 1, Tailored to Translation Completeness):**
  1. **Auto-Fill / Repair from XUAT & BackUp Translation** (apply exact verified matches for the JP/blank slots via atomic bundle save) OR **Open in Misora Editor** (jumping directly to the first untranslated/blank box!).
  2. **Restore from Verified Backup** (list backups that are verified healthy & more complete).
  3. **Quarantine & Re-translate** (quarantine incomplete installed file safely into `backups/incomplete_quarantine/<timestamp>/` and queue a fresh Auto Story run or open pristine CDN in Editor).

---

## 6. Dual Entry Points (Auto Story CLI & Desktop GUI)

1. **Misora Auto Story (`story.bat`, `core/story_launcher.py`, `core/story_workflow.py`):**
   - CLI subcommands:
     - `story.bat check-integrity [--type adv|lipsync|movie|all] [--sync-cdn] [--fix-names]`
     - `story.bat inspect-translations [--type adv|lipsync|movie|all] [--sync-cdn] [--deep]`
   - Interactive Launcher menu items:
     - **`7 Check Installed Integrity`** (Tool 1)
     - **`8 Inspect Installed Translations`** (Tool 2)
   - Both interactive flows present crisp summary counts, list affected files, offer batch or per-file recovery menus, and smoothly cross-link if Tool 2 finds corrupt/misnamed bundles or Tool 1 finishes repairing a bundle that still needs translation inspection.
2. **Misora Desktop GUI (`Tools` Menu -> 2 Dedicated Modals):**
   - Add two menu entries under `Tools` (`ui/mixins/chrome.py` — keeping `ChromeMixin` strictly at its 16-callable / 16-TkVar AST lock by delegating command callbacks to `MisoraApp` / `ui/kernels/`):
     - **`Check Installed Bundle Integrity...`** -> `ui/dialogs/bundle_integrity_dialog.py` *(NEW)*
     - **`Inspect Installed Translations...`** -> `ui/dialogs/translation_inspector_dialog.py` *(NEW)*
   - Both modals use a single `tk.Toplevel(parent=app)`, cancellable background worker + queue polling (Rule 15), calm `v1.6.1` Dark/Daylight theme parity, filterable `ttk.Treeview`, detail/diff pane, recovery action buttons, **"Open in Editor"** (jumping to first offending box in Tool 2), and a direct cross-link button between Tool 1 and Tool 2.

---

## 7. Open Design Questions & Blind Spots for Senior AI to Evaluate Freely

The Senior AI (Smart Agent) is **explicitly invited to challenge, refine, or improve** these areas during implementation:
1. **Slot Addressing Stability in `pristine_empty_slots`:** Should empty slots be indexed by `(box_index, seg_index)` + `Box 0`/`choice`/`location` semantic key, or by `story_packet.source_fields()` ordinal, and how should `PA-04` registered continuation boxes (which legitimately carry `DEF-01` `" "` until edited) interact with `MISSING_EMPTY` detection?
2. **Japanese Detection False Positives:** How to cleanly handle intentional Japanese punctuation (`「」`, `…`, `♪`), sound effects, emoticons/kaomoji (`(；´Д｀)`), or character/skill names that legitimately keep a single symbol without spamming `UNTRANSLATED_JP` — while still catching real untranslated JP dialogue?
3. **CDN Sync Ergonomics & Timeouts:** When `RedirectedResources/` has hundreds of installed bundles and dozens are missing from `D:\CDN`, should Kyouka sync chunk IDs cleanly with progress feedback and allow cancelling before starting the scan?
4. **Repair Transplant Strategy on Drifted CDN (`TruthVersion` Change):** When pristine CDN has the same box count vs a slightly shifted box count (e.g., Cygames patched 1 line), what is the cleanest fail-closed boundary between safe auto-transplant vs steering the user to Backup / Re-translate?
5. **Modular Split & Batching:** Feel free to structure the implementation cleanly across 2 focused local checkpoints (Batch 1: core engines + Kyouka auto-rename + CLI; Batch 2: GUI modals + menu wiring) or suggest a cleaner module breakdown if appropriate.

---

## 8. Execution & Verification Roadmap

1. **Batch 1 (Smart Agent — Core + Kyouka Auto-Rename + Auto Story CLI):** Bump `__version__ = "1.6.2"`, implement Pillar A (`story_family`, `inject_workflow`, `inject_dialog`), Pillar B (`core/bundle_integrity.py`), Pillar C (`core/translation_inspector.py`), and `story.bat` CLI/Launcher Opsi 7 & 8. Fast gate only (UTF-8-SIG compile, AST zero-`import misora`, fresh-process Rule 22, `0` `.pyc`) -> 1 local checkpoint commit.
2. **Batch 2 (Smart Agent — Desktop GUI Modals & `Tools` Menu):** Implement `ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/translation_inspector_dialog.py`, host kernel wiring, and `Tools` menu entries (preserving `ChromeMixin` 16/16 AST lock & Dark/Daylight parity). Fast gate only -> 1 local checkpoint commit.
3. **Final Consolidated Gate (Chores Agent — 1×):** Add suite #48 (`tests/test_v162_integrity_and_translation_inspection.py`), verify all 48 headless CI suites + isolated Live Windows Tk suites, sync docs & regenerate N-4 (`CHECK PASS`), push `release/v162-integrity-and-inspection` -> PR -> Hosted CI 3/3 GREEN -> merge!
