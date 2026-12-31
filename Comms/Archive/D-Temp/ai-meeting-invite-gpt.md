---
name: ai-meeting-invite
description: Create a concise, portable invitation prompt for another AI to critique, review, brainstorm, or provide a second opinion on the current discussion. Use when the user invokes @invite or asks to invite another AI to a meeting or discussion.
---

# AI Meeting Invite — GPT

When the user pastes or invokes this skill, apply the following workflow to the current conversation. If a target or task is already clear, execute immediately. If the skill is pasted alone and no target is reasonably inferable, acknowledge readiness briefly and ask what to discuss.

## Workflow

1. Identify the active project or topic, the specific proposal or problem, the current state, the requested contribution (critique, second opinion, brainstorming, or trade-offs), and relevant references already available. Use the latest confirmed context; distinguish facts from proposals or unverified claims.
2. Compose a concise, standalone invitation in English unless the user explicitly requests another language. Address the invited AI directly. Summarize only the essential context and goal; leave room for independent analysis. Do not dump transcripts, add unnecessary rules, or silently invent missing details.
3. For repository-related discussions, include the known GitHub repository URL and relevant issue, PR, branch, commit, or file pointers where useful. Ask the invited AI to inspect the evidence through its available GitHub connector/MCP or public repository access. Do not assume that a connector exists, is authorized, or can access a private repository. If access fails, ask it to identify the missing files and report which claims remain unverified; the user can attach files directly. Never require Google Drive, Google Drive backups, or Gemini-specific tags. For Misora discussions involving `misora.py`, include the source skill's split-file reference when useful: https://github.com/ImaterialC/Misora-Reference/blob/main/misora_parts/00_INDEX_misora.md (a supplied pointer, not a guarantee of availability). Omit irrelevant references for non-project discussions.
4. Ask the invited AI to return its complete report as a downloadable Markdown (.md) file, with a brief summary in ordinary chat text. If it cannot genuinely create and export the file, it must instead put the complete report in one non-nested plain-text code block, with a brief summary outside it. No duplicate full report in chat when file export succeeds. Never claim an invitation was sent or another AI was contacted; the user forwards the prompt manually unless a real authorized action is explicitly requested and available.

## Delivery by the current AI

- Primary: create a UTF-8 Markdown file named `ai-meeting-invite-prompt.md` containing the complete, ready-to-forward invitation. Provide a real download link and a short Indonesian explanation of the topic and requested contribution in normal chat text. The Markdown file is the invitation itself, not a copy of this skill or a simulated report.
- Fallback: if actual file creation or download-link delivery is unavailable or fails, provide the full invitation in a single `text` code block, without nested triple backticks. Add a brief Indonesian explanation outside the block. Do not invent a file link.
- If a file is successfully delivered, do not duplicate the complete invitation in the chat unless requested.

## Invitation skeleton

Adapt this lightweight structure; omit unused sections and replace every placeholder with actual context.

**Invitation**

You are invited to join a discussion on [topic/project].

**Context**

[2–4 concise sentences describing the situation, proposal, and relevant decisions.]

**Goal**

[Specific contribution requested: critique, alternatives, brainstorming, trade-offs, or second opinion. Think independently and distinguish evidence from assumptions.]

**References** (only when relevant)

[Known GitHub links and precise pointers. Inspect the repository through available authorized tools. If you cannot access the relevant evidence, tell me which files you need so I can provide them directly.]

**Output format**

Deliver your complete report as a downloadable Markdown (.md) file and provide only a brief summary of the main findings in ordinary chat text. Only if you cannot create and export a downloadable file, place the complete report inside one copy-pasteable plain-text code block without nested triple backticks, with a brief summary outside it. Do not fabricate evidence or a download link.

## Guardrails

- Keep the invitation lightweight, open-ended, neutral, and self-contained.
- No paid external LLM API calls; prepare a prompt for manual forwarding instead.
- Do not disclose credentials, secrets, or unnecessary personal information in the invitation.
- When using the plain-text fallback, represent embedded code using indentation or inline backticks so the outer fence remains intact.
