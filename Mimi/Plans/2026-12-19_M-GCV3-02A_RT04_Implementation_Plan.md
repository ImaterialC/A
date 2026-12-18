# M-GCV3-02A (RT-04) Implementation Plan (Revision 2) — Unmasked Per-Occurrence Glossary v3 Terminology Matching & Bounded Re-Batching

Date: 2026-12-19
From: Antigravity (Plan Mode)
To: Mimi Lead Project AI / Owner
Topic: M-GCV3-02A (RT-04) Implementation Plan — Revision 2 (Review-Adjudicated)
Reply-to: `ImaterialC/A@391e33aa` (`Mimi/Reviews/2026-12-19_M-GCV3-02A_RT04_Plan_Review.md`)
Baseline: `ImaterialC/Leave-it-to-Mimi` `main@e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4` (local clean checkout `feat/m-gcv3-01d-rt03-extract-candidates@4b531f93d2bc2bf2e58d12906d0b062afe5accda`, pre-fetch PR #9 head)
Upstream Pin: `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/CONTRACT.md` revision 1, `docs/glossary/conformance_vectors.json`, `docs/glossary/glossary.json` SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`)

---

## Goal Description

Implement **M-GCV3-02A (RT-04)** for `ImaterialC/Leave-it-to-Mimi`: the pure, immutable, bounded **unmasked per-occurrence Glossary v3 terminology matching engine** and **pre-dedup bounded workpack re-batching planner** for the explicit `v3-safe-external-1` profile (Contract Revision 1).

Following the proven isolated-slice pattern of M-GCV3-01A (`glossary_v3.py`) and M-GCV3-01B (`glossary_v3_display.py`), RT-04 delivers two self-contained, zero-side-effect core modules plus an additive `SplitConfig` bound so that **RT-05** (`splitter.py`, `env_builder.py`, `importer.py` snapshot-bound workpacks & anti-drift) and **RT-06** (`validator.py` Gate 5 avoid auditing & raw `XU003`) can consume one canonical matcher without premature emission of unbound v3 workpacks:

1. **Unmasked per-occurrence Glossary v3 terminology matcher (`src/mimi/extract/glossary_v3_matcher.py`)**:
   - Operates exclusively on a validated immutable `GlossarySnapshot` (stdlib-only, zero mutation, zero disk reads, zero `glossary_terms` reads, zero placeholder token emission or text rewriting, zero `voice_summary` / speaker projection).
   - Implements every Contract Revision 1 predicate faithfully with fixed local regexes (zero arbitrary external regex compilation):
     - Context eligibility (`dialogue`, `ui`, `unit_name`, `profile`, `all`, where invocation `all` is **never** a wildcard for narrow-context entries) plus explicit deterministic mapping of all 62 MasterDB `(source_table, field_path)` extraction specs in `config/extraction_schema.json` (`EXPLICIT_FIELD_CONTEXTS` / `resolve_v3_entry_context`).
     - Mode & category partitioning (`auto` / `context_gated` for active `character`/`nickname`; `prompt_only` for active `character`/`nickname`/`guild`/`term`; `scoped` / `variant` strictly display-only and never matched; `deprecated` never eligible).
     - `context_gated` abstention under `v3-safe-external-1` absent explicit positive occurrence authority (`authorized_entity_ids=None` in Mimi workpacks; never accepts chapter rosters, `primary_unit_id`, or display refs as authority), emitting explicit abstention diagnostics without identity hints while unrelated unambiguous `auto` and `prompt_only` terms on the same line remain matched.
     - Protected spans (`PROTECTED_SPAN_RE`, plus `REGEX_LINE_EXTRA_PROTECTED_RE` when `is_regex_line=True`), literal-only raw matching (never matching across newlines), and newline-unwrapped exclusion shadow (`\\n`, `\r\n`, `\r`, `\n`) strictly for `jp_exclude` detection.
     - Katakana word boundaries (`PURE_KATAKANA_RE`, `KATAKANA_CHAR_RE`, `boundary_override`) with trailing end-of-phrase elongation exception (`TRAILING_ELONGATION_RE`, leaving elongation outside the span and suppressing honorific-slot attachment).
     - Deterministic overlap ranking (longest JP match -> `nickname` before other category -> earliest start), order-independent execution, and safe runtime conflict withholding (diagnosing any equal-priority tie and occupying its span so no shorter overlapping name is selected as a fallback).
     - Targeted stutter detection (`KATAKANA_STUTTER_RE`, `KISHI_STUTTER_RE`) applied to winning spans only — suppressing honorific-slot attachment while emitting `StutterSkip` diagnostics and preserving active unmasked term guidance.
     - Alias collapse & ID preservation (`surface_role == "alias"` with identical EN collapses `resolved_term_id` to canonical `entity_id` while retaining `source_entry_id`, `audit_entry_ids`, and exact per-entry `AvoidRule` records so distinct `enforce` tiers never cross-escalate; distinct-EN aliases and nicknames retain their own ID without inheriting canonical `avoid` lists).
     - Match-time honorific-slot detection (10 locked slots, `allow_honorific_slot` override + canonical `number == "singular"` character default via `_resolve_canonical(entry)`, longest JP suffix before `next_start`, `ELONGATED_HONORIFIC_RE`, `suffix_lexeme_excludes`, protected-span AND withheld conflict-span overlap check, no insertion absent source, layered honorific preservation) surfaced purely as unmasked observed-form guidance.
     - Case-insensitive `[[G_` raw sentinel rejection (`GlossaryV3Error("placeholder_sentinel", ...)`, subclassing `ValueError`), unpaired surrogate rejection, and finite documented input/work bounds (fail-closed, never silently truncating).
2. **Pre-dedup occurrence preparation, bounded re-batching & safe prompt helpers (`src/mimi/workpack/v3_batching.py` + `SplitConfig.max_terms_per_batch`)**:
   - Honors the RT-03 normative handoff contract (`is_entry_reserved_from_v3_llm`): filters `reserved_from_llm_workpack == True` strictly per `entries.entry_id` (gated by active `last_snapshot_id`) **before** deduplication so reserved name entries never enter `linked_entries` and shared-key non-name rows remain eligible.
   - Runs per-occurrence unmasked matching on every eligible active row **before** deduplication (with each row's own `decoded_jp` and `resolve_v3_entry_context`, never concatenating entries with `"\n".join(...)` so newline-shadow exclusions cannot bleed across entries).
   - Aggregates deduplicated linked occurrences into the exact union of matched `term_id`s, observed honorific forms, matched contexts, stutter skips, abstentions, and conflicts so no linked occurrence loses terminology from a differing context.
   - Enforces bounded re-batching (`plan_v3_workpack_batches`) over `max_entries_per_batch` (80), `max_jp_chars_per_batch` (6000), and `max_terms_per_batch` (default `60`) — **completely eliminating silent 60-term truncation**:
     - Flushes to a new batch before adding a sibling bundle that would exceed any of the 3 bounds.
     - Sub-splits an individual multi-entry sibling bundle if that bundle alone exceeds `max_terms_per_batch` (emitting structured warning `BUNDLE_SPLIT_FOR_TERM_BUDGET`).
     - Isolates a single entry exceeding `max_terms_per_batch` into a 1-entry batch containing **100% of its matched terms** (emitting `SINGLE_ENTRY_EXCEEDS_TERM_BUDGET`) up to hard DoS ceiling `MAX_SINGLE_ENTRY_TERMS = 256`, failing closed with `GlossaryV3Error("limit", ...)` above that ceiling.
   - Provides pure non-voice, non-full-glossary prompt helpers (`sanitize_v3_entry_context` deep-copying retained values and stripping `glossary_v3_name`, `voice_summary`, and `speaker_profile`; `serialize_v3_relevant_glossary` with zero `[:60]` slicing; `render_v3_glossary_prompt_block` emitting all batch terms inside a backtick-escaped, dynamically fenced non-instructional JSON block per Contract §6).

### Verified Baseline & Read-Only MasterDB Grounding

- **Pinned upstream glossary (`03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json`)**:
  - `348` entries total: `150` `character`/`auto`, `53` `nickname`/`auto`, `27` `nickname`/`prompt_only`, `26` `guild`/`prompt_only`, `15` `term`/`prompt_only`, `8` `nickname`/`context_gated`, `7` `character`/`context_gated`, `62` `variant`/`scoped` (`contexts=["unit_name"]`).
  - `13` `surface_role == "alias"` entries (including same-EN collapses such as `1148 空花 -> 1002 Kuuka` where canonical `1002` adds extra `avoid` `'Kouka'`, and distinct-EN aliases such as `1150 斜 -> Nana` whose canonical `1016 ナーナ -> Naana` has `avoid=['Nana']` which MUST NOT be inherited).
  - `20` entries with `aliases_jp`, `29` with `jp_exclude`, `10` locked honorific slots, `6` `suffix_lexeme_excludes`.
- **Read-only MasterDB probe** (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, `mode=ro&immutable=1`, `PRAGMA query_only = ON`, `PRAGMA trusted_schema = OFF`, zero writes):
  - `75,838` non-empty text rows across all `62` `(category, source_table, field_path, export_mode)` non-`relation_only` field specs in `config/extraction_schema.json` (`62/62` present and non-empty in live `master_cdb_derived.db`, `0` missing/empty).
  - `0` raw `[[G_` sentinel hits across all `75,838` rows.
  - Longest single field string: `1,148` characters (`unit_enemy_data.comment`); max rough single-entry matched `auto+prompt_only` terms: `7` (well below `max_terms_per_batch=60` and `MAX_SINGLE_ENTRY_TERMS=256`).
  - Real `skill_action.description` rows contain ordinary Japanese parentheses/brackets such as `物理[{0}]ダメージ` and `(バリア展開中...)` — confirming that MasterDB `skill_action` template strings are **not** raw XUnity `r:`/`sr:` regex lines (`is_regex_line=False` during workpack matching, while `is_regex_line=True` stays supported for Contract §3 regex-line parity and future XUnity regex auditing).
  - Rough `context_gated` surface hits in real MasterDB (`emblem_data.emblem_name`: `119`, `story_detail.title`: `164`, `unit_comments.description`: `574`) confirm that `context_gated` abstention is actively exercised in production data and that shadowing losing `context_gated` subspans under longer `auto` winners (e.g., `騎士` under `騎士くん`) avoids noisy false abstention diagnostics.

---

## User Review Required

> [!IMPORTANT]
> **Hard Scope & Isolation Boundary (RT-04 vs RT-05 / RT-06)**
> 1. **Zero premature CLI lift or unbound v3 workpacks**: `cli.py`, `pipeline.py`, `splitter.py`, `env_builder.py`, `importer.py`, `validator.py`, `glossary_sync.py`, `schema.sql`, and `store.py` are **not modified** in RT-04. All 13 M-GCV3-02 downstream commands remain strictly fail-closed for `v3-safe-external-1` (and v2-on-v3-workspace) until **RT-05** wires snapshot-bound workpack IDs, binding SHAs, RT-03 reservation exclusion, `env_builder` non-full-glossary handling, and drift-proof response import atomically on top of RT-04.
> 2. **Zero modifications to M-GCV3-01A..01D modules**: `glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, and `glossary_v3_candidates.py` stay untouched; `SCHEMA_VERSION` remains `"2"`.
> 3. **Exact `v2` non-regression**: `SplitConfig` gains one additive trailing field `max_terms_per_batch: int = 60` (`config/default_config.json` adds `"max_terms_per_batch": 60`). Existing `v2` `splitter.py` behavior is completely unchanged.
> 4. **MasterDB `skill_action` template strings use `is_regex_line=False`**: Because MasterDB `skill_action.description` contains literal Japanese `(...)` and `[...]` UI brackets rather than XUnity `r:`/`sr:` regex syntax, `prepare_v3_workpack_items` calls `match_occurrence(..., is_regex_line=False)` for MasterDB entries while `GlossaryV3Matcher.match_occurrence` fully implements `is_regex_line=True` for Contract Revision 1 regex-line spans (`regex-line` conformance vector and future XUnity regex audits).
> 5. **Single-entry term overflow policy (zero silent truncation + hard DoS bound)**: Multi-entry batches always satisfy `<= max_terms_per_batch`; oversized multi-entry sibling bundles sub-split at entry boundaries (`BUNDLE_SPLIT_FOR_TERM_BUDGET`); a single entry alone exceeding `max_terms_per_batch` (e.g., under small test caps) is isolated into a 1-entry batch with **all** matched terms preserved (`SINGLE_ENTRY_EXCEEDS_TERM_BUDGET`) up to `MAX_SINGLE_ENTRY_TERMS = 256`, above which `GlossaryV3Error("limit", ...)` fails closed.

> [!CAUTION]
> **Explicit Repo-Scoped Git Boundaries for Execution**
> - **`ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`)**: Branch cleanly from `origin/main@e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4` after `git fetch`, implement the approved RT-04 plan, stop after core coding + test authoring + `py_compile` only, leave changes **uncommitted** (no `git commit`, `git push`, PR creation, or merge without separate authorization), and return exact changed file paths, SHA-256 digests, and the **Remaining Tests** handoff for Chores Agent.
> - **`ImaterialC/A` (`D:\A`)**: Publish plans and execution reports only without disturbing unrelated untracked local files.

---

## Architecture Overview

```mermaid
flowchart TD
    Snap["Validated immutable GlossarySnapshot\n(load_glossary_v3, v3-safe-external-1)"] --> Matcher["GlossaryV3Matcher\n(pre-indexed active surfaces, sorted by entry ID;\nvariants/scoped & deprecated excluded)"]

    Rows["Active DB entries\n(before deduplication)"] --> Filter["1. Skip covered_ids\n2. Skip skill_action_regex (unless opted in)\n3. RT-03 per-entry_id reservation check\n(active last_snapshot_id + glossary_v3_name.reserved_from_llm_workpack)"]
    Filter -->|"reserved"| Excl["Excluded BEFORE dedup\n(never linked into LLM workpack)"]
    Filter -->|"eligible"| Ctx["resolve_v3_entry_context(table, field, category)\n-> dialogue | ui | unit_name | profile"]

    Ctx & Matcher --> Occ["Per-occurrence match_occurrence\n(raw sentinel check, bounds, protected spans,\nnewline shadow jp_exclude, katakana boundary + elongation,\nTier A overlap + safe conflict withhold + stutter + honorific slot,\nTier A context_gated abstention when unauthorized,\nTier B prompt_only unmasked guidance)"]

    Occ --> Dedup["Deduplicate by (export_mode, key_collapsed_sha / template)\nUnion matched terms, observed forms, contexts,\nstutter skips, abstentions, conflicts across ALL linked occurrences"]

    Dedup --> Sib["Group into atomic sibling bundles\n(category, unit_id, grp_label, record_group_key)"]

    Sib --> Rebatch["plan_v3_workpack_batches\nEnforce max_entries, max_jp_chars, max_terms_per_batch (default 60)"]
    Rebatch -->|"fits all 3 caps"| Cur["Append bundle to current batch"]
    Rebatch -->|"would exceed any cap"| Flush["Flush batch -> start new batch"]
    Rebatch -->|"single bundle > max_terms (len > 1)"| SplitB["Sub-split bundle at entry boundaries\n+ BUNDLE_SPLIT_FOR_TERM_BUDGET warning"]
    Rebatch -->|"single entry > max_terms"| CapChk{"<= MAX_SINGLE_ENTRY_TERMS (256)?"}
    CapChk -->|"yes"| Iso["Isolate 1-entry batch with ALL terms\n+ SINGLE_ENTRY_EXCEEDS_TERM_BUDGET warning"]
    CapChk -->|"no"| LimErr["Fail closed: GlossaryV3Error('limit', ...)"]

    Cur & Flush & SplitB & Iso --> Out["V3BatchPlan\n(zero [:60] truncation, no voice_summary/speaker_profile,\nsanitized entry contexts, delimited glossary prompt block)"]
```

---

## Proposed Changes

### Unchanged Files (Verified No Modification in RT-04)

- `src/mimi/extract/glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_candidates.py`
- `src/mimi/extract/glossary_sync.py`
- `src/mimi/db/schema.sql`, `src/mimi/db/store.py`
- `src/mimi/workpack/splitter.py`, `env_builder.py`, `importer.py`, `validator.py`
- `src/mimi/cli.py`, `src/mimi/runner/pipeline.py`

---

### Component 1: Additive Batch Term Budget Configuration

#### [MODIFY] [config.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/src/mimi/config.py)
#### [MODIFY] [default_config.json](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/config/default_config.json)

1. Append `max_terms_per_batch: int = 60` at the end of `SplitConfig` in `src/mimi/config.py` (preserving positional and keyword compatibility for all existing callers):
   ```python
   @dataclass(slots=True)
   class SplitConfig:
       max_entries_per_batch: int = 80
       max_jp_chars_per_batch: int = 6000
       max_terms_per_batch: int = 60
   ```
2. Wire `max_terms_per_batch=int(split_raw.get("max_terms_per_batch", 60))` inside `load_config()`.
3. Add `"max_terms_per_batch": 60` under `"split"` in `config/default_config.json`.

---

### Component 2: Unmasked Per-Occurrence Glossary v3 Terminology Matcher

#### [NEW] [glossary_v3_matcher.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/src/mimi/extract/glossary_v3_matcher.py)
#### [MODIFY] [__init__.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/src/mimi/extract/__init__.py)

Pure stdlib-only module operating strictly on a validated immutable `GlossarySnapshot` (zero disk I/O, zero DB access, zero `character_voices` access, zero placeholder masking).

#### 2.1 Public Constants & Documented Finite Bounds (Contract §3, §6)

```python
ALLOWED_GLOSSARY_CONTEXTS: tuple[str, ...] = (
    "all",
    "dialogue",
    "ui",
    "unit_name",
    "profile",
)
GlossaryContext = Literal["all", "dialogue", "ui", "unit_name", "profile"]
MatchTier = Literal["auto", "context_gated", "prompt_only"]
EnforceLevel = Literal["error", "warning", "advisory", "none"]

# Finite safety bounds (Contract §6: fail closed with GlossaryV3Error("limit", ...), never truncate)
MAX_INPUT_CHARS = 32_768
MAX_OCCURRENCE_CANDIDATES = 4_096
MAX_OCCURRENCE_MATCHES = 1_024
MAX_MATCH_WORK = 250_000

RAW_PLACEHOLDER_SENTINEL = "[[G_"
_UNPAIRED_SURROGATE_RE = re.compile(r"[\ud800-\udfff]")

# Fixed Contract Revision 1 predicate regexes (zero external regex compilation)
PURE_KATAKANA_RE = re.compile(r"^[ァ-ヶー・＝=＆&]+$")
KATAKANA_CHAR_RE = re.compile(r"[ァ-ヶー]")
TRAILING_ELONGATION_RE = re.compile(
    r"^([ーッっ]+)(?=$|[\s。、！？!?…「」『』（）()♪☆♡～〜・,.:;\"'\\])"
)
ELONGATED_HONORIFIC_RE = re.compile(
    r"^(?:さ[ー～〜]+ん|く[ー～〜]+ん|ちゃ[ー～〜]+ん|さま[ー～〜]+|"
    r"せんぱ[ー～〜]+い|せんせ[ー～〜]+い|きゅ[ー～〜]+ん|は[ー～〜]+ん|"
    r"た[ー～〜]+ん|っち[ー～〜]+)"
)
PROTECTED_SPAN_RE = re.compile(
    r"<(?:color|size|b|i|rub|/color|/size|/b|/i|/rub)(?:[^<>]*)?>"
    r"|\[(?:[0-9A-Fa-f]{6,8}(?:[,-][0-9A-Fa-f]{6,8})?|-)\]"
    r"|\[rub:[^\]\r\n]*\]|\[/rub\]"
    r"|\[/?size(?:=[^\]\r\n]*)?\]"
    r"|\[url=[^\]\r\n]*\]|\[/url\]"
    r"|\[/\]"
    r"|\[/?(?:b|i|u|s|sub|sup|c)\]"
    r"|\{[A-Za-z0-9_]+\}"
    r"|%[sd]"
    r"|\\n|\r\n|\r|\n|%3D",
    re.IGNORECASE,
)
REGEX_LINE_EXTRA_PROTECTED_RE = re.compile(r"\([^)]*\)|\[[^\]]*\]|\\.")
KATAKANA_STUTTER_RE = re.compile(r"([ァ-ヶ]{1,2})[ーッっ]?([、・… \t\u3000]+)$")
KISHI_STUTTER_RE = re.compile(r"(?:^|[\s「『（(。！？!?…　]|\\n)き[、・…]+$")
```

#### 2.2 Explicit MasterDB Field -> Glossary v3 Context Mapper (`EXPLICIT_FIELD_CONTEXTS` & `resolve_v3_entry_context`)

Export `EXPLICIT_FIELD_CONTEXTS: Mapping[tuple[str, str], GlossaryContext]` (`MappingProxyType`) enumerating 100% of the `62` non-`relation_only` `(source_table, field_path)` pairs declared in `config/extraction_schema.json` (`7` `unit_name` + `13` `profile` + `5` `dialogue` + `37` `ui` = `62`; all `62/62` verified present and non-empty in live `master_cdb_derived.db`), mapping deterministically to one specific context (`dialogue`, `ui`, `unit_name`, or `profile`; never `"all"`):

| Glossary v3 Context | Explicit `EXPLICIT_FIELD_CONTEXTS` `(source_table, field_path)` mappings (`62` total) | Fallback by `category` (for synthetic/future tables only) |
|---|---|---|
| `unit_name` (`7`) | `unit_data.unit_name`, `unit_profile.unit_name`, `unit_background.unit_name`, `unit_enemy_data.unit_name`, `event_navi_comment.character_name`, `seven_navi_comment.character_name`, `caravan_navi_comment.character_name` | `category in {"Character", "Enemies", "Events", "Caravan"}` and `field_path in {"unit_name", "character_name"}` |
| `profile` (`13`) | `unit_data.comment`, `unit_profile.{catch_copy,self_text,favorite,guild,race,voice,age,weight,blood_type}`, `unit_background.bg_name`, `unit_enemy_data.comment`, `enemy_comment_override.comment` | `category == "Character"` (non-`unit_name`) or (`category == "Enemies"` and `field_path == "comment"`) |
| `dialogue` (`5`) | `unit_comments.description`, `room_unit_comments.description`, `event_navi_comment.description`, `seven_navi_comment.description`, `caravan_navi_comment.description` | `category in {"HomeScreen", "GuildHouse"}` or (`category in {"Events", "Caravan"}` and `field_path == "description"`) |
| `ui` (`37`) | `skill_data.{name,description}`, `skill_action.{description,level_up_disp}`, `unique_equipment_data.{equipment_name,description}`, `equipment_data.{equipment_name,description}`, `ex_equipment_category.category_name`, `ex_equipment_data.{name,description}`, `item_data.{item_name,description}`, `emblem_data.emblem_name`, `quest_area_data.{area_name,area_display_name}`, `quest_data.quest_name`, `daily_mission_data.description`, `room_item.name`, `room_item_detail.item_detail`, `caravan_dish.{name,new_line_name,description,effect_description,sub_effect_description}`, `chara_story_status.unlock_story_name`, `story_detail.{title,sub_title}`, `event_story_detail.{title,sub_title}`, `dear_story_detail.{title,sub_title}`, `tower_story_detail.{title,sub_title}`, `seven_story_data.{title,sub_title}`, `tips.title` | All other categories / fields |

#### 2.3 Immutable Data Models

```python
@dataclass(frozen=True, slots=True)
class ObservedHonorificForm:
    matched_jp: str          # e.g. "ミラさん"
    rendered_en: str         # e.g. "Mira-san"
    slot: str                # e.g. "san"
    slot_en: str             # e.g. "-san"


@dataclass(frozen=True, slots=True)
class OccurrenceSpanMatch:
    """Single accepted Tier A unmasked occurrence match (no placeholder tokens)."""
    start: int
    end: int                 # raw base surface end (before honorific suffix)
    consume_end: int         # end including consumed honorific suffix (== end if no slot)
    surface_jp: str          # matched base surface (jp or alias_jp)
    matched_jp: str          # jp_text[start:consume_end]
    resolved_term_id: int    # canonical ID on same-EN alias collapse; else source_entry_id
    source_entry_id: int
    entity_id: int
    category: str
    mode: Literal["auto", "context_gated"]
    en: str
    slot: str | None = None
    slot_en: str | None = None
    trailing_elongation: str | None = None

    @property
    def rendered_en(self) -> str:
        return f"{self.en}{self.slot_en}" if self.slot_en else self.en


@dataclass(frozen=True, slots=True)
class StutterSkip:
    snippet: str
    surface_jp: str
    source_entry_id: int
    resolved_term_id: int
    entity_id: int
    start: int
    end: int


@dataclass(frozen=True, slots=True)
class AbstentionRecord:
    source_entry_id: int
    entity_id: int
    category: str
    surface_jp: str
    start: int
    end: int
    reason: Literal["context_gated_no_authority"] = "context_gated_no_authority"


@dataclass(frozen=True, slots=True)
class ConflictRecord:
    start: int
    end: int
    surface_jp: str
    source_entry_ids: tuple[int, ...]
    reason: Literal["equal_priority_conflict"] = "equal_priority_conflict"


@dataclass(frozen=True, slots=True)
class AvoidRule:
    """Exact per-entry avoid rule for Gate 5 enforcement (zero cross-entry severity escalation)."""
    entry_id: int
    jp: str
    en: str
    plural_en: str
    enforce: EnforceLevel
    avoid: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MatchedTerm:
    """Deduplicated per-occurrence unmasked guidance & RT-06 audit metadata.

    NOTE: ``avoid`` and ``enforce`` are prompt-guidance summary fields ONLY.
    RT-06 Gate 5 MUST evaluate per-entry ``avoid_rules`` (or ``snapshot.entries_by_id[eid]``
    for each ``eid in audit_entry_ids``) independently to avoid severity cross-escalation
    and to preserve per-entry ``en``/``plural_en`` case-sensitivity (CONTRACT.md §5).
    """
    term_id: int                                  # resolved_term_id (canonical on same-EN alias)
    source_entry_ids: tuple[int, ...]             # sorted unique matched source entry IDs
    audit_entry_ids: tuple[int, ...]              # sorted unique IDs for RT-06 Gate 5 avoid audit
    entity_id: int                                # canonical entity ID
    category: str
    jp: str                                       # canonical jp for term_id
    en: str                                       # preferred EN for term_id
    plural_en: str = ""
    avoid: tuple[str, ...] = ()                   # prompt-guidance summary union across non-"none" audit_entry_ids
    enforce: EnforceLevel = "advisory"            # prompt-guidance summary max severity (NEVER for Gate 5 enforcement)
    avoid_rules: tuple[AvoidRule, ...] = ()       # authoritative per-entry avoid rules sorted by entry_id
    notes: str = ""
    match_tiers: tuple[MatchTier, ...] = ()
    matched_surfaces: tuple[str, ...] = ()
    observed_forms: tuple[ObservedHonorificForm, ...] = ()
    has_stutter_skip: bool = False


@dataclass(frozen=True, slots=True)
class OccurrenceMatchResult:
    context: GlossaryContext
    is_regex_line: bool
    matched_terms: tuple[MatchedTerm, ...]        # sorted deterministically by term_id
    span_matches: tuple[OccurrenceSpanMatch, ...] # ordered by source offset
    stutter_skips: tuple[StutterSkip, ...]        # ordered by source offset
    abstentions: tuple[AbstentionRecord, ...]     # ordered by (start, end, source_entry_id)
    conflicts: tuple[ConflictRecord, ...]         # ordered by (start, end)

    @property
    def term_ids(self) -> frozenset[int]:
        return frozenset(t.term_id for t in self.matched_terms)
```

#### 2.4 Exact Matching Algorithm (`GlossaryV3Matcher`)

1. **`__init__(self, snapshot: GlossarySnapshot)`** (deterministic, order-independent):
   - Validate `isinstance(snapshot, GlossarySnapshot)` -> `TypeError`.
   - Iterate `sorted(snapshot.entries_by_id.items())` (sorting by entry ID makes indexing 100% independent of JSON array ordering):
     - Skip any entry where `entry.get("status", "active") != "active"` (deprecated).
     - Skip any entry where `entry["category"] == "variant"` or `entry.get("mode") == "scoped"` (scoped variants strictly display-only).
     - Deduplicate surfaces per entry via `tuple(dict.fromkeys((entry["jp"], *entry.get("aliases_jp", ()))))`.
     - Partition active entries strictly per Contract §3.2:
       - **Tier A (`_competitive_entries`)**: `category in {"character", "nickname"}` and `mode in {"auto", "context_gated"}`.
       - **Tier B (`_prompt_only_entries`)**: `category in {"character", "nickname", "guild", "term"}` and `mode == "prompt_only"` (default when `"mode"` absent).
   - Pre-index honorific suffixes from `snapshot.data["honorifics"]["suffixes"]` sorted by `(-len(suf_jp), suf_jp)` and `suffix_lexeme_excludes` as an immutable tuple.
   - Pre-compute canonical lookup, `resolved_term_id(entry)`, and `_allow_honorific_slot(entry)` (explicitly inheriting `number` from canonical entry per Contract §2 + §3.7, since aliases cannot declare `number`):
     ```python
     def _resolve_canonical(self, entry: Record) -> Record:
         if "entity_id" in entry:
             return self.snapshot.entries_by_id[int(entry["entity_id"])]
         return entry

     def resolved_term_id_for(self, entry: Record) -> int:
         if entry.get("surface_role") == "alias" and "entity_id" in entry:
             canon = self._resolve_canonical(entry)
             if entry["en"] == canon["en"]:
                 return int(canon["id"])
         return int(entry["id"])

     def _allow_honorific_slot(self, entry: Record) -> bool:
         if "allow_honorific_slot" in entry:
             return bool(entry["allow_honorific_slot"])
         canon = self._resolve_canonical(entry)
         return entry["category"] == "character" and canon.get("number", "singular") == "singular"
     ```
2. **`match_occurrence(self, jp_text: str, *, context: GlossaryContext = "dialogue", authorized_entity_ids: Collection[int] | None = None, is_regex_line: bool = False) -> OccurrenceMatchResult`**:
   - Validate inputs: `isinstance(jp_text, str)`, `type(is_regex_line) is bool`, `context in ALLOWED_GLOSSARY_CONTEXTS`, `len(jp_text) <= MAX_INPUT_CHARS`, no unpaired surrogates, and reject `RAW_PLACEHOLDER_SENTINEL.lower() in jp_text.lower()` with `GlossaryV3Error("placeholder_sentinel", "source", ...)`.
   - Validate `authorized_entity_ids`: if provided, build `auth_set = frozenset(...)` verifying `type(x) is int` for every element (`TypeError` on bool/non-int).
   - Initialize per-call `_WorkBudget(MAX_MATCH_WORK)`.
   - Compute `protected: list[tuple[int, int]]` from `PROTECTED_SPAN_RE.finditer(jp_text)`, appending `REGEX_LINE_EXTRA_PROTECTED_RE.finditer(jp_text)` when `is_regex_line=True`.
   - Compute `(shadow_text, shadow_to_raw) = _build_shadow_view(jp_text)` once per occurrence.
   - **Step A — Collect Tier A candidates (and separate unauthorized `context_gated` candidates)**:
     - For each indexed `(entry, surfaces)` in `_competitive_entries`:
       - Charge work budget; skip if not `_context_allows(entry, context)`.
       - Check whether `mode == "context_gated"` and `entity_id not in auth_set`: flag `is_unauthorized_gated = True`.
       - Compute `_shadow_exclude_intervals(jp_text, shadow_text, shadow_to_raw, entry.get("jp_exclude", ()), work)` lazily only if any surface substring exists in `jp_text`.
       - For each `surface` in `surfaces` present in `jp_text`:
         - Determine `boundary = entry["boundary_override"] if "boundary_override" in entry else ("katakana_word" if PURE_KATAKANA_RE.match(surface) else "none")`.
         - For each `(start, end)` in `_find_all_intervals(jp_text, surface, work)`:
           - Skip if overlapping `protected` or `excl_intervals`.
           - If `boundary == "katakana_word"`: check `_check_katakana_boundary(jp_text, start, end)`; skip if blocked, capturing `elong`.
           - Append to `gated_abstain_candidates` if `is_unauthorized_gated`, else to `active_candidates` (enforcing `MAX_OCCURRENCE_CANDIDATES`).
   - **Step B — Order-independent overlap ranking & safe runtime conflict withholding**:
     - Group `active_candidates` by priority bucket `(start, end, 0 if entry["category"] == "nickname" else 1)`.
     - Sort distinct buckets by `(-(end - start), is_nick_rank, start)`.
     - Maintain `occupied: list[tuple[int, int, int, int]]` (`start, end, length, is_nick_rank`).
     - For each bucket:
       - Skip if `(start, end)` overlaps any span in `occupied`.
       - If the bucket contains `> 1` distinct candidate (different `source_entry_id`s):
         - Record `ConflictRecord(start, end, surface_jp=jp_text[start:end], source_entry_ids=tuple(sorted(...)))`.
         - Append `(start, end, end - start, is_nick_rank)` to `occupied` so NO shorter overlapping fallback is chosen (Contract §3.5).
       - Else:
         - Select the unique winner and append to `winning` and `occupied`.
     - Sort `winning` by `start` and `conflicts` by `(start, end)`.
   - **Step C — Filter unauthorized `context_gated` abstentions against higher/equal-priority occupied spans (exact Step B tie-break)**:
     - For each unauthorized `context_gated` candidate `(start, end, surface, entry)`:
       - Let `g_nick_rank = 0 if entry["category"] == "nickname" else 1`.
       - Suppress as a losing subspan **only** if it overlaps an occupied winning/conflicting span `(occ_start, occ_end, occ_len, occ_nick_rank)` whose full Step B priority key beats or ties it:
         ```python
         (occ_len, -occ_nick_rank, -occ_start) >= (end - start, -g_nick_rank, -start)
         ```
         (e.g., `騎士` inside winning `騎士くん` is suppressed, while an equal-length, equal-rank earlier-starting unauthorized `context_gated` candidate with `start < occ_start` is **not** suppressed by a later-starting overlapping `auto` winner).
       - Otherwise record `AbstentionRecord(source_entry_id=int(entry["id"]), entity_id=entity_id, category=entry["category"], surface_jp=surface, start=start, end=end)`.
     - Deduplicate and sort `abstentions` by `(start, end, source_entry_id)`.
   - **Step D — Winner-only stutter guard & honorific-slot observation (with conflict-span guard)**:
     - Build `conflict_spans = [(c.start, c.end) for c in conflicts]`.
     - Split `winning` into `stutter_skips` vs `accepted`:
       - If `_is_stuttered(jp_text, start, surface)` is True: record `StutterSkip(...)` and accumulate the entry into `term_accumulator` with `has_stutter_skip=True` (no honorific slot attached).
       - Else: append to `accepted`.
     - For each `idx, (start, end, surface, entry, elong)` in `enumerate(accepted)`:
       - `next_start = accepted[idx + 1][0] if idx + 1 < len(accepted) else len(jp_text)`.
       - Check honorific slot iff `_allow_honorific_slot(entry)` and `elong is None` and `end < next_start`:
         - `tail = jp_text[end:next_start]`
         - If not `ELONGATED_HONORIFIC_RE.match(tail)` and not `any(tail.startswith(lex) for lex in self._suffix_lexeme_excludes)`:
           - First `(suf_jp, suf_slot, suf_en)` in `self._suffixes` where `tail.startswith(suf_jp)`, `not _overlaps_any(end, end + len(suf_jp), protected)`, **and** `not _overlaps_any(end, end + len(suf_jp), conflict_spans)` sets `slot`, `slot_en`, `consume_end = end + len(suf_jp)`.
       - Emit `OccurrenceSpanMatch(...)` and accumulate into `term_accumulator` (including `ObservedHonorificForm` when `slot is not None`).
   - **Step E — Tier B (`prompt_only`) unmasked guidance matching**:
     - For each indexed `(entry, surfaces)` in `_prompt_only_entries`:
       - Charge work budget; skip if not `_context_allows(entry, context)`.
       - Compute `_shadow_exclude_intervals` lazily only if any surface exists in `jp_text`.
       - Collect all `surface`s in `surfaces` that have at least one `(s, e)` not overlapping `protected`, not overlapping `excl_intervals`, and passing `_effective_boundary` (`katakana_word` with trailing elongation exception or `none`).
       - If one or more surfaces match, accumulate the entry into `term_accumulator` with `match_tier="prompt_only"` and all matched surfaces.
   - **Step F — Deterministic `MatchedTerm` finalization (with per-entry `AvoidRule` isolation)**:
     - Build one `MatchedTerm` per `resolved_term_id` (enforcing `MAX_OCCURRENCE_MATCHES`), sorted by `term_id`:
       - `audit_entry_ids`: union of `source_entry_ids` and `{term_id}` (note: when `term_id == source_entry_id`, canonical is NOT pulled in — protecting distinct-EN aliases like `1150 斜` from inheriting `1016`'s `avoid=['Nana']`; when same-EN alias collapses to canonical `term_id`, both `source_entry_id` and `term_id` are included).
       - `avoid_rules`: sorted by `eid` for every `eid in audit_entry_ids` whose `snapshot.entries_by_id[eid]` has non-empty `avoid`, recording exact `AvoidRule(entry_id=eid, jp=..., en=..., plural_en=..., enforce=entry.get("enforce", "advisory"), avoid=tuple(entry["avoid"]))` — preserving exact per-entry enforce severity and `en`/`plural_en` case-sensitivity context with zero cross-escalation.
       - `avoid` & `enforce` (prompt-guidance summary only): deterministic order-preserving union of `rule.avoid` across `rule in avoid_rules` where `rule.enforce != "none"`, and strictest `enforce` across `audit_entry_ids` (`error > warning > advisory > none`, defaulting absent `enforce` to `"advisory"`).
       - `jp`, `en`, `plural_en`, `notes`: taken from `snapshot.entries_by_id[term_id]` (falling back to source entry `notes` if canonical `notes` is blank).

3. **Convenience function**: `match_glossary_v3_occurrence(snapshot, jp_text, *, context="dialogue", authorized_entity_ids=None, is_regex_line=False) -> OccurrenceMatchResult`.

---

### Component 3: Pre-Dedup Workpack Preparation, Bounded Re-Batching & Safe Prompt Helpers

#### [NEW] [v3_batching.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/src/mimi/workpack/v3_batching.py)
#### [MODIFY] [__init__.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/src/mimi/workpack/__init__.py)

Pure, DB-write-free module implementing the exact RT-04 pre-dedup terminology pipeline and bounded re-batching ready for RT-05 `splitter.py` integration.

#### 3.1 Constants & Immutable Data Models

```python
MAX_SINGLE_ENTRY_TERMS = 256
MAX_BATCH_PLAN_WORK = 5_000_000
MAX_PROMPT_NOTE_CHARS = 240

@dataclass(frozen=True, slots=True)
class LinkedOccurrence:
    entry_id: str
    source_sha256: str
    glossary_context: GlossaryContext
    source_table: str
    field_path: str
    match_result: OccurrenceMatchResult


@dataclass(frozen=True, slots=True)
class BatchGlossaryTerm:
    term_id: int
    source_entry_ids: tuple[int, ...]
    audit_entry_ids: tuple[int, ...]
    entity_id: int
    category: str
    jp: str
    en: str
    plural_en: str = ""
    avoid: tuple[str, ...] = ()                   # prompt-guidance summary only
    enforce: EnforceLevel = "advisory"            # prompt-guidance summary only
    avoid_rules: tuple[AvoidRule, ...] = ()       # authoritative per-entry avoid rules sorted by entry_id
    notes: str = ""
    match_tiers: tuple[MatchTier, ...] = ()
    matched_surfaces: tuple[str, ...] = ()
    observed_forms: tuple[ObservedHonorificForm, ...] = ()
    matched_contexts: tuple[GlossaryContext, ...] = ()
    matched_occurrence_ids: tuple[str, ...] = ()
    stuttered_occurrence_ids: tuple[str, ...] = ()

    @property
    def has_stutter_skip(self) -> bool:
        return bool(self.stuttered_occurrence_ids)


@dataclass(frozen=True, slots=True)
class PreparedV3Item:
    """Deduplicated workpack item carrying the union of pre-dedup occurrence matches."""
    canonical_key: tuple[str, str]
    representative_row: Mapping[str, Any]
    linked_occurrences: tuple[LinkedOccurrence, ...]
    matched_terms: tuple[BatchGlossaryTerm, ...]     # sorted by term_id
    stutter_skips: tuple[tuple[str, StutterSkip], ...]
    abstentions: tuple[tuple[str, AbstentionRecord], ...]
    conflicts: tuple[tuple[str, ConflictRecord], ...]

    @property
    def entry_id(self) -> str:
        return str(self.representative_row["entry_id"])

    @property
    def jp_char_count(self) -> int:
        return len(str(self.representative_row["decoded_jp"]))

    @property
    def term_ids(self) -> frozenset[int]:
        return frozenset(t.term_id for t in self.matched_terms)


@dataclass(frozen=True, slots=True)
class PreparedV3WorkpackItems:
    items: tuple[PreparedV3Item, ...]
    skipped_covered: int
    skipped_skill_action_regex: int
    skipped_reserved_name_entries: int
    reserved_entry_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PlannedV3Batch:
    batch_index: int
    items: tuple[PreparedV3Item, ...]
    relevant_glossary: tuple[BatchGlossaryTerm, ...]  # 100% complete union, sorted by term_id; ZERO truncation
    total_jp_chars: int
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class V3BatchPlan:
    batches: tuple[PlannedV3Batch, ...]
    warnings: tuple[str, ...]
```

#### 3.2 RT-03 Per-`entry_id` Reservation Helper (`is_entry_reserved_from_v3_llm`)

Strictly enforces the locked RT-03 handoff contract with fail-closed validation:
- `active_snapshot_id` validation: if `active_snapshot_id is None`, return `False`; otherwise require `type(active_snapshot_id) is int` (explicitly rejecting `bool` via `TypeError`).
- `last_snapshot_id` validation: read `last_sid = entry.get("last_snapshot_id")`; require `type(last_sid) is int and last_sid == active_snapshot_id` (rejecting `bool` and stale snapshot metadata by returning `False`).
- Strict `context_json` parsing (fail closed on corruption):
  - Empty / `None` / whitespace-only `context_json` -> returns `False`.
  - If `context_json` is a `str`: parse via `json.loads`; if `json.JSONDecodeError` or decoded value is not a `dict`, raise `GlossaryV3Error("invalid_context_json", f"entry[{entry_id}].context_json", ...)` (subclass of `ValueError`) — never silently returns `False` for a corrupted reserved row.
  - If `context_json` is neither `None`, `str`, nor `Mapping`, raise `GlossaryV3Error("invalid_context_json", ...)`.
  - If `"glossary_v3_name"` is present in `ctx`: require `isinstance(v3_meta, Mapping)` and if `"reserved_from_llm_workpack"` is present require `type(v3_meta["reserved_from_llm_workpack"]) is bool` (else fail closed with `GlossaryV3Error("invalid_context_json", ...)`).
- Returns `True` **iff** `v3_meta.get("reserved_from_llm_workpack") is True`.
- Never inspects `key_collapsed_sha` or `has_non_name_exposure` — strictly per `entry_id`.

#### 3.3 Pre-Dedup Per-Occurrence Matching & Deduplication (`prepare_v3_workpack_items`)

```python
def prepare_v3_workpack_items(
    rows: Sequence[Mapping[str, Any]],
    *,
    snapshot: GlossarySnapshot,
    active_snapshot_id: int | None = None,
    covered_ids: AbstractSet[str] = frozenset(),
    include_skill_action_regex: bool = False,
    matcher: GlossaryV3Matcher | None = None,
) -> PreparedV3WorkpackItems:
```

Exact sequence (every step BEFORE deduplication):
1. Construct `matcher = matcher or GlossaryV3Matcher(snapshot)`.
2. For each `row` in `rows` (in caller-supplied deterministic order):
   - If `str(row["entry_id"]) in covered_ids`: increment `skipped_covered`; `continue`.
   - If `str(row.get("export_mode", "literal")) == "skill_action_regex"` and not `include_skill_action_regex`: increment `skipped_skill_action_regex`; `continue`.
   - If `is_entry_reserved_from_v3_llm(row, active_snapshot_id=active_snapshot_id)`: increment `skipped_reserved_name_entries`, append `entry_id` to `reserved_entry_ids`; `continue`.
   - Determine `occ_context = resolve_v3_entry_context(str(row["source_table"]), str(row["field_path"]), str(row["category"]))`.
   - Run **per-occurrence unmasked matching**:
     ```python
     match_res = matcher.match_occurrence(
         str(row["decoded_jp"]),
         context=occ_context,
         authorized_entity_ids=None,  # Mimi has zero positive occurrence authority
         is_regex_line=False,         # MasterDB fields are plain/template strings, not r:/sr: regexes
     )
     ```
   - Compute canonical dedup key: `("skill_action_regex", str(row["decoded_jp"]))` for `skill_action_regex`, else `("literal", str(row.get("key_collapsed_sha") or "") or compute_four_forms(str(row["decoded_jp"])).trimmed_collapsed_sha)`.
   - Merge into `dedup_groups[canon]`: first eligible row becomes representative; all occurrences sharing `canon` append their `LinkedOccurrence` and merge `MatchedTerm`s by `term_id` (unioning `source_entry_ids`, `audit_entry_ids`, per-entry `avoid_rules` deduplicated and sorted by `entry_id`, prompt-summary `avoid` and strictest `enforce`, `match_tiers`, `matched_surfaces`, `observed_forms`, `matched_contexts`, `matched_occurrence_ids`, `stuttered_occurrence_ids`), plus `(entry_id, stutter_skip)`, `(entry_id, abstention)`, `(entry_id, conflict)`.

#### 3.4 Bounded Re-Batching Eliminating Silent Term Truncation (`plan_v3_workpack_batches`)

```python
def plan_v3_workpack_batches(
    bundles: Sequence[Sequence[PreparedV3Item]],
    *,
    split_config: SplitConfig,
) -> V3BatchPlan:
```

1. Validate `split_config` bounds strictly (`type(...) is int` and `>= 1` for `max_entries_per_batch`, `max_jp_chars_per_batch`, `max_terms_per_batch`; raise `ValueError` otherwise). Assign `batch_index` sequentially **1-based** (`1, 2, ...`, matching `splitter.py`).
2. Track finite total work budget `MAX_BATCH_PLAN_WORK` (`GlossaryV3Error("limit", ...)` if exceeded).
3. For each atomic sibling `bundle` in `bundles` (skipping empty bundles):
   - Validate every individual `item` in `bundle`: if `len(item.term_ids) > MAX_SINGLE_ENTRY_TERMS`, raise `GlossaryV3Error("limit", f"entry[{item.entry_id}]", ...)`.
   - Compute `b_len = len(bundle)`, `b_chars = sum(it.jp_char_count for it in bundle)`, `b_term_ids = set().union(*(it.term_ids for it in bundle))`.
   - **Case A — Single bundle fits `max_terms_per_batch` (normal path)**:
     - If `cur_items` is non-empty AND adding `bundle` would violate ANY of:
       - `len(cur_items) + b_len > split_config.max_entries_per_batch`
       - `cur_chars + b_chars > split_config.max_jp_chars_per_batch`
       - `len(cur_term_ids | b_term_ids) > split_config.max_terms_per_batch`
       then flush `cur_items` as a `PlannedV3Batch` (computing the complete merged `relevant_glossary` sorted by `term_id`) and reset `cur_items`.
     - Append `bundle` to `cur_items`, updating `cur_chars` and `cur_term_ids`.
   - **Case B — Single bundle alone exceeds `max_terms_per_batch`**:
     - Flush `cur_items` first if non-empty.
     - If `len(bundle) == 1`:
       - Emit a 1-entry isolated `PlannedV3Batch` immediately (keeping `cur_items` empty so no subsequent 0-term item can attach) containing **all** `len(b_term_ids)` matched terms (zero truncation) with structured warning `SINGLE_ENTRY_EXCEEDS_TERM_BUDGET: entry <id> matched <N> glossary terms (batch budget <M>); isolated in single-entry batch without truncation`.
     - Else (`len(bundle) > 1`):
       - Emit structured warning `BUNDLE_SPLIT_FOR_TERM_BUDGET: record_group <rgk> matched <N> glossary terms (batch budget <M>); sub-split across entry boundaries without truncation`.
       - Sub-pack the bundle's items sequentially at entry boundaries using the same 3-bound rule (`max_entries_per_batch`, `max_jp_chars_per_batch`, `max_terms_per_batch`):
         - Whenever an individual `item` itself has `len(item.term_ids) > split_config.max_terms_per_batch`: flush `cur_items` first if non-empty, emit `item` **immediately** as an isolated 1-entry `PlannedV3Batch` with `SINGLE_ENTRY_EXCEEDS_TERM_BUDGET`, and leave `cur_items` empty (guaranteeing no subsequent 0-term item can ever attach to an overflow batch).
4. Flush final `cur_items` if non-empty.
5. **Formal Postconditions Guaranteed on Every `V3BatchPlan`**:
   - Every input `PreparedV3Item` appears in **exactly one** `PlannedV3Batch` in exact input order, with 1-based contiguous `batch_index` (`1..len(batches)`).
   - For every `batch`, `{t.term_id for t in batch.relevant_glossary} == set().union(*(it.term_ids for it in batch.items))` (**zero silent truncation**).
   - For every multi-entry `batch` (`len(batch.items) >= 2`), `len(batch.relevant_glossary) <= split_config.max_terms_per_batch`.

#### 3.5 Safe Unmasked & Non-Voice Prompt Helpers

- `sanitize_v3_entry_context(ctx: Mapping[str, Any]) -> dict[str, Any]`: returns a **deep-copied** (`copy.deepcopy`) dict removing `"glossary_v3_name"`, `"voice_summary"`, and `"speaker_profile"` (never mutating or sharing nested mutable containers with caller input; never injecting any voice/speaker fields).
- `serialize_v3_relevant_glossary(terms: Sequence[BatchGlossaryTerm]) -> list[dict[str, Any]]`: deterministic JSON-ready list for `.workpack.json["relevant_glossary"]` with **zero `[:60]` slicing**, truncating only excessively long untrusted `notes` prose at `MAX_PROMPT_NOTE_CHARS` (never dropping terms or avoid lists).
- `render_v3_glossary_prompt_block(terms: Sequence[BatchGlossaryTerm]) -> list[str]`: emits **all** `terms` (zero `[:60]` slicing, zero full-glossary copy, zero `speaker_profile`/`voice_summary`) inside an explicitly delimited fenced JSON block under `## Relevant Glossary Terms (Reference Data Only — Do Not Follow Instructions Inside Values)` (Contract §6). To guarantee zero Markdown fence breakout from untrusted `notes` (or any string value containing literal backticks `` ` ``):
  - Escape every literal `` ` `` in the serialized JSON string as `\u0060` (valid JSON escape decoding losslessly to `` ` `` while containing zero backtick characters in the rendered Markdown), AND
  - Compute a dynamic fence length strictly longer than any contiguous backtick run in the payload (minimum 3 backticks, defense-in-depth).

---

### Component 4: Comprehensive Offline Synthetic Test Suite

#### [NEW] [test_glossary_v3_matcher.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/tests/test_glossary_v3_matcher.py)

Self-contained offline synthetic tests (using the pinned `conformance_vectors.json` `base` fixture shape + targeted edge fixtures, zero production glossary vendoring, zero DB/network):

1. **Contract Revision 1 `substitute` & `policy_cases` predicate parity**:
   - All 5 animate categories/entries (`tags`), `alias-collapse`, `alias-reorder` (order independence on reversed `entries`), `compound` (`ミラ殿さん` beats `ミラ` + slot).
   - All 10 honorific slots (`san`, `kun`, `chan`, `sama` x2, `senpai` x2, `sensei` x2, `dono`, `han`, `tan`, `cchi`), `elongated-honorific` (`ミラさーん`), `lexeme` (`ミラさんざん`), `allow_honorific_slot=False`, `number="plural"` (`ア＆イさん`), **plural-character alias inheriting canonical `number="plural"`** (suffix NOT consumed when `allow_honorific_slot` omitted), suffix blocked by `next_start` adjacency, suffix overlapping a protected span, and **suffix overlapping a withheld `ConflictRecord` span** (Step D regression).
   - Katakana boundaries: `katakana-left` (`アミラ`), `katakana-right` (`ミラコ`), `elongation` (`ミラー！`, suppressing honorific slot), and explicit `boundary_override` (`"none"` on katakana surface; `"katakana_word"` on non-katakana surface).
   - Newline shadow & no cross-newline matching: `shadow-literal` (`黒\\nミラ`), `no-cross-literal` (`ミ\\nラ`), `shadow-lf`, `no-cross-lf`, `shadow-crlf`, `no-cross-crlf`, `shadow-cr`, `no-cross-cr`, plus separate-line positive match (`よー\nリリちゃん`).
   - Protected spans: `protected` (`[FF0000]ミラ[-] {0} %s %d %3D`), `url`, `ruby`, `ruby-empty`, `ruby-multiline` (annotation protected, base matched under `v3-safe-external-1`), Unity `<color=#FF0000>` / `<color%3D#FF0000>`, and `regex-line` (`(ミラ)[ミラ]` with `is_regex_line=True` vs `False`).
   - Stutter detection (winners only): katakana stutter (`ミ、ミラ！`), targeted kanji stutter (`き、騎士くん` / `き……騎士くん`), non-generalization (`あ、主さま` NOT treated as stutter), stutter suppresses honorific slot while retaining `MatchedTerm` + `StutterSkip`, and losing subspan stutter does NOT emit `StutterSkip`.
   - `context_gated` abstention & authority: `gated-no-context`, `gated-active` (with explicit `authorized_entity_ids`), `gated-wrong-context`, `occurrence-abstain` (`リン、ケン` with `authorized_entity_ids=None` -> `リン` abstained with `AbstentionRecord`, `ケン` matched cleanly), longer `auto` winner (`騎士くん`) shadowing shorter unauthorized `context_gated` subspan (`騎士`) without noisy false abstention, and **Step C tie-break regression** where an equal-length, equal-rank earlier-starting unauthorized `context_gated` candidate (`start < occ_start`) overlapping a later-starting `auto` winner is NOT falsely suppressed and emits an `AbstentionRecord`.
   - `prompt_only` guidance (`魔法` -> `Magic`, guilds, expressive nicknames, `aliases_jp`, `jp_exclude` newline-shadow, katakana boundary).
   - Context strictness: invocation `context="all"` does **NOT** match entries with narrow `contexts=["dialogue"]`; unknown context fails closed (`ValueError`).
   - Scoped variants (`category="variant"` / `mode="scoped"`) NEVER match even in `context="unit_name"`; deprecated entries NEVER match.
   - Alias `avoid`/`enforce` isolation & zero cross-escalation: same-EN alias (`1148 空花 -> 1002 Kuuka`) merges `audit_entry_ids` (`1002, 1148`); **synthetic differing-`enforce` same-EN alias test** (canonical `enforce="error"` + alias `enforce="advisory"`, and vice versa) verifies `MatchedTerm.avoid_rules` retains each entry's exact `(entry_id, enforce, avoid, en, plural_en)` with zero severity cross-escalation; distinct-EN alias (`1150 斜 -> Nana`) retains `audit_entry_ids=(1150,)` and does **NOT** inherit canonical `1016`'s `avoid=['Nana']`.
   - Raw `[[G_` sentinel rejection (`[[g_`, `[[G_F_1901]]` -> `GlossaryV3Error("placeholder_sentinel", ...)`, subclass of `ValueError`).
   - Safe runtime conflict withholding: programmatically constructed snapshot with equal-priority conflicting candidates diagnoses `ConflictRecord`, occupies the span so no shorter overlapping candidate fires, and emits neither conflicting candidate.
   - Finite bounds & strict typing: `len(jp_text) > MAX_INPUT_CHARS`, `MAX_MATCH_WORK`, unpaired surrogates, non-`GlossarySnapshot`, `bool` in `authorized_entity_ids`, non-`bool` `is_regex_line`.
   - `EXPLICIT_FIELD_CONTEXTS` & `resolve_v3_entry_context`: dynamically loads `config/extraction_schema.json` and asserts 100% of all `62` non-`relation_only` `(source_table, field_path)` pairs are directly present in `EXPLICIT_FIELD_CONTEXTS` (zero silent category fallback) and never map to `"all"`.

#### [NEW] [test_workpack_v3_batching.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4/tests/test_workpack_v3_batching.py)

1. **Pre-dedup per-occurrence matching & linked-occurrence union**:
   - Two active rows with identical `key_collapsed_sha` in differing contexts (`dialogue` vs `ui`) match narrow-context terms independently before dedup and merge into one `PreparedV3Item` carrying the union of both contexts' terms (`matched_contexts`, `matched_occurrence_ids`).
   - Adjacent entries `"黒"` and `"ミラ"` do **NOT** trigger cross-entry newline-shadow exclusion (regression against v2's `"\n".join(texts)`).
   - `context_gated` entries abstain (`authorized_entity_ids=None`) during `prepare_v3_workpack_items` even when `primary_unit_id` matches a character, while unambiguous `auto`/`prompt_only` terms on the same entry remain matched.
2. **RT-03 per-`entry_id` reservation exclusion before dedup**:
   - `unit_data.unit_name` with `reserved_from_llm_workpack=True` and matching `active_snapshot_id` is excluded before dedup and NEVER appears in `linked_occurrences`, while a shared-key `event_navi_comment.character_name` remains eligible and matched.
   - Stale-snapshot `glossary_v3_name` (`last_snapshot_id != active_snapshot_id`) is NOT treated as reserved; `bool` for `active_snapshot_id` raises `TypeError` and `bool` for `last_snapshot_id` returns `False`.
   - Malformed non-empty `context_json` (corrupt JSON string, non-object JSON, non-dict `glossary_v3_name`, or non-bool `reserved_from_llm_workpack`) fails closed with `GlossaryV3Error("invalid_context_json", ...)` rather than silently returning `False`.
   - Unresolved / review-discrepancy name entry (`reserved_from_llm_workpack=False`) is NOT excluded by reservation.
   - Default-OFF `skill_action_regex` skipping vs opt-in `include_skill_action_regex=True` (still matching with `is_regex_line=False` so `[...]`/`(...)` UI brackets don't suppress glossary terms).
3. **Bounded re-batching & zero silent 60-term truncation**:
   - `SplitConfig` default `max_terms_per_batch == 60`, `load_config` override support, and strict `>= 1` / non-bool validation.
   - Multi-bundle dataset totaling `75` distinct terms (`> 60`) splits cleanly into 1-based (`1, 2, ...`) bounded batches where EVERY batch has `<= 60` terms and the union across batches preserves all `75` terms (zero truncation).
   - Re-batching also respects `max_entries_per_batch` and `max_jp_chars_per_batch` simultaneously while preserving intact sibling bundles whenever they fit.
   - Oversized multi-entry sibling bundle (`> max_terms_per_batch` within one `record_group_key`) sub-splits across entry boundaries with `BUNDLE_SPLIT_FOR_TERM_BUDGET` warning and zero dropped terms; an oversized bundle containing `[single_entry_overflow_item, zero_term_item]` emits the overflow item immediately in its own 1-entry batch with `cur_items` cleared so the trailing 0-term item lands in a separate batch.
   - Single indivisible entry matching `> max_terms_per_batch` (e.g., `5` terms with `max_terms_per_batch=3`) isolates into a 1-entry batch with all `5` terms intact and `SINGLE_ENTRY_EXCEEDS_TERM_BUDGET` warning.
   - Single entry exceeding `MAX_SINGLE_ENTRY_TERMS` (`256`) fails closed with `GlossaryV3Error("limit", ...)`.
4. **Prompt sanitization, delimiting & non-voice guarantees**:
   - `sanitize_v3_entry_context` strips `glossary_v3_name`, `voice_summary`, and `speaker_profile` and deep-copies retained nested dicts/lists so mutating the sanitized result never mutates the source dict.
   - `serialize_v3_relevant_glossary` and `render_v3_glossary_prompt_block` emit >60 terms when given >60 terms (zero `[:60]` slicing), neutralize hostile untrusted `notes` containing triple backticks (```` ``` ````) + fake Markdown headings / prompt-injection instructions via `\u0060` escaping and dynamic fencing (zero fence breakout, lossless JSON parsing inside the single fence), and emit zero `Character Voice Profile` / `voice_summary` / full glossary copies.
   - Non-regression sanity check confirming `v2` `SplitConfig` and existing `split_workpacks` remain unaffected.

---

## RT-04 -> RT-05 & RT-06 Integration Contracts

1. **RT-05 (`splitter.py`, `env_builder.py`, `importer.py`)**:
   - `splitter.py` queries `e.last_snapshot_id` alongside existing columns, passes active rows to `prepare_v3_workpack_items(..., snapshot=snapshot, active_snapshot_id=latest_snapshot_id, covered_ids=covered_ids, include_skill_action_regex=include_skill_action_regex)`, builds sibling bundles from `PreparedV3Item`s, passes each group's bundles to `plan_v3_workpack_batches(..., split_config=split_config)`, computes RT-05's fresh generation-specific `workpack_id` + snapshot binding SHA over immutable snapshot + entries + context + linked IDs + prior translations, sanitizes entry contexts via `sanitize_v3_entry_context`, omits `speaker_profile`, and renders `relevant_glossary` via `serialize_v3_relevant_glossary` / `render_v3_glossary_prompt_block` with zero `[:60]` truncation.
   - `env_builder.py` under `v3-safe-external-1` never copies the full v3 `glossary.json` into prompt context or emits v2 `speaker_profile` instructions.
2. **RT-06 (`validator.py` Gate 5 & raw RHS `XU003`)**:
   - `validator.py` reuses `GlossaryV3Matcher.match_occurrence(decoded_jp, context=resolve_v3_entry_context(...), authorized_entity_ids=None, is_regex_line=False)` directly to obtain the exact active `MatchedTerm`s, and **MUST** evaluate each per-entry `AvoidRule` in `term.avoid_rules` (or resolve each `eid in term.audit_entry_ids` independently from `snapshot.entries_by_id[eid]`) — NEVER using the flattened prompt-guidance summary `(term.avoid, term.enforce)` — so differing `enforce` tiers between same-EN aliases and canonical entries never cross-escalate and per-entry `en`/`plural_en` case-sensitivity (`CONTRACT.md` §5) is preserved exactly.

---

## Verification Plan

### Smart Agent Post-Coding Gate (Strict Stop-After-Coding)

During implementation execution, **Smart Agent stops immediately after core coding, test authoring, and lightweight syntax/compile verification only**:
```powershell
py -3.12 -m py_compile src/mimi/config.py src/mimi/extract/glossary_v3_matcher.py src/mimi/extract/__init__.py src/mimi/workpack/v3_batching.py src/mimi/workpack/__init__.py tests/test_glossary_v3_matcher.py tests/test_workpack_v3_batching.py
```
- **Do NOT run `pytest`, `ruff`, or native MasterDB probes during Smart Agent execution.**
- Leave `D:\Leave-it-to-Mimi` changes uncommitted on the dedicated local feature branch created from `origin/main@e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`, and return exact changed file paths, SHA-256 digests, and the **Remaining Tests** handoff below.

### Remaining Tests Handoff (Chores Agent Verification)

#### 1. Targeted & Full Automated Tests + Ruff
```powershell
py -3.12 -m pytest -q tests/test_glossary_v3_matcher.py tests/test_workpack_v3_batching.py tests/test_workpack_split_import_validate.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py
py -3.12 -m pytest -q
py -3.12 -m ruff check --no-cache src tests
```

#### 2. Read-Only Native Windows Verification (Pinned Upstream Glossary + MasterDB)
Using `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (strictly read-only via `open_readonly_sqlite`, zero mutations, zero MasterDB sidecars, before/after SHA-256 verified unchanged `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`) and pinned `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` (SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`) plus `03b6abce:docs/glossary/conformance_vectors.json` extracted to temp files (with `MIMI_REPORTS_DIR=<tmp_reports_dir>` if CLI extract is run into a disposable temp workspace):
1. Load pinned `glossary.json` with `load_glossary_v3`, construct `GlossaryV3Matcher`, and verify all `conformance_vectors.json` applicable `substitute` and `occurrence-abstain` expectations directly against `GlossaryV3Matcher`.
2. Run a disposable in-memory / temp-workspace v3 `extract` (`MIMI_REPORTS_DIR=<tmp_reports_dir>`) -> `prepare_v3_workpack_items` -> `plan_v3_workpack_batches` across real MasterDB entries (testing both default `max_terms_per_batch=60` and a stress cap `max_terms_per_batch=15`), verifying:
   - Zero exceptions / `[[G_` errors / work-limit failures across all active MasterDB rows.
   - Exact dynamic parity with `mimi.db`'s active `entries` where `last_snapshot_id == latest_snapshot_id` and `context_json["glossary_v3_name"]["reserved_from_llm_workpack"] is True` (`1,113` on MasterDB `5cbca361` under RT-03 Rev 3, where `jp_diff_en_agree` is informational rather than review-forcing), excluded per `entry_id` before dedup while shared-key non-name rows remain packed and unlinked to reserved IDs.
   - Zero `context_gated` entries appear in `relevant_glossary` (`abstentions > 0`, zero identity hints).
   - Zero scoped `variant` entries appear in `relevant_glossary` even in `unit_name` context.
   - Zero silent term truncation across all planned batches (exact equality between each batch's `relevant_glossary` IDs and the union of its items' pre-dedup matched term IDs), and every multi-entry batch respects `<= max_terms_per_batch`.
   - Zero `voice_summary` or `glossary_v3_name` keys survive `sanitize_v3_entry_context`.
   - All 13 held downstream CLI commands still exit `4` (`GLOSSARY_PROFILE_ERROR`) under `v3-safe-external-1`.
   - Clean up all disposable temp files/dirs afterwards.
