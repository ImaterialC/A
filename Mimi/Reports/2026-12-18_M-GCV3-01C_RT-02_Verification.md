# M-GCV3-01C RT-02 verification

## Result

Stopped at the targeted regression suite per the requested stop-on-unexpected-failure rule.

## Baseline and artifacts

- HEAD `cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89`
- Branch `feat/m-gcv3-01c-profile-readonly`
- All 10 artifact SHA-256 hashes matched the pinned implementation report before and after testing.
- Git status retained the same eight modified and two untracked paths.

## Targeted tests

```powershell
py -3.12 -m pytest -q tests/test_glossary_profile_and_readonly.py tests/test_glossary_v2.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_runner_pipeline.py tests/test_extract_and_delta.py
```

Exit 1. 131 passed, 1 failed in 8.31s.

`test_undo_and_unaffected_v2_commands_stay_independent_of_glossary_state` failed at line 1024 with `KeyError: 'status'`. The undo command returned 0, but its JSON output lacked the expected status field.

## Remaining checks

Full regression, Ruff, pinned upstream validation and native MasterDB coverage probe were not run after the failure. MasterDB SHA-256 equality, sidecar absence and workspace database/directory non-creation remain unverified.

No source repair, commit, push, PR or merge was performed.
