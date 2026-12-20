# Mimi — Session Handover (M-SKILL-01 Slice 1A Merged, Plugin Runtime Docs Pinned & Slice 1B Next)

- **Date:** 2026-12-21
- **From:** Mimi Lead Project AI
- **To:** Next Mimi Lead Project AI
- **Owner Directives (READ FIRST):**
  1. **DO NOT re-ask about BepInEx / XUAT plugin behavior already documented in `PriconneRe-TL`:** All IL-verified runtime behavior for `PriconneTLFixup.dll` (`1.7.0.0`), `PriconneSkillTLFixup.dll` (`1.3.0.0`), and `XUnity.AutoTranslator` (`5.6.1.0`) was already researched and permanently documented at:
     - `C:\[Gacha]\PriconneRe-TL\src\BepInEx\plugins\README_PLUGINS_RUNTIME.md` (`ImaterialC/PriconneRe-TL@4f1d8d28`)
     - `C:\[Gacha]\PriconneRe-TL\src\BepInEx\plugins\README (AutoTranslator).md` (`ImaterialC/PriconneRe-TL@4f1d8d28`)
     - `D:\Leave-it-to-Mimi\docs\ledger\PLUGINS_AND_SKILL_HOOKS.md`
     Read those files first; never ask the owner to re-explain or re-investigate what is already documented there.
  2. **ZERO over-engineering & fast real-DB execution:** Keep plans lean, respect Smart Agent as a Senior AI peer (no dictatorial code recipes), enforce stop-after-coding (`py_compile` only) for Smart Agent, and verify against the real rebuilt MasterDB (`19d7c6d4...`) via Chores Agent.
  3. **NEVER run `rm -rf` or `mktemp` in `fastsh`:** A prior Chores turn hit `mktemp: command not found` + `rm -rf ""` which wiped `D:\Leave-it-to-Mimi` (fully recovered). Always use Python `tempfile.TemporaryDirectory()` for any temporary test folders.

---

## 1. Role, Working Contract & Hard Invariants

- **Role:** Active Lead Project AI (`@web-ai`, `@task-delegator`, `@agent-delegator`).
- **Languages:** Discuss with owner in **Indonesian**; keep code, docs, commits, `ImaterialC/A` artifacts, and Agent prompts in **English**.
- **Quota-First Hierarchy:** Lead Web AI (remote GitHub MCP ops, exact-head audits, PR open/merge, direct `ImaterialC/A` commits) -> Other Web AI (critique/sandbox) -> Chores Agent (local disk, real-program verification, single-pass trivial lint/fixture fixes, feature-branch push only) -> Smart Agent (core logic & GUI only, mandatory stop after coding + `py_compile`).
- **Hard Core Invariants:**
  - Python 3.12 stdlib-only runtime; `$0` external LLM API budget.
  - `SCHEMA_VERSION = "2"` (`schema.sql` untouched); Slice 1A/1B stay **100% write-free on `data/mimi.db`** (private manifests under `data/skill_effects/`, gitignored).
  - Global default `glossary_profile = "v2"` in `config/default_config.json`; `v3-safe-external-1` opt-in (`local_config.json` uses `v3-safe-external-1`).
  - `undo` / `undo --recover` 100% glossary- and profile-independent.
  - Zero forbidden literal `_legacy` anywhere in `src/`, `tests/`, `config/`, `README.md`, `mimi.bat`.
  - Zero copyrighted JP dumps, `workspace/`, `data/`, or `reports/` files committed to `ImaterialC/Leave-it-to-Mimi` or `ImaterialC/A`.
  - Always preserve untracked local files in `D:\Leave-it-to-Mimi`: `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `update_docs.py`, `local_config.json`.

---

## 2. Exact Verified Repository & Local State

| Repo / Path | Exact Verified State |
| :--- | :--- |
| `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`) | **`origin/main`:** `fd42204a1cd050272c248fc359a1a9f073b50d4f` (**PR #17 M-SKILL-01 Slice 1A merged**). **0 open PRs.**<br>Stale remote branches eligible for pruning: `feat/m-ops-01-dispatch-collect`, `feat/m-ops-01-agent-pack-ux`, `feat/m-skill-01-slice1a`.<br>**Local checkout note:** Local `D:\Leave-it-to-Mimi` was recovered cleanly and is currently on `feat/m-skill-01-slice1a` (`b2a1b0a8`). Next local Chores/work step should `git checkout main && git pull` to sync to `fd42204a` (keeping the 4 untracked local files intact). `data/mimi.db` is currently absent (intentional — regenerable product). |
| `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`) | **`origin/main`:** `56c68403ce894434a5a9406745e7c7900ca870e7` (`v1.0.124`, PR #179 **M-SKILL-01 Slice 0 merged** — 46 skill columns added: `action_6..20`, `depend_action_3..20`, `action_value_4..7`, 9 `unit_skill_data` slots, 13 all-zero unmapped census). |
| Native Derived MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`) | **Strictly read-only.** Rebuilt with Kyouka `v1.0.124`: `TruthVersion = 10071810`, DB SHA-256 `19d7c6d4499610cb846cdf1de142fd32148706ae1ab8aabfe7230b6ca7c66b90`, Adapter Contract SHA-256 `4104ad832ce424604a163aa2e003e0ec51e158e80f94341cf86310ab16b244dc`, Source CDB SHA-256 `cbdde085fc62128fa3e12192463e33b26be936ce9125a7c93d7149131d3ef019`, `decryption_outcome = "partial"` (`skipped_by_config` + `authenticated`), zero `-wal`/`-shm`/`-journal` sidecars. Legacy 5-slot backup preserved at `master_cdb_derived.db.bak`. |
| `ImaterialC/PriconneRe-TL` (`C:\[Gacha]\PriconneRe-TL`) | **Read-only** upstream corpus, glossary, and plugin docs at `4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5`.<br>Confirmed post-revamp skill references: `Character/KururuX.txt`, `Character/DaringTact.txt`, `Character/AlmondEye.txt`, `Character/GoldenShip.txt`.<br>Authoritative plugin docs: `src/BepInEx/plugins/README_PLUGINS_RUNTIME.md` and `src/BepInEx/plugins/README (AutoTranslator).md`. |
| `ImaterialC/A` (`D:\A`) | Shared AI coordination repo (`main` active; latest pre-handover commit `d2e969bda0695bc445068bbce084c11464bf1c54`). |
| `ImaterialC/Mimi` (`D:\Mimi`) | Private dedicated worker ecosystem repo (`D:\Mimi\jobs` configured in Mimi's `local_config.json`). |

---

## 3. Completed Milestones (Do NOT Repeat)

- **M-GCV3-01 / 02 / 03:** Canonical Glossary v3 + RT-08 Pilot + Operator Guide (`main@ed40c743`, Issue `#5` closed).
- **M-OPS-01:** Multi-mode dispatch/collect, single-folder Agent UX, external `ops.agent_jobs_dir`, pack-batch worker + hardening (`main@69dbbcf5`, `004b2b9a`, `bfb2f711`).
- **M-SKILL-01 Slice 0 (Kyouka `v1.0.124`):** Expanded derived MasterDB to 20 action slots, 20 depend slots, 7 value fields, 9 unit skill slots, and 13-zero census (`Kyouka@56c68403`, rebuilt DB verified in `ImaterialC/A@5d570643`).
- **M-SKILL-01 Slice 1A (Mimi PR #17 — `main@fd42204a`):**
  - Read-only `src/mimi/skill/` package (`provenance.py`, `assembly.py`, `inventory.py`, `reconstruct.py`, `cli.py`) + 9 parametrized invariant tests (`309 passed`, `ruff` PASS, `0` `_legacy`).
  - Verified live against rebuilt `10071810` (`19d7c6d4...`) + `PriconneRe-TL@4f1d8d28` (`ImaterialC/A@b5e529de`, Lead audit `ImaterialC/A@d2e969bd`):
    - **378 playable units**, **2,471 popups** (`2,399` direct + `72` RF), **2,462 unique playable skills** (`2,452` `READY_FOR_1B`, `19` `EMPTY_NO_VISIBLE_ACTIONS`, `0` `HELD`, `0` missing rows, `0` RF cycles).
    - **615 skills** use slots `6..20`; **1,345 unique lookups** / **171 shared groups** (`76` cast-time-divergent, `153` param-divergent) on both `initial` and `retry` forms.
    - **12/12 confirmed post-revamp rules PASS** (`python_re_reference_parity_only`) + **4/4 Akari (Angel) `113701` invariants PASS** (`1137001`/`1137003` global group size `22`, `1137002` independent captures + `24％`, `1137012`->`1137212` RF `min_lv=261, max_lv=-1`, `1137013` 4 consecutive actions with 3 identical texts mapped to captures `1..4`).
    - Interim **F-01 guard** live: ordinary `mimi extract`/`run` against the 20-slot DB is blocked pre-`WorkspaceStore` (`exit 3`, `EXTENDED_SKILL_DB_EXTRACT_GUARD`) until Slice 3 lands explicit ordinary vs skill column/export policy.
    - Negative checks PASS: stale 5-slot `.bak` (`exit 3`, `STALE_FIVE_SLOT_DB`), `--out-dir` under `PriconneRe-TL` (`exit 3`, `DATABASE_SAFETY_ERROR`, zero writes).

---

## 4. Authoritative Plugin & XUAT Runtime Reference (Do NOT Re-Ask)

Already verified and permanently documented in `C:\[Gacha]\PriconneRe-TL\src\BepInEx\plugins\README_PLUGINS_RUNTIME.md` and `README (AutoTranslator).md` (mirrored in `D:\Leave-it-to-Mimi\docs\ledger\PLUGINS_AND_SKILL_HOOKS.md`):

- **`PriconneTLFixup.dll` (`1.7.0.0`) — VERIFIED IL:**
  - `SkillTextStorePatch.Prefix` (`Elements.PartsUnitSkillDetailTextController.Initialize`): walks `_detailTextList`; resets `counter = 1, groupFlag = 1` on exact `"スキル効果"`; keeps `counter <= 2` separate; folds `counter > 2` onto previous item via zero-delimiter `String.Concat`. No `\n`/`\r`/space/bracket stripping.
  - `SkillPopupPatch.Postfix` (`Elements.PartsDialogUnitSkillDetail.display`): rebuilds `DetailLabel` via zero-delimiter `StringBuilder`, strips `U+3000` (`Replace("　", "")`), adjusts `UILabel` overflow/pivot/fontSize. Does NOT insert `\n` or strip LF/CR.
  - `TranslationPreprocessorPatch.Prefix` (`AutoTranslationPlugin.SetText`): repairs color tags, normalizes `"[- ]"`/`"[--]"` -> `"[-]"`, strips `U+2047`/`"unk>"`, calls `.Trim()`. Does NOT inject `\n` (all `\n` in English skill popups come directly from XUAT `.txt`).
- **`PriconneSkillTLFixup.dll` (`1.3.0.0`) — VERIFIED IL:**
  - `SkillTranslationPatch.Prefix` (`AutoTranslationPlugin.TranslateOrQueueWebJobImmediate`): exits early if whitespace, `IsCurrentlySettingText`, already cached, contains `※` (`U+203B`) or `[` (`U+005B`), or `IsEnglish(text)`. Otherwise strips LF only (`text.Replace("\n", "")`, preserving `\r`) and calls `TranslateOrQueueWebJobImmediate` with `allowStartTranslationImmediate=false, allowStartTranslationLater=false`.
- **`XUnity.AutoTranslator` (`5.6.1.0`) — Documented:**
  - `r:"^...$"` standard regexes, `${N}` replacement syntax, `IgnoreWhitespaceInNGUI=True`, 4-form whitespace lookup, regexes must NOT live in `_`-prefixed files, load order descending ordinal case-insensitive (`Text/Character/` sorts before `Text/0_MasterDB/SkillEffects/`).
- **Empirical reality on `10071810` (`b5e529de`):**
  - Across all `6,641` non-empty playable `skill_action.description` rows: **0** `\n`, **0** `\r`, **0** `U+3000`, **0** `※`, **0** `[`, **0** `{1+}` — so `initial` and `retry` lookup forms are **100% identical** for every current playable skill, and **12/12** confirmed post-revamp rules match verbatim.
- **Only remaining narrow runtime items explicitly marked UNVERIFIED in `README_PLUGINS_RUNTIME.md` §5 (plus Peer 2's 2-action note):**
  1. Game-side `Assembly-CSharp` `_detailTextList` assembly for edge cases not covered by the 12 confirmed 3+-action rules (specifically whether a 2-visible-action skill flushes as 1 combined label or 2 plates, and whether Unity dynamically injects `\n`/`U+3000`).
  2. Nested Harmony re-entry in `SkillTranslationPatch.Prefix` (relevant only if `\n` is present at runtime).
  - **Practical guidance for next AI:** Do NOT block or nag the owner over already-documented plugin mechanics. Because Slice 1A already stores **both** `initial` and `retry` lookup hashes and `12/12` empirical reconstruction passed, confirm concisely with the owner whether to **proceed directly to M-SKILL-01 Slice 1B** (`.NET` whole-popup regex compiler, reviewed action-type metadata table, encoding-safe offline `.NET` `Regex.Match`/`Match.Result` harness proven on all 12 references + Akari `1137001`/`1137002`/`1137003`) while deferring live in-game smoke verification to the actual compiled rules in an isolated pilot!

---

## 5. Key Pinned `ImaterialC/A` Artifacts & Immediate Next Actions

- **Master Plan:** `ImaterialC/A@0bad5c4c` (`Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md`)
- **Master Peer Synthesis:** `ImaterialC/A@787cba84` (`Mimi/Reviews/2026-12-20_M-SKILL-01_Peer_Review_Synthesis.md`)
- **Slice 1A Plan / Synthesis / Verification / Audit:**
  - Plan: `ImaterialC/A@5a488338`
  - Peer Synthesis & Runbook: `ImaterialC/A@2880271b`
  - Implementation Handoff: `ImaterialC/A@ea814fba`
  - Verification Report: `ImaterialC/A@b5e529de`
  - PR #17 Lead Audit: `ImaterialC/A@d2e969bd`

### Immediate Next Actions
1. **Confirm kickoff of M-SKILL-01 Slice 1B** (whole-popup `.NET` regex compiler + small reviewed metadata table for cast time / duration / radius + UTF-8-safe offline `.NET` `Regex.Match` / `Regex.Result` verifier on serialized-and-decoded XUAT rules across 2 unequal value sets + near-misses + 12 references + Akari `1137001`/`1137002`/`1137003`/`1137013`, plus upstream global collision resolution omitting only conflicting annotations).
2. **Keep local hygiene clean:** Before Slice 1B coding, have local checkout switch back to `main` and `git pull` (`fd42204a`), then branch `feat/m-skill-01-slice1b`. Keep Slice 1B **Plan** lean (Pre-Plan Minimalism: Goal + Pointers + explicit room for Smart Agent's critique/suggestions).
3. **Follow-on slices after 1B:** Slice 2 (`ops/` versioned `job_type` for clause-bound whole-popup AI grouping) -> Slice 3 (dedicated `0_MasterDB/SkillEffects/<Unit>Skill_<id>.txt` + `Shared.txt`, combined ordinary+skill staging, scoped orphan cleanup, full-export manual audit, and later optional reversible Merge/Split/Undo).
