# Kyouka Asset Explorer branding and Unit CG

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: Local branch `fix/kyouka-branding-unit-cg` based on `5004b163`. In `src/cli.py`, PRESETS now offers Unit CG for `a/` in `bg2_assetmanifest` using `^bg_still_unit_[0-9]+\.unity3d$`. Removed UI & System Text and replaced Story & Bond CG Illustrations. Kept Visual Novel Backgrounds and manual Explorer access. Updated the Quick Guide. Removed Beta branding and old repository links across CLI, src/gui.py, src/db_updater.py, src/ui/{quick_guide_dialog,tray_controller}.py, assets/{splash,support}.py and the three Python launchers. Preserve existing preview edits in src/gui.py and src/dataminer.py separately.
- Test Focus: Local manifest 10071800 lists a/bg_still_unit_180931.unity3d. The existing output is a/bg/still_unit_bundleroot/still_unit_180931/still_unit_180931.png. Verify GUI and CLI preview, image conversion, exclusion of bg_bg_ and storydata_still_, saved recipes, titles and links.
- Remaining Chores: Syntax passed for all ten edited files. Runtime, extraction, Tier 2 and lint unverified. Update active Markdown branding and preset references, version and deliver source separately. Base Windows and Ubuntu validation passed but windows-exe failed. Check release build and new head CI before promotion.

## Release verification

[PR #215](https://github.com/ImaterialC/Kyouka-Asset-Explorer/pull/215) was squash-merged as `81101d7ca86c8df257622cf626fa017fa5e532f5`. The PR and merged main passed Windows and Ubuntu validation and the EXE build. Local Tier 2 on the PR head ran 190 tests with six skips and zero failures. The Unit CG resolver returned 431 targets for TruthVersion 10071800, including the supplied example bundle.

[v1.1.5](https://github.com/ImaterialC/Kyouka-Asset-Explorer/releases/tag/v1.1.5) is public with Kyouka.exe. The publisher recorded Discord delivery under message ID `1588251428588359903`. The release tag, local main and origin/main agree. The release worktree and feature branches were removed, and the original workspace retains its earlier preview changes.
