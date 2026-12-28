# Misora Editor `v1.6.2` — Installed Bundle Integrity Checker, Recovery & Canonical Kyouka Auto-Rename Plan

- **Date:** 2026-12-29 (Asia/Jakarta)
- **Status:** PROPOSED PLAN (Awaiting Owner GO before coding)
- **Target Repo:** `ImaterialC/Misora-Editor` (`main@9ef3dff03fedb76c9f1da420fb303fc33cb7c8e2`, `__version__ = "1.6.1"`)
- **Next Version (`DEC-31`):** `1.6.1` -> `1.6.2`

---

## 1. Problem Statement & Verified Source Gaps

1. **Installed `.unity3d` Integrity Blind Spot:**
   - Currently, `_scan_redirected_resources()` (`core/story_workflow.py`) only checks filename match and `size > 0` (flagging 0-byte files separately). It does **not** verify UnityFS decompression, `TextAsset`/`MonoBehaviour` parsing, binary AST round-trip (`DEF-01`), non-target object immutability, leaked glossary markers (`XU003`), or structural/version parity against the pristine CDN bundle in `D:\CDN`.
   - A `.unity3d` file in `RedirectedResources/` can fail in-game or fail parsing due to:
     1. Truncated/0-byte write or corrupted UnityFS/LZ4/LZMA container (`Unable to open archive file`).
     2. Corrupted binary story AST / `MonoBehaviour` TypeTree (`StoryDocument.from_binary()`, `SubtitleData`, `LipSyncOthersData`).
     3. Outdated/drifted container or structural mismatch after a newer CDN `TruthVersion` update (record/box/object/CAB mismatch vs pristine CDN).
     4. Semantic/text damage inside a readable bundle (unresolved `[[G_...]]` / XU003 leaks, malformed ruby/NGUI tags, empty dialogue).
     5. Misnamed filename (e.g., bare Kyouka dump `0000021.unity3d` instead of game-readable `storydata_0000021.unity3d`).

2. **Verified Kyouka Bare-Filename Auto-Rename Gaps:**
   - **Auto Story (`core/story_family.py`):** Already accepts bare `0000021.unity3d` as CDN *input* (`ADV.source_names()`), and outputs `storydata_0000021.unity3d`, **but** `_scan_redirected_resources()` ignores bare `0000021.unity3d` (or bare `movie_...` / `lipsync_...`) if it already sits in `RedirectedResources/`, leaving invisible broken files that the game cannot load.
   - **Desktop GUI Inject (`core/inject_workflow.py:253`):** `build_inject_plan()` currently computes `t_dest = valid_dest_dir / d.path.name`. If a user opens a Kyouka bare-number dump (`0000021.unity3d`) in Misora GUI and clicks **Inject (`Ctrl+Shift+S`)**, Misora writes `RedirectedResources/0000021.unity3d` instead of auto-renaming to `RedirectedResources/storydata_0000021.unity3d`!

---

## 2. Core Architecture (`core/bundle_integrity.py` — Pure Stdlib + Lazy `UnityPy`, Rule 22)

Create a single shared pure-core engine consumed by **both** `Misora Auto Story` (`story.bat`) and the Desktop GUI (`Tools -> Check Installed Bundle Integrity...`), strictly honoring Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`):

### 2.1 Canonical Bundle Filename Resolver & Auto-Rename (`core/story_family.py` + `core/inject_workflow.py`)
- Add `canonical_install_filename(path_or_name, *, doc_kind=None, asset_name=None, doc=None) -> tuple[str, str | None]` in `core/story_family.py`:
  - `0000021.unity3d` (7-digit bare ADV) -> **`storydata_0000021.unity3d`** (also cross-checked against `TextAsset.m_Name` when loaded so non-story numeric files are never misrenamed!).
  - `movie_900672401.unity3d` -> **`storydata_movie_900672401.unity3d`**.
  - `lipsync_love_1812.unity3d` / `love_1812.unity3d` (when `doc_kind == "lipsync_others"`) -> **`lipsyncothers_lipsync_love_1812.unity3d`**.
  - Already-canonical names remain unchanged.
- **Desktop GUI Inject Auto-Rename (`core/inject_workflow.py` + `ui/dialogs/inject_dialog.py`):**
  - When `mode == "destination"` targeting `RedirectedResources`, `build_inject_plan()` resolves the canonical game-readable destination filename automatically and displays an explicit transparent note in the Inject preview table (e.g., `0000021.unity3d → storydata_0000021.unity3d (Auto-renamed for game)`).
  - Collision detection in `build_inject_plan()` runs on the *post-rename* canonical destination name so `0000021.unity3d` and `storydata_0000021.unity3d` cannot silently clobber each other.
- **Installed Scanner Misnamed Detection (`core/bundle_integrity.py`):**
  - Scans `RedirectedResources/` recursively (honoring PrincessRedirector exclusions: dot-dirs, `_disabled`, `_backup`, symlinks/reparse points) for BOTH canonical bundles AND misnamed bare-ID bundles (`[0-9]{7}.unity3d`, `movie_[0-9]{9}.unity3d`, `lipsync_<cat>_<id>.unity3d`).
  - Offers safe 1-click **Auto-Rename** (after verifying internal asset identity and checking for destination collisions; if a canonical sibling already exists, compares both instead of blind overwrite).

### 2.2 CDN Pre-Sync & Multi-Layer Integrity Audit (`core/bundle_integrity.py`)
1. **Stage 0 — Ensure Pristine CDN Originals (Auto-Download Missing Only):**
   - Check local `cdn_root` (`D:\CDN\a\<group>\assetbundle\`) for every installed bundle's ID.
   - If any pristine CDN original is missing (or user requests CDN refresh), invoke `core/story_kyouka.py::sync_story_bundles()` for only the missing/outdated bundle IDs (strictly `--mode skip --no-convert`, fail-closed if Kyouka is unconfigured — still allowing container/AST self-check offline with `cdn_missing` status!).
2. **Stage 1 — 6-Layer Verification Per Installed `.unity3d` (Bounded `ThreadPoolExecutor` + Cancellation):**
   - **L1 Filename:** Canonical game-readable name vs bare/misnamed Kyouka name.
   - **L2 Container:** Non-zero regular non-reparse file, valid `UnityFS` open via `UnityPy`, expected `TextAsset` / `MonoBehaviour` present, zero decompression error.
   - **L3 Binary / TypeTree Parse & Round-Trip:** Strict `StoryDocument.from_binary()` + `to_binary()` round-trip (`DEF-01`), or `SubtitleData` (exact float32) / `LipSyncOthersData` (`m_Script` + TypeTree) verification.
   - **L4 CDN Comparison (vs Pristine `D:\CDN` Original):**
     - Same `asset_name`, `path_id`, non-target Unity objects SHA-256 parity, and UnityFS/CAB integrity.
     - Structural AST comparison: box count / segment layout / record skeleton vs pristine CDN (detecting outdated TruthVersion structural drift or broken/missing records; gracefully recognizing registered PA-04 continuation boxes so intentional continuations aren't false-flagged as corruption!).
   - **L5 Content / Translation Sanity:** Unresolved `[[G_...]]` / `XU003` placeholder leaks, broken ruby/NGUI tags, or accidental all-empty dialogue.
   - **L6 Backup & Re-translate Availability Lookup:** Discover valid backups (`backups/*.bak_*.unity3d`, Tier-2 `BackUp Translation` sidecars/XUAT, Auto Story receipts/returns) and pre-verify candidate backup health.
3. **Diagnostic Verdict Categories:**
   - `OK` — Fully valid, canonical filename, matches CDN structure.
   - `MISNAMED` — Valid bundle, wrong Kyouka bare filename (`0000021.unity3d` -> `storydata_0000021.unity3d`).
   - `REPAIRABLE` — Readable translations, but container/non-target objects/TruthVersion/tags/sentinel drifted from pristine CDN; can be rebuilt cleanly onto fresh CDN bytes.
   - `CORRUPT` — Unreadable container, 0-byte, truncated binary, or irrecoverable AST mismatch.
   - `DUPLICATE_CONFLICT` — Same ID exists at multiple paths in `RedirectedResources/` (e.g., root vs `Auto/Misora/` or bare vs prefixed).

### 2.3 The 3 Recovery Actions (Explicit User Choice — Never Silent Overwrite)
Every non-`OK` bundle presents up to 3 clear recovery options (with a mandatory backup of the original broken file before any mutation):

1. **Diperbaiki (`Repair` — Evaluate & Rebuild Against Pristine CDN):**
   - For `MISNAMED` only: atomic rename to canonical `storydata_<id>.unity3d` (collision-guarded).
   - For `REPAIRABLE`: take the **pristine CDN `.unity3d`** as the clean base container, transplant verified translated text/speakers/segments from the installed bundle (matching by exact structural alignment first, or safe per-box alignment with preview diff if CDN TruthVersion added/changed lines), run full `save_bundle_*` 7-gate atomic verification (`DEF-01` + non-target SHA-256), and atomically replace!
   - If the installed file is completely unreadable (`CORRUPT`), mark `Repair` unavailable with the exact parse error and highlight Options 2 & 3.
2. **Restorasi dari Backup (`Restore from Backup`, if available):**
   - List verified candidate backups sorted newest-first (showing timestamp, source folder, size, and pre-verified health `PASS` so Misora never restores a corrupt backup!).
   - Also supports rebuilding from verified **Tier-2 / XUAT `BackUp Translation`** (`JP=EN`) onto the pristine CDN bundle if no `.unity3d` backup exists.
   - Restores atomically via `publish_file_atomic` / `os.replace` + fsync.
3. **Terjemahkan Ulang (`Re-translate`):**
   - Moves the corrupt installed file safely into a dated `_backup` / `backups/corrupt_quarantine/` folder (never deleting user files permanently!) so the game immediately stops crashing.
   - In **Auto Story CLI (`story.bat`)**: directly creates a fresh v4 run (`lib.create(selected_ids, ...)`) targeting the pristine CDN originals and launches dispatch (`Agent` / `Hybrid` / `ZIP` / `Web`).
   - In **Desktop GUI**: offers either (a) launch `story.bat new --ids <ids>` handoff, or (b) open the pristine CDN bundle(s) straight in Misora Editor for manual translation/re-inject.

---

## 3. Dual Entry Points (CLI + Desktop GUI)

1. **Misora Auto Story (`story.bat` / `core/story_launcher.py` / `core/story_workflow.py`):**
   - Add CLI action `story.bat check-integrity [--type adv|lipsync|movie|all] [--sync-cdn] [--fix-names]` AND Launcher menu option **`7 Check Installed Integrity`** (checking ALL installed bundles across ADV/LipSync/Movie, downloading missing CDN originals via Kyouka first if opted/needed, displaying a clear summary table + interactive per-file or batch menu for `[1] Auto-Rename Misnamed`, `[2] Repair vs CDN`, `[3] Restore from Backup`, `[4] Queue Re-translate`, `[0] Back`).
2. **Misora Desktop GUI (`Tools -> Check Installed Bundle Integrity...`):**
   - Add menu entry in `Tools` menu (`ui/mixins/chrome.py` — calling `self.on_open_bundle_integrity_checker` without adding methods or `tk.*Var` inside locked `ChromeMixin`!).
   - New standalone modal **`ui/dialogs/bundle_integrity_dialog.py`** (zero runtime `import misora`, single `Toplevel(parent=app)`, calm Batch 1 Dark/Light theme parity, background worker queue + cancel button honoring Rule 15):
     - Scope selector (`All Installed in RedirectedResources`, `Current File`, `Custom Folder`), checkbox `Ensure pristine CDN files first (Kyouka sync for missing IDs)`, progress bar, filterable `ttk.Treeview` (`File`, `ID`, `Family`, `Status`, `CDN Match`, `Backup`, `Details`), detailed CDN diff/error pane, and action buttons: **`Auto-Rename`**, **`Repair vs CDN`**, **`Restore Backup`**, **`Re-translate`**, **`Open in Editor`**.

---

## 4. Safety Invariants & Verification Plan

- **Zero Destructive Deletion:** Broken/misnamed files are quarantined/backed up before replacement or re-translation; NEVER delete user datamine/research assets.
- **Strict Architecture Locks:** Preserve single `tk.Tk()` root, 9-mixin MRO, `ChromeMixin` 16/16 AST lock, zero runtime `import misora` in `ui/**`, Rule 22 (`core/bundle_integrity.py` imports `UnityPy` lazily inside functions only), `PYTHONDONTWRITEBYTECODE=1`, and `0` `.pyc`.
- **Verification:** New pure-headless contract suite `tests/test_v162_bundle_integrity_and_autorename.py` (registered as suite #48 in `.github/workflows/ci-headless.yml`) covering: all 5 corruption/drift verdicts, bare Kyouka auto-rename (`0000021.unity3d` -> `storydata_0000021.unity3d`, `movie_...`, `lipsync_...`) in both GUI Inject and Integrity Checker, collision refusal, repair transplant vs CDN, verified backup restore, quarantine + re-translate queueing, and Kyouka missing-CDN sync integration + full 48-suite headless & isolated live-Tk gate + N-4 regen.
