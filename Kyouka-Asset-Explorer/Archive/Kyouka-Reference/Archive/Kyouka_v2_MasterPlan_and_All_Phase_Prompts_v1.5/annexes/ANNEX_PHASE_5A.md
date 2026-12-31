# Annex — Phase 5A: AppServices, P1 Utilities and CLI

## Composition root

Create src/kyouka/services.py with AppServices(settings, optional dependency overrides). It owns one StateStore, MasterDB, FtsIndex, Resolver, PipelineRunner, downloader and context services. Public methods:
- sync_cdn(force=False, truth_version=None)
- update_db()
- run_jobs(jobs, progress_cb=None, cancel_event=None)
- index_converted(results)
- reindex_extracted()
- export_db(table, format, output, optional exact filter)
- close()

AppServices may import core, cdn, db, context, delta and pipeline; never UI or PySide6. It is the sole orchestration root. CLI and MainWindow call its public methods; they do not wire lower-level modules independently.

run_jobs coordinates runner results, inventory updates, RAW handoff before pruning, and extracted_fts indexing after successful story/subtitle conversion. AppServices enforces retention.

MainWindow later receives an AppServices-compatible object. Tests inject a fake/synthetic object and temporary paths; production directories are never touched by unit tests.

## P1 utilities

- export_raw_rows reads master.db read-only. Validate table names against sqlite_master, quote identifiers, bind filter values and omit *_translation. Export CSV UTF-8 BOM, JSON or INSERT-only SQL.
- extracted_fts indexes local converted story/subtitle/text files only, dedupes on logical_path+md5_hash, trigram >=3 and escaped LIKE <3.
- reindex_workspace scans workspace/converted and joins output_path to local_inventory; idx_local_inv_output_path avoids repeated full scans. Never derive full MD5 from abbreviated output folder.
- BepInEx guard is read-only, recursive and exact case-insensitive basename.

## CLI

- --help / --version
- sync [--db] [--force] [--truth-version N]
- delta report [--format md|csv|json] [--out PATH] [--acknowledge [all|cdn|db]]
- fetch [--preset NAME | --filter CASE_SENSITIVE_GLOB] [--stop-at download|extract|convert] [--handoff] [--dry-run] [--allow-bulk] [--yes]
- export-db --table NAME --format csv|json|sql --out PATH [--where-column NAME --equals VALUE]

Argparse acknowledgement is exact: nargs='?', const='all', default=None, choices=['all','cdn','db']. Omitted option never acknowledges. Acknowledge only report target IDs and print them.

No arbitrary SQL string or query DSL. Validate identifiers and bind values. Movie/Sound opt-in and T5 >500 MB guard cannot be bypassed by glob/include.


## AppServices lifecycle and ownership

AppServices is instantiated once by CLI or GUI. It owns Store, MasterDB, FTS, Resolver, PipelineRunner and services. Its close sequence:
1. Stop accepting new jobs and signal cancellation.
2. Await active download/pipeline/FTS workers.
3. Shut down PipelineRunner process pool.
4. Wait for MasterDB reader leases to drain; close MasterDB.
5. Call StateStore.close() using the writer-thread sentinel sequence from Phase 1B.
This ordering occurs only after all UI/CLI workers have completed. AppServices owns inventory writes, handoff-before-prune and extracted FTS indexing.
