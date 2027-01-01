# Eris PC-parity local verification and push

**2027-01-01 | Blocked at the OFL smoke build | Smart Agent escalation**

[PR #37](https://github.com/ImaterialC/Eris/pull/37) received no update. Local branch `fix/v330-skill-plates-paragraphs` stayed at `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`. Verification used the [implementation handoff](https://github.com/ImaterialC/A/blob/e849722b0ad7f58df26db41195bab2f1d887e356/Eris/Reports/2027-01-01_PC-Parity-Font-Resize-Skill-Details-Handoff.md).

- **Preflight passed.** The worktree contained the 27 allowed feature paths and the pre-existing `docs/README.md` edit. Scoped `git diff --check` and separate whitespace checks for both untracked feature files produced no whitespace errors. The index was empty before and after verification. The README stayed unstaged and retained Git blob hash `d5f5c1c11d4f786190fb95bb26269bad6c40c39c`. No Eris source edits were made.
- **Compiler regression passed.** Installed fontTools 4.69.1 under Python 3.12. From `D:\Eris\compiler`, `python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short` yielded **47 passed, 2 skipped in 12.02s**.
- **Track A failed.** The installed CLI launcher initially could not import `eris_compiler`. Setting `PYTHONPATH=D:/Eris/compiler` resolved the launcher issue and ran the local code. The build fetched all three pinned OFL donor files into the requested scratch cache, then exited **1** before emitting composite bundles or a pack.

```text
build_pack (packager.py:235)
  build_fonts (builders/assets.py:214)
    build_composite_bundle (builders/composite_font.py:502)
      merge_composite_ttf (builders/composite_font.py:398)
        _prepare_donor_ttf (builders/composite_font.py:243)
          from fontTools.cu2qu.otf import otf_to_ttf
ModuleNotFoundError: No module named 'fontTools.cu2qu.otf'
```

The import runs before the CFF/CFF2 check, so even the pinned TrueType OFL donor reaches it. The Smart Agent needs to correct donor preparation for the supported fontTools dependency range and verify both TrueType and CFF inputs.

| Gate | OFL | Local FOT-HummingStd-D |
| --- | --- | --- |
| Composite build | Failed at donor preparation | Unverified. Local OTF present. |
| Bundle sizes and SHA-256 | Unavailable | Unavailable |
| Coverage, pack validation, and manifest/report flags | Unverified | Unverified |
| Miyako regex placement | Unverified | — |
| Archive stamping rejection via CLI | — | Unverified |

The cache-backed composite test, local C++/CTest, GitHub Actions, and MuMu #0 were not run. The scratch cache remains at `D:\Eris-Artifacts\pc-parity-smoke\cache`. No Eris staging, commit, push, or merge occurred.
