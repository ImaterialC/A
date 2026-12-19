# Mimi — Lead Context Handover (RT-05 & RT-06 Complete -> M-GCV3-02D / RT-07 Start)

- **Date:** 2026-12-20
- **From:** Mimi Lead Project AI
- **To:** Next Mimi Lead Project AI
- **Topic:** Rotate to a clean Lead session after merging PR #12 (M-GCV3-02B / RT-05) and PR #13 (M-GCV3-02C / RT-06); immediately launch **M-GCV3-02D (RT-07)** planning and finish M-GCV3-02.

Resume as Lead Project AI / Lead Web AI for `ImaterialC/Leave-it-to-Mimi`. Reconcile live GitHub state directly via GitHub MCP (`main@08f16899ad681ca18bef1316a548a7f4845e8ce1`) and start **M-GCV3-02D (RT-07)** immediately. Do NOT repeat completed planning, coding, verification, or integration for M-GCV3-01, RT-04, M-GCV3-02-PRE, RT-05, or RT-06.

---

## 1. Working Contract & Operating Rules (Updated 2026-12-19/20)

- **Language:** Discuss with owner in **Indonesian**; code, technical docs, PRs, reviews, and Agent prompts in **English**.
- **Shared Mailbox (`@web-ai`):** `ImaterialC/A` (`D:\A`) is the coordination mailbox (`Mimi/Plans/`, `Comms/`, `Reports/`, `Reviews/`, `Handovers/`). Read pinned commits and commit Lead audits/reviews/checkpoints/handovers directly via GitHub MCP.
- **Repository-Scoped Git Permissions:**
  - `ImaterialC/A`: commit/push requested reports, reviews, handovers, and coordination docs only (preserve unrelated untracked files in local `D:\A`).
  - `ImaterialC/Leave-it-to-Mimi`: **Owner standing efficiency directive (2026-12-19):** do NOT waste turns asking redundant PR/merge permission once all Hard Gates pass on an exact verified head for a non-destructive slice—open PR, run exact-head Lead source audit, squash-merge with pinned `expectedHeadSha`, post Issue #5 + `ImaterialC/A` checkpoint, and advance immediately to the next planned slice. Still require explicit owner authorization for any schema version bump, destructive migration, or production v3 activation/apply to real `PriconneRe-TL`.
  - Never issue a blanket "no commit/push" when requiring an Agent to publish a report to `ImaterialC/A`.
- **Quota-First `$0` External LLM API Hierarchy & Real-Program-First Policy (`@task-delegator` + `@agent-delegator`):**
  - **Actual Program > Test Scripts:** Prioritize real-program runtime verification (native MasterDB + live read-only `PriconneRe-TL`) over bloated synthetic test harnesses. Enforce the **1-Strike Test-Churn Breaker**—never burn multiple turns patching brittle synthetic tests; fix actual program bugs or simplify/delete brittle tests.
  - **Senior-AI Peer Respect (Anti-Dictator Rule for Smart Agent):** Treat Smart Agent as a Senior AI peer, NEVER a junior typist. State goals, pointers, and concrete risks/outcomes—never line-by-line code prescriptions or authoritarian *"Apply ONLY..."* commands. Always include explicit room for **opinions, suggestions, alternative approaches, pushback, and criticisms** in `Plan`, `Plan Revision`, and `Execution` prompts.
  - **Strict Pre-Plan Minimalism (`Plan` is read-only):** Initial `Plan` prompt contains ONLY **Goal + Pointers + open invitation for opinions/suggestions/criticisms** (no upfront boundary walls or pre-baked architecture).
  - **Smart Agent Stop-After-Coding:** Core logic only, stop after `py_compile` + concise handoff; keep any tests lean (reusing `tests/conftest.py`'s `v3_glossary_factory`).
  - **Chores Agent Single-Pass Mechanical Autonomy:** Real-program smoke first, then lean tests/Ruff/pytest, plus single-pass authority for trivial lint nits (`F401`/`I001`/`B007`, LF normalization) and conditional branch push when all gates pass 100%. Escalate to Smart Agent ONLY on genuine production-logic bugs in `src/`.
  - **Decision Header:** Always place `**Agent:** ... | **Mode:** ... | **Sesi:** ...` + `**Catatan:** ...` OUTSIDE one zero-cosmetic English fenced block.
  - **Handover Discipline (`@context-handover`):** Commit full handovers directly to `ImaterialC/A` and output ONLY a minimal file-linked resume prompt.

---

## 2. Authoritative References, Current State & Field Caveats

- **Target repo:** `https://github.com/ImaterialC/Leave-it-to-Mimi` (local `D:\Leave-it-to-Mimi`), coordination issue `#5`.
- **Current `main`:** **`08f16899ad681ca18bef1316a548a7f4845e8ce1`** (`0` open PRs; `0` configured CI check runs—never claim green CI).
- **Pinned upstream reference (read-only; no upstream edits/imports/vendoring):**
  - `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (local `C:\[Gacha]\PriconneRe-TL`, Design Lock `#113`, `docs/glossary/CONTRACT.md` rev 1, `glossary.json` SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`, `conformance_vectors.json` SHA-256 `589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec`).
  - Live read-only corpus path: `C:\[Gacha]\PriconneRe-TL` (NEVER write inside it during smoke checks).
- **Native read-only MasterDB:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (game version `10071800`, SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`; strictly read-only, NEVER pass as `--workspace-db`).
- **Hard invariants:** Python 3.12 stdlib-only; `$0` external LLM API budget; `SCHEMA_VERSION = "2"` (`schema.sql` untouched unless explicitly authorized); explicit `v2` default / `v3-safe-external-1` opt-in; no placeholder masking engine; no `voice_summary` or speaker projection in v3; `skill_action_regex` default off; `undo` independent of glossary state/profile.
- **Field caveats:**
  - Never set `RUFF_NO_CACHE=1` (use `--no-cache` CLI flag and unset `RUFF_NO_CACHE`).
  - Always set `PYTHONDONTWRITEBYTECODE=1`, `PYTEST_ADDOPTS=-p no:cacheprovider`, and isolate `MIMI_REPORTS_DIR=<tmp>` for both `pytest` and native runs so `D:\Leave-it-to-Mimi\reports\` stays untouched.
  - CLI workpack directory override uses `MIMI_WORKPACK_DIR` or `--config <cfg.json>` (`{"workpack_dir": ...}`), NOT `--workpack-dir` (which does not exist).
  - Scope zero-sidecar checks to MasterDB only (`mimi.db` legitimately uses WAL mode).
  - Preserve pre-existing local untracked `D:\Leave-it-to-Mimi\Leave-it-to-Mimi.zip` untouched and unstaged.
  - Repo hygiene test (`tests/test_phase6_regressions.py::test_removed_paid_runner_references_are_absent`) forbids literal substring `_legacy` anywhere in `src/`, `tests/`, `config/`, `README.md`, or `mimi.bat`.
  - Keep `src/mimi/xuat/__init__.py` free of eager `.exporter` imports (caused startup circular import `mimi.db.store -> mimi.xuat.lookup_forms -> mimi.xuat.__init__ -> mimi.xuat.exporter -> mimi.db.store`; import `ExportConflictError` / `ExportValidationError` directly from `mimi.xuat.exporter`).

---

## 3. Completed Milestones (Do NOT Repeat)

1. **M-GCV3-01 (Safe Core Adapter — 100% COMPLETE):**
   - `01A` (`glossary_v3.py`, PR #6 `75280fe6`), `01B / RT-01` (`glossary_v3_display.py`, PR #7 `cad1f207`), `01C / RT-02` (profiles, fail-closed dispatch, `glossary_v3_coverage.py`, Windows cp1252 JSON fallback, PR #8 `8fddf2de`), `01D / RT-03` (`glossary_v3_candidates.py`, v3 extraction graph, 2-class secondary override applicability, cross-profile guard, PR #9 `e2f54eb3`).
2. **M-GCV3-02A (RT-04 — COMPLETE, PR #10 `69968bdb`):**
   - Unmasked per-occurrence matcher (`glossary_v3_matcher.py`, 62/62 explicit contexts, per-entry `AvoidRule`), pre-dedup occurrence prep & bounded 1-based re-batching (`v3_batching.py`, `SplitConfig.max_terms_per_batch=60`).
3. **M-GCV3-02-PRE (Foundation Safety Hardening — COMPLETE, PR #11 `b0196773`):**
   - 7 standalone fixes from sandbox review `ImaterialC/A@4f757e1e` / `9c66628d` (workspace/source alias guard, WAL snapshot refusal, fail-closed `provenance_json`, apply preflight, undo containment/orphan safety, strict UTF-8 duplicate retirement, forward-slash `default_config.json` & honest `verify_dotnet_regex`).
4. **M-GCV3-02B (RT-05 — COMPLETE, PR #12 `ad7151e6`):**
   - Immutable generation-bound workpacks (`binding.py`, `g0001..`), protected `APPROVED`/`origin='human'` guards (`ProtectedTranslationError`), strict anti-drift response importer, non-partial `finish`/`run` gating, `validate` drift/`APPROVED` preservation, and dual-profile `v3-safe-external-1` `split` + DB-write-free `env-init`.
   - Verified: Ruff + 236 pytest (`ImaterialC/A@37af9220`), native MasterDB smoke (`ImaterialC/A@ba7a68d0`), Lead audit (`ImaterialC/A@44425a2b`), checkpoint (`ImaterialC/A@b94be8d0`).
5. **M-GCV3-02C (RT-06 — COMPLETE, PR #13 `08f16899`):**
   - Full `v3` Gate 5 per-entry `AvoidRule` enforcement (`validator.py`), lean drift-detecting warning acknowledgement (`warning_review.py`, `meta['warning_ack:<entry_id>']`, `mimi approve --ack-warnings`, anti-forgery & stale cleanup), shared raw XUnity RHS scanner (`TL_NOTE_LEAK` + exact default-Unicode `XU003`) & source-aware `P2` rich-text tag nesting (`rhs_scanner.py`, incl. live-corpus dual-color NGUI gradients `[RRGGBB,RRGGBB]` & `[rub:...]`), consistent reuse across all 7 pipelines (`ExportValidationError` with 500-row SQLite chunking & `pattern_rule` safety, strict UTF-8 `sync_manual_edits`, DB-write-free `v3 audit` with RO DB context lookup/memo/dedup), and 4 newly unlocked offline `v3` CLI commands (`import`, `validate`, `approve`, `audit`).
   - Verified: Ruff + 260 pytest (28 focused RT-06 cases) + native MasterDB full offline `v3` loop + live read-only `PriconneRe-TL` `v3 audit` (1,818 files / 220,235 entries: 90 `UNBALANCED_TAGS`, 0 `XU003_TOKEN_LEAK`, 5 `TL_NOTE_LEAK`, 1,705 ERROR / 2,276 WARNING / 1 INFO `GLOSSARY_VIOLATION`; `mimi.db` byte-identical) + 7 RT-07 held CLI commands exit 4 (`ImaterialC/A@02d31edf`), Lead audit (`ImaterialC/A@c2e2d49f`), checkpoint (`ImaterialC/A@<checkpoint>`).
   - Current `v3-safe-external-1` CLI boundary: **10 usable** (`validate-glossary`, `extract`, `split`, `env-init`, `import`, `validate`, `approve`, `audit`, `status`, `undo`) vs. **7 held (`exit 4`) for RT-07** (`index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, `finish`).
   - Minor non-blocking housekeeping note from PR #13 audit (`ImaterialC/A@c2e2d49f`): `src/mimi/extract/__init__.py` and `src/mimi/workpack/__init__.py` trimmed older top-level convenience re-exports (`glossary_v3_candidates`, `glossary_v3_matcher`, `binding`, `v3_batching`, `WorkspaceSnapshotInfo`, etc.); all internal code and 260 tests import from submodules directly, so restore optionally during RT-07 only if helpful.

---

## 4. Immediate Next Actions (Start M-GCV3-02D / RT-07)

1. **Launch read-only Smart Agent `Plan` for M-GCV3-02D (RT-07)** (strict Pre-Plan Minimalism: Goal + Pointers + explicit invitation for opinions, suggestions, alternative approaches, and criticisms):
   - **Core scope to design:**
     1. **Shared-key groups before filtering & v3 naming/export safety (`P1 #10`):** Safely resolve the 364 overlapping reserved-name keys (1,111–1,112 reserved name rows colliding with ~6,469 eligible non-name rows in XUAT key space) across `ownership.py`, `seeder.py`, `indexer.py` (`sync_manual_edits` including v3 `GlossaryV3Matcher` / warning-ack wiring deferred from RT-06), and `exporter.py`.
     2. **Export planner / retirement safety & interrupted multi-file apply recovery (`P1 #6`):** Prevent mid-`--apply` crashes from leaving `IN_PROGRESS` manifests without a registered `archive_runs` undo record; provide deterministic recovery/rollback semantics without breaking `undo` glossary-independence.
     3. **Staged-delete & simulator parity (`P1 #9`):** Ensure `--dry-run`, `--stage`, and `effective-map --staged` accurately reflect orphan removals and `still_shadowed_by_unmanaged` load-precedence collisions.
     4. **Unlock the final 7 `v3-safe-external-1` CLI commands** (`index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, `finish`) with strict pre-`WorkspaceStore` read-only snapshot/profile guards while keeping production `v2` default and `SCHEMA_VERSION = "2"` untouched.
   - **Key pointers for RT-07 Plan:**
     - `D:\Leave-it-to-Mimi` (`main@08f16899ad681ca18bef1316a548a7f4845e8ce1`)
     - `C:\[Gacha]\PriconneRe-TL` pinned at `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`
     - `D:\A\Mimi\20261219_sandbox\README.md`, `evidence\observations.txt`, `evidence\share.json` (`P1 #6`, `P1 #9`, `P1 #10`)
     - `D:\A\Mimi\Reviews\2026-12-19_Sandbox_Review_Triage_And_PreHardening_Scope.md` (`ImaterialC/A@9c66628d`)
     - `D:\A\Mimi\Reviews\2026-12-19_M-GCV3-02C_RT06_Plan_Rev2_PreExecution_Audit.md` (`ImaterialC/A@21f1e8f`, notes on `indexer.py` `sync_manual_edits` shared-key fan-out)
     - `D:\A\Mimi\Reviews\2026-12-19_M-GCV3-02C_PR13_Lead_Audit.md` (`ImaterialC/A@c2e2d49f`)
2. **After RT-07 merges (completing M-GCV3-02):** Advance to **M-GCV3-03 (RT-08)** controlled disposable end-to-end pilot (real MasterDB + disposable copy of `PriconneRe-TL` — never real production `PriconneRe-TL`), followed by a separate explicit owner-authorized production release gate.
