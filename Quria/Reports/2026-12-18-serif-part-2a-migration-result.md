# Quria Serif Part 2A migration result

Date 2026-12-18

## Verdict

**PASS for isolated preparation.** The candidate contains 524 active Serif PNGs. All 759 deferred synthetic PNGs remain outside the candidate runtime tree, with verified backups. No source commit, push, PR, merge, release, production promotion, Name activation or game deployment was performed. Lead review and separate publication authorization remain pending.

## Bases and preservation

- Quria checkout `codex/name-calibration-experiment` at `f3ec447bce2c2afa12ab091a9901b9e207274fd1`, version 0.1.6. Local dirty work was retained.
- Original PriconneRe-TL checkout `feat/glossary-v3-ballot-h-and-voices-wave1` at `4c47d723c25014b7df3ca2fbd90df7679500b4c2`. Fresh remote master and candidate HEAD both `5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2`.
- Candidate `D:\PriconneRe-TL-serif-part-2a-candidate`, branch `feat/serif-part-2a-migration`. Changes are local and uncommitted. Original checkout was not cleaned, reset or stashed.
- Original status and HEAD matched before and after. Quria had 2,100 status rows, PriconneRe-TL 766 with all untracked files expanded. Status SHA-256 values were `4188d384e273614d9524d6e83919c0ef55d89472c0b98e1e50dc9807c954c44b` and `9263c0285ea215fb9178df0864eca410b542a60b9354e831e130f5b1eed4cef9` respectively.
- Public GitHub API showed zero open Quria PRs and one unrelated PriconneRe-TL PR, #125. Neither remote base had an exact-head Actions workflow run returned. No hosted CI result is claimed.

## Inventory and migration

The original contained 1,802 Serif PNGs. All 1,043 master-tracked Serif files matched their Git blob identities in the original checkout before migration.

- Archived 502 Crunchyroll originals losslessly to `reference/crunchyroll/serif/`. Verified 502/502 SHA-256 matches.
- Moved 23 root human overrides into flat Manual. Removed 17 Global copies only after byte-identical comparison against the matching Manual file.
- Retained 81 official Global PNGs. Moved 420 tracked transformed official PNGs from Re_Image to Re_Fit without rendering.
- Active counts are Global 81, Manual 23, Re_Fit 420, Re_Image 0. Of 502 official identities, 501 are active and `chara_serif_113701_04.png` remains among the 759 deferred files.
- All 759 deferred files matched their original paths and backup hashes. The original files remain in the original checkout. The backup is under `D:\PriconneRe-TL-serif-part-2a-preserved\deferred\`, outside runtime roots.
- Verified 368 protected original files comprising all 365 Name files and three Serif PSDs. All 353 candidate Name PNGs matched the original bytes. Ignored PSDs remain in the original checkout.
- Quria's AlphaSwap scope helper returned 524 normalized keys. The portability guard returned 524 names. An additional case-folded normalized scan of candidate Alpha found zero collisions. The configured checkout has no plugins/AlphaSwap directory. Live external roots remain unverified.

## Hash evidence

Local preservation directory `D:\PriconneRe-TL-serif-part-2a-preserved\` contains the following manifests. The archive manifest is in the candidate.

- Candidate `reference/crunchyroll/serif/SHA256SUMS.txt` — `8f3b00eee520485ae63e8bac31cfe17939c00c347e984c451d10699938b91ebb`
- `active-SHA256SUMS.txt` — `75f9bc878a4cefeae2dafa49166172b0c51dc81ab9c2fdae4975fab0c9924a0b`
- `deferred-SHA256SUMS.txt` — `c32c29bb39cfe35e2ab48ed3f4336a7d1c3103a8067461ca3deff4a4f7bea52a`
- `protected-original-SHA256SUMS.txt` — `1c7d909e722f4e0a7f84fbe3d8386fb5d92c4f796b4e4b033d80eaaf08e0dfff`

## Packaging and conversion

Static inspection of the master release workflow confirms it packages the contents of src. The reference archive is outside src. The conversion script is invoked with `src/BepInEx/Translation/en` as its target, which also excludes the archive. No release packaging or PNG conversion was executed.

## Offline validation

Used the existing Quria checkout with `PYTHONPATH=src`, bytecode writes disabled, and an isolated configuration and work directory under the preservation directory's offline folder. The independent Serif reference root points to the candidate archive. The local SQLite `D:\Kyouka-Asset-Explorer-Beta\master.db` was opened read-only. The initial preflight used a different SQLite file lacking unit_data and was corrected before the run. The validator and test_serif_module SHA-256 values matched the accepted Part 1 hashes. Part 1 suites were not repeated.

- Serif preflight passed with optional override warnings.
- `python -m quria.cli.main run --config <offline/config.json> --module serif --offline --no-render-drafts --no-embed-images` exited 0. Scanned 1,277 JP PNGs, with 17 EXISTING, 81 EXACT_MATCH, 421 SPECIAL_STYLE_REVIEW and 758 UNMAPPED_TEXT. The isolated workspace contains 81 exact stages, 276 squeezed reviews, 144 unwrapped reviews, 758 missing-master copies and zero rendered drafts.
- `python -m quria.cli.main validate --config <offline/config.json> --module serif --offline --no-git-check` exited 0. The Git cleanliness check was skipped because the authorized candidate migration intentionally changes protected paths. All protected and active file hashes were independently checked before and after the run.
- `python -m quria.cli.main promote --config <offline/config.json> --module serif --offline --no-fan-out` exited 0 in dry-run mode. Zero promotions and 501 skipped. No apply flag was supplied.
- Offline `quria_serif/reports/manifest.csv` SHA-256 `eba4d0cef0f3a18edab692583b94630efb116ac15a7753ff2734d045b81191e7`.

Logs under `offline/` in the preservation directory

- `preflight-final.log` — `e0105d30f095b662c857a46dfd1f6b8b5b745c5f689eb583ad66dbc52dbdeeac`
- `run.log` — `aece9d8e7a7c0e9366b43078a97aa1b073f0506dde5a2c508ef770a9c0b825c3`
- `validate.log` — `85eba1e4ae16dc530afa4ead7dc573b44f4cf9ef86ae538d9b9346d8620664fb`
- `promote-dry-run.log` — `e16f34ed0fdf7fdad4cd53dcedf955754e97543cf3e763472df8312f01e260b8`

## Remaining gates

The 759 synthetic files remain deferred and their provenance is unverified. The 758 unmapped JP text entries remain unresolved. Live game installation and external loader roots remain unverified. No full-coverage or deployment readiness claim is made. Lead review and separate authorization are required before any source publication or production activation.
