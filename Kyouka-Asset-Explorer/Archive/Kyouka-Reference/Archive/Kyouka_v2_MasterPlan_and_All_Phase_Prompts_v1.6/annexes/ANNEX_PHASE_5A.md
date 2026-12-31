# Annex — Phase 5A: AppServices, Utilities and Headless CLI (v1.6)

## Composition root

Create services.py with AppServices(settings, optional dependency overrides). It owns exactly one instance of StateStore, MasterDB, FtsIndex, Resolver, PipelineRunner, downloader, glossary/context services, Delta services and settings/tool-status services.

AppServices is the sole orchestration boundary. CLI and GUI must not create their own low-level DB or pipeline stacks.

## Required public facade

The following public surface must be frozen in Phase 5A before GUI work begins. Return immutable DTOs/dataclasses or primitive structures; never expose sqlite3 connections, cursors, Qt objects, mutable internal registries or low-level service ownership.

- lifecycle/status: close(), get_status_snapshot(), get_master_db_status(), get_cdn_status(), get_delta_badges()
- tools: get_tool_status(), verify_tool(tool_id, explicit_user_request=True)
- catalog/navigation: get_tree_summary(snapshot_id), get_smart_views(snapshot_id), get_raw_path_nodes(snapshot_id), get_asset_page(selection_spec,page_key,page_size)
- selection/jobs: preflight_jobs(selection_spec,stop_at,convert_enabled,media_opt_in), build_jobs(...), run_jobs(jobs,progress_cb,cancel_event)
- context: get_asset_context(pool,logical_path), get_glossary_entries(query)
- search: search_catalog(query,...), get_db_fts_status(), rebuild_db_fts(), search_db_to_cdn(query,...), get_extracted_fts_status(), reindex_extracted(), search_extracted(query,...)
- delta: get_cdn_delta(...), get_db_delta(...), build_delta_jobs(...), acknowledge_delta(target_ids,domain)
- DB export: list_exportable_tables(), get_exportable_columns(table), export_db(table,format,output,filters)
- configuration: load_settings(), save_settings(patch)
- main actions: sync_cdn(force=False,truth_version=None), update_db(), export_db(...)

The exact Python signatures and DTO shapes are documented in docs/build/INTERFACE_LEDGER.md during Phase 5A and are the GUI integration contract. No GUI phase may edit services.py or call lower-level modules directly.

## Job orchestration and safety

- AppServices computes effective stop_at before JobSpec is frozen. Convert disabled caps only eligible convert jobs at extract; it does not skip download/extraction.
- Movie and Sound require explicit media_opt_in, independently of Convert toggle.
- Download work and StateStore writes occur in parent/service layer. Unity process workers never write StateStore.
- Handoff happens before optional RAW pruning.
- Extracted FTS indexes only successful converted story/subtitle/text output.
- AppServices owns single-instance lock and bounded file logging. Logs go under data/logs with size/count rotation and never write binary/game assets.
- If MasterDB is absent, DB-related facade calls return a structured unavailable status; CDN, pipeline and export-independent functions continue.
- close() stops accepting new jobs, signals cancellation, waits for workers, shuts down runner, drains MasterDB leases, then closes StateStore.

## Bulk guard and disk confirmation

Use config cdn.bulk_confirm_mb=500. Apply one common preflight implementation to CLI and GUI. Calculate new uncached download bytes, not historical manifest size.

- Dry-run reports count and byte estimates without downloading.
- GUI shows item count, estimated download bytes and required free space, then requires explicit confirmation when above threshold.
- Interactive CLI requires explicit --allow-bulk; non-interactive CLI requires both --allow-bulk and --yes.
- Glob, explicit include and presets cannot bypass media opt-in or bulk guard.
- Remove the undefined legacy label T5 from all current docs/code.

## CLI contract

- --help and --version
- sync [--db] [--force] [--truth-version N]
- delta report [--format md|csv|json] [--out PATH] [--acknowledge [all|cdn|db]]
- fetch [--preset NAME | --filter CASE_SENSITIVE_GLOB] [--stop-at download|extract|convert] [--no-convert] [--include-movies] [--include-sound] [--handoff] [--dry-run] [--allow-bulk] [--yes]
- export-db --table NAME --format csv|json|sql --out PATH with safe exact filters only

Argparse acknowledgement uses nargs='?', const='all', default=None. Omitted flag never acknowledges. Print exact acknowledged IDs.
--no-convert caps convert at extract. --include-movies and --include-sound are independent explicit opt-ins. Convert never enables either.
No arbitrary SQL string, free-form WHERE clause or query DSL. Table/column identifiers are verified and quoted; values are bound.

## GUI entrypoint contract

Phase 5A defines main.py dispatch: --help/version/CLI subcommands do not import PySide6; no CLI subcommand lazily imports and calls kyouka.ui.main_window:launch_gui(services=None) -> int. The function name and import path are immutable after Phase 5A.

## Tests

AppServices facade contract, dependency injection, no-MasterDB startup, lifecycle ordering, single-instance lock, logging rotation, complete run orchestration, handoff-before-prune, extracted FTS hook, idempotent reindex, exact BepInEx match, safe export identifiers, acknowledgement omitted/explicit, include flags, --no-convert, bulk guard in interactive/noninteractive/dry-run CLI and no PySide6 import for CLI help.
