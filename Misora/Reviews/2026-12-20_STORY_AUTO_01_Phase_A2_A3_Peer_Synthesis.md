# Consolidated Peer Design Review Synthesis — Issue #55 (Option A Phase A2 & A3)

- **Date:** 2026-12-20 (WIB)
- **Synthesized By:** Lead Project AI (`ImaterialC/Misora-Editor`)
- **Reviewed Plan:** `ImaterialC/A` `Misora/Plans/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Implementation_Plan.md` (`884b0c8c`)
- **Inputs Synthesized:**
  - Lead Project AI Review: `ImaterialC/A` `Misora/Reviews/2026-12-20_STORY_AUTO_01_Phase_A2_A3_Plan_Lead_Review.md` (`6e0e000c`)
  - Independent Peer Review A (`Misora_Issue55_Independent_Design_Review.md`)
  - Independent Peer Review B (`Qwen_text_20261220_23z00mab1.txt`)
- **Verified Live Baseline:** `ImaterialC/Misora-Editor` `main@f6677cdc00e8f6143095737aeb2e36fb64e90ce5`
- **Collaboration Principle:** Problems, tradeoffs, and invariants only — Smart Agent retains full engineering freedom to challenge any point, improvise cleaner architectures, and choose implementation mechanics.

---

## 1. Consensus Direction (Lead + Both Independent Peers)

1. **Two Sequential PRs:** Unanimous GO (`PR 1 = Phase A2 / GLOSS-02 + shared zero-Tk bridge`, `PR 2 = Phase A3 / Headless Story Batch CLI`, zero GUI files touched in PR 2).
2. **Multi-Segment Scope (`len(segs) >= 1`):** Unanimous GO for parity across both GUI Glossary Copy and CLI via the shared bridge (`DEC-17`), **subject to honest framing** — flat-first redistribution is a presentation/pacing tradeoff, not lossless per-segment timing preservation.
3. **Box 0 Metadata in Phase A3:** Unanimous GO for default-ON (`--no-metadata` opt-out) in Phase A3 workpacks via a separate typed metadata path, leaving GUI `GLOSS-01` `allow_metadata=False` untouched and keeping Box 0 exempt from dialogue word-wrap (`DEC-08`).
4. **CLI Response & Scope Discipline:** Unanimous GO for Canonical Sparse CSIF only (no JSON AI-response adapter in A3; JSON for manifests/reports only) and keeping Option B orchestration outside Issue #55.

---

## 2. High-Signal Risks & Blind Spots to Weigh (No Code Prescriptions)

### A. Phase A2 (`GLOSS-02` & Shared Story Bridge — PR 1)

1. **Separate Canonical Identity vs. Voice Eligibility vs. `DL-03` Waiver Authority:**
   - Drop naive `unit_overrides` collision rejection (unit overrides hold normal same-entity alt-unit display names and are unit-ID-keyed, not story speaker labels).
   - Separate canonical speaker identity (cast briefing) from voice authorization (which may be absent or excluded), while keeping `verify_and_restore()` self-ref waivers strictly on `source == "verified"` (`DL-03`).
   - **Check `voice.exclude_unit_ids` coverage on live `glossary.json`:** Because story context never has a trusted `unit_id`, requiring empty `exclude_unit_ids` may silently withhold flagship character voices. Measure the actual impact on live `glossary.json` and propose the cleanest policy (and report withheld reasons explicitly).
   - Keep parenthetical suffixes (e.g., `キャラ（？）`), multi-speaker labels (`A＆B`), and partially translated EN labels fail-closed without stripping or rewriting speaker headers.

2. **Dynamic Prompt Budget & Sanitization (`MAX_MICRO_PROMPT_CHARS = 8,192`):**
   - Protect mandatory protocol instructions/footer from truncation and avoid Tier 1/2 starving Tier 3 (`prompt_only` terms, guilds, stutter skips) on dense chunks (e.g., tier reserves/ranking/compaction + visible per-tier omission summary).
   - Sanitize every newly exposed prose/tuple field (`first_person_jp`, `speech_markers_jp`, `notes`, `speaker_hint`, etc.) consistently; treat glossary prose strictly as bounded untrusted data (`DL-04`/`DL-05`).

3. **Keep `core/story_glossary.py` Narrow & Future-Ready for PR 2:**
   - Avoid turning the bridge into a second session store; keep GUI session/undo/clipboard policy in `misora.py` and CLI workpack policy in `core/story_batch/`.
   - Design durable target descriptors cleanly up front so PR 2 does not need to reopen PR 1's bridge contract, and preserve `misora.py`'s dual `misora.core` / `core` import pattern, existing mixin callable counts (55/26/13), and test hooks.

4. **Honest Multi-Segment Tradeoff Disclosure:**
   - Name the flat-first policy transparently in status/spec/manifest instead of claiming timing preservation; keep `PA-04` continuation and locked boxes excluded; verify behavior on both real and synthetic multi-segment edge cases.

### B. Phase A3 (Zero-Tk Headless Story Batch CLI — PR 2)

5. **Cross-Process Target Identity (No Persisted Ephemeral `Record.uid`):**
   - `Record.uid` is process-local/ephemeral (`StoryDocument` invariant — note: avoid citing `DEC-09`, which is the DEF-10 decomposition decision). Persist durable target identity (bundle/story hashes, selected TextAsset identity, sparse ordinal, `source_sha256`, `segment_signature`, header/kind) and reconstruct/rebind against freshly loaded source documents at verify/rebuild time.
   - Treat `binding_sha256` as a corruption/consistency check, not an authenticity signature; always revalidate against source bundle & glossary.

6. **Ambiguous Bundle `TextAsset` Selection (`core/bundle_io.py`):**
   - Current heuristic ("last story-like TextAsset, else first TextAsset") can silently pick the wrong asset in unsupervised directory batch runs. Guard ambiguous multi-TextAsset bundles (fail closed or require explicit selector) and pin/revalidate chosen asset identity in the workpack.

7. **Binary Reopen Invariant (`DEF-01`) & Metadata-Less Bundle Record Count:**
   - Flat-first multi-segment binary serialization emits `DEF-01` `" "` sentinel spaces on empty sibling segments, so naive `clean_text` string equality will false-fail on reopen. Prefer a binary fixed-point / segment-level structural verification invariant.
   - Account for `set_metadata()` legally inserting 1–3 records on bundles that originally lack `title`/`subtitle`/`summary` records.

8. **Separate-Output Atomic Rebuild & Aliasing Safety:**
   - Keep source fingerprint verification and destination pre-replace safety independent (prevent Gate 7 conflation and never clobber an existing valid output prior to verification).
   - Guard `--out` aliasing against source (realpath/`samefile`/hardlink/case-variant) and symlink/reparse points on both input and output paths; always `dispose_unity_env()` in `finally:` across batch loops; note `save_bundle_story`'s process-wide lock and per-bundle (non-transactional directory) batch reporting.
   - Smart Agent is free to choose between extending `save_bundle_story(..., source_path=...)` cleanly OR a zero-`bundle_io`-change scratch-copy-then-patch-then-replace approach.

9. **Workpack Glossary Drift, Soft-Flag Operability & Scope Trimming (`--preserve-dir` / `--locked-boxes`):**
   - **Glossary drift:** Consider keeping workpacks self-contained against intervening edits to live `glossary.json` (e.g., pinned read-only snapshot in the workpack dir with hash check + explicit override), so multi-day translations are not orphaned.
   - **Soft-flag operability:** Because `unambiguous_story_speaker` rightly does not waive self-ref drops (`DL-03`), natural 1st-person translations may routinely emit soft flags. Consider reporting per-class soft flags and whether acceptance should be class-scoped + audited in `RebuildReport` (with hard errors/XU003/drift never bypassable).
   - **`--preserve-dir` & `--locked-boxes`:** Do not let `--preserve-dir` silently revert skipped boxes to JP, and do not couple CLI locks to GUI `.misora` workspaces. Either specify a clean explicit sidecar/same-lineage overlay contract OR defer `--preserve-dir` out of v1 for lean scope.

### C. Source-Verified CI & Governance Corrections (`main@f6677cdc`)

10. **Exact Live Repo Locks (Verified Directly Against `main@f6677cdc`):**
    - **All 5 CI suite-count pins (`37 -> 38 -> 39`):**
      1. `.github/workflows/ci-headless.yml`
      2. `tests/test_pa04_headless_contract.py`
      3. `tests/test_pa05b_headless_contract.py`
      4. `tests/test_mecab_ruby_headless_contract.py` (including literal `"len(registered), 37"` check against `pa04`)
      5. `tests/test_glossary_v3_headless_contract.py`
    - **Keep `__version__ = "1.4.15.38"` UNTOUCHED:** Verified pinned across 6 contract suites (`test_pa02a`, `test_pa03`, `test_pa04`, `test_pa05b`, `test_mecab_ruby`, `test_glossary_v3`). Post-stabilization PRs (#42, #44, #47, #50, #52, #54) intentionally retain `1.4.15.38` — do NOT bump to `.39`/`.40` (correcting Reviewer B's suggestion).
    - **Hosted CI vs. Local Gate Split:** `ci-headless.yml` installs no `UnityPy` and carries no `.unity3d` fixtures; PR 2's CI suite must stay pure-stdlib/mocked (with fresh-process zero-Tk import checks), while real disposable `7023000.unity3d` UnityPy E2E runs as the local merge gate.
    - **`DEC-27` / `DEC-29` Scoping & Surgical Docs:** Keep `DEC-27` GUI in-memory-only intact and mint narrow `DEC-29` in PR 2 explicitly defining local CLI workpack persistence and user-directed external export boundaries separately from GUI. Keep docs edits surgical to avoid breaking literal-string test pins or the `PROJECT_STATE.md <= 15,360` byte cap.
