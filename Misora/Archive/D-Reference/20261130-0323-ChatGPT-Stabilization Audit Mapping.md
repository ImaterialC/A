## Response:
gpt-6-t-mini

Saya sudah membandingkan blueprint v2.2 dengan ledger kanonis, dokumen governance, dan source yang dipatok. Kesimpulan awalnya: kerangka 4 Wave dan pemisahan 58 `MAP-*` \+ `CQ-01` sudah koheren, tetapi beberapa slice Wave 1 terlalu lebar untuk dijalankan sebagai satu perubahan; selain itu, `MAP-041` memang harus tetap berupa pre-flight probe, bukan otomatis dianggap akar masalah kedua T-03. Saya sedang memeriksa konflik sumber dan cakupan laporan agar pemetaan akhir tidak sekadar mengulang master map.

> **Organizing the audit**
>
> I’m consolidating the repository evidence into the requested report structure: inventory, system map, synthesis, gaps, and examples. I’m also rechecking the Gemini blueprint against the pinned materials so contradictions don’t slip through.
>
> **Auditing the mapping**
>
> I’m consolidating the repository evidence into the requested structure: inventory, system map, synthesis, gaps, and examples. I’m also rechecking the blueprint against the pinned materials so contradictions don’t slip through.
>
> **Auditing source evidence**
>
> I’m separating directly observed source behavior from report-only claims, while checking the mapping for overlap, stale version references, and gaps that still need targeted verification before I finalize the audit.
>
> **Finishing the audit**
>
> I’m resolving the remaining mappings by distinguishing verified source behavior, report-only claims, and deferred probes. I’m also checking blueprint corrections, especially pool-card state, geometry parsing, and startup-fallback behavior.
>
> **Completed the mapping and source evidence audit**
>
> 
>
> **Consolidating findings**
>
> I’m assessing the audit as a mixed-evidence review: individual reports, canonical mappings, source excerpts, blueprint guidance, and unresolved probes. I’m keeping report-only claims separate from directly verified behavior.
>
> **Consolidated findings**
>
> 
>
> **Consolidating audit evidence**
>
> I’m separating directly observed source behavior from report-only claims, keeping runtime reproduction needs explicit, and checking blueprint corrections for stale mappings, version drift, and unresolved implementation details.
>
> **Reviewing audit status**
>
> I’m consolidating the repository evidence into a bounded audit: direct source observations, report-only claims, unresolved runtime checks, false positives, and blueprint corrections. The canonical map remains the organizing reference, while stale or derived mappings are treated cautiously.
>
> **Finalizing audit synthesis**
>
> I’m consolidating the evidence into a concise review that distinguishes verified source behavior, report-only claims, false positives, deferred work, version drift, and the highest-risk execution sequence.
>
> **Finalized audit synthesis from reviewed evidence and status**
>
> 
>
> **Compiled comprehensive repository audit findings and verified reported issues against source evidence**
>
> 
>
> Worked for 3m 56s

# MISORA - Independent Stabilization Audit &amp; Gemini Blueprint v2.2 Review

(GitHub access verified) (Pinned source verified) (Read-only) (Runtime tests not executed)

## Executive verdict

**Gemini's `Misora_Stabilization_Blueprints_v2_2` is a good stabilization roadmap, and its canonical mapping is substantially more mature than the original multi-AI reports. However, I would not authorize execution of Wave 1 solely on the strength of this blueprint.**

There are five important conclusions\:

1. The 58 canonical `MAP-*` entries, separate `CQ-01`, and `STAB-EXTRA-01..03` provide a coherent audit structure. The separation of independent root causes is valuable.
2. The source of `misora_parts` is verified against the exact Editor commit `8affb7c5...`\. This removes a substantial grounding concern in the earlier AI reviews.
3. Several findings genuinely warrant stabilization work, particularly multi-file Replace All lock handling, multi-segment undo, mixed-EOL XUAT processing, and `BulkFileDelta` rollback.
4. Some findings must remain conditional or be downgraded. In particular, the T-03 card-recycling hypothesis (`MAP-041`\) is not yet established, and the five remaining `winfo_ismapped()` locations are not five instances of the T-01 defect.
5. The Wave 1 documentation prerequisite (`PRE-W1-DOCS`, `DEC-17..21`\) is still a governance gate, not an approved implementation authorization.

There is also an important repository-state discrepancy.

## 1\. Baseline, version and source integrity

### Repository state

| Item | Audit baseline | Current repository state checked |
|--------|--------|--------|
| Editor branch | `main` | `main` |
| Editor commit | `8affb7c53b6af6047ace423c7e4d830a978eb644` | `6176c162b1ddda730a9209d5993e47556fc1ee1b` |
| Released product version | `1.4.15` | `1.4.15` |
| Internal stabilization version | Not yet promoted at audit baseline | `1.4.15.1` |
| v1.5.0 | Cancelled | Cancelled / not released / not authorized |

The current `main` has advanced beyond your specified baseline. I will not silently substitute that newer commit for the requested audit target.

There is, however, a useful result from comparing the two Git trees\:

- `misora.py` is unchanged.
- All `core/*.py` and `assets/*.py` are unchanged.
- Python-file differences are limited to `__init__.py`, six test files, and one newly added indexing script.

Consequently, the source-level findings discussed below remain anchored to `8affb7c5...`\. The newer internal version is not a `v1.5.0` promotion.

Sources: [Audit baseline](https://github.com/ImaterialC/Misora-Editor/commit/8affb7c53b6af6047ace423c7e4d830a978eb644?utm_source=chatgpt.com) · [Current main](https://github.com/ImaterialC/Misora-Editor/commit/6176c162b1ddda730a9209d5993e47556fc1ee1b?utm_source=chatgpt.com) · [Current project state](https://github.com/ImaterialC/Misora-Editor/blob/main/PROJECT_STATE.md?utm_source=chatgpt.com)

### `misora_parts` verification

(PASS - exact normalized source match)

I fetched the Editor's actual `misora.py` Git blob and all 17 Reference source fragments.

After removing the fragment metadata headers and normalizing CRLF/LF, the concatenated fragments are identical to the pinned Editor source.

| Check | Result |
|--------|--------|
| Source logical lines | 24,004 |
| Reconstructed logical lines | 24,004 |
| Normalized character count | 1,079,262 |
| First differing line | None |
| Full normalized equality | PASS |

This is stronger evidence than merely matching the short hash printed in the split index.

The split repository is now a valid navigation aid for the pinned source. The Editor Git blob remains authoritative.

Sources: [Split index](https://github.com/ImaterialC/Misora-Reference/blob/main/misora_parts/00_INDEX_misora.md?utm_source=chatgpt.com) · [Pinned misora.py](https://github.com/ImaterialC/Misora-Editor/blob/8affb7c53b6af6047ace423c7e4d830a978eb644/misora.py?utm_source=chatgpt.com)\.

## 2\. Report inventory and coverage matrix

### 2.1 Original AI audit reports

The Reference repository contains 15 individual AI audit exports. The following assessment combines their report contents, the `Benchmark.md` assessment, and the canonical attribution crosswalk.

The number of findings below is the report's count, not the number of independently confirmed defects.

| AI / file | Reported findings | Coverage and grounding assessment |
|--------|--------|--------|
| GeminiNeon.md | 18 | Broadest bug discovery. 17 findings accepted by the benchmark, but one severe AST claim is false as described. Severity inflation and line-number drift. |
| ClaudeSonnet-5-5.txt | 16 | Strong edge-case, concurrency and technical-debt analysis. SHA inferred from a working copy without `.git`\. Two sub-claims require correction. |
| Qwen4Max.txt | 13 | Strong `core/*`, codec and XUAT analysis. Some `misora.py` sections could not be fetched. Important contribution: voice-cue span bug and targeted probes. |
| ZAIAgent.txt | 13 | Strong teardown, test-harness and AST analysis. One internal dead-symbol count inconsistency. |
| ChatGPT-Post T04 Audit Findings.md | 9 | Strong pinned-source audit and conservative evidence discipline. Some runtime claims still require reproduction. |
| Mistral.txt | 15 | Good broad coverage, especially XUAT and lifecycle. Git SHA not independently established by its environment. |
| Claude.md | 8 | Useful hypotheses, but the actual audit used a Drive copy rather than a verified pinned GitHub checkout. Not independent confirmation. |
| Qwen4Max2.md | 11 | Good use of split source and pinned source references. Some `core/*` references approximate; two source parts were not read in that audit. |
| Grok1.md | 9 | Accurate source-oriented cross-check covering T-03, teardown, state and geometry. No runtime execution in that report. |
| GPTCodex5.6TerraH.txt | 4 + Wave 3 | Accurate but narrow. Some `CONFIRMED` labels exceed the report's actual no-GUI/no-test verification boundary. |
| ChatGPT5.4TerraMax.md | 3 | Narrow. Useful T-03 card-recycling hypothesis, but missed the primary navigation root cause. |
| GeminiCarbon.md | 8 | Substantial overlap with GeminiNeon; no unique validated finding according to the benchmark. |
| Meta AI.md | 16 | Ungrounded. Multiple `UNABLE TO FETCH` qualifications and claims contradicted by source. Exclude from corroboration. |
| ChatGPT1.md | 0 | Partial export containing baseline/context observations but no completed audit findings. |
| ZAIWeb.txt | 0 relevant | Wrong assignment: T-01 Rev 2 review at `648cb52`, not the Post-T-04 audit. |

**My assessment of the roster\:** retain GeminiNeon, ClaudeSonnet, ZAIAgent, Mistral, Qwen, GPT-6 and Grok as useful specialized reviewers. Treat every finding independently, regardless of which reviewer produced it.

I would not use the benchmark's proposed AI elimination decisions as an engineering authority. Roster quality and the validity of individual findings are separate matters.

### 2.2 Audit infrastructure and synthesis artifacts

| Reference artifact | Purpose | Grounding / limitation |
|--------|--------|--------|
| `00_AUDIT_SUMMARY.md` | Baseline, static scan and priority summary | Correctly identifies original baseline and test debt. Initial T-03 root cause was incomplete. |
| `00_baseline.txt` | Environment and baseline capture | Historical baseline artifact; not a current runtime check. |
| `01_ast_static_report.md` | AST scan, dead candidates, exception and Tk inventory | Useful static inventory. Cannot establish dynamic reachability or runtime safety. |
| `02_ruff_report.txt` | Ruff result | NOT INSTALLED; no result. |
| `03_vulture_report.txt` | Vulture result | NOT INSTALLED; no result. |
| `04_priority_watch_audit.md` | Source audit of teardown, F-GPT-03, F-GPT-07 and T-03 | Good initial source work. Its T-03 root-cause conclusion required additional tracing. |
| `05_conflict_verification.md` | P0/P1 conflict resolution and probes | Particularly valuable for resolving the AST and mixed-EOL disagreements. |
| `scan_static_ast.py` | Local AST scanner | Its reachability coverage is limited; use as a candidate generator only. |
| `MASTER_AUDIT_MAP.md` | Canonical finding map | The preferred canonical ID reference. |
| `Result/Benchmark.md` | Reviewer comparison | Useful overview, but its MAP references contain legacy-ID drift. |
| `Result/Misora_PostT04_Master_Map_Claude.md` | Earlier derivative synthesis | Not a primary source audit; it explicitly says no source lines were verified directly. |

The seven numbered audit documents and scanner are important provenance artifacts. They should remain immutable.

### 2.3 Gemini Blueprint v2.2 documents

I inspected the latest blueprint directory, including the following documents\:

| File | Subject | Review |
|--------|--------|--------|
| `00_README_AND_EXECUTION_MODEL.md` | Pins, canonical map, governance and slice ordering | Accepted as the navigation and execution framework, subject to the corrections below. |
| `01_OPEN_CONTRACT_DECISIONS.md` | Unresolved contracts and decisions | Important governance companion; decisions must remain proposals until approved. |
| `02_BLUEPRINT_WAVE0_TEST_AND_TEARDOWN.md` | Test and Tk lifecycle | Correct priority; maintain separation between root teardown and dialog-specific workers. |
| `03_BLUEPRINT_WAVE1_DATA_SAFETY_PART1_REPLACE_AST_SPEAKER.md` | Replace All and AST/speaker integrity | Good findings, but strict prerequisite ordering is necessary. |
| `04_BLUEPRINT_WAVE1_DATA_SAFETY_PART2_XUAT_STATE_BUNDLE.md` | XUAT, rollback, JP keys and bundle fingerprint | Technically broad; several sessions need tighter scope boundaries. |
| `05_BLUEPRINT_WAVE2_UI_AND_WAVE3_VERIFICATION.md` | UI lifecycle and dead-code policy | Good feature-freeze discipline. MAP-041 correctly requires a pre-flight probe. |
| `07_DEC17_TO_DEC21_AND_LEDGER_DRAFT.md` | PRE-W1-DOCS | Draft only. Requires Project Lead sign-off and a docs-only prerequisite. |
| `SHA256SUMS.txt` | Blueprint integrity manifest | Present; its checksum contents have not been independently recalculated in this review. |

### 2.4 Important mapping-authority correction

There are three different synthesis generations in the Reference repository.

**Use these sources in this order**

1 **`audit_post_t04/MASTER_AUDIT_MAP.md`**

Canonical 58-entry map and 3-state attribution crosswalk.

---

2 **`Misora_Stabilization_Blueprints_v2_2/`**

Latest execution planning and contract decisions built around that canonical map.

---

3 **`Result/Benchmark.md` and `Misora_PostT04_Master_Map_Claude.md`**

Historical analysis and reviewer attribution. Do not use their legacy MAP numbers as canonical IDs.

The v2.2 README explicitly warns that the benchmark and derivative synthesis use superseded pre-`63035967` MAP numbering.

This is important: identical-looking `MAP-022` references in different generations can mean entirely different bugs.

The canonical `MASTER_AUDIT_MAP.md`, not the old derivative, must resolve the ID.

---

## 3\. Root-cause clustering and deduplication

### Evidence conventions used in this review

I use the following distinctions\:

- **CONFIRMED\:** empirical reproduction or direct proof of the actual behavior.
- **SOURCE-OBSERVED + NEEDS-REPRO\:** relevant implementation and failure mechanism are visible in the pinned source, but current runtime reproduction remains outstanding.
- **REPORTED + NEEDS-REPRO\:** the report identifies a plausible concern, but I have not independently established its mechanism in source.
- **UNVERIFIED-DEAD\:** static candidate only.
- **VERIFIED-UNREFERENCED\:** repository-wide reference checks establish no relevant production references, with the stated scope.
- **DISMISSED / FALSE POSITIVE\:** the asserted failure mechanism is contradicted by source or project invariants.
- **DEFERRED / WAIVED\:** a lifecycle or scope decision, not proof that a technical problem exists.

A runtime result quoted in an existing report is not presented as a fresh runtime result from this review.

### Wave 0 - Test reliability and teardown

| Map ID | Re-assessed severity | Canonical evidence status | Target / consolidated root cause | Source reports citing it | OPEN\_ISSUES overlap | Recommended verification |
|--------|--------|--------|--------|--------|--------|--------|
| MAP-001 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `MisoraApp.destroy()` and `_on_root_destroy()`; Tk interpreter teardown and retained application objects are candidate causes of monolithic test aborts. Diagnostic umbrella, not an independent fix. | GeminiNeon, ClaudeSonnet, ZAIAgent, Qwen, Mistral, GPT-6, Grok | Test teardown watch | Instrument GC and thread identity during repeated root creation/destruction; reproduce abort in monolithic discovery. |
| MAP-002 | P3 | REPORTED + NEEDS-REPRO | `tests/**`; excessive Tk roots and inconsistent teardown/GC between test modules. | ZAIAgent, Codex, Qwen, benchmark synthesis | Test hygiene debt | Count real root creation and teardown paths; compare isolated and monolithic runs. |
| MAP-003 | P3 | SOURCE-OBSERVED, partial + NEEDS-REPRO | `misora.py` MTL drawer; cancellation may leave pending-count state inconsistent with its poll-loop termination condition. | Mistral, ClaudeSonnet, GeminiNeon | New teardown watch | Trace every increment/decrement of `_mtl_drawer_pending` across success, cancellation and error. |
| MAP-004 | P2-P3 | SOURCE-OBSERVED + NEEDS-REPRO | XUAT cleanup and MTL dialogs; asynchronous workers and scheduled callbacks can outlive their dialog lifecycle. Multiple mechanisms must not be combined into one untested change. | Mistral, GPT-6, ClaudeSonnet, GeminiNeon | Test teardown watch | Close each dialog through Cancel, Escape, WM close and parent destroy while its worker is active. |
| MAP-005 | P4 | SOURCE-OBSERVED as an audit erratum; no defect | Worker-location correction: `misora.py:14403` is the search worker, not the XUAT index worker. | ZAIAgent, prior priority audit | Context correction | Check the exact worker target and its thread assignment in source. |
| MAP-006 | P3 | REPORTED + NEEDS-REPRO | Import-from-XUAT worker/button lifecycle; potential stale disabled state after error or superseded reload. | GeminiNeon, GPT-6 | Import from XUAT smoke-test coverage | Force an early worker error and a dialog-close/reload race; inspect final button and progress state. |
| MAP-007 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `MisoraApp.destroy()`; Tk `Variable` references remain in the application's object graph when the Tcl interpreter is destroyed. | GeminiNeon, Qwen, Mistral, Grok, ZAIAgent | Tcl teardown watch | Inspect variable lifetime and Tk references after `destroy()`; correlate with `Variable.__del__`\. |
| MAP-008 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `_install_exception_hooks()` and daemon-worker closures; global `sys.excepthook` retains a closure over the application. | GeminiNeon, ClaudeSonnet, Grok, ZAIAgent | Tcl teardown watch | Inspect hook closure/referrers and worker free variables after application destruction. |
| MAP-009 | P3 | SOURCE-OBSERVED + NEEDS-REPRO | `_on_root_destroy()` and `destroy()`; duplicated teardown responsibilities and event-target filtering need lifecycle verification. | Mistral, Meta AI claim, GeminiNeon | Tcl teardown watch | Exercise child and root `<Destroy>` events separately; verify teardown is idempotent. |

**Wave 0 assessment\:** MAP-001 is a diagnostic umbrella. MAP-007, MAP-008 and MAP-009 are candidate mechanisms, not three independently confirmed causes of the same abort. MAP-004 is another, partially independent lifecycle branch.

The original test baseline and the later STAB-W0-01 result must not be combined into a single test outcome.

### Wave 1 - Data safety, AST, XUAT and persistence

| Map ID | Re-assessed severity | Canonical evidence status | Target / consolidated root cause | Source reports citing it | OPEN\_ISSUES overlap | Recommended verification |
|--------|--------|--------|--------|--------|--------|--------|
| MAP-010 | P3 | SOURCE-OBSERVED + NEEDS-REPRO | `misora.py:15389-15424`, `on_replace_all`; candidate scan errors are swallowed, making the candidate count incomplete. This is an undercount/missed operation, not proof of arbitrary file corruption. | GPT-6, Claude, Mistral, ZAIAgent, Grok, GeminiNeon, GeminiCarbon | Wave 1 silent exceptions | Include unreadable and malformed files in Project scope; verify the user-visible result and log. |
| MAP-011 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `misora.py:15455-15549`; loading a bundle creates new runtime record UIDs, so existing locked-box UID associations may not match the freshly loaded document. Cache refresh also needs lock/JP metadata reconciliation. | GeminiNeon, Qwen, ZAIAgent, benchmark synthesis | F-GPT-07 / Replace All safety | Multi-file Replace All on an open bundle with locked boxes; inspect disk, original backup and in-memory lock state. |
| MAP-012 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `misora.py:15940-15975`; failed `StoryDocument.from_v2_text()` is swallowed, followed by plain-text fallback and clean-state recording. | GeminiCarbon, Grok, ZAIAgent, Qwen2 | BulkFileDelta rollback | Cause v2 parsing to fail after a successful disk write; compare `entry["doc"]`, `plain_text` and active document state. |
| MAP-013 | P2-P3 | SOURCE-OBSERVED + NEEDS-REPRO | `misora.py:15977-16019`; rollback restore/reload exceptions can leave in-memory state divergent while the error message claims safe rollback. | GPT-6, Mistral, GeminiCarbon, ZAIAgent | BulkFileDelta rollback | Inject a disk-restore failure separately from a post-restore bundle-reload failure. |
| MAP-014 | P2-P3 | REPORTED + NEEDS-REPRO | `open_file()` return handling in `_apply_delta()` and `close_file()`; a failed file switch may allow subsequent operations to target invalid or unexpected active state. | Claude, ZAIAgent, GeminiNeon | Active-file lifecycle | Delete or invalidate the next cached file before switching; verify every delta branch's target. |
| MAP-015 | P3 | SOURCE-OBSERVED + NEEDS-REPRO | `_record_saved_checkpoint()` swallows serialization/fingerprint failure, potentially leaving a stale saved-state checkpoint. | GeminiNeon, GeminiCarbon, ZAIAgent | Dirty/checkpoint integrity | Force `to_v2_text()` failure, then exercise edit, undo and checkpoint evaluation. |
| MAP-016 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `_commit_speaker_edit()` and `_show_paste_preview_and_apply()`; callers flatten multi-segment text because they do not consistently pass valid segment snapshots to `inject_box()`\. | GeminiNeon, GeminiCarbon, ClaudeSonnet, GPT-6 | Multi-segment AST integrity | Rename and paste into a multi-segment box; compare exact segment boundaries and binary output. |
| MAP-017 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `BatchTranslateDialog._poll_worker_queue()`; queued translation results are applied by box index without document-identity validation. | Claude, Mistral, Grok, GeminiNeon | AGENTS §6 worker lifecycle | Switch/reload documents while translation is in progress; inspect destination document and UID. |
| MAP-018 | P3 | REPORTED + NEEDS-REPRO | `_save_user_prefs(silent=True)`; preferences persistence failure may not be sufficiently visible. Not a justification for blocking a safe exit. | ZAIAgent, GeminiNeon, derivative map | Preferences hygiene | Force config write/replace failure and inspect logs, status and subsequent startup configuration. |
| MAP-019 | P3 | REPORTED + NEEDS-REPRO | `_on_apply_import()` cleanup dialog reference; stale reference may remain if dialog cleanup fails. | ClaudeSonnet, derivative map | Import from XUAT lifecycle | Force dialog destroy failure; inspect reference and subsequent dialog-opening behavior. |
| MAP-020 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `core/bundle_io.py:204-205, 300-303`; the source file's fingerprint is captured during save, rather than establishing an authoritative fingerprint when it was opened. A pre-save external modification can escape the existing concurrent-write check. | ChatGPT/GPT-6, ClaudeSonnet, Gemini-related mapping | Bundle persistence safety | Modify an open bundle externally before save; verify conflict detection and preservation of both versions. |
| MAP-021 | P3, conditional | SOURCE-OBSERVED + NEEDS-REPRO | `core/bundle_io.py:161-173`; `_get_raw_bytes()` returns `b""` when no readable accessor works. This can make a non-target hash comparison vacuous for affected objects; real UnityPy reachability remains unproven. | Qwen4Max, Qwen4Max2, GeminiNeon | Bundle 7-gate watch | Test actual UnityPy object types and mocks; distinguish a legitimate empty payload from an unavailable raw-byte accessor. |
| MAP-022 | P4 / test-API parity | SOURCE-OBSERVED + NEEDS-REPRO | `XUnitySyncManager.find_and_update()` silently skips unreadable files and uses backup naming that can collide or omit the expected suffix. It is a protected test-only API, not a reason to delete it. | Mistral, Qwen, GeminiNeon | Legacy XUAT API | Test unreadable files and rapid repeated backups; verify exact backup names. |
| MAP-023 | P2-P3 | SOURCE-OBSERVED + NEEDS-REPRO | `core/xuat_cleanup.py:1019-1027`; failed rollback restore is swallowed but the file is still reported in `rolled_back_files`\. | Qwen, Mistral, GeminiNeon, Qwen2 | Cleanup rollback safety | Force both the original cleanup write and the rollback write to fail; verify report truthfulness. |
| MAP-024 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `core/text_encoding.py:126-132` and downstream XUAT readers; a single dominant newline classification cannot preserve mixed CRLF/LF records. | GeminiNeon, GeminiCarbon, Qwen, ZAIAgent | XUAT data integrity | Test mixed-EOL fixtures and assert every key/value and original line ending survives. |
| MAP-025 | P3 | SOURCE-OBSERVED + NEEDS-REPRO | `core/story_ast.py` snapshot/insert path; new records receive new UIDs but do not necessarily carry immutable original-JP provenance. The live target is `insert_box()` and `_records_from_snapshot()`, not test-only `clone_boxes()`\. | Qwen, ClaudeSonnet, GeminiNeon, Mistral | F-GPT-07 / JP-key provenance | Paste/insert and Cut-Undo a source box; trace UID, original-JP map and XUAT sync target. |
| MAP-026 | P3 | REPORTED + NEEDS-REPRO | `_remap_locks_and_jp_keys()` and `BoxStructuralDelta`; lock and JP metadata remapping during structural changes may be incomplete. | GeminiNeon, Gemini-related synthesis | JP-key/lock state | Exercise two-box swap, insert/delete and undo/redo while recording UID-to-lock and UID-to-JP maps. |
| MAP-027 | P4 | REPORTED + NEEDS-REPRO | `core/text_encoding.py`; test-mock-specific behavior leaks into production utility logic. Test coupling, not an end-user data-loss defect. | Qwen4Max, GeminiNeon, Mistral | Encoding test hygiene | Inspect the helper and isolate its tests from production behavior. |
| MAP-028 | P3 hygiene; collision claim dismissed | DISMISSED / FALSE POSITIVE for cross-document UID collision; cache cleanup remains | `XUnitySyncManager.jp_source_cache`; the UID counter is globally monotonic, so the alleged cross-document UID collision is not established. Retained entries after close/reload remain a separate cleanup question. | GeminiNeon, Qwen, Mistral | JP-key cache lifecycle | Verify UID allocation and unregister behavior across open, reload, close and paste-replace. |
| MAP-029 | P3 | SOURCE-OBSERVED in report map + NEEDS-REPRO | Paste-replace and reload metadata registration; new box identity and old JP-key association may diverge. | Qwen2, GeminiNeon | Paste-Replace JP-key state | Follow old UID removal, new UID creation and registration through replacement. |
| MAP-030 | P3 | SOURCE-OBSERVED + NEEDS-REPRO | `_build_xuat_batch_targets()` and `_clearable_xuat_sets()`; newly inserted/ineligible boxes may be excluded from sync without adequate explanation. | Mistral, GeminiNeon, Claude, Qwen | XUAT modified-box lifecycle | Create a new box with no JP key, save with XUAT sync enabled and inspect outcome/reporting. |
| MAP-031 | P3 | REPORTED + NEEDS-REPRO | Paste-replace / structural paste identity and JP-key handling. Shares a path with MAP-029; its independent failure mechanism has not been conclusively separated. | GeminiNeon, Qwen2 | Paste-Replace JP-key state | Run one replacement trace covering both old-key removal and new-key assignment; split only if separate failures emerge. |
| MAP-032 | P3 | REPORTED + NEEDS-REPRO; overlap with MAP-014 | Undo/redo file switching and error handling. Do not treat it as a second independent defect before separating the unchecked-open branch from its parent MAP-014. | ZAIAgent, GeminiNeon, derivative synthesis | BulkFileDelta / file lifecycle | Test each `open_file()` caller and failed-switch branch. |
| MAP-033 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `core/xunity_sync.py:416-430` and `batch_sync()`; mixed-EOL parsing and unreadable-file skipping can cause a target to be missed or neighboring entries to be merged. | ZAIAgent, Qwen, GeminiNeon, Mistral | XUAT integrity | Use byte-exact CRLF-dominant and LF-dominant mixed-EOL fixtures; inspect all neighbor keys after sync. |
| MAP-034 | P2-P3 | SOURCE-OBSERVED + NEEDS-REPRO | `core/xuat_cleanup.py`; mixed-EOL parsing can make cleanup operate on the wrong logical line. | Qwen, GeminiNeon | XUAT cleanup integrity | Run cleanup on mixed-EOL files containing adjacent meaningful entries and comments. |
| MAP-035 | P4 | DISMISSED / FALSE POSITIVE | `Box.__deepcopy__()` raising `TypeError` is intentional; cloning uses `BoxSnapshot`\. The claimed shared-state defect is not supported. | Qwen, GeminiNeon, Qwen2 | AST clone safety | One isolation guard test is sufficient; do not schedule a production fix. |
| MAP-036 | P2-low / P3 | SOURCE-OBSERVED + NEEDS-REPRO | `core/story_ast.py:455-479`; `_get_box_record_span()` stops at the first preceding non-voice record. A two-box voice-cue orphan is possible. This is not the claimed destructive wipe of all preceding boxes. | Qwen4Max, GeminiNeon, Mistral | AST voice-cue ownership | Create `face -> vo_* -> box` ordering; delete preceding box and inspect the surviving box's voice association. |
| MAP-037 | P2 conditional | SOURCE-OBSERVED + NEEDS-REPRO; existing report contains a probe result | `core/xuat_cleanup.py:361-380`; mixed-EOL input can be classified as meaningfully empty incorrectly. Deletion remains confirmation-gated, not automatic. | Qwen, GeminiNeon | XUAT deletion safety | Re-run `b"# comment\nJP=EN\r\n"` against the current environment; verify the confirmation and backup path. |
| MAP-038 | P3 | REPORTED + NEEDS-REPRO | `core/xuat_index.py`; BOM, duplicate-key precedence and skipped-file visibility require verification. | GeminiNeon, Qwen, ZAIAgent | XUAT indexing | Test BOM, duplicate keys, undecodable files and deterministic key precedence. |
| MAP-039 | P3 | SOURCE-OBSERVED in report map + NEEDS-REPRO; overlaps MAP-014 | `close_file()` switching when another cached file disappears from disk. Related to failed `open_file()` result handling, but the exact failure consequence needs an isolated test. | ZAIAgent, GeminiNeon | Open/close lifecycle | Remove the next cached file immediately before closing the active file; inspect active-file state and UI. |
| MAP-060 | P3 | SOURCE-OBSERVED + NEEDS-REPRO | `_clearable_xuat_sets()` merges ineligible/orphan targets into clearable sets; modified markers may be removed without a visible explanation. | Mistral, GeminiNeon | XUAT modified-state clearing | Test ineligible UIDs and indices separately; verify outcome count, state clearing and status visibility. |
| MAP-061 | P4 | DISMISSED / FALSE POSITIVE as a safety defect | `_on_app_exit()` aborts when `_flush_active_widget()` fails. This is consistent with AGENTS §6; do not alter the abort-on-failure guarantee. | Meta AI claim, GeminiNeon, GPT-6, Qwen | F-GPT-03 | Verify the existing abort path remains intact; optional observability is a separate governance decision. |
| MAP-063 | P2-P3 | REPORTED + NEEDS-REPRO | XUAT key normalization mismatch involving escaped equals signs and NGUI tags between `XuatIndex` and sync paths. | GeminiNeon, Qwen, GeminiCarbon | XUAT key parity | Use escaped `\=` and NGUI-wrapped keys; compare normalization results on both import and sync. |
| MAP-064 | P2 | REPORTED + NEEDS-REPRO; source path identified | `StoryDocument.to_v2_text()` / `from_v2_text()`; empty-string arguments may fail a lossless round trip. | GeminiNeon, Qwen, Qwen2 | AST v2 serialization | Compare complete `(cmd_id, cmd_name, args)` tuples before and after round-trip, including empty and whitespace-only strings. |
| MAP-065 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `_commit_speaker_edit()` records a `BoxEditDelta` before AST mutation and omits old/new segment snapshots, leaving undo unable to restore multi-segment structure reliably. | GeminiNeon, Qwen2, Qwen, GeminiCarbon | Speaker rename / undo integrity | Perform the locked six-step isolated probe, then actual Undo and Redo with an exact segment snapshot comparison. |

**Important deduplication note\:** MAP-029 and MAP-031 share the Paste-Replace/JP-key path, while MAP-014, MAP-032 and MAP-039 share parts of the failed document-switch path. I have retained their canonical IDs because the existing map treats them as separate verification targets, but I would not count them as three independently proven defects in execution planning.

### Wave 2 - Functional and UI lifecycle

| Map ID | Re-assessed severity | Canonical evidence status | Target / consolidated root cause | Source reports citing it | OPEN\_ISSUES overlap | Recommended verification |
|--------|--------|--------|--------|--------|--------|--------|
| MAP-040 | P2 | CONFIRMED symptom; SOURCE-OBSERVED root cause | `on_next_box()`, `on_prev_box()`, `_navigate_pinned_speaker()` and `_jump_to_speaker()` mutate the active index before `_focus_continuous_box()` captures `old_idx`\. `_set_as_active_card()` consequently misses the previous card. | GPT-6, Claude, Grok, GeminiNeon, ZAIAgent, Mistral, Qwen2 | T-03 | Run Next/Prev, Pin and speaker-jump sequences with a spy on visual-state calls and Windows UI confirmation. |
| MAP-041 | P3 pending probe | SOURCE-OBSERVED; failure hypothesis not established | `_bind_as_pool_card()` calls `_patch_as_card_header()`, which reapplies active/inactive visual state. Therefore, the claim that recycled cards simply retain purple styling is not supported by the observed binding path. | ChatGPT5.4TerraMax, GeminiNeon, Mistral | T-03 secondary theory | Probe reuse before any visual-state change is proposed; verify the exact card instance through scroll/rebind. |
| MAP-042 | P2 | SOURCE-OBSERVED + NEEDS-REPRO | `sanitize_window_geometry()` uses a geometry parser and primary-screen dimensions; `_deferred_restore()` applies the saved geometry during startup. Negative-offset format, work-area and monitor selection remain relevant. | Claude, GeminiNeon, Grok, ZAIAgent, Qwen2 | T-08a startup sub-item | Use real Tk geometry strings including `+-N`; verify multi-monitor, taskbar and reveal behavior on Windows. |
| MAP-043 | P3 | SOURCE-OBSERVED; exact visual clipping needs repro | `minsize(980, 620)` is wider than the approximate 960px half-screen snap target; Save/Revert controls have a non-wrapping action bar. | GPT-6, Grok, GeminiNeon, ZAIAgent, Qwen | T-08b | Test snapped layouts at the actual target resolution; record which controls become unreachable. |
| MAP-044 | P2-P3 | SOURCE-OBSERVED + NEEDS-REPRO | `_get_monitor_work_area()` invokes Win32 monitor APIs without explicit 64-bit-safe ctypes prototypes. | GeminiNeon, GeminiCarbon | T-08a / Win32 geometry | Verify HMONITOR return width and GetMonitorInfoW behavior on 64-bit Windows. |
| MAP-045 | P3 watch | SOURCE-OBSERVED; majority benign | Five source locations but six `winfo_ismapped()` expressions. Three ruler checks are geometry fallbacks, not T-01-style removal gates. | GPT-6, GeminiNeon, Grok, ZAIAgent, Mistral, Qwen | Residual T-01-class watch | Test only the select-box and comparison-frame additions while withdrawn; retain ruler fallbacks unless a separate defect is reproduced. |
| MAP-046 | P4 / planning | REPORTED + NEEDS-REPRO; lifecycle DEFERRED | T-06b close behavior and Q-04.1.2/3 remain coverage/manual-QA questions, not proven stabilization bugs. | Gemini blueprint and OPEN\_ISSUES | Feature-freeze exclusions | Record explicit disposition as DEFERRED or MANUAL-PENDING; do not expand feature scope. |

### Wave 3 - Conservative dead-code and hygiene verification

| Map ID | Re-assessed severity | Canonical evidence status | Target / consolidated root cause | Source reports citing it | OPEN\_ISSUES overlap | Recommended verification |
|--------|--------|--------|--------|--------|--------|--------|
| MAP-050 | P4 | UNVERIFIED-DEAD pending full gate | Twelve production candidates from the original AST scan. Dynamic dispatch, tests and public APIs must be checked before upgrading individual symbols. | GeminiNeon, Grok, Mistral, ZAIAgent, Qwen, GPT-6 | DEF-10 | Whole-word source/test search, Tk binding search and API/export search per symbol. |
| MAP-051 | P4 | UNVERIFIED-DEAD; internal disagreement | `_ReplaceRowProxy`; Mistral claims the proxy is wholly unused, while Qwen identifies its instantiation/use and limits deadness to individual shims. | Mistral, Qwen, GPT-6 | DEF-10 | Trace `row_replace` construction, reads and geometry-manager calls in source and tests. |
| MAP-052 | P4 | VERIFIED-UNREFERENCED in production; protected API | `has_jp_key` and `clear_icon_cache`; reported test-only references. Do not remove merely because they lack production callers. | Mistral, ZAIAgent, GeminiNeon | DEF-10 | Confirm production/test reference split and public API compatibility. |
| MAP-053 | P4 | UNVERIFIED-DEAD | Five `assets/preview_frames.py` helpers reported as obsolete. | GPT-6, GeminiNeon | DEF-10 | Check import, export, dynamic and test references. |
| MAP-054 | P4 | UNVERIFIED-DEAD with corrected exclusion | Additional helpers reported by ZAIAgent. `build_xuat_index_async` is LIVE and must not be included in the dead list. | ZAIAgent, GeminiNeon, ClaudeSonnet | DEF-10 | Correct the candidate list, then perform whole-repository reference checks. |
| MAP-055 | P4 | DEFERRED | `apply_ngui_wrapper` branch, unused imports and dead stores. Hygiene only, not a reliability fix. | GeminiNeon, ZAIAgent | DEF-10 | Record candidates for separate post-stabilization review. |
| MAP-056 | P4 / audit methodology | SOURCE-OBSERVED in static report | Correct candidate accounting: 501 total, 489 test methods and 12 production methods. The AST scanner did not establish dynamic/public top-level reachability. | Qwen, GeminiNeon, ZAIAgent | AST audit methodology | Preserve the exact 489/12 split; keep static scan limitations explicit. |

---

## 4\. Conflict and disagreement log

The most important value of multi-AI auditing is not agreement. It is identifying where one reviewer discovered a genuine problem and another reviewer exposed a faulty explanation.

### C-01 - GeminiNeon P0 AST destructive-wipe claim

(P0 claim refuted) (Narrow defect retained)

**Disagreement**

GeminiNeon claimed `_get_box_record_span()` could delete every preceding dialogue box and command when editing an unvoiced box.

Qwen4Max identified a much narrower issue: an intervening non-voice record prevents the preceding voice cue from being included in the box's record span.

**Source check**

`core/story_ast.py:455-479`\.

The backward scan stops at the first non-removed record. The `break` is outside the voice-record condition.

The actual consequence is a possible orphaned `vo_*` cue attaching to a later surviving box. That is not a destructive wipe of all preceding dialogue.

**Ruling\:** retain MAP-036 at P2-low/P3. Reject the catastrophic P0 description.

**Resolving test\:** two-box fixture with a non-voice command immediately before the voice cue, followed by deletion of the preceding box.

### C-02 - Mixed CRLF/LF XUAT handling

(Data-integrity concern)

GeminiNeon, Qwen and ZAIAgent identified the same broad problem, although they differed in impact assessment.

The relevant source chain is\:

- `core/text_encoding.py:126-132`
- `core/xuat_index.py:441-443`
- `core/xunity_sync.py:291-323`, `416-430`
- `core/xuat_cleanup.py:361-380`

The decoder chooses CRLF when any CRLF exists. Downstream code that splits only on this selected newline can leave LF-separated entries joined together.

The actual risk depends on the caller\:

| Operation | Potential consequence |
|--------|--------|
| XUAT indexing | Neighboring keys are hidden or merged. |
| Batch sync | A neighboring translation can become part of the value being rewritten. |
| Cleanup | A logical entry can be interpreted incorrectly. |
| Empty-file detection | A non-empty file can be falsely classified as empty. |

**Ruling\:** preserve MAP-024, MAP-033, MAP-034 and MAP-037 as separate verification targets. They share a decoding problem but have different data-safety consequences.

The cleanup false-empty finding must retain its confirmation gate. It is not an automatic deletion vulnerability.

### C-03 - T-03 primary root cause versus pool-card recycling

(Primary cause source-verified) (Secondary cause needs probe)

GeminiNeon, Claude, Grok and GPT-6 converged on the primary navigation issue. Mistral and ChatGPT5.4TerraMax raised the pool-reuse possibility.

I checked both paths.

**Primary mechanism**

`_focus_continuous_box()` reads `old_idx` from `self.current_box_idx`\.

However, navigation callers such as `on_next_box()` and `on_prev_box()` change `current_box_idx` before invoking the focus method.

Consequently, the previous active index is no longer available to `_set_as_active_card()`\.

This is consistent with the existing eight Windows reproductions documented for T-03.

**Secondary mechanism**

The source also shows\:

`_bind_as_pool_card()` → `_patch_as_card_header()` → `_apply_as_card_visual_state()`\.

This means a recycled card that goes through the binding path receives a fresh active/inactive visual state. The assertion that reuse automatically preserves old purple styling is therefore incomplete.

**Ruling\:** MAP-040 is the primary finding. MAP-041 remains an empirical pre-flight question, not an authorized secondary fix.

### C-04 - F-GPT-07 shared UID collision versus JP-key provenance

**Disagreement**

Mistral rejected the shared-UID collision hypothesis. Qwen and GeminiNeon identified a separate original-JP provenance problem involving insert, clone and structural undo.

These are different claims.

**Resolution**

The AST uses monotonically allocated record UIDs. This contradicts the proposed shared-UID collision mechanism.

However, a new box can still lack the immutable original-JP association required for XUAT synchronization.

**Ruling\:**

- Shared-UID collision: `DISMISSED / FALSE POSITIVE`\.
- Insert/undo JP-key provenance: retain MAP-025, MAP-026, MAP-029 and MAP-030 as separate verification targets.
- Old cache cleanup: retain MAP-028 as hygiene, not collision prevention.

### C-05 - MAP-041 versus live All Script binding

**Disagreement**

ChatGPT5.4TerraMax treated card recycling as its primary T-03 explanation. Gemini's later v2.2 blueprint correctly requires probing before changing this path.

The direct source inspection supports that caution: rebinding invokes the header patch, and the header patch applies the current visual state.

**Ruling\:** no automatic reset patch should be authorized from the old claim.

The single resolving check is to instrument one actual recycled card and verify whether `_apply_as_card_visual_state(..., False)` is invoked when it receives a new inactive box.

### C-06 - T-01-class `winfo_ismapped()` classification

**Disagreement**

GeminiNeon treated the select-box visibility condition as another T-01-class issue. Grok, Qwen and GPT-6 considered the remaining calls mostly benign.

Direct inspection supports the latter interpretation.

The distinction is between\:

- using `winfo_ismapped()` to decide whether an already-managed widget should be removed; and
- using it as a fallback before adding a widget or calculating visual alignment.

These do not have identical failure mechanisms.

**Ruling\:** MAP-045 stays a low-priority watch. Do not mechanically replace all remaining occurrences.

### C-07 - `F-GPT-03` exit/close safety

**Disagreement**

Some claims characterized the early return on a failed flush as silent failure.

But AGENTS §6 requires failed-save or failed-flush operations to abort closure. Changing that behavior would violate the project safety contract.

**Ruling\:** MAP-061 is dismissed as a safety defect. Optional status/log observability is a separate matter.

The same principle applies to the already-verified per-document Save/Discard/Cancel behavior.

### C-08 - `_ReplaceRowProxy` deadness

**Disagreement**

Mistral considered the proxy entirely unused. Qwen's review found that the proxy is instantiated and used, while individual compatibility methods may have no callers.

**Ruling\:** do not classify the whole proxy as dead yet.

The correct resolving check is to trace all `row_replace` references, including tests and geometry-manager method dispatch. Only individual methods can subsequently graduate through the dead-code gate.

### Additional methodological disagreements

| Subject | Conflict | Resolution |
|--------|--------|--------|
| MAP-021 | Seven-gate bundle protection versus potentially vacuous `b""` hashes | Both can be true. Check real UnityPy accessors before treating the issue as reachable. |
| MAP-035 | Shared-state deepcopy concern | Dismissed: `Box.__deepcopy__()` intentionally raises `TypeError`; snapshots are used for cloning. |
| MAP-054 | Dead `build_xuat_index_async` claim | False. It is imported and used by the application. |
| MAP-022 | Unused production helper | Protected test-only API. Lack of production calls is not authorization to delete it. |
| MAP-064 | Empty-string v2 serialization | Requires a golden-fixture preflight before changing the parser's whitespace semantics. |
| MAP-036 | Voice cue orphan severity | Narrow P2-low/P3 state-association defect, not P0 document destruction. |

---

## 5\. False positives, hallucinations and feature-freeze cuts

This section is deliberately strict. A finding can be a valid observation but still be the wrong explanation, the wrong severity or a non-actionable maintenance item.

### Discard or dismiss

| Claim | Decision | Reason |
|--------|--------|--------|
| GeminiNeon P0 `_get_box_record_span()` destructive wipe | (DISMISSED) | Indentation interpretation and impact were wrong. Retain narrow MAP-036. |
| Cross-document UID collision | (DISMISSED) | Monotonic UID allocator contradicts the proposed collision. |
| MAP-035 shared-state deepcopy failure | (DISMISSED) | Existing API intentionally prevents this operation. |
| MAP-061 failed flush should continue closing | (DISMISSED) | Contradicts AGENTS §6. |
| Five `winfo_ismapped()` calls are five T-01 defects | (DISMISSED) | Different call semantics; no common defect demonstrated. |
| Entire `build_xuat_index_async` is dead code | (DISMISSED) | Live application imports/calls it. |
| Entire `_ReplaceRowProxy` is definitely dead | (UNVERIFIED) | Reference evidence conflicts; trace individual methods. |
| All 501 AST candidates are production dead code | (DISMISSED) | 489 are test methods and only 12 are production candidates. |

### Defer or protect

| Finding | Disposition |
|--------|--------|
| `has_jp_key` / `clear_icon_cache` | Preserve test-only/public compatibility APIs. |
| `find_and_update` | Preserve its test-only API contract. |
| `clone_boxes` | Preserve API and test coverage. |
| `MAP-050..056` | No deletion before post-Wave-2 charter. |
| `STAB-EXTRA-03` no-op `finally` | Hygiene candidate; not an urgent reliability fix. |
| MAP-027 test-mock attribute | Technical debt; isolate from urgent data-integrity work. |
| Unused imports and dead stores | Defer to DEF-10. |
| Modularization of `misora.py` | Deferred; requires a separate architecture charter. |

### Feature-freeze cuts

These items must not enter the stabilization execution queue merely because they appeared in older proposals\:

- T-05 through T-14 optional feature proposals.
- Ribbon redesign and optional card-hover/selection enhancements.
- Track B work.
- Optional layout and interaction changes unrelated to an established defect.
- Any v1.5.0 release or promotion activity.

These remain `DEFERRED`, not silently cancelled implementation tickets.

### Already-verified items that must not be reopened without contradictory evidence

**F-GPT-03\:** exit and close safety are compliant with AGENTS §6.

**Bundle write pipeline\:** the existing seven-gate atomic-save verification, non-target hash checks and `_save_lock` remain protected invariants. MAP-021 is an edge-case challenge to the applicability of a particular raw-byte hash, not a blanket invalidation of the pipeline.

**T-12\:** synchronous XUAT `batch_sync` remains under the accepted S11b2 Option A waiver. Its measured approximately 2.899-second behavior is not a newly discovered P1 defect.

**AST baseline\:** zero actual duplicate-method defects, zero unreachable statements, zero mutable defaults and zero dead standalone scripts. The `@property`/`@setter` pairs are false positives.

---

## 6\. Review khusus Gemini Blueprint v2.2

Berikut penilaian saya terhadap kualitas blueprint sebagai dokumen persiapan eksekusi.

## Aspek yang saya setujui

**A. Canonical mapping**

Pemisahan 58 `MAP-*`, `CQ-01`, dan tiga `STAB-EXTRA` sudah tepat. Terutama penerapan Split-Source Rule.

Satu file atau method tidak otomatis berarti satu akar masalah. Apply, undo, rollback dan cleanup dapat memiliki mekanisme kegagalan berbeda.

**B. Prasyarat speaker/paste**

Urutan berikut wajib dipertahankan\:

(Ordering dependency accepted)

**STAB-W1-03**

MAP-016 dan MAP-065

Perbaikan dan verifikasi speaker rename, paste-script, segment preservation dan undo.

**STAB-W1-04**

MAP-064 dan CQ-01

Baru setelah jalur pemanggil valid, kontrak `inject_box()` boleh ditegakkan.

Alasannya langsung terlihat dari source\:

`StoryDocument.inject_box()` hanya menggunakan `seg_texts` ketika jumlahnya sesuai dengan jumlah segment. Jika tidak, terdapat fallback redistribusi teks.

Karena itu mengubah kontrak mismatch lebih dahulu dapat merusak caller yang belum mengirim segment array dengan benar.

**C. Wave 3 tidak boleh otomatis menghapus simbol**

Saya setuju sepenuhnya dengan\:

`VERIFIED-UNREFERENCED != APPROVED-FOR-REMOVAL`

AST tidak cukup untuk membuktikan simbol mati dalam aplikasi Tkinter yang menggunakan callback, binding, compatibility API dan dynamic dispatch.

**D. MAP-025 target correction**

Saya menerima koreksi dari `clone_boxes()` menuju jalur produksi `insert_box()` dan `_records_from_snapshot()`\.

Ini memperbaiki target pemeriksaan agar tidak membangun rencana berdasarkan API yang tidak mewakili jalur pengguna sebenarnya.

### Hal yang perlu diperketat sebelum Proceed

| Bagian blueprint | Penilaian | Catatan |
|--------|--------|--------|
| STAB-W0-02 | Setuju | Pisahkan masalah GC root dan teardown dialog. |
| STAB-W0-03 | Setuju | MTL executor dan poll lifecycle perlu tes terpisah. |
| STAB-W1-01 | Perlu pembatasan | Helper bersama untuk metadata remapping harus diuji agar tidak memperluas perubahan tanpa kebutuhan. |
| STAB-W1-03 | Setuju | Prioritas penting; wajib mempertahankan segment dan transactional undo. |
| STAB-W1-04 | Setuju bersyarat | Golden-fixture preflight wajib sebelum mengganti parser contract. |
| STAB-W1-05 | Setuju | MAP-036 pantas mendapatkan sesi terfokus. |
| STAB-W1-06 | Perlu pembatasan | Mixed-EOL dan rollback cleanup merupakan dua mekanisme berbeda meskipun berada di area XUAT. |
| STAB-W1-07 | Setuju | Pertahankan `find_and_update()` sebagai test-only API. |
| STAB-W1-08 | Terlalu luas | BulkFileDelta, file switching, preferences dan temporary-file cleanup perlu batas pengujian masing-masing. |
| STAB-W1-09 | Terlalu luas | Banyak jalur UID dan provenance; harus dipecah berdasarkan operasi insert, replace, undo dan close. |
| STAB-W1-10 | Terlalu luas | Worker guard, raw bytes, mock hygiene dan deepcopy tidak satu akar masalah. |
| STAB-W1-11 | Setuju | Bundle fingerprint layak menjadi sesi khusus karena menyentuh jaminan integritas penyimpanan. |
| STAB-W2-01 | Setuju | Probe MAP-041 harus dilakukan sebelum mengubah mekanisme pool. |
| STAB-W2-02 | Setuju | Pisahkan startup geometry dari Win32 x64 verification dalam acceptance criteria. |
| STAB-W2-03 | Setuju | Jangan mengubah semua `winfo_ismapped()`\. |
| STAB-W3-01 | Setuju | Read-only, terpisah dari bugfix dan memerlukan charter tersendiri. |

### Governance gate yang belum selesai

(PRE-W1-DOCS still pending)

Pada `8affb7c5`, `docs/project/DECISIONS.md` berakhir pada DEC-16.

Pada current `6176c162` yang saya periksa, ledger keputusan tetap belum memuat DEC-17 sampai DEC-21.

Sementara itu, dokumen\:

`Misora_Stabilization_Blueprints_v2_2/07_DEC17_TO_DEC21_AND_LEDGER_DRAFT.md`

masih berstatus\:

`DRAFT FOR PROJECT LEAD SIGN-OFF`

Artinya\:

- Blueprint boleh menjadi dasar review dan persiapan pengujian.
- DEC-17..21 belum boleh dianggap keputusan yang telah berlaku.
- STAB-W1-01 belum memperoleh otorisasi implementasi dari dokumen tersebut.
- PRE-W1-DOCS harus diselesaikan melalui persetujuan Cornelia dan proses docs-only yang terpisah.

Perlu dicatat juga bahwa STAB-W0-01 sudah tercatat selesai pada `v1.4.15.1` di Project State terbaru. Jadi, baseline Wave 0 berikutnya harus menggunakan baseline internal terbaru yang disetujui, bukan menganggap tiga hygiene failure lama masih aktif.

---

## 7\. Proposed stabilization execution sequence

Berikut urutan prioritas saya. Ini adalah rekomendasi urutan audit dan pengujian, bukan instruksi untuk mulai mengubah source.

Urutan Wave 0 → Wave 1 → Wave 2 → Wave 3. Setiap sesi tetap membutuhkan acceptance criteria dan Proceed tersendiri.

1. **Slice 1 - Wave 0: Tk teardown root-cause verification**
   
   (STAB-W0-02)
   
   Cakupan: MAP-001, MAP-002, MAP-005, MAP-007, MAP-008, MAP-009.
   
   Tujuan: membuktikan referensi objek Tk, global exception hook, thread closure dan siklus GC yang menyebabkan masalah monolithic test discovery.
   
   Acceptance gate: ada reproduksi yang dapat diulang, identifikasi thread yang melakukan finalization, serta hasil perbandingan monolithic dan split test.
2. **Slice 2 - Wave 0: Dialog and worker teardown**
   
   (STAB-W0-03)
   
   Cakupan: MAP-003, MAP-004, MAP-006.
   
   Tujuan: membuktikan lifecycle MTL executor, XUAT cleanup dialog dan Import-from-XUAT worker.
   
   Acceptance gate: tidak ada callback yang menyentuh widget yang telah dihancurkan, tidak ada poll loop tertinggal dan status worker berakhir secara konsisten.
3. **Slice 3 - Wave 1: Multi-file Replace All safety**
   
   (STAB-W1-01)
   
   Cakupan: MAP-010, MAP-011 dan STAB-EXTRA-01.
   
   Tujuan: verifikasi error discovery, lock preservation dan cache reconciliation.
   
   Acceptance gate: unreadable candidate tidak dianggap clean; locked box tidak boleh berubah; backup dapat dipakai untuk pemulihan; cache sesuai dengan disk.
4. **Slice 4 - Wave 1: AST, segment and undo integrity**
   
   (STAB-W1-03 → STAB-W1-04)
   
   Cakupan: MAP-016, MAP-065, MAP-064 dan CQ-01.
   
   Tujuan: memastikan perubahan speaker, paste dan undo/redo mempertahankan segmen secara persis.
   
   Acceptance gate: snapshot sebelum dan sesudah Undo/Redo identik; mismatch contract tidak boleh merusak dokumen; tidak ada phantom undo entry ketika mutasi gagal.
   
   MAP-036 dapat memperoleh sub-sesi AST tersendiri sebelum Wave 1 dinyatakan selesai.
5. **Slice 5 - Wave 1: XUAT mixed-EOL and cleanup integrity**
   
   (STAB-W1-06)
   
   Cakupan: MAP-023, MAP-024, MAP-033, MAP-034, MAP-037.
   
   Tujuan: memverifikasi indexing, batch sync, cleanup dan rollback terhadap file XUAT dengan campuran CRLF/LF.
   
   Acceptance gate: tidak ada neighboring key yang hilang, seluruh line ending yang tidak berubah tetap identik, serta kegagalan rollback dilaporkan secara jujur.
6. **Slice 6 - Wave 1: Transaction, identity and persistence safety**
   
   (STAB-W1-07 → STAB-W1-11)
   
   Ini adalah tranche beberapa sesi independen, bukan satu patch gabungan.
   
   Cakupan: MAP-012-015, MAP-017-022, MAP-025-032, MAP-038-039, MAP-060 dan MAP-063, termasuk pemeriksaan MAP-021.
   
   Urutan internal yang disarankan\:
   
   - BulkFileDelta, failed file switching dan checkpoint.
   - JP-key provenance dan structural operations.
   - BatchTranslate identity guard.
   - XUAT key normalization dan indexing.
   - Bundle fingerprint sebagai sesi tersendiri.
   
   Acceptance gate: tidak terjadi silent state divergence; setiap document identity terjaga; perubahan eksternal terhadap bundle dapat dideteksi; bundle 7-gate tetap utuh.
   
   MAP-018/019 dan STAB-EXTRA-02 harus memiliki pengujian tersendiri supaya bukan sekadar ikut lolos bersama pengujian rollback.
7. **Slice 7 - Wave 2: UI lifecycle verification**
   
   (STAB-W2-01 → STAB-W2-03)
   
   Cakupan: MAP-040-046.
   
   Prioritas\:
   
   - T-03 primary root cause.
   - MAP-041 card-recycling pre-flight probe.
   - T-08a startup geometry dan Win32 x64.
   - T-08b snap-half behavior.
   - Disposition lima lokasi `winfo_ismapped()` dan MAP-046.
   
   Acceptance gate: satu active card secara visual, startup dapat dipulihkan dari posisi off-screen dan kontrol penting dapat diakses pada konfigurasi layar yang disetujui.
8. **Slice 8 - Wave 3: Conservative dead-code verification**
   
   (STAB-W3-01 · Separate charter)
   
   Cakupan: MAP-050-056 dan STAB-EXTRA-03.
   
   Acceptance gate\:
   
   - Kandidat memiliki bukti referensi yang lengkap.
   - Dynamic dispatch dan test-only API telah diperiksa.
   - `VERIFIED-UNREFERENCED` dipisahkan dari izin penghapusan.
   - Tidak ada penghapusan source dalam sesi verifikasi ini.

**Catatan\:** Tranche Slice 6 sengaja memiliki sub-sesi terpisah. Tidak boleh diwujudkan menjadi satu perubahan besar hanya untuk mengejar penyelesaian Wave 1.

---

## 8\. Verification boundary

Penting untuk membedakan apa yang sudah saya periksa langsung dan apa yang masih merupakan bukti dari reviewer sebelumnya.

### A. Direct source inspection performed

(Source-observed)

| File | Area yang diperiksa |
|--------|--------|
| `AGENTS.md` | Governance, save/close, worker dan release rules |
| `PROJECT_STATE.md` | Baseline, test debt, lifecycle T-03 dan Wave 0 update |
| `docs/ai/CONTEXT_ROUTER.md` | Context dan evidence policy |
| `docs/project/OPEN_ISSUES.md` | T-03, T-08a/b, MAP ledger dan Wave 3 |
| `docs/project/DECISIONS.md` | DEC-01..16 serta PRE-W1-DOCS gate |
| `docs/architecture/MISORA_SYMBOL_INDEX.md` | Indexed revision, source fingerprint dan navigasi AST |
| `misora.py` | Teardown, speaker rename, navigation, Replace All, BulkFileDelta, XUAT target handling, dialog workers dan BatchTranslate |
| `core/story_ast.py` | `inject_box()`, snapshot/insert, multi-segment behavior dan voice-cue span |
| `core/bundle_io.py` | Bundle loader, raw-byte accessor dan atomic-save pipeline |
| `core/text_encoding.py` | Newline detection dan encoding metadata |
| `core/xunity_sync.py` | JP-key registry, `find_and_update()` dan batch sync |
| `core/xuat_cleanup.py` | Empty detection dan rollback reporting |
| `core/xuat_index.py` | File decoding dan index population |
| `misora_parts/` | Seluruh 17 source fragments, dibandingkan dengan Editor Git blob |

### B. Read from existing audit artifacts, not independently reproduced

These items remain dependent on earlier report evidence\:

- Original eight Windows T-03 screenshots/reproductions.
- Actual `Tcl_AsyncDelete` process-abort reproduction.
- Exact XUAT data-loss scenarios under Windows.
- UnityPy behavior against the proprietary real story bundle.
- Dead-code whole-repository dynamic-reference verification.
- Win32 `HMONITOR` behavior on actual 64-bit Windows.
- Exact T-08b visual clipping under the approved Windows configuration.
- Full set of 58 findings' runtime acceptance tests.

### C. Not performed in this review

(Not executed)

No local Windows application session was started. I did not run\:

- `python -m unittest discover`
- Windows manual QA
- Actual proprietary UnityPy fixture tests
- A fresh Vulture or Ruff scan
- A full multi-file Replace All failure injection suite
- The MAP-065 six-step Undo/Redo probe
- A fresh XUAT mixed-EOL destructive-write probe

No source, tests, configuration, version, commits or pushes were changed.

---

## 9\. Final independent assessment

# Gemini Blueprint v2.2

**Architecture of audit map** (Accept)

**Evidence separation** (Accept)

**Feature-freeze discipline** (Accept)

**Wave ordering** (Accept with conditions)

**Scope of several Wave 1 sessions** (Needs tightening)

**Wave 1 governance prerequisite** (Pending)

---

**Overall recommendation**

(READY FOR PROJECT LEAD REVIEW)

The blueprint is suitable as the primary stabilization planning reference. It is not blanket authorization to implement all 58 entries.

### What I would report to Cornelia

The most valuable outcome is that we now have a traceable separation between actual source defects, conditional risks, incorrect AI explanations, harmless technical debt and accepted project limitations.

My three highest-priority areas for the next independent review are\:

1. **Tk teardown\:** establish the actual source of the monolithic discovery abort before making lifecycle changes.
2. **AST and XUAT integrity\:** protect multi-segment story data and mixed-EOL translation dictionaries.
3. **Transaction and identity safety\:** ensure undo, Replace All, locks and original-JP associations cannot leave disk and memory inconsistent.

T-03 is already a confirmed user-visible problem, but its primary root cause should be addressed separately from the still-unproven pool-recycling theory.

**Final authority boundary\:** this review supplies technical findings, severity reassessment and verification priorities. Cornelia retains exclusive authority over Proceed, implementation approval, commit and push.

Primary reference: [Gemini Stabilization Blueprints v2.2](https://github.com/ImaterialC/Misora-Reference/tree/main/Misora_Stabilization_Blueprints_v2_2?utm_source=chatgpt.com) · [Canonical Master Audit Map](https://github.com/ImaterialC/Misora-Reference/blob/main/audit_post_t04/MASTER_AUDIT_MAP.md?utm_source=chatgpt.com) · [Pinned Open Issues](https://github.com/ImaterialC/Misora-Editor/blob/8affb7c53b6af6047ace423c7e4d830a978eb644/docs/project/OPEN_ISSUES.md?utm_source=chatgpt.com)



---
Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)