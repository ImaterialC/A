# Mimi — Lead Context Handover (RT-04 & M-GCV3-02-PRE Complete -> RT-05 Verification & Integration Gate)

Date: 2026-12-19
From: Mimi Lead Project AI
To: Next Mimi Lead Project AI
Topic: Rotate Lead session after merging PR #10 (RT-04) and PR #11 (M-GCV3-02-PRE) and completing M-GCV3-02B (RT-05) core implementation; resume at RT-05 Chores verification, exact-head Lead audit, PR #12 integration, and M-GCV3-02C (RT-06)

Resume as Lead Project AI / Lead Web AI for `ImaterialC/Leave-it-to-Mimi`. Reconcile latest GitHub state directly via GitHub MCP and advance immediately from the active **M-GCV3-02B (RT-05)** verification/integration gate. Do NOT repeat completed planning, implementation, verification, or publication for M-GCV3-01, M-GCV3-02A (RT-04), or M-GCV3-02-PRE.

## Working Contract & Operating Rules

- Discuss with owner in **Indonesian**; code, technical docs, PRs, reviews, and Agent prompts in **English**.
- Prefer direct GitHub MCP reads/writes. `ImaterialC/A` (`D:\A`) is the shared coordination mailbox (`Mimi/Plans/`, `Comms/`, `Reports/`, `Reviews/`, `Handovers/`). Never make the owner manually carry report text between sessions.
- **Repository-scoped Git permissions:**
  - `ImaterialC/A`: commit/push requested reports, reviews, handovers, and coordination docs only (preserve any unrelated untracked local files in `D:\A`).
  - `ImaterialC/Leave-it-to-Mimi`: **Owner standing efficiency directive (2026-12-19):** do NOT waste turns asking redundant PR/merge permission once all Hard Gates pass on an exact verified head for a non-destructive slice—open PR, run exact-head Lead source audit, squash-merge with pinned `expectedHeadSha`, post Issue #5 + `ImaterialC/A` checkpoint, and advance immediately to the next planned slice. Still require explicit owner authorization before any schema version bump, destructive migration, or production v3 release/apply.
  - Never issue a blanket "no commit/push" when requiring an Agent to publish a report to `ImaterialC/A`.
- **Quota-first `$0` external LLM API hierarchy (`task-delegator` + `agent-delegator`):**
  - Tier 1 (Lead Web AI): self-audit, exact-head source audits, autonomous remote coordination/PR/merge when Hard Gates pass.
  - Tier 2 (Other Web AI / GPT sandbox): independent critique or adversarial testing when warranted.
  - Tier 3 (Chores Agent): bounded local verification (`pytest`, `ruff --no-cache`, read-only native Windows MasterDB checks), mechanical fixes, and conditional branch push (only when all checks pass 100%).
  - Tier 4 (Smart Agent): critical local core logic only; read-only `Plan` mode uses strict Pre-Plan Minimalism (Goal + Pointers only); execution obeys strict **stop-after-coding** (`py_compile` only + explicit Remaining Tests handoff).
- **Agent prompt format:** Always place the decision header (`Agent`, `Mode`, `Sesi`, `Catatan`) OUTSIDE one zero-cosmetic English fenced block.
- **Field caveats:**
  - Never set `RUFF_NO_CACHE=1` (installed Ruff rejects `'1'`; use `--no-cache` CLI flag and unset `RUFF_NO_CACHE`).
  - Always set `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`, and `MIMI_REPORTS_DIR=<tmp_reports_dir>` on disposable native runs.
  - Scope zero-sidecar checks to MasterDB only (`mimi.db` legitimately uses WAL mode).
  - Pre-existing untracked `D:\Leave-it-to-Mimi\Leave-it-to-Mimi.zip` may exist locally—always preserve it untouched and never stage/commit it.
  - Never claim green CI (`ImaterialC/Leave-it-to-Mimi` has `0` configured check runs).
  - Repo hygiene test (`tests/test_phase6_regressions.py::test_removed_paid_runner_references_are_absent`) forbids literal substring `_legacy` anywhere in `src/`, `tests/`, `config/`, `README.md`, or `mimi.bat`.

## Authoritative References & Locked Invariants

- **Target repo:** `ImaterialC/Leave-it-to-Mimi` (local `D:\Leave-it-to-Mimi`). Coordination issue: `ImaterialC/Leave-it-to-Mimi#5` (latest checkpoint comment `7866065682`).
- **Current `main`:** **`b019677323e2e5efa4d103ea4a2a92cf0f74c55f`** (`0` open PRs).
- **Upstream pinned contract (reference only, no upstream changes/imports/vendoring):** `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (local `C:\[Gacha]\PriconneRe-TL`, Design Lock `#113`, `docs/glossary/CONTRACT.md` rev 1, `glossary.json` SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`, `conformance_vectors.json` SHA-256 `589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec`).
- **Native read-only MasterDB:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (game version `10071800`, SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`). Strictly read-only (`mode=ro&immutable=1`, `PRAGMA query_only = ON`, `PRAGMA trusted_schema = OFF`); NEVER pass as `--workspace-db`.
- **Hard invariants:** Python 3.12 stdlib-only; `$0` external LLM API budget; `SCHEMA_VERSION = "2"` unchanged (`schema.sql` untouched); explicit `v2` default / `v3-safe-external-1` opt-in; no placeholder masking engine (unmasked workpacks only); no `voice_summary` or speaker projection in v3; `skill_action_regex` default off; `undo` independent of glossary state/profile.
- **Independent sandbox review & triage (`ImaterialC/A@4f757e1e` & `9c66628d`):**
  - Confirmed RT-04 solid on real data and surfaced 12 P0/P1 legacy pipeline defects.
  - 7 standalone foundation fixes landed in `M-GCV3-02-PRE` (PR #11).
  - 4 workpack/import/pipeline fixes (`P0 #2`, `P0 #3`, `P1 #8`, `P1 #10` split side) are addressed in **RT-05**.
  - Remaining triaged items belong to **RT-06** (`P2` tag nesting in `validator.py` alongside Gate 5 `AvoidRule` + raw RHS `XU003`) and **RT-07** (`P1 #6` interrupted multi-file apply `IN_PROGRESS` crash recovery, `P1 #9` staged-delete & `still_shadowed_by_unmanaged` simulator parity, `P1 #10` 364 shared-key v3 export safety).

## Completed Milestones (Do NOT Repeat)

1. **M-GCV3-01 (Safe Core Adapter — 100% COMPLETE):**
   - **01A** (`glossary_v3.py`): PR #6 merged (`75280fe6`).
   - **01B / RT-01** (`glossary_v3_display.py`): PR #7 merged (`cad1f207`).
   - **01C / RT-02** (profiles, fail-closed dispatch, `glossary_v3_coverage.py`, ASCII JSON fallback): PR #8 merged (`8fddf2de`).
   - **01D / RT-03** (`glossary_v3_candidates.py`, v3 extraction graph, 2-class secondary override applicability, cross-profile workspace guard): PR #9 merged (`e2f54eb3`).
2. **M-GCV3-02A (RT-04 — COMPLETE):**
   - Isolated unmasked Contract Rev 1 matcher (`glossary_v3_matcher.py`, 62/62 explicit schema contexts, per-entry `AvoidRule`), pre-dedup occurrence preparation & bounded 1-based re-batching eliminating silent 60-term truncation (`v3_batching.py`), additive `SplitConfig.max_terms_per_batch=60`.
   - PR #10 squash-merged (`69968bdb7fa267c446ae978964dd403991f38f73`); Lead audit `ImaterialC/A@f4703b94`, checkpoint `ImaterialC/A@9cd01522`.
3. **M-GCV3-02-PRE (Core Pipeline Safety Hardening — COMPLETE):**
   - 7 standalone safety/portability fixes: workspace/source alias guard (`readonly.py`, `cli.py`), non-empty WAL snapshot refusal (`readonly.py`), fail-closed malformed `provenance_json` (`glossary_sync.py`), full write-set apply preflight (`exporter.py`), undo containment/backup/orphan preflight (`archiver.py`), strict UTF-8 duplicate retirement (`archiver.py`, `exporter.py`), forward-slash `default_config.json` & honest `verify_dotnet_regex` missing-PowerShell reporting (`codec.py`).
   - PR #11 squash-merged (`b019677323e2e5efa4d103ea4a2a92cf0f74c55f`); verified 231 full pytest + Ruff + native Windows MasterDB smoke (`ImaterialC/A@c8db3693`); Lead audit `ImaterialC/A@383c9e1b`, checkpoint `ImaterialC/A@a19bef01`.

## Active Work In Progress: M-GCV3-02B (RT-05)

- **Plan (Rev 2):** `ImaterialC/A@873ee259` (`Mimi/Plans/2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md`), Lead Rev 1 review `ImaterialC/A@8d6dc210`.
- **Core Implementation Report:** `ImaterialC/A@33c743ef` (`Mimi/Reports/2026-12-19_M-GCV3-02B_RT05_Core_Implementation.md`).
- **Local branch:** `feat/m-gcv3-02b-rt05-workpack-binding` branched from `origin/main@b019677323e2e5efa4d103ea4a2a92cf0f74c55f` (16 files: 14 modified + 2 new `src/mimi/workpack/binding.py` and `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py`; `py_compile` passed).
- **Untouched boundaries expected:** `schema.sql` (`SCHEMA_VERSION = "2"`), M-GCV3-01A..01D modules, RT-04 modules (`glossary_v3_matcher.py`, `v3_batching.py`), and `src/mimi/xuat/*`.
- **CLI profile boundary in RT-05:** `validate-glossary`, `extract`, `split`, and `env-init` enabled for `v3-safe-external-1` (with strictly read-only pre-`WorkspaceStore` snapshot verification and DB-write-free `v3 env-init`); remaining **11 downstream CLI commands** (`index-tl`, `sync-edits`, `seed`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`) and direct `run_full_pipeline`/`run_finish_pipeline` remain **HELD (`exit 4`)** pending RT-06/RT-07.
- **Dispatched Chores Task:** Full RT-05 verification (targeted pytest, full pytest, Ruff `--no-cache`, native Windows read-only MasterDB smoke `extract -> env-init -> split --category Character --limit 20` + 11-command exit-4 hold, capturing exact 16-file SHA-256 ledger) + conditional commit & push of ONLY the 16 verified files to `origin/feat/m-gcv3-02b-rt05-workpack-binding` if all checks pass 100%, publishing `Mimi/Reports/2026-12-19_M-GCV3-02B_RT05_Verification_And_Publish.md` to `ImaterialC/A`.

## Immediate Next Actions for New Lead

1. Reconcile `ImaterialC/A` (`Mimi/Reports/2026-12-19_M-GCV3-02B_RT05_Verification_And_Publish.md`) and `ImaterialC/Leave-it-to-Mimi` (`feat/m-gcv3-02b-rt05-workpack-binding`).
2. If Chores reported any failure, triage root cause (Chores for test-only mechanical fix; Smart Agent focused repair for core `src/` defect) without repeating passing gates unnecessarily.
3. Once RT-05 verification is 100% PASS and pushed: perform **Lead exact-head source audit** directly via GitHub MCP (confirming zero edits to `schema.sql`, `01A..01D`, `RT-04`, `src/mimi/xuat/*`, and untouched `Leave-it-to-Mimi.zip`), publish audit to `ImaterialC/A/Mimi/Reviews/`, open **PR #12**, squash-merge with pinned `expectedHeadSha` under the owner's standing efficiency directive, and post Issue #5 + `ImaterialC/A` integration checkpoint.
4. Immediately launch read-only Smart Agent `Plan` (Goal + Pointers only) for **M-GCV3-02C (RT-06)**: Gate 5 (`error`/`warning`/`advisory`/`none` using RT-04 per-entry `AvoidRule` + receipt-bound warning review), raw XUnity RHS scan (`TL_NOTE_LEAK` + exact default-flag `XU003`), and `P2` tag nesting in `validator.py` reused across `import`/`seed`/`sync-edits`/`approve`/`audit`/`export`.
5. Follow with **M-GCV3-02D (RT-07)** (shared-key groups before filtering, export planner/retirement safety, `P1 #6` interrupted-apply recovery, `P1 #9` staged-delete/simulator parity), then **M-GCV3-03 (RT-08)** disposable pilot and separate production release gate.
