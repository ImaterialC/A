# M-GCV3-01A — Lead publication and exact-head source audit

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner
Topic: PR #6 evidence and integration gate

## Verdict

**PASS — publication integrity, scoped source audit, and independent pinned-data / loader-vector verification. HOLD — merge, 01B integration, and production activation.** No blocking implementation defect identified within the isolated loader slice; this is not full safe-external consumer certification.

- [Owner publication GO](https://github.com/ImaterialC/A/blob/45546707148b3eb459653b6e21fba36f8e68cdbe/Mimi/Comms/2026-12-18_M-GCV3-01A_Publication_GO.md) expressly excludes merge.
- [Chores publication report](https://github.com/ImaterialC/A/blob/642e99a80546b0d674e9769d981d787875ba156f/Mimi/Reports/2026-12-18_M-GCV3-01A_Publication_Report.md) reported push success and unauthenticated local gh; Lead resolved the PR creation blocker with GitHub MCP.
- [PR #6](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/6), open, nondraft, mergeable on reread; base main at 862433781d793977b01cd05eaff270302d01e366; head feat/m-gcv3-01a-loader at c94d8b6bbfd4dbaf40d9eabaf54aaf9bc4e5e04e. Parent equals base, one commit ahead/zero behind, exactly two added files (+1,032 lines). No source mutation or merge by Lead.
- [Coordination issue #5](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/5) stays open, not a PR.
- Upstream reference: [Contract rev 1](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/CONTRACT.md), [schema](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/glossary.schema.json), [actual vectors](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json), [validator](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/tools/glossary/validate_glossary.py), [composer](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/tools/glossary/unit_name_composer.py).

## Exact byte evidence (Lead-executed)

Fetched base64 bytes at exact commits via GitHub MCP, decoded in disposable Linux sandbox, ran sha256sum (all exit 0):

| File | SHA-256 | Result |
|---|---|---|
| [glossary_v3.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/c94d8b6bbfd4dbaf40d9eabaf54aaf9bc4e5e04e/src/mimi/extract/glossary_v3.py) | 85179ee76f117c7e89c8e7ff379728514f36335ce325a8018b7fcbfb5378af2c | matches tested |
| [test_glossary_v3_loader.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/c94d8b6bbfd4dbaf40d9eabaf54aaf9bc4e5e04e/tests/test_glossary_v3_loader.py) | 002b83276eb52c4ffd0b372dbd5e5908e69b53dcf317c1cb6ff5087d7d0935c6 | matches tested |
| [Pinned glossary.json](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/glossary.json) | 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756 | matches prior evidence |

## Scoped source audit

Read both complete committed files (650 + 382 lines), complete pinned contract/schema, relevant manifest expectations and validator/composer predicates.

- PASS: closed shape checks, strict UTF-8/JSON, duplicate object keys across nesting, integer versus bool, fixed placeholder/tag and single exact TL_NOTE_LEAK declaration equality before snapshot creation. No external regex compilation (loader lines 91–219, 235–288, 623–650). No caller activation/cache fallback.
- PASS: finite limits documented in code (lines 19–36) and tested by exact transition with fixture-sized thresholds (tests 307–376). Bytes 4 MiB; depth 24; nodes 150,000; integer digits 10; string 8,192; key 128; entries 5,000; voices 1,000; unit mappings 4,096 per map; general lists 256; aliases 32; exclusions/avoids 64; literal 256; indexed surfaces 16,384; slot forms 32; total suffixes 128; semantic charged work 2,000,000. Oversize raises rather than truncates. Runtime input/ledger limits belong to later applicable consumer stages; no placeholder runtime here.
- PASS: supported entry/voice/override/NPC/honorific structure, active canonical dependencies, typed override refs, voice reciprocity, explicit successor chain integrity, duplicate IDs (lines 290–526). No auto-follow replacements, no identity inferred from display; no historical continuity certification.
- PASS: active surface indexes; overlapping auto and same-priority auto/gated or gated/gated rejection, context masks, distinct source IDs; normalized display conflict rejection and equal-EN IDs retained separately, sorted deterministic tuples (528–578). Normalization equivalent to pinned composer for ampersands/whitespace; no actual display composition yet.
- PASS: exact-byte snapshot hash, recursively frozen dict/list, frozen dataclass, read-only indexes; no source-project integration, schema/db mutation, dependency, network or production data vendoring (75–84, 581–650). Test positive fixture before declaration mutations, assert specific error categories (111–175, 207–238, 291–305); no accidental malformed-base rejection.
- Note: safe supported subset is intentionally narrower than generic schema (fixed bands, fixed slots, nonblank bounded literals, six-digit ASCII unit IDs); no claim of general v3 JSON acceptance. Local selected regular file assumption; concurrent adversarial filesystem replacement is not separately tested. Future display/terminology/identity occurrence behavior, gates, exports and controlled pilot remain unverified and inactive.

## Independent new verification

Executed the actual committed loader using Python 3.12.16 in a disposable sandbox, no external packages or API. Read the exact pinned production JSON; accepted (348 entries, 27 voice records, 2 overrides, 12 NPC mappings, digest matched). Loaded actual upstream synthetic base fixture (13 entries) positively. Applied each manifest input mutation independently to a fresh base, including actual gated_conflict append and reverse, or exact raw duplicate-key JSON. All nine loader projections returned the expected specific diagnostic category; exit 0:

| Manifest case | Observed category |
|---|---|
| gated-tie | candidate_conflict |
| gated-tie-reversed | candidate_conflict |
| unknown-rule | unknown_rule |
| changed-rule | changed_rule |
| missing-rule | missing_rule |
| duplicate-rule | duplicate_rule |
| changed-meta | fixed_placeholder |
| duplicate-key | duplicate_key |
| replacement-cycle | replacement_cycle |

These are nine applicable loader rejection projections (the final one lifecycle); no masked output or full vector suite execution/certification. New pinned vectors were run because prior synthetic tests were not checked against the actual manifest.

Prior local full-suite report: 105 pytest passes (8.45s), Ruff pass; verified same base and both exact committed byte hashes. These are hash-bound reported results, not newly executed whole-suite/Ruff or CI. No redundant rerun; sandbox did not have pytest or Ruff installed. No need to spend Smart quota for repeats merely because commit exists.

## Merge gate

- Authorization: **HOLD**; explicit no merge.
- Fresh head, base, scope and mergeability: PASS at observed revision.
- Branch endpoint returned protected=false, protection.enabled=false, enforcement_level=off, contexts/checks empty; repository rulesets list empty; detailed branch protection endpoint 403 due integration permissions. Recheck effective rules with current head before any authorized merge; do not bypass rules.
- Reviews: none returned. Exact-head pull_request and push workflow runs empty; check-runs 0, combined status pending with 0 statuses, workflow directory at head 404. No configured workflow observed and no CI pass claimed. Independent local Chores evidence tied to byte hashes plus Lead's direct targeted checks; full suite exact-head execution was not performed by Lead. If any required evidence or governance rule arises, obtain it before merge.
- Do not merge without owner authorization and satisfied hard gates; do not start 01B before safe integration. No new planning or meeting warranted by current audit.

## Next

Owner may authorize integration of exact PR #6 head only, subject to fresh hard-gate verification. Once safely integrated, continue approved 01B display composer with bounded Smart coding and remaining-tests handoff. Production v3 activation stays held.
