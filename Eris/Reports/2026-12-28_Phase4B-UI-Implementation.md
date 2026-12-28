# Eris Phase 4B implementation · 2026-12-28

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: [PR #12](https://github.com/ImaterialC/Eris/pull/12) implements [Rev 2](../Plans/2026-12-28_Phase4B-UI-Overhaul-and-Module-Config-Plan.md). The four-tab Astral Purple UI adds first-run About, Sponsor, Launch, pack updates and appearance controls. `ContributorsClient.load` uses a 24-hour cache and ETag. `RuntimeConfigStore.merge` updates one field at a time. Both storage paths reread before renaming the staged file.
- Test Focus: Exercise unknown and future modules, missing files, malformed input, confirmed reset, timing bounds, permission loss and competing edits in Android/media and SAF. Verify cold starts, icon masks, contributor cache and offline fallback, sponsor links, launch, pack updates and imports, signing, split patching and both installers. Phase 4A-1 handles story swap. Timing needs Phase 4A-2.
- Remaining Chores: [Patcher CI](https://github.com/ImaterialC/Eris/actions/runs/52306306090) was queued at handoff. Android builds, R8, APK checks, lint, device smoke and user documentation remain unverified. CI omits the three new app JVM checks. Run `gradle -p patcher :app:testDebugUnitTest -PerisIncludeSenbei=false` separately.

**Source** · `feat/phase4b-ui-overhaul` at [66abc3830713904096831489fba42c67c0893e0b](https://github.com/ImaterialC/Eris/commit/66abc3830713904096831489fba42c67c0893e0b) from `b8a267ba48aa12e694b0e183defcea08d465815a`. Remote head and PR match. Eris main and protected paths are unchanged.

**Local checks passed** · Nine XML files and the TOML catalog parsed. Identity, provider authority, strict Senbei staging, HTTPS links against the plan and FUNDING.yml, whitespace, source hygiene and token-pattern scans passed. AGP 9.4.1, Compose BOM 2026.03.00 and SDK 36 remain pinned. Existing R8 rules are unchanged. The new clients use JSON trees and need no reflective model lookup. Twelve packaged images total 423,658 bytes before packaging. Git verified ten byte-identical design moves.

**Storage note** · The editor blocks malformed JSON, duplicate keys and unsupported module shapes. Reset requires confirmation against the original text. Invalid UTF-8 requires manual repair. The final reread detects intervening edits, but another process could still write between that check and rename.

<details>
<summary>Changed files (45)</summary>

```text
R100	Potrait.png	docs/design/Potrait.png
R100	fav_push_notif_129001.png	docs/design/fav_push_notif_129001.png
R100	Screenshot_2026-12-28-15-51-32-990_io.github.chinosk.gakumas.localify.webp	docs/design/ref_gakumas/Screenshot_2026-12-28-15-51-32-990_io.github.chinosk.gakumas.localify.webp
R100	Screenshot_2026-12-28-16-04-03-296_io.github.chinosk.gakumas.localify.webp	docs/design/ref_gakumas/Screenshot_2026-12-28-16-04-03-296_io.github.chinosk.gakumas.localify.webp
R100	Screenshot_2026-12-28-16-04-05-381_io.github.chinosk.gakumas.localify.webp	docs/design/ref_gakumas/Screenshot_2026-12-28-16-04-05-381_io.github.chinosk.gakumas.localify.webp
R100	Screenshot_2026-12-28-16-04-12-414_io.github.chinosk.gakumas.localify.webp	docs/design/ref_gakumas/Screenshot_2026-12-28-16-04-12-414_io.github.chinosk.gakumas.localify.webp
R100	Screenshot_2026-12-28-16-04-17-930_io.github.chinosk.gakumas.localify.webp	docs/design/ref_gakumas/Screenshot_2026-12-28-16-04-17-930_io.github.chinosk.gakumas.localify.webp
R100	still_unit_129031.png	docs/design/still_unit_129031.png
R100	still_unit_129031.psd	docs/design/still_unit_129031.psd
R100	thumb_chara_story_top_129031.png	docs/design/thumb_chara_story_top_129031.png
M	patcher/app/build.gradle.kts
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/MainActivity.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/AppPreferences.kt
A	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/ContributorsClient.kt
A	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/RuntimeConfigStore.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/installer/ShizukuInstaller.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/ProviderMirror.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/StorageAccessManager.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisApp.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt
A	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/components/ErisCards.kt
A	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/components/TranslationUpdateDialog.kt
A	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/AboutScreen.kt
R075	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/SettingsScreen.kt	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/AdvancedScreen.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/HomeScreen.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/PacksScreen.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/PatcherScreen.kt
M	patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/theme/ErisTheme.kt
A	patcher/app/src/main/res/drawable-nodpi/avatar_eris.webp
A	patcher/app/src/main/res/drawable-nodpi/splash_eris.webp
M	patcher/app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml
D	patcher/app/src/main/res/mipmap-anydpi/ic_launcher.xml
A	patcher/app/src/main/res/mipmap-hdpi/ic_launcher.png
A	patcher/app/src/main/res/mipmap-hdpi/ic_launcher_foreground.png
A	patcher/app/src/main/res/mipmap-mdpi/ic_launcher.png
A	patcher/app/src/main/res/mipmap-mdpi/ic_launcher_foreground.png
A	patcher/app/src/main/res/mipmap-xhdpi/ic_launcher.png
A	patcher/app/src/main/res/mipmap-xhdpi/ic_launcher_foreground.png
A	patcher/app/src/main/res/mipmap-xxhdpi/ic_launcher.png
A	patcher/app/src/main/res/mipmap-xxhdpi/ic_launcher_foreground.png
A	patcher/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png
A	patcher/app/src/main/res/mipmap-xxxhdpi/ic_launcher_foreground.png
M	patcher/app/src/main/res/values/strings.xml
M	patcher/app/src/main/res/values/themes.xml
A	patcher/app/src/test/kotlin/dev/imaterial/cornelia/eris/data/RuntimeConfigStoreTest.kt
```
</details>
