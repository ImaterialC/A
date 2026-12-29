# Phase 4C · Monster Detail PR-1 handoff

Source is unstaged in `D:\Eris-Phase4C-PR1` on `feat/phase4c-monster-probe`, based on [10d86af7](https://github.com/ImaterialC/Eris/tree/10d86af722663c1aa5c00c1478a0e700976f022c). Include both new probe files when staging. The original checkout is untouched.

## Changes

- `compiler/eris_compiler/xunity_parser.py` and `builders/master.py` — `_register_pair` retains normalized `0_MasterDB` literals independently of UI routing. `preferred_master_literal` and `build_master` prefer unique valid values for skill descriptions (46), unit enemy comments (12) and encounter overrides (1). Missing, conflicting or rejected preferences use the existing lookup. Pack format is unchanged.
- Under `runtime/`, `CMakeLists.txt` and `src/platform/android/entry.cpp` wire in `src/hooks/monster_probe.{h,cpp}`. `InstallProbe` checks five typed targets and spans before installation. `db_hook.cpp` reports watched returns via `ObserveReturn`. `ui_hook.cpp` calls `PanelTick` for Unity thread identification and expiry. Weak handles link ordered split results to the controller and plates. `SampleLabel` reads metrics and checks font coverage before and after binding. No layout, marker rendering or settings changes.

## Test Focus

1. Compare packs with the [pinned tracked corpus and DB](../Plans/2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#inputs-and-method), excluding local edits. Expected counts still need verification. Preserve 2,878 skills including 428 fallback hits and 1,952 unit comments. Check Yui 1002002, invalid and conflicting preferences, trimmed 200803 and fallback 680701/680901/681001/681101. Only comment 314807 should change. Expect zero overrides and no unrelated changes.
2. On JP 330 ARM64 Build ID `ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`, launch with `log_level=debug` and an empty `monster_detail.trace` beside `config.json`. Repeat cold with the same pack, first `enable_custom_font=false`, then `true`. Open and reopen Sagittarius 301803 and Yui 600201. Scroll within 15 seconds. Run trial separately. Remove the file and restart for the control.
3. Inspect `[Monster]` in `eris.log`. Match UTF-16 code-unit FNV-1a hashes after game formatting, list identity, block positions and plate metrics. A DB return alone cannot prove selection. `first=-1` means no unique sequence. `U25BA=-1` means unknown. Require `A=1` for a usable glyph result. Check truncation after 32 DB events or 72 detail events per open. Only the first two opens per case are sampled.

## Remaining Chores

The single MSVC C++17 `/Zs` invocation **failed**. No diagnostics for `monster_probe.cpp`. My standalone invocation omitted CMake’s `ERIS_RUNTIME_VERSION` definition, so both DB and UI checks hit C2065 at `pack_manifest.h:25`. No retry, tests, builds, lint or device runs. Python and Android entry code remain unchecked.

Testing and Chores own focused tests, pack diff, source review and delivery, lint and docs. Run Runtime CI and manually dispatch Patcher CI at the same source SHA. Record APK, runtime and pack hashes, settings and MuMu traces. Return results for the [next decision](../Plans/2026-12-29_Phase4C-Monster-and-Shadow-Descriptions.md#first-coding-handoff). Layout and stock glyph viability remain unverified.
