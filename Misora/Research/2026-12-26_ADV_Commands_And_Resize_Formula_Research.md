# ADV command and dialogue resize research

2026-12-26 · Windows · Misora `13038ba3ebdb009d03dd098677d65d59857742c8`

- **[VERIFIED-BUNDLE]** `7023000.unity3d` contains 474 commands and 137 dialogue records. It has no `36` or `85`. The 36 matched JP and `Legacy_Global` stories have identical per-command argument sequences for both IDs.
- **[VERIFIED-IL/PREFAB]** The client enum identifies `36 TEXT_SIZE`, `41 WINDOW_VISIBLE` and `85 CHANGE_WINDOW`. XUnity can reach resize discovery before translation, but its reachable NGUI resize branch needs a matching hierarchy rule to write overflow or font size. It has no NGUI line-spacing write.
- **[UNVERIFIED]** The native default font size, reset and clamp rules, effective ADV label geometry, and game fitting formula remain open. The interop exposes the fields and function signatures. The inspected Unity assets yielded no identifiable ADV dialogue-control instance with readable geometry.

## Story bundle evidence

**[VERIFIED-BUNDLE]** Loaded with `core.bundle_io.load_bundle_story` and disposed each environment in `finally`. The named sample and `D:\CDN\a\storydata\assetbundle\storydata_7023000.unity3d` share SHA-256 `2b601d303dc5cf6909259d6987fa9fa07bb9301d7de0b4c2d6fda4e36dbfe0f2` and identical decoded rows. The script asset is `storydata_7023000`, path ID `-839459561337789838`. The bundle contains one each of TextAsset, AssetBundle, MonoBehaviour and MonoScript. There is no top-level `Legacy_Global` match for this episode. The appendix provides the complete distinct inventory and ordered row context. In particular, ID 41 occurs at rows 7, 16, 19, 83, 91, 458, 461 and 470.

**[VERIFIED-BUNDLE]** The JP pool contains 9,549 top-level `storydata_<digits>.unity3d` IDs. The Global pool contains 2,367 normalized numeric or `storydata_`-prefixed numeric IDs among 2,492 top-level Unity bundles. Subfolders were excluded. There are 2,365 IDs in common. The matched cohort takes up to four equally spaced lexicographic ranks per first-digit group, including endpoints. Separate JP-only and Global-only cohorts take group endpoints, with the named episode’s JP counterpart added. All 93 cohort loads succeeded. UnityPy used fallback version `6000.0.58f2` when the metadata lacked a valid Unity version.

| Cohort | ID | Bundles with ID | Occurrences | Argument × count |
|---|---:|---:|---:|---|
| JP cohort | 36 | 9/55 | 50 | 23×24, 28×2, 30×1, 32×1, 38×2, 40×3, 45×1, 50×15, 60×1 |
| JP cohort | 85 | 17/55 | 65 | 1×32, 2×12, 3×21 |
| Legacy Global cohort | 36 | 3/38 | 12 | 23×5, 38×1, 50×5, 60×1 |
| Legacy Global cohort | 85 | 9/38 | 24 | 1×12, 2×8, 3×4 |
| Matched JP | 36 | 3/36 | 12 | 23×5, 38×1, 50×5, 60×1 |
| Matched JP | 85 | 8/36 | 22 | 1×11, 2×7, 3×4 |
| Matched Global | 36 | 3/36 | 12 | 23×5, 38×1, 50×5, 60×1 |
| Matched Global | 85 | 8/36 | 22 | 1×11, 2×7, 3×4 |

**[VERIFIED-BUNDLE]** All observed 36 and 85 records have exactly one argument. Matched sequences agree for 36 and 85 in all 36 episode pairs including the merged order of 36 and 85. Nearby rows may differ in position. Both sets of 36 episodes have three with a font override and 33 without one. The broader cohort rates describe different episode selections. The source dialogue argument contains kana in 6,233 of 7,208 JP prints and in 0 of 4,754 Global prints under the kana heuristic. This supports the corpus split without establishing individual translation provenance.

**[UNVERIFIED]** Omission of `TEXT_SIZE` leaves no explicit per-episode size in the script. The matched data shows no difference in override usage by locale. It cannot establish whether a particular JP or Global executable starts with the same numeric default.

## Command names and behavior

**[VERIFIED-IL/PREFAB]** The repo and installed `BepInEx\interop\Assembly-CSharp.dll` copies share SHA-256 `53a366fdba5f3d71f21438a40138b311925cafaaaff38ce1b8ee61eee68d1ff1`. Mono.Cecil read the assemblies in memory. `Elements.CommandNumber` has IDs 0–126, plus `NONE=-1` and `MAX=127`. `Elements.CommandCategory` separately defines `Non=0`, `System=1`, `Motion=2` and `Effect=3`. The appendix transcribes all enum members from this build.

| ID | Client enum | Misora decode label |
|---:|---|---|
| 6 | `PRINT` | `print` |
| 7 | `TAG` | `bgm` |
| 9 | `BGM` | `voice` |
| 10 | `TOUCH` | `touch` |
| 11 | `CHOICE` | `wait` |
| 12 | `VO` | `touch` |
| 32 | `SITUATION` | `cmd_32` |
| 35 | `SHAKE_TEXT` | `tag` |
| 36 | `TEXT_SIZE` | `cmd_36` |
| 41 | `WINDOW_VISIBLE` | `bloom` |
| 85 | `CHANGE_WINDOW` | `cmd_85` |
| 100 | `PLACE` | `volume` |
| 121 | `TEXT_OFFSET` | `flag_check` |
| 122 | `TEXT_START` | `flag_jump` |
| 123 | `TEXT_SPACING_Y` | `cmd_123` |

**[VERIFIED-BUNDLE]** IDs and arguments corroborate the current enum beyond the two targets. `0` and `1` lead the sample with title and outline, `12` contains `vo_adv_7023000_000`, `26` contains `amb_adv_forest_01`, `41` uses booleans, `11` supplies choices whose numeric destinations appear at `7 TAG`, and `58` is the final command with no arguments. The current parser’s `DeserializeLine` and `GetCommandNumber(Int32)` cross into IL2CPP. Use the numeric ID as the canonical key and audit both Misora maps before changing labels. For example, 35 currently decodes as `tag`, 36 is the inverse target of `situation`, and `bloom` both decodes and encodes as 41. Existing import, export, and grouping behavior needs explicit compatibility decisions.

**[VERIFIED-IL/PREFAB]** `StoryCommandTextSize.eArgs.FONT_SIZE=0` and its backing `setFontSize` is Int32. The command declares `SetCommandParam`, `ExecCommand` and `TutorialExecCommand`. `StoryCommandChangeWindow.eArgs.WINDOW_TYPE=0` and `WindowId` is Int32. The latter declares `SetCommandParam`, `OnLoad`, `ExecCommand` and tutorial equivalents. `AdvDefine.eWindowType` gives `INVALID=0`, `NORMAL=1`, `FEELING=2`, `EMPHASIS=3`, `MAX=4`. `StoryScene` exposes `ChangeTextFrameSprite` and `RedrawCurrentTextFrameSprite`. Managed wrappers invoke native bodies through `il2cpp_runtime_invoke`.

**[VERIFIED-BUNDLE]** In the JP cohort, 49 of 50 size records follow a most recent explicit `41 false` and one precedes the first 41. For 85, 60 of 65 follow `41 false`, four follow `41 true`, and one precedes the first 41. These are observations of serialized order. The sequences below preserve the row numbers and exact argument spelling for the relevant IDs.

| JP episode | Ordered command context |
|---|---|
| `3012001` | 919 `41(false)` → 920 `36(60)` → 921 `41(true)`. Rows 930–932 repeat the pattern with size 23. |
| `2102099` | 856 `41(false)` → 857 `85(3)` → 858 `36(50)` → 859 `88` → 860 `41(true)`. Rows 867–870 return to window 1 and size 23 before showing it. |
| `9000003` | 7 `85(3)` → 8 `36(50)` → 9 `41(true)`, the first explicit visibility command. |
| `3001001` | 278 `85(2)` → 279 `41(TRUE)`, with previous explicit visibility `41(true)` at 166. |

**[UNVERIFIED]** The docs and interop do not establish a mandatory visibility ordering, direct assignment to `UILabel.fontSize`, the native initialization value, persistence after print/window changes, invalid-argument behavior, or min/max clamps. The recurring explicit `36(23)` after larger sizes shows that scripts restore that value in those sequences. `AdvDefine.DEFAULT_FONT_SIZE` and `DEFAULT_TEXT_SPACING_Y` appear as native-backed fields without managed literals. The observed size range, 23–60, gives sample values only.

## XUnity and game dialogue layout

**[VERIFIED-IL/PREFAB]** The audited `XUnity.AutoTranslator.Plugin.Core.dll` is `5.6.1.0`, SHA-256 `f64f0d2d1708faa2426201d1c7e894f484922ea0ede61d10a88441fb06d7dcb6`, with a matching installed copy. The repo `config\AutoTranslatorConfig.ini` SHA-256 is `a226297159bcea94eb9c3c9552ab8b85286c0b60b65e2185ef76315b1ae0ce13`. The relevant settings agree in both configurations. `EnableNGUI=True`, `EnableUIResizing=True` and `ForceUIResizing=True`. `OverrideFontSize` and `ResizeUILineSpacingScale` are blank. The installed `Translation` symlink points to the repo tree.

| Managed IL location | Consequence |
|---|---|
| `UILabel_text_Hook` and `UILabel_OnEnable_Hook` → `Hook_TextChanged` at `IL_001a` and `IL_003d` | Discovery runs before `TranslateOrQueueWebJob` on the text-change path. |
| `DiscoverComponent IL_0041–0057` | Forced mode can call `ResizeUI` as a discovery side effect on an active component with translation info, independent of whether XUnity translates the string. Already-English redirected text can therefore reach this path. |
| `SetText IL_00cf–010b` | A second resize path considers forced mode or a translated result and avoids redundant discovery. |
| `ResizeUI IL_000b–0025`, `IL_0084–00b0` | The early NGUI branch uses `UILabel.IsAssignableFrom`, then requires `HasAnyResizeCommands` and a `TryGetUIResize` match for the hierarchy and scope. |
| `ResizeUI IL_00b1–00e7`, `IL_0102–0196` | A matching command can set `overflowMethod` and derive a new `fontSize` from the current value. This branch contains no line-spacing write or text-fit calculation. |
| `ResizeUI IL_01d7` and `IL_100b` | This branch returns or goes to the common return. The generic exact-`UILabel` fallback near `IL_084b` sits after it and is bypassed for assignable labels. |

**[VERIFIED-IL/PREFAB]** The recursive rule loader selects `.resizer.txt` files. In the configured English text tree they are `_01.resizer.txt`, `_02.resizer.txt`, `Character/_01Intro.resizer.txt` and `Event/_01MedalLabel.resizer.txt`. Inspection found no wildcard or explicit rule naming the main ADV dialogue hierarchy. `Elements.StoryScene.TextLabel` and `StoryCommandPrint.textLabel` are `Elements.CustomUILabel`, which derives from `UILabel`. The XUnity force flag alone cannot supply a resize rule or explain automatic shrink on that label.

**[UNVERIFIED]** This was a static audit. The live ADV hierarchy/scope, hook execution on the actual redirected dialogue instance, any matching loaded rule, and the effective values before and after rendering were not observed.

**[VERIFIED-IL/PREFAB]** The client exposes `UILabel.Overflow` `ShrinkContent=0`, `ClampContent=1`, `ResizeFreely=2`, `ResizeHeight=3` and `ScalingWidth=4`. It also exposes `mFinalFontSize`, `mScale` and `mWidthScale` plus `ProcessText` and `UpdateNGUIText`. `AdvDefine` declares separate speech-window dimension fields for Normal, Feeling and Emphasis, including option-dependent variants. These members establish available inputs and outputs in the client. The native bodies and numeric field values are absent from the managed metadata.

**[UNVERIFIED]** The asset probe opened 201 files successfully. That includes installed `data.unity3d`, five CDN ADV animation bundles, three ADV/story atlas bundles, two story-raid UI bundles, three font bundles and 187 ADV effect bundles. `PreinAssetBundle` contains only `.gitkeep`. The installed data yielded 217 label candidates whose full type-tree reads failed and no resolved `StoryScene` dialogue owner. The CDN samples yielded no target label. The main ADV values for `mWidth`, `mHeight`, `mFontSize`, `mSpacingX/Y`, `mOverflow`, `mMaxLineCount`, `keepCrispWhenShrunk`, and font binding remain unknown. The atlas sprite bounds, available fonts and 1920×1080 screenshot dimensions cannot establish those label properties.

**Ruler decision.** Keep the current 54d/59d/66d/74d widths and four-line coupling as empirical editor calibration. Model the requested size, window mode, and line spacing separately. The client also has `121 TEXT_OFFSET`, `122 TEXT_START` and `123 TEXT_SPACING_Y`. Replacing the tiers with a measured formula requires the live body label for all three window types, the base and rendered size, glyph advances and kerning, markup and wrapping rules, and the transform from label units to capture pixels. A capture that records `mFinalFontSize` plus horizontal and overall scale alongside the same text would distinguish a smaller font from horizontal scaling and resolve what the resize thresholds measure.

## Screenshots and read-only verification

Pillow read the image dimensions of all 30 top-level JPGs under `D:\A\Misora\Research`. No OCR was needed. The blank column is for the operator to record the episode, window type and measured label bounds.

| Filename | Resolution (px) | Operator cross-reference |
|---|---:|---|
| `bandicam 2026-12-26 17-56-28-018.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 17-56-33-028.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 18-01-54-778.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-40-53-288.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-40-55-493.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-40-59-890.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-04-836.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-07-676.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-09-916.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-12-184.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-13-524.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-15-637.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-22-682.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-25-147.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-26-966.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-28-589.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-31-145.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-35-795.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-37-991.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-39-682.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-42-097.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-48-222.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-50-227.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-51-595.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-52-978.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-41-54-827.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-42-01-364.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-42-04-308.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-42-05-938.jpg` | 1920 × 1080 |  |
| `bandicam 2026-12-26 21-42-10-202.jpg` | 1920 × 1080 |  |

Python `3.12.10` ran with `py -3.12 -B` and `PYTHONDONTWRITEBYTECODE=1`. UnityPy `1.25.0` and Pillow `13.0.0` were used. Misora’s HEAD and `git status --porcelain=v1 -uall` matched the initial state. `git diff --exit-code HEAD` passed. The sole porcelain entry is the pre-existing untracked `misora_artificial_boxes.json`. The same 119 bytecode files were present before and after, with no changes to their path, size or modification-time records.


## Evidence appendix

### Sample command inventory

**[VERIFIED-BUNDLE]** The table has 30 distinct pairs of numeric ID and Misora decode label. The client-name column comes from the current interop enum. Argument counts are shown as arity → occurrences.

<details>
<summary>Show all sample command pairs</summary>

| ID | Misora decode | Client enum | Arity → occurrences | Total |
|---:|---|---|---|---:|
| 0 | `fade` | `TITLE` | 1→1 | 1 |
| 1 | `log` | `OUTLINE` | 1→1 | 1 |
| 3 | `chara` | `FACE` | 2→61 | 61 |
| 4 | `motion` | `FOCUS` | 1→33 | 33 |
| 5 | `face` | `BACKGROUND` | 1→1 | 1 |
| 6 | `print` | `PRINT` | 2→137 | 137 |
| 7 | `bgm` | `TAG` | 1→4 | 4 |
| 8 | `se` | `GOTO` | 1→1 | 1 |
| 9 | `voice` | `BGM` | 2→1, 3→1, 5→2 | 4 |
| 10 | `touch` | `TOUCH` | 0→33 | 33 |
| 11 | `wait` | `CHOICE` | 2→3 | 3 |
| 12 | `touch` | `VO` | 1→31 | 31 |
| 13 | `wait` | `WAIT` | 1→85 | 85 |
| 18 | `motion` | `FADEIN` | 2→1 | 1 |
| 19 | `cmd_19` | `FADEOUT` | 2→1 | 1 |
| 24 | `lip` | `POP` | 1→1 | 1 |
| 25 | `shake` | `NOD` | 1→9 | 9 |
| 26 | `flash` | `SE` | 1→8 | 8 |
| 27 | `cmd_27` | `BLACK_OUT` | 2→1 | 1 |
| 32 | `cmd_32` | `SITUATION` | 1→1 | 1 |
| 41 | `bloom` | `WINDOW_VISIBLE` | 1→8 | 8 |
| 44 | `cmd_44` | `CHANGE` | 3→1 | 1 |
| 45 | `bust` | `FADEOUT_ALL` | 1→1 | 1 |
| 50 | `scale` | `BUSTUP` | 2→33 | 33 |
| 58 | `stop_bgm` | `AUTO_END` | 0→1 | 1 |
| 59 | `effect` | `EMOTION` | 5→6 | 6 |
| 67 | `chara_shake` | `SE_PAUSE` | 2→1 | 1 |
| 68 | `unknown_68` | `CHARA_FULL` | 3→3 | 3 |
| 84 | `cmd_84` | `FADEIN_ALL` | 1→1 | 1 |
| 86 | `cmd_86` | `BG_PAN` | 2→2 | 2 |

</details>

### Sample row context

**[VERIFIED-BUNDLE]** The trace preserves all 474 rows in execution-list order, giving immediate neighbors for every text, layout, window and effect command. Row numbers are one-based. Prose and other non-ASCII arguments are represented by length and line-break profile. Repeated commands and their argument slots are preserved.

<details>
<summary>Show all 474 sample rows</summary>

```text
record  ID client enum                arguments
001   0 TITLE                      <6 chars, 0 LF, 0 escaped LF>
002   1 OUTLINE                    <89 chars, 0 LF, 0 escaped LF>
003   5 BACKGROUND                 "500420"
004  26 SE                         "amb_adv_forest_01"
005  86 BG_PAN                     "-170", "0"
006  32 SITUATION                  <6 chars, 0 LF, 0 escaped LF>
007  41 WINDOW_VISIBLE             "TRUE"
008   4 FOCUS                      "0"
009  50 BUSTUP                     "0", "0"
010   3 FACE                       "0", "1"
011   6 PRINT                      <6 chars, 0 LF, 0 escaped LF>, <8 chars, 0 LF, 0 escaped LF>
012  13 WAIT                       "15"
013   6 PRINT                      <6 chars, 0 LF, 0 escaped LF>, <19 chars, 0 LF, 1 escaped LF>
014  13 WAIT                       "30"
015  10 TOUCH
016  41 WINDOW_VISIBLE             "FALSE"
017  68 CHARA_FULL                 "100111", "C", "6"
018  18 FADEIN                     "100111", "30"
019  41 WINDOW_VISIBLE             "TRUE"
020   9 BGM                        "bgm_M156_Ver2", "0", "0", "1", "0.5"
021   4 FOCUS                      "100111"
022  50 BUSTUP                     "100111", "0"
023  12 VO                         "vo_adv_7023000_000"
024   3 FACE                       "100111", "6"
025   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <11 chars, 0 LF, 0 escaped LF>
026  13 WAIT                       "65"
027   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
028   3 FACE                       "100111", "1"
029   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <13 chars, 0 LF, 0 escaped LF>
030  10 TOUCH
031   4 FOCUS                      "100111"
032  50 BUSTUP                     "100111", "0"
033  12 VO                         "vo_adv_7023000_001"
034   3 FACE                       "100111", "1"
035   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <25 chars, 0 LF, 0 escaped LF>
036  13 WAIT                       "65"
037   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
038  25 NOD                        "100111"
039  26 SE                         "se_adv_step_leaves_move_01"
040   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
041  13 WAIT                       "40"
042   3 FACE                       "100111", "2"
043   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <8 chars, 0 LF, 0 escaped LF>
044  10 TOUCH
045  11 CHOICE                     <12 chars, 0 LF, 0 escaped LF>, "1"
046   7 TAG                        "1"
047   4 FOCUS                      "100111"
048  50 BUSTUP                     "100111", "0"
049  12 VO                         "vo_adv_7023000_002"
050   3 FACE                       "100111", "2"
051   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <6 chars, 0 LF, 0 escaped LF>
052  13 WAIT                       "50"
053   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
054   3 FACE                       "100111", "1"
055   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <11 chars, 0 LF, 0 escaped LF>
056  13 WAIT                       "20"
057   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <16 chars, 0 LF, 0 escaped LF>
058  13 WAIT                       "45"
059   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
060   3 FACE                       "100111", "2"
061   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
062  13 WAIT                       "15"
063   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <18 chars, 0 LF, 0 escaped LF>
064  10 TOUCH
065   4 FOCUS                      "100111"
066  50 BUSTUP                     "100111", "0"
067  12 VO                         "vo_adv_7023000_003"
068   3 FACE                       "100111", "1"
069   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <11 chars, 0 LF, 0 escaped LF>
070  13 WAIT                       "60"
071  59 EMOTION                    "question1_R", "100111", "115", "515", "se_adv_emote_question_01"
072   3 FACE                       "100111", "6"
073   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
074  13 WAIT                       "55"
075   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <10 chars, 0 LF, 1 escaped LF>
076  10 TOUCH
077   9 BGM                        "stop", "5", "1"
078   4 FOCUS                      "0"
079  50 BUSTUP                     "0", "0"
080  12 VO                         "vo_adv_7023000_004"
081   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <6 chars, 0 LF, 0 escaped LF>
082  10 TOUCH
083  41 WINDOW_VISIBLE             "false"
084  19 FADEOUT                    "100111", "30"
085  68 CHARA_FULL                 "100511", "L", "6"
086  68 CHARA_FULL                 "100111", "RC", "6"
087  26 SE                         "se_adv_step_leaves_run_come_01"
088  13 WAIT                       "15"
089  44 CHANGE                     "LC", "L", "30"
090  84 FADEIN_ALL                 "30"
091  41 WINDOW_VISIBLE             "TRUE"
092   9 BGM                        "bgm_M129_Ver2_NoB", "0", "0", "0", "0.5"
093   4 FOCUS                      "100511"
094  50 BUSTUP                     "100511", "0"
095  12 VO                         "vo_adv_7023000_005"
096   3 FACE                       "100511", "6"
097   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <11 chars, 0 LF, 0 escaped LF>
098  13 WAIT                       "50"
099   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
100   3 FACE                       "100511", "4"
101   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
102  13 WAIT                       "25"
103  25 NOD                        "100511"
104  26 SE                         "se_adv_cloth_move_normal_01"
105   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
106  13 WAIT                       "35"
107   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <5 chars, 0 LF, 0 escaped LF>
108  13 WAIT                       "45"
109   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
110  10 TOUCH
111   4 FOCUS                      "100111"
112  50 BUSTUP                     "100111", "0"
113  12 VO                         "vo_adv_7023000_006"
114   3 FACE                       "100111", "6"
115  59 EMOTION                    "notice1_L", "100111", "-50", "540", "se_adv_emote_common_01"
116   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
117  13 WAIT                       "35"
118   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <29 chars, 0 LF, 1 escaped LF>
119  13 WAIT                       "10"
120   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
121  13 WAIT                       "40"
122   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <10 chars, 0 LF, 1 escaped LF>
123  13 WAIT                       "35"
124   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <6 chars, 0 LF, 0 escaped LF>
125  13 WAIT                       "25"
126   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
127  10 TOUCH
128   4 FOCUS                      "100511"
129  50 BUSTUP                     "100511", "0"
130  12 VO                         "vo_adv_7023000_007"
131   3 FACE                       "100511", "3"
132  25 NOD                        "100511"
133   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <5 chars, 0 LF, 0 escaped LF>
134  13 WAIT                       "50"
135   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <8 chars, 0 LF, 1 escaped LF>
136  13 WAIT                       "20"
137   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <11 chars, 0 LF, 0 escaped LF>
138  13 WAIT                       "25"
139   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <10 chars, 0 LF, 0 escaped LF>
140  13 WAIT                       "45"
141   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
142   3 FACE                       "100511", "1"
143   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
144  13 WAIT                       "20"
145   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <13 chars, 0 LF, 0 escaped LF>
146  10 TOUCH
147   4 FOCUS                      "100111"
148  50 BUSTUP                     "100111", "0"
149  12 VO                         "vo_adv_7023000_008"
150   3 FACE                       "100111", "6"
151   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <18 chars, 0 LF, 0 escaped LF>
152  13 WAIT                       "55"
153   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <10 chars, 0 LF, 0 escaped LF>
154  10 TOUCH
155   4 FOCUS                      "100511"
156  50 BUSTUP                     "100511", "0"
157  12 VO                         "vo_adv_7023000_009"
158   3 FACE                       "100511", "6"
159   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <17 chars, 0 LF, 0 escaped LF>
160  13 WAIT                       "35"
161   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
162   3 FACE                       "100511", "1"
163   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
164  13 WAIT                       "25"
165   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <6 chars, 0 LF, 0 escaped LF>
166  13 WAIT                       "10"
167   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 1 escaped LF>
168  13 WAIT                       "35"
169   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <11 chars, 0 LF, 0 escaped LF>
170  10 TOUCH
171   4 FOCUS                      "100511"
172  50 BUSTUP                     "100511", "0"
173  12 VO                         "vo_adv_7023000_010"
174   3 FACE                       "100511", "2"
175  59 EMOTION                    "twinkle1_R", "100511", "-100", "465", "se_adv_emote_twinkle_01"
176   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
177  13 WAIT                       "25"
178   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <10 chars, 0 LF, 0 escaped LF>
179  13 WAIT                       "35"
180   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <15 chars, 0 LF, 0 escaped LF>
181  13 WAIT                       "50"
182   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
183   3 FACE                       "100511", "1"
184   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
185  13 WAIT                       "15"
186   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <13 chars, 0 LF, 0 escaped LF>
187  10 TOUCH
188  11 CHOICE                     <9 chars, 0 LF, 0 escaped LF>, "2"
189  11 CHOICE                     <5 chars, 0 LF, 0 escaped LF>, "3"
190   7 TAG                        "2"
191   4 FOCUS                      "100111"
192  50 BUSTUP                     "100111", "0"
193  12 VO                         "vo_adv_7023000_011"
194   3 FACE                       "100111", "2"
195   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <13 chars, 0 LF, 0 escaped LF>
196  13 WAIT                       "55"
197   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
198  25 NOD                        "100111"
199   3 FACE                       "100111", "1"
200   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <1 chars, 0 LF, 0 escaped LF>
201  26 SE                         "se_adv_cloth_move_give_01"
202   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <5 chars, 0 LF, 0 escaped LF>
203  13 WAIT                       "15"
204   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
205  10 TOUCH
206   4 FOCUS                      "100511"
207  50 BUSTUP                     "100511", "0"
208  12 VO                         "vo_adv_7023000_012"
209   3 FACE                       "100511", "2"
210   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <8 chars, 0 LF, 0 escaped LF>
211  13 WAIT                       "30"
212   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
213   3 FACE                       "100511", "1"
214   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <15 chars, 0 LF, 0 escaped LF>
215  10 TOUCH
216   8 GOTO                       "4"
217   7 TAG                        "3"
218   4 FOCUS                      "100511"
219  50 BUSTUP                     "100511", "0"
220  12 VO                         "vo_adv_7023000_013"
221   3 FACE                       "100511", "3"
222   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <14 chars, 0 LF, 0 escaped LF>
223  13 WAIT                       "60"
224   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
225   3 FACE                       "100511", "1"
226   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
227  13 WAIT                       "30"
228   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <12 chars, 0 LF, 0 escaped LF>
229  13 WAIT                       "35"
230   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <16 chars, 0 LF, 1 escaped LF>
231  10 TOUCH
232   4 FOCUS                      "100111"
233  50 BUSTUP                     "100111", "0"
234  12 VO                         "vo_adv_7023000_014"
235   3 FACE                       "100111", "1"
236  25 NOD                        "100111"
237  26 SE                         "se_adv_cloth_move_normal_01"
238   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <5 chars, 0 LF, 0 escaped LF>
239  13 WAIT                       "40"
240   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <15 chars, 0 LF, 0 escaped LF>
241  13 WAIT                       "60"
242   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <15 chars, 0 LF, 1 escaped LF>
243  13 WAIT                       "50"
244   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
245   3 FACE                       "100111", "2"
246   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <6 chars, 0 LF, 0 escaped LF>
247  13 WAIT                       "15"
248   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
249  10 TOUCH
250   3 FACE                       "100111", "1"
251   7 TAG                        "4"
252   4 FOCUS                      "100511"
253  50 BUSTUP                     "100511", "0"
254  12 VO                         "vo_adv_7023000_015"
255   3 FACE                       "100511", "1"
256   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <6 chars, 0 LF, 0 escaped LF>
257  13 WAIT                       "20"
258   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <5 chars, 0 LF, 0 escaped LF>
259  13 WAIT                       "25"
260   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <17 chars, 0 LF, 1 escaped LF>
261  13 WAIT                       "40"
262   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <17 chars, 0 LF, 1 escaped LF>
263  13 WAIT                       "35"
264   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
265  10 TOUCH
266   4 FOCUS                      "100111"
267  50 BUSTUP                     "100111", "0"
268  12 VO                         "vo_adv_7023000_016"
269   3 FACE                       "100111", "2"
270  25 NOD                        "100111"
271   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <5 chars, 0 LF, 0 escaped LF>
272  13 WAIT                       "50"
273   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
274   3 FACE                       "100111", "2"
275   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
276  13 WAIT                       "45"
277   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
278  13 WAIT                       "20"
279   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <25 chars, 0 LF, 0 escaped LF>
280  10 TOUCH
281   3 FACE                       "100111", "1"
282   4 FOCUS                      "100511"
283  50 BUSTUP                     "100511", "0"
284  12 VO                         "vo_adv_7023000_017"
285   3 FACE                       "100511", "6"
286  59 EMOTION                    "exclamation1_R", "100511", "25", "595", "se_adv_emote_common_01"
287   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
288  13 WAIT                       "20"
289   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 0 escaped LF>
290  13 WAIT                       "25"
291   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
292  10 TOUCH
293   4 FOCUS                      "100111"
294  50 BUSTUP                     "100111", "0"
295  12 VO                         "vo_adv_7023000_018"
296   3 FACE                       "100111", "6"
297   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
298  13 WAIT                       "40"
299   3 FACE                       "100111", "1"
300   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <6 chars, 0 LF, 0 escaped LF>
301  13 WAIT                       "10"
302   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <22 chars, 0 LF, 1 escaped LF>
303  13 WAIT                       "55"
304   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
305  10 TOUCH
306   4 FOCUS                      "100511"
307  50 BUSTUP                     "100511", "0"
308  12 VO                         "vo_adv_7023000_019"
309   3 FACE                       "100511", "1"
310   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <28 chars, 0 LF, 0 escaped LF>
311  10 TOUCH
312   4 FOCUS                      "100111"
313  50 BUSTUP                     "100111", "0"
314  12 VO                         "vo_adv_7023000_020"
315   3 FACE                       "100111", "6"
316   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <24 chars, 0 LF, 0 escaped LF>
317  13 WAIT                       "80"
318   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <19 chars, 0 LF, 1 escaped LF>
319  13 WAIT                       "60"
320   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
321   3 FACE                       "100111", "1"
322   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
323  13 WAIT                       "15"
324   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <11 chars, 0 LF, 0 escaped LF>
325  10 TOUCH
326   4 FOCUS                      "100511"
327  50 BUSTUP                     "100511", "0"
328  12 VO                         "vo_adv_7023000_021"
329   3 FACE                       "100511", "6"
330   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 0 escaped LF>
331  13 WAIT                       "25"
332  25 NOD                        "100511"
333   3 FACE                       "100511", "4"
334   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
335  13 WAIT                       "25"
336   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
337  10 TOUCH
338   4 FOCUS                      "100111"
339  50 BUSTUP                     "100111", "0"
340  12 VO                         "vo_adv_7023000_022"
341   3 FACE                       "100111", "1"
342   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <5 chars, 0 LF, 0 escaped LF>
343  13 WAIT                       "30"
344   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <22 chars, 0 LF, 0 escaped LF>
345  13 WAIT                       "55"
346   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
347   3 FACE                       "100111", "2"
348   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <17 chars, 0 LF, 0 escaped LF>
349  13 WAIT                       "35"
350   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <8 chars, 0 LF, 0 escaped LF>
351  10 TOUCH
352   3 FACE                       "100111", "1"
353   4 FOCUS                      "100511"
354  50 BUSTUP                     "100511", "0"
355  12 VO                         "vo_adv_7023000_023"
356   3 FACE                       "100511", "6"
357  59 EMOTION                    "question1_R", "100511", "120", "450", "se_adv_emote_question_01"
358   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
359  13 WAIT                       "60"
360   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
361  13 WAIT                       "50"
362   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <16 chars, 0 LF, 1 escaped LF>
363  10 TOUCH
364   4 FOCUS                      "100511"
365  50 BUSTUP                     "100511", "0"
366  12 VO                         "vo_adv_7023000_024"
367   3 FACE                       "100511", "6"
368  25 NOD                        "100511"
369   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
370  13 WAIT                       "20"
371   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <8 chars, 0 LF, 0 escaped LF>
372  13 WAIT                       "40"
373   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
374  13 WAIT                       "35"
375   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <21 chars, 0 LF, 1 escaped LF>
376  10 TOUCH
377   4 FOCUS                      "100511"
378  50 BUSTUP                     "100511", "0"
379  12 VO                         "vo_adv_7023000_025"
380   3 FACE                       "100511", "6"
381   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
382  13 WAIT                       "40"
383   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <16 chars, 0 LF, 0 escaped LF>
384  13 WAIT                       "65"
385   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 1 escaped LF>
386  13 WAIT                       "30"
387   3 FACE                       "100511", "1"
388   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <14 chars, 0 LF, 0 escaped LF>
389  10 TOUCH
390   4 FOCUS                      "100111"
391  50 BUSTUP                     "100111", "0"
392  12 VO                         "vo_adv_7023000_026"
393   3 FACE                       "100111", "2"
394   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <8 chars, 0 LF, 0 escaped LF>
395  13 WAIT                       "60"
396   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
397   3 FACE                       "100111", "1"
398   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
399  13 WAIT                       "30"
400   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <18 chars, 0 LF, 0 escaped LF>
401  13 WAIT                       "45"
402   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <4 chars, 0 LF, 0 escaped LF>
403  13 WAIT                       "40"
404   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
405  59 EMOTION                    "note1_L", "100111", "-70", "515", "se_adv_emote_note_01"
406   3 FACE                       "100111", "2"
407   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <17 chars, 0 LF, 0 escaped LF>
408  10 TOUCH
409   3 FACE                       "100111", "1"
410   4 FOCUS                      "100511"
411  50 BUSTUP                     "100511", "0"
412  12 VO                         "vo_adv_7023000_027"
413   3 FACE                       "100511", "1"
414   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <21 chars, 0 LF, 0 escaped LF>
415  13 WAIT                       "50"
416   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
417   3 FACE                       "100511", "2"
418   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
419  10 TOUCH
420   4 FOCUS                      "100111"
421  50 BUSTUP                     "100111", "0"
422  12 VO                         "vo_adv_7023000_028"
423   3 FACE                       "100111", "1"
424   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
425  13 WAIT                       "30"
426   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
427  13 WAIT                       "35"
428   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
429   3 FACE                       "100111", "2"
430   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <24 chars, 0 LF, 0 escaped LF>
431  10 TOUCH
432   3 FACE                       "100111", "1"
433   4 FOCUS                      "100511"
434  50 BUSTUP                     "100511", "0"
435  12 VO                         "vo_adv_7023000_029"
436   3 FACE                       "100511", "1"
437   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <14 chars, 0 LF, 0 escaped LF>
438  13 WAIT                       "45"
439   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <2 chars, 0 LF, 1 escaped LF>
440  25 NOD                        "100511"
441   3 FACE                       "100511", "2"
442   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <1 chars, 0 LF, 0 escaped LF>
443  26 SE                         "se_adv_stepadd_cloth_norm_01_move_01"
444   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
445  13 WAIT                       "25"
446   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <9 chars, 0 LF, 0 escaped LF>
447  13 WAIT                       "20"
448   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <7 chars, 0 LF, 0 escaped LF>
449  10 TOUCH
450   4 FOCUS                      "100111"
451  50 BUSTUP                     "100111", "0"
452  12 VO                         "vo_adv_7023000_030"
453   3 FACE                       "100111", "2"
454  24 POP                        "100111"
455  26 SE                         "se_adv_cloth_move_give_01"
456   6 PRINT                      <3 chars, 0 LF, 0 escaped LF>, <3 chars, 0 LF, 0 escaped LF>
457  10 TOUCH
458  41 WINDOW_VISIBLE             "FALSE"
459  45 FADEOUT_ALL                "30"
460  86 BG_PAN                     "0", "-170"
461  41 WINDOW_VISIBLE             "TRUE"
462   4 FOCUS                      "0"
463  50 BUSTUP                     "0", "0"
464   3 FACE                       "0", "1"
465   6 PRINT                      <6 chars, 0 LF, 0 escaped LF>, <16 chars, 0 LF, 0 escaped LF>
466  13 WAIT                       "15"
467   6 PRINT                      <6 chars, 0 LF, 0 escaped LF>, <17 chars, 0 LF, 1 escaped LF>
468  13 WAIT                       "30"
469  10 TOUCH
470  41 WINDOW_VISIBLE             "FALSE"
471   9 BGM                        "stop", "1"
472  67 SE_PAUSE                   "amb_adv_forest_01", "1"
473  27 BLACK_OUT                  "1", "1"
474  58 AUTO_END
```

</details>

### Census manifest and all size and window occurrences

**[VERIFIED-BUNDLE]** Each cell lists `row=argument` in raw order. `∅` means the audited bundle has no occurrence, and `—` means that locale was outside the cohort for this episode. The separate named sample has the same rows as JP `7023000`.

<details>
<summary>Show 36 matched pairs and 21 unmatched cohort entries</summary>

| Episode | JP 36 | JP 85 | Global 36 | Global 85 |
|---|---|---|---|---|
| 0000011 | ∅ | ∅ | ∅ | ∅ |
| 0000062 | ∅ | ∅ | — | — |
| 0000166 | ∅ | ∅ | ∅ | ∅ |
| 0000330 | ∅ | ∅ | ∅ | ∅ |
| 0000701 | — | — | ∅ | ∅ |
| 0000704 | ∅ | ∅ | ∅ | ∅ |
| 0001005 | ∅ | ∅ | — | — |
| 1001001 | ∅ | ∅ | ∅ | ∅ |
| 1001500 | ∅ | ∅ | — | — |
| 1030005 | ∅ | ∅ | ∅ | ∅ |
| 1063001 | ∅ | 311=3, 321=1, 416=3, 427=1 | ∅ | 310=3, 320=1, 415=3, 426=1 |
| 1900998 | ∅ | ∅ | — | — |
| 1900999 | ∅ | ∅ | ∅ | ∅ |
| 2000001 | ∅ | ∅ | ∅ | ∅ |
| 2007007 | ∅ | ∅ | ∅ | ∅ |
| 2012012 | ∅ | 32=2, 121=1, 351=2, 419=1 | ∅ | 32=2, 118=1, 339=2, 399=1 |
| 2102099 | 810=50, 827=38, 858=50, 869=23 | 857=3, 868=1 | 760=50, 777=38, 808=50, 819=23 | 807=3, 818=1 |
| 2103001 | ∅ | 468=2, 498=1, 776=2, 796=1 | — | — |
| 2301011 | ∅ | 576=2, 596=2, 620=1 | — | — |
| 3001001 | ∅ | 278=2, 316=1 | ∅ | 276=2, 314=1 |
| 3006002 | ∅ | 755=2, 802=1 | ∅ | 752=2, 799=1 |
| 3012001 | 920=60, 931=23 | ∅ | 884=60, 895=23 | ∅ |
| 3017003 | 1390=50, 1402=23, 1552=50, 1562=23, 1570=50, 1579=23 | 1551=3, 1561=1 | 1352=50, 1364=23, 1512=50, 1522=23, 1530=50, 1539=23 | 1511=3, 1521=1 |
| 3022001 | 308=38, 317=23, 407=40, 418=23, 793=50, 805=23, 881=50, 892=23 | 406=3, 417=1, 792=3, 804=1, 880=3, 891=1 | — | — |
| 3022003 | 120=50, 132=23, 754=40, 765=23, 834=50, 847=23, 1140=40, 1153=23 | 119=3, 131=1, 833=3, 846=1, 1139=3, 1152=1 | — | — |
| 4001001 | ∅ | ∅ | ∅ | ∅ |
| 4003007 | ∅ | ∅ | ∅ | ∅ |
| 4003013 | ∅ | ∅ | — | — |
| 4004103 | ∅ | ∅ | ∅ | ∅ |
| 4007201 | ∅ | ∅ | ∅ | ∅ |
| 4015001 | 24=28, 41=23, 224=50, 236=23 | 23=3, 40=1, 223=3, 235=1 | — | — |
| 5001000 | ∅ | 286=2, 337=1, 546=2, 561=1 | ∅ | 284=2, 335=1, 543=2, 558=1 |
| 5001205 | ∅ | ∅ | — | — |
| 5010302 | ∅ | ∅ | ∅ | ∅ |
| 5012006 | — | — | ∅ | 190=2, 250=1 |
| 5025008 | ∅ | ∅ | ∅ | ∅ |
| 5052007 | ∅ | ∅ | ∅ | ∅ |
| 5222411 | 91=30, 109=23, 295=45, 310=23 | 90=3, 108=1, 294=3, 309=1 | — | — |
| 6017101 | ∅ | ∅ | ∅ | ∅ |
| 6025101 | ∅ | ∅ | ∅ | ∅ |
| 6027107 | ∅ | ∅ | — | — |
| 6033109 | ∅ | ∅ | ∅ | ∅ |
| 6040410 | ∅ | ∅ | ∅ | ∅ |
| 6144207 | ∅ | ∅ | — | — |
| 7001000 | ∅ | ∅ | ∅ | ∅ |
| 7004003 | ∅ | ∅ | ∅ | ∅ |
| 7008001 | ∅ | ∅ | ∅ | ∅ |
| 7011005 | ∅ | ∅ | ∅ | ∅ |
| 7012000 | ∅ | 69=2, 94=1 | — | — |
| 7023000 | ∅ | ∅ | — | — |
| 7030004 | ∅ | ∅ | — | — |
| 9000003 | 8=50, 18=23, 45=50, 55=23, 83=50, 95=23, 272=32, 282=23, 416=50, 428=23, 488=50, 499=23 | 7=3, 17=1, 44=3, 54=1, 82=3, 94=1, 271=3, 281=1, 415=3, 427=1, 487=3, 498=1 | — | — |
| 9001105 | ∅ | ∅ | ∅ | ∅ |
| 9012156 | ∅ | 42=2, 55=1 | ∅ | 42=2, 55=1 |
| 9024155 | ∅ | ∅ | ∅ | ∅ |
| 9101016 | ∅ | ∅ | ∅ | ∅ |
| 9501105 | 34=28, 55=23 | 33=3, 54=1 | — | — |

</details>

### Complete client enum

**[VERIFIED-IL/PREFAB]** Mono.Cecil constant fields from `Elements.CommandNumber`.

<details>
<summary>Show all 129 enum members</summary>

```text
  -1 NONE
  0 TITLE
  1 OUTLINE
  2 VISIBLE
  3 FACE
  4 FOCUS
  5 BACKGROUND
  6 PRINT
  7 TAG
  8 GOTO
  9 BGM
  10 TOUCH
  11 CHOICE
  12 VO
  13 WAIT
  14 IN_L
  15 IN_R
  16 OUT_L
  17 OUT_R
  18 FADEIN
  19 FADEOUT
  20 IN_FLOAT
  21 OUT_FLOAT
  22 JUMP
  23 SHAKE
  24 POP
  25 NOD
  26 SE
  27 BLACK_OUT
  28 BLACK_IN
  29 WHITE_OUT
  30 WHITE_IN
  31 TRANSITION
  32 SITUATION
  33 COLOR_FADEIN
  34 FLASH
  35 SHAKE_TEXT
  36 TEXT_SIZE
  37 SHAKE_SCREEN
  38 DOUBLE
  39 SCALE
  40 TITLE_TELOP
  41 WINDOW_VISIBLE
  42 LOG
  43 NOVOICE
  44 CHANGE
  45 FADEOUT_ALL
  46 MOVIE
  47 MOVIE_STAY
  48 BATTLE
  49 STILL
  50 BUSTUP
  51 ENV
  52 TUTORIAL_REWARD
  53 NAME_EDIT
  54 EFFECT
  55 EFFECT_DELETE
  56 EYE_OPEN
  57 MOUTH_OPEN
  58 AUTO_END
  59 EMOTION
  60 EMOTION_END
  61 ENV_STOP
  62 BGM_PAUSE
  63 BGM_RESUME
  64 BGM_VOLUME_CHANGE
  65 ENV_RESUME
  66 ENV_VOLUME
  67 SE_PAUSE
  68 CHARA_FULL
  69 SWAY
  70 BACKGROUND_COLOR
  71 PAN
  72 STILL_UNIT
  73 SLIDE_CHARA
  74 SHAKE_SCREEN_ONCE
  75 TRANSITION_RESUME
  76 SHAKE_LOOP
  77 SHAKE_DELETE
  78 UNFACE
  79 WAIT_TOKEN
  80 EFFECT_ENV
  81 BRIGHT_CHANGE
  82 CHARA_SHADOW
  83 UI_VISIBLE
  84 FADEIN_ALL
  85 CHANGE_WINDOW
  86 BG_PAN
  87 STILL_MOVE
  88 STILL_NORMALIZE
  89 VOICE_EFFECT
  90 TRIAL_END
  91 SE_EFFECT
  92 CHARACTER_UP_DOWN
  93 BG_CAMERA_ZOOM
  94 BACKGROUND_SPLIT
  95 CAMERA_ZOOM
  96 SPLIT_SLIDE
  97 BGM_TRANSITION
  98 SHAKE_ANIME
  99 INSERT_STORY
  100 PLACE
  101 IGNORE_BGM
  102 MULTI_LIPSYNC
  103 JINGLE
  104 TOUCH_TO_START
  105 EVENT_ADV_MOVE_HORIZONTAL
  106 BG_PAN_X
  107 BACKGROUND_BLUR
  108 SEASONAL_REWARD
  109 MINI_GAME
  110 DIALOG_ANIMATION
  111 NEXT_AUTO_CHOICE_DISABLE
  112 CHARA_POS_X
  113 TEXT_COLOR
  114 CHOICE_TEXT_COLOR
  115 NAME_COLOR
  116 CHARA_ADDITIONAL_PARTS
  117 CHARA_ADDITIONAL_PARTS_POSITION
  118 CHARA_ADDITIONAL_PARTS_FADEIN
  119 CHARA_ADDITIONAL_PARTS_FADEOUT
  120 UNLOCK_UNIT
  121 TEXT_OFFSET
  122 TEXT_START
  123 TEXT_SPACING_Y
  124 SFC_SILHOUETTE
  125 REPLACE_ATLAS
  126 CUSTOM_ANIMATION
  127 MAX
```

</details>
