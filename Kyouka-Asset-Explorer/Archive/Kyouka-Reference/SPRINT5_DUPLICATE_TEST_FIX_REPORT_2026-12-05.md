# Duplicate Test Method Fix Report (2026-12-05)

- **Branch:** `feat/alias-synonym-catalog-1.0.100`
- **Previous HEAD:** `8c143b7e2909cd4b8619dcd2ca114f781b437cdc`
- **New HEAD:** `d1140602d95e351223e53b16e51710be9db1ceb8`
- **Pushed to:** `origin/feat/alias-synonym-catalog-1.0.100`
- **Version:** `1.0.100` (unchanged; test-only fix, not merged)

## Change Summary (`tests/test_alias_catalog.py`)

- Removed the misplaced duplicate `test_oversized_user_aliases_over_256kib_is_ignored_with_warning` block (`19` lines) that had been spliced into `UserAliasPersistenceTests.test_malformed_user_aliases_degrade_safely_and_refuse_overwrite`.
- Restored `test_malformed_user_aliases_degrade_safely_and_refuse_overwrite` as one unbroken test method executing `save_user_alias_character`, `delete_user_alias_character`, `corrupt_bytes` preservation, and `.corrupt.*.bak` assertions.
- Verified `UserAliasPersistenceTests` contains the 4 distinct test methods with zero duplicates:
  - `test_user_override_precedence_and_atomic_save_delete`
  - `test_malformed_user_aliases_degrade_safely_and_refuse_overwrite`
  - `test_unsupported_schema_version_warns_and_degrades_safely`
  - `test_oversized_user_aliases_over_256kib_is_ignored_with_warning`
- Diff: `1 file changed, 19 deletions(-)` (`tests/test_alias_catalog.py`).

## Validation

- **`python -m unittest tests.test_alias_catalog tests.test_metadata_catalog -v`:** `Ran 50 tests in 6.568s` — `OK`.
  - `test_malformed_user_aliases_degrade_safely_and_refuse_overwrite`: `ok`
  - `test_oversized_user_aliases_over_256kib_is_ignored_with_warning`: `ok`
