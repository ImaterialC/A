# Annex — Phase 6: Optional Media, Packaging and Release

## Media adapters

- Strictly opt-in. Raw .usm/.acb/.awb remain usable without external tools.
- Stage hash-named cache files in temp directories under original CDN basename + extension. Hardlink with copy fallback.
- USM: UsmToolkit demux then ffmpeg mux. Missing tool returns MISSING_TOOL and preserves raw.
- ACB/AWB: use vgmstream. Co-stage local sibling partner if present. If ACB has no local AWB, attempt embedded conversion first; if conversion fails, report a specific missing-AWB-partner result instead of generic decoder failure.
- Multi-subsong outputs use deterministic Windows-safe names.
- Phase 3B exposes a converter registry. Phase 6 registers movie/audio handlers through AppServices/services.py. Do not rewrite PipelineRunner internals.

## Frozen entrypoints

- cli_entry.py calls multiprocessing.freeze_support first, dispatches CLI and never launches GUI.
- gui_entry.py calls freeze_support first and directly imports GUI launch from kyouka.ui.main_window. Do not package main.py as both executables.
- PyInstaller Analysis uses pathex=['src']; collect only required data/native extensions based on actual installed packages and build warnings. No speculative dependency list or blind collect_submodules sweep.
- Two EXE targets share one onedir COLLECT: GUI console=False, CLI console=True. GUI logging handles stdout/stderr None.
- Bundle defaults/glossary/tree/presets and resolver evidence; do not bundle user_labels.json.
- Capture pip freeze, UnityPy version and tested PySide6 version. THIRD_PARTY_NOTICES lists only dependencies actually shipped; external tools are user-supplied, not bundled.

## Release

Run tests before version bump. Bump to 2.0.0 in a separate release commit, then rerun all tests and frozen smoke. Verify importlib.metadata version == kyouka.__version__.
Document queue is not persisted: resume uses .part, local inventory and re-selection. Document snapshot/history growth; pruning stays an owner decision.
