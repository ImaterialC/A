# M-GCV3-02B (RT-05) Implementation Plan Rev 2 — Technical Critique & Review

Date: 2026-12-19
From: Antigravity (Plan Mode)
To: Owner / Mimi Lead Project AI
Topic: Codebase-Verified Critique of M-GCV3-02B (RT-05) Implementation Plan (Revision 2)
Reply-to: `ImaterialC/A@873ee25` (`Mimi/Plans/2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md`)
Source Inspected: `ImaterialC/Leave-it-to-Mimi` (`feat/m-gcv3-02-pre-safety-hardening@719ddf2`), `ImaterialC/PriconneRe-TL@03b6abce` (`docs/glossary/CONTRACT.md` §4–§7, `conformance_vectors.json`, `.agent/rules/*`)

---

## Overall Verdict: `REVISE` (Strong Foundation, 6 Concrete Defects / Gaps to Close in Rev 3)

Revision 2 cleanly resolved all seven Rev 1 review deltas (`8d6dc210`): pre-`WorkspaceStore` read-only snapshot inspection, zero-schema-bump immutable binding records, raw-DB `context_sha256` parity, safe `APPROVED`/`STALE` handling in `validate`, wrap-normalized `TL_NOTE_LEAK` + exact `XU003` floor, and `parse_errors` mirroring.

However, cross-checking Rev 2 line-by-line against `src/mimi/` and `PriconneRe-TL/.agent/rules/` surfaces **4 concrete functional/security bugs** and **2 implementation/contract gaps** that will either break promised tests, leave fail-open bypasses, or produce contradictory runtime/agent workflows unless resolved before coding.

---

## 1. Functional & Security Defects (Must Fix Before Coding)

### Defect 1 — `--max-entries 0` and `--max-terms 0` Do NOT Fail Closed on `v2`
- **Plan Reference:** Component 6 (L548–L556) & Component 7 (L612: *"--max-terms 0 and --max-entries 0 reach fail-closed validation rather than silently defaulting"*).
- **Codebase Reality:**
  - `v3_batching.py:534–542` (`plan_v3_workpack_batches`) calls `_validate_positive_int()` on `max_entries_per_batch`, `max_jp_chars_per_batch`, and `max_terms_per_batch`.
  - The **`v2` path in `src/mimi/workpack/splitter.py:346–362` performs ZERO validation on `split_config`**:
    - Under `v2`, `--max-entries 0` silently succeeds (emitting 1 sibling bundle per workpack because `if cur_chunk and ...` is false on the first bundle).
    - Under `v2`, `--max-terms 0` is completely ignored and silently succeeds.
  - Additionally, `splitter.py:302` (`remaining = int(limit) if limit and limit > 0 else None`) silently treats `--limit 0` or negative `--limit` as unlimited (`None`).
- **Suggested Fix:**
  - Validate `split_config.max_entries_per_batch`, `max_jp_chars_per_batch`, and `max_terms_per_batch` as exact `int >= 1` (rejecting `bool` / `<= 0`) unconditionally at the top of `split_workpacks()` for **both** `v2` and `v3`.
  - Explicitly decide and document `--limit <= 0` behavior (recommended: fail closed with `ValueError` when `limit is not None and (type(limit) is not int or limit < 1)`).

### Defect 2 — Fail-Open `MANIFEST.json` Bypass in `run_finish_pipeline` (`"(when present)"`)
- **Plan Reference:** Component 6 (L541–L542): *"Cross-check `manifest["generation_id"]` (when present) against `load_latest_generation_meta(store.conn)` so stale/mismatched `MANIFEST.json` files fail closed before import."*
- **Shortcoming:**
  1. Checking `generation_id` only *"when present"* lets a stale pre-RT-05 `MANIFEST.json` (or a manifest with `"generation_id"` deleted) silently bypass generation verification even when `mimi.db` already recorded `meta['workpack_latest_generation']`.
  2. Checking `generation_id` without also checking `expected_packs == set(latest_gen["workpack_ids"])` still allows a tampered/truncated `MANIFEST.json` with a matching `generation_id` to omit packs from `expected_packs`.
  3. Interaction with `mimi finish --category X` is unspecified: if `MANIFEST.json` contains multiple categories and the user passes `--category Items` (non-`--apply` staging), the plan currently requires all categories in `MANIFEST.json`.
- **Suggested Fix:**
  - When `latest_gen := load_latest_generation_meta(store.conn)` is **not `None`**: **require** `manifest.get("generation_id") == latest_gen["generation_id"]` AND `expected_packs == set(latest_gen["workpack_ids"])` (and fail closed if `expected_packs` is empty).
  - Permit missing `generation_id` **only** when `latest_gen is None` (a true pre-RT-05 legacy workspace that has never run an RT-05 `split`).
  - Explicitly document that `run_finish_pipeline` intentionally requires the complete latest-generation manifest before export (even when `--category` narrows staged output).

### Defect 3 — `responses/` Workflow Contradiction Breaks Manual Repair & Multi-Generation `mimi import`
- **Plan Reference:** Component 5 (L496, L510), Component 4 (L443), and existing `src/mimi/workpack/env_builder.py:83`.
- **Shortcoming:**
  1. **Broken in-place repair guidance:** Under RT-05's strict `prior_en_sha256` / `prior_status` / `prior_origin` preflight, once a pack is partially imported or has a `FLAGGED` entry (`workpacks.status = 'IMPORTED'`), editing `responses/<wp_id>.json` in place and re-running `mimi import` **always fails** with prior-translation drift on already-imported entries. Yet `env_builder.py:83` still instructs agents: *"If any entries are `FLAGGED`, inspect their Gate 5 / validation errors, fix the responses, and re-run `py -3.12 -m mimi import --promote-clean` until 0 errors remain."*
  2. **Old files in `responses/` poison future manual `mimi import` runs:** `import_responses()` scans `responses_dir.rglob("*")` with `expected_packs=None` in manual `mimi import`. After `wp1` becomes `VALIDATED` (or `IMPORTED` and repaired via `wp2`), leaving `responses/wp1.json` in `responses/` causes every subsequent `mimi import` to reject `wp1.json` (`status == 'VALIDATED'` or `prior_status` drift), mirror it into `parse_errors`, and exit `5` — even when `wp2.json` succeeded cleanly.
- **Suggested Fix:**
  - Update `env_builder.py` (both `v2` and `v3` guides/prompts) so agents are explicitly instructed **never** to edit and re-import an already-imported response file; repairs MUST run `mimi split --status FLAGGED` to mint a fresh generation pack (`g0002`), and completed responses should be moved/archived out of `responses/`.
  - Add an optional `--latest-generation` (or `--workpack <id>`) flag to `mimi import` that populates `expected_packs` from `load_latest_generation_meta(store.conn)` (or explicit IDs), so manual multi-batch workflows can cleanly ignore historical response files while unscoped `mimi import` remains strictly fail-closed on stale/replayed packs.

### Defect 4 — `v3` `env-init` Copies Contradictory Legacy Rules (`02`/`03`) & Omits RT-05 Hold Guidance in `v3` Prompts
- **Plan Reference:** Component 4 (L434–L439) & Locked Decision 1 (L46).
- **Codebase Reality:**
  - Filtering only `"voice" in rule_file.name.lower()` drops `04-character-voices.md`, **but copies `02-desync-context-protocol.md` and `03-fan-tl-style-and-honorifics.md` verbatim** into `workspace/rules/`:
    - `PriconneRe-TL/.agent/rules/02-desync-context-protocol.md:17` explicitly instructs: *"Apply the matching profile from `character_voices` in `docs/glossary/glossary.json`."*
    - `PriconneRe-TL/.agent/rules/03-fan-tl-style-and-honorifics.md:6–20` repeatedly directs the translator to *"Check `docs/glossary/glossary.json`"*.
  - Furthermore, Plan L435–L438 does not specify what post-translation commands `_v3_agents_md_content()`, `_v3_parallel_web_ai_guide()`, and `_v3_autonomous_agent_prompt()` should show. Because `v3` CLI `import`, `validate`, `export`, `effective-map`, `run`, and `finish` remain **held (`exit 4`)** in RT-05, reusing any of the v2 workflow command steps in v3 docs would tell users/agents to run failing commands.
- **Suggested Fix:**
  - In `v3` `env-init`, copy **only** `01-xunity-syntax.md` (pure XUnity syntax, zero v2-glossary/voice references), prune any stale `02-*`, `03-*`, or `*voice*.md` legacy rules from `workspace/rules/`, and emit a clean, self-contained `rules/02-v3-safe-external-guidelines.md` (honorifics, neutral scope, no placeholder tokens, embedded `relevant_glossary` as untrusted reference data only).
  - Explicitly state in `_v3_agents_md_content()`, `_v3_parallel_web_ai_guide()`, and `_v3_autonomous_agent_prompt()` that external translators stop after writing `responses/<workpack_id>.json` (with `"workpack_id"` and `"binding_sha256"`) and that `v3` CLI `import`/`export`/`finish` remain held until RT-06/RT-07.

---

## 2. Implementation & Contract Gaps (Ambiguities That Risk Drift or Unhandled Crashes)

### Gap 5 — Frozen RT-04 `LinkedOccurrence` Lacks DB Baseline Fields + Undefined `prior_en_sha256` Empty-Slot Encoding
- **Plan Reference:** Component 3 (L397–L408), Component 5 (L510).
- **Codebase Reality:**
  - `src/mimi/workpack/v3_batching.py:57–64` is frozen in RT-05, and `LinkedOccurrence` carries only `(entry_id, source_sha256, glossary_context, source_table, field_path, match_result)` — **not** `context_json`, `prior_en`, `tl_status`, `prior_origin`, or `last_snapshot_id`.
  - The plan also never defines whether an untranslated slot (`prior_en is None` or `""`) hashes `prior_en_sha256` as `""` or `sha256_text("")` (`e3b0c442...`).
- **Suggested Fix:**
  - Explicitly specify in Component 3 that `splitter.py` builds `raw_row_by_entry_id = {str(r["entry_id"]): r for r in eligible_rows}` before calling `prepare_v3_workpack_items()` and resolves every `occ.entry_id` through that map to populate `LinkedTargetBinding` / `linked_entries_json`.
  - Define one canonical helper in `binding.py` — e.g., `compute_prior_en_sha256(en_text: str | None) -> str` returning `""` when `not en_text` else `sha256_text(en_text)` (or always `sha256_text(en_text or "")`) — shared by both `splitter.py` and `importer.py`.

### Gap 6 — Unspecified `policy_config_sha256`, Missing Binding Checks, Regex `$` Newline Smuggling, `--origin human` Spoofing, and Uncaught Phase 2 Exceptions
1. **`policy_config_sha256` is undefined and unchecked:** Mentioned in `WorkpackBindingRecord` (L20, L358, L413), but its exact input fields are never defined and `importer.py` never checks it. **Fix:** Define `compute_policy_config_sha256(split_config, *, include_skill_action_regex, pattern_rules_sha256)` explicitly in `binding.py` and document it as split-time provenance bound into `binding_sha256`.
2. **Three `WorkpackBindingRecord` fields omitted in `importer.py` Phase 2 (L497–L500):** Add explicit checks for:
   - `binding.binding_schema_version == BINDING_SCHEMA_VERSION`
   - `binding.matcher_version == (MATCHER_VERSION_V3 if is_v3 else MATCHER_VERSION_V2)`
   - `binding.linked_entry_count == total_linked_entries_across_workpack_items`
3. **`_SHA256_HEX_RE.match()` accepts trailing `\n` (L116, L164):** In Python `re`, `r"^[0-9a-f]{64}$"` matches `"0" * 64 + "\n"`. **Fix:** Use `re.compile(r"[0-9a-f]{64}")` with `.fullmatch()` (or `\A[0-9a-f]{64}\Z`) everywhere (`glossary_sync.py`, `binding.py`, `importer.py`).
4. **`mimi import --origin human` spoofing (`cli.py:164`):** Although Phase 2 preflight blocks overwriting existing protected rows regardless of `origin`, passing `--origin human` on an `UNTRANSLATED` entry stamps AI output as `origin="human"`, falsely granting it permanent human-protection status. **Fix:** Reject `origin` when empty or `origin.strip().lower() == "human"` in `import_responses()` (`ValueError`); human edits enter exclusively via `sync-edits`.
5. **Unhandled exceptions during `importer.py` Phase 2 preflight:** `load_workpack_binding()` raises `ValueError` on corrupted binding JSON (L367), and `is_entry_reserved_from_v3_llm()` raises `GlossaryV3Error("invalid_context_json", ...)` on malformed `entries.context_json` (`v3_batching.py:318–356`). If uncaught inside the per-pack loop, either will abort the whole call with an unhandled exception instead of cleanly rejecting the pack into `parse_errors`/`drift_rejections` (`rejected_packs += 1`, CLI exit `5`). **Fix:** Catch `(ValueError, GlossaryV3Error)` per candidate pack in Phase 2, record into `parse_errors` (and `drift_rejections` for `GlossaryV3Error`), increment `rejected_packs`, and perform zero writes for that pack (or whole batch under `require_complete_packs=True`).

---

## 3. Operational, Atomicity & Polish Suggestions (Recommended for Rev 3)

1. **`splitter.py` DB-commit-before-disk-write ordering & `clean_stale` timing:**
   - Currently `splitter.py:329–336` unlinks `VALIDATED` files **before** starting the split, and lines `455–460` write `.workpack.json`/`.prompt.md` **inside** the DB transaction loop. If a later batch raises (e.g., `GlossaryV3Error("limit", ...)`), SQLite rolls back while orphan files remain on disk and `clean_stale` already deleted previous packs.
   - **Suggestion:** Render all `(json_path, json_text, prompt_path, prompt_text)` in memory first (required for `prompt_sha256` anyway), commit the SQLite transaction, then write pack files + `generations/MANIFEST_{generation_id}.json`, atomically replace `MANIFEST.json` via temp-file + `os.replace`, and execute `clean_stale` pruning last.
2. **`format_workpack_id` truncation preserves `_{uid}`:**
   - Truncating `base_prefix[:64]` (L363) when `base_prefix = f"{cat.lower()}_{safe_label}_{uid}"` can slice off the trailing `_{uid}` for long unit variant names.
   - **Suggestion:** Truncate `safe_label` first so `cat.lower()` and `_{uid}` are always preserved intact before `_p{batch:02d}_{generation_id}_{binding_sha256[:12]}`.
3. **`v3` `last_snapshot_id` validation ordering in `splitter.py`:**
   - Explicitly specify that `type(row["last_snapshot_id"]) is int and row["last_snapshot_id"] == snap_info.snapshot_id` runs on **all** queried active rows **before** `prepare_v3_workpack_items()` (and before `is_entry_reserved_from_v3_llm()`), so a tampered `last_snapshot_id` on a reserved name row can never silently make `is_entry_reserved_from_v3_llm()` return `False`.
4. **Fail-fast inside `run_full_pipeline` repair loop:**
   - Check `if imp_res.parse_errors or imp_res.partial_packs: raise RuntimeError(...)` immediately after each repair round's `import_responses()` call (L538), rather than relying on post-loop checks when `max_repair_rounds > 1`.
5. **`inspect_workspace_snapshot_readonly` hardening (L196–L240):**
   - Document explicitly that an uncheckpointed `-wal` without `-shm` fails closed with `GlossaryProfileError` under `mode=ro` (never silently falling back to stale main-DB bytes).
   - Parse `provenance_json` in `_parse_snapshot_row` with duplicate-key rejection (`_unique_object`) for consistency with `binding.py`/`importer.py`, and use `snap["snapshot_id"]` safely (or normalize via `dict(snap)`).
6. **Explicit runtime type guards for `glossary`:**
   - Branch strictly on `isinstance(glossary, GlossarySnapshot)` vs `isinstance(glossary, GlossaryBundle)` — raising `TypeError` otherwise — in `split_workpacks()`, `build_translation_environment()`, `validate_translation()`, and `import_responses()`.
7. **Baseline hygiene note:**
   - Local `D:\Leave-it-to-Mimi` currently has an untracked `Leave-it-to-Mimi.zip` in the working tree; keep it excluded when branching/committing after approval.

---

## Recommended Next Step

Approve incorporating **Defects 1–4** and **Gaps 5–6** (plus optional Polish items 1–6) into **Revision 3** of `Mimi/Plans/2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md`, then proceed to implementation once Rev 3 is approved.
