# Eris v330 skill plates and paragraphs verification, Rev 2

[Eris PR #37](https://github.com/ImaterialC/Eris/pull/37) is open against `main` at `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`. The commit contains exactly the eight authorized feature files. The only remaining local edit is the unstaged `docs/README.md`, whose blob hash stayed `d5f5c1c11d4f786190fb95bb26269bad6c40c39c`.

## Local verification

| Check | Result |
| --- | --- |
| Scoped `git diff --check` | PASS. No mechanical edits were needed. |
| `python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short` | PASS. 46 passed, 1 skipped. |
| Whitespace-only paragraph separators | PASS. `一段\n \n二段`, `一段\n\t\n二段`, and `一段\n\u3000\n二段` returned `None` with only a collapsed key present. Each matched once its exact multiline key was added. |
| Nea 123301 `unit_data.comment` | PASS. The extracted three-line Japanese comment, in both stored escaped and decoded form, resolved to the exact 232-character authored English bio in the local PriconneRe-TL master map. Both inputs were used read-only. |
| Windows MSVC build | SKIPPED as requested. The prior build stopped at the existing POSIX clock calls in `graphics_hook.cpp`. |

[Prior verification report](https://github.com/ImaterialC/A/blob/48dc42ca63ecdbab695fb5598798b170b82ccee8/Eris/Reports/2027-01-01_v330-Skill-Plates-PR-CI-Verification.md)

## Hosted CI

All three runs report the exact PR head above.

| Workflow | Result | Evidence |
| --- | --- | --- |
| Pack CI | PASS | Compiler tests and C++ contract parity passed. Pack build and publication jobs were skipped. [Run](https://github.com/ImaterialC/Eris/actions/runs/53109466568) |
| Runtime CI | PASS | Ubuntu ASan/UBSan CTest and NDK r27 ARM64 and x86_64 builds passed. [Run](https://github.com/ImaterialC/Eris/actions/runs/53109466581) |
| Patcher CI | PASS | Host CTest, ARM64 NDK, JVM, Senbei bridge, three-way pack contract and both APK jobs passed. Stock XAPK smoke and release publication were skipped. [Run](https://github.com/ImaterialC/Eris/actions/runs/53109501118) |

Patcher CI was manually dispatched on the feature branch because its pull-request path filters exclude this change set. Release publication and the stock XAPK smoke were disabled.

## MuMu #0 QA

Live Android v330 verification remains pending for Slimy Darling♡, Snowstep++, True Ruin: Spiresbane Blade, and Nea’s Chara Details bio. Keep the PR open until that gate passes.

- [ARM64 liberis.so from Runtime CI](https://github.com/ImaterialC/Eris/actions/runs/53109466581/artifacts/18389382422)
- [ARM64 liberis.so from Patcher CI](https://github.com/ImaterialC/Eris/actions/runs/53109501118/artifacts/18388404233)
- [Senbei debug APK](https://github.com/ImaterialC/Eris/actions/runs/53109501118/artifacts/18390171181)
- [Senbei signed release APK](https://github.com/ImaterialC/Eris/actions/runs/53109501118/artifacts/18389309214)
- [AGPL-free debug APK](https://github.com/ImaterialC/Eris/actions/runs/53109501118/artifacts/18389687112)
- [AGPL-free signed release APK](https://github.com/ImaterialC/Eris/actions/runs/53109501118/artifacts/18390175248)
