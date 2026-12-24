# Leave-it-to-Mimi — PR 6A Implementation Plan (Minimal-Rule Worker Protocol, Script Glossary Post-Swap, Block Reply Format, Bounded Jobs & Skill Corruption Audit)

**Date:** 2026-12-25  
**Scope Split:** PR 6 is split cleanly into **PR 6A** (worker wire protocol, minimal rules, script-handled glossary terms, block reply format, bounded jobs, `w01/AGENTS.md`, and Dec-23 corruption audit) and **PR 6B** (script-owned `skill_effects` clause assembly `clauses_v2` + split `jp_text_sha256`/`facts_sha256`).  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `main` @ `d3a794a39eac8b9bcbab96083187353d83dd0845`  
**Target Branch:** `feat/worker-protocol-v3-lean-p6a`  
**Audit Inputs Incorporated:**
- `PR6_Rev2_Algorithmic_Protocol_Audit.md` & `Qwen_text_20261225_y4hwo10tf.txt`
- Owner directive: keep translator focused on persona/voice & natural prose; offload mechanical rules and unambiguous glossary term enforcement to Python scripts (NO Glossary v5 schema break needed).

---

## 1. Glossary Boundary Decision (Why Glossary v5 Is NOT Needed)

Glossary v4 (`docs/glossary/` in `PriconneRe-TL`) already contains all required structured metadata (`characters`, `nicknames`, `honorifics`, `guilds`, `locations`, `terms`, `gender`, `pronoun`, `calls_yuuki`, `tone`, `tl_guidance`, `avoid`, `enforce`). Moving term enforcement to Python is an **adapter change in Mimi**, not a schema break:

1. **Already Script-Owned (Keep):** Character/nickname masking (`[[1]]`, `[[2]]`) + honorific slots (`-san`, `-chan`, `-sama`, `-han`, etc.) via `src/mimi/glossary/placeholder.py`.
2. **New in PR 6A — Script Post-Swap for Unambiguous `avoid` Terms (`protocol.py`):**
   - For unmasked `enforce == "error"` glossary terms whose `avoid` list maps unambiguously to `en` (longest-first, word-boundary, JP-source-gated, strictly outside protected spans `[[...]]`/`{N}`/tags), apply a deterministic post-swap inside `_mechanical_normalize()` BEFORE `_check_glossary_avoid()` runs (same proven pattern as `global_masterdb.apply_best_effort_glossary_swap()`).
   - **Never auto-swap `dialogue` speaker `calls_yuuki` or pronouns** (risks corrupting voice/grammar like `"Thank you"` -> `"Thank Aruji-sama"`).
   - Keep `["glossary", ...]` on the wire lean: emit ONLY terms genuinely needed by the translator (skip trivial mechanical/already-masked entries; keep ambiguous/rare lore terms whose free translation wouldn't be in `avoid`).
3. **Keep Ultra-Compact Gender Hint in `["tok", ...]` & Persona in `["speakers", ...]`:**
   - Do **NOT** attempt blind post-hoc English pronoun (`he`/`she`) rewriting by script — Japanese pro-drop makes pronoun target attribution undecidable in multi-character sentences (e.g. female speaker talking about Yuuki `him`).
   - Instead, keep the 3-char gender tag in `["tok", {"[[1]]": "Yuki (M)"}]` (if not already present) and `["speakers", ...]` (`calls_yuuki`, `tone`, `tl_guidance`, `pronoun`) so the LLM gets persona & gender right on pass 1 with ~0 token cost.

---

## 2. PR 6A Concrete Deliverables

### 2.1 Minimal Wire Rules & Safe Mechanical Normalization (`src/mimi/ops/protocol.py`, `src/mimi/ops/agent_job.py`)
- Trim redundant mechanical micro-rules out of `PROMPT.txt`, `BATCH_RULE`, and `SKILL_BATCH_RULE` (keep the per-batch `["rule", ...]` line as the compaction-proof backbone carrying: natural Fan-TL + speakers/sib_en, keep `[[1]]`/`{1}` verbatim, hold uncertain slots, continue past holds, `step` prints next, `batch` ONCE if lost, stay silent).
- Thread `field_path` into `_mechanical_normalize(..., field_path="")`:
  - Keep existing safe normalizations (`【】→[]`, curly quotes, NBSP, flair spacing, `ルピ`-gated `rupees→rupies`, `► ` bullet spacing, `Cast time:` blank-line collapse, `$N`→`{N}`).
  - Add strictly scoped safe normalizations (outside protected spans only):
    - `bg_name`: `_` → `' - '` ONLY when `field_path == "bg_name"` AND `"_"` is in JP source.
    - `self's` → `own` ONLY in skill fields (`is_skill` or `skill_data.description`) via `\bself's\b` (after curly-quote fold).
    - `seconds` → `s` ONLY in `skill_effects` on exact numeric duration tokens (`(?<![\w.])(\d+(?:\.\d+)?)[ \t]+(?:seconds?|secs?)\b` → `\1s`, never touching `"second enemy"` or proper names).
    - Deterministic JP-gated `avoid -> en` post-swap for `enforce == "error"` glossary terms (skipping dialogue `calls_yuuki`/pronouns; validating no placeholder/tag/JP-leak regression).
  - **Explicitly DO NOT add** blanket `\d{4,}` comma insertion or blind `Physical Attack <-> P.ATK` regex rewrites (per both external audits: risks corrupting years/decimals/proper skill names).

### 2.2 Non-JSON Block Reply Format (`_out.txt`) as a Thin Front-End (`src/mimi/ops/protocol.py`)
- Formal grammar accepted by `worker.py step <file>` (auto-detected after `utf-8-sig` decode + CRLF/CR→LF normalization when first non-empty line starts with `@batch `; JSON `{...}` remains 100% supported):
  ```text
  @batch <8-lowercase-hex>
  @1
  <translation body, single or multiline>
  @hold 2
  <single-line hold reason>
  @end
  ```
- **Strict fail-closed rules:**
  - Exact whole-line markers only (`^@batch ([0-9a-f]{8})$`, `^@(\d+)$`, `^@hold (\d+)$`, `^@end$`).
  - `@batch` first (once), `@end` final (once); missing/duplicate `@end` rejects the whole submission.
  - Leading-`@` escape: body lines starting with `@@` unescape to single `@` (prevents collisions if a translation starts with `@2`).
  - Remove only the single protocol delimiter newline immediately preceding the next marker; preserve internal `\n` and `\n\n` verbatim; trim outer horizontal/edge whitespace per existing `check_answer` contract.
  - Feeds directly into the **exact same** `_validate_slot_map()`, atomic batch commit, `pending_batch` crash recovery, and idempotent replay / conflict checks as JSON (zero duplicate commit pipeline).
  - Auto-unlink eligible `_out.txt` on successful `step` (keep on failure so the worker can edit only the failing slot).
  - Recommend native file-write/edit tool over PowerShell here-strings (`@'...'@`) in `PROMPT.txt` / `w01/AGENTS.md` to eliminate here-string terminator & encoding bugs.

### 2.3 Exact Per-Slot Token Error Messages (`src/mimi/ops/protocol.py`)
- In `_check_v4_tokens()`, include the exact expected alias set for that specific slot (e.g., `item #56: expected ONLY [[3]] (got [[2]], [[3]])`) instead of generic mismatch messages, eliminating preventable holds.

### 2.4 Bounded Agent Jobs + Protected `w01/AGENTS.md` (`src/mimi/ops/auto_flow.py`, `src/mimi/ops/agent_job.py`, `src/mimi/ops/protocol.py`)
- **Primary Compaction Control — Per-Type Job Budgets:**
  - Replace silent unbounded Agent mega-jobs (32k entries / 18+ compactions) with sensible default per-job budgets across ordinary + skill packs (e.g. ordinary cap ~1,000–1,200 entries, skill cap ~180–200 groups, plus JP-char / wire-byte cap ~2–3 MB), while keeping an explicit `--unlimited` / config override for operators who want full-queue dispatch.
  - Add a lightweight cumulative wire-byte advisory in `.worker.counts.json` (non-blocking status hint around ~200 KB wire bytes if `--unlimited` is used).
- **Supplemental Compaction Aid — Protected Job-Local `w01/AGENTS.md`:**
  - Publish a compact (~12-line) `AGENTS.md` inside `w01/` explicitly negating global coding/docs rules, forbidding `MEMORY.md` / `results/` reads, noting `codex --cd <job_dir>` launch cwd, and showing the 4-line `@batch` / `@1` / `@end` + `worker.py step _out.txt` loop.
  - Add `AGENTS.md` to `_PROTECTED_JOB_FILES`, `agent_job.publish()` immutable inputs, `observe()` digest verification, and `--reconcile-missing` recreation.

### 2.5 Skill Corruption Read-Only Audit & Safe `--reset-bad` (`src/mimi/skill/state.py`, `src/mimi/skill/cli.py`)
- General read-only audit over `VERIFIED` entries in `data/skill_effects/state.json`:
  - `CONFIRMED_BAD`: English `<num>s` equals `duration / 10` (while true `duration` is absent), OR enum leak (`radius of [12]`, `AoE range: [12]`, `area [12]`).
  - `SUSPECTED`: vague `"for a time"` / `"for a set time"` / `"in range"` when DB has agreed duration/range (reported only; NOT auto-reset).
  - `CLEAN` / `UNVERIFIABLE`.
- `--reset-bad` backs up `state.json`, flips **only** `CONFIRMED_BAD` groups to `STALE` (preserving `prior_en`), idempotently.

---

## 3. Acceptance & Merge Policy

- **Smart Agent (`Tidak perlu Plan`, stop-after-coding):** Implement PR 6A cleanly on `feat/worker-protocol-v3-lean-p6a` (from `origin/main` @ `d3a794a3`), run `py -3.12 -m py_compile` + read-only checks (including running the new corruption audit read-only against local `data/skill_effects/state.json` if present), and publish `Mimi/Reports/2026-12-25_MIMI_PR6A_Worker_Protocol_Implementation.md`.
- **Chores Agent:** Author lean `tests/test_pr6a_worker_protocol.py`, run scoped `ruff`, full `pytest --ignore=tests/archive` (clean temp overlay if local `config/default_config.json` is dirty), disposable real-worker block-format + JSON + `AGENTS.md` digest + corruption-audit smoke in `tempfile.TemporaryDirectory()`, and **on 100% green gates, commit, merge to `main`, and push `origin/main` directly**, publishing `Mimi/Reports/2026-12-25_MIMI_PR6A_Worker_Protocol_Verification.md` to `ImaterialC/A`.
