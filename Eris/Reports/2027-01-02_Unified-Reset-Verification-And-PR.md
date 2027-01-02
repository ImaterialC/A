# Eris Android — Unified Reset Verification & PR Report

- **Date:** 2027-01-02 (WIB)
- **PR:** https://github.com/ImaterialC/Eris/pull/39 (`fix/v330-unified-font-layout-reset` → `main`)
- **Head SHA:** `999926aa96e1888d4c76ebc38b010c95fbe8e3a6`
- **Base SHA:** `e4d214851fd5367f2d795b33c1e297399e405760` (`origin/main`)
- **Plan / Handoff:** `7edcc94e2c470fac460f51fdc0d0a9d52e7146e6` / `36ad063983d5b025a839c1f64eaa17f82b01b80c`
- **Unrelated file check:** `docs/README.md` preserved untouched and unstaged.

---

## Staged & Committed Files (8 Exact Paths)
- Source (5):
  - `runtime/src/core/utf.h`
  - `runtime/src/core/utf.cpp`
  - `runtime/src/hooks/ui_hook.cpp`
  - `runtime/src/hooks/monster_probe.cpp`
  - `compiler/eris_compiler/builders/composite_font.py`
- Extended Tests (3):
  - `runtime/tests/test_utf_and_text.cpp` (asserts `ContainsJapanese` excludes `【CHAIN】`/`『Title』`/`・`/`\u3000` and matches Hiragana/Katakana/Halfwidth Katakana/CJK Ext A)
  - `runtime/tests/test_skill_detail.cpp` (asserts `skill::Wrap` wraps English text containing `【CHAIN】` on word boundaries without mid-word breaks)
  - `compiler/tests/test_unityfs_and_assets.py` (asserts calibrated `U+25BA` satisfies `0.80 <= w/h <= 1.15` and `0.60 <= h/cap <= 0.78`)

`git diff --check` passed cleanly on all 8 files.

---

## Verification Results

### 1. Compiler Pytest & Gated OFL Composite Test
- `python -B -X utf8 -m pytest tests -q -p no:cacheprovider --tb=short`: **`49 passed, 2 skipped in 7.26s`**
- `tests/test_unityfs_and_assets.py::test_composite_font_build_from_pinned_donors` (with flat temp copies of cached OFL donors, deleted after run): **`1 passed in 5.14s`**

### 2. Real-Corpus OFL Build & Pack Validation
- Output dir: `D:\Eris-Artifacts\v330-unified-reset-smoke\ofl`
- Pre-staged font dir for MuMu #0 QA: `D:\Eris-Artifacts\v330-unified-reset-smoke\composite-v1\`
- Build (`--master-db D:\Eris-Artifacts\phase4c-full-qa\cache\master_jp.db`):
  - `[OK] Built pack 'imaterialc-priconne-en' v2027.01.02+local (master=188388, const=0, ui=135814, stories=2620, story_dict=124120, fonts=2, bundles=345, tex2d=16834)`
- `validate-pack --verify-font-objects`:
  - **`[PASS] Pack validation succeeded`**

### 3. Rebuilt `composite-v1` Bundle Digests & `U+25BA` Metrics

| File | Bytes | SHA-256 | `U+25BA` Glyph | `w × h` | `w/h` | `h/cap` (`cap=705`) | `adv` | `lsb` |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: |
| `font_base.unity3d` | `2026390` | `cfe62b249f28c598da8a7e88cf4a3a0b89980fc54d4203c5aae434249d8121f9` | `sym_u25BA_cal` | `455 × 479` | `0.9499` | `0.6794` | `617` | `81` |
| `font_nunitoextrabold.unity3d` | `348019` | `80815643f0b26f0428400dfe58f5ba7d3a4db3cfee927043c3464dba55aff68d` | `sym_u25BA_cal` | `455 × 479` | `0.9499` | `0.6794` | `623` | `84` |
| `coverage.json` | `58716` | `802d919c1e48a380ac4a95984bff147be52953bad16553c4b26cb416c94ca916` | — | — | — | — | — | — |

### 4. MasterDB Isolation Check (`master.json`)
- `skill_action`: 1 row, cols=`['20']` (**col `19` absent**)
- `labyrinth_skill_action_replace`: absent from `master.json` (**col `19` absent**)
- `unit_enemy_data`: 2484 rows, cols=`['1', '12']` (**col `12` intact**)

---

## Deferred / Next
- Hosted GitHub Actions `Runtime CI` owns C++17 host CTest (including the 2 newly extended C++ tests) and Android NDK ARM64/x86_64 `.so`/APK builds. Zero CI polling was performed here.
- Live MuMu #0 Android 15 QA waits for CI-built ARM64 `liberis.so`/APK + the pre-staged bundles in `D:\Eris-Artifacts\v330-unified-reset-smoke\composite-v1\`.
