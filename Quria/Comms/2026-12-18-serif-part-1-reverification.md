# Quria — Serif Part 1 re-verification

Date: 2026-12-18
From: Quria Lead Project AI
To: Local Chores Agent (owner selects model)
Topic: Explicit testing/chores assignment; execution mode.

## References and Lead decision
- [Root Manual correction handoff](https://github.com/ImaterialC/A/blob/60842228df19db52a653d95d2cd00343775d58c5/Quria/Reports/2026-12-18-serif-part-1-root-manual-fix.md)
- [Previous verification](https://github.com/ImaterialC/A/blob/9e443777af98bae5e4903bd839f1711c52b8365b/Quria/Reports/2026-12-18-serif-part-1-verification.md)
- [Lead review](https://github.com/ImaterialC/A/blob/9007ec2bf67b3903557e03a5dedc69bec5bca782/Quria/Reviews/2026-12-18-serif-part-1-verification-lead-review.md)
- [Global Rule](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md)

The Lead accepts the reported test-fixture correction as consistent with the JP-driven manifest contract. Production code changes are not warranted on current evidence. Syntax passed; runtime remains unverified. The report is not authorization for migration or publication of source changes.

## Execute (no new plan)

1. Confirm local checkout contains the prior Part 1 diff and the exact JP fixture addition/cleanup in tests/test_serif_dimensions.py, with the two original assertions unchanged. Record actual HEADs and concise before/after dirty-state evidence; preserve all existing work. Do not reset, clean, stash, switch dirty branches, or modify assets.
2. Run the targeted `TestSerifDimensions.test_mixed_sources_and_manual_priority` regression and full existing pytest and offscreen unittest discovery once each. To avoid repetition, the targeted result may be extracted explicitly from the full verbose pytest run rather than launching an additional invocation. Use `python -m pytest -v` and `python -m unittest discover -s tests -v` with QT_QPA_PLATFORM=offscreen and PYTHONPATH=src, in the project environment. Confirm the targeted assertions and other prior assertions now execute, and relevant routing, independent reference, duplicate, Name isolation, CLI/GUI coverage still passes. No further compile check or repeated suites unless needed to diagnose a specific failure; stop for Lead if red.
3. If suites pass, use the same local session for two bounded read-only checks needed for Part 2:
   - Synthetic provenance: compare the 759 Priconne destination PNGs with the actual current Quria working-tree draft/render sets, existing run manifests and hashes (the previous comparison used HEAD, not necessarily the latest render). Identify matching set/run and coverage or report precisely what is missing. Do not regenerate, overwrite, move or select an authoritative set without evidence.
   - Loader semantics: inspect installed AlphaSwap.dll identity/version/hash and config, and any already accessible matching source or authoritative behavior evidence. Check recursively loaded scope, ignored paths, case and hash-suffix key normalization, and collision handling against Quria validator assumptions. Read-only existing inspection tools only; no installing new tools, launching the game, altering DLLs, or speculative code changes. If source/evidence is unavailable, provide the exact unresolved questions and DLL identity for Lead follow-up. Avoid broad investigations; report blockers rather than retry loops.
4. Publish one concise report to A under Quria/Reports/2026-12-18-serif-part-1-reverification.md (unique suffix if needed). State exact commands, counts, target result, preservation, evidence links or local pointers, and separate verdicts: Part 1 PASS/FAIL/BLOCKED; synthetic provenance VERIFIED/UNVERIFIED; AlphaSwap semantics VERIFIED/UNVERIFIED. Prior 519 excess duplicates are pre-migration state, not new Part 1 defects; zero active collisions remains a Part 2 gate. No source changes, new tests, docs changes, asset operations, commits, pushes, merges, version bumps, promotions or Name activation. If any test fails, report it and stop rather than expanding work. No migration authorization.

One report and link only; owner invokes recipient. No further Smart Agent unless an evidenced defect requires correction.
