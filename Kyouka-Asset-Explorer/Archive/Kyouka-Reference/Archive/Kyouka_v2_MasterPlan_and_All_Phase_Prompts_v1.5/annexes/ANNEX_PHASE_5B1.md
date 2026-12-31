# Annex — Phase 5B-1: GUI Shell and Core Navigation

## Layout and ownership

MainWindow owns a dedicated QThreadPool(self), active-worker strong references and close lifecycle. Never use QThreadPool.globalInstance. All AppServices calls run off the GUI thread.

MainWindow constructor accepts an injected AppServices-compatible service object and optional settings/parent. Tests use fake/synthetic services and temporary paths.

## Required UI

- Three panels: left tree/Smart Views ~17%, center AssetTable ~63%, right Context Drawer placeholder ~20% (implemented in 5B-2).
- Toolbar: MasterDB status + Check/Update DB; CDN TruthVersion + Sync CDN; Delta count badge; search scope Catalog | DB → CDN | Extracted; Settings placeholder; Export Raw DB action completed in 5B-2.
- Search shell uses cancellable workers; 5B-1 implements Catalog; 5B-2 implements DB→CDN and Extracted.
- Left tree shows folders/groups only; never 100k leaves. Raw CDN Path toggle switches to path-segment grouping.
- Smart Views: New & Modified; Database-Linked; rule views for STORY-01/02/03, UNIT-01/02, EVENT-02, ITEM-01 and VISUAL-01; Textures & UI by tree-group membership; Movies/Sound opt-in. Never invent Main/Bond/Side views.
- Center table paginates via canFetchMore/fetchMore, page size 500. Columns: checkbox, Asset Name, Resolved Context (first +N), Class, Size, CDN Status, Local Stage, optional BepInEx badge. Text-first ordering.
- Folder selection stores SelectionSpec; never materialize full catalog.
- Dry-run reports count/bytes, verified cached bytes, new download bytes and free space on both drives.
- Queue dock shows Download/Extract/Convert progress, Pause preserves .part, Cancel deletes .part, Retry Failed and English logs.

## Shutdown

On close: disable interactions; request cancellation; wait 5 seconds for the dedicated pool. If workers remain, set _pending_close, ignore close event and retain services/DB resources. When the last worker finishes on the GUI thread, schedule close again; second close performs orderly AppServices shutdown. Never close DB while a worker remains. Use short network timeouts and per-chunk cancellation.

GUI logging must work when stdout/stderr are None. Use file/UI queue logging; never bind StreamHandler to missing streams.
