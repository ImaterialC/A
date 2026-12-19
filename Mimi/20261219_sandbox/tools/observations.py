"""Characterization probes. Run as a separate test module with Mimi's synthetic fixtures."""

import json
from unittest.mock import patch

import pytest
from mimi.db.store import WorkspaceStore
from mimi.extract.extractor import extract_derived_db
from mimi.extract.glossary_sync import load_and_sync_glossary
from mimi.workpack.validator import validate_translation
from mimi.xuat.exporter import export_translations
from mimi.xuat.simulator import diff_effective_maps, simulate_xuat_load


def test_simulation(synthetic_env):
    cfg, db, root = synthetic_env
    with WorkspaceStore(cfg.workspace_db_path) as store:
        glossary = load_and_sync_glossary(store, priconne_tl_root=root)
        extract_derived_db(
            store=store, derived_db_path=db, schema_path=cfg.extraction_schema_path, glossary=glossary
        )
        row = store.conn.execute(
            "SELECT * FROM entries WHERE category='Items' AND record_key='item_id=2' LIMIT 1"
        ).fetchone()
        simple = {**dict(row), "decoded_jp": "<b>文字</b>", "tags_json": json.dumps(["<b>", "</b>"])}
        print(
            "misnested tags accepted",
            validate_translation(
                entry=simple, en_text="</b>Text<b>", glossary=glossary, val_config=cfg.validation
            ).ok,
        )
        store.upsert_translation(
            entry_id=row["entry_id"],
            source_sha256=row["source_sha256"],
            status="REVIEWED",
            origin="test",
            en_text="Value",
            commit=True,
        )
        args = dict(
            store=store,
            tl_root=root,
            tl_text_dir=cfg.tl_text_dir,
            staging_dir=cfg.staging_dir,
            archive_dir=cfg.archive_dir,
        )
        export_translations(**args, stage=True)
        export_translations(**args, apply_to_tl=True)
        before = simulate_xuat_load(cfg.tl_text_dir)
        store.conn.execute("UPDATE translations SET status='FLAGGED'")
        store.conn.commit()
        preview = export_translations(**args, dry_run=True)
        staged = export_translations(**args, stage=True)
        print("staged planned, txt on disk", staged.files_planned, len(list(cfg.staging_dir.rglob("*.txt"))))
        projected = simulate_xuat_load(cfg.tl_text_dir, overlay_files={})
        applied = export_translations(**args, apply_to_tl=True)
        after = simulate_xuat_load(cfg.tl_text_dir)
        print("pruned dry/apply", preview.orphans_pruned, applied.orphans_pruned)
        print("keys before, projected, applied", *[len(m.collapsed_map) for m in (before, projected, after)])
        print("diff reported changes", diff_effective_maps(before, after)["effective_value_changes"])
        managed = "0_MasterDB/Test.txt"
        overlay = {managed: "鍵=Managed\n", "0_First.txt": "鍵=Other\n"}
        sim = simulate_xuat_load(cfg.tl_text_dir, overlay_files=overlay)
        print(
            "winner, reported shadow count",
            sim.exact_map["鍵"][1],
            diff_effective_maps(before, sim)["still_shadowed_by_unmanaged"],
        )


def test_second_write_failure(synthetic_env):
    cfg, db, root = synthetic_env
    with WorkspaceStore(cfg.workspace_db_path) as store:
        glossary = load_and_sync_glossary(store, priconne_tl_root=root)
        extract_derived_db(
            store=store, derived_db_path=db, schema_path=cfg.extraction_schema_path, glossary=glossary
        )
        for row in store.conn.execute("SELECT * FROM entries WHERE category IN ('Items','Skills')"):
            store.upsert_translation(
                entry_id=row["entry_id"],
                source_sha256=row["source_sha256"],
                status="REVIEWED",
                origin="test",
                en_text="Value",
            )
        store.conn.commit()
        import os

        original = os.replace
        attempts = []

        def interrupted(src, dst):
            attempts.append(dst)
            if len(attempts) == 2:
                raise OSError("simulated second-write failure")
            original(src, dst)

        with (
            patch("mimi.xuat.exporter.os.replace", side_effect=interrupted),
            pytest.raises(OSError, match="second-write"),
        ):
            export_translations(
                store=store,
                tl_root=root,
                tl_text_dir=cfg.tl_text_dir,
                staging_dir=cfg.staging_dir,
                archive_dir=cfg.archive_dir,
                apply_to_tl=True,
            )
        print(
            "files changed",
            len(list((cfg.tl_text_dir / "0_MasterDB").rglob("*.txt"))),
            "registered runs",
            store.conn.execute("SELECT COUNT(*) FROM archive_runs").fetchone()[0],
            "manifest",
            json.loads(next(cfg.archive_dir.rglob("manifest.json")).read_text("utf-8"))["state"],
        )
