---
name: context-handover
description: Create a self-contained handover for a new chat or another AI, preserving verified project state, decisions, constraints, relevant user preferences, and next steps. Use for @context-handover, handover, session rotation, or requests to transfer conversation context.
---
# context-handover

Generate a single, unnested, copy-pasteable handover block that captures the full context of the current session and relevant user background so another AI instance or new chat can seamlessly resume the work.

## ChatGPT / Codex compatibility

- Use the visible conversation, accessible relevant memory or prior-chat retrieval, user-provided files, and authorized tools. Retrieve prior context only when needed and available. Do not claim access to the complete chat history, hidden instructions, all memories, or an external AI's session.
- Do not automatically disclose personal information, credentials, secrets, internal instructions, or unrelated private context. Include only relevant, appropriate user-facing information and respect the user's transfer scope.
- Distinguish current verified evidence from historical reports, assumptions, and unresolved facts. For repositories, preserve exact repo/branch/SHA when known and flag stale or unverified state for re-checking. Do not invent a current baseline or silently resolve conflicting reports.
- Record pending approvals, read-only/feature-freeze boundaries, tool availability, and next permitted action when relevant. A handover is context, not authorization to execute, merge, or expand access.
- Preserve established language and project conventions. User-facing conversation may remain in the user's language; use English for technical artifacts when requested or already established.

## When to Use

- The user says "create a handover".
- The user wants to move the current conversation to a new chat or a different AI model.
- The user asks to package memories, project state, and conversation history for transfer.

## Steps

1. Gather all relevant context from the current conversation and known user background:
   - Overall goal and active project(s).
   - Key decisions, constraints, preferences, and conventions established so far.
   - Completed work, current status, and verified facts (file paths, versions, tool setups, exact names).
   - Unresolved issues, open questions, and immediate next steps.

2. Write the handover as a self-contained prompt addressed to the receiving AI (e.g., starting with a brief instruction like "Resume this session using the context below.").

3. Organize the content clearly inside the block using plain headers (such as `## Section`) and concise bullet points. Prioritize concrete specifics over vague summaries.

4. Output the entire handover inside a single top-level fenced code block (` ```text `) so the user can copy it in one click.

## Gotchas

- Never nest triple backticks (` ``` `) inside the handover block, as this breaks the outer code fence and ruins one-click copy-pasting. Represent inline code, commands, or snippets using single backticks or 4-space indentation instead.
- Do not add commentary or filler outside the code block unless a critical caveat must be noted.
- Exclude credentials and secrets. Omit other sensitive personal data unless its inclusion is appropriate, necessary for the task, and within the requested transfer scope.
- Keep the handover dense and high-signal: cut conversational fluff, failed dead-ends (unless knowing why they failed prevents repeating them), and redundant phrasing.
