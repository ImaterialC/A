# Story worker QA & efficiency hardening — Implementation Report

- Date: 2026-12-31 · Base: `Misora-Editor` `5303591d` (v1.6.7), changes left **uncommitted** in the working tree.
- Trigger: [b01 Helium High QA](Story_b01_Helium_High_Translation_QA_Report.md) recommendations 2–6.

## Changes
| File | Change |
|---|---|
| `core/story_worker.py` | New `_soft_checks()` with helpers `_third_person_profile()`, `_address_terms()`, `_kana_fold()`. It runs inside `run_worker` after `_translate`, and flagged slots get **one** box-coherent retry through the existing self-heal path (they are added to `retryable`, never isolated permanently). On the second pass the slot is always accepted. |
| | • **persona:** a third-person speaker (by speaker ID, or by an unambiguous kana-folded `who` alias such as みそぎ→Misogi) writes I/me/my outside quotes, and the JP source has no first-person pronoun. A stutter like `I-It` is not flagged. |
| | • **address:** a speaker's form of address for Yuuki (the JP inside the parentheses of `calls_yuuki`, which is also in `terms`) appears in the JP but is missing from the whole box's English. |
| | `auto_fix()`: `…+` → `...` (house style, same as the host punctuation auto-resolve). This applies in the worker and in the host `_audit_line` at collection, so older jobs are normalized too, at 0 tokens. |
| `core/story_dispatch.py` | `AGENT`: `persona:`/`address:` hints are advisory, and a line the agent would flag itself must be fixed first or `@hold`. `render_agents_md`: "Use one Agent per group", and w-segments are only for splitting a stalled or oversized group, because every extra Agent repeats the fixed setup cost. |
| `core/glossary_v4/masking.py` | Unmasked-term selector: a single-kanji surface inside a longer kanji compound no longer matches (善 in 善哉/改善). New `_SINGLE_KANJI_RE`. |

## Not changed (by decision)
- **Trailing spaces:** 630 b01 slots have a source ending in a space or 　, but only 85 of their translations keep a trailing space. Each slot is its own `print` record, and it is not yet verified whether the game joins segments with no separator. Trimming could glue words together, so this is left as an open question.
- **Double launch:** 13,427 saved equals the exact slot count, and each segment reported exactly once. There is no evidence of duplicate work; the second "Translator wXX" list is most likely the UI re-listing subagents. The real lever is the number of segments (handled in `render_agents_md`).
- **Two-option term "Yabai desu ne☆ / …":** this is glossary data, not code. The new address check takes only the first option.

## Verification (one quick check, Windows, Python 3.12, `-B`)
- `py_compile` passed for all 3 files, with consistent line endings.
- `auto_fix('Wait… what…… [[G_F_1]]')` → `Wait... what... [[G_F_1]]`.
- `_soft_checks` over every b01 value **before the manual fix** (13,427 slots): exactly **2 triggers**, both real defects: `1004011@186` persona and `1006011@106` address. 0 false positives.
- The kanji guard in `masking.py` was **not executed** (no engine fixture was run).

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: core/story_worker.py (_soft_checks, _third_person_profile, _address_terms, _kana_fold, auto_fix, run_worker retry merge); core/story_dispatch.py (AGENT, render_agents_md); core/glossary_v4/masking.py (_SINGLE_KANJI_RE, unmasked selector)
- Test Focus: soft retry is one-shot (second pass accepted, never permanent isolation); soft + hard isolations in one window beyond _MAX_INLINE_SELF_HEAL; box siblings staged with a soft slot; alias who resolution when ambiguous; single-kanji terms (善, 光) at the edge vs. inside a compound; ellipsis normalization vs. existing checkpoint/result equality; AGENTS.md text snapshot tests
- Remaining Chores: python -B -W error::SyntaxWarning -m tests.run_tier --tier 2; symbol index regen + --check; worker template digest/snapshot tests if any; MILESTONES/version bump at merge; trailing-space join behaviour in-game (Tier 3)
- Report: https://github.com/ImaterialC/Misora-Reference/blob/main/Story_Worker_Soft_QA_And_Efficiency_Report.md
```
