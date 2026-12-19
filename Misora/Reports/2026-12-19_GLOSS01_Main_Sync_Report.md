# GLOSS-01 main sync and verification

Date 2026-12-19

## Result

Merged `origin/main@7cdce410341b520f704474ca1722bc1ad1c76e68` into `feature/gloss-01` and pushed the verified branch. Draft PR #50 was left unchanged. Internal version remains `1.4.15.38`.

- Original feature HEAD `cd6af1d1437bc516484fd7a1b48c6071513bb39e`
- Merge commit `ad323994e938bbaec5f03f8bead02aff69e3acae`
- Index-only commit and pushed HEAD `54e2ac4de80bd731b611f00e488f6c9d4ddb75b5`
- Only the generated index conflicted. Source files merged automatically. The regenerated index names the merge commit as its source revision. The CI suite count and governance pin remain 37.

## Verification

Windows, Python 3.12. Step D ran all 37 suites in workflow order. **399 tests, 398 PASS, 1 SKIP, 0 FAIL, 0 ERROR**. The skip was `test_non_windows_token_is_not_persisted`, which applies to non-Windows persistence. No suite failed.

BOM-safe in-memory compile passed for 31 modified Python files, using the merge base through final HEAD. N-4 returned `CHECK PASS`. Recursive bytecode inventory was 78 before and 78 after, with **0 new .pyc**. Existing bytecode was preserved. Final `git status --short` was clean.

## Commands

~~~powershell
git status --short
git fetch origin
git rev-parse origin/main
git switch main
git merge --ff-only origin/main
git switch feature/gloss-01
git merge main --no-commit
git restore --ours --worktree -- docs/architecture/MISORA_SYMBOL_INDEX.md
git add -- docs/architecture/MISORA_SYMBOL_INDEX.md
git diff --cached --check
git commit -m "Merge main MTL-RUNTIME-01 into GLOSS-01"
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
git add -- docs/architecture/MISORA_SYMBOL_INDEX.md
git commit -m "Regenerate symbol index after main sync"
~~~

The compile check was passed to `py -3.12 -B -W error::SyntaxWarning` via standard input.

~~~python
import subprocess
from pathlib import Path
base = "ef5d709f58e1c1b2cdff9a0296ccb3707942077b"
paths = subprocess.check_output(["git", "diff", "--name-only", "--diff-filter=ACMR", "-z", base, "HEAD", "--", "*.py"]).split(b"\0")
files = [p.decode("utf-8") for p in paths if p]
for name in files:
    compile(Path(name).read_text(encoding="utf-8-sig"), name, "exec")
print(f"COMPILE PASS: {len(files)} modified Python files (utf-8-sig, in-memory)")
~~~

Step D used the following suite extraction and invocation.

~~~powershell
$suites = @(Get-Content .github/workflows/ci-headless.yml | ForEach-Object { if ($_ -match '^\s*(tests\.test_[\w]+)(?:\s|$)') { $Matches[1] } })
if ($suites.Count -ne 37) { throw "Expected 37 suites, found $($suites.Count)" }
$runTemp = Join-Path ([System.IO.Path]::GetTempPath()) ("misora-gloss-sync-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $runTemp | Out-Null
$env:TMPDIR = $runTemp
$env:TEMP = $runTemp
$env:TMP = $runTemp
$log = Join-Path $runTemp "step-d.log"
& py -3.12 -B -W error::SyntaxWarning -m unittest -v @suites *> $log
$code = $LASTEXITCODE
Get-Content $log -Tail 35
git status --short
git push origin feature/gloss-01
git rev-parse origin/feature/gloss-01
~~~

Hosted CI was not checked. No local configuration or PriconneRe-TL files were changed. Rollback can use a revert of the index commit followed by a merge revert with mainline parent 1, with index regeneration if further changes require it.
