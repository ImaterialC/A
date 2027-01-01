# Segment 12 — Auto Story Worker / QC / Apply audit

**Target:** `ImaterialC/Misora-Editor` `main@8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`).
**Scope:** `core/story_worker.py`, `story_qc.py`, `story_family.py`, `story_packet.py`, `story_apply.py`, `story_bundle.py`, `story_files.py`, and `story_holds.py`.
**Method and limits:** Canonical source was read directly at the pinned commit. No attached Glossary v4 artifact was available in this conversation. No UnityPy import or bundle load was performed. `PROVEN-IN-SANDBOX` means a focused Python/stdlib synthetic probe exercised the cited source branch or its exact predicate; it is not a full desktop/integration-suite pass. All other findings are `SOURCE-OBSERVED`.

## 1. BUG (P0/P1/P2)

### P2 — Direct-mode `@v4` can leak through as a translation

**Evidence: PROVEN-IN-SANDBOX.** `parse_direct_block_reply()` explicitly recognizes and removes the `@v4` header (`core/story_worker.py:125-136`). The slot parser permits a leading `@` when doubled and removes one escape (`core/story_worker.py:92-115`). However, `WIRE_ECHO` only recognizes `@batch`, `@hold`, and `@end`; `_validate_value()` rejects only matches from that expression (`core/story_worker.py:302-338`).

A synthetic direct reply slot body `@@v4` decodes to the value `@v4`. The wire-echo expression returns no match, and the worker's prose check accepts `@v4` for a Japanese source line (the `4` satisfies its alphanumeric-content guard). This allows a reserved transport header to reach the restored translation. Add the standalone `@v4` control marker to the guarded protocol vocabulary, while retaining the existing source-literal exception.

### P2 — The window overflow cap contradicts box-atomic batching

**Evidence: PROVEN-IN-SANDBOX.** `_WINDOW_BOX_OVERFLOW_MAX` is 15 (`core/story_worker.py:587-591`). When the normal window limit is reached, `_window()` appends at most 15 further entries from the active box and then stops (`core/story_worker.py:881-900`). Its comment says the active box is finished so that a box is never split, but there is no overflow error or explicit split state.

A synthetic 600-slot fixture with a 36-segment box beginning at the 350-slot boundary produced a first window containing only 16 of that box's 36 segments; the other 20 remained for the next turn. `run_worker()` performs one-pass box self-heal only over slots in the current payload (`core/story_worker.py:1190-1232`), so the omitted siblings cannot participate in the same atomic retry. Either enforce a maximum box size before dispatch or explicitly surface a split-box mode and disable the atomicity claim for that case.

### P2 — Duplicate-translation QC misses multi-record ADV boxes

**Evidence: PROVEN-IN-SANDBOX.** `story_packet.fields()` emits a distinct address for each record in an ADV box (`core/story_packet.py:117-135`), including `yield [i], 1, box, segment, role` for each dialogue segment. `check_translation_qc()` initializes `slot_pairs` inside the per-address loop (`core/story_qc.py:149-150`) and runs the duplicate check only when that one field has at least two slots (`core/story_qc.py:223-240`). It does collect `box_slots` across fields, but the duplicate check does not use that aggregate.

A synthetic two-segment, same-box fixture with distinct Japanese sources and identical English translations produced zero `duplicate_multiline_slot` findings. Newline-separated slots in one address can be compared; the normal multi-record box layout cannot. Aggregate the duplicate check by `box_id` after collecting all address fields, preserving source-difference and short-vocalization exclusions.

### P2 — Stage-0 auto-fix metadata records a stale intermediate value

**Evidence: PROVEN-IN-SANDBOX.** `auto_fix()` records the `latin_middot` event immediately after that transformation (`core/story_worker.py:192-200`), then removes pre-punctuation spaces, converts Unicode ellipses, and normalizes terminal Japanese punctuation (`core/story_worker.py:202-206`). Those later mutations do not update or append to the event list. When the input has only an ellipsis or punctuation change, no event is recorded at all. `_prepare_value()` and `audit_with_meta()` propagate this list as auto-fix metadata (`core/story_worker.py:404-414`, `core/story_worker.py:475-492`).

Synthetic examples confirmed `Hello… world` becomes `Hello... world` with no event, and `Hello・World…` records `after: Hello·World…` although the final result is `Hello·World...`. The reported repair history therefore does not describe the persisted translation. Record the final post-pass value (or a complete ordered diff) only after all deterministic transforms have completed.

### P2 — Run-scoped receipt checks accept an unbound legacy receipt

**Evidence: PROVEN-IN-SANDBOX.** `_receipt_destination()` accepts the legacy key set `{sha,file,state}` and defaults `require_provenance=False` (`core/story_apply.py:309-333`). `expected_run` is compared only when a `run` key exists; `expected_source_sha` is compared only when `sid`/`source_sha` exist. `_inspect()` calls it without enabling strict provenance (`core/story_apply.py:337-368`), and `owned_output()` does the same (`core/story_apply.py:396-402`).

The active workflow supplies both expected values during pending-receipt reconciliation (`core/story_workflow.py:1179-1183`), and reset inspection also supplies the expected run/source (`core/story_reset.py:233-234`), yet a legacy receipt with neither binding is still accepted. A synthetic predicate probe confirmed the legacy shape passes despite both expectations being present. Consequently, a run-scoped recovery/undo can classify or remove an output on leaf-name and content-hash evidence alone. Make strict provenance mandatory whenever a caller supplies run/source expectations; preserve legacy handling in a separate explicit migration/read-only path. The existing legacy-compatibility test only exercises the unscoped form (`tests/test_story_workflow_headless_contract.py:1790-1815`).

### P2 — CDN recovery replacement is not compare-and-swap against the verified original

**Evidence: PROVEN-IN-SANDBOX.** `story_holds.verify()` rechecks `_target()` against the earlier `(path,fingerprint)` snapshot and then calls `write_bytes_atomic(path, raw)` (`core/story_holds.py:149-152`). `write_bytes_atomic()` uses the default `overwrite=True` (`core/story_files.py:315-325`). The overwrite path snapshots the destination only when its own `os.lstat()` runs, then compares that snapshot with a later `lstat()` (`core/story_files.py:262-302`); it has no expected fingerprint parameter tied to the earlier `_target()` result.

A concurrent replacement between the last `_target()` check and the overwrite routine's initial stat is therefore adopted as the new baseline and can be overwritten. There is also an absent-to-appeared window: when the first stat finds no destination, `expected_stat` remains `None`, so a regular file appearing before the second stat is not rejected. A synthetic interleaving probe replaced a concurrently-created file. Pass the verified original identity/hash into the atomic publisher and reject any mismatch, including an initially absent destination that appears.

### P2 — PA-04 registry state is outside the install crash-recovery transaction

**Evidence: SOURCE-OBSERVED.** For `auto_insert_box`, `install()` writes a `pending` receipt, publishes the bundle, then writes the artificial-box registry entry, and only afterward marks the receipt `installed` (`core/story_apply.py:280-301`). If the process stops after publication but before the registry write completes, `_inspect()` recognizes the matching output as `recoverable_promote` and `reconcile_pending_receipt()` only changes the receipt state to `installed` (`core/story_apply.py:337-390`); it does not rebuild or verify the registry.

The registry is functionally significant: `restore_artificial_box_tags()` restores PA-04 descriptors only from the SHA-keyed entry (`core/continuation_box.py:457-520`), and installed-bundle inspection invokes it (`core/installed_bundles.py:233-235`). A recovered install can therefore be reported as installed while its artificial continuation-box tags are permanently absent from subsequent reopen operations. Store sufficient descriptor data in the recoverable transaction or make pending promotion idempotently repair/verify the registry before committing `installed`.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### OVERENG — Production download logic introspects test doubles

**Evidence: SOURCE-OBSERVED.** `_replacements()` imports `unittest.mock.MagicMock` and `NonCallableMock`, tests whether `story_kyouka.download_replacements` is a mock, and changes the production call signature by omitting `progress` only for mocks (`core/story_holds.py:95-114`). This makes production behavior depend on a test framework implementation detail and can conceal an incomplete fake/API contract. Define one stable callable interface and make test doubles accept the same optional progress callback.

## 3. OPINI / KRITIK / SARAN (OPINION)

**Positive checks:** `story_worker.py` has only standard-library top-level imports (`core/story_worker.py:1-14`), preserving standalone deployment. Synthetic probes passed the `@batch` / `@v4` parser happy paths and doubled-leading-`@` decoding; `%3D` markup passed the equals guard; single-kanji truncation was rejected; gasp-only/punctuation-plus-token cases passed; the exercised translated-ruby, dropped-ruby, invented-reading, and unbalanced-ruby cases produced the expected outcomes. The checkpoint probe moved a newly-invalid cached value into isolation while preserving a valid hold, and the first-pass self-heal probe staged valid siblings of a failed box for a coherent retry. These are focused branch probes, not a substitute for the full test suite.

`check_compiled_bundle_health()` is a substantial Gate-1 safeguard by inspection: it checks the compiled container header, reopens the asset, verifies asset/path identity, checks ADV binary/layout equality, and validates compiled text/markup/break behavior; the Movie/LipSync paths also check row/timing/text round trips (`core/story_qc.py:341-666`). It was not executed here because the request excluded UnityPy. `story_bundle.load_story_bytes()` likewise has strong source-level inventory, path-id, and round-trip checks; `story_files.assert_no_reparse_in_path()` walks existing path components. No additional defect in those guards was established by this pass.

**Recommendations:**

1. Make transport syntax a single shared vocabulary for parsing and wire-echo rejection; add a regression for escaped `@@v4` inside a slot.
2. Build a box-level QC index once and run duplicate/shift checks over the aggregate, with fixtures spanning multiple `Record` objects in one box.
3. Treat the 15-sibling window cap as an explicit exceptional mode: either reject/flag an oversized box, or tell the worker the box is split and avoid describing that retry as atomic.
4. Separate legacy receipt migration from run-scoped ownership. A provided expected run/source should imply that those fields must exist and match before promote, install reuse, or undo.
5. Change atomic replacement to accept an expected destination identity from the caller; reparse checks and a self-consistent internal stat pair do not close the caller-to-publisher race.
6. Make PA-04 registry descriptors part of the durable receipt/recovery intent, or repair the registry during every promotion before declaring the output installed.
7. Emit auto-fix metadata from the final normalized value so audit records are reproducible and complete.
8. Remove the `unittest.mock` branch from production and make the progress callback part of the downloader's documented signature.