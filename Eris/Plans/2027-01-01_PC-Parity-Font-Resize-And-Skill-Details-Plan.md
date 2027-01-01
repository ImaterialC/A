# PC-Parity Plan (Rev 2): Composite Fonts, Global NGUI Auto-Resize, Skill Details

- **Date:** 2027-01-01 (WIB) · **Rev 2** (supersedes `ea2eea2`)
- **Baseline:** `ImaterialC/Eris` PR #37 `fix/v330-skill-plates-paragraphs` @ `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`
- **Inputs:** Brief `3ac06700` · Live QA `ad64ee17` · `PriconneRe-TL` `Text/*.resizer.txt`, `_01.font.txt`, `Font/*.unity3d` · `XUAT-for-Priconne` `TextTranslationInfo.cs`, `UIResizeCache.cs`

## Rev 2 Changelog

| Item | Rev 1 | Rev 2 |
|---|---|---|
| Owner decisions | Open | Locked. Dual-Track (OFL default + local `--jp-donor`, public-release block). Full CJK in Bold, compact subset in ExtraBold. Skill Details `fontSize = 17`. `**/` on 10 prefab-relative resizers, `/ALERT/Label` excluded. `►` optical calibration |
| Donor order | Nunito > Noto Symbols 1+2 > JP | **Nunito > JP donor > Noto Sans Symbols 2 only**. `►` is always taken from Symbols 2 and calibrated (reason in §1.2) |
| `CharacterInfo.advance` | Resolve `advance` instead of `width` | **Dropped.** In Unity, `advance` is a getter that rounds the `width` backing field. `width` is already the correct source |
| Cause of 1.20× drift | Assumed. Fix bundled with `fontSize` change | **Gated on a one-session device probe (Phase 0)**, with a decision table. The 4B fix is chosen by the evidence |
| CI donors | Vague | Pinned `font_donors.json` (URL + SHA-256), explicit fetch flag, defined offline fallback |
| Patcher | "May need update" | **No Patcher change needed** (verified, §1.4) |
| Tests | Broad synthetic suite | Lean list tied to real failure modes. Stop-after-coding handoff |

---

## Phase 0 — Root-cause probe for the 1.20× drift (gate for 4B only)

### What the static evidence already rules out

Pixel measurements from the QA screenshots, same popup, same `plan.base` style on every row (`mFontSize` written to the same value, same `mWidth`):

| Row face | Measured by `Plan::Wrap` at | Rendered size (fit against TTF advances) |
|---|---|---|
| Custom `Nunito-Bold` (`◆ Desc.`, `Cast time:`) | 20 | **≈24**. "small amount." 152.8 vs 156@24. "Cast time: 0.465s." 197.6 vs 199@24. "damage to 1 enemy directly ahead." 388.8 vs 390@24 |
| Stock `FOT-HummingStd-E` (`►` rows, `stockFont=true`) | 20 | ≈20–21. Consistent with the heavier E weight at 20 |

- **Drift depends on the face.** The stock rows sit on identical plates and do not drift.
- That rules out the transform/`localScale` chain, UIRoot pixel adjustment and panel scale, because those would scale both faces equally.
- It also makes `fontSize = 17` unsafe on its own: 17 × 1.2 ≈ 20.4 would still overflow a width measured at 17.
- **Monster Details is the control.** It uses the same `Metrics` and `ApplyFontToLabel` path at rule size 20 and rendered cleanly. This suggests the cause is specific to the skill `DetailLabel` prefab, or to how `CustomUILabel` on that plate derives its printed size once `mFont` (the bitmap `UIFont`) is cleared and `mTrueTypeFont` is set.
- The 9-unit left offset between Nunito and stock rows (x=464 vs 453) also needs a per-row look at `localPosition.x`, `mWidth` and `mPivot`. The OS-fallback `►` glyph's left bearing is one candidate.

### Remaining hypotheses and what each fix would be

| # | Hypothesis | Probe signature | 4B fix |
|---|---|---|---|
| H1 | NGUI/`CustomUILabel` derives the printed size from something other than `mFontSize` on the TTF path (e.g. prefab `UIFont.defaultSize`/`mDynamicFontSize`, or a CustomUILabel size field) | `mFinalFontSize`/`mPrintedSize` ≠ written `mFontSize` on Nunito rows only | Measure at the size NGUI actually prints, or write the field NGUI reads. Verify with the probe |
| H2 | Synthetic bold on an already-bold TTF (`mFontStyle = Bold`) | `mFontStyle = 1`, final size matches, printed width ≈ 1.2× our sum | Force `mFontStyle = 0` on rows that bind a composite Bold face. Keep the stock style on stock rows |
| H3 | `keepCrispWhenShrunk`/density path only on TTF | `keepCrisp ≠ 0`, `mDensity/mScale ≠ 1` on Nunito rows | Measure at `size × density` and divide, the same way NGUI does |
| H4 | Metrics of the rebuilt bundle's Unity `Font` (`m_FontSize 16`, `m_PixelScale 0.1`, `m_Ascent`) change how Unity interprets the requested size | Final size = 20, printed ≈ 1.2× `GetCharacterInfo(20)` sum, and Monster Details at 20 shows the same ratio | Fix at the composite builder level (Unity `Font` fields). Validate with the probe on Monster Details and Skill |

### Probe implementation (tiny, no behaviour change, lands first in the branch)

- `skill_detail_hook.cpp` + `monster_probe.cpp`, debug level only, one line per styled row for the first 4 rows per open:
  `[SkillProbe] face=<name> written=<mFontSize> final=<mFinalFontSize> printed=<mPrintedSize|-1> style=<mFontStyle> crisp=<keepCrispWhenShrunk|-1> bitmap=<ptr|0> uifontDefault=<mDynamicFontSize|-1> uifontPx=<mPixelSize|-1> scaleX=<localScale.x> w=<mWidth> pivot=<mPivot> x=<localPosition.x> measured=<sum of our advances> ngui=<get_printedSize().x|-1>`
- Read these **after** the native `ProcessText` so the values are what NGUI used.
- Fields are optional `TypedField`s; a missing field logs `-1` and the probe never fails closed.
- Each getter is resolved with an exact-signature check and guarded against reentry.
- **Owner session:** Nea `Slimy Darling♡`, Sheffy `Snowstep++`, plus one Monster Details popup as the control. Copy the log into `A/Eris/Reports/`, then pick the H# row.
- Layers 1–3 and fix 4A do not depend on Phase 0 and proceed in parallel.

---

## Layer 1 — Composite font pipeline (compiler)

### 1.1 Builds

| Bundle | Base | JP donor (priority 2) | Symbol donor (priority 3) | CJK scope |
|---|---|---|---|---|
| `font_base.unity3d` (Bold) | Nunito-Bold (from the audited PriconneRe-TL bundle) | OFL: `M PLUS Rounded 1c` Bold · local: `--jp-donor` (e.g. `FOT-HummingStd-D.otf`) | `Noto Sans Symbols 2` (Regular) | **Full** donor BMP coverage |
| `font_nunitoextrabold.unity3d` (ExtraBold) | Nunito-ExtraBold | `M PLUS Rounded 1c` ExtraBold · local: same `--jp-donor` | `Noto Sans Symbols 2` | **Compact**: kana `3040–30FF`, CJK punctuation `3000–303F`, fullwidth `FF00–FFEF`, all required symbols, plus every kanji present in the EN corpus RHS (data-derived, so no hand-maintained list) |

- **Base glyphs:** Nunito wins every codepoint it has. Vertical metrics are locked to Nunito (`upem 1000`, `hhea 1011/-353/0`, `OS/2 typo/win`). So are the Unity `Font` fields `m_Ascent`, `m_Descent`, `m_LineSpacing`, `m_FontSize` and `m_PixelScale`, unless Phase 0 points to H4.
- **`--jp-donor` handling:** CFF is converted to quadratic `glyf` in memory via `fontTools.cu2qu` (`max_err=1.0`). `upem` is rescaled if it isn't 1000. Vertical and `VORG` tables are dropped.
- **`►` calibration:** `U+25BA` is always taken from Symbols 2 and scaled to ≈0.85× Nunito cap-height. It is centred on the cap-height midpoint, with advance = glyph width + Nunito space-side bearings. It is applied to both weights.
- **ExtraBold safety:** a footer/home label whose JP text falls outside the compact subset fails `CoversLabel` and keeps the stock font for that label only. The subset can't cause tofu.

### 1.2 Why Symbols 2 only, and why after the JP donor (pushback)

- Both JP donors already carry `♡ ♥ ★ ☆ ♪ ◆ ◇ ■ □ ※ ─ ～ ①–⑳ 「」『』【】` in a weighted, rounded design that harmonises with Nunito. With `--jp-donor`, they match the game's own Humming look.
- Noto Sans Symbols (1) is a variable font and would add nothing the JP donor lacks for this corpus. Symbols 2 is a single static TTF.
- Its remaining role is to fill the gaps the JP donors share: `►`, `▸`, `▶`, `♫`, `✿`. Filled geometric shapes have no stroke weight, so a Regular donor is fine.
- The build still asserts the required set after merging.

### 1.3 Donor sourcing, pinning and offline behaviour

- **[NEW] `compiler/data/font_donors.json`:** per donor `{id, url, sha256, license: "OFL-1.1", file}`. URLs point to immutable commits: `google/fonts` `ofl/mplusrounded1c/*.ttf` at a fixed commit SHA, and the `notofonts/symbols` release asset for `NotoSansSymbols2-Regular.ttf`.
- **Donor resolution order:** `--donor-fonts-dir` → `<cache-dir>/font_donors/<sha256>` → download (only with `--fetch-font-donors`). A SHA-256 mismatch is a hard error.
- **Offline / no donors:**
  - `composite-v1` is skipped. A warning is added to `build-report.json` (`composite_fonts: "skipped:no-donors"`).
  - The existing pinned `glyph-v1` Nunito conversion is staged as today, so current behaviour is unchanged and compiler unit tests stay offline.
  - `capabilities.composite_fonts = false`.
- **`--jp-donor` with `--stamp-archives`:** argparse error. A `--jp-donor` build sets `capabilities.proprietary_local_font = true` and is never marked releasable.
- **`pack-ci.yml`:**
  - Add `--fetch-font-donors` and cache `/tmp/eris-cache/font_donors` with the key `hashFiles('compiler/data/font_donors.json')`.
  - The publish job fails if `proprietary_local_font` is present, or if `composite_fonts != true` on scheduled/dispatch publishes.
  - `font_donors.json` already lives under `compiler/`, so it automatically feeds `compiler_sha` smart-skip.

### 1.4 Pack contract and Patcher (verified: no change needed)

- `PackInstaller.extractAndPruneTier` extracts **any** file listed in `pack-checksums.core.json` with a per-file SHA-256 check. It rejects only unlisted files. `packager._collect_checksums` lists every staged file, so `fonts/composite-v1/coverage.json` and the bundles are covered automatically.
- `ChecksumPruner` deletes files dropped from the new checksums. When a pack ships `composite-v1` instead of `glyph-v1`, the old `fonts/glyph-v1/*` is pruned on update.
- The manifest JSON has `ignoreUnknownKeys = true`, and schema `capabilities` has `additionalProperties: true`, so new capability keys are safe.
- **Compatibility decision:** when `composite-v1` is produced, **ship only `composite-v1`** (no duplicate `glyph-v1` bytes).
  - Older `liberis.so` builds don't scan `composite-v1` and fall back to the stock font. English is readable and nothing crashes.
  - `min_runtime_version` is unchanged.
- **Files:** `pyproject.toml` (`fonttools>=4.50`, plus add `"font_donors.json"` to `[tool.setuptools.package-data]` `data`), **[NEW]** `data/font_donors.json`, **[NEW]** `builders/composite_font.py`, `builders/assets.py`, `config.py`, `cli.py`, `packager.py` (capabilities), `validator.py`. The validator checks that each `coverage.json` entry's `sha256` matches its staged bundle and `android_fonts.sha256`, and that its ranges equal the embedded TTF cmap (and passes cleanly when `composite_fonts == false` in offline `glyph-v1` fallback).

`coverage.json` (per bundle): `{schema_version:1, fonts:{<file>:{sha256, ttf_sha256, donors:[ids], license, ranges:[[lo,hi],...]}}}`

---

## Layer 2 — Runtime font manager (data-driven coverage)

- **`font_manager.cpp`:**
  - Scan `fonts/composite-v1/` first. A stem already loaded from there skips `glyph-v1/` and `fonts/`.
  - The `android_fonts.sha256` gate is unchanged.
  - Parse `coverage.json` with yyjson. An entry is accepted only when its `sha256` equals the loaded bundle's digest.
  - Store a sorted range vector per `void* font`.
- **`CoversLabel`:**
  - Composite faces use their coverage table plus the cached `Glyph(font,c)==1` check. The ASCII cache is widened to a small hash set of verified BMP codepoints, reset on reload generation.
  - Legacy `glyph-v1` faces keep `NunitoCharacter`.
  - Tags are stripped, `\n\r\t` and `U+200B` are ignored, and surrogates and `U+FFFD` still reject.
- **`CurrentFontSupportsJapanese()`:** requires both the coverage table and the glyph check.
- **Consumers need no logic change:**
  - `ui_hook` (UI and Story) already binds the custom font whenever `CoversLabel` passes.
  - `monster_probe` and `skill_detail_hook` already prefer `custom` when `►` is covered, and keep stock fallback for non-BMP or uncovered text.

---

## Layer 3 — General NGUI auto-resize and transition-aware resizers

### 3.1 `text_settings.{h,cpp}`

- **`StripTransitionNodes(path)`** removes only these exact segments: `WidgetOff`, `ViewSlideIn[_*]`, `ViewSlideOut[_*]`, `ViewFadeIn[_*]`, `ViewFadeOut[_*]`. A canonical pattern is precomputed per entry at load.
- **Lookup precedence:** `global` → canonical `**` → raw `**` → canonical `*` → raw `*` → canonical exact → raw exact. A raw match wins over a canonical one, so authored state-specific overrides survive.
- **`FitTranslatedLabel`** replaces the whitelist:

```cpp
bool FitTranslatedLabel(TextSetting& s, std::string_view path, int w, int h, int overflow, int maxLines) {
    if (s.hasOverflow || overflow != 1 /*ClampContent only*/ || w < 16 || h < 10) return false;
    if (path == "story_dialogue" || path == "story_name" ||
        path.find("PartsMonsterDetailTextPlate/") != path.npos ||
        path.find("PartsUnitSkillDetailTextPlate/") != path.npos) return false;
    const bool single = maxLines == 1 || (h <= 36 && w <= 160);
    s.hasOverflow = true; s.overflow = 0;                        // ShrinkContent
    if (!s.hasMaxLines && single) { s.hasMaxLines = true; s.maxLines = 1; }
    if (!s.hasSpacingX && (single || w <= 200)) { s.hasSpacingX = true; s.spacingX = -1; }
    if (!s.hasEllipsis) { s.hasEllipsis = true; s.ellipsis = false; }
    return true;
}
```

`ResizeFreely` (2), `ResizeHeight` (3), labels that already shrink, explicit overflow rules, Monster, Skill and Story are all untouched.

### 3.2 `ui_hook.cpp`

- Snapshot and restore `mUseFloatSpacing` along with the existing spacing fields.
- On a `hierarchyPath` change, when the canonical path is unchanged and the resolved setting is identical, keep the applied layout instead of restoring it. This avoids flicker during `WidgetOff ↔ ViewSlideIn_*`.

### 3.3 Compiler resizer parsing (`xunity_parser.py`, `ui_and_const.py`)

- Unescape `\=` before `_RE_FONT_SUFFIX`. This recovers `_01.resizer.txt:212,216` (`Label(font\=hummingstd-e)`).
- Prefix `**/` on the 10 prefab-relative rules: the LHS doesn't start with `_Game`, and the first segment starts with `Parts` or is `Root`. `/ALERT/Label` stays excluded (it is dropped with a report entry).
- Remove the 2-tab `WidgetOff` synthesis in `build_text_settings`, because canonical matching now covers it.

---

## Layer 4 — Skill Details (PR #37 defects)

### 4A — ConstText poisoning (`effect-miss count=381`). Independent of Phase 0

- **Runtime:**
  - `ui::ScopedConstTextSuppression` (a thread-local depth counter).
  - `Hook_ConstText_Name` and `Hook_ConstText_Format` return the original text and leave `t_lastConstText` as untranslated state while the depth is above 0.
  - `skill::Display` wraps `display(self, method)` in the suppression, so `_detailTextList` is always native JP, as on PC.
  - Headers still translate through `ui_paths["*"]` when the title plates render, which happens outside `display`.
- **Compiler:**
  - `build_const_text` uses a matcher without skill-effect `r:` rules: a source under `0_MasterDB/Units/`, `Character/` or `0_MasterDB/Skills_Shared.txt`, or a replacement containing `Cast time:` or `►`.
  - `ui_regex.json` keeps everything, so Miyako's single-line `^一定時間無敵状態になる$` still resolves through `ui::TranslateSkill`.
  - Covers the 51 static skill regexes found in the corpus.

### 4B — `◆ Desc.` right-edge clipping. Final form chosen by the Phase 0 row

Applies whichever H# the probe selects:

1. **Usable width from live geometry, not `viewport − 28`:**
   - Walk from `DetailLabel` to its `UIPanel` (at most 8 hops, fail closed otherwise), accumulating `localPosition.x` and `localScale.x`.
   - Use `mClipRange.x/z`, `mClipSoftness.x` (optional) and the `mPivot` class (left/center/right).
   - `usable = clamp(span / scaleX, 200, 540)`, reserving `max(24, softX + 12)` on the right for the scrollbar. Wrap with `usable − 8`.
   - This is a pure function in `mod_skill_detail` and is host-testable.
2. **Size:**
   - Default `17` unless the path has a `.resizer.txt` font size.
   - Measure at the size NGUI actually prints (H1/H3), or force `mFontStyle = 0` on composite Bold rows (H2), or fix it at the builder level (H4).
3. **Closed-loop guard (cheap, permanent):**
   - After the first bind, if a styled row's `mFinalFontSize` differs from the measured size, log `[Skill] size-drift` once and rebuild once with advances scaled by `final/measured`.
   - This stops the next unknown drift from clipping silently.

---

## Verification

### Lean tests (only real failure modes; written during implementation)

| File | Case |
|---|---|
| `compiler/tests/test_unityfs_and_assets.py` (extend) | Composite build from local pinned donors (skipped when donors are absent): Nunito metrics locked, required set present (`► ♡ ★ ☆ ♪ ◆ ※ ─ ～ あ 漢`), ExtraBold subset smaller than Bold, UnityFS target-13 round trip, `coverage.json` equals the cmap. Plus `--jp-donor` with `--stamp-archives` is rejected |
| `compiler/tests/test_xunity_ui_and_credits.py` (extend) | A static skill `r:` stays out of `const_text.json` and `ui_paths["*"]` but stays in `ui_regex.json`. `\=` font-suffix parse. `**/Parts*` prefix applied, `/ALERT/Label` excluded |
| `runtime/tests/test_monster_detail.cpp` (replace whitelist asserts) | `FitTranslatedLabel`: generic ClampContent shrinks. Skips `ResizeFreely`, Skill, Monster, Story and explicit rules |
| `runtime/tests/test_translation_store.cpp` (extend) | `WidgetOff` / `ViewSlideIn_*` canonical match. Raw exact beats canonical |
| `runtime/tests/test_skill_detail.cpp` (extend) | Usable-width function across center/left pivot, clip offset and scale |

No new test files and no synthetic CFF merge test. The CFF/`--jp-donor` path is verified by the owner's local build.

**Commands (handoff):**
- `pytest compiler/tests -v`
- `cmake -S runtime -B build-test -DERIS_BUILD_TESTS=ON && cmake --build build-test && ctest --test-dir build-test --output-on-failure`
- `eris-compile build ... --fetch-font-donors` then `validate-pack --verify-font-objects`, and again with `--jp-donor <FOT-HummingStd-D.otf>` (local only)

### Device (MuMu #0, v330)

- **Phase 0 probe session** (gate for 4B).
- **Fonts:** one face across Skill Details, Monster Details, Story (`♪ ♡ ★ ─ ～ 『』`) and the ExtraBold footer. `►` is crisp and properly sized. `enable_custom_font=false` restores stock.
- **Resize:** Event Boss `Weak`/`Detail` no longer clip. Element and Shop tabs hold their sizes across `WidgetOff` and `ViewSlideIn_*`/`ViewFadeOut_*`. `PartsCommonTab` (`ResizeFreely`) is intact.
- **Skill:**
  - Nea: `effect-hit`, all rows English, no clipping on `◆ Desc.`.
  - Muimi: no clipping.
  - Sheffy: identical face and left edge on every row.
  - Miyako S1: still translated.
- **Crashes:** 0 on Vulkan and GLES.

## Execution discipline

- **Order:** Phase 0 probe commit → Layers 1–3 + 4A → 4B (after the probe log is published).
- The implementer writes the lean tests above, runs at most one quick syntax check, publishes one report to `A/Eris/Reports/`, and ends with the `[HANDOFF: READY FOR TESTING & CHORES]` block.
- Test runs, real-corpus builds and device QA are handed off.
