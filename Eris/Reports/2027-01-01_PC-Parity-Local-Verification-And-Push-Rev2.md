# Eris PC-parity local verification and push (Rev 2)

**2027-01-01 | Local verification for PR #37**

- [Implementation handoff](https://github.com/ImaterialC/A/blob/e849722b0ad7f58df26db41195bab2f1d887e356/Eris/Reports/2027-01-01_PC-Parity-Font-Resize-Skill-Details-Handoff.md)
- [Previous verification blocker](https://github.com/ImaterialC/A/blob/bee2d9d1a3d6dfbd887c3954a4c24686f63bfbb7/Eris/Reports/2027-01-01_PC-Parity-Local-Verification-And-Push.md)

## Preflight and compiler tests

- Started on `fix/v330-skill-plates-paragraphs` at `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`. The worktree contained exactly the 27 feature paths and the pre-existing `docs/README.md` edit. The index was empty. Scoped whitespace checks produced only Git line-ending conversion warnings. No mechanical source edits were needed.
- `python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short` from `D:\Eris\compiler` under Python 3.12.10 reported **47 passed, 2 skipped in 7.13s**.
- The gated `tests/test_unityfs_and_assets.py::test_composite_font_build_from_pinned_donors` reported **1 passed in 8.36s**. Pointing the test at the SHA-keyed cache directory initially returned `skipped:no-donors` at the build assertion because the fixture requires flat filenames. The passing run used temporary copies of the three cached donors in a flat directory and removed the copies afterward.

## Real-corpus smoke builds

Both builds used the local module via `PYTHONPATH=D:/Eris/compiler python -B -X utf8 -m eris_compiler.cli`, the `priconne-retl-en.json` profile, the local English translation tree, and the shared scratch cache. The build outputs are in `D:\Eris-Artifacts\pc-parity-smoke\ofl` and `D:\Eris-Artifacts\pc-parity-smoke\humming`. Track A used `--fetch-font-donors` and Track B used the local `FOT-HummingStd-D.otf` via `--jp-donor`.

| Track | Bundle in `fonts/composite-v1/` | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| A (OFL) | `font_base.unity3d` | 2,026,398 | `2d87e27bf2b850b207c7e57fbf779022169bdcd8adce49d77ed166846e5757fa` |
| A (OFL) | `font_nunitoextrabold.unity3d` | 352,324 | `431e11cae97b8fe4f275e64a1cb9a27a677b4b521c1d9d7958d35af1385ae0a7` |
| B (local Humming) | `font_base.unity3d` | 2,782,501 | `d7e38f1d6a8193ae285055e00f2ebce413fd015d713989733b98169360a05954` |
| B (local Humming) | `font_nunitoextrabold.unity3d` | 348,254 | `516e68494a3ba032fecf840125e3a6f20f5d70383d97aa9610df61e34278e886` |

- Track A ExtraBold was smaller than Bold. Both per-font `coverage.json` entries declared `OFL-1.1`, and the pack set `capabilities.composite_fonts` to `true`. Miyako’s `^一定時間無敵状態になる$` appeared in `ui_regex.json`. The phrase was absent from the emitted `const_text.json` and from `ui_paths.json["*"]`.
- Track B set both `capabilities.composite_fonts` and `capabilities.proprietary_local_font` to `true`. Both faces covered `►` (U+25BA), `♫` (U+266B), and Japanese code points U+3042, U+30A2, and U+65E5 in the emitted ranges. Both font entries declared `PROPRIETARY-LOCAL+OFL-1.1`.
- Track B archive stamping guard exited **2** with `--jp-donor cannot be combined with --stamp-archives (local proprietary JP donor builds are not releasable)`.

Both builds exited 0. Both `validate-pack <output-dir> --verify-font-objects` invocations exited 0 with `[PASS] Pack validation succeeded`. Bundle hashes, coverage, and Miyako placement were checked in the final core archives. UnityPy emitted fallback-version warnings during both builds and continued successfully.

## Delivery

[PR #37](https://github.com/ImaterialC/Eris/pull/37) was updated to [`ea9ace9fc4ecbece3a6d0d21ab8b75ba552d8c40`](https://github.com/ImaterialC/Eris/commit/ea9ace9fc4ecbece3a6d0d21ab8b75ba552d8c40). The commit contains exactly the 27 allowlisted files. Git confirmed the branch push from `2f4cf8b` to `ea9ace9`. The pre-existing `docs/README.md` edit stayed unstaged and retained blob hash `d5f5c1c11d4f786190fb95bb26269bad6c40c39c`. Build artifacts and donor files stayed local.

Local Windows MSVC/CTest, hosted CI results, and MuMu #0 live QA remain unverified. No GitHub Actions polling or merge was performed.
