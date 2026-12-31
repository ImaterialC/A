# Annex — Phase 5A: AppServices, Utilities and Headless CLI (v1.7)

## Composition root and facade

AppServices(settings, optional dependency overrides) owns one instance of StateStore, MasterDB, FtsIndex, Resolver, PipelineRunner, downloader, context/glossary services, Delta services and tool-status services.

It is the only orchestration root. CLI and GUI never compose low-level DB/pipeline services independently.

Required UI-facing facade:
- lifecycle/status: close(), get_status_snapshot(), get_master_db_status(), get_cdn_status(), get_delta_badges()
- tools: get_tool_status(), verify_tool(tool_id, explicit_user_request=True)
- catalog: get_tree_summary(snapshot_id), get_smart_views(snapshot_id), get_raw_path_nodes(snapshot_id), get_asset_page(selection_spec,page_key,page_size)
- jobs: preflight_jobs(selection_spec,stop_at,convert_enabled,media_opt_in), build_jobs(...), run_jobs(...)
- context: get_asset_context(pool,logical_path), get_glossary_entries(query)
- search: search_catalog(...), get_db_fts_status(), rebuild_db_fts(), search_db_to_cdn(...), get_extracted_fts_status(), reindex_extracted(), search_extracted(...)
- delta: get_cdn_delta(...), get_db_delta(...), build_delta_jobs(...), acknowledge_delta(target_ids,domain)
- export: list_exportable_tables(), get_exportable_columns(table), export_db(...)
- settings: load_settings(), save_settings(patch)
- actions: sync_cdn(...), update_db(), export_db(...)

Exact signatures and DTOs are frozen in docs/build/INTERFACE_LEDGER.md. No GUI phase may edit services.py or call low-level services directly.

## Job orchestration

AppServices calculates effective stop_at before JobSpec is frozen. Convert disabled caps eligible jobs at extract. Movie/Sound remain separate explicit opt-ins. Only VERIFIED resolver matches can be queued.

Handoff happens before optional RAW pruning. Extracted FTS indexes only successfully converted story/subtitle/text output. If MasterDB is absent, DB-only facade methods return structured unavailable status while CDN/pipeline functions continue.

## Local Text Index preset

Expose a separately triggered Build Local Story/Subtitle Text Index P1 preset only if Phase 0 measured the subset and the owner approved it. Preflight reports count/bytes and required space before any download. It never auto-runs at startup and searches only local converted text.

## Bulk guard and CLI

Common 500 MB bulk guard shared by CLI and GUI. Calculate new uncached bytes, not historical manifest size. Interactive CLI requires --allow-bulk; non-interactive CLI requires --allow-bulk and --yes. GUI shows count, estimated bytes and explicit confirmation.

CLI:
- sync [--db] [--force] [--truth-version N]
- delta report [--format md|csv|json] [--out PATH] [--acknowledge [all|cdn|db]]
- fetch [--preset NAME | --filter CASE_SENSITIVE_GLOB] [--stop-at download|extract|convert] [--no-convert] [--include-movies] [--include-sound] [--handoff] [--dry-run] [--allow-bulk] [--yes]
- export-db --table NAME --format csv|json|sql --out PATH with safe exact filters only

Acknowledgement omitted means no acknowledgement. Print exact target IDs. No arbitrary SQL string or free-form query DSL.

## Misora handoff

Expose the configured handoff path and completed file path in the job result. A GUI action may open the exported file's containing folder; do not auto-launch Misora or assume its import root. A future optional Open with Misora action requires an owner-configured executable path.

## Tests

Complete facade contract, DI, missing-MasterDB startup, lifecycle order, inventory/handoff orchestration, Text Index opt-in gate, export safety, exact acknowledgement, Convert cap, media flags, 500 MB bulk guard and CLI help/version without PySide6.
