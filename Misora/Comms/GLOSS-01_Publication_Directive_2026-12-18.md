# GLOSS-01 — Publication directive

Owner authorization: GO GLOSS-01 PUBLISH — commit approved GLOSS-01 changes, regenerate and verify N-4, push dedicated feature branch, open a draft PR against main. No merge.

Local workspace: D:\Misora-Editor. Remote: ImaterialC/Misora-Editor. Baseline: ef5d709f58e1c1b2cdff9a0296ccb3707942077b. Dedicated branch: feature/gloss-01. Lead checked main identical to baseline and branch search for gloss returned no branches. Recheck exact local/remote branch before writing; stop on conflict, unexpected baseline, staged changes or overlapping edits.

Reported tested misora.py SHA-256: 599A04C14D417992B82F74B40A8E49B3E47EACC9E2C6E7A730026D900AD27923.
Reported test_glossary_v3_headless_contract.py SHA-256: A862595D9B0B9C0BA9E173FDAFE71CCE00E84BC00919E5568BED3CD42D4D69FE.

## Exact authorized source/test/docs allowlist — 26 files in first commit

- core/glossary_plugin/__init__.py
- core/glossary_plugin/config.py
- core/glossary_plugin/models.py
- core/glossary_plugin/guardrails.py
- core/glossary_plugin/loader.py
- core/glossary_plugin/context.py
- core/glossary_plugin/validation.py
- core/glossary_plugin/spans.py
- core/glossary_plugin/engine.py
- core/glossary_plugin/prompt_builder.py
- core/glossary_plugin/session.py
- core/script_codec.py
- misora.py
- ui/ai_prompt_panel.py
- ui/dialogs/options_modal.py
- ui/dialogs/glossary_preview.py
- tests/test_glossary_v3_headless_contract.py
- tests/test_pa04_headless_contract.py
- tests/test_pa05b_headless_contract.py
- tests/test_mecab_ruby_headless_contract.py
- .github/workflows/ci-headless.yml
- docs/project/DECISIONS.md
- docs/specs/TECHNICAL_SPEC.md
- docs/architecture/ARCHITECTURE.md
- docs/project/FEATURES.md
- docs/project/MANUAL_QA.md

Second commit: docs/architecture/MISORA_SYMBOL_INDEX.md only (27 paths total against baseline). Do not stage PA-05a_Walkthrough.md, production glossary data, bytecode, screenshots, unrelated files or changes.

## Procedure

1. Reconcile HEAD, origin repo, branch, staging, complete path list, reported source hashes, version 1.4.15.38, zero .pyc. Inspect actual source/test/docs diff against approved scope. Confirm docs distinguish required unverified native 125% DPI from actual UnityPy serialization (not a new GLOSS-01 hard gate). Do not change production/test code or regenerate index before committing sources. Stop on unexpected changes; no reset/stash/clean or force.
2. Create/switch to dedicated feature/gloss-01 at baseline without discarding existing work. Stage only 26 named paths individually, review staged exact list and git diff --cached --check. Commit source/tests/docs only. Confirm indexed Python paths are clean.
3. Run py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py, then same command with --check. Verify embedded Indexed Source Revision equals first commit (the latest commit touching indexed Python). Preserve generator's existing scope, no hand editing. Stage only docs/architecture/MISORA_SYMBOL_INDEX.md; commit it separately. Run --check again at final head; verify zero .pyc, version unchanged, git diff --check baseline..HEAD, exact 27 file path scope; unrelated untracked work preserved. Record both commit SHAs and evidence. Do not repeat completed local regression suites absent actual source change.
4. Push only feature/gloss-01 to verified origin using ordinary git authentication, without force. Confirm remote final SHA matches local. If authentication prevents push, do not disclose credentials or attempt bypass; retain commits and report exact blocker. Create a local git bundle of the two commits relative to baseline outside the Misora tree for owner-mediated transfer if needed, verify bundle, and report path. No other remote or branch changes.
5. Return report inline with base, branch, source commit, index commit, exact final SHA, changed paths/count, N-4 check, source hashes, status, push result, and rollback pointers. Lead owns draft PR creation and hosted CI via GitHub connector; local Agent need not use gh.

Acceptance boundaries: local 391 PASS + 1 justified Windows skip, 127 PASS + 7 SUPERSEDED conformance, native prior QA except OS 125% reported; native 125% remains unverified and draft PR must retain this blocker. Actual UnityPy serialization remains unverified but not an added GLOSS-01 hard gate. No merge, release, change to main or issue closure. Exact-head Windows/Ubuntu CI pending.

References for Lead (local Agent can use inline directive without GitHub access):
- [G8C final report](https://github.com/ImaterialC/A/blob/b049d57eb94553da17454864e73b64ac7e8cd236/Misora/Reports/GLOSS-01_G8C_Final_Verification_Report_2026-12-18.md)
- [G8D reconciliation](https://github.com/ImaterialC/A/blob/93731d4fc5621e843e241ff4ef597481b32e2828/Misora/Reports/GLOSS-01_G8D_Final_Native_Verification_Report_2026-12-18.md)
- [Documentation report](https://github.com/ImaterialC/A/blob/c914e14152a8401a2a2d04beac63161e8e1a7326/Misora/Reports/GLOSS-01_Documentation_Report_2026-12-18.md)
