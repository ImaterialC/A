# Quria Serif Part 1 hash suffix regression result

## Verdicts

- Code regression PASS. Only the narrowly relevant test file changed during this assignment.
- Deployment coverage PARTIAL. The configured checkout contains 519 pre-migration collision groups. Live installation coverage remains unverified.

## Cause and correction

The failing test called `verify_unique_active_filenames`, which compares raw filenames for portability. Its `chara_serif_105801_03 [deadbeef].png` fixture has a different raw filename from `chara_serif_105801_03.png` and therefore does not trigger that guard. AlphaSwap normalization strips the suffix and the production Serif validator invokes `verify_serif_alphaswap_scope` before the portability guard. The test now calls the exact scope helper. The existing integration test also creates a hash alias and checks rejection through `mod.validate`, including the normalized key in the error. Promotion preflight was inspected and left unchanged. No production code changed.

## Final verification

PowerShell environment for all commands was `$env:QT_QPA_PLATFORM='offscreen'; $env:PYTHONPATH='src'`.

- Initial reproduction `python -m pytest -v tests/test_serif_module.py::TestSerifModule::test_zero_duplicate_validation_consistent_with_alphaswap_scope` exited 1 with the reported subtest failure.
- Targeted pytest for `test_zero_duplicate_validation_consistent_with_alphaswap_scope`, `test_serif_alphaswap_keys_match_ordinal_recursive_loader_scope`, and `test_full_serif_run_guardrail_roundtrip_validate_and_promote` in `tests/test_serif_module.py` exited 0 with 3 passed and 9 subtests passed.
- `python -m pytest -v` exited 0 with 97 passed and 50 subtests passed in 40.25 seconds.
- `python -m unittest discover -s tests -v` exited 0 with 85 tests passed in 39.855 seconds.
- Final SHA-256 `src/quria/core/validator.py` `5036424079026E98802E7BDFE2CDE5591496AA20AF8B83392D79A67DC54F458C` and `tests/test_serif_module.py` `17F86125435AE84D1D014F88EBADCB4FB8C7DCD9EC52BCC03D82F73F707BC49C`. Hashes unchanged after suites.
- Branch `codex/name-calibration-experiment` at `f3ec447bce2c2afa12ab091a9901b9e207274fd1`. Pre and post status each had 1,673 entries. Existing mixed work was preserved. The test file diff against HEAD is 134 additions and 6 deletions including prior work.

## Checkout scan

Read-only call to `verify_serif_alphaswap_scope` on `C:/[Gacha]/PriconneRe-TL/src/BepInEx/Translation/en/Other/Alpha/Serif` with the configured Alpha extra root and the absent `plugins/AlphaSwap` directory. Alpha and Serif exist. The configured extra resolves to Alpha. `local.alphaswap.cfg` has an empty language override and `AutoTranslatorConfig.ini` specifies `en`. `plugins/AlphaSwap.dll` SHA-256 is `AAA85B40AE986025B53BA8853DEA16DAD2EB687AA6FCB0DDB9FEE9E695A71245`, matching the audited binary. The plugin directory is absent in this checkout. The scan found 1,802 active Serif files, 1,283 normalized keys and 519 collision groups. Examples include `chara_serif_100101` and `chara_serif_100101_01` in Crunchyroll and Re_Image/Hiyori, and `_02` in Crunchyroll and Global/Hiyori. These pre-migration collisions are expected. The live game installation and any external deployment roots remain unverified.

Part 2 remains HOLD. No migration, asset changes, game launch, rendering, source publication, version bump or PR was performed.