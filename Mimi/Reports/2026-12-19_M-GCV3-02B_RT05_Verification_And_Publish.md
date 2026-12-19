# M-GCV3-02B RT-05 verification and publish

**Result: FAILED. Source commit and push withheld.**

The required targeted pytest gate failed. The postcheck also found changes under reports/. No source or test fixes were made. The remaining gates were not run.

## Prechecks

- Branch feat/m-gcv3-02b-rt05-workpack-binding and HEAD b019677323e2e5efa4d103ea4a2a92cf0f74c55f matched.
- Status contained exactly 14 modified and 2 untracked requested paths, plus the pre-existing untracked Leave-it-to-Mimi.zip. The ZIP was left untouched and unstaged.
- The explicitly excluded paths were absent from status.
- MasterDB SHA-256 matched 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c; no -wal, -shm or -journal sidecars were present.

## 16-file SHA-256 ledger

All hashes below matched again after the targeted run.

| Path | SHA-256 |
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
| `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py` | `c4531dc490dad5d0c194e062076c7abb7b65c62015004167368f49dc7f965bb6` |

## Verification results

| Gate | Result |
| --- | --- |
| Targeted pytest, 8 files | Exit 1, 86 passed, 1 failed in 16.40 s |
| Full pytest | Not run after targeted failure |
| Ruff check --no-cache src tests | Not run |
| Native Windows extract, env-init and split | Not run |
| 11 held CLI commands | Not run; exit codes and JSON errors unverified |
| Source commit and push | Withheld |

The targeted failure was test_v3_snapshot_bound_lifecycle_reservation_batching_env_and_contract_conformance at line 792. Loading the synthetic glossary raised GlossaryV3Error: honorific_slot at $.honorifics: missing supported suffix slot.

The command used Python 3.12 with PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS=-p no:cacheprovider and RUFF_NO_CACHE unset.

### Targeted command

~~~powershell
py -3.12 -m pytest -q tests/test_workpack_rt05_snapshot_binding_and_antidrift.py tests/test_workpack_split_import_validate.py tests/test_runner_pipeline.py tests/test_workpack_v3_batching.py tests/test_glossary_profile_and_readonly.py tests/test_glossary_v3_extract_and_candidates.py tests/test_phase6_regressions.py tests/test_safety_hardening_pre.py
~~~

### Captured pytest output

~~~text
....F................................................................... [ 82%]
...............                                                          [100%]
================================== FAILURES ===================================
_ test_v3_snapshot_bound_lifecycle_reservation_batching_env_and_contract_conformance _

synthetic_env = (MimiConfig(project_root=WindowsPath('D:/Leave-it-to-Mimi'), derived_db_path=WindowsPath('C:/Users/Cornelia/AppData/Lo...ath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-67/test_v3_snapshot_bound_lifecyc0/PriconneRe-TL'))
tmp_path = WindowsPath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-67/test_v3_snapshot_bound_lifecyc0')
capsys = <_pytest.capture.CaptureFixture object at 0x0000022B544FE690>

    def test_v3_snapshot_bound_lifecycle_reservation_batching_env_and_contract_conformance(
        synthetic_env, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        cfg, derived_db, tl_root = synthetic_env
    
        # Add legacy contradictory rules to synthetic PriconneRe-TL to verify v3 env-init strips them
        rules_src = tl_root / ".agent" / "rules"
        (rules_src / "02-desync-context-protocol.md").write_text("Consult character_voices in glossary.json\n", encoding="utf-8")
        (rules_src / "03-fan-tl-style-and-honorifics.md").write_text("Check docs/glossary/glossary.json\n", encoding="utf-8")
        (rules_src / "04-character-voices.md").write_text("# Voice rules\n", encoding="utf-8")
    
        # Add an extra item containing multiple v3 glossary terms to exercise RT-04 max_terms_per_batch splitting
        conn = sqlite3.connect(str(derived_db))
        try:
            conn.executemany(
                "INSERT INTO item_data(item_id, description, item_name) VALUES (?,?,?)",
                [
                    (10, "\u7279\u6b8a\u7528\u8a9e00\u3068\u7279\u6b8a\u7528\u8a9e01", "\u30ad\u30e7\u30a6\u30ab"),
                    (11, "\u7279\u6b8a\u7528\u8a9e02\u3068\u7279\u6b8a\u7528\u8a9e03", "\u30df\u30e9"),
                ],
            )
            conn.commit()
        finally:
            conn.close()
    
        v3_path = _write_v3_glossary(tmp_path / "glossary_v3.json", _make_v3_glossary_dict(extra_terms=5))
        v3_ws = tmp_path / "v3_data" / "mimi.db"
        v3_workpack_dir = tmp_path / "v3_workspace"
        v3_cfg = load_config(
            project_root=repo_root(),
            overrides={
                "derived_db_path": str(derived_db),
                "priconne_tl_root": str(tl_root),
                "glossary_path": str(v3_path),
                "glossary_profile": GLOSSARY_PROFILE_V3,
                "workspace_db_path": str(v3_ws),
                "workpack_dir": str(v3_workpack_dir),
                "reports_dir": str(tmp_path / "v3_reports"),
            },
        )
>       snap = load_glossary_v3(v3_path)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

tests\test_workpack_rt05_snapshot_binding_and_antidrift.py:792: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
src\mimi\extract\glossary_v3.py:650: in load_glossary_v3
    return _snapshot(data, hashlib.sha256(raw).hexdigest())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
src\mimi\extract\glossary_v3.py:600: in _snapshot
    _validate_honorifics(data["honorifics"])
src\mimi\extract\glossary_v3.py:315: in _validate_honorifics
    _fail("honorific_slot", path, "missing supported suffix slot")
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

code = 'honorific_slot', path = '$.honorifics'
detail = 'missing supported suffix slot'

    def _fail(code: str, path: str, detail: str) -> NoReturn:
>       raise GlossaryV3Error(code, path, detail)
E       mimi.extract.glossary_v3.GlossaryV3Error: honorific_slot at $.honorifics: missing supported suffix slot

src\mimi\extract\glossary_v3.py:88: GlossaryV3Error
=========================== short test summary info ===========================
FAILED tests/test_workpack_rt05_snapshot_binding_and_antidrift.py::test_v3_snapshot_bound_lifecycle_reservation_batching_env_and_contract_conformance
1 failed, 86 passed in 16.40s
~~~

## Postchecks

All 16 file hashes and source Git status were unchanged. MasterDB SHA-256 remained 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c and no MasterDB sidecars were present. The disposable native smoke directory was never created.

The reports/ snapshot differed after pytest. Two audit files were unchanged. The following files changed or appeared.

| File under reports/ | Before SHA-256 | After SHA-256 |
| --- | --- | --- |
| `quarantined_non_jp.json` | b1ab46966dd1d934f7882303af9b83db15d248c82736ebf7210a09bc83749ce8 | 00f9c9be13c3630365497de9a6bd4cb80a8f67672a5acaecc087b1d049c3e74b |
| `quarantined_non_jp.md` | 3515e4ece396ed9ae2c60a0d8fac81803fc0219e981e2d60539193468d997597 | b3e6a0083e49ec7aef850340790ccd9e27d222e001d5d90d35514fb25687bc01 |
| `v3_naming_candidates.json` | Absent | 17a645b54fa24cdd607d7b59d06ea0c7c3ed5712fb079ad7b69cdc4bcd50d441 |
| `v3_naming_candidates.md` | Absent | 73d25a5ffc3bc0d05535e1505d2d3b0d3ed3a8e85adab94682aa390bbd6bfaae |

No restoration was performed. The report differences remain for owner review.

## Publication

No source files were staged, committed or pushed. No source commit SHA, tree SHA or diff stat exists for this verification. The pinned upstream glossary was not extracted because the targeted gate failed. No PR or merge was performed.
