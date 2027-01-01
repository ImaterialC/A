# Eris 837f789 Android 15 PC parity and SkillProbe QA

Live QA completed on MuMu #0 (`Eris_Test`, Android 15, `127.0.0.1:16384`) with published nightly `837f78975935cb4a872bc11b3a934ae4903b654a` and full pack `2026.12.31+f365642`. The composite bundles loaded and the crash buffer was empty. All three skill screens failed at least one visual or translation check.

| Check | Result | Evidence |
| --- | --- | --- |
| Nightly assets, in-place APK update and installed runtime | PASS | `adb install -r` succeeded. Installed Eris versionCode was 950. After Eris repatched Priconne JP, installed `liberis.so` SHA-256 matched the download below. |
| Track A OFL overlay and font load | PASS | Both on-device bundle hashes matched. Startup logged `composite=1` with `ranges=3716` for Nunito-Bold and `ranges=500` for Nunito-ExtraBold. The default replacement is the base bundle. |
| Nea, Slimy Darling♡ | FAIL | Right edge clips. Seven effect rows remain Japanese and the invincibility row shows 6s instead of 3s. The log records `effect-miss count=381` and size drift from 17 to 20. [Description](nea-slimy-top.png) · [Effects](nea-slimy-effect.png) |
| Sheffy, Snowstep++ | FAIL | Cast time (0.465) and nine bullet rows share a consistent visual face and left edge. The description starts about 25 px farther right and wraps mid-word. The log records a hit and size drift. [Screenshot](sheffy-snowstep-effect.png) |
| Muimi, True Ruin: Spiresbane Blade | FAIL | No lost right-edge characters were visible in the description. All four effect rows are in English, but row 3 ends at `(180s` with the closing parenthesis clipped. Size drift also triggered. [Screenshot](muimi-ub-effect.png) |
| Monster Details control | PASS | Christmas Troublemaker Girl yielded four `tag=Monster` lines with written and final size both 20. [Screenshot](monster-control.png) |
| Event Boss Weakness and Detail | PASS (visual) | Both labels fit in Scenario and Detail opens the popup. The Boss Details heading overlaps the Scenario badge. The exact resize path for these two labels was unverified. [Screenshot](event-boss-ui.png) |
| Characters Element tabs | PASS | Labels fit and the Water filter toggled. Layout logged different requested sizes for individual tabs. [Screenshot](characters-tabs.png) |
| Shop tabs and PartsCommonTab ResizeFreely | PASS | Labels fit and Bonus → Dungeon worked. Grand Arena left-tab text kept `overflow=2` with width changing from 8 to 144 at final size 22. [Screenshot](shop-tabs.png) |
| Footer labels / ExtraBold face | PASS (visual) / UNVERIFIED (binding) | Footer labels fit. The ExtraBold bundle loaded, but the log did not identify a footer label binding. |
| Crash buffer and config restore | PASS | Crash buffer empty after the pass. Restored config hash matched the backup. The verified font overlay and deduplicated allowlist were retained. |

## Phase 0 observations

The [focused log](eris-excerpt.log) holds all 16 SkillProbe lines, all six Font lines, all Skill, Modules and Store lines, and the first 30 unique Layout messages. The probes report `FOT-HummingStd-E` on all sampled rows, so their font field does not establish per-row composite binding.

| Hypothesis | Live evidence |
| --- | --- |
| H1, effective size differs | Supported for the sampled Skill path. All 12 Skill rows report written 17 and final 20, while all four Monster rows report 20/20. Each Skill visit logged a 1.176 rebuild. The Nunito-specific cause remains unverified. |
| H2, synthetic bold | No support in sampled rows. Every probe reports style 0. |
| H3, crisp/density scaling | Every sample reports crisp 1 and scaleX 1.000 on both paths. No differential scale was observed. Internal density was unverified. |
| H4, composite bundle metrics | Unverified. Monster rows report the stock face, and their NGUI/measured ratios span approximately 0.95–1.09, with no consistent 1.20 ratio. |

| Artifact | Observed SHA-256 |
| --- | --- |
| `eris-app-senbei-837f789.apk` | `ba576e1fd933d43f6c2ea9143474ed9a0faf539a748ef9d81d8d170b0f590df8` |
| `liberis-arm64-v8a-837f789.so` (download) | `b6b0fd3e062b23a1e409fdb3d9a9467194a5fa795e16fdb33c38d9a43873674e` |
| `font_base.unity3d` | `2d87e27bf2b850b207c7e57fbf779022169bdcd8adce49d77ed166846e5757fa` |
| `font_nunitoextrabold.unity3d` | `431e11cae97b8fe4f275e64a1cb9a27a677b4b521c1d9d7958d35af1385ae0a7` |
| `coverage.json` | `b2838f80ce2ce0ad42e59e2c72d17e66b0ad7eee3f3b06d3e0f1a092725b9846` |

Installed `liberis.so` SHA-256 was `b6b0fd3e062b23a1e409fdb3d9a9467194a5fa795e16fdb33c38d9a43873674e`. The restored and original config SHA-256 was `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. The original font allowlist backup SHA-256 was `6b9edfa5356fde1f0ede7bae724a9e0ba84ce855da4dca9bc84812fca39b13d6`.
