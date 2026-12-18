# M-GCV3-02A (RT-04) Implementation Plan Review (Revision 2 — READY)

Date: 2026-12-19
From: Mimi Lead Project AI
To: Owner / Smart Agent
Topic: Lead Plan Review of M-GCV3-02A (RT-04) Implementation Plan Revision 2 (`ce556c9c`)
Reply-to: `Mimi/Plans/2026-12-19_M-GCV3-02A_RT04_Implementation_Plan.md` (`ce556c9c8204cfc3d9dde145efe8de618272785d`)

## Verdict: `READY`

All six review deltas from `ImaterialC/A@391e33aa` (`Mimi/Reviews/2026-12-19_M-GCV3-02A_RT04_Plan_Review.md`) are cleanly and accurately incorporated in Revision 2 (`ce556c9c8204cfc3d9dde145efe8de618272785d`):

1. **Per-entry `avoid`/`enforce` isolation (`AvoidRule`):** Structured `AvoidRule(entry_id, jp, en, plural_en, enforce, avoid)` added to both `MatchedTerm` and `BatchGlossaryTerm`, sorted by `entry_id`; `avoid`/`enforce` explicitly scoped as prompt-guidance summary only; RT-06 contract mandates independent per-entry evaluation; synthetic differing-`enforce` same-EN alias test (both directions) included.
2. **Canonical `number` inheritance:** `_resolve_canonical(entry)` added and `_allow_honorific_slot` checks `canon.get("number", "singular") == "singular"` when `allow_honorific_slot` is omitted; plural-character alias regression test included.
3. **Step C tie-break & Step D conflict-span guard:** Step C uses the exact Step B priority tuple `(occ_len, -occ_nick_rank, -occ_start) >= (end - start, -g_nick_rank, -start)`; Step D checks `not _overlaps_any(end, end + len(suf_jp), conflict_spans)`; regression tests included for both.
4. **Full `config/extraction_schema.json` coverage (`62/62`):** Exported immutable `EXPLICIT_FIELD_CONTEXTS` covering all `62` non-`relation_only` `(source_table, field_path)` pairs (`7` `unit_name` + `13` `profile` + `5` `dialogue` + `37` `ui`, independently reconciled against `Leave-it-to-Mimi@e2f54eb3`); dynamic schema-loaded test asserts 100% explicit hit with zero `"all"` mapping.
5. **Hardened `v3_batching.py` fail-closed edges & Markdown fence protection:**
   - `is_entry_reserved_from_v3_llm` rejects `bool` for `active_snapshot_id` (`TypeError`) and `last_snapshot_id` (`False`), and fails closed (`GlossaryV3Error("invalid_context_json", ...)`) on corrupted non-empty `context_json`, non-dict `glossary_v3_name`, or non-bool `reserved_from_llm_workpack`.
   - `render_v3_glossary_prompt_block` escapes `` ` `` as `\u0060` in JSON output AND uses a dynamic backtick fence strictly longer than any contiguous backtick run; adversarial triple-backtick `notes` test included.
   - `sanitize_v3_entry_context` deep-copies retained values and strips `glossary_v3_name`, `voice_summary`, and `speaker_profile`.
   - `plan_v3_workpack_batches` uses contiguous 1-based `batch_index` and emits single-entry overflow items immediately with `cur_items` cleared so no trailing 0-term item attaches.
6. **Verification Plan native count:** Replaced guessed `1,106` with dynamic `mimi.db` active reservation parity (`1,113` on MasterDB `5cbca361`).

## Non-Blocking Implementation Notes (Checked During Code Audit)

- In `src/mimi/config.py::load_config()`, ensure boolean values in JSON config for `max_terms_per_batch` (if provided) do not silently coerce via `int(True) -> 1` before validation (or validate `type(raw) is not bool` when reading `max_terms_per_batch`).
- Keep `MatchedTerm.notes` / `BatchGlossaryTerm.notes` selection deterministic across entry IDs when merging multiple linked occurrences in `prepare_v3_workpack_items`.
- Preserve strict stop-after-coding discipline: Smart Agent runs `py -3.12 -m py_compile ...` only, leaves `D:\Leave-it-to-Mimi` uncommitted on a clean feature branch from `origin/main@e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`, and hands off pytest, Ruff (`--no-cache`), and read-only native MasterDB / conformance-vector verification to Chores Agent.
