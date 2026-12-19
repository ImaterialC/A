# M-GCV3-03 / RT-08 disposable pilot

## Outcome

The v3 controlled end-to-end pilot completed at source main af9c0d7f56ba5508055e229a87b1e2ce73229db0. All intended commands passed, including the expected interruption blocks and recovery. The default v2 smoke passed with a historical schema-2 glossary. The real corpus still needs review of conflicting unmanaged translations and incomplete simulator coverage before release.

## Inputs and isolation

- MasterDB SHA-256 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c, game version 10071800. Opened read-only.
- Pinned glossary 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b is schema 3, contract revision 1. Binary Git blob SHA-256 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756.
- Copied the complete Text tree, AutoTranslatorConfig.ini, .agent/rules and docs/glossary into a disposable TL root. Baseline 1,921 files, including 1,833 .txt files. The indexer included 1,818 files under its skip rules. Baseline manifest SHA-256 cf73a15aaf13dc2c071b19f0275789be68fcd0540b1b1fb5e490b46ca457439a.
- All workspaces, reports, workpacks, staging and archives were disposable. Python 3.12 ran with bytecode writes disabled. No source or test files were edited.

## v3-safe-external-1 results

| Command | Exit | Wall time | Result |
| --- | ---: | ---: | --- |
| validate-glossary | 0 | 0.358 s | ok=true; 378/378 playable units, 61/61 applicable variants and 26/26 guilds resolved; 18 non-playable units unresolved. No workspace created, also confirmed against a fresh absent path. |
| extract | 0 | 9.026 s | 74,649 entries, 31 tables, 465 units; 1,189 non-JP rows quarantined. Both naming candidate reports written. |
| index-tl | 0 | 19.837 s | 1,818 unmanaged files, 220,235 entries, 2,681 regexes, 4,007 malformed lines. |
| seed | 0 | 5.717 s | 74,649 checked; 31,461 seeded, 365 conflicts, 2 placeholder mismatches, 0 hazards/RHS guards/tag nesting/name conflicts, 28 manual reviews and 107 avoid errors skipped. |
| env-init | 0 | 0.285 s | Snapshot metadata present; full glossary and voices absent. DB SHA-256 identical before and after. |
| split Character limit 20 | 0 | 4.094 s | g0001, 10 packs, 20 packed IDs, 730 reserved entries skipped. All bindings 64-hex. Independent comparison of 1,112 reserved IDs found zero packed overlap. |
| import promote-clean latest-generation | 0 | 0.391 s | 10 packs, 39 linked entries imported and passed, zero flags. |
| validate | 0 | 0.345 s | 39 passed, zero soft flags or errors. |
| approve ack-warnings | 0 | 0.338 s | 39 approved, zero warnings needed acknowledgement. |
| export SEEDED dry-run | 0 | 10.938 s | 372 files, 19,015 entries, zero orphans pruned. |
| export SEEDED stage | 0 | 10.926 s | Same 372 files and 19,015 entries; zero orphans. |
| effective-map staged | 0 | 13.557 s | Workspace DB byte-identical before and after. |

The v3 workspace contained zero glossary_terms after the run. The first import attempt exited 5 because the disposable response generator omitted binding_sha256. Adding each emitted pack's exact binding fixed the harness. The Akari response included canonical Onii-chan for a warning-enforced term, with no soft flag.

Naming extraction found 1,183 deterministic entries, 1,113 resolved candidates, 70 unresolved, 1,112 reserved and 71 requiring manual review. It reported 78 discrepancies, including 18 unresolved non-playable unit names and 52 unresolved secondary fields. There were 364 shared keys with non-name exposure and 6,469 other-field occurrences. These are review signals.

## Export and shared keys

Both SEEDED commands reported 19,160 identical duplicate lines, 44 conflicting duplicate lines across 1,143 files, and zero codec skips. No ExportConflictError or ExportValidationError occurred. Independent read-only plan diagnostics reproduced the 44 conflicts and found zero source-drift entries. These duplicate counts compare existing unmanaged lines with projected managed values. They do not indicate divergent eligible workspace translations blocked by the exporter.

Examples from the conflicting unmanaged lines:

| File and line | Unmanaged | Managed |
| --- | --- | --- |
| Character/Ayane.txt:2 | Together forever with Pukichi! | Always together with Pookichi! |
| Character/SuzumeS.txt:17 | Puchi Golem | Mini Golem |
| GuildHouse/Kokkoro no oshisofu.txt:2 | Kokkoro's\\nWallet | Kokkoro's Wallet |

No duplicate retirement was requested. Review the differing values before any retirement decision. Both previews warned that 721 story-episode entries remained literal because group-1 capture coverage was missing. The 10,931 skill-action regex entries remained disabled by default, with zero eligible at the selected status.

## Simulator

Files 1,818 to 2,190; effective keys 213,636 to 213,652. Newly translated 16, removed 0, value changes 78, winner moved to managed 18,996, moved from managed 0, still shadowed by unmanaged 0, conflicting shadowed 0, blocked managed regexes 0. No staged warnings or removals. Scoped entries skipped 0. Coverage was incomplete because Story/Seasonal/202608 5th Raid/Scanner_v1.2.zip was not simulated. The simulator is an offline model, and actual XUnity runtime behavior remains unverified.

## Apply, sync, audit and undo

REVIEWED apply exited 0 in 9.309 s, writing 9 files and 23 entries. A first literal edit on a shared key synced three entries. Undo restored that run. The repeat used a unique Anne literal and synced exactly one entry in 1.360 s with zero blocked files. Audit exited 0 in 36.042 s and the DB hash was unchanged.

Audit scanned 1,827 files and 220,255 entries. Severity totals were 9,669 errors, 2,460 warnings and 3,326 info. Categories were 4,007 malformed syntax, 3,982 glossary violations, 2,783 conflicting duplicate keys, 3,325 identical duplicates, 754 placeholder mismatches, 239 JP leaks, 148 whitespace collisions, 90 unbalanced tags, 68 tag parity mismatches, 36 empty values, 7 unescaped equals, 6 invalid/non-Python regexes, 5 regex capture bounds and 5 TL notes. These findings cover the full existing corpus and should be triaged separately from pilot-created output.

Undo list returned no pending runs. Undo latest force exited 0, reverting 9 managed files. All 1,921 baseline file digests matched, with zero missing, added or changed files and zero files under 0_MasterDB.

## Interrupted apply recovery

A disposable process exited 91 immediately after its first managed file replacement. The write-ahead manifest remained IN_PROGRESS with one written file. Undo list reported one pending run. Ordinary apply and undo latest each exited 5 with INTERRUPTED_APPLY. Recovery dry-run exited 0 with no external drift and one unlink. Recovery with a deliberately absent glossary path exited 0, removed one file, restored zero overwritten files, and reported no external drift. All 1,921 baseline digests matched again, with zero missing, added or changed files and zero managed files.

## v2 non-regression

The default profile rejected the copied current schema-3 glossary with exit 4 as designed. For the separate v2 workspace, a binary-extracted schema-2 glossary from upstream c091afb2 was supplied by path without a profile flag. Its SHA-256 was b4b191d0d69afa1fd23a7b9cd7aa8eb47f10e5db1db2d46135558be0c6a78814.

| Command | Exit | Wall time | Result |
| --- | ---: | ---: | --- |
| validate-glossary | 0 | 0.245 s | 150 characters, 62 variants, 129 terms, 26 voices; no missing playable units, variants or guilds. |
| extract | 0 | 7.417 s | 74,649 entries, 31 tables, 465 units. |
| index-tl | 0 | 18.320 s | 1,818 files, 220,235 entries, 2,681 regexes, 4,007 malformed lines. |
| seed | 0 | 3.460 s | 31,596 seeded, 365 conflicts, 2 placeholder mismatches; other skip counters zero. |
| export SEEDED dry-run | 0 | 10.382 s | 372 files, 19,119 entries, 19,282 identical and 42 conflicting duplicates, zero orphans. |

## Protected inputs and release gate

Postchecks confirmed the original MasterDB hash and zero SQLite sidecars. The full upstream Git status fingerprint remained 799ab2c60fc1d43cdfeb163846378a11cbf51505f6e17397c2857efb6f2fc359 across 767 status lines. All copied input trees and the config matched upstream. Source main remained at the requested commit with only the original untracked ZIP. The ZIP SHA-256 remained 33d518973944d8b29f5638ed376e630f70fd90db50c35c2042c6d59ddbc2af0d, and all six source report files retained their hashes.

Recommend accepting the disposable pipeline and recovery checks. Before production apply, review the 44 conflicting unmanaged lines, the 78 simulator value changes, unresolved naming cases and audit errors. Verify the unsimulated ZIP and runtime load behavior separately. No source fixes or production TL writes were made.
