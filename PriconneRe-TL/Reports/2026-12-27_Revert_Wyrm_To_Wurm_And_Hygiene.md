# Wyrm to Wurm Revert and Hygiene Report

**Status: COMPLETE (local working tree, uncommitted in `ImaterialC/PriconneRe-TL`).**

Reverts the character rename from `PR #128` (`663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79`, see [2026-12-22_Rename_Wurm_Wyrm_Riri_Lily.md](2026-12-22_Rename_Wurm_Wyrm_Riri_Lily.md)) specifically for **`Wyrm` → `Wurm`** (`ヴルム` / `撫瑠無`), preserving `Riri` → `Lily`, non-character dragon/lore terms, and the `PriconneTLFixup.dll` search-alias contract.

## Context

- **Source repo:** `ImaterialC/PriconneRe-TL`
- **Branch / base commit:** `master` @ `093d66d40fa84049bc32a03f54d284519525586a`
- **Glossary schema:** Canonical Glossary v4 (multi-file via `docs/glossary/manifest.json`; legacy `docs/glossary/glossary.json` is retired)
- **Pre-existing dirty files untouched:** `src/BepInEx/Translation/en/RedirectedResources/storydata_5222000.unity3d`, `src/BepInEx/Translation/en/Text/Event/104/Happy Team M.I.C. Event.txt`

## Changes Applied (80 files)

### 1. Canonical Glossary v4 & Scripts
- `docs/glossary/characters.json`:
  - Entry `1006` (`ヴルム`): `en` `"Wyrm"` → `"Wurm"`, `avoid` `["Wurm"]` → `["Wyrm"]` (`voice.key` remains `"wurm"`).
  - Entry `1053` (`アルシャト`): `voice.tl_guidance` `"Wyrm-chan♡"` → `"Wurm-chan♡"`.
- `docs/glossary/nicknames.json`:
  - Entry `2051` (`騎士のひと`): `notes` `"The Wyrm bond-file speaker remains unconfirmed."` → `"The Wurm bond-file speaker remains unconfirmed."`.
- `docs/glossary/rules.json`:
  - `meta.updated_at` `"2026-12-22"` → `"2026-12-27"`.
  - Protected alias rule (line 66) preserving legacy token `Wyrm` for IL-verified `PriconneTLFixup.dll` was **kept intact**.
- `.github/scripts/character_birthdays.psd1`:
  - Line 31: `Name = 'Wyrm'` → `Name = 'Wurm'` (`# ヴルム`).

### 2. Unit Name Search-Alias Contract
- `src/BepInEx/Translation/en/Other/unit_names.txt`:
  - Line 93: `ヴルム=Wyrm;Wurm` → `ヴルム=Wurm;Wyrm`
  - Line 674: `ヴルム（ヴァルムドラッヘ）=Wyrm(Warmdrache);Wurm(Warmdrache);WWyrm;WWurm` → `ヴルム（ヴァルムドラッヘ）=Wurm(Warmdrache);Wyrm(Warmdrache);WWurm;WWyrm`
  - `Wurm` is primary; `Wyrm`/`WWyrm` remain as backward-compatible search aliases.

### 3. Translation Text (`src/BepInEx/Translation/en/Text/` — 75 files, 471 lines)
- **447 lines** with `ヴルム` on LHS: token-safe RHS replacement (`Wyrm`/`WYRM`/`\nWyrm` → `Wurm`/`WURM`/`\nWurm`).
- **20 allowlisted character lines** without `ヴルム` on LHS:
  - Kanji `撫瑠無` (12 lines across `Wyrm.txt`, `WarmdracheWyrm.txt`, `2025 birthday/LindBDay.txt`, `2026 BirthDay/LindBDay.txt`), including `WYRMMMMMMMM...?!` → `WURMMMMMMMM...?!`
  - Stutter `ヴル、ム` (`AlshatTemptationPart2.txt:358`, `WarmdracheWyrm.txt:16`)
  - EN-only headings/speaker labels (`WarmdracheWyrm.txt:1`, `2025 birthday/WyrmBDay.txt:1`, `2026 BirthDay/WyrmBDay.txt:1`, `EndVisionCharacterDialogue.txt:336`)
  - Plural context `リンドたち` / `ヨリたち` (`FallingIntoAVisionCh4toSubL.txt:85`, `Episode 11.txt:285`)
- **4 hygiene fixes**:
  - `Text/Item/Equipment.txt:189`: `Supreme LightWurm Sword` → `Supreme Lightwyrm Sword`
  - `Text/Item/Equipment.txt:291`: `Wyrmswarth Pendant` → `Wyrmswrath Pendant`
  - `Text/Item/Equipment.txt:294`: `ScarletWurm's Flame Ring` → `Scarletwyrm's Flame Ring`
  - `Text/Story/Character/Wurm/Wyrm.txt:454`: `called herself Naderuna` → `called herself Wurm`

## Verification Results

| Gate | Result | Output / Notes |
|---|---|---|
| `python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db Glossary/master_cdb_derived.db` | PASS | `Validation PASSED: 442 entries, 167 voices, 10 honorific slots, DB checked (master_cdb_derived.db).` |
| `python -m unittest discover -s tools/glossary` | PASS | `Ran 89 tests in 5.014s` / `OK (skipped=1)` |
| `python -m unittest discover -s .github/scripts` | PASS | `Ran 22 tests in 2.727s` / `OK` |
| Diff invariant check (75 modified `.txt` files) | PASS | `0` LHS changes, `0` `\n` count diffs, `0` tag/placeholder diffs, `0` `%3D` diffs, `0` `=` count diffs |
| Hygiene leak scan (`LightWurm\|ScarletWurm\|Wyrmswarth\|Naderuna`) | PASS | `0` hits |
| Residual `wyrm` scan in `Text/` | PASS | `25` lines remaining — all non-character dragon/lore/equipment terms (`Jadewyrm`, `Wyrmling`, `fledgling wyrm`, `greatwyrm`, `Lightwyrm`, `lightwyrm`, `Scarletwyrm`, `Wyrmswrath`, `Wyrmsight`) |
| `.agent/scripts/validate_xunity.py --git-head` (74 modified `Text/` files) | 27 PASS / 47 FAIL (pre-existing) | Flagged lines are pre-existing `r:`/`sr:` regex entries, `=== ... ===` headers, and non-mapping speaker labels — none on lines modified by this change. |

## Intentionally Preserved / Pending Follow-ups

- **Preserved:** `Flexivurm` (`Title.txt:429`, `Emblems.txt:988`); all 25 non-character dragon/lore/equipment lines; `Wyrm`/`WWyrm` search aliases in `Other/unit_names.txt`; existing file and directory names (`Wyrm.txt`, `WarmdracheWyrm.txt`, `WyrmBDay.txt`, `Wyrm_127801.txt`, `Wyrm (Warmdrache)_140501.txt`).
- **Pending follow-ups (separate tasks):**
  - Register `撫瑠無` as a `real_world_given_name` alias linked to entity `1006` in `docs/glossary/characters.json` if desired.
  - Update stale `.agent/` guide/rule/skill references from retired `docs/glossary/glossary.json` to v4 (`docs/glossary/manifest.json`).
  - Commit/PR the working-tree changes in `ImaterialC/PriconneRe-TL` when owner is ready.
  - Note: `PriconneRe-TL/Reports/2026-12-22_Rename_Wurm_Wyrm_Riri_Lily.md` remains intact as historical record; future consumer handoffs (`Mimi`/`Misora`) should note that ID `1006` reverted to `Wurm`.
