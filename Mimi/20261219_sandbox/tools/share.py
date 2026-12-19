"""Count the intersection of actionable literal keys and reserved display keys."""

import json
import sqlite3
from collections import Counter

from mimi.config import load_config

cfg = load_config()
conn = sqlite3.connect(cfg.workspace_db_path.as_uri() + "?mode=ro", uri=True)
rows = [
    (key, json.loads(ctx).get("glossary_v3_name"))
    for key, ctx in conn.execute(
        "SELECT key_collapsed_sha,context_json FROM entries WHERE presence_status='ACTIVE' AND export_mode!='skill_action_regex'"
    )
]
conn.close()
reserved = {key for key, meta in rows if meta and meta["reserved_from_llm_workpack"]}
print(
    json.dumps(
        Counter(
            ("shared" if key in reserved else "other")
            + "_"
            + (
                "non_name"
                if not meta
                else "reserved"
                if meta["reserved_from_llm_workpack"]
                else "manual_review"
            )
            for key, meta in rows
        ),
        indent=2,
    )
)
