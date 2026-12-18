# M-GCV3-01B — RT-01 verification brief

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Chores Agent
Topic: Verify isolated display composer before publication
Reply-to: [Smart implementation report](https://github.com/ImaterialC/A/blob/4740cbda5b8b028a4abfc96a0bf51574259ee8a2/Mimi/Reports/2026-12-18_M-GCV3-01B_Display_Composer_Implementation.md)

## Lead reconciliation

- Remote main directly verified at 75280fe67d797974c48ec66a6a56c5097f696e15; no open PRs or remote 01B branch.
- Report matches the [approved bounded execution brief](https://github.com/ImaterialC/A/blob/fcc79dfc0f34033698a8445353575f389da68443/Mimi/Comms/2026-12-18_M-GCV3-01B_Display_Composer_Execution.md). Two untracked files and no tracked edits are reported. New composer isolates authoritative unit precedence and lexical-only resolution; custom display preserved without inventing optional components. No reported blocking design decision.
- Quick py_compile exit 0 is reported, not independent runtime verification. Actual source still local/unpublished; source/test assertions and local hashes have not yet been independently reviewed by Lead. **READY FOR TESTING, not acceptance or integration.**
- One local Chores track; no new Smart coding, planning, full census, CI setup or meeting needed. No publication authority in this brief.

## Chores execution prompt

```text
Task: Independently verify M-GCV3-01B on the exact reported local files. Do not implement repairs.

Preflight:
- D:\Leave-it-to-Mimi; origin ImaterialC/Leave-it-to-Mimi; branch feat/m-gcv3-01b-display-composer; expected HEAD 75280fe67d797974c48ec66a6a56c5097f696e15.
- git rev-parse HEAD; git branch --show-current; git remote get-url origin; git ls-remote origin refs/heads/main; git status --short --untracked-files=all; git diff --name-only HEAD; git diff --cached --name-only. Verify expected base/origin, exactly two untracked files and no tracked/staged changes. Check binary SHA-256:
  src/mimi/extract/glossary_v3_display.py = fe84fb5ed6b62392e0b1e536d1e6d17352b293807a3e0e33473e07ead71889ad
  tests/test_glossary_v3_display.py = 0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508
- Report and stop on mismatch without altering any file or branch.

Run in order, recording actual command, exit code and output summary. Stop on unexpected failure; preserve the first relevant failure/traceback, do not repair:
1. py -3.12 -m pytest -q tests/test_glossary_v3_display.py tests/test_glossary_v3_loader.py tests/test_glossary_v2.py
2. py -3.12 -m pytest -q
3. py -3.12 -m ruff check src/mimi/extract/glossary_v3_display.py tests/test_glossary_v3_display.py
4. py -3.12 -m ruff check src tests

5. RT-01 independent upstream display projections (new evidence, not the synthetic test copies):
   - Read binary-safe git blob bytes from local C:\[Gacha]\PriconneRe-TL at 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b, docs/glossary/conformance_vectors.json and glossary.json; don't switch or mutate upstream. If local object genuinely unavailable use the equivalent pinned GitHub source, identify source and do not silently use mutable master. Use disposable temp files and the new composer/validated snapshot only, not upstream executable code.
   - Load manifest's exact fixtures.base via loader. Execute the three actual compose cases: unit-override (190102, ignored => Mira (Guest)), npc-display (190103, ignored => Guest), variant-display (ミラ（夏） => Mira (Summer), lexical-only; manifest has no unit ID). Inspect actual API signatures. Record expected/actual display and relevant stems; include synthetic ref-only override 190101 => Mira (Summer), and NPC suffix suppression on a variant-bearing input. Verify lexical-only lookup does not use ID-specific overrides. Label these display projections, not full manifest certification.
   - Verify pinned production JSON exact SHA-256 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756; load it with 01A, exercise the 01B composer. If the previously used local MasterDB is available, read only those unit_data names for 103601, 111101, 125101, 139301, 112501, 427101 using mode=ro&immutable=1 + query_only, no DB writes/sidecars, no broader census. Record JP input, observed display and stem; compare to previously reported accepted examples Kyouka, Kyouka (Halloween), Tamaki (Café) / Tamaki(Cafe)_125101 (use canonical pinned spelling), Maho (GuP), Rin (Deremas), Skull Father (no NPC suffix). These are targeted evidence, not full DB validation. If a required artifact is unavailable, mark affected check UNVERIFIED explicitly rather than guessing. Real-data DB probes are optional and subsequent read-only coverage remains separate.

Postflight: repeat HEAD, status and binary hashes; assert the exact source/test bytes unchanged. No changes to source or tests, no git add/commit/push/PR/merge, no data/DB migration, no production activation. Do not run paid APIs. Publish the concise verification report to ImaterialC/A Mimi/Reports/ with exact revision/file hashes, command results, observed pinned cases, PASS/FAIL/UNVERIFIED and any blocker; return link. If any check fails, stop.

Reference implementation report: https://github.com/ImaterialC/A/blob/4740cbda5b8b028a4abfc96a0bf51574259ee8a2/Mimi/Reports/2026-12-18_M-GCV3-01B_Display_Composer_Implementation.md
```

## Next gate

Lead reviews the returned verification before authorizing any source publication. Owner approval is required for commit/push/PR; after publication Lead independently inspects exact source/test bytes, audit and applicable merge gates. Runtime selection, extraction, and broader coverage stay parked until 01B integration.
