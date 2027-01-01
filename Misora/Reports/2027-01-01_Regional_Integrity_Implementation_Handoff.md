# Misora regional integrity and reviewed merge

1 January 2027 · [Plan and evidence](../Plans/2027-01-01_Legacy_Global_Integrity_And_Merge_Plan.md) · Local Misora `main` working tree on [v1.6.10 at 857db57e](https://github.com/ImaterialC/Misora-Editor/tree/857db57eb47d66fdb27def8f5c0ef5202f9d60bf). Source delivery pending. No game, CDN or backup files changed.

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

- `assets/global_reference.json` and `core/global_reference.py` pin Android ADV/movie and the separate Global LipSync ZIP by member digest. If an exact copy is unavailable locally, set `MISORA_GLOBAL_STORYDATA` or `MISORA_GLOBAL_LIPSYNCOTHERS` to the absolute extracted directory containing canonical filenames. The decoder verifies the member before use.
- `core/installed_bundles.py` (`Audit.candidates`, `pristine`, `_project_adv`, `_mono`), `core/regional_integrity.py` (`align`, `compare`) and `core/voice_evidence.py` (`check`) separate path variants, regional identity, structure, text and cue evidence. ADV audio covers the matching local bank and supported CueName schema only. Scan checks ACB digest and paired AWB size. Preview also checks AWB digest. Alias resolution, waveform linkage, CDN-wide absence and playback remain unverified.
- `core/bundle_integrity.py` (`check_integrity`, `_guard`) and `core/translation_inspector.py` (`classify`, `_inspect`) retain local findings on drift, bypass regional clean-cache reuse and restrict recovery. `core/story_launcher.py` and `ui/dialogs/{bundle_audit_common,bundle_integrity_dialog,translation_inspector_dialog}.py` expose review and guard batch actions.
- `core/regional_merge.py` implements `preview_merge`, `export_merge`, `_stage`, `apply_merge` and `undo_merge`. Start GUI/CLI with `MISORA_MERGE_PREVIEW=1` for stage 3 testing. Select one source. Export comparison, missing lines and review JSON under the private backups directory. Review supports constrained mappings, edit choices, local attribution and new translations. Compatible local edits take priority over Global, followed by JP-only rows. Conflicts, splits/joins, unrepresented source fields and uncertain non-text changes block draft generation. Only an independently reopened draft can be exported. Multi-path activation is refused. Live installation and undo stay disabled by `INSTALL_ENABLED = False`.

## Test Focus

- Replay TruthVersion 10072000 read-only. Reconcile the plan's historical counts, including 330 Japanese partial lines, 48 pairs and 13 differences across 1079, 1042 and 1075. Check both selection orders and repeat runs. Compare every retained translation, disabled row, voice ID and timing field. Never assume loader precedence.
- Exercise 5007010 disjoint voices and missing bank cues, 5002205 Global-only material, 0000701 absent JP, 35/7, VO vs BGM, PA-04, ambiguous gaps, malformed markup, unverified references, stale siblings, placeholders and conflicting edits. Confirm protected writes fail through GUI, CLI and core. Regression-check ordinary JP recovery and cache behavior.
- Use disposable copies for stale reviews, dirty documents, cancellation, round-trip, ownership, backup/receipt faults, rollback, undo after later edits and idempotence. Keep both release gates in place pending their respective sign-offs.

## Remaining Chores

Windows x64 CPython 3.12.10. One allowed syntax check passed, 11 files compiled in memory, zero errors. Exact invocation follows.

```bash
PYTHONDONTWRITEBYTECODE=1 py -3.12 -B - <<'PY'
from pathlib import Path
import sys
print(sys.version)
files = """core/bundle_integrity.py core/installed_bundles.py core/story_launcher.py
core/translation_inspector.py core/global_reference.py core/regional_integrity.py
core/regional_merge.py core/voice_evidence.py ui/dialogs/bundle_audit_common.py
ui/dialogs/bundle_integrity_dialog.py ui/dialogs/translation_inspector_dialog.py""".split()
for name in files:
    compile(Path(name).read_bytes(), name, "exec")
print(len(files), "files compiled in memory")
PY
```

No tests run under the coding-only contract. Pass, fail, error and skip counts are unverified. Pending focused tests, risk tiers, fixture replay, Windows UI and game playback, lint, source docs, symbol index, packaging of the catalog and source delivery. Rollback before delivery consists of withdrawing only the listed local changes. Preserve unrelated work and any review exports.
