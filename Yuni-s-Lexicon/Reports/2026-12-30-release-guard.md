# Lexicon release guard

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: [cd9d057](https://github.com/ImaterialC/Yuni-s-Lexicon/commit/cd9d05766bbac0b9b97ac8f607ed4ebb0a376404) adds mandatory parity instructions to AGENTS.md and invokes tools/release_guard.py before Pages upload. The guard compares staged HTML with the shared renderer using the tracked export, checks image bytes and reader markers, and compares coverage with the digest-verified live edition. [Actions](https://github.com/ImaterialC/Yuni-s-Lexicon/actions/runs/52733155671) passed the guard and skipped unchanged publication and Discord.
- Test Focus: Missing skill stages, effects, fields, icons, altered templates and unavailable prior edition. Intentional reductions require owner approval.
- Remaining Chores: Negative cases, browser behavior, lint and source documentation remain unverified. CI cannot see unexported local changes or enforce ownership against workflow edits. Static markers cannot guarantee working controls.
