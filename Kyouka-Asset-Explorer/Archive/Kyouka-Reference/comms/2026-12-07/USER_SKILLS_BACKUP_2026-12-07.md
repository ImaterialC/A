# Owner Custom Gemini Skills Backup (2026-12-07)

These three custom workflow skills were used throughout the Kyouka / Misora multi-AI orchestration workflow and can be recreated directly in the new Gemini account.

---

## 1. `ai-meeting-invite`
- **Description:** Generate a concise, copy-pasteable prompt to invite another AI into a meeting for critiques, second opinions, or brainstorming on current answers, context, or projects. Trigger when the user writes `@invite` or asks to invite another AI to a meeting, review, or discussion.
- **Instructions:**
  1. Identify active context: topic/project, specific answer or problem under review, needed input (critique, ideas, trade-offs), and GitHub links.
  2. Draft a concise invitation prompt inside a single non-nested `text` code block (never nest triple backticks).
  3. Keep the prompt brief and open-ended (2-4 sentences of context + clear goal) so the invited AI preserves token budget.
  4. Ask the invited AI to wrap its entire response inside a single copy-pasteable code block without nested triple backticks.
  5. When discussing a project/codebase, include the GitHub link and Google Drive backup path `My Drive > GitHub-Backup`. When discussing Misora (`misora.py`), also point to the AI-split index inside `ImaterialC/Misora-Reference` (`misora_parts/00_INDEX_misora.md`). Ask the invited AI to report immediately if it cannot access GitHub.
  6. Output the copy-pasteable block directly without extra preamble.

---

## 2. `ai-self-critique`
- **Description:** Generate a concise, copy-pasteable prompt block to invite a fresh Gemini instance to critically audit Gemini's own previous output, decision, or plan, with `@GitHub MCP Server` tagged when repository access is needed. Trigger when the user writes `@critique`, `@self-critique`, or asks to create a self-critique prompt to review Gemini's own answer or decision in a new chat.
- **Instructions:**
  1. Identify the target output, decision, or proposal from Gemini, core reasoning, uncertainties/trade-offs, and relevant GitHub repos.
  2. Draft a concise self-critique prompt inside a single non-nested `text` code block.
  3. Frame neutrally and adversarially: instruct the fresh Gemini instance NOT to assume prior reasoning is correct, and to hunt for blind spots, hidden assumptions, technical/factual errors, over-engineering, and stronger alternatives.
  4. When a GitHub repository is involved, place `@GitHub MCP Server @Google Drive` at the very top of the block, include the repo link and `My Drive > GitHub-Backup`, and ask it to report immediately if access fails.
  5. Ask it to wrap its entire response in a single code block without nested triple backticks, and output directly without extra preamble.

---

## 3. `context-handover`
- **Description:** Generate a self-contained, copy-pasteable handover block to transfer conversation context, decisions, and relevant memories to a new chat or another AI instance. Use when the user says "handover", asks to transfer context to another AI, or wants to continue the current session in a new chat.
- **Instructions:**
  1. Gather overall goal, active projects, key decisions/constraints/conventions, completed work with verified specifics (paths, versions, commits, tools), unresolved issues, and immediate next steps.
  2. Write as a self-contained prompt addressed to the receiving AI using plain `## Section` headers and concise bullets.
  3. Wrap the entire handover inside a single top-level `text` fenced code block without nested triple backticks.
  4. Omit filler and sensitive personal data unless strictly relevant or requested.
