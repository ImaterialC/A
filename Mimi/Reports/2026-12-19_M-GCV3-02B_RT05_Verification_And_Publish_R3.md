# M-GCV3-02B RT-05 verification R3

**Failed. Source commit and push withheld.**

## Preconditions and fixture edit

Branch feat/m-gcv3-02b-rt05-workpack-binding and HEAD b019677323e2e5efa4d103ea4a2a92cf0f74c55f matched. Status contained the exact 14 modified and 2 untracked paths plus the existing untouched ZIP. All 16 pinned hashes matched.

In `_make_v3_glossary_dict(...)`, changed only `"category": "term_or_location"` to `"category": "term"`. The file retained UTF-8 without BOM and LF endings. Assertions were unchanged and the forbidden substring was absent.

## SHA-256 ledger

| Path | After edit and postcheck |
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
| `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py` | `411793e1b055117e51561dcaf404a36f05c08b5a0ac54c278d3509e9ab2f3704` |

The fixture pre-edit SHA-256 was e4ebc8fe6fa91419cb284847b21f8a1a5be6a05fc04a72c648d266efb46b20a9. The other 15 hashes remained unchanged.

## Automated checks

Targeted pytest exited 1 with 86 passed and 1 failed in 16.10 s. The lifecycle test failed at line 880 because `item10_name is not None` was false. No further edits or retries were made.

~~~powershell
py -3.12 -m pytest -q tests/test_workpack_rt05_snapshot_binding_and_antidrift.py tests/test_workpack_split_import_validate.py tests/test_runner_pipeline.py tests/test_workpack_v3_batching.py tests/test_glossary_profile_and_readonly.py tests/test_glossary_v3_extract_and_candidates.py tests/test_phase6_regressions.py tests/test_safety_hardening_pre.py
~~~

PYTHONDONTWRITEBYTECODE=1 and PYTEST_ADDOPTS=-p no:cacheprovider were set. MIMI_REPORTS_DIR pointed to the disposable pytest_reports directory. RUFF_NO_CACHE was unset.

### Captured pytest output

~~~text
....F................................................................... [ 82%]
...............                                                          [100%]
================================== FAILURES ===================================
_ test_v3_snapshot_bound_lifecycle_reservation_batching_env_and_contract_conformance _

synthetic_env = (MimiConfig(project_root=WindowsPath('D:/Leave-it-to-Mimi'), derived_db_path=WindowsPath('C:/Users/Cornelia/AppData/Lo...ath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-69/test_v3_snapshot_bound_lifecyc0/PriconneRe-TL'))
tmp_path = WindowsPath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-69/test_v3_snapshot_bound_lifecyc0')
capsys = <_pytest.capture.CaptureFixture object at 0x000001C72205EBA0>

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
        snap = load_glossary_v3(v3_path)
    
        # Step 1: extract (v3)
        with WorkspaceStore(v3_ws) as store:
            ext = extract_derived_db(
                store=store,
                derived_db_path=derived_db,
                schema_path=v3_cfg.extraction_schema_path,
                glossary=snap,
                reports_dir=v3_cfg.reports_dir,
                glossary_path=v3_path,
            )
            assert ext.glossary_profile == GLOSSARY_PROFILE_V3
            assert store.conn.execute("SELECT COUNT(*) FROM glossary_terms").fetchone()[0] == 0
    
        # Pre-seed stale v2 artifacts in v3_workpack_dir to prove v3 env-init cleans them
        (v3_workpack_dir / "glossary").mkdir(parents=True, exist_ok=True)
        (v3_workpack_dir / "glossary" / "glossary.json").write_text("{}", encoding="utf-8")
        (v3_workpack_dir / "glossary" / "character_voices.json").write_text("{}", encoding="utf-8")
        (v3_workpack_dir / "rules").mkdir(parents=True, exist_ok=True)
        (v3_workpack_dir / "rules" / "04-character-voices.md").write_text("stale", encoding="utf-8")
        (v3_workpack_dir / "rules" / "02-desync-context-protocol.md").write_text("stale", encoding="utf-8")
    
        before_env_sha = sha256_file(v3_ws)
        # Step 2: env-init (v3) via CLI -> DB-write-free, zero full glossary, zero voice/v2 rules
        env_cfg_path = tmp_path / "v3_cli_cfg.json"
        env_cfg_path.write_text(json.dumps({"workpack_dir": str(v3_workpack_dir)}), encoding="utf-8")
        rc_env = cli.main(
            [
                "--json",
                "--config",
                str(env_cfg_path),
                "--glossary-profile",
                GLOSSARY_PROFILE_V3,
                "--glossary-path",
                str(v3_path),
                "--derived-db",
                str(derived_db),
                "--tl-root",
                str(tl_root),
                "--workspace-db",
                str(v3_ws),
                "env-init",
            ]
        )
        env_out = json.loads(capsys.readouterr().out)
        assert rc_env == 0
        assert sha256_file(v3_ws) == before_env_sha
        assert env_out["full_glossary_copied"] is False
        assert env_out["voice_profiles"] == 0
        assert env_out["rules_copied"] == ["01-xunity-syntax.md"]
        assert not (v3_workpack_dir / "glossary" / "glossary.json").exists()
        assert not (v3_workpack_dir / "glossary" / "character_voices.json").exists()
        assert not (v3_workpack_dir / "rules" / "04-character-voices.md").exists()
        assert not (v3_workpack_dir / "rules" / "02-desync-context-protocol.md").exists()
        assert not (v3_workpack_dir / "rules" / "03-fan-tl-style-and-honorifics.md").exists()
        snap_meta = json.loads((v3_workpack_dir / "glossary" / "SNAPSHOT_META.json").read_text(encoding="utf-8"))
        assert snap_meta["glossary_sha256"] == snap.sha256 and snap_meta["full_glossary_omitted"] is True
    
        # Cross-profile isolation: v2 split on v3 workspace -> exit 4, zero DB byte mutation
        rc_v2_on_v3 = cli.main(
            [
                "--json",
                "--derived-db",
                str(derived_db),
                "--tl-root",
                str(tl_root),
                "--workspace-db",
                str(v3_ws),
                "split",
            ]
        )
        out_v2_on_v3 = json.loads(capsys.readouterr().out)
        assert rc_v2_on_v3 == 4 and out_v2_on_v3["error"] == "GLOSSARY_PROFILE_ERROR"
        assert sha256_file(v3_ws) == before_env_sha
    
        # Step 3: split (v3) with max_terms_per_batch=2 -> verifies RT-03 reservation & RT-04 bounded re-batching
        with WorkspaceStore(v3_ws) as store:
            # Inject an already-translated sibling on item 10 so sibling_en is attached while raw context_sha256 still matches!
            item10_name = store.conn.execute(
                "SELECT entry_id, source_sha256 FROM entries WHERE source_table='item_data' AND record_key='10' AND field_path='item_name'"
            ).fetchone()
>           assert item10_name is not None
E           assert None is not None

tests\test_workpack_rt05_snapshot_binding_and_antidrift.py:880: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_workpack_rt05_snapshot_binding_and_antidrift.py::test_v3_snapshot_bound_lifecycle_reservation_batching_env_and_contract_conformance
1 failed, 86 passed in 16.10s
~~~

| Remaining command | Result |
| --- | --- |
| py -3.12 -m pytest -q -ra | Not run |
| py -3.12 -m ruff check --no-cache src tests | Not run |
| Native extract | Not run |
| Native env-init | Not run |
| Native split --category Character --limit 20 | Not run |

The pinned upstream blob was not extracted. Native smoke assertions and exit codes remain unverified.

## Held CLI commands

| Command | Result |
| --- | --- |
| index-tl | Not run |
| sync-edits | Not run |
| seed | Not run |
| import | Not run |
| validate | Not run |
| approve | Not run |
| export | Not run |
| effective-map | Not run |
| audit | Not run |
| run | Not run |
| finish | Not run |

All expected exit-4 and GLOSSARY_PROFILE_ERROR results remain unverified.

## Postchecks and cleanup

MasterDB SHA-256 before and after was 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c. No -wal, -shm or -journal sidecars were present. Source status matched the precheck, and all 16 hashes matched the post-edit ledger. The reports/ file set and hashes were unchanged.

| reports/ file | Unchanged SHA-256 |
| --- | --- |
| audit_report.json | 1e6853535d44aed9f419144887113ecad7d8f3ee3fac59b5af1d16a8824b713c |
| audit_report.md | bf9c04564fac456148246ad2e51e209705af61680bfc56c9624ce4cfe8e8448e |
| quarantined_non_jp.json | 00f9c9be13c3630365497de9a6bd4cb80a8f67672a5acaecc087b1d049c3e74b |
| quarantined_non_jp.md | b3e6a0083e49ec7aef850340790ccd9e27d222e001d5d90d35514fb25687bc01 |
| v3_naming_candidates.json | 17a645b54fa24cdd607d7b59d06ea0c7c3ed5712fb079ad7b69cdc4bcd50d441 |
| v3_naming_candidates.md | 73d25a5ffc3bc0d05535e1505d2d3b0d3ed3a8e85adab94682aa390bbd6bfaae |

The disposable directory was removed completely.

## Publication

Source commit and push were withheld because the targeted gate failed. No source commit SHA, tree SHA or diff stat was produced. No PR or merge was created.
