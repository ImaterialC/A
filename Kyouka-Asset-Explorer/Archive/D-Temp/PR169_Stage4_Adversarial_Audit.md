# Independent adversarial audit — Kyouka Stage 4 / PR #169

**Disposition: REQUEST CHANGES — do not mark v1.0.116 release-ready.**  
**Audit date:** 2026-12-14 (Asia/Jakarta)  
**Scope:** read-only; no commits, comments, merges, reruns or repository changes.  
**Repository:** [ImaterialC/Kyouka-Asset-Explorer-Beta](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta)  
**PR:** [#169](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/169), draft/open, mergeable (GitHub metadata; mergeability is not approval).  
**Head:** `83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9` (`codex/stage4-1.0.116`)  
**Base:** `cd97ae0a71ccf49f789fbb42ab6d36f48358e6c8` (`main`, v1.0.115); v1.0.116 is the intended release version, not the PR base branch.

## 1. Executive verdict

The head and base match the requested audit target. The PR contains 27 changed files, 3 commits, +1054/-253 lines per GitHub. The Riri `pr169-ai-slices` [map](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/pr169-ai-slices/ai-code-slices/00_MAP.md#L8) explicitly declares the exact head and `Dirty: false`. I used its original-line mappings and targeted canonical range reads; all source line numbers below refer to the pinned head, not mirror-relative lines.

The decisive blocker is **real Windows CI failure**, not merely a theoretical portability concern. A second blocker is an identifiable path where a partially extracted bundle with a corrupted object is accepted as a cleanup candidate. The opt-in is generally well isolated and the GUI cancellation gate is sound for normal single-app use. However, cleanup's file identity checks are not an atomic filesystem transaction and the failure-queue validation is insufficient for a destructive decision under malformed-but-parseable data. Do not weaken fail-closed checks just to get Windows green.

### Findings register

| ID | Severity | Status | Summary |
|---|---|---|---|
| F01 | P1 | CI-confirmed; root-cause hypothesis | Windows cleanup does not run in three regression scenarios; path normalization is the leading suspect |
| F02 | P1 | Code-confirmed | Corrupted selected bundle object is counted as a skip, allowing raw deletion after another object succeeds |
| F03 | P1 | Conditional race | Path/identity check followed by pathname unlink is vulnerable to concurrent replacement; derivative identity has a similar check/use gap |
| F04 | P1 | Code-confirmed validation gap | Retry records with missing/unusable identity can pass JSON loader and fail to veto deletion |
| F05 | P2 | Code-confirmed lifecycle gap | Consent remains armed after preflight aborts or unrelated runs/unlock when the standard capability remains active |
| F06 | P2 | Code-confirmed semantic gap | Total Size samples a mutable destination after the downloader returns, and can silently undercount in the dialog |
| F07 | P2 | Conditional / API edge | Duplicate or repeated canonical transfer IDs can suppress an active transfer; dedup tie-break uses bytes/order rather than token |
| F08 | P2 | Code-confirmed UI edge | Danger text normalization can cause repeated hide/reschedule when a provider returns a noncanonical warning prefix |
| V01 | Release gate | Evidence gap | Actual spawn-path cleanup capture integration not proven by the existing generic spawn tests |

Severity convention: P0 = catastrophic/widespread destructive failure demonstrated; P1 = release blocker or credible loss of retained originals in an accepted run; P2 = bounded UX, reporting, lifecycle or defensive correctness issue. No P0 is established by this audit. P1 conditional races are not claims that a normal single-process run already reproduced corruption. Some P2 issues are inherited behavior exposed by the new feature rather than proven regressions from the base.

## 2. Exact-head independent CI evidence

[Python quality checks run 49223989439](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989439) was fetched using the exact head. Completed with **failure**.

| Job | Result | Evidence |
|---|---|---|
| [Validate (ubuntu-latest)](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989439/job/151431889348) | PASS | 869 tests, 45 skipped, 28.794 s |
| [Validate (windows-latest)](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989439/job/151431889775) | FAIL | 869 tests, 3 failures, 25 skipped, 115.778 s |
| [Riri Publish AI Code Slices Mirror](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/49223989893) | PASS | workflow success; mirror source SHA matches |

Windows compile/import/dependency steps passed; unit tests failed. The PR author's report of 365 focused passes does not supersede this later full CI evidence. No tests were independently executed against a local checkout in this audit; CI logs were independently retrieved and examined.

### F01 — P1: Windows cleanup path regression (confirmed)

Sources: [src/raw_cleanup.py:48–53, 89–115, 117–134](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/raw_cleanup.py#L89-L134); [tests/test_pipelined_dataminer.py:198–218, 220–253](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/tests/test_pipelined_dataminer.py#L198-L253).

Windows job logs at 06:05:25 UTC show:

```text
FAIL test_cleanup_rejects_shared_paths_and_cancel_during_final_digest
  line 248: assertTrue(cancel.is_set()) — False is not true
FAIL test_cleanup_requires_fresh_verified_outputs_and_a_clean_terminal_run (scenario='success')
  line 200: assertFalse(raw.path.exists()) — True is not false
FAIL test_cleanup_requires_fresh_verified_outputs_and_a_clean_terminal_run (scenario='locked')
  line 210: assertTrue(any("in use" in line for line in logs)) — False is not true
FAILED (failures=3, skipped=25)
```

These failures share an upstream symptom: the final digest/unlink path appears not to be reached. `RawCleanup.__init__` resolves root and raw targets, while `_checked_path` first compares `path.absolute()` against the resolved root, then rejects any difference from `resolve(strict=True)`. Windows logs show runner paths such as `C:\Users\RUNNER~1\AppData\Local\Temp\...`; 8.3 short-path expansion can produce a different lexical path for the same real directory. The path is then silently ignored by `downloaded()` (lines 133–134). A second candidate is the platform-dependent inode/link-count check in `_stamp()` (48–53). The CI failure is certain; exact cause requires Windows instrumentation of absolute/resolved paths, `relative_to`, and stat fields. Do not claim the short-name hypothesis as a proven diagnosis.

**Correction:** normalize benign path aliases consistently while separately rejecting genuine reparse-point/symlink/junction traversal. Preserve containment, single-link, identity and digest requirements. Expose a bounded reason when a candidate is rejected. Run the existing three assertions plus short/long alias tests, real junctions, symlinks, hard links, case variants and inaccessible paths on native Windows. Do not simply compare two resolved paths and call it symlink-safe.

## 3. Raw deletion architecture and adversarial cases

### 3.1 Trace of ordinary standard Filter cleanup

1. `src/gui.py:9892–9917`: snapshot capability/settings, compute explicit consent, clear the checkbox, pass the boolean to `Dataminer.datamine`.
2. `src/dataminer.py:2158, 2204–2224`: defaults false; gates opt-in on preview inventory errors and passes scan failures to pipeline.
3. `src/dataminer.py:3284–3304, 3348–3355`: build targets; cleanup only if explicit true, conversion enabled, no CDB, no exact-target identity mapping and no relevant initial scan/inventory error.
4. `src/dataminer.py:4366–4382, 4516–4536`: only `downloaded` results (not skip) and enabled kinds are nominated; CDB/sig path guard is explicit. `RawCleanup.downloaded` snapshots unique in-root nonempty raw file and digest.
5. `src/dataminer.py:4195–4205, 399–409`: only nominated items get an eighth `True` payload field; worker captures writes into ordinary tuple/list metadata.
6. `src/dataminer.py:4116–4119`, `src/raw_cleanup.py:136–152`: successful worker results with positive converted count and adequate output stamps become cleanup candidates.
7. `src/dataminer.py:4418–4434, 4463–4482`: after worker shutdown, index save, failed queue flush and error veto checks, hold both failed-task locks, reload records, invoke `remove_verified`.
8. `src/raw_cleanup.py:168–197`: veto retry identities, check derivative stamps and paths, rehash raw, recheck raw stamp, acquire cancellation commit gate once and unlink. No worker receives deletion authority.

This separation is a substantial positive. Existing raw files skipped by the downloader, no-conversion targets, all-zero conversions, CDB files/signatures, duplicate raw destinations and ordinary conversion errors are not nominated for this feature. Note that pre-existing content-profile filtering can itself remove newly downloaded nonmatching bundles (`src/dataminer.py:3618–3626`); do not conflate that separate policy with the new cleanup switch or assert that all raw deletion everywhere is newly gated by Stage 4.

### 3.2 Cancellation and X/close handling — normal GUI path PASS

- `src/gui.py:788` constructs `RunCancellation()`; `_run_in_background` clears the same object at 8878 and passes it at 8950. No replacement with a plain `Event` occurs in this inspected launch path.
- `src/dataminer.py:3302–3304` uses the supplied event verbatim; plain `threading.Event()` is only the fallback when none is supplied. The GUI supplies the event.
- `src/raw_cleanup.py:14–37`: `set()`, `clear()` and `commit_cleanup()` serialize on `_gate`. If cancellation wins before first commit, no cleanup starts. After commit, `set()` intentionally does not mark the run cancelled. This is an irreversible commit boundary, not a lock held throughout all unlinks.
- `src/gui.py:9277–9283`: Cancel reports finishing verified cleanup if the event refuses cancellation. `10914–10989`: X offers minimize/keep running, cancel/exit or stay; cancel-and-exit sets close-when-idle, requests cancellation and polls until not busy. `9119–9161` and `9162–9191` release busy only on worker terminal event. Thread-start exceptions are routed to the error handler at 8955–8959.
- A cancellation during the confirmation modal can lose to the cleanup commit before the user chooses No; this is consistent with the declared gate, but wording should communicate that a committed cleanup cannot be undone. Closing after commit waits, rather than forcibly stopping unlinks.

**Defensive API limitation:** `datamine(delete_raw_after_convert=True, cancel_event=threading.Event())` is not rejected by the engine; `RawCleanup.remove_verified` only uses `commit_cleanup()` for a `RunCancellation` instance (189–195). A caller explicitly opting in using a plain event can set it between the final check and unlink. This is outside the supported GUI route, but a destructive API should fail closed unless the run authorization and cancellation primitive are valid. Ordinary CLI calls default false; this is not evidence of a CLI UI opt-in.

### F02 — P1: positive extraction is not proof of error-free selected conversion

Sources: [src/files/bundle_file.py:387–397](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/files/bundle_file.py#L387-L397), [src/asset_bundle.py:628–667](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/asset_bundle.py#L628-L667), `src/dataminer.py:438–450, 481–486, 4116–4119`, [src/raw_cleanup.py:136–142](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/raw_cleanup.py#L136-L142).

**Concrete failure:** download a bundle with two selected/enabled objects A and B. A is a valid image and is installed and recorded. B's `process_data()` records `_read_error` (e.g. a malformed serialized object); `BundleFile.extract` logs a warning and returns `skipped`, not a failure. `AssetBundle.extract_matching` increments `skipped`, not `errors`. Worker returns `converted=1, skipped=1, errors=[], written_outputs=[A]`. On a clean terminal run, `RawCleanup.converted` accepts this result, because it checks only positive count, errors and output-list cardinality. The original containing B can be removed. This directly violates the partial-error safety intent; the user loses the only downloaded copy from which B could be repaired/re-extracted.

A related case is a selected derivative already present on disk: it is skipped without checking that its bytes correspond to the newly downloaded raw (bundle writer 374–385, 426–428). Another selected derivative can succeed, qualifying the entire raw bundle. Intentional exclusions/disabled types are distinct from stale-output or corruption skips. Simply requiring `skipped == 0` would over-veto legitimate selection filters, but is an acceptable temporary fail-closed measure until statuses are typed.

**Correction:** distinguish expected selection exclusions, verified existing derivatives, unsupported/unreadable objects, and errors. Propagate a per-target cleanup eligibility flag and reasons independently of user-visible conversion counters. Treat corrupted or unverified selected objects as a hard raw-retention veto. Test mixed success+read-error and mixed success+stale existing derivative; retain raw even when global `failed_converts` is zero under legacy counter semantics.

### 3.3 Writer coverage

| Conversion route | Evidence at head | Assessment |
|---|---|---|
| Unity images | `src/files/bundle_file.py:437–445, 457–472` | `note_output` after atomic replacement |
| Unity text, storydata, Spine `.skel` | `src/files/bundle_file.py:399–454, 475–530` | common script branch notes the target after write; story fallback raises, therefore vetoes deletion |
| MonoBehaviour structured JSON | `src/monobehaviour_extractors.py:408–413, 1191–1195` | atomic JSON install then note, then extracted counter |
| AWB audio | `src/files/sound_file.py:188–191, 293–302` | every installed track noted; one conversion counter may correspond to many WAVs |
| USM video | `src/files/movie_file.py:121–122, 197–206` | staged MP4 installed then noted |
| Existing/skipped output | `src/files/bundle_file.py:374–385, 426–428`; media skip branches | no new note, all-zero conversion cannot qualify; mixed bundle case F02 |
| Separate Spine builder | `src/gui.py:10709+`; `src/dataminer.py:4668+` | separate path, not `_convert_target_worker` cleanup candidate |

`note_output()` only captures inside worker context and records path + stat stamp, or invalid sentinel on failure. Cap logic stores one overflow marker by list length (`src/raw_cleanup.py:41–45, 66–75`); `converted()` rejects more than 256 outputs, and >8192 tracked entries globally blocks cleanup. This is conservative. Counts are not one-to-one for media (valid); however count/cardinality is not a full inventory of all required products. F02 is the material semantic hole.

### F03 — P1 conditional: TOCTOU after verification, no filesystem-level exclusion

Sources: `src/raw_cleanup.py:48–53, 109–115, 176–195`; `src/dataminer.py:4477–4480`.

`_stamp` checks lstat, `is_file`, `is_symlink`, nlink, size and inode; `_checked_path` rejects redirected paths at check time. Raw content SHA is verified before cleanup. The code nevertheless performs separate path operations, and `path.unlink()` acts on whatever currently occupies that pathname. The retry-file locks do not lock the raw output tree. `RunCancellation` serializes GUI cancellation only, not the filesystem.

**Deterministic adversarial scenario:** after `_stamp(self._checked_path(path))` at 184 returns the expected identity, another cooperating application instance or external writer atomically replaces raw A with raw B at that destination (or renames a parent directory and swaps in a junction). At 195, the original pathname may now designate B or another location. A valid derivative can also be replaced or removed after its check at 178 and before raw unlink. Thus static path safety and digest matching do not establish a guarantee at deletion time. This requires external concurrent mutation; I did not observe it in CI or a live repository. A second independent Kyouka instance is within a practical threat model for a shared output folder.

**Correction:** serialize output-tree mutations among cooperating instances, and use platform-supported handle/dirfd based identity checks and unlink semantics with strict no-follow parent traversal. A final identity check closer to unlink reduces but does not eliminate races. Define supported threat model: if atomic identity-conditioned removal cannot be guaranteed against arbitrary external writers, explicitly document that limitation and fail closed when exclusivity cannot be established. Consider a quarantine/rename protocol with careful identity validation and recoverability rather than irrevocable immediate removal. Test deterministic barriers between final verification and unlink, including derivative removal and parent substitution; run only inside temporary test sandboxes.

Additional observations: `_stamp` uses size+mtime+inode, not derivative digest; in-place same-size changes with restored timestamps may evade it. Raw SHA addresses raw content but not derivative content. Canonical raw target paths are tracked globally; output-path collisions are tracked only among accepted conversions (`136–152`) and compare recorded paths. Untracked cached conversions that overwrite an accepted derivative are normally detected by stamp mismatch, not by complete ownership accounting. Audit the collision/ownership policy if strict proof of output provenance is required. Windows short path normalization must not weaken these guards.

### F04 — P1: failure-queue identity validation is weaker than destructive veto

Sources: [src/dataminer.py:4611–4658](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/dataminer.py#L4611-L4658), `src/raw_cleanup.py:161–174`.

Thread `RLock` plus `_failed_tasks_process_lock` encloses the final queue read and deletion. Malformed JSON, unreadable data, wrong top-level type, non-dict rows, invalid/negative sizes throw and normally prevent cleanup. The loader does not require a usable `raw_path` or `local_path` identity, however. A syntactically valid record such as `{"failure_stage":"conversion","size":123}` passes loader validation. `remove_verified()` derives an empty raw key and no local path; it does not veto any real candidate. A wrong-type `local_path` can also raise `TypeError` outside the final catch (`4481` catches only OSError/RuntimeError/ValueError), aborting the action rather than reporting a controlled skip. This is a code-confirmed validation gap; a missing identity cannot establish which raw file was intended, so any specific loss depends on the queue's provenance.

**Correction:** use strict destructive-operation validation in addition to backward-compatible retry loading; every pending row must have a usable normalized identity (including appropriate source/stage), or veto the entire cleanup. Validate path types before `Path(...)`; catch malformed fields without treating them as no pending work. Keep queue file intact. Test missing keys, empty strings, wrong types, historical records, malformed JSON, lock contention and different filter identities pointing to the same raw. Do not purge corrupted records automatically.

### 3.4 Error veto matrix

| Condition | Code path | Assessment |
|---|---|---|
| Preview content scan errors | dataminer 2217, 3352, 4466 | veto |
| Preview inventory failures | dataminer 2218–2220 | veto |
| Inventory open failure with content filter | dataminer 3320–3355 | no cleanup object |
| Inventory-only failure | dataminer 3327–3335, 4466 | summary veto |
| Inspection/integrity/pool errors | dataminer 3729–3738, 3766–3803, 3819–3855, 3918–3939, 3976–3991 | failed ids and/or counters veto |
| Index save OSError | dataminer 4009–4019, 4424–4434 | counter veto |
| Broken conversion pool | dataminer 3857–3889, 4468 | explicit pool flag veto |
| Worker partial errors | dataminer 4116–4119, 4467–4468 | explicit errors veto; hidden skip gap F02 |
| Pool shutdown exception | dataminer 4418–4422 | swallowed; no explicit cleanup veto for shutdown error; normally all submitted work already drained, but add a shutdown-clean flag to the destructive gate |
| Missing/changed/unlinked output | raw_cleanup 176–179 | candidate veto if observed; race F03 |
| Raw stat/hash failure | raw_cleanup 117–134, 180–197 | candidate retained; early rejection is silent |
| Raw unlink OSError | raw_cleanup 195–197 | warning; continues other candidates; Windows F01 prevents this test reaching unlink |
| Unreadable failed-task queue | dataminer 4476–4482, 4619–4658 | stop; malformed identity F04 |

A global shutdown exception is not itself evidence of a running worker at commit; nevertheless a destructive operation advertised as gated on clean terminal worker completion should record and veto this state rather than ignore it.

### 3.5 ProcessPoolExecutor, Windows and Ubuntu — structurally safe, integration gate V01

`src/dataminer.py:399–409` creates the `ContextVar` list **inside** the worker call. The returned `written_outputs` is an ordinary list of `(str, (int, int, int, int))`; neither ContextVar, context token, parent RawCleanup, nor GUI RunCancellation needs serialization. The context manager resets the local token in `finally` (`src/raw_cleanup.py:56–63`). Spawn uses a separate multiprocessing Event via initializer at `src/dataminer.py:634–649`; thread execution scopes its own cancel event (`493–512`). Thus lack of cross-process ContextVar inheritance is not a design bug here. The output metadata is pickle-compatible by inspection.

Existing exact-head CI confirms `test_spawn_workers_run_tasks_in_separate_processes` and `test_spawn_process_pool_executes_streaming_conversions_in_child_processes` pass on both platforms. But the cleanup scenario explicitly patches `Config.disable_multiprocessing=True` (`tests/test_pipelined_dataminer.py:172–179`). Those generic spawn results are not proof that eighth-field capture, real `note_output()` calls and parent verified unlink work together. Require a true spawned two-worker cleanup-enabled fixture using a valid small Unity asset or importable worker/writer fixture, returning written_outputs and proving the parent is the only process to unlink. Include a second task that verifies context isolation and a worker failure case. No local spawn integration test was run here.

## 4. Consent and G-07 / G-12 boundaries

The following are implementation-level checks against the requested policy, not a claim of exhaustive formal verification of all ledger requirements.

| Boundary | Evidence | Result |
|---|---|---|
| Default off | `src/ui/download_right_panel.py:1428–1433` | pass |
| Standard profile only | panel 395–403; gui 9893–9899 | pass on start |
| Queue | gui 9848–9850; panel 399–403; dataminer 3351 | separate entry and defense-in-depth |
| Delta | gui 9852–9858; exact-target mapping gate dataminer 3351 | normal route not opted in |
| CDB/signature | gui 9864–9872, 9896; dataminer 3351, 4521 | pass |
| Offline Local Converter | gui 10569–10601 | no cleanup option |
| Retry Failed | gui 10655–10676; dataminer default false | no cleanup option |
| Ordinary CLI | dataminer public default false; no CLI change in diff | no new CLI switch shown; full CLI call graph not exhaustively inspected |
| Settings | gui 3732–3734, 3795–3810, 3901–3923, 6788–6789 | checkbox separate; no serialization in inspected push path |
| Saved preset apply | gui 7527–7532; preview invalidation 7026–7028 | clears on apply/invalidation; no new preset/config field in diff |
| Worker launch failure | gui 9900–9901, 8955–8959 | consumed before thread start; error restores controls |
| Unlock | gui 8795–8822, 7153–7175 | recomputes capability; does not unconditionally clear |

### F05 — P2: transient consent is not necessarily consumed on every abort/unlock

Sources: [src/gui.py:9845–9901](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/gui.py#L9845-L9901), `src/gui.py:3795–3810, 8795–8822, 8877–8898, 7282–7389`.

Consent is correctly consumed before an actual standard worker starts. However, if the user checks it and declines Confirm Download All (`9879–9884`), execution returns before clearing it. Invalid filters and CDB preflight errors also precede consumption; the latter normally already clears due to the nonstandard panel. The generic `_run_in_background` and `_set_busy(False)` do not clear consent. A user can arm it in the standard panel, switch to another workspace, perform a local conversion or retry, and return with the checkbox still true if the standard capability is unchanged. The unrelated run itself will not delete raw through this feature, but the later standard run can still act on old intent. Similarly, standard-to-standard highlight is not an unconditional clear (actual applied preset and filter invalidation do clear). This violates the stricter requested lifecycle (“never survive failed startup / preset switch / busy unlock”), even though it does not establish persistence to disk or a forbidden-mode delete.

**Correction:** define consent as bound to one explicitly initiated standard download action and an immutable configuration signature; clear on rejected/aborted start, all completed/error/cancelled busy exits, preset/target context switches, conversion/output-option changes where appropriate. Consume before any asynchronous launch or modal that can reenter. Keep nonstandard mode guards at both UI and engine. Tests should assert false after preview/other jobs, failed thread launch, modal decline, invalid filters, same-capability preset switch, changing output folder and conversion choices, and any busy-to-idle transition. If product policy instead intentionally retains consent through preview, document that exception and test it explicitly.

## 5. Committed download byte accounting

`src/dataminer.py:144` appends the default field, preserving existing positional layout. `_handle_download_result` increments bytes only on `downloaded` using `Path.stat().st_size` at 4516–4524, not manifest estimate or partial `.part` bytes. Downloader validates size/MD5 before atomic replacement and returns downloaded at `src/downloader.py:575–594`. Retry merging (dataminer 2243+) and GUI merging (gui 7745–7775) include the new field. Local-only conversions naturally default to zero. The dialog renders Total Size from that field (`src/ui/completion_dialog.py:288–301`).

### F06 — P2: report is not guaranteed to be committed bytes or explicitly incomplete

A file may be replaced or removed after downloader commit and before parent handling (including colliding destinations, external writers, or later result delivery). `path.stat().st_size` at dataminer 4520 then counts the wrong file size, or catches OSError and logs an incomplete-size warning while still incrementing downloaded. Dialog does not expose incompleteness; users can see zero or a smaller precise-looking total even for successful downloads. Standard Filter pipeline checks duplicate destination hard rejection only for exact identity mappings (`3284–3299`); raw cleanup has its own duplicate veto, but byte accounting is per `downloaded` result rather than a uniqueness ledger. Whether ordinary manifest resolution actually admits duplicate destinations was not established in this audit; treat duplicate counting as conditional, not a demonstrated production bug.

**Correction:** propagate immutable actual committed byte count from the downloader's successful write/replace result through the pipeline (with a backward-compatible result type if needed). Define whether repeated commits to one target are counted as transfer volume or unique installed bytes; make aggregation match the stated contract. Record an incomplete/unknown counter for accounting errors, and expose it in the dialog. Test overwrite-after-return, duplicate aliases, unknown manifest sizes, skipped files and failed retries.

## 6. Telemetry — per-file DL, shared grid and edge cases

### 6.1 State behavior

Source: [src/progress_telemetry.py:125–454](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/src/progress_telemetry.py#L125-L454).

- Matching ignores out-of-plan and settled targets (337–345), and active fields disappear after cancel/fail/completion. Oldest token of the per-target representatives is the primary (350). Distinct live target IDs therefore get deterministic selection independent of mailbox iteration.
- Known-size primary uses bytes/expected capped at 1; unknown size uses `written/(written+65536)` capped at .95 (354–359). Unknown is rendered as `?` (UI 604–607). It is intentionally not exact percent. Expected bytes can come from the plan if the transfer has no expected size.
- Downloader uses one token across network retry attempts, calls `finish_transfer` before backoff and `start_transfer` on next attempt (`src/downloader.py:472–485, 596–618`). Thus a retry can correctly restart the per-file bar at zero; aggregate Total remains monotonic by design (telemetry 412–420). During backoff DL can show no active file and zero even though some targets are settled; this is a consequence of switching DL from aggregate to per-file semantics.
- Cancel/fail returns the current resolved-work fraction (not monotonic max) at 416–420 and no primary; local-only has zero DL work and conversion-only denominator. Settled failed/skipped targets count as resolved units, not necessarily successful downloaded bytes. That is suitable for a work-resolution bar, not a transfer-volume metric.
- `active_http_count` still comes from mailbox even after terminal flag (279–288); GUI terminal handlers explicitly set footer activity to zero and hide secondary bars (9157–9158, 9183–9184). Standalone snapshot consumers should not interpret nonzero mailbox count as a running pipeline after terminal state.

### F07 — P2: collision/repeated-target telemetry behavior

Sources: `src/progress_telemetry.py:166–180, 199–232, 337–350, 412–420`.

For two live transfers with the same canonical ID, the code first collapses them by greatest bytes (using `>=`, so an equal-byte tie takes the last mailbox entry), then chooses minimum token among those representatives. Example: tokens 1 and 2 both point to A, both at 80/100; reversing their snapshot order changes selected representative. If token 1 has 10 bytes and token 2 has 90 bytes, token 2 wins despite the advertised oldest-token rule. Mailbox token allocation is unique; equal tokens themselves are not an ordinary runtime concern. Duplicate canonical IDs are the edge, not equal tokens in real mailbox storage.

Multi-batch registration preserves settled IDs and first registered sizes. A second batch that uses a previously settled ID is ignored for active display and accounting; a newly registered batch can increase denominator after the monotonic max has already reached 1.0 if no full plan was declared first. Existing initial-plan design may prevent these in intended Delta/retry call routes; actual reachability for each route was not fully established. These are demonstrable state-machine input cases, not asserted current ordinary Delta regressions.

**Correction:** clarify identity as unique unit or unique attempt, reject/disambiguate duplicate IDs, select a globally minimum eligible token if that is the contract, and ensure full initial plan or explicit phase/epoch semantics for batch additions. Add permutation, duplicate ID, repeated ID, revised unknown size, late batch and network retry-from-zero tests. Distinguish pre-existing aggregate behavior from Stage 4 regression when patching.

### 6.2 Shared footer layout — structural pass

`src/ui/progress_telemetry.py:753–815` puts Total, DL and Conv at rows 0/1/2 in one `progress_row`, labels column 0, bars column 1 (weighted), Total percentage column 2, minimize column 3, cancel column 4. Secondary detail labels have `width=35`, column 2 span 3. This meets the requested structural alignment and avoids independent-width subbar containers. `601–612` formats per-file tail plus byte suffix and extra transfer count. Character-budget truncation is not pixel measurement (especially CJK/proportional fonts); at extreme DPI or narrow widths detail may clip or crowd the bars. Not a verified visual defect. Require mapped geometry and readable full suffix in real Tk using long Japanese filenames, byte counts and concurrent transfers. I did not independently render the footer.

## 7. Danger tooltips

`src/gui.py:472–476, 493–514, 555–578` implements the requested palette and warning-prefix/explicit-danger detection. Independently calculated WCAG sRGB contrast for text #991B1B on #FFF5F5: **7.7685:1**; exceeds AA 4.5:1. Border #DC2626 matches spec. The tooltip uses `grid` for its label.

`src/gui.py:928–950` uses a widget attachment marker/instance to avoid duplicate bindings through registration paths; provider registration can update an attached instance. Constructor itself binds with `add="+"` and is not inherently idempotent if called directly twice. No duplicate binding introduced by inspected new registration path was established. Audit dynamic rebuild/direct constructor paths if stronger assurance is required. `src/ui/download_right_panel.py:700–706, 1322–1329` distinguishes CDB Skip Any (size/MD5 still checked) from ordinary Skip Any (nonempty file reuse). The CDB-specific strict statement is consistent with the intended policy; complete acquisition path and MD5-absent fixture were not independently exercised here. Do not claim universal integrity proof from tooltip copy alone.

### F08 — P2: normalized tooltip text differs from hover dedup key

`src/gui.py:516–534` compares provider text to `_visible_text`; `_show` modifies it at 561–562 (adds canonical warning emoji and strips prefix characters), then stores modified text at 622. A provider returning `⚠ Warning` (without variation selector) or explicit `danger=True` with plain `Warning` yields a different visible string. Continuous pointer motion on that widget can repeatedly hide the popup and reschedule 90ms delay, causing flicker or no readable tooltip. Current newly added strings mostly use canonical `⚠️ `, so this is an API edge, not proven widespread current UI flicker.

**Correction:** maintain original provider text as the dedup key, or canonicalize before both comparisons and display. Add test with U+26A0 alone, U+26A0 U+FE0F and explicit danger flag; assert one popup across repeated motion. Ensure direct duplicate construction is avoided, and tooltip messages for cancel-after-cleanup-commit accurately explain the noncancellable boundary.

## 8. Completion dialog and actual GIF binaries

### 8.1 Layout and real-Tk evidence

`src/ui/completion_dialog.py:183–408` uses grid for body, actions, banner, labels, counters and optional CDB details. Stats use `divmod(idx, 3)`, uniform columns, 2 rows and six labels including Total Size (288–328). Actions occupy row 5; banner can shrink. CDB long text is scrollable when needed (357–395); short text has wraplength (406). GIF budget uses measured requested fixed height and screen DPI at 486–502; final window fits screen bounds at 620–641. The normal layout implementation is structurally compliant.

**Important independent CI evidence:** `tests/test_completion_popup_and_tray.py:917–949`, `test_compact_grid_and_mapped_actions_at_150_percent`, sets parent 980x680, tk scaling 2.0, mocks screen dimensions, exercises both GIFs and ordinary/long CDB summaries. It checks frame presence, banner geometry, maximum dialog width and visibility/width/bottom position of all value labels and action buttons. Exact-head Windows job says **ok**. Ubuntu skipped this test because no DISPLAY. Thus requested real-Tk geometry has Windows CI evidence, not an Ubuntu high-DPI visual pass. Test doesn't prove every text line is fully visible or all possible fonts/translations and extreme counters; recommend screenshot/scroll action check in a display-equipped Ubuntu test, plus Windows actual display at 150% and varied CDB content. I did not independently inspect a rendered screenshot.

### 8.2 GIF binary verification — PASS

I fetched each GIF as base64 at the exact commit, decoded bytes in the tool runtime, parsed GIF89a logical screen header, image descriptors, data sub-blocks and Graphic Control Extension delays, and verified a terminating trailer. This independently establishes byte length, declared dimensions, frame count and summed frame durations (not visual quality or full pixel decode).

| Asset | Bytes | Size | Image frames | Total delay | Git blob SHA |
|---|---:|---|---:|---:|---|
| [Done1.gif](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/assets/Done1.gif) | 508,491 | 240×130 | 32 | 6.24 s | `55ac9274d551b27c29f84e5ef3902b8c8836f21f` |
| [Done2.gif](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9/assets/Done2.gif) | 429,614 | 240×130 | 26 | 6.24 s | `197c51e8cc19f9cfc9294c814d9c457eadab23d9` |

Done2's base blob SHA is also `197c51e8cc19f9cfc9294c814d9c457eadab23d9`: unchanged byte identity. Both satisfy the requested counts, below the runtime 40-frame limit (`completion_dialog.py:12`), and have a complete trailer. Native playback is not upscaled (thumbnail at 518). The PR's own test also exercises asset constraints at `tests/test_completion_popup_and_tray.py:163+`; real-Tk geometry test confirms frames load on Windows.

### 8.3 Random choice, override, fallback and teardown — pass by inspection

- `src/ui/completion_dialog.py:10–13, 129–144`: two paths, default `random.choice`, one choice per dialog. Explicit `gif_path` sets one candidate only (no randomized override, no bundled alternative if explicit override fails). Default failure tries the other bundled asset and then static banner at 472–478. Tests cover chosen/fallback paths at `tests/test_completion_popup_and_tray.py:428–451`.
- `_try_gif` checks file, handles decoder exceptions, bounds frame count and thumbnail size, holds PhotoImages, schedules only when multiple frames (480–546). No live frame decode loop across threads. Runtime frame bounds do not fully bound decoding memory for arbitrarily huge user-provided images; bundled assets are small and verified.
- `_schedule_next_frame`, `_step_animation`, `_cleanup_animation` at 548–601 cancel old timer, check closed state, stop on destroyed window, clear image references and duration lists. `<Destroy>` bound at 174 and filters child events at 611–618; close notification guarded once at 603–609. No concrete timer leak found in these inspected paths. A failed scheduling call may leave static first frame, acceptable fallback behavior.

## 9. Required correction slices / release acceptance

Keep scope Stage 4; no redesign of Delta, CDB, preset architecture or unrelated UI. The following ordering is my review recommendation, not authorization to edit.

1. **Mandatory safety/Windows correction:** F01 path handling, F02 typed failure/skip retention, F03 supported output-tree exclusivity and final identity semantics, F04 strict queue identity veto. Require explicit cancellation gate for destructive calls; fail closed on incomplete pool shutdown. Preserve existing behavior when checkbox off.
2. **Consent/accounting:** F05 lifecycle and F06 actual committed byte results. Ensure no persisted key, no new opt-in for other run modes, and cancellation/close semantics remain consistent.
3. **Telemetry/tooltips:** F07 duplicate/batch identity and F08 text normalization. Keep 5-column and 2×3 geometry and approved palette; don't replace exact GIF bytes.
4. **Regression evidence:** both full CI jobs green on a new immutable head, Riri mirror from that head, native Windows alias/junction tests, true spawned output capture on Windows and Ubuntu, mixed selected corrupt object and stale derivative cases, deterministic race injection, failure-queue invalid identity tests, all forbidden mode/consent lifecycle tests, real Tk 980×680 scaling 2.0 with display. Re-audit the new diff. No release/merge approval until blockers are closed.

## 10. Audit boundaries and reproducibility

- Source evidence: pinned [head](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/83e6bec48e4bf23aa69d2139b96fcd1e5f725bf9), [base](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/cd97ae0a71ccf49f789fbb42ab6d36f48358e6c8), [PR diff](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/169/files), [Riri map](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/pr169-ai-slices/ai-code-slices/00_MAP.md) and targeted slices for `src/gui.py` and `src/dataminer.py`, supplemented with canonical line-range reads, writer source and CI logs. The mirror map's provenance statement was verified; I did not independently recompute every slice hash.
- Source inspection and CI review are not the same as running a local checkout. I did not execute the application's destructive paths, run a native Windows reproduction, render new screenshots or start new CI. Source-level scenarios are labeled accordingly. The report does not claim exhaustive verification of every unchanged call site, every G-07/G-12 ledger clause, all cross-process locks on every filesystem, or all UI tooltips. The CI failure and GIF metadata are independently confirmed from returned evidence.
- No repository writes or workflow changes performed. This report is a local Markdown artifact only. If a head changes, these findings must be revalidated against the new SHA.

**Final recommendation: REQUEST CHANGES.** Do not merge or publish v1.0.116 solely on the reported focused tests or on GitHub's mergeable flag. Windows CI is red and the selected-object partial-conversion safety contract has a concrete gap.
