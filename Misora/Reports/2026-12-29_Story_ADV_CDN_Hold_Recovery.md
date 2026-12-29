# Misora Story extraction holds | 2026-12-29

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Local Misora-Editor `main` v1.6.3 moved from `083b2032692e55395513b43a0920967254f79b3a` to fix `72cf7c3e0b90618b7854419d2476111a2a907b84` and generated index `4f20ee8f0124a0388b8df3567e343700a7d00cda`. Clean `git status -s`. No source push or PR.
- Test Focus: Exact unique ADV selection and bound scratch reopen, manifest identity, corrupt downloads, safe replacement, mixed-run replay and invalidation.
- Remaining Chores: Live CDN and Kyouka download, production bundle and interactive operator checks remain unverified. No production files were replaced. Full suite and hosted CI were outside the requested checks.

## Behavior

`core/story_bundle.py`, `story_packet.py` and `story_apply.py` carry the SID through extraction and the bound name through both rebuild opens. Missing or duplicate matches remain held. `core/bundle_io.py` filters only UnityPy’s fallback version warning in Story CLI mode.

`core/story_workflow.py`, `story_holds.py`, `story_launcher.py`, `story_dispatch.py`, `story_kyouka.py` and `story.bat` add grouped holds and recovery. Option 1 stages a fresh pinned Kyouka download and atomically replaces only a checked, unchanged CDN target after verification. Option 2 checks in place. Option 0 keeps holds. On initial dispatch, recovered episodes retry immediately. For sent jobs, use menu 9 to verify holds and then All untranslated to queue recovered episodes.

`story.bat verify-holds` checks active ADV holds. Use `--run RUN` to scope a job or `--ids 5209000` for an explicit local check. `--redownload` requires current holds. The work directory’s `.local/cdn_non_translatable.json` skips only matching family, ID and manifest MD5. Native Movie and LipSync absence of TextAssets cannot establish ADV emptiness.

## Verification

Windows, Python 3.12.10, `PYTHONDONTWRITEBYTECODE=1`. All Python commands used `py -3.12 -B -W error::SyntaxWarning`.

- `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_story_family` ran 50 in 15.269 s. 50 passed, 0 skipped, 0 failed, 0 errors. The new cases in `tests/test_story_workflow_headless_contract.py` used disposable fixtures and simulated UnityPy and Kyouka calls.
- Separate stdin probes passed. Fresh `import core` loaded neither tkinter nor UnityPy. AST inspection of `core/story_worker.py` found 0 core imports. Installed UnityPy accepted an 83-byte empty UnityFS fixture and rejected its truncated copy with matching fixture MD5.
- `story.bat --help` and `git diff --check` passed. `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` regenerated `docs/architecture/MISORA_SYMBOL_INDEX.md`. The same command with `--check` returned `CHECK PASS` before and after the index commit. Repository bytecode inventory stayed at 164 files with identical paths, sizes and timestamps. 0 new .pyc.

Rollback by reverting the index commit followed by the fix and regenerating the index. Preserve local job files and the ledger. Git rollback does not undo operator-approved CDN replacements.
