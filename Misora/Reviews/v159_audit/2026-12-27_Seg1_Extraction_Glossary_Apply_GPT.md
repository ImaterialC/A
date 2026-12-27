# Blind Adversarial Audit — Segment 1: Story Extraction, Glossary v4, and Apply

**Audit date:** 2026-12-28 (Asia/Jakarta)  
**Target:** ImaterialC/Misora-Editor v1.5.9  
**Pinned source:** main@24380f09d8db820cfea581655af3e73e7e49800a  
**Method:** source inspection, real local filesystem and SQLite probes, pure-Python document-model probes, and scoped headless tests.  
**Scope:** only the 11 requested files under core/ and core/glossary_v4/. No source-project files were changed.

## Executive result

Three actionable findings were confirmed. Two concern receipt ownership/recovery in core/story_apply.py; the third is an ancestor-reparse gap in core/glossary_v4/catalog.py. All three were reproduced in the sandbox and have exact source locations below. No P0/P1 issue was demonstrated. No OVERENG finding met the requested evidence threshold.

| Lens | Severity | Count | Findings |
|---|---:|---:|---|
| BUG / crash / data-safety | P2 | 3 | Undo crash window; expected-provenance bypass; glossary ancestor symlink bypass |
| Operational / UX blocker | BLOCK | 2* | Undo receipt becomes trapped after crash; mismatched expected ownership can still authorize deletion |
| Overengineering / bloat | — | 0 | No materially redundant abstraction was demonstrated |

*The BLOCK count overlaps the two receipt findings; it is not an additional finding.

## Evidence and execution boundary

### Exact source and attached assets

The extracted core/story_packet.py blob SHA is 83183927d719d15b283dd594a191f3ed8bc04274, matching the GitHub blob at the requested source commit. The attached files were present and readable:

| Asset | Bytes | SHA-256 | Unity parse / packet build |
|---|---:|---|---|
| storydata_5012006.unity3d | 13,748 | 27eafd085ac460a6fbc40e43890699c82b1f38456a1e50028c63a39c8f544a82 | Blocked: UnityPy unavailable |
| lipsyncothers_lipsync_love_1810.unity3d | 3,899 | 0a81bcd868f60984217622cf5b0aea6b32f868902baae9989acab08b2abae2d6 | Blocked: UnityPy unavailable |
| lipsyncothers_lipsync_gacha_1810.unity3d | 2,349 | a76516344c7676010c40867573d2a7463d1574b2bfe03f3de0114fa9f655fbeb | Blocked: UnityPy unavailable |
| storydata_movie_501200601.unity3d | 2,403 | 846fd17127e2e558926f2f59831812e9a956eb59e43c4781ff239f93bd17916b | Blocked: UnityPy unavailable |

core.story_packet.opened() was attempted on all four exact files. Each attempt stopped at the loader boundary with “UnityPy is required to load and save Unity3D bundles: No module named 'UnityPy'”. A pip install UnityPy attempt was made, but the sandbox could not resolve the package host (DNS/network unavailable). Therefore the required real-bundle story_packet.build() extraction and real rebuilt-UnityBundle reopen were not completed. A mocked TypeTree is not represented as extraction from an attached bundle.

### What was executed successfully

- **Real Glossary v4:** core.glossary_v4.load('/mnt/data/audit/glossary') succeeded. Snapshot digest: fb576e748c908886b454631bc9d5d211daeac92b2b50da2e1043d7ef1a5463f9. Loaded domains included 194 active characters, 100 nicknames, 26 guilds, 4 locations, 56 terms, and 62 variants.
- **Real derived Master DB:** units.resolve('/mnt/data/audit/master_cdb_derived.db', glossary) succeeded. It returned 467 unit rows and 472 comment sources; unresolved sources, unresolved dialogue, unresolved targets, unknown suffixes, and missing guidance were all zero for this resolution. Unit 100101 resolved to owner 1100 (Hiyori). This validates the resolver against the supplied derived SQLite DB, not against encrypted bundle records.
- **Headless tests:** tests.test_glossary_v4_core plus tests.test_story_workflow_headless_contract: 48 passed in 21.225 seconds.
- **Document-model probes:** used the real loaded Glossary and actual attached bundle bytes/fingerprints, but synthetic StoryDocument, LipSyncOthersDocument, and SubtitleDocument TypeTrees because the actual Unity objects could not be opened. These probes exercise in-scope packet/assignment/apply transformations, not actual CDN object data.
- **Assignment replay:** both adapters misora-v4-01/b3b12ded/1 and /2 accepted and exactly replayed their own state. The probe included [color=...], NGUI <color=...>, ruby, {playername}, %3D, and native literal backslash-n spans. The v2 adapter adds equals-aware [color=...] protection; adapter identity remains part of serialized state.
- **ADV wrap:** a forced wrapper returning two logical lines was serialized with the document's literal backslash-n break representation; the original literal separator between source segments remained, and StoryDocument binary serialization/reopen was byte-identical.
- **Movie timing model:** changing subtitle text through patch_rows() left two synthetic row start/end values bit-identical as float32 after TypeTree serialization/reopen. An opaque header field was preserved. This is not a real movie-bundle save/reopen.
- **Install/undo lifecycle:** normal receipt publication and undo were exercised with story_apply.rebuild stubbed to write a simulated payload. Receipt transitions, installed inspection, and normal undo worked. The simulated output was not a valid Unity bundle.
- **AUD-05 cases:** the existing 48-test run passed pending-before-publish and pending-after-publish reconciliation, equal-byte FileExistsError collision-to-blocked, and reparse/provenance compatibility tests. Additional sandbox probes exposed the two receipt defects below.

## Findings

### F-01 — Undo can delete the output and strand an installed receipt after a crash

**Severity:** P2 / BLOCK  
**Evidence:** PROVEN-IN-SANDBOX  
**Location:** core/story_apply.py:234-246, especially :244-246; recovery classification at :201-203.

**Trigger:** call undo() for a valid installed receipt, then terminate the process after dest.unlink() has taken effect (and after the output directory fsync, if the crash is at the next boundary) but before the receipt is saved as undone.

**Reproduction:** a real temporary output file and installed receipt were created. core.story_apply.save was patched to raise immediately after the target unlink. After the simulated crash, the destination was absent while the persisted receipt still said state="installed". A subsequent inspect_receipt() classified it as conflict_blocked with “ownership uncertain, missing or edited”; undo() cannot complete because owned_output() requires the destination to exist and match the output hash. Unlike pending, this state has no reconciliation branch.

**Why:** the destructive step at :244 precedes the only durable state update at :246. _inspect() handles pending before/after publish at :193-200, but an installed receipt with a missing destination is collapsed to a conflict at :201-203. A crash in the undo gap therefore creates a receipt state that automatic recovery cannot distinguish from external deletion.

**Impact:** an interrupted undo leaves a stale receipt that blocks future apply/undo for that target and forces manual receipt cleanup or intervention. This is an operational recovery failure rather than loss of the translated source (the output deletion was the requested undo action).

**Minimal fix:** add a durable undo_pending transition before unlinking. Reconciliation should mark it undone when the destination is absent; if the destination still exists and matches the recorded output hash, complete the unlink and transition; if it is present but differs, remain blocked. Do not infer ownership from a mismatching file.

### F-02 — Supplied expected run/source provenance is optional when the receipt omits those fields

**Severity:** P2 / BLOCK  
**Evidence:** PROVEN-IN-SANDBOX  
**Location:** core/story_apply.py:152-168, especially :154-167; caller propagation at :208-210 and :234-243.

**Trigger:** call inspect_receipt() or undo() with non-None expected_run and/or expected_source_sha, but present an otherwise valid receipt whose allowed key shape omits one or both corresponding provenance fields.

**Reproduction:**
- A legacy three-key receipt (sha, file, state) with a valid installed target was inspected using deliberately different expected run and source hashes. Inspection still returned installed; undo() then deleted the target.
- A five-key receipt (sha, file, state, sid, source_sha) with a correct source binding but no run was inspected with a deliberately different expected_run. It also returned installed; undo() deleted the target.
- A five-key receipt with a wrong source_sha was blocked. Six-key receipts with wrong run or source were also blocked. The problem is specifically the absence of an expected provenance field, not a failed equality check where the field exists.

**Why:** _receipt_destination() accepts all three shapes at :154-158. It compares expected_source_sha only inside if "sid" in receipt (:160-164) and compares expected_run only inside if "run" in receipt (:165-167). It never requires the field to be present when the caller explicitly supplies the expectation. Later ownership checks reuse the same function, so the bypass reaches destructive undo.

**Impact:** a caller intending to scope an undo to a particular run/source can accidentally authorize a matching output produced under another run or from another source. Hash and filename checks still apply, but they do not prove the requested run/source provenance.

**Minimal fix:** when expected_source_sha is not None, require a valid sid and source_sha and require equality; when expected_run is not None, require a valid run and require equality. Preserve legacy three-key compatibility only for callers that do not request provenance binding. A five-key receipt may remain valid for source-bound operations that do not request a run check, but must not satisfy a supplied expected_run.

### F-03 — Glossary root guard misses symlink/reparse components in ancestor directories

**Severity:** P2  
**Evidence:** PROVEN-IN-SANDBOX  
**Location:** core/glossary_v4/catalog.py:92-104.

**Trigger:** provide a normal glossary directory underneath a symlinked/junction parent, e.g. linked/glossary where linked points to real/, while glossary itself and the JSON domain files are regular directory/files.

**Reproduction:** the real attached v4 catalogue was copied to real/glossary; linked was created as a directory symlink to real; load(linked / 'glossary') succeeded. alias.is_symlink() was false, and the loaded digest matched the original catalogue. A direct symlink at the root leaf is rejected, but the ancestor alias is not.

**Why:** read_json() checks only path.is_symlink() for the final JSON leaf (:92-102), and _load() checks only root.is_symlink() / root.is_junction() (:104). Standard Path.is_file() / open() follow symlinked parents. The scoped filesystem module already contains a component-by-component lstat guard at core/story_files.py:78-108; the catalogue loader does not apply an equivalent check.

**Impact:** a path which appears beneath a caller's selected workspace can silently load a catalogue from another directory reached through a reparse ancestor. That defeats the loader's explicit root-level symlink/junction rejection and can make the selected catalogue's physical source differ from the apparent path.

**Minimal fix:** validate the absolute, non-resolved root path component-by-component with lstat before reading the manifest; reject symlink/junction/reparse ancestors as well as a reparse root. Keep the existing leaf regular-file checks. Avoid resolving the path before the guard, because that would erase the reparse components being checked.

## Scoped observations not promoted to findings

- **LipSync voice_id is dropped from the packet projection:** core/story_packet.py:152-160 yields the line text and role but does not carry the LipSyncRecord.voice_id into the address or assignment. In the mocked probe a source record with voice_id='100101' was therefore left with speaker=None and “Unconfirmed speaker”, even though the separately supplied Master DB resolution contained unit 100101. I do **not** classify this as a confirmed defect: the real love/gacha Unity records could not be parsed here, and the audit materials do not establish that every LipSync voice_id is a canonical Glossary unit ID (fixtures also use four-digit voice IDs). Automatically binding it would be unsafe without a verified mapping rule. Preserve the fail-closed behavior until that contract is confirmed; consider retaining the cue as opaque packet metadata so a later validated resolver can use it.
- core/story_packet.py META filtering and command-11/100 handling behaved as expected in the synthetic ADV record model: blank/numeric META rows were skipped, textual title/subtitle/summary rows were included, and choice/location slots were exposed. Legacy command 91 was not promoted.
- The mock gacha TypeTree skipped placeholder literals (lines, lipsync), a non-Japanese row, and a disabled row, retaining only the Japanese enabled row. This checks the document-model filter, **not** the actual attached gacha bundle contents.
- Packet/model probes preserved [color=...], NGUI color, ruby, variable, %3D, and literal backslash-n protected spans through the Assignment finish/replay path. This is model-level evidence only.
- Movie subtitle mutation preserved synthetic float32 timing bytes and opaque TypeTree fields. story_apply.rebuild()'s real movie save/reopen path was not executed because UnityPy was unavailable.

## Remaining unverified work

1. Install/use UnityPy in an environment with the required package access, then run story_packet.opened() and full story_packet.build() against each attached actual sample. Inspect the real extracted slot counts, speakers/voice cues, META, NGUI/ruby/color spans, and gacha skip reasons.
2. Run full ADV/LipSync/Movie translation simulation through the real Unity loaders and savers; reopen each resulting bundle, verify target TypeTree / asset identity, ADV box layout, non-target object byte hashes, LipSync untouched-row bytes, and movie float32 timing bytes; then call the production undo() path.
3. Confirm the exact semantics and canonical mapping of LipSync voice_id before adding automatic speaker/voice attribution.
4. Add regression tests for F-01 (undo_pending crash points) and F-02 (expected provenance must be present when requested), plus a catalog parent-symlink test for F-03.

## Files reviewed within the requested scope

Deep source review was limited to core/story_family.py, core/story_packet.py, core/story_apply.py, core/story_bundle.py, core/story_files.py, core/glossary_v4/catalog.py, core/glossary_v4/validation.py, core/glossary_v4/units.py, core/glossary_v4/unit_name_composer.py, core/glossary_v4/masking.py, and core/glossary_v4/worker.py. Aside from F-01 through F-03 and the explicitly unconfirmed LipSync cue note above, I found no additional defect meeting the requested severity/evidence threshold in the scoped family dispatch, ADV asset selection, path publication, Glossary schema validation, unit resolution, unit-name composition, masking, or assignment replay code. No OVERENG item is reported merely for style or abstraction preference.
