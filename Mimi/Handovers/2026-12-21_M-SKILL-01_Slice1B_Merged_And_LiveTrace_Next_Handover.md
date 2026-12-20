# Mimi — Session Handover (M-SKILL-01 Slice 1B Merged, Live Trace Gate Next -> Slice 2)

- **Date:** 2026-12-21
- **From:** Mimi Lead Project AI
- **To:** Next Mimi Lead Project AI
- **Owner Directives (READ FIRST):**
  1. **DO NOT re-ask or re-audit already-verified BepInEx / XUAT plugin behavior:** All IL-verified behavior for `PriconneTLFixup.dll` (`1.7.0.0`), `PriconneSkillTLFixup.dll` (`1.3.0.0`), and `XUnity.AutoTranslator.Plugin.Core.dll` (`5.6.1.0`) is permanently documented at:
     - `ImaterialC/A@e7fc7d4c` (`Mimi/Reports/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md`)
     - `C:\[Gacha]\PriconneRe-TL\src\BepInEx\plugins\README_PLUGINS_RUNTIME.md` (`ImaterialC/PriconneRe-TL@4f1d8d28`)
     - `C:\[Gacha]\PriconneRe-TL\src\BepInEx\plugins\README (AutoTranslator).md` (`ImaterialC/PriconneRe-TL@4f1d8d28`)
     - `D:\Leave-it-to-Mimi\docs\ledger\PLUGINS_AND_SKILL_HOOKS.md`
     Plugin IL inspection has already been exhausted (no further value in re-disassembling the plugins). The only remaining runtime unknowns are **game-client side** (`GameAssembly.dll` tuple generation / dynamic formatting / live XUAT rendering).
  2. **ZERO over-engineering & quota discipline:** Respect Smart Agent as a Senior AI peer (Pre-Plan Minimalism in Plan mode, problems not line-by-line code recipes), enforce stop-after-coding (`py_compile` only) for Smart Agent, and route lint/pytest/real-DB runs to Chores Agent.
  3. **NEVER run `rm -rf` or `mktemp` in `fastsh`:** Always use Python `tempfile.TemporaryDirectory()` for temporary test folders.

---

## 1. Role, Working Contract & Hard Invariants

- **Role:** Active Lead Project AI (`@web-ai`, `@task-delegator`, `@agent-delegator`).
- **Languages:** Discuss with owner in **Indonesian**; keep code, docs, commits, `ImaterialC/A` artifacts, and Agent prompts in **English**.
- **Quota-First Hierarchy:** Lead Web AI (remote GitHub MCP ops, exact-head audits, PR open/merge, direct `ImaterialC/A` commits) -> Other Web AI (critique/sandbox) -> Chores Agent (local disk, real-program verification, single-pass trivial lint/fixture fixes, feature-branch push only) -> Smart Agent (core logic & GUI only, mandatory stop after coding + `py_compile`).
- **Hard Core Invariants:**
  - Python 3.12 stdlib-only runtime; `$0` external LLM API budget.
  - `SCHEMA_VERSION = "2"` (`schema.sql` untouched); Slices 1A & 1B stay **100% write-free on `data/mimi.db`** (private artifacts under `data/skill_effects/`, gitignored).
  - Global default `glossary_profile = "v2"` in `config/default_config.json`; `v3-safe-external-1` opt-in (`local_config.json` uses `v3-safe-external-1`).
  - `undo` / `undo --recover` 100% glossary- and profile-independent.
  - Zero forbidden literal `_legacy` anywhere in `src/`, `tests/`, `config/`, `README.md`, `mimi.bat`.
  - Zero copyrighted JP dumps, `workspace/`, `data/`, or `reports/` files committed to `ImaterialC/Leave-it-to-Mimi` or `ImaterialC/A`.
  - Always preserve untracked local files in `D:\Leave-it-to-Mimi`: `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `update_docs.py`, and gitignored `local_config.json`.

---

## 2. Exact Verified Repository & Local State

| Repo / Path | Exact Verified State |
| :--- | :--- |
| `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`) | **`origin/main`:** `45f1f12ae67cb84aa5804bc4376a5c57680557de` (**PR #18 M-SKILL-01 Slice 1B merged**). **0 open PRs.**<br>Stale remote branches eligible for pruning: `feat/m-ops-01-dispatch-collect`, `feat/m-ops-01-agent-pack-ux`, `feat/m-skill-01-slice1a`, `feat/m-skill-01-slice1b`.<br>**Local checkout note:** Local `D:\Leave-it-to-Mimi` is on `feat/m-skill-01-slice1b` (`b9c1ee9bf3519b9f1b349d5dd3ef4918e6b10d32`). Next local step should `git checkout main && git pull` to sync to `45f1f12a` (keeping `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `update_docs.py`, and `local_config.json` intact). `data/mimi.db` remains absent (regenerable). Private Slice 1B pilot artifacts exist locally under `data/skill_effects/pilot_{rules.txt,review.json,verification.json}` (`rules` SHA-256 `e07a4cfe...`, `review` SHA-256 `a4578da1...`). |
| `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`) | **`origin/main`:** `56c68403ce894434a5a9406745e7c7900ca870e7` (`v1.0.124`, PR #179 **M-SKILL-01 Slice 0 merged** — 46 extended skill columns + 13-zero census). |
| Native Derived MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`) | **Strictly read-only.** Kyouka `v1.0.124`, `TruthVersion = 10071810`, DB SHA-256 `19d7c6d4499610cb846cdf1de142fd32148706ae1ab8aabfe7230b6ca7c66b90`, Adapter Contract SHA-256 `4104ad83...`, Source CDB SHA-256 `cbdde085...`, zero `-wal`/`-shm`/`-journal` sidecars. Legacy 5-slot backup preserved at `master_cdb_derived.db.bak`. |
| `ImaterialC/PriconneRe-TL` (`C:\[Gacha]\PriconneRe-TL`) | **Read-only** upstream corpus, glossary, and plugin docs at `4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5`. Confirmed post-revamp skill references: `Character/{KururuX,DaringTact,AlmondEye,GoldenShip}.txt`. |
| `ImaterialC/A` (`D:\A`) | Shared AI coordination repo (`main` active; latest pre-handover commit `473f728cfa043537abd55dff583d8f1b5da1b077`). |
| `ImaterialC/Mimi` (`D:\Mimi`) | Private dedicated worker ecosystem repo (`D:\Mimi\jobs` configured in Mimi's `local_config.json`). |

---

## 3. Completed Milestones (Do NOT Repeat)

- **M-GCV3-01 / 02 / 03:** Canonical Glossary v3 + RT-08 Pilot + Operator Guide (`main@ed40c743`, Issue `#5` closed).
- **M-OPS-01:** Multi-mode dispatch/collect, single-folder Agent UX, external `ops.agent_jobs_dir`, pack-batch worker + hardening (`main@69dbbcf5`, `004b2b9a`, `bfb2f711`).
- **M-SKILL-01 Slice 0 (Kyouka `v1.0.124`):** Expanded derived MasterDB to 20 action slots, 20 depend slots, 7 value fields, 9 unit skill slots, 13-zero census (`Kyouka@56c68403`).
- **M-SKILL-01 Slice 1A (Mimi PR #17 — `main@fd42204a`):** Read-only `src/mimi/skill/` inventory/assembly/provenance/reconstruct + interim F-01 guard (`309 passed`, `12/12` Python parity + `4/4` Akari invariants, `378` playable units / `2,471` popups / `2,452` `READY_FOR_1B` / `0` held).
- **M-SKILL-01 Slice 1B (Mimi PR #18 — `main@45f1f12a`, Lead Audit `ImaterialC/A@473f728c`):**
  - Added `src/mimi/skill/{compiler,metadata,collisions,dotnet,pilot,pilot_specs}.py`, registered `mimi --json skill verify-pilot [--unit <id>] [--copy-snapshot]` in `cli.py`, and added compact offline suite `tests/test_m_skill_01_slice1b.py` (`8` files, `+1,060 / -0`).
  - Strict cross-engine `\A(?:...)(?![\s\S])` pattern emission (Python 3.12 `re` + `.NET` strict no-trailing-LF compatible), occurrence-scoped captures & unambiguous `(?:\g)` backreferences, conditional layout renderer, single-line `codec.py` round-trip.
  - Reviewed action-type metadata table (`cast`, `duration`, `radius`, `range`) with `absent`/`null`/`unsupported`/`zero`/`emit` provenance and context-hash pinning (`pilot_specs.py` has zero copyrighted JP text).
  - Global dual-form (`initial` + eligible `retry`) owner resolution upstream of `--unit`, disputed-annotation omission (Akari `1137001`/`1137003` shared group covers `22` skills / `16` units with omitted cast header; `1137013` confirmed as 1 M.ATK boost + 3 damage clauses = 4 independent captures), and bounded (`LIMIT=256`) non-numeric skeleton overlap detection.
  - Single-process `pwsh`/`powershell` `.NET` batch verifier (`-EncodedCommand`, Base64-over-UTF-8 JSON stdin/stdout, `かな►％` sentinel, `250 ms` match timeout, `60 s` deadline).
  - Verified live (`ImaterialC/A@93e40199` on exact head `b9c1ee9`): `ruff check .` **PASS**, `PYTHONUTF8=1 pytest -q` **336 passed**, `skill verify-refs` **PASS**, `skill verify-pilot` & `--unit 113701` **PASS** (`16` generated cases, `15` physical rules, **369/369** `.NET` checks on PowerShell `7.6.9` / `.NET 10.0.14`, `0` holds, identical global fingerprint `b1f01833...`, `data/mimi.db` untouched).

---

## 4. Key Pinned `ImaterialC/A` Artifacts

- **Master Plan & Peer Synthesis:** `0bad5c4c` (`Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md`), `787cba84` (`Mimi/Reviews/2026-12-20_M-SKILL-01_Peer_Review_Synthesis.md`)
- **Plugin IL Binary Verification (3 DLLs):** `e7fc7d4c` (`Mimi/Reports/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md`)
- **Slice 1B Trail:**
  - Approved Plan: `7a8c3ee2` (`Mimi/Plans/2026-12-21_M-SKILL-01_Slice1B_Implementation_Plan.md`)
  - Lead Plan Review (READY): `a709a2e0` (`Mimi/Reviews/2026-12-21_M-SKILL-01_Slice1B_Plan_Review.md`)
  - Coding Handoff: `025e3b67` (`Mimi/Reports/2026-12-21_M-SKILL-01_Slice1B_Coding_Handoff.md`)
  - Offline Verification Report: `93e40199` (`Mimi/Reports/2026-12-21_M-SKILL-01_Slice1B_Verification.md`)
  - PR #18 Lead Audit (PASS): `473f728c` (`Mimi/Reviews/2026-12-21_M-SKILL-01_Slice1B_PR18_Lead_Audit.md`)

---

## 5. Mandatory Gate & Immediate Next Actions

1. **Mandatory Gate — PC-Client Live Trace (Before Expanding to Slice 2):**
   - **Why plugins alone cannot close this gate:** All three DLLs (`PriconneTLFixup` `1.7.0.0`, `PriconneSkillTLFixup` `1.3.0.0`, `XUAT` `5.6.1.0`) are already 100% IL-verified (`e7fc7d4c`). Only the PC client can confirm game-side `GameAssembly.dll` behavior:
     1. **2-visible-action skill** (`102101` / `1021002`, representing `445` 2-action popups absent from the 4 reference units and Akari): does the client emit a combined single body lookup or split plates?
     2. **Runtime characters/formatting:** whether the client dynamically injects `\n`, `\r`, `U+3000`, NGUI tags, or grouped/fullwidth numbers not present in raw MasterDB rows.
     3. **Live end-to-end match on compiled Mimi rules (`data/skill_effects/pilot_rules.txt`):** confirm `\A(?:...)(?![\s\S])` rules match cleanly in live `XUAT 5.6.1.0` (e.g., Akari `1137001`/`1137002`/`1137003`/`1137013` and 1–2 reference skills across two skill levels where dynamic numbers change), with clean line breaks and arrows.
   - Record game build, loaded plugin hashes, effective `AutoTranslatorConfig.ini` settings, and pass/mismatch outcomes in `ImaterialC/A` (`Mimi/Reports/2026-12-21_M-SKILL-01_Live_Trace.md`, zero raw JP dumps).
   - If the client disagrees with Slice 1A/1B assumptions (e.g., splits 2-action bodies or injects unexpected whitespace), fix assembly/compiler first and re-verify before Slice 2.
2. **After Live Trace Passes -> M-SKILL-01 Slice 2 (`ops/` Skill Worker Dispatch):**
   - Sync local `D:\Leave-it-to-Mimi` to `main@45f1f12a`, then design Slice 2 via Pre-Plan Minimalism (versioned `job_type` in `ops/`, clause-bound whole-popup grouping schema, bypassing 3-line/65-char dialogue limits for skill rules, confirmed private `ImaterialC/Mimi` check, deterministic renderer + Slice 1B `.NET` re-verification).
3. **Follow-on -> M-SKILL-01 Slice 3:**
   - Dedicated `0_MasterDB/SkillEffects/<Unit>Skill_<id>.txt` + `Shared.txt`, combined ordinary+skill staging, explicit managed scopes in `compute_managed_orphans()`, full-registry `.NET` competition dry-run in XUAT load order, full-export manual audit, and later optional reversible Merge/Undo.
