# PR #37 Live Skill Detail QA (`2f4cf8b`)

- **PR / Commit:** `ImaterialC/Eris` PR #37 (`fix/v330-skill-plates-paragraphs`) @ `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`
- **CI Run:** `53110878146` (`eris-android-app-release-signed`, `liberis-arm64-v8a`)
- **Device:** MuMu #0 (`127.0.0.1:16384`, Android 15, `jp.co.cygames.princessconnectredive` Ver. 12.10.0, `dev.imaterial.cornelia.eris` `v0.1.0-pr.2f4cf8b (910)`)
- **Existing Pack:** `2026.12.31+f365642`
- **Date:** 2027-01-01

## Artifact & Install Verification

| Item | Filename / Path | SHA-256 | Result |
|---|---|---|---|
| Senbei Signed APK | `eris-android-app-release-signed/app-release.apk` | `be02d625b2f728014e17e74e20b4998f91679f606c193327ba0e89aae14006fb` | Installed (`adb install -r` Success) |
| Signer Metadata | `eris-android-app-release-signed/signer-sha256.txt` | `9bcf56ce5d7e89dd2095b8e19ac92815b233044adea0f6d25896e72caf496cbf` | Recorded |
| Downloaded `liberis` | `liberis-arm64-v8a/liberis-arm64-v8a.so` | `495ba41226ed78f66ba47c63e49e7364f8e46b03c6169ec1177c8cb4e687e91e` | Baseline |
| Installed `liberis.so` | `/data/app/~~4oN4jc5pTPXvpfgMr3RZ0Q==/jp.co.cygames.princessconnectredive-BVant7R0weMj-0JELfv7eQ==/lib/arm64/liberis.so` | `495ba41226ed78f66ba47c63e49e7364f8e46b03c6169ec1177c8cb4e687e91e` | **EXACT MATCH** |
| Config Backup & Restore | `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/config.json` | `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a` | **MATCH** (restored after QA; already had `"log_level":"debug"`) |
| Crash Log | `adb logcat -b crash -d` | — | **0 crashes** |

## Live Verification Matrix

| # | Target | Status | Observed Behavior | Evidence |
|---|---|---|---|---|
| 1 | Nea `Chara Details` (3-line bio) | **UNREACHED** | Tapping Nea's bottom-left portrait opened the `Skills` tab instead of `Chara Details` bio. | — |
| 2 | Nea `Slimy Darling♡` | **FAIL** | **Two issues:** (1) `◆ Desc.` is full-width, but the right edge is horizontally clipped on every long line (`Physical damag`, `Defense b`, `medium Phys`, `on 1 e`, `Critical Da`). (2) `◆ Skill effect` logged `effect-miss count=381` (on both initial open and close/reopen), leaving rows 1–2 and 4–8 in Japanese and only translating row 3 (`Cast time: 0.00s. ►Becomes immune to all d / amage for 6s.`). | `nea-slimy-top.png`, `nea-slimy-effect.png` |
| 3 | Sheffy `Snowstep++` | **PASS** | `◆ Skill effect` logged `effect-hit count=354`. All 9 lines translated as one whole-popup regex with live numbers (`67187`, `8260`, `331`, `1652`, `100`, `427266`), crisp `►` arrows (no tofu), and clean scroll to final line. | `sheffy-snowstep-effect.png` |
| 4 | Muimi `True Ruin: Spiresbane Blade` | **PARTIAL / FAIL (Desc clip)** | `◆ Skill effect` logged `effect-hit count=192`: all 4 English lines with live numbers (`430061`, `496`, `180s`) rendered cleanly. However, `◆ Desc.` shows the same right-edge horizontal clipping (`enemies ahe`, `large physi`, `Upon firs`, `Magic Def`, `nullifies i / act`). | `muimi-ub-effect.png` |

## `[Skill]` Log Summary (`eris-excerpt.log`)

- Startup:
  - `[Store] Pack ready: master=188741, const_text=5539, ui_paths=139586, story_dict=130212, stories_indexed=2603, bundles=3817`
  - `[Skill] verified stride=16 enum=0 text=8`
  - `[Modules] ui_regex loaded=1 alias data=1 search bound=0`
- Nea `Slimy Darling♡` (opened 3× including close/reopen — consistent, no stale binding corruption):
  - `native-layout count=43`, `wrap-width count=538`, `description-rows count=30`, `wrapped count=14`, **`effect-miss count=381`**, `applied count=28`
- Sheffy `Snowstep++`:
  - `native-layout count=34`, `wrap-width count=538`, `description-rows count=22`, `wrapped count=11`, **`effect-hit count=354`**, `wrapped count=10`, `applied count=25`
- Muimi `True Ruin: Spiresbane Blade`:
  - `native-layout count=29`, `wrap-width count=538`, `description-rows count=22`, `wrapped count=10`, **`effect-hit count=192`**, `wrapped count=4`, `applied count=18`

## Overall Verdict: **FAIL (PR #37 requires follow-up)**

1. **Wrap width (`wrap-width count=538`) overflows horizontally** inside `PartsUnitSkillDetailTextPlate/DetailLabel`, clipping right-edge characters on both Nea `Slimy Darling♡` and Muimi `True Ruin: Spiresbane Blade` `◆ Desc.` blocks.
2. **Nea `Slimy Darling♡` `◆ Skill effect` misses whole-popup regex (`effect-miss count=381`)** and falls back to isolated row-3 translation with mid-word break (`d / amage`).
3. **Sheffy `Snowstep++` (`effect-hit count=354`) and Muimi `◆ Skill effect` (`effect-hit count=192`)** work cleanly with live numbers and crisp `►` glyphs.
