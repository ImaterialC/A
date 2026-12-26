# Implementation Plan (Lead Version) — `v1.5.3`: Audit Hardening Wave C (Misora Auto Story CLI & Glossary v4 Hardening)

- **Author:** Lead Web AI (Gemini) — **for Senior Smart Agent local codebase audit, critique, tempering, and expansion**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.2` (`main@13038ba3ebdb009d03dd098677d65d59857742c8`, `ai-slices@7ab7357f603329c77dcb3ee6ce54d950a8ea5d0b`)
- **Target Version (`DEC-31`):** **`1.5.3`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits do not increment `__version__`).
- **CI & Architecture Governance:**
  - Keep Hosted CI pinned at exactly **43 suites** (add all new pure-Python headless tests inside existing registered CI suites: `tests/test_story_workflow_headless_contract.py` and `tests/test_glossary_v4_core.py`).
  - Preserve **Rule 22** (`import core` loads neither `tkinter` nor `UnityPy`), **`DEC-04`** (`assets/icons/**` untouched), zero desktop GUI regressions, and byte caps (`AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`).
  - Preserve all verified Segment 5 security & integrity defenses: `DEF-01` ADV reopen byte/layout parity, strict 4-byte IEEE-754 float32 Movie Subtitle parity, LipSync `gacha` JP-only vs `love`/`shiori` mandatory filtering & verbatim separators, `story_files.py` symlink/reparse/ADS/UNC containment, 8 MiB worker caps, duplicate-JSON-key rejection, and deterministic `Assignment.from_state` replay.
- **Evidence Pointers:**
  - Dual-AI Consolidated Synthesis: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_V150_Dual_AI_Consolidated_Synthesis.md` (`aaad138f`)
  - Segment 5 GPT Sandbox Audit (`S5-01`, `S5-02`, §6): `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg5_GlossaryV4_StoryCLI_GPT.md` (`0e907a07`)
  - Segment 5 Qwen Architecture Audit (`F1`–`F10`): `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Seg5_GlossaryV4_StoryCLI_Qwen.md` (`aaad138f`)
  - Real Windows `UnityPy` Verification (`5012006.unity3d`, Glossary v4, `master_cdb_derived.db`): `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Real_UnityPy_Windows_Verification.md` (`56688eeb`)

---

## 1. Goal & Scope Boundary

Close the final wave of confirmed `v1.5.0` Dual-AI audit findings — all scoped to **Misora Auto Story CLI & Native Glossary v4** (`AUD-05`, `AUD-20`, `AUD-22`, plus end-to-end CLI verification of `v1.5.1`'s `AUD-12` literal-`\n` wrap fix) — in a clean, focused **`v1.5.3`** release so the entire Story CLI foundation is crash-consistent, resumable on partial holds, warning-free, and observable before new `v1.5.4+` Auto Story features begin.

**Explicitly Out of Scope for `v1.5.3`:**
- No Desktop GUI feature additions or mixin changes (`misora.py` and `ui/**` untouched).
- No relaxing of fail-closed DB reference verification (`Changed reference 106001: Kyaru` on non-JP `master.db` is intentional fail-closed behavior).
- Do NOT blindly add a `py -3.12` fallback to `story.bat` if any contract test pins `py -3.12`; verify existing launcher contracts first.

---

## 2. File-by-File Implementation Design

### 2.1 Version & Release Ledger Sync (`__init__.py`, `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`, `docs/specs/TECHNICAL_SPEC.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.2"` -> `__version__ = "1.5.3"` (`DEC-31`).
2. **Concise Ledger & Spec Sync:**
   - Add `## [1.5.3]` to `CHANGELOG.md` and update `PROJECT_STATE.md` (`<= 15,360 B`) + `docs/project/MILESTONES.md`.
   - Document the new `pending`-receipt crash reconciliation contract and in-place held-slot retry semantics concisely in `docs/specs/TECHNICAL_SPEC.md` under the Story CLI v4 section.

---

### 2.2 `AUD-05` (P2 — Convergent GPT `S5-01` `[SANDBOX-REPRODUCED]` + Qwen `F4`/`F5`): Crash-Consistent `pending` Receipt Reconciliation & Enriched Provenance

**Affected files:** `core/story_apply.py`, `core/story_workflow.py`

**Verified Problem:**
- `story_apply.install()` writes `receipt = {"sha": digest(scratch.read_bytes()), "file": dest.name, "state": "pending"}` before `publish_file_atomic(scratch, dest, overwrite=False)`, verifies `digest(dest.read_bytes()) == receipt["sha"]`, and then saves `receipt["state"] = "installed"`.
- If the process terminates between `publish_file_atomic()` and the second `save()`, the published bundle on disk is 100% valid and matches `receipt["sha"]`, yet:
  1. `owned_output()` requires `receipt.get("state") == "installed"` -> raises `ValueError("ownership uncertain, missing or edited")`.
  2. `undo()` calls `owned_output()` -> fails, leaving the valid output permanently stranded.
  3. Re-`apply()` sees the file on disk, calls `owned_output()`, and rejects it as an ownership collision.
  4. `Library.scan()` only prints `interrupted install, verify ownership` with no recovery action.

**Design:**
1. **Enrich Receipt Provenance (100% Backward-Compatible With Existing 3-Key Receipts):**
   - In `story_apply.install()`, accept optional `run_id: Optional[str] = None` (default `None` to preserve signature compatibility!) and write:
     ```python
     receipt = {
         "sha": digest(scratch.read_bytes()),
         "file": dest.name,
         "state": "pending",
         "sid": str(sid),
         "source_sha": str(binding.get("sha") or ""),
     }
     if run_id:
         receipt["run"] = str(run_id)
     ```
   - `owned_output()` continues accepting legacy installed receipts containing only `{"sha", "file", "state"}`, while validating optional `sid` (if present, must equal `str(sid)`) so receipts cannot be cross-wired between episodes!

2. **Add Deterministic State Machine `reconcile_pending_receipt()` in `core/story_apply.py`:**
   - Signature: `reconcile_pending_receipt(sid, output, journal, *, expected_run=None) -> Tuple[str, Optional[Path]]`
   - Status vocabulary: `"already_installed" | "promoted" | "cleared_unpublished" | "conflict_blocked"`
   - Exact transitions (preserving ALL `story_files.assert_no_reparse_in_path` / regular-file / filename / SHA-256 guards):
     1. Read `receipt = read(journal)`. If `receipt.get("state") == "installed"`, return `("already_installed", owned_output(sid, output, receipt))`.
     2. If `receipt.get("state") != "pending"`, fail closed with `ValueError(f"unsupported receipt state: {receipt.get('state')!r}")`.
     3. Validate filename/sid provenance: expected filename must match `receipt.get("file")` (exact expected output filename for `sid`, never trusting arbitrary path traversal in `receipt["file"]`), and if `receipt.get("sid")` is present it must equal `str(sid)` (and if `expected_run` and `receipt.get("run")` are both present they must match).
     4. Compute `dest = output / expected_name` and run `assert_no_reparse_in_path(dest, must_exist=False)`.
     5. **Case A — Crash BEFORE publication (`not dest.exists()` and not symlink):**
        - No output file was written. Safely remove stale `journal` (`journal.unlink()`) and return `("cleared_unpublished", None)`.
     6. **Case B — Crash AFTER publication (`dest.is_file()` and `digest(dest.read_bytes()) == receipt.get("sha")`):**
        - Ownership is cryptographically proven by exact expected filename + exact SHA-256 match!
        - Atomically promote receipt on disk: `receipt["state"] = "installed"; save(journal, receipt)` and return `("promoted", dest)`.
     7. **Case C — Uncertain / External Collision (`dest` exists as non-file/reparse OR `digest(dest.read_bytes()) != receipt.get("sha")`):**
        - **FAIL CLOSED:** NEVER delete or overwrite `dest`, NEVER promote receipt; return `("conflict_blocked", dest)` (or raise `ValueError("interrupted install conflict: destination exists with mismatched digest; manual review required")` when invoked by mutating operations like `undo()` / `apply()`).

3. **Wire Reconciliation Cleanly Across `core/story_apply.py` & `core/story_workflow.py`:**
   - **`story_apply.undo(sid, output, journal)`:**
     - If `receipt.get("state") == "pending"`, run `reconcile_pending_receipt(sid, output, journal)` first:
       - `"promoted"` -> proceed with verified `owned_output()` + `dest.unlink()` + `journal.unlink()` (cleanly unstranding and undoing the interrupted install!).
       - `"cleared_unpublished"` -> journal already removed, nothing published on disk -> return cleanly without error!
       - `"conflict_blocked"` -> raise `ValueError("ownership uncertain, missing or edited")` without touching `dest`!
   - **`Library.apply()` (`core/story_workflow.py`):**
     - Pass `run_id=run_id` into `story_apply.install(...)`.
     - Before treating an existing `pending` receipt as a collision, run `reconcile_pending_receipt(sid, self.output, receipt, expected_run=run_id)`:
       - `"promoted"` -> destination is now provably owned by this run (re-apply / overwrite-own proceeds cleanly or reports already installed per existing `apply()` contract).
       - `"cleared_unpublished"` -> stale pending receipt removed; fresh `install()` proceeds cleanly!
       - `"conflict_blocked"` -> stays fail-closed as a collision requiring manual review.
   - **`Library.scan()` / `Library.status()` (`core/story_workflow.py`):**
     - Inspect `pending` receipts read-only during `scan()` (or reconcile safely when explicitly requested / report exact sub-state: `"pending (verifiable — run apply/undo to recover)"` vs `"pending CONFLICT — manual review required"` so `scan()` never mutates disk unexpectedly during read-only inspection!).
     - *Design check for Smart Agent:* Verify whether `Library.scan()` MUST remain strictly read-only (reporting the exact diagnostic state of `pending` receipts) while mutating commands (`apply`, `undo`, and an optional `recover` or auto-reconcile in `apply`/`undo`) perform the promotion/cleanup. Keeping `scan()`/`status()` strictly read-only is much cleaner!

---

### 2.3 `AUD-20` (P2 — GPT `S5-02` `[SANDBOX-REPRODUCED]`): In-Place Retry for Held Worker Slots Without Discarding Accepted Translations

**Affected files:** `core/story_worker.py`, `core/story_workflow.py`

**Verified Problem:**
- When a worker returns `{"batch": tok, "t": {"1": "Hello"}, "hold": {"2": "Speaker unclear"}}`, `run_worker()` writes both `t` and `hold` to `.ckpt_<sid>.json` and marks both as `done`, emitting `rem=0` / `Needs clarification` without writing `results/<sid>.json`.
- Attempting to re-submit a corrected response with the same `batch` token fails with `ValueError("stale or conflicting batch")`.
- Issuing a fresh host dispatch updates `job["dispatch"]`, which changes `job_key = digest(encode(job))` — causing `run_worker()` to reject/ignore the existing `.ckpt_<sid>.json` and re-request the **entire episode** (`saved=0, held=0, rem=N`), discarding all already-accepted `t` translations!

**Design:**
1. **Separate Immutable Content Key From Per-Dispatch Nonce (`core/story_worker.py`):**
   - Add helper `_checkpoint_content_key(job: dict) -> str`:
     - Computes `digest(encode({k: job[k] for k in ("version", "run", "family", "ids", "hashes") if k in job}))` — binding the checkpoint strictly to the immutable job/packet/worker hashes while remaining stable across a host-initiated hold-retry dispatch (`dispatch`, `retry_round`, `retry_holds`!).
     - Any change to `packets/<sid>.json` hash, `worker.py` hash, `run`, `family`, or `ids` STILL invalidates the checkpoint fail-closed!
   - Maintain backward compatibility when reading existing `.ckpt_<sid>.json` files: accept a checkpoint whose stored `"job"` matches **either** `job_key` (legacy) **or** `content_key` (new, stored as `"content_key"` alongside `"job"`).

2. **Explicit Held-Slot Retry Flow (`core/story_worker.py` & `core/story_workflow.py`):**
   - Support an optional `retry_holds` field in `ASSIGNMENT.json` (e.g., `job.get("retry_holds")`: `{"<sid>": ["2", ...], ...}` or `bool`/`True` meaning "reopen all currently held IDs for listed episodes", paired with a fresh `dispatch` nonce so the retry batch token is unique and replay-safe!).
   - Inside `run_worker(root, payload=None, *, first=True)`:
     - When loading `.ckpt_<sid>.json` for an episode whose `content_key` matches:
       - Keep **all** previously confirmed `ckpt["t"]` entries intact!
       - If `job` has active `retry_holds` for `sid` (or explicit `reopen_holds` parameter) AND `ckpt["hold"]` is non-empty:
         - Only the targeted held IDs (intersection with `ckpt["hold"].keys()`, excluding any ID already in `ckpt["t"]`) form the pending retry window `todo_ids` (ordered deterministically as in `packet["lines"]`).
         - Compute a fresh deterministic batch token `batch = digest(encode([job_key, sid, window_ids]))[:8]` (because `job_key` includes the new `dispatch` nonce, old tokens from the previous round remain strictly rejected as stale!).
         - Emit the compact retry batch prompt containing **ONLY** the held line IDs (plus their prior hold reason as context metadata, e.g. `"prev_hold": reason`, and accurate counts `{"saved": len(t), "held": len(remaining_hold), "rem": len(todo_ids)}`).
       - When a valid retry reply arrives with `t[line_id] = translation`:
         - Validate `t` through all existing worker audits (`_validate_value`, `check_line`, ruby/tag/variable/break checks, mask-count waiver, `_collapse` across the full merged `t` map!).
         - Merge new accepted `t` into preserved `ckpt["t"]`, remove newly resolved IDs from `ckpt["hold"]`, update any newly re-held IDs into `ckpt["hold"]`, and save `.ckpt_<sid>.json`.
         - Once `len(ckpt["t"]) == len(lines)` and `not ckpt["hold"]`, finalize `results/<sid>.json` atomically!
   - **Host CLI Wiring (`core/story_workflow.py`):**
     - In `resume` (or `retry-holds` / automatic detection during `resume` when an episode has saved `.ckpt_<sid>.json` with `held > 0` and `rem == 0`):
       - Re-dispatch with a fresh `dispatch` nonce + `retry_holds` targeting ONLY the held slot IDs (preserving `packets/`, `hashes`, and `.ckpt_<sid>.json` on disk!), and show clear summary: `"Retrying K held slot(s) for <sid> (preserving M already-saved translation(s))."`
     - When `run_worker` ends with `rem == 0 and held > 0` (no active retry yet), emit a clear actionable status message telling the user/host that accepted translations are preserved and `resume` can retry only the held slot(s).

3. **Note on `AUD-20` + `_collapse` Safety:**
   - Ensure `_collapse` (and any batch-wide check) still runs over the merged `t` dict on retry so a retry cannot sneak in a duplicate-collapse defect, while never re-asking for already-valid lines.

---

### 2.4 `AUD-22` (P2/P3 — Qwen `F2`/`F3`/`F7` + GPT §6): Tag Vocabulary Parity, META Numeric Guard, Deprecation Cleanup & Dashboard Attribution Summary

**Affected files:** `core/glossary_v4/masking.py`, `core/story_worker.py`, `core/story_packet.py`, `core/story_dashboard.py`, `core/story_workflow.py`

1. **`AUD-22a` — `[color=...]` / `[/color]` Tag Vocabulary Parity (`core/glossary_v4/masking.py`, `core/story_worker.py`):**
   - In `core/glossary_v4/masking.py`: add `|\[color=[^\]\r\n]*\]|\[/color\]` to `PROTECTED_SPAN_RE` (right alongside `[size=...]`, `[url=...]`, `<color=...>`).
   - In `core/story_worker.py`: extend `ATTR_TAG` regex so `[color=...]` has its `=` encoded to `\ue000` by `protect_equals()` and restored by `expose_equals()` (identical to `[size=...]`, `[url=...]`, `<color=...>`).
   - Verify round-trip: a line containing `[color=FF0000]ヒヨリ[/color]` masks cleanly, passes `_validate_value()` and `Assignment.finish()` without triggering `"unexpected '=' or break"`, and restores verbatim!

2. **`AUD-22b` — META Numeric/Empty Guard & `re.split` Deprecation Fix (`core/story_packet.py`):**
   - In `core/story_packet.py:fields()`: apply the exact same empty / `[+-]?\d+` numeric-argument guard used on `choice#11` and `location#100` to META (`cmd 0` title, `cmd 32` subtitle, `cmd 1` summary) so a numeric control argument on cmd 0/1/32 can never be extracted as translatable metadata and corrupted by a worker.
   - At `core/story_packet.py:107`: change positional `re.split(..., 1)` to explicit keyword `maxsplit=1` — eliminating all 8 `DeprecationWarning`s observed in Python 3.12/3.13!

3. **`AUD-22c` — Speaker Attribution Diagnostics & Offline Dashboard Visibility (`core/story_packet.py`, `core/story_dashboard.py`, `core/story_workflow.py`):**
   - In `core/story_packet.py:resolve_adv_speaker()`: keep the existing lore-first conservative contract intact (never guess composite or ineligible nameplates!). Add a lightweight, non-breaking diagnostic/counter or review classification helper (e.g. `unattributed_reason`: `"composite_nameplate" | "ineligible_candidate" | "ambiguous_owner" | "unknown_label"`) that packets/workflow can tally without breaking existing worker packet schema or bloating worker prompts.
   - In `core/story_dashboard.py` & `core/story_workflow.py`: render a compact, HTML-escaped summary card/column in the offline HTML dashboard showing:
     - **Attribution summary** per run/episode (e.g., `attributed speakers`, `unresolved/unattributed speakers`, `unresolved DB units` when DB is active vs `--no-db` mode) so operators know immediately before dispatch whether to pass `--attribution` or `--no-db`.
     - **Interrupted/Pending & Held-slot status badges** (distinguishing `pending (recoverable)` vs `pending CONFLICT`, and showing `saved N / held K` with retry hint for `AUD-05` & `AUD-20`!).
   - Every new string passed into HTML MUST use `html.escape(..., quote=True)` (preserving the dashboard's strict XSS-free escaped HTML guarantee).

---

### 2.5 End-to-End Verification of `AUD-12` in Story CLI ADV Word Wrap (`core/story_apply.py` + Tests)

- In `v1.5.1` (`71b5c138`), `StoryDocument._rebuild_boxes()` was updated to detect literal `r"\n"` as `doc.break_char` (verified on real `5012006.unity3d`).
- Inspect `core/story_apply.py:inject()` (`value = wrap(value).replace("\n", doc.break_char)`) to verify whether literal-`\n` ADV documents with `word_wrap=True` now produce pure literal `\n` breaks (zero real LF!) AND whether `story_apply.py` has any remaining edge case with mixed breaks or `re.sub` backslash expansion!
- Add a dedicated headless regression test in `tests/test_story_workflow_headless_contract.py` proving that wrapping a literal-`\n`-only ADV `StoryDocument` through `story_apply.inject()` emits literal `\n` and zero physical LF bytes!

---

## 3. Test Placement Matrix (Keep Hosted CI Pinned at 43 Suites)

| Registered CI Suite | New Regression Coverage |
|---|---|
| `tests/test_glossary_v4_core.py` | `AUD-22a`: `[color=FF0000]ヒヨリ[/color]` protected by `PROTECTED_SPAN_RE`, survives `Assignment.add()`/`finish()` with `protect_equals()`/`expose_equals()`, and holds if the `[color=...]` span is mutated |
| `tests/test_story_workflow_headless_contract.py` | - **`AUD-05`:** Crash injection after `publish_file_atomic()` before `state="installed"` -> `reconcile_pending_receipt()` promotes matching SHA to `installed`; `undo()` succeeds cleanly on promoted pending receipt; crash *before* publish (`not dest.exists()`) cleans stale pending receipt so re-`apply` succeeds; mismatched digest on disk stays strictly fail-closed (`conflict_blocked`, file untouched); legacy 3-field installed receipts still undo cleanly; new receipts carry `sid`/`source_sha`/`run`.<br>- **`AUD-20`:** Two-line packet where line 1 is accepted in `t` and line 2 is in `hold` -> host retry dispatch (`retry_holds` + fresh `dispatch` nonce) preserves line 1 in `t`, emits retry batch containing ONLY line 2, rejects stale round-1 batch token, accepts line 2 translation, and produces complete `results/<sid>.json` with both lines; mutating `packets/<sid>.json` hash still invalidates checkpoint fail-closed.<br>- **`AUD-22b/c`:** Numeric META args (`cmd 0` `"100"`, `cmd 1` `"-5"`, `cmd 32` `"0"`) skipped by `fields()` while text titles still extract; zero `DeprecationWarning` from `core/story_packet.py:107` (`warnings.catch_warnings(record=True)`); dashboard HTML escapes and surfaces attribution/held/pending counts.<br>- **`AUD-12` CLI wrap check:** Literal-`\n` ADV document wrapped via `story_apply.inject(..., wrap)` emits literal `\n` with zero physical LF bytes. |

**Real-Asset Windows Verification Gate (Chores Agent on `D:\Misora-Editor`):**
- All **43/43** Hosted CI Step D suites (0 FAIL, 0 ERROR, 0 `DeprecationWarning` from `story_packet.py`).
- Scratch real-asset smoke check on copies of `D:\CDN\a\storydata\assetbundle\5012006.unity3d` + `master_cdb_derived.db` + `C:\[Gacha]\PriconneRe-TL\docs\glossary` running `new -> worker (with simulated partial hold + in-place retry!) -> apply (with simulated pending-receipt crash + recovery!) -> reopen verify -> undo`.

---

## 4. Open Audit & Critique Points for Senior Smart Agent (Local Disk Check)

Please inspect the exact local source files on `main@13038ba3` and push back or sharpen any of these points:

1. **Exact `story_workflow.py` `resume` / `apply` / `undo` CLI UX (`AUD-05` & `AUD-20`):**
   - Inspect `core/story_workflow.py` (`Library.scan`, `Library.apply`, `Library.undo`, `Library.resume`, `Library.collect`, `dispatch`) so `pending` receipt recovery and held-slot retry fit naturally into the existing Mimi-style interactive launcher menu AND non-interactive CLI subcommands (`story.bat resume`, `story.bat apply`, `story.bat undo`) without breaking any existing CLI argument parser or interactive prompt test!
2. **Exact `story_worker.py` `check_job_hygiene()` & `ASSIGNMENT.json` Schema (`AUD-20`):**
   - Check what fields `check_job_hygiene()` and `Library.replay()` allow/validate on `ASSIGNMENT.json` and `.ckpt_<sid>.json`! Verify that adding `retry_holds` (or an equivalent retry structure) + `content_key` passes `check_job_hygiene()`, works identically across `agent`, `zip`, and `web` transports, and preserves exact replay digest verification in `Library.replay()`.
3. **`story_apply.py` `owned_output()` & `receipt` Path Layout (`AUD-05`):**
   - Verify how `story_apply.py` resolves `dest` for all three families (`adv`: `storydata_<sid>.unity3d`, `movie`: `storydata_movie_<sid>.unity3d`, `lipsync`: `lipsyncothers_lipsync_<cat>_<sid>.unity3d`) so `reconcile_pending_receipt()` computes the exact expected filename for all 3 families without trusting `receipt["file"]` blindly.
4. **`story_apply.py` Literal-`\n` ADV Word Wrap (`AUD-12` Check):**
   - Inspect `core/story_apply.py:inject()` and `story_apply.py:wrapper()` line-by-line to confirm whether `doc.break_char == "\\n"` already works end-to-end or if `inject()`'s separator-preservation / `parts` split logic needs a surgical fix to prevent mixing real LF with literal `\n`.
5. **Launcher & Manifest Hash Scope Check (`F9` / `F10` from Qwen Seg5):**
   - Check `story.bat` against tests (confirm if `py -3.12` is pinned by any test) and check what hash format CDN asset manifests use (MD5 vs SHA-256) before deciding whether to keep `F9`/`F10` out of `v1.5.3` or include a lightweight guard.
6. **Zero Desktop Impact & Governance Caps:**
   - Confirm zero edits to `misora.py`, `ui/**`, `assets/icons/**`, and confirm `PROJECT_STATE.md <= 15,360 B` and `AGENTS.md <= 6,144 B`.
