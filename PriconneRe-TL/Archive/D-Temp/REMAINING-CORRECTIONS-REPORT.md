# Remaining corrections — Worker C reconciliation report

**Verdict: BLOCKED — historical occurrence-level provenance unavailable.**  
**Execution authorization: NONE.**  
Repository: `ImmaterialC/PriconneRe-TL` | Date: 2026-12-15

## 1. Scope and actual completion

The pinned Audit 01-E report confirms the requested pool of 609 historical Batch C `READY_FOR_APPROVAL` replacements. Its underlying row-level ledgers were deliberately kept outside the repository. PR #78 explicitly states that the local JSONL ledgers are not included. No accessible copy of those ledgers was found in the Project/Library file search or prior-context retrieval. The Windows repository and external report directory are not mounted in this session; a read-only `git ls-remote` attempt from the sandbox failed because GitHub DNS resolution is unavailable. The authenticated GitHub connector did permit read-only comparisons and pinned file retrieval.

Consequently, aggregate coverage is 609/609, but historical-ID-level reconciliation is 0/609. All 609 are provisionally blocked at the aggregate level as `PROVENANCE_MISSING`. This is **not** a fabricated 609-row ledger or a conclusion that the original records themselves are defective. Zero records have been certified `READY`. No executable replacement allowlists are issued. The companion JSON records the aggregate accounting and observed overlap evidence; it is explicitly non-executable.

| Metric | Result |
|---|---:|
| Historical pool confirmed by pinned report | 609 |
| Original ledger records recovered with stable IDs and spans | 0 |
| Candidate-level dispositions completed | 0 |
| Aggregate provisional PROVENANCE_MISSING | 609 |
| Certified READY / executable replacement count | 0 |
| PR #83 known shared lines directly verified | 5 |
| PR #82 additional shared-line leads examined | 9 |
| Corpus audits restarted / repository mutations | 0 / 0 |

## 2. Source pins and evidence

| Source | Exact reference |
|---|---|
| Historical translation baseline | `ecc69062ca9e1431f699cbdc4b51326fe12a5153` |
| Pinned master | `9cfbb58886d76bad4371db5791b44ee0f202b1ba` |
| Audit 01-E / PR #78 | `256bbf2e17eb08eb5316a0cbdce3870a1bc8cfb7` |
| Audit 01-E document blob | `2f6020866da9f017ea8efc8776b1336748ea430f` |
| PR #80 merge | `54868af5ecf82332bd9d917e850fbeed40ff2de8` |
| PR #81 merge | `0f44314e9fd163091d5cf5eadaecb781905ec7d4` |
| PR #82 implementation head | `cb184e262ed3635b77991b8ba6b5cb09e2af8864` |
| PR #82 merge / pinned master | `9cfbb58886d76bad4371db5791b44ee0f202b1ba` |
| PR #83 pending head | `a4c53b35ec142cc2158e970da1415c32348530da` |

Read-only source references:

- [Pinned Audit 01-E, §§2, 8, 9](https://github.com/ImaterialC/PriconneRe-TL/blob/256bbf2e17eb08eb5316a0cbdce3870a1bc8cfb7/docs/audits/AUDIT_01_CHARACTER_NAMES_E.md).
- [PR #78 documentation-only checkpoint](https://github.com/ImaterialC/PriconneRe-TL/pull/78).
- [PR #80](https://github.com/ImaterialC/PriconneRe-TL/pull/80), [PR #81](https://github.com/ImaterialC/PriconneRe-TL/pull/81), [PR #82](https://github.com/ImaterialC/PriconneRe-TL/pull/82), [PR #83](https://github.com/ImaterialC/PriconneRe-TL/pull/83).
- [Historical baseline to pinned master comparison](https://github.com/ImaterialC/PriconneRe-TL/compare/ecc69062ca9e1431f699cbdc4b51326fe12a5153...9cfbb58886d76bad4371db5791b44ee0f202b1ba).
- [Pinned master to pending Liza head comparison](https://github.com/ImaterialC/PriconneRe-TL/compare/9cfbb58886d76bad4371db5791b44ee0f202b1ba...a4c53b35ec142cc2158e970da1415c32348530da).

Connector compare confirms Audit 01-E diverges from pinned master at historical baseline, with one audit-only commit adding `docs/audits/AUDIT_01_CHARACTER_NAMES_E.md` (200 lines) and no candidate data files. Historical baseline to pinned master is six commits ahead, zero behind; 55 changed files, 531 additions and 531 deletions, consistent with 44 primary/title and 487 Naana changed physical lines. Pinned PR #83 is one commit ahead, zero behind; 29 files, 242 additions and 242 deletions. These are comparison observations, not a new independent audit of the already accepted correction implementations.

## 3. Historical-to-current accounting

The approved historical scope is Batch C only: `1,377 − 517 Naana − 251 Liza = 609`. Across all historical ready batches: `1,421 − 7 (A) − 37 (B) − 517 (C1) − 251 (C2) = 609`. Liza is pending, not applied to master, but expressly excluded from Worker C scope. Do not subtract it twice. Do not include the nine supplemental Liza Veda cross-references as extra replacements. All counts below are occurrences, not files or physical lines.

| Group | Character | Historical count | READY | PROVENANCE_MISSING (aggregate) |
|---|---|---:|---:|---:|
| G1 | Wurm | 209 | 0 | 209 |
| G2 | Nephi Nela | 169 | 0 | 169 |
| G3 | Riri | 65 | 0 | 65 |
| G3 | Ho-oh | 56 | 0 | 56 |
| G4 | Kuuka | 36 | 0 | 36 |
| G4 | Kyaru | 26 | 0 | 26 |
| G4 | Quria | 13 | 0 | 13 |
| G4 | Ryuuji | 13 | 0 | 13 |
| G4 | Illya | 10 | 0 | 10 |
| G4 | Lului | 7 | 0 | 7 |
| G4 | Kyouka | 3 | 0 | 3 |
| G4 | Kanon | 2 | 0 | 2 |
| **Total** | | **609** | **0** | **609** |

`ALREADY_APPLIED`, `STALE`, `CONFLICT`, `POLICY_AMBIGUOUS`: 0 assigned at candidate-ID level, not verified to be absent. No individual candidate can be declared READY or any other substantive reconciliation status without its historical record. The 609 unresolved records are the entire deferred queue; the overlap subsets below are included in that total, not additional candidates.

### Previously accepted correction boundaries (do not reopen)

- PR #80: merged; seven primary display-name replacements across two files, outside Batch C.
- PR #81: merged; 37 story/event-title replacements across three files, outside Batch C. `Title.txt:489` (Nefi-Nera → Nephi Nela) is not part of the remaining 169 narrative candidates.
- PR #82: merged; 517 Naana replacements, 487 distinct lines, 50 files, accepted H-01 closure. Preserve all accepted changes and its deferred/protected records.
- PR #83: open, 251 Liza replacements on 242 lines across 29 files, excluded from this work. Its report explicitly preserves the five future Batch C shared lines. No merge authority.

## 4. File, line and span overlap evidence

All shortened paths in this section are relative to `src/BepInEx/Translation/en/Text/`. Lines are 1-based. These are overlap observations, not candidate allowlists. The exact candidate-ID membership of the pool must be confirmed from the original ledger.

### 4.1 PR #83 — five known shared lines, directly verified

For each of these five records, pinned historical and master line text match, and pinned PR #83 changes only the separate Lisa span to Liza. The remaining target name is present once in each record. Quria is already canonical where it appears at AlshatTemptationPart2 L209 and LittleGuidanceSecondHalf L308; do not change it. The five rows are not inherently dependent at the replacement-span level; they do need same-record integration handling. Full-record guards must permit the exact approved Liza transformation, not arbitrary edits.

| Path | Line | Group / observed → canonical | PR #83 span | Relationship |
|---|---:|---|---|---|
| Event/102/ToBeConnectedEventStory.txt | 551 | G1 Wyrm → Wurm | Lisa → Liza | Same line, disjoint |
| Event/102/ToBeConnectedEventStory.txt | 554 | G1 Wyrm → Wurm | Lisa → Liza | Same line, disjoint |
| Story/3_/Arc 3 Chapter 14/AlshatTemptationPart2.txt | 209 | G1 Wyrm → Wurm | Lisa → Liza | Same line, disjoint |
| Story/3_/LittleGuidanceSecondHalf.txt | 308 | G1 Wyrm → Wurm | Lisa → Liza | Same line, disjoint |
| Story/3_/LittleGuidanceSecondHalf.txt | 316 | G2 Nephy Nella → Nephi Nela | Lisa → Liza | Same line, disjoint |

Pinned blob IDs retrieved from GitHub (not independently recomputed from raw local bytes):

| File | Historical blob | Master blob | PR #83 blob |
|---|---|---|---|
| ToBeConnectedEventStory.txt | `80113cea066ca7a5548e3af7e77de5be93a9857e` | `80113cea066ca7a5548e3af7e77de5be93a9857e` | `75c77cb2cd629b5724066538c0add494edbe20e4` |
| AlshatTemptationPart2.txt | `ba7de1184154df090e338a693340705686afd0ef` | `ba7de1184154df090e338a693340705686afd0ef` | `bb4c029d2042f51e545b81f65621fd96beb5e119` |
| LittleGuidanceSecondHalf.txt | `2827d7108b7c50d628ee182892c1be411d41055f` | `34cfda9ac20457fffb2eeb6d03d5f36bf210e3be` | `b2a5697ce01154a06ba84e707540f21c25e92be6` |

The companion JSON includes full master and PR #83 text for these five records, plus explicitly labelled observed target intervals. No historical ID is invented and no record is executable.

### 4.2 PR #82 — historical-to-master same-line overlap leads

A targeted examination of the already accepted PR #82 changed lines (not the corpus) found the following nine retained spellings: 1 Riri and 8 Ho-oh. The initial returned per-file patches covered only 385/487 changed lines. The missing 102 changed lines were in `Event/92/GreatDetectiveofPurgatory.txt`; full-file comparison at the pinned before/after refs recovered the missing changed-line coverage. For the six other lines, pinned historical and master record retrieval confirms separate Nana → Naana edits with the old target spelling unchanged. Audit 01-E §5 specifically lists the Hoou row at Episode 11 L325 as READY_FOR_APPROVAL, though its original ID remains unavailable. Membership of the other eight leads in the 609 remains unverified.

| Path | Line | Observed target | Prior edit | Relationship / caveat |
|---|---:|---|---|---|
| Story/3_/Arc 3 Chapter 6/Episode 5 - A Heated Battle in Boiling Water!.txt | 1 | Lili | Nana → Naana | Same line, disjoint |
| Story/3_/Arc 3 Chapter 9/Episode 11.txt | 325 | Hoou | Nana → Naana | Same line, disjoint; explicitly listed supplemental row |
| Story/Character/Naana/NaanaSum.txt | 2 | Houou | Nana → Naana | Same line, disjoint |
| Story/Character/Naana/NanaBonds.txt | 184 | Ho-ou | Nana → Naana | Same line, disjoint |
| Story/Character/Naana/NanaBonds.txt | 186 | Ho-ou | Nana → Naana | Same line, disjoint |
| Story/Tower of Luna/DragonsRisingToL.txt | 42 | Ho-ou | Nana → Naana | Same line, disjoint |
| Event/92/GreatDetectiveofPurgatory.txt | 682* | Ho-ou | Nana → Naana | Same record, disjoint; locator discrepancy |
| Event/92/GreatDetectiveofPurgatory.txt | 974* | Ho-ou | Nana → Naana | Same record, disjoint; locator discrepancy |
| Event/92/GreatDetectiveofPurgatory.txt | 1179* | Ho-ou | Nana → Naana | Same record, disjoint; locator discrepancy |

*The three GreatDetective line numbers are indices from full connector text split on LF, not certified physical-line locators. A ranged connector read returned inconsistent text for those same indices. Repeated full reads at historical/master refs returned the same matching records and reported blob IDs `d65476c2935dc18b5b43e97f6eb46fa8ee670e10` / `a770707f69fcd1f4060db8700b2e5a01bef8572b`. Resolve with raw Git bytes locally before any executable locator is issued. The three exact observed master records are `カスミ・ナーナ・ホウオウ=Kasumi Naana Ho-ou`, `ナーナ・アラクネ・ホウオウ=Naana Arachne Ho-ou`, `ナーナ・ホウオウ・アラクネ=Naana Ho-ou Arachne`.*

This spelling-lead check is intentionally not an eligibility scan: matches can include excluded cases, and nonstandard spellings or parsing edge cases require ledger membership rather than heuristic inference. No zero-conflict guarantee is made for the full 609.

### 4.3 Shared files between completed correction set and pending PR #83

The historical-to-master changed-file set and master-to-PR83 changed-file set intersect in six files:

- `Story/3_/Arc 3 Chapter 13/A3Ch13Chapters1-3Substory.txt`
- `Story/3_/Arc 3 Chapter 13/FallingIntoAVisionCh4toSubL.txt`
- `Story/3_/LittleGuidanceSecondHalf.txt`
- `Story/Seasonal/202608 5th Raid/EndVisionBossesOpening (1).txt`
- `Story/Seasonal/202608 5th Raid/EndVisionBossesOpening.txt`
- `Story/Seasonal/202608 5th Raid/EndVisionCharacterDialogue.txt`

These are file intersections of previous work, not an assertion that any remaining batch changes every file. PR #78 also identifies a near-duplicate policy question for the two EndVision files. Preserve both paths and their historical candidate IDs separately; defer affected ledger records if policy authorization does not resolve whether both should be edited. Existing RHS-delimiter hygiene is outside scope.

### 4.4 Remaining-group overlap matrix

`U` = unknown (missing original record sets). `5L` and `9L` are observed shared lines as itemized above, not totals of shared files or certified candidate conflicts.

| Workstream | G1 | G2 | G3 | G4 | Merged Naana | Pending Liza |
|---|---|---|---|---|---|---|
| G1 Wurm | — | U | U | U | U | 4 known shared lines, disjoint spans |
| G2 Nephi Nela | U | — | U | U | U | 1 known shared line, disjoint spans |
| G3 Riri / Ho-oh | U | U | — | U | 9 observed shared-line leads, disjoint name spans | U |
| G4 other eight | U | U | U | — | U | U |

A file overlap is not a replacement conflict. Same-line independent spans may be mechanically co-applied from immutable coordinates, but Git line-based merging may conflict. True dependency means overlapping spans, ambiguous occurrence alignment, policy dependence, or an unapproved change that prevents exact record reconstruction. Unknown is not zero. An exact all-group file/line/span matrix is blocked.

## 5. Batch definitions and expected counts

The initial grouping remains provisional. No independent executable partition can be certified without the full 609 rows. Do not distribute these counts as authorized replacements.

| Provisional batch | Historical maximum | Certified executable now | Deferred for missing provenance |
|---|---:|---:|---:|
| G1 Wurm | 209 | 0 | 209 |
| G2 Nephi Nela | 169 | 0 | 169 |
| G3 Riri and Ho-oh | 121 | 0 | 121 |
| G4 other eight | 110 | 0 | 110 |
| Total | 609 | 0 | 609 |

If the actual ledger shows cross-group shared files, a group is not automatically blocked. Build file/line/span indexes and a dependency graph over candidate IDs. For the easiest parallel integration, give each shared file one owner where practical (move the relevant candidate IDs, not whole characters, and preserve counts). Alternatively, use span-aware deterministic integration for disjoint same-file/same-line edits. Do not silently split same-span duplicates or dependent records into independent PRs. Separate truly conflicting spans into a deferred queue with the exact conflicting IDs and reason. An executable count is derived from the final READY records, never from these historical maxima.

## 6. Blocker and exact local recovery input

The following exact files are documented in PR #78 §2. Retrieve them from the existing local output directory, **not by rescanning the corpus**. Verify their actual bytes against the published hashes before reading or adapting their schemas.

Directory: `C:\[Gacha]\priconne-audit-01e-report\`

| File | Documented size/count | Required SHA-256 |
|---|---|---|
| `reviewed_findings.jsonl` | 1,572 lines; 1,424,053 bytes | `b07309b0b490a62ef6c73db79057b6149f5349b4212956dc962a8cc3f091a8b6` |
| `supplemental_findings.jsonl` | 91 lines; 82,504 bytes | `929f4a6ea462f89700eb6c8e91185f9d6723c25f5449202caf45bd27d6369a23` |
| `proposed_batches.json` | 1,696,300 bytes | `b9d65ba0e18bc5f2c33442f2467c9d4e8872a71e248e0d64c5dc7dbb208fc7b1` |
| `triage_summary.json` | 2,414 bytes | `cfcb4bde37a6950d61f80b2c1f9e0cf4230e9815b8ee3fb86578d584b3ae8366` |

These are published checksums, **not locally verified here**. The first three are necessary to reconcile original and supplemental row-level membership with Batch C; the summary is a useful integrity cross-check. If available, the accepted PR #82 `expected_517_allowlist.jsonl` and PR #83 `approved_execution_manifest.jsonl` may be used as overlap indexes, not as reasons to repeat their audits. The PR #83 report records the latter's SHA-256 as `521cd5d02fb5f43e253c5eb483ec329d774b0d80842e89162c9cf1c9b5285302`.

Local verification example (PowerShell; read-only, literal path protects brackets):

```powershell
$root = 'C:\[Gacha]\priconne-audit-01e-report'
$names = 'reviewed_findings.jsonl','supplemental_findings.jsonl','proposed_batches.json','triage_summary.json'
foreach ($name in $names) {
    Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $root $name)
}
```

Do not transfer the user's whole worktree or production translations into new PRs. A local worker can read these files in place and return only the required report and external JSONL manifests. Alternatively supply the four files as an external evidence archive to a remote worker with access to the pinned blobs.

## 7. Exact continuation procedure (read-only; no new corpus audit)

1. Verify the above ledger hashes and inspect their actual schemas. Join reviewed and supplemental records with the existing proposed Batch C manifest. Select exactly the 12 named categories, `READY_FOR_APPROVAL` only; verify original IDs are unique and category totals equal §3. Exclude Batch A/B, Naana, Liza and all manual/policy/metadata/protected/blocked items. Do not manufacture new IDs or reconstruct missing ledger membership from spelling search.
2. Read only the historical and current Git blobs for the ledger's distinct file paths (`git cat-file blob <commit>:<path>` or equivalent). Verify blob IDs, JP keys, physical record bytes and historical RHS spans using the ledger's actual offset units. Keep literal `\\n` sequences distinct from physical newlines; avoid checkout/CRLF transformations. No worktree checkout is required.
3. Map historical spans to master. Unchanged blob: direct validation. Changed blob: reconstruct the exact corresponding record using unchanged Japanese key, original record/anchors, unique occurrence identity and trusted accepted edits. Do not apply raw historical offsets after a length-changing Naana replacement. If a mapping is not uniquely attributable, assign `CONFLICT` or `STALE` as appropriate. Check `ALREADY_APPLIED` only when the actual intended span is uniquely proven already canonical.
4. Check pending PR #83 at its pinned head. Use exact changed spans; the five known same-line overlaps must resolve as disjoint if ledger data agrees. A future baseline incorporating Liza must have regenerated expected record and span guards or an explicitly allowed alternative state. Do not silently mark these five as conflicts just because the line differs.
5. Build indexes by path, physical record identity and half-open UTF-8 byte span. Compare all candidate intervals sharing a record. Equal or intersecting intervals require deduplication evidence or deferral; adjacency is not overlap. Reconcile policy ambiguities without inventing replacement policy. Preserve every original ID with one explicit status.
6. Emit one JSONL disposition per original historical candidate and one JSONL file per independent READY batch. Require `609 = READY + ALREADY_APPLIED + STALE + CONFLICT + POLICY_AMBIGUOUS + PROVENANCE_MISSING`. Validate that READY IDs equal the union of batch IDs, without duplicates. Derive line/file/span intersection matrices and expected replacement counts from these files.
7. Dry-run only in memory or a disposable isolated environment, with original blob bytes immutable. For each file, verify expected record/spans; apply READY spans in descending byte-offset order, reconstruct forward and reverse, and compare all bytes outside the authorized intervals. Verify exact occurrence count, JP keys, non-target bytes, BOM, line endings, final newline, and modes. Keep protected cases and the malformed UTF-8 hygiene task outside scope. Output evidence, not translation modifications or commits.

## 8. Required executable record contract (schema only; no executable rows)

The following is a contract, not an allowlist or actual candidate. Use actual original ledger field names only after schema inspection. The final normalized schema must retain provenance and explicitly state offset units.

```json
{
  "candidate_id": "<original ledger ID>",
  "status": "READY",
  "historical_ledger": {
    "filename": "<reviewed_findings.jsonl or supplemental_findings.jsonl>",
    "sha256": "<verified digest>",
    "audit_report_commit": "256bbf2e17eb08eb5316a0cbdce3870a1bc8cfb7",
    "translation_baseline_commit": "ecc69062ca9e1431f699cbdc4b51326fe12a5153",
    "blob_sha": "<historical blob SHA>"
  },
  "category": "<canonical name>",
  "path": "<exact repository-relative path>",
  "baseline_commit": "9cfbb58886d76bad4371db5791b44ee0f202b1ba",
  "baseline_blob_sha": "<verified master blob SHA>",
  "locator": {
    "physical_line_1based": "<integer>",
    "exact_japanese_key": "<unchanged key>",
    "record_occurrence_1based": "<integer>",
    "expected_record_base64": "<exact record bytes excluding separately recorded EOL>",
    "record_sha256": "<digest>",
    "rhs_span_start_byte_0based": "<integer>",
    "rhs_span_end_byte_exclusive": "<integer>",
    "left_right_context": "<exact anchors; sufficient for unique relocation>"
  },
  "expected_original": "<exact old span>",
  "replacement": "<exact approved span>",
  "overlap": {
    "shared_file_ids": [],
    "shared_line_ids": [],
    "conflicting_span_ids": [],
    "dependency_ids": [],
    "approved_alternative_record_states": []
  }
}
```

Implementation precondition: fast path requires exact baseline blob plus record/span verification. A later blob mismatch alone is not a conflict. Re-read target bytes, relocate only via exact unique record/JP key/anchors, and require exact expected span and record or a specifically authorized, byte-verified alternative state. An unchanged uniquely identified target record in an otherwise changed file may pass. A changed record with a disjoint, approved edit may pass after reconstructing the precise new record and remapping span coordinates. Unapproved surrounding changes or ambiguous duplicate records fail closed. Do not use global search, fuzzy matching, stale absolute offsets, or a blob hash as the sole conflict test.

## 9. Recommended integration order

1. Resolve the one shared evidence blocker using the local original ledger files. Assign local preparation as read-only, not implementation or new corpus audit.
2. Complete reconciliation against the pinned master and PR #83, producing the 609-row disposition and graph. Split independent work according to actual file/record/span ownership and return exact counts.
3. Let the Project Owner separately determine PR #83's integration. If it merges first, regenerate affected record guards on the new master before authorizing remaining batches. If it is still pending, independent batches can be prepared from pinned master but same-line Liza cases require coordinated integration; avoid using a speculative PR #83 head as master.
4. After the exact allowlists are authorized, dispatch all independent batches in parallel. Prefer integration order that minimizes shared-file rework; serialize only actual dependencies. Where needed, integrate the union of disjoint spans deterministically and verify byte reconstruction; do not resolve a same-line Git conflict by discarding either worker's change.
5. Hold truly dependent/policy-ambiguous records separately, each by original ID and precise reason. No automatic merge.

## 10. Integrity and unresolved limitations

No translation modifications, commits, pushes, merges, branch modifications, worktree creation, or destructive operations were performed. Local Windows workspace integrity cannot be independently measured from this session, but it was not accessed or mutated. No corpus scan was restarted and no accepted Naana/Liza/A/B implementation was repeated. The limited spelling comparison was restricted to previously changed lines for overlap discovery. The full ledger is required to finish candidate-level accounting, locate all inter-group overlaps, compute exact batch counts and validate executable preconditions. The connector line-index discrepancy on GreatDetective must also be resolved locally.

**Completion gate: NOT MET.** This report documents actual verified evidence and an actionable unblock, not completion of the 609-record reconciliation. Companion `REMAINING-CORRECTIONS-EVIDENCE.json` contains non-executable aggregate counts and shared-line observations; its `executable_batches` array is empty by design. Do not use it as implementation authority.
