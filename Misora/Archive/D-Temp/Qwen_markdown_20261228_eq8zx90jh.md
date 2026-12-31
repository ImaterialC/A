# Blind Adversarial Audit — Segment 1
## ImaterialC/Misora-Editor @ v1.5.9 (main@24380f09, ai-slices@3af4fae6afbffd86d6be7cc1605fe9594890e502)

**Method / fidelity.** All 12 pinned files were retrieved at the exact commit (GitHub Contents API + codeload tarball), each verified against its Git blob SHA-1 before use; `masking.py` was reassembled from `01_L1-300.py.txt` + `02_L301-728.py.txt` (728 lines, `ast.parse` OK). Probes ran in a pure-stdlib POSIX sandbox. Unpinned dependencies (`story_ast`, `story_worker`, `bundle_io`, `lipsync_others`, `subtitle_*`) were stubbed; the `glossary_v4` subsystem (catalog/validation/units/unit_name_composer/worker/masking) is self-contained and was exercised for real. **Out of pinned scope:** `story_worker.protect_equals/expose_equals` and `story_ast.BREAK_RE` — findings touching these are labelled accordingly. No Google Drive used. Line numbers refer to the pinned bytes.

---

## LENS 1 — BUG / DATA CORRUPTION / CRASH

### [P1] BUG-01 — `undo()` crash window between `unlink` and journal write permanently traps the receipt
- **cite:** `core/story_apply.py:244-246` (unlink → `save(... "undone")`), `core/story_apply.py:201-203` (`_inspect` installed branch), `core/story_apply.py:214-223` (`reconcile` only transitions `pending`).
- **evidence:** PROVEN-IN-SANDBOX
- **trigger/repro:**
  ```python
  # journal == installed receipt; dest already removed (crash after line 244, before line 246)
  save(j, {"sha":sha,"file":LEAF,"state":"installed","sid":SID,"source_sha":src_sha})  # dest absent
  inspect_receipt(SID,out,j)        # -> "conflict_blocked" ("ownership uncertain, missing or edited")
  undo(SID,out,j)                   # -> raises ValueError; journal stays "installed" forever
  reconcile_pending_receipt(...)    # -> "conflict_blocked" (no transition)