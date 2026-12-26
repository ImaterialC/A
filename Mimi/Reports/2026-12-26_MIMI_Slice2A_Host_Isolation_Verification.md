# Slice 2A host isolation verification — BLOCKED

The first all-isolated apply raised a production NameError before returning an ExportResult. Stopped at that failure. No Mimi source edits by the verifier, staging, commits, merge or pushes. No feature or merge SHA exists for this verification.

## Reproduction and failure

In D:\Leave-it-to-Mimi on `feat/slice2a-host-isolation-export`, HEAD `df3d27d08c2ab8c49d22fa0f7f270428d941af09`, use the uncommitted tree including the new regression file. Git blob IDs from git hash-object are `de7b15b417763907ba19616c4d09ae79d270095a` for exporter.py and `a14da8c92f8791ecc78483232cbefbf7a3392871` for tests/test_slice2a_host_isolation.py. The base commit alone lacks these edits.

The corpus fixture uses test_pr7b_live_health.live_cfg with a synthetic workspace. Insert three distinct unit_profile entries, two voice and one guild, with matching source digests and REVIEWED worker translations. Set all three English values to the synthetic array `["ok"]`. Call export_translations with apply_to_tl=True, isolate_defects=True, skip_unmanaged_scan=True and temporary paths. A spy fails if compute_managed_orphans runs. Expect all_isolated, applied=False, three isolated targets, no orphan planning and no archive run.

PowerShell reproduction with PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1 and PYTEST_ADDOPTS="-p no:cacheprovider" (exit 1)

```powershell
@'
import os,sys,tempfile,subprocess
with tempfile.TemporaryDirectory() as d:
 os.environ.update(TEMP=d,TMP=d)
 code=subprocess.call([sys.executable,'-m','pytest','-q','--tb=short','-x','tests/test_slice2a_host_isolation.py','--basetemp',d+'/tests'])
sys.exit(code)
'@ | py -3.12 -
```

```text
....F
FAILED tests/test_slice2a_host_isolation.py::test_all_isolated_before_orphans
tests\test_slice2a_host_isolation.py:144: in test_all_isolated_before_orphans
    result = apply()
tests\test_slice2a_host_isolation.py:130: in apply
    return exporter.export_translations(
src\mimi\xuat\exporter.py:1101: in export_translations
    persist(conn)
src\mimi\xuat\exporter.py:1067: in persist
    submission = hashlib.sha256(json.dumps([issue, prior], sort_keys=True).encode()).hexdigest()
E   NameError: name 'json' is not defined. Did you forget to import 'json'
1 failed, 4 passed in 3.20s
```

The import at exporter.py:258 binds only a local _json in another function. The nested persist function cannot resolve json. The export fails on the first newly discovered case before the orphan spy fires. A module-level import of json would address this lookup. That change and any subsequent behavior remain unverified.

## Completed checks

- [Handoff](../Reports/2026-12-26_MIMI_Slice2A_Host_Isolation_Handoff.md) at b01138696e27de62a9f634fd711e2a40ad922bb4 and [blueprint §2](../Plans/2026-12-26_MIMI_Slice2_Defect_Containment_And_Worker_Wire_Plan.md) at dea2bb704da39a7e5d8e9f3ccac5b3d120acd6c8.
- git status --short and git rev-parse HEAD (0). Expected 19 modified sources and untracked ops/isolation.py. Pre-existing changes in workspace/dispatch/20261225T222535Z_2c71c5964c4c/{state.json,worker_dashboard.html} and workspace/worker_dashboard.html plus unrelated untracked files were preserved after the instruction to continue.
- Python 3.12 AST check (0). Protocol has 20 stdlib imports, zero mimi imports, VERSION 1 and host=False defaults for _load_assignment, load_job and scan_job. Host opt-in required for v2. Workspace SCHEMA_VERSION remains "2".
- Disposable Python 3.12 harness (0), before test authoring. Used TemporaryDirectory and copied inputs. Read-only legacy ledger absent, two writable opens confirmed marker 1. On the pre-rescue copy, 640 detections among 159,448 joined rows. Recorded isolation cases and compared the complete ID, decoded source, English and entry source digest projection unchanged.
- CLI prefix `py -3.12 -B -m mimi --config scratch.json --json`. Controlled single Music representative on the copy using ledger exclusions. Dispatch 20261226T163156Z_5b9228d0d1fc, pack music_Music_p01_g0004_fe3a35857e54, run run_20261226_163225_564175_000001.

| CLI arguments | Exit | Observed |
| --- | ---: | --- |
| auto-start --mode agent --only ordinary --category Music --max-packs 1 --no-open | 0 | v1 job |
| dashboard | 0 | Cached health, unchanged DB SHA-256 |
| auto-collect-apply --reconcile-missing | 0 | Committed, applied, closed, zero flags or holds |
| undo --latest | 0 | All 411 managed rows and file hashes restored. Scratch TL started without managed files. |

Earlier exploratory fixtures were excluded from that successful round trip. A character pack returned 5 with eight glossary review flags and zero hard flags. Two larger Music attempts returned 0 without a committed collection.

Focused passes covered legacy install and rollback, wire checks, agent and hybrid v2 all-isolated collection, holds, binding drift, replay and health. UNVERIFIED after the stop are remaining regression coverage including mixed/skill/lock cases, partial export and durable undo, scoped Ruff, full pytest and Mimi git diff --check.

## Live-input parity

Both inventory runs completed successfully. The following SHA-256 values are identical before and after. Each empty sidecar inventory means -wal, -shm and -journal were absent in both runs. Directory digests hash sorted UTF-8 records of relative POSIX path, NUL, file SHA-256 hex and LF, excluding .git.

```text
D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d sidecars= {}
data\mimi.db 7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4 sidecars= {}
data\mimi.db.pre_rescue_20261226T002636Z.bak 76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f sidecars= {}
data\skill_effects\state.json fe9624778e42f834f2f6537fc9ea2ca134b5666a8c93e1c593769daefe7664d8 sidecars= {}
C:\[Gacha]\PriconneRe-TL\docs\glossary 14 files c5f588ab3629843e251fddd5bb6b598a96e1783cd050fe6475a3063faaa27446 sidecars= {}
workspace 10163 files d6a19bb74b598220b5e10fd2c38c1acda94b89af01c6ba016b29d288e147bc08 sidecars= {}
reports 16 files 21d5236328649f65e0ce1f052a10080e12dc7e626bbbe33b67be8072c9d18de2 sidecars= {}
local_config.json 73249c42d039106ff0a7b004b38dbbd7d03cbf83595ec3439d3cb475ef9a7e36 sidecars= {}
GlobalMasterData 1447 files 4444231278aed7504f353a2c5d38b6e860d1a2b8b81996d63b02de20a1d8b8c5 sidecars= {}
C:\[Gacha]\PriconneRe-TL 27967 files 5096a6db78c64cf3e6445e2104f35bba7e9a47623de5a12db51f2defa1d19790 sidecars= {}
```
