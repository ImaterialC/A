# M-09.9A verification

**Result** Tests and compile passed. Ruff failed with 50 findings, so the documentation/version gate was not met. No source commit or push was made.

## Baseline
Worktree `D:\Kyouka-Asset-Explorer-Beta-m09-9a`, branch `refactor/m-09-9a-dataminer-prep-retry-store`. The five expected files matched. Live origin/main and HEAD were `8483ee68112a36f24abc4d7b301a3bc6cf303053`, v1.0.140.

## Results

| Gate | PASS | FAIL | SKIP |
|---|---:|---:|---:|
| Headless focused, including Windows spawn | 163 | 0 | 0 |
| Tk focused | 15 | 0 | 0 |
| Full discovery | 1,034 | 0 | 26 |
| Ruff 0.17.6 | 0 | 50 findings | 0 |
| Compile | 1 | 0 | 0 |
| Import hygiene and zero-JP | 4 | 0 | 0 |
| Post-doc compile and focused test | 0 | 0 | Not run |

[Ruff output](2026-12-25-m-09-9a-ruff.log) includes import ordering, unused imports and other configured rule findings. Original command outputs are preserved under `%TEMP%\kyouka-m09-9a-verification` in `headless-split.log`, `tk-split.log`, `full-discovery.log`, and `ruff.log`.

## Commands
```powershell
git status --short
git fetch origin main
git rev-parse origin/main
git branch --show-current
git rev-parse HEAD
git show origin/main:src/__init__.py
python -m unittest tests/test_dataminer_planners.py tests/test_download_reliability.py tests/test_pipelined_dataminer.py tests/test_progress_telemetry.py tests/test_cdb_acquisition.py tests/test_download_handoff.py tests/test_runtime_state_paths.py tests/test_cdb_master_adapter.py
python -m unittest tests/test_failed_tab.py tests/test_local_converter_tab.py
$env:KYOUKA_STORY_SAMPLE_DIR = '__nonexistent__'
python -m unittest discover -s tests
ruff check src/failed_task_store.py src/local_convert_planner.py src/retry_planner.py src/dataminer.py tests/test_dataminer_planners.py
python -m compileall -q src tests
```

Import and character checks ran in a fresh interpreter using the following script piped to `python -`.
```python
import importlib
import re
import sys
from pathlib import Path
names = ("src.failed_task_store", "src.local_convert_planner", "src.retry_planner")
for name in names:
    module = importlib.import_module(name)
    text = Path(module.__file__).read_text(encoding="utf-8")
    pattern = r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f\uff66-\uff9d]"
    assert not re.search(pattern, text), name
    print(name, "zero-JP PASS")
for forbidden in ("tkinter", "src.gui", "UnityPy"):
    loaded = [name for name in sys.modules if name == forbidden or name.startswith(forbidden + ".")]
    assert not loaded, (forbidden, loaded)
print("Import hygiene PASS")
```

Ruff was run twice to retain its complete output. All test invocations exited successfully.

## Disposition

Owning docs and v1.0.141 were left unchanged because lint failed. The prepared five-file worktree remains intact. Pushed source branch SHA is unavailable. No PR was opened or merged. This report supersedes the earlier Tk-crash result.

