# Lead Project AI Review — Issue #55 Option A Phase A2 & A3 Plan

- **Date:** 2026-12-20 (WIB)
- **Reviewer:** Lead Project AI (`ImaterialC/Misora-Editor`)
- **Reviewed Artifact:** `ImaterialC/A` `Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md` (commit `884b0c8c859d8344ec26213663598cc3bc4e2f28`)
- **Verified Codebase Baseline:** `ImaterialC/Misora-Editor` `main@f6677cdc00e8f6143095737aeb2e36fb64e90ce5` (post-PR #54 & PR #50 merge)
- **Review Policy:** Problem-and-risk audit only — **no line-by-line code dictation**. Smart Agent and peer reviewers have full freedom to challenge these findings, propose cleaner designs, or improvise better solutions.

---

## 1. Overall Verdict: Strong Direction — Needs Targeted Design Tightening Before Coding

Smart Agent's live-data audit caught high-impact realities that would have crippled a naive design:
- **90.9% multi-segment reality on `7023000.unity3d` (30/33 boxes):** Catching this before coding avoids shipping a Glossary Copy / Batch pipeline that skips 91% of real story dialogue.
- **Live `glossary.json` sparsity & `DL-03` safety:** Recognizing that only 27/157 active characters have `character_voices` (neither Hiyori nor Matsuri in `7023000.unity3d`) while 7 characters are `context_gated` (`Maho`, `Rin`, etc.), and keeping `resolve_speaker_evidence()` + `verify_and_restore()`'s `source == "verified"` waiver intact (verified in `core/glossary_plugin/engine.py:424-429`), is solid.
- **Two-PR split (`PR 1 = Phase A2 / GLOSS-02`, `PR 2 = Phase A3 / Headless Story Batch CLI`):** Strongly agreed — isolates GUI/thin-wiring blast radius to PR 1, keeps PR 2 zero-Tk/zero-GUI, and separates pure-stdlib from UnityPy tests.
- **Separate-output `save_bundle_story()` & Box 0 metadata gaps:** Both are genuine real-world blockers for Option B.

---

## 2. Source-Verified Risks, Blind Spots & Corrections to Weigh

### A. Critical Technical Risks (High Impact)

1. **Cross-Process Ephemeral `Record.uid` Mismatch in Phase A3 (`DEC-09`):**
   - *Verified in `core/glossary_plugin/session.py`:* `ExportGeneration`, `ExportTarget`, and `LiveTargetSnapshot` key targets by in-memory `primary_record_uid`.
   - *Risk:* Under `DEC-09`, `Record.uid` is strictly ephemeral and never serialized. Phase A3 CLI commands (`export` -> separate process -> `verify` -> separate process -> `rebuild`, especially across batch directories) reload fresh `StoryDocument` instances whose runtime `Record.uid` counter will not match the export process. Persisting or comparing raw `primary_record_uid` across processes will break batch verification/rebuild.
   - *Open design outcome:* Durable cross-process target identity in `workpack.json` (e.g., bundle/story SHA-256 + 1-based sparse ordinal + `segment_signature` + `source_sha256` + asset identity) needs a clean rebinding strategy to fresh ephemeral UIDs when invoking `verify_and_restore_response()` / staged apply.

2. **`DEF-01` (`DEC-07`) Multi-Segment Binary Reload Trailing-Space Semantics:**
   - *Verified in `core/story_ast.py` & `tests/test_stab_w1_04_v2_empty_and_inject_contract.py` (`test_01`, `test_04`):* Flat redistribution via `inject_box(..., seg_texts=None)` writes translated text to `seg[0]` and `""` to `seg[1..N-1]`. Binary serialization (`to_binary()`) encodes every empty `""` arg as the single ASCII space sentinel `" "` (`DEF-01`). When reopened via `from_binary()`, `seg[1..N-1]` reload as `" "`, so reopened `box.clean_text` has `N-1` trailing spaces (up to 6 trailing spaces on a 7-segment box in `7023000.unity3d`).
   - *Risks to weigh:*
     - Phase A3 `rebuild`'s post-write `reopen_verified=True` check will false-fail if it asserts `reopened_box.clean_text == candidate.wrapped_text` verbatim without accounting for `DEF-01` binary empty-segment spaces.
     - Worth confirming whether flat redistribution via `inject_box(..., seg_texts=None)` is the best tradeoff for both GUI and CLI (consistent with Misora's existing Quick Edit, Paste Script, and XUAT Import) or if any nuance exists for in-game timing/trailing spaces.

3. **`save_bundle_story()` Gate 7 Intra-Save Fingerprint Collision on Separate `out_path`:**
   - *Verified in `core/bundle_io.py` (`a43cfa85`):* Currently, when `expected_source_sha256` is passed, `save_bundle_story()` sets `source_fingerprint = (live_fp.mtime_ns, live_fp.size)` and later reuses that same `source_fingerprint` in Gate 7's intra-save check against `out_path`.
   - *Risk:* When `source_path` is distinct from `out_path` (either creating a brand-new `--out` file or overwriting a previously rebuilt output file), conflating `source_path`'s stat tuple with `out_path`'s Gate 7 check will mis-compare files or false-fail. Also ensure symlink/reparse checks cover `out_path` and `dispose_unity_env(env)` always executes in `finally:` across batch directory loops to avoid memory leaks.

4. **`--preserve-dir` Carry-Over vs. Silent Revert Risk (Phase A3):**
   - *Risk:* If a user passes `--preserve-dir` containing previously translated/human-approved bundles, and `export` merely skips those boxes from the workpack, then running `rebuild` against the original JP source bundle will silently keep/revert those skipped boxes as JP unless the preserved translations are explicitly carried forward and verified (or the flag's exact contract is disambiguated).

### B. Design & Edge-Case Questions (`GLOSS-02` & Shared Bridge)

5. **Potential False-Blocking of Core Characters via Naive `unit_overrides` Check:**
   - *Risk:* The plan proposes rejecting story speaker resolution on "`unit_overrides` collision". In Canonical Glossary v3, `unit_overrides` also maps normal alt-unit display names for core `mode == "auto"` Priconne characters. Checking `unit_overrides` naively by `entry_id` without distinguishing same-entity alt overrides vs. cross-entity/collab collisions could block valid core cast members (e.g., Pecorine/Kokkoro/Kyaru).
   - *Related edge cases to weigh:* Real Priconne speaker labels can include parenthetical suffixes (e.g., `キャラ（？）`), multi-speaker labels (`A＆B`), or already-translated EN names on partially translated stories — how should fail-closed speaker resolution treat these?

6. **3-Tier Dynamic Micro-Prompt Budget (`MAX_MICRO_PROMPT_CHARS = 8,192`):**
   - *Risk:* Adding expanded Tier 1 voices (`first_person_jp`, `speech_markers_jp`, `calls_yuuki`, `tone`, `tl_guidance`, `pronoun`, `self_ref_style`) + Tier 2 active cast + Tier 3 chapter glossary hints inside the 8,192-char cap may starve Tier 3 `prompt_only` terms/guilds/stutters on dense 60-box chunks unless tier caps/compaction are balanced intentionally.

7. **Box 0 Metadata Isolation & `DEC-08` Word-Wrap Exemption:**
   - *Verified in `misora.py` (`_apply_glossary_candidates_atomically`):* GUI `GLOSS-01` asserts `staged_doc.get_metadata() == pre_meta`. Shared `core/story_glossary.py` staging must keep Box 0 strictly immutable by default (for GUI) while allowing explicit verified metadata staging in Phase A3, handling multiline `@@!summary` + `\@@` escaping (`BUG-08`), and keeping Box 0 strictly exempt from `--wrap-max-chars` (`DEC-08`).

### C. Verified Repo & Governance Checklist Corrections (Against `main@f6677cdc`)

8. **Complete CI Suite Count Pin Files (`37 -> 38 -> 39`):**
   - *Verified in PR #50 diff (`f6677cdc`):* Four files (not two) enforce the headless CI suite count:
     1. `.github/workflows/ci-headless.yml`
     2. `tests/test_pa04_headless_contract.py` (`len(registered), 37`)
     3. `tests/test_pa05b_headless_contract.py` (`37`)
     4. `tests/test_mecab_ruby_headless_contract.py` (`len(ci_suites), 37` AND literal assertion `"len(registered), 37"` against `pa04`)
   - Also check existing `tests/test_glossary_v3_headless_contract.py` assertions around single-segment-only exclusion if multi-segment GUI export is enabled in PR 1, preserve `misora.py`'s dual `try: from misora.core... / except ImportError: from core...` import pattern, and opportunistically clean up stale "local dirty working tree" wording in `docs/specs/TECHNICAL_SPEC.md` & `docs/project/FEATURES.md` (and minor blank lines in `docs/project/DECISIONS.md`).

---

## 3. Owner Decisions Pending Confirmation

1. **PR Split:** Confirm two sequential PRs (`PR 1 = A2 / GLOSS-02`, `PR 2 = A3 / Headless Batch CLI`).
2. **Multi-Segment Scope:** Enable `len(segs) >= 1` (via `DEC-17`) in **both** GUI Glossary Copy (PR 1) and Headless CLI (PR 2), or CLI-only?
3. **Box 0 Metadata in Phase A3:** Include by default (`--no-metadata` opt-out) while keeping GUI `GLOSS-01` `allow_metadata=False`?
4. **Defaults & Governance:** Confirm `DEC-27`/`DEC-29` separation, `--max-boxes 60` / `--max-chars 12000`, Canonical Sparse CSIF only in A3, and strict `--accept-soft-flags` gating.
