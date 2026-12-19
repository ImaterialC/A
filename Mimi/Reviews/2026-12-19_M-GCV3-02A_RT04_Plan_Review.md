# M-GCV3-02A (RT-04) Implementation Plan Review (Rev 1)

Date: 2026-12-19
From: Mimi Lead Project AI
To: Owner / Smart Agent (Plan Mode)
Topic: Lead Plan Review of M-GCV3-02A (RT-04) Implementation Plan (`91055e5f`)
Reply-to: `Mimi/Plans/2026-12-19_M-GCV3-02A_RT04_Implementation_Plan.md` (`91055e5fc5a7632b52277880848a42dcc831c081`)

## Verdict: `REVISE`

The proposed architecture and isolation boundaries are strong and aligned with the approved M-GCV3-02 roadmap:
- Clean isolated-slice boundary (`glossary_v3_matcher.py`, `v3_batching.py`, additive `SplitConfig.max_terms_per_batch`) keeping all 13 downstream commands fail-closed until RT-05 and leaving `glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_candidates.py`, `glossary_sync.py`, `schema.sql`, `store.py`, `splitter.py`, `env_builder.py`, `importer.py`, `validator.py`, `cli.py`, and `pipeline.py` untouched.
- All 8 fixed Contract Revision 1 predicate regexes (`PURE_KATAKANA_RE`, `KATAKANA_CHAR_RE`, `TRAILING_ELONGATION_RE`, `ELONGATED_HONORIFIC_RE`, `PROTECTED_SPAN_RE`, `REGEX_LINE_EXTRA_PROTECTED_RE`, `KATAKANA_STUTTER_RE`, `KISHI_STUTTER_RE`) verified character-for-character against pinned `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`tools/glossary/glossary_placeholder.py`, `docs/glossary/CONTRACT.md`).
- RT-03 per-`entry_id` reservation contract and bounded re-batching (eliminating silent 60-term truncation) are well-structured.

Six targeted defects/tightenings are required before approving `READY`:

## Required Revision Deltas (Rev 1 -> Rev 2)

1. **Prevent cross-entry `avoid`/`enforce` severity escalation (RT-06 handoff safety):**
   - Currently `MatchedTerm` / `BatchGlossaryTerm` flatten `avoid` into a single union tuple across `audit_entry_ids` and set `enforce` to the strictest level (`max`). If a same-EN alias and its canonical entry have differing `enforce` levels (e.g., canonical `error` + alias `advisory` avoid, or vice versa), flattening pairs the lower-severity entry's avoid literals with the higher `enforce` severity and discards per-entry `en`/`plural_en` context needed for case-sensitivity (`CONTRACT.md` §5).
   - **Fix:** Preserve exact per-entry avoid semantics (either carry structured per-entry `AvoidRule(entry_id, enforce, avoid, en, plural_en)` / `avoid_rules` or keep `MatchedTerm.avoid`/`enforce` explicitly documented as prompt-guidance summary only while mandating in the RT-04 -> RT-06 contract that Gate 5 MUST evaluate each `eid in audit_entry_ids` independently via `snapshot.entries_by_id[eid]`), and add a synthetic test where a same-EN alias and canonical entry carry distinct `enforce` tiers verifying zero cross-escalation.

2. **Inherit canonical `number` in `_allow_honorific_slot` (Contract §2 + §3.7):**
   - Alias entries (`entity_id` present) are forbidden from declaring `number` directly (`glossary_v3.py::_IDENTITY_FIELDS`) and inherit identity attributes from their canonical entry. Checking `entry.get("number", "singular")` on the alias dict alone would misclassify an alias of a `number="plural"` character as singular.
   - **Fix:** Resolve `canon = self._resolve_canonical(entry)` and evaluate `entry["category"] == "character" and canon.get("number", "singular") == "singular"` when `allow_honorific_slot` is absent; add a synthetic plural-character alias test.

3. **Step C tie-break exactness & Step D conflict-span overlap guard:**
   - **Step C (`context_gated` abstention filter):** Use full Step B priority key `(occ_len, -occ_nick_rank, -occ_start) >= (end - start, -g_nick_rank, -start)` so an equal-length, equal-rank earlier-starting unauthorized `context_gated` candidate is not falsely suppressed by a later-starting overlapping `auto` winner.
   - **Step D (honorific slot consumption):** Also verify `[end, end + len(suf_jp))` does not overlap any withheld `ConflictRecord` span (in addition to `next_start` and `protected`), and add a regression test for both.

4. **Reconcile `extraction_schema.json` field count (`62` vs `59`) and eliminate silent fallback:**
   - The context table sums `7 (unit_name) + 13 (profile) + 5 (dialogue) + 37 (ui) = 62` specs while prose states `59` (likely 3 schema tables/fields absent or empty in live `master_cdb_derived.db`).
   - **Fix:** Explicitly enumerate every `(source_table, field_path)` present in `config/extraction_schema.json` inside `resolve_v3_entry_context`'s explicit map (reconciling the exact schema count vs live MasterDB non-empty count), and assert in `test_glossary_v3_matcher.py` that 100% of specs loaded dynamically from `config/extraction_schema.json` hit the explicit table map without relying on category fallback.

5. **Harden `v3_batching.py` fail-closed guards & Markdown fence breakout protection:**
   - **`is_entry_reserved_from_v3_llm`:** Require `type(active_snapshot_id) is int` and `type(entry.get("last_snapshot_id")) is int` (rejecting `bool`), and fail closed (`ValueError` / `GlossaryV3Error`) on malformed non-empty `context_json` (non-JSON string or non-object JSON) instead of silently returning `False` for a corrupted reserved row.
   - **`render_v3_glossary_prompt_block`:** `json.dumps(..., ensure_ascii=False)` alone does NOT stop literal triple backticks (```` ``` ````) inside untrusted `notes` from breaking out of a ```` ```json ```` Markdown fence. Explicitly escape `` ` `` (e.g., `\u0060`) in the rendered JSON block and/or use a dynamic fence strictly longer than any backtick run in the serialized payload, and test a hostile `notes` payload containing ```` ``` ```` + prompt injection text.
   - **`sanitize_v3_entry_context`:** Deep-copy retained values (no shared mutable nested containers) and also strip `"speaker_profile"` if present.
   - **`plan_v3_workpack_batches`:** Specify `batch_index` explicitly as 1-based (matching `splitter.py`), and confirm that in Case B sub-splitting any single item with `len(item.term_ids) > max_terms_per_batch` flushes `cur_items` and emits immediately as an isolated 1-entry batch with `cur_items` cleared so a subsequent 0-term item can never attach to it.

6. **Correct unverified native reserved count in Verification Plan:**
   - Replace the guessed `1,106` figure (`1,113 - 7`) with exact verification against `mimi.db`'s active `glossary_v3_name.reserved_from_llm_workpack == True` count (`1,113` on MasterDB `5cbca361`, since RT-03 Rev 3 classifies `jp_diff_en_agree` as informational rather than review-forcing).
