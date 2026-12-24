# Leave-it-to-Mimi — PR 6 Draft Plan (Minimal-Rule Translator Protocol, Script Normalization, Block Wire Format & Anti-Compaction Session Design)

**Date:** 2026-12-25  
**Status:** Draft v1 (Lead AI — ready for external AI algorithmic critique and/or Smart Agent refinement before coding)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `main` @ `d3a794a39eac8b9bcbab96083187353d83dd0845`  
*(Includes PR 0.5–PR 5B: 345/380 tables, PR #28 worker cleanup, PR 5A BossDesc formatter, PR 5B deterministic literal materializer, 175 pytest passed)*  
**Evidence Analyzed:**
- Full live Codex execution log (`20261223T231309Z_8b94fd30e16b`, 15,134 saved / 17,541 remaining, 18+ automatic compactions)
- Operator global Codex `AGENTS.md`
- Current worker engine: `src/mimi/ops/protocol.py`, `src/mimi/ops/agent_job.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/skill/state.py`

---

## 1. Core Design Shift (Owner Principle)

> *"Too many rules confuse the translator. Leave simple lexical/formatting rules free for the translator and enforce/normalize them deterministically by script — as long as it does not touch character voice or language style."*

Live execution evidence proves that stuffing ~12–15 micro-rules into `PROMPT.txt`, `BATCH_RULE`, and `SKILL_BATCH_RULE` degrades translation quality and wastes quota:
1. **Rule bloat vs. style drift:** Over an 18-compaction session, the LLM repeatedly mixed up `skill_data.description` vs. `skill_effects` stat abbreviations (`P.DMG`/`M.DEF` vs. `Physical Damage`/`Magic Defense`), wrote `18 seconds` instead of `18s`, emitted `self's`, dropped line-1 `► ` bullets, and drifted into `herself` — all purely mechanical rules that Python can normalize deterministically with **0% risk to character voice**.
2. **JSON escaping tax (~15+ wasted retry turns + quote corruption):** Requiring raw JSON (`_out.json`) while simultaneously instructing `Use ASCII double quotes (")` caused repeated PowerShell/JSON parse failures (`Expecting ',' delimiter`, unescaped `"..."`, literal newlines), training the LLM to dodge errors by corrupting quotes into single quotes (`'...'`) or deleting quotation marks altogether.
3. **Silent `÷10` duration hallucination (`1.8s` instead of `18s`):** In the first 10 `skill_effects` batches before compaction #1, the LLM emitted `1.8s`/`1.2s`/`0.8s`/`0.4s`/`0.2s`/`9.9s` instead of `18s`/`12s`/`8s`/`4s`/`2s`/`99s`. `check_skill_answer()` currently validates `{1}` placeholders and `.NET` regex syntax, but **never checks emitted durations against MasterDB `act[].duration`**.
4. **Preventable `hold`s from generic token errors:** Generic token-mismatch messages led to unnecessary holds (e.g. Shinobu Skull Father slots #56/#58 where the legend listed `[[2]]` and `[[3]]` for the batch, but those specific slots only permitted `[[3]]`).
5. **18× context compaction & `AGENTS.md` conflict:** Running 32k items in one unbounded tab triggered 18+ compactions, losing `PROMPT.txt` and `cwd` (`\w01`), while Codex's global `AGENTS.md` only knew `# Docs` and `# Coding` (causing Turn-0 `MEMORY.md` reads and chatty progress updates between batches).

---

## 2. Algorithmic Architecture (5 Pillars of PR 6)

### Pillar 1 — Strip Prompt Rules Down to Creative/Semantic Core + Move Mechanical Rules to Python
Split every current rule cleanly into **LLM-only (voice & meaning)** vs. **Script-normalized (0-token deterministic)** vs. **Script-audited (exact-slot error)**:

| Rule Currently in Prompt / `BATCH_RULE` / `SKILL_BATCH_RULE` | PR 6 Disposition | Why |
|---|---|---|
| `【】→[]`, `ルピ→rupies`, curly quotes `“”’` → `"'`, NBSP, flair spacing | **DELETE from prompt** (already in `_mechanical_normalize`) | Redundant prompt bloat. |
| `bg_name _ → ' - '` | **DELETE from prompt -> auto-normalize in Python** (when `field == "bg_name"`) | 100% deterministic; zero voice impact. |
| `skill_effects`: `Physical Attack`/`Magic Defense`/`Physical Damage`/etc. → `P.ATK`/`M.DEF`/`P.DMG`, `18 seconds` → `18s`, `self's` → `own`, `► ` bullet on line 1 / spacing, `Cast time:` single `\n`, `\n\n` before later `If/On/While:`, 4+ digit commas (`2000000` → `2,000,000`) | **DELETE from prompt -> auto-normalize in Python (`is_skill=True`)** | Pure combat telemetry; zero character voice. Prevents post-compaction drift with 0 retries. |
| `skill_data.description`: accidental `P.ATK`/`M.DEF`/`P.DMG`/`M.DMG` → full stat names (`Physical Attack`, etc.), `self's` → `own`, 4+ digit commas | **DELETE from prompt -> auto-normalize in Python** (`table == "skill_data" and field == "description"`) | Eliminates cross-mode abbreviation drift (`5006cebf`, `dbd728bb`, `fa4c45f2`) without touching dialogue! |
| `Use ASCII double quotes (")` | **DELETE from prompt** (solved naturally by Pillar 2 Block Format + curly-quote normalizer) | Only failed because JSON punished `"`. |
| Dialogue character voice (`["speakers", ...]`), tone, natural Fan-TL English, `sib_en` consistency, `small/medium/large/massive` | **KEEP in minimal prompt** | Requires LLM judgment; script MUST NEVER touch dialogue voice/wording. |
| Keep `[[1]]` tokens verbatim & `{1}` placeholders + exact `act` numbers (`duration`/`radius`/`range`) | **KEEP (1 line) + harden Python audit** | Semantic/structural invariants verified deterministically. |

**Target Minimal Wire Rules:**
- `BATCH_RULE` (~20–25 words, down from ~75):  
  `Translate JP naturally; follow speakers, sib_en & glossary. Keep [[1]] verbatim (never invent [[words]]). Stay silent between batches; step prints next; continue past holds until status stops.`
- `SKILL_BATCH_RULE` (~30 words, down from ~85):  
  `Battle skill format: Cast time: Xs. (if given), one ► effect per line, If/On/While: headings. Keep all {1}..{N} placeholders and exact act duration/radius/range values (omit omitted_disputed). Stay silent; step prints next.`

*(Safety invariant for mechanical stat/unit normalizer: apply strictly outside protected spans — `[[...]]`, `{N}`, NGUI/Unity tags — and NEVER apply stat/unit abbreviation rules to `dialogue`, `profile`, `unit_name`, or `skill_data.name`!)*

### Pillar 2 — Non-JSON Block Reply Format (`_out.txt`) with Backward-Compatible JSON Support
Eliminate 100% of JSON quote/newline escaping errors by supporting a clean line-delimited block format in `worker.py step <file>` (auto-detected when the file starts with `@batch `, while continuing to accept JSON `{...}` for backward compatibility and ZIP/Web AI):

```text
@batch 690da9e5
@1
Suzume Amano
@2
You said, "Let's go!"
Line two stays a real newline without \n escaping.
@hold 19
Ambiguous term requiring clarification
```

**Algorithmic Edge Cases to Design & Stress-Test:**
1. **Strict header regex:** Only treat lines matching `^@batch\s+([0-9a-f]{8})\s*$`, `^@(\d+)\s*$`, or `^@hold\s+(\d+)\s*$` as block headers (never split on `@username` or emails inside prose).
2. **Literal escaping if needed:** Support optional `@@` -> `@` at line start if a translation ever legitimately begins with `@<digits>`, or verify whether any Priconne JP/EN string starts with `@<digits>`.
3. **Exact newline fidelity:** Trim only the single delimiter newline before the next `@...` header (and outer blank padding if specified), preserving intentional internal `\n` and `\n\n` (crucial for `skill_effects` and Boss Descriptions!).
4. **Duplicate / out-of-range / empty slot rejection:** Same strict fail-closed validation as JSON (`_validate_slot_map`), plus easy 1-slot edit on retry (no PowerShell `ConvertFrom-Json` quoting failures!).

### Pillar 3 — Exact-Slot Diagnostic Audit (`protocol.py`)
1. **Skill Duration & Radius Sanity Guard (`check_skill_answer`):**
   - When `entry["act"]` supplies unambiguous non-disputed `duration` values (e.g. `18`, `12`, `8`, `12.5`, `180`), verify that each supplied duration appears in the normalized EN text (accepting canonical `18s` / `18.5s` after mechanical normalization of `seconds`/`sec`).
   - **Careful edge case to audit before coding:** What about `duration: 180` (permanent/battle-long stacks or buffs where translators sometimes write "for the battle" or omit), or duplicate durations across multiple actions (`[18, 18, 18]`), or `duration: 0` / sub-second actions? Must empirically test against all `1,372` live `skill_effects` groups so the guard catches `1.8s` vs `18s` (`÷10` errors) and omitted combat durations **without** triggering false-positive rejections on valid translations!
2. **Exact Per-Slot Token Error Messages (`_check_v4_tokens`):**
   - On token count/ID mismatch in slot `k`, report the exact expected alias set **for slot `k` specifically** (e.g., `item #56: expected ONLY [[3]] (got [[2]], [[3]])`) so the worker fixes it in 1 retry instead of guessing from the batch legend and hitting `hold`.
3. **Reject Known Metadata Hallucination Patterns in `skill_effects`:**
   - Flag obvious `area`-enum leaks if they ever reappear (`AoE range: [12]\b`, `radius of [12]\b`, `area [12]\b`).

### Pillar 4 — Compaction-Proof `w01/AGENTS.md` + Session Checkpoint Budget
1. **Auto-generated Job-Local `AGENTS.md` (`src/mimi/ops/agent_job.py`):**
   - When `write_job()` creates `D:\Mimi\jobs\<run>\w01\`, also write a tiny, read-only-protected (`_PROTECTED_JOB_FILES`) `AGENTS.md` (~12 lines) directly inside `w01\`:
     - Pins the exact job directory (`w01`), tells the agent to skip global coding/docs rules and never read `MEMORY.md` or `results/`,
     - States the 4-line block submission format (`@batch` / `@1` / `py -3.12 worker.py step _out.txt`),
     - States the 1-command compaction recovery (`py -3.12 worker.py batch` once) and stay-silent rule.
   - Because Codex automatically re-injects workspace `AGENTS.md` on every compaction, `w01\AGENTS.md` survives compaction indefinitely with zero `BATCH_RULE` bloat.
2. **Session Checkpoint Budget (`--session-batches`, e.g., default `15` or `20` batches per tab, `0` = unlimited):**
   - Track `batches_completed_in_session` (or a clean invocation-based / `--resume-session` counter — **important algorithmic question:** `worker.py` is stateless across CLI invocations, so how should `worker.py` distinguish "same Codex tab doing its 20th batch" vs. "user opened a brand-new Codex tab to continue the same job"?).
   - **Proposed clean mechanism:** Store `session_remaining` in a tiny `.worker.session` (or `.worker.counts.json`), reset to `N` (e.g. `20`) whenever `worker.py batch` is run at the start of a new tab (or via `worker.py resume` / `PROMPT.txt` command), and decrement by 1 on each successful `step`. When `session_remaining == 0` and `rem > 0`, `step` prints `["status","Session checkpoint reached (saved X, rem Y). Stop cleanly so user can open a fresh tab."]` instead of printing the next batch!
   - **Crucial edge case to critique:** If a tab compacts mid-session and runs `worker.py batch` to recover, resetting `session_remaining` on `batch` would extend the session — so `batch` should NOT blindly reset the counter; instead, use a distinct start command (or `PROMPT.txt` runs `worker.py start` while compaction recovery runs `worker.py batch`, OR cap per-job entries via `auto-start` presets!). Let's explicitly invite critique on **per-tab session checkpoint vs. smaller per-job entry budgets (e.g., 1,000–1,500 entries/job)**.

### Pillar 5 — Clean-Up Audit for Existing Dec-23 `1.8s` / `AoE range:` Skill Translations
- Add a lightweight read-only audit / reset helper (or extend `mimi skill` / `mimi audit`) to scan `data/skill_effects/state.json` against `actions[].duration` and flag any existing `VERIFIED` skill group with `÷10` duration drift (`1.8s` vs `18`, `1.2s` vs `12`, `0.8s` vs `8`, etc.) or `AoE range: [12]` / `radius of [12]` hallucinations so they can be cleanly flipped to `STALE` and re-translated under the hardened protocol.

---

## 3. Open Algorithmic Questions for Research / External Critique

1. **Block Format (`@batch` / `@1` / `@hold 1`) vs. JSON:** Are there any hidden edge cases with PowerShell here-strings (`@' ... '@`), UTF-8 BOM, CRLF, trailing blank lines, or lines starting with `@`? Is `@batch` / `@1` strictly superior to JSONL or TSV for LLM reliability and token cost?
2. **Mechanical Normalization Scope vs. False Positives:** Which `skill_effects` / `skill_data.description` regex normalizations (`Physical Attack` -> `P.ATK`, `18 seconds` -> `18s`, `self's` -> `own`, `2000000` -> `2,000,000`, line-1 `► `) are 100% safe, and which ones could accidentally corrupt skill names, status names, or multi-sentence clauses?
3. **Duration Guard Algorithm (`check_skill_answer`):** How should Python compare `act[].duration` against EN text to reliably catch `1.8s` (÷10) and missing durations **without** false positives on `duration=180` (battle-long buffs), `duration=0`, repeated identical durations, or `for 12.5s` vs `over 12.5s`?
4. **Compaction Control — Stateless `worker.py` Session Checkpoint vs. Job-Size Cap:** Which design is simpler and more reliable across Codex tabs: (a) a `worker.py start` vs `worker.py batch` session counter (~15–20 batches/tab), or (b) capping each `auto-start` job to ~800–1,200 entries (1 tab = 1 clean job, 0 compactions, immediate collect-apply)?
5. **`w01/AGENTS.md` + Global Codex `AGENTS.md` Interaction:** Any Codex harness pitfalls with nested `AGENTS.md` files (override vs merge precedence) or `_PROTECTED_JOB_FILES` hygiene checks?
