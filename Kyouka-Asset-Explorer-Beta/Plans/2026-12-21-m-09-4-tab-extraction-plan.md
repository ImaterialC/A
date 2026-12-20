# Kyouka M-09.4 GUI tab extraction

**The owner chose two PRs.** M-09.4 groups Spine and Failed in separate modules. M-09.5 extracts Log on its own. A user who starts a Spine download should see the same Log output, the same locked controls and the same refreshed Failed list at completion.

## In scope

Preserve the [notebook order](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L1503-L1514), captions, layout, tooltips, validation, and job outcomes. Follow the [decomposition plan](../Reports/2026-12-20-m-09-decomposition-plan.md) and [checkpoint](../Reviews/2026-12-21-m-09-checkpoint-review.md). This is a design review. No source edits, manual Tk checks or local test runs were performed.

[Remote main](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/e71abdf44bed680ef6e94bd4284c143d5a12dbc2) and the checked-out branch HEAD matched `e71abdf` (1.0.127). [Windows and Ubuntu validation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50670461080) passed there. [Draft PR 183](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/183) concerns CDB. The local `codex/m-09-4-simple-leaf-tabs` tree already has uncommitted work on all three tabs. Treat that as a candidate, separate from the verified baseline. Preserve it and establish pre-move behavior from the clean commit.

## Agreed review sequence

1. **M-09.4 covers Spine and Failed.** Both views send user actions to the app. Keep the existing Log implementation in place for this review. The PR must build and pass its checks without the draft Log module or any test imports of it.
2. **M-09.5 covers Log.** Review the shared activity display separately because every foreground job can exercise it. Repeat the Spine and Failed integration checks with the extracted Log in place.

## Proposed ownership

| Review | Flat module under `src/ui/` | What stays in `src/gui.py` |
| --- | --- | --- |
| 1a · [Spine](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L2609-L2664) | `spine_tab.py` owns the entry, trace, hint and warning. Each valid click sends one integer through its own callback. | [Download and Build](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L10608-L10657) still dispatch distinct jobs and handle completion. |
| 1b · [Failed](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L2552-L2604) | `failed_tab.py` owns the six columns, row rendering, count and recovery display. Expose Retry, Reload and Clear callbacks. | [Load, clear, retry](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L10553-L10603), formatting policy, dialogs, error logging and refresh timing. |
| 2 · [Log](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L1537-L1594) | `log_tab.py` owns widgets, tags, bounded append, clear and reading visible text. | [Busy policy](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L8448-L8504), [selection](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L8566-L8576), event queues, [Save dialog and UTF-8 write](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L10833-L10862). |

Use [Converter](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/ui/local_converter_tab.py#L215-L236) as the model for passing values and [Quick Guide](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/ui/quick_guide_dialog.py#L78-L89) for narrow callbacks. Give Tk variables an explicit master. Keep the app’s builder methods. Avoid an app reference, generic tab framework or extra request class for one ID.

Keep Spine and Failed in independently reversible commits. Leave retry policy and queue storage unchanged. Failed displays persistent retry records, while Log displays disposable session text. Clearing one must leave the other intact apart from the existing log entry that confirms the failed list was cleared.

## Risks in the local draft

- **Two implementations can pass the wrong tests.** Remove the old `hasattr` branches. Keep one path per operation. Change incomplete test fixtures to exercise the real renderer or inject a small view double. The [recovery fixture](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_gui_settings_and_presets.py#L1521-L1552) builds no tab. The [Converter harness](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_local_converter_tab.py#L115-L130) supplies a stand-in Log.
- **Preserve timing and identity.** Clear old rows before loading, including on failure. Retain the actual `log_tab`, `log_text` and `btn_save_log` objects where callers use them. The busy exemption compares identity. No equivalent external need surfaced for the Spine variables or buttons.
- **Preserve existing coverage.** The draft reuses `source` in the tab loop, so [legacy label checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_gui_localization.py#L30-L47) stop checking `gui.py`. Use distinct names. Preserve the direct 90 ms Log tips and Failed Clear warning. The current Retry caption differs from its tooltip lookup key. Keep that wording issue separate.

## Verification before promotion

First capture black-box tests against the committed builders using real Tk, temporary files and fake jobs. Run those same assertions after each move, then exercise the extracted view with callbacks alone. Use actual buttons and traced inputs. No live CDN calls or user queue writes are needed.

| Area | Required evidence |
| --- | --- |
| Spine | Default `100111`, trimmed input, invalid length and non-digits, leading zeros and live hint. Invalid clicks warn without dispatch. Mutating the entry after submit cannot change the job. Dependencies copy settings and use pipeline completion. Build uses its own path-or-None dialog. Both show Log. |
| Failed | [Startup](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L605-L613), reload and [pipeline completion](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L9948-L9954) show ordered rows, defaults, formatted sizes and counts. Corrupt reads show recovery, log the error and block retry. Empty retry launches nothing. Verify clear then refresh, partial retry, unrelated failures, and filter, literal and profile retention with reliability tests. |
| Log | Exercise foreground selection and `show_log=False`, all five tags and fallback, disabled text, autoscroll and multiline trim around Tk’s `end-1c` line 5,000. Busy Save writes the snapshot before logging success. Cancel writes nothing. Busy Clear is inert even by direct call. Check restore after success, error and cancellation. |
| Integration | Inject activity and completion together. Preserve the [80 activity then 20 control limits per poll](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/src/gui.py#L8904-L8953), overflow warning and rescheduling. The 5,000-event queue and displayed line limit are independent. Verify tooltip installation stays idempotent. |

Run focused tab tests plus settings/presets, completion/tray, localization, preset capabilities, Converter, telemetry and download reliability. Extend the [flat AST and localization checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_preset_capabilities_and_ui.py#L623-L661) and [clean-process imports](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/tests/test_completion_popup_and_tray.py#L190-L216) to cover each new module without loading `src.gui`, PIL or pystray.

Follow [quality.yml](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/e71abdf44bed680ef6e94bd4284c143d5a12dbc2/.github/workflows/quality.yml) for Python 3.12 compile, import and full unittest discovery. Check Windows and Ubuntu at each PR head and merged main. Report Tk skips separately. Keep the checkpoint’s single combined native Windows visual pass after the batch merges. Recalculate one patch per PR from then-current main and update the GUI ledger at promotion.
