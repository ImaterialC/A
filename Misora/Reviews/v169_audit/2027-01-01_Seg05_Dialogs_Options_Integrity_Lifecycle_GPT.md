# Blind Adversarial Audit — Segment 05: Dialogs, Options, Integrity & Lifecycle

- **Date:** 2027-01-01 (WIB)
- **Repository:** `ImaterialC/Misora-Editor`
- **Branch / exact source revision:** `main` @ `8ced16c5a67a0bab8b144685a136009941e8a8e9`
- **Version:** `v1.6.9`
- **Destination:** `ImaterialC/A` — `Misora/Reviews/v169_audit/2027-01-01_Seg05_Dialogs_Options_Integrity_Lifecycle_GPT.md`
- **Method:** Canonical source read at the exact SHA for every requested file. Two narrow cross-file reads (`ui/kernels/document_io_kernel.py`, `core/tier2_backup.py`) were used only to resolve open-tab and checked-path semantics.

## 1. BUG (P0/P1/P2)

**Verification boundary — SOURCE-OBSERVED only.** The requested runtime/sandbox probes were not executed. A local checkout could not be obtained because the execution container could not resolve `github.com`; no Tk runtime or Windows DPAPI execution was available. Consequently, this report contains no `PROVEN-IN-SANDBOX` claims.

### P0
- None found in the reviewed source.

### P1
- None found in the reviewed source.

### P2

1. **AI Quick Launch reports a successful save even when persistence fails — SOURCE-OBSERVED**
   - **Location:** `ui/dialogs/options_tabs/ai_log_tab.py:253-277`, `_save_quick_launch_urls()`.
   - The method validates and normalizes the values, mutates `app._ai_quick_launch_urls`, then calls `app._save_user_prefs(silent=True)` at line 272 without checking its Boolean result. It unconditionally sets “AI Quick Launch URLs saved.” and returns `True` at lines 273-277.
   - The writer explicitly returns `False` on DPAPI failure and on other persistence errors (`ui/kernels/lifecycle_prefs_kernel.py:1075-1092`, `_save_user_prefs()`). In that case the UI reports durable success while only the in-memory mapping changed; restart reloads the previous URLs.
   - **Impact:** User changes can be silently lost after a restart, particularly when the shared preferences write is blocked by credential encryption or filesystem failure.
   - **Correction:** Check the writer result before success feedback/return. Preserve or roll back the prior in-memory mapping on failure, and show an error state instead of “saved.”

2. **Exit-time preference-save failure is effectively invisible while the application still exits — SOURCE-OBSERVED**
   - **Location:** `ui/kernels/lifecycle_prefs_kernel.py:195-212`, `_on_app_exit()`; failure contract at lines 1075-1092, `_save_user_prefs()`.
   - When `_save_user_prefs(silent=True)` returns false, the handler logs a warning and calls `set_status("Warning: Failed to save preferences on exit.")` at lines 196-207. It then immediately calls cleanup and `destroy()` at lines 210-212. There is no message box or other persistent acknowledgement before the root is destroyed, so the status-label update is not a dependable user-visible warning.
   - This path also contradicts the handler docstring at lines 135-139, which says exit aborts if any save fails; preference failure is explicitly treated as “continuing exit.”
   - **Impact:** Current-session preferences may be lost without the user being told in a usable way. The previous config file is protected by the writer’s pre-serialization/atomic-replace design, so this is a settings-durability/feedback issue rather than evidence of config truncation.
   - **Correction:** Before destroying the root, present a synchronous, explicit warning that preferences were not saved (and offer retry/cancel where practical), or revise the documented exit contract and make the “continue without saving” choice explicit.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

1. **Duplicate global Tk timer sweeps — SOURCE-OBSERVED**
   - **Locations:** `ui/kernels/lifecycle_prefs_kernel.py:178-186`, `_on_app_exit()`; `335-369`, `_cancel_pending_jobs()`.
   - Exit first enumerates and cancels every Tcl `after` job. The subsequent destroy path invokes `_cancel_pending_jobs()`, which repeats the global enumeration and then performs another cancellation pass over named job attributes.
   - This is defensive, but the two global sweeps run synchronously in the same shutdown path, with no normal Tk event-loop turn between them. Keep one clearly owned global sweep and retain the named-attribute cleanup only where it provides additional state clearing.

2. **Reflective child-widget teardown has a large implicit contract — SOURCE-OBSERVED**
   - **Location:** `ui/kernels/lifecycle_prefs_kernel.py:417-477`, `_release_tk_resources()`.
   - The generic sweep inspects bound-method signatures, selects only `_on_close` or `close`, falls back to direct destruction, then introspects every child attribute to detach Tk/Image objects. Broad exception swallowing makes an unsupported dialog lifecycle look like successful cleanup.
   - The scoped dialogs expose several different cleanup names (`_close`, `_teardown`, `_on_close`). A small explicit shutdown protocol (for example, a documented `close(shutdown=True)` contract with idempotent implementations) would be easier to reason about than method-name and attribute-type discovery.

## 3. OPINI / KRITIK / SARAN (OPINION)

1. **Modal grab handling is inconsistent across dialogs — SOURCE-OBSERVED**
   - `OptionsSettingsModal` takes a grab at `ui/dialogs/options_modal.py:198-202` and releases it at `753-828`, but does not snapshot/restore a prior grab. `AutoWordWrapDialog` does the same at `ui/dialogs/common.py:881-884,1183-1188`; `ContinuationWarningDialog` conditionally grabs at `ui/dialogs/continuation_warning.py:324-333` and releases at `362-375`.
   - In contrast, `FirstRunSetupWizard` explicitly remembers/restores the previous grab (`ui/dialogs/setup_wizard.py:31-50,641-665`) and `InjectDialog` has its own equivalent helpers (`ui/dialogs/inject_dialog.py:79-97,586-602`).
   - These current call paths are not evidence of an active focus-lock defect, but nested-modal behavior is needlessly inconsistent. A shared modal-grab lease helper would standardize acquisition, safe release, previous-grab restoration, and destroyed-parent handling.

2. **Multi-select recovery prioritizes not stealing focus over restoring all prior tabs — SOURCE-OBSERVED**
   - **Locations:** `ui/kernels/bundle_tools_kernel.py:166-221,224-243`, `reserve_many()` / `finish_many()`.
   - The reservation validates all selected open documents before closing any, and rolls previously closed documents back open if reservation itself fails. Completion deliberately returns without reopening any of those tabs if the current file changed or an edit is active (`finish_many()`, lines 232-235). This avoids hijacking a newly selected editor context, but it also means every previously open target tab remains closed in that case.
   - Consider reopening the closed targets in the background while leaving the user’s current tab/focus untouched, or make the “tabs may remain closed if you switch documents during recovery” consequence explicit.
   - Cancellation is cooperative between bundles, not an all-or-nothing batch rollback: `bundle_audit_common.py:67-90` checks cancellation before each target, and the completion UI explicitly says already-written files remain on disk with `.bak` rollbacks (`685-687`). This is a reasonable contract because partial completion is disclosed; keep that distinction prominent.

3. **Requested wrap/revert and Tier-2 paths look coherent at source level — SOURCE-OBSERVED**
   - `AutoWordWrapDialog._sync_action_state()` disables wrap-only controls in revert mode and enables the applicable revert controls (`ui/dialogs/common.py:1146-1158)); `_on_apply()` dispatches to distinct wrap and revert calls (`1160-1181`). No source-level toggle/dispatch mismatch was found.
   - Multi-file revert uses a per-target cancellation check and collects partial results; `BundleAuditDialog._complete()` passes completed paths to `finish_many()` and reports partial cancellation (`ui/dialogs/bundle_audit_common.py:636-705`). The stale-row identity check and workflow re-resolution in `_start()` (`563-593`) are useful safeguards.
   - Tier-2 restore performs a fresh document/journal/lifetime check before applying selected deltas (`ui/tier2_restore_dialog.py:111-199`), while `tier2_kernel.current(full=True)` rechecks signed evidence, disk bytes, and lineage (`ui/kernels/tier2_kernel.py:211-247`). No obvious source-level proof bypass was identified.
   - Lifecycle preference serialization builds the JSON payload before touching the temp file, and catches DPAPI failure before replacing the prior config (`ui/kernels/lifecycle_prefs_kernel.py:1064-1083`). Startup geometry sanitization and post-reveal clamping are both present (`15-37,63-85`). These observations are source review only, not execution results.

**Tally:** P0 0 · P1 0 · P2 2 · OVERENG 2 · OPINION 3
