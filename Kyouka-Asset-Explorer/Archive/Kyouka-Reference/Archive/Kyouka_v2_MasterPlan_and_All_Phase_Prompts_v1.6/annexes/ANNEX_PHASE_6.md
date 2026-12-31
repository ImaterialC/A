# Annex — Phase 6: Optional Media, Tool Health, Packaging and v2.0.0 Release (v1.6)

## External media adapters

External binaries are user-supplied. Do not bundle, redistribute, auto-download or install UsmToolkit, vgmstream or ffmpeg.

- USM video: UsmToolkit demux/conversion followed by ffmpeg mux where required by the verified workflow.
- ACB/AWB audio: vgmstream conversion. Co-stage a local sibling partner if present. If ACB has no local AWB, attempt verified embedded conversion first; if that fails, return a specific missing-AWB-partner result.
- Multi-subsong outputs use deterministic Windows-safe names.
- Raw .usm/.acb/.awb remain available and untouched even when tool is missing.

Adapters use argument arrays with subprocess.run; never interpolate paths into shell commands or use os.system. Validate return code and expected output file, size and media signature. Write to staging and atomically publish only after validation.

## Tool health probes

AppServices returns independent audio/video states:
- Ready: configured executable exists, can be safely invoked with a documented non-converting version/help probe, returns an expected successful result and any required dependency (e.g. ffmpeg) is resolved.
- Missing: configured executable path absent.
- Unverified: file exists but the probe cannot prove compatibility, or a dependency is unresolved but not yet classified as a hard error.
- Error: probe fails unexpectedly or binary is incompatible.

No conversion is launched during startup. Explicit Verify action may run a short bounded probe. Missing tool returns MISSING_TOOL, preserves RAW cache and leaves the job retryable.

## Converter integration

Phase 3B provides a converter registry and stable handler interface. Phase 6 registers media adapters through AppServices/services.py only. Do not rewrite PipelineRunner internals. Movie/Sound remain opt-in at selection and CLI level.

## Packaging

- Separate cli_entry.py and gui_entry.py; both call multiprocessing.freeze_support first.
- GUI entry invokes kyouka.ui.main_window:launch_gui; CLI never launches GUI.
- Two EXE targets share one onedir COLLECT: GUI console=False, CLI console=True.
- Bundle defaults, glossary, tree rules, presets, Qt resources and resolver evidence. Do not bundle user_labels.json, MasterDB, manifests, CYSP, game bundles or external media tools.
- Use pathex=src. Collect native dependencies/data only when evidenced by actual installed packages/build warnings; do not blindly collect every submodule.
- Frozen smoke tests cover app startup, resource lookup, SQLite FTS5, Unity Texture2D and Sprite decoding in child process, CLI invocation from another working directory, GUI console=False and missing-tool UX.
- THIRD_PARTY_NOTICES contains only dependencies shipped in the application. External tool links and license notices are documentation, not bundled binaries.

## Release

Run tests before version bump. Core release v2.0.0 is a separate release commit after packaging and frozen smoke pass. Re-run full tests after bump and verify importlib.metadata version equals kyouka.__version__.

The optional Phase 7 Spine builder does not block v2.0.0. It is a separate v2.1.0 extension after owner-local format and parity tests pass.

## Tests

Mocked subprocess adapters, missing tool status, invalid binary/probe, audio with and without AWB partner, multi-subsong naming, output signature validation, raw cache preservation, converter registry, freeze_support entrypoints, PyInstaller onedir, resource loading, frozen Unity smoke, license notices and full suite.
