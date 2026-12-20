# M-OPS-01 R3 Phase 5 Verification Report

- **Status:** **PASS — COMMITTED & PUSHED** to feature branch `feat/m-ops-01-dispatch-collect`
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Base HEAD:** `ed40c743db11d985208a7047c84bce8f3ed1e9c6` (`main`, untouched)
- **Pushed branch:** `origin/feat/m-ops-01-dispatch-collect`
- **Commit SHA:** `9891aceb9b76b8633885bae9ffa4452e659d40e8`
- **Tree SHA:** `72d0dc31a3b66310fea3d2336681c5c9a24d1e59`
- **Authoritative inputs:**
  - `Mimi/Handovers/2026-12-20_M-OPS-01_R3_Implementation_Handover.md` (`b8f1be40`)
  - `Mimi/Plans/2026-12-20_M-OPS-01_Implementation_PlanR3.md` (`d62b6a64`)
  - `Mimi/Plans/2026-12-20_M-OPS-01_Implementation_PlanR2.md` (`82333790`)

---

## Fixes Applied Before Final Verification

The initial verification pass halted on 3 blocking defects and 11 Ruff errors. On owner approval, all defects were fixed in one clean pass:

1. **Repo owner typo (`ImmaterialC` → `ImaterialC`)** fixed across 7 occurrences:
   - `src/mimi/ops/github.py` (`REPO = "ImaterialC/Mimi"`, PR head query `f"ImaterialC:{branch}"`)
   - `src/mimi/ops/dashboard.py` (all 5 URLs/checks in tree link, PR link, API base URL, `full_name` guard, and PR head query)
2. **`mimi.bat` exit-code propagation bug** fixed by replacing the parenthesized `if not "%~1"=="" (...)` block (where `%ERRORLEVEL%` expanded at parse time to `0`) with `if not "%~1"=="" goto run_cli` / `:run_cli`.
3. **Regression conflict (`_legacy` substring)** resolved by renaming `guard_legacy` → `guard_active_dispatch` in `src/mimi/ops/wizard.py` and `src/mimi/cli.py`, restoring `test_removed_paid_runner_references_are_absent` to green.
4. **Ruff errors** resolved (`_attempt` for `B007` in `src/mimi/ops/github.py:190`, plus auto-fix for `I001` import sorting and `UP017` `datetime.UTC` alias).

---

## Final Verification Results

### Ruff & Regression Suite
- `PYTHONDONTWRITEBYTECODE=1 py -3.12 -m ruff check --no-cache src tests` → **`All checks passed!`** (`0` errors)
- `PYTHONDONTWRITEBYTECODE=1 py -3.12 -m pytest -q -ra` (with `PYTEST_ADDOPTS=-p no:cacheprovider`, isolated `MIMI_REPORTS_DIR`, and gitignored `local_config.json` temporarily moved aside and restored byte-identically with SHA-256 verification) → **`284 passed in 23.39s`** (`0` failed, `0` skipped; includes 276 existing regression tests + 8 new Phase 5 tests).

### Real-Program CLI & Launcher Probes (Disposable `<tmp_dir>`)
- **Invariants:** `SCHEMA_VERSION == "2"`, `config/default_config.json` pins `glossary_profile == "v2"` and `ops.pilot_verified_modes == []`.
- **Golden binding parity:** `src/mimi/workpack/binding.py` is byte-identical to `ed40c743`.
- **`mimi.bat` from spaced directory (`dir with spaces`):** `--help` returns `0`, `nonexistent-subcmd` propagates `2`, `dispatch --status` (no active dispatch) propagates `5`.
- **Read-only guards:** `dispatch --status` and `collect --dry-run` leave `mimi.db` SHA-256 untouched.
- **ZIP round-trip (2 workers):** `dispatch --mode zip --reuse --synthetic --packs-per-worker 1` -> `worker_01.zip` & `worker_02.zip` -> `check_bundle.py responses responses --out ...` (also verified rejection of trailing outer whitespace) -> incremental `collect` commits pack 1 as `DRAFT` (`promote_clean=False`) and removes archive from `inbox/` only after commit -> repeat `collect` is idempotent (`committed: false`, `0` new packs) -> `dispatch --review` returns source/EN/linked group -> `approve --entry-id <id> --include-draft` approves exactly 1 ID -> `dispatch --status` reports `approved: 1, drafts: 1` without replay -> `export --stage` is blocked (`OPS_BLOCKED`, exit `5`) on synthetic workspace -> worker 2 collected cleanly.
- **Agent job flow:** `dispatch --mode agent --reuse --synthetic` -> `worker.py next` / `save` via JSON stdin -> hold entry 1 -> repeat hold (`already_saved: true`) -> finish remaining entries -> pass ends with `Needs clarification` -> independent `collect` commits complete pack 2 (`rc=5`, `committed: true`, `new_packs: [pack 2]`, `pending: [pack 1]`) -> `dispatch --reopen-hold <id>` -> finish entry 1 -> `Ready for collection` -> final `collect` commits pack 1 (`rc=0`).
- **Cleanup:** Disposable probe and pytest temp dirs deleted cleanly.

### Added Phase 5 Assets
- `tests/test_m_ops_01_dispatch_collect.py` (8 lean tests: default/schema/repo-owner pins, capacity boundaries & oversized pack, privacy projection, binding reconstruction vs tampered JP, ZIP archive safety, full ZIP round-trip + review/approve + dashboard CSP/in-memory token, full Agent protocol, mocked GitHub board enrollment/redirect/allowlist/HTTP-error handling).
- `docs/USAGE_GUIDE.md` — added concise **Section 5: Multi-Mode Dispatch & Collection (M-OPS-01)** runbook (`D`/`P`/`C` shortcuts, ZIP, Agent, and private GitHub board workflows, review/approval, keeping `ops.pilot_verified_modes` empty).

---

## Commit Diff Summary (`ed40c743..9891ace`)

```text
 config/default_config.json              |   8 +
 docs/USAGE_GUIDE.md                     |  32 ++-
 mimi.bat                                |  30 ++-
 src/mimi/cli.py                         |  45 +++-
 src/mimi/config.py                      |  22 ++
 src/mimi/ops/__init__.py                |   1 +
 src/mimi/ops/agent_job.py               | 120 ++++++++++
 src/mimi/ops/capacity.py                |  46 ++++
 src/mimi/ops/collector.py               | 191 +++++++++++++++
 src/mimi/ops/dashboard.py               | 215 +++++++++++++++++
 src/mimi/ops/github.py                  | 404 ++++++++++++++++++++++++++++++++
 src/mimi/ops/manifest.py                | 361 ++++++++++++++++++++++++++++
 src/mimi/ops/protocol.py                | 329 ++++++++++++++++++++++++++
 src/mimi/ops/wizard.py                  | 367 +++++++++++++++++++++++++++++
 src/mimi/ops/zip_bundle.py              | 189 +++++++++++++++
 src/mimi/workpack/importer.py           |  58 ++++-
 src/mimi/workpack/splitter.py           |  89 ++++---
 tests/test_m_ops_01_dispatch_collect.py | 389 ++++++++++++++++++++++++++++++
 18 files changed, 2853 insertions(+), 43 deletions(-)
```

Preserved untouched & unstaged: `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `local_config.json` (SHA-256 unchanged). No commits to `main`, no PR opened, no merge, and zero writes to `C:\[Gacha]\PriconneRe-TL` or `ImaterialC/Mimi`.

---

## Explicitly UNVERIFIED (Pending Live Pilots)

- Live Codex and Antigravity client folder permissions, helper execution, and session interruption/resume behavior.
- Live browser manual QA of `worker_dashboard.html` (clipboard fallback, stale states, opt-in GitHub read-only refresh, token disposal).
- Live `ImaterialC/Mimi` private worker board pilot (enrollment, publication, maintainer merge, and correction PR flow).
- `ops.pilot_verified_modes` remains `[]` until each mode completes its isolated live pilot.
