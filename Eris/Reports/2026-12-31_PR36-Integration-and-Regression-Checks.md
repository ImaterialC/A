# Eris PR #36 integration and regression checks

[PR #36](https://github.com/ImaterialC/Eris/pull/36) started at the [#34](https://github.com/ImaterialC/Eris/pull/34) merge `b462276`. [#35](https://github.com/ImaterialC/Eris/pull/35) had moved main to `b39140a`. The [integration commit](https://github.com/ImaterialC/Eris/commit/776ebc01c7c98a33508db8acc291575b7a5dd0f5) preserves both the submitted `b197bc2` tree's patcher and the unified text changes from main.

## What was checked

- **#34 Guided Update All.** Reviewed the five shared patcher files. The download preference, dialog and suspendable texture sync leave guided continuation, signer recovery, and the full Android story bundle check in place. The app unit suite includes `GuidedUpdateTest` and `GameSetupTest`.
- **#35 Unified text.** Resolved the only two conflicts in `builders/stories.py` and `packager.py`. Build UI before stories and pass both `wildcard_keys` and the timeline format into one story build. Checked the combined validator, runtime lookup and C++ tests. The new regression assertions check Home and story text, wildcard and fallback equality across formats and absence of duplicate fallback keys.
- **#36 Bulk downloads and story timelines.** The core JVM suite includes original ZIP redirects, a ZIP rooted at `BepInEx/`, size and SHA filtering, cleanup, threshold and space checks, five workers, simulated serial provider writes, retries, cancellation and the breaker. The compiler fixture comparison found identical counts and 11 byte-identical core files including all three Unity bundles. Only the timeline representation, story index, manifest and checksums differed.

## Evidence

- Local `python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short` from `compiler/` passed 44/44. `git diff --check` passed against the main parent.
- [Pack CI](https://github.com/ImaterialC/Eris/actions/runs/52955998496) passed 43 Python tests. The upstream-dependent Nunito test skipped on the runner and passed locally. Both loose and packed contract runs of `test_translation_store` passed.
- [Runtime CI](https://github.com/ImaterialC/Eris/actions/runs/52955998426) passed 7/7 host tests with ASan/UBSan and both ARM64 and x86_64 Android builds.
- [Patcher CI](https://github.com/ImaterialC/Eris/actions/runs/52955998411) passed core JVM tests, 7/7 CTest tests, the compiler-to-installer-to-runtime contract, AGPL-free APK builds and app unit tests, and Senbei debug and R8 release APK builds. The manual stock XAPK and signed release jobs skipped as configured.

## Merge

GitHub merged PR #36 to `main` at [3df2bab](https://github.com/ImaterialC/Eris/commit/3df2bab5c5b772612a75a712a82b2f3b1f62cadd). The merged tree matches the tested PR head byte for byte and contains both previous merge commits. Local main was fast-forwarded and the local feature branch removed.

Release generation retains the loose timeline default. Live MuMu #0 verification remains pending. The Phase 2B offset feasibility test is separate.
