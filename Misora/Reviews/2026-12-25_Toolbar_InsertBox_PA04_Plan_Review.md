# Lead Plan Review — Row 3 `Insert Box` (`PA-04` / `T-09`) & `DEC-03` Tooltips

- **Verdict:** **`READY` — Approved for Immediate Core/GUI Coding**
- **Reviewed Plan:** `ImaterialC/A` `Misora/Plans/2026-12-25_Toolbar_InsertBox_PA04_And_Tooltips_Implementation_Plan.md` (`e45c84bf69309cac6e99aa9025dc0f13026c504b`)
- **Pinned Baseline:** `ImaterialC/Misora-Editor` `main@e01622d7934abd1b20ba8ad5122ed8f19b878b02` (`__version__ = "1.4.15.38"`, 43 Hosted CI suites)
- **Target Branch:** `fix/toolbar-insert-box-pa04-tooltips`

## 1. Review Summary

Smart Agent's finalized plan (`e45c84bf`) is verified directly against the local repository and improves on the Lead draft in every open area:

1. **Tighter 4-File Production Scope:** Correctly trimmed production edits to `ui/pa01_layout.py`, `ui/mixins/panels.py`, `ui/mixins/chrome.py`, and `misora.py` — leaving `ui/mixins/all_script_view.py` and `ui/subtitle_editor.py` untouched while covering All Script lock-icon transitions (`_on_toggle_card_lock`) and Movie mode entry/exit directly in `misora.py`.
2. **Verified Disabled Contrast Fix:** Isolated Windows Tk probe caught weak `SystemDisabledText` (`#6d6d6d`) contrast (`2.58:1` Dark / `3.79:1` Light) on `box_actions_cluster` and applies WCAG >= 4.5:1 `disabledforeground` via `_wcag_muted_fg(...)` at both build time and theme refresh (`misora.py:2154-2161`).
3. **Exact Contract & Lock Verification:** Verified Edit menu indices (`Undo=0`, `Redo=1`, `Insert Continuation Box=23`, `Paste Dialogue Box(es)...=24`), `test_v15_s11e` menu substring locks, exact 4 tooltip assertions in `test_pa01_layout_contract.py`, `Ctrl+Shift+N` left unbound, zero `assets/icons/**` edits (`DEC-04`), and all mixin callable/`tk.*Var` locks (`MOD-06`, `MOD-07`, `MOD-10`, `MOD-12`).
4. **Governance & Version Confirmation:**
   - Project Lead approves extending `PA-04` (`EXPERIMENTAL`) onto Row 3 `btn_box_insert` while surfacing `Edit -> Paste Dialogue Box(es)...` (`Ctrl+Alt+V`) and keeping `__version__ = "1.4.15.38"` unchanged (UI follow-up, keeping 43 Hosted CI suites).
   - **Experimental / Fallback Policy (Project Lead Directive):** This remains an **experimental trial** gated on live *Princess Connect! Re:Dive* client testing (via safe disposable redirect in `RedirectedResources/Auto/Misora/`). If live client verification proves `PA-04` still triggers freezes despite current source-anchoring/voice-stripping tricks, the feature will either be gated behind a disabled/opt-in switch for future R&D or cleanly retired. Keeping all wiring isolated behind `sync_box_actions(app)` in `ui/pa01_layout.py` guarantees a trivial one-point disable or revert if needed.

## 2. Next Steps

1. **Smart Agent (`Tidak perlu Plan`):** Implement the 4 production files strictly per plan `e45c84bf`, run at most one BOM-safe in-memory `compile()` check (`py -3.12 -B -W error::SyntaxWarning`), publish `[HANDOFF: READY FOR TESTING & CHORES]` to `ImaterialC/A/Misora/Reports/`, and stop.
2. **Chores Agent:** Add/update targeted tests inside existing suites (`test_pa01_layout_contract.py`, `test_pa01_layout_helpers.py`, `test_pa04_live_tk.py`), run 43-suite headless CI + Windows live-Tk suites + disposable `7023000.unity3d` smoke + docs updates + N-4 symbol index regeneration (`--check` `CHECK PASS`), push branch, and open PR.
3. **Project Lead Live Game Trial:** Test a disposable redirected story bundle in *Princess Connect! Re:Dive* across the 5 `MANUAL_QA.md` scenarios to decide: promote, refine anti-freeze trick based on live v2 command dump, gate behind a disabled menu/toggle, or retire.
