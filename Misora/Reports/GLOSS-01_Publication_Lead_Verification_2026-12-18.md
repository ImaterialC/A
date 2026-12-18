# GLOSS-01 — Publication and hosted CI verification (Lead)

Date: 2026-12-18
Disposition: **PUBLISH COMPLETE — DRAFT PR #50 OPEN; NO MERGE.**
Owner authorization: GO GLOSS-01 PUBLISH; no merge.
- [PR #50](https://github.com/ImaterialC/Misora-Editor/pull/50)
- [Local publication handoff](https://github.com/ImaterialC/A/blob/main/Misora/Reports/GLOSS-01_Publication_Handoff_2026-12-18.md)
- Base: ef5d709f58e1c1b2cdff9a0296ccb3707942077b; main rechecked identical after CI.
- Branch: feature/gloss-01; implementation/docs/tests 14f3abb55c17a61cbcf3920329f9ed9556bd07a1; index-only head cd6af1d1437bc516484fd7a1b48c6071513bb39e. Remote exact head verified. Base..head two commits, 27 paths exactly match allowlist/handoff. Implementation..head only docs/architecture/MISORA_SYMBOL_INDEX.md. Index header Indexed Source Revision points to implementation commit. Version 1.4.15.38. No PA-05a walkthrough, production catalogue file, or unrelated changed paths.
- Draft PR created and body amended with verified evidence; open, draft, not merged.

## Direct source identity evidence
SHA-256 computed from remote GitHub base64 file content at final head; converting LF to CRLF reproduced the local Agent-reported test-worktree byte hashes:
| File | Committed raw SHA-256 | CRLF SHA-256 (matches G8C) |
|---|---|---|
| misora.py | 8ef5c9a13206a0f584e72fc1836a599b6ddb380ce327eb79cdab8e1d6238c594 | 599a04c14d417992b82f74b40a8e49b3e47eacc9e2c6e7a730026d900ad27923 |
| tests/test_glossary_v3_headless_contract.py | e582fa0849e86ff0fa5aeffa1c6aa981b8cfb9a6c81c1e9b7c6e6a9b5c3189b0 | a862595d9b0b9c0ba9e173fdafe71cce00e84bc00919e5568bed3cd42d4d69fe |

Raw misora.py hash matches generated symbol index. This verifies these two files, not an independently reproduced digest of all 26 pre-index local paths.

## Hosted CI
[Pure-Python Headless CI #138](https://github.com/ImaterialC/Misora-Editor/actions/runs/50261638509) completed SUCCESS. Retrieved both job steps and logs:
| Platform | Job | Tests | Pass | Skip | Fail/error | Duration |
|---|---|---:|---:|---:|---:|---:|
| ubuntu-latest / Python 3.12 | 155021510043 | 392 | 386 | 6 | 0 | 11.568s |
| windows-latest / Python 3.12 | 155021510577 | 392 | 391 | 1 | 0 | 20.705s |

All actual job steps A compile, B hygiene, C N-4 parity, D unittests and E post-run zero .pyc succeeded on both. N-4 deferred-parity explanatory step skipped (not a deferred failing N-4 check).
- Ubuntu skips: Windows final handle path check; Windows launcher Job Objects; Win32 owned handle conversion; DPAPI persistence; real Win32 process-tree test; Win32 process wait/kill race.
- Windows skip: non-Windows token session-only persistence.
- Both logs checked out PR synthetic merge fbac32e0527437c630a5965baf8e5ce9ab18b3f7 (head cd6af1d1 into base ef5d709f). Remote compare cd6af1d1..fbac32e0 returns **zero changed files**, confirming equivalent tested tree. Do not misstate runner checkout as raw head SHA.
- [Publish AI Code Slices Mirror #31](https://github.com/ImaterialC/Misora-Editor/actions/runs/50261639169) also SUCCESS.

## Open acceptance boundaries
- Native Windows 125% Light/Dark remains unverified; approved plan requires it. No waiver.
- Native bundle dispatch and armed XU003 writer block reported verified; real UnityPy round-trip not demonstrated and is not a newly imposed hard gate.
- Full source/acceptance review and separate owner merge GO required. Draft remains open.
- Docs retain historical local verification and pending CI/N-4 state; reconcile final lifecycle status accurately when authorized. No product source change beyond authorized branch and PR creation/body update by Lead.
- If eventual squash merge changes indexed-source revision, recheck N-4 on actual main and handle deliberate index sync under authorized delivery; do not assume PR index parity proves post-merge parity.
