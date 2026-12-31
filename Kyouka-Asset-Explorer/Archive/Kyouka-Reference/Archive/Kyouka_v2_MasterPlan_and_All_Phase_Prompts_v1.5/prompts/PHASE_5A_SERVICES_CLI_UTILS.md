# CODEX PROMPT — PHASE 5A: AppServices, P1 Utilities and Headless CLI

**Prerequisite:** Phase 4 G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_5A.md, this prompt and Phase 4 G8 only.

**Allowed files:** src/kyouka/services.py, cli.py, main.py; db/master_db.py only for raw export API; db/extracted_fts.py; context/bepinex_guard.py; tests/test_phase5a_*.py. Do not create UI or edit pipeline internals.

## Tasks

1. Implement AppServices as the sole composition root. It owns one instance of each service and exposes sync, DB update, job run, extracted index/reindex, raw DB export and close.
2. AppServices orchestrates runner, inventory, handoff-before-prune and extracted FTS after successful story/subtitle conversion.
3. CLI parses arguments and calls AppServices; no lower-level orchestration.
4. Implement read-only raw DB export with allowlisted identifiers, bound filter values, no *_translation, CSV BOM/JSON/INSERT-only.
5. Implement local extracted FTS and recursive exact-basename read-only BepInEx guard.
6. Implement sync, delta report, fetch, export-db, help/version. Include --truth-version N.
7. Argparse --acknowledge must be nargs='?', const='all', default=None, choices=['all','cdn','db']. Omitted flag never acknowledges.
8. Glob is case-sensitive logical_path only on active snapshot. Movie/Sound opt-in and T5 >500 MB safety cannot be bypassed.
9. main.py dispatches CLI args without PySide6; no args lazily launch GUI.

## Exit tests

AppServices DI and lifecycle, complete job orchestration, handoff-before-prune, extracted hook, idempotent reindex, BepInEx matching, safe exports, acknowledgement omitted/explicit, exact IDs, glob/opt-in/bulk guard and CLI no PySide6 import. G8 with AppServices API. Stop before Phase 5B-1.
