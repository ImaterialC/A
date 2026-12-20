# M-OPS-01 Agent Pack UX & External Jobs Dir Verification Report

- **Date:** 2026-12-20
- **Base Commit:** `4af4b5257686c7dbc168a7cbd7e2c23489efbfab`
- **Pushed Branch:** `feat/m-ops-01-agent-pack-ux`
- **Feature Commit SHA:** `58aee626f22fdea06b9cf3a2261827613f0e1ab2`
- **Repository:** `ImaterialC/Leave-it-to-Mimi`

---

## 1. Summary of Changes & Streamlined UX
M-OPS-01 successfully streamlines the agent dispatch and collection protocol across `Leave-it-to-Mimi`:
1. **Single-Folder Worker Slot (`w01`):** Agent jobs now project cleanly into a dedicated single folder `w01/` with exact `PROMPT.txt` and clipboard integration containing zero ambiguity.
2. **External `agent_jobs_dir`:** Fully supports isolating agent job directories outside the workspace (e.g. `ops.agent_jobs_dir`) while preserving manifest and receipts in `workspace/dispatch/<run_id>/`.
3. **Pack-Batch Protocol (`next-pack` / `save-pack`):** Standalone `worker.py` supports atomic pack-batch workflows, idempotent retries, and 1-hold policy. Complete packs are collected independently as `DRAFT` while held packs remain pending.
4. **Upfront Active-Dispatch Menu & Untouched `--close`:** Interactive `D` menu provides clear handling for active dispatches and preset adjustments (e.g. switching between `precision` and `standard` when reused packs exceed limits), leaving `--close` behavior untouched.
5. **Documentation Sync:** `docs/USAGE_GUIDE.md` Section 5 updated concisely to reflect the final agent UX.

---

## 2. Verification Results

### A. Ruff & Pytest Suite
- **Ruff Lint Check (`py -3.12 -m ruff check --no-cache src tests`):** Passed with zero warnings or errors.
- **Regression Suite (`py -3.12 -m pytest -q -ra`):** **290 passed in 37.12s** (with `local_config.json` isolated to verify default v2 settings and restored byte-identically with SHA-256 `9c76e218acf85f385743efd9aa83add499e13e077047adfd63f3509c31fd8a08`).
- **Targeted M-OPS-01 Test Suite (`tests/test_m_ops_01_dispatch_collect.py`):** 14 passed successfully.

### B. Real-Program End-to-End Smoke Test
- Dispatched an agent run (`--mode agent --reuse --allow-unverified`) with `ops.agent_jobs_dir` pointing to an external temporary directory outside `workpack_dir`.
- Confirmed single `w01` folder creation under `<tmp_dir>\ext_jobs\<run_id>\w01\`, while `manifest.json`, `out/`, and `state.json` remained correctly tracked in `workspace/dispatch/<run_id>/`.
- Verified `PROMPT.txt` structure containing exact quoted Python commands (`py -3.12 "<job_dir>/worker.py" next-pack` / `save-pack`).
- Executed `worker.py` from a separate CWD: fetched `next-pack`, submitted a mixed batch (translations + 1 hold) via `save-pack`, verified idempotent retry behavior, completed the pack, collected successfully as `DRAFT`, reopened the hold via `dispatch --reopen-hold <id>`, resolved via `next-pack`/`save-pack`, and performed final collection (`exit 0`).
- Confirmed untouched `--close` leaves zero abandoned pack IDs.

---

## 3. Git Diff Stat (`4af4b525..58aee626`)

```
 config/default_config.json              |   1 +
 docs/USAGE_GUIDE.md                     |   6 +-
 src/mimi/config.py                      |  13 +-
 src/mimi/ops/agent_job.py               | 204 ++++++++++++---
 src/mimi/ops/capacity.py                |  12 +
 src/mimi/ops/collector.py               |   5 +-
 src/mimi/ops/dashboard.py               |  12 +-
 src/mimi/ops/manifest.py                |  62 ++++-
 src/mimi/ops/protocol.py                | 213 ++++++++++++----
 src/mimi/ops/wizard.py                  | 415 ++++++++++++++++++++++--------
 tests/test_m_ops_01_dispatch_collect.py | 437 +++++++++++++++++++++++++++++++-
 11 files changed, 1,174 insertions(+), 206 deletions(-)
```

---

## 4. Preservation & Safety Checks
- Untracked files (`Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `local_config.json`) preserved untouched and unstaged.
- `SCHEMA_VERSION == "2"`, `glossary_profile == "v2"` default, `agent_jobs_dir == null` default, `pilot_verified_modes == []` default, and zero `_legacy` literals verified.
- `C:[Gacha]\\PriconneRe-TL`, `master_cdb_derived.db`, and `ImaterialC/Mimi` untouched.
