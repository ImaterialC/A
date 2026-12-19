"""Read a vector set. Compare unmasked matcher fields only for reference substitutions."""

import copy
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

from mimi.extract.glossary_v3 import GlossaryV3Error, load_glossary_v3
from mimi.extract.glossary_v3_display import resolve_unit_display
from mimi.extract.glossary_v3_matcher import GlossaryV3Matcher

data = json.loads(Path(sys.argv[1]).read_text("utf-8-sig"))
passed = {}
unverified = []
failed = {}
fields = ("entity_id", "source_entry_id", "en", "slot", "slot_en", "matched_jp")
with tempfile.TemporaryDirectory() as root:
    f = Path(root) / "fixture.json"
    for case in data["cases"] + data["policy_cases"]:
        name, inp, exp = case["id"], case["input"], case["expected"]
        kind = case.get("op", "policy")
        obj = copy.deepcopy(data["fixtures"]["base"])
        reject = exp.get("load_reject") or exp.get("validation_reject")
        if case.get("fixture") == "gated_conflict":
            obj["entries"].extend(data["fixtures"]["gated_conflict"]["append_entries"])
            reject = exp["v3-safe-external-1"]["load_reject"]
        if inp.get("reverse_entries"):
            obj["entries"].reverse()
        if "replace_rules" in inp:
            obj["guardrails"]["forbidden_rhs_patterns"] = inp["replace_rules"]
        if "duplicate_rule" in inp:
            rules = obj["guardrails"]["forbidden_rhs_patterns"]
            rules.append(next(r for r in rules if r["id"] == inp["duplicate_rule"]))
        if "replace_meta_leak_regex" in inp:
            obj["meta"]["placeholder"]["leak_regex"] = inp["replace_meta_leak_regex"]
        obj["entries"].extend(inp.get("append_entries", []))
        if not reject and kind not in ("compose", "substitute") and name != "occurrence-abstain":
            unverified.append(name)
            continue
        f.write_text(inp.get("raw_json", json.dumps(obj, ensure_ascii=False)), encoding="utf-8")
        try:
            snap = load_glossary_v3(f)
        except GlossaryV3Error as exc:
            if reject:
                passed[name] = "reject/" + exc.code
            else:
                failed[name] = str(exc)
            continue
        if reject:
            failed[name] = "unexpected load"
            continue
        ref = exp.get("v3-reference-1", exp)
        if kind == "compose":
            ok = (
                resolve_unit_display(snap, inp["jp"], unit_id=inp.get("unit_id")).display_en
                == ref["display_en"]
            )
        else:
            try:
                m = GlossaryV3Matcher(snap).match_occurrence(
                    inp["source"],
                    context=inp.get("context", "dialogue"),
                    authorized_entity_ids=inp.get("active_entity_ids"),
                    is_regex_line=inp.get("is_regex_line", False),
                )
            except GlossaryV3Error as exc:
                if name == "sentinel" and exc.code == "placeholder_sentinel":
                    passed[name] = "substitute"
                else:
                    failed[name] = str(exc)
                continue
            if name == "occurrence-abstain":
                ok = m.term_ids == {1902} and {a.entity_id for a in m.abstentions} == {
                    exp["no_identity_hint_for"]
                }
            else:
                actual = [(s.resolved_term_id, *(getattr(s, k) for k in fields)) for s in m.span_matches]
                expected = [(s["token_id"], *(s[k] for k in fields)) for s in ref["ledger"]]
                ok = actual == expected and [[s.snippet, s.surface_jp] for s in m.stutter_skips] == ref.get(
                    "stutter_skips", []
                )
                if "active_unmasked_ids" in ref:
                    ok = ok and set(map(str, m.term_ids)) == set(ref["active_unmasked_ids"])
        if ok:
            passed[name] = kind
        else:
            failed[name] = "projection mismatch"
print(
    json.dumps(
        {"counts": Counter(passed.values()), "passed": passed, "failed": failed, "UNVERIFIED": unverified},
        indent=2,
    )
)
sys.exit(bool(failed))
