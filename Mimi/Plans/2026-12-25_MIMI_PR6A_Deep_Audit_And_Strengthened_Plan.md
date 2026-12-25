# Leave-it-to-Mimi — PR 6A Deep Audit & Strengthened Implementation Plan

**Date:** 2026-12-25  
**Base Plan Audited:** [2026-12-25_MIMI_PR6A_Worker_Protocol_And_Glossary_Offload_Plan.md](https://github.com/ImaterialC/A/blob/8c3538a9ed811096473cc883102cdcfbe09990d4/Mimi/Plans/2026-12-25_MIMI_PR6A_Worker_Protocol_And_Glossary_Offload_Plan.md)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `d3a794a39eac8b9bcbab96083187353d83dd0845`  
**Target Branch:** `feat/worker-protocol-v3-lean-p6a`  
**Status:** Plan Mode — Awaiting Owner Approval before source edits

---

## 1. Executive Audit: 9 Concrete Gaps & Traps Found Empirically

Direct inspection of `src/mimi/`, `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (442 active entries), `D:\Leave-it-to-Mimi\data\mimi.db`, `D:\Leave-it-to-Mimi\data\skill_effects\state.json` (1,306 `VERIFIED` groups), and `tests/test_worker_protocol_v2.py` surfaced 9 high-impact gaps in the draft plan:

1. **Glossary Post-Swap Collisions, Pack-Wide Leakage & Existing Test Breakage**
   - `packet["glossary"]` is **pack-wide**, not entry-scoped. Without entry-level JP surface gating, an entry mentioning `クリア` (`Quria`, avoid `Clear`) can corrupt a sibling entry's `"Clear the stage!"`.
   - `docs/glossary/` contains exact collisions even inside `enforce == "error"`:
     - **Bidirectional canonical-EN collisions:** `Yuuki` (`avoid: ['Yuki']`) ↔ `Yuki` (`avoid: ['Yuuki']`), `Naana` (`avoid: ['Nana']`) ↔ `Nana` (`avoid: ['Naana']`), `Kokkoro` (`avoid: ['Kokoro']`) vs `Kokoro`. Sequential `re.sub()` loops risk ping-pong corruption.
     - **Multi-target shared avoids:** `Knight-san` → `Kishi-san` / `Naito-san`; `Mr. Knight` → `Kishi-san` / `Kishi-shi`.
     - **Common English words in `avoid`:** `Clear`, `Tear`, `Canon`, `Cal`, `Uni`, `Pops`, `Navi`, `Ray`, `Sir`, `Brother`, `Bro`, `Mister`.
     - **Plural-to-singular mismatch:** `youma people` → `Monstress` (`plural_en: Monstresses`), `Walking tornadoes` → `Living Storm`.
   - `Assignment.add()` (`src/mimi/glossary/assignment.py`) currently emits only `("avoid", "enforce", "plural_en")` into `term_rules` — missing `category`, `subtype`, and `aliases_jp`/`matched_surfaces`.
   - **Existing test incompatibility:** `tests/test_worker_protocol_v2.py::test_worker_step_rejects_error_glossary_avoid` passes a raw `{"jp": "騎士くん", "en": "Kishi-kun", "avoid": ["Knight-kun"], "enforce": "error"}` packet (with `ctx=""`) and asserts exit code `5`. Blindly auto-swapping all `enforce == "error"` entries breaks this test.
   - **Missed offload value on `enforce == "warning"` proper nouns:** Only 12 unmasked entries in `docs/glossary/` have `enforce == "error"`, while **15+ unambiguous proper-noun guilds, locations, and lore terms** (`Alces Atelier`, `Bandy Sisters`, `Gio Teogonia`, `Gio Gehenna`, `Gio Nivlhel`, `Kaleid Phoenix`, `HaniHani-chan`, `Purgatory Phoenix`, `Royal Equipment`, `Three Demon Princesses`, `Nine-headed Dragon Deity`, `Devil's Steps`, `Mount Kazan`, `Reverse Tower`, `Guild Management Association`, `Original Transmutation`, `Tower of Sol`) have `enforce == "warning"` and currently cause `soft_flag` `DRAFT` stalls in `importer.py`.

2. **Wire Pruning Trap for `["glossary", ...]`**
   - Pruning `[jp, en]` of unmasked lore terms from `["glossary", ...]` is unsafe: if `六凶 -> Six Calamities` is omitted, the translator may output `"Six Disasters"` (not in `avoid`, unfixable by post-swap).
   - **Safe offload:** Keep `[jp, en]` on the wire for unmasked lore terms, and **prune ONLY script-handled `swap_avoids` from the wire tuple** (retaining `swap_avoids` on disk in `packet["glossary"]` for `_mechanical_normalize()`).

3. **Grammar Corruption in Naive `\bself's\b -> own`**
   - Local `data/skill_effects/state.json` contains real phrasal clitic possessives (`sk_0df005cfe521`, `sk_613bb00f6fe2`): `"Increases allies within 180 range of self's P.ATK by {2} for 18 seconds."`
   - Blind `\bself's\b -> own` produces `"within 180 range of own P.ATK"` (broken grammar) and lowercases sentence-initial `"Self's"`.
   - **Fix:** Preposition negative lookbehind (`of`, `around`, `near`, `from`, `to`, `on`, `behind`) + case-preserving `Own`/`own` + strict scoping to `is_skill or (source_table == "skill_data" and field_path == "description")`.

4. **`["tok", ...]` Gender Tags Need Zero Schema Changes**
   - Canonical tokens (`[[G_F_1001:chan]]`, `[[G_M_1026]]`, `[[G_PL_...]]`, `[[G_IT_...]]`) already carry the gender/number tag; `_build_window_aliases()` currently drops it. Appending ` ({tag})` for `tag in {"M", "F", "PL", "IT"}` directly inside `_build_window_aliases()` costs ~0 tokens and requires zero `Assignment`/packet schema changes.

5. **Per-Slot Token Errors Fire in TWO Places**
   - `_expand_aliases()` runs *before* `_check_v4_tokens()` and currently gives generic errors when an alias doesn't belong to a slot. Both `_expand_aliases()` and `_check_v4_tokens()` must emit the exact expected alias set for the failing slot (or `source has NO tokens; remove it`), while keeping the `"Unknown token alias '[[2]]'"` prefix tested in `test_worker_protocol_v2.py`.

6. **Block Reply Format (`_out.txt`) Fail-Closed Edge Cases**
   - Verified in local `mimi.db`: **0 active JP/EN rows** start a line with `@`.
   - Parser must explicitly reject: non-empty lines before `@batch` or after `@end`; missing/duplicate `@batch` or `@end`; duplicate `@N` or `@hold N`; non-canonical keys (`@01`, `@0`); unescaped single-`@` body lines (must escape as `@@`); multi-line `@hold` bodies.
   - Feeds identical `{"batch": ..., "t": ..., "hold": ...}` dict into `_validate_slot_map()`, `payload_sha`, `pending_batch` crash recovery, idempotent replay, and auto-unlink.

7. **`w01/AGENTS.md` Tamper Chain & `--reconcile-missing` Semantics**
   - `--reconcile-missing` currently exists only in `exporter.py`, not `agent_job.py`, and `observe()` has no frozen source for `AGENTS.md`.
   - **Fix:** Freeze `out/<worker>/AGENTS.md` + `agents_md_sha256` in `manifest.freeze()` (verified in `frozen_worker()`), copy/verify in `agent_job.publish()` and `agent_job.observe()` (gracefully skipping legacy dispatches without `source/AGENTS.md`), and thread `reconcile_missing` through `auto_collect_apply` → `collector.collect` → `agent_job.observe` so missing `AGENTS.md` is recreated atomically while tampered `AGENTS.md` always fails closed.

8. **Skill Corruption Audit: 30 Missed Leaks + 20 False Positives Fixed**
   - Local `data/skill_effects/state.json` (1,306 `VERIFIED` groups) empirical findings:
     - Draft enum regex `(radius of|AoE range:|area) [12]` caught 62 groups, missing **30 real `(AoE 1)` / `(AoE 2)` leaks** (plus DB `action.area` includes `3`). Expanded regex catches all **92** true positives with 0 false positives.
     - Naive `duration / 10` check would **falsely reset 20 CLEAN groups** that have both an `18s` visible buff and a `180s` mark/seal action (type 35). Guarding that `d / 10` is NOT itself another action's true duration eliminates all 20 false positives while still catching all **54** true `÷10` bugs (including 10 `< 10s` bugs like `6→0.6s`, `8→0.8s`).
   - Exact breakdown on local `state.json`: **146 `CONFIRMED_BAD`** (54 `div10` + 92 `enum_leak`), **42 `SUSPECTED`**, **96 `UNVERIFIABLE`**, **1,022 `CLEAN`**.

9. **Bounded Agent Jobs & Backward-Compatible Test Invariants**
   - Replace silent unlimited Agent dispatch with default budgets (`soft=1000` / `hard=1200` ordinary entries at unit boundaries, `180` unified / `200` skill-only skill groups, `120,000` JP chars / `2.5 MB` packet bytes ceiling, always admitting ≥1 pack) + `--unlimited` opt-in + cumulative `wire_bytes` advisory in `.worker.counts.json` at `≥ 200 KB`.
   - Preserve all existing assertions in `tests/test_worker_protocol_v2.py` and keep `config/default_config.json` untouched.

---

## 2. Strengthened Component Design

### 2.1 Host-Side Glossary Auto-Swap Classifier (`src/mimi/glossary/auto_swap.py`, `assignment.py`, `manifest.py`, `skill/workflow.py`)
- New pure helper `compute_safe_swap_avoids(entry, all_active_entries, *, include_warning_proper_nouns=True)` builds conflict-free `swap_avoids` per glossary entry:
  - Rejects `subtype in {"protagonist_nickname", "kinship"}` and `category == "variant"`.
  - Rejects `len(bad) < 4`, common-English blocklist words, any `bad` matching another active entry's `en`/`plural_en`, any `bad` mapping to ≥2 distinct `en` values, and plural-to-singular mismatches.
  - Preserves case-only rules (`case_sensitive=True` when `bad` matches `en` case-insensitively).
- `Assignment.add()` attaches `category`, `subtype`, and `matched_surfaces` to `term_rules`.
- `manifest.project_packet()` and `skill/workflow._match_skill_glossary()` attach `swap_avoids` and `matched_surfaces` to `packet["glossary"]`.

### 2.2 Single-Pass Deterministic Swap & Lean Protocol (`src/mimi/ops/protocol.py`)
- `_mechanical_normalize(jp, answer, *, context="", source_table="", field_path="", is_skill=False, expected_aliases=None, glossary=None)`:
  1. Alias bracket spacing fix (`[[ 1 ]]` → `[[1]]`).
  2. Non-protected segment normalization: ellipses, ASCII map, `ルピ`-gated `rupees→rupies`, `bg_name` `_→' - '` (only when `field_path == "bg_name"` and `"_"` in JP), preposition-guarded case-preserving `self's→own` (only in `is_skill` or `skill_data.description`), exact numeric `seconds?/secs?→s` (only in `is_skill`), flair spacing, multi-space collapse.
  3. **Single-pass combined-alternation `swap_avoids` replacement** gated on entry-level JP match + entry-level non-ambiguity + protected-span isolation + post-swap invariant rollback check (placeholders, Unity/NGUI tags, canonical/alias tokens, JP chars).
  4. Existing skill `$N→{N}`, `► ` bullet spacing, `Cast time:` blank-line collapse, and dialogue trailing flair restoration.
- `_check_glossary_avoid(answer, glossary_terms, *, jp=None)` adds entry-level JP gating when `jp` is passed.
- `_parse_block_payload(raw)` implements strict fail-closed `@batch` / `@N` / `@hold N` / `@end` parsing with `utf-8-sig`, CRLF/CR→LF, `@@` unescaping, and unified downstream commit pipeline.
- `_expand_aliases()` and `_check_v4_tokens()` report exact expected aliases for the failing slot.
- `_build_window_aliases()` appends ` ({tag})` for `M`/`F`/`PL`/`IT`.
- `_compact_glossary_tuple()` omits script-handled `swap_avoids` from the wire tuple while keeping `[jp, en]` and any non-swapped avoids visible.
- `_PROTECTED_JOB_FILES` adds `"AGENTS.md"`.
- `.worker.counts.json` tracks cumulative `wire_bytes` and emits a non-blocking advisory at `≥ 200_000` bytes.

### 2.3 Protected `w01/AGENTS.md` & Handoff (`src/mimi/ops/agent_job.py`, `manifest.py`, `collector.py`)
- Compact ~12–15 line `AGENTS.md` frozen in `out/<worker>/AGENTS.md` with `agents_md_sha256` in `manifest.json`, published to `w01/AGENTS.md`, verified in `observe()`, and recreated when missing under `--reconcile-missing` (never bypassing tamper checks).
- `PROMPT.txt` and `format_handoff()` trimmed to minimal rules, using `_out.txt` block format, native file edit/write tools (avoiding PowerShell here-strings), and `codex --cd "<job_dir>"`.

### 2.4 Bounded Agent Jobs (`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`)
- Default Agent job budgets: ordinary `soft=1000` / `hard=1200` (unit-aligned), skill `180` unified / `200` skill-only, combined `120,000` JP chars / `2,500,000` packet bytes (always ≥1 pack).
- Explicit `--unlimited` flag on `mimi auto-start` (mutually exclusive with `--max-packs`).

### 2.5 Skill Corruption Audit & Safe `--reset-bad` (`src/mimi/skill/state.py`, `src/mimi/skill/cli.py`)
- `audit_skill_state(state)` classifies `VERIFIED` groups into `CONFIRMED_BAD` (`enum_leak` + guarded `div10_duration`), `SUSPECTED`, `UNVERIFIABLE`, `CLEAN`.
- `reset_bad_skill_groups(state_path, state)` backs up `state.json` and idempotently flips only `CONFIRMED_BAD` to `STALE` (preserving `prior_en`), refusing if an active dispatch is open.
- Exposed as `mimi skill audit [--reset-bad] [--state-path <Path>]`.

---

## 3. Open Decisions for Owner Approval

1. **Glossary Auto-Swap Scope:** Approve **(Recommended)** `enforce == "error"` + conflict-free proper-noun `enforce == "warning"` (guilds/locations/lore), or restrict strictly to `enforce == "error"` only?
2. **Default Agent Job Budgets:** Approve **(Recommended)** `1000/1200` ordinary entries, `180/200` skill groups, `120,000` JP chars / `2.5 MB` packet bytes + `--unlimited`?
3. **Skill Corruption Audit:** Approve **(Recommended)** expanded `(AoE [123])` enum detection (92 leaks) + cross-action exact-duration guard (prevents 20 false resets on clean `18s`+`180s` skills)?
