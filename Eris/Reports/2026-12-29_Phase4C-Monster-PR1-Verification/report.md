# Phase 4C Monster Detail PR-1 verification

**Blocked at source publication.** The local compiler replay met the pinned expectations. The compiler suite passed 23/23, and the existing runtime host suite passed 5/5 with Windows-only build adaptations. GitHub has no PR-1 branch head. Both PR-1 CI workflows and the MuMu acceptance checks remain unverified. Escalation goes to the Phase 4C coding agent, with merge held for Lead review.

## Source and scope

- Reviewed the [pinned plan](https://github.com/ImaterialC/A/blob/ede09cf895769683c1eb05e7d53677eaed56964a/Eris/Plans/2026-12-29_Phase4C-Monster-and-Shadow-Descriptions.md), [evidence](https://github.com/ImaterialC/A/blob/ede09cf895769683c1eb05e7d53677eaed56964a/Eris/Plans/2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md) and [handoff](https://github.com/ImaterialC/A/blob/4fd9a4fc8347e4144c9eee3f6e5feb79b3ecd540/Eris/Reports/2026-12-29_Phase4C-Monster-PR1-Handoff.md).
- In ImaterialC/Eris, **git ls-remote --exit-code origin refs/heads/feat/phase4c-monster-probe** returned exit 2 and no ref. **git ls-remote --heads origin** listed only main at **10d86af722663c1aa5c00c1478a0e700976f022c** and chore/update-archive-refs at **9562ebbe6be61a37dcc4bace6f3e1d32a782a490**.
- The local feat/phase4c-monster-probe in D:\Eris-Phase4C-PR1 points to the pinned base. The tested changes are six unstaged tracked files plus untracked monster_probe.cpp and monster_probe.h. **git diff --check** passed for the tracked changes. There were no source edits, staging, commits, pushes or merges during verification.

| Local source fingerprint | SHA-256 |
| --- | --- |
| Raw stdout of git diff --binary HEAD, six tracked files | 7d939a8afae6ae09a7732e1a5e30f753ec73ac5f78b07cbfd7609ea3eda76e91 |
| runtime/src/hooks/monster_probe.cpp | c3ce12de4334301e7dd4684aca74ae8dcb956dc2a9465b4f938974a50968adbd |
| runtime/src/hooks/monster_probe.h | 64c4835c61fe568dc469568dde959da9194c7c0ec48e82991128d6f30671b385 |

## Compiler replay

Used Git archives for the baseline Eris compiler and tracked PriconneRe-TL translation tree at **b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6** (Text tree **e512260145eb443ee933eebfa005daed4bd79c05**). The default OLD_MasterDB exclusion applied. Both compilations ran the real extractor, corpus parser and MasterDB payload builder with the same read-only Expugn **7e7640cb.db**, SHA-256 **af8f202d54d02014fc7bd914cf40fdb8e2799b12f0a99a28461106d5dcece709**. The candidate used the local compiler files. The comparison covers the complete emitted MasterDB payload, with 355 tables and 178,585 cells on each side.

| Check | Result |
| --- | --- |
| skill_data[46] | 2,878 hits on both sides. 1,621 wording changes, 829 equal preferred values, 428 surviving fallback hits and 38 misses. |
| Yui skill 1002002 | “Deals moderate M.DMG to an enemy directly in front.” → “Deals medium magic damage to 1 enemy directly ahead.” |
| unit_enemy_data[12] | 1,952 hits on both sides. Only 314807 changed. The preferred wording starts “[Physical] A phantom guardian created by the creator of the Tower of Luna.” |
| Trimmed key 200803 | Preferred lookup succeeded only on the trimmed key. The emitted comment matched the baseline. |
| 2_MasterDB fallback | 680701, 680901, 681001 and 681101 retained byte-identical comments. Each lacked a preferred literal. |
| Invalid and conflicting preferences | Scratch controls used the actual parser and builder. A preference that dropped {0} yielded “Legacy {0}”. Conflicting preferences yielded “Legacy conflict”. A trimmed preferred key successfully overrode the legacy control. |
| Missing encounter override | All 262 pinned source cells stayed untranslated. The synthetic missing override was also omitted. |
| Unrelated columns | Zero changed cells outside the policy columns across the whole MasterDB payload. Zero cell additions or removals. The 744 table aliases were byte-identical. |

| MasterDB payload | Baseline SHA-256 | Local PR-1 SHA-256 |
| --- | --- | --- |
| master.json | 3f2d9d4564409a6198c54899552c6b8c08afa899fb220516638a2e0b8a07f8ba | fb8fcd043fe7547a530a214d584dd3992a3f2dba2d395fe7deeb785647c8cccf |
| master_tables.json | 4d87493dc85a362e7cb4a7b133b357bd93a1221965602846c10a0c90ed6464f4 | 4d87493dc85a362e7cb4a7b133b357bd93a1221965602846c10a0c90ed6464f4 |

This replay generated the two MasterDB files directly. Full ZIP assembly and validation were outside this replay.

## Existing tests

- **Compiler PASS.** Python 3.12.10, pytest 9.2.0. **python -m pytest -p no:cacheprovider -ra** from compiler/ gave **23 passed** in 7.41 s.
- **Runtime host PASS with Windows adaptations.** CMake 4.0.3, MSVC 19.44, x64 Debug, ERIS_BUILD_TESTS=ON. The repo build hit D8021 on **-Wextra**. A scratch copy with compatible warning flags reached graphics_hook.cpp:39, where pre-existing POSIX **clock_gettime(CLOCK_MONOTONIC)** is unavailable in MSVC. The successful scratch build also used **/utf-8** and a forced-include monotonic-clock adapter backed by **std::chrono::steady_clock**. Existing CTest binaries passed **5/5** in 0.39 s (eh_frame, story_modules, utf_and_text, config_and_manifest, translation_store). CTest ran with Debug and --output-on-failure. Android entry compilation, Ubuntu ASan/UBSan and live detours remain unverified.

## CI and downloaded artifact provenance

| PR-1 gate | Result | Run ID |
| --- | --- | --- |
| Runtime CI (liberis.so) | Blocked by missing remote ref. No dispatch. | None |
| Patcher CI | Blocked by missing remote ref. No dispatch. | None |

The GitHub CLI also had no authenticated session. The following SHA-256 hashes are from the supplied IDM archive. All three APKs embed the same ARM64 runtime, **8e4c67ba20915b8a712b3a699c9ddb338275b182e0bdb00e90a562a2f086ea1f**, which also matches the standalone runtime download and the runtime previously recorded for the base SHA. The report for that base lists [Patcher CI 52415871093](https://github.com/ImaterialC/Eris/actions/runs/52415871093) and [Pack CI 52392739664](https://github.com/ImaterialC/Eris/actions/runs/52392739664). The downloaded debug APK hash differs from that report's APK hash, so the earlier artifact identity cannot be assigned to the local APK. [Base QA provenance](../2026-12-29_Phase4A2-4B2-FullQA-10d86af7/report.md)

| Downloaded payload | SHA-256 |
| --- | --- |
| eris-android-app-debug.zip → app-debug.apk | 876d48bd7c7dc530092c0df12bfab0c1feb621d69cfd9f9bbc50b5c14a045316 |
| eris-android-app-agpl-free-debug.zip → app-debug.apk | 55a0646445a3c29bd4eadb7ce089c0beefe9e78d9bd048848c87dfaf5f635900 |
| eris-android-app-release-unsigned.zip → app-release-unsigned.apk | b685e71b4f4aac8816027a4cbe2f0906cfe9904ef2a27d025b49e2e903eb3f45 |
| eris-pack-en.zip, archive bytes | 725c0e7bbc421f47433bafaf156ead9afc5f3ecb8eac29cda3f597a1ad9e3e52 |

## MuMu #0 and handoff

**PR-1 unverified.** Eris_Test at 127.0.0.1:16384 needs an APK and embedded runtime matched to a published PR-1 head. The initial verification made no device changes. See the follow-up baseline below. The trace-free control, cold debug runs with custom font off/on, Sagittarius 301803 and Yui 600201 opens and reopens, and separate trials remain pending. There is no U+25BA Font.HasCharacter result or Android glyph verdict.

**Smart Agent escalation.** Reconcile the missing branch with the eight-file local handoff and identify the reviewed immutable source head, including both new probe files. Then verification can match Runtime CI and Patcher CI on that head, confirm JP 330 Build ID **ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703**, and run the MuMu matrix before Lead review. The compiler replay found no candidate defect in the exercised cases.

## Follow-up MuMu baseline control

- Attempted an in-place install of the IDM `eris-android-app-debug.zip` APK on Eris_Test. Android returned `INSTALL_FAILED_UPDATE_INCOMPATIBLE` because the Eris app signatures differ. The installed Eris app and game data stayed in place.
- Pulled the installed Priconne JP 330 ARM64 split. Its `liberis.so` SHA-256 exactly matched the runtime embedded in the IDM APKs (`8e4c67ba20915b8a712b3a699c9ddb338275b182e0bdb00e90a562a2f086ea1f`). The installed `libil2cpp.so` Build ID was `ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`. The runtime loaded the emulator's existing English pack at corpus commit `89f94f17f387b5aafa69801909caef812f49bd88`.
- Cold-launched at 20:01:29 emulator time. The active config directory had no `monster_detail.trace`. The game reached Home. Opened, closed and reopened Monster Details for Kokkoro (Princess)'s Shadow in Tower of Luna. English text and a scrollbar appeared. Several words broke mid-word in a narrow text column. A triangular marker was visible in the rendered text. The crash buffer was empty and the game process remained running. Screenshots and input used ADB, with no UI dump or config writes.
- This establishes a baseline on the matching installed runtime. Sagittarius 301803, Yui 600201, trial, and PR-1 `Font.HasCharacter` remain unverified.
