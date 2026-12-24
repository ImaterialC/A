# Leave-it-to-Mimi — PR 6B Architecture Plan (Script-Owned Skill Metadata Assembly `clauses_v2` & Split Fingerprint)

**Date:** 2026-12-25  
**Status:** Hardened Blueprint (Execute cleanly right after **PR 6A** merges to `main`; incorporates all P0 findings from both independent external audits: `PR6_Rev2_Algorithmic_Protocol_Audit.md` and `Qwen_text_20261225_y4hwo10tf.txt`).  
**Scope:** `src/mimi/skill/{inventory,metadata,assembly,state,compiler,workflow}.py` + `@1.k` pre-validation merge in `src/mimi/ops/protocol.py`.

---

## 1. Core Contracts (All 4 External-Audit P0 Blockers Solved Up Front)

1. **Split Identity Fingerprints (Makes 0-Retranslation Balance Patches Actually Work):**
   - Today `group_content_sha256` hashes `skill_cast_time` and `action_params`, so any balance-patch duration/cast change forces `VERIFIED -> STALE`.
   - Split state identity into:
     - `jp_text_sha256` (ordered visible JP clauses, placeholder/capture layout, control structure),
     - `facts_sha256` (cast time, per-action duration/radius/range, structured disputes),
     - `assembly_version`,
     - `assembly_mode`: `"legacy_whole"` (existing `VERIFIED` flat `en_text` — untouched passthrough, zero double-injection) vs. `"clause_v1"` (stores `clause_en` map keyed by stable `slot_index` + assembled `en_text`).
   - On `sync_skill_state()`: if `prev` is `VERIFIED`, `assembly_mode == "clause_v1"`, and `jp_text_sha256` matches while `facts_sha256` changed -> **deterministically re-assemble `en_text`, recompile, `.NET` re-verify, and keep `VERIFIED` with 0 AI tokens!**
2. **Option 1A Wire (Clause-Aligned Inside Full-Popup Context) — Defer Pure 1B:**
   - Send all ordered `VISIBLE` clauses of a skill popup together (preserving cross-clause context & antecedents) with **ZERO `cast` and ZERO `act` JSON on the wire**.
   - Translator replies using `@1.1`, `@1.2`, ... (block format from PR 6A), and Python merges `@1.k` via `assemble_popup_v2()` into slot `1` **before** `_validate_slot_map()` (whole-popup compile, `.NET` verify, and group-level `@hold 1` stay unified).
   - Pure isolated-clause deduplication (1B) is deferred until a live corpus census measures context-free clause savings safely.
3. **Fix Existing `metadata.py` Attribution, Dispute & Range Bugs Before Script Injection:**
   - Fix `slot_by_action_id.get(dep_id, dep_id)` raw `action_id` fallback -> return `None` and reject duplicate `action_id` last-wins ambiguity.
   - Route `HIDDEN_EMPTY_DESC` facts ONLY via verified unique `depend_slot` chains (with cycle guard; never positional sibling guessing; unattributable hidden facts drop with diagnostic).
   - Fix `extract_skill_group_metadata()` `common_slots` silent-loss (record missing slots as disputed) and suppress metric agreement when `action_type` disagrees across shared owners; store structured per-slot disputes.
   - Fix `target_range` filter (`tcount is None` melee reach leak -> require verified AoE semantics / sane lower bound); never render `target_area` enum as distance.
   - Format floats cleanly (`18.0 -> 18s`), fixed tag order `(duration, radius, range)`, insert before trailing period (`...damage (18s).`).
   - Replace naive `"秒" in jp` suppression with exact Japanese duration parsing + mismatch hold if JP literal seconds contradict DB duration (`12秒` vs `18`).
   - Sanitize `prior_en` (strip legacy `Cast time:` / `► ` / woven `(18s)` tags) so stale entries never re-anchor old hallucinations.
4. **Structural Conditional Ordering (`depend_action_id`):**
   - Preserve slot order `1..20`; classify headers from verified condition `action_type`s + exact structural patterns (never converting inline `場合` inside an effect sentence into a header); headers get no `► ` and no datamine tags.

---

## 2. Execution Order

Execute **PR 6A** first (immediate translator relief, zero state migration risk), then execute **PR 6B** cleanly on top of PR 6A using this blueprint.
