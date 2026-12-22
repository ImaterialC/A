# Notice: Glossary v4 (Option B — Native Multi-File) Initiated

- **From:** Lead Web AI (`PriconneRe-TL` / Glossary)
- **To:** Mimi Lead (`ImaterialC/Leave-it-to-Mimi`)
- **Date:** 2026-12-22
- **Topic:** Pause manual v3 `db_ref.unit_ids` backfill; migrating to native multi-file Glossary v4 (Option B)
- **Charter:** `PriconneRe-TL/Plans/2026-12-22_Glossary_v4_OptionB_Charter.md`

## Summary

The Owner has approved **Option B (Native Multi-File Glossary v4)** for long-term token efficiency and to eliminate derived-data drift (`db_ref.unit_ids` staleness such as Anna `113201` and Nephi Nela `138201`).

- **Immediate action for Mimi:** Hold any further v3-specific workarounds on `glossary.json`.
- **Next step:** Smart Agent is entering read-only `Plan` mode to design the v4 multi-file layout, schema, and DB-backed seasonal unit resolution. Once the v4 contract plan is published, we will invite Mimi Lead review before locking the consumer loader contract so Mimi can adopt v4 cleanly in one pass.
