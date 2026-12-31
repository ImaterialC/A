#!/usr/bin/env python3
"""
gate3_sql_reconcile.py — Issue #100 Phase B Gate 3 (Full SQL Export Reconciliation)

Cross-platform logical reconciliation: Windows decoded 0003.cdb SQLite vs
iOS-derived SQL exports (esterTion/redive_master_db_diff, lossy PHP/PDO exporter).

Strict rules honored:
  * SQLite opened ONLY via file:<uri>?mode=ro&immutable=1 (+ PRAGMA query_only).
  * No eval(); hand-written SQL statement splitter / tokenizer / parser.
  * Every cell is (storage_class, canonical_value); tables compared as
    collections.Counter multisets (duplicate rows and multiplicity preserved).
  * Loss compatibility decided by capacitated bipartite max-flow (Dinic) over
    DISTINCT rows with exact pairs pre-flowed first, so non-transitive loss
    chains (NULL ~ "" ~ BLOB'') and multiplicity preference reconcile soundly.
  * Four exact buckets; SQL parse errors isolated per file with exact line and
    never abort the remaining tables.
  * Atomic JSON + compact Markdown outputs; no full database dumps.

Usage:
  python gate3_sql_reconcile.py --sqlite 0003.cdb --export-dir redive_master_db_diff \
      --out-dir gate3_reports

Exit codes: 0 = no GENUINE / SQL_PARSE_ERROR buckets; 1 = reconciled with
findings; 2 = fatal input error. Phase C is NOT AUTHORIZED; read-only analysis.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sqlite3
import string
import sys
import tempfile
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

TOOL_VERSION = "1.0.0"
REPORT_LABEL = ("Cross-platform logical reconciliation: Windows decoded 0003.cdb "
                "SQLite vs iOS-derived SQL exports")
DEFAULT_EXPECTED_COMMIT = "3253b6b85f1cbccc61602fba174b51f1c05b7c3f"
PHASE_NOTE = "Issue #100 Phase B Gate 3 — read-only analysis; Phase C NOT AUTHORIZED."

BUCKET_EXACT = "EXACT_TYPE_AND_MULTISET_MATCH"
BUCKET_LOSSY = "LOSSY_EXPORTER_COMPATIBLE_ONLY"
BUCKET_GENUINE = "GENUINE_DATA_OR_PLATFORM_DIFF"
BUCKET_PARSE = "SQL_PARSE_ERROR"
BUCKETS = (BUCKET_EXACT, BUCKET_LOSSY, BUCKET_GENUINE, BUCKET_PARSE)

LOSS_CATEGORIES = ("null_empty_string", "integral_real_integer",
                   "numeric_text_numeric", "blob_text")
LOSS_RULES_DOC = {
    "null_empty_string": "NULL <-> empty TEXT '' (bidirectional collapse).",
    "integral_real_integer": "Integral REAL (1.0) <-> INTEGER (1), exact integer equality.",
    "numeric_text_numeric": "Numeric-looking TEXT ('00123', '42', '1.5') <-> INTEGER/REAL "
                            "emitted unquoted; exact decimal/integer comparison, "
                            "round-trip float comparison for fractional REAL.",
    "blob_text": "BLOB <-> TEXT via UTF-8 (surrogateescape) byte round-trip or hex string.",
}
MAX_SAMPLE_DIFFS = 5

HASH_NAME_RE = re.compile(r"v1_([0-9a-f]{64})\.sql")
_WS = re.compile(r"\s+")
_SPECIAL = re.compile(r'''['"`\[;\n]|--|/\*''')
_WORD = re.compile(r"[A-Za-z_][A-Za-z_0-9$]*")
_NUMBER = re.compile(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")
_HEXINT = re.compile(r"0[xX][0-9a-fA-F]+")
_INT_TEXT = re.compile(r"[+-]?\d+")
_NUM_TEXT = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")
_HEX_TEXT = re.compile(r"[0-9a-fA-F]+")

TABLE_CONSTRAINT_HEADS = {"CONSTRAINT", "PRIMARY", "UNIQUE", "CHECK", "FOREIGN"}
COLUMN_CONSTRAINT_HEADS = {"CONSTRAINT", "PRIMARY", "NOT", "NULL", "UNIQUE", "CHECK",
                           "DEFAULT", "COLLATE", "REFERENCES", "GENERATED", "AS"}
IGNORE_STATEMENT_HEADS = {"BEGIN", "COMMIT", "END", "PRAGMA", "ANALYZE", "VACUUM",
                          "REINDEX", "SAVEPOINT", "RELEASE", "SET", "START"}


class SQLParseError(Exception):
    def __init__(self, message: str, line: int | None = None, path: str | None = None):
        self.message, self.line, self.path = message, line, path
        loc = f"{path or '<sql>'}:{line if line is not None else '?'}"
        super().__init__(f"{loc}: {message}")


# ---------------------------------------------------------------- SQL scanning
def _scan_quoted(text: str, i: int, quote: str, line: int, path: str):
    """i points just after the opening quote. Returns (content, next_i, line)."""
    start_line, n, chunks = line, len(text), []
    while True:
        j = text.find(quote, i)
        if j < 0:
            raise SQLParseError(f"unterminated {quote} quoted literal", start_line, path)
        if j + 1 < n and text[j + 1] == quote:  # doubled-quote escape
            chunks.append(text[i:j]); chunks.append(quote)
            line += text.count("\n", i, j + 2); i = j + 2
            continue
        chunks.append(text[i:j]); line += text.count("\n", i, j)
        return "".join(chunks), j + 1, line


def split_statements(text: str, path: str) -> list[tuple[str, int]]:
    """Quote/comment-aware statement splitter. Raises SQLParseError with line."""
    n, i, line, out = len(text), 0, 1, []
    while i < n:
        m = _WS.match(text, i)
        if m:
            line += text.count("\n", i, m.end()); i = m.end(); continue
        if text.startswith("--", i):
            j = text.find("\n", i + 2)
            if j < 0: break
            i = j; continue
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            if j < 0: raise SQLParseError("unterminated block comment", line, path)
            line += text.count("\n", i, j + 2); i = j + 2; continue
        start, start_line = i, line
        while True:
            m = _SPECIAL.search(text, i)
            if m is None:
                out.append((text[start:n], start_line)); i = n; break
            j, g = m.start(), m.group()
            if g == "\n":
                line += 1; i = j + 1; continue
            if g == "--":
                k = text.find("\n", j + 2); i = n if k < 0 else k; continue
            if g == "/*":
                k = text.find("*/", j + 2)
                if k < 0: raise SQLParseError("unterminated block comment", line, path)
                line += text.count("\n", j, k + 2); i = k + 2; continue
            if g == ";":
                out.append((text[start:j], start_line)); i = j + 1; break
            q, open_line, i = g, line, j + 1
            if q == "[":
                k = text.find("]", i)
                if k < 0: raise SQLParseError("unterminated bracket identifier", open_line, path)
                line += text.count("\n", i, k); i = k + 1; continue
            while True:
                k = text.find(q, i)
                if k < 0:
                    raise SQLParseError(f"unterminated {q} quoted literal", open_line, path)
                if k + 1 < n and text[k + 1] == q:
                    line += text.count("\n", i, k + 2); i = k + 2; continue
                line += text.count("\n", i, k); i = k + 1; break
    return out


def tokenize(stmt: str, base_line: int, path: str) -> list[tuple]:
    """Tokens: (kind, value, line); kind in WORD/IDENT/STRING/NUMBER/BLOB/PUNCT."""
    tokens, i, n, line = [], 0, len(stmt), base_line
    while i < n:
        m = _WS.match(stmt, i)
        if m:
            line += stmt.count("\n", i, m.end()); i = m.end(); continue
        if stmt.startswith("--", i):
            j = stmt.find("\n", i + 2); i = n if j < 0 else j; continue
        if stmt.startswith("/*", i):
            j = stmt.find("*/", i + 2)
            if j < 0: raise SQLParseError("unterminated block comment", line, path)
            line += stmt.count("\n", i, j + 2); i = j + 2; continue
        c = stmt[i]
        if c in "'\"`":
            ln = line
            content, i, line = _scan_quoted(stmt, i + 1, c, line, path)
            tokens.append(("STRING" if c == "'" else "IDENT", content, ln)); continue
        if c == "[":
            j = stmt.find("]", i + 1)
            if j < 0: raise SQLParseError("unterminated bracket identifier", line, path)
            content = stmt[i + 1:j]; line += stmt.count("\n", i + 1, j); i = j + 1
            tokens.append(("IDENT", content, line)); continue
        if c == "0" and i + 1 < n and stmt[i + 1] in "xX":
            m = _HEXINT.match(stmt, i)
            if m:
                tokens.append(("NUMBER", m.group(), line)); i = m.end(); continue
        if c.isdigit() or (c == "." and i + 1 < n and stmt[i + 1].isdigit()):
            m = _NUMBER.match(stmt, i)
            if not m: raise SQLParseError("malformed numeric literal", line, path)
            tokens.append(("NUMBER", m.group(), line)); i = m.end(); continue
        if c.isalpha() or c == "_":
            m = _WORD.match(stmt, i)
            word, j = m.group(), m.end()
            if word in ("x", "X") and j < n and stmt[j] == "'":
                ln = line
                content, j, line = _scan_quoted(stmt, j + 1, "'", line, path)
                if len(content) % 2 or any(ch not in string.hexdigits for ch in content):
                    raise SQLParseError("malformed BLOB literal", ln, path)
                tokens.append(("BLOB", bytes.fromhex(content), ln)); i = j; continue
            tokens.append(("WORD", word, line)); i = j; continue
        tokens.append(("PUNCT", c, line)); i += 1
    return tokens


def _read_name(tokens, i, path):
    n = len(tokens)
    if i >= n or tokens[i][0] not in {"IDENT", "WORD", "STRING"}:
        raise SQLParseError("expected table/column identifier",
                            tokens[min(i, n - 1)][2], path)
    name = tokens[i][1]; i += 1
    if i < n and tokens[i][0] == "PUNCT" and tokens[i][1] == ".":
        i += 1
        if i >= n or tokens[i][0] not in {"IDENT", "WORD", "STRING"}:
            raise SQLParseError("expected identifier after schema '.'", tokens[i - 1][2], path)
        name = tokens[i][1]; i += 1
    return name, i


def _parse_create(tokens, path):
    n = len(tokens)

    def is_word(idx, *words):
        return idx < n and tokens[idx][0] == "WORD" and tokens[idx][1].upper() in words

    def err(msg, idx):
        raise SQLParseError(msg, tokens[min(idx, n - 1)][2], path)

    if not is_word(0, "CREATE"): err("expected CREATE", 0)
    i = 1
    if is_word(i, "TEMP", "TEMPORARY"): i += 1
    if not is_word(i, "TABLE"): err("expected TABLE", i)
    i += 1
    if is_word(i, "IF"):
        if is_word(i + 1, "NOT") and is_word(i + 2, "EXISTS"): i += 3
        else: err("malformed IF NOT EXISTS", i)
    name, i = _read_name(tokens, i, path)
    if i >= n or not (tokens[i][0] == "PUNCT" and tokens[i][1] == "("):
        err("expected '(' after table name", i)
    i += 1
    defs, cur, depth = [], [], 1
    while i < n:
        k, v, _ln = tokens[i]
        if k == "PUNCT" and v == "(":
            depth += 1; cur.append(tokens[i]); i += 1
        elif k == "PUNCT" and v == ")":
            depth -= 1
            if depth == 0:
                if cur: defs.append(cur)
                i += 1; break
            cur.append(tokens[i]); i += 1
        elif k == "PUNCT" and v == "," and depth == 1:
            if not cur: err("empty column definition", i)
            defs.append(cur); cur = []; i += 1
        else:
            cur.append(tokens[i]); i += 1
    else:
        err("unterminated CREATE TABLE definition", 0)
    columns, types = [], []
    for d in defs:
        k0, v0, ln0 = d[0]
        if k0 == "WORD" and v0.upper() in TABLE_CONSTRAINT_HEADS:
            continue
        if k0 not in {"IDENT", "WORD", "STRING"}:
            raise SQLParseError("invalid column definition", ln0, path)
        columns.append(v0)
        pieces, dep = [], 0
        for kk, vv, _ll in d[1:]:
            if dep == 0 and kk == "WORD" and vv.upper() in COLUMN_CONSTRAINT_HEADS:
                break
            if kk == "PUNCT" and vv == "(": dep += 1
            if kk == "PUNCT" and vv == ")": dep -= 1
            pieces.append(f"'{vv}'" if kk == "STRING" else str(vv))
        types.append(" ".join(pieces))
    if not columns: err("CREATE TABLE has no columns", 0)
    return name, columns, types


def _parse_value(tokens, i, path):
    n = len(tokens)
    if i >= n: raise SQLParseError("expected value", tokens[-1][2], path)
    sign = ""
    k, v, ln = tokens[i]
    if k == "PUNCT" and v in "+-":
        sign = v; i += 1
        if i >= n: raise SQLParseError("expected number after sign", ln, path)
        k, v, ln = tokens[i]
    if k in ("STRING", "IDENT"):  # IDENT: SQLite double-quote string fallback
        cell = ("TEXT", v)
    elif k == "NUMBER":
        if v.lower().startswith("0x"):
            iv = int(v, 16)
            if sign == "-": iv = -iv
            cell = ("INTEGER", iv) if -(2**63) <= iv < 2**63 else ("REAL", float(iv))
        else:
            raw = ("-" if sign == "-" else "") + v
            if "." in raw or "e" in raw or "E" in raw:
                cell = ("REAL", float(raw))
            else:
                iv = int(raw, 10)
                cell = ("INTEGER", iv) if -(2**63) <= iv < 2**63 else ("REAL", float(raw))
    elif k == "BLOB" and not sign:
        cell = ("BLOB", v)
    elif k == "WORD" and not sign:
        w = v.upper()
        if w == "NULL": cell = ("NULL", None)
        elif w == "TRUE": cell = ("INTEGER", 1)
        elif w == "FALSE": cell = ("INTEGER", 0)
        else: raise SQLParseError(f"unsupported value keyword {v!r}", ln, path)
    else:
        raise SQLParseError(f"unsupported value token {v!r}", ln, path)
    return cell, i + 1


def _parse_insert(tokens, path):
    n = len(tokens)

    def is_word(idx, *words):
        return idx < n and tokens[idx][0] == "WORD" and tokens[idx][1].upper() in words

    def is_punct(idx, ch):
        return idx < n and tokens[idx][0] == "PUNCT" and tokens[idx][1] == ch

    def err(msg, idx):
        raise SQLParseError(msg, tokens[min(idx, n - 1)][2], path)

    if not is_word(0, "INSERT", "REPLACE"): err("expected INSERT", 0)
    i = 1
    if is_word(i, "OR"):
        i += 1
        if not is_word(i, "ROLLBACK", "ABORT", "REPLACE", "FAIL", "IGNORE"):
            err("malformed INSERT OR action", i)
        i += 1
    if not is_word(i, "INTO"): err("expected INTO", i)
    i += 1
    name, i = _read_name(tokens, i, path)
    collist = None
    if is_punct(i, "("):
        i += 1; collist = []
        while True:
            if i >= n or tokens[i][0] not in {"IDENT", "WORD", "STRING"}:
                err("expected column name in INSERT column list", i)
            collist.append(tokens[i][1]); i += 1
            if is_punct(i, ","): i += 1; continue
            if is_punct(i, ")"): i += 1; break
            err("expected ',' or ')' in column list", i)
    if not is_word(i, "VALUES"):
        err("expected VALUES (unsupported INSERT form)", i)
    i += 1
    rows = []
    while True:
        if not is_punct(i, "("): err("expected '(' to start VALUES row", i)
        i += 1; row = []
        while True:
            cell, i = _parse_value(tokens, i, path)
            row.append(cell)
            if is_punct(i, ","): i += 1; continue
            if is_punct(i, ")"): i += 1; break
            err("expected ',' or ')' in VALUES row", i)
        rows.append(tuple(row))
        if is_punct(i, ","): i += 1; continue
        break
    if i != n: err("unexpected trailing tokens after INSERT", i)
    return name, collist, rows


@dataclass
class ExportParseResult:
    table_name: str | None = None
    create_columns: list[str] | None = None
    column_types: list[str] | None = None
    columns: list[str] | None = None
    rows: list = field(default_factory=list)
    error: SQLParseError | None = None


def parse_export_file(path: Path) -> ExportParseResult:
    res = ExportParseResult()
    p = str(path)
    try:
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
    except OSError as e:
        res.error = SQLParseError(f"read failure: {e}", None, p)
        return res
    inserts = []
    try:
        for stmt, line in split_statements(text, p):
            tokens = tokenize(stmt, line, p)
            if not tokens: continue
            k, v, ln = tokens[0]
            if k != "WORD":
                raise SQLParseError("unexpected statement start", ln, p)
            w = v.upper()
            if w == "CREATE":
                j = 1
                if j < len(tokens) and tokens[j][0] == "WORD" and tokens[j][1].upper() in ("TEMP", "TEMPORARY"):
                    j += 1
                head = tokens[j][1].upper() if j < len(tokens) and tokens[j][0] == "WORD" else ""
                if head == "TABLE":
                    name, cols, types = _parse_create(tokens, p)
                    if res.table_name is not None and res.table_name != name:
                        raise SQLParseError("multiple CREATE TABLE statements in file", ln, p)
                    res.table_name, res.create_columns, res.column_types = name, cols, types
                elif head in {"INDEX", "UNIQUE", "VIEW", "TRIGGER"}:
                    continue
                else:
                    raise SQLParseError(f"unsupported CREATE target {head!r}", ln, p)
            elif w in {"INSERT", "REPLACE"}:
                name, collist, rows = _parse_insert(tokens, p)
                if res.table_name is None:
                    res.table_name = name
                elif res.table_name != name:
                    raise SQLParseError("multiple tables in export file", ln, p)
                inserts.append((collist, rows, ln))
            elif w in IGNORE_STATEMENT_HEADS:
                continue
            else:
                raise SQLParseError(f"unsupported statement {w}", ln, p)
        cols = res.create_columns
        if cols is None:
            for collist, _rows, _ln in inserts:
                if collist is not None:
                    cols = collist; break
        res.columns = cols
        out = []
        for collist, rows, ln in inserts:
            if collist is None or cols is None:
                out.extend(rows); continue
            idxmap = {c.casefold(): ix for ix, c in enumerate(cols)}
            if len(set(c.casefold() for c in collist)) != len(collist):
                raise SQLParseError("duplicate names in INSERT column list", ln, p)
            try:
                order = [idxmap[c.casefold()] for c in collist]
            except KeyError:
                raise SQLParseError("INSERT column list not present in table columns", ln, p)
            for r in rows:
                if len(r) != len(order):
                    raise SQLParseError("row width does not match INSERT column list", ln, p)
                out.append(tuple(r[ix] for ix in order))
        res.rows = out
    except SQLParseError as e:
        res.error = e
    return res


# ------------------------------------------------------- typed cells & loss rules
def cell_from_python(v) -> tuple:
    if v is None: return ("NULL", None)
    if isinstance(v, int): return ("INTEGER", v)
    if isinstance(v, float): return ("REAL", v)
    if isinstance(v, str): return ("TEXT", v)
    if isinstance(v, (bytes, bytearray, memoryview)): return ("BLOB", bytes(v))
    raise TypeError(f"unexpected SQLite value type {type(v)!r}")


def cell_to_json(cell) -> dict:
    cls, v = cell
    if cls == "BLOB": return {"class": cls, "value": "hex:" + v.hex()}
    if cls == "REAL" and not math.isfinite(v): return {"class": cls, "value": repr(v)}
    return {"class": cls, "value": v}


def _integral_real_matches(r: float, i: int) -> bool:
    return math.isfinite(r) and r.is_integer() and int(r) == i


def _numeric_text_matches(t: str, cls: str, v) -> bool:
    if not _NUM_TEXT.fullmatch(t): return False
    if cls == "INTEGER":
        if _INT_TEXT.fullmatch(t): return int(t) == v
        try: return Decimal(t) == Decimal(v)
        except InvalidOperation: return False
    if cls == "REAL":
        if _INT_TEXT.fullmatch(t):
            return math.isfinite(v) and v.is_integer() and int(t) == int(v)
        try: return float(t) == v
        except (ValueError, OverflowError): return False
    return False


def _blob_text_matches(blob: bytes, t: str) -> bool:
    if t.encode("utf-8", "surrogateescape") == blob: return True
    if t and len(t) % 2 == 0 and _HEX_TEXT.fullmatch(t):
        return bytes.fromhex(t) == blob
    return False


def cell_relation(a: tuple, b: tuple) -> str | None:
    """'EXACT', a loss-category name, or None (incompatible)."""
    if a == b: return "EXACT"
    ca, va = a; cb, vb = b
    if ca == "NULL" and cb == "TEXT" and vb == "": return "null_empty_string"
    if cb == "NULL" and ca == "TEXT" and va == "": return "null_empty_string"
    if ca == "REAL" and cb == "INTEGER" and _integral_real_matches(va, vb):
        return "integral_real_integer"
    if cb == "REAL" and ca == "INTEGER" and _integral_real_matches(vb, va):
        return "integral_real_integer"
    if ca == "TEXT" and cb in ("INTEGER", "REAL") and _numeric_text_matches(va, cb, vb):
        return "numeric_text_numeric"
    if cb == "TEXT" and ca in ("INTEGER", "REAL") and _numeric_text_matches(vb, ca, va):
        return "numeric_text_numeric"
    if ca == "BLOB" and cb == "TEXT" and _blob_text_matches(va, vb): return "blob_text"
    if cb == "BLOB" and ca == "TEXT" and _blob_text_matches(vb, va): return "blob_text"
    return None


def row_relation(ra: tuple, rb: tuple) -> Counter | None:
    if len(ra) != len(rb): return None
    loss = Counter()
    for a, b in zip(ra, rb):
        if a == b: continue
        cat = cell_relation(a, b)
        if cat is None: return None
        loss[cat] += 1
    return loss


# --------------------------------------------- candidate indexes + max-flow match
def _build_column_indexes(e_rows: list):
    ncols = len(e_rows[0]) if e_rows else 0
    exact = [defaultdict(set) for _ in range(ncols)]
    tint = [defaultdict(set) for _ in range(ncols)]
    tfloat = [defaultdict(set) for _ in range(ncols)]
    for j, row in enumerate(e_rows):
        for c, cell in enumerate(row):
            exact[c][cell].add(j)
            cls, v = cell
            if cls == "TEXT" and _NUM_TEXT.fullmatch(v):
                try: tfloat[c][float(v)].add(j)
                except (ValueError, OverflowError): pass
                if _INT_TEXT.fullmatch(v): tint[c][int(v)].add(j)
    return {"exact": exact, "tint": tint, "tfloat": tfloat}


def _candidates(row: tuple, idx: dict) -> set:
    sets = []
    for c, cell in enumerate(row):
        ex, ti, tf = idx["exact"][c], idx["tint"][c], idx["tfloat"][c]
        s = set(ex.get(cell, ()))
        cls, v = cell
        if cls == "NULL":
            s |= ex.get(("TEXT", ""), ())
        elif cls == "TEXT":
            if v == "": s |= ex.get(("NULL", None), ())
            s |= ex.get(("BLOB", v.encode("utf-8", "surrogateescape")), ())
            if v and len(v) % 2 == 0 and _HEX_TEXT.fullmatch(v):
                s |= ex.get(("BLOB", bytes.fromhex(v)), ())
            if _NUM_TEXT.fullmatch(v):
                if _INT_TEXT.fullmatch(v):
                    s |= ex.get(("INTEGER", int(v)), ())
                else:
                    try:
                        d = Decimal(v)
                        if d == d.to_integral_value(): s |= ex.get(("INTEGER", int(d)), ())
                    except InvalidOperation: pass
                try: s |= ex.get(("REAL", float(v)), ())
                except (ValueError, OverflowError): pass
        elif cls == "INTEGER":
            f = float(v)
            if math.isfinite(f) and int(f) == v: s |= ex.get(("REAL", f), ())
            s |= ti.get(v, ())
            s |= tf.get(f, ())
        elif cls == "REAL":
            if math.isfinite(v) and v.is_integer() and -(2**63) <= int(v) < 2**63:
                s |= ex.get(("INTEGER", int(v)), ())
            s |= tf.get(v, ())
        elif cls == "BLOB":
            s |= ex.get(("TEXT", v.decode("utf-8", "surrogateescape")), ())
            h = v.hex()
            s |= ex.get(("TEXT", h), ())
            s |= ex.get(("TEXT", h.upper()), ())
        sets.append(s)
    sets.sort(key=len)
    cand = sets[0] if sets else set()
    for s in sets[1:]:
        cand &= s
        if not cand: break
    return cand


class _Edge:
    __slots__ = ("to", "rev", "cap")

    def __init__(self, to, rev, cap):
        self.to, self.rev, self.cap = to, rev, cap


class _Dinic:
    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n)]

    def add(self, u, v, c):
        f = _Edge(v, len(self.g[v]), c)
        r = _Edge(u, len(self.g[u]), 0)
        self.g[u].append(f); self.g[v].append(r)
        return f

    def push(self, e, f):
        e.cap -= f
        self.g[e.to][e.rev].cap += f

    def max_flow(self, s, t):
        flow, n, g = 0, self.n, self.g
        while True:
            level = [-1] * n; level[s] = 0; dq = deque([s])
            while dq:
                u = dq.popleft()
                for e in g[u]:
                    if e.cap > 0 and level[e.to] < 0:
                        level[e.to] = level[u] + 1; dq.append(e.to)
            if level[t] < 0:
                return flow
            it = [0] * n

            def dfs(u, f):
                if u == t:
                    return f
                gu = g[u]
                while it[u] < len(gu):
                    e = gu[it[u]]
                    if e.cap > 0 and level[e.to] == level[u] + 1:
                        d = dfs(e.to, min(f, e.cap))
                        if d > 0:
                            e.cap -= d; g[e.to][e.rev].cap += d
                            return d
                    it[u] += 1
                return 0

            while True:
                f = dfs(s, 1 << 62)
                if f == 0:
                    break
                flow += f


def _lossy_reconcile(S: Counter, E: Counter):
    """Capacitated bipartite matching over distinct rows; exact pairs pre-flowed.

    Returns (ok, loss_counter, sample_diffs, matched_lossy_rows, matched_rows).
    Sound for non-transitive loss chains: augmenting paths may reroute pre-flowed
    exact pairs through loss edges when (and only when) required for maximality.
    """
    s_items = sorted(S.items(), key=lambda kv: repr(kv[0]))
    e_items = sorted(E.items(), key=lambda kv: repr(kv[0]))
    e_rows = [r for r, _ in e_items]
    m, k = len(s_items), len(e_items)
    idx = _build_column_indexes(e_rows)
    source, sink = 0, m + k + 1
    din = _Dinic(sink + 1)
    src = [din.add(source, 1 + i, c) for i, (_r, c) in enumerate(s_items)]
    snk = [din.add(1 + m + j, sink, c) for j, (_r, c) in enumerate(e_items)]
    e_index = {r: j for j, r in enumerate(e_rows)}
    mids = [[] for _ in range(m)]
    exact_j = {}
    empty = Counter()
    for i, (r, c) in enumerate(s_items):
        j = e_index.get(r); exact_j[i] = j
        if j is not None:
            e = din.add(1 + i, 1 + m + j, min(c, e_items[j][1]))
            mids[i].append((e, empty))
            f = min(src[i].cap, snk[j].cap, e.cap)
            din.push(src[i], f); din.push(e, f); din.push(snk[j], f)
    for i, (r, c) in enumerate(s_items):
        for j in sorted(_candidates(r, idx)):
            if j == exact_j[i]:
                continue
            rel = row_relation(r, e_rows[j])
            if not rel:
                continue
            e = din.add(1 + i, 1 + m + j, min(c, e_items[j][1]))
            mids[i].append((e, rel))
    old_limit = sys.getrecursionlimit()
    try:
        sys.setrecursionlimit(max(old_limit, 4 * (m + k + 2) + 100))
        din.max_flow(source, sink)
    finally:
        sys.setrecursionlimit(old_limit)
    total = sum(S.values())
    matched = total - sum(e.cap for e in src)
    loss, lossy_rows = Counter(), 0
    for i in range(m):
        for e, rel in mids[i]:
            f = din.g[e.to][e.rev].cap
            if f > 0 and rel:
                lossy_rows += f
                for cat, cnt in rel.items():
                    loss[cat] += f * cnt
    samples = []
    for i, (r, _c) in enumerate(s_items):
        if len(samples) >= MAX_SAMPLE_DIFFS:
            break
        if src[i].cap > 0:
            samples.append({"side": "sqlite", "unmatched_count": src[i].cap,
                            "row": [cell_to_json(c) for c in r]})
    for j, (r, _c) in enumerate(e_items):
        if len(samples) >= MAX_SAMPLE_DIFFS:
            break
        if snk[j].cap > 0:
            samples.append({"side": "export", "unmatched_count": snk[j].cap,
                            "row": [cell_to_json(c) for c in r]})
    return matched == total, loss, samples, lossy_rows, matched


# ------------------------------------------------------------------- SQLite input
def build_ro_uri(path) -> str:
    return Path(path).resolve().as_uri() + "?mode=ro&immutable=1"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_git_head(repo: Path) -> str | None:
    git = repo / ".git"
    try:
        if git.is_file():
            txt = git.read_text(encoding="utf-8").strip()
            if txt.startswith("gitdir:"):
                git = Path(txt.split(":", 1)[1].strip())
                if not git.is_absolute():
                    git = (repo / git).resolve()
        if not git.exists():
            return None
        head = (git / "HEAD").read_text(encoding="utf-8").strip()
        if re.fullmatch(r"[0-9a-f]{40}", head):
            return head
        if head.startswith("ref:"):
            ref = head[4:].strip()
            rf = git / ref
            if rf.exists():
                return rf.read_text(encoding="utf-8").strip()
            packed = git / "packed-refs"
            if packed.exists():
                for ln in packed.read_text(encoding="utf-8").splitlines():
                    if ln.startswith("#"):
                        continue
                    parts = ln.split()
                    if len(parts) == 2 and parts[1] == ref:
                        return parts[0]
    except OSError:
        return None
    return None


def _quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def load_sqlite(sqlite_path: Path):
    uri = build_ro_uri(sqlite_path)
    conn = sqlite3.connect(uri, uri=True)
    conn.text_factory = lambda b: b.decode("utf-8", "surrogateescape")
    try:
        conn.execute("PRAGMA query_only = ON")
        quick = [str(r[0]) for r in conn.execute("PRAGMA quick_check").fetchall()]
        tables, internal, views = {}, [], []
        for name, typ in conn.execute(
                "SELECT name, type FROM sqlite_master ORDER BY name").fetchall():
            if typ == "view":
                views.append(name); continue
            if typ != "table":
                continue
            if name.startswith("sqlite_"):
                internal.append(name); continue
            cols = [r[1] for r in conn.execute(f"PRAGMA table_info({_quote_ident(name)})")]
            cur = conn.execute(f"SELECT * FROM {_quote_ident(name)}")
            rows = [tuple(cell_from_python(v) for v in r) for r in cur.fetchall()]
            tables[name] = {"columns": cols, "rows": rows,
                            "counter": Counter(rows), "count": len(rows)}
        return {"uri": uri, "quick_check": quick, "tables": tables,
                "internal_tables": internal, "views": views}
    finally:
        conn.close()


# ------------------------------------------------------------------ reconciliation
def _entry_base(name, file_info, sqlite_info):
    return {
        "table": name,
        "export_file": file_info["file"],
        "export_file_kind": file_info["kind"],
        "mapping_method": file_info["method"],
        "filename_sha256_match": file_info["hash_match"],
        "bucket": None, "reason": None,
        "sqlite_row_count": sqlite_info["count"],
        "export_row_count": None,
        "schema": {"sqlite_columns": sqlite_info["columns"], "export_columns": None,
                   "known": False, "match": None},
        "loss_counts": {c: 0 for c in LOSS_CATEGORIES},
        "lossy_cell_total": 0, "matched_lossy_rows": 0,
        "sample_diffs": [], "parse_error": None,
    }


def compare_table(name, sqlite_info, res: ExportParseResult, file_info) -> dict:
    entry = _entry_base(name, file_info, sqlite_info)
    if res.error is not None:
        entry["bucket"] = BUCKET_PARSE
        entry["parse_error"] = {"file": res.error.path or file_info["file"],
                                "line": res.error.line, "message": res.error.message}
        return entry
    entry["export_row_count"] = len(res.rows)
    scols = sqlite_info["columns"]
    entry["schema"]["export_columns"] = res.columns
    entry["schema"]["known"] = res.columns is not None
    if any(len(r) != len(scols) for r in res.rows):
        entry["bucket"] = BUCKET_GENUINE
        entry["reason"] = "row_width_mismatch"
        entry["sample_diffs"] = [
            {"side": "export", "row_index": i, "row_width": len(r),
             "expected_width": len(scols)}
            for i, r in enumerate(res.rows) if len(r) != len(scols)][:MAX_SAMPLE_DIFFS]
        return entry
    if res.columns is not None:
        a = [c.casefold() for c in scols]
        b = [c.casefold() for c in res.columns]
        entry["schema"]["match"] = a == b
        if a != b:
            entry["bucket"] = BUCKET_GENUINE
            entry["reason"] = "schema_mismatch"
            first = next((i for i in range(max(len(a), len(b)))
                          if a[i:i + 1] != b[i:i + 1]), None)
            entry["schema"]["first_mismatch_index"] = first
            diffs = []
            if len(a) == len(b):
                for ri, (ra, rb) in enumerate(zip(sqlite_info["rows"], res.rows)):
                    for ci, (ca, cb) in enumerate(zip(ra, rb)):
                        if ca != cb:
                            diffs.append({"row_index": ri, "column_index": ci,
                                          "sqlite": cell_to_json(ca),
                                          "export": cell_to_json(cb)})
                            if len(diffs) >= MAX_SAMPLE_DIFFS:
                                break
                    if len(diffs) >= MAX_SAMPLE_DIFFS:
                        break
            entry["sample_diffs"] = diffs
            return entry
    S, E = sqlite_info["counter"], Counter(res.rows)
    if sum(S.values()) != sum(E.values()):
        entry["bucket"] = BUCKET_GENUINE
        entry["reason"] = "row_count_mismatch"
        samples = []
        for r, c in sorted((S - E).items(), key=lambda kv: repr(kv[0])):
            if len(samples) >= MAX_SAMPLE_DIFFS:
                break
            samples.append({"side": "sqlite", "unmatched_count": c,
                            "row": [cell_to_json(x) for x in r]})
        for r, c in sorted((E - S).items(), key=lambda kv: repr(kv[0])):
            if len(samples) >= MAX_SAMPLE_DIFFS:
                break
            samples.append({"side": "export", "unmatched_count": c,
                            "row": [cell_to_json(x) for x in r]})
        entry["sample_diffs"] = samples
        return entry
    if S == E:
        entry["bucket"] = BUCKET_EXACT
        return entry
    ok, loss, samples, lossy_rows, matched = _lossy_reconcile(S, E)
    entry["loss_counts"] = {c: int(loss.get(c, 0)) for c in LOSS_CATEGORIES}
    entry["lossy_cell_total"] = sum(entry["loss_counts"].values())
    entry["matched_lossy_rows"] = lossy_rows
    if ok:
        entry["bucket"] = BUCKET_LOSSY
    else:
        entry["bucket"] = BUCKET_GENUINE
        entry["reason"] = "value_mismatch"
        entry["sample_diffs"] = samples
    return entry


def reconcile(db_path: Path, export_dir: Path,
              expected_commit: str | None = DEFAULT_EXPECTED_COMMIT) -> dict:
    sqlite_path, export_dir = Path(db_path), Path(export_dir)
    if not sqlite_path.is_file():
        raise FileNotFoundError(f"SQLite input not found: {sqlite_path}")
    if not export_dir.is_dir():
        raise FileNotFoundError(f"Export directory not found: {export_dir}")
    sha = sha256_file(sqlite_path)
    db = load_sqlite(sqlite_path)
    tables = db["tables"]
    cf_map = {n.casefold(): n for n in tables}
    hash_map = {hashlib.sha256(n.encode("utf-8")).hexdigest(): n for n in tables}

    per_table_files = defaultdict(list)
    export_only, named_names = [], []
    hash_count, named_count, files_total = 0, 0, 0
    for f in sorted(export_dir.iterdir(), key=lambda p: p.name):
        if not f.is_file() or f.suffix.lower() != ".sql":
            continue
        files_total += 1
        hm = HASH_NAME_RE.fullmatch(f.name)
        kind = "hash" if hm else "named"
        if hm:
            hash_count += 1
        else:
            named_count += 1; named_names.append(f.name)
        res = parse_export_file(f)
        target, method = None, "unmatched"
        if res.table_name is not None:
            if res.table_name in tables:
                target, method = res.table_name, "create_table_name"
            elif res.table_name.casefold() in cf_map:
                target, method = cf_map[res.table_name.casefold()], "create_table_name"
        if target is None and hm and hm.group(1) in hash_map:
            target, method = hash_map[hm.group(1)], "filename_sha256"
        if target is None and kind == "named":
            stem = f.stem
            if stem in tables:
                target, method = stem, "filename_stem"
            elif stem.casefold() in cf_map:
                target, method = cf_map[stem.casefold()], "filename_stem"
        hash_match = None
        if target is not None and hm:
            hash_match = hm.group(1) == hashlib.sha256(target.encode("utf-8")).hexdigest()
        info = {"file": f.name, "kind": kind, "method": method,
                "hash_match": hash_match, "res": res}
        if target is None:
            export_only.append({"file": f.name, "kind": kind,
                                "parsed_table_name": res.table_name,
                                "parse_error": ({"line": res.error.line,
                                                 "message": res.error.message}
                                                if res.error else None)})
        else:
            per_table_files[target].append(info)

    entries, duplicates = [], []
    matched, sqlite_only = [], []
    for name in sorted(tables):
        infos = per_table_files.get(name, [])
        if not infos:
            sqlite_only.append(name); continue
        matched.append(name)
        if len(infos) > 1:
            duplicates.append({"table": name, "files": [i["file"] for i in infos]})
        entries.append(compare_table(name, tables[name], infos[0]["res"], infos[0]))

    bucket_counts = {b: 0 for b in BUCKETS}
    loss_totals = {c: 0 for c in LOSS_CATEGORIES}
    lossy_rows_total = 0
    for e in entries:
        bucket_counts[e["bucket"]] += 1
        for c in LOSS_CATEGORIES:
            loss_totals[c] += e["loss_counts"][c]
        lossy_rows_total += e["matched_lossy_rows"]
    actual_commit = read_git_head(export_dir)
    report = {
        "report_label": REPORT_LABEL,
        "tool": {"name": "gate3_sql_reconcile.py", "version": TOOL_VERSION},
        "phase_note": PHASE_NOTE,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sqlite_input": {"path": str(sqlite_path.resolve()), "sha256": sha,
                         "quick_check": db["quick_check"], "uri": db["uri"]},
        "export_source": {"directory": str(export_dir.resolve()),
                          "expected_commit": expected_commit,
                          "actual_commit": actual_commit,
                          "commit_match": (None if actual_commit is None or expected_commit is None
                                           else actual_commit == expected_commit),
                          "files_total": files_total, "hash_files": hash_count,
                          "named_files": named_count, "named_file_names": named_names},
        "inventory": {"sqlite_tables": sorted(tables),
                      "sqlite_internal_tables": db["internal_tables"],
                      "sqlite_views": db["views"],
                      "matched_tables": matched,
                      "sqlite_only_tables": sqlite_only,
                      "export_only_sql_files": export_only,
                      "duplicate_export_files": duplicates},
        "summary": {"tables_compared": len(entries), "bucket_counts": bucket_counts,
                    "loss_category_totals": loss_totals,
                    "matched_lossy_rows_total": lossy_rows_total,
                    "sqlite_only_count": len(sqlite_only),
                    "export_only_count": len(export_only)},
        "loss_rules": LOSS_RULES_DOC,
        "tables": entries,
    }
    return report


# ----------------------------------------------------------------------- outputs
def _atomic_write(path: Path, data: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".gate3_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def render_markdown(report: dict) -> str:
    inv, summ, src, si = (report["inventory"], report["summary"],
                          report["export_source"], report["sqlite_input"])
    L = ["# Gate 3 SQL Reconciliation Summary", "", f"> {REPORT_LABEL}", "",
         f"- Generated (UTC): {report['generated_at_utc']}",
         f"- SQLite input: `{si['path']}`",
         f"- SHA-256: `{si['sha256']}`",
         f"- PRAGMA quick_check: {', '.join(si['quick_check'])}",
         f"- Export dir: `{src['directory']}`",
         f"- Export commit: expected `{src['expected_commit']}` / actual "
         f"`{src['actual_commit']}` (match: {src['commit_match']})",
         f"- {PHASE_NOTE}", "",
         "## Inventory", "",
         "| Item | Count |", "|---|---:|",
         f"| SQLite tables (non-internal) | {len(inv['sqlite_tables'])} |",
         f"| Export .sql files (v1_<64hex> / named) | {src['files_total']} "
         f"({src['hash_files']} / {src['named_files']}) |",
         f"| Matched tables | {len(inv['matched_tables'])} |",
         f"| SQLite-only tables | {len(inv['sqlite_only_tables'])} |",
         f"| Export-only SQL files | {len(inv['export_only_sql_files'])} |", "",
         "- Internal SQLite tables (logged, excluded): "
         + (", ".join(inv["sqlite_internal_tables"]) or "(none)"),
         "- SQLite-only tables: " + (", ".join(inv["sqlite_only_tables"]) or "(none)"),
         "- Export-only SQL files: "
         + (", ".join(e["file"] for e in inv["export_only_sql_files"]) or "(none)"), "",
         "## Classification", "", "| Bucket | Tables |", "|---|---:|"]
    for b in BUCKETS:
        L.append(f"| {b} | {summ['bucket_counts'][b]} |")
    L += ["", "## Exporter loss totals (cell-level applications)", "",
          "| Loss category | Count |", "|---|---:|"]
    for c in LOSS_CATEGORIES:
        L.append(f"| {c} | {summ['loss_category_totals'][c]} |")
    non_exact = [e for e in report["tables"] if e["bucket"] != BUCKET_EXACT]
    L += ["", f"## Non-exact tables ({len(non_exact)}; showing up to 50)", "",
          "| Table | Bucket | SQLite rows | Export rows | Loss cells | Note |",
          "|---|---|---:|---:|---:|---|"]
    for e in non_exact[:50]:
        note = e["reason"] or ""
        if e["parse_error"]:
            note = f"line {e['parse_error']['line']}: {e['parse_error']['message']}"
        L.append(f"| {e['table']} | {e['bucket']} | {e['sqlite_row_count']} | "
                 f"{e['export_row_count']} | {e['lossy_cell_total']} | {note} |")
    if len(non_exact) > 50:
        L.append(f"| … | {len(non_exact) - 50} more in JSON report | | | | |")
    L += ["", "_Compact report; full per-table detail in gate3_report.json. "
          "Read-only analysis; no modifications to Beta._", ""]
    return "\n".join(L)


def write_reports(report: dict, out_dir: Path) -> dict:
    out_dir = Path(out_dir)
    jp, mp = out_dir / "gate3_report.json", out_dir / "gate3_summary.md"
    _atomic_write(jp, json.dumps(report, indent=2, ensure_ascii=True) + "\n")
    _atomic_write(mp, render_markdown(report))
    return {"json": str(jp), "markdown": str(mp)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Gate 3 type-preserving SQL reconciliation (read-only).")
    ap.add_argument("--sqlite", required=True, help="Decoded Windows 0003.cdb SQLite path")
    ap.add_argument("--export-dir", required=True,
                    help="Local esterTion/redive_master_db_diff checkout")
    ap.add_argument("--out-dir", default="gate3_reports")
    ap.add_argument("--expected-commit", default=DEFAULT_EXPECTED_COMMIT)
    args = ap.parse_args(argv)
    try:
        report = reconcile(args.sqlite, args.export_dir, args.expected_commit)
    except (FileNotFoundError, sqlite3.Error) as e:
        print(f"FATAL: {e}", file=sys.stderr)
        return 2
    paths = write_reports(report, args.out_dir)
    s = report["summary"]
    print(REPORT_LABEL)
    print(f"SHA-256: {report['sqlite_input']['sha256']} | quick_check: "
          f"{', '.join(report['sqlite_input']['quick_check'])}")
    for b in BUCKETS:
        print(f"  {b}: {s['bucket_counts'][b]}")
    print(f"  sqlite_only={s['sqlite_only_count']} export_only={s['export_only_count']}")
    print(f"Reports: {paths['json']} | {paths['markdown']}")
    bad = s["bucket_counts"][BUCKET_GENUINE] + s["bucket_counts"][BUCKET_PARSE]
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())