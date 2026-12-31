# CODEX PROMPT — PHASE 5A: AppServices, Utilities and Headless CLI

**Prerequisite:** Phase 4 G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_5A.md, this prompt, Phase 4 G8 and docs/build/INTERFACE_LEDGER.md.

**Allowed files:** src/kyouka/services.py, cli.py and main.py; db/master_db.py only for read-only export surface; db/extracted_fts.py; context/bepinex_guard.py; docs/build/INTERFACE_LEDGER.md; tests/test_phase5a_*.py. Do not create UI or edit PipelineRunner internals.

## Tasks

1. Implement AppServices as the sole composition root with the complete facade in ANNEX_PHASE_5A.
2. Freeze exact public method signatures and DTOs in INTERFACE_LEDGER.md; UI phases may not edit services.py.
3. Implement lifecycle, no-MasterDB behavior, inventory orchestration, handoff-before-prune and extracted FTS hooks.
4. Implement safe read-only raw DB export; identifiers allowlisted and values parameterized.
5. Implement local extracted FTS and recursive exact-basename read-only BepInEx check.
6. Implement CLI sync, delta report, fetch, export-db, help/version and GUI lazy dispatch.
7. Add --include-movies, --include-sound, --no-convert, --allow-bulk and --yes semantics exactly as specified.
8. Apply one common 500 MB bulk guard to CLI and GUI. Non-interactive CLI needs both --allow-bulk and --yes.
9. Implement single-instance lock and bounded log rotation if not already completed in Phase 1B.
10. Ensure CLI help/version and all CLI paths do not import PySide6.

## Exit tests

AppServices API contract, DI, no-MasterDB startup, lifecycle order, worker and inventory orchestration, handoff-before-prune, extracted index/reindex, BepInEx, exports, exact acknowledgement, media flags, Convert cap, bulk guard, help/version without PySide6 and Interface Ledger signatures. G8 and stop before Phase 5B-1.
