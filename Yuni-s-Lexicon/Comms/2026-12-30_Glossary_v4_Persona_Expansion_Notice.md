# Notice to Yuni-s-Lexicon — Canonical Glossary v4 Persona & Cross-Domain Expansion

- **Date:** `2026-12-30`
- **Source Repo:** `ImaterialC/PriconneRe-TL` (`docs/glossary/`, `meta.updated_at: 2026-12-30`)
- **Master Report:** [2026-12-30_Glossary_v4_Persona_Expansion_Complete.md](../../PriconneRe-TL/Reports/2026-12-30_Glossary_v4_Persona_Expansion_Complete.md)
- **Schema Compatibility:** **100% Backwards-Compatible (`glossary.schema.json` v3 closed projection intact)**

---

## Summary of Upstream Updates

1. **Character Voice Database Expanded & Standardized (`216 → 261` voices):**
   - `100%` of speaking canonical solo characters (`130` playables, `35` non-playable main cast/antagonists, `96` named NPCs) now carry corpus-verified **Strategy A** voice profiles (`first_person_jp`, `calls_yuuki`, `speech_markers_jp`, `tone`, `tl_guidance` with `Avoid:` guardrails and 2 contrasting `“...”` audition quotes).
   - Fixed `[1185]` Masaki's canon voice profile and purged all legacy regex-mined pronoun corruptions across NPC entries.
2. **New Ballot-K Entries (`816 → 835` active entries, `885` indexed JP surfaces):**
   - `characters.json`: `1368` Sumika (`澄花`), `1369` Sumika Yukisame (`幸雨澄花`), `1370` Masaki Kuramazaki (`狂真咲真軌`), `1371` Masaki (`真軌`), `1372` Yakumo Kurotsuchi (`黒土夜雲`), `1373` Yakumo (`夜雲`), `1374` Friendbot X (`なかよしＸ`), `1375` Agent V (`エージェントV`), `1376` Agent Q (`エージェントQ`).
   - `terms.json`: `4055` alias `隻眼の悪魔（ワンアイドデビル）`, `4251` Amalgam Trading (`アマルガム貿易`), `4252` Eternal Society (`エターナル・ソサエティ`), `4253` Foggy, the Great Evoker Spirit (`記憶の大精霊フォギー` / `フォギー`), `4254` Black Wind Spirit (`黒い風の精` / `黒い風の精霊`), `4255` Ueki-chan (`うえきちゃん`), `4256` Toy King Jr. (`トイキングJr.`).
   - `nicknames.json`: `2008` Hide-sai (`ヒデサイ`) updated with `avoid: ["Hidesai", "whiz-boy", "Whiz-boy"]`, `2042` Kishi-dono annotated with `騎士殿や`, `2112` Dark Onee-chan (`闇のお姉ちゃん`), `2113` Chosu~ (`ちょす`), `2114` Moni-kawa (`もにカワ`), `2115` Thou (`お前さま`).
3. **Published ID Continuity Verified:** `validate_glossary_history.py` passed with `0` errors (`42` expected review notices for newly added `voice_id` links + `4055` alias).

## Action Needed in `Yuni-s-Lexicon`
- Re-sync / re-index from `ImaterialC/PriconneRe-TL/docs/glossary/` once committed upstream. No schema migration or parser changes are required.
