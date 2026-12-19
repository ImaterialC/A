# M-GCV3-01D RT-03 verification

## Result

FAIL. Targeted pytest exited 1 with 3 failed and 135 passed in 10.72s. The stop-on-first-failed-command rule ended verification. No source fixes were made.

## Preconditions and source state

PASS. Branch feat/m-gcv3-01d-rt03-extract-candidates and HEAD 8fddf2dec9794a7882fab08e02d0ba953b0dfaeb matched. git status --short --untracked-files=all showed exactly eight modified and two untracked files. All ten SHA-256 hashes matched before and after the test command. Branch, HEAD and status were unchanged afterward.

| Status | Path | SHA-256 before and after |
| --- | --- | --- |
| M | README.md | 572e1d83728e49856aca37467be437a2d1c50e36bbfcb8a5924dc67a4c182c64 |
| M | src/mimi/cli.py | 3433d9d7955de10560722b054096306f0a44cd2ca4293071d2997a1017a0825a |
| M | src/mimi/extract/__init__.py | ea8d187bcfea8e49ed1009fd0d66c64289ed7d3c6a3bf100ca7c0f4c571e8238 |
| M | src/mimi/extract/extractor.py | 26fb118b34dafd5599fc57a7f7917ef7c90ce25c7d43a4d799e4c4519d0da23b |
| M | src/mimi/extract/glossary_sync.py | 7e3b82e1132a34bf79eadf2df32f18b16048d998fd0a7a2cbd2dfd4271cf8057 |
| ?? | src/mimi/extract/glossary_v3_candidates.py | f5905d0bc94fa1a23b9d5fb60c2450945b21424e12dfbdbf58537198ae11f0ee |
| M | src/mimi/extract/relations.py | b916bd63cae77d76f4e61222f01a0e449fe4898724509409aa30bdaf737de7cb |
| M | src/mimi/runner/pipeline.py | 97ef5091d80dd5179cf0f0db50759a5784ec6c2ba4fe76f5b149de78649212ef |
| M | tests/test_glossary_profile_and_readonly.py | 1697bf6fd7ee7ec4c96807d09de6262d9fe7ffb285e85f7a11b36e2ffc1410f5 |
| ?? | tests/test_glossary_v3_extract_and_candidates.py | bccab3a895d941fdc09f2338fb3067c1308b1db93ee2ac8db0a3b202edf554d3 |

## Executed checks

FAIL. Command exited 1.

~~~text
py -3.12 -m pytest -q tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py tests/test_extract_and_delta.py tests/test_runner_pipeline.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v2.py
~~~

PYTHONDONTWRITEBYTECODE=1, PYTEST_ADDOPTS="-p no:cacheprovider" and RUFF_NO_CACHE=1 were set to avoid source caches. Python was 3.12.10.

Failures in tests/test_glossary_v3_extract_and_candidates.py

- test_v3_relation_graph_playability_stems_and_guards, line 511. Unit 427101 was present in playable_unit_ids.
- test_secondary_override_applicability_and_evidence_hierarchy, line 593. The distinct alias was withheld for override applicability, but display_en was Maho-baa (GuP) instead of None.
- test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards, line 954. Unit 427101 owner_scope was SINGLE_UNIT instead of SHARED.

## Checks not run

- UNVERIFIED. Full suite, py -3.12 -m pytest -q.
- UNVERIFIED. Ruff, py -3.12 -m ruff check src tests.
- UNVERIFIED. Native Windows MasterDB verification. The prerequisite test and lint gates did not pass. The pinned upstream glossary was not extracted or verified. MasterDB hashes and sidecars were not checked. No native workspace or report paths were created.
- UNVERIFIED. Native candidate census, 111801/121001/180401 and glossary 1139 inspection, discrepancy counts, idempotency, status provenance, and cross-profile CLI guard checks.
- UNVERIFIED. The source reports directory was not snapshotted before pytest, so zero writes there cannot be established from the before/after Git status.

## Captured targeted pytest output

The following is the captured console output, including all failure tracebacks. Characters reflect the console decoding used during the run.

~~~text
FF.F.................................................................... [ 52%]
..................................................................       [100%]
================================== FAILURES ===================================
_____________ test_v3_relation_graph_playability_stems_and_guards _____________

tmp_path = WindowsPath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-50/test_v3_relation_graph_playabi0')

    def test_v3_relation_graph_playability_stems_and_guards(tmp_path: Path) -> None:
        v3_path = _write_v3_glossary(tmp_path / "glossary_v3.json")
        snap = load_glossary_v3(v3_path)
        db_path = _build_rt03_derived_db(tmp_path / "derived.db")
    
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        try:
            graph = build_relation_graph(conn, snap)
        finally:
            conn.close()
    
        # Graph playability includes 405101 (>200000) and excludes 193001 (<200000 blank comment) and NPCs
        assert {103601, 110701, 111801, 139301, 140101, 405101}.issubset(graph.playable_unit_ids)
        assert 193001 not in graph.playable_unit_ids
>       assert 427101 not in graph.playable_unit_ids
E       AssertionError: assert 427101 not in {103601, 110701, 111801, 139301, 140101, 405101, ...}
E        +  where {103601, 110701, 111801, 139301, 140101, 405101, ...} = RelationGraph(units={103601: UnitRecord(unit_id=103601, unit_name_jp='�L���E�J', base_name_jp='�L���E�J', variant_jp='', unit_...'set'>, {103600101: {1036001}}), story_owners=defaultdict(<class 'set'>, {1036001: {103601}}), enemy_unit_ids={300001}).playable_unit_ids

tests\test_glossary_v3_extract_and_candidates.py:511: AssertionError
________ test_secondary_override_applicability_and_evidence_hierarchy _________

tmp_path = WindowsPath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-50/test_secondary_override_applic0')

    def test_secondary_override_applicability_and_evidence_hierarchy(tmp_path: Path) -> None:
        v3_path = _write_v3_glossary(tmp_path / "glossary_v3.json")
        snap = load_glossary_v3(v3_path)
    
        # 1. Branch A: full lexical evidence -> applied_lexical_match (lexical_unique)
        r_full = resolve_secondary_unit_field_display(
            snap, "\u30de\u30db\uff08\u30ac\u30eb\u30d1\u30f3\uff09", raw_unit_id=139331, owner_unit_id=139301
        )
        assert r_full.override_applicability == "applied_lexical_match"
        assert r_full.evidence_class == "lexical_unique"
        assert r_full.matched_map_key == "139301"
        assert r_full.matched_map_key_source == "owner_unit_id"
        assert r_full.resolution.display_en == "Maho (GuP)"
        assert r_full.resolution.source == "unit_override"
    
        # Raw-keyed match takes precedence over owner_unit_id
        r_raw = resolve_secondary_unit_field_display(
            snap, "\u30de\u30db(\u30ac\u30eb\u30d1\u30f3)", raw_unit_id=139301, owner_unit_id=139301
        )
        assert r_raw.matched_map_key == "139301"
        assert r_raw.matched_map_key_source == "raw_unit_id"
        assert r_raw.override_applicability == "applied_lexical_match"
    
        # Same-EN alias matches canonical target in Branch A
        r_same_alias = resolve_secondary_unit_field_display(
            snap, "\u30de\u30db\u59eb\uff08\u30ac\u30eb\u30d1\u30f3\uff09", raw_unit_id=139301
        )
        assert r_same_alias.override_applicability == "applied_lexical_match"
        assert r_same_alias.resolution.display_en == "Maho (GuP)"
    
        # Distinct-EN alias pointing to canonical target is withheld
        r_dist_alias = resolve_secondary_unit_field_display(
            snap, "\u30de\u30db\u3070\u3048\uff08\u30ac\u30eb\u30d1\u30f3\uff09", raw_unit_id=139301
        )
        assert r_dist_alias.override_applicability == "withheld_distinct_alias_en"
>       assert r_dist_alias.resolution.display_en is None
E       AssertionError: assert 'Maho-baa (GuP)' is None
E        +  where 'Maho-baa (GuP)' = DisplayResolution(display_en='Maho-baa (GuP)', file_stem=None, source='character_variant', unresolved_reason=None, bas...), matched_variant_entry_ids=(5002,), display_ref_entry_id=None, display_ref_variant_entry_id=None, stem_strategy=None).display_en
E        +    where DisplayResolution(display_en='Maho-baa (GuP)', file_stem=None, source='character_variant', unresolved_reason=None, bas...), matched_variant_entry_ids=(5002,), display_ref_entry_id=None, display_ref_variant_entry_id=None, stem_strategy=None) = SecondaryFieldResolution(resolution=DisplayResolution(display_en='Maho-baa (GuP)', file_stem=None, source='character_v...vidence_class='none', matched_map_key='139301', matched_map_key_source='raw_unit_id', override_display_en='Maho (GuP)').resolution

tests\test_glossary_v3_extract_and_candidates.py:593: AssertionError
___ test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards ___

tmp_path = WindowsPath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-50/test_v3_extract_full_report_id0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x00000249ACB3DA90>
capsys = <_pytest.capture.CaptureFixture object at 0x00000249ACB3D9D0>

    def test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        db_path = _build_rt03_derived_db(tmp_path / "inputs" / "master_cdb_derived.db")
        tl_root = create_synthetic_priconne_tl(tmp_path / "PriconneRe-TL")
        v3_path = _write_v3_glossary(tmp_path / "v3" / "glossary.json")
        cfg = _make_cfg(tmp_path, db_path, tl_root, v3_path)
        monkeypatch.setenv("MIMI_REPORTS_DIR", str(cfg.reports_dir))
    
        # Populate a mixed v2 -> v3 workspace: pre-existing glossary_terms, translations, and tl_corpus entries
        with WorkspaceStore(cfg.workspace_db_path) as store:
            v2_bundle = load_and_sync_glossary(store, priconne_tl_root=tl_root)
            # Seed a legacy v2 extraction first to populate entries & translations for discrepancy tests
            extract_derived_db(
                store=store,
                derived_db_path=db_path,
                schema_path=cfg.extraction_schema_path,
                glossary=v2_bundle,
            )
            prior_terms = store.conn.execute(
                "SELECT kind, jp, preferred_en FROM glossary_terms ORDER BY kind, jp"
            ).fetchall()
            assert len(prior_terms) > 0
    
            # Add an existing translation mismatch on unit_data 103601 ('�L���E�J' -> 'WrongKyouka')
            ud_kyouka = store.conn.execute(
                "SELECT entry_id, source_sha256 FROM entries "
                "WHERE source_table='unit_data' AND record_key='unit_id=103601' AND field_path='unit_name'"
            ).fetchone()
            store.upsert_translation(
                entry_id=str(ud_kyouka["entry_id"]),
                source_sha256=str(ud_kyouka["source_sha256"]),
                en_text="WrongKyouka",
                status="REVIEWED",
                origin="human",
                commit=True,
            )
            # Add an existing translation on shared-key emblem '�L���E�J' -> 'EmblemKyoka'
            emb_kyouka = store.conn.execute(
                "SELECT entry_id, source_sha256 FROM entries "
                "WHERE source_table='emblem_data' AND record_key='emblem_id=1' AND field_path='emblem_name'"
            ).fetchone()
            store.upsert_translation(
                entry_id=str(emb_kyouka["entry_id"]),
                source_sha256=str(emb_kyouka["source_sha256"]),
                en_text="EmblemKyoka",
                status="APPROVED",
                origin="human",
                commit=True,
            )
            # Insert unscoped corpus entries (disagreement + blank_mapping) and a scoped entry (must be ignored)
            from mimi.xuat.lookup_forms import compute_four_forms
    
            k_kyouka = compute_four_forms("\u30ad\u30e7\u30a6\u30ab").trimmed_collapsed_sha
            k_maho = compute_four_forms("\u30de\u30db").trimmed_collapsed_sha
            with store.transaction() as conn:
                conn.execute(
                    "INSERT INTO tl_corpus_files(rel_path, file_sha256, ownership, line_count, key_count, regex_count, indexed_at) "
                    "VALUES ('Common.txt', 'abc', 'UNMANAGED', 3, 3, 0, '2026-12-18T00:00:00Z')"
                )
                fid = int(conn.execute("SELECT last_insert_rowid()").fetchone()[0])
                conn.executemany(
                    "INSERT INTO tl_corpus_entries("
                    "file_id, line_no, raw_key, decoded_key, form_exact_sha, form_trim_sha, "
                    "form_collapsed_sha, form_trim_collapsed_sha, en_value, scope_json"
                    ") VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [
                        (fid, 1, "\u30ad\u30e7\u30a6\u30ab", "\u30ad\u30e7\u30a6\u30ab", k_kyouka, k_kyouka, k_kyouka, k_kyouka, "Kyoka", None),
                        (fid, 2, "\u30de\u30db", "\u30de\u30db", k_maho, k_maho, k_maho, k_maho, "   ", ""),
                        (fid, 3, "\u30ad\u30e7\u30a6\u30ab", "\u30ad\u30e7\u30a6\u30ab", k_kyouka, k_kyouka, k_kyouka, k_kyouka, "ScopedOther", '{"scope": 1}'),
                    ],
                )
    
        # Run v3 extract via CLI
        rc = cli.main(
            [
                "--json",
                "--glossary-profile",
                GLOSSARY_PROFILE_V3,
                "--glossary-path",
                str(v3_path),
                "--derived-db",
                str(db_path),
                "--tl-root",
                str(tl_root),
                "--workspace-db",
                str(cfg.workspace_db_path),
                "extract",
            ]
        )
        out1 = json.loads(capsys.readouterr().out)
        assert rc == 0
        assert out1["glossary_profile"] == GLOSSARY_PROFILE_V3
        assert out1["glossary_sha256"]
        assert Path(out1["naming_report_json_path"]).is_file()
        assert Path(out1["naming_report_md_path"]).is_file()
        # CLI naming_summary stays compact counts/histograms only
        assert "candidates" not in out1["naming_summary"]
        assert "discrepancies" not in out1["naming_summary"]
    
        report1 = json.loads(Path(out1["naming_report_json_path"]).read_text(encoding="utf-8"))
        payload1 = report1["payload"]
        assert payload1["policy"]["auto_inserted_translations"] is False
        assert payload1["policy"]["shared_key_propagation"] is False
        assert payload1["policy"]["voice_projection"] is False
        assert payload1["policy"]["sqlite_schema_version"] == "2"
    
        discs = payload1["discrepancies"]
        disc_kinds = {d["kind"] for d in discs}
        assert {
            "unresolved_non_playable_unit_data",
            "unresolved_secondary_field",
            "override_withheld",
            "missing_unit_data",
            "en_mismatch_with_unit_data",
            "jp_diff_en_agree",
            "existing_translation_mismatch",
            "shared_key_translation_divergence",
            "unscoped_corpus_disagreement",
        } <= disc_kinds
    
        # Verify workspace_entry_id naming and existing_status presence
        self_mismatches = [d for d in discs if d["kind"] == "existing_translation_mismatch"]
        assert len(self_mismatches) == 1
        assert self_mismatches[0]["workspace_entry_id"] == str(ud_kyouka["entry_id"])
        assert self_mismatches[0]["existing_status"] == "REVIEWED"
    
        # Shared-key divergence excludes self and compares other_entry_source_sha_matches against sibling
        sib_divs = [d for d in discs if d["kind"] == "shared_key_translation_divergence"]
        assert any(
            d["other_workspace_entry_id"] == str(emb_kyouka["entry_id"])
            and d["other_workspace_entry_id"] != d["workspace_entry_id"]
            and d["existing_status"] == "APPROVED"
            and d["other_entry_source_sha_matches"] is True
            for d in sib_divs
        )
        # Self-entry (ud_kyouka) is not reported as shared_key_translation_divergence against itself
        assert not any(
            d["other_workspace_entry_id"] == d["workspace_entry_id"] for d in sib_divs
        )
    
        # Unscoped corpus disagreements include ownership and blank_mapping, and ignore scoped line 3
        corpus_dis = [d for d in discs if d["kind"] == "unscoped_corpus_disagreement"]
        assert any(
            d["corpus_finding_kind"] == "en_disagreement"
            and d["corpus_en"] == "Kyoka"
            and d["ownership"] == "UNMANAGED"
            for d in corpus_dis
        )
        assert any(
            d["corpus_finding_kind"] == "blank_mapping"
            and d["ownership"] == "UNMANAGED"
            for d in corpus_dis
        )
        assert not any(d["corpus_en"] == "ScopedOther" for d in corpus_dis)
    
        # Inspect SQLite DB state: glossary_terms unchanged, translations untouched, zero voice_summary,
        # non-playable authoritative unit_data has primary_unit_id IS NULL, provenance recorded
        with WorkspaceStore(cfg.workspace_db_path) as store:
            assert store.get_meta("schema_version") == "2"
            after_terms = store.conn.execute(
                "SELECT kind, jp, preferred_en FROM glossary_terms ORDER BY kind, jp"
            ).fetchall()
            assert after_terms == prior_terms
            assert store.conn.execute("SELECT COUNT(*) FROM translations").fetchone()[0] == 2
            assert store.conn.execute("SELECT COUNT(*) FROM translation_history").fetchone()[0] == 0
    
            # No voice_summary anywhere in entries.context_json, while voice_id source column remains
            all_ctxs = [
                json.loads(str(r["context_json"]))
                for r in store.conn.execute("SELECT context_json FROM entries").fetchall()
            ]
            assert all("voice_summary" not in c for c in all_ctxs)
            navi_desc = store.conn.execute(
                "SELECT context_json FROM entries "
                "WHERE source_table='event_navi_comment' AND record_key='comment_id=1' AND field_path='description'"
            ).fetchone()
            assert navi_desc is not None
            assert json.loads(str(navi_desc["context_json"]))["voice_id"] == 55
    
            # Unresolved background (103601 '�X�� ����') -> not reserved, requires_manual_review,
            # and does NOT trigger en_mismatch_with_unit_data or jp_diff_en_agree (None != 'Kyouka' guard)
            bg_1036 = store.conn.execute(
                "SELECT context_json FROM entries "
                "WHERE source_table='unit_background' AND record_key='unit_id=103601' AND field_path='unit_name'"
            ).fetchone()
            bg_meta = json.loads(str(bg_1036["context_json"]))["glossary_v3_name"]
            assert bg_meta["resolved"] is False
            assert bg_meta["reserved_from_llm_workpack"] is False
            assert bg_meta["requires_manual_review"] is True
            assert bg_meta["review_discrepancies"] == ["unresolved_secondary_field"]
            assert bg_meta["informational_discrepancies"] == []
    
            # Non-playable NPC unit_data keeps primary_unit_id IS NULL while still resolved in glossary_v3_name
            npc_ud = store.conn.execute(
                "SELECT owner_scope, primary_unit_id, context_json FROM entries "
                "WHERE source_table='unit_data' AND record_key='unit_id=427101' AND field_path='unit_name'"
            ).fetchone()
>           assert npc_ud["owner_scope"] == "SHARED"
E           AssertionError: assert 'SINGLE_UNIT' == 'SHARED'
E             
E             - SHARED
E             + SINGLE_UNIT

tests\test_glossary_v3_extract_and_candidates.py:954: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_glossary_v3_extract_and_candidates.py::test_v3_relation_graph_playability_stems_and_guards
FAILED tests/test_glossary_v3_extract_and_candidates.py::test_secondary_override_applicability_and_evidence_hierarchy
FAILED tests/test_glossary_v3_extract_and_candidates.py::test_v3_extract_full_report_idempotency_corpus_and_cross_profile_guards
3 failed, 135 passed in 10.72s
~~~
