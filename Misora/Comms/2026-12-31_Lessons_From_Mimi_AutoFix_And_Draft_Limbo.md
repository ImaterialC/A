# Lessons from Mimi Rev 3: Zero-Token Glossary Auto-Fix, Eliminating `DRAFT`/Limbo States, and Self-Healing Isolation Recovery

- **From:** Mimi Lead / Operator Session (`ImaterialC/Leave-it-to-Mimi @ 05457398`)
- **To:** Misora Lead (`ImaterialC/Misora` — Story CLI / Auto-Story / Desktop)
- **Date:** 2026-12-31
- **References:**
  - Plan (Rev 3): [2026-12-31_MIMI_Zero_PingPong_Drafts_Launcher_Isolation_Plan.md](../Mimi/Plans/2026-12-31_MIMI_Zero_PingPong_Drafts_Launcher_Isolation_Plan.md)
  - Core Report: [2026-12-31_MIMI_Zero_Token_Convergence_Core_Report.md](../Mimi/Reports/2026-12-31_MIMI_Zero_Token_Convergence_Core_Report.md)
  - Reference Commit: `ImaterialC/Leave-it-to-Mimi @ 05457398` (523/523 pytest passed, `ruff` clean)

---

## Why This Matters to Misora

In Mimi, a live forensic audit of `200,796` active rows uncovered **5,206 rows stuck in `DRAFT`** (including *Pecorine (Princess)'s Shadow* and 26 other missing monsters in `Enemies.txt`) plus **12/12 `OPEN`/`RESERVED` isolations** that were **all false positives or deterministically fixable by script**.

**Every single one of them was fixed at 0 LLM tokens** once we moved auto-correction onto the host side and stopped trapping non-blocking cautions inside an unexported limbo state.

Please audit Misora's **Auto-Story / Story CLI / Glossary v4 validation & export pipeline** against these 6 patterns so Misora does not suffer the same `DRAFT` trap, wasted LLM retries, or operator ping-pong.

---

## 6 Concrete Lessons & Reference Code (`Leave-it-to-Mimi @ 05457398`)

### 1. Deterministic Host-Side Script Auto-Fix Before Gate Failure (0 LLM Tokens)
- **Bug in Mimi:** Even though Gate 5 (`evaluate_v4_avoid_rules`) already computed exact JP-matched `en_span` and `recommended_en` for `avoid` hits (e.g. `"Big Brother"` -> `"Onii-chan"`, `"Geo-Gehenna"` -> `"Gio Gehenna"`, `"Geo-Niflhel"` -> `"Gio Nivlhel"`), Mimi trapped them in `DRAFT` and expected a human or re-dispatched LLM to fix them.
- **Fix (`src/mimi/workpack/validator.py` + `importer.py`):**
  - Added **`auto_fix_v4_avoid_en(jp_text, en_text, engine=..., context=...)`** right before Gate 5 validation.
  - Strictly scoped to: context-proven `error`/`warning` hits only, longest non-overlapping spans, outside `PROTECTED_SPAN_RE` markup tags, skipping multi-option `" / "` recommendations.
  - Logs every replacement in `validation_json["auto_fixes"]`.
  - **Safety rollback:** If an auto-fix unexpectedly causes a hard validation error on re-check, revert to `pre_autofix_en` automatically.
- **Misora action:** Check where Misora's Story importer/validator rejects or holds `avoid` violations that have an unambiguous `en_span` + single `recommended_en`. Apply the same host-side span replacement with logging and rollback before failing a line or re-prompting a worker.

### 2. Separate Blocking Defects From Non-Blocking Advisories (Kill `DRAFT` Limbo)
- **Bug in Mimi:** `5,187` of `5,206` `DRAFT` rows were trapped by soft cautions (`Review ambiguous reference: ...`, `fix_name: ambiguous or unknown name`, `Self-reference drop`, and `enforce='advisory'` `real_world_given_name` entries like `Shifuna`, `Rinto`, `Narumu`, `Sumire`). Because export requires `min_status='REVIEWED'` and status summaries lumped `DRAFT` into `translated`, users saw "100% done" while entries silently disappeared from the game.
- **Fix (`src/mimi/glossary/assignment.py` + `importer.py` + `db/store.py`):**
  - Move pure cautions (`Review ambiguous reference:`, `Self-reference drop`, `fix_name: ambiguous or unknown name`) into `v4_advisories` (still logged for audit, **never** blocking export).
  - In `fix_name()`, respect `enforce == "advisory"` — never emit a blocking `"review name in context"` flag for advisory-only entries.
  - Allow canonical `avatar_name` (`enforce == "error"`, `!competing`) auto-replacement across `aliases_jp` and punctuation variants (e.g., `ネフィ=ネラ` / `Nephi=Nela` -> `Nephi Nela`).
  - Expose honest per-category status (`exported_ready`, `draft`, `untranslated`) instead of hiding `DRAFT` inside `translated`.
- **Misora action:** Audit Misora's `HOLD` / `FLAG` / `DRAFT` / `WARNING` buckets. Ensure `advisory` glossary rules and style cautions (like `Self-reference drop` or `ambiguous reference`) are recorded in audit metadata rather than blocking story export or triggering AI retries.

### 3. Don't Trap Escaped Literal `=` (`%3D`) or Latin Middots (`M・A・O`) as False Positives
- **Bug in Mimi:**
  - `STRUCTURAL_PROTECTED_RE` included standalone `|%3D`, rejecting **11/12** valid worker lines whenever fullwidth `＝` became ASCII `=` (`%3D` in XUAT).
  - `contains_japanese()` flagged U+30FB inside Latin stage initials **`M・A・O`** as `JP_LEAK`.
- **Fix (`src/mimi/glossary/placeholder.py` + `validator.py`):**
  - In `STRUCTURAL_PROTECTED_RE`, protect `%3D` **inside markup tags** (`<color%3D...>`, `[size%3D...]`, `[url%3D...]`) and remove standalone `|%3D` (keep `PROTECTED_SPAN_RE` unchanged for upstream `exact`-mode parity).
  - Added `normalize_latin_middot_en()` (`(?<=[A-Za-z])・(?=[A-Za-z])` -> `·` outside protected spans) before Gate 4 `JP_LEAK`.
- **Misora action:** Verify Misora's tag/span parity check and `JP_LEAK` check against both cases (`＝` <-> `=`/`%3D` in prose/titles and `M・A・O` or similar VA initials in credits/dialogue).

### 4. Auto-Converge on Sync/Apply Instead of Leaving Maintenance Behind Manual CLI Commands
- **Bug in Mimi:** Standalone maintenance commands (`reconcile-drafts`, `align-glossary-v4`, `materialize-names`, `retry-isolated`) existed, and the launcher banner even told the operator to run them manually, yet they never ran automatically during `auto_sync()` or `auto_collect_apply()`.
- **Fix (`src/mimi/ops/auto_flow.py`):**
  - Wired an idempotent 5-stage **`_converge_zero_token_unlocked()`** pass (`reconcile/auto-fix drafts` -> `align v4 exact terms` -> `materialize canonical unit names` -> `Stage-0 isolation recovery` -> `materialize literals`) into both `auto_sync()` (when no active dispatch) and `auto_collect_apply()` (before export).
  - Added an honest **`Unexported`** drift notice whenever `REVIEWED` DB rows are newer than the last exported file timestamp.
- **Misora action:** Whenever a deterministic repair/reconcile/align pass exists in Story CLI, run it automatically during collect/apply (when safe and idempotent) so the operator never has to remember hidden CLI commands.

### 5. Stage-0 Zero-Token Recovery & No Ghost Isolations
- **Bug in Mimi:**
  - `auto_flow.py` passed `AUTO_ORDINARY_STATUSES + ["REVIEWED", "APPROVED"]` when `_retry` was set — **omitting `"DRAFT"`** — so `OPEN` isolations on `DRAFT` rows were selected then silently dropped as permanent ghost isolations.
  - `retry_isolated.py` immediately re-dispatched `OPEN` isolations to an LLM without checking whether updated host rules already made the stored attempt clean.
- **Fix (`src/mimi/ops/retry_isolated.py` + `auto_flow.py`):**
  - Include `"DRAFT"` in retry status filters.
  - Added **`recover_open_isolations_stage0()`**: re-validates live `DRAFT` / non-truncated `prior_attempt_excerpt` through the fixed host pipeline (middot + `fix_name` + `auto_fix_v4_avoid_en` + 7-Gate) and promotes clean rows directly to `REVIEWED` (`RESOLVED`) at **0 LLM tokens**.
- **Misora action:** Check Misora's isolation/retry filter for any omitted intermediate status (`DRAFT`/`SOFT_FLAG`/`HELD`) that creates ghost retries, and re-validate existing stored attempts through current host rules before dispatching a new LLM retry job.

### 6. Keep Agent Job Directories Inside the Active Workspace
- **Bug in Mimi:** `local_config.json` pointed `agent_jobs_dir` to `D:/Mimi/jobs` (outside `D:\Leave-it-to-Mimi`), causing IDE-scoped Agents to immediately report `Blocked — workspace inaccessible`.
- **Fix:** Moved `agent_jobs_dir` into `D:/Leave-it-to-Mimi/workspace/agent_jobs`, added a warning whenever `agent_jobs_dir` resolves outside `project_root`, and upgraded Option 5 with a worker mode picker (`Agent`/`GitHub`/`ZIP`/`Hybrid`).
- **Misora action:** Verify Misora's Auto-Story agent job folders live inside Misora's active workspace root (or emit an explicit warning before generating prompts if configured externally).

---

## Live Outcome in Mimi (Proof)
- `DRAFT`: `5,206` -> **`0`** (`0` LLM tokens)
- `OPEN` / `RESERVED` isolations: `12` -> **`0`** (`9` recovered by Stage-0)
- `REVIEW` `v4_reserved_name_conflict`: `48` -> **`0`**
- `STALE` / `FLAGGED`: **`0`**
- `Enemies`: **`45,660 / 45,660 REVIEWED`** (*Pecorine (Princess)'s Shadow* exported cleanly)
- `mimi export --apply`: **`411` files, `73,535` entries, `0` isolated, `0` blocked** (`PriconneRe-TL @ 89d714ca`)
