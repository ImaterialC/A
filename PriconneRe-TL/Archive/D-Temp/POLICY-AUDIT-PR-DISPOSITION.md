# POLICY-AUDIT-PR-DISPOSITION

**Worker B → Priconne Project Lead**  
**Repository:** [ImaterialC/PriconneRe-TL](https://github.com/ImaterialC/PriconneRe-TL)  
**Investigation:** 2026-12-15 (Asia/Jakarta)  
**Verdict:** 11 READY FOR INTEGRATION; 1 TARGETED FIX REQUIRED. No closure, consolidation or new glossary ballot is warranted by the evidence inspected. READY is a recommendation to the Lead for ordinary review/approval, **not permission to auto-merge**.

## 1. Executive handover

Preserve the separate policy ballots and the historical A–E audit trail. They are not redundant patches: they add distinct files, have different evidentiary functions, and reference one another. Later evidence supersedes earlier *conclusions or pending statuses* in specific places, not the historical records themselves. There is no reason to rerun a historical scan or reopen an approved glossary decision for this integration.

One PR requires a focused documentation repair: **#78** misattributes three ballot references and describes a repair followed by a rerun of an immutable historical baseline as if that could clear the historical UTF-8 failure. Its unresolved-policy section also needs an explicit later Ballot F cross-reference to avoid presenting resolved authority questions as current decisions. Keep the original triage statistics and the separate correction-authorization gates intact.

The strongest integration route is to retain the original commit ancestry where practical (the scanner and audit documents cite exact SHA pins), integrate independent documents in parallel review lanes, and sequence dependent records afterward. No repository mutations were made by this worker.

## 2. Verified references and inspection scope

- Historical base **B**: [`ecc69062ca9e1431f699cbdc4b51326fe12a5153`](https://github.com/ImaterialC/PriconneRe-TL/commit/ecc69062ca9e1431f699cbdc4b51326fe12a5153).
- Current master **M**: [`9cfbb58886d76bad4371db5791b44ee0f202b1ba`](https://github.com/ImaterialC/PriconneRe-TL/commit/9cfbb58886d76bad4371db5791b44ee0f202b1ba). A GitHub compare of this SHA to the `master` ref returned `identical` (0 ahead, 0 behind, 0 files).
- [B → M comparison](https://github.com/ImaterialC/PriconneRe-TL/compare/ecc69062ca9e1431f699cbdc4b51326fe12a5153...9cfbb58886d76bad4371db5791b44ee0f202b1ba): `ahead`, six commits, zero behind, 55 changed paths, all under `src/`; no documentation/tooling paths reported. This establishes separation of the historical documentation additions from intervening source changes; it does not certify current correction candidates.
- GitHub PR metadata, per-file PR patches, discussion timelines, and comparisons of M to each pinned head were retrieved for all 12 assigned PRs. All 12 head SHAs and branch names matched the assignment; all 12 are open, unmerged drafts targeting `master`, with reported `mergeable=true`. All PR metadata reported B as base SHA. The discussion endpoint returned zero comments for each PR; this is not independent evidence of maintainer approval, and does not negate approvals recorded in the policy documents.
- The current-M-to-head comparisons all returned `diverged` with B as merge base and six commits behind M. Each head adds only the paths listed below; zero deletions. No comparison returned a size warning. Across the assigned PRs there are 14 distinct added paths (11 one-file PRs plus the three-file #76).
- The PRs explicitly prohibit automatic merging. The approval authority cited in the glossary documents and PR descriptions is recorded historical authority; the original conversation/approval transcripts were not independently recovered in this worker session. In particular, #70 explicitly discloses reconstructed provenance.

| PR | Verified branch | Verified head SHA | Ahead of B | Added lines |
|---|---|---|---:|---:|
| [#68](https://github.com/ImaterialC/PriconneRe-TL/pull/68) | `docs/glossary-ballot-c` | `64b3ad233e7d6b96f7eab083fba6446320b0c67c` | 1 | 46 |
| [#69](https://github.com/ImaterialC/PriconneRe-TL/pull/69) | `docs/glossary-kishi-audit` | `7ddc8c101637bbc43595ee4855f0cf5ffbd9007c` | 2 | 81 |
| [#70](https://github.com/ImaterialC/PriconneRe-TL/pull/70) | `docs/glossary-character-names` | `7045284068da7aa8f29987cdcafa8eddab2b7904` | 1 | 51 |
| [#71](https://github.com/ImaterialC/PriconneRe-TL/pull/71) | `docs/glossary-ballot-a` | `1954a3d01b2932f50a65082314b27ab0759acbc0` | 1 | 28 |
| [#72](https://github.com/ImaterialC/PriconneRe-TL/pull/72) | `docs/glossary-ballot-b` | `27923bc52bba888b6a8c24fd78283701fe1bc541` | 1 | 25 |
| [#73](https://github.com/ImaterialC/PriconneRe-TL/pull/73) | `docs/glossary-ballot-e` | `4c79bd547a0741ed3aac56ae4d141f94652eb918` | 2 | 43 |
| [#74](https://github.com/ImaterialC/PriconneRe-TL/pull/74) | `docs/audit-01-character-names` | `9087a405b70fc2f512430adc2bd08ae62374c4cd` | 1 | 91 |
| [#75](https://github.com/ImaterialC/PriconneRe-TL/pull/75) | `docs/audit-01-character-names-b` | `207b395bf4a68e2fc113b51c1b429b3705d8a76f` | 1 | 108 |
| [#76](https://github.com/ImaterialC/PriconneRe-TL/pull/76) | `tools/audit-character-names-readonly` | `05eb6074f647545bbf39d46038436c59ca71a388` | 2 | 401 (38+247+116) |
| [#77](https://github.com/ImaterialC/PriconneRe-TL/pull/77) | `docs/audit-01-character-names-d` | `958e2d1a349a058d6927daef045e610be387c278` | 2 | 353 |
| [#78](https://github.com/ImaterialC/PriconneRe-TL/pull/78) | `docs/audit-01-character-names-e` | `256bbf2e17eb08eb5316a0cbdce3870a1bc8cfb7` | 1 | 200 |
| [#79](https://github.com/ImaterialC/PriconneRe-TL/pull/79) | `docs/glossary-ballot-f` | `4af262f4eebd67aee14e2514442676e01814815d` | 1 | 35 |

For every PR, the `/pull/<number>/files` page and the compare URL `https://github.com/ImaterialC/PriconneRe-TL/compare/<M>...<verified-head>` are direct evidence locators. The matrix uses the added-file contents at these verified heads, not assumptions based on branch names alone.

## 3. Disposition matrix (exactly one disposition per assigned PR)

`G = docs/glossary/`; `A = docs/audits/`. Dependencies below are semantic/provenance dependencies, not Git commit ancestry between PRs. READY still requires the normal draft review, checks, and explicit merge authorization; a later wave may be ready for integration while waiting on its predecessors.

| PR | Disposition | Type and exact changed paths | Evidence / reason and next action |
|---|---|---|---|
| #68 | READY FOR INTEGRATION | Binding policy C; `G/VOLUME_II_BALLOT_C.md` | Records all 18 approved mappings. Retains targeted counts, two distinct Lou-chan identities and contextual guardrails. E subsequently resolves some discoveries, not Ballot C's approved rows. Retain the historical discovery list; interpret later policy through #73. |
| #69 | READY FOR INTEGRATION | Binding policy D + advisory regex audit; `G/VOLUME_II_KISHI_AUDIT.md` | All 14 D decisions approved, including separate Satsuki and Gold Ship contexts for Little-Kishi; earlier A choices retained. Regex examples demonstrate defects and are explicitly audit-only, including unrelated damage-percentage pattern. Do not deploy them. Integrate after #71; later #73 resolves selected discovery rows. |
| #70 | READY FOR INTEGRATION | Foundational Volume I policy; `G/VOLUME_I_CHARACTER_NAMES.md` | 22 explicit JP mapping rows (including two source forms for Kuuka), default Global/collab naming, real-world order and macron rules, distinct identity/source-scope protection. Kuuka Tomi is explicitly tentative at this point, and historical approval transcript provenance is disclosed. #79 provides the later explicit decision; do not rewrite the policy bytes cited by #76/#77. |
| #71 | READY FOR INTEGRATION | Binding policy A; `G/VOLUME_II_BALLOT_A.md` | 12 approved protagonist nicknames; preserves A2 literal vs A3 paired methodology and distinction between Kishi-san and Naito-san. Independent root policy slice; prerequisite for #69. |
| #72 | READY FOR INTEGRATION | Binding policy B; `G/VOLUME_II_BALLOT_B.md` | Nine approved mappings plus honorific policy. Examples refer to separate ballots (Kishi-dono-san in D, Yuni-chan-senpai in C) without contradicting them. No new decision required; identity-pending mascot is a contextual audit limitation, not a spelling approval gap. |
| #73 | READY FOR INTEGRATION | Binding policy E; `G/VOLUME_II_BALLOT_E.md` | 14 approved residual mappings; Nella-chan explicitly distinct from Nephi Nela. Resolves C/D discovery entries, preserves contextual target distinctions and incomplete census status. Integrate after C and D; no historical count changes. |
| #74 | READY FOR INTEGRATION | Historical audit 01-A; `A/AUDIT_01_CHARACTER_NAMES_A.md` | Partial 11/1,829 files, 141 candidate occurrences, separate alias and policy-derived queues. Exact positions and methodology are unique historical evidence. Later #77 reconciles the partial sample and is not a reason to delete this record. Integrate after #70. |
| #75 | READY FOR INTEGRATION | Historical audit 01-B; `A/AUDIT_01_CHARACTER_NAMES_B.md` | 24 additional files, 93 raw matches minus three exclusions = 90 retained, cumulative 35 files. Explicitly protects Nella-chan via #73. #77 explains the newly counted Clia variant; retain both counts and methods. Integrate after #74 and #73. |
| #76 | READY FOR INTEGRATION | Executable read-only historical scanner 01-C; `A/AUDIT_01_CHARACTER_NAMES_C.md`, `tools/audit/scan_character_names.py`, `tools/audit/test_scan_character_names.py` | Pins B and #70 policy, reads committed Git blobs, requires external new output directory, no replacement command, no CI changes. Seven fixture tests reported (not rerun here). Detector limitations are explicit and later documented in #77/#78. Preserve as historical reproducibility tooling, not a production correction engine or Ballot F-complete detector. Integrate after #75. |
| #77 | READY FOR INTEGRATION | Historical execution checkpoint 01-D; `A/AUDIT_01_CHARACTER_NAMES_D.md` | Reports 1,828/1,829 Text files and 1/1 alias file decoded, exit 2; 1,572 finding rows; 1,289 selected variants; explicitly imperfect coverage. Current pinned head incorporates the 81-category-count and summary SHA repair cited by #78. Later triage refines its false-positive counts; preserve the original findings. Integrate after #76. |
| #78 | TARGETED FIX REQUIRED | Historical triage checkpoint + previously proposed correction batches 01-E; `A/AUDIT_01_CHARACTER_NAMES_E.md` | Wrong PR-to-ballot references in policy-basis line; §9.4 conflates repairing a later revision with rerunning immutable B; §9.1–2 need a later-resolution note to prevent duplicate policy ballots. Preserve 1,572 original + 91 supplemental items, 1,421 historically staged replacements and all correction gates. Apply only the documentation repairs in §6 on the separately authorized repair branch; do not edit the existing PR branch. |
| #79 | READY FOR INTEGRATION | Binding Volume I Ballot F supplement; `G/VOLUME_I_BALLOT_F.md` | Nine explicit maintainer decisions: eight source/name mappings and the naming rule. Resolves prior policy ambiguities, including Kuuka Tomi, Nana vs Naana, Nephi short-name scope, and Liza Veda. Explicitly retains historical scanner policy, individual context checks and correction approval gate. Integrate after #70, #73 and historical audit evidence #77/#78 (or preserved equivalent record). |

**Totals:** 11 READY FOR INTEGRATION; 1 TARGETED FIX REQUIRED; 0 SUPERSEDED — RECOMMEND CLOSURE; 0 CONSOLIDATE; 0 OWNER DECISION REQUIRED. The disposition categories are exclusive. Owner approval of integration/repair remains a separate governance gate for all PRs, not a new substantive policy decision.

## 4. Dependency and conflict map

### 4.1 Git/path-level result

Every assigned PR adds distinct paths; the 55 master-side changed paths are under `src/`. The three-file #76 is also disjoint from all other assigned PRs. Thus no add/add, modify/modify, rename or delete collision is identified at the examined pins. This conclusion is from GitHub compare and PR patch path evidence, not an executed cumulative Git merge. No need to consolidate branches to resolve textual conflicts. All 12 are historically divergent by the same six master commits; that alone is not a conflict.

### 4.2 Semantic/provenance edges

| Predecessor → dependent | Reason |
|---|---|
| #71 → #69 | D repeats A's Kishi-san/Kishi-kun/Naito-san as existing authority. |
| #68, #69 → #73 | E resolves residual discoveries from C and D. |
| #70 → #74 → #75 → #76 → #77 | Volume I policy, partial samples, executable detector, then recorded run. |
| #73 → #75 | B audit expressly references Nella-chan exception in E. |
| #68, #69, #70, #71, #72, #73, #74, #75, #76, #77 → #78 | Triage cites the glossary and all prior audit stages. Correct the misidentified references. |
| #70, #73, #77, #78 → #79 | F supplements Volume I and uses D/E evidence while retaining E's Nella-chan exception. |

#72 cites examples from C/D in its honorific discussion but does not rely on their content for its nine approved rows. Treat this as a soft cross-reference, not a hard dependency (no cyclic A/B/C/D chain). #68 calls other ballots separate slices; no import or Git dependency. #74/#75 are subsumed in *coverage*, but not superseded as audit artifacts. #76 is not superseded by execution reports: those are evidence produced by the tool, not a replacement tool.

### 4.3 Actual overlapping policy and evidence, without reopening decisions

- **C/D → E:** #68 lists Chierun, Golden Gale, Steel Saint, Living Storm, Leviathan of the Water Current, Zozominonno-kun and Lou-chan-san among discoveries; #73 explicitly approves them in their stated contexts. #69 lists Mone, Mone-chan, Nella-chan, Ho-chan, Na-chan, A-chan and Grandpa Popo as discoveries; #73 approves those forms. Unapproved discoveries not covered by E remain unapproved. Preserve C/D's earlier statements as historical; E governs the later approved decisions. No need to edit the sampled counts or imply the entire nickname census is complete.
- **A → D:** #69's canonical register repeats A's three Kishi/Naito forms consistently; D's elongated and speaker-specific forms are additional. No duplicate independent approval is needed. The legacy regex recommendations remain non-executable policy evidence.
- **Volume I → F:** #70's Kuuka Tomi is policy-derived rather than explicitly approved; #79 explicitly approves it. F also differentiates `斜` = Nana from `ナーナ` = Naana, `角野斜` = Nana Kadono, `莉々` = Riri, `ネフィ` = Nephi (no expansion), `ビカラ` = Vikala, `シェフィ` = Sheffy, and `リーザ・ヴェーダ` = Liza Veda distinct from Liza Freyja. These are binding later rules, not permission to change the pinned Volume I input or execute replacements. F retains #73's Nella-chan exception.
- **01-A/B → 01-D:** #77 §11 reconciles 141 A candidates and 90 retained B candidates with D's 141 and 91 on the same file sets. The additional Clia-chan occurrence was a previously uncounted B lead; the detector vocabulary changes the count, not the historical sample. Do not alter 231 to 232 in A/B or C's dated pre-run narrative.
- **01-D → 01-E:** D reports 134 false positives within selected variants (1,155 remaining); E identifies one additional ordinary `Clear` false positive, yielding 135 (1,154 remaining), plus three explicitly protected records. These are sequential triage states, not inconsistent master totals. E reports nine Liza Veda cross-references to existing Lisa spans, which must not become nine additional replacements. F provides naming authority, not a new ledger reconciliation.
- **Historical tool vs latest policy:** #76 deliberately parses the frozen #70 policy and includes limited variant patterns; #77 and #78 record false negatives and contextual false positives. F explicitly says it does not change that detector input. Do not silently update #76's default policy or claim it detects all approved names. Any successor scanner would be a separate, authorized future task.

## 5. Exact recommended integration sequence

The order below is chosen to make the documentation history navigable and preserve reproducibility. Review/check preparation can run concurrently across lanes. Actual merge operations are serialized against the moving master and must use the repository's required approval/check gates. No merge is authorized or performed by this report.

| Wave | Parallelizable group | Serial integration order within wave | Entry gate |
|---|---|---|---|
| 1 | #70, #71, #68, #72 | **70 → 71 → 68 → 72** | Reconfirm pins and current master; independent foundational policy records. |
| 2 | #69, #74 | **69 → 74** | #71 and #70 respectively landed. |
| 3 | #73 | **73** | C/D landed; resolves their dated discovery statuses. |
| 4 | #75 | **75** | #74 and #73 landed. |
| 5 | #76 | **76** | #75 landed; run only normal required tests/checks for tooling. No historical corpus rerun. |
| 6 | #77 | **77** | #76 landed with original pinned references accessible. |
| 7 | #78 repair preparation and #79 review can proceed concurrently with earlier waves | **78 repaired equivalent** | §6 changes approved and reviewed; preserve the original #78 head as provenance. All cited predecessors landed. |
| 8 | #79 | **79** | #78's historical record preserved; no new correction or scan authority granted. |

**Canonical serial sequence:** `70, 71, 68, 72, 69, 74, 73, 75, 76, 77, repaired-78, 79`.

**Alternative scheduling (no need to idle):** #74 can be integrated as soon as #70 is landed, independent of the nickname lane. #69 can land as soon as #71 is landed. Review all independent PRs in Wave 1 simultaneously; prepare #78 repair and review #79 now, even though their integration slots are later. If #78 repair approval is delayed, #79's already-approved policy can be recorded independently after #70/#73/#77 if the Lead explicitly accepts its references to the still-open historical #78; this is an ordering exception, not a policy change.

**Merge strategy recommendation:** preserve original head commits using merge commits if repository policy permits, especially #70 and #76, because scanner defaults and audit reports name exact commits rather than branch tips. If repository rules require squash/rebase, ensure the cited original commit objects remain fetchable via a retained ref or explicitly approved archival tag/ref before deleting historical branches. Never replace the pinned #70 content in place. For #78, preserve its original head in the repaired branch's ancestry if permitted. For #76, the pinned #70 file must remain readable by `git show <policy_sha>:docs/glossary/VOLUME_I_CHARACTER_NAMES.md` in a normal full clone.

**Lead's pre-merge gates:** (1) verify live PR heads match §2; (2) verify each updated master has not introduced an overlapping `docs/` or `tools/audit/` path; (3) ensure intended predecessor records and SHA references are present/reachable; (4) require ordinary review/readiness and checks, including scanner fixture tests for #76 if required; (5) confirm proposed diff remains limited to the assigned file(s); (6) stop on any changed head or conflict. No auto-merge, master push, unrelated PR operation or translation edit is permitted by this handover.

## 6. Exact targeted documentation repairs

**Authorization:** no specific documentation edit was separately authorized by the Project Owner in the assignment. This section is a proposed patch specification only. No branch, commit or draft PR was created. Do not mutate existing branches. Once explicitly authorized, use the named worker-owned branch `docs/policy-audit-integration-repair`. Prefer base at then-current master after Wave 6; bring in original #78 history without merging into master, then apply the following narrowly scoped repairs in one documentation commit. Open a replacement/repair draft targeting master, linking original #78 and its exact head. The original PR remains open until the Owner/Lead separately decides its final administrative disposition; no closure by Worker B. If merge commits on the repair branch are prohibited, cherry-pick the one #78 commit and preserve its original ref separately.

### R1 — Correct the ballot reference line (#78)

**File:** `docs/audits/AUDIT_01_CHARACTER_NAMES_E.md`, preamble (`Policy basis:`). The original line is demonstrably wrong when compared to the verified branch names and document headings in §2. Replace exactly:

```diff
-Policy basis: PR #70 (`7045284068da7aa8f29987cdcafa8eddab2b7904`), PR #68 (`docs/glossary-ballot-a`), PR #69 (`docs/glossary-kishi-audit`), PR #71 (`docs/glossary-ballot-b`), PR #72 (`docs/glossary-ballot-c`), PR #73 (`docs/glossary-ballot-e`).
+Policy basis at the time of this audit: PR #70 (`7045284068da7aa8f29987cdcafa8eddab2b7904`), PR #71 (`docs/glossary-ballot-a`), PR #72 (`docs/glossary-ballot-b`), PR #68 (`docs/glossary-ballot-c`), PR #69 (`docs/glossary-kishi-audit`), PR #73 (`docs/glossary-ballot-e`).
```

This corrects provenance only. No changes to any policy rows.

### R2 — Preserve historical pending questions but link the approved later decisions (#78)

**File:** same, immediately after `## 9. Unresolved policy questions & remaining blockers`, before numbered item 1. Insert:

```markdown
> **Historical status / subsequent policy resolution:** Items 1–2 below describe the approval questions at the time of Audit 01-E. The approved Volume I Ballot F (PR #79, `4af262f4eebd67aee14e2514442676e01814815d`) subsequently records `莉々 = Riri`, `斜 = Nana`, `角野斜 = Nana Kadono`, `ネフィ = Nephi`, `ビカラ = Vikala`, `シェフィ = Sheffy`, `遠見空花 = Kuuka Tomi`, `リーザ・ヴェーダ = Liza Veda`, and the real-world naming rule. These are policy authority, not individual occurrence verification or correction authorization. Preserve the 45 historical POLICY_PENDING records and review them under the later authority without reopening those spelling decisions. The 20 policy-derived name examples still require individual verification. The nine supplemental Liza Veda overlap references are not nine additional replacement spans. No new current-master counts or correction readiness are asserted here.
```

Keep original questions and counts as historical evidence rather than changing them to current results. Cross-link is safe even if #79 has not yet landed because its verified original PR already exists. Do not insert an assertion that any current correction batch is still entirely pending or already completed.

### R3 — Correct the immutable-baseline rerun instruction (#78)

**File:** same, §9 item 4. Replace exactly:

```diff
-4. **Encoding hygiene blocker:** Repair `98_GnPEvent.txt` byte `4748` before re-running the PR #76 scanner for a `1,829 / 1,829` (`100%`) exit-`0` baseline verification.
+4. **Historical encoding hygiene blocker:** At baseline `ecc69062ca9e1431f699cbdc4b51326fe12a5153`, `98_GnPEvent.txt` failed strict UTF-8 decoding at byte `4748`. That immutable historical result remains exit `2` and 1,828/1,829 Text files scanned. Any separately authorized repair and subsequent verification must target an explicitly pinned later commit (`--ref <verified-later-commit>`), report that revision's actual manifest and exit status, and retain the original Audit 01-D/01-E evidence unchanged. This checkpoint does not assert whether the encoding issue is present on current master.
```

Rationale: #76's scanner explicitly resolves the Git revision and reads its committed blobs; a repair to master or a working tree cannot change B. Do not rerun or perform the hygiene repair as part of this assignment.

### R4 — Optional navigational note, not an integration blocker

An eventual single glossary index may state that Ballot E supersedes C/D's listed discovery statuses and Ballot F supersedes Volume I's tentative Kuuka Tomi interpretation. **Do not** modify frozen historical policy files or create an index as an unsolicited task. Their dated status, explicit approved tables, and #73/#79 decision notes already provide sufficient precedence. This is a low-priority optional maintainability suggestion only; no additional PR is required for this integration.

**Repair acceptance criteria:** new branch changes only `docs/audits/AUDIT_01_CHARACTER_NAMES_E.md` relative to the intended base, preserving #78's original document plus the three exact focused edits; no policy row, historical count, ledger hash, scanner file, translation or unrelated path changed; all PR references agree with §2; no new correction authority implied. Lead may verify the final patch against the original head and then review normally.

## 7. Historical snapshot integrity and outstanding decisions

### 7.1 Facts to preserve, not refresh

| Record | Historical meaning |
|---|---|
| 01-A | 11 complete Text files; 141 targeted candidate occurrences (41 table/title + 100 narrative); distinct 19 policy-derived rows reported. |
| 01-B | 24 additional complete files; 93 raw, 3 excluded, 90 retained; combined A/B coverage 35/1,829. |
| 01-C | Seven fixture tests reported; full corpus not yet run at that checkpoint; 231 retained prior candidates. |
| 01-D | 1,829 Text + one alias blob attempted, 1,828 Text and one alias decoded; exit 2; 1,572 rows; 1,289 selected variant candidates. The corrected category grouping is 1,749 + 81 = 1,830. Original false-positive tally 134. |
| 01-E | 1,572 original reviewed + 91 supplemental records = 1,663 total. 1,421 staged replacements (1,386 original + 35 supplemental); 138 protected, 28 manual, 45 policy-pending, 30 metadata, 1 blocked (these six categories sum to 1,663). A/B/C ready-for-approval counts 7 + 37 + 1,377 = 1,421. 1,353 unique physical lines reported. |
| Ballot F | Nine approved decisions; establishes policy authority, not corpus verification or approval to execute corrections. 44 historical A/B candidates remain a separately scoped authorization gate in this record. |

The original ledger files were not supplied in this environment. #77/#78 document local paths and checksums, and #78's PR body reports independent review of Batches A/B, with additional Batch C sampling/reconciliation required. Do not equate those reports with new verification by Worker B. The master delta has been inspected only at the path/statistics level needed for integration. No claims are made about the currently remaining correction candidates, current hygiene status or current full-corpus coverage.

### 7.2 Minimal Project Owner decisions

For **this integration backlog**, no new glossary spelling vote, scan decision, supersession decision or content consolidation is necessary. The only actionable governance decisions are approval of the proposed R1–R3 documentation repair on the dedicated branch and the repository's explicit normal integration approvals for the draft PRs. The choice of merge strategy/retaining pinned refs is operational; the Lead should apply repository rules rather than ask the Owner to re-adjudicate names.

The following are **separate historical downstream work**, not prerequisites to integrate the documents and not assigned to Worker B: correction authorization/reconciliation; source-context and name-reading verification for the 20 real-world examples; near-duplicate handling of `EndVisionBossesOpening (1).txt`; alias and nonmapping metadata consumer semantics; any encoding hygiene or nickname-census expansion. #78 §9 records these questions as of B. Ballot F resolves the listed spelling/policy authority questions, not every occurrence or the near-duplicate/metadata questions. Do not reopen them in this worker lane or claim they are all still outstanding on M without separate evidence.

## 8. Verification limitations and actions performed

- **Verified:** repository PR metadata/head identity for 12/12; live master identity; per-file patch paths and relevant contents; combined discussion timelines (empty results for all); M-vs-head comparison statistics for 12/12; distinct added paths and no overlap with M's reported changes; targeted cross-reference and policy-precedence findings.
- **Not independently reproduced:** historical local scanner test runs, historical corpus scans, external JSONL ledgers/hashes, owner approval transcripts, branch protection/check outcomes, or a cumulative real Git merge. This worker intentionally did not repeat completed historical audits or inspect/reconcile the remaining correction candidate workload. PR patch inspection focused on integration/provenance and relevant document sections rather than revalidating each historical sample row.
- **Local simulation blocker:** `git ls-remote https://github.com/ImaterialC/PriconneRe-TL.git refs/heads/master` failed in the sandbox with `Could not resolve host: github.com` (exit 128). No local clone or real-object merge simulation was possible. The path-level no-conflict conclusion is therefore a static comparison, not a Git merge test. A local clone holder can run the normal cumulative merge preflight without redoing this investigation.
- **No mutations:** no repository changes, pushes, merge/close actions, PR updates, draft creation, translation changes, correction executions or new policy decisions. No interference with #83, #84 or other workers' reconciliation.
- **Repair commit / draft PR links:** none; no repair was explicitly authorized or executed. Proposed branch name is reserved by the assignment, not asserted to exist.

**Completion:** all 12 assigned PRs have one actionable disposition, verified pins and evidence; dependencies, parallel groups and exact serial order are supplied. The Lead can proceed with the 11 ready records and request only the narrow #78 repair, subject to ordinary merge gates and local preflight. The local simulation limitation does not justify repeating the historical corpus audits.
