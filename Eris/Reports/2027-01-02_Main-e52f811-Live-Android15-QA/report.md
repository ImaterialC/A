# Eris e52f811 live Android 15 QA

**Overall result: FAIL at ADB preflight.** The single pass stopped under the mismatch rule.

The acceptance reference was [the approved universal UI parity plan](https://github.com/ImaterialC/A/blob/b9e17ed8527fa5c8ca9f38cd55ff50914451fa54/Eris/Plans/2027-01-02_Universal-UI-Wrap-Sizing-And-Detail-Parity-Plan.md). The requested release was `ImaterialC/Eris-Release@nightly`, commit `e52f81144ee27ed2ca055c7baa88218314bacdb7`, with target versionCode 1050.

## Preflight evidence

`MuMuManager.exe info --vmindex 0` reported index 0, name `Eris_Test`, Android `15.0`, `is_android_started: true`, `player_state: start_finished`, and ADB endpoint `127.0.0.1:16384`.

`adb connect 127.0.0.1:16384` returned:

```text
* daemon not running; starting now at tcp:5037
* daemon started successfully
connected to 127.0.0.1:16384
```

The next command, `adb -s 127.0.0.1:16384 get-state`, failed at the required device gate:

```text
* daemon not running; starting now at tcp:5037
* daemon started successfully
error: device '127.0.0.1:16384' not found
```

Crash-buffer clear and device-file backups were gated on `get-state` and did not run. The pass made no config, translation, or installed-package writes, so there was nothing to restore. No crash or ANR assessment was possible.

## Local SHA-256 checks

Both assets downloaded via `gh release download nightly --repo ImaterialC/Eris-Release` matched their expected digests. Both local bundles were hashed directly from the pre-staged core ZIP.

| File | Observed SHA-256 |
| --- | --- |
| `eris-app-senbei-e52f811.apk` | `7b93e569625442ef457d70f446ea63ae491b119049d82091e3587fc3a867a8d5` |
| `liberis-arm64-v8a-e52f811.so` | `48d98026bd38f9eec00101ef0ddbdc2cab2edc05e5e5f81a6e89c6c980663bac` |
| `font_base.unity3d` | `cfe62b249f28c598da8a7e88cf4a3a0b89980fc54d4203c5aae434249d8121f9` |
| `font_nunitoextrabold.unity3d` | `80815643f0b26f0428400dfe58f5ba7d3a4db3cfee927043c3464dba55aff68d` |

## QA matrix

| Check | Result |
| --- | --- |
| Already-open MuMu #0 identity and Android version via MuMu Manager | PASS |
| ADB `get-state` | FAIL |
| Downloaded nightly and local ZIP font hashes | PASS |
| Installed versionCode 1050 and installed `liberis.so` SHA-256 | UNVERIFIED |
| Device overlay, `const_text.json`, and device font hashes | UNVERIFIED |
| Cold launch, crash and ANR review | UNVERIFIED |
| Home and footer | UNREACHED |
| ViewMenu header, sizing, alignment, and Data Link | UNREACHED |
| Maho and Nea Chara Details, stats rows, and optional kinsoku dialog | UNREACHED |
| Sheffy, Muimi, Djeeta, and Nea Skill Details | UNREACHED |
| Goblin Lancer, optional second monster, Weakness pills, and optional Challenge Goal | UNREACHED |
| Character element tabs and Shop tabs | UNREACHED |

No screenshots were captured. The required excerpt is empty because no runtime log was pulled. There are no observed `[SkillProbe]` Skill or Monster lines, `[Monster]` lines, or `ViewMenuTop` / `GUIGroup_Weak` layout lines to quote.
