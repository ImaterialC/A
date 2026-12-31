# Annex — Phase 5B-1: GUI Shell, Kyouka Branding and Queue (v1.7)

## Layout and worker ownership

MainWindow uses an injected AppServices-compatible object and owns a dedicated QThreadPool(self), active-worker strong references and deferred-close lifecycle. Do not use QThreadPool.globalInstance.

All AppServices operations that touch network, filesystem, FTS, SQLite or Unity run outside the GUI thread.

For QRunnable workers, call setAutoDelete(False). Retain the Python wrapper in an active-worker registry until its finished signal is handled on the GUI thread; only then remove it. Do not access a deleted C++ QRunnable through a stale Python reference.

## Required shell

Use a balanced three-panel layout:
- left navigation tree and Smart Views;
- central paginated AssetTable;
- right Context Drawer placeholder, completed in Phase 5B-2.

Toolbar/menu contains:
- MasterDB status and Check/Update DB;
- CDN TruthVersion and Sync CDN;
- Delta badge;
- search scope selector Catalog | DB → CDN | Extracted;
- Convert after extraction checkbox;
- Audio tool status lamp and Video tool status lamp;
- Settings, About and Support actions;
- Export Raw DB action wired in Phase 5B-2.

Convert toggle default comes from settings. It is a job-planning control, not a permanent mutation of asset metadata. When unchecked, preflight/build sends convert_enabled=false to AppServices, which freezes effective stop_at=extract for eligible jobs. It never bypasses download/extraction or opts into Movie/Sound.

## Audio and Video tool lamps

Show two separate compact indicators:
- Audio: vgmstream executable.
- Video: UsmToolkit executable and ffmpeg if the configured video operation requires it.

States: Ready, Missing, Unverified or Error. Use text/tooltip as well as color; color alone is insufficient. Phase 5B-1 displays the status returned by AppServices. It must not duplicate filesystem probing logic in UI.

Provide a user-triggered Verify / Check Now action. Do not run media conversion, download tools or execute arbitrary command strings during startup.

## Splash and application icon

Copy temporary image assets from ImaterialC/Misora-Editor/assets into Kyouka's own assets folder:
- one or more Splash_1.jpg through Splash_8.jpg;
- misora.ico and/or misora_chibi.png as temporary application artwork;
- generic icons only where relevant from assets/icons.

The owner will replace temporary art later. Keep all paths in a centralized resource map so asset replacement does not require code edits.

Reimplement splash behavior natively for PySide6 (QSplashScreen or a frameless Qt widget). Do not import or port assets/splash.py or its Tkinter event loop. Display one image, Kyouka name, application version and a short startup status. Splash must be dismissible/timeout-safe and must not block initialization or hide startup errors.

Bundle the images/icons through Qt resource files or get_resource_path. Verify both source and frozen EXE can locate them.

## Icon selection restrictions

Prefer generic utility icons relevant to datamine/catalog: folder, search, refresh, save, copy, check, cancel, plus, close, previous/next, pin, player and support platform icons only when actual support links are configured.

Do not copy caravan_buddy_icon_* game assets. Do not copy language-translation-icon.png, MTL or translation-specific controls. Do not introduce game-character art as generic toolbar icons. Keep icon references centralized.

## About, Support and theme

Use beta/About.jpg and beta/support.jpg as layout/reference screenshots, not as assets to embed. Recreate the content/layout as native Qt dialogs.

About dialog includes product name, version, concise purpose, license and verified project links. Support dialog includes only owner-confirmed donation/contact destinations. Do not invent Ko-fi/Patreon/PayPal URLs or populate unconfirmed accounts.

Use beta/KyoukaV.jpg as the authoritative visual theme reference. During implementation, inspect the image directly, derive a small palette token set (window, surface, raised surface, primary, accent, text, muted text, border, success/warning/error) and document exact sampled hex values in the theme module. Do not guess the palette from the filename or unrelated Misora theme. Maintain readable contrast; target WCAG AA for normal text. The user may replace temporary art later without changing layout code.

## Navigation and queue

- Left tree shows folder/group nodes only; never materialize 100k leaf nodes.
- Raw CDN Path toggle switches to path-segment grouping.
- Smart Views are dynamic from active resolver rules; labels are based on validated evidence.
- Table pages via canFetchMore/fetchMore, default page size 500. Columns: checkbox, Asset Name, Resolved Context, Class, Size, CDN Status, Local Stage and optional BepInEx badge.
- Queue shows download/extract/convert stage, progress, pause (preserve .part), cancel (delete job temp), retry failed and English logs.
- Use common preflight before queue submission.

## Shutdown

On close disable interactions and request cancellation. Wait up to 5 seconds for the dedicated pool. If workers remain, mark pending-close and ignore close event; keep AppServices/DB alive. When the last worker finishes on GUI thread, schedule close again. Only then close AppServices. Do not destroy DB resources while a worker remains.

GUI logging must work with stdout/stderr=None using file/UI logging, never a StreamHandler bound to None.

## Tests

Offscreen QApplication, service DI, toolbar and panels, Convert toggle propagation, tool lamp state/tooltip, no startup tool execution, splash resource load, splash no Tkinter import, theme tokens from screenshot review, icon allowlist, About/Support link validation, dynamic Smart Views, folder-only tree, paginated table, queue lifecycle, setAutoDelete(False), deferred close auto-finalization and stdout/stderr=None.
