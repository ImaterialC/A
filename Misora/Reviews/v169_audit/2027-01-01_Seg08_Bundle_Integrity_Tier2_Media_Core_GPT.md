# Segment 08 — Blind adversarial audit

**Target:** `ImaterialC/Misora-Editor` `main` at `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`).  
**Scope:** `core/{bundle_io,monobehaviour_io,bundle_import,bundle_integrity,installed_bundles,translation_inspector,tier2_backup,inject_workflow,lipsync_others}.py` and `core/subtitle_{doc,io,codec,scripts,session}.py`.

**Execution boundary:** Canonical source was read at the pinned commit. No UnityPy package was imported, no real Unity bundle was loaded or saved, and no real TypeTree/container run is claimed. `PROVEN-IN-SANDBOX` below means a standard-library, isolated source-equivalent harness using synthetic file records, ObjectReader-shaped objects, or TypeTree-shaped dictionaries; it does not mean a UnityPy execution. Findings not reproduced that way are marked `SOURCE-OBSERVED`.

## 1. BUG (P0/P1/P2)

### B1 — P1: save-time conflict guard loses same-size external replacements

**[PROVEN-IN-SANDBOX — source-equivalent guard harness; not a UnityPy run]**

- `core/bundle_io.py:147-164` — `replace_file_with_retry()` accepts only `(mtime_ns, size)` and compares only those two fields immediately before `os.replace()`.
- `core/bundle_io.py:465-480,568-572` — `save_bundle_story()` does perform an expected SHA-256 preflight, but then discards the digest and retains only `(mtime_ns, size)` for the final guard.
- `core/monobehaviour_io.py:299-319,349-351,422` — `save_monobehaviour_typetree()` has the same SHA-to-stat downgrade and calls the same replacement helper.

**Reproduction:** started with a four-byte target, replaced it concurrently with different four-byte content, restored the original nanosecond mtime, and confirmed the inode changed. The helper's predicate still passed; the staged save then replaced the concurrent bytes. The harness reported `same_size=true`, `mtime_preserved=true`, `inode_changed=true`, `guard_passed=true`, and `external_bytes_overwritten=true`.

**Impact:** a same-size external rewrite or atomic replacement can be silently discarded during a save. The SHA-256 preflight detects changes only before serialization; it does not close the save window. This affects both the ADV TextAsset and shared MonoBehaviour save paths.

**Fix:** keep a stronger source identity through the entire operation. At minimum include device/inode and ctime in the final stat token; for in-place writes, use a cooperative cross-process writer lock and revalidate the digest under that lock immediately before publication. Do not treat size+mtime as a content compare-and-swap.

### B2 — P2: ADV non-target preservation skips objects sharing the target's numeric path ID

**[PROVEN-IN-SANDBOX — synthetic ObjectReader-shaped objects; not a UnityPy run]**

- `core/bundle_io.py:374-379` — `_obj_key()` explicitly composes identity from `(assets_file.name, path_id)` when a SerializedFile name is available.
- `core/bundle_io.py:485-491` — `save_bundle_story()` builds `non_target_hashes` using `pid != target_path_id`, not `_obj_key(o) != target_key`.
- `core/bundle_io.py:519-525` — reopened target selection also accepts the first TextAsset with the same numeric `path_id`, without checking its SerializedFile identity.
- `core/bundle_io.py:543-555` — the post-save non-target verification repeats the numeric-path-ID exclusion.
- Contrast: `core/monobehaviour_io.py:337-347,403-415` compares the composite `target_key` when excluding and verifying the target.

**Reproduction:** synthetic objects `('CAB-0.assets', 77)` and `('shared.assets', 77)` had distinct `_obj_key()` values, but the story save's numeric-ID filter excluded both from non-target hashing. The second object was never required to survive byte-identically.

**Impact:** the ADV save's advertised “every non-target object” invariant is incomplete for bundles whose Environment contains multiple SerializedFiles with reused path IDs. A changed, dropped, or misidentified object can evade this verifier. This is a verification blind spot; no actual container corruption was induced.

**Fix:** use the same composite target key for pre-save exclusion, reopened target lookup, and post-save verification. Reject duplicate composite keys rather than falling back to numeric path ID alone.

### B3 — P2: `.bak` files are visible before the backup copy is complete

**[PROVEN-IN-SANDBOX — interruption simulation of the source write pattern; not a UnityPy run]**

- `core/bundle_io.py:113-136` — `_backup_bundle()` reserves the final timestamped backup name with `candidate.open("xb")`, copies directly into that visible path, then calls `copystat()`. Cleanup at lines 134–136 runs only when Python catches an exception.
- `core/bundle_io.py:568-572` — `save_bundle_story()` uses this helper before replacing the primary file when `backup_dir` is supplied.
- `core/monobehaviour_io.py:419-422` — the shared MonoBehaviour save path also uses it.

**Reproduction:** simulated abrupt termination after writing only 128 bytes of a 4096-byte source. The final-looking `.bak` path remained present at 128 bytes. A process kill or power loss does not execute the exception cleanup. The normal-completion rollback smoke test passed, but it does not cover this interruption window.

**Impact:** the original bundle remains untouched until publication, but its requested rollback copy can be truncated and still appear under the normal backup filename. There is no post-copy digest/length verification or file/directory fsync in this helper.

**Fix:** copy to a uniquely named temporary file inside the backup directory, flush and fsync it, verify its SHA-256 against a stable source fingerprint, then publish it to the final `.bak` name with an atomic no-overwrite operation and fsync the directory. A partial temp should never have the final backup name.

### B4 — P2: an inspection exception bypasses sibling watchdog checks and waits for the pool

**[PROVEN-IN-SANDBOX — isolated ThreadPoolExecutor reproduction of the source ordering]**

- `core/installed_bundles.py:414-437` — `Audit.parallel()` calls `fut.result()` at line 422 before checking the still-running futures against `item_timeout` at lines 423–437.
- `core/installed_bundles.py:449-453` — only `KeyboardInterrupt` sets `aborted=True`; an ordinary future exception reaches `finally` with both `aborted` and `timed_out_any` false, so `pool.shutdown(wait=True)` blocks for every remaining worker.

**Reproduction:** one worker raised immediately while its sibling waited on a blocking event. With a nominal 50 ms watchdog interval, the harness did not return until the sibling was released after approximately 354 ms. The exception escaped before the timeout scan could mark the sibling timed out.

**Impact:** an unexpected inspector, summary, or progress-callback exception can make the coordinator wait for a stuck sibling, defeating the per-item watchdog and making a scan appear frozen. Current callers catch many inspector exceptions, but the shared coordinator itself does not uphold its advertised failure/timeout behavior for an escaping exception.

**Fix:** handle future exceptions inside the coordinator, emit a bounded error result or mark the scan aborted, and make the shutdown policy explicit on every exceptional exit. Ensure the timeout/error path is reached before any blocking pool shutdown.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

**No material OVERENG finding.** The Tier-2 digest/provenance checks, fail-closed TypeTree checks, and layered recovery validation are proportionate to the risk of modifying game bundles. The improvements above should strengthen or consolidate the existing invariants, not remove them.

## 3. OPINI / KRITIK / SARAN (OPINION)

### O1 — Auto-Wrap recovery needs an explicit “no pristine baseline” mode

**[SOURCE-OBSERVED]** `Health.can_revert_wrap` can enable the action from continuation, overflow, or illegal-break counters without requiring a CDN SHA (`core/bundle_integrity.py:65-77`). `revert_autowrap()` leaves `original=None` when there is no usable CDN source or the attempted pristine read fails (`core/bundle_integrity.py:650-659`). For ordinary slots without an original match, the fallback branch at `core/bundle_integrity.py:756-769` calls `word_wrap.unwrap_text()`; that helper joins all non-empty lines within a paragraph (`core/word_wrap.py:504-540,543-595`). Thus an intentional hard line break can be collapsed along with an automatic wrap when no baseline is available. The staged bundle and rollback backup are checked before publication, which limits structural risk, but does not make the text transformation semantically reversible without restoring the backup.

**Suggestion:** require an aligned pristine source for automatic unwrapping of ordinary slots, or make the no-baseline path an explicitly lossy, previewed action. Show the baseline status and count of lines that will be joined before commit.

### O2 — Bundle import's generic TextAsset fallback can pre-empt MonoBehaviour import

**[SOURCE-OBSERVED — conditional on a mixed bundle]** `load_bundle_story_with_fingerprint()` puts every non-`storydata*`, non-story-named TextAsset into `tier3`, then selects `tier1 or tier2 or tier3` and parses the selected payload as an ADV binary (`core/bundle_io.py:312-357`). `extract_bundle_import_payload()` proceeds to LipSync only when the story loader raises `NoTextAssetBundleError` (`core/bundle_import.py:115-148`). A LipSync or subtitle bundle containing an unrelated TextAsset can therefore take the story branch and fail parsing before the MonoBehaviour fallbacks are attempted.

**Suggestion:** make the story candidate decision depend on a positively identified story asset, or add a narrowly defined “non-story TextAsset” result that permits fallback without swallowing genuinely corrupt story assets. Confirm the intended mixed-bundle cases with fixtures from the game before changing fallback policy.

### O3 — Inject planning propagates stale-disk state but does not itself block it

**[SOURCE-OBSERVED]** `build_inject_plan()` copies `stale_disk_diverged` into each `InjectTarget` (`core/inject_workflow.py:376-390`), but its blocking checks cover selection, destination validation, and filename collisions only (`core/inject_workflow.py:393-413`); `InjectPlan.can_execute` depends only on `blocking_reason` and target count (`core/inject_workflow.py:72-85`). This may be intentional because the planner is not the executor, but the plan alone is not sufficient authorization to overwrite a target.

**Suggestion:** make the executor require a fresh disk fingerprint for every stale-diverged source and destination immediately before writing. If that guarantee already lives in the caller, add a regression test tying it to this planner flag.

### Positive checks and probe ledger

- **Tier-2 provenance:** `verify_pristine_manifest()` requires the independent `ManifestPin`, matching release/revision/key, canonical JSON bytes, pinned manifest digest, and a signature callback that returns the literal `True` (`core/tier2_backup.py:181-218`). Sidecar writes check the primary SHA, prior sidecar digest, generation, and proof validator around a locked temp-file publication (`core/tier2_backup.py:338-398`). Group reconciliation rejects duplicate fingerprints and mismatched source payloads (`core/tier2_backup.py:221-299`). No digest/provenance bypass was found.
- **Tier-2 snapshot replay:** the stale `before` snapshot, identity, structural fields, and segment counts are checked before mutation; speaker changes are projected and rejected if they alter adjacent box partitioning (`core/tier2_backup.py:513-544`). The synthetic stale-snapshot probe rejected the mismatch without mutating the fixture.
- **Recovery and inventory:** canonical identities are family-specific via the non-overlapping `ADV`, `MOVIE`, and `LIPSYNC` patterns (`core/story_family.py:35-60`). Duplicate counting occurs before scope narrowing (`core/installed_bundles.py:343-371`). Missing CDN data is logged and scans continue offline (`core/installed_bundles.py:365-388`); the translation classifier keeps an unverified empty slot distinct from a CDN-proven missing translation (`core/translation_inspector.py:42-81`). `HEALTH_ISSUE` remains separate from structural corruption, and `revert_autowrap` stages, re-inspects, backs up, re-guards, and only then publishes (`core/bundle_integrity.py:257-339,627-824`). Recovery publication was source-reviewed, not exercised against a Unity bundle.
- **LipSync TypeTree:** the synthetic dictionary fixture confirmed the intended patch shape—only an eligible `recordList[i]["lines"]` value changes; untouched rows, opaque row fields, and root fields remain identical. The source filters placeholder, disabled, dummy-category, and optional non-Japanese rows before editability, then refuses to serialize modifications to non-translatable rows (`core/lipsync_others.py:343-427,490-518`). The shared writer verifies script identity, TypeTree parity, object count, and non-target raw bytes (`core/monobehaviour_io.py:337-417`).
- **Subtitle TypeTree and float32:** the subtitle verifier checks top-level and per-row keys, text, extra fields, and exact four-byte float32 values (`core/subtitle_io.py:61-149`). Synthetic timestamp probes confirmed expected float32 rounding (for example, 1.23456789 becomes 1.2345678806304932) and stable byte round-trip. Repeat-sibling lookup uses the load snapshot's original text so a translation edit does not sever source-repeat relationships (`core/subtitle_doc.py:498-518,521-578`). Session import respects per-row locks and requires timing unlock for full timing replacement (`core/subtitle_session.py:39-58`).
- **Codec smoke:** source-equivalent fixture cases passed SRT, ASS, SSA, VTT (including the import-side HTML entity decode), and Subtitle JSON text/timing round-trips. These were helper-level format probes, not a run of the application's complete parser suite. The formats explicitly discard or normalize some external metadata/markup; the notes and guards in `core/subtitle_scripts.py:30-132,142-203` make that boundary visible. No format defect was proven in this segment.
- **Backup probe boundary:** a completed byte-copy/restore fixture returned the original bytes, but the interruption simulation above shows why the on-disk `.bak` publication itself must be atomic. No rollback was attempted against a real Unity bundle.
