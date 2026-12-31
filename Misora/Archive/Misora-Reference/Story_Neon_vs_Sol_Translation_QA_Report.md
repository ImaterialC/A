# Story run 20261231-035b295dde — Neon Medium (b04, b05) vs Sol 6.2 Medium (b25) QA Report

- **Date:** 2026-12-31
- **Scope:**
  - `b04` (Neon Medium): 51 ep, 42 nested segments, 15,275 slots
  - `b05` (Neon Medium): 53 ep, 47 nested segments, 15,848 slots
  - `b25` (Sol 6.2 Medium): 44 ep, 41 nested segments, 14,626 slots (43/44 complete, 1 episode isolated)
- **Method:** Full automated scan across all 45,749 slots (completion, structure, masks, `【】`, breaks, notes, third-person persona including kana-folded `who` aliases, box-level address & glossary terms, avoid list, ellipsis, length ratios), plus manual reading of 9 full dialogue scenes (~190 lines) and outlier boxes. Job folders were not modified.

## Summary Comparison

| Metric | b04 (Neon Med) | b05 (Neon Med) | b25 (Sol 6.2 Med) |
|---|---|---|---|
| Episodes complete | **51 / 51** | **53 / 53** | **43 / 44** (`1811003` isolated) |
| Slots saved | 15,275 | 15,848 | 14,626 |
| Held / Isolated | 0 / 0 | 0 / 0 | 0 / **1** (`1811003@189`) |
| Empty / JP left / Mask mismatch / Breaks / Notes | 0 | 0 | 0 (in completed eps) |
| `【】` box-level mismatch / ASCII `[...]` sub | 0 / 0 | 0 / 0 | 0 / 0 |
| Avoid-list violations | 0 | 0 | 0 |
| Third-person persona FP leaks | 0 | 0 (Lou 36, Rem 475) | 0 (Misogi 512) |
| `calls_yuuki` address drops (box) | 0 | 0 | 0 |
| Box-level glossary misses (excl. 1-kanji) | **1** (idiomatic) | **1** (singular) | **43** (mostly idiomatic; a few real drops) |
| Ellipsis (`...` / `…`) | 3,200 / **0** | 2,654 / **0** | 3,455 / **0** |
| Trailing spaces | 0 | 0 | 2 |
| Dropped `♪` / `☆` (box-level) | 0 / 0 | 0 / 0 | 0 / 0 |
| Median length ratio (EN/JP) | **2.33** | **2.33** | **2.07** |
| Length outliers (`>6.5×` or `<0.55×`) | 30 | 52 | 13 |

## Detailed Assessment

### 1. Neon Medium (`b04`, `b05`) — **Verdict: Production-ready, top tier**
- **Completion & compliance:** 104/104 episodes (31,123 slots) finished cleanly with 0 held, 0 isolated, 0 structural errors, 0 persona leaks (including Rem's 475 lines and Lou's 36 lines), and 0 real glossary misses.
- **Voice & localization:** Very strong character differentiation and lively English prose:
  - Ruka & thugs (`1056011`): punchy Edo/delinquent register ("what's the big idea tying us up?!", "why don'tcha just come take our heads already?!").
  - Sheffy & Pecorine (`1064005`): crisp comedic timing ("Lo... / custs?", "Wait, wait, wait?", "Nom♪").
  - Inori (`1066011`), Homare (`1067003`), Kokkoro (`1076005`), Rem & Subaru (`1097006`): distinct register per speaker, faithful to `speakers` guidance.
- **Style trait:** Slightly more expressive/verbose (median ratio 2.33) and willing to aggressively reorder clauses across slots within a box (e.g. `1056011@175–177`, `1068002@51–53`). In all sampled boxes, the full box reads smoothly, though individual slots can look lopsided in length (which matters only if line-by-line timing/wrapping is tight).

### 2. Sol 6.2 Medium (`b25`) — **Verdict: Very good prose, slightly looser on strict glossary/mask discipline (1 isolation to resolve)**
- **Blocker to fix:** `1811003` is incomplete because `@189` was isolated (`changed mask ownership or spelling`):
  - `@188` src: `[[G_M_2004]]に、` → Sol wrote `You had to,` (dropped mask from `@188`).
  - `@189` src: `ここまで言わせちゃって。` → Sol wrote `[[G_M_2004]], spell it all out for me.` (migrated the mask into `@189`, triggering worker isolation).
- **Voice & localization:** Clean, tighter, and very natural English (median ratio 2.07; fewer extreme cross-slot imbalances).
  - Precia (`1812003`): nails the sparse fragmented cadence ("Mm. / Here. / And... / here. / ...All of it?").
  - Labyrista (`2103017`): breezy, effortless tone ("It took me a teensy bit / of time to set up, though...").
  - Little Lyrical (`1808002`): snappy comedic rhythm ("Motion denied!", "Motion carried!!"), and Misogi's 512 lines have **0** first-person leaks.
- **Glossary looseness (43 box-level misses vs 1 in Neon):**
  - Most are acceptable English smoothing: `お姉ちゃん` → "big sister" / "you" (20), `お嬢様` → "young ladies" / "Lady" (7), `ギルド方針` → "charter" (4), `ハナから` → "in the first place" (1 — glossary false positive), `ルナの塔` / `ミネルヴァの懲役` masked (`Tower of [[G_F_1133]]` — valid).
  - A few are real omissions/softenings: e.g. `1807002@70` and `1808002@226` drop `魔物` ("monster") completely ("it came from another watering hole...", "It would be terrible if we were attacked.").

## Head-to-Head Takeaway
- **Overall winner for this pipeline: Neon Medium.** Equal or better prose expressiveness, 100% completion (0 isolations across 104 episodes), and noticeably stricter adherence to glossary terms and exact-slot mask ownership.
- **Sol 6.2 Medium** is also very strong—especially for concise, natural, well-paced dialogue with less cross-slot skew—and fully usable once `1811003@188–189` is fixed. It just drifts slightly more often on literal glossary terms (`Onee-chan` → `big sister`, dropping `Monster`) and had 1 mask-migration slip.

## Unverified
- In-game visual rendering (line wrap / box overflow on Neon's longer single-slot reorders).
- Full manual read of all 45,749 slots (qualitative assessment is based on 9 sampled scenes + all automated anomaly buckets).

## Addendum — b25 in-place fixes applied (2026-12-31)
Edited `b25/results/<id>.json` and matching `.ckpt_<id>.json` entries, validated through `worker.py`'s `_preview` and `_collapse`. Backups saved outside the repo (`scratch/b25_backup`). `b04` and `b05` required no edits.

| Episode @line | Old | New |
|---|---|---|
| `1811003 @188–189` | `You had to,` / `<ISOLATED>` | `I made [[G_M_2004]]` / `spell it all out for me.` |
| `1807002 @70` | `it came from another watering hole...` | `it's a monster that came from another watering hole...` |
| `1808002 @226` | `It would be terrible if we were attacked.` | `It would be terrible if we were attacked by monsters.` |
| `1811004 @71` | `...That double attack...!` | `...That double attack from the monsters...!` |
| `1812003 @299` | `No matter how many we take down, more keep coming...` | `No matter how many we take down, more monsters keep coming...` |

Re-check: `py -3.12 -B -W error::SyntaxWarning worker.py batch` in `b25` → `Ready for collection` (`44/44` episodes, `saved=14976`, `held=0`, `isolated=0`, `rem=0`, `results/1811003.json` generated).
