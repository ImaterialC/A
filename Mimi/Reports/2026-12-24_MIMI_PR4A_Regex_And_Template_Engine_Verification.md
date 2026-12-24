# Mimi PR 4A verification — blocked

Date: 2026-12-24

## Decision

**BLOCKED. Source branch was not pushed.** The required PowerShell-backed .NET verification failed on configured rule `mission_main_quest_clear`. No source-logic changes were made. The source HEAD remains `0f41e64843d058ddb50a519623d15e2bdb956392`, on `feat/kyouka-v3-regex-templates-p4a`, based on `3aa97757bd7a3a1fb164e347303cbff766fd40ac`. The 12 committed files match the implementation handoff. The new regression file remains local and uncommitted.

## Disposable live workflow

All writable paths were redirected into Python `tempfile.TemporaryDirectory()`. The live inputs were copied; the staged effective-map comparison also used a temporary copy of the existing PriconneRe-TL Text tree. No apply step was run.

| Gate | Result |
| --- | --- |
| Schema / extraction | 256 configured tables, 253 processed, 186,875 entries, 1,846 quarantined |
| Materialize names | 1,111 names, 5,879 shadow names |
| Import Global | 30,937 PK imports, 30,772 propagated siblings, 54 technical-error skips |
| Pattern preflight | 47/47 active, 0 disabled, 12,783 covered entry IDs and 12,783 pattern-covered |
| Stage export | 398 files, 15,469 entries, 0 codec skips, no hard export conflict exception |
| Section headers | 0 duplicates in staged files |
| Template regex rows | 25 emitted lines detected in staged files |
| Effective map | 29 covered by regex, 6,096 removed, 4 managed regexes blocked |
| .NET compile | **FAIL** at configured rule 5; remaining rules and 25 template rows unverified |

Export also reported 6,667 identical and 2,572 conflicting duplicate lines in the copied existing tree across 296 files. These are duplicate-line diagnostics, separate from hard export conflicts. Effective-map blocked three rules from `OLD_MasterDB/Z_Shared.txt` and one from `Character/Djeeta.txt`. These files were existing unmanaged inputs in the copied tree. Removal samples include old managed literal entries in `0_MasterDB/Z_Shared.txt` and `0_MasterDB/Units/Yuni_111001.txt`.

## .NET diagnostic

`verify_dotnet_regex(pattern, use_powershell=True)` returned false for `mission_main_quest_clear`, with a .NET constructor error after Japanese UTF-8 bytes were decoded incorrectly by PowerShell's console input. The helper sends UTF-8 stdin but its PowerShell command reads `[Console]::In.ReadToEnd()` without setting the input encoding. The original pattern compiled with exit code 0 when passed to the same .NET constructor as explicitly decoded UTF-8 via Base64. This isolates the failure to the helper's input handling on this host. The prescribed helper gate remains failed.

## Remaining verification

`tests/test_pr4a_regex_and_templates.py` was authored locally for the six requested focus areas. Its scoped Ruff check passed. The full scoped Ruff command, full pytest suite, final diff check, source commit and push remain unverified or unperformed after the required stop. No PR was opened or merged.

## Preservation

Before/after SHA-256 fingerprints matched for the derived DB, provenance JSON, both Global DBs, glossary tree, repo `out/xuat` (399 files), `reports` (12 files), and `data/mimi.db`. The pre-existing local `config/default_config.json` modification was left untouched.
