# CODEX PROMPT — PHASE 5B-2: Context, Search, Delta, Settings and Export UI

**Prerequisite:** Phase 5B-1 G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_5B2.md, this prompt and Phase 5B-1 G8 only.

**Allowed files:** src/kyouka/ui/context_drawer.py, delta_view.py, settings_dialog.py, main_window.py; tests/test_phase5b2_*.py. Do not redesign the Phase 5B-1 shell or worker lifecycle.

## Tasks

1. Implement Context/Glossary Legend/Raw Metadata tabs using provenance and list-valued reverse contexts.
2. Complete DB→CDN and Extracted search via AppServices; respect FTS missing/building/ready; Include DB-only defaults false.
3. Complete Delta View with independent CDN/DB baselines, content-only warning and exact-ID acknowledgement.
4. Complete Settings with nested unknown-key preservation and absolute/relative path semantics.
5. Add Export Raw DB action using AppServices; no arbitrary SQL or query DSL.
6. Keep all work in workers and reuse Phase 5B-1 close behavior.

## Exit tests

Many-to-one context, provenance, UNKNOWN fallback, FTS status, DB-only toggle, local-only extracted search, Delta warning/filters, exact acknowledgement, settings round-trip, export UI and offscreen close. G8. Stop before Phase 6.
