# Wave 2A (`1.0.103`) Execution Report — NGUI `UIAtlas` JSON, `Elements.SubtitleData` JSON, & Derivative Layout Batching

- **Date:** 2026-12-06
- **Base `main` SHA:** `ca41198e9703229699b87c6d5fa4cbebc4dba3ca` (`1.0.102`)
- **Branch:** `feat/wave2a-uiatlas-subtitle-batch-1.0.103` (pushed to `origin`; **not merged**)
- **Latest Pushed Commit SHA:** `239149a9f74aa4cc79390ff471c66ff6edf3bd56` (follows `698e10940a939432895057a1a18806efa6d42357`)
- **Scope:** Issue `#150` (Part 2 — NGUI `UIAtlas`), `#152` prerequisite (`Elements.SubtitleData`), `PR #153 P1-2` (`DerivativeLayoutSession` / `batch_derivative_claims`), version `1.0.103`, plus P0/P1 Lead-Audit fixes on PR `#154`.

## P0 & P1 Lead-Audit Fixes (`239149a9`)

1. **P0 — Lazy `Texture2D` Reads & Cross-Platform Path Keys (`src/monobehaviour_extractors.py`):**
   - `extract_monobehaviour_structures()` collects lightweight `texture_objects` references during the initial `env.objects` scan without calling `obj.read()`.
   - Returns `(0, 0, [])` immediately when `not monobehaviours` (zero `Texture2D.read()` calls on non-`MonoBehaviour` bundles).
   - Populates `textures_list` / `textures_by_key` lazily via `_ensure_textures_loaded()` **only** when an enabled `UIAtlas` `MonoBehaviour` passes TypeTree validation and is about to build its payload (never for `SubtitleData`, gated-off profiles/settings, or stripped TypeTrees).
   - Stores normalized casefolded keys (`_path_key(target_path)`) in `emitted_path_keys` for Windows/Linux parity.

2. **P1 — Cross-Process Race-Free Pre-Write Batch Claiming (`src/derivative_layout.py`, `src/asset_bundle.py`, `src/files/bundle_file.py`, `src/monobehaviour_extractors.py`):**
   - Added `DerivativeClaimRequest` and `DerivativeLayoutSession.preclaim_batch(requests)` in `src/derivative_layout.py`: acquires `_layout_transaction_lock` once, reads latest on-disk claims, allocates collision-free paths for all pending requests, writes `.kyouka_derivative_layout.json` at most once when any claim is new, and caches `source_identity -> Path`.
   - `AssetBundle.extract_matching()` pre-claims all matching, enabled, non-`.skel` `BundleFile` outputs in one `preclaim_batch(...)` call **before** extracting any file to disk.
   - Dynamic sniffed `.skel` outputs in `BundleFile.extract()` pre-claim their sniffed `final_name` via `layout_session.preclaim_batch([skel_req])` before writing `.skel`/`.json`/`.txt`.
   - `extract_monobehaviour_structures()` builds all eligible `UIAtlas`/`SubtitleData` payloads in memory, pre-claims all output paths in one `preclaim_batch(...)` call, and only then atomically writes JSON files.

## `git diff --stat`

### Fix Commit (`698e1094..239149a9`)

```text
 src/asset_bundle.py                    |  18 +++
 src/derivative_layout.py               | 122 +++++++++++++++--
 src/files/bundle_file.py               |  91 ++++++++++---
 src/monobehaviour_extractors.py        | 233 +++++++++++++++++++++------------
 tests/test_monobehaviour_extractors.py | 133 +++++++++++++++++++
 5 files changed, 483 insertions(+), 114 deletions(-)
```

### Full PR Branch (`origin/main..HEAD`)

```text
 IMPLEMENTATION_STATUS.md               |   4 +-
 LEDGER.md                              |   2 +-
 README.md                              |   2 +-
 docs/ledger/UNITY_PIPELINE.md          |   8 +-
 src/__init__.py                        |   2 +-
 src/asset_bundle.py                    | 184 ++++--
 src/derivative_layout.py               | 356 ++++++++++--
 src/files/bundle_file.py               | 104 +++-
 src/monobehaviour_extractors.py        | 993 +++++++++++++++++++++++++++++++++
 tests/test_monobehaviour_extractors.py | 967 ++++++++++++++++++++++++++++++++
 10 files changed, 2499 insertions(+), 123 deletions(-)
```

## Validation & Regression Results

- **`compileall`:** `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **PASS** (exit `0`).
- **Focused Wave 1 + Wave 2A suite:** `python -m unittest tests.test_monobehaviour_extractors tests.test_wave1_skel_and_flatten -v` -> **`Ran 23 tests in ~4s` — `OK`**.
  - `test_zero_eager_texture2d_reads_on_skip_and_non_uiatlas_bundles`: **ok** (`0` `Texture2D.read()` calls across 5 skipped `Texture2D`s and `0` calls on a `Texture2D` + `SubtitleData` bundle).
  - `test_preclaim_commits_registry_before_first_derivative_file_write`: **ok** (`_write_claims_atomic` called once for 20 items, strictly before the first `BundleFile._extract_image` disk write).
- **Full `unittest` suite:** `python -m unittest discover -s tests -v` -> **`Ran 644 tests in 98.279s` — `OK (skipped=5)`**.
  - `test_real_atlascommon_bundle_matches_reference_628_sprites_and_uv`: **ok** (`sprite_count == 628`, `2048x2048`, deduplicated to 1 `AtlasCommon.atlas.json`, exact `mSprites` parity + `AtlasCommon.png` crop parity).
  - `test_real_movie_210800901_subtitledata_extraction`: **ok** (`record_count == 31` in `movie_210800901.subtitle.json`).
