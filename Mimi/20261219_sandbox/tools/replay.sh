#!/usr/bin/env bash
# From a clean Linux shell with Python 3.12, unzip, pytest and Ruff already available.
set -euo pipefail
base=$(cd "$(dirname "$0")/.." && pwd)
zip=$(realpath "$1")
vectors=$(realpath "$2")
root=$(mktemp -d /tmp/mimi-review.XXXXXXXX)
echo "Disposable test root: $root"
cd "$root"
sha256sum "$zip" "$vectors"
unzip -q "$zip" -x '*__pycache__*'
db="$root/Kyouka-Asset-Explorer/master_cdb_derived.db"
# Older input archives may have a versioned directory name.
if [[ ! -f "$db" ]]; then
    candidates=("$root"/Kyouka-Asset-Explorer-*/master_cdb_derived.db)
    [[ ${#candidates[@]} -eq 1 && -f "${candidates[0]}" ]] || { echo "Expected one Kyouka database" >&2; exit 1; }
    db="${candidates[0]}"
fi
tl="$root/PriconneRe-TL"
gloss="$tl/docs/glossary/glossary.json"
schema="$tl/docs/glossary/glossary.schema.json"
chmod 444 "$db" "$gloss" "$schema"
sha256sum "$db" "$gloss" "$schema" "$vectors" > before.sha256
test ! -e "$db-wal" && test ! -e "$db-shm" && test ! -e "$db-journal"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export MIMI_REPORTS_DIR="$root/reports"
export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"
python --version
python -m pytest --version
ruff --version
cp -r Leave-it-to-Mimi control
cp -r Leave-it-to-Mimi trial
cp "$base/tools/settings.json" control/local_config.json
cp -r "$base/modified/." trial/
cd Leave-it-to-Mimi
run_tests() {
    local name=$1
    shift
    local code=0
    python -m pytest "$@" > "$root/$name.txt" 2>&1 || code=$?
    tail -1 "$root/$name.txt"
    echo "$name exit $code"
    if (( code > 1 )); then exit "$code"; fi
}
run_tests pytest -q -ra
ruff check --no-cache
cd ../control
run_tests control -q -ra
cp "$base/modified/tests/test_sandbox_guards.py" tests/
cp "$base/tools/observations.py" tests/test_observations.py
run_tests control-red -q tests/test_sandbox_guards.py --tb=short
run_tests observations -q -s tests/test_observations.py
cat "$root/observations.txt"
cd ../trial
run_tests green -q -ra --tb=short
ruff check --no-cache
export MIMI_DERIVED_DB="$db" MIMI_TL_ROOT="$tl" MIMI_GLOSSARY_PROFILE=v3-safe-external-1
for tree in Leave-it-to-Mimi trial; do
    cd "$root/$tree"
    export MIMI_WORKSPACE_DB="$root/$tree-work/mimi.db" MIMI_REPORTS_DIR="$root/$tree-work/reports"
    args=()
    if [[ "$tree" == Leave-it-to-Mimi ]]; then
        args=(--config "$base/tools/settings.json")
    fi
    python -m mimi "${args[@]}" --json validate-glossary > "$root/$tree-coverage.json"
    python -m mimi "${args[@]}" --json extract > "$root/$tree-first.json"
    python -m mimi "${args[@]}" --json extract > "$root/$tree-repeat.json"
    python "$base/tools/stress.py" > "$root/$tree-stress.json"
    python "$base/tools/share.py" > "$root/$tree-share.json"
    python "$base/tools/vectors.py" "$vectors" > "$root/$tree-vectors.json"
done
cd "$root"
cmp Leave-it-to-Mimi-vectors.json trial-vectors.json
cmp Leave-it-to-Mimi-share.json trial-share.json
sha256sum -c before.sha256
for suffix in -shm -wal -journal; do test ! -e "$db$suffix"; done
python - <<'PY'
import json
from pathlib import Path
def get(name):
    return json.loads(Path(name + '.json').read_text('utf-8'))
def comparable(o):
    return {k: comparable(v) if isinstance(v,dict) else v for k,v in o.items()
            if not k.endswith('_s') and k!='linux_peak_rss_kib'}
assert comparable(get('Leave-it-to-Mimi-stress')) == comparable(get('trial-stress'))
for tree in ('Leave-it-to-Mimi','trial'):
    first,repeat = get(tree+'-first'),get(tree+'-repeat')
    assert get(tree+'-coverage')['ok']
    assert first['total_extracted']==repeat['unchanged_entries']==74649
    assert first['naming_summary']==repeat['naming_summary']
assert get('Leave-it-to-Mimi-first')['naming_summary']==get('trial-first')['naming_summary']
v=get('trial-vectors')
print("Projected vector checks",len(v['passed']),"failed",len(v['failed']),"UNVERIFIED",len(v['UNVERIFIED']))
assert "passed" in Path("green.txt").read_text() and "failed" not in Path("green.txt").read_text()
PY
