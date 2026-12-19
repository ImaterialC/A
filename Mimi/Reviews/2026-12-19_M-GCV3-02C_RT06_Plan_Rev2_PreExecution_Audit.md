# Pre-Execution Audit & Anti-Over-Engineering Critique — M-GCV3-02C (RT-06) Plan Rev 2

- **Date:** 2026-12-19
- **From:** Antigravity (Plan Mode)
- **To:** Owner / Mimi Lead Project AI
- **Audited Plan:** `Mimi/Plans/2026-12-19_M-GCV3-02C_RT06_Implementation_Plan.md` (Rev 2, `ImaterialC/A@9af44df`)
- **Codebase Checked:** `ImaterialC/Leave-it-to-Mimi@ad7151e6203d4c46a6d4530e444564b58e350afc` (and live read-only `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\`)
- **Upstream Contract Checked:** `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`CONTRACT.md` §5, `.github/scripts/validate_xunity.py`, `conformance_vectors.json`)

---

## Executive Verdict

The plan's **core contract alignment is strong** (per-entry `AvoidRule` isolation, exact Contract §5 `TL_NOTE_LEAK` / `XU003` regexes, zero schema bump, DB-write-free `v3 audit`, and holding the 7 corpus-bridge/export commands for RT-07).

However, auditing Rev 2 against the live codebase, the real `PriconneRe-TL` corpus, and Project Mimi's core goal (**a solo-maintainer, $0-budget, stdlib-only local CLI**) reveals:
- **3 over-engineering / ergonomics issues** that add unnecessary complexity and friction without improving safety, and
- **5 concrete technical defects / edge-case traps** that would cause false positives or crashes on real data if executed verbatim.

---

## Part 1 — Anti-Over-Engineering & Mimi-Goal Critiques

### 1. Receipt-Bound Warning Review Is Over-Engineered for a Solo Local CLI (Especially in `sync-edits`)
- **What Rev 2 adds:** A new `warning_receipts.py` module, a 9-field canonical SHA-256 receipt schema (`receipt_schema_version=1`), a 4 MiB JSON file parser, per-entry rows in SQLite's flat `meta` table (`meta['warning_review_receipt:<entry_id>']`), and three new CLI flags (`--warning-receipt ENTRY_ID=64HEX`, `--warning-receipts-file`, `--review-reason`) with duplicated two-phase preflight/rollback code across **three** paths (`approve_translations()`, `cli.py validate`, and `indexer.py sync_manual_edits()`).
- **Why it fights Project Mimi's goals:**
  1. **Severe solo-maintainer UX friction:** If a batch hits 30 legitimate `enforce="warning"` rows, the owner has to copy-paste thirty 129-character `64hex=64hex` CLI tokens (or hand-author a JSON file) to approve their own local translations.
  2. **Broken UX loop in `sync-edits`:** For `sync-edits`, the edited English text only exists in the `.txt` file on disk — the user *cannot even know* the `receipt_sha256` before running `sync-edits`! They would be forced to run `sync-edits` once to fail and print hashes, copy the hashes, and run `sync-edits` a second time just to import their own manual disk edit.
  3. **Disproportionate mechanism for the real threat:** The actual security goal is simple: *external AI responses must never auto-acknowledge `warning` hits*, and *any drift in JP/EN/glossary/context/warning-set must reopen the warning*.
- **Recommended simplifications (pick one):**
  - **Option A (Leanest — recommended for Mimi):** Keep the exact anti-forgery & drift-invalidation fingerprint (a single deterministic `warning_fingerprint` SHA-256 computed over `source_sha256`, `en_sha256`, `glossary_sha256`, `glossary_context`, `warning_digest`), keep `import` holding warnings at `DRAFT`, and acknowledge warnings cleanly via **`mimi approve --ack-warnings`** (optionally scoped by `--category` / `--entry-id <id>` / `--include-draft`) — storing acknowledgement in one place (`meta` or a single helper) without making humans paste 64-hex hashes or plumbing flags into `validate` and `sync-edits`.
  - **Option B (Keep Rev 2's locked per-entry receipts, trim the bloat):** Keep `--warning-receipt` / `--warning-receipts-file` on `approve` (and optionally `validate`), **remove receipt plumbing from `sync-edits`**, consolidate the two-phase preflight into **one** shared helper instead of 3 copies, and emit a ready-to-feed pending receipts JSON snippet (or `--write-pending-receipts <path>`) so a solo human never assembles 129-char CLI strings by hand.

### 2. Premature v3 Plumbing Inside RT-07-Held `indexer.py` (`sync_manual_edits`) Inflates Blast Radius
- Rev 2 touches **16 `src/` files + 4 test files (20 files total)** in one RT, including wiring `GlossaryV3Matcher` + two-phase receipt preflight into `sync_manual_edits()` (`src/mimi/xuat/indexer.py`), even though `sync-edits` is **HELD (`exit 4`) for RT-07**.
- Worse, `sync_manual_edits()` currently fans out one edited line to `for candidate in entry_lookup.get(ksha, ())` (`indexer.py:430`), which directly collides with RT-07's 364 shared keys and 1,111 reserved name rows — meaning RT-07 will have to rewrite `sync_manual_edits`'s v3 matching anyway.
- **Recommendation:** Keep the small, high-value **shared RHS + tag-nesting guard** (plus strict UTF-8 decoding) in `seeder.py`, `indexer.py`, and `exporter.py` (~10–15 lines each, immediately hardening `v2` too), and **defer v3 `GlossaryV3Matcher` + receipt-preflight wiring in `indexer.py` to RT-07** when `sync-edits` is actually unlocked.

### 3. `meta` KV Table Orphan Accumulation
- Storing per-entry receipts in `meta['warning_review_receipt:<entry_id>']` avoids a schema bump (`SCHEMA_VERSION = "2"`), which is good, but `meta` is a flat table currently holding ~4 config keys. When a translation is later edited/re-imported/approved without warnings, stale `warning_review_receipt:<entry_id>` rows accumulate indefinitely unless cleaned up.
- **Recommendation:** Whenever `validate` or `approve` confirms a row has **zero** warning hits (or supersedes a receipt), delete any stale `warning_review_receipt:<entry_id>` key inside the same transaction (2 lines of SQL).

---

## Part 2 — Concrete Technical Bugs & Edge-Case Traps Found in Rev 2

### Bug 1 — Real Priconne Corpus Uses Dual-Color Gradient NGUI Tags `[RRGGBB,RRGGBB]` (False Positives!)
- **Empirical finding:** Scanning `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\` shows **69 live files** use dual-color gradient NGUI tags such as `[FFBB00,CE4F00]1[-]` (e.g., `Abyss Battle/Abyss Battle.txt:48-49`, `Arena.txt:54`).
- **Impact:** Rev 2's NGUI color-open regex (`[RRGGBB]` / `[RRGGBBAA]` ↔ `[-]`) does **not** match `[RRGGBB,RRGGBB]`. On `[3C404E]...[FFBB00,CE4F00]1[-]...[-]`, the first `[-]` pops `[3C404E]` and the second `[-]` pops an empty stack — causing false-positive `TAG_NESTING_ERROR` / `UNBALANCED_TAGS` whenever `source_text is None` or whenever English reorders/simplifies tags relative to JP (e.g., `Arena.txt:54` already drops one redundant `[3B3F4D]` in EN).
- **Fix:** Match optional gradient second color in NGUI color-open tokens: `\[(?:[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?)(?:,[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?)?\]`. (Also confirmed: `[rub:...]...[/rub]` is genuinely used in PriconneRe-TL, e.g. `Chapter4UI.txt:11`, `ToBeConnectedEventStory.txt:15,112`.)

### Bug 2 — `exporter.py` `build_export_plans()` Has 3 Traps on `pattern_rule` and Large Exports
1. **`pattern_rule` covered `entry_ids` may be UNTRANSLATED or unused:** In `src/mimi/xuat/ownership.py:249-260`, `pattern_rule` `RoutedItem`s attach `entry_ids` from `pf.covered_entry_ids` (e.g., `chara_story_episode` covers 1,629 `chara_story_status` rows that intentionally have no `translations` rows — or could have an old `DRAFT` row that is NOT being exported). Checking `validation_json` on `pattern_rule.entry_ids` will falsely block curated pattern rules. **Fix:** Check `validation_json` only on `literal` and `skill_action_regex` items.
2. **Regex pattern passed as `source_text` to tag nesting:** For `pattern_rule`, `item.decoded_jp` is a regex (`^(.+)のエピソード第([0-9]+)話$`). Passing a regex as `source_text` to `validate_rich_tag_nesting` risks misparsing regex character classes (`[b]`, `[c]`, etc.) as NGUI tags. **Fix:** On `pattern_rule`, scan `scan_raw_xuat_line_rhs(rule_line)` and `scan_translation_rhs(rule.replacement)`, and run `validate_rich_tag_nesting(rule.replacement, source_text=None)`.
3. **SQLite `SQLITE_MAX_VARIABLE_NUMBER` crash on full export:** Batch-reading `validation_json` via a single `WHERE entry_id IN (?, ?, ...)` can exceed SQLite's bind-parameter limit on full MasterDB exports (up to 62,607 entries). **Fix:** Chunk `IN (...)` queries in batches of 500 (or fetch `SELECT entry_id, validation_json FROM translations WHERE status IN (...)` once and map by `entry_id`).

### Bug 3 — `v3 audit` Performance & Multi-Context Duplicate Findings on Live `PriconneRe-TL`
- **Multi-context duplicate findings:** In `Mimi/20261219_sandbox/README.md`, 282 MasterDB representatives map to multiple `GlossaryContext`s. Iterating `for ctx in contexts:` in `auditor.py` without deduplicating emitted avoid findings will report the exact same `GLOSSARY_VIOLATION` multiple times for one line. **Fix:** Deduplicate per-line v3 avoid findings by `(rule.entry_id, hit.avoid_literal)` (retaining highest severity).
- **Corpus-wide speed:** Running uncached `GlossaryV3Matcher.match_occurrence` on every line across `PriconneRe-TL/Text/` (which has many repeated keys across files) is avoidable work. **Fix:** Add a 5-line per-call `dict[tuple[str, GlossaryContext], OccurrenceMatchResult]` memo inside `audit_priconnere_tl`.

### Bug 4 — `cli.py` `validate` Branch Priority on `APPROVED` Rows + Bypassing `load_and_sync_glossary`
- **`APPROVED` preservation vs. `soft_flags`:** In `src/mimi/cli.py:582-598`, `APPROVED` rows are preserved (`new_status = "APPROVED"`, `allow_protected = True`). Rev 2 line 387 says *"preserving `APPROVED` & `STALE`..., routing unacknowledged `soft_flags` to `DRAFT`"*. Make branch order explicit so an `APPROVED` row with a newly introduced warning is counted in `soft_flagged` (returning `exit 5` to alert the owner) **without** silently demoting human `APPROVED` work to `DRAFT`.
- **Bypass `load_and_sync_glossary` under `v3`:** Current `cli.py` calls `load_and_sync_glossary()` unconditionally inside `import` (`cli.py:513`), `validate` (`cli.py:539`), and `audit` (`cli.py:699`). All newly unlocked `v3` branches must pass `preloaded_v3_snapshot` directly (matching `split` at `cli.py:472-480`) so `glossary_terms` is never mutated.
- **History reuse in `approve_translations()`:** `store.upsert_translation(..., commit=False)` (`src/mimi/db/store.py:247-265`) already records `translation_history` automatically when `status` changes — reuse it rather than duplicating raw `INSERT INTO translation_history` SQL.

### Bug 5 — Execution Hygiene & Gate A Scope Ambiguity
1. **Local Git baseline:** `d:\Leave-it-to-Mimi` is currently checked out on `feat/m-gcv3-02b-rt05-workpack-binding` (`14bff7d`) with an untracked `Leave-it-to-Mimi.zip` in the root, while `main` is at `ad7151e`. Execution must branch cleanly from `main@ad7151e` and avoid staging `Leave-it-to-Mimi.zip`.
2. **Gate A (`py_compile`) includes 4 test files:** Rev 2 Gate A (`line 423`) tells Smart Agent to stop after coding (`py_compile` only, no pytest/ruff) yet lists `tests/conftest.py`, `tests/test_rhs_scanner_and_tag_nesting.py`, `tests/test_workpack_rt06_gate5_and_receipts.py`, and `tests/test_glossary_profile_and_readonly.py`. Confirm explicitly before execution whether Smart Agent should author those test files (`[ALLOW_FULL]`/explicit test authoring) or only implement `src/` + hand off test authoring to Chores Agent.

---

## Summary of Decisions Needed Before Execution

1. **Warning Acknowledgement UX:** Simplify to `approve --ack-warnings` (Option A), or keep Rev 2's per-entry receipts while dropping `sync-edits` receipt plumbing and unifying the helper (Option B)?
2. **RT-07 Boundary in `indexer.py`:** Keep only the 10-line shared RHS/tag-nesting + strict UTF-8 guard in `indexer.py` (deferring v3 `GlossaryV3Matcher` / receipt plumbing in `sync_manual_edits` to RT-07), or implement full v3 library support in `indexer.py` now?
3. **Bug Fixes 1–4:** Adopt all 4 codebase-verified fixes (`[RRGGBB,RRGGBB]` gradient NGUI tags, `exporter.py` `pattern_rule` + chunked SQLite queries, `v3 audit` memo + dedup, `cli.py` `APPROVED` preservation + `load_and_sync_glossary` bypass)?
4. **Test Authoring Split:** Should this execution session write the 4 lean test files (still stopping at `py_compile`), or `src/` + `README.md` only?
