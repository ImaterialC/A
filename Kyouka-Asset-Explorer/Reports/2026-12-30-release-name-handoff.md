# Kyouka Asset Explorer release name

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local branch `chore/kyouka-release-name` based on [5cd87042](https://github.com/ImaterialC/Kyouka-Asset-Explorer/commit/5cd8704284ea2622a6c6551bc8bc770d128357d1). The three successful push workflows cover the base only.

- Updated GUI title, header, About and GitHub links, CLI banners and version output, splash, support, Quick Guide, tray, launcher descriptions and updater user agent. Aligned four existing test strings and the local origin URL.
- Repointed Kyouka converter paths and derived DB provenance metadata. Updated local Precia (including its example), Misora, Quria and Leave-it-to-Mimi settings. Removed a redundant obsolete local workspace entry. Database bytes were untouched.
- External code left unchanged. PriconneRe-TL glossary tests hardcode the derived DB in test_unit_name_composer.py line 12 and test_validate_glossary.py line 25. Kyouka-Reference temporary issue96 scripts use the old import root in step1_acquire_consttext.py line 6 and DB in step2_check_consttext_vs_master.py line 15. The archived Mimi sandbox uses it in tools/replay.sh line 12. Precia integrations and Mimi config mention it only in descriptive text.

## Test Focus

Check GUI and CLI branding, links, splash and tray, Story fixture resolution, converter discovery, Misora launch, Precia root and Quria/Mimi database access after restarting.

## Remaining Chores

Local changes only. Tests, lint, execution and changed-head CI remain unverified. The tracked project scan completed. Supplemental scans of ignored and untracked files were partial. Finish source Markdown branding and links, retain immutable evidence, check release version against main and handle PR delivery. Preserve unrelated Precia edits.
