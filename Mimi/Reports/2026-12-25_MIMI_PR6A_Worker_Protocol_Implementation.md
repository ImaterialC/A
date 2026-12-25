# Leave-it-to-Mimi — PR 6A Implementation Report & Chores Handoff

**Date:** 2026-12-25  
**Repo / Branch:** `ImaterialC/Leave-it-to-Mimi` — `feat/worker-protocol-v3-lean-p6a` (branched from `origin/main` @ `d3a794a39eac8b9bcbab96083187353d83dd0845`)  
**Plan Reference:** [2026-12-25_MIMI_PR6A_Deep_Audit_And_Strengthened_Plan.md](https://github.com/ImaterialC/A/blob/9fe4900023ccfd0397be9c5bd48cd270b47081a9/Mimi/Plans/2026-12-25_MIMI_PR6A_Deep_Audit_And_Strengthened_Plan.md)  
**Status:** Core implementation complete; `py_compile` & read-only checks passed; ready for Chores Agent testing, hygiene, commit, and merge.

---

## 1. Summary of Implemented Changes

### Component 1: Host-Side Conflict-Free Glossary Auto-Swap & Projection
- **[NEW] `src/mimi/glossary/auto_swap.py`** (`AutoSwapIndex`, `compute_safe_swap_avoids`):
  - Computes provably safe `swap_avoids` for `enforce == "error"` AND conflict-free proper-noun `enforce == "warning"` entries (90 / 442 active entries in live `docs/glossary/`).
  - Strictly excludes `protagonist_nickname`, `kinship`, `variant`, entries with `plural_en` or plural-to-singular mismatches, short `< 4`-char avoids, `_COMMON_ENGLISH_AVOID_BLOCKLIST` (`clear`, `tear`, `canon`, `pops`, `navi`, `cal`, `uni`, `sir`, `bro`, etc.), canonical-EN collisions across active entries (`Yuuki↔Yuki`, `Naana↔Nana`, `Kokkoro/Kokoro`), and multi-target avoids (`Knight-san`, `Mr. Knight`, `Lord Knight`).
  - Preserves Glossary v4 case-only sensitivity (`case_sensitive: True` when `avoid` matches `en` case-insensitively).
- **`src/mimi/glossary/assignment.py`** (`Assignment.add`): enriches `term_rules` with `category`, `subtype`, `id`, and `matched_surfaces`.
- **`src/mimi/ops/manifest.py`** (`project_glossary`, `project_packet`, `verify_generation`): projects `swap_avoids`, `matched_surfaces`, `category`, `subtype` onto `packet["glossary"]` using `AutoSwapIndex`.
- **`src/mimi/skill/workflow.py`** (`_match_skill_glossary`): attaches `matched_surfaces` and `swap_avoids` to `skill_effects` packets.

### Component 2: Lean Worker Protocol, Block Reply Format & Safe Mechanical Normalizer
- **`src/mimi/ops/protocol.py`**:
  - **Lean rules & wire cap:** Lowered `WINDOW_MAX_WIRE_BYTES` from `12000` → `9000` (prevents Codex ~10 KB terminal truncation); trimmed `AGENT_RULES`, `SKILL_AGENT_RULES`, `BATCH_RULE`, `SKILL_BATCH_RULE` (~40–45% shorter while preserving all compaction-proof & test-checked phrases); added `"AGENTS.md"` to `_PROTECTED_JOB_FILES`.
  - **Token gender/number tags & wire pruning:** `_build_window_aliases()` appends ` ({tag})` for `M`/`F`/`PL`/`IT` directly from canonical `[[G_...]]` tokens; `_compact_glossary_tuple()` strips script-handled `swap_avoids` from the wire `avoid` list while keeping `[jp, en]` and remaining avoids visible; `_compact_ordinary_row()` drops `sib_en` values identical to section `card`.
  - **Scoped `_mechanical_normalize()`:** Threaded `source_table`, `field_path`, and `glossary`. Strictly outside protected spans (`[[...]]`, `{N}`, Unity/NGUI tags):
    - `bg_name`: `[ \t]*_[ \t]*` → `' - '` ONLY when `field_path == "bg_name"` and `"_"` in JP.
    - `self's` → `own`/`Own`: preposition-guarded (`of`/`around`/`near`/`from`/`to`/`on`/`behind` lookbehind) and case-preserving ONLY in `is_skill` or `skill_data.description`.
    - `seconds?`/`secs?` → `s`: exact numeric duration tokens ONLY in `is_skill`, plus `Cast time: Xs` missing-period normalization.
    - Safe punctuation folding in `_ASCII_MAP`: `・→·` (`\u00b7`), `＋→+`, `＆→&`, `－→-`, `０-９→0-9`, digit-preceded `％→%`.
    - Single-pass combined-alternation `_apply_glossary_auto_swap()` with entry-level JP gating, entry-level non-ambiguity guard, protected-span isolation, and post-swap invariant rollback guard (placeholders, Unity/NGUI tags, canonical/alias tokens, JP chars).
  - **Entry-level JP gating on `_check_glossary_avoid()`:** Prevents pack-wide false positives when `jp` is supplied.
  - **Non-JSON block reply front-end (`_parse_block_payload`):** Auto-detected after `utf-8-sig` decode + CRLF/CR→LF normalization when first non-empty line starts with `@`; strict whole-line `@batch <8-hex>`, `@<N>`, `@hold <N>`, `@end`; `@@` → `@` unescaping; rejects stray header/footer text, duplicate/missing markers, unescaped single-`@` body lines, multi-line `@hold`, and JSON-habit literal `\\n` in block replies; feeds the identical `_validate_slot_map()` / `payload_sha` / `pending_batch` / atomic commit / auto-unlink pipeline as JSON (with `utf-8-sig` BOM tolerance on JSON too).
  - **Exact per-slot token errors & error reporting:** Both `_expand_aliases()` and `_check_v4_tokens()` report the exact expected alias set for the failing slot; raised `_step_agent()` error cap from `5` to `15`; added `expected: {1}, ...` to `Skill placeholders mismatch`.
  - **Cumulative wire-byte advisory:** `.worker.counts.json` tracks `wire_bytes` and emits a non-blocking `wire_kb` + `advisory` in `ok` when `≥ 200_000` bytes.

### Component 3: Protected `w01/AGENTS.md` & Lean Handoff
- **`src/mimi/ops/agent_job.py`**: Added compact `agents_md()`, included `AGENTS.md` in `publish()`, added digest verification + `--reconcile-missing` missing-only recreation in `observe()` (tampered `AGENTS.md` always fails closed; legacy dispatches without `source/AGENTS.md` remain compatible), trimmed `prompt()` (~55% shorter) for `_out.txt` + native file edit/write tools, and added `codex --cd "<job_dir>"` to `format_handoff()`.
- **`src/mimi/ops/manifest.py`**: Frozen `out/<worker>/AGENTS.md` + `agents_md_sha256` in `freeze()` and verified in `frozen_worker()`.
- **`src/mimi/ops/collector.py`**: Threaded `reconcile_missing` through `collect()` → `observe()` → `agent_job.observe()`.

### Component 4: Bounded Per-Type Agent Jobs
- **`src/mimi/ops/auto_flow.py`**: Default Agent job budgets (`AGENT_JOB_SOFT_ORDINARY_ENTRIES = 1000`, `AGENT_JOB_HARD_ORDINARY_ENTRIES = 1200`, `AGENT_JOB_MAX_SKILL_GROUPS = 180` / `200` skill-only, `AGENT_JOB_MAX_JP_CHARS = 120_000`, `AGENT_JOB_MAX_PACKET_BYTES = 2_500_000`, always admitting ≥1 pack) via `_trim_packs_to_budget()` and `_select_bounded_skill_state()`, plus `unlimited: bool = False` opt-in (mutually exclusive with `max_packs`) and `reconcile_missing` pass-through in `auto_collect_apply()`.
- **`src/mimi/cli.py`**: Added `--unlimited` to `mimi auto-start`.

### Component 5: Skill Corruption Read-Only Audit & Safe `--reset-bad`
- **`src/mimi/skill/state.py`**: Added read-only `audit_skill_state()` (`CONFIRMED_BAD`, `SUSPECTED`, `UNVERIFIABLE`, `CLEAN`) and idempotent `reset_bad_skill_groups()` (timestamped backup + flips only `CONFIRMED_BAD` to `STALE`, preserving `prior_en`).
- **`src/mimi/skill/cli.py`**: Registered `mimi skill audit [--reset-bad] [--state-path <Path>]`, refusing `--reset-bad` if an active dispatch is open.

---

## 2. Read-Only Verification Results

- **`py -3.12 -m py_compile`** (all 11 touched/created modules): **PASS** (`PY_COMPILE_OK`).
- **Read-only live Glossary v4 + Normalizer + Block Parser sanity checks**: **PASS** (`SANITY_CHECKS_OK`, 90 / 442 active glossary entries qualify for safe `swap_avoids`).
- **Read-only skill corruption audit on local `D:\Leave-it-to-Mimi\data\skill_effects\state.json`** (`state.json` SHA-256 verified unchanged):
  - `verified_scanned`: **1,306**
  - `CONFIRMED_BAD`: **140** (`confirmed_bad_div10`: **54**, `confirmed_bad_enum_leak`: **86**)
  - `SUSPECTED`: **14** (reported only; never auto-reset)
  - `UNVERIFIABLE`: **96**
  - `CLEAN`: **1,056**
- **Untouched invariants verified via `git status -sb`:** `docs/glossary/`, `SCHEMA_VERSION = "2"`, `boss_desc.py`, `deterministic_rules.py`, and pre-existing dirty `config/default_config.json` untouched; live `data/mimi.db`, `data/skill_effects/state.json`, `out/xuat/`, `reports/`, and `C:\[Gacha]\PriconneRe-TL` untouched.
- **Unverified (deferred to Chores Agent):** Unit test suite authoring (`tests/test_pr6a_worker_protocol.py`), scoped `ruff`, full `pytest --ignore=tests/archive`, disposable live-worker smoke test, commit, merge, and push.

---

## 3. Detailed Test Plan & Chores / Hygiene Plan (For Chores Agent)

### A. Unit & Integration Test Plan (`tests/test_pr6a_worker_protocol.py`)
1. **Glossary Auto-Swap Classifier (`auto_swap.py`) & Single-Pass Post-Swap (`protocol.py`):**
   - Safe `enforce="error"` and proper-noun `enforce="warning"` (`Gio Gehenna`, `Six Calamities`, `Alces Atelier`) auto-swap cleanly outside protected spans (`[[1]]`, `{1}`, `<color=#fff>`).
   - Blocks `protagonist_nickname`, `kinship`, `variant`, `plural_en`, `< 4`-char avoids, `_COMMON_ENGLISH_AVOID_BLOCKLIST` (`Clear`, `Tear`, `Canon`), bidirectional canonical-EN collisions (`Yuuki↔Yuki`, `Naana↔Nana`), and multi-target avoids (`Knight-san`).
   - Entry-level JP gating: avoid term present in pack entry #1 does NOT rewrite entry #2 when entry #2's JP lacks that surface.
   - Single-pass non-cascading guarantee + case-only `case_sensitive=True` rule + post-swap regression rollback guard.
   - Wire tuple pruning in `_compact_glossary_tuple()`: strips `swap_avoids` from wire `avoid` list while keeping `[jp, en]` and remaining non-swapped avoids visible.
2. **Scoped Mechanical Normalization (`_mechanical_normalize`):**
   - `bg_name`: `_` → `' - '` ONLY when `field_path == "bg_name"` and `"_"` in JP; untouched otherwise.
   - `self's` → `own`/`Own`: rewrites `"Boosts self's P.ATK"` and `"Self's DEF"` in skill fields only, while preserving phrasal clitic `"within 180 range of self's P.ATK"` and leaving non-skill dialogue untouched.
   - `seconds?`/`secs?` → `s` and `Cast time: 1.2s\n\n►` → `Cast time: 1.2s.\n►` in `is_skill=True` only (never touching `"second enemy"`).
   - Punctuation folding: `[[3]]・∞・Glitter＋２５％` → `[[3]]·∞·Glitter+25%` without touching protected spans or masking real kana/kanji.
   - `sib_en` card dedup in `_compact_ordinary_row()`.
3. **Block Reply Format (`_out.txt`) & JSON Parity (`_step_agent`):**
   - Happy path: UTF-8 BOM (`\ufeff`), CRLF, multiline body with internal `\n\n`, `@@` → `@` unescape, `@hold N`, `@end`, auto-unlink of `_out.txt` on success, preserved on exit 5.
   - Fail-closed rejections: missing/duplicate `@batch` or `@end`, stray lines before `@batch` or after `@end`, duplicate `@N` or `@hold N`, non-canonical `@01`/`@0`, unescaped single-`@` body line, multi-line `@hold`, JSON-habit literal `\\n` in block mode.
   - Idempotent replay & conflict check parity between `_out.txt` and `_out.json` (`payload_sha` invariance), plus UTF-8 BOM tolerance on `_out.json`.
4. **Per-Slot Token Errors, Gender Tags & Wire Advisory:**
   - `["tok", ...]` legend appends `(M)` / `(F)` / `(PL)` / `(IT)` (omits `U`, no double-tagging).
   - `_expand_aliases()` and `_check_v4_tokens()` report exact expected aliases for the failing slot (or `source has NO tokens; remove it`) without leaking `[[G_...]]`.
   - `errors[:15]` cap + `expected: {1}, ...` in skill placeholder mismatch.
   - `.worker.counts.json` cumulative `wire_bytes` advisory triggers at `≥ 200_000` bytes and stays absent on small batches.
5. **Protected `w01/AGENTS.md` & Bounded Agent Jobs:**
   - `AGENTS.md` frozen in `out/w01/AGENTS.md` (`agents_md_sha256` in `manifest.json`), copied to `w01/AGENTS.md`, protected in `_PROTECTED_JOB_FILES` (`worker.py step AGENTS.md` fails closed & never unlinks).
   - `agent_job.observe()` detects tampered `AGENTS.md` (even with `reconcile_missing=True`), fails on missing `AGENTS.md` when `reconcile_missing=False`, and recreates missing `AGENTS.md` when `reconcile_missing=True`.
   - `_trim_packs_to_budget()` & `_select_bounded_skill_state()` enforce JP-char, packet-byte, and skill-group caps (always admitting ≥1 pack when `always_admit_one=True`); `--unlimited` conflicts with `--max-packs`.
6. **Skill Corruption Audit & `--reset-bad` (`skill/state.py`, `skill/cli.py`):**
   - Classifies `CONFIRMED_BAD` (`enum_leak` including `(AoE 1)`/`(AoE 2)`, `div10_duration` including `< 10s`, stripping `Cast time:`), `SUSPECTED`, `UNVERIFIABLE`, and `CLEAN` (specifically verifying clean `18s`+`180s` skills are NOT falsely flagged!).
   - `reset_bad_skill_groups()` creates a timestamped backup, flips ONLY `CONFIRMED_BAD` to `STALE` preserving `prior_en`, and is 100% idempotent on second run (`reset_count == 0`, no second backup).

### B. Hygiene, Smoke & Merge Checklist
1. **Clean Overlay for Dirty Local `config/default_config.json`:** Do NOT revert or commit the user's pre-existing local `config/default_config.json` diff. Run `pytest` and disposable smoke inside a clean temp copy (or pass `--config` pointing to `git show origin/main:config/default_config.json`) so local dirty config never pollutes test runs or commits.
2. **Scoped Lint:** `ruff check` on all 11 touched/created `src/mimi/` files + `tests/test_pr6a_worker_protocol.py`.
3. **Full Test Suite:** `py -3.12 -m pytest --ignore=tests/archive` (must be 100% green).
4. **Disposable Live-Worker Smoke (`tempfile.TemporaryDirectory()`):** Publish a miniature mixed ordinary+skill Agent job, verify `w01/AGENTS.md` exists and is digest-verified, run `worker.py batch`, submit via `_out.txt` block format (`step _out.txt`), verify auto-unlink + checkpoint commit + `observe()`, test missing `AGENTS.md` recreation with `reconcile_missing=True`, and test `mimi skill audit --reset-bad` on a disposable copy of `state.json`.
5. **Repo Hygiene Check before Commit:**
   - Verify `git status` stages ONLY PR 6A files (`src/mimi/...` and `tests/test_pr6a_worker_protocol.py`) — NEVER stage `config/default_config.json`, `data/`, `out/`, `reports/`, or stray `__pycache__`/temp files.
   - Verify no `rm -rf` or `mktemp` used; verify `data/mimi.db` and `data/skill_effects/state.json` untouched.
6. **Commit, Merge & Publish:** On 100% green gates, commit on `feat/worker-protocol-v3-lean-p6a`, merge cleanly to `main` (without touching `config/default_config.json`), push `origin/main`, and publish `Mimi/Reports/2026-12-25_MIMI_PR6A_Worker_Protocol_Verification.md` to `ImaterialC/A`.

---

## 4. Repair Addendum (2026-12-25 — `auto_swap.py` `re.IGNORECASE` Bitmask Fix)

- **Root cause:** `compute_safe_swap_avoids()` in `src/mimi/glossary/auto_swap.py` checked `pat.flags == 0`, which evaluated to `False` because Python `re.compile()` retains `re.UNICODE` (`32`) on `str` patterns.
- **Fix:** Updated `src/mimi/glossary/auto_swap.py` to import `re` and test `case_sensitive = not bool(pat.flags & re.IGNORECASE)`.
- **Verified:** `py -3.12 -m py_compile src/mimi/glossary/auto_swap.py` + direct check confirming `YUUKI`/`Yuuki` -> `case_sensitive=True` and `Lima-lima`/`Lima-Lima` -> `case_sensitive=True`, `Rimarima` -> `case_sensitive=False`.

---

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes:
  - src/mimi/glossary/auto_swap.py (AutoSwapIndex, compute_safe_swap_avoids)
  - src/mimi/glossary/assignment.py (Assignment.add term_rules enrichment)
  - src/mimi/ops/protocol.py (_parse_block_payload, _apply_glossary_auto_swap, _mechanical_normalize, _check_glossary_avoid, _check_v4_tokens, _expand_aliases, _build_window_aliases, _compact_glossary_tuple, _compact_ordinary_row, _step_agent, WINDOW_MAX_WIRE_BYTES=9000, lean rules, AGENTS.md protection, wire_bytes advisory)
  - src/mimi/ops/agent_job.py (agents_md, publish, observe + reconcile_missing, lean prompt, format_handoff codex --cd)
  - src/mimi/ops/manifest.py (project_glossary, project_packet swap_avoids, freeze/frozen_worker AGENTS.md digest)
  - src/mimi/ops/collector.py (reconcile_missing threading)
  - src/mimi/ops/auto_flow.py (_trim_packs_to_budget, _select_bounded_skill_state, bounded Agent defaults, unlimited opt-in, reconcile_missing)
  - src/mimi/cli.py (auto-start --unlimited)
  - src/mimi/skill/workflow.py (_match_skill_glossary swap_avoids + matched_surfaces)
  - src/mimi/skill/state.py (audit_skill_state, reset_bad_skill_groups)
  - src/mimi/skill/cli.py (mimi skill audit [--reset-bad] [--state-path])
- Test Focus:
  - Conflict-free glossary auto-swap (single-pass, entry-level JP gating, collision/common-word/protagonist blocks, rollback guard, wire avoid pruning)
  - Scoped normalizer (bg_name, preposition-guarded self's->own, skill seconds->s, punctuation folding, protected spans)
  - Block format _out.txt (BOM, CRLF, multiline, @@ unescape, @hold, fail-closed marker/literal-\n errors, JSON/block payload_sha parity, auto-unlink)
  - Per-slot token errors, tok gender tags, errors[:15], wire_bytes advisory
  - Protected w01/AGENTS.md digest + reconcile_missing + bounded Agent job budgets + --unlimited
  - Skill corruption audit (92/86 enum leaks, 54 div10, 0 false positives on 18s+180s) & idempotent --reset-bad with backup
- Remaining Chores:
  - Author tests/test_pr6a_worker_protocol.py
  - Run scoped ruff check + full pytest --ignore=tests/archive (with clean config overlay leaving dirty config/default_config.json untouched)
  - Run disposable live-worker smoke test in tempfile.TemporaryDirectory()
  - Verify repo hygiene (stage only PR 6A files), commit, merge to main, push origin/main
  - Publish Mimi/Reports/2026-12-25_MIMI_PR6A_Worker_Protocol_Verification.md to ImaterialC/A
```
