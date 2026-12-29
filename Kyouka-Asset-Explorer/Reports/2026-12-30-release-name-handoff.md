# Kyouka Asset Explorer release name

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local branch `chore/kyouka-release-name` based on [5cd87042](https://github.com/ImaterialC/Kyouka-Asset-Explorer/commit/5cd8704284ea2622a6c6551bc8bc770d128357d1). The three successful push workflows cover the base only.

- Updated GUI title, header, About and GitHub links, CLI banners and version output, splash, support, Quick Guide, tray, launcher descriptions and updater user agent. Aligned four existing test strings and the local origin URL.
- Repointed Kyouka converter paths and derived DB provenance metadata. Updated local Precia (including its example), Misora, Quria and Leave-it-to-Mimi settings. Removed a redundant obsolete local workspace entry. Database bytes were untouched.
- Follow-up authorized. Updated PriconneRe-TL glossary tests (test_unit_name_composer and test_validate_glossary), both temporary issue96 Kyouka-Reference scripts and descriptive text in Mimi and Precia. Updated Mimi sandbox replay, default config and manifest in A. Replay accepts one legacy archive database if the current directory is absent. Historical transcripts remain unchanged.

## Test Focus

Check GUI and CLI branding, links, splash and tray, Story fixture resolution, converter discovery, Misora launch, Precia root and Quria/Mimi database access after restarting.

## Remaining Chores

Source edits outside A remain local. Check glossary DB access and replay with current and legacy archives. Tests, lint, execution and changed-head CI remain unverified. The tracked project scan completed. Supplemental scans of ignored and untracked files were partial. Finish source Markdown branding and links, retain immutable evidence, check release version against main and handle PR delivery. Preserve unrelated Precia edits.
