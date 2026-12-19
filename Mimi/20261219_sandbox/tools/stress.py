"""Run after v3 extract in a disposable workspace. Emit aggregate evidence only."""

import json
import resource
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from time import perf_counter

from mimi.config import SplitConfig, load_config
from mimi.extract.glossary_v3 import load_glossary_v3
from mimi.extract.readonly import detect_sidecars, open_readonly_sqlite
from mimi.workpack.splitter import _group_sort_key
from mimi.workpack.v3_batching import (
    is_entry_reserved_from_v3_llm,
    plan_v3_workpack_batches,
    prepare_v3_workpack_items,
    render_v3_glossary_prompt_block,
)

cfg = load_config()
assert cfg.glossary_profile == "v3-safe-external-1"
out = {"python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version}
with open_readonly_sqlite(cfg.derived_db_path) as src:
    out["source_quick_check"] = src.execute("PRAGMA quick_check").fetchone()[0]
    out["source_query_only"] = src.execute("PRAGMA query_only").fetchone()[0]
    out["source_sidecars"] = len(detect_sidecars(cfg.derived_db_path))
commands = (
    "index-tl sync-edits seed split env-init import validate approve export effective-map audit run finish"
)
out["held"] = {}
for command in commands.split():
    p = subprocess.run([sys.executable, "-m", "mimi", "--json", command], capture_output=True, text=True)
    out["held"][command] = p.returncode
    assert p.returncode == 4 and "GLOSSARY_PROFILE_ERROR" in p.stdout
snapshot = load_glossary_v3(cfg.resolved_glossary_path)
con = sqlite3.connect(cfg.workspace_db_path.as_uri() + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
sid, prov = con.execute(
    "SELECT snapshot_id,provenance_json FROM snapshots ORDER BY snapshot_id DESC LIMIT 1"
).fetchone()
assert json.loads(prov)["glossary"]["sha256"] == snapshot.sha256
rows = [
    dict(row)
    for row in con.execute("""
SELECT entry_id,source_table,field_path,category,primary_unit_id,export_mode,decoded_jp,
       source_sha256,key_collapsed_sha,record_group_key,field_order,context_json,last_snapshot_id
FROM entries WHERE presence_status='ACTIVE'
ORDER BY category,primary_unit_id,record_group_key,field_order,entry_id""")
]
con.close()
report = json.loads((cfg.reports_dir / "v3_naming_candidates.json").read_text("utf-8"))["payload"]
reserved = {r["workspace_entry_id"] for r in report["candidates"] if r["reserved_from_llm_workpack"]}
reserved_rows = [r for r in rows if r["entry_id"] in reserved]
assert all(r["last_snapshot_id"] == sid for r in rows)
out["reserved_without_snapshot"] = sum(
    is_entry_reserved_from_v3_llm(r, active_snapshot_id=None) for r in reserved_rows
)
out["reserved_without_last_id"] = sum(
    is_entry_reserved_from_v3_llm({**r, "last_snapshot_id": None}, active_snapshot_id=sid)
    for r in reserved_rows
)
out["active"] = len(rows)
start = perf_counter()
prepared = prepare_v3_workpack_items(rows, snapshot=snapshot, active_snapshot_id=sid)
out["prepare_s"] = round(perf_counter() - start, 3)
assert set(prepared.reserved_entry_ids) == reserved
linked = [occ.entry_id for item in prepared.items for occ in item.linked_occurrences]
expected = {
    r["entry_id"] for r in rows if r["entry_id"] not in reserved and r["export_mode"] != "skill_action_regex"
}
assert len(linked) == len(set(linked)) and set(linked) == expected
reserved_keys = {r["key_collapsed_sha"] for r in reserved_rows}
exposed = [i for i in prepared.items if i.canonical_key[1] in reserved_keys]
out.update(
    reserved=len(reserved),
    skipped_regex=prepared.skipped_skill_action_regex,
    eligible=len(linked),
    representatives=len(prepared.items),
    reserved_id_leaks=len(reserved.intersection(linked)),
    reserved_keys=len(reserved_keys),
    overlapping_keys=len(exposed),
    overlapping_occurrences=sum(len(i.linked_occurrences) for i in exposed),
    abstentions=sum(len(i.abstentions) for i in prepared.items),
    conflicts=sum(len(i.conflicts) for i in prepared.items),
    multiple_contexts=sum(
        len({o.glossary_context for o in i.linked_occurrences}) > 1 for i in prepared.items
    ),
    different_term_sets=sum(
        len({o.match_result.term_ids for o in i.linked_occurrences}) > 1 for i in prepared.items
    ),
)
groups = defaultdict(lambda: defaultdict(list))
for item in prepared.items:
    r = item.representative_row
    groups[(r["category"], r["primary_unit_id"])][r["record_group_key"]].append(item)
for cap in (60, 15):
    start = perf_counter()
    seen = []
    counts = Counter()
    peaks = Counter()
    for group in groups.values():
        bundles = [
            sorted(group[k], key=lambda i: (i.representative_row["field_order"], i.entry_id))
            for k in sorted(group, key=_group_sort_key)
        ]
        plan = plan_v3_workpack_batches(bundles, split_config=SplitConfig(max_terms_per_batch=cap))
        counts["warnings"] += len(plan.warnings)
        for idx, batch in enumerate(plan.batches, 1):
            assert idx == batch.batch_index
            terms = batch.relevant_glossary
            assert {t.term_id for t in terms} == set().union(*(i.term_ids for i in batch.items))
            assert len(terms) <= cap or len(batch.items) == 1
            block = render_v3_glossary_prompt_block(terms)
            if terms:
                assert "`" not in block[2] and len(json.loads(block[2])) == len(terms)
            seen.extend(i.entry_id for i in batch.items)
            counts["batches"] += 1
            for k, v in dict(
                terms=len(terms),
                items=len(batch.items),
                chars=batch.total_jp_chars,
                glossary_bytes=len("\n".join(block).encode()),
            ).items():
                peaks[k] = max(peaks[k], v)
    assert Counter(seen) == Counter(i.entry_id for i in prepared.items)
    out[str(cap)] = dict(counts, maxima=peaks, plan_and_render_s=round(perf_counter() - start, 3))
bundle = next(b for group in groups.values() for b in group.values() if len(b) > 1)
plan = plan_v3_workpack_batches(
    [bundle], split_config=SplitConfig(max_entries_per_batch=1, max_jp_chars_per_batch=1)
)
out["one_item_one_char_limit"] = dict(
    first_batch_items=len(plan.batches[0].items),
    chars=plan.batches[0].total_jp_chars,
    warnings=len(plan.warnings),
)
out["linux_peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps(out, indent=2))
