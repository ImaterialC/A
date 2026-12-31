# CODEX PROMPT — PHASE 6: Media Adapters, Frozen Packaging and Release QA

**Prerequisite:** Phase 5B-2 G8 PASS.  
**Load:** 03_CORE_RULES.md, ANNEX_PHASE_6.md, this prompt and Phase 5B-2 G8 only.

**Allowed files:** src/kyouka/pipeline/media_ops.py, src/kyouka/services.py (converter registration only), src/kyouka/gui_entry.py, cli_entry.py, packaging/kyouka.spec, THIRD_PARTY_NOTICES.md, README.md, docs/ARCHITECTURE.md, docs/DEVELOPER_GLOSSARY.md, pyproject.toml, tests/test_phase6_*.py and version metadata. Do not refactor PipelineRunner or unrelated earlier modules.

## Tasks

1. Implement opt-in USM and ACB/AWB adapters. Stage cache files under original basename; co-stage available sibling.
2. If ACB has no local AWB, try embedded conversion first; if it fails, return a specific missing-AWB-partner result.
3. Register movie/audio handlers through AppServices and the existing PipelineRunner converter registry. No runner rewrite.
4. Create direct gui_entry.py and cli_entry.py; each calls freeze_support first. GUI entry imports GUI launch; CLI never launches GUI.
5. Build two EXE targets sharing one onedir COLLECT. Use pathex src; collect only observed dependencies/native extensions. No speculative packages or blind whole-project hidden-import sweep.
6. Support GUI stdout/stderr None; bundle defaults/glossary/tree/presets and resolver evidence but not user_labels.json.
7. Capture pip freeze, UnityPy version and exact tested PySide6 version. Notices list shipped dependencies only; external tools are user-supplied.
8. Document job queue is not persisted; resume uses .part, inventory and re-selection. Document snapshot/history growth; pruning remains owner decision.
9. Run full tests before version bump; bump to 2.0.0 in separate commit, then rerun full tests and frozen smoke.

## Exit tests

Mocked media subprocess, missing-tool status, ACB without AWB, multi-subsong, raw-cache preservation, AppServices converter registration, entrypoint imports, PyInstaller onedir, CLI from different working directory, GUI console=False, resource paths, one-item ProcessPool smoke, license notices and full test suite. Final G8; stop.
