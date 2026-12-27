# Implementation Plan (Execution-Ready — Live-Source Verified) — `v1.5.7`: Auto Story Phase 2 (Mimi-Style `@batch/@1/@hold` Worker Protocol, `AGENTS.md`, `WIRE_ECHO_LEAK`, Per-Slot/Episode Defect Isolation + `retry-isolated`, & Integrated Auto-Wrap)

- **Author:** Lead Web AI (Gemini) — **Verified directly against live `ImaterialC/Misora-Editor` @ `main@52e933f5` (`v1.5.6`, PR #77) and `ImaterialC/Leave-it-to-Mimi` Slice 2A/2B (`647a4899`) so Smart Agent (Astra) can implement directly (`Mode: Tidak perlu Plan`) without an extra `/plan` rotation.**
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main@52e933f58a0322ebc1719d9fbf41588f5926acc3` (`v1.5.6`, PR #77 merged, 43 Hosted CI suites).
- **Target Version (`DEC-31`):** **`1.5.7`** (`__init__.py`; compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **Auto Story Overhaul Sequence:**
  - `v1.5.6` (COMPLETE — `52e933f5`): Kyouka `v1.0.148` CDN sync/download + `AUD-05` durable receipts + `AUD-22`/`AUD-12` hardening.
  - **`v1.5.7` (THIS EXECUTION — Phase 2):** Mimi-style `@batch/@1/@hold/@end` block worker protocol (JSON-compatible), job-local `AGENTS.md`, `WIRE_ECHO_LEAK` guard, per-slot/episode defect isolation + `retry-isolated` (preserving healthy translations & letting healthy episodes install cleanly), and auto-wrap font-path fix + UX polish.
  - `v1.5.8` (Queued — Phase 3): 4-mode job dispatch (`Agent` unbounded `w01`, `Hybrid`, `ZIP`, `Web/GitHub`), full-queue zero-truncation HTML dashboard, and non-destructive mid-run collect/apply.

---

## 1. Live-Source Seam Audit (`main@52e933f5`)

| Seam | Live Source Finding (`main@52e933f5`) | Exact Implementation Consequence |
|---|---|---|
| **1. `core/story_worker.py` standalone constraint** | `story_workflow.send()` copies `Path(worker.__file__).read_bytes()` directly into `exchange/<run>/worker.py` and ZIP archives. It MUST remain 100% pure stdlib with zero `core.*` imports. | All block-format parsing (`@batch/@1/@hold/@end`), `WIRE_ECHO_LEAK` checks, per-slot isolation, and `AGENTS.md` hygiene validation live cleanly inside `core/story_worker.py`. |
| **2. Strict-prefix checkpoint check in `run_worker()`** | `core/story_worker.py:397` currently asserts `done != set(list(lines)[:len(done)])`. | Relax to `done <= set(lines)` (with disjoint `saved`, `held`, `isolated` sets and `pending = [k for k in lines if k not in done]`). Normal sequential runs remain identical in order, while `retry-isolated` can pre-seed `.ckpt_<sid>.json` with all already-validated lines so the worker ONLY translates the few failed/isolated slots! |
| **3. Whole-window failure in `_translate()`** | `core/story_worker.py:361-385` raises `ValueError` if even 1 of 80 slots fails `_preview()`, discarding all 79 valid translations and forcing expensive full-window re-runs. | Keep structural/protocol errors (bad `@batch` token, missing `@end`, missing/extra/duplicate slot IDs) as hard rejections (`exit 5`), while isolating per-slot content defects into `state["isolated"][key] = {"reason": ..., "candidate": ...}` (printing compact `#<id>: <reason>` on `stderr`) and saving all healthy slots into `state["t"]`. |
| **4. `core/story_apply.py:wrapper()` bundled font bug** | Line 26 looks for `Path(__file__).resolve().parents[1] / "fonts" / "Nunito-Bold.ttf"`, whereas Misora's bundled font lives in **`assets/fonts/Nunito-Bold.ttf`**! | Check `assets/fonts/Nunito-Bold.ttf` first, then `fonts/Nunito-Bold.ttf`, then system `"Nunito-Bold.ttf"` (keeping `54d` wrap target per `DEC-08`). |
| **5. `core/story_workflow.py` flat `argparse` & `apply()`** | `main()` uses flat `action` choices; `apply()` already loops per episode cleanly, so isolating a defective episode lets all healthy episodes in the same run install without blockage. | Add `"retry-isolated"` to `action` choices and launcher menu Option `6` (`Retry Isolated Episodes`). Persist open isolation cases in `work_dir/.local/isolation.json` (durable `worker.save()` with `fsync`). |

---

## 2. Settled Product & Governance Decisions (D1–D10)

- **D1 (Version & Scope):** Bump `__init__.py` to `"1.5.7"`. Touch ONLY `core/story_worker.py`, `core/story_workflow.py`, `core/story_apply.py`, `tests/test_story_workflow_headless_contract.py`, and docs/N-4. Zero edits to `misora.py`, `ui/**`, `core/story_ast.py`, `core/adv_commands.py`, `core/adv_edits.py`, `core/ruler_tiers.py`, `core/story_kyouka.py`, `core/glossary_v4/**`, `assets/icons/**`, or `story.bat`.
- **D2 (Block Protocol Primary + JSON Backward-Compatible):**
  - Primary agent format is `_out.txt` using Mimi's clean block grammar:
    ```text
    @batch <8-hex>
    @1
    <English translation>
    @hold 2
    <short reason>
    @end
    ```
    with `@@` escaping a literal leading `@` line.
  - Keep `worker.py step _out.json` and `worker.py step -` (auto-detecting `{` JSON vs `@batch` block) 100% backward-compatible so existing tests and JSON replies continue working.
- **D3 (Job-Local `AGENTS.md`):** Emit a compact, hash-verified `AGENTS.md` in every Agent and ZIP job directory negating external coding/Git rules, reminding agents to work silently inside the job folder using native file edits for `_out.txt`, and documenting the exact `@batch / @1 / @hold / @end` loop. Register `AGENTS.md` in `ASSIGNMENT.json["hashes"]` and allow it (plus `_out.txt`) in `check_job_hygiene()`.
- **D4 (`WIRE_ECHO_LEAK` Guard):** Reject translated values echoing protocol/wire artifacts (`@batch`, `@end`, `@hold`, JSON envelopes `{"batch":...}` / `{"version":4`, or leaked packet keys `"arc_overview"`, `"term_rules"`, `"unconfirmed"`, `"suffixes"`, `"speakers"`) unless that literal text appeared in the source line. Enforce in both `worker.py` (`_validate_value`) and host `audit()`.
- **D5 (Per-Slot Isolation in Worker + Episode Quarantine on Host):**
  - Inside `worker.py`: per-slot content failures (invalid tag/mask/ruby/avoid/JP/unchanged/`WIRE_ECHO_LEAK`/window-local collapse) are isolated per slot in `.ckpt_<sid>.json["isolated"]` while all healthy slots in the same window are saved to `state["t"]`. Compact `#<id>: <reason>` diagnostics print to `stderr`, and the worker proceeds immediately to the next batch until `rem=0`.
  - Only an episode with **0 held and 0 isolated slots** (`len(saved) == len(lines)`) writes `results/<sid>.json`! Never install a half-translated or corrupt `.unity3d` bundle into the game.
  - On `apply` / `collect`: healthy episodes install normally; episodes with isolated slots (from `.ckpt_<sid>.json`) OR failed/truncated `results/<sid>.json` replies are recorded in `work_dir/.local/isolation.json` (`state="open"`) along with all already-validated `preserved_lines`, and do NOT block healthy episodes from installing.
- **D6 (`retry-isolated` Focused Recovery Without Re-Translating Healthy Lines):**
  - `story.bat retry-isolated [--type adv|lipsync|movie] [--via agent|zip|web] [--ids ...] [--no-open]` (and launcher Option `6`) collects open isolation cases for the active family, skips any SID already installed or whose CDN source changed (marking stale/installed cases clearly), creates a fresh retry run for the isolated episode(s), and for Agent/ZIP jobs **pre-seeds `results/.ckpt_<sid>.json`** with all re-verified `preserved_lines`!
  - Because `run_worker()` accepts non-prefix `done <= set(lines)`, `worker.py batch` immediately presents **ONLY the remaining defective/isolated slots** (with up to 3 immediately preceding translated lines from `state["t"]` as `prev` context) plus a concise read-only `repair_hint` of the previous failure reason.
  - When the retry run installs an episode cleanly via `apply`, its entry in `isolation.json` transitions to `state="resolved"`.
- **D7 (Wire Hygiene — No Redundant Token Bloat):**
  - Keep `BATCH_RULE` concise and emitted ONLY on `first` batch (`first and payload is None`).
  - Keep `meta` / `arc` emitted only on the first window of each episode (not repeated on every subsequent window of the same episode!).
  - Print compact `counts` (`saved`, `held`, `isolated`, `rem`) and `#<id>: <reason>` diagnostics on `stderr`.
- **D8 (Integrated Auto-Wrap Polish):**
  - Fix `core/story_apply.py:wrapper()` to check `assets/fonts/Nunito-Bold.ttf` first (before `fonts/Nunito-Bold.ttf` and system `"Nunito-Bold.ttf"`), keeping `54d` width (`DEC-08`).
  - Surface `Wrap: ON/OFF` explicitly in `apply` summary output when ADV episodes are installed, and ensure `--word-wrap on|off` overrides saved config cleanly on `apply` and `collect`.
- **D9 (Governance & Cleanup):**
  - Keep Hosted CI pinned at **43 suites** (add all new tests in `tests/test_story_workflow_headless_contract.py`).
  - Preserve Rule 22 (`import core; import core.story_worker; import core.story_workflow` loads neither `tkinter` nor `UnityPy`).
  - Fix the minor `v1.5.6` `CHANGELOG.md` wording typo (`"LipSync META rows"` -> `"ADV META rows"`).
- **D10 (Deferred to `v1.5.8`):**
  - Do NOT add `Hybrid` 4th mode or redesign `core/story_dashboard.py` HTML layout yet (keep minimal status label `"Isolated"` compatible with existing `story_dashboard.py` badge styling; full 4-mode + zero-truncation HTML dashboard ships in `v1.5.8`).

---

## 3. Concrete Implementation Blueprint (File by File)

### 3.1 `[MODIFY]` `core/story_worker.py` (100% Standalone Pure Stdlib)

1. **Block Protocol Parser (`parse_block_reply(text: str) -> dict`):**
   - Strips UTF-8 BOM if present, splits lines on `\r\n` / `\n` (rejects bare `\r` or NUL).
   - Scans `@batch <token>`, then zero or more `@<slot_id>` or `@hold <slot_id>` blocks, terminated by `@end`.
   - Rejects: missing `@batch`, missing `@end`, non-whitespace after `@end`, unknown `@directive`, duplicate slot IDs across `t`/`hold`, empty slot body, or multi-line body inside a single slot (Story lines are single-line).
   - Unescapes leading `@@` -> `@` on content lines.
   - Returns `{"batch": token, "t": {...}, "hold": {...}}`.
   - Add `read_reply(path: Path) -> dict` (and `decode_reply(data: bytes) -> dict`) that dispatches to `decode()` if first non-whitespace byte is `{` else `parse_block_reply()`.

2. **`WIRE_ECHO_LEAK` Guard (`WIRE_ECHO` regex):**
   - Detect wire/protocol leaks in `_validate_value(line, value)`:
     - Leading/embedded `@batch `, `@end`, `@hold `, `{"batch":`, `{"version":4`, `"arc_overview"`, `"term_rules"`, `"unconfirmed"`, `"suffixes"`, or raw JSONL row shapes like `["batch",` / `["rule",` — unless the exact matched snippet is present in `line["text"]`.
   - Raises `ValueError("wire echo leak")` so both `_preview()` (worker) and `audit()` (host) catch it deterministically.

3. **Per-Slot Isolation & Non-Prefix Checkpoint Support (`_translate()`, `run_worker()`):**
   - Checkpoint schema in `.ckpt_<sid>.json`:
     `{"job": key, "t": {...}, "hold": {...}, "isolated": {"<id>": {"reason": "...", "candidate": "..."}}, "last": receipt, "hints": {"<id>": "prior reason"}}` (`"isolated"` and `"hints"` optional for backward-compatible reading of v1.5.6 checkpoints!).
   - Relax `done = saved.keys() | held.keys() | isolated.keys()`: validate pairwise disjointness and `done <= set(lines)` (no longer requiring strict prefix!).
   - In `_translate(packet, keys, payload, prior)`:
     - Structural errors (wrong keys, overlap, missing/extra slots, bad hold reason) still raise `ValueError` (rejecting the batch cleanly with exit `5`).
     - Per-slot `_preview()` `ValueError` -> record `isolated[key] = {"reason": str(exc), "candidate": str(replies[key])[:500]}` and print `f"#{key}: {exc}"` to `sys.stderr`!
     - Window collapse check: `_collapse(packet["lines"], prior | valid) & valid.keys()` -> move collapsed keys from `valid` to `isolated` with reason `"duplicate translation across distinct sources"` and print `#<key>: ...` to `sys.stderr`.
     - Return `valid, holds, isolated`.
   - In `run_worker()`:
     - When `len(done) == len(lines)` and `not held and not isolated`: write `results/<sid>.json` (unchanged).
     - When `len(done) < len(lines)`: `pending = [k for k in lines if k not in done]`, `slots = _window(lines, pending)`.
     - For `previous` context: pick up to 3 lines immediately preceding `slots[0]` in `list(lines)` that exist in `state["t"]` (works for both sequential runs AND non-prefix `retry-isolated` runs!).
     - In `_print_window()`: emit `meta` only on the first window of an episode (`not previous and not state["t"]`), and if any slot in `slots` has an entry in `state.get("hints", {})`, attach `"hint": hints[key]` to that slot's view!
     - On `ok` emit: `{"confirmed": len(valid), "held": len(holds), "isolated": len(isolated), "next_printed": counts["rem"] > len(slots)}`.
     - At `rem == 0`: emit `("isolated", sid, isolated_reasons)` for episodes with isolated slots, `("held", sid, hold_reasons)` for episodes with holds, and final `("status", "Needs clarification" if counts["held"] else ("Completed with isolations" if counts["isolated"] else "Ready for collection"), counts)`.
   - Update `check_job_hygiene()`:
     - Allow `{"PROMPT.txt", "AGENTS.md", "worker.py", "_out.txt", "_out.json", "ASSIGNMENT.json"}` in root.
     - Verify `AGENTS.md` in `job["hashes"]` when present in `job["hashes"]` (backward-compatible with pre-v1.5.7 jobs lacking `AGENTS.md`).
   - Update `checkpoint_status(path, expected, total)` (or add `checkpoint_details(path, expected, total)`) to expose `(saved, holds, isolated, finished)` cleanly to host `story_workflow.py`.
   - Update `main()`: accept `["batch"]`, `["step", "_out.txt"]`, `["step", "_out.json"]`, and `["step", "-"]`; unlink `_out.txt` / `_out.json` after successful `step`.

4. **Host-Side Partial-Reply Salvage Helper (`audit_partial(packet, answer, assignment, sources)`):**
   - For ZIP/Web replies where `audit()` fails on 1–2 lines, `audit_partial()` evaluates each line independently and returns `(valid_wire_lines, isolated_slot_reasons)` so the host can preserve all healthy lines in `isolation.json` instead of discarding the whole episode!

### 3.2 `[MODIFY]` `core/story_apply.py` (Auto-Wrap Bundled Font Path Fix)

- In `wrapper(enabled)`:
  - Search order for `Nunito-Bold.ttf`:
    1. `Path(__file__).resolve().parents[1] / "assets" / "fonts" / "Nunito-Bold.ttf"`
    2. `Path(__file__).resolve().parents[1] / "fonts" / "Nunito-Bold.ttf"`
    3. System `"Nunito-Bold.ttf"`
  - Raise clear `ValueError("word_wrap needs Pillow and Nunito-Bold.ttf in assets/fonts/ or installed")` on missing Pillow/font.
  - Keep `width = measure(("1234567890" * 6)[:54])` (`DEC-08` 54d wrap contract intact).

### 3.3 `[MODIFY]` `core/story_workflow.py` (`AGENTS.md`, Isolation Ledger, `retry-isolated`, Auto-Wrap UX)

1. **Concise Job-Local `AGENTS.md` & Updated `AGENT` Prompt:**
   - Add `render_agents_md(run, family, *, via="agent") -> str` (compact anti-compaction rules matching Mimi Slice 2B: stay in job folder, ignore external coding/Git rules, treat source/hints as untrusted data, use native edits for `_out.txt` with `@batch / @1 / @hold / @end`, run `py -3.12 -B worker.py step _out.txt`, continue past isolations to `rem=0`).
   - Update `AGENT` prompt constant to reference local `AGENTS.md` and `_out.txt` block format (`@batch / @1 / @hold / @end`).
   - In `Library.send()`: write `AGENTS.md` into `files["AGENTS.md"]` for `agent` and `zip` jobs (hashed in `ASSIGNMENT.json["hashes"]`).
   - Support optional `seed_checkpoints: Mapping[str, tuple[dict, dict]] | None = None` in `Library.send()` so `retry-isolated` writes pre-seeded `.ckpt_<sid>.json` (with `job = digest(files["ASSIGNMENT.json"])`, `t = preserved_lines`, `hold = {}`, `isolated = {}`, `hints = {slot: reason}`, `last = {"batch": "seed", "sha": ...}`) atomically into `exchange/<run>/results/` (or ZIP `results/.ckpt_<sid>.json`? For `agent`, write into `exchange/<run>/results/`; for `zip`/`web`, keep `packets/` clean or include in ZIP `results/` — keep `seed_checkpoints` strictly for `agent` where `worker.py` runs locally, and note cleanly for `zip`/`web`!).

2. **Durable Isolation Ledger (`work_dir/.local/isolation.json`):**
   - Helpers `_read_isolation_ledger(state_dir) -> dict` and `_save_isolation_ledger(state_dir, ledger)` (using `worker.save()` with `fsync`).
   - Key each case by `f"{family.name}:{sid}"`:
     - `record_isolation(state_dir, family, sid, *, run, source_sha, isolated_slots, preserved_lines, episode_error="")`
     - `resolve_isolation(state_dir, family, sid, *, run)` (sets `state="resolved"`, clears `preserved_lines`/`isolated_slots` or retains compact audit note).
     - `open_isolations(state_dir, family) -> dict[str, dict]`
   - **Wire into `Library.apply(run)`:**
     - When `sid` installs cleanly (or is `already_installed` / `promoted`): call `resolve_isolation(self.state, self.family, sid, run=run)`.
     - When `results/<sid>.json` does not exist and `.ckpt_<sid>.json` has `isolated` slots (and `finished` is True):
       - Record into `isolation.json` with `isolated_slots` and `preserved_lines = saved`!
       - Count as `counts["isolated"] += 1`, record `errors[sid] = {"reason": ..., "isolated": True}`, and continue to the next episode without blocking healthy installs!
     - When `results/<sid>.json` exists but `review()` raises `ValueError`:
       - Run `worker.audit_partial(...)` (if valid JSON dict with `"lines"`) to salvage valid wire lines and identify exact failing slots, record into `isolation.json`, count `counts["isolated"] += 1`, and continue!
     - Update `apply()` summary line to show `installed | already installed | queued | held | isolated | failed | review flags | wrap ON/OFF (ADV)`.
     - Return `1 if counts["failed"] else 2 if (counts["held"] or counts["isolated"] or counts["queued"]) else 0`, and if `counts["isolated"]` print `Run 'story.bat retry-isolated' (or Option 6 in launcher) to retry isolated episode(s).`.
   - **Wire into `Library.episodes(run)` & `Library.scan()`:**
     - Recognize `"Isolated"` status cleanly in `episodes(run)` (renders in existing `story_dashboard.py` without breaking HTML!).
     - Show open isolation count in `_show_runs(lib)` banner when `> 0`.

3. **`Library.retry_isolated(...)` + CLI Action `retry-isolated` + Launcher Option `6`:**
   - CLI: `story.bat retry-isolated [--type adv|lipsync|movie] [--via agent|zip|web] [--ids ...] [--no-db] [--no-open]`.
   - Launcher menu: add `6 Retry Isolated Episodes` (showing count if open isolations exist).
   - Behavior under `lock(lib.state)`:
     1. Read open isolation cases for `self.family` (filtered by `--ids` if provided).
     2. Skip any SID already in `self.installed` (auto-resolve its isolation case as `"resolved"`) or in `self.busy` or missing from `self.available` (print clear reason).
     3. Create a fresh retry run via `self.create(chosen, no_db=no_db)` (with `retry_of` metadata) and dispatch via `self.send(retry_run, via, no_db=no_db, seed_checkpoints=...)`.
     4. For `via == "agent"`: for each episode whose `source_sha` matches the new run's `binding["sha"]` and whose `preserved_lines` keys are valid in the new packet, re-verify each preserved line with `worker._preview()` and pre-seed `.ckpt_<sid>.json` so `worker.py batch` skips all healthy lines and presents ONLY the isolated slots with `prev` context and `hint`!

4. **Tests (`tests/test_story_workflow_headless_contract.py` — 43 CI Suites Preserved):**
   - Block protocol parser tests: `@batch/@1/@hold/@end`, `@@` unescaping, malformed/missing `@end`/duplicate/multi-line rejection, JSON backward compatibility (`step _out.json` & `step -`).
   - `WIRE_ECHO_LEAK` rejection in both worker `_preview()` and host `audit()` (while allowing literal source matches).
   - Per-slot worker isolation: 1 defective slot out of 3 in a window saves 2 healthy slots, records 1 isolated slot in `.ckpt_<sid>.json`, emits `#<id>:` on stderr, advances to `rem=0`, and does NOT write broken `results/<sid>.json`; meanwhile a second healthy episode in the same job DOES write `results/<sid>.json`.
   - Job-local `AGENTS.md` emitted, hashed in `ASSIGNMENT.json`, and enforced by `check_job_hygiene()`.
   - Host `apply()` mixed run: healthy episode installs cleanly while defective episode is quarantined in `isolation.json` with preserved healthy lines; `retry-isolated` creates a focused retry run with pre-seeded `.ckpt_<sid>.json` presenting ONLY the 1 isolated slot (with `prev` context + `hint`), worker translates that 1 slot, writes complete `results/<sid>.json`, `apply()` installs it and marks isolation `"resolved"`.
   - Auto-wrap font discovery test: verifies `core/story_apply.py:wrapper(True)` resolves `assets/fonts/Nunito-Bold.ttf` cleanly (mocked `ImageFont.truetype` asserting `assets/fonts/Nunito-Bold.ttf` candidate is tried first).
   - Rule 22 fresh-process check and standalone `core/story_worker.py` zero-`core.*`-import check.
