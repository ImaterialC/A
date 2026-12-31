# CODEX PROMPT — PHASE 5B-2: Context, Search, Delta, Settings and Export UI

**Prerequisite:** Phase 5B-1 G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_5B2.md, this prompt, Phase 5B-1 G8 and docs/build/INTERFACE_LEDGER.md.

**Allowed files:** src/kyouka/ui/context_drawer.py, delta_view.py, settings_dialog.py and main_window.py; tests/test_phase5b2_*.py. Do not redesign Phase 5B-1 shell or worker lifecycle. Do not edit AppServices.

## Tasks

1. Implement Context/Glossary Legend/Raw Metadata with provenance and many-to-many contexts.
2. Complete Catalog and DB→CDN search (P0) and Extracted local-only text search (P1) via AppServices.
3. Respect FTS missing/building/ready states and DB-only toggle default false.
4. Complete separate CDN/DB Delta views with exact-ID acknowledgement and queue filters.
5. Complete Settings with unknown-key preservation, absolute/relative path semantics and external tool paths.
6. Add Export Raw DB action via AppServices; no arbitrary SQL or query DSL.
7. Reuse Phase 5B-1 worker and deferred-close behavior. All heavy work stays outside GUI thread.

## Exit tests

Many-to-many context, provenance, UNKNOWN fallback, FTS status, correct search priorities, local-only Extracted behavior, DB-only toggle, Convert/media opt-in, Delta filters/acknowledgement, Settings round-trip, tool-path status, export UI and offscreen close. G8 and stop before Phase 6.
