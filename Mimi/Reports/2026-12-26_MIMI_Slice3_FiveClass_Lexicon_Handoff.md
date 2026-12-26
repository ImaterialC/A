# Mimi Slice 3 handoff · 2026-12-26

[HANDOFF: READY FOR TESTING & CHORES]

Source is uncommitted on `feat/slice3-five-class-safety-and-lexicon` from `origin/main` at `51f8aacefa262f69505fd65d6e81735863219775` after a fast-forward pull. [Approved scope](../Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md) · [Frozen control](2026-12-26_MIMI_Slice1_Miner_Verification.md)

## Changes

Paths below are relative to `src/mimi/` except the new root config file.

- `config.py` and `config/mimi_lexicon.json` add `load_lexicon`, `Lexicon.scoped` and `lookup`. Cached stdlib parsing checks the v1 header, required IDs, field/type scopes, duplicate keys, normalized collisions and forms. Broken input logs and disables lexicon coverage. Mastery and Select Sign use eight roles and 14 effects. `ops/pattern_scan.py` and `ops/mine_patterns.py` report seven observed heading forms in two boss comment fields and bind the lexicon digest. Heading 4007 resolves through v4.
- `workpack/deterministic_rules.py` adds `Literal.rule_class` for fixed/numeric, entity, atom and chain rendering. `match_literal` full-matches the trimmed view and preserves source keys. `_shadow_effect` now requires unique complete segmentation against names, one to six per clause, shared or repeated suffixes, supported actions, structural LF and only the observed internal 6★ wrap. Class 5 remains mining-only. No boss decomposition or cap changes.
- `workpack/materialize.py` adds `literal_error`, `_proofs` and `rejected_generated`. Check source hash, tags, slots, technical validation, JP and wire residue, raw and effective codec round-trips, base provenance, v4 exclusions and all linked active owners before writes. Missing or conflicting peer proposals block generation. Family counts and rejection reasons expose failures. Finite `literal:v2` references bind rule, source, glossary, resolved units, applicable lexicon and English hashes. Only intact machine values can refresh or become stale. Existing history retains prior text.
- `xuat/lookup_forms.py` shares `effective_lhs` and `effective_ksha`. `workpack/splitter.py` and `xuat/ownership.py` replay generated decisions before selection and export. Splitting keeps original linked JP, removes the reviewed-sibling shortcut and restricts `_defer_derivatives`. `ops/rescue.py` limits propagation. `cli.py`, `ops/auto_flow.py`, `ops/mining_baseline.py`, `ops/wizard.py` and `runner/pipeline.py` pass the resolved policy. Python defaults now include `unit_data.comment`.
- `workpack/binding.py`, `workpack/importer.py` and `ops/manifest.py` bind new packs to matcher and lexicon digests, accept legacy v4 bindings and align import isolation keys.
- `xuat/patterns.py` and `xuat/codec.py` narrow curated preflight to anchored `r:` with one bounded ASCII numeric capture and one mapped replacement. Require active positives, scope and collision checks plus a timed .NET replacement, near miss and long input. No new rules or `sr:`. Existing skill and schema template compilers retain their separate paths.

## Test Focus

- Read-only inspection found 17,745 `literal:v1` rows without English hashes. Keep these and reviewed v4 Shadows read-only. Replay must agree for generated export. Mismatches need review. Missing verified glossary cache can withhold coverage on a relocated workspace. Measure full-owner replay cost.
- Fifteen Shadow rows share one key with `music_content.name` and `music_list.list_name`. Expect conservative denial of automatic Shadow coverage there. Inspect the final literal winner and account for every withheld review. Keep the music fields outside scope.
- `tests/test_pr4a_regex_and_templates.py::test_preflight_scope_and_known_dictionary` expects a fixed regex over a reviewed key. This conflicts with the new policy. Verify the denial and retain positive coverage with a genuinely dynamic fixture. No test result is claimed.

## Remaining Chores · verification in order

1. On disposable workspace, glossary and output copies, run real materialization twice, split, mine and export. Check history, idempotence, memory and elapsed time. Compare all 82 chains, 5,879 reviewed Shadow names, four comments and the 14 Propeena stages. Trace lookup, ownership, export and dispatch separately.
2. Reconcile all 73,484 baseline literal groups including 4,277 cross-field groups, 1,822 changed LHS values and unit 191301. Inject a paragraph collision, reverse owner order, filter the batch, preserve one peer and add a forbidden owner. Check whole-request fallback, protected text, expanded aliases, codec and actual target precedence.
3. Add adversarial parser, count/date, v4 alias, lexicon, malformed metadata, failed base, edit and dependency drift tests. Exercise .NET positives, timeout/unavailable, long misses, overlap, unmanaged collisions and zero residual JP. Require a positive and near miss for each atom.
4. Run full pytest and Ruff, review docs and Git scope, then handle source delivery separately. Preserve pre-existing dispatch, reports and unrelated local files. Schema 2, `ops/protocol.py` and `config/default_config.json` are unchanged. Slices 4 and 5 remain deferred.

**Checks run** — `py -3.12 -m py_compile` passed once on all 19 changed Python files. JSON parsing and `load_lexicon` passed with 29 entries, 96 scoped forms and SHA-256 `39212227cfaee42bce01ced1ce7dd6b6b4f168c27e4121ed488b554d7ad26380`. Runtime, tests, lint, CI and delivery remain unverified.
