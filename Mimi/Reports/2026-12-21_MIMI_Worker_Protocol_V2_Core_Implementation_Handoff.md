# Mimi Worker Protocol v2 — Core Implementation Handoff

- **Date:** 2026-12-21
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `f0a957f544bb585c0795dff646df0f7158cd7a93`
- **Approved Plan:** https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md
- **Tempered Blueprint:** https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-21_MIMI_Worker_Protocol_V2_Tempered_Implementation_Plan.md
- **Verification Performed:** `py -3.12 -m py_compile` on all 7 modified Python modules + JSON parse check on `config/default_config.json` (PASS). All runtime tests, `ruff`, and offline replay verification are **unverified** and deferred to Chores Agent per hard-stop rules.

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- `src/mimi/ops/protocol.py`:
  - Added Worker Protocol v2 commands `batch` (`--json` optional) and `step` (positional file, `--file`, or `-`/stdin; `--json` optional), keeping legacy `next`, `save`, `next-pack`, `save-pack`, and `responses` intact.
  - Added deterministic multi-pack turn windowing (`_build_turn_window`, `_pack_unit_key` with `_(\d{6})_p\d+_` fallback for retroactive jobs): `60e / 3,500c / 12,000B` ordinary, `12e / 2,500c / 12,000B` skill_effects, `60` merged glossary cap, `pack_type` + `speaker_guidance` + per-character unit isolation, and clean entry-boundary slicing for oversized single packs.
  - Added compact JSON Lines renderer (`_render_window_lines`, `_jsonl_dumps`, `_section_defaults`, `_compact_ordinary_row`, `_compact_skill_row`, `_compact_glossary_tuple`, `_merge_window_glossary`): section-level `(table, field, strip_nl)` hoisting, intra-window `context_only` suppression, merged glossary lines, and compact skill `act` (dropping redundant `actions[].jp` already in `jp_popup`).
  - Added fused `_step_agent` + `_validate_slot_map`: strict numbered JSON map (`{"batch":"<8-hex>","t":{...},"hold":{...}}`), canonical slot key checks, full per-entry `check_checkpoint` against owning pack bindings/glossary/newline rules, per-pack + window-wide `detect_batch_collapse`, single-batch `_verify_skill_dotnet_cases` with `item #i (<short_id>)` attribution, atomic batch failure (exit 5, zero writes), and `.worker.counts.json` `last_batch` idempotent replay (including on the final batch when `first_pending is None`) + conflict rejection.
  - Updated `AGENT_RULES`, `SKILL_AGENT_RULES`, `MIXED_AGENT_RULES` (and split `SKILL_GUIDE_CORE` from `SKILL_GUIDE`) for v2 while keeping ZIP/GitHub `RULES` / `SKILL_RULES` / `MIXED_RULES` unchanged.
- `src/mimi/ops/agent_job.py`:
  - Updated `prompt()` to concise v2 workflow (`cd <job_dir>`, `py -3.12 worker.py batch` / `step _out.json`, unified JSON map schema, targeted `_out.json` edit-on-error retry, and final `"<project_root>\mimi.bat" auto-collect-apply --dispatch-id <run_id>`).
- `src/mimi/ops/wizard.py`:
  - Passed `pack_types` consistently into `agent_job.prompt()`.
- `config/default_config.json` & `src/mimi/config.py`:
  - Set `ops.agent_preset = "standard"` (`50 / 4,500 / 60`). All safety defaults (`glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`, `github_preset = "standard"`, `zip_preset = "bulk-zip"`) unchanged.
- `src/mimi/skill/workflow.py`:
  - Added `AGENT_SKILL_PACK_SIZE = 12` (keeping `SKILL_PACK_DEFAULT_SIZE = 8`), plus `max_entries: int | None = None` and `absorb_tail: bool = False` (`<= 2` items within `+2` entries / `+25%` JP chars slack & same shared-vs-unit kind) in `build_skill_workpacks()`.
- `src/mimi/ops/auto_flow.py`:
  - Added `_select_agent_ordinary_packs()` and entry-based automatic Agent scheduling in `auto_start()` (`250` soft / `300` hard ordinary entries at character boundaries, paired with `<= 24` character-owned skills without unrelated backfill, or `<= 36` for `--only skill` / 0 ordinary pending; Agent skill packs use `pack_size=12, absorb_tail=True`; explicit `--max-packs`, `ops.auto_batch_packs["agent"]`, ZIP, and GitHub preserved).
  - Added fail-closed `dispatch_id: str | None = None` guard to `auto_collect_apply()`.
- `src/mimi/cli.py`:
  - Added `--dispatch-id` option to `auto-collect-apply` and wired it to `auto_collect_apply()`.

### Test Focus
1. **710-Entry Offline Deterministic Replay Smoke (first priority):** Disposable copy of `D:\Mimi\jobs\20261220T225616Z_5b34fe40ef3d\w01` with new `worker.py` replaying all 710 saved answers via `batch` → `step _out.json`. Verify window count (~19–20 vs 55), max single-turn stdout `<= 12,000 B`, input/output byte reduction (>50%), and 100% `agent_job.observe()` checkpoint parity with original v1 results.
2. **Real-Program CLI Checks:**
   - `mimi auto-start --mode agent --no-open` verifies 50/12 sizing, 250/300 character-boundary ordinary selection + `<= 24` paired skills (no unrelated backfill), and v2 `PROMPT.txt` with `--dispatch-id`.
   - `mimi auto-collect-apply --dispatch-id wrong_id` fails closed with zero DB/export mutation.
3. **Protocol v2 Edge Cases:**
   - JSONL escaping (`\n`, quotes, backslashes, `\u2028`/`\u2029`), section hoisting (`table`, `field`, `strip_nl`), intra-window `context_only` suppression, and skill `act` stripping duplicate `actions[].jp`.
   - Strict reply validation: duplicate JSON keys, non-canonical slot keys (`"01"`), missing/extra slots, overlapping `t`/`hold`, stale `batch` token, atomic zero-write failure with `item #i (<short_id>)` errors.
   - Idempotent replay on mid-job AND final batch (`first_pending is None`) vs. conflicting payload rejection; `reopen-hold` cache invalidation and re-entry.
   - Multi-pack window `detect_batch_collapse` (per-pack + window-wide) and single-batch `.NET` skill regex verification.
   - Legacy `next`/`save`/`next-pack`/`save-pack`/`responses` and ZIP/GitHub modes unchanged.

### Remaining Chores
- Update 3 existing legacy `PROMPT.txt` string assertions in `tests/test_m_ops_01_dispatch_collect.py` (L650–658, L865–866) and `tests/test_unified_click_and_apply.py` (L498–501) to match v2 `PROMPT.txt`.
- Add lean unit/integration tests for Worker Protocol v2, Agent 50/12 + tail absorption, 250/300 & 24/36 entry scheduling, and `auto-collect-apply --dispatch-id`.
- Run `py -3.12 -m ruff check --no-cache src tests` and `PYTHONUTF8=1 py -3.12 -m pytest -q`.
- Commit & push verified changes in `ImaterialC/Leave-it-to-Mimi` and publish verification report to `ImaterialC/A`.
