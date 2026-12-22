# Native Canonical Glossary v4 Integration Plan (`ImaterialC/Leave-it-to-Mimi`) — Rev 2

- **Date:** 2026-12-23 (Rev 2 — Forged for Agent Worker Token Efficiency & Translation Quality)
- **Target Repository:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `62b33dc5135a29876789a653679554215f7bcf72`)
- **Upstream Glossary Baseline:** `ImaterialC/PriconneRe-TL` `master` @ `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (v4 tree finalized at `52cec857e57f5665a72448cc8c3e17b201db7960`, unchanged in `b3b12ded`)
- **Local Read-Only DB Baseline:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (verified SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`)
- **Handoff References (`ImaterialC/A`):**
  - `Mimi/Comms/2026-12-23_Glossary_v4_Integration_Handoff.md` (`5e76a997`)
  - `PriconneRe-TL/Reports/2026-12-22_Glossary_v4_Master.md` (`6f7a19d6`)
  - `Mimi/Comms/2026-12-23_MIMI_Glossary_v4_Handoff_Ack.md` (`298d5cb8`)
- **Mode:** `/plan` Architecture & Implementation Design (zero source-project mutations; awaiting owner approval)

---

## 1. Executive Summary & Verified Baseline Audit

### 1.1 Owner Clean-Slate Mandate
Mimi will integrate **Canonical Glossary v4 (Option B — native multi-file `manifest.json` + 9 required domains)** cleanly from day one with **zero v3 monolith (`glossary.json`) shims and zero v2 runtime fallbacks**. Existing v2/v3 modules (`glossary_sync.py` loader, `glossary_v3*.py`, `v3_batching.py`) will be retired completely, and any legacy v2/v3 `data/mimi.db` snapshot will fail closed cleanly with instructions to run `mimi reset --scope db` + `mimi auto-sync`.

### 1.2 Live Local Verification (Read-Only Pre-Flight)
All upstream contract checks were executed locally against `C:\[Gacha]\PriconneRe-TL` (`52cec857`, glossary tree byte-identical to `origin/master` `b3b12ded`) and `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`:

| Check | Result | Notes |
| :--- | :--- | :--- |
| `master_cdb_derived.db` SHA-256 | **MATCH** (`5164c01f...562`) | Exact match to reference replay DB |
| `unittest discover -s tools/glossary` | **88 passed, 1 skipped** | Matches `6f7a19d6` delivery report |
| `unittest discover -s .github/scripts` | **22 passed** | Matches `6f7a19d6` delivery report |
| `validate_glossary.py --require-schema --require-supported-data-checks --db ...` | **PASSED** (`442` entries, `167` voices, `10` honorific slots) | `jsonschema` installed in dev Python 3.12; `tiktoken` not installed |
| `units.resolve(db)` live snapshot | `465` units, `470` `comment_sources`, `10` `comment_members` | `0` `unknown_suffixes`, `0` `unresolved_sources`, `0` `unresolved_dialogue`, `0` `unresolved_targets`, `0` `missing_guidance` |
| `master_cdb_derived.db` comment & register audit | `unit_comments`: `4,659` (`3,935` `use_type=1`, `724` `use_type=2` birthday; `88` `target_unit_id > 0`; `2,509` alternate IDs) · `room_unit_comments`: `9,373` (`2,896` `trigger=1` idle/soliloquy, `3,711` `trigger=2` tap, `2,766` `trigger=3` furniture; `405×3` time-of-day; `1,041` alternate/guest/furniture IDs) · `0` shared JP collisions across distinct speakers | Exposes high-value register metadata missing from upstream `worker.py` and confirms `comment_sources` coverage |
| Live voice & masking benchmark | `167` voices avg `281 B` (max `421 B`); `Maho_101001_room`: `28×` `[[G_M_2012]]` (`1` uniq token, `+224` chars); `Inori_103001_home`: `24×` `[[G_M_2008]]` (`2` uniq tokens, `+184` chars); `LittleLyrical_180801_home`: `20×` (`6` uniq tokens, `3` speakers); `Anna_113201`: `0` tokens across `36` lines | Proves real windows have **0–6 unique tokens** repeated heavily, making compact window-local aliasing + multi-unit packing huge token wins |
| `D:\Leave-it-to-Mimi` working tree | **DIRTY (uncommitted Hard Delete / Reset work from `ImaterialC/A@c6d6969b`)** | Modified: `src/mimi/cli.py`, `src/mimi/ops/auto_flow.py`; untracked: `src/mimi/ops/reset.py`, `tests/test_reset.py` |
| `C:\[Gacha]\PriconneRe-TL` working tree | **DIRTY (`133` pre-existing unstaged deletions under `0_MasterDB/`)** | Clean checkout/worktree mandatory for pilot exports |

---

## 2. Forged Self-Critique: Agent Worker Token Efficiency & Translation Quality

Rev 2 critically audits both Rev 1 and upstream `tools/glossary/worker.py` + Mimi's `ops/protocol.py` across **5 architectural levers**:

### Lever 1 — Window-Local Compact Wire Aliasing (`[[1]]` -> Local Canonical `[[G_...]]`)
- **Critique of Rev 1:** Putting verbatim `[[G_F_1001:san]]` / `[[G_M_2012]]` directly on the LLM wire costs `~7–9` tokens per occurrence in BOTH input and output (e.g., `28×` `[[G_M_2012]]` in Maho's GuildHouse pack = `~196` output tokens vs `~56–84` tokens), breaks natural reading cadence, and risks digit/slot typos that trigger expensive **5k–20k token** `worker.py step` retry turns.
- **Forged Solution:**
  - Because real MasterDB windows contain only **0–6 unique tokens** (often repeated 15–30 times), `worker.py` transparently aliases each unique `[[G_...]]` token in the active window to **`[[1]]`, `[[2]]`, ...** (`~2–3` tokens/occurrence, zero collision with Unity `<...>`, NGUI `[b]`/`[FF0000]`, skill `{1}`/`$1`, `%s`, or `=`; automatic fallback to verbatim `[[G_...]]` if raw JP literally contains `[[<digit>]]`).
  - The window header emits the exact readable English + gender/number meaning once:
    ```json
    ["tok",{"[[1]]":"Ouji-han (M)","[[2]]":"Kyaru-san (F)"}]
    ```
  - `worker.py step` validates `[[1]]` syntax/membership/structured counts and **deterministically expands `[[1]] -> [[G_M_2012]]`** when saving checkpoints, so local `Assignment.finish()` receives **100% canonical `[[G_...]]` strings** with zero custom dialect inside `src/mimi/glossary/`.
  - **Result:** **~60–70% fewer placeholder tokens** on input & output, near-zero typo retry turns, better LLM `a`/`an`/possessive/pronoun accuracy, and 100% `CONTRACT.md` parity.

### Lever 2 — Eliminating Multi-Turn Conversation Resend Bloat (The #1 Token Cost)
- **Critique of Current `protocol.py`:** In an Agent session, every turn re-sends the entire prior conversation. Current `protocol.py:1146` forces a turn boundary whenever `next_unit != win_unit` — even between `Anna (100901)` and `Anna (Summer) (113201)` (same speaker `1055`!) or small 12–24 line packs — AND re-emits the full `281 B` `["speaker", ...]` JSON on every single turn.
- **Forged Solution:**
  1. **Multi-Unit Cohesive Window Packing:** Pack same-owner seasonal variants together and pack small adjacent unit packs into one window up to `60 entries / 3,500 JP chars / 12 KB`, **capped at `<= 4` distinct speakers per window** (preserving persona sharpness while cutting turn count by **~40–55%**).
  2. **Session-Scoped Speaker Delta (`speakers` vs `spk_ref`):** Track `sent_speakers` (`{eid: profile_sha}`) in `.worker.counts.json`. Inside an uninterrupted `worker.py step` chain, emit full `["speakers", {eid: profile}]` only once per speaker and compact 5-token `["spk_ref", {eid: "Anna"}]` on subsequent turns. On any standalone `worker.py batch` call (new session / resume / compaction), **always emit full `["speakers", ...]`** so voice guidance is never lost.
  3. **Zero False Retry Loops:** Keep `worker.py step` strict on objective defects (syntax, tags, placeholders, `[[1]]` membership, structured counts, `enforce="error"` avoid hits, JP/TL-note/dummy/collapse leaks, `.NET` skill regex) while deferring subjective/waivered dialogue drops to local `Assignment.finish()`.

### Lever 3 — High-Impact, Near-Zero-Token Translation Quality Cues (`card` + `scene`)
- **Critique of Upstream `worker.py`:** `Assignment.payload()` omits the card's costume/variant (`Anna (Summer)`, `Maho (Dream Park)`) and drops `unit_comments.use_type` and `room_unit_comments.trigger`/`time` — causing models to guess seasonal themes or mistranslate Guildhouse soliloquies (`trigger=1`, 3rd-person internal thoughts) as direct 2nd-person dialogue.
- **Forged Solution (~4 tokens per 20-line section):**
  - Hoist `"card": "<snapshot.units[uid].display>"` once in the `["section", ...]` header.
  - Sort dialogue rows by `(use_type/trigger, time, id)` and hoist `"scene"` once per section:
    - `unit_comments`: `"home"` (`use_type=1`) | `"birthday"` (`use_type=2`)
    - `room_unit_comments`: `"guildhouse_idle"` (`trigger=1`, internal monologue/soliloquy) | `"guildhouse_tap"` (`trigger=2`, direct address to Yuuki) | `"guildhouse_furniture"` (`trigger=3`, reacting to furniture), plus `"time": "morning"|"afternoon"|"night"` when `time in (1, 2, 3)`.
  - Preserve Fan-TL honorifics & romaji vocative kinship (`Onii-chan`, `Onee-chan`, `Kishi-kun`, `Aruji-sama`, `Ouji-han`, `Shogun`) explicitly in a tightened ~320-token `PROMPT.txt`.
  - Keep `unc` (`unconfirmed`) non-blocking on the worker wire (translate naturally by context; local `Assignment.finish()` routes unconfirmed mentions to `flags` for human review without wasting worker holds).

### Lever 4 — Native 100% Stdlib Port (`src/mimi/glossary/`) vs. Direct Import
- **Why Direct Import of `PriconneRe-TL/tools/glossary/` Is Rejected:**
  1. Violates Mimi's Hard Invariant #1 (100% stdlib, `python -P` isolation; treats `PriconneRe-TL` strictly as read-only data).
  2. Violates `CONTRACT.md §6` safe-external rules (upstream compiles candidate regexes, lacks resource bounds, relies on optional `jsonschema`).
  3. Upstream `worker.py:121,132` hard-holds on any `=\r\n` and includes `\n` in `PROTECTED_SPAN_RE`, which falsely hard-holds Mimi's `newline_strip.rhs_fields` (`room_unit_comments.description`, `unit_data.comment`) and `adaptive_newlines`.
- **Criticism of Upstream `tools/glossary/`:** `units.py` and `worker.py` hardcode game-data exceptions in Python (`111031`, `116331`, `105702`, `132803/132804`, `190901/192101/192501`, `120402/120602`, Uzuki `1060`).
- **Forged Mitigation:** Port natively to 100% stdlib `src/mimi/glossary/` tagged with `PINNED_UPSTREAM_REV = "b3b12ded..."`, separate structural protected spans from newline policy in `Assignment.finish()`, fix `protocol.py`'s outdated `XU003_RE`, and enforce a dev-time **differential parity test (`tests/test_glossary_v4_parity.py`)** comparing Mimi 1:1 against `PriconneRe-TL@b3b12ded/tools/glossary/`. Recommend upstream moves those data exceptions into `units.json`/`rules.json` in a future revision.

### Lever 5 — `global_masterdb.py` Prose Swap Tension & Speaker-Safe Dedup
- **Speaker-safe deduplication:** Partition `dialogue` dedup by `(key_collapsed_sha, resolved_speaker_entity_id)`; force `speaker=None, unit=None` if any future patch creates a multi-speaker shared JP key in `Z_Shared.txt`.
- **`global_masterdb.py` prose swap:** `apply_best_effort_glossary_swap` mutates 2023 Crunchyroll prose (`Karyl -> Kyaru`), conflicting with `CONTRACT.md` Rev 3 (*"Never apply blanket replacements to prose"*). Owner to choose **Option A (Recommended — Strict v4: skip Global rows with `enforce="error"` avoid hits so AI translates them cleanly)** vs. **Option B (Default OFF, explicit opt-in strictly inside `import-global` with logged review)**.

---

## 3. Target Architecture & End-to-End Pipework

```mermaid
flowchart TB
    subgraph RO["Read-Only External Inputs (Never Mutated)"]
        V4TREE[("PriconneRe-TL/docs/glossary/<br/>manifest.json + 9 domain JSONs<br/>(pinned @ b3b12ded)")]
        KDB[("master_cdb_derived.db<br/>SHA-256 5164c01f...562")]
    end

    subgraph STAGE["1. Staged Pinning & Validation (mimi/glossary/staged.py)"]
        COPY["Stage copy of manifest + 9 domains<br/>(reject symlinks, traversal, co-located glossary.json)"]
        VAL["Native v4 Catalog + Safe-External Validator<br/>(in-memory rule_view only; zero second glossary on disk)"]
        RESOLVE["units.resolve(db, staged_dir)<br/>(read-only SQLite; seasonal + comment_sources + comment_members)"]
        ACT["Atomic active.json pointer switch<br/>data/glossary_v4/revisions/<tree_sha256>/<br/>(retain LKG on any failure)"]
    end

    subgraph SYNC["2. Sync, Snapshot & Materialize (mimi auto-sync)"]
        EXT["extract/extractor.py + relations.py<br/>51 tables / 87 fields; units.file_stem from resolved snapshot<br/>record glossary_sha256 + db_sha256 in snapshots"]
        MAT["workpack/materialize.py (v4)<br/>Materialize unambiguous unit names;<br/>defer unknown_suffixes & display_issue to review"]
        GIMP["extract/global_masterdb.py<br/>v4 avoid audit (Owner Q1 policy)"]
        SSYNC["skill/state.py (unchanged .NET popup assembly)"]
    end

    subgraph PACK["3. Local Assignment & Dispatch (mimi auto-start)"]
        SPL["workpack/splitter.py<br/>Character-cohesive packs; speaker-safe dedup; scene ordering"]
        ASSN["mimi/glossary/assignment.py<br/>1 Assignment(snapshot) per workpack<br/>unit_comments: unit + comment_target<br/>room_unit_comments: unit; structured: ui/profile/unit_name"]
        PRIV["LOCAL PRIVATE STATE (never sent to worker):<br/>assignments/<wp_id>.assignment.json<br/>(original JP, ledger, gaps, unconfirmed, digests)"]
        PROJ["WORKER PAYLOAD ONLY (Protocol v2.1 JSONL):<br/>speakers/spk_ref delta, [[1]] tok map, terms, card+scene, masked text"]
    end

    subgraph WORK["4. Worker Protocol v2.1 Loop (Isolated Job Dir)"]
        WBAT["worker.py batch<br/>Compact JSONL (<=12KB; multi-unit <=4 spk; [[1]] aliases)"]
        LLM["AI Worker<br/>Translates masked lines preserving [[1]] verbatim"]
        WSTEP["worker.py step<br/>Check [[1]]/tags/placeholders/TL_NOTE/.NET;<br/>expand [[1]] -> canonical [[G_...]] into checkpoints"]
    end

    subgraph COL["5. Local Finish, Review Routing & Apply (mimi auto-collect-apply)"]
        FIN["Assignment.finish(line_id, orig_key, escaped_val)<br/>Verify key/binding/digests; restore [[G_...]];<br/>localized suffix dedup; guardrails + avoid"]
        FIX["Assignment.fix_name()<br/>Standalone literal name fields ONLY;<br/>log before; singular flag -> review; 0 AI retries"]
        ROUTE{"Finish Outcome"}
        HOLD["hold -> keep record unchanged;<br/>route to FLAGGED / hold report"]
        FLAG["flags -> store restored candidate as DRAFT;<br/>block export until warning_review ack"]
        PASS["clean -> XUAT codec + XU003 scan -> REVIEWED"]
        EXP["xuat/exporter.py + archiver.py<br/>Immutable LHS keys -> 0_MasterDB/<br/>2-hash write-ahead apply + glossary-independent undo"]
    end

    V4TREE --> COPY --> VAL --> RESOLVE --> ACT
    KDB --> RESOLVE & EXT & SSYNC
    ACT --> EXT & MAT & GIMP & ASSN
    RESOLVE --> EXT & MAT & ASSN
    EXT --> SPL --> ASSN
    ASSN --> PRIV
    ASSN --> PROJ --> WBAT --> LLM --> WSTEP
    WSTEP -- "Collected canonical [[G_...]] checkpoints" --> FIN
    PRIV --> FIN
    FIN --> ROUTE
    ROUTE -- "hold" --> HOLD
    ROUTE -- "flags" --> FLAG
    ROUTE -- "clean" --> PASS --> EXP
    FIX --> ROUTE
```

---

## 4. Detailed Subsystem Design

### 4.1 Native Stdlib Package (`src/mimi/glossary/`) & Config Cutover
- **`catalog.py`**: Strict JSON (`_unique`, no `NaN`/`Infinity`, no symlinks/traversal, `§6` resource bounds: max `4 MiB`/file, `10,000` entries, `65,536` chars/input, `512` ledger items/line), `manifest.json` v4 verification (`schema_version == 4`, exact 9 domains, rejects co-located `glossary.json`), `domains(*names)`, `unit_links()`, `compute_tree_sha256()`, transient in-memory `rule_view()`.
- **`validator.py`**: Pure-stdlib semantic + `§6` safe-external checks (fixed placeholder declarations, exact single `TL_NOTE_LEAK` rule bound to local code, `validate_candidate_conflicts`, `validate_display_conflicts`, ID ranges, acyclic `replaced_by`, embedded voice ownership).
- **`staged.py`**: Content-addressed `data/glossary_v4/revisions/<tree_sha256>/` + atomic `os.replace()` on `data/glossary_v4/active.json` after full tree + `units.resolve(db)` validation; retains LKG on any failure.
- **`units.py`**: Read-only `units.resolve(db, root)` (`mode=ro`, `PRAGMA query_only=ON`, `PRAGMA trusted_schema=OFF`), caching `data/glossary_v4/resolved_units_<gsha12>_<dsha12>.json`, emitting `reports/glossary_v4/units_resolve_report.{json,md}` (`unknown_suffixes`, `unresolved_sources`, `unresolved_dialogue`, `unresolved_targets`, `missing_guidance`, `changes()`).
- **`placeholder.py` & `assignment.py`**: Safe-external canonical `[[G_...]]` engine (`absent self_ref_style -> soft_flag` per `CONTRACT.md §4`), `to_local_state()` / `from_local_state()`, newline-policy-aware `finish()`, and standalone literal `fix_name()`.
- **Config (`src/mimi/config.py`, `config/default_config.json`)**: Sole profile `GLOSSARY_PROFILE_V4 = "v4-safe-external-1"` (`contract_revision=3`, `schema_version=4`), `glossary_dir` (env `MIMI_GLOSSARY_DIR`), `glossary_v4` (`cache_dir`, `pinned_revision`, `pinned_tree_sha256`, `require_clean_staged_validation`).

### 4.2 Field Attribution, Protocol v2.1 Wire Format & Review Routing
- **Attribution (`EXPLICIT_FIELD_CONTEXTS`, 100% of 87 fields):**
  - `unit_comments.description`: `unit=ctx["unit_id"]`, `comment_target=ctx["target_unit_id"] or None`, `context="dialogue"`.
  - `room_unit_comments.description`: `unit=ctx["unit_id"]`, `comment_target=None`, `context="dialogue"`.
  - `*_navi_comment.description`: `unit=None, speaker=None`, `context="dialogue"` (never infer from `character_id`).
  - Literal name fields (`unit_data`/`unit_profile`/`unit_background.unit_name`, enemy names, `*_navi_comment.character_name`, `caravan_buddy.name`): `context="unit_name"`, `unit=None, speaker=None`.
  - Profile (13 fields) -> `"profile"`; UI (59 fields) -> `"ui"`; whole-popup `skill_effects` (`r:"^...$"=`) -> unmasked v4 term/avoid guidance only.
  - `confirmed_mentions`: empty `()` unless explicit per-line `(entry_id, source_sha256)`-bound human confirmation exists.
- **Protocol v2.1 Example Wire Output:**
  ```json
  ["batch","a1b2c3d4","ordinary",42,{"saved":0,"held":0,"rem":42}]
  ["speakers",{"1108":{"en":"Maho","pronoun":"she","calls_yuuki":"Ouji-han (王子はん)","tone":"...","tl_guidance":"..."}}]
  ["tok",{"[[1]]":"Ouji-han (M)"}]
  ["section","guildhouse_maho_101001_p01",{"table":"room_unit_comments","field":"description","ctx":"dialogue","card":"Maho","scene":"guildhouse_tap","spk":1108,"strip_nl":true}]
  [1,"[[1]]、お疲れさんどす♪"]
  [2,"あのリンちゃんって子は…",{"unc":["Rin"]}]
  ```
- **Review & Export Routing:**
  - `gaps` -> `reports/glossary_v4/assignment_gaps_<run_id>.json` (line continues without invented persona).
  - `hold` -> prior record left unchanged, logged to `reports/glossary_v4/review_queue_<run_id>.json`, **BLOCKED** from export.
  - `flags` -> restored candidate saved as `DRAFT` (`validation_json.v4_flags`, `needs_review=True`), **BLOCKED** from export until drift-detecting `warning_review` acknowledgement.
  - `fix_name` (standalone literal name fields only) -> logs `before` into `translation_history` + `reports/glossary_v4/fix_name_log.jsonl`; singular `flag` routes to review; **0 automatic AI retries**.
  - `0_MasterDB/` export verifies `source_sha256` binding, immutable LHS keys, final `XU003_LEAK_RE` + `TL_NOTE_LEAK` scan, and preserves **100% glossary-independent `mimi undo`**.

---

## 5. Phased Implementation Roadmap

| Phase | Scope & Deliverables | Key Files | Exit Gate |
| :--- | :--- | :--- | :--- |
| **Phase 0: Baseline Hygiene** | Commit/isolate verified local Hard Delete / Reset work (`c6d6969b`). Lock Owner Decisions Q1–Q3. | `cli.py`, `ops/auto_flow.py`, `ops/reset.py`, `tests/test_reset.py` | Clean `git status` on `main` |
| **Phase 1: Native v4 Core & Staged Pinning** | Build `src/mimi/glossary/{catalog,validator,staged,units,placeholder,assignment,contexts}.py`; config cutover to `v4-safe-external-1`; offline `conformance_vectors.json` + ported `test_v4.py` + live parity tests vs. `PriconneRe-TL@b3b12ded`. | `src/mimi/glossary/*`, `src/mimi/config.py`, `config/default_config.json`, `tests/test_glossary_v4*.py` | Conformance + `test_v4.py` port + live DB parity 100% green |
| **Phase 2: Extraction, Materialization & v2/v3 Removal** | Rewire `relations.py`, `extractor.py`, `materialize.py`, `xuat/ownership.py`, `global_masterdb.py`, `ops/reset.py`; **delete** all 7 legacy v2/v3 modules; fail-closed check on legacy v2/v3 `mimi.db`. | `src/mimi/extract/*`, `src/mimi/workpack/materialize.py`, `src/mimi/xuat/ownership.py`, `src/mimi/ops/reset.py` | Live 51-table `auto-sync` smoke (`0` warnings, `units_resolve_report` generated) |
| **Phase 3: Worker Protocol v2.1, `Assignment` & Review Routing** | Rewire `splitter.py`, `binding.py`, `ops/manifest.py`, `ops/protocol.py` (v2.1 `[[1]]` alias + multi-unit `<=4` spk + `spk_ref` delta + `card`/`scene` + fixed `XU003_LEAK_RE`), `ops/agent_job.py`, `ops/collector.py`, `workpack/{importer,validator,warning_review}.py`, `skill/workflow.py`, `audit/auditor.py`. | `src/mimi/workpack/*`, `src/mimi/ops/*`, `src/mimi/skill/workflow.py`, `src/mimi/audit/auditor.py` | Full `pytest` green + token/turn benchmark (`>= 35%` turn reduction, `>= 50%` placeholder savings) |
| **Phase 4: Bounded Real-Job Pilot & Acceptance Gate** | Clean `PriconneRe-TL@b3b12ded` worktree pilot (6 targeted units + 1 guest source), live AI translation review, `validate_xunity.py`, glossary-independent `mimi undo` rollback verification. | Isolated pilot config & clean worktree | Signed-off Pilot Acceptance Report in `ImaterialC/A` |

---

## 6. Bounded Real-Job Pilot & Acceptance Test Plan

Bulk rollout remains **HOLD** until all checks pass:
1. **Upstream Local Checks:** `unittest discover -s tools/glossary`, `unittest discover -s .github/scripts`, `validate_glossary.py --require-schema --require-supported-data-checks --db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`.
2. **Mimi Conformance, Parity & 12-Case Regression Matrix:** `conformance_vectors.json` (honest profile reporting per `§10`), ported `test_v4.py`, live DB parity vs. `PriconneRe-TL@b3b12ded`, plus explicit tests for: unknown costume suffix, group member target (`180801`/`180831`/`180901` + invalid `999999`), ambiguous bare `Rin` + Uzuki `1060` + `confirmed_mentions`, ordinary `雪` (snow), unknown NPC, repeated/unsolicited line ID, broken placeholder (`[[1]]` & `[[G_...]]`), changed XUnity key, `newline_strip.rhs_fields` + `Assignment.finish()`, standalone `fix_name` (`before` + singular `flag`), staged validation failure retaining LKG, clean-slate v2/v3 DB rejection, session `spk_ref` delta + fresh-resume full re-emission, and glossary-independent `mimi undo`.
3. **Bounded Live-AI Pilot on Clean Worktree (`D:\Mimi-Pilot\PriconneRe-TL-clean`):**
   - Cohort (~150–250 lines): **Anna (`100901` + `113201`)**, **Little Lyrical (`180801`) / Akino & Saren (`180901`)**, **Maho (`101001`) + Maho (GuP) (`139301`)**, **Inori (`103001`)**, **Uzuki (`112401`) / Rin (`102601`)**, **Nebbia (`190901`) / Nakayoshi X Mk-II (`192101`)**.
   - Execute `auto-sync` -> `auto-start --mode agent` -> live AI translation via `worker.py batch`/`step` -> `auto-collect-apply` -> human quality review of actual translated English -> `validate_xunity.py` (`0` new findings) -> `mimi undo --latest` (with glossary cache temporarily moved aside) -> verify clean `git status`.

---

## 7. Open Owner Decisions Before Phase 1 Implementation

1. **Q1 (`global_masterdb.py` prose swap):** Choose **Option A (Recommended — Strict v4: skip Global rows with `enforce="error"` avoid hits)** vs. **Option B (Default OFF, explicit opt-in strictly inside `import-global`)**.
2. **Q2 (Phase 0 Reset commit):** Confirm committing verified local Hard Delete / Reset work (`c6d6969b`) on `Leave-it-to-Mimi` `main` before Phase 1.
3. **Q3 (Wire Token Encoding):** Confirm **Option 1 (Recommended — Window-local compact wire alias `[[1]]` expanded deterministically by `worker.py` to canonical `[[G_...]]` before local `Assignment.finish()`)** vs. **Option 2 (Verbatim `[[G_F_1001:san]]` on worker wire)**.
