# Eris PC-Parity Implementation Handoff (Composite Fonts, Global NGUI Auto-Resize, Skill Details)

- **Date:** 2027-01-01 (WIB)
- **Target Repo & Branch:** `ImaterialC/Eris` (`fix/v330-skill-plates-paragraphs` on top of `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`, uncommitted local working tree)
- **Approved Plan:** `Eris/Plans/2027-01-01_PC-Parity-Font-Resize-And-Skill-Details-Plan.md` (`63c48b7d`)
- **Quick Syntax Check:** Python AST (`py_compile`) + JSON parse passed on all 10 modified/added Python files and `compiler/data/font_donors.json`. C++ compiler/CMake not installed on local PATH; runtime C++ compile/CTest and Python pytest are pending handoff.

---

## Changes

### Layer 1 — Compiler Composite Font Pipeline, Resizer Normalization & ConstText Isolation
- `compiler/data/font_donors.json` *(new)* — Pinned immutable URLs and verified SHA-256 digests for `MPLUSRounded1c-Bold.ttf`, `MPLUSRounded1c-ExtraBold.ttf`, and `NotoSansSymbols2-Regular.ttf` (`OFL-1.1`).
- `compiler/pyproject.toml` — Added `fonttools>=4.50.0` dependency and packaged `font_donors.json` in `package-data`.
- `compiler/eris_compiler/builders/composite_font.py` *(new)* — Deterministic composite TrueType merger (`Nunito` > JP donor > `Noto Sans Symbols 2`, with `►` `U+25BA` sourced from Symbols 2 and optically calibrated to 0.85× cap-height centered on cap-height midpoint), CFF→TTF `cu2qu` conversion for local `--jp-donor` (`FOT-HummingStd-D.otf`), strict Nunito vertical-metric & fixed-timestamp locking, compact ExtraBold charset builder, Unity 6000 target-13 LZ4 AssetBundle round-trip packaging, and pure-struct `extract_bmp_cmap_ranges`.
- `compiler/eris_compiler/builders/assets.py`, `config.py`, `cli.py`, `packager.py`, `validator.py`, `.github/workflows/pack-ci.yml`:
  - Added `--donor-fonts-dir`, `--fetch-font-donors`, and `--jp-donor` (hard-blocked with `--stamp-archives`, marks `capabilities.proprietary_local_font = true`).
  - Stages `fonts/composite-v1/{font_base.unity3d,font_nunitoextrabold.unity3d,coverage.json}` with digests in `android_fonts.sha256` (no duplicate `glyph-v1/` bytes; falls back cleanly to `glyph-v1/` offline with `composite_fonts: "skipped:no-donors"`).
  - Validates `fonts/composite-v1/coverage.json` schema, bundle SHA-256, `android_fonts.sha256` membership, sorted BMP ranges, and exact embedded TTF `cmap` parity (`verify_font_objects=True`).
  - Cached OFL donors in `pack-ci.yml`, added `--fetch-font-donors`, and enforced `composite_fonts == true`, `license == "OFL-1.1"`, and `proprietary_local_font != true` on publish.
- `compiler/eris_compiler/xunity_parser.py`, `compiler/eris_compiler/builders/ui_and_const.py`:
  - Added `is_skill_effect_regex()` and `ParsedCorpus.build_const_regex_matcher()` used by `build_const_text` / `build_ui_paths` so static unit skill regexes (e.g., Miyako `^一定時間無敵状態になる$`) never leak into `const_text.json` or `ui_paths.json["*"]`, while remaining in `ui_regex.json`.
  - Auto-prefixed `**/` on prefab-relative resizer rules (`Parts*`, `Root/`), excluded `/ALERT/Label` (logged in `dropped_resizer_rules`), and removed the ad-hoc 2-tab `WidgetOff` synthesis hack.

### Layer 2 — Runtime Data-Driven Font Coverage
- `runtime/src/unity/font_manager.{h,cpp}` — Added `CoverageTable` + `ParseCoverageJson()` (`yyjson`), prioritized `fonts/composite-v1/` over `glyph-v1/` and `fonts/` (deduped by stem, digest-verified against both `android_fonts.sha256` and `coverage.json`), widened thread-local probe cache to ASCII + BMP hash set, updated `CoversRenderedText`/`CoversLabel` (ignoring `U+200B`) and `CurrentFontSupportsJapanese()`.

### Layer 3 — General NGUI Auto-Resize & Transition-Aware `.resizer.txt`
- `runtime/src/data/text_settings.{h,cpp}` — Added `StripTransitionNodes()` (`WidgetOff`, `ViewSlideIn[_*]`, `ViewSlideOut[_*]`, `ViewFadeIn[_*]`, `ViewFadeOut[_*]`), 7-tier canonical→raw specificity lookup (`global` → canonical/raw `**` → canonical/raw `*` → canonical/raw exact), generalized `FitTranslatedLabel()` for all `ClampContent` (`overflow==1`) labels (`width >= 16 && height >= 10`) excluding Monster/Skill/Story/explicit overflow, and C++17 `TextSetting::operator==`.
- `runtime/src/hooks/ui_hook.cpp` — Snapshotted/restored `mUseFloatSpacing` and skipped redundant layout restore on same-canonical transition reparents when the resolved `TextSetting` is identical.

### Layer 4 & Phase 0 Probe — Skill Details (`ConstText` Isolation, Live Geometry, Drift Probe & Guard)
- `runtime/src/hooks/ui_hook.{h,cpp}`, `runtime/src/hooks/skill_detail_hook.cpp` — Added thread-local RAII `ScopedConstTextSuppression` checked in `Hook_ConstText_Name` and `Hook_ConstText_Format`, activated around `PartsDialogUnitSkillDetail.display()`.
- `runtime/src/hooks/detail_metrics.h`, `runtime/src/modules/mod_skill_detail.{h,cpp}`, `runtime/src/hooks/skill_detail_hook.cpp`, `runtime/src/hooks/monster_probe.cpp`:
  - Added pure host-testable `skill::UsableWidth()` / `skill::FitWidth()`, `kDefaultFontSize = 17` (overridable by `.resizer.txt`), `ComputePanelRelativeX()` transform walk to `UIPanel`, `-8 px` wrap margin, and closed-loop `mFinalFontSize` `size-drift` one-shot rescaled rebuild guard.
  - Added debug-only Phase 0 `[SkillProbe]` telemetry (`face`, `written`, `final`, `printed`, `style`, `crisp`, `bitmap`, `uifontDefault`, `uifontPx`, `scaleX`, `w`, `pivot`, `x`, `measured`, `ngui`) on the first 4 styled rows per open for both `Skill` and `Monster` (control).

### Lean Tests Added (Unrun — Handed Off)
- `compiler/tests/test_unityfs_and_assets.py` — `--jp-donor` + `--stamp-archives` block; pinned OFL composite build/round-trip/ExtraBold subset/coverage check (env-gated).
- `compiler/tests/test_xunity_ui_and_credits.py` — Static skill `r:` excluded from `const_text.json`/`ui_paths["*"]` while kept in `ui_regex.json`; `\=` font-suffix parse; `**/Parts*` & `**/Root/...` prefixing; `/ALERT/Label` exclusion.
- `runtime/tests/test_monster_detail.cpp` — `ParseCoverageJson` + composite `CoversRenderedText`; generalized `FitTranslatedLabel` assertions.
- `runtime/tests/test_translation_store.cpp` — `StripTransitionNodes` + `WidgetOff`/`ViewSlideIn_*`/`ViewFadeOut_*` canonical matching & raw exact precedence.
- `runtime/tests/test_skill_detail.cpp` — `skill::UsableWidth` across Center/Left pivots, clip softness, non-unit scale, and rejection bounds.

---

## Test Focus

1. **Compiler & Pack Parity:**
   - Offline `pytest compiler/tests -v` (verifies `glyph-v1` fallback, ConstText skill-regex exclusion, relative resizer rules, and `--jp-donor` + `--stamp-archives` rejection).
   - Online OFL build (`--fetch-font-donors` + `validate-pack --verify-font-objects`) and owner local `--jp-donor "C:\Users\Cornelia\Downloads\FOT-HummingStd-D.otf"` build (verify CFF→TTF `cu2qu`, Nunito vertical metrics locked, calibrated `►`, ExtraBold compact size < Bold, and `proprietary_local_font: true`).
2. **Runtime Host C++ & Android Build:**
   - `cmake -S runtime -B build-test -DERIS_BUILD_TESTS=ON && cmake --build build-test && ctest --test-dir build-test --output-on-failure` + Android ARM64 NDK build (verify clean C++17 compilation with `-Wall -Wextra`).
3. **Live MuMu #0 v330 QA & Phase 0 `[SkillProbe]` Verification:**
   - Capture `[SkillProbe]` debug logs for Nea `Slimy Darling♡`, Sheffy `Snowstep++`, and one Monster Details popup (control) to confirm H1–H4 root cause of the PR #37 `1.20×` drift and verify whether `size-drift` triggered or `4B` needs a follow-up H2/H3/H4 tweak.
   - Verify Nea `Slimy Darling♡` logs `effect-hit` (no `effect-miss count=381`), zero right-edge clipping on Nea & Muimi `◆ Desc.`, Miyako S1 still translates via `ui_regex.json`, Event Boss `Weak`/`Detail` unclipped, Shop/Unit tabs hold sizes across `WidgetOff`/`ViewSlideIn_*`/`ViewFadeOut_*`, `PartsCommonTab` (`ResizeFreely`) intact, and single composite Nunito font renders seamlessly across UI, Skill, Monster, Story, and ExtraBold footer with 0 crashes on Vulkan/GLES.

---

## Remaining Chores

- Install `fonttools>=4.50.0` in compiler env and run `pytest compiler/tests -v`.
- Build and run host C++ CTest suite + Android ARM64 NDK runtime CI (`runtime-ci.yml`) + Pack CI (`pack-ci.yml`).
- Run live real-corpus `eris-compile build --fetch-font-donors` + `validate-pack --verify-font-objects` and local `--jp-donor` test build against `PriconneRe-TL`.
- Capture Phase 0 `[SkillProbe]` + full visual QA on MuMu #0 v330, and commit/PR changes on `ImaterialC/Eris` (note: pre-existing unrelated local diff in `docs/README.md` was left untouched).

---

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: compiler/data/font_donors.json, compiler/pyproject.toml, compiler/eris_compiler/builders/{composite_font,assets,ui_and_const}.py, compiler/eris_compiler/{config,cli,xunity_parser,packager,validator}.py, .github/workflows/pack-ci.yml, runtime/src/unity/font_manager.{h,cpp}, runtime/src/data/text_settings.{h,cpp}, runtime/src/hooks/{ui_hook.h,ui_hook.cpp,detail_metrics.h,skill_detail_hook.cpp,monster_probe.cpp}, runtime/src/modules/mod_skill_detail.{h,cpp}, compiler/tests/{test_unityfs_and_assets,test_xunity_ui_and_credits}.py, runtime/tests/{test_monster_detail,test_translation_store,test_skill_detail}.cpp
- Test Focus: OFL & local FOT-HummingStd-D composite font builds + validate-pack --verify-font-objects; C++17 host CTest + ARM64 NDK build; MuMu #0 v330 Phase 0 [SkillProbe] (Nea/Sheffy/Monster control), Nea effect-hit & Desc clipping, Miyako S1, global ClampContent auto-resize & WidgetOff/ViewSlideIn_* transitions, Vulkan/GLES 0-crash check
- Remaining Chores: pip install fonttools & pytest compiler/tests; host CTest + runtime-ci/pack-ci; live corpus OFL & --jp-donor builds; MuMu #0 device QA & H1-H4 probe review; git commit/PR on ImaterialC/Eris
```
