# GLOSS-V4-01 shared core implementation

**Ready for verification.** Worktree `D:\Misora-Editor-gloss-v4-01`, branch `feat/gloss-v4-01-shared-core`, based on `origin/main@1d2e9b1b5a8d0aae4e0c3060f373a4446fba095a`. Eight new untracked files only. No source commit, push or PR. Original checkout, callers, dependencies and root version unchanged. [Approved plan](https://github.com/ImaterialC/A/blob/d0b72b48/Misora/Plans/2026-12-23_Glossary_v4_Native_Integration_Plan.md).

## Files and API

All files are under `core/glossary_v4/`.

- `__init__.py` and `LICENSE` expose the API and credit MIT reference code from [PriconneRe-TL](https://github.com/ImaterialC/PriconneRe-TL/tree/b3b12dedc33a9ba6d0c340cfe92c627c94198b7f/tools/glossary), glossary revision `52cec857e57f5665a72448cc8c3e17b201db7960`.
- `catalog.py` and `validation.py` implement `g = load(directory)`. Manifest and nine files feed a recursively frozen snapshot with byte-bound digest and domain, entry, character, voice and unit lookups. Native stdlib predicates check ownership, collisions, replacement chains and fixed rules. No v3 projection or external schema engine.
- `unit_name_composer.py` separates display composition from speaker identity. `units.py` provides `resolution = units.resolve(db, g)` using read-only SQLite, or `units.resolve(None, g, no_db=True)`. Resolution includes review diagnostics.
- `masking.py` provides substitution, occurrence ledgers and integrity reports. In `worker.py`, use `a = Assignment(g, snapshot=resolution)`, then `add` per opaque segment ID. For ambiguous dialogue omit speaker and unit and supply `review_reason`. Keep `gaps` local. Send only `payload()`. Use `finish` with original typed ID and key, and reserve `fix_name` for entire literal names.
- Save private `text = a.dump_state()` and bind `state_digest(text)` separately in the host job. `Assignment.from_state(g, text, expected_digest=...)` replays selected mappings, attribution and ledgers against the same glossary and adapter without a DB. No DB fingerprint gate. PR 3 owns DB discovery, atomic persistence, segment map, cross-segment checks and installation. PR 2 owns batch retirement.

## Check performed

Windows x64, CPython 3.12.10. One `py -3.12 -B -W error::SyntaxWarning -` invocation exited 0. In-memory `compile()` of seven Python files decoded with `utf-8-sig` and import of `core.glossary_v4` passed. No tkinter, UnityPy, jsonschema or tiktoken in sys.modules. No behavioral tests run.

## Remaining verification for Chores Agent

1. [ ] First compare the real pinned nine-domain directory, read-only `master_cdb_derived.db` resolution and `conformance_vectors.json` with upstream Rev 3. Exercise inherited cases and v4 overrides through test-only native fixtures. Separate intentional collision rejection from reference behavior. Reproduce the [audit](https://github.com/ImaterialC/A/blob/44b38143/Misora/Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md) supported-data failure, isolating negative fixtures from actual input errors. Keep duplicate-key and fixed TL_NOTE_LEAK checks strict.
2. [ ] Author tests for immutable lookups, malformed or missing domains, conflicting aliases and units, group targets, unknown costumes, ambiguous Rin, gated mentions, suffix layers, protected spans, changed keys, token corruption and structured counts.
3. [ ] Compare offline replay after DB replacement and removal, explicit no-DB mode, changed glossary, damaged state and payload privacy. Check resource limits and hosted headless import.
4. [ ] Register CI suites and pins, run required tests and lint, update source docs as applicable, regenerate N-4 and run its check. Commit and push the source branch after verification.

Rollback before integration can isolate the worktree and leave the original checkout in use. No persisted job or caller migration occurred.
