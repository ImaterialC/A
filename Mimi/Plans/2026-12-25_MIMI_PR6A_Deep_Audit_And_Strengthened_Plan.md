# Leave-it-to-Mimi — PR 6A Deep Audit & Strengthened Implementation Plan (Rev 2)

**Date:** 2026-12-25  
**Base Plan Audited:** [2026-12-25_MIMI_PR6A_Worker_Protocol_And_Glossary_Offload_Plan.md](https://github.com/ImaterialC/A/blob/8c3538a9ed811096473cc883102cdcfbe09990d4/Mimi/Plans/2026-12-25_MIMI_PR6A_Worker_Protocol_And_Glossary_Offload_Plan.md)  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `origin/main` @ `d3a794a39eac8b9bcbab96083187353d83dd0845`  
**Target Branch:** `feat/worker-protocol-v3-lean-p6a`  
**Status:** Plan Mode (Rev 2 — incorporates real Codex worker telemetry from `Mimi/AgentLogFull.txt`)

---

## 1. Executive Audit: 9 Algorithmic Gaps & Traps Found Empirically

Direct inspection of `src/mimi/`, `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (442 active entries), `D:\Leave-it-to-Mimi\data\mimi.db`, `D:\Leave-it-to-Mimi\data\skill_effects\state.json` (1,306 `VERIFIED` groups), and `tests/test_worker_protocol_v2.py` surfaced 9 high-impact gaps:

1. **Glossary Post-Swap Collisions, Pack-Wide Leakage & Existing Test Breakage**
   - `packet["glossary"]` is pack-wide, not entry-scoped; without entry-level JP gating, entry #1's `クリア` (`Quria`, avoid `Clear`) can corrupt entry #2's `"Clear the stage!"`.
   - `docs/glossary/` contains bidirectional canonical-EN collisions (`Yuuki↔Yuki`, `Naana↔Nana`, `Kokkoro` vs `Kokoro`), multi-target avoids (`Knight-san`, `Mr. Knight`), common English words (`Clear`, `Tear`, `Canon`, `Cal`, `Uni`, `Pops`, `Navi`, `Ray`, `Sir`, `Brother`, `Bro`, `Mister`), and plural-to-singular mismatches (`youma people → Monstress`, `Walking tornadoes → Living Storm`).
   - `Assignment.add()` omits `category`, `subtype`, and `aliases_jp`/`matched_surfaces` from `term_rules`.
   - `test_worker_step_rejects_error_glossary_avoid` expects exit 5 on raw `{"jp":"騎士くん","en":"Kishi-kun","avoid":["Knight-kun"],"enforce":"error"}` packets. Driving auto-swap strictly from host-computed `swap_avoids` keeps raw packets fail-closed while offloading both `enforce == "error"` and 15+ conflict-free proper-noun `enforce == "warning"` guilds/locations/lore terms (`Alces Atelier`, `Gio Gehenna`, `Tower of Sol`, `Mount Kazan`, `Kaleid Phoenix`, etc.) that otherwise stall as `DRAFT` soft-flags in `importer.py`.
2. **Wire Pruning Trap for `["glossary", ...]`**
   - Keep `[jp, en]` on the wire for unmasked lore terms so the LLM never invents unlisted translations (`"Six Disasters"` instead of `"Six Calamities"`); strip **only** script-handled `swap_avoids` from the wire tuple.
3. **Phrasal Clitic Bug in Naive `\bself's\b → own`**
   - Real `state.json` entries (`sk_0df005cfe521`, `sk_613bb00f6fe2`) contain `"within 180 range of self's P.ATK"`. Guard with preposition negative lookbehind (`of`, `around`, `near`, `from`, `to`, `on`, `behind`) + case preservation (`Own`/`own`) + scope strictly to `is_skill or (source_table == "skill_data" and field_path == "description")`.
4. **`["tok", ...]` Gender Tags Already Exist in Canonical Tokens**
   - Format `f"{label} ({tag})"` for `tag in {"M", "F", "PL", "IT"}` directly inside `_build_window_aliases()` with zero `Assignment`/packet schema changes.
5. **Per-Slot Token Errors Fire in TWO Places**
   - Upgrade BOTH `_expand_aliases()` and `_check_v4_tokens()` to report exact expected aliases for the failing slot (keeping `"Unknown token alias '[[2]]'"` prefix).
6. **Block Format (`_out.txt`) Parser Fail-Closed Edge Cases**
   - Verified 0 active JP/EN rows in `mimi.db` start with `@`. Reject stray header/footer text, missing/duplicate `@batch`/`@end`, duplicate `@N`/`@hold N`, non-canonical `@01`/`@0`, unescaped single-`@` body lines, and multi-line `@hold N`.
7. **`w01/AGENTS.md` Tamper Chain & `--reconcile-missing` Semantics**
   - Freeze `out/<worker>/AGENTS.md` + `agents_md_sha256` in `manifest.freeze()`, verify in `frozen_worker()` and `agent_job.observe()` (gracefully skipping pre-PR6A dispatches), and recreate missing-only `AGENTS.md` when `reconcile_missing=True` (tampered files always fail closed).
8. **Skill Corruption Audit: 30 Missed Leaks + 20 False Positives Fixed**
   - On local `data/skill_effects/state.json` (1,306 `VERIFIED`): expanded `(AoE [123])` enum regex catches all **92** true leaks (draft caught 62; 0 FP); cross-action exact-duration guard eliminates **20 false resets** on clean `18s`+`180s` skills while catching all **54** true `÷10` bugs (including 10 `< 10s` bugs like `6→0.6s`, `8→0.8s`). Exact totals: **146 `CONFIRMED_BAD`**, **42 `SUSPECTED`**, **96 `UNVERIFIABLE`**, **1,022 `CLEAN`**.
9. **Bounded Agent Jobs & Test Invariants**
   - Default budgets: `soft=1000`/`hard=1200` ordinary (unit-aligned), `180` unified / `200` skill-only skills, `120,000` JP chars / `2.5 MB` packet bytes (≥1 pack floor) + `--unlimited` + `.worker.counts.json` wire-byte advisory at `≥ 200 KB`.

---

## 2. Rev 2 Additions: 8 Empirical Worker-Efficiency Optimizations (`Mimi/AgentLogFull.txt`)

Direct analysis of real Codex runs (`Mimi/AgentLogFull.txt`: 167 `step` calls, 30 compactions) and wire profiling uncovered 8 additional zero-risk optimizations included in PR 6A:

| # | Observed Failure / Waste | PR 6A Fix | Impact |
|---|---|---|---|
| **E1** | `step` stdout truncated mid-batch (L19, L53, L273, L493), causing wasted recovery turns | Lower `WINDOW_MAX_WIRE_BYTES` from `12000` → **`9000`** (under Codex ~10 KB output cap; passes all tests including 8 KB guidance) | Zero truncated `step` outputs |
| **E2** | Single `・` (`\u30fb`) caused `JP_CHAR` exit-5 retry (L26: `[[3]]・∞・Glitter`) | Extend `_ASCII_MAP` (outside protected spans): `・→·` (`\u00b7`), `＋→+`, `＆→&`, `－→-`, `０-９→0-9`, digit-preceded `％→%` | Eliminates punctuation-only exit-5 retries; never masks kana/kanji leaks |
| **E3** | Windows PowerShell 5.1 UTF-8 BOM broke `worker.py step _out.json` (L597) | Strip BOM (`utf-8-sig`) in `_step_agent()` for **both** `_out.txt` and `_out.json` | Eliminates Windows PowerShell BOM failures |
| **E4** | Risk of JSON-habit literal `\n` (`\\n`) inside new `_out.txt` replies | Fail-closed check rejecting literal `\\n` in block mode when `\\n` is absent from source JP | Prevents silent `\n` corruption in popups/dialogue |
| **E5** | Multi-error batches truncated at `errors[:5]` & missing expected placeholders (L35, L46, L145, L389) | Raise cap to **`errors[:15]`** and include `expected: {1}, {2}, ...` in `Skill placeholders mismatch` | 1-edit batch repair without scrolling back |
| **E6** | `sib_en: {"unit_name": "Eriko"}` duplicated section `card: "Eriko"` (L214) | Omit `sib_en` keys whose value equals `defaults.get("card")` in `_compact_ordinary_row()` | Cleaner wire rows |
| **E7** | Missing trailing period on `Cast time: 1.2s\n►` | Auto-normalize `^(Cast time:[ \t]*[0-9.]+s)\.?[ \t]*\n+` → `\1.\n` when `is_skill=True` | Zero style drift on cast times |
| **E8** | ~530 B `BATCH_RULE` repeated every turn (~88 KB / 167 turns) + 42-line `PROMPT.txt` | Trim `BATCH_RULE` (~45% shorter), `SKILL_BATCH_RULE` (~40% shorter), `PROMPT.txt` (~55% shorter) | Cuts ~40–50% per-turn instruction bloat |

### Deferred Future-PR Recommendations (Out of PR 6A Scope)
- **PR 6B (`clauses_v2`):** Wire profiling of 200 skill groups showed `desc` (`skill_desc_jp`) = **38.8%** and `act` = **15.5%** of skill wire bytes. Script-owned `clauses_v2` in PR 6B will cut skill wire size >55% and structurally eliminate duration/placeholder retries.
- **Future Deterministic Materializer Slice:** Local `mimi.db` contains **19 active pending rows with zero Japanese characters** (`1st Round Clear！`, `CONQUEST！`, `Anemos ＆ Qualia`, `case01：a first date`) eligible for zero-token materialization in a future `deterministic_rules.py` PR.
- **Keep Full Active Speaker Profiles Per Turn:** Average ~250–300 B/speaker; keeping full profiles per turn is cheap insurance against voice drift after compaction.
- **No `worker.py patch` Subcommand:** Human-readable `@batch`/`@1`/`@end` blocks in `_out.txt` already enable 1-call native file edits without extra CLI/prompt surface.

---

## 3. Component Summary & Verification

- **Files to add/modify in PR 6A:** `src/mimi/glossary/auto_swap.py` (NEW), `src/mimi/glossary/assignment.py`, `src/mimi/ops/{protocol,agent_job,manifest,collector,auto_flow}.py`, `src/mimi/skill/{workflow,state,cli}.py`, `src/mimi/cli.py`.
- **Untouched invariants:** `docs/glossary/` (Glossary v4), `SCHEMA_VERSION = "2"`, `boss_desc.py`, `deterministic_rules.py`, `config/default_config.json`, live `data/mimi.db`, live `data/skill_effects/state.json`.
- **Execution Gate:** Awaiting owner confirmation on Rev 2 (including E1–E8) before branching `feat/worker-protocol-v3-lean-p6a` and implementing.
