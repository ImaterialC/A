# Story run 20261230-caef09a54e · b01 — Translation QA (Agy Helium High)

- Scope: `exchange/20261230-caef09a54e/b01` — 112 episodes, 38 nested segments (w01–w38), 13,427 slots, saved=13427 / held=0 / isolated=0.
- Context use at end of run: 99.3K of 512K (19%), no compaction → no quality drop from context truncation.
- Method: automated scan of every packet/result pair (masks, 【】, JP leftovers, breaks, notes, persona self-reference, glossary at slot and box level, length outliers, variant spread), plus manual reading of ~250 lines across 10 episodes. Scripts lived in scratch only; the job folder was not modified.

## Verdict
**High quality, ready for install after 3 manual fixes.** Structure is clean everywhere, persona compliance is near perfect, and the English reads naturally. Remaining issues are a few one-line semantic slips, not systemic problems.

| Check | Result |
|---|---|
| Empty slots / untranslated / identical copies | 0 / 0 / 0 |
| `[[G_…]]` and `{0}` mask counts | 0 mismatches (13,427 slots) |
| New breaks, `<br>`, TL notes | 0 |
| JP left in output | 1: ruby base `[rub:モニター]` kept verbatim (allowed by the rule) |
| 【】 count mismatch | 22, all from moving words across slots within one box. The brackets are kept and never turned into `[...]` |
| Third-person persona (Misogi / Miyako / Akari) | 0 / 643, 0 / 649, 0 / 878 slots with a stray "I/me/my". Hiragana variants (みそぎ, 宮子, あかり) are also consistent; the only exception is @186 below |
| Glossary misses (whole box) | 8. Real ones: 1. False positives: 4 (善 in 善哉/改善 matched "Zen"). Acceptable: 3 (Annerose's surname comes from a mask) |
| Avoid list (Landsol, Big Bro, …) | 0 hits |

## Defects to fix (manual)
| Episode @line | Source | Current | Issue | Suggested |
|---|---|---|---|---|
| 1004011 @186 | そうだ！ | Oh, I know! Wait—no! | Invented "Wait—no!" and a first-person "I" from a third-person speaker. The agent flagged this itself but saved it anyway | `Oh, right!` / `Ooh, got it!` |
| 1006011 @106–107 | お兄ちゃんと一緒に特訓した／サックスの音に乗せて、 | So carried on the sound of the saxophone / we practiced together, | Drops **Onii-chan** (a required form of address) and the syntax is broken | `On the saxophone Onii-chan / and Akari practiced together,` |
| 0000373 @2–3 | 新たに現れた／強力な魔物に… | you can challenge the newly / appeared powerful monster. | Stiff phrasing | `you can challenge the powerful / monster that just appeared.` |

## Minor / style (optional)
- **Ellipsis style is mixed:** 1,900 slots use `...` and 125 use `…`. If the house style requires one form, normalize it in a post-process.
- **Trailing spaces:** lines whose source ends in a full-width space sometimes end with a half-width space (e.g. 1008010 @203). This is harmless if the installer trims.
- **Variant spread:** recurring short lines (ふふっ、, もしかして、, ありがとうございます。) and roars get different renderings. Most of this is fine because it follows the context and the words moved across slots.
- **Pronoun avoidance:** to keep Miyako in third person, the agent sometimes drops the subject ("Gonna poke and check.", "Just imagining it!"). This is valid but a little choppy.
- **Nephi-Nela:** the glossary's capital "Thou" mid-sentence ("That Thou mayest…") reads oddly. Consider lowercase "thou" in the glossary.
- **Glossary entries:** "Zen" (善) causes false-positive matches, and "Yabai desu ne☆ / That's crazy, isn't it☆" is a two-option entry whose first option the agent picked correctly. Both need cleanup in the glossary itself.

## Strengths observed
- English flows naturally across the source's 1–N fragments, with subject and object reordered within a box. This is the main source of the 【】 and glossary "misses" above, and it is correct behavior in hybrid mode.
- Each voice stays distinct: Kokkoro is formal ("allow me to handle this"), Kyaru is blunt ("you Ditzorine!"), Pecorine is chipper (☆/♪), Annerose speaks with noble courtesy, Matsuri drops ッス into casual English, and Nephi-Nela sounds archaic.
- Stutters (`R-`, `I-It`), ♪/☆/～ and kid speech are preserved.

## Unverified
- Rendering inside the game (line width, ruby display) was not checked.
- Lines were judged only in the context of their packet. There was no cross-check against other batches (b02–b84) for consistency between batches.

## Addendum — manual fixes applied (2026-12-31)
Edited `results/<id>.json` together with the matching `.ckpt_<id>.json` `t` entries. Every value was validated with the worker's `_preview` / `check_line` / `_collapse`. Backups are kept outside the repo.

| Episode @line | New |
|---|---|
| 1004011 @186 | `Oh, right!` |
| 1006011 @106–109 | `Through the saxophone Onii-chan` / `helped Akari practice,` / `with all, all of Akari's heart,` / `Akari's gonna show how grateful she is...!` |
| 0000373 @2–3 | `you can challenge the powerful` / `monster that just appeared.` |

Re-check: `py -3.12 -B worker.py batch` → `Ready for collection` saved=13427 held=0 isolated=0 rem=0.

## Efficiency recommendations (not implemented)
1. **Fewer segments:** 38 nested segments each pay the fixed instructions and tools cost (~34.5K tokens per agent). The log also shows every translator launched twice. Using ~8–12 segments, or groups a01–a04, should cut overhead a lot without hurting quality, since context stayed at 19%. Investigate the double launch.
2. **Self-flagged QA should block saving:** when the agent reports a `qa` issue on a slot it saved (e.g. @186), the worker should automatically retry or hold that slot instead of saving it.
3. **Persona check on alias names:** map `who` variants with no speaker ID (みそぎ→1112, 宮子→Miyako, あかり→Akari) so third-person drift is detected there too.
4. **Address-term check at box level:** a dropped `calls_yuuki` term (Onii-chan) should trigger a box retry.
5. **Glossary matcher:** stop the single-kanji false positive (善 → "Zen") and split the two-option entry "Yabai desu ne☆ / …". This saves tokens and removes noise.
6. **Format in post-processing:** normalize ellipses (`...` vs `…`) and trailing spaces in the installer, which costs 0 tokens.
