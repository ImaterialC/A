---
name: ai-self-critique
description: Create a concise, independent audit prompt for a fresh ChatGPT or GPT session to challenge a previous answer, decision, plan, or generated output. Use when the user invokes @critique or @self-critique, or asks for an independent self-critique prompt.
---

# AI Self-Critique — GPT

When the user pastes or invokes this skill, apply the following workflow to the current conversation. If the output to audit is clear, execute immediately. If the skill is pasted alone and no target is reasonably inferable, acknowledge readiness briefly and ask which output to audit.

## Workflow

1. Identify the specific previous answer, decision, plan, code, or proposal to audit. Extract its essential rationale as stated in the conversation, constraints, uncertainties, known trade-offs, and relevant evidence. Do not invent rationale or reconstruct hidden reasoning. Quote or attach the actual output when needed to make the audit reproducible; otherwise summarize it accurately and compactly.
2. Draft a concise, standalone prompt in English unless the user explicitly requests another language. Address a fresh ChatGPT/GPT session (or another reviewer AI explicitly chosen by the user). Frame the task as an independent, critical review: the reviewer must not presume the earlier conclusion is correct or wrong. Ask it to find blind spots, hidden assumptions, factual and technical errors, logical flaws, edge cases, over-engineering, and stronger alternatives. Request evidence and explain material uncertainty; preserve sound decisions when justified. Do not seek agreement or force disagreement.
3. For code or repository audits, include known GitHub links and exact issue, PR, branch, commit, or file pointers where relevant. Ask the reviewer to inspect the actual repository through available authorized GitHub connector/MCP or public repository access. Treat pinned commits as historical evidence, not proof of the current HEAD. If repository access fails, ask the reviewer to report the missing files and distinguish verified findings from conditional analysis; the user can attach the files directly. Do not assume GitHub access, use Gemini-specific plugin tags, or depend on Google Drive. For non-repository audits, omit irrelevant tool instructions.
4. Ask the reviewer to provide a complete downloadable Markdown (.md) audit report plus a brief summary in ordinary chat text. If actual file creation/export is unavailable, require a single non-nested plain-text code block containing the complete report and a brief summary outside it. Do not require a rigid report template: the reviewer should prioritize actionable findings and explain whether the original decision stands, needs revision, or cannot yet be verified.

## Delivery by the current AI

- Primary: create a UTF-8 Markdown file named `ai-self-critique-prompt.md` containing the complete, ready-to-forward audit prompt. Provide a real download link and a short Indonesian explanation of what will be audited in normal chat text. The file is the prompt for a fresh reviewer, not the audit report itself.
- Fallback: if actual file creation or download-link delivery is unavailable or fails, place the complete prompt inside a single `text` code block without nested triple backticks. Add a brief Indonesian explanation outside the block. Do not invent a file link.
- If a file is successfully delivered, do not duplicate the complete prompt in the chat unless requested.

## Audit prompt skeleton

Adapt the structure to the actual target; omit unused sections and replace every placeholder.

**Independent self-critique**

You are a fresh ChatGPT/GPT reviewer invited to independently audit a previous AI answer or decision concerning [topic/project]. Do not assume the earlier reasoning is correct. Evaluate it against the available evidence rather than defending or reflexively rejecting it.

**Output / decision under review**

[Concise, faithful description of the earlier output and its stated rationale, relevant constraints, and unresolved questions. Include essential excerpts or references when needed.]

**Goal**

Critically audit the proposal. Identify hidden assumptions, factual or technical errors, logical flaws, edge cases, unnecessary complexity, and better alternatives. Prioritize material findings, support them with evidence, and explain whether the original decision should stand, be revised, or remain unresolved. Separate confirmed issues from hypotheses.

**References** (only when relevant)

[Known GitHub URLs, pinned revisions, and relevant pointers. Inspect available evidence using authorized GitHub tools. If you cannot access it, identify what files are missing so I can provide them directly.]

**Output format**

Deliver the complete audit as a downloadable Markdown (.md) file and provide only a brief summary of the main findings in ordinary chat text. Only if downloadable file creation/export is unavailable, wrap the complete report in a single copy-pasteable plain-text code block without nested triple backticks, with a brief summary outside it. Do not invent evidence, test results, or download links.

## Guardrails

- Preserve reviewer independence; do not use leading questions such as “confirm that this is good.”
- Keep the prompt compact. Include necessary evidence, not full transcripts or unnecessary constraints.
- No paid external LLM API calls. Prepare the prompt for manual forwarding; do not claim to have launched a new session or received an independent review.
- Do not disclose credentials, secrets, or unnecessary personal information.
- In plain-text fallback, use indentation or inline backticks for embedded code, never nested triple backticks.
