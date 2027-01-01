# PC-Parity Brief: Composite Nunito Font, Global NGUI Auto-Resize, and Skill Details

- **Date:** 2027-01-01 (WIB)
- **Target Repo & Baseline:** `ImaterialC/Eris` PR #37 (`fix/v330-skill-plates-paragraphs` @ `2f4cf8b6ff7398e1d530ccf87e828f52a15b96dc`)
- **Upstream Reference:** `ImaterialC/PriconneRe-TL` (`AutoTranslatorConfig.ini`, `Text/*.resizer.txt`, `Text/_01.font.txt`, `Font/font_base.unity3d`, `Font/font_nunitoextrabold.unity3d`, `src/BepInEx/plugins/README_PLUGINS_RUNTIME.md`)
- **Live QA Evidence:** `ImaterialC/A`:
  - `Eris/Reports/2027-01-01_PR37-Live-Skill-Detail-QA-2f4cf8b/report.md` (`ad64ee17`)
  - `Eris/Reports/2026-12-31_Android-v330-Font-Override-and-Resize.md` (`9f55164`)

---

## Owner Direction

Stop patching Android UI, fonts, and skills piecemeal screen-by-screen or character-by-character. Align Eris Android's core font, NGUI resize, and skill-detail mechanisms with PC `PriconneRe-TL` (`XUAT` + `PriconneTLFixup`) as one cohesive system:

1. **Single Composite Nunito Font (Bold & ExtraBold) — No All-or-Nothing Stock JP Fallback:**
   - **Problem:** `Nunito-Bold` and `Nunito-ExtraBold` in `PriconneRe-TL` only cover 924 Latin/Cyrillic glyphs. They lack `►` (`U+25BA`), `♡`, `★`, `☆`, `♪`, `◆`, `※`, `・`, `…`, `─`, `～`, fullwidth forms, and Japanese kana/kanji. Because Eris strips `m_FallbackFonts` and enforces all-or-nothing `CoversRenderedText` + `NunitoCharacter`, a single missing glyph (like `►` on every `◆ Skill effect` line) forces the entire line/paragraph back to the stock JP font (`FOT-HummingStd-E`), whose tiny `►` arrow the owner explicitly dislikes.
   - **Goal:** Compile a single merged TrueType font per weight (`font_base.unity3d` for Bold, `font_nunitoextrabold.unity3d` for ExtraBold) keeping 100% of Nunito's glyphs and vertical metrics (`unitsPerEm`, `ascent`, `descent`, `lineGap`), and filling missing codepoints with open-licensed (SIL OFL) donor fonts:
     - **Symbols donor:** `Noto Sans Symbols` + `Noto Sans Symbols 2` (for crisp `►`, `♡`, `★`, `☆`, `♪`, `◆`, `※`, etc. — replacing the disliked stock JP arrow).
     - **Japanese & CJK punctuation donor:** `M PLUS Rounded 1c` (Bold / ExtraBold, rounded style matching Nunito) — or `Noto Sans JP` if technically cleaner during TTF merge.
   - **Outcome:** Eliminate the brittle 924-glyph `NunitoCharacter` whitelist and per-row stock-font bailout so English, symbols (`►`, `♡`), and occasional JP text render seamlessly in one font across UI, `◆ Desc.`, `◆ Skill effect`, `Monster Details`, and `Story`.

2. **Global NGUI Auto-Resize (PC `EnableUIResizing=True` + `ForceUIResizing=True` Parity) & Full `.resizer.txt` Reach:**
   - **Problem:** All 428 entries in `*.resizer.txt` are manually authored by the owner for PC; Eris currently gates NGUI auto-shrink (`FitTranslatedLabel`) behind a 4-screen whitelist (`ViewUnitTop`, `ViewShop`, `PartsStoryPlate`, and `<= 96x36` labels that already have a `.resizer.txt` rule). Labels outside that whitelist (e.g., `"Wea"` / `"Deta"` on Event Boss) clip, and `.resizer.txt` rules written under `WidgetOff/...` miss when the same UI moves under animation parents (`ViewSlideIn_*` / `ViewFadeOut_*`).
   - **Goal:** Replace the 4-screen whitelist with general PC-equivalent NGUI auto-resizing for translated labels (with a small, explicit exclusion list for scroll/multi-line containers like `PartsMonsterDetailTextPlate`, `PartsUnitSkillDetailTextPlate`, Story dialogue, and `ResizeFreely` labels), and ensure manual `*.resizer.txt` rules match consistently across transition nodes (`WidgetOff` / `ViewSlideIn_*` / `ViewFadeOut_*`).

3. **Fix PR #37 Live Skill Details Defects at the Mechanism Level (All 400+ Units):**
   - **Horizontal clipping on `◆ Desc.`:** Live QA (`ad64ee17`) showed `wrap-width count=538` (`566 - 28`) clipping right-edge characters on Nea `Slimy Darling♡` and Muimi `True Ruin: Spiresbane Blade`. Compute usable width and placement from `PartsUnitSkillDetailTextPlate/DetailLabel`'s actual `mPivot`, horizontal position, and `mClipRange` (and match PC `PriconneTLFixup`'s readable `fontSize = 17` density if appropriate).
   - **Prevent `ConstText` from poisoning `◆ Skill effect` concatenation:** Live QA proved `Nea Slimy Darling♡` logged `effect-miss count=381` because `Hook_ConstText_Name` pre-translated static row 3 (`一定時間無敵状態になる`, 33 bytes) into Miyako's 56-byte regex translation (`358 - 33 + 56 = 381`), breaking whole-popup regex matching. Suppress `ConstText` interception while `PartsDialogUnitSkillDetail.display()` builds the skill popup (and evaluate preventing single-skill `r:` rules from entering `const_text.json` in `build_const_text`).
