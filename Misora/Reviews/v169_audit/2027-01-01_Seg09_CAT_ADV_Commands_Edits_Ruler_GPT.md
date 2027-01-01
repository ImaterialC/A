# Segment 09 — CAT ADV Commands, Edits, Ruler (v1.6.9)

Source: ImaterialC/Misora-Editor, main at 8ced16c5a67a0bab8b144685a136009941e8a8e9.
Review scope: core/adv_commands.py, core/adv_edits.py, core/ruler_tiers.py, ui/adv_inspector.py, ui/kernels/adv_host_kernel.py.
Method: canonical source read at the exact pin. No UnityPy or Windows display used. Existing tests were inspected, not executed; no result is labeled PROVEN-IN-SANDBOX. Cross-references to StoryDocument/PA-04 are included only to verify the command-ID contract consumed by the scoped files.

## 1. BUG (P0/P1/P2)

### P1 — Branch protection consumes an un-normalized command-ID namespace

**SOURCE-OBSERVED**

- The official table in core/adv_commands.py:17-60 labels 7=TAG, 8=GOTO, 11=CHOICE; BRANCH_COMMANDS is exactly {7, 8, 11} at :157. resolve_document_adv_state() applies that set directly to each raw record.cmd_id and keeps the branch flag sticky for every later segment at :295-303.
- Both edit paths reuse the same numeric assumption: assess_existing_adv_edit() rejects any record whose cmd_id is in BRANCH_COMMANDS at core/adv_edits.py:227-245; _local_gaps() repeats the test at :343-368; _local_candidate() trusts the projected segment.branch at :481-502. The UI passes current_doc directly into assess_adv_scopes() at ui/kernels/adv_host_kernel.py:999-1005; no opcode-dialect normalization occurs at that boundary.
- The existing StoryDocument command codec exposes a conflicting mapping: core/story_ast.py:43-59 maps 7=BGM, 8=SE, 11=WAIT, 91=choice, 92=choice_jump, and 122=flag_jump; its inverse mapping repeats those names at :63-78. The PA-04 contract fixtures likewise construct 91/92/122 as choice/jump records at tests/test_pa04_headless_contract.py:327-330. By contrast, the new official table labels 91=SE_EFFECT, 92=CHARACTER_UP_DOWN, and 122=TEXT_START at core/adv_commands.py:110-111,141.
- The current projection test only exercises synthetic cmd_7/cmd_8/cmd_11 records as official branches at tests/test_stab_w1_05_ast_voice_span.py:467-478; it does not exercise the existing StoryDocument names/IDs or state which numeric dialect the input document uses.

Impact: if a legacy/v2 StoryDocument reaches this host path without an upstream opcode conversion, ordinary BGM/SE/WAIT records at 7/8/11 can taint all later boxes as “Branch path unknown” and disable valid edits. More seriously, actual legacy choice/jump records at 91/92/122 are not in the guard set, so shared 36/85 edits or local overrides can be planned across a non-linear region as though it were a linear consumer range. This is an edit-integrity risk, not just a display-label mismatch.

Do not fix this by blindly unioning both ID sets: the official table assigns different meanings to 91/92/122. Establish the record dialect at the import boundary (or explicitly validate a canonical cmd-name/ID pair), normalize to one internal enum, and test both formats before allowing native edits. Until that contract is explicit, the planner should refuse a document whose opcode namespace is ambiguous.

### P2 — WINDOW_VISIBLE 41/80 disagreement can invalidate the s23-normal ruler

**SOURCE-OBSERVED**

- The official command table calls 41 WINDOW_VISIBLE and 80 EFFECT_ENV at core/adv_commands.py:60,99; WINDOW_VISIBLE is tracked at :148-159. _parse() recognizes only literal true/false for ID 41 at :224-240.
- The existing StoryDocument mapping instead calls ID 41 bloom and ID 80 window_visible at core/story_ast.py:49-58,68-77. The PA-04 test fixture also uses ID 80 as window_visible with a numeric argument at tests/test_pa04_headless_contract.py:323-337.
- resolve_document_adv_state() treats every ID 41 record as the official visibility setter, regardless of cmd_name, at core/adv_commands.py:296-315. A legacy ID 41 bloom record with a non-boolean argument is therefore projected as Invalid WINDOW_VISIBLE; _box() adds that invalid-setting reason at :243-270. evaluate_dialogue_resize() then suppresses selected_step whenever reasons exist and reports uncalibrated confidence at core/ruler_tiers.py:245-267. Conversely, a legacy ID 80 window_visible record is not tracked at all. The local-override gap helper also recognizes only ID 41 / "true" at core/adv_edits.py:367-400.
- Existing focused tests cover ID 41 true/invalid, but not the 80 form or the conflicting ID 41 bloom case, at tests/test_stab_w1_05_ast_voice_span.py:437-448.

Impact: legacy-shaped inputs can produce false “Invalid 41 WINDOW_VISIBLE” reasons and remove the calibrated ruler fit; the 80 visibility state is omitted from projection and local splice anchoring. The official mapping may be correct for native bundle records, but the consumer currently has no source-dialect check to distinguish those from StoryDocument’s older mapping. Resolve this together with the P1 namespace issue; do not silently treat 80 as an alias in the official dialect.

No P0 issue was identified in the reviewed source.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### O1 — Combobox behavior is coupled to private ttk popdown internals

**SOURCE-OBSERVED**

ui/adv_inspector.py:240-288 posts the native Combobox popup by calling ttk::combobox::Post, reaches into the theme-generated .popdown.f.l widget path, and installs ten individual digit bindings so the first digit replaces the preset. _dispose_picker() also calls ttk::combobox::Unpost and inspects both picker and popdown grabs at :173-194. This is carefully defensive, but the .popdown.f.l path is an implementation detail rather than a stable ttk API. Keep all of this behind the existing helper boundary and add a small Tk-version/theme compatibility test; avoid spreading the Tcl paths further.

### O2 — Local override proof is repeated several times per user action

**SOURCE-OBSERVED**

The local flow re-assesses and simulates in plan_local_adv_override() at core/adv_edits.py:527-549, prepares and proves the splice again in prepare_local_override() at :573-583, and re-runs candidate/projection/shape proofs for Undo/Redo in replay_local_override_matches() at :655-682. The host also re-proposes immediately before commit at ui/kernels/adv_host_kernel.py:1090-1122. This is defensible fail-closed behavior, but it repeats deep-copy/rebuild work over the full record list. Consider retaining a deterministic proof fingerprint in the proposal and rechecking only its live preconditions at commit/replay, while preserving the current refusal behavior on any mismatch.

### O3 — Ruler lifecycle has several overlapping scheduling mechanisms

**SOURCE-OBSERVED**

The ruler combines a bounded retry timer at ui/kernels/adv_host_kernel.py:1476-1506, a one-time Map hook at :1509-1524, pack-order reconciliation at :1527-1589, and a separate coalesced idle redraw at :1760-1794. The mechanisms address real Tk map/geometry timing, but the interaction among _ruler_clean_needs_paint, _ruler_clean_map_bound, _ruler_retry_count, and the two job IDs is difficult to reason about. A single documented redraw state machine, with explicit Map/Configure transitions, would be easier to maintain.

## 3. OPINI / KRITIK / SARAN (OPINION)

### O4 — The core edit transaction design is otherwise strong

**SOURCE-OBSERVED**

- Tombstoned rows are skipped by the projection at core/adv_commands.py:296-300. Per-segment snapshots preserve source provenance and branch certainty at :302-325.
- Shared replay checks lifetime, record structure, source UID, and the exact one-token change in core/adv_edits.py:281-308; local replay revalidates the splice and projection at :655-700. ui/kernels/adv_host_kernel.py:10-63 rolls back records/boxes/removals, dirty flags, and journal state when commit/checkpoint publication fails.
- _adv_flush() verifies widget ownership, session document/box identity, and synchronized text before allowing ADV mutation at ui/kernels/adv_host_kernel.py:1008-1038. Quick Edit keeps a single BoxSnapshotReplaceDelta session at :606-775. I found no source-observed lost-edit race in the requested Quick Edit flush/sync paths.
- AdvInspector disposes the picker before scope selection, rechecks the captured context before proposal/application, and cancels stale picker callbacks by widget identity at ui/adv_inspector.py:222-305,354-390. The focus-out deferral and scope dialog grab look coherent; no rapid-switch defect is established from source alone.

### O5 — Ruler arithmetic is coherent; calibration remains an estimate

**SOURCE-OBSERVED**

core/ruler_tiers.py:175-226 validates monotonic profile widths and produces the fitted reference widths. evaluate_dialogue_resize() chooses horizontal and vertical steps independently, uses the larger step, treats measured boundaries inclusively, and suppresses a selected fit whenever a reason exists at :245-267. I found no arithmetic defect in the s23-normal selection math. Keep the UI’s estimated/assumed/uncalibrated distinction; this source audit does not establish live-game calibration accuracy.

### O6 — Close the test matrix around record dialects and non-visual replay

**SOURCE-OBSERVED**

The highest-value missing coverage is a paired fixture matrix for native-bundle IDs versus legacy/v2 StoryDocument IDs. It should include BGM/SE/WAIT versus TAG/GOTO/CHOICE, choice/jump IDs 91/92/122, WINDOW_VISIBLE 41 versus legacy 80, and VO 12 with more than one voice cue. Run the same projection, ruler, shared edit, local splice, tombstone, and Undo/Redo assertions against each supported dialect. For UI regressions, retain headless tests for stale picker callbacks, popup focus-out, quick-edit flush on box switch, Alt/Control/Shift navigation guards, and clearing highlights while search results remain. These tests were not executed in this review.

Tally: BUG P0=0, P1=1, P2=1; OVERENG=3; OPINION=3.