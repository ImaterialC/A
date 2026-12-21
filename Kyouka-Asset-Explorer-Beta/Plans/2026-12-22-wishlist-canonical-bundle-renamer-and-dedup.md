# Kyouka Wishlist — Canonical Plugin-Ready Bundle Naming, Retroactive Renamer & Anti-Duplicate Local Reuse

**Date:** 2026-12-22
**Status:** Wishlist / Feature Proposal (not yet scheduled ahead of active M-09 milestones)
**Baseline reference:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `4081ece72e758370e8eae8b380acaa377563bdbb` (`v1.0.133`, PR #188 merged)
**Related downstream context:** `ImaterialC/XUAT-for-Priconne` (`PrincessRedirector` v2.0.0) & `ImaterialC/PriconneRe-TL`

---

## 1. Problem Statement & Clarification of `prefix_extracted_filenames`

1. **Misaligned mental model on `prefix_extracted_filenames`:**
   - Currently (`src/derivative_layout.py`, Wave 1 `1.0.102`), `prefix_extracted_filenames` only affects **extracted derivative files** (`.png`, `.json`, `.txt`, `.lipsync.json`, `.atlas.json`, `.skel`), prepending `<bundle_stem>__` to inner extracted names.
   - It does **not** touch raw `.unity3d` bundle filenames.
2. **Legacy raw bundles & plugin compatibility (`PrincessRedirector`):**
   - `Cute.AssetManager.BuildAssetLocalCachePath*` requests canonical CDN bundle basenames such as `storydata_<id>.unity3d` and `lipsyncothers_lipsync_<family>_<id>.unity3d`.
   - Modern Kyouka downloads already preserve the canonical CDN basename (`a/storydata/assetbundle/storydata_0000011.unity3d`, `a/lipsyncothers/assetbundle/lipsyncothers_lipsync_love_1413.unity3d`), but older downloads / historical extracts on disk may still use stripped basenames (`0000011.unity3d`, `lipsync_love_1413.unity3d`, `love_1413.unity3d`) or live in reorganized directories.
   - When a file on disk has a stripped legacy name or was moved to another directory, Kyouka's normal `Skip` check looks only at the default category path + canonical filename and **downloads the bundle a second time** instead of recognizing the already-present bytes.

---

## 2. Requested Kyouka Capabilities (Wishlist)

### A. Main Menu Tool — Retroactive Canonical Bundle Renamer (GUI Top Menu / Tools)
- Place an explicit, opt-in utility in Kyouka's main menu bar (e.g., `Options` / `Tools` -> **`Normalize Existing Bundle Names (Plugin-Ready)...`**).
- Scans a user-selected directory (defaulting to Kyouka's configured `output_dir`, e.g., `D:\CDN`) for raw `.unity3d` files with stripped legacy names (starting with `storydata` and `lipsyncothers2` families, optionally manifest-verified for all `a/` assetbundle families):
  - `storydata`: `<rest>.unity3d` -> `storydata_<rest>.unity3d` (idempotent; skips files already starting with `storydata_`).
  - `lipsyncothers`: `lipsync_<rest>.unity3d` -> `lipsyncothers_lipsync_<rest>.unity3d`, and `<family>_<id>.unity3d` -> `lipsyncothers_lipsync_<family>_<id>.unity3d` (idempotent; skips files already starting with `lipsyncothers_`).
- **Safety contract:**
  - Always runs a **bounded Dry-Run Preview** first (showing `old -> new`, already-canonical skips, and collisions) and requires explicit confirmation before renaming.
  - Never overwrites an existing destination file (reports collision safely).
  - Never mutates file bytes (preserves raw SHA-256) and updates/reconciles local Kyouka inventory/content-index references cleanly where applicable.

### B. Canonical Naming Guarantee & Anti-Double-Download Reuse
- Keep the exact CDN manifest basename (`storydata_*.unity3d`, `lipsyncothers_lipsync_*.unity3d`, etc.) as the single canonical raw filename across all Kyouka downloads, previews, Explorer handoffs, and Delta Update.
- Prevent **double downloads** when an identical bundle already exists locally under either:
  1. a legacy stripped filename in the same category folder, or
  2. a different/flattened directory under the configured output root (or a user-configured secondary local archive directory).
- **Safe integrity rule (no false cache hits):**
  - Never trust filename similarity alone when reusing or adopting a file from another path/name.
  - Reuse/skip (or offer to adopt/move to canonical path) **only** when **both** exact declared byte size **and** manifest field-2 `content_md5` match the live manifest target (preserving Kyouka's byte-integrity guarantee).
  - Keep raw bytes read-only and never silently delete or move files outside the configured output root without explicit user consent.

### C. Clearer UI Wording for `prefix_extracted_filenames`
- Clarify the label/tooltip of `prefix_extracted_filenames` in `src/ui/download_right_panel.py` so users immediately understand it prefixes **extracted inner assets** (`<bundle>__<inner_file>`), distinct from raw `.unity3d` canonical CDN naming.
