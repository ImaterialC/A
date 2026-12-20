# Lead Plan Review — M-SKILL-01 Slice 1B

- **Date:** 2026-12-21
- **Reviewer:** Mimi Lead Project AI
- **Reviewed Plan:** `ImaterialC/A@0f7e356a26872464ca9352d478e3cdb88cf174c9` (`Mimi/Plans/2026-12-21_M-SKILL-01_Slice1B_Implementation_Plan.md`)
- **Supporting Evidence Reviewed:** `ImaterialC/A@e7fc7d4cb9c76e50490ca2be8f8eb885c3f3b1e5` (`Mimi/Reports/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md`), `ImaterialC/Leave-it-to-Mimi@fd42204a1cd050272c248fc359a1a9f073b50d4f`
- **Verdict:** **REVISE (4 Concrete Technical/Contract Clarifications Before Coding)**

---

## 1. What Looks Strong (Agreed)

- **Binary IL Verification (`e7fc7d4c`):** High-signal upgrade over the prior static audit—clarifying how `SkillPopupPatch.Postfix` can combine two consecutive detail labels, identifying the nonblank incoming-text re-entry guard in `SkillTranslationPatch.Prefix` (making `initial`/`retry` unordered candidate forms), confirming `XUAT 5.6.1.0` matches `r:` regexes against `TemplatedOriginal_Text` (and lacks `IgnoreWhitespaceInNGUI`), and selecting unit `102101` / skill `1021002` as a concrete two-visible-action live-trace case.
- **Pilot Sequencing & Isolation:** Folding offline `.NET` proof (Master Plan 1C) into the isolated Slice 1B pilot before the PC-client live trace—while keeping `data/mimi.db`, `PriconneRe-TL`, `master_cdb_derived.db`, worker dispatch, and deployment untouched—matches the owner handover (`accb2368`).
- **Core Compiler & Verification Design:** Extending Slice 1A's `content_sha256` with mapping revision and group membership for staleness invalidation, Base64-over-UTF-8 JSON I/O for the `.NET` `Regex.Match`/`Match.Result` harness with finite `MatchTimeout`, and semantic DB-ground-truth evaluation across all 12 references + Akari `113701` are well-aligned.

---

## 2. Concrete Risks & Gaps to Address Before Coding

1. **Python 3.12 `re` vs. `.NET` `\z` Anchor Compatibility:**
   - The plan proposes `.NET` `\A...\z` anchors to reject a stray trailing LF. While `\z` is strict end-of-string in `.NET`, Python 3.12's `re` module does **not** support lowercase `\z` (it raises `re.error: bad escape \z`; Python 3.12 only has `\Z`, whereas `.NET`'s `\Z` still allows a trailing `\n`).
   - Existing Mimi code—including `src/mimi/xuat/codec.py::verify_dotnet_regex()` (and later Slice 3's `src/mimi/xuat/simulator.py` / `validator.py`)—compiles patterns with Python `re.compile()`.
   - **Ask:** Weigh this trade-off explicitly: either keep `\A...\z` strictly `.NET`-verified (documenting the decoupling from `codec.py::verify_dotnet_regex` and the downstream `simulator.py` impact) or use `^...$` (matching all 12 confirmed `PriconneRe-TL` rules) with explicit full-consumption / trailing-LF checks.

2. **Concrete CLI, Module & Non-JP Fixture Boundary:**
   - The plan is currently conceptual and omits the exact Slice 1B CLI command surface (e.g., subcommand(s) under `mimi skill`), module layout under `src/mimi/skill/`, and output artifact filenames under `data/skill_effects/`.
   - It also needs a clear boundary for where the **reviewed English clauses and expected outputs** for the 12 references + Akari live: repo-tracked fixtures MUST contain **zero copyrighted JP text** (only IDs, occurrence bindings, and English/metadata expectations, reading JP strictly from the local read-only DB at runtime), whereas generated JP/debug outputs stay gitignored under `data/skill_effects/`. Clarifying this makes clean-checkout reproduction and Chores Agent verification unambiguous.

3. **Global 22-Owner Group Semantics (`Akari 1137001` / `1137003`) — Avoid Review Deadlock:**
   - The plan states both *"Review all 22 owners"* and *"Missing evidence for an owner's meaning ... holds the affected group."*
   - Across 22 units sharing the exact same JP lookup string, requiring 22 separate human English reviews would deadlock unit-scoped previews and pilot proofs. Clarify how co-owners in a shared lookup group are checked for equivalence (e.g., verifying identical JP clauses + compatible action types/parameters/bindings from the DB, omitting conflicting cast times/annotations, and holding only on genuine semantic/binding divergence or unproven action-type semantics).

4. **Keep Cross-Pattern Overlap Detection Bounded & Fast:**
   - Catching cross-hash pattern subsumption (e.g., fixed `24` vs. `{0}`) is valuable, especially given XUAT's reverse-registration regex scan.
   - However, avoid turning this into an unbounded regex-intersection engine or O(N²) `.NET` subprocess calls. Define a lean structural screen in Python (exploiting Mimi's restricted literal + number-capture grammar) plus a single batched `.NET` cross-match check for shortlisted candidates, with clear hold criteria.

---

## 3. Execution Hygiene Reminder

- Before coding starts, sync local `D:\Leave-it-to-Mimi` back to `main@fd42204a` and branch `feat/m-skill-01-slice1b` (preserving the 4 untracked local files; never use `rm -rf` or `mktemp`).
- Keep Slice 1B coding lean (parametrized high-signal offline tests only; stop after coding + `py_compile` so Chores Agent executes full `ruff`, `pytest`, and real MasterDB + `.NET` PowerShell verification).
