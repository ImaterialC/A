# Eris Phase 4A-1 implementation handoff

[Approved Rev 2, §§1–5](https://github.com/ImaterialC/A/blob/1f9f5159a99735999cb74c7f4e846450fb02301b/Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md) · [Eris baseline](https://github.com/ImaterialC/Eris/tree/53433f508a29478b8635e51a9522b0ac50b341d6)

Source is uncommitted in `D:\Eris`. Include the new `runtime/src/data/story_assets.{h,cpp}` when staging. Phase 4A-2 remains untouched. No device trace or playback result is claimed.

## Changes

- `il2cpp_api` and `metadata_resolver` resolve typed candidates, log observed calls, inspect the live `CommandStruct` array and defer Unity version detection to `UIPanel.LateUpdate`. `font_manager` waits for detection and logs file hashes. The normal compiler path excludes incompatible fonts.
- `story_hook`, `translation_store` and `ui_hook` validate timeline IDs, page and choice alignment, stage per-field edits with GC barriers, restore on generation changes and track translated ConstText formatting. Tutorial IDs require correlated loads. Native reveal, Auto and by-value backlog handling remain in game control.
- `bundle_hook`, `bundle_index`, `story_assets`, runtime config and CMake add path associations, deletion guards, checksum verification, parser identity and opt-in sync substitution with original retry. Async observes requests and completion only. No owner for a late-null retry has been verified.
- Compiler builders, CLI, story decoder, extractors, packager and `pack-ci.yml` keep schema v1 and 0.1.0, stage optional target-13 binaries and script digests beside legacy bundles, retain JSON, and require fresh cross-platform ConstText provenance and core checks. Scheduled builds stay lean.

## Test Focus

1. Capture MuMu JP 12.10.0 (330) cold, warm, preload, delete, download, manual and voiced/unvoiced Auto traces first. Start with `enable_story_translation`, `enable_bundle_redirection` and `enable_story_bundle_swap` false. Separate resolved signatures from observed calls. Verify Unity `6000.0.75f1`, list layout and inherited fields. Carry the trace to 4A-2.
2. Enable translation with swaps off. Check continuations, tags, choices, partial dictionary fallback, malformed slots, reentry, tutorial and native backlog. Play JSON-only 1419001–1419004. Verify ConstText Name and Format with arguments. Compare font hashes and Unity logcat against a target-13 control. Target 19 remains a hypothesis for the two null loads.
3. Exercise lean and manual `full_stories` builds including `skip_textures`. Rev 2 reference counts are 2,367 Android numeric bundles, 347 legacy winners, 2,363 timelines and eight no-PRINT scripts. Check byte identity, exclusions, nonzero ConstText, old installer/runtime behavior, ZIP delta and full-to-lean cleanup.
4. After confirming the read and delete paths, enable all three flags with a full pack. Prove sync playback, immediate null retry, quarantine, mixed preloads, CRC/offset handling, stale files and protected aliases. Verify normal cache operations, unchanged pack hashes, MasterDB, atlas and movie playback. Report async separately. Roll back by disabling swaps or installing lean.

## Remaining Chores

One Python AST syntax check passed for seven changed modules and the embedded Pack CI gate. Native compilation, tests, CI, device verification, lint, source documentation and source delivery remain pending. Keep unverified routes disabled. A successful 330 playback trace is still required for 4A-1 acceptance.
