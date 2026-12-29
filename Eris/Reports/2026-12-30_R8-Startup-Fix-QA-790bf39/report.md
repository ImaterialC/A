# Eris signed R8 startup fix QA

Eris source [a394c92](https://github.com/ImaterialC/Eris/commit/a394c92ef77add28686f5cdf91f67527649a52c4) merged via [PR #25](https://github.com/ImaterialC/Eris/pull/25). Android QA used MuMu Eris_Test (Android 15).

## Changes

- `patcher/app/build.gradle.kts` replaces the Android app's ARSCLib input with a filtered JAR. ARSCLib 1.3.1 embeds `org.xmlpull.v1`, `android.content.res.XmlResourceParser` and `android.util.AttributeSet` class files. R8 can rename the bundled XML interface referenced by Compose, but Android returns its own framework parser. The JVM builds retain the upstream JAR.
- `patcher/app/verify_apk.py` rejects conflicting platform XML classes in the R8 mapping. `.github/workflows/patcher-ci.yml` runs the guard and archives each variant's mapping in Actions.

## Test focus and results

| Gate | Result |
| --- | --- |
| Host regression checks | 12 local cases passed. [PR CI](https://github.com/ImaterialC/Eris/actions/runs/52623537152) and [signed candidate CI](https://github.com/ImaterialC/Eris/actions/runs/52623554821) passed, including the manual stock APK gate on the signed candidate. |
| Release startup | Signed AGPL-free and Senbei build 550 both cold-launched on Android 15 after in-place installation over the previously crashing builds. First display in 373 ms and 451 ms respectively. |
| Signing-key import | Imported the existing password-protected QA backup in Senbei. Eris displayed Key matches. |
| Check all updates | Nightly 540 was correctly blocked as a downgrade. Runtime mismatch and the public Full Stories update appeared in the same results. |
| Public Full Stories + textures | Installed `2026.12.29+2622d35` from the in-app update dialog. UI showed Up to date, Full Stories (2,367), and Textures enabled. The game runtime loaded this pack and reported it ready. |
| Installed-game repatch | Rebuilt and signed both installed splits, then accepted the Android installer prompt. Priconne JP stayed at versionCode 330 and retained its first-install time. Installed runtime SHA-256 was `16203bc4f996272e3614f99a027b183c6bc36430e2550fd17465d34cb0040a92`, matching the bundled runtime. Eris then showed Runtime up to date. |
| Priconne JP boot and existing account | First boot after repatch hit a native SIGSEGV immediately after the runtime's IL2CPP fallback initialization. Second launch reached the localized title screen and the existing account's Home. Root cause of the first failure remains unverified. |
| Nightly publication and cold boot | [Main CI and publish](https://github.com/ImaterialC/Eris/actions/runs/52626072443) passed. Anonymous manifest and both APKs resolved to merge commit `790bf39`, versionCode 560, and matched both declared sizes and SHA-256 digests. After an in-place ADB install of each public APK, both variants cold-launched on Android 15. AGPL-free displayed in 400 ms and Senbei in 389 ms. Senbei retained the signing key and showed all three update rows up to date. |
| In-app Eris update 550 → 560 | **FAIL.** Check all updates found Nightly 560. Tapping Update Eris downloaded the asset and then showed `Downloaded APK versionCode (0) is older than installed (550)` before opening the installer. Both published binary manifests contain Android versionCode resource `0x0101021b` with type `0x10` (integer) and value 560. Android Package Manager also reports 560. `InputSplitDetector.inspectApk` reads versionCode via `valueAsString?.toLongOrNull()`, and `AppSelfUpdater` substitutes zero when inspection returns null. |

## Remaining chores

- Correct the updater's numeric version extraction and verify the real in-app installer, post-install relaunch, signing-key retention, and startup cache cleanup on a newer signed APK. The ADB installation above verifies the published startup fix separately.
- Investigate the first Priconne JP launch's native null dereference (05:18:49, Android 15 on MuMu). The runtime installed by repatch is byte-identical to the runtime already shipped with Nightly 540. The retry reached the existing account and Story tab.

The merged fix branch is removed locally and remotely. The sole Eris worktree is clean on main at `790bf39`.
