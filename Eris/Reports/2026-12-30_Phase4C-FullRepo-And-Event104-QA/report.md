# Phase 4C full-repo and Event 104 QA

[PR #30](https://github.com/ImaterialC/Eris/pull/30) is open at `42af703ed75a718397230219f275be4ffb34ca11`. The [Runtime](https://github.com/ImaterialC/Eris/actions/runs/52787390484), [Pack](https://github.com/ImaterialC/Eris/actions/runs/52787390389) and [Patcher](https://github.com/ImaterialC/Eris/actions/runs/52787390608) PR runs failed before runner startup. Only three PR workflows were triggered by the push. No duplicate push runs or additional manual dispatches. Merge and pack-en-latest remain blocked.

## Local recovery and Actions budget

The account showed $12 of $12 included usage consumed and paid overflow blocked. No billing, repository visibility or runner settings changed. Among the last 100 runs sampled, successful Patcher runs accounted for 12 push, 9 PR and 11 manual runs. Their summed wall time was 18,265 seconds across parallel workflows. This is not billed runner time.

[Workflow changes](https://github.com/ImaterialC/Eris/commit/d4e6852) remove standalone push runs for Runtime and Pack, cancel superseded PR runs, defer draft builds until ready, and cap Runtime, Pack and Patcher jobs at 30 minutes. Patcher still builds on main and release tags. For manual candidate runs, select `smoke_stock=true` to include the stock 327 XAPK audit. Nightly dispatch or requesting the patched XAPK also selects it. Scheduled pack and game checks move from daily to Mondays UTC (14 to 2 scheduled starts per week once merged). Unchanged scheduled pack inputs skip compiler and C++ work. Actionlint 1.7.12 passed all four files with shellcheck and pyflakes integrations disabled. Hosted execution remains unverified.

### Local checks

| Check | Result | Evidence |
| --- | --- | --- |
| Python | PASS | Rechecked compiler and scripts/ci with cache disabled, 32 passed. |
| Native host | PASS locally | Debug MSVC CTest 7/7 including test_phase4c and test_monster_detail. Scratch build used a clock compatibility header and MSVC warning flags. Linux ASan/UBSan remains unverified. |
| Pack parity | PASS | test_translation_store passed directly on compiler fixture and after CLI install of 16 files. |
| NDK r27c | PASS | Both Release ABIs built and passed verify_elf_16kb.py, three PT_LOAD segments each. |
| Pack | PASS locally | Strict schema and font validation, workflow ConstText provenance, placeholder and full-story checks passed. |
| JVM | PASS | 16 core and 11 app tests with zero skips or failures. |

The first local fetch timed out. The workflow fallback resolved JP TruthVersion 10071920. Windows held a UnityPy handle open on font_base.unity3d during removal. A scratch-only Python audit hook collected unused objects before Unity file deletion. The compiler source and validation rules remained unchanged. Direct Windows CLI invocation without this workaround encountered WinError 32.

The core archive contains 5,197 files and 2,367 Android story bundles. All 3,725 remote index entries matched the size and SHA-256 of files at PriconneRe-TL `238980e965108f133a13a2530526ed6d67de7397`. Paths covered all 21 eligible Texture folders (ForAMD excluded per plan), Other/atlases and Other/Alpha. No textures ZIP. The archive includes ui_regex.json and unit_aliases.json. Zero fonts qualified because two targeted Windows and one used Unity 2018. Visual glyph fallback remains unverified.

Build report counts

```json
{
  "master_tables": 357,
  "master_entries": 186956,
  "const_text": 5508,
  "ui_paths": 1,
  "ui_path_entries": 73508,
  "story_dict": 191440,
  "stories": 2363,
  "text_settings": 431,
  "fonts": 0,
  "bundles": 2714,
  "atlas_pngs": 114,
  "atlas_jsons": 107,
  "texture2d": 1925,
  "duplicate_textures": 40,
  "alpha": 1686,
  "textures_index": 3725,
  "ui_regex": 2211,
  "unit_aliases": 630
}
```

### APK build

The initial R8 release build failed on a missing TextureDownload class. [Gradle fix](https://github.com/ImaterialC/Eris/commit/42af703) compiles the shared Java source directly while keeping the DEX-bearing bridge JAR out of R8. The local build uses versionCode 710 and the cached Senbei JNI binary verified byte-for-byte against the earlier signed CI APK. Senbei source last changed in 9515a87. Rust was not rebuilt locally.

Senbei and AGPL-free debug and unsigned R8 release builds passed. All four APKs passed 16 KB ZIP alignment, ELF and packaging checks. Both release mappings passed. All four contained the expected runtime bytes and one bridge DEX with ErisAssetFetcher and TextureDownload. Both debug app DEX sets also contained TextureDownload.

### Local artifact SHA-256

```text
3d94d0131ef620456dcbbcec503b776e8f0b3d277ba18026917cac5455ac8169  pack/build-report.json
f494a743cea8753adf4bfe26c6e888f44049611e0a709f33765b246f168f4ce1  pack/eris-pack-en-core.zip
2610851f79c59de1b9c70cc84348e94f9f68f344250fa4af997340d86292d4a3  pack/eris-pack.json
df782cb74dd4a89b9e371c0cd7b1e0bbe507baba0370b6e5766c924062f723a8  liberis.so
0ea840689110d64be6e62ddd620c7f14af9b79e9c9c9295b84f93736c32645d5  liberis-x86_64.so
a033377f6d2f3f85ed663cffd8674e40cade61c78ae7634a1a80ec3a5b5daa4d  senbei/debug/app-debug.apk
4622bdefc1886c44e5d6f99d18207b6bb4fd07b229e2a7605e518cfabe7808e8  senbei/release/app-release-unsigned.apk
2fca386cccf8d8c06a8604457d7d37e519009264aaae0d0265e6439a05983ee8  agpl-free/debug/app-debug.apk
420aa45442111051ac859e419d50d66dafac4d24e758565c0af5db9e798e9c9f  agpl-free/release/app-release-unsigned.apk
```

### Device

MuMuManager confirmed existing instance 0 Eris_Test, Android 15, 127.0.0.1:16384, display 1600×900 at 240 DPI. Installed Eris versionCode 650 and JP were present. The baseline crash buffer was empty. Config backup SHA-256 was `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`.

Signing and installation are blocked. The local PKCS#12 requires a password and the accompanying text file is a base64 copy of the same keystore. No app or game was replaced. The config hash remained identical and the final crash buffer was empty. Neither observation tests candidate runtime behavior. No repatch, atlas sync, remote hot-swap, duplicate distances or visual QA was possible.


## Initial hosted attempt at d9a12f5

| Gate | Result | Evidence |
| --- | --- | --- |
| Local precheck | PASS | Head `e298c4925fff720453f77048a73430b7e0b66b42`, 50 modified and 18 untracked feature files, no `Archive/` or `Apk/` edits, and clean staged whitespace check. |
| Python pytest | PASS | Windows Python 3.12.10 and UnityPy 1.25.0. `PYTHONPATH=D:/Eris/compiler PYTHONDONTWRITEBYTECODE=1 python -m pytest -p no:cacheprovider -ra compiler scripts/ci` returned 32 passed in 5.96 s, including both tests in `test_phase4c.py`. |
| Commit, push, open PR | PASS | All 68 files committed and pushed. PR head matched the local commit and the feature worktree was clean. |
| Runtime CI | FAIL (job startup) | [PR run](https://github.com/ImaterialC/Eris/actions/runs/52784807504). Host ASan/UBSan CTest and both NDK targets remain unverified. |
| Pack CI | FAIL (job startup) | [PR run](https://github.com/ImaterialC/Eris/actions/runs/52784807486). Compiler CI and C++ contract parity remain unverified. |
| Patcher CI | FAIL (job startup) | [PR run](https://github.com/ImaterialC/Eris/actions/runs/52784807563). JVM, bridge DEX, runtime and APK acceptance remain unverified. |
| Candidate signed Patcher build | FAIL (job startup) | [Dispatch](https://github.com/ImaterialC/Eris/actions/runs/52784817561) used `publish_channel=none`. |
| Candidate full-repo pack build | FAIL (job startup) | [Dispatch](https://github.com/ImaterialC/Eris/actions/runs/52784817634) used `full_stories=true`, `skip_textures=false`, `publish_release=false`. Pack contents, index coverage, ZIP omission, build counts and artifact SHA-256 digests remain unverified. |
| MuMu #0 installation, config, repatch and atlas sync | UNVERIFIED | Candidate artifact gates failed. No device actions or config changes. |
| Quests full atlas coverage | UNVERIFIED | No candidate device run or screenshot. |
| Revival and Event 104 duplicate resolution | UNVERIFIED | No candidate device run, screenshots or texture diagnostics. |
| Tower of Luna EX and 779F Monster Details | UNVERIFIED | No candidate device run or screenshots for wrapping, bullets, recycled plates or rollback. |
| Crash buffer and config restoration | UNVERIFIED | No candidate device run or config edits. |
| Merge, clean main sync and public refresh | GATED | PR remains open and the Eris checkout remains on the clean feature branch. |

GitHub returned this annotation on Runtime and Pack checks and on jobs in the PR Patcher run and both candidate dispatches:

> The job was not started because recent account payments have failed or your spending limit needs to be increased. Please check the 'Billing & plans' section in your settings

Both candidate watches exited 1. The failure occurred before compilation or pack generation. The process-only GitHub CLI credential fallback was cleared on shell exit.

## Duplicate texture diagnostics

| Screen | Name | Scope | WxH | Chosen variant or rejection | Dist | Margin |
| --- | --- | --- | --- | --- | --- | --- |
| Revival / Event 104 | No observations | — | — | — | — | — |

No candidate `[Texture] dup` lines, remote fetch, hot-swap, AlphaSwap, UI regex, unit alias, or crash logs were collected. No candidate visual evidence is available.

Locked plans: [Opsi A](https://github.com/ImaterialC/A/commit/2ad97187fe589dd52a51b8ef741ebdf155074987), [full-repo textures and modules](https://github.com/ImaterialC/A/commit/3868493153ed51200120fbf5bb99fdf044fb053c).
