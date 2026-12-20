# Misora Lead Project AI — Session Handover (Post-PR #54 & PR #50 Merge -> Option A Phase A2/A3 Kickoff)

- **Date:** 2026-12-20 (WIB)
- **Project:** `ImaterialC/Misora-Editor` (Windows 11 AMD64, Python 3.12 via `py -3.12 -B -W error::SyntaxWarning`)
- **Project Lead:** `ImaterialC` (`Cornelia`)
- **Shared Docs / AI Mailbox:** `ImaterialC/A` (`Misora/` — commit and push substantial plans, reviews, reports, comms, and handovers directly via GitHub MCP without asking permission; avoid raw `https://` URLs inside `create_or_update_file` payloads if MCP blocks them, using relative/repo-path notation instead)

---

## 1. Collaboration, Quota & Authority Rules

- **Language Contract:** Converse with the Project Lead in natural, concise Indonesian; write GitHub issues/PRs, inter-AI comms, specs, and Agent prompts in zero-cosmetic English.
- **Proactive Lead Web AI (`@task-delegator` + `@agent-delegator`):**
  - **Tier 1 (Lead Web AI — This Chat):** Execute remote chores, `ImaterialC/A` commits, PR creation/undrafting, exact-head audits, and auto-merge when Hard Gate passes (Owner has explicitly pushed for fast autonomous execution once Hard Gate passes — do NOT stall asking redundant merge confirmation when the owner has already ordered immediate continuation and all gates are green).
  - **Tier 2 (Other Web AI):** Independent critique, peer review (`@invite`), and sandbox probing for high-risk plans/PRs.
  - **Tier 3 (Chores Agent):** Local-disk chores, actual-program verification, single-pass trivial mechanical/lint fixes, N-4 regeneration/`--check`, and branch push.
    - *Harness routing hint (advise in `Catatan` outside the prompt):* Recommend **desktop/computer-use agents (e.g., Codex)** when live Windows GUI click-through QA is needed, and **non-Codex agents (e.g., Antigravity)** when full 37-suite security-named tests (`test_pa05a`/`test_pa05b`/DPAPI/symlink) must run locally without runtime policy blocks.
  - **Tier 4 (Smart Agent):** Core logic & GUI engineering only; mandatory stop-after-coding with at most ONE BOM-safe in-memory `compile()` check (NEVER `py_compile`, which writes `.pyc` even with `-B`).
- **Real-Program-First & Anti-Test-Churn:** Prioritize actual runtime/real-fixture proof over synthetic mock walls. Enforce the **1-Strike Test-Churn Breaker** (max 1 mechanical fix pass on brittle synthetic tests).
- **Prompt Formatting (`@agent-delegator`):** Always place the Human Decision Header (`Agent`, `Mode`, `Sesi`, `Catatan`) OUTSIDE the fenced prompt block. In read-only `Plan` mode emit ONLY **Goal + Pointers** (strict Pre-Plan Minimalism — all steering happens after Plan Artifact returns). Never invent Antigravity slash commands.

---

## 2. Verified Repository & Local Baselines (2026-12-20)

- **`ImaterialC/Misora-Editor` `main` HEAD:** `f6677cdc00e8f6143095737aeb2e36fb64e90ce5`
  - `__version__ = "1.4.15.38"` (public release `"1.4.15"`, `v1.5.0` CANCELLED).
  - Hosted CI (`ci-headless.yml`): **37** headless suites (`tests.test_glossary_v3_headless_contract` included), Ubuntu + Windows Python 3.12.
  - Active decisions on `main`: `DEC-25` (offline MTL), `DEC-26` (render-only MeCab), `DEC-27` (`GLOSS-01` Canonical Glossary v3 plugin), `DEC-28` (`PA-05a` regular-file decode bypass `ScanHealth.PARTIAL`).
  - Open PRs: **0** (both PR #54 and PR #50 are merged!).
- **Sister Ecosystem References (Read-Only):**
  - `ImaterialC/Leave-it-to-Mimi` `main` HEAD: `ad7151e6203d4c46a6d4530e444564b58e350afc` (proven snapshot-bound workpacks, anti-drift import, protected approved/human guards, non-partial finish gating).
  - `ImaterialC/PriconneRe-TL` upstream Canonical Glossary v3 pinned at `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (local path `C:\[Gacha]\PriconneRe-TL`).
- **Local Windows 11 Paths:**
  - `D:\Misora-Editor` (active editor repo)
  - `D:\Reference\Misora-Reference` (note: split folder is `misora_part/` singular and predates PR #52/#54/#50 — always inspect live `D:\Misora-Editor` / `ImaterialC/Misora-Editor@f6677cdc` directly)
  - `C:\[Gacha]\PriconneRe-TL` (read-only live XUAT & Canonical Glossary v3 data)
  - `C:\Tool\YOJET\` (local Sugoi v4 / CT2 server v0.5, port `14366`)
  - `D:\A\Misora\sample\7023000.unity3d` (read-only sample story bundle; always copy to disposable temp dir for tests)

---

## 3. Completed Milestones (Do Not Repeat)

1. **PR #52 (`MTL-RUNTIME-01`, closes Issue #51):** Merged to `main@7cdce410`.
2. **PR #54 (`MTL-UX-01`, closes Issue #53):** Merged to `main@c9ad3afaa14464b782f9c7eb1cd7809dfbd7d807` (`b098eb51`, Hosted CI 3/3 SUCCESS, local 36-suite 378 PASS / 1 SKIP, Lead Audit `../Reviews/2026-12-20_MTL_UX_01_PR54_Exact_Head_Audit.md` `e7583e78`).
   - Shipped: `DEC-28` PA-05a non-blocking `ScanHealth.PARTIAL` + `ScanReportDialog`, Sugoi v4/YOJET wire compatibility + shared deadline, ATLAS V14 safe async Auto-Detect + `dir\python.exe` normalization, unified 6-tab Options MTL settings + non-truncated drawer `err_bar`.
   - Note: `docs/project/DECISIONS.md` has two minor blank lines around `DEC-27`/`DEC-28` from the PR #50 merge conflict resolution (clean up opportunistically in the next docs touch).
3. **PR #50 (`GLOSS-01`, closes Issue #49 — Option A Phase A1 DONE):** Merged to `main@f6677cdc00e8f6143095737aeb2e36fb64e90ce5` (`11d765bc`, Hosted CI 3/3 SUCCESS Runs `#50615723241` & `#50615723500`, local 37-suite 400 PASS / 1 SKIP, real disposable UnityPy `.unity3d` round-trip 474 records + armed XU003 blockade PASS, sync report archived at `../Reports/2026-12-20_GLOSS01_PostPR54_Sync_Report.md` `ac536078`).
   - Note: `core/glossary_plugin/` (pure-Python, stdlib-only, zero Tk) is now live on `main`!

---

## 4. Active Top-Priority Track — Issue #55 (`STORY-AUTO-01`): Option A First -> Then Option B

- **Tracking Issue:** `ImaterialC/Misora-Editor` Issue #55
- **Locked Roadmap (`ImaterialC/A`):** `../Plans/2026-12-19_Next_Priority_Batch_Story_Pipeline_And_Dynamic_Glossary_Prompt.md` (`1709bb0b`)
- **Owner Directive:** Complete **Option A** inside `ImaterialC/Misora-Editor` first, then build **Option B** ("Leave-it-to-Mimi"-style full batch story orchestrator).

### Completed in Option A
- **Phase A1 (`GLOSS-01` -> `main`):** **DONE** (`main@f6677cdc`).

### Immediate Next Actions (Start Here Immediately on Resume)
1. **Emit a Strict Pre-Plan Minimalist Smart Agent `Plan` Prompt (Goal + Pointers ONLY)** for **Option A Phase A2 + Phase A3** (or split A2 then A3 if the Smart Agent proposes a cleaner 2-PR split) targeting `main@f6677cdc00e8f6143095737aeb2e36fb64e90ce5`:
   - **Phase A2 — Dynamic Glossary-Driven AI Prompts (`GLOSS-02`):**
     - Verified gap in `main@f6677cdc`: `core/glossary_plugin/prompt_builder.py` (`build_glossary_micro_prompt()`) already supports `character_voices` (`tone`, `tl_guidance`, `calls_yuuki`, `first_person_jp`, `speech_markers_jp`) and active unmasked terms, **but** `misora.py` calls `resolve_speaker_evidence(catalogue, speaker_label=box.speaker, is_narration=is_narr)` without verified entity IDs, so `voice_allowed` stays `False` and character voice metadata is never injected into story prompts.
     - Goal: Upgrade pure-Python character/speaker resolution & dynamic prompt synthesis in `core/glossary_plugin/` so active speakers' character profiles and active terms in a story/chunk are dynamically injected (strictly fail-closed on ambiguous names/collab unit variants) and shared across both Misora GUI (`AI Prompt` / `Copy AI Prompt`) and the Headless Batch CLI.
   - **Phase A3 — Headless Story Batch CLI inside `ImaterialC/Misora-Editor` (`core/`, zero Tk):**
     - Goal: Expose a pure-Python headless CLI/API over `core/bundle_io.py`, `core/story_ast.py`, `core/script_codec.py`, and `core/glossary_plugin/` supporting single-bundle and batch-directory workflows:
       1. `Extract JP` from `.unity3d` (preserving voice cues, control commands, multi-segment structure, NGUI tags, `DEC-07` sentinels).
       2. `Workpack Export` (Glossary v3 placeholder masking + dynamic character/glossary prompt + immutable snapshot-bound workpack manifest).
       3. `Verify & Putback` (anti-drift check, placeholder restoration, XU003 / protected-span / `DEC-17` segment-cardinality validation, locked/approved preservation).
       4. `Rebuild .unity3d` (atomic write with `packer="original"` + reopen round-trip verification proven on disposable `7023000.unity3d`).
2. **After Smart Agent Returns the Plan Artifact:** Review rigorously against `main@f6677cdc` (including `MtlDrawerMixin`/`SideDrawerMixin`/5-category/37-suite locks and `DL-03` collab safety), optionally `@invite` peer review if high-risk, then launch Smart Agent Core coding -> Chores real-program verification + CI -> proactive merge.
3. **After Option A (A2 + A3) Merges to `main`:** Immediately kick off **Option B** — the full "Leave-it-to-Mimi"-style batch story orchestrator (`CDN -> Extract JP -> Glossary v3 Placeholder + Dynamic Prompt -> Translator Worker AI -> Putback & Validate -> Rebuild .unity3d -> Final Human Audit`) where the user never opens Misora GUI.

---

## 5. Transparent Unverified / Parked Items (Do Not Mix Into Issue #55)
- Non-blocking manual QA backlog still tracked in `docs/project/MANUAL_QA.md`: native Windows 125% OS DPI visual checks (PR #42/#47/#50/#54), live YOJET/ATLAS end-to-end GUI smoke, and PA-04 live game client test.
- Parked feature tracks (lower priority than Option A & Option B): `MECAB-02`, `PERF-01`/`T-12`, `PA-05b2`, `PA-05c`, `PA-06`, `Q-18`, Issue #25.
- Minor skill housekeeping pending user confirmation: adding the *desktop/computer-use agent suggestion* rule to `@agent-delegator` & `@task-delegator` (asked earlier, user has not yet confirmed editing skills).
