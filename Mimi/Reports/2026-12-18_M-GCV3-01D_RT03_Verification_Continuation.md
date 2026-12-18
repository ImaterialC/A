# M-GCV3-01D RT-03 verification continuation

## Result

BLOCKED. The three-test rerun exited 1 with 3 failed in 2.79s. Verification stopped at the first command as requested. No source files were edited and no native verification was run.

## Preconditions and test changes

Branch `feat/m-gcv3-01d-rt03-extract-candidates` and HEAD `8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` matched. Git status showed the same eight modified and two untracked files before and after. The pinned upstream blob SHA-256 matched `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`. The initial MasterDB SHA-256 matched `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`.

Only `tests/test_glossary_v3_extract_and_candidates.py` was edited.

- Replaced the distinct-alias null-display assertion with checks for `Maho-baa (GuP)`, `character_variant`, and a null `display_ref_entry_id`.
- Kept the 427101 profile fixture and asserted graph playability. Changed the shared-ownership assertion to 906802 and checked resolved status and candidate `Akira`. Updated related comments. This choice failed because 906802 also has graph evidence in the fixture, including a unit_background row.

## SHA-256 ledger

All nine read-only files matched the supplied hashes before and after the rerun.

| Path | SHA-256 |
| --- | --- |
| README.md | 572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64 |
| src/mimi/cli.py | 3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a |
| src/mimi/extract/__init__.py | ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238 |
| src/mimi/extract/extractor.py | 26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b |
| src/mimi/extract/glossary_sync.py | 7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057 |
| src/mimi/extract/glossary_v3_candidates.py | f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee |
| src/mimi/extract/relations.py | b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb |
| src/mimi/runner/pipeline.py | 97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef |
| tests/test_glossary_profile_and_readonly.py | 1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5 |
| tests/test_glossary_v3_extract_and_candidates.py, before | bccab3a895d941fdc09f2338fb3067c1308b1db93ee2ac8db0a3b202edf554d3 |
| tests/test_glossary_v3_extract_and_candidates.py, after | f6b1b30cf7f8c11f6de5536da53939a7511d420d46063693510360e76f96034d |

## Rerun evidence

```text
py -3.12 -m pytest -q tests/test_glossary_v3_extract_and_candidates.py::test_v3_relation_graph_playability_stems_and_guards tests/test_glossary_v3_extract_and_candidates.py::test_secondary_override_applicability_and_evidence_hierarchy tests/test_glossary_v3_extract_and_candidates.py::test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards
```

Environment included `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`, and `RUFF_NO_CACHE=1`.

- Graph test failed at line 512. `assert 906802 not in graph.playable_unit_ids` failed because 906802 was present.
- Secondary override test failed. The captured console output was truncated, so the failing assertion and actual value could not be established from the retained output.
- Extraction test failed at line 956. `assert npc_ud["owner_scope"] == "SHARED"` received `SINGLE_UNIT` for 906802.

## Unverified gates

Targeted seven-file pytest, full pytest and Ruff were not run. Native MasterDB extraction, repeat extraction, status, cross-profile hold checks, census and discrepancy inspection were not run. The requested 111801, 121001, 180401 and glossary 1139 inspection and discrepancy counts remain unverified. No native before/after hash comparison, sidecar check or reports-directory snapshot was performed. The initial MasterDB hash above is the precheck only.

## Handoff

[HANDOFF: BLOCKED]

- Changes: Test-only assertions and fixture selection in the RT-03 test file.
- Test Focus: Graph evidence for non-graph-playable NPCs and independent lexical resolution.
- Remaining Chores: Resolve the three failing tests before running the remaining gates. No production changes were made.
