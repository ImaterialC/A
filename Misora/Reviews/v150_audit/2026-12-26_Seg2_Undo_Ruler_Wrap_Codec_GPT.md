# Misora Editor v1.5.0 — Segment 2 Adversarial Audit

**Date:** 2026-12-26  
**Audited baseline:** `ImaterialC/Misora-Editor` `v1.5.0`, commit `bc064248a3daf9fddd31206830be6dfd473ef36f`  
**Auditor:** GPT (independent Segment 2 review)  
**Scope:** Editor core state; cross-box undo/redo and dirty checkpoints; Box 0 transitions; `.misora` workspace restore; ruler tiers; Smart Auto Word Wrap; NGUI tag balancing; CSIF codec; text encoding; Win32 clipboard.

## Executive summary

**Disposition: changes requested before treating Segment 2 as fully hardened.** I reproduced three P1 data-integrity defects and three P2 state/clipboard edge defects:

1. CSIF serialization fails to escape body lines whose `@@` header-like content is preceded by spaces or tabs. The parser then treats that body line as a new dialogue header and truncates/reassigns text.
2. Auto Word Wrap with **Auto Insert Box disabled** can mutate earlier boxes, then fail on a later box without rolling back or recording any undo delta. The returned stats still report zero wrapped boxes.
3. Undo/redo rollback does not restore a delta that partially mutates the document before raising. Structural multi-inserts and `DocumentRecordsDelta` replay both expose this gap.
4. `.misora` deserialization coerces malformed booleans and can throw an uncaught `TypeError` for malformed collection-valued fields.
5. The undo journal accepts a batch whose explicit owner file differs from the file paths of its deltas, and silently stores the operation on the wrong file's stack.
6. The Win32 clipboard writer empties the system clipboard before allocating and filling the replacement HGLOBAL; allocation/lock failure destroys the user's previous clipboard contents.

The uploaded repository's audited source files were verified byte-for-byte against GitHub blob SHAs fetched at the specified release commit, including `misora.py` and the nine principal core modules. The four `.unity3d` sample families are present in the ZIP, but the environment lacked `UnityPy` and could not reach package indexes, so their binary text payloads were **not decoded**. No finding below is represented as having been tested against live bundle dialogue text.

## Findings

### S2-01 — P1 — `[SANDBOX-REPRODUCED]` — Indented `@@` body lines become injected CSIF dialogue headers

**Affected:** `core/script_codec.py:34-35, 215-220, 278-284, 435-446`.

**Trigger:** Serialize a dialogue body containing a line such as `  @@Injected` (or a tab followed by `@@`). The serializer's `CSIF_BODY_ESCAPE_RE` only matches `@@` at column zero. The parser deliberately strips leading spaces/tabs before header recognition, so it reinterprets the body line as a new header.

**Observed:**

```text
serialized= '@@A\nline 1\n  @@Injected\nline 3\n'
parsed_blocks= [('A', 'line 1'), ('Injected', 'line 3')]
original_text= 'line 1\n  @@Injected\nline 3'
```

The original dialogue is split into two blocks and the indented line is lost from the first block. This is a round-trip data corruption defect in Copy Box / paste workflows; it can also redirect following text to an unintended speaker.

**Fix direction:** Align the two sides of the grammar. During serialization, escape header-like lines after optional leading horizontal whitespace while preserving that whitespace. During parsing, unescape exactly one escape slash after optional leading whitespace before appending the line to the body. Add round-trip tests for leading spaces, tabs, one-or-more pre-existing backslashes, metadata-looking `@@!` lines, and both sparse and non-sparse headers. Preserve the documented ability to accept indented actual CSIF directives.

### S2-02 — P1 — `[SANDBOX-REPRODUCED]` — Auto Word Wrap can leave unjournaled partial edits when Auto Insert Box is off

**Affected:** `misora.py:17333-17355, 17372-17514, 17574-17580` (`MisoraApp.apply_auto_word_wrap`).

**Trigger:** Run Auto Word Wrap over multiple boxes with `auto_insert_boxes=False`; the first target wraps successfully, then a later target raises while being processed. The pre-operation `old_records` / `old_removed` snapshot is only captured when `effective_auto_insert` is true. The exception handler restores only in that mode. Pending `BoxEditDelta`s are recorded only after the entire loop completes.

**Observed using a real `StoryDocument` with two one-segment boxes and an injected second-target `inject_box` exception:**

```text
initial_boxes= 2 ['alpha beta gamma', 'delta epsilon zeta']
toast= ('Auto Word Wrap failed: injected second-target failure',)
result= {'wrapped': 0, 'skipped_locked': 0, 'still_over_3': 0, 'total_targets': 2, 'inserted_boxes': 0, 'skipped_tolerance': 0, 'skipped_multiseg_split': 0}
texts_after= ['alpha\nbeta\ngamma', 'delta epsilon zeta']
undo_depth= 0
```

The first box is changed, the method reports zero wraps, and the undo journal is empty. The document can subsequently be saved with an edit the user cannot undo.

**Fix direction:** Make every Auto Word Wrap invocation transactional, not just auto-insert mode. Snapshot/restore document records, removed records, modified UID/selection state for both modes; alternatively stage every output before mutating and commit one atomic delta only after all targets validate. Update reported stats only after commit. Add a failure-injection test for the second target in both auto-insert settings.

### S2-03 — P1 — `[SANDBOX-REPRODUCED]` — Failed `_apply_delta` can partially mutate a document while undo/redo reports rollback success

**Affected:** `misora.py:12932-12944, 12946-12980, 13020-13050, 13393-13415, 13501-13534`.

**Trigger:** A delta mutates the model and then raises before `_apply_delta` returns `True`. The undo/redo loops append a delta to `applied_deltas` only after it returns successfully. On failure, the failed delta is therefore excluded from the rollback loop. When it is the first delta, the operation is simply restored to its undo/redo stack and the status says the batch was rolled back.

Two branches demonstrate the problem:

- `BoxStructuralDelta` applies multiple `insert_box` calls sequentially without a local transaction. If a later insertion raises, earlier insertions remain.
- `DocumentRecordsDelta` assigns `current_doc.records` and `removed_records` before `_rebuild_boxes()`. If the rebuild raises, the records replacement remains installed.

**Observed with a direct `_apply_delta` harness:**

```text
structural_exception= RuntimeError injected second insert failure
structural_boxes_after_failure= 1 insert_calls= 2
records_exception= RuntimeError injected rebuild failure
records_after_failure= ['after']
```

The structural fake accepted the first insertion and raised before the second; the first box remained. The records fake raised from `_rebuild_boxes`; `records` remained changed from `['before']` to `['after']`.

**Fix direction:** Make each `_apply_delta` implementation failure-atomic, including `BoxStructuralDelta` and `DocumentRecordsDelta`, by taking a local model/provenance/selection snapshot and restoring it if any step raises. The outer undo/redo rollback should not assume a throwing delta had no side effects. Add failure-injection tests asserting full equality of records, boxes, removed UID sets, locks, JP-key state, selections, and history stacks after failed undo and failed redo. Do not display “batch was rolled back” unless the document was actually restored.

### S2-04 — P2 — `[SANDBOX-REPRODUCED]` — `.misora` loader coerces malformed flags and leaks `TypeError`

**Affected:** `core/workspace.py:127-167`.

**Triggers and observations:**

```text
WorkspaceSession.from_dict({'schema_version': 1, 'files': [], 'is_box0_active': 'false'}).is_box0_active
# True

WorkspaceSession.from_dict({'schema_version': True, 'files': []}).schema_version
# 1 (bool compares equal to integer 1)

WorkspaceSession.from_dict({'schema_version': 1, 'files': [], 'view_mode': []})
# TypeError: unhashable type: 'list'
```

A string value that says `false` resumes in Box 0, `True` is accepted as schema version 1, and an object/list in a set-membership field escapes the documented `WorkspaceError` validation path. This can restore the wrong editor view or prevent workspace loading with an unexpected exception.

**Fix direction:** Validate `schema_version` as an `int` but not `bool`; require `is_box0_active` to be an actual `bool`; check `isinstance(view_mode, str)` and `isinstance(search_scope, str)` before set membership. Reject invalid fields with `WorkspaceError` (or apply a clearly documented scalar fallback) rather than coercing arbitrary truthy values.

### S2-05 — P2 — `[SANDBOX-REPRODUCED]` — Explicit undo batch owner can misroute another file's deltas

**Affected:** `core/undo_journal.py:215-240, 254-265`.

**Trigger:** Start a batch with `file_path='A'`, then record a delta whose `file_path='B'`. `record()` appends the delta without validating its path. `end_batch()` pushes the whole operation to `_batch_file` (`A`).

**Observed:**

```text
j.begin_batch('misbound batch', file_path='A')
j.record(BoxEditDelta(..., file_path='B'))
j.end_batch()
get_undo_depth('A') == 1
get_undo_depth('B') == 0
```

The edit to B is invisible to B's undo stack and is attributed to A's revision/dirty checkpoint. The path mismatch is caller-triggered; I did not find a current production call site that deliberately mixes document paths in one batch, but the journal silently accepts it rather than enforcing per-file isolation.

**Fix direction:** When a batch has an owner path, reject any child delta whose non-empty normalized `file_path` differs. When the batch has no owner, bind on the first path and enforce that same path for subsequent deltas. Multi-file changes should use an explicit multi-file operation such as `BulkFileDelta`, or be split into per-file operations with independent revision accounting.

### S2-06 — P2 — `[SANDBOX-REPRODUCED: MOCK WIN32 API]` — Clipboard is cleared before replacement memory is allocated

**Affected:** `core/win_clipboard.py:99-117`.

**Trigger:** `OpenClipboard` and `EmptyClipboard` succeed, but `GlobalAlloc` returns null (the same destructive outcome occurs when `GlobalLock` fails).

**Observed with `win32_clipboard_set()` called against stubbed Win32 APIs:**

```text
return= False
clipboard_after= None
user32_events= [('OpenClipboard', None), ('EmptyClipboard',), ('CloseClipboard',)]
kernel32_events= [('GlobalAlloc', 2, 18)]
```

The pre-existing clipboard contents (`'previous text'`) are discarded even though the write returns `False`. This was a mock failure-path reproduction, not a native Windows run.

**Fix direction:** Allocate, lock, populate and unlock the movable HGLOBAL before opening/emptying the system clipboard. If preparation fails, return without touching the existing clipboard. Then open, empty and publish; retain correct ownership transfer (`SetClipboardData` success transfers the handle to Windows) and free the prepared handle on every pre-publication failure. Add Windows-native allocation/lock/publish failure tests.

## Checks that did not produce findings

- **Ruler tiers:** With calibrated widths `{54:540, 59:590, 66:660, 74:740}`, pixel boundaries produced `539→T1, 540→T1, 541→T2, 590→T2, 591→T3, 660→T3, 661→T4, 740→T4, 741→T5`. Vertical coupling produced `3L→T1, 4L→T3, 5L→T5, 6L→T5`. Boundary and 4L/5L coupling math matched the declared contract.
- **Wrap tolerance:** With `safe_width=4`, `tolerance_max_width_px=5`, and input `abcde\nfghij`, `reflow_existing_breaks=False` preserved both existing lines and reported `skipped_tolerance=True` / `still_overflows_width=True`; `True` reflowed the paragraph and wrapped to the strict width. No defect found in this tested edge.
- **NGUI:** Valid `[FF0000]`, `[FF0000-00FF00]`, nested `[b][i]...[/i][/b]`, `<size=22>`, and complete `[rub:...][/rub]` tokens survived wrapping. `split_wrapped_lines_into_boxes()` carried opening tags into continuation chunks and closed/reopened them at boundaries. Unmatched open/close tags were preserved as malformed input rather than silently repaired; `[c0-c1]` is not a valid color token under the current six/eight-digit hex grammar. No finding raised for malformed source markup.
- **Multi-segment and segment mismatch:** The Auto Word Wrap multi-segment branch wraps each segment separately and stores `old_seg_texts` / `new_seg_texts`; it does not split a multi-segment box into continuation boxes. `StoryDocument.inject_box()` rejects a `seg_texts` length mismatch before mutation, and `_apply_delta(BoxEditDelta)` also checks the target segment count. A two-element `seg_texts` array for a one-segment box raised `ValueError` and left records unchanged.
- **CSIF sparse addressing:** `@@#1` and `@@#3` parse as 1-based sparse indices; `@@#01` plus `@@#1` is rejected as a duplicate; mixed sparse/non-sparse and index `#0` are rejected; out-of-range sparse application raises before changing document records.
- **Dirty checkpoints and Box 0:** Pure journal checks showed independent A/B stacks and checkpoint revision behavior. A saved revision became dirty after undoing behind the saved state and clean again after redo returned to the saved revision. Direct `_apply_delta` probes showed `MetadataDelta` activates Box 0 and a following `BoxEditDelta` returns to dialogue mode. No Box 0 transition defect found in those probes.
- **Workspace happy path:** `.misora` save/load round-trip preserved entries, lock keys, active file, Box 0, view mode and search scope; relative path resolution found the test file.
- **BOM/encoding:** UTF-8 BOM, UTF-16LE BOM, UTF-16BE BOM and CP932 test inputs round-tripped through `detect_encoding_and_decode()` plus `encode_with_metadata()` when using their detected uniform newline style. The low-level metadata model stores a single newline style; the XUnity sync path separately retains per-line EOL pairs and chooses `newline=None` for mixed-EOL writes. Therefore I did not raise a broad mixed-EOL application-loss finding based only on the low-level normalization probe.
- **Raw text snapshots:** Reviewed `core/raw_text_snapshot.py` identity-based matching, synthetic-continuation exclusion, fail-closed ambiguous remapping and segment-count guard. No defect was reproduced in the available headless scope.

## Sandbox experiment log

All commands below were run from the extracted repository directory unless otherwise stated.

### Source baseline and environment

```text
python -V
Python 3.13.5
```

The project specification targets Python 3.12 on Windows. The extracted source had no Git metadata, so I fetched the exact `bc064248a3daf9fddd31206830be6dfd473ef36f` versions from GitHub and recomputed Git blob hashes locally. These matched for `misora.py` and `core/{undo_journal,raw_text_snapshot,workspace,ruler_tiers,word_wrap,ngui_tags,script_codec,text_encoding,win_clipboard}.py`.

### Automated tests

```text
pytest -q --tb=short tests/test_script_codec.py
14 passed in 0.16s

pytest -q --tb=short tests/test_misora_core.py tests/test_bugfix_w1a_core_data_safety.py tests/test_stab_w1_04_v2_empty_and_inject_contract.py
30 passed, 2 skipped, 23 subtests passed in 0.36s

pytest -q --tb=short tests/test_sub01_subtitle_model_and_codecs.py
15 passed, 12 subtests passed in 1.18s
```

Tk-dependent test groups could not run in this headless container. Representative results:

```text
tests/test_s7_undo_speaker_safety.py: 4 passed, 6 setup errors
_tkinter.TclError: couldn't connect to display ":0"

tests/test_s8b3_encoding_detection.py: 10 setup failures
_tkinter.TclError: couldn't connect to display ":0"

tests/test_s9c_workspace_safety.py: 3 passed, 1 setup failure
_tkinter.TclError: couldn't connect to display ":0"
```

Other UI-heavy undo/workspace/ruler/wrap suites (`test_p3_s07_undo_locks_raw.py`, `test_p3_s16_misora_workspace.py`, `test_p3_s17_pixel_rulers.py`, `test_v15_s06_tools_word_wrap.py`, `test_v15_s09_core_fixes_54d.py`) likewise failed or stopped at Tk setup due to the missing display. No full GUI suite result is claimed.

### Targeted reproductions

1. **CSIF indented-header round-trip:**

```bash
python - <<'PY'
from core.story_ast import Record, StoryDocument
from core.script_codec import serialize, parse

doc = StoryDocument([Record(6, 'print', ['A', 'line 1\n  @@Injected\nline 3'])])
csif = serialize(doc, include_metadata=False)
print('serialized=', repr(csif))
print('parsed_blocks=', [(b.speaker, b.text) for b in parse(csif).blocks])
PY
```

Observed output is recorded under S2-01.

2. **Auto Word Wrap partial mutation:** invoked `MisoraApp.apply_auto_word_wrap()` on a real `StoryDocument` containing two dialogue boxes; stubbed only UI methods and made the second `inject_box` call raise. Output is recorded under S2-02; `undo_depth=0` after the method returned.

3. **Failed delta atomicity:** invoked `MisoraApp._apply_delta()` on small host/document doubles. The structural double allowed one insert then raised on the next; the records double raised from `_rebuild_boxes()` after the records list assignment. Output is recorded under S2-03.

4. **Workspace input validation:** called `WorkspaceSession.from_dict()` with `is_box0_active='false'`, `schema_version=True`, and `view_mode=[]`. Output is recorded under S2-04.

5. **Per-file batch ownership:** recorded a `BoxEditDelta(file_path='B')` inside `begin_batch(..., file_path='A')`. Observed depths were A `1`, B `0`.

6. **Clipboard allocation failure:** called the actual `win32_clipboard_set()` function with stubbed `_user32` and `_kernel32`; forced `GlobalAlloc` to return `0`. Output is recorded under S2-06. This verifies function control flow only, not Windows ABI behavior.

7. **Ruler, wrap and NGUI:** directly called `compute_dialogue_tier()`, `wrap_text()` and `split_wrapped_lines_into_boxes()` with the boundary widths and tags listed in the no-finding checks above.

8. **Sparse/segment guards:** called `parse()`, `apply_to_document()` and `StoryDocument.inject_box()` with duplicate, mixed, zero, out-of-range sparse indices and mismatched segment arrays. The checks rejected invalid inputs without changing document records.

9. **Workspace save/restore:** saved and loaded a temporary `.misora` file using `save_workspace()` / `load_workspace()`; equality and relative resolution both returned `True`.

### Uploaded samples and tooling limitation

The ZIP contains these four binary samples:

```text
storydata_5012006.unity3d                       13,748 bytes
storydata_movie_501200601.unity3d                2,403 bytes
lipsyncothers_lipsync_gacha_1810.unity3d         2,349 bytes
lipsyncothers_lipsync_love_1810.unity3d          3,899 bytes
```

It contains `master_cdb_derived.db`, `masterdata_master_0003.cdb`, and the repository's `core/glossary_v4/` directory; a file literally named `master.db` was not present in the extracted pack. `UnityPy` was not installed (`ModuleNotFoundError`). Attempting to install it with `python -m pip install -q 'UnityPy>=1.20.0'` failed because package-index DNS/network access was unavailable. Consequently, no claim is made that the sample bundles were decoded or that actual in-bundle text was fed into these Segment 2 tests. The data-integrity reproductions use real application AST/codec classes and synthetic adversarial dialogue strings.

## Recommended fix order

1. Fix S2-01 CSIF body escaping/parser alignment before further CSIF copy/paste use.
2. Fix S2-02 Auto Word Wrap transactionality; it currently permits an unjournaled partial edit on an ordinary user action failure.
3. Fix S2-03 per-delta atomicity before relying on the undo/redo “batch rolled back” guarantee.
4. Harden `.misora` type validation and clipboard allocation order.
5. Enforce per-file batch ownership in `MasterUndoJournal` and add a regression test.

No cosmetic findings were included. The intentional `DEF-01` single-space sentinel was not flagged.