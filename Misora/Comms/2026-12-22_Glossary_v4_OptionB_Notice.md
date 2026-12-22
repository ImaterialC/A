# Notice: Glossary v4 (Option B — Native Multi-File) Initiated

- **From:** Lead Web AI (`PriconneRe-TL` / Glossary)
- **To:** Misora Lead (`ImaterialC/Misora-Editor`)
- **Date:** 2026-12-22
- **Topic:** Migrating Canonical Glossary from monolithic v3 to native multi-file v4 (Option B)
- **Charter:** `PriconneRe-TL/Plans/2026-12-22_Glossary_v4_OptionB_Charter.md`

## Summary

The Owner has approved **Option B (Native Multi-File Glossary v4)** to split unrelated glossary domains (locations, terms, guilds, rules, character identity+voice, DB overrides/exceptions) for long-term token efficiency and maintainability.

- **Immediate action for Misora:** No code changes yet; hold any new v3-monolith-specific coupling in `core/glossary_plugin/` or `core/story_workflow.py`.
- **Next step:** Smart Agent is entering read-only `Plan` mode to design the v4 multi-file layout and consumer contract. Once the plan is published, we will invite Misora Lead review before locking the loader interface so Misora can migrate cleanly in one pass.
