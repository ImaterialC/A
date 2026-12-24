# Leave-it-to-Mimi — PR 6 Draft Plan (Rev 2: Script-Owned Skill Metadata Assembly, Minimal-Rule Translator Protocol, Block Wire Format & Anti-Compaction Design)

**Date:** 2026-12-25  
**Revision:** Rev 2 (Owner architectural correction: move datamine metadata injection — `cast_time`, `duration`, `radius`, `range`, and bullet/header structure — out of the LLM translator and into Python scripts)  
**Status:** Draft v2 (Lead AI — ready for external AI algorithmic critique before Smart Agent execution)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `main` @ `d3a794a39eac8b9bcbab96083187353d83dd0845`  
*(Includes PR 0.5–PR 5B: 345/380 tables, PR #28 worker cleanup, PR 5A BossDesc formatter, PR 5B deterministic literal materializer, 175 pytest passed)*  
**Evidence Analyzed:**
- Full live Codex execution log (`20261223T231309Z_8b94fd30e16b`, 15,134 saved / 17,541 remaining, 18+ automatic compactions)
- Operator global Codex `AGENTS.md`
- Current skill & worker pipeline: `src/mimi/skill/{assembly,metadata,compiler,state,workflow}.py`, `src/mimi/ops/{protocol,agent_job,auto_flow}.py`

---

## 1. Core Design Principles (Owner Mandate)

1. **Zero Datamine Metadata Burden on the Translator:**
   Currently Mimi dumps `cast` and `act` (`duration`, `radius`, `range`, `const_value`) JSON into `skill_effects` prompts and forces the LLM to manually prepend `Cast time: Xs.`, map `act[].slot` to JP clauses, and transcribe `for 18s` / `within 300 radius` / `within 600 range` + `► ` bullets + punctuation.
   - **Why that is architecturally wrong:** It wastes massive input & output tokens, overloads the LLM with mechanical punctuation/numbers, caused a **10× duration hallucination (`1.8s` instead of `18s`, `1.2s` instead of `12s`, `0.8s` instead of `8s`, `0.2s` instead of `2s`, `9.9s` instead of `99s`)** across the first 10 skill batches of the Dec-23 live run, caused `radius of 2` / `AoE range: 1` hallucinations, and forces AI re-translation whenever Cygames changes a timer or cast time in a balance patch.
   - **Fix:** Python already owns the exact MasterDB values (`cast`, `duration`, `radius`, `range`, `omitted_disputed`) and ordered `skill_action` occurrences. **Python must inject and assemble all datamine metadata deterministically** — the LLM should ONLY translate natural Japanese text!
2. **Minimal Rules for the Translator, Script Normalization for Everything Mechanical:**
   Too many lexical/formatting micro-rules confuse the translator and degrade across compactions. Keep prompt rules strictly limited to natural Fan-TL prose, character voice (`speakers`), and semantic accuracy; move all voice-neutral mechanical normalization and exact-slot auditing into Python scripts.

---

## 2. Algorithmic Architecture (5 Pillars of PR 6 Rev 2)

### Pillar 1 — Script-Owned Skill Metadata & Structural Assembly (Biggest Algorithmic Upgrade)
Instead of sending `cast` + `act` JSON to the LLM and hoping it writes `Cast time: Xs.` and `for 18s` accurately:

1. **`Cast time: Xs.` — 100% Python-Owned (Zero Ambiguity):**
   - Stop sending `cast` in the `skill_effects` wire payload and stop asking the LLM to write `Cast time: Xs.`.
   - At compile/export time (`src/mimi/skill/compiler.py` / `state.py` / `exporter.py`), Python deterministically prepends `Cast time: {cast}s.\n` whenever `cast` is present and not in `omitted_disputed`.
   - Benefit: 0 input/output tokens, 0% hallucination, and balance-patch `cast_time` changes update automatically with **0 AI re-translation**.

2. **Per-Action Datamine Metadata (`duration`, `radius`, `range`) & Bullet Assembly — Two Candidate Algorithms to Critique:**
   In `src/mimi/skill/assembly.py`, every `skill_popup` is assembled from an ordered list of visible `skill_action` occurrences (each occurrence has its own `action_id`, `action_type`, `jp_clause`, `duration`, `radius`, `range`, and `placeholders`).
   - **Option 1A — Clause-Aligned Popup Translation (1:1 Line Map Within Each Skill Popup):**
     - The worker receives ONLY the clean ordered JP clauses of the skill popup (e.g., lines `1a`, `1b`, `1c`, `1d` or numbered clause lines with `{1}`, `{2}` placeholders — **NO `cast`, NO `act` JSON, NO bullet/newline micro-rules**).
     - The LLM translates each JP clause into concise, natural combat English (seeing the full skill's clauses together preserves cross-clause context such as conditionals and pronoun/target flow).
     - Python deterministically assembles the final XUAT replacement string:
       - Prepends `Cast time: {cast}s.\n` (if agreed).
       - Detects conditional header clauses (`action_type` branch/condition or JP ending in `以下の効果が発動する` / `の場合`) -> emits `\n\n<Heading>:\n` (no `► `).
       - Prefixes effect clauses with `► ` automatically.
       - Appends exact non-disputed datamine tags from MasterDB directly to that clause's line as a clean, always-grammatical suffix — e.g. ` (18s)`, ` (300 radius, 18s)`, ` (600 range)` — skipping any metric already stated literally in that JP clause (e.g., if JP already contains `秒`) or listed in `omitted_disputed`!
       - **Zero balance-patch re-translation:** If Cygames buffs duration `12 -> 18` or range `400 -> 600` without changing JP text, Python refreshes the exported XUAT line automatically with **0 LLM tokens**!
   - **Option 1B — Unique Clause Deduplication + Popup Assembly in Python:**
     - Same Python assembly as 1A, PLUS deduplicating identical JP `skill_action` clauses across all 1,372 skill groups (potentially cutting skill translation volume by 50–70%!).
     - **Key trade-off to audit:** Does translating isolated clauses lose cross-clause context (e.g., `"that enemy"` / `"those allies"` referencing the prior clause, or conditional branch pronouns)? Option 1A preserves full-skill context while still eliminating 100% of datamine metadata & formatting tokens; Option 1B saves even more tokens ONLY if context-free clauses can be safely separated from context-dependent ones.
   - **Key empirical edge cases to check on live `master_cdb_derived.db` (`1,372` groups):**
     - Multi-member shared groups where two owners share the exact same `jp_popup` string (`omitted_disputed` per clause slot).
     - Multi-line single `skill_action` descriptions or hidden actions (`visibility != "VISIBLE"`) whose `duration`/`radius` belongs to a preceding/following visible clause (e.g., paired buff+marker or field+effect actions).
     - Migration path for already-`VERIFIED` whole-popup `en_text` in `data/skill_effects/state.json` (must remain backward-compatible so existing clean translations aren't wasted!).

### Pillar 2 — Minimal-Rule Translator Prompt + Voice-Safe Python Normalizer
Strip all mechanical/lexical micro-rules out of `PROMPT.txt`, `BATCH_RULE`, and `SKILL_BATCH_RULE` so the LLM focuses strictly on natural Fan-TL prose, character voice (`speakers`), and accuracy:
- **Move purely mechanical rules to `_mechanical_normalize()` (strictly outside protected spans `[[...]]`, `{N}`, Unity/NGUI tags, and NEVER altering dialogue voice/wording):**
  - Already in Python (delete from prompt): `【】→[]`, `ルピ→rupies`, curly quotes `“”’`→`"'`, NBSP, flair spacing.
  - Add to Python (delete from prompt):
    - `bg_name`: `_` → `' - '` (strictly when `field == "bg_name"`).
    - `skill_effects` (combat telemetry only): `Physical Attack`/`Magic Defense`/`Physical Damage`/etc. → `P.ATK`/`M.DEF`/`P.DMG`, `(\d+(?:\.\d+)?) seconds` → `\1s`, `self's` → `own`, 4+ digit commas (`2000000` → `2,000,000`), bullet `► ` normalization.
    - `skill_data.description` (UI skill summary only): accidental `P.DMG`/`M.DMG`/`P.ATK`/`M.ATK`/`P.DEF`/`M.DEF` → full stat names (`Physical Damage`, etc.), `self's` → `own`, 4+ digit commas.
- **Keep prompt ultra-short (~20–25 words per wire rule):**
  - `BATCH_RULE`: `Translate JP naturally; follow speakers, sib_en & glossary. Keep [[1]] verbatim (never invent [[words]]). Stay silent between batches; step prints next; continue past holds until status stops.`
  - `SKILL_BATCH_RULE`: `Translate each JP battle-skill clause concisely in neutral third person (own/self). Keep all {1}..{N} placeholders verbatim. Stay silent; step prints next.`

### Pillar 3 — Non-JSON Block Reply Format (`_out.txt`) with Backward-Compatible JSON
Eliminate 100% of JSON quote/newline escaping errors (`~15` failed retries in the Dec-23 log + quote corruption `"..."` → `'...'`) by accepting a clean block format in `worker.py step <file>` (auto-detected when starting with `@batch `, while keeping JSON `{...}` supported):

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
*(For Option 1A clause-aligned skill batches, sub-clauses can cleanly use `@1.1` / `@1.2` or indented/numbered clause lines — to be stress-tested in critique!)*

### Pillar 4 — Exact-Slot Diagnostics, Compaction-Proof `w01/AGENTS.md`, & Session Bounding
1. **Exact Per-Slot Token Error Messages (`_check_v4_tokens`):** Print the exact expected wire aliases for that specific slot (e.g., `item #56: expected ONLY [[3]] (got [[2]], [[3]])`) so preventable holds disappear on 1 retry.
2. **Job-Local `w01/AGENTS.md` (`agent_job.py`, protected in `_PROTECTED_JOB_FILES`):** Tiny ~12-line file written inside `D:\Mimi\jobs\<run>\w01\AGENTS.md` pinning `cwd`, overriding global `# Docs`/`# Coding` rules, forbidding `MEMORY.md`/`results/` reads, and stating the 4-line block reply + 1-command compaction recovery. Codex automatically reloads local `AGENTS.md` across compactions with zero wire bloat.
3. **Bounded Compaction Control:** Compare (a) stateless `worker.py` session checkpoint (~15–20 batches/tab via distinct start vs recovery command) vs. (b) capping `auto-start` job size (~800–1,200 entries/job so 1 tab = 1 clean job with 0–1 compactions).

### Pillar 5 — Audit & Cleanup of Dec-23 Corrupted Skill Entries
- Add a lightweight read-only audit + `--reset-bad` command to detect existing `VERIFIED` entries in `data/skill_effects/state.json` containing `÷10` duration hallucinations (`1.8s` vs `18`, `1.2s` vs `12`, `0.8s` vs `8`, `0.2s` vs `2`, `9.9s` vs `99`) or `AoE range: [12]` / `radius of [12]` leaks, flipping only affected groups back to `STALE`.

---

## 3. Open Algorithmic Questions for External AI Critique

1. **Script-Owned Skill Metadata (Pillar 1 — Core Question):**
   - Between **Option 1A** (clause-aligned translation within each skill popup, Python prepends `Cast time:` + `► ` + appends per-clause `(18s, 300 radius)` / `(600 range)` tags) and **Option 1B** (clause-level deduplication across skills + Python popup assembly), which is algorithmically safer and higher-ROI for Priconne's 1,372 skill groups?
   - How should Python handle edge cases where a hidden `skill_action` carries `duration`/`radius` for a visible sibling clause, or where a JP clause already mentions seconds (`秒`), or where an English translation of 1 JP clause naturally needs `(18s)` vs `for 18s`?
   - How should backward compatibility work for already-`VERIFIED` legacy whole-popup entries in `data/skill_effects/state.json`?
2. **Block Reply Format (`@batch` / `@1` / `@1.1` / `@hold 1`) vs. JSON:** Any hidden PowerShell here-string, UTF-8 BOM, CRLF, leading `@`, or multi-clause parsing pitfalls?
3. **Safe Boundaries for Mechanical Normalization (Pillar 2):** Which `skill_effects` / `skill_data.description` regex normalizations (`Physical Attack` <-> `P.ATK`, `18 seconds` -> `18s`, `self's` -> `own`, 4+ digit commas) are 100% safe, and where could they corrupt valid English, skill names, or status names?
4. **Compaction Control (Pillar 4):** Session checkpoint counter in `worker.py` (~15–20 batches/tab) vs. smaller `auto-start` job budgets (~800–1,200 entries/job)?
5. **Nested `w01/AGENTS.md` + Global Codex `AGENTS.md`:** Any Codex harness precedence traps or `_PROTECTED_JOB_FILES` hygiene conflicts?
