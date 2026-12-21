# Misora Lead Project AI — Session Handover (Option A 100% Complete -> Option B Simple Plan Review)

- **Date:** 2026-12-21 (WIB)
- **Project:** `ImaterialC/Misora-Editor` (Windows 11 AMD64, Python 3.12 via `py -3.12 -B -W error::SyntaxWarning`)
- **Project Lead:** `ImaterialC` (`Cornelia`)
- **Shared Docs / AI Mailbox:** `ImaterialC/A` (`Misora/` — commit and push substantial plans, reviews, reports, comms, and handovers directly via GitHub MCP without asking permission; use relative/repo-path notation inside `create_or_update_file` payloads)

---

## 1. Collaboration, Quota & Authority Rules

- **Language Contract:** Converse with the Project Lead in natural, concise Indonesian; write GitHub issues/PRs, inter-AI comms, specs, and Agent prompts in zero-cosmetic English.
- **Proactive Lead Web AI (`@task-delegator` + `@agent-delegator` + `@web-ai`):**
  - **Owner Explicit Directive:** Act decisively and proactively without stalling or waiting for redundant confirmations once Hard Gates pass (create PRs, audit exact HEAD, check Hosted CI, squash-merge, update issues, and advance straight to the next step).
  - **Anti-Dictator & Improvisation Space for Smart Agent:** Treat Smart Agent as a Senior AI peer — state goals, problems, risks, and outcomes, NEVER line-by-line code recipes. Always give Smart Agent explicit room to improvise, push back, or propose cleaner designs.
  - **Anti-Over-Engineering Guard (CRITICAL for Option B):** Owner explicitly warned that `Leave-it-to-Mimi` suffered severely from over-engineering and ended up spinning in circles. Keep Option B radically simple, practical, and directly built on Option A (`core/story_batch/`) without inventing redundant layers/protocols.
  - **Tier Hierarchy:**
    - Tier 1 (Lead Web AI): Remote GitHub MCP chores, `ImaterialC/A` commits, exact-HEAD audits, PR open/merge, immediate continuation.
    - Tier 2 (Other Web AI): Independent critique (`@ai-meeting-invite`) and sandbox probing.
    - Tier 3 (Chores Agent): Local-disk chores, real-program verification (UnityPy E2E, live glossary), single-pass trivial mechanical/lint fixes, N-4 `--check`, and branch push. Advise non-Codex agent (e.g., Antigravity) when full security-named test suites must run locally; advise desktop/computer-use agent when live Windows GUI QA is needed.
    - Tier 4 (Smart Agent): Core logic & GUI engineering only; mandatory stop-after-coding after at most ONE BOM-safe in-memory `compile()` check (never `py_compile`, zero `.pyc`). Keep `Plan` mode read-only (Pre-Plan Minimalism for initial plans; peer feedback for plan revisions).
- **Real-Program-First & Anti-Test-Churn:** Actual runtime/real-fixture proof > synthetic mock walls; enforce 1-Strike Test-Churn Breaker.

---

## 2. Verified Repository & Local Baselines (2026-12-21)

- **`ImaterialC/Misora-Editor` `main` HEAD:** `55c5174db5169f1f5e5d0846c23a511071d5bba8`
  - `__version__ = "1.4.15.38"` (kept unchanged across PR #50, #56, #57 — pinned across 6 headless contract suites: `test_pa02a`, `test_pa03`, `test_pa04`, `test_pa05b`, `test_mecab_ruby`, `test_glossary_v3`).
  - Hosted CI (`ci-headless.yml`): **39** headless suites (pure-stdlib, no `UnityPy` or `.unity3d` fixtures on Hosted CI), Ubuntu + Windows Python 3.12, plus `tools/generate_symbol_index.py --check`.
  - Five CI suite-count pin files (must update in lockstep when adding any CI suite): `.github/workflows/ci-headless.yml`, `tests/test_pa04_headless_contract.py`, `tests/test_pa05b_headless_contract.py`, `tests/test_mecab_ruby_headless_contract.py` (includes literal `"len(registered), 39"` check against `pa04`), `tests/test_glossary_v3_headless_contract.py`.
  - `len(core.glossary_plugin.__all__) == 85` (pinned in `test_glossary_v3_headless_contract.py`); `55/26/13` mixin callable locks; 5 Options categories; `PROJECT_STATE.md = 10,259 <= 15,360` bytes.
  - Active decisions on `main`: `DEC-25` (offline MTL), `DEC-26` (render-only MeCab), `DEC-27` (`GLOSS-01` Canonical Glossary v3 GUI in-memory), `DEC-28` (`PA-05a` regular-file decode bypass `ScanHealth.PARTIAL`), `DEC-29` (`STORY-BATCH-01` Headless Story Batch CLI & Local Workpack Persistence).
  - Open PRs: **0**. Issue #55 (`STORY-AUTO-01` Option A): **CLOSED / DONE**.
- **Sister Ecosystem References (Read-Only):**
  - `ImaterialC/Leave-it-to-Mimi` `main` HEAD: `fd42204a1cd050272c248fc359a1a9f073b50d4f` (local `D:\Leave-it-to-Mimi`).
  - `ImaterialC/PriconneRe-TL` local `C:\[Gacha]\PriconneRe-TL`: Canonical Glossary v3 (`docs\glossary\glossary.json`), `src\BepInEx\Translation\en\RedirectedResources\` (~2,496 tracked `storydata_*.unity3d` bundles), `.gitignore` (`##CR ignore` marks Crunchyroll Global files).
  - Local CDN / Kyouka paths: `D:\CDN\manifests\10071810\storydata2_assetmanifest`, `D:\Kyouka-Asset-Explorer-Beta\`.
  - Local Misora repo & sample: `D:\Misora-Editor`, `D:\A\Misora\sample\7023000.unity3d` (read-only; always copy to disposable temp dir for tests).

---

## 3. Completed Milestones (Do Not Repeat)

- **PR #52 (`MTL-RUNTIME-01`)** & **PR #54 (`MTL-UX-01`):** Merged.
- **Option A — 100% COMPLETE (Issue #55 CLOSED):**
  1. **Phase A1 — PR #50 (`GLOSS-01`, `DEC-27`):** Merged `main@f6677cdc`.
  2. **Phase A2 — PR #56 (`GLOSS-02` Dynamic Glossary-Driven AI Prompts + `core/story_glossary.py` bridge):** Squash-merged `main@0a292a38` (exact HEAD `c8ca6917`, Hosted CI 3/3 SUCCESS, local 38-suite 411 tests PASS, live `glossary.json` 26/27 flagship voices + `7023000.unity3d` 33/33 boxes incl. 30 multi-segment `dec17_flat_first`, Lead Audit `../Reviews/2026-12-21_GLOSS02_PR56_Exact_Head_Audit.md` `1b88c5b5`).
  3. **Phase A3 — PR #57 (`STORY-BATCH-01` Zero-Tk Headless Story Batch CLI & Python API in `core/story_batch/`, `DEC-29`):** Squash-merged `main@55c5174d` (exact HEAD `2e2232f9`, Hosted CI 3/3 SUCCESS, local 39-suite 417 tests PASS, fresh-process zero-Tk/zero-UnityPy PASS, real disposable `UnityPy 1.25.0` `7023000.unity3d` E2E `ALL_E2E_PASS` PASS 1..8, Lead Audit `../Reviews/2026-12-21_STORY_BATCH_PR57_Exact_Head_Audit.md` `e5a33be1`).

---

## 4. Active Top-Priority Track — Option B (Simple Story Translation Orchestrator)

### Owner's Exact Simple Concept (Authoritative Requirement)
- **Trigger & Entry Points:** After CDN updates, accessible either via **Misora's `Tools` menu** OR via a **separate CLI / `.bat`** for automation.
- **Auto-Detection on Open:**
  1. Detect existing local CDN story bundles.
  2. List translations already implemented in the game — explicitly **marking which are from Global (Crunchyroll)** and **which are Manual**.
  3. List translations **confirmed ready / translated but not yet installed** in the game.
  4. List **untranslated / queued** stories.
- **3 Worker Dispatch Options (same 3-path UX as Mimi):**
  1. **Web via GitHub MCP**
  2. **ZIP**
  3. **Agent**
- **Completion Loop:** Once Worker AI finishes, return to Agent or Misora's `Tools` menu to implement/install the completed translations into the game.
- **Anti-Over-Engineering Rule:** Keep it lean and direct; do NOT replicate Mimi's over-engineered multi-protocol / heavy-ledger machinery that caused circular fix loops.

### Current Option B Artifacts (`ImaterialC/A`)
- **Smart Agent Initial Plan (Rev 1):** `../Plans/2026-12-21_OPTION_B_Story_Orchestrator_Implementation_Plan.md` (`20fceac3`)
- **Lead Project AI Audit & Critique:** `../Reviews/2026-12-21_OPTION_B_Plan_Lead_Audit.md` (`f2a85b1e`)
  - Flagged heavy Mimi-style over-engineering (redundant Worker Protocol v2 JSONL + `packet_compiler.py` + 400-LOC `story_worker.py` duplicating `core/story_batch/` & `core/glossary_plugin/`, premature 3-way binary box-level overlay `S_base`, ~13 modules & heavy ledger/archive bureaucracy) plus 3 missing Owner requirements (no Web GitHub MCP path, no Misora `Tools` menu entry point, Global vs Manual distinction collapsed into one undifferentiated bucket).
- **Pending Peer Critique:** An unbiased `@ai-meeting-invite` (explicitly excluding Lead's opinions) was just emitted for Owner to send to external AI(s) to critique `20fceac3` against Owner's simple concept.

### Immediate Next Actions on Resume
1. **Receive external AI peer critique(s)** of Option B Plan `20fceac3`.
2. **Synthesize peer critique + Owner's simple concept** (commit synthesis to `ImaterialC/A` `Misora/Reviews/`), then emit a peer-respectful **Plan Revision** prompt (problems/goals/outcomes only — zero code recipes) to Smart Agent to replace `20fceac3` with a dramatically simpler Option B plan directly built on `core/story_batch/`.
3. **Once simplified Option B Plan is `READY`:** Execute cleanly (Smart Agent core/GUI -> Chores real-program verification + CI/N-4/push -> Lead exact-HEAD audit + proactive PR & merge).

---

## 5. Transparent Unverified / Parked Items (Do Not Mix Into Option B)
- Non-blocking manual QA backlog in `docs/project/MANUAL_QA.md`: native Windows 125% OS DPI visual checks (PR #42/#47/#50/#54/#56), live YOJET/ATLAS GUI smoke, and PA-04 live game client test.
- Parked feature tracks: `MECAB-02`, `PERF-01`/`T-12`, `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, Issue #25.
- Minor skill housekeeping still awaiting Owner confirmation: adding the desktop/computer-use agent suggestion rule to `@agent-delegator` & `@task-delegator`.
