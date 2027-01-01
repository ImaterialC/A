# Misora Wave 2 coding handoff · 2027-01-01

[HANDOFF: READY FOR TESTING & CHORES]

Local branch `fix/v1610-wave0-ci-youagain-hygiene`  
`96f8f5f997bd8f1c0185e7bdb8f773a5960d93de` → `d59f685e93b7278860380225ffab9f7ad5079d62`  
One local checkpoint, clean and ahead one. No source push or PR. [Wave 2 Rev 5](../Plans/2027-01-01_Wave2_Security_Search_XUAT_MTL_Logger_Plan.md) and [roadmap](../Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) reviewed at `bb6d0889cc0215dcd6b7df651f7a4bb83cd9f59f`.

## Changes and dispositions

19 core modules and seven existing regression suites. Behavior remains unverified.

- S10-B01/B07/B08 · Search rejects overlapping adjacent unbounded repeats, clarifies conservative branch and suffix diagnostics and maps composed Hangul to original spans. No general regex runtime guarantee.
- S10-B02/B03/B06/B09 · XUAT validates roots before deduplication. Batch sync stages matched existing files together, rejects missing targets, checks identity and bytes, and compensates in reverse. Failed batches mark all participating tokens failed. Unrecovered paths remain available for cache invalidation. MAP-063 stays unchanged, including lossy literal backslash-n and odd backslash runs before LF. Wave 1 already handled BOM before NUL rejection. Corrected the decode diagnostic.
- S10-B04/B05 and S11-B13 · Glossary adapter v3 protects bare HTTP(S) spans. v1/v2 replay retains original grammar. Export and load share the 32 MiB serialized limit. Setup uses snapshot entry_count and reports invalid selections.
- S11-B01/B04/B08/B09/B10 · Reject credential URLs and unresolved DPAPI secrets before dispatch. Bound timings to 86,400 seconds, allowing zero for delay. Invalid persisted timings use defaults. Windows protection failures cannot silently downgrade. **HOLD** non-Windows plaintext policy pending migration approval.
- S11-B03/B06/B07 · Shared ruby and newline grammar, charset-aware MeCab splitting, strict marker accounting against source literals. Existing ATLAS and CLI collision refusals remain.
- S11-B02/B05/B11/B14/B15 · Logger shutdown and drop accounting, bounded MeCab shutdown, CLI primary-error preservation and distinct Win32 wait outcomes. **S11-B12 HOLD** pending vendor ABI evidence and licensed checks. atlas_worker.py untouched.

## Test Focus

- Fail first and later replacements with shared tokens. Check restored bytes, external edits, partial recovery, cache invalidation and replay. Recovery acknowledgement checks reviewed bytes on the same manager. The block does not survive restart or manager replacement. Final comparison and replace are separate OS operations. Wave 5 needs host reconciliation and failure messaging.
- Check regex rejection and safe controls, Hangul/tag replacement, mixed EOL, CP932, BOM, symlink ordering and wire fixtures. Replay all adapter generations and check Wave 3 story consumers. Exercise real 32 MiB and +1 byte payloads beyond scaled regression cases.
- Use fake transports and sentinel secrets, literal and foreign markers, EUC-JP, blocked backend shutdown, logger drain/drop races, CLI cleanup faults and Windows waits. The MeCab deadline cannot preempt native code holding the GIL.

## Remaining Verification

Windows AMD64 CPython 3.12.10, `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning -` with in-memory `compile()` after UTF-8-SIG decode. 26/26 compiled once, zero failures. Token scan of 83 core Python files found zero tkinter identifiers. Repository scan found zero .pyc files.

Tier 1/2, runtime and native QA, lint, CI and symbol index generation/check remain UNVERIFIED for the designated final gate. No tests executed. Roll back the source checkpoint with `git revert d59f685e93b7278860380225ffab9f7ad5079d62` if required.
