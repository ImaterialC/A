# Eris v330 coding handoff for skill actions, fonts and detail layout

[HANDOFF: READY FOR TESTING & CHORES]

Local Eris branch `fix/v330-action-font-detail` has 12 uncommitted source changes on [837f789](https://github.com/ImaterialC/Eris/commit/837f78975935cb4a872bc11b3a934ae4903b654a). Preserve the unrelated pre-existing edit in `docs/README.md`. Follow the [approved plan](../Plans/2027-01-02_Global-Font-Skill-Action-Isolation-And-Detail-Layout-Architecture-Plan.md#delivery-and-acceptance) for acceptance.

## Changes

- `compiler/eris_compiler/{builders/master,validator}.py` and `runtime/src/data/translation_store.cpp` exclude column 19 of `skill_action` and `labyrinth_skill_action_replace` at generation, validation and legacy load. Monster comment bullets remain eligible.
- Under `runtime/src`, `unity/font_manager.{h,cpp}` and `hooks/ui_hook.{h,cpp}` stage font publication, select candidates and reconcile active labels through `TickFonts`. Track each label’s original face and use the native setter with re-entry guards.
- `modules/mod_skill_detail.{h,cpp}`, `hooks/{skill_detail_hook,monster_probe}.cpp`, `hooks/detail_metrics.h` and the UI hook carry the measured face through wrapping. Both wrappers call `CommitDetailRow` after native binding, check ownership and request fresh printed metrics before drift decisions. Skill retry retains the original input, including the description.

## Test Focus

- Verify both tables in fresh and legacy core/shard packs, including numeric aliases. Preserve column 20, Monster/Boss ► comments, ConstText and the complete Nea effect. Recheck the former count-381 miss.
- Exercise early and already visible labels, Japanese, mixed and numeric text, named → base → stock coverage, reload and disable. Check non-Humming stock faces and inherited dynamic UIFont sizes.
- On Android 15, cold-start both the original QA pack with overlay and a fresh pack. Check Sheffy, Muimi, Nea and Monster/Boss/Shadow. Verify actual setter calls, panel discovery, unique Monster list identity and active placement. Scroll and reuse plates vertically. Confirm current sizes on all 16 rows, one deferred retry on real drift, intact descriptions and native fallback on ambiguous ownership or failed staging.

## Remaining Chores

**Syntax check failed. Compilation remains UNVERIFIED.** One NDK r27c `clang++ --target=aarch64-linux-android26 -std=c++17 -DANDROID -fsyntax-only` invocation over the six changed C++ units omitted the CMake definition `ERIS_RUNTIME_VERSION` (`runtime/CMakeLists.txt:70,199`). Four units reported that missing identifier at `data/pack_manifest.h:27`. No other diagnostic appeared. No retry or source workaround.

**UNVERIFIED** — Extend only the existing tests listed in the plan. Run configured builds, compiler pytest, host CTest, real pack validation and comparison, Android QA and CI. Lint, formatting review, source documentation and source delivery remain with Testing and Chores.
