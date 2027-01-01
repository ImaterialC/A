# Eris 837f789 Android 15 PC parity and SkillProbe QA

Live QA was blocked at device preflight. MuMu Manager reported instance 0, `Eris_Test`, as Android 15.0 with `is_process_started=false` and `is_android_started=false`. The bundled ADB returned `cannot connect to 127.0.0.1:16384: No connection could be made because the target machine actively refused it. (10061)`, followed by `error: device '127.0.0.1:16384' not found`. A host TCP check returned no matching connection or listener. This pass required an already-running instance.

| Check | Result |
| --- | --- |
| Published nightly APK and arm64 runtime hashes | PASS |
| Track A OFL composite bundle hashes | PASS |
| Android 15 ADB connectivity | FAIL |
| In-place APK update, installed versionCode 950 and installed runtime hash | UNVERIFIED |
| Font overlay, composite load and footer face | UNVERIFIED |
| Nea Slimy Darling♡, eight effect rows, 3s invincibility and description clipping | UNREACHED |
| Sheffy Snowstep++, face and alignment | UNREACHED |
| Muimi True Ruin: Spiresbane Blade, clipping and four effect rows | UNREACHED |
| Monster Details control and Event Boss Weak/Detail resize | UNREACHED |
| Characters Element tabs and Shop tab resize | UNREACHED |
| Crash buffer and Phase 0 H1–H4 | UNVERIFIED |

Nightly release assets were downloaded directly from `ImaterialC/Eris-Release@nightly` for commit `837f78975935cb4a872bc11b3a934ae4903b654a`. Only the two font bundles and `coverage.json` were extracted from the existing Track A core ZIP.

| Artifact | Observed SHA-256 |
| --- | --- |
| `eris-app-senbei-837f789.apk` | `ba576e1fd933d43f6c2ea9143474ed9a0faf539a748ef9d81d8d170b0f590df8` |
| `liberis-arm64-v8a-837f789.so` (download) | `b6b0fd3e062b23a1e409fdb3d9a9467194a5fa795e16fdb33c38d9a43873674e` |
| `font_base.unity3d` | `2d87e27bf2b850b207c7e57fbf779022169bdcd8adce49d77ed166846e5757fa` |
| `font_nunitoextrabold.unity3d` | `431e11cae97b8fe4f275e64a1cb9a27a677b4b521c1d9d7958d35af1385ae0a7` |
| `coverage.json` | `b2838f80ce2ce0ad42e59e2c72d17e66b0ad7eee3f3b06d3e0f1a092725b9846` |

Device commands stopped at connectivity. No device config, checksum list, fonts or installed apps were changed, so restoration was unnecessary. No screenshots or focused excerpt were captured. There are no observed `[SkillProbe]` or `[Font]` lines to quote.
