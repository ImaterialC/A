"""Regression expectations for the 2026-12-19 safety review. Only synthetic inputs."""

import json
import os
import sqlite3

import pytest

from mimi.cli import main
from mimi.db.store import WorkspaceStore
from mimi.extract.extractor import extract_derived_db
from mimi.extract.glossary_sync import (
    GlossaryProfileError,
    load_and_sync_glossary,
    require_v2_workspace_snapshot,
)
from mimi.extract.readonly import DatabaseSafetyError, open_readonly_sqlite
from mimi.workpack.importer import import_responses
from mimi.workpack.splitter import split_workpacks
from mimi.xuat.archiver import undo_run
from mimi.xuat.exporter import export_translations


@pytest.fixture
def sample(synthetic_env):
    cfg, db, root = synthetic_env
    with WorkspaceStore(cfg.workspace_db_path) as store:
        glossary = load_and_sync_glossary(store, priconne_tl_root=root)
        extract_derived_db(
            store=store, derived_db_path=db, schema_path=cfg.extraction_schema_path, glossary=glossary
        )
        wp = split_workpacks(
            store=store,
            workpack_dir=cfg.workpack_dir,
            glossary=glossary,
            split_config=cfg.split,
            categories=["Items"],
        ).workpack_ids[0]
        item = store.conn.execute("SELECT * FROM workpack_items WHERE workpack_id=?", (wp,)).fetchone()
        yield cfg, store, glossary, item


def respond(sample, *, pack=None, target=None, value="Agent", duplicate=False):
    cfg, store, glossary, item = sample
    pair = {"entry_id": target or item["entry_id"], "en": value}
    data = {"workpack_id": pack or item["workpack_id"], "translations": [pair] * (2 if duplicate else 1)}
    folder = cfg.workpack_dir / "responses"
    (folder / "a.json").write_text(json.dumps(data), encoding="utf-8")
    return import_responses(
        store=store, responses_dir=folder, glossary=glossary, val_config=cfg.validation, promote_clean=True
    )


def approve(sample):
    _, store, _, item = sample
    store.upsert_translation(
        entry_id=item["entry_id"],
        source_sha256=item["source_sha256"],
        en_text="Human",
        origin="human",
        status="APPROVED",
        commit=True,
    )


def apply_tree(sample):
    cfg, store, _, _ = sample
    return export_translations(
        store=store,
        tl_root=cfg.priconne_tl_root,
        tl_text_dir=cfg.tl_text_dir,
        staging_dir=cfg.staging_dir,
        archive_dir=cfg.archive_dir,
        apply_to_tl=True,
    )


def test_workspace_source_alias(tmp_path):
    src = tmp_path / "source.db"
    alias = tmp_path / "alias.db"
    db = sqlite3.connect(src)
    db.execute("CREATE TABLE original(id)")
    db.close()
    os.link(src, alias)
    before = src.read_bytes()
    rc = main(["--derived-db", str(src), "--workspace-db", str(alias), "status"])
    assert (rc, src.read_bytes() == before) == (3, True)


def test_wal_snapshot(tmp_path):
    src = tmp_path / "wal.db"
    db = sqlite3.connect(src)
    try:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE sample(id)")
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        db.execute("INSERT INTO sample VALUES (1)")
        db.commit()
        assert db.execute("SELECT COUNT(*) FROM sample").fetchone()[0] == 1
        try:
            with open_readonly_sqlite(src, copy_snapshot=True) as snapshot:
                assert snapshot.execute("SELECT COUNT(*) FROM sample").fetchone()[0] == 1
        except DatabaseSafetyError:
            pass
    finally:
        db.close()


@pytest.mark.parametrize("wrong", [True, False])
def test_approved_human_untouched(sample, wrong):
    approve(sample)
    respond(sample, pack="absent" if wrong else None)
    row = sample[1].conn.execute("SELECT en_text,status,origin FROM translations").fetchone()
    assert tuple(row) == ("Human", "APPROVED", "human")


@pytest.mark.parametrize(
    "kwargs",
    [
        {"pack": "absent"},
        {"target": "unknown"},
        {"value": 42},
        {"duplicate": True},
    ],
)
def test_bad_response_no_write(sample, kwargs):
    res = respond(sample, **kwargs)
    assert res.entries_imported == 0 and res.parse_errors
    assert sample[1].conn.execute("SELECT status FROM workpacks").fetchone()[0] == "OPEN"


def test_partial_not_validated(sample):
    assert sample[1].conn.execute("SELECT COUNT(*) FROM workpack_items").fetchone()[0] > 1
    assert respond(sample).entries_passed == 1
    assert sample[1].conn.execute("SELECT status FROM workpacks").fetchone()[0] == "IMPORTED"


def test_drift_cannot_be_revalidated(sample, capsys):
    cfg, store, _, item = sample
    store.conn.execute("UPDATE entries SET source_sha256='changed' WHERE entry_id=?", (item["entry_id"],))
    store.conn.commit()
    res = respond(sample)
    if res.entries_imported:
        main(
            ["--tl-root", str(cfg.priconne_tl_root), "--workspace-db", str(cfg.workspace_db_path), "validate"]
        )
    row = store.conn.execute("SELECT status,source_sha256 FROM translations").fetchone()
    assert row is None, tuple(row)


def test_broken_provenance(sample):
    store = sample[1]
    store.conn.execute("UPDATE snapshots SET provenance_json='{'")
    with pytest.raises(GlossaryProfileError):
        require_v2_workspace_snapshot(store, operation="export")


@pytest.mark.parametrize("orphan", [True, False])
def test_dirty_or_untracked_file(sample, orphan):
    cfg, store, _, _ = sample
    approve(sample)
    p = cfg.tl_text_dir / "0_MasterDB" / "Items.txt"
    if orphan:
        apply_tree(sample)
        assert p.is_file()
        store.conn.execute("UPDATE translations SET status='FLAGGED'")
        store.conn.commit()
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(b"manual=unique\n")
    try:
        apply_tree(sample)
    except RuntimeError:
        pass
    assert p.exists() and p.read_bytes() == b"manual=unique\n"


def test_undo_preserves_recreated_orphan(sample):
    cfg, store, _, _ = sample
    approve(sample)
    apply_tree(sample)
    p = cfg.tl_text_dir / "0_MasterDB" / "Items.txt"
    store.conn.execute("UPDATE translations SET status='FLAGGED'")
    store.conn.commit()
    assert apply_tree(sample).orphans_pruned == 1
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(b"new=work\n")
    try:
        undo_run(store=store, tl_text_dir=cfg.tl_text_dir)
    except RuntimeError:
        pass
    assert p.read_bytes() == b"new=work\n"


def test_undo_blocks_missing_backup(sample):
    cfg, store, _, _ = sample
    approve(sample)
    apply_tree(sample)
    store.conn.execute("UPDATE translations SET en_text='Second'")
    store.conn.commit()
    exp = apply_tree(sample)
    (cfg.archive_dir / exp.run_id / "prev_managed" / "0_MasterDB" / "Items.txt").unlink()
    with pytest.raises(RuntimeError):
        undo_run(store=store, tl_text_dir=cfg.tl_text_dir)


def test_finish_bad_json_no_apply(sample):
    cfg, _, _, _ = sample
    approve(sample)
    (cfg.workpack_dir / "responses" / "bad.json").write_text("{", encoding="utf-8")
    config = cfg.workspace_db_path.parent / "settings.json"
    config.write_text(
        json.dumps(
            {
                name: str(getattr(cfg, name))
                for name in (
                    "workspace_db_path",
                    "workpack_dir",
                    "archive_dir",
                    "priconne_tl_root",
                    "staging_dir",
                )
            }
        ),
        encoding="utf-8",
    )
    rc = main(["--config", str(config), "finish", "--apply"])
    assert (rc != 0, (cfg.tl_text_dir / "0_MasterDB" / "Items.txt").is_file()) == (True, False)


def test_resplit_changes_identity(sample):
    cfg, store, glossary, item = sample
    store.conn.execute("UPDATE entries SET source_sha256='changed' WHERE entry_id=?", (item["entry_id"],))
    store.conn.commit()
    ids = split_workpacks(
        store=store,
        workpack_dir=cfg.workpack_dir,
        glossary=glossary,
        split_config=cfg.split,
        categories=["Items"],
    ).workpack_ids
    assert item["workpack_id"] not in ids
    assert respond(sample).entries_imported == 0


def test_out_of_pack_existing_id(sample):
    outside = (
        sample[1]
        .conn.execute("SELECT entry_id FROM entries WHERE category='Character' LIMIT 1")
        .fetchone()[0]
    )
    assert respond(sample, target=outside).entries_imported == 0


def test_undo_wrong_root(sample, tmp_path):
    cfg, store, _, _ = sample
    approve(sample)
    apply_tree(sample)
    other = tmp_path / "other" / "Text"
    path = other / "0_MasterDB" / "Items.txt"
    path.parent.mkdir(parents=True)
    path.write_bytes((cfg.tl_text_dir / "0_MasterDB" / "Items.txt").read_bytes())
    try:
        undo_run(store=store, tl_text_dir=other)
    except RuntimeError:
        pass
    assert path.exists()


def test_non_utf8_retirement(sample):
    cfg, store, _, item = sample
    approve(sample)
    key = store.conn.execute(
        "SELECT decoded_jp FROM entries WHERE entry_id=?", (item["entry_id"],)
    ).fetchone()[0]
    p = cfg.tl_text_dir / "Keep.txt"
    initial = (key + "=Human\r\n").encode() + b"Other=\x80\r\n"
    p.write_bytes(initial)
    try:
        export_translations(
            store=store,
            tl_root=cfg.priconne_tl_root,
            tl_text_dir=cfg.tl_text_dir,
            staging_dir=cfg.staging_dir,
            archive_dir=cfg.archive_dir,
            apply_to_tl=True,
            retire_duplicates="identical",
        )
    except UnicodeDecodeError:
        pass
    assert p.read_bytes() == initial


def test_bad_linked_metadata(sample):
    store = sample[1]
    store.conn.execute("UPDATE workpack_items SET linked_entries_json='{'")
    store.conn.commit()
    assert respond(sample).entries_imported == 0


def test_partial_finish_no_apply(sample):
    cfg, _, _, item = sample
    folder = cfg.workpack_dir / "responses"
    data = {
        "workpack_id": item["workpack_id"],
        "translations": [{"entry_id": item["entry_id"], "en": "First"}],
    }
    (folder / "answer.md").write_text(json.dumps(data), encoding="utf-8")
    config = cfg.workspace_db_path.parent / "settings.json"
    config.write_text(
        json.dumps(
            {
                name: str(getattr(cfg, name))
                for name in (
                    "workspace_db_path",
                    "workpack_dir",
                    "archive_dir",
                    "priconne_tl_root",
                    "staging_dir",
                )
            }
        ),
        encoding="utf-8",
    )
    rc = main(["--config", str(config), "finish", "--apply"])
    assert (rc != 0, (cfg.tl_text_dir / "0_MasterDB" / "Items.txt").is_file()) == (True, False)


def test_old_pack_cannot_replace_new_review(sample):
    cfg, store, glossary, item = sample
    assert respond(sample, value="First").entries_passed == 1
    new_pack = split_workpacks(
        store=store,
        workpack_dir=cfg.workpack_dir,
        glossary=glossary,
        split_config=cfg.split,
        categories=["Items"],
        statuses=["REVIEWED"],
    ).workpack_ids[0]
    respond(sample, pack=new_pack, value="New")
    assert store.conn.execute("SELECT en_text FROM translations").fetchone()[0] == "New"
    respond(sample, pack=item["workpack_id"], value="First")
    assert store.conn.execute("SELECT en_text FROM translations").fetchone()[0] == "New"


def test_partial_id_set_unknown_only(sample):
    respond(sample, target="nonexistent")
    assert sample[1].conn.execute("SELECT status FROM workpacks").fetchone()[0] == "OPEN"


def test_mixed_workpack_preserves_protected_member(sample):
    cfg, store, glossary, item = sample
    approve(sample)
    others = [
        r[0]
        for r in store.conn.execute(
            "SELECT entry_id FROM workpack_items WHERE entry_id<>?", (item["entry_id"],)
        )
    ]
    assert others
    folder = cfg.workpack_dir / "responses"
    data = {
        "workpack_id": item["workpack_id"],
        "translations": [{"entry_id": i, "en": "New"} for i in [others[0], item["entry_id"]]],
    }
    (folder / "mixed.json").write_text(json.dumps(data), encoding="utf-8")
    result = import_responses(
        store=store, responses_dir=folder, glossary=glossary, val_config=cfg.validation, promote_clean=True
    )
    assert result.entries_imported == 0
    assert store.conn.execute("SELECT COUNT(*) FROM translations").fetchone()[0] == 1
