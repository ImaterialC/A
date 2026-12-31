# PR #154 Final Polish Report — `feat/wave2a-uiatlas-subtitle-batch-1.0.103`

- **Date:** 2026-12-06
- **Branch:** `feat/wave2a-uiatlas-subtitle-batch-1.0.103`
- **Previous HEAD:** `239149a9f74aa4cc79390ff471c66ff6edf3bd56`
- **New HEAD:** `c85903b708e8f6377457b1d34987e5d2dbf68a7e`
- **Version:** `1.0.103` (unchanged; PR not merged)

## Summary of Implemented Fixes

### 1. P1-1 — Avoid `Texture2D.read()` on `UIAtlas` Skip Rerun
- **Files:** `src/monobehaviour_extractors.py`, `tests/test_monobehaviour_extractors.py`
- Added `_peek_object_name()`, `_collect_sorted_uiatlas_sprites()` (shared with `_build_uiatlas_payload()`), `_derive_prospective_uiatlas_meta()`, and `persist_claim: bool = True` on `_resolve_monobehaviour_target_path()`.
- In `extract_monobehaviour_structures()`, inside the `is_uiatlas` branch when `not should_overwrite`:
  - Derives prospective `atlas_name`, `preferred_container`, and a pre-texture deduplication key `(atlas_name.casefold(), pre_tex_digest)` from `tree.get("m_Name")` / `data.m_Name`, linked `Material` / `GameObject` metadata, and `Texture2D.peek_name()` without calling `Texture2D.read()`.
  - Checks `regex` against `f"{_sanitize_filename(prospective_name)}.atlas.json"` and resolves the prospective target path with `persist_claim=False` (plus intra-bundle disambiguation against `emitted_paths_in_bundle` when needed).
  - When `prospective_path.exists()`, records the casefolded path key in `emitted_paths_in_bundle`, records `pre_tex_dedup_key` in `seen_skipped_atlases`, increments `skipped += 1`, and `continue`s without calling `_ensure_textures_loaded()`.
  - Subsequent identical duplicate `UIAtlas` objects in the same bundle matching `seen_skipped_atlases` skip without reading `Texture2D` or double-counting `skipped`.
- **Tests:**
  - Updated `test_uiatlas_schema_v1_uv_math_dedup_flatten_prefix_and_skip_overwrite` to reset `tex.read_calls = 0` before the Skip rerun and assert `(0, 2, [])` and `tex.read_calls == 0`.
  - Updated `test_genuinely_different_uiatlas_with_same_name_disambiguates_deterministically` to also assert Skip rerun returns `(0, 3, [])` and `tex.read_calls == 0`.

### 2. P1-2 — Per-Item Path-Resolution & Pre-Claim Error Containment
- **Files:** `src/monobehaviour_extractors.py`, `tests/test_monobehaviour_extractors.py`
- Wrapped prospective path resolution (Skip fast path), per-item `preclaim_batch` preparation (`_monobehaviour_rel_location` + `_prepare_claim_parts`), and per-item target path resolution / disambiguation / `_write_json_atomic` in `try/except Exception as exc:`.
- Invalid items (such as Windows reserved device names like `CON.atlas.json` or Windows 260-char ceiling `ValueError`) record `f"{bundle_name}::{target_label} -> {exc}"` in `errors` and are excluded from `claim_requests` before `layout_session.preclaim_batch(...)` so valid sibling items in the same bundle still extract cleanly.
- **Test:**
  - Added `test_invalid_windows_reserved_uiatlas_records_error_without_blocking_sibling_subtitle` covering both canonical Skip mode and `flatten_extracted_output=True` + `REDOWNLOAD` (`preclaim_batch` path), verifying `extracted == 1`, `skipped == 0`, 1 `CON.atlas.json` error recorded, and valid sibling `.subtitle.json` written and parsed.

### 3. P2-1 — Competing-Worker Multiprocessing `preclaim_batch` Test
- **File:** `tests/test_monobehaviour_extractors.py`
- Added spawn-safe module-level worker `_mp_preclaim_worker` and `test_competing_processes_preclaim_batch_no_clobber` using `multiprocessing.get_context("spawn")`, `Barrier(2)`, and `Queue()`.
- Verified two competing worker processes concurrently calling `DerivativeLayoutSession(root).preclaim_batch(...)` for `Banner.png` with distinct `source_identity` values both exit `0`, receive distinct case-insensitive paths (`Banner.png` and `Banner__<8hex>.png`), write distinct intact bytes with zero clobber, and persist both claims in `.kyouka_derivative_layout.json`.

## Validation Results

All checks ran against the exact final workspace state before commit `c85903b708e8f6377457b1d34987e5d2dbf68a7e`:

1. `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> exit `0`
2. `python -m unittest tests.test_monobehaviour_extractors tests.test_wave1_skel_and_flatten -v` -> **Ran 25 tests in 2.679s — OK**
3. `python -m unittest discover -s tests -v` -> **Ran 646 tests in 101.656s — OK (skipped=5)**
