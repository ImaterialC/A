# Mimi — Session Handover (M-OPS-01 Final Local Polish Pending Publish & M-SKILL-01 Priority Next)

- **Date:** 2026-12-20
- **From:** Mimi Lead Project AI
- **To:** Next Mimi Lead Project AI
- **Owner Mood / Process Warning (READ FIRST):** The owner is **justifiably frustrated** that `M-OPS-01` (simple `.bat` dispatch + Agent/ZIP/GitHub workflow) took 3 plan revisions plus repeated trivial bugs and over-engineering (`ImmaterialC` typo, `mimi.bat` `%ERRORLEVEL%` bug, `_legacy` lint failure, `ID_PATTERN` rejecting `Akari(Angel)` on real MasterDB, 480 split Agent folders + forced Chrome HTML, active-dispatch check running *after* asking questions, missing full job path in Agent prompt) while the **most important agenda — Skill Effect (`M-SKILL-01`) — still hasn't started**.
  - **Strict directive for the next AI:** **ZERO over-engineering.** Stop inflating simple scripts into bureaucratic multi-revision architectures. Always test against the **real MasterDB (`5cbca361`)** immediately—never trust synthetic `Items`-only unit tests as proof of real usability. Finish/close out the remaining uncommitted M-OPS-01 local edits in **1 fast Chores pass**, then pivot immediately to **`M-SKILL-01` (Skill Effect)**.

---

## 1. Role, Working Contract & Hard Invariants

- **Role:** Active Lead Project AI (`@web-ai`, `@task-delegator`, `@agent-delegator`).
- **Languages:** Discuss with owner in **Indonesian**; keep code, docs, commits, `ImaterialC/A` artifacts, and Agent prompts in **English**.
- **Quota-First Hierarchy:** Lead Web AI (remote GitHub MCP ops, audits, PRs/merges, `ImaterialC/A` commits) -> Other Web AI (critique/sandbox) -> Chores Agent (local disk, real-program verification, single-pass lint/mechanical fixes, authorized branch pushes) -> Smart Agent (core logic only, mandatory stop-after-coding with `py_compile` only).
- **Hard Core Invariants:**
  - Python 3.12 stdlib-only; `$0` external LLM API budget.
  - `SCHEMA_VERSION = "2"` (`schema.sql` untouched unless explicitly authorized).
  - Global default `glossary_profile = "v2"` in `config/default_config.json`; `v3-safe-external-1` opt-in (owner's gitignored `local_config.json` uses `v3-safe-external-1`).
  - `undo` / `undo --recover` 100% glossary- and profile-independent.
  - Zero forbidden literal `_legacy` anywhere in `src/`, `tests/`, `config/`, `README.md`, `mimi.bat`.
  - Zero copyrighted JP dumps or `workspace/` files committed to `ImaterialC/Leave-it-to-Mimi` or `ImaterialC/A`.
  - Always preserve pre-existing untracked local files in `D:\Leave-it-to-Mimi`: `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `local_config.json`.

---

## 2. Exact Verified Repository & Local State

| Repo / Path | Exact Verified State |
| :--- | :--- |
| `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`) | **`origin/main`:** `4af4b5257686c7dbc168a7cbd7e2c23489efbfab` (contains M-GCV3-01/02/03 + M-OPS-01 core `9891aceb` + real-MasterDB identifier/scoped-reuse fix `4af4b525`). **0 open PRs**; stale remote branch `feat/m-ops-01-dispatch-collect` (`9891aceb`) can be pruned.<br>**Uncommitted local edits on top of `4af4b525`:** See Section 3 below (`py_compile` PASS; `pytest`, `ruff`, live check, commit/push **UNVERIFIED / PENDING**). |
| `ImaterialC/A` (`D:\A`) | Shared AI coordination mailbox (`main` active; latest pre-handover commit `09d5c5d9`). |
| `ImaterialC/Mimi` (`D:\Mimi`) | Dedicated **Worker Ecosystem** repo/folder (owner's Codex/Antigravity stays permanently opened at `D:\Mimi`; workers never access `Leave-it-to-Mimi`). Remote `main` at `cc12f960d79f9fb69a1081de21da716369513655` (confirmed private per R2 check; still has 4 legacy dirs `docs/`, `schemas/`, `src/`, `tests/` to clear before live GitHub MCP board enrollment). |
| `ImaterialC/PriconneRe-TL` (`C:\[Gacha]\PriconneRe-TL`) | **Read-only** upstream corpus & glossary reference. Latest verified commit: `4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5` (pinned v3 glossary reference `03b6abce`, SHA-256 `86e14702...`; live local workspace `g0004` uses glossary SHA-256 `0c2777a8...`). |
| Native MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`) | **Strictly read-only** (`game_version = 10071800`, SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`; 31 tables, 74,649 extracted entries, 465 units, **10,931 skipped `skill_action_regex` entries**). |

---

## 3. Completed Milestones vs. Active Uncommitted Work

### Completed (Do NOT Repeat)
- **M-GCV3-01 / 02 / 03 (Canonical Glossary v3 + RT-08 Disposable Pilot + PR #15 Operator Guide):** 100% COMPLETE on `main@ed40c743` (Issue `#5` closed `completed`).
- **M-OPS-01 Core + Real-MasterDB Identifier Fix:** Merged to `main@9891aceb` and `main@4af4b525` (`ImaterialC/A@50e980fd`, `7806836f`).

### Active Uncommitted Local Edits in `D:\Leave-it-to-Mimi` (Base `4af4b525`)
Three stacked local UX fixes by Smart Agent are sitting **uncommitted** in `D:\Leave-it-to-Mimi` (all passed `py_compile`, NOT yet verified together or committed/pushed):
1. **Single-folder Agent UX & O(1) `worker.py`** (`ImaterialC/A@6d75d43d` — `Mimi/Reports/2026-12-20_M-OPS-01_Agent_UX_Redesign_Handoff.md`): `agent` mode stays 1 single `w01` folder (no 480-worker splitting), saves `PROMPT.txt`, copies prompt to Windows clipboard, skips auto-opening Chrome, O(1) `worker.py next/save`, untouched `--close` does not abandon packs.
2. **Upfront active-dispatch check & clean idle `D` menu** (`ImaterialC/A@ea2aeb29`, `c3aac940`): checks active run BEFORE asking questions (offers `N. Close & start new` for untouched runs) and trims idle `D` menu clutter.
3. **External `ops.agent_jobs_dir` & exact-path Agent prompt** (`ImaterialC/A@09d5c5d9` — `Mimi/Reports/2026-12-20_M-OPS-01_External_Agent_Jobs_Dir_Handoff.md`): adds portable `"agent_jobs_dir": null` in `default_config.json` (set `"agent_jobs_dir": "D:\\Mimi\\jobs"` in gitignored `local_config.json`), validates no overlap with protected paths, and puts exact full paths + quoted `py -3.12 "<job_dir>\worker.py" next` / `save` in `PROMPT.txt` / clipboard so Codex/Antigravity works directly from permanent project `D:\Mimi`.

**Note on live local workspace (`D:\Leave-it-to-Mimi\workspace`):**
- Has an active untouched dispatch `20261220T013443Z_288b32fc994b` (created before the `agent_jobs_dir` patch, under `workspace\dispatch\...`). Close it via `D -> N` once `"agent_jobs_dir": "D:\\Mimi\\jobs"` is configured in `local_config.json`.

---

## 4. Top Priority Next Agenda: `M-SKILL-01` (Skill Effect Subsystem)

Recorded permanently in `ImaterialC/A@4b118881` (`Mimi/Plans/2026-12-20_M-OPS-01_Worker_Ecosystem_And_SkillEffect_Wishlist.md`):
- **Why it is #1 priority:** Currently `skill_action_regex` is default OFF (`10,931` entries skipped in `g0004`), and active extraction only covers skill names and `skill_data.description`. Cygames revamped skill effect formats, leaving many older files in `PriconneRe-TL` with broken/obsolete regexes.
- **Owner Requirements:**
  1. **Dedicated isolated per-unit Skill Effect files** (e.g., `Akari(Angel)Skill_113701.txt`) separated from ordinary character lines because skill effects require specialized careful translation and review.
  2. **Optional Merge / Split `.bat` utilities:** Merge skill-effect files into main character files when deploying, and split them back out cleanly for `undo` or targeted AI auditing.
  3. **XUAT Regex (`r:"..."=...`) + Deterministic MasterDB Numeric Metadata:** Compile dynamic `skill_action` strings into valid XUAT regex rules and deterministically inject exact MasterDB numbers (`skill_cast_time`, buff/debuff duration, area/range distance) instead of letting LLMs guess numbers.
  4. **Verified Post-Revamp Style References (`ImaterialC/PriconneRe-TL@4f1d8d28`):**
     - `src/BepInEx/Translation/en/Text/Character/KururuX.txt`
     - `src/BepInEx/Translation/en/Text/Character/DaringTact.txt`
     - `src/BepInEx/Translation/en/Text/Character/AlmondEye.txt`
     - `src/BepInEx/Translation/en/Text/Character/GoldenShip.txt`
     - Current fan-favorite formatting conventions (open to improvement, currently liked by fans): arrow markers, explicit split of conditional effects across 2 linebreaks, explicit duration numbers and area/range distance annotations. Ignore obsolete pre-revamp regexes in older character files.

---

## 5. Immediate Next Actions (Keep It Lean & Fast)

1. **Close out M-OPS-01 uncommitted edits in 1 single Chores Agent pass** (NO new Smart Agent rounds unless a real bug fails):
   - Run `ruff check --no-cache src tests` + `pytest -q -ra` (with isolated `MIMI_REPORTS_DIR` and clean v2 config isolation for `local_config.json`), update `docs/USAGE_GUIDE.md` briefly if needed, verify live external `agent_jobs_dir` works cleanly, then commit & push `D:\Leave-it-to-Mimi` so `main` is clean.
   - Give owner the exact 3-line JSON snippet to put `"agent_jobs_dir": "D:\\Mimi\\jobs"` (and optionally `"pilot_verified_modes": ["agent", "zip"]`) into `D:\Leave-it-to-Mimi\local_config.json` (plus adding `jobs/` to `D:\Mimi\.git\info\exclude` if `D:\Mimi` is a git clone).
2. **Start `M-SKILL-01` immediately with a fast, grounded reality check (Chores Agent read-only investigation):**
   - Inspect existing `skill_action` / `skill_action_regex` code in `D:\Leave-it-to-Mimi/src/mimi/` (`extractor.py`, `splitter.py`, `exporter.py`, `docs/ledger/PLUGINS_AND_SKILL_HOOKS.md`).
   - Inspect real `skill_data` & `skill_action` schema/samples in read-only `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` for the 4 post-revamp reference units (`Kururu(Christmas)`, `Daring Tact`, `Almond Eye`, `Gold Ship`).
   - Compare directly against the 4 verified reference `.txt` files in `C:\[Gacha]\PriconneRe-TL` (`KururuX.txt`, `DaringTact.txt`, `AlmondEye.txt`, `GoldenShip.txt`).
3. **Design `M-SKILL-01` lean and practical** (1 concise Plan, real-MasterDB-driven, zero over-engineering) and execute directly.
