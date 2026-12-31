# Stage 4A — PR #12 Final Merge Report

- **Timestamp:** `2026-12-13 06:20 WIB` (`2026-12-12 23:20 UTC`)
- **Repository:** `ImaterialC/Leave-it-to-Mimi`
- **Pull Request:** [#12 — Stage 4A: deterministic validator, batch review, and seeding](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/12) (**MERGED — Squash**)
- **Branch:** `feat/stage4a-validator-batch-review` -> `main`
- **Base SHA:** `9fada85761f9daf843f247c54bc9d78ebe6b0296`
- **Final PR Head SHA:** `8f33b54bb009c161b1c300d8421e89b1cf686815`
- **Squash Merge Commit on `main`:** `326c24a6eb8c837c829058712c5adc6bc95fb2a9`
- **GitHub Actions CI (Exact Head `8f33b54b`):** Run [48944521041](https://github.com/ImaterialC/Leave-it-to-Mimi/actions/runs/48944521041) — `Validate (ubuntu-latest)` PASS, `Validate (windows-latest)` PASS
- **Issue Status:** [#11](https://github.com/ImaterialC/Leave-it-to-Mimi/issues/11) remains **OPEN** for Slice 4B

---

## Final Audit Closure (`8f33b54b`)

Following multi-AI pre-merge audits on `5ce40397` (GPT-6 `APPROVED_FOR_MERGE`, Qwen `APPROVED_FOR_MERGE`, Fresh Gemini catching 4 residual P1s + P2s), commit `8f33b54bb009c161b1c300d8421e89b1cf686815` closed all remaining merge blockers:

1. **P1-1 (`batch_builder.py`):** `create_batches()` catches `(XuatCodecError, ValueError, UnicodeError)` so unencodable keys (`r:`, `//`, `%3D`, `sr:`, `#set`) are skipped with valid v1 `UNENCODABLE_KEY_SKIPPED` warnings instead of aborting batch creation.
2. **P1-2 (`validator.py`):** Removed English digit-ordinal (`1st`/`2nd`/`3rd`/`Nth`) double-decrement on `(Decimal(N), "dimensionless")` so valid cardinal+ordinal skills pass and hallucinated cardinal numbers fail closed.
3. **P1-3 (`db.py`, `cli.py`, `batch_builder.py`, `review.py`):** Added shared `begin_immediate()` normalizing `SQLITE_BUSY`/`SQLITE_LOCKED` to `StateDBBusyError` (**Exit 8**) across all seven Stage 4A write boundaries.
4. **P1-4 (`glossary_matcher.py`):** Fixed `routing_for()` precedence so `routing_rules.json["tables"]` defaults take priority over the global `("*", "*", "*")` catch-all rule (`unit_profile` keeps `"PROFILE"` and custom table budgets are preserved).
5. **Bundled P2 Hardening:** Restricted `repair_prompt.md` regeneration to AI-origin failures, stopped character voice-card leakage into `GLOBAL`/`SHARED` batches, guarded `--clipboard` after `BATCH_ARTIFACT_REPLACE_FAILED`, switched `_cmd_approve` checks to `is not None`, made `"times"` bipartite matching symmetric, added printf placeholder-adjacent units and `%`/`\uff05` on `_JP_MAGNITUDE`, supported quoted `/` in Unity `=value` attributes across `db_text.py`/`tags.py`/`validator.py`, rejected TAB/LF in DB-side TL fingerprint paths (`INVALID_EXTERNAL_REL_PATH`), and synchronized `docs/CLI_CONTRACT.md`.

---

## Deferred to Slice 4B (Keeping Issue #11 Open)

- Conflict-gated XUAT compiler (`mimi compile`) with current `validator_policy_sha256` recheck and parse-back output proof.
- `mimi tl audit` and `mimi override` CLI workflows (`global_key_overrides`).
- `docs/RUNBOOK.md` and curated production glossary/voice-card population (`config/glossary.json` / `config/aliases.json`).
- Minor P3 hardening carry-forwards (projecting `validator_policy_sha256` strictly to gate-affecting keys ahead of 4B output templates, bumping `validator_code_version` before first real production seed, and composing `single_target_omission` + `ordinal_only_mismatch`).
