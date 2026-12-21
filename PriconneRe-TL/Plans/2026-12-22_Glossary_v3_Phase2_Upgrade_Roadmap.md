# Canonical Glossary v3 — Phase 2 Triage & Batched Upgrade Roadmap

- **Date:** 2026-12-22
- **Role:** Lead Web AI (`task-delegator` / `agent-delegator` / `web-ai`)
- **Pinned Phase 1 Audit:** [2026-12-22_Glossary_v3_Phase1_Audit.md](https://github.com/ImaterialC/A/blob/b2e84ded251295419a96516f31644ed738d5bf7d/PriconneRe-TL/Reports/2026-12-22_Glossary_v3_Phase1_Audit.md) (`b2e84ded`)
- **Target Repo Baseline:** `ImaterialC/PriconneRe-TL` (`master` @ `02d224adec8900d6fce7840e304c20439d6e0df9`, `glossary.json` blob `a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b`)
- **Unmerged Data Candidate:** `4c47d723c25014b7df3ca2fbd90df7679500b4c2` (`feat/glossary-v3-ballot-h-and-voices-wave1`, **data-only** — excluding `glossary_placeholder.py` multiline ruby change per Issue #113 Lock D)

---

## 1. Phase 1 Verified Conclusions

1. **Zero DB Drift:** `master_cdb_derived.db` (`unit_data`: 465 rows, `unit_profile`: 362 rows) has **0 missing** playable base names, seasonal/alter variants, guilds, `unit_overrides` (2), `non_playable_units` (12), or stale `db_ref` IDs against `02d224ad`.
2. **Dirty Local Worktree Mystery Solved:** Local `docs/glossary/glossary.json` (`d8f9b5a6`) differs from `02d224ad` by **only 1 valid addition**: `db_ref.unit_ids = [110601, 116001, 123101, 131001]` on entry `1108` (Maho). Passes all validators (`exit 0`).
3. **Unmerged `4c47d723` Data Payload Passes All Post-GCV3-04/05 Gates:**
   - `validate_glossary.py --require-schema --require-supported-data-checks --db`: **PASS (`exit 0`)** — `403 entries, 42 voices, 10 honorific slots, DB checked`.
   - `validate_glossary_history.py --base 02d224ad --candidate 4c47d723`: **PASS (`exit 0`)** — 0 errors, 15 review-only findings (`voice_id` links on `1004`–`1011`, `1014`–`1017`, `1020`, `1022`, `1023`).
   - `non_playable_units["427101"]` (`Skull Father (Summer)` -> entry `1139`) is verified against DB.
   - **Hard exclusion:** Do NOT port `4c47d723`'s `tools/glossary/glossary_placeholder.py` edit; `v3-reference-1` remains frozen per Issue #113 Lock D.

---

## 2. Four-Batch Execution Roadmap

### Batch 1 — Data-Only Reconciliation & Clarity Pass (Ready for Owner GO)
**Scope (`docs/glossary/glossary.json` only, zero engine/schema changes):**
- Merge verified data payload from `4c47d723`:
  - **Ballot H (+55 entries):** `1158`–`1176` (19 characters), `2089`–`2096` (8 nicknames), `4016`–`4043` (28 lore/world terms).
  - **Wave 1 `character_voices` (+15 profiles):** `quria`, `riri`, `wurm`, `lului`, `kanon`, `kururu`, `tia`, `nebbia`, `ho_oh`, `lou`, `naana`, `erika`, `liza`, `vikala`, `sheffy` (with DB-checked `exclude_unit_ids` review).
  - **Expanded `avoid` lists** on `3020`, `3023`, `4003`, `4004`, `5029`.
  - **`non_playable_units["427101"]`:** `Skull Father` -> `Skull Father (Summer)`.
- Include the valid local worktree addition: `db_ref.unit_ids = [110601, 116001, 123101, 131001]` on `1108` (Maho).
- **Clarity upgrade in the same pass:** Add concise disambiguation `notes` to the 10 `context_gated` entries currently missing `notes` (`1108`, `1130`, `2033`, `1160`, `1169`, `1173`, `1174`, `2093`, `2094`, `2095`) and key `prompt_only` Ballot H entries where context/disambiguation matters.

### Batch 2 — Corpus-Verified `self_ref_style` Backfill + Wave 2 `character_voices`
**Why high-impact:** Under `v3-safe-external-1` / `misora-gloss01-1`, omitting `self_ref_style` causes a `soft_flag` whenever a speaker's self-reference is dropped. Meanwhile, 15+ major characters with 2,200–5,100 dialogue lines still lack `character_voices`.
- **`self_ref_style` refinement (anti-false-`mixed`):** Mechanical self-name counts in Phase 1 flagged almost everyone as `mixed` because characters occasionally introduce themselves by name (<3% of lines). Re-adjudicate using clear thresholds + spot-checks:
  - Strong `third_person_name` candidates: `1015 Lou` (8 vs 146), `1016 Naana` (22 vs 200), `1059 Iroha` (19 vs 178), `1112 Misogi` (34 vs 475), `1129 Ram` (16 vs 175), `1133 Luna` (4 vs 124), `1134 Rem` (13 vs 234), `1137 Vampy` (12 vs 342), `1148 Kuuka` (3 vs 106).
  - Genuine `mixed` candidates: `1044 Akari` (107 vs 454), `1009 Kururu` (170 vs 52), `1024 Lima` (475 vs 170), `1005 Riri`, `1058 Inori`, etc.
  - Clear `first_person` majority (e.g., Kyaru 1635 vs 24, Pecorine 2013 vs 72, Kokkoro 2041 vs 50, Yui 853 vs 9, etc.) -> explicitly set `first_person` where corpus-verified.
- **Wave 2 `character_voices` (+15 highest-volume playable characters):**
  1. `1025 Ameth` (5,100 lines)
  2. `1040 Rei` (4,091)
  3. `1123 Yui` (4,073)
  4. `1078 Saren` (3,866)
  5. `1100 Hiyori` (3,581)
  6. `1058 Inori` (3,245)
  7. `1043 Aoi` (3,164)
  8. `1098 Nozomi` (2,858)
  9. `1079 Shiori` (2,815)
  10. `1113 Misora` (2,694)
  11. `1104 Homare` (2,618)
  12. `1091 Tsumugi` (2,594)
  13. `1068 Kaya` (2,555)
  14. `1084 Jun` (2,454)
  15. `1106 Matsuri` (2,334)
  *(Drafted directly from `ImaterialC/A/Glossary/` and Google Drive story/LipSync scripts by Lead Web AI, verified via validator + tests.)*

### Batch 3 — Ballot I (New Recurring NPCs, Real-World Names & Core Lore Terms) + Targeted `jp_exclude` Audit
**High-value unmapped candidates surfaced in Phase 1 (for Owner Ballot):**
- **Recurring speakers/real-world names:** `オクトー` (Octo, 825 lines / 22 files), `こころ` (Kokoro, 600 lines / 25 files), `希留耶` (Kiruya, 739 lines / 20 files), plus review of other recurring NPCs (e.g., `ゴウシン`, `グルーヌイ`, `ヴォルガーノ`, `デュラン`, `ミーア`, `ポポおじいさん`).
- **Core world/lore terms (`prompt_only`):** `レジェンドオブアストルム` (38 files), `ミネルヴァの懲役` (29 files), `再構築` (24 files), `記憶の欠片` (21 files), `動物苑` (19 files), `ギルド管理協会` (16 files), `認識の修正` (13 files), `基創錬成` (10 files), `象牙の塔` (10 files), `黄泉の食卓` (10 files), `深い庭` (8 files), `隻眼の悪魔` (8 files), `グランドリームパーク` (110 hits / 7 files).
- **Targeted `jp_exclude` false-positive scan:** Run a focused substring-collision check specifically for short `auto` surfaces embedded inside non-name Japanese/UI words in `ConstText/`, `UIText/`, and story text (filtering out genuine character mentions).
- **Gender-status review:** Check corpus dialogue for `1161 Chiron`, `1166 HaniHani-chan`, `1172 Sharkskin Fangmurai`, `2021 Onigiri-chan` before changing any `unverified` label.

### Batch 4 — Optional Tooling / Contract Documentation Clarifications
Only if concrete ambiguities emerge during Batches 1–3 (preserving Contract Revision 1 and frozen `v3-reference-1` semantics).
