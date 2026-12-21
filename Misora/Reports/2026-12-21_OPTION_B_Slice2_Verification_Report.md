# Option B Slice 2 Verification Report (2026-12-21) — BLOCKED

- **Repository:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`)
- **Branch:** `feature/option-b-slice2-local-e2e` (NOT pushed — stopped per mismatch rule)
- **Baseline:** `origin/main@427888a0de4ae034572e6e5c87327f67050efa17`
- **Local state:** Only the original uncommitted `core/story_workflow.py` edits (`+230 / -14`) remain untouched. Zero commits or pushes performed in `D:\Misora-Editor`.
- **Core handoff report:** `Misora/Reports/2026-12-21_OPTION_B_Slice2_Core_Implementation_Report.md` (`90a03721`)

## Verdict

**BLOCKED — Genuine production-logic bug found in Slice 2 unchanged-dialogue gate.**
Escalating to Smart Agent before authoring/committing Slice 2 tests or pushing `feature/option-b-slice2-local-e2e`.

## Blocker: Unchanged-Dialogue Gate Bypassed by Glossary Unmasking

### Observed failure
During disposable UnityPy E2E on `D:\A\Misora\sample\7023000.unity3d` with live `glossary.json`:
- Step 4b (`story.bat install 7023000` with **verbatim echoed JP input** written to `responses/part_001.response.txt`) **exited `0`** and installed the untranslated Japanese bundle as `Installed [Misora]`:
  ```text
  EXIT: 0 | STDOUT: 7023000: Installed [Misora] <temp>\translation\src\BepInEx\Translation\en\RedirectedResources\storydata_7023000.unity3d
  ```

### Root-cause evidence
1. In `7023000.unity3d`, `part_001.input.csif.txt` contains:
   - `TOTAL_DLG_BLOCKS: 33`
   - `WITH_GLOSS_TOKEN: 18` (boxes containing `[[G_...]]` placeholders)
2. Copying `part_001.input.csif.txt` verbatim to `part_001.response.txt` and calling `core.story_batch.verify.verify_workpacks(...)` yields:
   ```text
   STATUS: pass VERIFIED_DLG: 33 CHANGED_DLG: 18 SOFT_FLAGS: () HARD: ()
   ```
   Every verbatim-echoed box containing a `[[G_...]]` placeholder gets unmasked to its English canonical glossary name, so `c.is_noop` is `False` at `core/story_batch/verify.py:679`:
   ```python
   changed_dialogue = sum(1 for c in all_dialogue_candidates if not c.is_noop)
   ```
3. `core/story_workflow.py:293` checks only post-unmasking `changed_dialogue_count`:
   ```python
   unchanged = verified.verified_dialogue_count > 0 and verified.changed_dialogue_count == 0
   ```
   Because `18 != 0`, `unchanged` evaluates to `False`, completely bypassing `--allow-unchanged` for any episode that has at least one glossary placeholder token in dialogue.

### Minimal Smart Agent Fix Direction
Detect unchanged dialogue in `core/story_workflow.py` (or expose a pre-unmasking counter from `verify.py` without altering Option A's existing `is_noop` semantics unless intended) by comparing each dialogue box's submitted response body against its masked input body in `part_NNN.input.csif.txt` (or comparing `masked_sha256` against the masked response text) rather than relying solely on post-unmasking `changed_dialogue_count == 0`.

## Checks Already Verified (Passed Before Blocker)

All run strictly inside a disposable temp directory with non-overlapping `cdn/`, `translation/`, and `work/` roots (zero writes to `D:\A`, `D:\CDN`, or `C:\[Gacha]\PriconneRe-TL`):

1. **Precheck:** `feature/option-b-slice2-local-e2e` @ `427888a0de4ae034572e6e5c87327f67050efa17`; only `core/story_workflow.py` modified (`+230 / -14`).
2. **Initial `story.bat scan --summary`:** exit **`0`**, `Total: 1`, `Local sources: 1`, `Untranslated [-]: 1`.
3. **First `story.bat send 7023000 --via local`:** exit **`0`**, exported intact as **1 part** (`part_001.prompt.md`, 6,724 bytes, 33 dialogue targets, 3 metadata targets: `title`, `subtitle`, `summary`):
   - Printed coverage: `part_001 included/omitted: voices 0/0, cast 7/0, hints 3/0`
   - `prompt_stats`: `{'prompt_chars': 1372, 'included_voices': 0, 'omitted_voices': 0, 'included_cast': 7, 'omitted_cast': 0, 'included_hints': 3, 'omitted_hints': 0, 'truncated': False}`
   - Verified prompt contents: lore/voice guidance (`True`), glossary guidance (`True`), sanitized Box 0 Episode Context (`True`), `GLOSS-SESSION:` envelope (`True`).
4. **Repeat `story.bat send 7023000 --via local`:** exit **`0`**, `7023000: Reusing <work>\7023000` (prompt SHA-256 and `generation_nonce` unchanged).
5. **Negative — missing response:** exit **`1`** (`hard_reject: part_001: missing or invalid response file: ...`), nothing installed.
6. **Negative — malformed inline metadata directive (`@@!title EN`):** exit **`1`** (`hard_reject: part_001: Malformed or inline metadata directive is forbidden in canonical glossary responses: '@@!title EN'`), nothing installed.

## Not Completed Due to Stop-on-Mismatch Rule

- Remaining E2E steps (`4c` bad nonce, `4d` soft-flag `TOKEN_DROP`, `5` clean install + reopen, `6` pack removal + repeat scan/install/send, `7` mixed-ID isolation)
- Extending `tests/test_story_workflow_headless_contract.py`
- Updating `docs/architecture/ARCHITECTURE.md`
- Regenerating `docs/architecture/MISORA_SYMBOL_INDEX.md` + `--check`
- Full 40-suite headless CI run
- Commit and push of `feature/option-b-slice2-local-e2e`
