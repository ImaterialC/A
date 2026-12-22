# Native Canonical Glossary v4 Integration Plan (`ImaterialC/Leave-it-to-Mimi`) — Rev 3

- **Date:** 2026-12-23 (Rev 3 — Locked Owner Decisions Q1–Q4 & Lead Review `96d860a7` Incorporated)
- **Target Repository:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `62b33dc5135a29876789a653679554215f7bcf72` + Phase 0 Reset commit)
- **Upstream Glossary Baseline:** `ImaterialC/PriconneRe-TL` `master` @ `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (v4 tree finalized at `52cec857e57f5665a72448cc8c3e17b201db7960`, unchanged in `b3b12ded`)
- **Local Read-Only DB Baseline:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (verified SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`)
- **References (`ImaterialC/A`):**
  - Handoff: `Mimi/Comms/2026-12-23_Glossary_v4_Integration_Handoff.md` (`5e76a997`)
  - Delivery Report: `PriconneRe-TL/Reports/2026-12-22_Glossary_v4_Master.md` (`6f7a19d6`)
  - Ack: `Mimi/Comms/2026-12-23_MIMI_Glossary_v4_Handoff_Ack.md` (`298d5cb8`)
  - Lead Plan Review (Rev 2): `Mimi/Reviews/2026-12-23_MIMI_Native_Glossary_v4_Plan_Review.md` (`96d860a7`)
- **Status:** Final Pre-Execution Plan (zero source-project mutations; ready for Phase 1 after Phase 0 Reset commit)

---

## 1. Executive Summary & Verified Ground Truth

Mimi will integrate **Canonical Glossary v4 (Option B — native multi-file `manifest.json` + 9 required domains)** cleanly with **zero v3 monolith shims and zero v2 runtime fallbacks**, optimizing simultaneously for **Agent Worker token efficiency** (~40–70% savings via multi-unit packing + Agent-only `[[1]]` wire aliasing + guarded zero-retry mechanical normalization) and **high Fan-TL translation quality** (full per-turn `["speakers", ...]` for compaction safety, `card` + `scene` + `time` register cues, multi-member group windows, and strict local `Assignment.finish()` + `fix_name()` enforcement).

### Verified Local Pre-Flight Facts
- `master_cdb_derived.db` SHA-256 = `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562` (exact match).
- Upstream local checks on `PriconneRe-TL@52cec857` (glossary tree identical to `b3b12ded`): `tools/glossary` (`88` passed, `1` skipped), `.github/scripts` (`22` passed), `validate_glossary.py --require-schema --require-supported-data-checks --db ...` (`PASSED`: `442` entries, `167` voices, `10` honorific slots), `units.resolve(db)` (`465` units, `470` `comment_sources`, `10` `comment_members`, `0` unresolved/unknown).
- `config/extraction_schema.json:173-206` **already extracts** `unit_comments.{id,unit_id,target_unit_id,use_type,voice_id}` and `room_unit_comments.{unit_id,trigger,voice_id,time,face_id}` into `entries.context_json` -> **zero extraction schema edit and zero `SCHEMA_VERSION = "2"` bump needed**.
- `103001` verified as **Ninon (`1095`, `ニノン`, `ショーグン -> Shogun`)**; `106601` = Inori (`1058`).
- `C:\[Gacha]\PriconneRe-TL` retains `133` pre-existing unstaged deletions under `0_MasterDB/` -> clean git worktree mandatory for Phase 4 pilot.

---

## 2. Locked Owner Decisions (Q1–Q4) & Critical Evaluation of Technical Guardrails

### 2.1 Locked Decisions
1. **Q1 (`global_masterdb.py` — 100% Global `20230330` Coverage Preserved):**
   - Preserve 100% of approved Global categories (`skill` names, equipment/items/furniture, monsters, UI/in-game glossary, character intros, HomeScreen/GuildHouse comments; keeping character names, `skill_data.description`, `skill_effects`, and JP-revamped rows excluded as today).
   - Do **not** discard Global rows to AI over Crunchyroll spellings; keep `import-global` explicitly isolated from the post-Global v4 AI pipeline (retaining logged spelling normalization strictly inside `global_masterdb.py` backed by v4 domains, with **zero** prose replacement in `Assignment`, `fix_name`, or worker pipelines).
2. **Q2 (Phase 0 Hard Delete / Reset Commit):**
   - Owner commits/pushes the local Hard Delete / Reset work (`ImaterialC/A@c6d6969b`) to `Leave-it-to-Mimi` `main` before Phase 1 kickoff; Phase 1 starts with a clean `main` pre-check.
3. **Q3 (Wire Token Encoding — Option 1 Locked, Agent-Scoped):**
   - `packs/<workpack_id>.workpack.json`, **ZIP**, and **GitHub** transports remain on **canonical `[[G_F_1001:san]]`** so pack files stay self-contained and all 3 transports feed one unified canonical `[[G_...]]` contract into `collector.py` / `importer.py` / `Assignment.finish()`.
   - **Agent Worker Protocol v2.1** (`worker.py batch`/`step`) deterministically maps each window's 1–6 unique `[[G_...]]` tokens (first-appearance order) to `[[1]]..[[K]]` (fallback to verbatim `[[G_...]]` if raw JP literally contains `[[<digit>]]`), emits `["tok", {"[[1]]": "Ouji-han (M)"}]`, persists `"aliases"` inside `.worker.counts.json["pending_batch"]` (and hashes `[slots, aliases]` into the 8-hex batch token for deterministic crash/retry recovery), and expands `[[1]] -> [[G_...]]` before saving checkpoints.
   - Eliminates the `G` prefix from model view (preventing `G-<Name>` corruption), cuts placeholder tokens by **~60–70%**, and explicitly measures literal-name leakage rate (`<= 2%` target) in the Phase 4 live-AI pilot.
4. **Q4 (Speaker Profiles Across Turns — Full Per-Turn Emission Locked):**
   - **Drop `spk_ref` delta.** Always emit full `["speakers", {eid: profile}]` for active speakers in each turn so mid-session Agent context compaction can never cause silent voice amnesia. Multi-unit cohesive packing (`<= 4` speakers/window) already delivers the ~40–55% turn reduction.

### 2.2 Critical Refinement of the Deterministic Mechanical Auto-Fixer (`worker.py step`)
Runs inside `worker.py step` **before** failing audit, strictly on **non-protected text segments** (splitting around `PROTECTED_SPAN_RE` and `[[...]]` tokens so Unity/NGUI tags, `{0}`, `%s`, `%3D`, and skill `{1}`/`►` are never touched), logging a compact `"norm": K` counter in `["ok", ...]`:

| Rule | Exact Safe Scope | Critical Edge-Case Guardrail (Pushback Against Naive Implementation) |
| :--- | :--- | :--- |
| **Ellipsis** | `…` / `……` -> `...` | Collapse consecutive `…` to single `...` (never `......`). Safe on ordinary & skill text. |
| **Full-width spaces & ASCII punct** | `\u3000` -> ` `, `！？，：；（）` -> `!?,:;()`, collapse horizontal multi-spaces | Preserves `\n` line breaks and outer strip; never mutates inside protected tags. |
| **Japanese long dashes** | Ordinary text ONLY: 2+ consecutive `─` (`U+2500`), `—` (`U+2014`), `―` (`U+2015`) -> single em-dash `—` (verified rendered 353× in `PriconneRe-TL` Event English) | **NEVER** convert katakana prolonged sound mark `ー` (`U+30FC`), which would mask real Japanese kana leaks! Excluded from `skill_effects`. |
| **Alias bracket whitespace** | Agent Protocol v2.1 ONLY: horizontal-space-only `[[ 1 ]]` -> `[[1]]` (`[ \t]+`, zero `\n`) | Allowed **only** when the trimmed integer is an active alias expected in that exact slot. **NEVER** repair canonical `[[G_...]]` syntax (preserves `CONTRACT.md §4`), never guess unknown IDs, never repair `[1]`, `[[1`, or `[[1:san]]`. |
| **Trailing character flair (`♪`, `☆`, `♡`, `★`)** | **`context == "dialogue"` ONLY** (never `ui`, `unit_name`, `profile`, `skill_effects`) | **Conservative guardrails:** (1) exclude `★` if adjacent to any digit in JP (`★6`/`★3` rarity); (2) trigger **only** when the exact trailing JP symbol appears **0 times** anywhere in English (prevents duplicating moved flair); (3) **never** append outside a closing Unity/NGUI tag (`</color>`, `[-]`) or non-trivial quote wrapper (insert cleanly before a plain trailing `"` or skip); (4) replace a redundant trailing `.` before appending (`"Nice to meet you."` -> `"Nice to meet you♪"` while keeping `!`/`?`). Because flair is stylistic (not a hard `step` error), skipping ambiguous endings has zero retry cost and zero corruption risk. |

### 2.3 Native Stdlib Port (`src/mimi/glossary/`) + Upstream Differential Parity
- Direct runtime import of `PriconneRe-TL/tools/glossary/` is rejected (violates stdlib-only `python -P` isolation, `CONTRACT.md §6` safe-external bounds/fixed regexes, and fails on Mimi's `newline_strip.rhs_fields` via `worker.py:121,132`).
- Port natively into 100% stdlib `src/mimi/glossary/` tagged with `PINNED_UPSTREAM_REV = "b3b12dedc33a9ba6d0c340cfe92c627c94198b7f"`, separate non-newline structural protected spans from newline policy (`"exact"|"strip_rhs"|"adaptive"`) in `Assignment.finish()`, fix `protocol.py`'s outdated `XU003_RE`, and enforce `tests/test_glossary_v4_parity.py` against `PriconneRe-TL@b3b12ded/tools/glossary/`.
- Recommend upstream moves Python-hardcoded DB exceptions (`111031`, `116331`, `105702`, `132803/132804`, `190901/192101/192501`, `120402/120602`, Uzuki `1060`) into declarative `units.json`/`rules.json` fields in a future rev.

---

## 3. End-to-End Pipework & Component Architecture

```mermaid
flowchart TB
    subgraph RO["Read-Only External Inputs"]
        V4TREE[("PriconneRe-TL/docs/glossary/<br/>manifest.json + 9 domains (@ b3b12ded)")]
        KDB[("master_cdb_derived.db<br/>SHA-256 5164c01f...562")]
    end

    subgraph STAGE["1. Staged Pinning & Resolution (src/mimi/glossary/)"]
        VAL["catalog.py + validator.py<br/>Strict JSON, 9 domains, §6 bounds, in-memory rule_view"]
        STG["staged.py -> revisions/<tree_sha256>/ + atomic active.json<br/>(retains LKG on any validation/DB error)"]
        RES["units.py -> RO units.resolve(db)<br/>seasonal + comment_sources + comment_members + diffs"]
    end

    subgraph SYNC["2. Sync, Materialize & Isolated Global Import"]
        EXT["extractor.py + relations.py<br/>file_stem from units.resolve(); raw context_json preserved"]
        MAT["materialize.py (v4) + ownership.py<br/>Unambiguous displays; unknown_suffixes -> review"]
        GIMP["global_masterdb.py (Q1)<br/>100% Global 20230330 preserved; logged swap isolated from AI"]
    end

    subgraph PACK["3. Local Assignment & Multi-Transport Dispatch"]
        SPL["splitter.py + binding.py + runner/pipeline.py + env_builder.py<br/>Speaker-safe dedup; scene ordering; tree+DB SHA pinning"]
        ASSN["assignment.py -> 1 Assignment(snapshot) per workpack<br/>unit_comments: raw unit + target; room_unit_comments: raw unit"]
        PRIV["LOCAL PRIVATE STATE (never sent to worker):<br/>dispatch/<run>/assignments/<wp>.assignment.json"]
        AGT["Agent Protocol v2.1 (ops/protocol.py + agent_job.py)<br/>Multi-unit <=4 spk, FULL speakers/turn (Q4), card+scene+time,<br/>[[1]] alias (persisted in pending_batch) + guarded normalizer<br/>-> deterministic expand to canonical [[G_...]]"]
        ZGH["ZIP / GitHub Transports<br/>Canonical [[G_...]] directly"]
    end

    subgraph COL["4. Local Finish, Review Routing, Export & Undo"]
        FIN["collector.py + importer.py + validator.py + warning_review.py<br/>Local Assignment.finish(); standalone literal fix_name() (0 AI retries)<br/>hold (unchanged) / flags (DRAFT ack-gated) / pass (REVIEWED)"]
        EXP["xuat/exporter.py + archiver.py<br/>Immutable LHS keys, XU003 barrier -> 0_MasterDB/<br/>2-hash write-ahead apply + 100% glossary-independent undo"]
    end

    V4TREE --> VAL --> STG --> RES --> EXT & MAT & ASSN
    KDB --> RES & EXT
    EXT --> SPL --> ASSN
    ASSN --> PRIV --> FIN
    ASSN --> AGT --> FIN
    ASSN --> ZGH --> FIN
    FIN --> EXP
```

### Protocol v2.1 Wire Example (Agent Transport)
```json
["batch","a1b2c3d4","ordinary",42,{"saved":0,"held":0,"rem":42}]
["speakers",{"1108":{"en":"Maho","pronoun":"she","calls_yuuki":"Ouji-han (王子はん)","tone":"...","tl_guidance":"..."}}]
["tok",{"[[1]]":"Ouji-han (M)"}]
["section","guildhouse_maho_101001_p01",{"table":"room_unit_comments","field":"description","ctx":"dialogue","card":"Maho","scene":"guildhouse_tap","spk":1108,"strip_nl":true}]
[1,"[[1]]、お疲れさんどす♪"]
[2,"あのリンちゃんって子は…",{"unc":["Rin"]}]
```
- **Context attribution (`EXPLICIT_FIELD_CONTEXTS`, 100% of 87 fields):** `unit_comments.description` (`unit=raw unit_id`, `comment_target=raw target_unit_id or None`, `"dialogue"`), `room_unit_comments.description` (`unit=raw unit_id`, `"dialogue"`), `*_navi_comment.description` (`unit=None, speaker=None`, `"dialogue"`), literal name fields (`"unit_name"`), profile (`"profile"`), UI (`"ui"`), `skill_effects` (`r:"^...$"=` unmasked v4 term/avoid guidance only), `confirmed_mentions` strictly `(entry_id, source_sha256)`-keyed.
- **Review routing:** `gaps` -> `reports/glossary_v4/assignment_gaps_<run_id>.json`; `hold` -> prior record unchanged + `review_queue_<run_id>.json` (blocked); `flags` -> `DRAFT` with `validation_json.v4_flags` blocked until drift-detecting `warning_review` ack; standalone literal `fix_name` -> logs `before` into `translation_history` + `fix_name_log.jsonl`, singular `flag` -> review, `0` automatic AI retries.

---

## 4. Phased Implementation Roadmap (Zero Mid-Migration Build Breakage)

| Phase | Scope & Deliverables | Build / Test Continuity Guarantee |
| :--- | :--- | :--- |
| **Phase 0: Baseline Hygiene** | Owner commits/pushes verified Hard Delete / Reset (`c6d6969b`) to `Leave-it-to-Mimi` `main`. Pre-check clean `git status` at Phase 1 kickoff. | Clean `main` baseline |
| **Phase 1: Native v4 Core (`src/mimi/glossary/`)** | Add `src/mimi/glossary/{__init__,contexts,catalog,validator,staged,units,placeholder,assignment}.py` + synthetic `conformance_vectors.json` + ported `test_v4.py` + `test_glossary_v4_parity.py`. | Strictly additive; existing `pytest` + new v4 suites 100% green |
| **Phase 2: Extraction, Materialization, Global & Reset Wiring** | Add `GlossaryV4Config` / `v4-safe-external-1` in `config.py`, `src/mimi/db/readonly_snapshot.py`, v4 paths in `relations.py`, `extractor.py`, `materialize.py`, `ownership.py`, `global_masterdb.py` (Q1 100% Global preserved), and `reset.py` (cache cleanup). **Keep legacy v2/v3 modules intact until Phase 3 completes.** | Zero broken imports; existing `pytest` + live 51-table `auto-sync` smoke 100% green |
| **Phase 3: Protocol v2.1, Full Caller Cutover & Legacy Deletion** | Rewire `splitter.py`, `binding.py`, `ops/{manifest,protocol,agent_job,collector,auto_flow}.py`, `workpack/{importer,validator,warning_review,env_builder}.py`, `runner/pipeline.py`, `skill/workflow.py`, `audit/auditor.py`, `xuat/exporter.py`, `cli.py`, `config/default_config.json`. Cut over to sole profile `v4-safe-external-1` (fail-closed on legacy v2/v3 DBs) and **delete all 7 legacy v2/v3 modules (`glossary_sync.py`, `glossary_v3*.py`, `v3_batching.py`) + obsolete v2/v3-only tests** in the final Phase 3 commit. | Full `pytest` 100% green + token/turn benchmark (`>= 35%` turn reduction, `>= 50%` placeholder savings) |
| **Phase 4: Bounded Clean-Worktree Pilot & Acceptance Gate** | Isolated live-AI pilot on clean `PriconneRe-TL@b3b12ded` worktree, literal-name leakage audit, human translation quality review, `validate_xunity.py`, and glossary-independent `mimi undo` rollback verification. | Signed-off Pilot Acceptance Report in `ImaterialC/A` before bulk rollout |

---

## 5. Acceptance Test & Bounded Live-AI Pilot Plan

1. **Upstream Local Contract Checks:** `unittest discover -s tools/glossary`, `unittest discover -s .github/scripts`, `validate_glossary.py --require-schema --require-supported-data-checks --db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`.
2. **Mimi Conformance, Parity & Regression Matrix:** `conformance_vectors.json` (honest profile reporting per `§10`), ported `test_v4.py`, live DB parity vs. `PriconneRe-TL@b3b12ded`, plus explicit coverage for:
   - Unknown costume suffix (preserves voice, flags suffix once, `Unit_<uid>` stem)
   - Group member targets (`180801`/`180831` `120402`/`120602`, `180901` `121701`/`121801`, invalid `999999` gap)
   - Ambiguous bare `Rin` vs. `リン（デレマス）` vs. Uzuki `1060` cue vs. per-line `confirmed_mentions=[1130]`
   - Ordinary `雪` (snow), unknown NPC, repeated/unsolicited line ID, broken placeholder (`[[1]]` & `[[G_...]]`), changed XUnity key
   - `newline_strip.rhs_fields` + `Assignment.finish()`, standalone literal `fix_name` (`before` log + singular `flag`), staged failure retaining LKG, clean-slate rejection of legacy v2/v3 `mimi.db`
   - `pending_batch` `aliases` crash-recovery round-trip, full per-turn `["speakers", ...]` emission, ZIP/GitHub canonical `[[G_...]]` transport, mechanical auto-fixer guardrails (ellipsis, `──`->`—` vs. katakana `ー` untouched, dialogue-only flair skipping tags/already-present flair/UI `★6`, `[[ 1 ]]` vs. canonical `[[G_...]]` never repaired), Global `20230330` preservation, and glossary-independent `mimi undo`.
3. **Bounded Live-AI Pilot (`D:\Mimi-Pilot\PriconneRe-TL-clean`, ~150–250 lines):**
   - **Anna (`100901` + `113201`)** — seasonal derivation, same-owner multi-unit packing, `card: "Anna (Summer)"`, `comment_sources` (`*31`/`*61`/`*02`).
   - **Little Lyrical (`180801`) / Akino & Saren (`180901`)** — multi-member `comment_target` switching in one window.
   - **Maho (`101001`) + Maho (GuP) (`139301`)** — Kyoto-ben/`Ouji-han` (`[[1]]` savings + literal-name leakage audit `<= 2%`) vs. GuP crossover isolation.
   - **Ninon (`103001` -> `1095`)** — speaker-gated `ショーグン` -> `Shogun`.
   - **Uzuki (`112401`) / Rin (`102601`)** — `Rin` disambiguation + `unconfirmed` review queue routing.
   - **Nebbia (`190901`) / Nakayoshi X Mk-II (`192101`)** — dialogue-only `comment_sources`.
   - Execute `auto-sync` -> `auto-start --mode agent` -> live AI translation via `worker.py batch`/`step` -> `auto-collect-apply` -> human quality review of real translated English -> `validate_xunity.py` (`0` new findings) -> `mimi undo --latest` with glossary cache temporarily moved aside (`git status` 100% clean).
