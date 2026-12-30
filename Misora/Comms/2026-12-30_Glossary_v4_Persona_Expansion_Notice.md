# Notice to Misora-Editor — Canonical Glossary v4 Persona Expansion & Recommended Prompt-Builder Cap Raise

- **Date:** `2026-12-30`
- **Source Repo:** `ImaterialC/PriconneRe-TL` (`docs/glossary/`, `meta.updated_at: 2026-12-30`)
- **Master Report:** [2026-12-30_Glossary_v4_Persona_Expansion_Complete.md](../../PriconneRe-TL/Reports/2026-12-30_Glossary_v4_Persona_Expansion_Complete.md)
- **Wire Compatibility:** **100% Backwards-Compatible (Zero Breaking Changes)**

---

## 1. Summary of Glossary Update

All **261 speaking canonical solo characters** in `docs/glossary/characters.json` (`216 → 261` voices; `816 → 835` active entries) have been audited against `D:\A\Glossary\` and upgraded under **Strategy A (Front-Loaded Rich Persona)**:

- Every voice was deliberately **front-loaded** so that even under Misora-Editor's *current* truncation limits (`calls_yuuki ≤ 40c`, `tone ≤ 100c`, `tl_guidance ≤ 160c`), the core archetype and primary translation directive survive cleanly without mid-thought clipping.
- Every `first_person_jp` (`1–4` items) and `speech_markers_jp` (`6–8` items) entry is corpus-verified (`>0` hits), purging all legacy substring-collision pronouns (`余`, `うち`, `わし`, `オラ`).
- Cross-domain Ballot-K entries added across `characters.json` (`1368–1376`), `terms.json` (`4251–4256` + `4055` alias), and `nicknames.json` (`2112–2115` + `2008` `whiz-boy` avoid).

---

## 2. Recommended Enhancement in `Misora-Editor` (`core/glossary_plugin/prompt_builder.py`)

Currently, `core/glossary_plugin/prompt_builder.py` (around lines `270–322`) clips voice fields at tight legacy caps, which drops the back half of each Strategy A voice (`Avoid:` anti-patterns, the 2 contrasting `“...”` audition quotes, and markers #7–8).

To unlock **100% of the new persona strength** in Misora-Editor's LLM prompts, we recommend raising those caps as follows:

| Field | Current Legacy Cap | Recommended New Cap | Why |
| :--- | :---: | :---: | :--- |
| `calls_yuuki` | `40` chars | **`60` chars** | Accommodates dual-mode / multi-register addresses without cutting JP parentheticals |
| `tone` | `100` chars | **`180` chars** | Preserves both the primary register and emotional/dual-mode contrast clause (`115–165c`) |
| `tl_guidance` | `160` chars | **`350` chars** | Keeps the full EN directive, `Avoid:` anti-pattern guardrail, and **both `“...”` audition quotes** (`220–350c`) |
| `first_person_jp` | `4` items | **`4` items** *(unchanged)* | All 261 voices already fit `0–4` verified pronouns |
| `speech_markers_jp` | `6` items | **`8` items** | Prevents dropping verified distinctive markers #7–8 (e.g., Nephi Nela, Suzuna, Kyaru) |

### Cost Impact Note
Raising `tone` + `tl_guidance` adds roughly `~60–90` tokens per active speaker present in a scene — negligible compared to prompt overhead, while dramatically improving voice fidelity and eliminating flattened "generic anime English" output.

## 3. Action Checklist
- [ ] Pull updated `docs/glossary/` snapshot once committed in `ImaterialC/PriconneRe-TL`.
- [ ] *(Recommended)* Raise `core/glossary_plugin/prompt_builder.py` voice field caps to `60 / 180 / 350` chars and `8` speech markers, and update corresponding unit tests.
