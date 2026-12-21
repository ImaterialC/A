# Mimi Worker Protocol v2 — Unified Lean Implementation Plan

- **Date:** 2026-12-21
- **Status:** Final Approved Design (synthesizing Neon's lean v2 redesign + 4 selected refinements from Astra; supersedes removed drafts)
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `f0a957f544bb585c0795dff646df0f7158cd7a93` (includes `newline_strip`, `include_skill_action_literals`, `const_value`, and revamp `prior_en` fixes)
- **Hard Invariants:** Python 3.12 stdlib-only, `SCHEMA_VERSION = "2"`, keep `config/default_config.json` safety defaults (`glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`), zero `_legacy` literals, preserve legacy `next`/`save`/`next-pack`/`save-pack`/`responses` commands and ZIP/GitHub modes.

---

## 1. Objective

Cut Agent LLM input tokens, output tokens, and turn count dramatically (targeting >50% reduction in wire bytes and turns, eliminating ~50k+ hex-hash tokens and `| jq '.'` whitespace bloat observed on the 710-entry live job `D:\Mimi\jobs\20261220T225616Z_5b34fe40ef3d\w01`) without weakening cryptographic per-entry binding, anti-drift checks, built-in self-audit, or character voice quality.

---

## 2. Final Architecture (3 Lean Pillars)

### Pillar 1: Worker Protocol v2 (`batch` + `step`, Compact JSON Lines In, Numbered JSON Map Out)

Decouple stored category-homogeneous workpacks from Agent turn delivery inside `src/mimi/ops/protocol.py` (standalone `worker.py`). `worker.py` continues writing exact per-entry cryptographic checkpoints into `results/`, keeping `binding.py`, `importer.py`, `collector.py`, `agent_job.observe()`, `zip_bundle.py`, and `github.py` compatible with zero SQLite schema changes.

1. **Deterministic Multi-Pack Turn Windows:**
   - **Ordinary window limits:** max `60` entries, `3,500` JP chars, `12,000` UTF-8 rendered wire bytes, `60` merged glossary terms.
   - **Skill-effects window limits:** max `12` skills, `2,500` JP chars, `12,000` UTF-8 rendered wire bytes, `60` merged glossary terms.
   - **Content-aware boundaries:** Never mix `pack_type` (`ordinary` vs `skill_effects`) or differing `speaker_guidance` in one window. Keep character-owned ordinary packs isolated per character (grouping consecutive categories of the same unit, e.g., `Character + Skills + UniqueEquipment + HomeScreen + GuildHouse`), while allowing generic non-unit catalog packs or skill effects to group across characters with explicit labels. Slice oversized single packs cleanly at entry boundaries if needed.
   - **Ephemeral slot numbering & anti-stale token:** Number window items `1..N` on the wire and compute deterministic `batch_token = sha256(encode([[workpack_id, entry_id], ...]))[:8]`. Internally map `1..N` back to exact 64-hex `entry_id` / `id` and pack bindings before validation and checkpoint writes.
2. **Compact JSON Lines Input (`py -3.12 worker.py batch`):**
   - Emit one compact, readable JSON value per line (eliminates `| jq '.'` and uses Python's standard JSON escaping for `\n`, quotes, backslashes, and Unicode line separators):
     ```jsonl
     ["batch","a1b2c3d4","ordinary",48,{"saved":0,"held":0,"rem":710}]
     ["glossary",["騎士くん","Kishi-kun",["Knight-kun"]]]
     ["section","homescreen_Hiyori_100101",{"table":"unit_comments","field":"description"}]
     [1,"おはよう！\n元気？"]
     [2,"またね！"]
     ```
   - Hoist dominant `(source_table, field_path, strip_rhs_newlines)` to each `section` record (zero per-entry repetition); attach an optional trailing metadata object on a slot row ONLY when it overrides section defaults or carries `placeholders`, `tags`, `repair`, or non-window `context_only`.
   - Suppress redundant intra-pack `context_only` siblings already visible in the same window.
   - For `skill_effects`, emit compact per-skill JSONL records keeping unit/slot/owner context, `name`, `desc`, `jp_popup`, `cast_time`, `placeholders`, `omitted_disputed`, `prior_en`, and compact `actions` (preserving `slot`, `type`, `hidden`, `depend_slot`, `duration`, `radius`, `range`, `area`, `const_value`, `detail`, `values`, dropping redundant `actions[].jp` substrings already in `jp_popup`).
   - Support `--json` on `batch` if structured inspection is needed.
3. **Unified Numbered JSON Map Output + Fused `step` Loop (`py -3.12 worker.py step _out.json`):**
   - Single reply schema for both `ordinary` and `skill_effects`:
     ```json
     {"batch":"a1b2c3d4","t":{"1":"Morning!\nHow are you?","2":"See you!"},"hold":{"3":"Ambiguous referent"}}
     ```
     *(Omit `"hold"` when empty. Reject duplicate keys, non-canonical slot keys like `"01"`, missing/extra slots, overlapping `t`/`hold`, or stale `batch` token with zero writes.)*
   - `step` (accepts positional file, `--file <path>`, or `-` for stdin) runs under one `.worker.lock`: checks `check_job_hygiene()`, validates all items against each item's owning pack self-audit (`glossary`, `rhs_newline_strip_fields`, placeholders, tags, JP leak, `TL Note:`, `XU003`, dummy, per-pack + window-wide `detect_batch_collapse`, and single-batch `.NET` skill regex verification), writes atomic per-entry checkpoints, updates `.worker.counts.json` (recording `last_batch` token + canonical payload hash for exact idempotent retry and conflict rejection), and immediately prints `["ok",{"confirmed":N,"held":H,"already_saved":A}]` followed by the next JSONL window (or `["status","Ready for collection",...]` / `["status","Needs clarification",...]`).
   - **Error handling:** Atomic batch fail (exit `5`, up to 5 crisp errors naming `item #i (<short_id>): <reason>`). Agent edits only failing key(s) in `_out.json` and retries once; if still genuinely blocked after one targeted retry, Agent holds that slot with a reason and continues.
4. **Short Relative Commands & Deduplicated Prompt (`agent_job.py`, `dashboard.py`):**
   - Instruct Agent to `cd` into `<job_dir>` once and run `py -3.12 worker.py batch` / `py -3.12 worker.py step _out.json`.
   - Keep detailed translation/formatting rules in `README_WORKER.md` only; keep `PROMPT.txt` concise (~15 lines) with `MODE: TRANSLATION ONLY`, targeted `_out.json` edit-on-error instruction, and final auto-apply command on `Ready for collection`:
     `"<project_root>\mimi.bat" auto-collect-apply --dispatch-id <run_id>` (stop without applying on `Needs clarification` / holds).

### Pillar 2: Agent-Only Stored Pack Sizing (`capacity.py`, `workflow.py`, `auto_flow.py`, `wizard.py`)

- **Agent mode only:** Use `standard` split ceiling (`50` ordinary entries / `4,500` JP chars / `60` terms) for fresh Agent ordinary splits and `12` skills per pack for Agent skill packs, with compatible tail-chunk absorption (`<= 2` items within slack) so 41-entry `GuildHouse` stays 1 pack and 1-entry skill tails are avoided.
- **GitHub (`50 / 8`) and ZIP (`80 / 8`):** Keep existing defaults untouched.

### Pillar 3: Entry-Based Automatic Agent Job Scheduling + `--dispatch-id` Guard (`auto_flow.py`, `cli.py`)

- For automatic Agent `auto_start` (when `--max-packs` is not explicitly passed and `ops.auto_batch_packs["agent"]` is not overriding it):
  - Soft target **`250`** representative ordinary entries, hard ceiling **`300`** (finish started character within ceiling; ~3–4 complete characters per job; split only if a single character exceeds 300).
  - Pair up to **`24`** distinct eligible skill effects owned by those selected characters in a mixed job (or **`36`** in a `--only skill` job), without filling spare slots with unrelated characters' skills.
  - Preserve explicit `--max-packs`, `--unit`, `--category`, and `--only` overrides.
- Add optional `--dispatch-id <run_id>` to `mimi auto-collect-apply` so Agent final auto-apply fails closed if the active dispatch changed.

---

## 3. Explicitly Excluded (Anti-Overengineering)

- No 133-entry blind manual review gate or mandatory 710-entry live LLM A/B re-translation before enabling v2.
- No separate v1/v2 opt-in toggle or rollback-rehearsal bureaucracy (legacy `next`/`save`/`next-pack`/`save-pack` remain intact in `protocol.py`).
- No multi-page pagination for hypothetical >12 KB single entries.
- No extra crash-journal subsystem beyond atomic per-entry checkpoint writes + `.worker.counts.json` `last_batch` idempotency.

---

## 4. Verification (Single Chores Pass After Smart Agent Coding)

1. `py -3.12 -m ruff check --no-cache src tests` (0 errors).
2. `PYTHONUTF8=1 py -3.12 -m pytest -q` (all existing suites green + lean v2 tests covering `batch`/`step`, JSONL escaping, slot mapping & stale/duplicate/noncanonical rejection, idempotent replay vs. conflict, multi-pack window collapse + `.NET` self-audit, Agent 50/12 sizing + tail absorption, 250/300 & 24/36 entry scheduling, and `auto-collect-apply --dispatch-id`).
3. Offline deterministic replay smoke on a disposable copy of `D:\Mimi\jobs\20261220T225616Z_5b34fe40ef3d\w01` (zero LLM calls): confirm window count, wire input/output byte reduction, and 100% `agent_job.observe()` checkpoint parity with v1.
