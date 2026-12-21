# Mimi Worker Protocol v2 — Tempered Implementation Blueprint

- **Date:** 2026-12-21
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `f0a957f544bb585c0795dff646df0f7158cd7a93`
- **Governing Spec:** [2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md](https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md) (`f90fe38af98cea0cc8f7fc23335efdd99a59bb53`)
- **Status:** Ready for owner approval (no source files in `Leave-it-to-Mimi` modified yet)

---

## 1. Edge Cases & Hidden Couplings Verified on `f0a957f`

1. **Retroactive Unit Identity for Offline Replay (`protocol.py`):** Frozen `ASSIGNMENT.json` specs and `.workpack.json` files do not carry a `unit_id` field. Window unit-isolation will check `spec.get("unit_id")` and fall back to `re.search(r"_(\d{6})_p\d+_", workpack_id)` so character-isolation works identically on already-frozen jobs (including the 710-entry offline replay target `20261220T225616Z_5b34fe40ef3d/w01`).
2. **Idempotent Replay on the Final Batch (`first_pending is None`):** Legacy `_read_counts_cache` was bypassed when `first_pending is None`. `step` will check `.worker.counts.json` `last_batch` *before* rejecting "no pending entries", so retrying the final `_out.json` after a timeout returns `["ok", {"confirmed": N, "held": H, "already_saved": N}]` + `["status", ...]` cleanly (and still fails closed on conflicting payloads).
3. **Character-Boundary Cohesive Slicing (`auto_flow.py`):** Passing `limit=300` alone to `split_workpacks()` can slice a 4th character at entries 256..300. After `verify_generation()`, `auto_start` will select packs character-group by character-group: take the first character unconditionally (splitting only if one character alone exceeds 300), stop once `picked >= 250`, and only admit another character if `picked + char_entries <= 300`.
4. **3 Legacy `PROMPT.txt` Assertions in Existing Tests:** Updating `agent_job.prompt()` to v2 (`batch` / `step _out.json`, relative `cwd`, unified schema, `--dispatch-id`) affects:
   - `tests/test_m_ops_01_dispatch_collect.py` (L650–658, L865–866)
   - `tests/test_unified_click_and_apply.py` (L500)
   *(Zero tests assert `agent_preset == "precision"`; all safety defaults in `config/default_config.json` stay untouched.)*

---

## 2. Target File Plan

| File | Planned Change |
| --- | --- |
| `src/mimi/ops/protocol.py` | Add deterministic multi-pack turn window builder (`60e/3500c/12KB` ord, `12e/2500c/12KB` skill, `60` glossary, `pack_type` + `speaker_guidance` + unit-boundary isolation, sub-pack entry slicing), JSONL renderer (`batch`, `glossary`, `speaker`, `section` hoisting `(table, field, strip_nl)`, intra-window `context_only` suppression, compact skill `act` stripping duplicate `actions[].jp`), strict numbered JSON map parser + fused `step` (full per-entry + per-pack/window collapse + `.NET` self-audit, atomic fail, `.worker.counts.json` `last_batch` idempotency), `batch`/`step` CLI verbs (`--json` supported), updated `AGENT_RULES` / `SKILL_AGENT_RULES` / `MIXED_AGENT_RULES`. Legacy `next`/`save`/`next-pack`/`save-pack`/`responses` preserved 100%. |
| `src/mimi/ops/agent_job.py` | Concise deduplicated v2 `prompt()` with `cd <job_dir>`, `py -3.12 worker.py batch` / `step _out.json`, unified reply schema, targeted `_out.json` edit-on-error retry, and `"<project_root>\mimi.bat" auto-collect-apply --dispatch-id <run_id>`. |
| `src/mimi/ops/dashboard.py` | Verify Agent card uses updated `agent_job.prompt()` seamlessly (no breaking UI changes). |
| `config/default_config.json` & `src/mimi/config.py` | Set `ops.agent_preset = "standard"` (`50 / 4,500 / 60`). Keep `glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`, GitHub/ZIP presets untouched. |
| `src/mimi/skill/workflow.py` | Keep `SKILL_PACK_DEFAULT_SIZE = 8`, add `AGENT_SKILL_PACK_SIZE = 12`, add optional `max_entries: int | None = None` and `absorb_tail: bool = False` (`<= 2` items within `+2` entries / `+25%` JP chars slack & same shared-vs-unit kind). |
| `src/mimi/ops/auto_flow.py` | Entry-based automatic Agent scheduling (`250` soft / `300` hard ordinary entries at character boundaries, paired with `<= 24` character-owned skills without unrelated backfill, or `<= 36` for `--only skill` / 0 ordinary pending; Agent uses `pack_size=12, absorb_tail=True`). Add `dispatch_id: str | None = None` fail-closed guard to `auto_collect_apply()`. |
| `src/mimi/cli.py` | Add optional `--dispatch-id` flag to `auto-collect-apply` and forward to `auto_collect_apply()`. |
| `src/mimi/ops/wizard.py` | Pass `pack_types` consistently to `agent_job.prompt()` (inherits `agent_preset = "standard"` automatically). |

---

## 3. Coding Gate & Handoff

- **Coding Gate:** `py -3.12 -m py_compile` on all modified modules; stop immediately after coding.
- **Chores Agent Verification Queue:**
  1. 710-entry offline deterministic replay on a disposable copy of `D:\Mimi\jobs\20261220T225616Z_5b34fe40ef3d\w01` (verify window count, wire bytes, `<= 12 KB` stdout, and 100% `agent_job.observe()` checkpoint parity).
  2. Real CLI checks (`auto-start --mode agent --no-open`, `auto-collect-apply --dispatch-id <wrong>` fail-closed).
  3. `py -3.12 -m ruff check --no-cache src tests` & `PYTHONUTF8=1 py -3.12 -m pytest -q` (plus v2 test coverage & updating the 3 legacy prompt assertions if deferred).
