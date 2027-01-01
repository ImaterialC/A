# PC-Parity Architecture Plan: Composite Fonts, Global NGUI Auto-Resize, and Skill Details

- **Date:** 2027-01-01 (WIB)
- **Target Repo & Baseline:** `ImaterialC/Eris` PR #37 (`fix/v330-skill-plates-paragraphs` @ `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`)
- **Upstream Corpus:** `ImaterialC/PriconneRe-TL` (`AutoTranslatorConfig.ini`, `Text/*.resizer.txt`, `Text/_01.font.txt`, `Font/font_base.unity3d`, `Font/font_nunitoextrabold.unity3d`)
- **PC Behavioral Reference:** `XUAT-for-Priconne` (`TextTranslationInfo.cs`, `UIResizeCache.cs`) & `PriconneTLFixup.dll` `1.7.0.0` + `PriconneSkillTLFixup.dll` `1.3.0.0`
- **Brief:** `Eris/Plans/2027-01-01_PC-Parity-Font-Resize-And-Skill-Details-Brief.md` (`3ac06700`)
- **Live QA Evidence:** `Eris/Reports/2027-01-01_PR37-Live-Skill-Detail-QA-2f4cf8b/report.md` (`ad64ee17`)

---

## Goal Description

Eliminate piecemeal screen-by-screen / character-by-character patches on Eris Android by aligning three coupled subsystems with PC `PriconneRe-TL` (`XUAT` + `PriconneTLFixup`) as one cohesive architecture:

1. **Composite Fonts (Bold & ExtraBold) + Data-Driven Coverage:** Build merged TrueType Unity 6000 Android font bundles (`font_base.unity3d` and `font_nunitoextrabold.unity3d`) combining `Nunito`, open-licensed symbols (`►`, `♡`, `★`, `☆`, `♪`, `◆`, `※`, `─`, `✿`, etc.), and Japanese kana/kanji—eliminating the brittle 924-glyph `NunitoCharacter` whitelist and all-or-nothing stock-font fallback across UI, Skill Details, Monster Details, and Story, while enforcing strict licensing boundaries for the owner's local proprietary `FOT-HummingStd-D.otf`.
2. **General NGUI Auto-Resize & Transition-Aware `.resizer.txt` Matching:** Replace the 4-screen whitelist in `FitTranslatedLabel` with safe, general PC-equivalent auto-resizing for translated `ClampContent` labels, and make manual `*.resizer.txt` / `*.font.txt` rules match reliably across transient NGUI animation parents (`WidgetOff`, `ViewSlideIn_*`, `ViewSlideOut_*`, `ViewFadeIn_*`, `ViewFadeOut_*`) as well as relative paths.
3. **Mechanism-Level Fixes for PR #37 Live Skill Details Defects:** Fix (a) right-edge horizontal clipping on `◆ Desc.` (`PartsUnitSkillDetailTextPlate/DetailLabel`) by computing usable width and effective render font size from live widget/panel geometry rather than hardcoded Monster Details constants, and (b) `ConstText` pre-translation poisoning whole-popup `◆ Skill effect` concatenation (`Nea Slimy Darling♡` `effect-miss count=381`) via both runtime suppression during `PartsDialogUnitSkillDetail.display()` and compiler exclusion of unit skill-effect regexes from `const_text.json`.

```mermaid
flowchart LR
    subgraph Compiler["Eris Compiler (Python)"]
        F1["Nunito Bold/ExtraBold (TTF)<br/>+ Noto Symbols 1&2 (OFL)<br/>+ JP Donor: M PLUS Rounded 1c (OFL)<br/>or local --jp-donor FOT-HummingStd-D.otf"]
        F2["composite_font.py<br/>(cu2qu CFF->TTF, metric lock,<br/>UnityFS target=13 LZ4,<br/>coverage.json + sha256)"]
        U1["ui_and_const.py<br/>• Exclude unit skill r: from const_text<br/>• Normalize relative resizers (**/)"]
        F1 --> F2
    end

    subgraph Pack["Core Pack"]
        P1["fonts/composite-v1/*.unity3d<br/>+ coverage.json + android_fonts.sha256"]
        P2["const_text.json (clean)<br/>ui_regex.json (full skills)<br/>text_settings.json"]
    end

    subgraph Runtime["Eris Android Runtime (C++ / IL2CPP)"]
        R1["font_manager<br/>Data-driven cmap coverage<br/>(no 924-glyph hardcode)"]
        R2["text_settings<br/>Canonical transition-stripped lookup<br/>+ general ClampContent auto-shrink"]
        R3["skill_detail_hook + ui_hook<br/>• ScopedConstTextSuppression in display()<br/>• Live geometry/scale/advance width fit"]
    end

    F2 --> P1 --> R1
    U1 --> P2 --> R2
    P2 --> R3
    R1 --> R3
```

---

## Forensic Findings, Critiques & Architectural Opinions

Before proposing changes, direct inspection of `FOT-HummingStd-D.otf`, APK `data.unity3d`, `PriconneRe-TL`'s corpus, and PR #37's live QA screenshots (`ad64ee17`) uncovered **five critical facts** that directly shape this design:

> [!IMPORTANT]
> **Finding 1 — `FOT-HummingStd-D.otf` (and stock APK `FOT-HummingStd-E`) do NOT contain `►` (`U+25BA`)!**
> Direct SFNT `cmap` inspection proved:
> - `FOT-HummingStd-D.otf`: **CFF/OTF (`OTTO`)**, 9,354 glyphs, 8,251 codepoints, `upem=1000`, `hhea=880/-120/1000`. Present: `♡♥★☆♪◆◇※・…─～あア漢①【】「」『』`. **Missing: `►` (`U+25BA`), `▸`, `▶`, `♫`.**
> - Stock APK `data.unity3d` `FOT-HummingStd-E`: identical 9,354-glyph / 8,251-codepoint CFF/OTF set — **also missing `►` (`U+25BA`)!**
> - Across `PriconneRe-TL/src/BepInEx/Translation/en/Text`, `►` (`U+25BA`) is the **#1 most-used non-ASCII character (19,201 occurrences)**, followed by `♪` (15,179), `’` (7,502), `─` (5,657), `…` (4,936), `—` (4,241), `★` (2,847), `☆` (2,368), `♡` (2,306), `～` (952), `『』` (313), `【】` (190), `■` (165), `※` (159), `✿` (52).
> - The tiny `►` arrow disliked on live Android screenshots actually came from **Android OS system fallback** (`NotoSansSymbols` / `DroidSansFallback`) when `FOT-HummingStd-E` missed `U+25BA`!
> - **Implication:** Even when compiling locally with `FOT-HummingStd-D.otf`, an explicit **symbol donor** (and specifically a properly scaled `►` glyph matching Nunito's cap-height/stroke weight, not an undersized system arrow) is **mandatory**.

> [!WARNING]
> **Finding 2 — Outline Format & Metric Hazards when Merging `FOT-HummingStd-D.otf` with `Nunito-*.ttf`**
> - `Nunito-Bold.ttf` / `Nunito-ExtraBold.ttf` are **TrueType (`glyf`, quadratic Bézier)** with `hhea = (ascent 1011, descent -353, lineGap 0)` and `OS/2 win = (1092, 281)`.
> - `FOT-HummingStd-D.otf` is **OpenType CFF (`CFF `, cubic PostScript)** with `hhea = (880, -120, 1000)` (`lineGap = 1000`!) and `OS/2 win = (1141, 334)`, weight class `600` (SemiBold, lighter than Nunito Bold `700` / ExtraBold `800`).
> - `fontTools.merge` **cannot** merge `glyf` and `CFF` directly. Merging `FOT-HummingStd-D.otf` requires converting its cubic CFF outlines to quadratic `glyf` curves via `fontTools.cu2qu` (`cff_to_ttf`, error tolerance `1.0` unit), stripping `CFF `/`VORG`/vertical tables, harmonizing `maxp`/`post`/`cmap` format 4+12, and **strictly locking `head`/`hhea`/`OS/2` vertical metrics to Nunito** so Unity's `m_Ascent` (`16.176`), `m_Descent` (`-5.648`), and `m_LineSpacing` (`21.824`) do not explode to Humming's `32.0`.
> - By contrast, **SIL OFL `M PLUS Rounded 1c` (Bold 700 / ExtraBold 800)** is natively **TrueType (`glyf`)**, shares Nunito's rounded terminal aesthetic, matches weight 700/800 cleanly, and merges with zero spline conversion.

> [!CAUTION]
> **Finding 3 — Proprietary Licensing Boundary (`FOT-HummingStd-D.otf`)**
> - `FOT-HummingStd-D.otf` is a commercial Fontworks Inc. font. Embedding it (even subsetted or curve-converted) into public `ImaterialC/Eris`, `ImaterialC/PriconneRe-TL`, or public `ImaterialC/Eris-Release` packs is a copyright/licensing violation.
> - **Recommended Architecture (Dual-Track Composite Builder):**
>   1. **Track A — Public / CI Default (100% SIL OFL):** `Nunito-{Bold,ExtraBold}` + `Noto Sans Symbols` / `Noto Sans Symbols 2` (with optional scale tuning on `►` `U+25BA` so it is crisp and balanced next to Nunito capitals) + `M PLUS Rounded 1c {Bold,ExtraBold}`. Fully reproducible in `pack-ci.yml` and legally distributable in `pack-en-latest`.
>   2. **Track B — Owner Local Private Build (`--jp-donor <path>`):** Accepts local `FOT-HummingStd-D.otf` (gitignored, never committed), auto-converts CFF -> TTF via `cu2qu`, layers `Nunito` > `Symbols` > `FOT-HummingStd-D`, and **hard-blocks** `--stamp-archives` / public release metadata (`capabilities.proprietary_local_font = true`, rejected by `pack-ci.yml` publish check).
> - **Critique on Runtime Fallback Alternative:** Leaving `Nunito` small and hooking Unity's fallback chain to the game's installed `FOT-HummingStd-E` at runtime has two fatal blockers: (1) `UnityEngine.Font` has no public managed setter for `m_FallbackFonts` in Unity 6000 IL2CPP (and `FOT-HummingStd-E` lacks `►`), and (2) `m_LineSpacing` differs wildly (`21.824` vs `32.0`). A single composite TTF per weight is genuinely the cleanest, lowest-risk PC-parity solution.

> [!IMPORTANT]
> **Finding 4 — Root Cause of PR #37 Skill Details Horizontal Clipping (`nea-slimy-top.png` & `muimi-ub-effect.png`)**
> Pixel-level measurement of the `1600×900` (`720p` NGUI, `1 NGUI unit = 1.25 screen px`, verified by `30.0 px == 24 NGUI` row pitch and `478 px == 380 NGUI` clip height) QA screenshots proved:
> 1. **Clipping is NOT `UIPanel` shader clipping — it is `UILabel` `ClampContent` (`mOverflow=1, mMaxLineCount=1`) dropping whole characters!** Every clipped row ends on an intact glyph (`g`, `b`, `t`, `s`, `r`, `e`, `c`, `D`, `o`, `k`, `l`, `a`) with 21 px of blank white space before the scrollbar at `x = 1127`.
> 2. **Wrap vs Render Font-Size / Geometry Mismatch:** Simulating `mod_monster_detail::Wrap` on `font_base.unity3d` at **`pt = 20, w = 534`** reproduces **every single line break** on BOTH Nea (14 rows) and Muimi (10 rows) word-for-word. Yet on screen:
>    - Every `Nunito-Bold` row (`◆ Desc.` + Sheffy's `Cast time: 0.465s.`) rendered at **`pt = 24` (1.20× wider!)** (`"small amount." = 152.8 NGUI` vs `129` at 20pt / `156` at 24pt; `"Cast time: 0.465s." = 197.6 NGUI` vs `165` at 20pt / `199` at 24pt) and truncated cleanly at **`512–518 NGUI` (`x = 464..1111`)**!
>    - Every `FOT-HummingStd-E` row (`◆ Skill effect` `►` lines) rendered at **`pt = 20`** (`"Deal 430061 P.DMG to enemies in range" = 453.6 NGUI` vs `447` at 20pt) and started **9 NGUI units further left (`x = 453` vs `464`)**!
>    - Meanwhile untouched stock JP rows (`NeaEff`) start at `x = 489` (`-249 NGUI` -> stock `mWidth ≈ 500` centered at `x = 0`).
> 3. **Why `skill_detail_hook.cpp` missed this:** `Plan::Prepare` blindly copied `viewport - 28 = 538` from `mod_monster_detail`, never checked `DetailLabel`'s `mPivot`, `localPosition.x`, `localScale.x`, `mClipRange.x`, `mClipSoftness.x`, `mFinalFontSize`, or `CharacterInfo.advance` (reading deprecated `CharacterInfo.width`), and never reconciled why `Nunito-Bold` (`mTrueTypeFont`, `mBitmapFont=null`) rendered 1.20× wider than `Plan::Prepare`'s `size`!

> [!WARNING]
> **Finding 5 — Critique of Blind PC XUAT `ResizeUI` Port**
> PC XUAT (`TextTranslationInfo.cs:425-481`) unconditionally forces `UseFloatSpacing=false`, `SpacingX=-1`, `MultiLine=true` (`maxLineCount=0`), `OverflowMethod=0 (ShrinkContent)` on every NGUI `UILabel`. Porting that verbatim onto Android would cause **two regressions**:
> 1. **`ResizeFreely` (`overflow=2`) destruction:** Live Android logs (`Consolidated-Live-QA-3df2bab`) show Shop sub-tabs (`PartsCommonTab/left_0/Active/Text`) entering `set_text` with `overflow=2, width=8` before NGUI expands them to `width=160`. Forcing `ShrinkContent` on `overflow=2` collapses them into an 8 px smudge.
> 2. **Mid-word wrapping on tight single-line tabs/buttons:** Forcing `maxLineCount=0` (`MultiLine=true`) on `28×28` Element tabs (`Water`) or narrow buttons causes ugly 2-line mid-word wraps (`"Wa\nter"`) instead of clean single-line shrink.
> - **Design Decision:** Target **`original.overflow == 1 (ClampContent)`** with `width >= 16 && height >= 10` (preserving `ResizeFreely`, `ResizeHeight`, and already-`ShrinkContent` labels), preserve `maxLineCount = 1` on single-line/short widgets (`original.maxLineCount == 1 || height <= 36`), and write both `mSpacingX` and `mFloatSpacingX` (when `useFloat` is true) instead of mutating `mUseFloatSpacing`.

---

## User Review Required & Open Questions

> [!IMPORTANT]
> Owner decisions needed before implementation:

1. **Composite Font Track & ExtraBold CJK Budget:**
   - **Recommended:** Ship **Dual-Track** — public/CI default builds 100% SIL OFL (`Nunito` + `Noto Sans Symbols` / `Symbols 2` + `M PLUS Rounded 1c`), while `--jp-donor <path/to/FOT-HummingStd-D.otf>` enables local private builds (automatically converting CFF->TTF and blocking `--stamp-archives` / public release).
   - **Size question:** Full JIS CJK (~9,354 glyphs) adds ~1.8–2.5 MB LZ4 per font bundle. Should `font_nunitoextrabold.unity3d` (used only by 7 footer/home button paths in `_01.font.txt`) carry a **compact kana + symbols + common-kanji subset** (~400 KB LZ4) while `font_base.unity3d` carries **full CJK + symbols** (~2.2 MB LZ4), OR should both carry full CJK (~4.4 MB total)?
2. **Skill Details Target Font Size (`◆ Desc.` & `◆ Skill effect`):**
   - PC `PriconneTLFixup` sets `fontSize = 17` on Skill Details. On Android's 24 px native row pitch, **`fontSize = 18`** (or **`17`**) in Nunito-Bold gives clean density and fits ~20–25% more words per line than 20–24 pt. Confirm default (`18` vs `17`), still overridable by `.resizer.txt`.
3. **Relative `.resizer.txt` Rules (`11` entries in `_01.resizer.txt`):**
   - 10 of 11 start with specific prefab roots (`PartsTravelingQuestPlate/...`, `PartsDialogTravelPartyEdit/...`, `PartsTalentQuestDetail/...`, `Root/FrontArea/...`). One is `/ALERT/Label=ChangeFontSize(18)`. Should we auto-prefix `**/` onto all 10 specific prefab relative rules and keep `/ALERT/Label` excluded (or include it too)?
4. **`►` (`U+25BA`) Optical Weight/Scale Calibration:**
   - Confirm whether `composite_font.py` should optically scale & vertically center `►` (`U+25BA`) to ~0.85× Nunito cap-height during merge so it never looks tiny next to English text.

---

## Proposed Changes

Changes are grouped into 4 cohesive layers in dependency order:
1. **Layer 1: Compiler Composite Font Pipeline & Pack Validation (`compiler/`)**
2. **Layer 2: Runtime Font Manager & Data-Driven Coverage (`runtime/src/unity/`, `hooks/`)**
3. **Layer 3: General NGUI Auto-Resize & Transition-Aware `.resizer.txt` (`runtime/src/data/`, `hooks/`, `compiler/`)**
4. **Layer 4: Skill Details Clipping & `ConstText` Poisoning Fixes (`runtime/src/hooks/`, `modules/`, `compiler/`)**

---

### Layer 1: Compiler Composite Font Pipeline (`compiler/`)

#### [MODIFY] `compiler/pyproject.toml`
- Add `fonttools>=4.50.0` (`fontTools.merge`, `fontTools.subset`, `fontTools.cu2qu`, `fontTools.ttLib`) to `dependencies`.

#### [NEW] `compiler/eris_compiler/builders/composite_font.py`
- Deterministic composite TrueType font builder producing both `font_base.unity3d` (Bold) and `font_nunitoextrabold.unity3d` (ExtraBold):
  - **Base face (100% preserved):** `Nunito-Bold.ttf` / `Nunito-ExtraBold.ttf` extracted from the audited `PriconneRe-TL` Unity bundles (keeping exact Nunito `unitsPerEm=1000`, `hhea` `1011/-353/0`, `OS/2` metrics, `name` table, kerning/GPOS, and all 925 Latin/Cyrillic glyphs untouched).
  - **Symbol donor (priority 2):** Pinned SIL OFL `Noto Sans Symbols` + `Noto Sans Symbols 2`, covering `►` (`U+25BA`), `▸`, `▶`, `♡`, `♥`, `★`, `☆`, `♪`, `♫`, `◆`, `◇`, `■`, `□`, `※`, `✿`, `─`, `―`, `①`–`⑳`, arrows, and UI symbols, with optical vertical-centering & scale calibration for `►` (`U+25BA`).
  - **JP / CJK & Fullwidth Punctuation donor (priority 3):**
    - **Default (Public / CI — SIL OFL):** Pinned `M PLUS Rounded 1c` (`Bold` / `ExtraBold`, native TrueType `glyf`).
    - **Local Override (`--jp-donor <path>`):** Accepts local `.ttf` or `.otf` (e.g., `FOT-HummingStd-D.otf`), auto-converts `CFF ` -> `glyf` via `fontTools.cu2qu.otf_to_ttf(font, max_err=1.0)`, strips vertical tables, and locks `head`/`hhea`/`OS/2` metrics to Nunito.
  - **Deterministic UnityFS Target-13 Packaging:** Reuses `nunito.py`'s Unity 6000 target-13 template (`m_FallbackFonts = []`, `m_Dependencies = []`, `m_PreloadTable` length 4, `GUI/Text Shader` ref `(1, 10101)`), embeds merged TTF bytes, preserves Nunito `m_Ascent`/`m_Descent`/`m_LineSpacing`, saves with LZ4, and round-trip validates every serialized object.
  - **Exact Coverage Metadata Emission (`fonts/composite-v1/coverage.json`):** Emits sorted inclusive BMP `[lo, hi]` codepoint ranges per bundle keyed by filename + `sha256` + `ttf_sha256` + `donor_license`, and asserts 100% presence of required corpus symbols (`►`, `♡`, `♥`, `★`, `☆`, `♪`, `◆`, `※`, `・`, `…`, `─`, `～`, `「」`, `『』`, `【】`, `　`, `あ`, `ア`, `漢`).

#### [MODIFY] `compiler/eris_compiler/builders/{assets,nunito}.py`, `config.py`, `cli.py`, `packager.py`, `validator.py`, `.github/workflows/pack-ci.yml`
- Add CLI flags on `eris-compile build`: `--composite-fonts`, `--donor-fonts-dir`, and `--jp-donor` (hard-blocked when `--stamp-archives` is set; sets `capabilities.proprietary_local_font = true`).
- Stage composite bundles + `coverage.json` under `fonts/composite-v1/` and register digests in `android_fonts.sha256`.
- Validate `fonts/composite-v1/coverage.json` against actual bundle SHA-256 and embedded TTF `cmap` in `validator.py`.
- Cache pinned OFL donors in `pack-ci.yml` and reject publication if `proprietary_local_font` is present or `donor_license != "OFL-1.1"`.

---

### Layer 2: Runtime Font Manager & Data-Driven Coverage (`runtime/`)

#### [MODIFY] `runtime/src/unity/font_manager.{h,cpp}`
- Scan `fonts/composite-v1/` first (preferring over `fonts/glyph-v1/` and `fonts/`), still enforcing `android_fonts.sha256` digest membership for every bundle.
- Load `fonts/composite-v1/coverage.json` (verified against each loaded bundle's SHA-256) into a per-font sorted `CoverageTable` (`std::vector<std::pair<char16_t, char16_t>>`), retaining `NunitoCharacter(c)` only as legacy fallback for `fonts/glyph-v1/` bundles.
- In `CoversLabel(void* font, std::string_view value)`: strip tags (`StripRubyAndTags`), ignore `\n/\r/\t/U+200B`, reject control chars/surrogates/`0xFFFD`, check `CoverageTable` membership (blocking lying Android OS fallback), and check cached Unity `Glyph(font, c) == 1`.
- Update `CurrentFontSupportsJapanese()` to require both `CoverageTable` membership and `Glyph(defaultFont, u'あ') == 1`.

#### [MODIFY] `runtime/src/hooks/{monster_probe,skill_detail_hook}.cpp`
- With composite `Nunito-Bold` covering `►`, `♡`, `★`, `◆`, and JP kana/kanji, `Monster Details`, `Skill Details`, UI, and `Story` seamlessly render in one composite face while preserving safe stock fallback for legacy packs or non-BMP/uncovered glyphs.

---

### Layer 3: General NGUI Auto-Resize & Transition-Aware `.resizer.txt` (`runtime/` & `compiler/`)

#### [MODIFY] `runtime/src/data/text_settings.{h,cpp}`
1. **Transition-Node Canonical Matching:**
   - Implement `StripTransitionNodes(std::string_view path)` removing only known Priconne transient animation segments (`WidgetOff`, `ViewSlideIn`, `ViewSlideIn_*`, `ViewSlideOut`, `ViewSlideOut_*`, `ViewFadeIn`, `ViewFadeIn_*`, `ViewFadeOut`, `ViewFadeOut_*`).
   - Precompute `canonicalPattern` at `LoadFromJson`.
   - Layer rules in strict deterministic precedence: `global` -> canonical `**` -> raw `**` -> canonical `*` -> raw `*` -> canonical exact -> raw exact.
2. **General PC-Equivalent Auto-Resize (`FitTranslatedLabel`):**
   - Replace the 4-screen whitelist with general `ClampContent` (`overflow == 1`) auto-shrink for `width >= 16 && height >= 10`, excluding `story_dialogue`, `story_name`, `PartsMonsterDetailTextPlate/`, `PartsUnitSkillDetailTextPlate/`, and any label with an explicit `hasOverflow` rule.
   - Preserve `maxLineCount = 1` on single-line/compact widgets (`maxLines == 1 || (height <= 36 && width <= 160)`), apply `spacingX = -1` on compact/single-line labels (`singleLineBox || width <= 200`), and set `ellipsis = false`.

#### [MODIFY] `runtime/src/hooks/ui_hook.cpp`
- Capture and restore `mUseFloatSpacing` in `LabelLayoutSnapshot` alongside `mSpacingX`/`mSpacingY`/`mFloatSpacingX`/`mFloatSpacingY`.
- Avoid redundant layout restore/churn when `info.hierarchyPath` transitions across `WidgetOff` / `ViewSlideIn_*` / `ViewFadeOut_*` with identical resolved `TextSetting`.

#### [MODIFY] `compiler/eris_compiler/xunity_parser.py` & `compiler/eris_compiler/builders/ui_and_const.py`
- Unescape `\=` in LHS before `_RE_FONT_SUFFIX` strips `(font=...)` so `_01.resizer.txt:212,216` parse cleanly.
- Normalize non-`_Game` relative prefab rules (`Parts*`, `Root/`) by prefixing `**/`.
- Remove the ad-hoc 2-tab `WidgetOff` workaround in `ui_and_const.py` once runtime canonical matching covers all 99 `WidgetOff` rules uniformly.

---

### Layer 4: Mechanism-Level Fixes for PR #37 Live Skill Details Defects (`runtime/` & `compiler/`)

#### Defect 4A — Suppress `ConstText` Pre-Translation Poisoning (`effect-miss count=381`)

- **[MODIFY] `runtime/src/hooks/ui_hook.{h,cpp}` & `runtime/src/hooks/skill_detail_hook.cpp`:**
  - Add thread-local RAII `ui::ScopedConstTextSuppression` checked at entry of `Hook_ConstText_Name` and `Hook_ConstText_Format` (returning native JP untouched without setting `t_lastConstText` or queueing dumps).
  - Activate `ScopedConstTextSuppression` inside `skill::Display()` around `display(self, method)` so `_detailTextList` is always built from pure native JP across all 400+ units, matching PC behavior 1:1. Headers (`説明`, `スキル効果`) continue translating via `ui_paths.json["*"]`.
- **[MODIFY] `compiler/eris_compiler/xunity_parser.py` & `compiler/eris_compiler/builders/ui_and_const.py`:**
  - Add `ParsedCorpus.build_const_regex_matcher()` excluding unit skill-effect `r:` rules (`0_MasterDB/Units/`, `Character/`, `0_MasterDB/Skills_Shared.txt`, or replacements containing `Cast time:` or `►`), and use it in `build_const_text(...)` so Miyako's `r:"^一定時間無敵状態になる$"` (and 50 other static skill regexes) never leak into `const_text.json` or `ui_paths.json["*"]`, while staying intact in `ui_regex.json` for `ui::TranslateSkill`.

#### Defect 4B — Fix `◆ Desc.` Right-Edge Horizontal Clipping (`DetailLabel` Geometry, Metrics & Font Size)

- **[MODIFY] `runtime/src/hooks/detail_metrics.h`, `runtime/src/modules/mod_skill_detail.{h,cpp}`, `runtime/src/hooks/skill_detail_hook.cpp`, `runtime/src/hooks/ui_hook.cpp`:**
  1. Resolve `CharacterInfo.advance` (`Int32`, preferred over obsolete `CharacterInfo.width`), `UIPanel.mClipSoftness` (`Vector2`), `UILabel.mFinalFontSize` (`Int32`), and `Transform.get_localScale` (`Vector3`).
  2. Walk transforms from `DetailLabel` up to its `UIPanel` (bounded max 8 hops) to compute panel-space `labelPosX` and `labelScaleX`, then compute exact `usableWidth` from `mClipRange` (`x, z`), `mClipSoftness.x`, `mPivot` (left/center/right), `labelPosX`, and `labelScaleX`, reserving right-side scrollbar clearance (`max(24, softX + 12)`) and `-8 px` wrap margin.
  3. Default Skill Details `fontSize` to `18` (or `17`, per owner decision) unless overridden by `.resizer.txt`, force `mFontStyle = 0` when binding a pre-bolded composite TTF (preventing faux-bold inflation), and measure glyph advances at the exact effective render size NGUI uses (`mFinalFontSize` / `localScale`-consistent).
  4. Emit one bounded `[Skill] metrics ...` debug log per popup open (`origSize`, `targetSize`, `finalSize`, `origW`, `usableW`, `wrapW`, `pivot`, `posX`, `scaleX`, `clipX`, `clipW`, `softX`, `spacingX`, `fontStyle`, `advM`) for immediate live v330 verification.

---

## Verification Plan

### Automated Tests
1. **Compiler (`pytest compiler/tests -v`):**
   - `test_composite_font.py`: synthetic TTF + Symbol + TTF/CFF-OTF (`cu2qu`) merge, metric lock verification, UnityFS target-13 round-trip, `coverage.json` exactness, and `--jp-donor` + `--stamp-archives` hard failure.
   - `test_xunity_ui_and_credits.py`: static unit skill `r:` excluded from `const_text.json` & `ui_paths.json["*"]` but present in `ui_regex.json`; `(font\=hummingstd-e)` and relative `Parts*` resizer parsing.
   - Real-corpus `eris-compile build` + `validate-pack --verify-font-objects` against `PriconneRe-TL`.
2. **Runtime Host C++ (`ctest --test-dir build-test --output-on-failure`):**
   - `StripTransitionNodes` & precedence tests (`WidgetOff`, `ViewSlideIn_*`, `ViewFadeOut_*`).
   - Generalized `FitTranslatedLabel` tests (global `ClampContent`, exclusions for `ResizeFreely`/`ResizeHeight`/Monster/Skill/Story/explicit rules).
   - Data-driven `CoverageTable` + `CoversRenderedText` tests.
   - `skill_detail` geometry (`ComputeUsableWidth` across pivots/scales/clip offsets) & `ScopedConstTextSuppression` tests.

### Manual Verification (Live Android v330 on MuMu `#0`)
1. **Composite Fonts (OFL Track A & local `FOT-HummingStd-D` Track B):** Verify `[Font]` loads `fonts/composite-v1/`, single cohesive Nunito-Bold font with crisp `►` arrows across Skill Details, Monster Details, Story (`♪`, `♡`, `★`, `─`, `～`), and ExtraBold footer/home buttons; verify `enable_custom_font=false` cleanly restores stock font.
2. **Global Auto-Resize & Transitions:** Event Boss `"Weak"`/`"Detail"` unclipped; Characters (`ViewUnitTop`) & Shop (`ViewShop`) preserve `.resizer.txt` sizing across `WidgetOff` / `ViewSlideIn_*` / `ViewFadeOut_*`; `ResizeFreely` tabs (`PartsCommonTab`) uncollapsed.
3. **Skill Details PR #37 Fixes:**
   - `Nea Slimy Darling♡`: zero right-edge clipping on `◆ Desc.`, **`effect-hit`** (all 8 rows translated with live numbers, `3s` invincibility).
   - `Muimi True Ruin: Spiresbane Blade`: zero right-edge clipping on `◆ Desc.`, all 4 `◆ Skill effect` rows clean.
   - `Sheffy Snowstep++`: `◆ Desc.`, `Cast time:`, and all `►` rows share identical font and left alignment.
   - `Miyako` S1: 1-line static `一定時間無敵状態になる` still translates with `6s` invincibility.
   - `adb logcat -b crash -d`: 0 crashes across Vulkan/GLES and rapid popup/unit switching.
