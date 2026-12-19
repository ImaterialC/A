# M-GCV3-02B RT-05 verification R4

**Stopped at Ruff. Source commit and push withheld.** No production files were edited. Native smoke and held CLI commands were not run because Step 3 did not pass.

## Preconditions

Branch `feat/m-gcv3-02b-rt05-workpack-binding`, HEAD `b019677323e2e5efa4d103ea4a2a92cf0f74c55f`. Exact 14 modified and 2 untracked source paths plus the pre-existing ZIP matched. All 16 initial SHA-256 digests matched the supplied pins. MasterDB had no sidecars. Six reports were snapshotted.

## Step 2 fixture diff

The item key is `item_id=10`. The first test run then reached a synthetic update that violated the snapshot foreign key. The fixture now selects a different existing snapshot, retaining the behavioral assertion.

```diff
--- original-test.py
+++ tests/test_workpack_rt05_snapshot_binding_and_antidrift.py
@@ -875,7 +875,7 @@
     with WorkspaceStore(v3_ws) as store:
         # Inject an already-translated sibling on item 10 so sibling_en is attached while raw context_sha256 still matches!
         item10_name = store.conn.execute(
-            "SELECT entry_id, source_sha256 FROM entries WHERE source_table='item_data' AND record_key='10' AND field_path='item_name'"
+            "SELECT entry_id, source_sha256 FROM entries WHERE source_table='item_data' AND record_key='item_id=10' AND field_path='item_name'"
         ).fetchone()
         assert item10_name is not None
         store.upsert_translation(
@@ -1018,7 +1018,15 @@
 
         # Tampered last_snapshot_id on a reserved active row fails closed with GlossaryV3Error("snapshot_mismatch")
         any_reserved = next(iter(reserved_eids))
-        store.conn.execute("UPDATE entries SET last_snapshot_id = 999999 WHERE entry_id = ?", (any_reserved,))
+        other_snapshot = store.conn.execute(
+            "SELECT snapshot_id FROM snapshots WHERE snapshot_id != "
+            "(SELECT last_snapshot_id FROM entries WHERE entry_id = ?) ORDER BY snapshot_id LIMIT 1",
+            (any_reserved,),
+        ).fetchone()
+        assert other_snapshot is not None
+        store.conn.execute(
+            "UPDATE entries SET last_snapshot_id = ? WHERE entry_id = ?", (other_snapshot[0], any_reserved)
+        )
         with pytest.raises(GlossaryV3Error) as exc_info:
             split_workpacks(
                 store=store,
```

UTF-8 without BOM, LF and zero occurrences of the forbidden literal were confirmed. No production assertions were weakened.

## SHA-256 ledger

| Path | Final SHA-256 |
| --- | --- |
| `README.md` | `44d04b8a0f496a0ee9846422972a94c979ebb9021c7e9cbef75c5807dbf472fc` |
| `src/mimi/cli.py` | `fcbe64dfa68206eeea5c1ff49b5a0020589d166594aaed1bc26e6353dc04f54e` |
| `src/mimi/db/__init__.py` | `ebed4b64979a1d863840f5658056f1daf8816a1e1017a7d20bdf66752b95a3eb` |
| `src/mimi/db/store.py` | `68897997a5ff059eaa63fc768d69c6622ab42298a1ce5b5e5f61f201b6dcad38` |
| `src/mimi/extract/__init__.py` | `7a8a07512a99114b9bd1021cf19ba13247ec2af66bbeb4a2adf6a39176e8f3c5` |
| `src/mimi/extract/glossary_sync.py` | `20cab71c5eb2fc47c28d45d084298b535b90edca2ee999ea31ff7a50bdee49a8` |
| `src/mimi/runner/backends.py` | `c64c3fc7bebafe8bd6105a722c14b5d6d0147553158d1d3908cf6722a770b708` |
| `src/mimi/runner/pipeline.py` | `3a00a171f968f7e841ab41f4384acd62a386b9a43847e104c4c8b1b9178ced48` |
| `src/mimi/workpack/__init__.py` | `9c4582c4029a137f6b346753a0a629add77ca0b1db4a9747312f3f74ace25e93` |
| `src/mimi/workpack/binding.py` | `170f06815d60642ed0b92bbdd857698b4c5e74f63392c7b23e801975925b053c` |
| `src/mimi/workpack/env_builder.py` | `82b1a6053b23e31a9ccbbfb6edb26001d7d922da712bba24e4b52e971bc7c338` |
| `src/mimi/workpack/importer.py` | `226aa11cf847d47a1977be537298314564b5423ce51e9b4617b115ef7801e430` |
| `src/mimi/workpack/splitter.py` | `0a13ce597178becfb9956fb17bc7782f5c36a06cee5002d7b5954febfa14dd18` |
| `src/mimi/workpack/validator.py` | `936ffcc204748f3214dab3ca3bafd2f5383d0bfd13331b0a861b290542ffc741` |
| `tests/test_glossary_profile_and_readonly.py` | `96ffc949bf1b96975ce2a04ee650597ce3f0e351733ae705cd28dff35efc7c55` |
| `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py` | `635e7951fc6008fb9f243060405107cbf07f16faa3405cc90ac3aa729d707331` |

## Automated verification

Environment used `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`, and a disposable `MIMI_REPORTS_DIR`. `RUFF_NO_CACHE` was unset.

```powershell
py -3.12 -m pytest -q tests/test_workpack_rt05_snapshot_binding_and_antidrift.py
```

First run exited 1 with 4 passed, 1 failed at the synthetic `last_snapshot_id=999999` update with `sqlite3.IntegrityError: FOREIGN KEY constraint failed`. After fixture correction, exit 0 with 5 passed in 1.56 s.

```powershell
py -3.12 -m pytest -q tests/test_workpack_rt05_snapshot_binding_and_antidrift.py tests/test_workpack_split_import_validate.py tests/test_runner_pipeline.py tests/test_workpack_v3_batching.py tests/test_glossary_profile_and_readonly.py tests/test_glossary_v3_extract_and_candidates.py tests/test_phase6_regressions.py tests/test_safety_hardening_pre.py
py -3.12 -m pytest -q -ra
py -3.12 -m ruff check --no-cache src tests
```

Targeted pytest exited 0 with 87 passed in 14.27 s. Full pytest exited 0 with 236 passed in 18.27 s. Ruff exited 1 with two findings.

```text
B007 Loop control variable `t_eid` not used within loop body
   --> src/mimi/workpack/importer.py:722:13
F401 `mimi.config.GLOSSARY_PROFILE_V2` imported but unused
   --> tests/test_workpack_rt05_snapshot_binding_and_antidrift.py:16:25
Found 2 errors.
```

The production-file finding triggers the stop rule. The test import was left unchanged after the stop.

## Native smoke and held commands

Not run. No native extract, env-init, split, or held-command exit codes were obtained. The 11 held commands `index-tl`, `sync-edits`, `seed`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, and `finish` remain unverified.

## Postchecks and publication

MasterDB SHA-256 remained `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. The `-wal`, `-shm`, and `-journal` sidecars were absent. All 6 report hashes and all 15 protected source-repository file hashes were unchanged. The test file matched the final ledger. Status still contained exactly the 16 paths plus the untouched ZIP.

No source files were staged, committed or pushed. There is no new source commit, tree or diff stat. The source branch remains at the pinned HEAD. Resolve the Ruff finding in the production file through the source owner before a new verification attempt.
