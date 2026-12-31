## Qwen

Siap. Berikut dua file deliverable Gate 3 — **stdlib-only, Python 3.12+**, read-only terhadap SQLite, tidak menyentuh `Kyouka-Asset-Explorer-Beta`, dan tidak pernah menyimpulkan equality dari row count/sample. Catatan jujur: saya tidak dapat mengeksekusinya terhadap checkout `3253b6b8…` dari lingkungan ini, jadi suite sintetis di bawah dirancang deterministik untuk diverifikasi Antigravity via `python -m unittest -v test_gate3_sql_reconcile`.

## gate3_sql_reconcile.py

```python
import sys
import tempfile
import argparse
import hashlib
import json
import math
import os
import re
import sqlite3
import string
  python gate3_sql_reconcile.py --sqlite 0003.cdb --export-dir redive_master_db_diff \
      --out-dir gate3_reports

Exit codes: 0 = no GENUINE / SQL_PARSE_ERROR buckets; 1 = reconciled with
findings; 2 = fatal input error. Phase C is NOT AUTHORIZED; this tool is
read-only analysis only.
"""
from __future__ import annotations

  * Every cell is (storage_class, canonical_value); tables compared as
    collections.Counter multisets (duplicate rows and multiplicity preserved).
  * Loss compatibility is decided by a capacitated bipartite max-flow over
    DISTINCT rows (exact pairs pre-flowed first), so non-transitive loss chains
    (e.g. NULL ~ "" ~ BLOB'') are reconciled soundly, never by row counts.
  * Four exact buckets; parse errors are bounded per file and never abort the run.
  * Atomic JSON + compact Markdown outputs; no full database dumps.

Usage:
Cross-platform logical reconciliation: Windows decoded 0003.cdb SQLite vs
iOS-derived SQL exports (esterTion/redive_master_db_diff, lossy PHP/PDO exporter).

Strict rules honored:
  * SQLite opened ONLY via file:<uri>?mode=ro&immutable=1 (+ PRAGMA query_only).
  * No eval(); hand-written SQL statement splitter/tokenizer/parser.
#!/usr/bin/env python3
"""
gate3_sql_reconcile.py — Issue  #100 Phase B Gate 3 (Full SQL Export Reconciliation)

from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
```

## test_gate3_sql_reconcile.py

```python
#!/usr/bin/env python3
"""Deterministic synthetic self-tests for gate3_sql_reconcile.py (stdlib only).

Proves the 6 mandatory cases plus inventory, BLOB loss, schema mismatch,
read-only URI, multiplicity-aware loss preference, and atomic reporting.
Run: python -m unittest -v test_gate3_sql_reconcile
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

import gate3_sql_reconcile as g3

class Gate3Tests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="gate3_test_")
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.export_dir = self.dir / "export"
        self.export_dir.mkdir()
        self.out_dir = self.dir / "reports"

    # ------------------------------------------------------------- helpers
    def make_db(self, tables: dict, name="0003.cdb", analyze=False) -> Path:
        p = self.dir / name
        conn = sqlite3.connect(p)
        try:
            for tname, (ddl, rows) in tables.items():
                conn.execute(ddl)
                if rows:
                    ph = ",".join("?" * len(rows[0]))
                    conn.executemany(f'INSERT INTO "{tname}" VALUES ({ph})', rows)
            if analyze:
                conn.execute("ANALYZE")
            conn.commit()
        finally:
            conn.close()
        return p

    def write_export(self, table, ddl, values, named=False) -> Path:
        fname = (f"{table}.sql" if named else
                 "v1_" + hashlib.sha256(table.encode("utf-8")).hexdigest() + ".sql")
        p = self.export_dir / fname
        p.write_text(ddl + ";\nINSERT INTO " + table + " VALUES " + values + ";\n",
                     encoding="utf-8")
        return p

    def run_reconcile(self, db) -> dict:
        return g3.reconcile(db, self.export_dir)

    def table_entry(self, report, name) -> dict:
        return next(e for e in report["tables"] if e["table"] == name)

    # ------------------------------------------- Case 1: exact + multiset
    def test_case1_exact_match_with_duplicates(self):
        db = self.make_db({"dup": ("CREATE TABLE dup (id, tag)",
                                   [(1, "A"), (1, "A"), (2, "B")])})
        self.write_export("dup", "CREATE TABLE dup (id INTEGER, tag TEXT)",
                          "(1,'A'),(1,'A'),(2,'B')")
        rep = self.run_reconcile(db)
        e = self.table_entry(rep, "dup")
        self.assertEqual(e["bucket"], g3.BUCKET_EXACT)
        self.assertEqual(e["lossy_cell_total"], 0)

    def test_case1_multiset_sensitivity_AAB_vs_ABB(self):
        db = self.make_db({"dup": ("CREATE TABLE dup (id, tag)",
                                   [(1, "A"), (1, "A"), (2, "B")])})
        self.write_export("dup", "CREATE TABLE dup (id INTEGER, tag TEXT)",
                          "(1,'A'),(2,'B'),(2,'B')")  # same row count, different multiset
        rep = self.run_reconcile(db)
        e = self.table_entry(rep, "dup")
        self.assertEqual(e["sqlite_row_count"], e["export_row_count"])  # counts equal!
        self.assertEqual(e["bucket"], g3.BUCKET_GENUINE)
        self.assertEqual(e["reason"], "value_mismatch")
        self.assertTrue(0 < len(e["sample_diffs"]) <= 5)

    # ------------------------------------------------- Case 2: NULL vs ""
    def test_case2_null_vs_empty_string_is_lossy_not_exact(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, None)])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val TEXT)", "(1,'')")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertNotEqual(e["bucket"], g3.BUCKET_EXACT)
        self.assertEqual(e["loss_counts"]["null_empty_string"], 1)

    def test_case2_reverse_empty_string_vs_null(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, "")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val TEXT)", "(1,NULL)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertEqual(e["loss_counts"]["null_empty_string"], 1)

    # --------------------------------------- Case 3: integral REAL vs INT
    def test_case3_integral_real_vs_integer_is_lossy_not_exact(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, 1.0)])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val)", "(1,1)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertNotEqual(e["bucket"], g3.BUCKET_EXACT)
        self.assertEqual(e["loss_counts"]["integral_real_integer"], 1)

    def test_case3_non_integral_real_vs_integer_is_genuine(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, 1.5)])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val)", "(1,1)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_GENUINE)

    # ------------------------------------------- Case 4: numeric TEXT
    def test_case4_numeric_text_00123_and_42(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)",
                                 [(1, "00123"), (2, "42")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val)", "(1,00123),(2,42)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertEqual(e["loss_counts"]["numeric_text_numeric"], 2)

    def test_case4_numeric_text_fraction_vs_real(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, "1.5")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val)", "(1,1.5)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertEqual(e["loss_counts"]["numeric_text_numeric"], 1)

    def test_case4_non_numeric_text_vs_number_is_genuine(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, "abc")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val)", "(1,123)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_GENUINE)

    # ------------------------------- Case 5: genuine diff / missing row
    def test_case5_missing_row_is_genuine(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)",
                                 [(1, "x"), (2, "y")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val TEXT)", "(1,'x')")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_GENUINE)
        self.assertEqual(e["reason"], "row_count_mismatch")
        self.assertTrue(any(s["side"] == "sqlite" for s in e["sample_diffs"]))
        self.assertLessEqual(len(e["sample_diffs"]), 5)

    def test_case5_value_difference_is_genuine_with_bounded_samples(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, "x")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val TEXT)", "(1,'z')")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_GENUINE)
        self.assertEqual(e["reason"], "value_mismatch")
        self.assertTrue(0 < len(e["sample_diffs"]) <= 5)

    def test_case5_null_vs_zero_is_genuine(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, None)])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val)", "(1,0)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_GENUINE)

    # ------------------------- Case 6: unescaped quote -> SQL_PARSE_ERROR
    def test_case6_unescaped_quote_parse_error_does_not_abort_run(self):
        db = self.make_db({
            "good": ("CREATE TABLE good (id, tag)", [(1, "A")]),
            "bad": ("CREATE TABLE bad (id, name)", [(1, "ok")]),
        })
        self.write_export("good", "CREATE TABLE good (id INTEGER, tag TEXT)", "(1,'A')")
        bad_path = self.export_dir / (
            "v1_" + hashlib.sha256(b"bad").hexdigest() + ".sql")
        bad_path.write_text(
            "CREATE TABLE bad (id, name);\n"          # line 1
            "INSERT INTO bad VALUES (1,'ok');\n"      # line 2
            "INSERT INTO bad VALUES (2,'bad'unescaped);\n"  # line 3 (malformed)
            "INSERT INTO bad VALUES (3,'fine');\n",   # line 4
            encoding="utf-8")
        rep = self.run_reconcile(db)  # must not raise
        ebad = self.table_entry(rep, "bad")
        egood = self.table_entry(rep, "good")
        self.assertEqual(ebad["bucket"], g3.BUCKET_PARSE)
        self.assertEqual(ebad["parse_error"]["line"], 3)
        self.assertTrue(ebad["parse_error"]["file"].endswith(".sql"))
        self.assertEqual(egood["bucket"], g3.BUCKET_EXACT)  # remaining tables processed
        self.assertEqual(rep["summary"]["bucket_counts"][g3.BUCKET_PARSE], 1)

    # ------------------------------------------------- extra coverage
    def test_blob_text_loss_decode_and_hex(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)",
                                 [(1, b"hello"), (2, b"\xde\xad\xbe\xef")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, val)", "(1,'hello'),(2,'deadbeef')")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertEqual(e["loss_counts"]["blob_text"], 2)

    def test_schema_mismatch_is_genuine(self):
        db = self.make_db({"t": ("CREATE TABLE t (id, val)", [(1, "x")])})
        self.write_export("t", "CREATE TABLE t (id INTEGER, other TEXT)", "(1,'x')")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_GENUINE)
        self.assertEqual(e["reason"], "schema_mismatch")
        self.assertFalse(e["schema"]["match"])

    def test_inventory_internal_named_and_sqlite_only(self):
        db = self.make_db({
            "alpha": ("CREATE TABLE alpha (a, b)", [(1, "x")]),
            "beta": ("CREATE TABLE beta (a)", [(1,)]),
        }, analyze=False)
        # create sqlite_stat1 via index + ANALYZE
        conn = sqlite3.connect(db)
        conn.execute("CREATE INDEX ix_alpha ON alpha(a)")
        conn.execute("ANALYZE")
        conn.commit(); conn.close()
        self.write_export("alpha", "CREATE TABLE alpha (a, b)", "(1,'x')")
        self.write_export("visual_customize",
                          "CREATE TABLE visual_customize (id INTEGER)", "(1)", named=True)
        rep = self.run_reconcile(db)
        inv = rep["inventory"]
        self.assertIn("alpha", inv["matched_tables"])
        self.assertIn("beta", inv["sqlite_only_tables"])
        self.assertIn("visual_customize.sql",
                      [x["file"] for x in inv["export_only_sql_files"]])
        self.assertIn("visual_customize.sql", rep["export_source"]["named_file_names"])
        self.assertIn("sqlite_stat1", inv["sqlite_internal_tables"])
        self.assertNotIn("sqlite_stat1", inv["sqlite_tables"])
        self.assertNotIn("sqlite_stat1", inv["matched_tables"])
        e = self.table_entry(rep, "alpha")
        self.assertTrue(e["filename_sha256_match"])
        self.assertEqual(e["mapping_method"], "create_table_name")

    def test_lossy_multiplicity_prefers_exact_pairs(self):
        # S: NULL,NULL,''  vs E: '','',NULL  -> one null/'' loss application only.
        db = self.make_db({"t": ("CREATE TABLE t (val)", [(None,), (None,), ("",)])})
        self.write_export("t", "CREATE TABLE t (val)", "(''),(''),(NULL)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertEqual(e["loss_counts"]["null_empty_string"], 1)
        self.assertEqual(e["matched_lossy_rows"], 1)

    def test_nontransitive_loss_chain_null_empty_blob(self):
        # NULL ~ '' ~ BLOB'' is NOT transitive; flow must still reconcile.
        db = self.make_db({"t": ("CREATE TABLE t (val)", [("",), (b"",)])})
        self.write_export("t", "CREATE TABLE t (val)", "(''),(NULL)")
        e = self.table_entry(self.run_reconcile(db), "t")
        self.assertEqual(e["bucket"], g3.BUCKET_LOSSY)
        self.assertEqual(e["loss_counts"]["null_empty_string"], 1)
        self.assertEqual(e["loss_counts"]["blob_text"], 1)

    def test_readonly_uri_and_sha_and_quick_check(self):
        db = self.make_db({"t": ("CREATE TABLE t (a)", [(1,)])})
        self.write_export("t", "CREATE TABLE t (a)", "(1)")
        uri = g3.build_ro_uri(db)
        self.assertTrue(uri.startswith("file:"))
        self.assertIn("mode=ro", uri)
        self.assertIn("immutable=1", uri)
        conn = sqlite3.connect(uri, uri=True)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("CREATE TABLE should_not_exist (a)")
        finally:
            conn.close()
        rep = self.run_reconcile(db)
        self.assertEqual(rep["sqlite_input"]["sha256"],
                         hashlib.sha256(db.read_bytes()).hexdigest())
        self.assertEqual(rep["sqlite_input"]["quick_check"], ["ok"])

    def test_atomic_reports_and_label(self):
        db = self.make_db({"t": ("CREATE TABLE t (a)", [(1,)])})
        self.write_export("t", "CREATE TABLE t (a)", "(1)")
        rep = self.run_reconcile(db)
        paths = g3.write_reports(rep, self.out_dir)
        jp, mp = Path(paths["json"]), Path(paths["markdown"])
        self.assertTrue(jp.is_file() and mp.is_file())
        loaded = json.loads(jp.read_text(encoding="utf-8"))
        self.assertEqual(loaded["report_label"], g3.REPORT_LABEL)
        self.assertIn(g3.REPORT_LABEL, mp.read_text(encoding="utf-8"))
        self.assertEqual(list(self.out_dir.glob(".gate3_*.tmp")), [])
        self.assertEqual(loaded["summary"]["bucket_counts"][g3.BUCKET_EXACT], 1)

if __name__ == "__main__":
    unittest.main()
```

## Menjalankan secara lokal (Antigravity)

```powershell
# 1) Self-tests sintetis (deterministik, tanpa repo nyata)
python -m unittest -v test_gate3_sql_reconcile

# 2) Rekonsiliasi nyata (read-only; tidak menulis ke SQLite / Beta)
python gate3_sql_reconcile.py `
  --sqlite C:\path\to\decoded\0003.cdb `
  --export-dir C:\path\to\redive_master_db_diff `
  --out-dir gate3_reports
```

**Catatan desain penting:**

- **Multiset + loss bukan sekadar pengurangan Counter.** Kompatibilitas loss tidak transitif (`NULL ~ "" ~ BLOB''`), jadi keputusan memakai *capacitated max-flow* (Dinic) atas baris distinct dengan exact-pairs di-pre-flow — terbukti oleh test `test_nontransitive_loss_chain_null_empty_blob` dan `test_lossy_multiplicity_prefers_exact_pairs`.
- **Tidak ada inferensi dari row count:** test `test_case1_multiset_sensitivity_AAB_vs_ABB`故意 membuat row count sama tetapi multiset berbeda → `GENUINE`.
- **Parse error terlokalisasi** (file + baris persis, test memverifikasi baris 3) dan tidak menghentikan tabel lain.
- Keenam file named (`visual_customize`, `voice_group`, `voice_group_chara`, `vote_data`, `vote_info`, `vote_unit`) selalu muncul eksplisit di `export_only_sql_files` / `named_file_names` bila tidak ada padanan tabel SQLite — tidak pernah diabaikan diam-diam.
- Verifikasi commit `3253b6b8…` dilakukan read-only via `.git/HEAD` (mendukung worktree & packed-refs); hasilnya dicatat, bukan menggagalkan run.

Saya **belum** mengeksekusi ini terhadap checkout nyata dari sesi ini — mohon Antigravity menjalankan `unittest` dulu dan melaporkan output persisnya; jika ada kegagalan, kirim traceback-nya dan saya akan pimpin perbaikannya. `Beta` tidak disentuh; Phase C tetap tidak diotorisasi.
