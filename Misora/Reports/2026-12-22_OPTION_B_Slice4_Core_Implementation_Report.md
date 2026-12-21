# Option B Slice 4 — Core Implementation Handoff Report

- **Date:** 2026-12-22 (WIB)
- **Repository:** `ImaterialC/Misora-Editor` (`D:\Misora-Editor`)
- **Branch:** `feature/option-b-slice4-tools-ui` (branched off `origin/main@5997cf5b4f19ff2e5be3b7c548bc05f4c5ef9931`; edits intentionally left uncommitted for Chores Agent)
- **Plan Reference:** `Misora/Plans/2026-12-21_OPTION_B_Simple_Story_Workflow_Plan.md` (`f64bf49e`, Section "4. Connect the Tools menu")
- **Lead Review Reference:** `Misora/Reviews/2026-12-21_OPTION_B_Simple_Plan_Lead_Review.md` (`9734d13a`, Guardrails #1 and #5)
- **Verification Status:** Unverified beyond a single BOM-safe in-memory `compile()` check (`py -3.12 -B -W error::SyntaxWarning`). No tests authored or executed; no `.pyc` files generated; `__init__.py` (`1.4.15.38`), `core/story_batch/`, and committed config files untouched.

## Changes

- **`core/story_workflow.py`** (lean programmatic seam; strictly zero-Tk, lazy-UnityPy; CLI behavior preserved):
  - Added `STORY_WORKFLOW_ENV_VARS`, `WorkflowPaths`, `normalize_workflow_config()`, and `resolve_workflow_paths()` so CLI and Tools share one env/config resolution contract (`saved` → `MISORA_*` env → `unset`, zero hardcoded personal paths or repo slugs).
  - Added frozen structured outcome types: `ReviewFlag`, `EpisodeReviewRequired`, `EpisodeOutcome`, and `BatchOutcome` (with `has_failure` property).
  - Factored `_eligible_reason()`, `_format_local_instructions()`, and `_install_episode()` from the existing CLI helpers; kept `_eligible()`, `_instructions()`, `_install()`, `_record_install()`, and `_git()` module-level wrappers/signatures intact so existing tests and mocks continue to match.
  - Added optional `emit: bool = True` to `_build_prompt_zip()` and `_publish_web_prompts()` so GUI calls return structured instructions without printing to stdout while CLI output remains identical.
  - Added `send_stories()` and `install_stories()` returning `BatchOutcome` for Local, ZIP, and Web routes with per-episode error isolation, unchanged-dialogue gating, soft-flag `review_sha256` gating, and live eligibility rechecks before every write.
  - Updated `main()` argument definitions to reuse `STORY_WORKFLOW_ENV_VARS`.
- **`ui/dialogs/story_workflow.py`** (new; zero module-scope `import misora`):
  - Implemented `StoryWorkflowDialog(tk.Toplevel)` (modeless, `transient(parent)`, WCAG-safe Light/Dark palette via `ui.theme_utils`, legacy symbol lookup via `ui.legacy_seam`).
  - Added collapsible **Paths** panel for `cdn_root`, `translation_root`, optional `manifest`, `work_dir`, `web_repo_dir`, and optional `web_repo`, with directory/file pickers, env-fallback indicator, **Save Paths** (local untracked `misora_config.json` via `parent._save_user_prefs`), and **Clear Saved**. Auto-expands if required roots are unset on open.
  - Added summary count bar, `Status` / `Origin` / `ID / Filter` controls, and **Refresh** above a single `ttk.Treeview` (`ID`, `Status`, `Origin`, `CDN / Parts or issue`) with extended multi-selection and color-coded status/issue tags.
  - Added **Send Selected** (`Local Agent`, `ZIP`, `Web (GitHub MCP)` — Save-As picker for ZIP) and **Verify & Install** (`Local`, `ZIP`, `Web (GitHub MCP)` — open picker for returned ZIP), plus a copyable **Worker Instructions / Output** text panel with **Copy Instructions**.
  - Implemented `_StoryReviewConfirmDialog(tk.Toplevel)` for explicit, unchecked-by-default approval of unchanged dialogue and/or Option A soft flags (displaying `review_sha256`, part/target/code/message entries), queuing multiple flagged episodes sequentially. Hard errors and Global stories remain strictly blocked.
  - Runs `scan`, `send_stories`, `install_stories`, and reviewed single-ID retries on daemon worker threads with captured immutable snapshots, returning results via `queue.Queue` + `after(50, self._poll_queue)`.
  - Performs immediate per-row updates (`_patch_row_in_tree`) plus background rescan on disk mutations (`exported`, `reused`, `published`, `installed`), preserving per-ID error/review/skip messages in the table until refreshed or succeeded.
  - Implemented idempotent `close(from_app=False)` canceling `_poll_job`, force-closing any open `_review_dialog`, clearing `self._app._story_workflow_dialog`, destroying widgets, and clearing Tk var/widget/data references.
- **`ui/mixins/chrome.py`** (+1 line):
  - Added `tools_menu.add_command(label="Story Translation...", command=self.on_open_story_workflow)` immediately after `Batch Translate Story...` (left `Batch Translate Story...` untouched; zero new callables or Tk vars on `ChromeMixin`).
- **`misora.py`** (+39 lines):
  - Imported `normalize_workflow_config` from `core.story_workflow` (both `misora.core` and `core` import blocks).
  - Initialized `self._story_workflow_dialog = None` and `self._story_workflow_config: Dict[str, str] = {}` in `MisoraApp.__init__`.
  - Loaded/saved `"story_workflow"` via `normalize_workflow_config()` in `_load_user_prefs()` and `_save_user_prefs()` (writes only to local untracked `misora_config.json`).
  - Closed and cleared `self._story_workflow_dialog` in `_teardown_app_resources()`.
  - Added `MisoraApp.on_open_story_workflow()` (works with no document open; raises/focuses existing open instance instead of spawning duplicates).

## Key Design Choices

1. **Zero stdout parsing:** Structured `BatchOutcome` / `EpisodeOutcome` / `EpisodeReviewRequired` dataclasses let the GUI inspect review flags, `review_sha256`, instructions, and `zip_path` cleanly without redirecting stdout.
2. **Menu & mixin lock compliance:** `on_open_story_workflow` lives on `MisoraApp`, leaving `ChromeMixin`'s 16-callable / 16-Tk-var locks and `55/26/13` mixin locks untouched. Used ASCII ellipsis `"Story Translation..."` to match every existing item in `tools_menu`.
3. **Explicit save semantics for paths:** Editing path fields does not write `misora_config.json` automatically; **Save Paths** persists them locally and **Clear Saved** resets them so `MISORA_*` env vars apply. Committed `misora_config.default.json` was not modified.
4. **Reviewed retry runs locally against already-imported workpack:** When ZIP/Web responses trigger `review_required`, the responses are already imported into the local workpack by `install_stories`, so after explicit user approval the retry runs single-ID `install_stories(..., via=None, allow_unchanged=..., accept_soft_flag_codes=..., review_sha256=...)`, re-verifying live inputs and eligibility without re-prompting for the ZIP or re-pulling Git.
5. **Reused/published send safety:** `_handle_send_ok` only patches status to `"Queued"` when `item.status == "exported"` so a `Ready to verify` story is not momentarily downgraded before the background rescan completes.

## Single Syntax Check Executed

```text
py -3.12 -B -W error::SyntaxWarning -c "import pathlib; [compile(pathlib.Path(p).read_text(encoding='utf-8-sig'), p, 'exec') for p in ('core/story_workflow.py', 'ui/dialogs/story_workflow.py', 'ui/mixins/chrome.py', 'misora.py')]; print('COMPILE OK (4 files)')"
-> COMPILE OK (4 files)
```

`git status -sb`:
- `M core/story_workflow.py` (+553/-46 plus `main()` env reuse; net +605/-48 lines total per `git diff --stat`)
- `M misora.py` (+39)
- `M ui/mixins/chrome.py` (+1)
- `?? ui/dialogs/story_workflow.py`

## Test Focus

- **Mixin & menu contract locks:**
  - `ChromeMixin` 16-callable / 16-Tk-var lock and zero module-scope `import misora` in `ui/mixins/chrome.py` and `ui/dialogs/story_workflow.py`.
  - `55/26/13` mixin locks and 5 `Options` categories unchanged.
  - `Tools -> Story Translation...` present beside untouched `Batch Translate Story...`.
  - Opening `Tools -> Story Translation...` with no document open works; invoking it a second time raises/focuses the existing instance without spawning a duplicate.
- **CLI & Slice 1–3 regressions:**
  - All existing `tests/test_story_workflow_headless_contract.py` tests pass unchanged (including fresh-process zero-Tk / lazy-UnityPy check, personal-path hygiene scan, `_record_install` mock test, `_git` untouched during `scan`, ZIP validation, bare-git Web lifecycle).
- **Programmatic API & GUI behavior:**
  - `resolve_workflow_paths()` precedence (`saved` > `MISORA_*` env > `unset`) and `normalize_workflow_config()`.
  - `send_stories()` / `install_stories()` across Local, ZIP, and Web return structured `BatchOutcome` without polluting stdout.
  - **CLI ↔ Tools cross-entry-point parity:**
    - Send an episode via CLI (`story.bat send <ID> --via local`), open Tools, confirm it shows `Queued`, finish **Verify & Install** in Tools, verify `Installed · Misora` in both Tools and CLI after restart.
    - Send an episode from Tools (Local / ZIP / Web), finish install via CLI (`story.bat install <ID> ...`), reopen/refresh Tools and confirm both agree on `Installed · Misora`.
  - **Review confirmation & safety:**
    - Unchanged dialogue and Option A soft flags surface `_StoryReviewConfirmDialog` with unchecked confirmation checkbox, `review_sha256`, and all flag codes; Cancel skips cleanly without writing.
    - Hard errors and Global stories never prompt for approval and remain strictly blocked.
  - **Teardown & hygiene:**
    - Closing dialog while idle or mid-worker cancels `_poll_job`, destroys `_review_dialog`, clears `app._story_workflow_dialog`, and triggers no Tk errors; `MisoraApp._teardown_app_resources()` cleanly closes an open dialog.
    - Live Light/Dark theme visual check on Windows (table readability, collapsible Paths panel, review modal, worker instructions box).

## Remaining Chores

- Run headless contract suites:
  - `tests/test_mod_06_ui_mixins_chrome_extract.py`
  - `tests/test_pa01_layout_contract.py`
  - `tests/test_v15_s11e_polish_splash_menu_tooltips.py`
  - `tests/test_glossary_v3_headless_contract.py`
  - `tests/test_story_workflow_headless_contract.py`
  - `tests/test_phase3_performance_config.py`
- Run real Windows CLI ↔ Tools cross-entry-point parity check (scratch destination, no real game mutation) + Light/Dark visual & teardown weakref check.
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (generator + `--check`) since indexed Python sources changed (`core/story_workflow.py`, `ui/dialogs/story_workflow.py`, `ui/mixins/chrome.py`, `misora.py`).
- Add focused headless unit tests for `normalize_workflow_config()`, `resolve_workflow_paths()`, `send_stories()`, and `install_stories()` if desired (remembering all 5 CI suite-count pins if a new suite file is added).
- Confirm zero `.pyc` files and zero personal paths/private repo slugs across committed/staged files, then commit/open PR on `feature/option-b-slice4-tools-ui`.
- Note: In-game playback verification for any translated story remains a separate manual QA step.
