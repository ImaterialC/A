# CODEX PROMPT — PHASE 6: Media Adapters, Tool Health, Packaging and v2.0.0 Release

**Prerequisite:** Phase 5B-2 G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_6.md, this prompt, Phase 5B-2 G8 and docs/build/INTERFACE_LEDGER.md.

**Allowed files:** src/kyouka/pipeline/media_ops.py, src/kyouka/services.py (converter registration and tool probes only), src/kyouka/gui_entry.py, cli_entry.py, packaging/kyouka.spec, THIRD_PARTY_NOTICES.md, README.md, docs/ARCHITECTURE.md, docs/DEVELOPER_GLOSSARY.md, pyproject.toml, Qt resources, tests/test_phase6_*.py and version metadata. Do not refactor PipelineRunner.

## Tasks

1. Implement opt-in USM and ACB/AWB adapters using safe subprocess argument arrays, staging and output validation.
2. Implement vgmstream, UsmToolkit and ffmpeg health probes without launching conversions at startup.
3. Return MISSING_TOOL or UNVERIFIED without deleting raw data.
4. Register adapters through AppServices and the existing converter registry.
5. Create distinct GUI/CLI frozen entrypoints; call freeze_support first.
6. Bundle only required Qt assets, default config, glossary, tree/presets and resolver evidence. Do not bundle user data, MasterDB, game assets or external binaries.
7. Build onedir targets and test frozen resources, Unity Texture2D/Sprite decode and CLI from another working directory.
8. Capture dependency/version provenance and THIRD_PARTY_NOTICES for shipped packages only.
9. Run full suite and frozen smoke before bumping application version to 2.0.0 in a separate release commit. Repeat all gates after version bump.
10. Do not implement Spine builder in Phase 6; it is the separate Phase 7 extension.

## Exit tests

Mocked adapters, tool probe states, missing tools, ACB/AWB paths, multi-subsong output, raw preservation, registry integration, freeze_support entrypoints, PyInstaller onedir, Qt resource lookup, child-process Unity smoke, CLI working-directory independence, licenses and full post-bump suite. Final G8; stop.
