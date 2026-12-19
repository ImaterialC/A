# MTL-UX-01 verification — blocked

Issue #53 · 2026-12-19 · Windows build 26100 · Python 3.12

## Runtime results

- Story bundle load — PASS. Disposable copy of `7023000.unity3d` opened with 33 dialogue boxes.
- Mixed healthy/corrupt XUAT UI — FAIL. Applying the disposable translation root produced `Error: 'CacheSnapshot' object has no attribute '_display_failure_path'`. The index itself reported PARTIAL with 284 entries and one decode warning. Healthy-hit application, banner details and report-dialog behavior remain UNVERIFIED.
- Live Sugoi Save & Test / drawer — UNVERIFIED.
- Live ATLAS detection, consent, normalization and translation — UNVERIFIED.
- Options and drawer Light/Dark, 125% DPI and requested sizes — UNVERIFIED.

## Reproduction and traceback

Copy `CheerUpHeroes.txt` into a disposable `Translation\en\Text` directory. Add `InvalidUtf8.txt` containing bytes `61 3D 62 0A FF`. Open the copied story bundle, select Options & Settings → Paths & Folders → Configure Paths & Backups, set the project folder to the disposable root, and click Save & Apply. The UI displayed the error above.

The same failure was reproduced directly against the working tree with the following command. Replace the temporary root if reproducing elsewhere.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; from core.xuat_index import build_xuat_index, CacheSnapshot, CacheSources; root=Path(r'C:\Users\Cornelia\AppData\Local\Temp\Misora-MTL-UX-01-2f02c56d951f46f692b05c518bf7c001\Translation\en\Text'); idx=build_xuat_index([root]); snap=CacheSnapshot.build(CacheSources(), idx); print('health:',idx.health.value,'entries:',idx.entries_read,'warnings:',len(idx.decode_skipped_files)); print(snap.first_warning_summary())"
```

```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "D:\Misora-Editor\core\xuat_index.py", line 866, in first_warning_summary
    return self._format_first_item_summary(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Misora-Editor\core\xuat_index.py", line 849, in _format_first_item_summary
    disp_path = self._display_failure_path(cat_name, path)
                ^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'CacheSnapshot' object has no attribute '_display_failure_path'
health: partial (corrupt file skipped) entries: 284 warnings: 1
```

## Gates and delivery

- Branch and base verified as `fix/mtl-ux-01-policy-sugoi-atlas-ux` at `7cdce410341b520f704474ca1722bc1ad1c76e68`; the 11 modified paths matched the handoff.
- 36-suite CI run and key live-Tk suites — NOT RUN. No pass counts available.
- N-4 generation and `--check` — NOT RUN.
- `.pyc` — 0 tracked, 78 pre-existing files remain, 0 new files observed. Python invocations used `-B`.
- Commit 1 and Commit 2 — NOT CREATED. No source push, PR or merge.

The production error triggered the requested stop condition. The 11-file handoff remains uncommitted and unchanged. Lead action is needed to resolve the missing `CacheSnapshot` method before the acceptance run resumes.

## Commands and environment

```powershell
git branch --show-current
git status --porcelain=v1 --untracked-files=all
git rev-parse HEAD
py -3.12 -B -W error::SyntaxWarning misora.py --no-splash <disposable-story-copy>
git ls-files '*.pyc'
```

The GUI was launched from a disposable copy of the tracked working files. The command shown uses a placeholder for the copied story path. Original fixtures were read only. No native 125% DPI claim was established.
