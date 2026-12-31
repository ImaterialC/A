# CODEX PROMPT — PHASE 5B-2: CONTEXT, DELTA & SETTINGS GUI (v1.4)

**Workspace:** D:\Kyouka-Asset-Explorer | **Runtime:** py -3.12, Windows 64-bit
**Prerequisite:** Phase 5B-1 G8 PASS.
**Facts You May Rely On:**
- Phase 5B-1 owns MainWindow shell, workers, tree, asset table, queue, and dedicated thread pool.
- Resolver reverse index can map one CDN path to multiple DB contexts.
- User labels are optional runtime state, not a bundled/tracked resource.

**Allowed Files to Create/Modify:** src/kyouka/ui/context_drawer.py, delta_view.py, settings_dialog.py, main_window.py, tests/test_phase5b2_context_delta.py. Do not redesign core widgets or thread lifecycle.

## 1. Scope

1. Context Drawer: Context, Glossary Legend, Raw Metadata tabs. Show verified DB records, related paths, glossary, provenance and local stages. Use First Seen and Last Content Change; do not claim Last Observed on no-op sync.
2. Reverse index values are lists; preserve many-to-one contexts. Display first context plus (+N), with a path to inspect all matches.
3. Delta View: separate CDN and DB baselines, mass-change banner based only on content changes, selective queueing via core/selection.py and delta/jobs.py. Movies/Sound remain opt-in. Acknowledgement targets exact IDs shown in report.
4. Settings Dialog preserves nested JSON structure and unknown keys. user_labels.json is optional runtime data and is not edited or bundled by this dialog.
5. Wire local extracted FTS search and Reindex Local Extracted action from MainWindow/service layer. Never import extracted_fts from pipeline/.
6. Keep all network, DB, FTS, index building and pipeline work in workers. Do not bypass Phase 5B-1 shutdown protocol.

## 2. Mandatory Tests

- Context provenance precedence and unknown-safe behavior.
- Multiple ResolvedContext values for one path are preserved and navigable.
- Delta warning ignores url_only/size_only; exact IDs acknowledged.
- Settings round-trip preserves unknown nested keys.
- Extracted FTS hook/reindex runs off the GUI thread and remains local-only.
- Offscreen close test confirms resources are released only after all workers finish.

## 3. Exit Gates

- Ruff if installed, non-slow tests, then full offscreen GUI suite.
- Confirm architecture boundaries and zero CUT leakage.
- G8 report + Public Interface Summary; stop before Phase 6.

Keep the visual hierarchy text-first: context, story/subtitle/text metadata and provenance take priority; texture preview is secondary and compact.