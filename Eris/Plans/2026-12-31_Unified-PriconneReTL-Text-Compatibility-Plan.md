# Unified `PriconneRe-TL` Text Corpus Compatibility Plan (Compiler + Runtime)

- **Date:** 2026-12-31 (WIB)
- **Target Repo:** `ImaterialC/Eris` (`main@b79c0cdeb3799b28daaa8e68913b8b0e3398b13a`)
- **Upstream Corpus:** `ImaterialC/PriconneRe-TL` (`89d714caf6a9741b78b6ccb045e50db4bbcf3a47`, `src/BepInEx/Translation/en/Text/`)
- **Status:** Deeply tempered design plan ready for implementation & empirical verification by Astra

---

## 1. Vision & Core Principle

Eris must be **fully adaptive and compatible with `ImaterialC/PriconneRe-TL` as-is**—just like XUnity.AutoTranslator on PC—without requiring translators to reorganize folders, duplicate strings, or maintain hardcoded allowlists (`SHARED_UI_LABELS`, `DUAL_MASTER_UI_FILES`) in Eris.

In `PriconneRe-TL`, subfolders under `Text/` exist purely for human organization. XUnity loads **every** `.txt` file into one shared translation engine. Eris should retain its fast indexed layers (`master.json`, `const_text.json`, lazy `stories/`) for mobile performance and memory discipline, while eliminating every artificial blind spot that drops valid `PriconneRe-TL` translations.

---

## 2. Empirical Root-Cause Audit (7 Real Gaps vs `PriconneRe-TL` / XUAT)

Direct inspection of `ImaterialC/Eris` (`b79c0cd`) and `ImaterialC/PriconneRe-TL` (`89d714ca`) identified **seven concrete gaps**:

| # | Defect in Current Eris | Real Evidence & Impact |
|---|---|---|
| 1 | **Destructive `matched_const_jp` deletion in `build_ui_paths()`** (`builders/ui_and_const.py`) | Any JP string matched in `const_text.json` is deleted from `ui_paths.json["*"]` except 2 hardcoded words (`SHARED_UI_LABELS = {"閉じる", "オープニング"}`). Prefab static labels (`curTextId == NONE`) like `キャンセル=Cancel` (`Opening Screen menu.txt`), `はい`, `いいえ`, `決定`, `戻る`, `メニュー`, `一括ダウンロード`, `データ修復`, `お問い合わせ` fail to translate. |
| 2 | **Artificial folder walls & inconsistent precedence in `xunity_parser.py`** (`_route_pair`) | `MASTER_CATEGORIES` (`Character`, `Item`, `Ex Equip`, `Enemy`, `PrincessKnight`, `Adventure`, `Album`) and `STORY_EVENT_CATEGORIES` / `HOME_GUILD_CATEGORIES` (`Event`, `Story`, `Home Screen`, `GuildHouse`—including UI files like `Event/Event.txt`, `Event/Side story.txt`, `Event/Medal Gacha Setting.txt`, `Event/_02. Event Name.txt`) are blocked from `ui_map`, while `0_MasterDB/` (73,535 rows) accidentally falls through to `ui_map`. Worse, `global_map.setdefault` is first-alphabetical-wins while `target_map[k] = v` is last-alphabetical-wins! |
| 3 | **`story_fallback_mode="uncovered"` + `AllowUiFallback()` blind spots** (`builders/stories.py`, `hooks/ui_hook.cpp`) | Lines covered in one story timeline are stripped from `story.json`, and UI fallback to `story.json` is disabled whenever `enable_story_translation` is off or `AllowUiFallback()` is false—dropping reused titles, event notices, and non-story UI labels that live inside `Text/Event/` or `Text/Story/`. |
| 4 | **`TranslateUIPath()` lacks XUnity-style text normalization & color/ruby tag wrapping** (`runtime/src/data/translation_store.cpp`) | Unlike `TranslateStoryFallback`, `TranslateUIPath` only performs raw byte-exact lookup. Labels with `\r\n`, leading/trailing whitespace (`IgnoreWhitespaceInDialogue=True`), NGUI `[RRGGBB]...[-]` / `[RRGGBB,RRGGBB]...[-]` wrappers (e.g. `Arena.txt`, `Clan.txt`, `Dungeon.txt`, `Mission/Normal.txt`), or `[rub:...]...[/rub]` tags miss `ui_paths.json["*"]`. |
| 5 | **`sr:` (Splitter Regex) is NOT recursive in `mod_ui_regex.cpp`** | In XUnity, `sr:` recursively translates captured groups (`$1`, `$2`, ...) using the literal dictionary before substituting them (e.g., `sr:"^「(.+)」のEX装備$"="Ex Equipment of \"$1\""`, `sr:"^エリア「(.+)」に挑戦しますか？$"`, `sr:"^([べ-・ー＆ ]{2,11})(（.+）)? 第(\d+)話を閲覧$"`). Eris's `mod_ui_regex.cpp` only loops `regex.sub` without translating captures, leaving JP character/dungeon/item names untranslated inside EN templates. |
| 6 | **Narrow `dynamic.py` regex compiler drops the majority of `PriconneRe-TL` `r:`/`sr:` rules** | 81 files in `PriconneRe-TL` contain `r:`/`sr:` rules using UTF-8/Unicode character ranges (`[べ-ヺー＆＝]`), bounded quantifiers (`{2,11}`, `{6,13}`), optional groups (`(（.+）)?`, `(\[[0-9A-F]{6}\])?`), and anchored `.+`/`.+?`. `dynamic.py` silently drops them with zero diagnostics in `build-report.json`. |
| 7 | **Parser whitespace/quote edge cases in `xunity_parser.py`** | `.strip()` on `raw_k` drops intentional leading/trailing spaces (e.g. ` 全段階合計[-]= Total Score: ` in `Clan.txt`), and `unescape_xunity()` strips quotes on plain `key=val` lines that legitimately start and end with `"` (e.g. episode titles like `"With a Fairy for a Partner"`). |

---

## 3. Target Architecture (Zero Blind Spots, Deterministic Precedence, Mobile-Safe RAM)

### 3.1 Compiler: Unified Folder-Agnostic Parsing with Explicit Tiered Precedence (`xunity_parser.py`)

Replace the blocking `_route_pair()` buckets and hardcoded `MASTER_CATEGORIES` / `DUAL_MASTER_UI_FILES` / `SHARED_UI_LABELS` allowlists with **one unified literal corpus** where folder paths determine **conflict precedence**, never **inclusion/exclusion**:

| Priority Tier | Sources | Role on Conflict |
|---|---|---|
| **Tier 1 (Protected)** | `Caution Splash screen.txt` (credits) | Never overwritten; always preserved verbatim in `ui_paths.json["*"]`. |
| **Tier 2 (Curated UI)** | Root `Text/*.txt`, `Text/System/`, `Text/Settings/`, `Text/Beginner/`, `Text/Mission/`, `Text/Caravan/`, `Text/DawnLabyrinth/`, `Text/Dimension/`, `Text/Abyss Battle/`, `Text/MiniGames/`, and non-story UI files directly under `Text/Event/*.txt` (e.g. `Event.txt`, `Side story.txt`, `Medal Gacha Setting.txt`, `Special Event.txt`, `_02. Event Name.txt`) | Highest priority for **UI & `ConstText` lookups** (curated button/menu wording beats generic DB wording). |
| **Tier 3 (`0_MasterDB/`)** | `Text/0_MasterDB/**/*.txt` | Highest priority for **`master.json` SQLite cells** (preserves PR #20 monster/skill/item accuracy); Tier 3 fallback for UI labels when no Tier 2 UI wording exists. |
| **Tier 4 (Entity Subfolders)** | `Text/Character/`, `Text/Item/`, `Text/Ex Equip/`, `Text/Enemy/`, `Text/PrincessKnight/`, `Text/Adventure/`, `Text/Album/` | Fully eligible for both `master.json` and `ui_paths.json["*"]` (eliminates the `閉じる=Close` class of bugs forever). |
| **Tier 5 (Home/Guild/Story/Event Scripts)** | `Text/Home Screen/`, `Text/GuildHouse/`, `Text/Story/`, `Text/Event/<N>/` | Supplies story timelines, `story.json`, and short UI-eligible lines (titles, headers, speaker names, episode labels). |

- **Within the same tier:** Sort deterministically by normalized POSIX path; record conflicting `(jp_key, winner_file, loser_file)` counts in `build-report.json` (instead of silent random overwrites).
- **Keep legitimate exclusions:** `OLD_MasterDB/`, non-`.txt` files (`.bak*`), `Version.txt` regex rules, and all `guards.py` safety checks (6 kana collation IDs, 10 `あ行..わ行` row headers, 1-char wildcard strings, dynamic progress widgets, placeholder parity, unexpanded backreferences).
- **Fix `unescape_xunity()` quote handling:** Strip outer quotes only on `r:`/`sr:` quoted assignments (`split_quoted_assignment`), NOT blindly on plain `key=val` translations whose intended English text is wrapped in `"..."` (verify against `PriconneRe-TL` corpus before finalizing).

### 3.2 Compiler: Zero-Blind-Spot Dictionary Emission & Deduplication (`ui_and_const.py`, `stories.py`)

1. **`const_text.json`:** Built from the full unified corpus (Tier 1 → Tier 2 → Tier 3 → Tier 4 → Tier 5) with existing `guards.py` checks.
2. **`ui_paths.json["*"]` (Complete Non-Dialogue Fallback):**
   - **DELETE** the `if jp_k in matched_const_jp: continue` filter and **DELETE** `SHARED_UI_LABELS`. Every valid UI/ConstText/Master/Entity translation (Tiers 1–4) enters `ui_paths.json["*"]` so prefab static labels (`Cancel`, `OK`, `Close`, `Menu`, `Download All`, `Data Repair`, etc.) always resolve.
   - **What about Tier 5 (`Story/`, `Event/<N>/`, `Home Screen/`, `GuildHouse/`)?**
     - Short/UI-like entries (e.g., single-line headers/titles/speaker names, or entries from `Text/Event/<N>/` that are not covered by a packaged `stories/` timeline) enter `ui_paths.json["*"]` or `story.json` cleanly so nothing falls into a dead zone.
     - Long VN dialogue lines already packaged inside lazy `stories/index.json` + `story_bundles/android/` stay out of eager `ui_paths.json["*"]` to keep Android RAM lean.
   - **Exact Zero-Duplication Rule between `ui_paths.json["*"]` and `story.json`:**
     - `story.json` emits only keys **not already present** in `ui_paths.json["*"]` (using the same canonical normalized key), eliminating 100% of duplicate RAM entries across both maps.
     - Audit actual compiled counts, JSON sizes, `core.zip` delta, and estimated Android RAM footprint on real `PriconneRe-TL@89d714ca` (target: keep `ui_paths.json + story.json` well within Android mobile memory budget while covering 100% of UI/Master/Event/ConstText strings).

### 3.3 Runtime: XUnity-Compatible UI Lookup Normalization & Tag Preservation (`translation_store.cpp`, `ui_hook.cpp`)

Upgrade `TranslationStore::TranslateUIPath(path, origJp, out)` so runtime lookup adapts cleanly to Unity/NGUI formatting differences without duplicating keys in JSON:

1. **Exact path lookup (`uiPaths_[path]`):** Exact `origJp`, then normalized `\r\n -> \n`, then empty-key `""` override (existing contract).
2. **Global `"*"` lookup (`uiPaths_["*"]`):** Attempt in strict cheap-to-fallback order:
   - **Step A (Fast O(1) exact):** Raw `origJp`.
   - **Step B (Newline & whitespace normalization):** Normalize `\r\n`/`\r` → `\n`. If leading/trailing ASCII/fullwidth whitespace exists (` `, `\t`, `\n`, `\u3000`), try looking up the trimmed core and **re-attach the original leading/trailing whitespace** on hit (matches `IgnoreWhitespaceInDialogue=True` and fixes keys like ` 全段階合計[-]`).
   - **Step C (Outer NGUI color-tag peel & re-wrap):** If `origJp` is wrapped in `[RRGGBB]...[-]` or `[RRGGBB,RRGGBB]...[-]` (single outer pair) and Steps A–B missed, strip the outer color tag, look up the inner text (exact/trimmed), and **re-wrap the translated result with the exact original color prefix + `[-]`** (using `InheritColorTag`-style logic, avoiding double-wrapping if the translation already carries its own color tag).
   - **Step D (Ruby/dot strip fallback):** If `origJp` contains `[rub:` or `[dot]`, try `StripRubyAndTags(origJp)` against `"*"` (with optional stripped index or fallback).
3. **Unified fallback chain in `EvaluateLabelText` (`ui_hook.cpp`):**
   - `TranslateUIPath` (exact path → `"*"` with normalization/tag-peel) → `TranslateConstText` (if `constTextId != 0`) → `mod_ui_regex` (with recursive `sr:` capture translation) → `TranslateStoryFallback` (for remaining `story.json` entries).
   - Keep `PartsMonsterDetailTextPlate/.../DetailLabel` isolation intact so `mod_monster_detail` remains untouched.

### 3.4 Compiler + Runtime: Real XUnity `sr:` Recursive Captures & Expanded Safe Regex (`dynamic.py`, `mod_ui_regex.{h,cpp}`)

1. **Real `sr:` Splitter Semantics in `mod_ui_regex.cpp`:**
   - Pass a lightweight lookup callback (`std::function<bool(std::string_view, std::string&)>` or pointer to `TranslationStore`) into `UiRegex::Translate`.
   - When a rule has `is_splitter == true` (`sr:`) and captures `$1..$N`:
     - For each captured group value containing Japanese (`utf::ContainsJapanese(val)`), attempt dictionary lookup (`TranslateUIPath("*", val)` → `TranslateStoryFallback(val)` → optionally 1 recursive `UiRegex` pass with `depth < 2` and shared work budget).
     - If a capture translates cleanly (passing placeholder/brace safety), substitute the translated capture; otherwise keep the original capture.
   - This immediately unlocks character names, variant suffixes, dungeon names, item names, and element names inside dynamic sentences (`「ペコリーヌ」のEX装備` → `Ex Equipment of "Pecorine"`, `エリア「...」に挑戦しますか？`, etc.).
2. **Bounded Safe Expansion of `dynamic.py` + `mod_ui_regex.cpp`:**
   - Audit all `r:` and `sr:` rules across all 81 files in `PriconneRe-TL@89d714ca` and emit `ui_regex_audit` in `build-report.json` (`total_parsed`, `compiled_count`, `dropped_count`, and grouped drop reasons + top examples).
   - Extend the linear/budgeted engine safely (preserving O(budget) anti-ReDoS guarantees):
     - **UTF-16 codepoint class/range captures** (e.g. `[べ-ヺー＆＝]`, `[べ-・ー＆ ]`, `[0-9A-F,]`) using a dedicated `u:` kind prefix (e.g. `u:<codepoint_ranges_and_chars>`) so **older runtimes safely ignore those rules** without byte-level false matches!
     - **Bounded `{m,n}` repeat counts** (e.g., `{2,11}`, `{6,13}`) stored explicitly as `[min, max]` (or compact repeat string) with strict upper cap (e.g. `max <= 64`).
     - **Optional capture/literal groups** like `(（.+）)?` or `(\[[0-9A-F]{6}\])?` via bounded compile-time expansion (capped at `<= 8` variants per rule, same as `(?:A|B)`).
     - **Safe `.+` / `.+?` / `[\S\s]+`** when anchored (`^...$`) with a mandatory `>= 2`-char literal prefilter (or safe anchored 1-char CJK + literal suffix).
   - **Backwards compatibility:** Keep `schema_version: 1` and verify that older `liberis.so` binaries ignore any rule carrying newer capture kinds (`u:`, `{m,n}`) rather than failing `UiRegex::Load()` on the entire file. (If `validator.py` or older readers reject any new JSON field inside `ui_regex.json`, verify exact parser behavior first and gate safely.)

---

## 4. Target Files

- **Compiler (`compiler/eris_compiler/`):**
  - `xunity_parser.py` — Unified folder-agnostic corpus with deterministic Tier 1–5 precedence, conflict diagnostics, and quote/whitespace cleanup.
  - `builders/ui_and_const.py` — Remove `matched_const_jp` pruning and `SHARED_UI_LABELS` hack; emit complete deduplicated `ui_paths.json["*"]`.
  - `builders/stories.py` — Deduplicate `story.json` strictly against `ui_paths.json["*"]` (zero RAM duplication, zero dead zones).
  - `builders/dynamic.py` — Expand safe `r:`/`sr:` compilation (UTF-16 ranges, `{m,n}`, optional groups) + `ui_regex_audit` report metrics.
  - `packager.py` & `validator.py` — Surface text-coverage & conflict/regex audit stats in `build-report.json` and validate contracts.
- **Runtime (`runtime/src/`):**
  - `data/translation_store.{h,cpp}` — Normalization, whitespace-preserving trim, outer NGUI color-tag peel/re-wrap, and ruby-strip fallback in `TranslateUIPath`.
  - `modules/mod_ui_regex.{h,cpp}` — Recursive `sr:` capture translation (depth-capped + shared budget), UTF-16 range matching, and bounded `{m,n}` quantifiers.
  - `hooks/ui_hook.cpp` — Wire dictionary lookup callback into `UiRegex::Translate` and ensure clean fallback order.
- **Tests:**
  - `compiler/tests/test_xunity_ui_and_credits.py`, `compiler/tests/test_phase4c.py`, `compiler/tests/test_story_and_textures.py` — Tiered precedence, `キャンセル=Cancel` & `閉じる=Close` without `SHARED_UI_LABELS`, zero duplication between `ui_paths.json["*"]` and `story.json`, `r:`/`sr:` compilation & audit metrics.
  - `runtime/tests/test_translation_store.cpp`, `runtime/tests/test_phase4c.cpp` — Whitespace/color-tag/ruby lookup in `TranslateUIPath`, recursive `sr:` capture translation (`「ペコリーヌ」のEX装備` → `Ex Equipment of "Pecorine"`), UTF-16 range captures, `{m,n}` bounds, and legacy-reader safety.

---

## 5. Verification Gates

1. **Automated Unit Tests:**
   - `pytest compiler/tests -v`
   - CTest (`test_translation_store`, `test_phase4c`, `test_utf_and_text`, `test_monster_detail`) with Debug build.
2. **Real Corpus Build & Measurement (`PriconneRe-TL@89d714ca`):**
   - Run `eris-compile build` + `eris-compile validate-pack` against `PriconneRe-TL@89d714ca`.
   - Record before-vs-after numbers from `build-report.json`:
     - `ui_path_entries`, `const_text`, `story_dict` counts and zero overlap between `ui_paths["*"]` and `story.json`.
     - File sizes of `ui_paths.json`, `story.json`, `ui_regex.json`, and `core.zip` (confirm mobile-safe RAM & archive footprint).
     - `ui_regex` before-vs-after compiled count vs dropped count across the 81 regex files.
     - Explicit spot checks: `キャンセル=Cancel`, `閉じる=Close`, `オープニング=Opening`, `一括ダウンロード=Download All`, `データ修復=Data Repair`, `お問い合わせ=Contact Us`, `■ご注意■` credit preserved, 6 kana collation IDs excluded.
3. **Live Android Verification (MuMu `#0`):**
   - Opening Screen menu (`Cancel`, `Download All`, `Contact Us`, `Data Repair`, `Data Link`, `Menu`), colored UI dialogs (`[3C404E]...[-]`), EX Equipment / Dungeon / Story unlock dynamic `sr:` labels, and zero regressions on Monster Details or Story playback.
