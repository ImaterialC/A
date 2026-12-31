# CODEX PROMPT — PHASE 5B-1: GUI Shell, Kyouka Branding and Queue

**Prerequisite:** Phase 5A G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_5B1.md, this prompt, Phase 5A G8 and docs/build/INTERFACE_LEDGER.md.

**Allowed files:** pyproject GUI extra only; src/kyouka/ui/workers.py, main_window.py, tree_panel.py, asset_table.py, queue_dock.py, theme.py, resources and dialogs for About/Support; relevant copied assets; tests/test_phase5b1_*.py. Do not edit AppServices or lower-level service modules.

## Tasks

1. Implement MainWindow using injected AppServices-compatible service object.
2. Implement 3-panel shell, toolbar, folder-only navigation, Raw CDN Path toggle, dynamic Smart Views and paginated table.
3. Add Convert after extraction checkbox. Pass its value to AppServices preflight/build; do not implement independent pipeline logic in UI.
4. Add separate Audio and Video status lamps and user-triggered Verify action. No conversion process on startup.
5. Copy temporary Misora Splash_N.jpg, icon and relevant generic utility icons as specified by annex. Exclude game-character and translation-only icons.
6. Implement Qt-native splash; do not import Tkinter splash.py.
7. Recreate About and Support dialogs based on Kyouka-Reference beta screenshots. Use only verified product/license/support links.
8. Inspect KyoukaV.jpg and derive/document exact Kyouka theme tokens and contrast checks. Do not guess color hex values.
9. Implement ServiceWorker and dedicated QThreadPool. Set QRunnable autoDelete false and retain strong references until GUI-thread completion.
10. Implement queue progress, pause/cancel/retry and deferred close.

## Exit tests

Offscreen QApplication, DI, panels/toolbars, Convert propagation, tool lamps, no startup tool execution, splash/resource load and no Tk import, icon allowlist, visual token evidence, About/Support, navigation, pagination, queue lifecycle, QRunnable retention, deferred close and stdout/stderr None. G8 and stop before Phase 5B-2.
