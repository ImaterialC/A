# Native Canonical Glossary v4 Integration Plan (`ImaterialC/Leave-it-to-Mimi`)

- **Date:** 2026-12-23
- **Target Repository:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `62b33dc5135a29876789a653679554215f7bcf72`)
- **Upstream Glossary Baseline:** `ImaterialC/PriconneRe-TL` `master` @ `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (v4 glossary tree finalized at `52cec857e57f5665a72448cc8c3e17b201db7960`, unchanged in `b3b12ded`)
- **Local Read-Only DB Baseline:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (verified SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`)
- **Handoff References (`ImaterialC/A`):**
  - `Mimi/Comms/2026-12-23_Glossary_v4_Integration_Handoff.md` (`5e76a997`)
  - `PriconneRe-TL/Reports/2026-12-22_Glossary_v4_Master.md` (`6f7a19d6`)
  - `Mimi/Comms/2026-12-23_MIMI_Glossary_v4_Handoff_Ack.md` (`298d5cb8`)
- **Mode:** Architecture & Implementation Design (zero source-project mutations in this step)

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
| `master_cdb_derived.db` comment counts | `unit_comments`: `4,659` (`88` with `target_unit_id > 0`; `2,509` alternate IDs not in `unit_data`) · `room_unit_comments`: `9,373` (`1,041` alternate/guest/furniture IDs not in `unit_data`) | Confirms massive speaker-coverage gain over v3 (`comment_sources` covers `*31`/`*61`/`*02`/`132803`/`132804`/`190901`/`192101`/`192501`, plus exception `190801`) |
| `D:\Leave-it-to-Mimi` working tree | **DIRTY (uncommitted Hard Delete / Reset work from `ImaterialC/A@c6d6969b`)** | Modified: `src/mimi/cli.py`, `src/mimi/ops/auto_flow.py`; untracked: `src/mimi/ops/reset.py`, `tests/test_reset.py` |
| `C:\[Gacha]\PriconneRe-TL` working tree | **DIRTY (`133` pre-existing unstaged deletions under `0_MasterDB/`)** | Clean checkout/worktree mandatory for pilot exports |

---

## 2. Architectural Opinions, Criticisms & Key Design Decisions

This section addresses concrete tensions discovered by inspecting both `tools/glossary/` and Mimi's live codebase. Each item states a clear recommendation and alternatives.

### Decision 1 — Direct Consumption vs. Native Stdlib Port of `tools/glossary/`
- **Options Evaluated:**
  1. *Direct runtime import of `PriconneRe-TL/tools/glossary/`* (via `sys.path` / `importlib`).
  2. *Pure clean-room port* inside Mimi without upstream differential testing.
  3. **RECOMMENDED — Native 100% Stdlib Port (`src/mimi/glossary/`) + Upstream Differential Parity Test Harness.**
- **Why Direct Runtime Import Should Be Rejected:**
  1. **Violates Mimi's Hard Invariant #1 (stdlib-only) & Isolation Boundary:** `mimi.bat`/`mimi.ps1` run `python -P` and treat `PriconneRe-TL` strictly as read-only *data*, never as executable Python imported into Mimi's runtime. A `git pull` in `PriconneRe-TL` would silently mutate Mimi's runtime code without running Mimi's test suite.
  2. **Violates `CONTRACT.md §6` Safe-External Rules:** Upstream `tools/glossary/glossary_placeholder.py` directly compiles regexes from candidate JSON (`re.compile(p["pattern"], re.IGNORECASE)`), enforces no byte/entry/work limits, and `validate_glossary.py` relies on optional third-party `jsonschema`. Mimi must enforce fixed local regexes (`TL_NOTE_LEAK`, `TOKEN_RE`, `XU003_LEAK_RE`), strict file/entry bounds, duplicate-key & symlink rejection, and zero third-party runtime dependencies.
  3. **Wire-Encoding & `newline_strip` Incompatibility in Upstream `worker.py`:** See Criticism #2 below — upstream `worker.Assignment.finish()` cannot be called verbatim on Mimi's decoded multiline strings or `newline_strip.rhs_fields` entries without falsely holding valid translations.
- **Criticism of Upstream `tools/glossary/` (Recommend Feedback to Glossary Lead):**
  - `units.py` (lines 64–67, 87–89, 94–98, 102–109, 167–168) and `worker.py` (lines 95–99) embed **hardcoded game-data exceptions in Python code** (Yuni `111031` missing slot 10, Chieru `116331` swapped slots 7/8, Djeeta `105702` job-change script, Lyrael `132803`/`132804` furniture reactions, guest/furniture IDs `190901`/`192101`/`192501`, Little Lyrical target aliases `120402`/`120602`, and Uzuki `1060` Rin cue).
  - *Risk:* Any consumer porting the contract can silently drift if upstream adds a new bond-story exception in Python without bumping the contract revision.
  - *Mitigation in Mimi:* Port those exact pinned rules into `src/mimi/glossary/` tagged with `PINNED_UPSTREAM_REV = "b3b12dedc33a9ba6d0c340cfe92c627c94198b7f"`, **AND** run an automated differential parity test in Mimi's dev suite (`tests/test_glossary_v4_parity.py`, skipped only when `PriconneRe-TL` / DB are absent) that compares Mimi's `units.resolve()` and `Assignment` outputs 1:1 against `PriconneRe-TL/tools/glossary/`! Also suggest to Glossary Lead that future revisions move those data exceptions into declarative fields in `units.json` / `rules.json`.

### Decision 2 — `worker.Assignment` Masked Lifecycle vs. Mimi's Worker Protocol v2 (`ops/protocol.py`)
- **Critical Friction Found in Code Inspection:**
  1. **Escaped vs. Decoded Strings & `newline_strip.rhs_fields` Conflict:**
     - Upstream `worker.py:121` hard-holds on `any(c in value for c in "=\r\n")` (assuming XUnity-escaped wire strings), AND `worker.py:132` hard-holds whenever `PROTECTED_SPAN_RE.findall(source) != PROTECTED_SPAN_RE.findall(report.restored_en)`.
     - Because `PROTECTED_SPAN_RE` includes `\\n|\r\n|\r|\n`, **every** `room_unit_comments.description` and `unit_data.comment` entry (where Mimi's `newline_strip.rhs_fields` intentionally collapses `\n` to spaces for clean in-game word-wrap!) AND every entry using Protocol v2 `adaptive_newlines` would be **falsely hard-held** (`"protected spans changed"`) by verbatim `worker.py`!
  2. **Pre-Existing Bug in `src/mimi/ops/protocol.py:33`:**
     - `protocol.py` currently defines `XU003_RE = re.compile(r"(?:XU003|\{\{\s*[A-Za-z0-9_]+\s*\}\})")`, which does **not** match `[[G_...]]` or bare `G_F_1001` remnants! (`xuat/rhs_scanner.py:15` has the exact `CONTRACT.md §5` regex, but `protocol.py` did not.)
  3. **Single-Speaker Limitation in Current `ops/manifest.py` + `ops/protocol.py`:**
     - Current Protocol v2 emits at most one `["speaker", ...]` per window and breaks windows whenever speakers differ — which cannot represent **group comment packs (`180701`–`181101`, `180731`–`181131`)** where 2–3 members (`target_unit_id`) speak within one unit's `unit_comments`!
- **Recommended Design — Worker Protocol v2.1 (Masked-Token Native + Multi-Speaker Scoped JSONL):**
  - **Adopt `[[G_...]]` masking via `Assignment` for all ordinary literal workpacks** (retaining `skill_effects` as unmasked term-guidance-only because skill popups compile to `r:"^...$"=` regexes and use `{1}`/`{2}` capture slots — per `CONTRACT.md`, regex keys stay outside `Assignment`).
  - **Run `Assignment.add()` on XUnity-escaped source strings** (so `shadow_view` over literal `\n`, `%3D` protection, and `conformance_vectors.json` parity are 100% exact), while presenting decoded text (with `\n` preserved in JSON strings) in Protocol v2.1 if needed — or even cleaner, keep standard JSON string `\n` on the wire and escape to XUnity form at the `Assignment` boundary.
  - **Fix the `newline_strip` / `PROTECTED_SPAN_RE` tension cleanly:** Partition protected-span comparison inside Mimi's `Assignment.finish()` into:
    - *Non-newline structural spans* (Unity/NGUI tags, `{0}`, `%s`, `%d`, `%3D`) — **strictly invariant** (hard `hold` on any mismatch).
    - *Newline spans* — strictly invariant unless `strip_rhs_newlines=True` (in which case RHS must contain `0` newlines per `newline_strip.rhs_fields`) or `adaptive_newlines=True` (enforced by Mimi's explicit line-break bounds).
  - **Upgrade Protocol v2 JSONL to v2.1 multi-speaker & token-map lines:**
    - `["speakers", {"1055": {"en": "Anna", "pronoun": "she", "self_ref_style": "...", "tone": "...", "calls_yuuki": "...", "tl_guidance": "..."}}]` (only speakers referenced in this window).
    - `["tokens", {"[[G_F_1001:san]]": "Kyaru-san"}]` (only tokens appearing in this window — gives the model full grammatical/spelling clarity while keeping restoration 100% deterministic).
    - `["terms", [["ランドソル", "Landosol"]]]` (active unmasked terms in this window).
    - `["section", label, {"table": "...", "field": "...", "ctx": "dialogue", "spk": 1055, "strip_nl": true}]`
    - `[1, "<masked JP>", {"spk": 1078, "unc": ["Rin"]}]` (row overrides emitted only when differing from section defaults).
  - **Maintain strict payload isolation:** The worker job directory receives **only** the projected payload (never original unmasked JP keys, occurrence ledgers, `gaps`, `source_entry_id`, or raw glossary JSONs). `worker.py step` enforces syntactic token validity (valid `[[G_...]]` syntax, token membership in that slot's expected token set, exact counts for `ui`/`profile`/`unit_name`, zero unclosed `[[G_` or bare `G_F_1001` remnants), while authoritative restoration + dialogue waiver adjudication + avoid-rule checks run **locally** in `collector.py` / `importer.py` using the immutable locally persisted `Assignment` session!

### Decision 3 — Deduplication vs. Speaker Attribution Safety (Critical Subtle Trap)
- Today `splitter.py` deduplicates rows sharing identical `key_collapsed_sha` into one representative + `linked_entries`.
- **Trap:** If two `unit_comments` or `room_unit_comments` rows share identical JP text (e.g., short exclamations or repeated greetings) across **different speakers**, attributing Speaker A to the shared representative would apply Speaker A's voice AND Speaker A's speaker-gated protagonist address (`Shogun`, `Kishi-sa`) to Speaker B!
- **Design Rule:**
  1. For `SINGLE_UNIT` dialogue entries, partition deduplication keys by `(key_collapsed_sha, resolved_speaker_entity_id)` when they stay inside single-unit scope (and check whether any shared-key collision occurs at export time).
  2. Whenever a `key_collapsed_sha` spans `>= 2` distinct resolved speakers (which XUAT forces into a single global entry in `Z_Shared.txt` anyway!), **force `speaker=None, unit=None, comment_target=None`** so speaker-specific voice and gated protagonist addresses never leak across characters!

### Decision 4 — Tension with `global_masterdb.py` Prose Swapping (Owner Decision Needed)
- Currently `src/mimi/extract/global_masterdb.py:244-333` (`apply_best_effort_glossary_swap`) runs a regex find-and-replace over 2023 Crunchyroll English **prose** (`Karyl -> Kyaru`, `Kyoka -> Kyouka`, `Kuka -> Kuuka`) to preserve zero-token Global coverage (`18,076` rows).
- **Contract Tension:** `CONTRACT.md` Rev 3 & `README.md` state: *"Use `fix_name` only for a whole literal name field. Record the returned previous spelling on correction. Never apply blanket replacements to prose."*
- **Two Explicit Options (Owner to Choose Before Phase 2):**
  - **Option A (Recommended — Strict v4 Contract Compliance):** Disable prose swapping in `global_masterdb.py` by default. Audit imported Global rows against v4 `enforce="error"` avoid rules: rows with forbidden Crunchyroll spellings in prose are **skipped** (left `UNTRANSLATED` for AI translation via `Assignment`), while literal name fields remain excluded from Global import (`DEFAULT_GLOBAL_EXCLUDE_FIELDS`) and handled by v4 materialization / `fix_name`.
  - **Option B (Explicit Opt-In Global Normalizer):** Keep `global_masterdb.prose_swap: false` by default (strict v4), allowing the owner to explicitly opt in via `local_config.json` *only* for unambiguous `avatar_name` `mode="auto"` `enforce="error"` single-word swaps during `import-global`, with every modified row logged for review and **zero** prose replacement anywhere in `Assignment`, `fix_name`, or worker pipelines.

### Decision 5 — Pre-Flight Hygiene on Uncommitted Hard Delete / Reset (`c6d6969b`)
- `D:\Leave-it-to-Mimi` currently has uncommitted, verified Reset code (`src/mimi/ops/reset.py`, `tests/test_reset.py`, `cli.py`, `auto_flow.py`).
- **Recommendation:** Commit and push the Hard Delete / Reset feature to `main` (or isolate it on its own PR) **first**, before opening Phase 1 of Glossary v4. Then update `reset.py` in Phase 2 so `--scope db` and `--scope all` also clean `data/glossary_v4/resolved_units_*.json` caches (while leaving LKG staged glossary revisions intact unless `--scope all` clears them cleanly).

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
        GIMP["extract/global_masterdb.py<br/>v4 avoid audit (no blanket prose swap by default)"]
        SSYNC["skill/state.py (unchanged .NET popup assembly)"]
    end

    subgraph PACK["3. Local Assignment & Dispatch (mimi auto-start)"]
        SPL["workpack/splitter.py<br/>Unit-cohesive packs; speaker-safe dedup"]
        ASSN["mimi/glossary/assignment.py<br/>1 Assignment(snapshot) per workpack<br/>unit_comments: unit + comment_target<br/>room_unit_comments: unit; structured: ui/profile/unit_name"]
        PRIV["LOCAL PRIVATE STATE (never sent to worker):<br/>assignments/<wp_id>.assignment.json<br/>(original JP, ledger, gaps, unconfirmed, digests)"]
        PROJ["WORKER PAYLOAD ONLY (batch.payload() -> Protocol v2.1 JSONL):<br/>speakers, tokens, terms, masked text, spk, unc"]
    end

    subgraph WORK["4. Worker Protocol v2.1 Loop (Isolated Job Dir)"]
        WBAT["worker.py batch<br/>Compact JSONL (<=12KB; multi-speaker & token map)"]
        LLM["AI Worker<br/>Translates masked lines preserving [[G_...]] verbatim"]
        WSTEP["worker.py step<br/>Syntactic [[G_...]] check + structured count check<br/>+ tags/placeholders/TL_NOTE/.NET skill check"]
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
    WSTEP -- "Collected responses" --> FIN
    PRIV --> FIN
    FIN --> ROUTE
    ROUTE -- "hold" --> HOLD
    ROUTE -- "flags" --> FLAG
    ROUTE -- "clean" --> PASS --> EXP
    FIX --> ROUTE
```

---

## 4. Detailed Subsystem Design

### 4.1 Manifest/Domain Pinning, Tree Digest & Staged Validation (`src/mimi/glossary/`)

Create a dedicated, 100% stdlib package `src/mimi/glossary/` replacing all v2/v3 glossary modules:

| Module | Responsibility |
| :--- | :--- |
| `catalog.py` | Strict JSON parser (`_unique` duplicate-key rejection, `NaN`/`Infinity` rejection, symlink & path-traversal rejection, byte-size bounds), `manifest.json` v4 verification (`schema_version == 4`, exact 9 domain keys, lowercase `[a-z][a-z0-9_-]*\.json` filenames, hard error if `glossary.json` exists alongside `manifest.json`), isolated `domains(*names)` reader, `unit_links()` validator, and transient in-memory `rule_view()` (never persisted to disk). |
| `validator.py` | Pure-stdlib full structural + semantic + `CONTRACT.md §6` safe-external validator over the native tree and transient `rule_view()`: exact fixed placeholder declarations, exact single `TL_NOTE_LEAK` rule (bound to fixed local regex, never compiling external regexes), candidate conflict detection (`validate_candidate_conflicts`), display conflict detection (`validate_display_conflicts`), ID ranges, deprecation acyclicity, voice ownership, and documented finite resource bounds (max file size, max entries, max surfaces, max input length, max ledger items). |
| `staged.py` | Content-addressed staged activation under `data/glossary_v4/`: computes deterministic 10-file `glossary_sha256` (SHA-256 of canonical JSON mapping `"manifest.json"` and each of the 9 domain keys to its raw file SHA-256), stages into a temp directory, runs `validator.py` + `units.resolve(derived_db_path, staged_dir)`, moves to immutable `data/glossary_v4/revisions/<glossary_sha256>/`, and atomically swaps `data/glossary_v4/active.json` via `os.replace()`. On **any** missing file, revision mismatch (when `pinned_revision` is set), validation error, or DB resolve error, aborts cleanly and retains the last working revision in `active.json`. |
| `units.py` | Port of `tools/glossary/units.py`: strict read-only SQLite connection (`mode=ro`, `PRAGMA query_only=ON`, `PRAGMA trusted_schema=OFF`), exact reference/exception validation, `comment_members` (group member cards + Little Lyrical target aliases + complete target-set alternate home-screen reuse), seasonal variant derivation via unique base + kana + actor evidence (unknown suffix preserves `owner` and sets `display=None`), dialogue-only `comment_sources` (`*31`/`*61` home blocks, `*02` alternate rooms, `132803`/`132804` Lyrael furniture, `190901`/`192101`/`192501` guildhouse guests/furniture), `changes(previous, current)` diffing, and persisted snapshot caching at `data/glossary_v4/resolved_units_<gsha12>_<dsha12>.json`. |
| `placeholder.py` | Port of `tools/glossary/glossary_placeholder.py` with `CONTRACT.md §6` safe-external hardening: fixed `TOKEN_RE`, `LEAK_RE` (`XU003`), `TL_NOTE_LEAK`, `PROTECTED_SPAN_RE`, `FIRST_PERSON_EN_RE`; shadow-view `jp_exclude`; `katakana_word` + trailing elongation; targeted katakana/`騎士` stutter guards; 10 honorific slots with `suffix_lexeme_excludes`; localized duplicate-suffix dedup at the confirmed occurrence; strict `self_ref_style` safe-external handling (absent `self_ref_style` -> `soft_flag`, never silent `first_person` waiver, per `CONTRACT.md §4` safe-external table!); and finite per-input/ledger bounds. |
| `assignment.py` | Port of `tools/glossary/worker.py` (`Assignment`) extended with serialization (`to_local_state()` / `from_local_state()`) for Mimi's multi-step dispatch/collect lifecycle, `newline_strip`-aware protected-span validation, strict `finish()` returning typed `FinishResult(status="pass"|"flag"|"hold", value, flags, hold_reason)`, and surgical `fix_name()` for standalone literal character-name fields only. |

#### Configuration Contract (`config/default_config.json` & `src/mimi/config.py`)
- Retire `GLOSSARY_PROFILE_V2` and `GLOSSARY_PROFILE_V3` completely.
- Introduce `GLOSSARY_PROFILE_V4 = "v4-safe-external-1"` (`CONTRACT_REVISION = 3`, `SCHEMA_VERSION = 4`) as the **sole** supported runtime profile.
- Replace `glossary_path` (file) with `glossary_dir` (directory containing `manifest.json`; default `<priconne_tl_root>/docs/glossary`; env `MIMI_GLOSSARY_DIR`), plus optional `glossary_v4` block:
  ```json
  "glossary_profile": "v4-safe-external-1",
  "glossary_dir": "",
  "glossary_v4": {
    "cache_dir": "data/glossary_v4",
    "pinned_revision": "",
    "pinned_tree_sha256": "",
    "require_clean_staged_validation": true
  }
  ```
- Fail closed if `glossary_dir` points to a file (`glossary.json`) or contains a co-located `glossary.json`.

### 4.2 Local `units.resolve()` Snapshotting & Fingerprint Binding
- **Rebuild trigger:** Whenever `active_glossary_sha256 != cached.glossary_sha256` **OR** `live_db_sha256 != cached.db_sha256`.
- **Recorded Fingerprints (Zero SQLite Schema Bump — stays on `SCHEMA_VERSION = "2"`):**
  - `snapshots.provenance_json["glossary_v4"]`:
    ```json
    {
      "profile": "v4-safe-external-1",
      "contract_revision": 3,
      "schema_version": 4,
      "tree_sha256": "<64-hex>",
      "upstream_git_rev": "b3b12dedc33a9ba6d0c340cfe92c627c94198b7f",
      "resolved_units_sha256": "<64-hex>",
      "counts": {"units": 465, "comment_sources": 470, "comment_members": 10, "unknown_suffixes": 0, "unresolved_sources": 0}
    }
    ```
  - `WorkpackBindingRecord` (`binding.py`): pins `profile="v4-safe-external-1"`, `contract_revision=3`, `db_sha256`, `glossary_sha256` (10-file tree SHA-256), `resolved_units_sha256`, and `matcher_version="v4-assignment-1"`.
  - Dispatch `manifest.json` (`ops/manifest.py`): pins the same tuple (`db_sha256`, `glossary_sha256`, `resolved_units_sha256`, `profile`) so any retry or collection runs against the exact pinned inputs and rejects drift.
- **Reports emitted on every snapshot rebuild (`reports/glossary_v4/`):**
  - `units_resolve_report.json` + `.md`: `unknown_suffixes` (grouped once per suffix with affected unit IDs), `unresolved_sources`, `unresolved_dialogue`, `unresolved_targets`, `missing_guidance`, and `units.changes(previous, current)` diff.
- **Unit File Routing & Name Materialization (`relations.py` + `materialize.py`):**
  - `relations.py` reads `snapshot["units"][str(uid)]` for `unit_name_en` (`display or ""`) and derives `file_stem` from `display` (collision-suffixed with `_{uid}`), falling back deterministically to `Unit_<uid>` when `display is None` (e.g., unknown costume suffix — **without** dropping the character's `owner` or voice guidance!).
  - `materialize.py` materializes unambiguous literal unit names directly from `snapshot["units"]` (entries where `display` is non-empty and `display_issue is None`), while deferring unknown-suffix / ambiguous-base names cleanly without blocking export.

### 4.3 `worker.Assignment` Batch Lifecycle & Protocol v2.1 Alignment

#### Field Context & Attribution Matrix (87 Fields — 100% Explicit)
Keep `EXPLICIT_FIELD_CONTEXTS` covering all 87 extracted `(source_table, field_path)` pairs:
- **`unit_comments.description`** (`context="dialogue"`):
  - Read raw `unit_id` and `target_unit_id` from `entries.context_json` (NEVER Mimi's normalized `primary_unit_id`!).
  - Pass `unit=raw_unit_id`, `comment_target=(raw_target if raw_target > 0 else None)`.
  - Handles standard units (`100901`), seasonal units (`113201`), alternate blocks (`*31`, `*61` via `comment_sources`), and group comments (`180701`–`181101`, `180731`–`181131` via `comment_members`).
- **`room_unit_comments.description`** (`context="dialogue"`):
  - Read raw `unit_id` from `entries.context_json`.
  - Pass `unit=raw_unit_id`, `comment_target=None`.
  - Handles standard/seasonal units, `*02` alternate rooms, `132803`/`132804` Lyrael furniture, `190801` Karin exception, `190901`/`192101`/`192501` guildhouse guests/furniture, and group member room cards (`120401`, etc.).
- **`event_navi_comment.description`, `seven_navi_comment.description`, `caravan_navi_comment.description`** (`context="dialogue"`):
  - Pass `unit=None, speaker=None` (these tables use `character_id` outside `units.resolve()` dialogue tables; never infer speaker from numeric prefix).
- **Literal name fields** (`unit_data.unit_name`, `unit_profile.unit_name`, `unit_background.unit_name`, `unit_enemy_data.unit_name`, `talent_quest_enemy_parameter.name`, `abyss_enemy_parameter.name`, `*_navi_comment.character_name`, `caravan_buddy.name`):
  - `context="unit_name"`, `unit=None, speaker=None`.
  - Eligible for v4 deterministic materialization (playable/exception units) or standalone `fix_name()` post-check (never prose).
- **Profile fields** (`unit_data.comment`, `unit_profile.*`, `unit_background.bg_name`, `unit_enemy_data.comment`, `enemy_comment_override.comment`):
  - `context="profile"`, `unit=None, speaker=None`.
- **UI / Equipment / Item / Quest / Story / Skill Name & Desc fields** (59 fields):
  - `context="ui"`, `unit=None, speaker=None`.
- **Whole-popup `skill_effects` packs (`r:"^...$"=`):**
  - Outside `Assignment` masking (per `CONTRACT.md`, regex keys bypass placeholder masking). Use v4 domain catalog (`characters`, `guilds`, `locations`, `terms`) for unmasked term guidance + `enforce="error"` avoid auditing only.
- **`confirmed_mentions`:**
  - Empty `()` by default. If an operator supplies explicit per-line confirmations in an optional local review file (`data/glossary_v4/confirmed_mentions.json`), each entry MUST be keyed by `(entry_id, source_sha256)` — **never** by `rowid` and **never** carried across a changed `source_sha256` or dump!

#### Payload Isolation & Wire Format (Protocol v2.1)
1. **Local Private State (`workspace/dispatch/<run_id>/assignments/<workpack_id>.assignment.json`):**
   - Stores `glossary_sha256`, `db_sha256`, `resolved_units_sha256`, `binding_sha256`, `gaps`, and per-line `{entry_id, xunity_key, source_sha256, context, speaker, unit, comment_target, masked_jp, ledger, active_unmasked_terms, stutter_skips, unconfirmed, strip_rhs_newlines}`.
   - Stored strictly inside Mimi's private dispatch folder — **never** copied into `jobs/<worker_id>/`, ZIP bundles, or GitHub boards.
2. **Projected Worker Packet (`packs/<workpack_id>.workpack.json` -> `worker.py batch` JSONL):**
   - Contains **only** `batch.payload()` data (`lines` with masked text + optional `spk` / `unc`, `speakers` map, `tokens` map, `terms` list) plus Mimi's structural entry metadata (`placeholders`, `tags`, `strip_rhs_newlines`, `repair` hints).
   - `worker.py batch` emits compact JSONL (`<= 12,000` UTF-8 bytes/window):
     ```json
     ["batch","a1b2c3d4","ordinary",24,{"saved":0,"held":0,"rem":24}]
     ["speakers",{"1055":{"en":"Anna","pronoun":"she","tone":"...","calls_yuuki":"...","tl_guidance":"..."}}]
     ["tokens",{"[[G_F_1001:san]]":"Kyaru-san","[[G_M_2008]]":"Shogun"}]
     ["terms",[["シグルド","Sigurd"],["ランドソル","Landosol"]]]
     ["section","homescreen_anna_113201_p01",{"table":"unit_comments","field":"description","ctx":"dialogue","spk":1055}]
     [1,"[[G_F_1001:san]]、シグルドの力が…！"]
     [2,"あのリンちゃんって子は…",{"unc":["Rin"]}]
     ```
   - Notice: for group packs (`180801`, `180901`), `["speakers", {"1045": ..., "1078": ...}]` carries the 2–3 group members once per window and each row simply tags `{"spk": 1045}` or `{"spk": 1078}` — zero wasted turns and zero cross-member voice contamination!
3. **`worker.py step` Self-Audit (Zero Ledger Leakage):**
   - Validates JSONL batch token, slot completeness (`1..N`), job script hygiene, `TL_NOTE_LEAK`, dummy/collapse detection, `.NET` skill regex match.
   - Replaces legacy `XU003_RE` with `CONTRACT.md §5` exact `TOKEN_RE` + `LEAK_RE`:
     - Hard-rejects malformed tokens, unclosed `[[G_`, bare `G_F_1001` remnants, or any token not in that slot's expected token set.
     - Hard-rejects any token count mismatch in structured contexts (`ui`, `profile`, `unit_name`).
     - Permits dialogue-context omissions to proceed to local `Assignment.finish()` (so valid `first_person` / `mixed` / group-member waivers work cleanly without false worker loops).

#### Local Finish, `gaps` / `flags` / `hold` Routing, `fix_name`, & `0_MasterDB/` Apply/Undo
| Signal | Source | Mimi Handling & Storage | Export Eligibility (`0_MasterDB/`) |
| :--- | :--- | :--- | :--- |
| **`gaps`** | `Assignment.add()` (`unknown identity`, `missing guidance`, `unconfirmed member`, `conflicting attribution`, `missing unit`) | Logged locally to `reports/glossary_v4/assignment_gaps_<run_id>.json` & dashboard summary. Line still translates cleanly **without** an invented speaker/persona. | Eligible if `finish()` passes (unless operator holds). |
| **`hold`** | `Assignment.finish()` (unknown/changed key, invalid XUnity value, structured token count changed, malformed/unknown/leaked placeholder, non-newline protected span changed, `TL_NOTE_LEAK`, `enforce="error"` avoid hit) OR worker explicit `"hold"` | **Original record in `mimi.db` left unchanged** (if previously untranslated, stays `UNTRANSLATED` or recorded as `FLAGGED` without overwriting any prior good translation; never promoted). Logged to `reports/glossary_v4/review_queue_<run_id>.json`. | **BLOCKED** |
| **`flags`** | `Assignment.finish()` (dialogue self-ref/2nd/3rd-person drop without waiver, token duplication, `enforce="warning"` avoid hit, `unconfirmed` ambiguous mention like bare `Rin`) | Restored candidate stored in `mimi.db` as `status='DRAFT'` with `validation_json.v4_flags = [...]` and `needs_review = True`. Cleared only via explicit human review (`mimi approve --ack-warnings` updating drift-detecting `warning_review` fingerprint bound to `entry_id` + `source_sha256` + `en_sha256` + `glossary_sha256`). | **BLOCKED** until acknowledged (`min_status='REVIEWED'`) |
| **`fix_name` auto-fix** | Standalone literal character-name fields ONLY (`avatar_name`, `mode="auto"`, `enforce="error"`, purely alphabetic, zero competing entries) | Applies canonical `en`, appends `{line_id, source, before, after, glossary_sha256}` to `translation_history` and `reports/glossary_v4/fix_name_log.jsonl`. | Eligible after XUAT codec check |
| **`fix_name` `flag`** | Standalone literal character-name field returning singular `flag` (e.g., `ユウキ` / `Yuki`) | Routes directly to `FLAGGED` / review queue. **Zero automatic AI retries.** | **BLOCKED** |
| **Clean `pass`** | `Assignment.finish()` with `hold=None`, `flags=[]` + Mimi XUAT codec round-trip + tag nesting + post-restoration `XU003_LEAK_RE` scan | Committed as `REVIEWED` (when `promote_clean=True`) or `DRAFT`. | **ELIGIBLE** |

- **`0_MasterDB/` Export & Apply (`xuat/exporter.py` + `xuat/archiver.py`):**
  - Verifies active snapshot `source_sha256` binding before writing; keeps every XUnity LHS key 100% immutable.
  - Runs a final `XU003_LEAK_RE` + `TL_NOTE_LEAK` barrier on every emitted physical line before writing to staging.
  - Preserves Mimi's exclusive write scope (`0_MasterDB/` only), 2-hash write-ahead apply manifests (`data/archive/<run_id>/`), and **100% glossary-independent LIFO `mimi undo` / `mimi undo --recover`**.

---

## 5. Phased Implementation Roadmap

| Phase | Scope & Deliverables | Key Files Touched | Exit Gate |
| :--- | :--- | :--- | :--- |
| **Phase 0: Baseline Hygiene** | Commit/push or branch-isolate the verified local Hard Delete / Reset work (`ImaterialC/A@c6d6969b`) so v4 starts from clean `main`. Confirm owner choice on Decision 4 (`global_masterdb.py` prose swap). | `cli.py`, `ops/auto_flow.py`, `ops/reset.py`, `tests/test_reset.py` | Clean `git status` on `Leave-it-to-Mimi` `main` |
| **Phase 1: Native v4 Core & Staged Pinning** | Implement `src/mimi/glossary/{catalog,validator,staged,units,placeholder,assignment}.py`; switch `config.py` & `default_config.json` to `v4-safe-external-1` + `glossary_dir`; vendor synthetic test-only `conformance_vectors.json` and port `test_v4.py` + differential parity tests vs. `PriconneRe-TL@b3b12ded`. | `src/mimi/glossary/*`, `src/mimi/config.py`, `config/default_config.json`, `tests/test_glossary_v4*.py` | Offline conformance + `test_v4.py` port + live DB parity tests 100% green |
| **Phase 2: Extraction, Materialization & v2/v3 Removal** | Rewire `relations.py`, `extractor.py`, `materialize.py`, `xuat/ownership.py`, `global_masterdb.py`, `ops/reset.py`; **delete** `glossary_sync.py` (keep RO helper), `glossary_v3*.py`, `v3_batching.py`; fail-closed check on legacy v2/v3 `mimi.db`. | `src/mimi/extract/*`, `src/mimi/workpack/materialize.py`, `src/mimi/xuat/ownership.py`, `src/mimi/ops/reset.py` | Full 51-table live `auto-sync` smoke on `master_cdb_derived.db` (`0` warnings, `units_resolve_report` generated) |
| **Phase 3: Worker Protocol v2.1, `Assignment` & Review Routing** | Rewire `splitter.py`, `binding.py`, `ops/manifest.py`, `ops/protocol.py` (v2.1 multi-speaker + token map + fixed `XU003_LEAK_RE`), `ops/collector.py`, `workpack/importer.py`, `workpack/validator.py`, `workpack/warning_review.py`, `skill/workflow.py`, `audit/auditor.py`; wire `fix_name` & `gaps`/`flags`/`hold` reports. | `src/mimi/workpack/*`, `src/mimi/ops/*`, `src/mimi/skill/workflow.py`, `src/mimi/audit/auditor.py` | Full `pytest` suite green + synthetic end-to-end dispatch/collect/export/undo tests green |
| **Phase 4: Bounded Real-Job Pilot & Acceptance Gate** | Execute bounded live-AI pilot on a **clean `PriconneRe-TL@b3b12ded` worktree**, review actual English translations, run `validate_xunity.py`, and verify lossless `mimi undo` rollback before enabling bulk rollout. | Isolated pilot config & clean `PriconneRe-TL` worktree (zero mutations to dirty repo) | Signed-off Pilot Acceptance Report in `ImaterialC/A` |

---

## 6. Bounded Real-Job Pilot & Acceptance Test Plan

Bulk rollout remains **HOLD** until every check below passes with recorded evidence:

### 6.1 Automated Contract & Conformance Checks (Offline + Local DB)
1. **Upstream Local Checks (`CONTRACT.md#local-checks`):**
   - `py -3.12 -m unittest discover -s tools/glossary` (from `PriconneRe-TL@b3b12ded`)
   - `py -3.12 -m unittest discover -s .github/scripts`
   - `py -3.12 tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`
2. **Mimi Native Conformance & Parity Suite:**
   - Execute `docs/glossary/conformance_vectors.json` against `mimi/glossary` (reporting supported `v4-safe-external-1` expectations vs. any Misora-only/reference-only divergences explicitly per `CONTRACT.md §10`).
   - Execute ported `test_v4.py` suite (100% offline).
   - Execute differential parity test asserting `mimi.glossary.units.resolve(db)` matches `PriconneRe-TL@b3b12ded/tools/glossary/units.resolve(db)` on all `465` units, `470` `comment_sources`, and `10` `comment_members`.
3. **Mandatory 8+ Edge-Case Regression Matrix (`README.md` + `5e76a997` + Mimi-specific):**
   - [ ] **Unknown costume suffix:** Synthetic unit `999901` (`アンナ（新衣装）`, matching kana+actor) -> preserves Anna `owner=1055` & voice, sets `display=None`, logs `unknown_suffixes["新衣装"]` once, routes file stem to `Unit_999901`.
   - [ ] **Group member target:** `180801`/`180831` Little Lyrical (`120402 -> Mimi 1117`, `120602 -> Kyouka 1003`) & `180901` Akino & Saren (`121701 -> 1045`, `121801 -> 1078`) receive distinct member speakers inside one Protocol v2.1 window; invalid target `999999` logs `gaps[("target", ...)]` without inventing a speaker.
   - [ ] **Ambiguous bare `Rin`:** Bare `リン` without context stays unmasked + emits `unconfirmed: ["Rin"]` -> `finish()` routes to `flags`; `リン（デレマス）` resolves deterministically to `Rin (Deremas)`; Uzuki (`1060`) reviewed cue resolves to `1191`; per-line `confirmed_mentions=[1130]` resolves to Priconne Rin without leaking to sibling lines.
   - [ ] **Ordinary `雪` (snow):** `雪が\n降る` and `雪…こうして触れてみると` produce zero Yuki tokens and zero false flags; `雪遊びと雪` with `confirmed_mentions=[1027]` masks only the standalone mention.
   - [ ] **Unknown NPC / unattributed line:** No `unit` and no `speaker` -> translates with zero speaker block; unknown unit/character logs `gaps` locally without persona fabrication.
   - [ ] **Repeated line ID & unsolicited response ID:** `add(2, ...)` then `add("2", ...)` raises `ValueError`; duplicate/missing/unsolicited IDs in `_out.json` are hard-rejected.
   - [ ] **Broken placeholder:** Dropped token in `ui`/`profile`/`unit_name`, mutated tag/slot, extra token in structured context, unclosed `[[G_`, or bare `G_F_1001` remnant -> hard `hold`, original record unchanged.
   - [ ] **Changed / mutated XUnity key:** Mutated key passed to `finish()` -> hard `hold`; LHS key in exported `0_MasterDB/` matches DB key byte-for-byte.
   - [ ] **Mimi `newline_strip.rhs_fields` + `Assignment.finish()`:** `room_unit_comments.description` and `unit_data.comment` with stripped `\n` pass `finish()` while non-newline protected spans (`{0}`, `<color>`, `[FF0000]`) still hard-hold on mutation.
   - [ ] **Standalone literal `fix_name`:** `キャル` / `Karyl` -> `Kyaru` with `before="Karyl"` logged; `ユキ` / `Yuki` unchanged; `ユウキ` / `Yuki` -> singular `flag` routed to review; never invoked on prose.
   - [ ] **Staged validation failure & LKG retention:** Corrupt/missing domain JSON or co-located `glossary.json` fails staging and keeps `active.json` pinned to last working revision.
   - [ ] **Clean-slate fail-closed:** Legacy v2/v3 `mimi.db` fails closed with explicit reset instructions (zero silent fallback).

### 6.2 Bounded Live-AI Pilot Protocol (Clean `PriconneRe-TL` Worktree)
1. **Environment Isolation:**
   - Create a clean temporary git worktree of `PriconneRe-TL@b3b12ded` (e.g., `D:\Mimi-Pilot\PriconneRe-TL-clean`) — **never** use the dirty `C:\[Gacha]\PriconneRe-TL` working tree.
   - Point a dedicated pilot config at `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (RO), `D:\Mimi-Pilot\PriconneRe-TL-clean`, and isolated `D:\Mimi-Pilot\{data,workspace,jobs,archive,reports}`.
2. **Bounded Pilot Cohort (~150–250 lines across 6 targeted units + 1 guest source):**
   - **Anna (`100901`, `113201`)** — seasonal derivation, `comment_sources` (`*31`/`*61`/`*02`), `Sigurd` term + chuunibyou voice.
   - **Little Lyrical (`180801`) or Akino & Saren (`180901`)** — multi-member `comment_target` home-screen comments.
   - **Maho (`101001`) + Maho (GuP) (`139301`)** — Kyoto-ben/`Ouji-han` voice isolation vs. GuP crossover separation.
   - **Inori (`103001`)** — speaker-gated protagonist address (`ショーグン` -> `Shogun`).
   - **Uzuki (`112401`) or Rin (`102601`)** — `Rin` disambiguation + `unconfirmed` review routing.
   - **Nebbia (`190901`) or Nakayoshi X Mk-II (`192101`)** — dialogue-only `comment_sources` guildhouse guest/furniture.
3. **End-to-End Execution & Human Inspection:**
   - Run `mimi auto-sync` -> verify `glossary_sha256` + `db_sha256` recorded, `0` unexpected `units_resolve_report` errors, clean name materialization.
   - Run `mimi auto-start --mode agent --unit ...` -> inspect projected `packs/` & `worker.py batch` JSONL to confirm **zero** private ledger/`gaps` leakage and compact wire byte budgets.
   - Execute **real live AI translation** through `worker.py batch` / `worker.py step` (plus deliberate injection of 1 broken placeholder & 1 `unconfirmed` mention in a separate negative dry-run check).
   - Run `mimi auto-collect-apply` -> verify `flags` stay in review queue (not auto-exported), `hold` leaves original unchanged, clean lines restore `[[G_...]]` accurately and export to `0_MasterDB/`.
   - **Human Translation Quality Review:** Read actual translated English lines across all 6 cohort targets (check character voice fidelity, honorific preservation, natural grammar around restored tokens, `newline_strip` cleanliness).
   - Run `PriconneRe-TL/.github/scripts/validate_xunity.py` on the clean checkout's `0_MasterDB/` -> require **0** new XUnity/XU003/TL_NOTE findings.
   - **Rollback Verification:** Run `mimi undo --latest` (with glossary cache temporarily unavailable to prove **zero glossary dependency**!) -> verify `git status` on `D:\Mimi-Pilot\PriconneRe-TL-clean` returns to 100% clean baseline.

---

## 7. Open Owner Decisions Before Phase 1 Implementation

1. **Decision 4 (`global_masterdb.py` prose swap):** Confirm **Option A** (strict v4: disable prose swapping; skip Global rows with `enforce="error"` avoid hits so AI translates them cleanly via `Assignment`) vs. **Option B** (default OFF, explicit opt-in legacy Crunchyroll swap strictly inside `import-global`).
2. **Phase 0 Reset Commit:** Confirm whether to commit the verified local Hard Delete / Reset work (`ImaterialC/A@c6d6969b`) to `Leave-it-to-Mimi` `main` before starting Phase 1.
3. **Upstream Feedback to Glossary Lead (Optional, Non-Blocking):** Confirm whether Mimi Lead should send a brief follow-up note to Glossary Lead requesting declarative data representation for the hardcoded DB exceptions in `tools/glossary/units.py` / `worker.py` in a future v4 revision.
