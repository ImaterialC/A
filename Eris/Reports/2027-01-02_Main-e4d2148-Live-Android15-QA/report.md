# Eris e4d2148 live Android 15 QA

**Overall FAIL.** One cold-start pass on the already-open MuMu #0 (Eris_Test, Android 15, 127.0.0.1:16384) with nightly e4d214851fd5367f2d795b33c1e297399e405760, retained pack 2026.12.31+f365642, and retained Track A OFL composite-v1 overlay. Acceptance reference is the [approved architecture plan](https://github.com/ImaterialC/A/blob/0ec2ed0970c281e0879672431c72dce67bd5cc73/Eris/Plans/2027-01-02_Global-Font-Skill-Action-Isolation-And-Detail-Layout-Architecture-Plan.md).

| Check | Result | Evidence |
| --- | --- | --- |
| Nightly, in-place update and cold launch | PASS | Both published asset hashes matched. Eris APK installed with versionCode 970. Eris updated Priconne JP in place and the installed library matched. After enabling debug and force-stopping Priconne JP, the cold launch reached Home. |
| Nea — Slimy Darling♡ | PASS for visual effect criteria | Eight English effect rows, 3s invincibility, no Miyako 6s or zero cast-time line, large arrows, matching apparent sizing and left edge, no visible right-edge clipping or mid-word breaks after scrolling. Section headings remain Japanese. The four probes in the first skill batch confirm Nunito-Bold for sampled rows. The description's exact face was not independently identified. [Top](nea-slimy-top.png) · [Effects](nea-slimy-effect.png) |
| Sheffy — Snowstep++ | UNREACHED | Two attempts did not open Snowstep++; one opened Frost Fang. Cast time 0.465s, nine rows and Snowstep++ layout are unverified. |
| Sheffy — Frost Fang | FAIL | Visible right-edge clipping in the description and effects. Full text, arrow calibration and per-section face parity are unverified. [Screenshot](sheffy-frost-fang.png) |
| Muimi — True Ruin: Spiresbane Blade | FAIL | Four effect rows begin visibly. The duration row is clipped before the closing parenthesis of (180s), and the description is also clipped. [Screenshot](muimi-ub-effect.png) |
| Monster Details — Christmas Troublemaker Girl | FAIL | Numerous mid-word breaks in the description and effects, with small effect arrows. The modal's Weakness badge displays “Wea”. No matching Monster probe established face, final=20, w=538 or overflow=1. [Screenshot](monster-control.png) |
| Characters element tabs | FAIL | Five element labels display shortened text (Fir, W, W, Li, D). ViewUnitTop logs show Nunito-Bold on the tabs with overflow=0. [Screenshot](characters-tabs.png) |
| Shop tabs and PartsCommonTab | FAIL / UNVERIFIED | Main tabs show Nor and Bon. Inner Items, Equip and All are legible. ResizeFreely on PartsCommonTab is unverified. [Screenshot](shop-tabs.png) |
| Event Boss controls | Mixed | Detail is legible and opens Monster Details. The boss screen's Weakness text is very small, and the modal's badge is clipped. [Screenshot](event-boss-controls.png) |
| ExtraBold | PASS load / UNVERIFIED application | Both composite Unity Fonts loaded. No Layout entry identified Nunito-ExtraBold on PartsFooter or BottomRightAnchor. Home provides a visual control; the screenshot alone cannot identify the face. The log did not independently confirm native setter resolution. [Screenshot](home-footer.png) |
| Config restore and crash check | PASS | Original config restored byte-for-byte by SHA-256. The crash buffer, cleared at preflight, was empty after the pass. |

## Verified SHA-256

| Material | SHA-256 |
| --- | --- |
| eris-app-senbei-e4d2148.apk | `c0cce2727c44e34e32cdb6176daaa15da146ff72fc161f42a9fc3741c2564c22` |
| Published arm64 library and Priconne JP installed /data/app/…/lib/arm64/liberis.so | `36dc341dbb3e2d6dbcda4e8997e80e34e1638944a06a51cc8008a75d8747a49c` |
| Retained font_base.unity3d | `2d87e27bf2b850b207c7e57fbf779022169bdcd8adce49d77ed166846e5757fa` |
| Retained font_nunitoextrabold.unity3d | `431e11cae97b8fe4f275e64a1cb9a27a677b4b521c1d9d7958d35af1385ae0a7` |
| Retained coverage.json (observed digest) | `b2838f80ce2ce0ad42e59e2c72d17e66b0ad7eee3f3b06d3e0f1a092725b9846` |
| Original config backup and restored device config | `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a` |

## Runtime evidence

The [focused log](eris-excerpt.log) contains 12 SkillProbe, 25 Skill, six Font, three Modules and three Store lines, plus 40 unique Layout lines. The first skill batch records effect-hit count=358 and wrapped count=8. No effect-miss, size-drift or description-rows count=0 lines appeared. Skill probes show Nunito-Bold, final=17, w=538 and overflow=1, with equal measured and printed widths for the sampled rows. The emitted field is named printed. Matching widths in those probes coexist with visual clipping in other rows or sections. Both font bundle records show composite=1.

No Eris source changes, builds or GitHub Actions polling were performed.

This pass supersedes the [earlier connectivity-blocked attempt](https://github.com/ImaterialC/A/blob/c778359293f036e1674284d348e2df5788971549/Eris/Reports/2027-01-02_Main-e4d2148-Live-Android15-QA/report.md).
