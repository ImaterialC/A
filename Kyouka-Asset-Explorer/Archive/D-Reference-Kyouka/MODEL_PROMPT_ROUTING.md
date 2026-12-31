# AI Prompt Routing

## Rule

The only per-model prompt difference is Phase 0, because file access, GitHub browsing, archive extraction, file upload, and context limitations differ by product surface and account. **All active AIs receive the identical shared Phase 1, Phase 2, Phase 2.5, Phase 3, and Phase 4 prompt.** Do not customize the later prompts to persuade an AI toward a preferred conclusion.

## Phase 0 prompt map

| AI | Per-model prompt |
|---|---|
| ChatGPT | `prompts/phase0/CHATGPT.md` |
| Gemini | `prompts/phase0/GEMINI.md` |
| Claude | `prompts/phase0/CLAUDE.md` |
| Qwen | `prompts/phase0/QWEN.md` |
| DeepSeek | `prompts/phase0/DEEPSEEK.md` |
| Kimi | `prompts/phase0/KIMI.md` |
| Grok | `prompts/phase0/GROK.md` |
| Meta AI | `prompts/phase0/META_AI.md` |

The prompts tell each model to test the tools it actually has. They do not assert that a particular account can read GitHub, unpack RAR, accept ZIP, open images, or create downloadable files.

## Shared prompts

Every active AI uses these exact files:

1. `prompts/shared/PHASE1_INDEPENDENT_RESEARCH.md`
2. `prompts/shared/PHASE2_CROSS_REVIEW.md`
3. `prompts/shared/PHASE2_5_EXHAUSTIVE_RECONCILIATION.md`
4. `prompts/shared/PHASE3_IMPLEMENTATION_PLAN.md`
5. `prompts/shared/PHASE4_ANTIGRAVITY_FEEDBACK.md`

For fairness, do not silently edit the shared prompt after some reviewers have started. If a prompt correction is essential, issue a new version to all active reviewers and record the version ID.

## Active roster

The owner selects the active roster per session. Availability and reliability can vary. Do not include a model just because it appears in an old roster. Record exact product surface, displayed model label, account tier if known, and date in its Phase 0 report.
