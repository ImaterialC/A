# Independent adversarial audit — Kyouka PR #169 (Stage 4 / v1.0.116)

**Verdict: POLISH REQUIRED — do not merge this head.**

**Findings:** 3 P1, 2 P2. No P0 established. P1 denotes a release-blocking correctness/safety defect; P2 denotes a robustness or evidence gap to close before claiming full compliance. Severity is the reviewer's assessment, not a GitHub status.

## 1. Scope and identity

- Repository: [ImaterialC/Kyouka-Asset-Explorer-Beta](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta)
- [PR #169](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/169): open, draft, unmerged, reported mergeable.
- Head: `codex/stage4-1.0.116` @ `83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9`.
- Base: `main` @ `cd97ae0a71ccf49f789fbb42ab6d36f48358e6c8` (target release v1.0.116, not a target branch).
- GitHub compare: three commits ahead, zero behind; merge base equals requested base; 27 changed files.
- Review date: 2026-12-14. Read-only: no repository edits, comments, approvals, merges, CI reruns or branch changes.
- Evidence: GitHub PR metadata, exact-ref file content and compare/patch results, workflow job results and decoded logs. All source line references below refer to the specified head. No local execution of the repository or independent Windows/Ubuntu reproduction; contrast ratios independently computed from the supplied sRGB values.

## 2. Exact-head CI: FAIL

GitHub Actions run lookup for the requested head returned the following runs. The validation jobs explicitly checked out `5e4ec5281acfad68d81daa8554b2b76d6d6aac47`, the synthetic PR merge of `83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9` into `cd97ae0a71ccf49f789fbb42ab6d36f48358e6c8`. This is exact-head-associated PR validation, not a detached checkout of the raw head itself.

| Job | Result | Evidence |
|---|---|---|
| Python quality checks | **FAIL** | [Run 49223989439](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989439) |
| Validate (windows-latest) | **FAIL** | [Job 151431889775](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989439/job/151431889775): 869 tests, 3 failures, 25 skipped (115.778 s); unit test step failed |
| Validate (ubuntu-latest) | **PASS** | [Job 151431889348](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989439/job/151431889348): 869 tests, 45 skipped, no failures (28.794 s) |
| Publish AI Code Slices Mirror / publish | **PASS** | [Run 49223989893](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989893), [job 151431891030](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989893/job/151431891030) |

Both validation jobs passed dependencies, UnityPy verification, compilation and GUI/asset imports. The PR description's reported 365 focused passes do not override the failed full Windows suite.

Windows failure details from the job log at 06:05:25 UTC:

| Test | Exact assertion | Actual |
|---|---|---|
| `test_cleanup_rejects_shared_paths_and_cancel_during_final_digest` | `tests/test_pipelined_dataminer.py:248`, `assertTrue(cancel.is_set())` | False |
| `test_cleanup_requires_fresh_verified_outputs_and_a_clean_terminal_run`, `success` | same file:200, `assertFalse(raw.path.exists())` | True |
| same test, `locked` | same file:210, `assertTrue(any("in use" in line for line in logs))` | False |

Both cleanup test methods pass on Ubuntu. Windows real-Tk footer and compact dialog tests pass; their Ubuntu counterparts are skipped for lack of DISPLAY. The Riri publication is not a substitute for test success.

## 3. Release-blocking findings

### P1-01 — Windows cleanup fails to reach the normal deletion/cancellation boundary

**Status:** CI-confirmed regression; root cause hypothesis source-supported, not independently reproduced.

Evidence:
- [`src/raw_cleanup.py:89-115`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/raw_cleanup.py#L89-L115): the root and target set are resolved, but `_checked_path()` compares `path.absolute()` to the resolved root and then rejects any spelling difference from `resolve(strict=True)`.
- [`src/raw_cleanup.py:117-134`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/raw_cleanup.py#L117-L134): path/stamp/integrity exceptions cause silent candidate rejection.
- [`src/path_safety.py:54-60,82-91`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/path_safety.py#L54-L91): existing code explicitly normalizes Windows extended-length prefixes and preserves caller short/long aliases while checking canonical containment.
- [`tests/test_pipelined_dataminer.py:114-118,165-210,223-253`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/tests/test_pipelined_dataminer.py#L108-L253): temporary roots, intended unlink failure, and final-digest cancellation hook. The Windows log contains a short-form runner temporary directory (`RUNNER~1`).

Analysis: the three failures are consistent with premature rejection before final verification/unlink. Windows short versus long spelling, extended path prefix, or another `_stamp`/integrity predicate must be distinguished with instrumentation; the logs do not establish which predicate failed. The path implementation is independently suspect because a legitimate alias is treated like redirection. Current behavior is fail-closed in the observed cases, not proof that cancellation is unsafe or that files were deleted unexpectedly on Windows.

Required fix: canonicalize benign Windows aliases consistently, while explicitly refusing symlink/junction/reparse traversal and preserving root/identity checks. Do not simply remove the redirection guard or relax inode/hard-link checks. Add diagnostics for rejected candidates and targeted Windows tests for ordinary paths, short/long names, extended prefixes, links, real cancellation at the final digest, and locked deletion. Require all three existing failing assertions to pass on the corrected head.

### P1-02 — Corrupt Unity object can be silently excluded from deletion eligibility

**Status:** source-confirmed unsafe control flow; minimal fixture reproduction not executed.

Evidence:
- [`src/files/bundle_file.py:387-397`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/files/bundle_file.py#L387-L397): a read error is logged as warning, then returned as `skipped`, not raised or reported as a conversion failure.
- [`src/asset_bundle.py:628-642`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/asset_bundle.py#L628-L642): skipped objects increment `skipped`; only exceptions populate `errors`.
- [`src/dataminer.py:438-450,481-486,4082-4119`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/dataminer.py#L4082-L4119): extracted/ignored/errors are transported; warnings are emitted, but only worker errors veto the result before nomination.
- [`src/raw_cleanup.py:136-152,175-195`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/raw_cleanup.py#L136-L195): positive converted count and enough stamped outputs are sufficient; skipped count and warning reason are not considered.

Counterexample: a fresh bundle contains two selected, enabled objects. One image/text object writes successfully; the other has a read error and returns `skipped`. Assuming clean scan/inventory and no other failures, result is `converted=1`, `skipped=1`, `errors=[]`, one valid output. Cleanup accepts it and can delete the only raw source of the unreadable object. This violates the requirement to preserve errored files. Intentional filtering and benign skips need not be treated as errors, but a corrupt/unreadable selected object must veto deletion.

Required fix: propagate structured unsafe extraction outcomes (or an explicit cleanup veto) from object readers, including equivalent warning-only failure paths in MonoBehaviour extraction/collection. Preserve existing legitimate filtering semantics; do not parse human-readable log strings as deletion proof. Regression: mixed success + corrupted object retains original, while a fully successful eligible bundle is still removed. Repeat for real process and thread workers.

### P1-03 — One-run consent is not reset across unrelated runs

**Status:** source-confirmed lifecycle gap; manual GUI reproduction not executed.

Evidence:
- [`src/gui.py:9892-9916`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/gui.py#L9892-L9916): standard download consumes consent correctly before dispatch.
- [`src/gui.py:8859-8898`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/gui.py#L8859-L8898): generic run startup resets cancellation and telemetry, but not raw consent.
- [`src/gui.py:8751-8822,9159-9188`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/gui.py#L8751-L8822): busy state disables/restores widgets, completion/error calls `_set_busy(False)`, which re-renders the workspace but does not unconditionally clear the BooleanVar.
- [`src/gui.py:3800-3812,10569-10601,10655-10676`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/gui.py#L10569-L10676): consent sync clears only if standard eligibility is lost; local converter and retry launch via generic background runner.

Scenario: check cleanup in a valid standard Filter workspace, navigate to Local Converter without changing the Download workspace, run a local conversion (which does not receive cleanup consent), return to unchanged eligible Filter workspace. No unconditional reset exists at that run boundary, so a checked destructive choice can remain for a later download. This does not imply local conversion deletes raw files; it is stale authorization for a subsequent standard run. The requirement explicitly says reset after every run.

Required fix: clear at the common accepted-run boundary (after capturing the standard run's immutable boolean), and defensively at terminal paths. Verify local, retry, preview and other background operations, startup errors, cancellations, and ordinary preset/filter transitions. Decide and document whether preview is exempt from the every-run rule if desired; do not silently exempt it.

## 4. Additional P2 findings

### P2-01 — Committed byte total is best effort, not an invariant

[`src/dataminer.py:4516-4524`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/dataminer.py#L4516-L4524) increments `downloaded`, then reads the current destination's size in the parent after the download future resolves. If the file is removed or changed between commit and stat, the displayed total can be incomplete or wrong. Failure is logged but not represented in summary state; the dialog presents a normal size. The test at `tests/test_pipelined_dataminer.py:255-274` explicitly expects an incomplete-size warning for unavailable stat. This is not a normal-path arithmetic error, but falls short of unconditional exact committed accounting.

Recommendation: return verified committed byte count as immutable metadata from the downloader/commit operation and consume it once per completed target. If preserving the existing contract, expose incomplete accounting in the summary/UI instead of implying exactness. Test missing/replaced destination after commit, cancellation after commit, and merged retries. Do not subtract cleanup bytes.

### P2-02 — Real writer/process-pool cleanup coverage insufficient for universal certification

[`tests/test_pipelined_dataminer.py:138-180`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/tests/test_pipelined_dataminer.py#L138-L180) uses mocked sound download/conversion and explicit `note_output`, forces multiprocessing off; `:220-253` directly exercises `RawCleanup`. These tests are useful but do not establish actual writer-to-spawn-worker-to-parent cleanup behavior for all supported types. Source structure supports transport (section 5), and CI exercises many other conversion tests, but an exhaustive real-writer deletion matrix was not established by this audit.

Add parameterized integration tests for actual image, story/text/skeleton, MonoBehaviour JSON, sound (including multiple subsongs), movie output, process-spawn and thread modes, and canceled/failed/partly skipped/no-write variants. Include output collision and change-after-stamp cases. Use small local fixtures and mocked CDN only; exercise actual output installation and recording. Keep failure paths non-destructive.

## 5. Raw cleanup and byte accounting contract matrix

| Requirement | Assessment | Exact-head evidence |
|---|---|---|
| Append committed count, default zero | PASS (structure) | `src/dataminer.py:144,4516-4531` |
| Exclude skipped, failed, cancelled downloads from byte total | PASS (status branches) | `src/dataminer.py:4532-4566` |
| Offline conversion has no committed download increment | PASS on inspected conversion path | `src/dataminer.py:2805-2890`, counter at `4516-4524` |
| Merge retry and GUI aggregates | PASS | `src/dataminer.py:2243-2250`; `src/gui.py:7746-7756` |
| Cleanup cannot reduce counted bytes | PASS | count precedes cleanup; unlink occurs in `src/raw_cleanup.py:195`; post-run call `src/dataminer.py:4463-4482` |
| Exact bytes if destination stat changes/fails | PARTIAL | P2-01 |
| Opt-in only in standard Filter download | PASS on dispatch | `src/gui.py:9892-9916`; default false `src/dataminer.py:2155-2159,3265-3269` |
| Queue/Delta exact targets | PASS on default-off and identity gate | `src/dataminer.py:1724` pipeline entry, `3348-3355` excludes `target_identities`; GUI excludes active queue `9896` |
| CDB/SIG | PASS on two independent gates | `src/dataminer.py:3350-3353` excludes CDB batch; `4521-4522` rejects CDB/SIG path before nomination |
| Retry, offline, CLI | PASS on inspected default-off design; not independently executed | retry calls `src/dataminer.py:2494,2642`; offline separate worker path `2805,2874-2879`; `datamine()` opt-in defaults false; no CLI file changed in compare |
| Skipped raw files | PASS | only `downloaded` enters `cleanup.downloaded`; `4532-4536` can convert skipped raw without nominating it |
| Failed download/conversion, scan/inventory failure | PASS for reported errors; FAIL for hidden corrupt-object skip | `src/dataminer.py:4463-4468`, P1-02 |
| Failed-task retention | PASS (source) | `src/dataminer.py:4477-4482` holds thread/process locks while reading queue and removing; `src/raw_cleanup.py:160-174` matches pending raw key or local path |
| Cancellation and close | PASS in design, Windows runtime FAIL | `src/raw_cleanup.py:14-37,168-195`; `src/gui.py:788,9277-9282,10952-10960`; P1-01 |
| Positive verified derivative output | PASS for stamped successful writes; PARTIAL for corrupted selected object and cross-platform integration | `src/raw_cleanup.py:48-75,136-152,175-185`; P1-02/P2-02 |
| Duplicate targets, shared derivatives, changed original/output | PASS in inspected tracked-path design | `src/raw_cleanup.py:89-107,121-132,147-151,175-185`; bounded limits `40-42,69,144-146` |
| Transient checkbox reset on standard run | PASS | `src/gui.py:9892-9901` |
| Reset on target/applied preset/mode changes | PASS for inspected applied transitions | `src/gui.py:3734-3735,3852-3857,3875-3882,6788-6803,7026-7054,7528-7533`; `src/ui/download_right_panel.py:396-403` |
| Reset after every run | FAIL | P1-03 |
| No persistence in config/presets | PASS (schema inspection) | Tk BooleanVar only `src/ui/download_right_panel.py:1428-1433`; `src/config.py:251-332,374-384` serializes RuntimeSettings dataclass, which contains no cleanup field; `src/preset_store.py:165-217,294-323` normalizes explicit recipe fields and drops unknown fields |

Cancellation semantics: `RunCancellation.commit_cleanup()` makes acceptance of cancellation and commitment of cleanup mutually exclusive. Cancellation accepted before the first irreversible operation prevents all cleanup; a request after commit is intentionally not accepted, with GUI showing `Finishing verified cleanup...`. Close delegates to the same gate and waits. This is a commit-boundary guarantee, not an unconditional ability to undo already completed unlink operations. General external filesystem modification remains outside that gate: stamp/digest recheck followed by pathname unlink is not a filesystem-atomic compare-and-delete. Avoid claiming safety against hostile concurrent filesystem writers; no exploit or such threat model was established here.

### Worker transport and output writer inventory

`src/dataminer.py:399-409` opens the `capture_outputs()` context **inside** each selected worker; output metadata is returned in the result as plain tuples/lists rather than trying to transfer ContextVars across process boundaries. `:493-512,628-680` shows thread wrapper and spawn process submit paths, `:4204-4205` appends the opt-in payload flag only for nominated fresh originals; `:4116-4118` hands clean results to the parent. `src/raw_cleanup.py:56-75` resets context in `finally` and marks unverifiable output conservatively.

| Writer | Head evidence | Result |
|---|---|---|
| Bundle image | `src/files/bundle_file.py:436-445,457-473` | writer returns then records installed image |
| Bundle script/text/story/skeleton | `src/files/bundle_file.py:446-455,475-530` | records successful write; story deserialization fallback raises, so not mistaken for normal success |
| Structured MonoBehaviour JSON | `src/monobehaviour_extractors.py:1189-1195` | records after atomic JSON writer |
| Sound | `src/files/sound_file.py:293-299` | records each staged output installed by replace |
| Movie | `src/files/movie_file.py:196-200` | records after staged output replaces final target |

These hooks establish the intended transport for supported writer families, not end-to-end runtime proof for every subtype. P1-02 and P2-02 prevent universal approval.

## 6. Telemetry, layout, accessibility, and completion dialog

### Per-file DL — PASS for ordinary transfers

- [`src/progress_telemetry.py:337-361`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/progress_telemetry.py#L337-L361): filters unknown and settled targets and ignores in-flight entries at cancelled/failed/completed terminal states; selects lowest token among deduplicated matched targets; calculates known-size fraction, unknown-size estimate capped at 95%; no active transfer means zero, except clean terminal completion with download targets means one.
- `src/progress_telemetry.py:343-345` deduplicates by greater bytes-written per target; oldest token rule applies after this step. Simultaneous duplicate same-target transfers are not demonstrated by the normal-path test; if supported, define tie/reset semantics explicitly.
- `src/progress_telemetry.py:117-122,441-446` adds and returns active-file metadata; `src/ui/progress_telemetry.py:600-619` uses it for filename/byte detail, other transfer count, unknown size, terminal and local-only display.
- `tests/test_progress_telemetry.py:784-798` asserts deterministic order under mailbox reorder, retry reset, settled handoff and unknown cap. The work-unit total vs per-file DL test passes both OSes. Total and Conv remain separate calculations; per-file DL is intentionally not monotonic over successive files.

### Five-column alignment — PASS on Windows real-Tk; Ubuntu display coverage unavailable

`src/ui/progress_telemetry.py:753-815`: Total row has columns 0–4 (label/bar/percent/tray/cancel); secondary rows share label column 0 and expanding bar column 1, details spanning columns 2–4. Visibility management uses grid/grid_remove (`:484-511`).

`tests/test_progress_telemetry.py:1966-1974,2004-2057` creates a 980x680 root and separate scaling-2.0 footer; checks requested width <=960, mapped bars, equal root X/width, distinct Y, hidden subbars. `test_real_tk_smoke_skipped_when_headless` passed Windows and was skipped on Ubuntu for no display. This is strong CI evidence of alignment at the requested test geometry, not an independent screenshot or exhaustive full-application clipping check. The high-DPI test uses a standalone footer and a representative detail string.

### WCAG AA requested colors — PASS (7/7)

Independent computation: convert sRGB channels to linear using the 0.04045 threshold, relative luminance = `0.2126 R + 0.7152 G + 0.0722 B`, contrast = `(Llighter+0.05)/(Ldarker+0.05)`. Ratios rounded only for display; acceptance uses unrounded ratio >=4.5.

| Use | Foreground | Background | Ratio | AA |
|---|---|---|---:|---|
| Danger tooltip | `#991B1B` | `#FFF5F5` | 7.77:1 | PASS |
| Downloaded | `#6C5CE7` | `#FFFFFF` | 4.86:1 | PASS |
| Converted | `#C42C77` | `#FFFFFF` | 5.28:1 | PASS |
| Total Size | `#A36200` | `#FFFFFF` | 4.88:1 | PASS |
| Skipped | `#64748B` | `#FFFFFF` | 4.76:1 | PASS |
| Failed DL | `#C62828` | `#FFFFFF` | 5.62:1 | PASS |
| Failed Conv | `#B45309` | `#FFFFFF` | 5.02:1 | PASS |
| Additional: zero failures muted | `#766D89` | `#FFFFFF` | 4.86:1 | PASS |

Actual source application: [`src/gui.py:472-476,558-564`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/gui.py#L472-L476) centralizes danger palette and marker classification; `src/ui/download_right_panel.py:701-705,941-967,1323-1328,1434-1440` covers CDB Skip Any (still verifies size/MD5), overwrite, signature bypass, existing-file modes and raw deletion. `src/ui/progress_telemetry.py:844-850` marks cancel. Both jobs pass `test_danger_tooltip_marker_and_wcag_contrast`. Completion color literals at `src/ui/completion_dialog.py:107-111,294-327` use white stat cells. This check covers requested text color pairs, not all application colors or non-text contrast.

### Compact dialog and GIF fallback — PASS (source + Windows CI)

- [`src/ui/completion_dialog.py:183-408`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/ui/completion_dialog.py#L183-L408): content uses grid throughout, six counters in fixed 2x3 (`:288-328`); actions dedicated row 5; CDB optional bounded/scrollable details. `:37-39` formats committed bytes with 1024-based MB/GB labels and 1000 MB threshold; no issue with requested total size representation, though MiB/GiB labels would be more technically precise.
- `:10-13,129-145` uses default uniform `random.choice` between Done1 and Done2 per dialog and orders the other asset second. Explicit gif_path override intentionally bypasses random/cross-fallback, useful for tests. `:472-546` tries each candidate, fails over on missing/decoding exceptions and uses static banner when none succeeds; frame decoding bounded and sized to available display.
- `tests/test_completion_popup_and_tray.py:426-443` exercises both chooser branches and corrupt/missing fallback; `:917-945` real Tk at 980x680 and scaling 2.0 checks both GIF variants, with/without CDB, mapped actions/counters and dimensions. Windows log explicitly passes `test_compact_grid_and_mapped_actions_at_150_percent`, `test_bundled_gifs_preserve_loop_and_each_fit_the_frame_and_byte_budget`, real-Tk Done1 and high-DPI CDB tests. Ubuntu passes bundled GIF budget check but skips the real-Tk tests (no DISPLAY). I did not independently decode the raw binary assets or verify exact PR-description GIF byte/frame/duration numbers.

## 7. Minimal correction and acceptance gates

1. Fix Windows safe path/identity normalization; reproduce all three failures with explicit candidate-rejection diagnostics. Keep link/junction/hard-link/containment checks strict.
2. Add structured cleanup eligibility veto for unreadable/corrupt selected objects and partial unsafe extraction. Preserve legitimate filtered/disabled/no-overwrite behavior without treating corruption as harmless skip.
3. Consume/reset consent at a common accepted-run boundary and terminal paths; test unrelated local/retry and error/cancel runs with standard Filter consent preselected. No persistence or expansion of opt-in scope.
4. Close accounting certainty gap and extend real-writer integration coverage in both worker modes. Add display-backed Ubuntu UI validation (e.g. an explicit Xvfb test job), or record that runtime geometry is Windows-only evidence.
5. Require new corrected-head Windows and Ubuntu quality checks to pass, and inspect actual checkout SHA/base in logs. Re-audit the correction diff only after fixing above. Do not merge other changes or widen Stage 4.

**Final verdict: POLISH REQUIRED.** UI and color work is materially sound in the inspected paths, but exact-head Windows CI is red and destructive cleanup does not yet satisfy the complete safety/consent contract. No P0 is established; the P1 findings alone are sufficient to withhold approval. No claim is made that all unsupported runtime combinations were executed or that a particular Windows path predicate has been proven to be the sole root cause.
