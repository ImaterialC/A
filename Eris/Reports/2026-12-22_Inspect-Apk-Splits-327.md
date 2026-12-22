# APK Split Inventory: Version 12.9.7 (Code 327)

Inspection date: 2026-12-22
Source: `ImaterialC/Eris`, `main` at `e45b33780f5140e349a31d0d6fa6628d7fa075e9`
Scope: inspected the unsplit `.apk` files and `.xapk` stored beside the multipart files. Per the follow-up instruction, the `.z01`/`.z02` multipart archives were not unpacked or inspected. No temporary extraction was needed or created.

## Standalone config APK

Input: `Apk/jp.co.cygames.princessconnectredive-327-config.arm64_v8a-121603163-1795783569.apk` (121,603,163 bytes)

The APK contains these `lib/` entries. All use ZIP method **DEFLATED**. Every entry has ELF magic, class **ELF64**, little-endian encoding, and machine **183 (AArch64)**.

| Entry | Uncompressed bytes | ZIP method | ELF |
| --- | ---: | --- | --- |
| `lib/arm64-v8a/libFirebaseCppApp-12_10_1.so` | 4,270,944 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libFirebaseCppAuth.so` | 149,680 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libFirebaseCppMessaging.so` | 67,760 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/lib__1b40__.so` | 1,668,047 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libcri_ware_unity.so` | 2,784,392 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libil2cpp.so` | 309,840,448 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libmain.so` | 6,696 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libnative.so` | 4,700,448 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libsigner.so` | 1,304,840 | DEFLATED | ELF64 AArch64 |
| `lib/arm64-v8a/libunity.so` | 27,282,472 | DEFLATED | ELF64 AArch64 |

`lib__1b40__.so` is present (the `lib__*.so` filename pattern). `libil2cpp.so`, `libnative.so`, `libunity.so`, and `libmain.so` are all present. The binary `AndroidManifest.xml` declares `split="config.arm64_v8a"` and the `<application>` attribute `android:extractNativeLibs="true"`.

## Unsplit XAPK

Input: `Apk/jp.co.cygames.princessconnectredive-327.xapk` (163,807,033 bytes; SHA-256 `f3069e8c3c680cf7ba10b0c0e941182612677c343c7bb11ebabbc3d2e19b63cc`). Its top-level archive entries are:

| Entry | Uncompressed bytes | Compressed bytes | ZIP method | SHA-256 |
| --- | ---: | ---: | --- | --- |
| `jp.co.cygames.princessconnectredive.apk` | 42,191,036 | 42,194,261 | DEFLATED | `77f90ee489d9b098a049ef45bd419e38e17ded9820b720a813f617479d5591e3` |
| `config.arm64_v8a.apk` | 121,603,163 | 121,612,448 | DEFLATED | `0a1a5ff1b9b030865f1c6af4f4c1fd9180b977025c8100784887083e2fff6c25` |

There is no `manifest.json` in the XAPK, so it provides no XAPK-level package, version, or split list. SHA-256 comparison against the standalone files confirms that the contained base APK exactly matches `Apk/jp.co.cygames.princessconnectredive-327-42191036-1795783569.apk`, and the contained config APK exactly matches `Apk/jp.co.cygames.princessconnectredive-327-config.arm64_v8a-121603163-1795783569.apk`.

## Source checkout state

The Eris checkout was fast-forwarded to the expected baseline SHA before inspection. Final `git status --porcelain` was empty at `e45b33780f5140e349a31d0d6fa6628d7fa075e9`.