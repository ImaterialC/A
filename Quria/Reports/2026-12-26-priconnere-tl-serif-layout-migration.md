# PriconneRe-TL Serif provenance layout migration result

Date 2026-12-26

## Verdict

**PASS.** `Alpha/Serif/` on `ImaterialC/PriconneRe-TL` is reorganized into the 4-folder provenance layout (`Global/`, `Manual/`, `Re_Fit/`, `Re_Image/`) plus an outside-`src/` Crunchyroll reference archive. Zero AlphaSwap collisions verified with the real Quria Part 1 tree. Branch `feat/serif-provenance-layout` pushed for PR review; no PR opened, no merge.

## Bases and provenance

- Target repo `ImaterialC/PriconneRe-TL`, original checkout `C:/[Gacha]/PriconneRe-TL` (treated read-only; only `git fetch`/`worktree add` used).
- `origin/master` base: `f25e2bd275b63e45acfe746dbea75a2e4e4318d8` (exactly the expected minimum).
- New isolated worktree `D:\PriconneRe-TL-wt-serif-layout`, branch `feat/serif-provenance-layout`.
- Pushed commit: `29eabe7db22ed4f3e91723bd00345b8c57eaf825` (963 files changed, 502 insertions).
- Verified Quria Part 1 checkout `D:\Quria-Texture-Studio-wt-serif-part1` at `94ccd52f9de45d1a673e356b4a07927f0242f978` used for all collision and offline validation.
- Reference inputs: the prior `D:\PriconneRe-TL-serif-part-2a-candidate` and `D:\PriconneRe-TL-serif-part-2a-preserved` directories were no longer present at their original paths; both were recovered read-only from the Windows Recycle Bin (`$RG3PPXF` = candidate worktree containing `reference/crunchyroll/serif/`; `$R6257OI` = preserved manifests including `active-SHA256SUMS.txt`, 524 entries = 81 Global + 23 Manual + 420 Re_Fit). No input bytes were modified.

## Starting state on origin/master (`f25e2bd2`)

`src/BepInEx/Translation/en/Other/Alpha/Serif/`: 1,300 PNGs total — 23 loose root PNGs, `Global/` 98, `Re_Image/` 1,179 (per-character subdirs), no `Manual/`, `Re_Fit/`, or `Crunchyroll/` dirs.

## Changes (all inside `Alpha/Serif/` + `reference/crunchyroll/serif/`)

- Copied 502 lossless Crunchyroll original PNGs + `SHA256SUMS.txt` into `reference/crunchyroll/serif/` (outside `src/`). `sha256sum -c` verified **502/502 OK**.
- Moved the 23 loose root PNGs into flat `Serif/Manual/` via `git mv`.
- Removed exactly **17** `Global/` copies after `cmp` byte-identical comparison against the matching `Manual/` file: 17 identical, 0 hash differences, 6 Manual files had no Global counterpart. `Global/`: 98 -> 81.
- `git mv`'d the **420** transformed official PNGs `Serif/Re_Image/<Character>/` -> `Serif/Re_Fit/<Character>/` (74 character dirs) after SHA-256 verification of all 420 against the preserved `active-SHA256SUMS.txt` manifest (0 missing, 0 mismatches). No re-rendering.
- All remaining synthetic PNGs stay in `Serif/Re_Image/<Character>/` (759). Zero `Alpha/Serif/Crunchyroll/` files remain under `src/`.

## Final per-folder counts (committed tree `29eabe7d`)

| Folder | PNGs |
|---|---|
| `Serif/Global/` | 81 |
| `Serif/Manual/` | 23 |
| `Serif/Re_Fit/` | 420 |
| `Serif/Re_Image/` | 759 |
| **Total active Serif** | **1,283** |
| `reference/crunchyroll/serif/` | 502 PNG + `SHA256SUMS.txt` |

`git diff --name-only origin/master HEAD` touches only `src/BepInEx/Translation/en/Other/Alpha/Serif/**` and `reference/crunchyroll/serif/**`. `Alpha/Name/`, `Text/`, `docs/glossary/` and all non-Serif files untouched.

## Collision verification (Quria Part 1, `94ccd52f`)

```
verify_serif_alphaswap_scope(Serif) -> 1283 keys, 0 duplicates
verify_unique_active_filenames(Serif, excluded_dirs=(), serif=True) -> 1283, 0 duplicates
```

Exactly the expected 1,283 unique active PNGs (81 + 23 + 420 + 759).

## Offline Quria CLI validation (disposable config `D:\Temp\quria-serif-layout\config.json`, work dir `D:\Temp\quria-serif-layout\`)

Config: `active_en_dir` -> worktree root, `serif_reference_root` -> `<worktree>/reference/crunchyroll/serif`, `jp_textures` -> `D:\CDN`, `master_db` -> `D:\Kyouka-Asset-Explorer-Beta\master.db`, dictionaries -> worktree `Text/` files, `reference_mode=reference`, `embed_gallery_images=false`.

- `run --module serif --offline --no-render-drafts --no-embed-images` -> **exit 0**. JP textures scanned 1,289; EXISTING 23, EXACT_MATCH 81, SPECIAL_STYLE_REVIEW 427, UNMAPPED_TEXT 758, MISSING_MASTER 0, drafts 0. (Master drift vs 12-18: JP 1,277 -> 1,289, SPECIAL_STYLE_REVIEW 421 -> 427; UNMAPPED_TEXT unchanged at 758.)
- `validate --module serif --offline --no-git-check` -> **exit 0**: unique active filenames 1,283; staged exact clones 81 (10 padded); missing-master copies 758; draft-rendered PNGs 0.
- Zero mutations: SHA-256 snapshot of all 1,679 `Alpha/**/*.png` before vs after the run/validate is identical (`ALPHA IDENTICAL`); `git status` clean outside the committed change set.

## Scope compliance

- Original checkout, candidate, preserved dir, and Quria Part 1 checkout: read-only throughout.
- No `Alpha/Name/`, `Text/`, `docs/glossary/`, or non-Serif changes.
- All 759 synthetic Serif PNGs live on `origin/master` kept intact in `Re_Image/`.
- Only `feat/serif-provenance-layout` pushed to `ImaterialC/PriconneRe-TL` origin; no PR opened, no merge.
- No mismatch-rule triggers: all 17 Global dedup candidates byte-identical, zero collisions, no unexpected Serif drift.

## Remaining notes

- 758 unmapped JP Serif text entries remain unresolved (pre-existing; unchanged).
- Live AlphaSwap/plugin roots outside the repo remain unverified, same caveat as Part 2A.
