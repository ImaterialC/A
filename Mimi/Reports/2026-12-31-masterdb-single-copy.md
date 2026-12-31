# Mimi MasterDB 10072000 startup handoff

[HANDOFF: READY FOR TESTING & CHORES]

- **Changes** — Local Mimi edit in `src/mimi/skill/provenance.py`, `validate_skill_derived_db`. [Kyouka PR 214](https://github.com/ImaterialC/Kyouka-Asset-Explorer/commit/631af5c2269dec92fbff1b1a183060722165c35e) signals a recognized inventory through an exact warning string. Mimi propagates it and requires one canonical copy per required skill table when present, exactly two copies otherwise. Local provenance shows 379 single-copy entries and matching canonical names for all three required skill tables.
- **Test Focus** — Run startup sync on 10072000 and a legacy twin DB. Reject unmarked singletons, mixed counts, missing copies, extra copies and mismatched single-copy names. Check optional RF remains unaffected.
- **Remaining Chores** — Python syntax passed. Startup, regression tests, lint and source docs remain unverified or pending. A change to Kyouka's warning text would require updating the marker.
