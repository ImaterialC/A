# R4 Audit Reconciliation — v1.5 to v1.6

## Overall decision

Keep the v1.5 architecture. Do not restart the masterplan or switch languages/frameworks. R4Qwen, R4GPT and R4Gemini independently identified several contract gaps that could force cross-phase rewrites. v1.6 incorporates the shared blockers and the strongest non-conflicting edge-case findings.

## Adopted — must be fixed before Phase 1A

1. **Archive tag status:** R4GPT and R4Gemini correctly noticed that the KAE remote legacy-v1-archive tag exists. Direct API verification confirms annotated tag object daf8ac17358c4e64d82e699be1a115a04a8c7ac7 → commit 089f8aa98ccb5508b2c64497b1aff16950dee289. Reject v1.5 instructions to create or move the tag.
2. **Config ownership:** Phase 1A must not create settings/tree/presets whose schema is defined only in Phase 1B. Phase 1A owns glossary.json only; Phase 1B owns settings, tree rules and presets.
3. **StateStore API:** Phase 1B defines generic read/write APIs usable by every later phase. Later modules never access the writer connection directly.
4. **local_inventory diagnostics:** add error_code and detail so 403/404/410 terminal states do not require a later DDL change.
5. **FTS metadata:** only content is indexed by trigram; metadata fields are UNINDEXED. Remove unused entity_type/entity_id fields rather than leaving an unpopulated schema promise.
6. **Resolver dispatch:** story_detail dispatches to STORY-01 only. UNIT-02 uses unit_id from unit_data and bulk reverse scan, never a story_id masquerading as unit_id.
7. **Resolver grammar:** support evidence-backed zero-padding with <column:07d>; add the story_id=11 → a/storydata_0000011.unity3d test.
8. **Bulk guard:** remove orphan label T5; use explicit configurable 500 MB threshold, with the same effective preflight decision in CLI and GUI.
9. **Path safety:** validate logical paths before filesystem joins, atomically publish outputs and detect handoff basename/hash conflicts.

## Adopted — phase-specific contract fixes

- Complete AppServices public facade before GUI phases, including tree summary, paginated assets, Smart Views, context, search, preflight/job construction, Delta, settings, export and tool status.
- Include read-only resolver source table in Phase 2B allowed inputs.
- Correct ITEM-01 multi-binding behavior and VISUAL-01 multi-output behavior.
- Add optional verified label columns to resolver SELECT only after PRAGMA validation and allowlist quoting.
- Index tree_group independently from asset_class.
- FTS cancellable queries use their own short-lived read-only connection so conn.interrupt cannot cancel unrelated readers.
- Downloader validates Content-Range start/total/length before appending resumed bytes.
- Download work stays in parent/ThreadPool; Unity native extraction/conversion stays in child processes, including sequential retry after pool crash.
- No-PK DB delta preserves duplicate multiplicity; set-only EXCEPT semantics are insufficient.
- Qt QRunnable workers use setAutoDelete(False), retaining strong references until finished is handled on GUI thread.
- Create a small docs/build/INTERFACE_LEDGER.md to cut repeated source-reading in integration sessions.
- Add single-instance data-directory lock, bounded log rotation and frozen texture/Sprite smoke tests.
- First-run without MasterDB is a supported state; CDN, download and pipeline features remain available.

## Modified rather than copied blindly

### WAL / immutable behavior

R4Qwen is right to flag WAL risk, but a tracked -shm sidecar by itself does not prove pending WAL pages. v1.6 checks DB header bytes 18/19 and actual sidecar size/state. Never use immutable reads when uncheckpointed WAL content may be required. Normalize only Kyouka-owned staged DB copies to DELETE journal mode before promotion. Legacy user DB remains untouched and uses a non-immutable read-only connection when WAL participation is required.

### 403 semantics and version probing

Adopt +100 as the configurable default version probe step based on R4Qwen's sampled evidence, with a mandatory live recheck. Do not interpret arbitrary HTTP 403 responses as “version missing”; require the known S3 response signature and a verified neighboring manifest.

### Search priority

Keep Catalog and DB → CDN as P0 navigation tools. Extracted text FTS is P1 and searches only local downloaded/decoded files. Do not build a global remote-content search or query DSL.

### Product requests

- Convert toggle: accepted into P0 GUI/CLI, represented by effective stop_at to avoid a second pipeline state.
- Audio/Video status lamps: accepted into P0 GUI; tool binaries remain external and are not bundled.
- Splash/icon/About/Support/Kyouka theme: accepted into Phase 5B-1 and Phase 6 packaging.
- CYSP → Spine .skel: accepted as isolated P2 Phase 7, not a core-release blocker.

## Rejected or corrected R4 statements

- R4Qwen's statement that the remote archive tag was empty is stale; direct remote tag verification disproves it.
- Do not change the KAE evidence table merely to match a resolver summary. Its first seven-column source table remains authoritative and read-only for implementation.
- Do not assume every 403 means missing, every .cysp is a valid rig component, or the legacy Spine builder supports every unit. These require evidence and explicit diagnostics.
- Do not port the Misora Tkinter splash module into PySide6. Reuse artwork and visual behavior, but implement the window with Qt.
- Do not copy every Misora asset indiscriminately. Exclude game-character assets and translation-only icons from Kyouka's generic UI pack.

## Token and execution efficiency

- Keep phase prompts short; schemas live in annexes.
- Append public signatures to Interface Ledger at each G8; integration phases read that ledger instead of re-reading every earlier module.
- Consolidate Phase 2B resolver bindings into one compact table and one query-shape section.
- Run tests from synthetic fixtures; only owner-local real assets are used for golden verification.
