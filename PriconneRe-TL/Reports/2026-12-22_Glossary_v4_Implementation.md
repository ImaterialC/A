# Canonical Glossary v4 implementation

[HANDOFF: READY FOR TESTING & CHORES]

[Approved Option B](../Plans/2026-12-22_Glossary_v4_OptionB_Architecture.md) · PriconneRe-TL only. Local branch `codex/glossary-v4` in `D:\glossary-v4-implementation`. The original checkout contained unrelated deletions and was left untouched. No source push, PR or merge. No Mimi or Misora changes.

## Changes

- Based on unmerged [rename #128](https://github.com/ImaterialC/PriconneRe-TL/pull/128) at `663d98c5`. Land that rename first, then `09f2f88b` (tree loading, trusted validation, history and fixture inputs), then `d5cd09fd473d1f98c4bee7135e5ab3af28c2fb45` (native data, resolution and worker tools). The trusted base needs tree support before the monolith disappears.
- Manifest plus nine domains. Character records own their voices. The migration targets 439 entries and 165 profiles including Rin Shibuya and Maho Nishizumi. The 135 reviewed references and 12 exceptions replace handwritten seasonal lists. These are migration targets pending independent validation. The existing logical v3 schema and predicates use an in-memory projection including derived crossover display checks. No generated monolith is shipped.
- `python -m tools.glossary.catalog characters 1055` reads one domain. `python -m tools.glossary.units D:\A\Glossary\master_cdb_derived.db --unit 113201` resolves from read-only SQLite. Omit the unit filter for a snapshot. Use `--previous` with an earlier snapshot for differences. Recompute on DB refresh. No external scheduler installed.
- `worker.Assignment.add` separates confirmed speakers, mentions and group comment targets. Send only its prompt to a worker. Keep gaps and ledgers local. `finish` checks individual translated values and restores tokens. `fix_name` handles standalone literal avatar fields only, with an exact source, mandatory spelling and no competing interpretation. Other cases need review. No automatic AI retries or corpus rewrites.

## Test Focus

Verify both tree transitions, ID history, nested voice ownership, collaboration dialogue, real DB Anna 113201 and Nephi Nela 138201, regular Rin and Maho variants, group targets, missing credits and conflicts. Add a synthetic unknown costume and confirm one suffix finding with voice retained. Check prompt size under unrelated growth, Karyl correction, Yuki preservation, ambiguity, idempotence, layered honorifics, regex bypass, broken tokens and XUnity key/tag safety.

## Remaining Chores

Only one syntax pass ran successfully, using `python -m py_compile` on catalog, units, worker, glossary_placeholder, unit_name_composer, validate_glossary and validate_glossary_history. No tests authored or run. Existing fixture input paths were adapted. Schema, history, DB resolver output, conformance, token savings, runtime integration and CI are unverified. Review the local proofreader overlay and update stale one-file documentation before activation. The worker API requires explicit caller integration.
