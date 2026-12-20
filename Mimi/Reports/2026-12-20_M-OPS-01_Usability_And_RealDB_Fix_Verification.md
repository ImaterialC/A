# M-OPS-01 Real-MasterDB & Usability Fix Verification Report

- **Status:** **PASS — COMMITTED & PUSHED** to `origin/main`
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Commit SHA:** `4af4b5257686c7dbc168a7cbd7e2c23489efbfab` (base `9891aceb9b76b8633885bae9ffa4452e659d40e8`)
- **Diff:** `8 files changed, 370 insertions(+), 62 deletions(-)`

## Summary of Changes
- **Identifier alignment & diagnostics** (`protocol.py`, `manifest.py`, `github.py`, `zip_bundle.py`): aligned `ID_PATTERN` with `text_utils._INVALID_FILENAME_RE` so real Priconne variant IDs (`()`, `&`) pass safely while traversal, outer dots/spaces, control chars, and Windows reserved device names remain rejected with labeled diagnostic messages.
- **Scoped verification & pack-scoped abandonment** (`manifest.py`, `capacity.py`): added `required_ceiling()`, `abandoned_for_generation()`, `list_open_categories()`, and scoped `verify_generation(..., categories, unit_ids, limit, abandoned_packs)`. Removed the non-existent `WHERE generation_id = ?` SQL clause caught by pytest.
- **Non-poisoning trial & interactive UX** (`wizard.py`): added `--allow-unverified` (draft-only, does not set `synthetic_workspace: true`), enabled `--category`/`--unit`/`--limit` on `--reuse`, upgraded interactive `D` menu (`1/2/3`, `P`, `V`, `R`, `H`, `X`, `B`, `Q`), added category/max-packs prompts (`agent=2`, `github=5`, `zip=12`), `"Verifying selected workpacks..."` line, human-readable preview, interactive `precision` → `standard` prompt, and pack-scoped `--close`.
- **Tests & docs** (`tests/test_m_ops_01_dispatch_collect.py`, `docs/USAGE_GUIDE.md`): added `test_real_variant_workpack_ids_and_identifier_safety` and `test_scoped_reuse_pack_scoped_close_and_allow_unverified`; updated Section 5 of `docs/USAGE_GUIDE.md`.

## Verification Results
- **Ruff:** `py -3.12 -m ruff check --no-cache src tests` → **`All checks passed!`**
- **Pytest:** `py -3.12 -m pytest -q -ra` (isolated `MIMI_REPORTS_DIR`, `local_config.json` preserved byte-identically) → **`286 passed in 24.29s`**
- **Real-MasterDB read-only probe** (`g0003`, 1,479 open packs):
  - `list_open_categories` → **`0.017s`** (`17` categories, `1,479` open packs)
  - `verify_generation(categories=['Emblems'], limit=1)` → **`0.026s`** (`emblems_Emblems_p01_g0003_8d61ff64baff`, `req=(80, 508)`, fits `standard`)
  - `verify_generation(categories=['Character'], limit=2)` → **`0.024s`** (`character_Akari_100601_...`, `character_Akino_103201_...`, `req=(2, 52)`)
- **Preserved untouched:** `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `local_config.json`.
