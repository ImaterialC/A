# Eris nightly 2ef5895 live Android 15 QA

**Overall FAIL.** Nea’s bio still occupies five lines. Christmas Troublemaker Girl’s Monster Details still breaks words and never emits a Monster probe. Every requested screen was reached.

Single cold-start pass on MuMu #0 (Eris_Test, Android 15, `127.0.0.1:16384`) using [nightly](https://github.com/ImaterialC/Eris-Release/releases/tag/nightly) commit `2ef589540226d42d5fe76572af681cbc6230ea86`, versionCode 1000, and the [approved acceptance plan](https://github.com/ImaterialC/A/blob/7edcc94e2c470fac460f51fdc0d0a9d52e7146e6/Eris/Plans/2027-01-02_Unified-Font-Layout-Detail-Reset-Architecture-Plan.md).

| Check | Result | Evidence |
|---|---|---|
| Home / footer | PASS | Full labels. `PartsFooter/ButtonHome` and `BottomRightAnchor` labels logged `Nunito-ExtraBold custom=1`. [Screenshot](home-footer.png) |
| Characters element tabs | PASS visually | Fire, Water, Wind, Light, Dark remained readable on roster entry and return. The log records the `WidgetOff` filter paths. The exact `ViewSlideIn_R` path was unverified in the log. [Screenshot](characters-tabs.png) |
| Nea Chara Details | FAIL | Bio rendered in five lines, used only part of the available width, and left “body.” on its own line. Expected full-width four lines. [Screenshot](nea-chara-details.png) |
| Nea Slimy Darling♡ | PASS | Both English headers, `effect-hit count=358`, eight English effect rows, 3s invincibility, compact arrows, no Miyako wording or clipping. [Description](nea-slimy-top.png) · [Effects](nea-slimy-effect.png) |
| Sheffy Frost Fang | PASS | First unscrolled frame showed both English headers, clean wrapping, and balanced visible arrows. Pass-one probe confirmed Nunito-Bold at 17 px and width 538. [Screenshot](sheffy-frost-fang.png) |
| Sheffy Snowstep++ | PASS | Both English headers, pass-one Nunito-Bold at 17 px and width 538, nine effect rows, compact arrows and no visible right-edge clipping. [Description](sheffy-snowstep-top.png) · [Effects](sheffy-snowstep-effect.png) |
| Muimi True Ruin: Spiresbane Blade | PASS | First unscrolled frame showed English headings, all four effect rows and all three full `(180s)` durations. Pass-one probe confirmed Nunito-Bold at 17 px and width 538. [Screenshot](muimi-ub-effect.png) |
| Djeeta A Sky Full of Stars | PASS | Both English headers and clean word-boundary wrapping across all three `【CHAIN】` mentions. [Screenshot](a-sky-full-of-stars.png) |
| Monster Details | FAIL | Christmas Troublemaker Girl splits words in the description and effect rows. Visible effect arrows are wider than the skill arrows. The only Monster diagnostic is `reflow=no-installed-field`. No `tag=Monster` probe was emitted, so the required face, size, width and overflow were unverified. [Description](monster-control.png) · [Effects](monster-effects.png) |
| Event Boss Weakness badge | PASS | Full “Weakness” on Boss Details and inside Monster Details. [Boss Details](event-boss-controls.png) · [Monster Details](monster-control.png) |
| Shop tabs | PASS | Full Normal and Bonus labels. Visible subtabs are intact and `ViewShop/…/PartsCommonTab` logged `overflow=2` (ResizeFreely). [Screenshot](shop-tabs.png) |

## Installation and cleanup

The initial split ADB invocation lost its auto-started server before mutation. A persistent foreground ADB server re-established the target connection and passed `get-state` before the fresh crash-buffer clear. Installed Eris via `adb install -r`, then used **Update liberis.so in Priconne JP** and confirmed the Android in-place update.

| Verified input or device file | SHA-256 |
|---|---|
| Nightly Eris APK | `73c38a5a8b8cc18cfbc5fc04fdd6c98e6531922f3728cbecb03b2c489badb82e` |
| Nightly standalone library and installed game `liberis.so` | `0f9f5cac63e718bd99b538e14a25637a005383adf8ae2632ab853888ab6a750c` |
| Staged and installed `font_base.unity3d` | `cfe62b249f28c598da8a7e88cf4a3a0b89980fc54d4203c5aae434249d8121f9` |
| Staged and installed `font_nunitoextrabold.unity3d` | `80815643f0b26f0428400dfe58f5ba7d3a4db3cfee927043c3464dba55aff68d` |
| Staged and installed `coverage.json` | `802d919c1e48a380ac4a95984bff147be52953bad16553c4b26cb416c94ca916` |
| Original and restored device `config.json` | `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a` |
| Original `android_fonts.sha256` backup | `14591a7f04f59a6aaa0399e2d28758d4cde37d0ad51af4dff99834786cfd01cf` |

The device manifest contains both new digests once each. Both bundles logged `composite=1` on the cold launch. Restored the original config after pulling the log. The crash buffer was empty and the events buffer had no matching Eris or Priconne JP ANR. The game remained responsive through the Monster scroll, and the rebuilt overlay was retained.

[Focused log excerpt](eris-excerpt.log) contains 20 Skill probes, 41 Skill lines, one Monster line, six Font lines, three Modules lines, three Store lines and 50 unique Layout lines. The captured log contains zero Detail lines and zero Monster probes.
