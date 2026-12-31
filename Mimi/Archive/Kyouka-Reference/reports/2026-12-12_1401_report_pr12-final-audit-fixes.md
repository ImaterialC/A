# PR #12 Final Audit Fixes

- Timestamp: 2026-12-12 14:01 Asia/Bangkok (2026-12-12 07:01 UTC)
- Agent/model: Codex / GPT-6
- Branch: `feat/stage4a-validator-batch-review`
- PR / Issue: #12 / #11 (PR draft and Issue open were not modified)
- Base SHA: `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- Exact head SHA: `8f33b54bb009c161b1c300d8421e89b1cf686815`
- CI run ID + status: Unavailable; GitHub CLI and connected check diagnostics had no authenticated account. Ubuntu and Windows jobs were not verified.
- Verification metrics: repository hygiene PASS; Ruff PASS; full pytest PASS (exit 0); targeted regressions PASS; `git diff --check` PASS.

## Changes

Closed the four reported P1 findings: unencodable batch keys now warn and skip; English digit ordinals retain their ordinal count; the seven Stage 4A write paths normalize SQLite lock contention to Exit 8; and global routing defaults no longer override table defaults.

Applied the requested P2 fixes for AI-only repair prompts, global/shared voice-card scoping, clipboard replacement failure handling, explicit `None` approval checks, symmetric count/multiplier comparison, placeholder-adjacent and percent numeric handling, ordinal mismatch composition, empty magnitude exclusions, Gate 7 target merging, quoted-slash Unity attributes, invalid indexed path rejection, and CLI contract code cleanup.

Added regressions for the reported batch, ordinal, routing, human repair, lock-envelope, counter, placeholder, percent, and Unity attribute cases. Increased the existing regex worker total deadline test from 1 to 5 seconds to allow Windows worker startup while preserving the active-rule timeout assertion.

## Remote follow-up

Commit `8f33b54` was pushed to the PR branch. PR body SHA refresh and exact dual-OS CI confirmation remain pending because no authenticated GitHub CLI or connected checks account was available. The PR was not marked ready and Issue #11 was not changed.
