# Notice to Leave-it-to-Mimi — Canonical Glossary v4 Persona & Cross-Domain Expansion

- **Date:** `2026-12-30`
- **Source Repo:** `ImaterialC/PriconneRe-TL` (`docs/glossary/`, `meta.updated_at: 2026-12-30`)
- **Master Report:** [2026-12-30_Glossary_v4_Persona_Expansion_Complete.md](../../PriconneRe-TL/Reports/2026-12-30_Glossary_v4_Persona_Expansion_Complete.md)
- **Wire Compatibility:** **100% Backwards-Compatible (Zero Breaking Changes)**

---

## What Changed

1. **All 261 Speaking Canonical Solo Characters Upgraded to Grade-A Personas (`216 → 261` voices):**
   - `130/130` solo playables, `35/35` speaking non-playable main cast/antagonists, and `96/96` named speaking NPCs (`+45` newly voiced NPCs across Sessions 6B + 7).
   - Every voice now uses **Strategy A (Front-Loaded Rich Persona)**:
     - `tone`: `115–165c` (opening clause `≤ 100c`) capturing emotional cadence, register, and dual-mode shifts.
     - `tl_guidance`: `220–350c` with concrete EN translation rules, explicit `Avoid:` anti-patterns, and **2 contrasting curly-quoted `“...”` audition examples**.
     - All `first_person_jp` (`1–4`) and `speech_markers_jp` (`6–8`) corpus-verified (`>0` hits in `D:\A\Glossary\`), with all previous regex-substring pronoun corruptions (`余`, `うち`, `わし`, `オラ`) purged.
2. **Cross-Domain Ballot-K Additions (`816 → 835` active entries):**
   - **Characters (`1368–1376`):** `Sumika` (`澄花`) / `Sumika Yukisame` (`幸雨澄花`), `Masaki Kuramazaki` (`狂真咲真軌`) / `Masaki` (`真軌`, alias of `1185`), `Yakumo Kurotsuchi` (`黒土夜雲`) / `Yakumo` (`夜雲`, alias of `1051` Arachne), `Friendbot X` (`なかよしＸ`), `Agent V` (`エージェントV`), `Agent Q` (`エージェントQ`).
   - **Terms (`4251–4256` + `4055` alias):** `Amalgam Trading` (`アマルガム貿易`), `Eternal Society` (`エターナル・ソサエティ`), `Foggy, the Great Evoker Spirit` (`記憶の大精霊フォギー` / `フォギー`), `Black Wind Spirit` (`黒い風の精` / `黒い風の精霊`), `Ueki-chan` (`うえきちゃん`), `Toy King Jr.` (`トイキングJr.`), and alias `隻眼の悪魔（ワンアイドデビル）` on `4055`.
   - **Nicknames (`2112–2115` + `2008` hardening):** `Dark Onee-chan` (`闇のお姉ちゃん`), `Chosu~` (`ちょす` / `ちょっす`), `Moni-kawa` (`もにカワ`), `Thou` (`お前さま`); added `"whiz-boy"` / `"Whiz-boy"` to `avoid` on `[2008]` `Hide-sai` (`ヒデサイ`).

## Action Needed in `Leave-it-to-Mimi`

- **Required:** None for schema/wire compatibility — `tools/glossary/worker.py` and the projected v3 view (`calls_yuuki`, `tone`, `tl_guidance`) are unchanged.
- **Recommended:** Pull the updated `docs/glossary/` snapshot once committed in `ImaterialC/PriconneRe-TL` so Mimi's translation prompts immediately benefit from all 261 Grade-A personas and Ballot-K entries. Notice `tl_guidance` now averages ~280–340 chars (with `Avoid:` + 2 audition quotes), which Mimi already passes through untruncated.
