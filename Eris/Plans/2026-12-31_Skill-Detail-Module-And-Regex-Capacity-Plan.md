# `mod_skill_detail` (Unit Skill Details) & `mod_ui_regex` Capacity Upgrade Plan

- **Date:** 2026-12-31 (WIB)
- **Target Repo:** `ImaterialC/Eris` (`main@3df2bab5c5b772612a75a712a82b2f3b1f62cadd`, post-PR #36)
- **Upstream Corpus:** `ImaterialC/PriconneRe-TL` (`f36564230fef2145e1689c92523d5e38b7e3e75c`, `Text/0_MasterDB/Units/*.txt` [~350+ unit files] & `Text/Character/*.txt`)
- **PC Behavioral Reference (IL-Verified):**
  - `PriconneRe-TL/src/BepInEx/plugins/README_PLUGINS_RUNTIME.md` (`PriconneTLFixup.dll` `1.7.0.0` + `PriconneSkillTLFixup.dll` `1.3.0.0`)
  - `PriconneRe-TL/src/BepInEx/plugins/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md`
- **Live Android Evidence:** MuMu `#0` (`Eris_Test`, Android 15 ARM64, Nightly `890` / `3df2bab`, Pack `2026.12.31+f365642`) screenshots of `Slimy Darling♡`, `Snowstep++`, and `True Ruin: Spiresbane Blade`.

---

## 1. Root Causes Confirmed

Live Android screenshots on `3df2bab` + `2026.12.31+f365642` show `Monster Details` (`mod_monster_detail`) rendering cleanly at full width with crisp `►` arrows, while **Unit `Skill Details`** (`Elements.PartsDialogUnitSkillDetail`) exhibits two defects:

1. **Missing Android equivalent of `PriconneTLFixup` + `PriconneSkillTLFixup` (`mod_skill_detail`):**
   - **`◆ Desc.` (narrow ~22-char mid-word chopping):** Priconne JP splits translated `skill_data.description` at ~22 fullwidth-equivalent characters per plate row (`Deals l / arge`, `Defense b / y`, `allie / s`, `add / itionally`, `inflict / ed`, `dam / age`), wasting ~40% of the popup width on the right.
   - **`◆ Skill effect` (untranslated JP lines):** Priconne JP populates `PartsUnitSkillDetailTextController.Initialize` with one tuple/plate per action line (e.g., 4 rows for Muimi UB, 9 rows for Sheffy `Snowstep++`). In `PriconneRe-TL`, all `0_MasterDB/Units/*.txt` & `Character/*.txt` skill-effect rules are authored as **whole-popup concatenated `r:"^...$"` regexes with zero delimiter** (e.g., `Muimi_106101.txt`: `r:"^範囲内の敵に(\d+)の物理ダメージ自分の物理・魔法防御力を(\d+)アップ自分が敵から受ける行動不能を無効化する自分をダメージ軽減状態にする$"`). On PC, `PriconneTLFixup` concatenates consecutive rows under `"スキル効果"` with no delimiter and strips `U+3000` (`　`), and `PriconneSkillTLFixup` strips `\n` before regex lookup. Because Eris has no unit-skill hook yet, each line reaches `UILabel` separately and can never match the whole-popup regex.
2. **Hard byte/rule/bucket limits in `mod_ui_regex.cpp` & `dynamic.py` block long skill-effect regexes:**
   - `runtime/src/modules/mod_ui_regex.cpp`:
     - **`input.size() > 512` hard cutoff** rejects combined Japanese skill effects (1 JP char = 3 UTF-8 bytes; a 7–9 line skill like `Snowstep++` or modern multi-branch UBs easily spans 550–1,600+ UTF-8 bytes).
     - `r.replacement.size() > 2048` / `result.size() > 2048` can drop long multi-branch English skill effects.
     - `yyjson_arr_size(root) > 8192` and `ui_hook.cpp`'s 8 MiB `ui_regex.json` read limit leave little headroom for ~350+ unit files in `0_MasterDB/Units/`.
     - **2-gram bucket hotspot:** `dynamic.py` currently chooses `gram = max(literals, key=len)[:2]`. Across hundreds of skill regexes, long literals frequently start with identical common 2-grams (`敵単`, `自分`, `範囲`), packing 1,000+ rules into a single `byGram` bucket so `Work::Run`'s shared `budget = 32768` or `candidates > 16384` can starve before testing the matching rule.
   - `compiler/eris_compiler/builders/dynamic.py`:
     - `len(pattern.encode()) > 1024`, `len(replacement.encode()) > 2048`, `compiled.groups > 16`, and `len(rules) > 8192` can silently drop valid modern unit skill `r:` rules from `0_MasterDB/Units/*.txt`.

---

## 2. Architecture & Implementation Design

### Part A — `mod_ui_regex` & Compiler `dynamic.py` Capacity + Rare-Gram Indexing

1. **Audit all `0_MasterDB/Units/*.txt` regexes on `PriconneRe-TL@f365642` first:**
   - Inspect `ui_regex_audit` from a real `eris-compile build` against `PriconneRe-TL@f365642` to measure:
     - total `r:`/`sr:` rules across `0_MasterDB/Units/*.txt`,
     - max UTF-8 byte lengths of `pattern` and `replacement`,
     - max capture group count,
     - every drop reason affecting `0_MasterDB/Units/*.txt` (e.g., `size_or_empty`, `capture_limit`, `escape` such as `\+` / `\%` / `\(`, or float/percent captures).
2. **Raise bounded safety limits (preserving anti-ReDoS O(budget) guarantees):**
   - `dynamic.py` + `mod_ui_regex.cpp`:
     - `pattern` max bytes: `1024` → **`4096`**
     - `input` max bytes in `UiRegex::Translate`: `512` → **`4096`**
     - `replacement` & `result` max bytes: `2048` → **`4096`**
     - Max capture groups per rule: `16` → **`32`** (`std::array<View, 33>` in `Apply`, `compiled.groups <= 32`)
     - Max emitted rules: `8192` → **`16384`**
     - `ui_regex.json` load size limit in `ui_hook.cpp`: `8 MiB` → **`16 MiB`**
     - Work budget in `UiRegex::Work`: `32768` → **`65536`**
   - Note: Keep `schema_version: 1` and validate that older `liberis.so` clients still fail safely on unknown rules without crashing.
3. **Eliminate `byGram` bucket hotspots via Rare-Gram Prefilter Selection (`dynamic.py` — zero runtime schema change):**
   - Instead of blindly taking `max(literals, key=len)[:2]`, run a two-pass selection across all compiled rules in `build_dynamic()`:
     - Pass 1: Extract every valid 2-char mandatory literal substring across each rule's `literals` and count its corpus-wide document frequency.
     - Pass 2: For each rule (except anchored single-Han rules like `^第(\d+)話$`), select the **least-frequent** 2-char substring across its mandatory literals as `prefilter`.
   - Result: Skill rules distribute across distinctive terms (`氷竜`, `覇断`, `挑発`, `狂騒`, `以呂`, `堕天`, `ペン`, etc.) instead of piling into `敵単`/`自分`/`範囲`, slashing candidate checks per lookup by an order of magnitude with **zero JSON schema change**!
   - Also verify in `dynamic.py` that `validator.py`'s `compile_rule` parity check accommodates rare-gram prefilters (either validate `prefilter` is a valid 2-char substring of `literals` matching `compile_rule` shape, without requiring exact equality to `max(literals, key=len)[:2]`).

### Part B — `mod_skill_detail` Runtime Module (`runtime/`)

Follow the exact fail-closed, ABI-verified design proven in `mod_monster_detail` (`monster_probe.cpp` + `mod_monster_detail.cpp`):

1. **Module Registration & Isolated Config (`modules.mod_skill_detail`):**
   - Add `mod_skill_detail` (`SkillConfig { bool enabled = true; }`) to `runtime/src/core/config.{h,cpp}` and `runtime/src/modules/registry.{h,cpp}` (zero-config ON by default; when `enabled == false`, all hooks pass straight through to stock JP layout & text).
   - Add a clean toggle & isolated reset in `patcher/app` (`RuntimeConfigStore.kt`, `HomeScreen.kt`, `RuntimeConfigStoreTest.kt`).
2. **Dynamic IL2CPP Metadata & ABI Verification on Priconne JP Android v330 (Zero Hardcoded Offsets):**
   - Verify live v330 signatures & layouts at install/first-open (fail closed if any type/offset/stride mismatches):
     - `Elements.PartsDialogUnitSkillDetail` (check how `◆ Desc.` and `◆ Skill effect` are constructed and whether `noColorStringToLineStringList` or a separate line-splitter is called).
     - `Elements.PartsUnitSkillDetailTextController` (`Initialize`, `plateSizeList`, virtualized `WrapContent` / `ScrollView` clip bounds & native row pitch).
     - `Elements.PartsUnitSkillDetailTextPlate` (`SetText`, `detailText`, title/header label fields, `ePlateType` enum & `ValueTuple<ePlateType, string>` or `List<...>` element stride & field offsets via `il2cpp_class_value_size` / `TypedField`).
   - **Important:** Just like `monster_probe.cpp` verified `PartsDialogMonsterDetail` on real v330 metadata before modifying rows, inspect the real v330 APK / MuMu `#0` symbols (or add a bounded `log_level: "debug"` `[Skill]` diagnostic trace if any field name differs between PC and v330) so zero ABI assumptions are guessed.
3. **Job 1 — Full-Width Word-Boundary Wrapping for `◆ Desc.`:**
   - Capture the **uncut** translated English `skill_data.description` before native ~22-char chopping (preventing lost-space bugs from trying to re-join mid-word chopped fragments like `Deals l` + `arge`).
   - Measure and wrap against the actual live `DetailLabel` font (`Nunito-Bold` if covered, or stock font fallback if any glyph is missing) and actual `ScrollView` `mClipRange.width` minus safe left/scrollbar padding (reusing shared word-boundary wrapping logic from `mod_monster_detail` — extract common wrapper helper if cleaner).
   - Preserve explicit `\n`, headings (`[Summon / Taunt]`, `[Ice Dragon Mark]`), and word boundaries with `ClampContent` (`overflow = 1`), consistent row pitch, and valid `plateSizeList` scroll bounds.
4. **Job 2 — Whole-Popup `◆ Skill effect` Concatenation, Regex Translation & `►` Wrapping:**
   - Identify each contiguous run of skill-effect body items following the `"スキル効果"` / `◆ Skill effect` header plate (preserving header plates, `◆ Desc.` plates, and any non-body plates untouched).
   - Build the canonical whole-popup lookup string matching the verified PC plugin contract:
     - Concatenate consecutive effect text items with **no delimiter**.
     - Strip fullwidth space `　` (`U+3000`) and `\n` / `\r`.
   - Look up in order:
     1. `TranslationStore::TranslateUIPath("*", combined, translated)` (exact literal match, for static skills without `(\d+)` numbers, e.g. `自分をダメージ軽減状態にする` or fixed buffs), then
     2. `modules::Builtins().Regex().Translate(combined, translated, LookupCapture)` (whole-popup `r:` rule from `0_MasterDB/Units/*.txt` / `Character/*.txt`).
   - **On translation hit:**
     - Record provenance (`RecordTranslatedOutput` + owned skill-row binding so `ui_hook.cpp` never overwrites width/font/overflow destructively).
     - Wrap each `\n`-delimited output line across the full usable scroll viewport width, applying **hanging indent** on lines starting with `►` (and preserving `Cast time: ...`, section lines like `If [Ice Dragon Mark] is 10 or more:`, and blank separator lines).
     - **Glyph safety for `►` (`U+25BA`):** Nunito lacks `►`. Check `CoversLabel` / `HasCharacter(0x25BA)` **before** measuring line widths — fall back cleanly to the verified stock JP font on rows containing `►` (matching `mod_monster_detail`), so every `►` bullet renders as a crisp arrow and never as tofu `□`.
     - Replace the effect run in the controller's list with the wrapped rows (updating `plateSizeList` / controller virtualization safely with trailing scroll margin).
   - **On translation miss:** Fail closed and leave the original JP effect rows completely untouched.
5. **Cleanup & Reuse Safety:**
   - Clear owned skill-row bindings cleanly when the dialog closes, switches skills (e.g., switching between UB / S1 / S2 / EX or between characters), or when `mod_skill_detail.enabled` is toggled off.
   - Ensure `ui_hook.cpp` skips generic `FitTranslatedLabel` / `TextSettings` clobbering on `mod_skill_detail`-owned rows (same isolation pattern as `IsDetailRow` / `info.monster`).

---

## 3. Target Files

- **Compiler (`compiler/`):**
  - `eris_compiler/builders/dynamic.py` — Raise pattern/replacement/capture/rule limits + two-pass rare-gram prefilter selection + audit metrics for `0_MasterDB/Units/`.
  - `eris_compiler/validator.py` — Update `ui_regex.json` validation to accept rare-gram prefilters and raised limits cleanly.
  - `tests/test_phase4c.py` — Unit tests for long skill regexes (>512 & >1024 bytes), >16 captures, rare-gram selection, and real-corpus `0_MasterDB/Units/` coverage check.
- **Runtime (`runtime/`):**
  - `src/modules/mod_ui_regex.{h,cpp}` — Raised input/replacement/result/capture/rule/budget caps + clean multi-hundred-byte matching.
  - `src/modules/mod_skill_detail.{h,cpp}` *(new, sharing pure word-wrapping utility with `mod_monster_detail`)* — Pure host-testable concatenation/normalization (`U+3000`/`\n` strip), `►` hanging-indent wrapping, and layout fit.
  - `src/hooks/skill_detail_hook.{h,cpp}` *(new, or clean sibling of `monster_probe.cpp`)* — ABI-verified v330 hooks for `PartsDialogUnitSkillDetail` / `PartsUnitSkillDetailTextController` / `PartsUnitSkillDetailTextPlate`.
  - `src/hooks/ui_hook.{h,cpp}` — Raise `ui_regex.json` load cap (`16 MiB`) and support isolated owned-row bindings for skill detail labels.
  - `src/core/config.{h,cpp}`, `src/modules/registry.{h,cpp}`, `src/platform/android/entry.cpp`, `CMakeLists.txt` — Wire `mod_skill_detail`.
  - `tests/test_phase4c.cpp`, `tests/test_skill_detail.cpp` *(new)* — Host C++ tests for 600–1,600-byte skill regexes, rare-gram lookup, `U+3000`+`\n` concatenation, `►` glyph fallback + hanging indent, and full-width `◆ Desc.` wrapping.
- **Patcher (`patcher/app`):**
  - `data/RuntimeConfigStore.kt`, `ui/screens/HomeScreen.kt`, `test/.../RuntimeConfigStoreTest.kt` — Add `modules.mod_skill_detail.enabled` toggle (default `true`) and isolated reset/undo.

---

## 4. Verification Gates

1. **Host & Compiler Tests:**
   - `pytest compiler/tests -v` — passes with new long-regex & rare-gram tests.
   - Real `eris-compile build` + `validate-pack` against `PriconneRe-TL@f365642`: report exact `ui_regex_audit` before vs after (`compiled_count`, `dropped_count`, `ui_regex.json` size, max `byGram` bucket size, and confirm `Muimi_106101.txt`, `Sheffy_106401.txt`, `Nea_123301.txt`, and `Iroha (Christmas)_142001.txt` rules all compile cleanly!).
   - CTest (ASan/UBSan on CI + local Debug) passes including `test_skill_detail` and `test_phase4c`.
   - `:patcher-core:test :app:testDebugUnitTest` passes.
2. **Live MuMu `#0` Visual QA (Unit `Skill Details`):**
   - **`Muimi` (`True Ruin: Spiresbane Blade`):** `◆ Desc.` wraps cleanly across full box width (no mid-word splits); `◆ Skill effect` displays all 4 English `►` lines with live damage/DEF numbers substituted cleanly and zero tofu `□`.
   - **`Sheffy` (`Snowstep++` — 9-line >512-byte effect):** `◆ Desc.` full-width wrapped; `◆ Skill effect` displays all English `►` lines with live `$1..$5` numbers substituted and smooth scroll to bottom.
   - **`Nea` (`Slimy Darling♡` — long summon/conditional UB):** `◆ Desc.` full-width wrapped without mid-word splits; `◆ Skill effect` translated and scrollable cleanly.
   - **Regression checks:** Switching between UB / S1 / S2 / EX and between characters never leaks previous skill text/layout; `mod_skill_detail.enabled = false` reverts cleanly to stock JP; `Monster Details` (`779F` / Event Boss) stays intact; zero crashes.
