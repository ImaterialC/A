# Eris PR #37 — Transition path fallback

[HANDOFF: READY FOR TESTING & CHORES]

- Changes — [04331db](https://github.com/ImaterialC/Eris/commit/04331dbe41bcb342e04b3b07b56c76328fdb4442) updates TextSettings::GetSetting in runtime/src/data/text_settings.cpp. When transition variants collapse to one exact path, the first rule supplies the fallback. Raw exact overrides and wildcard composition remain intact. The existing docs/README.md edit was excluded.
- Test Focus — [Host Core](https://github.com/ImaterialC/Eris/actions/runs/53173702862/job/164661360186) and [Compiler parity](https://github.com/ImaterialC/Eris/actions/runs/53173702869/job/164661360789) both failed at test_translation_store.cpp:190 on 41d7579. Check lines 185–193 for size 10 on plain, left slide and fade paths and 12 on the exact right slide. Check matchedKey and wildcard inheritance.
- Remaining Chores — No local tests, lint or documentation pass. Verify both CI jobs and Android builds on 04331db. Live Android layout remains unverified.
