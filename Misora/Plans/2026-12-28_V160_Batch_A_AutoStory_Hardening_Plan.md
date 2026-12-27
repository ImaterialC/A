# Implementation Plan — `v1.6.0` Batch A: Auto Story Pipeline Hardening (Segments 1–5)

- **Branch / Worktree (Shared Across Batches A–D):** `release/v160-audit-remediation` at `D:\Misora-Editor-v160` (created fresh from `origin/main` @ `d9715499`).
- **Testing Mode:** **NO test authoring, NO full test run, NO push, NO N-4 index regen in this batch.** Run ONLY BOM-safe UTF-8-SIG compile on touched files + fresh-process Rule 22 + standalone `core/story_worker.py` check, then create **1 local checkpoint commit** (`fix(v1.6.0): batch A — Auto Story pipeline hardening`).
- **Version:** Do NOT bump `__init__.py` yet (bumped once to `"1.6.0"` in Batch D). Do NOT delete `Audit_2026-12-27/` yet (deleted in Batch D).

---

## 1. Exact File Scope (9 Files Only)

1. `core/story_apply.py`
2. `core/glossary_v4/catalog.py`
3. `core/glossary_v4/units.py`
4. `core/story_packet.py`
5. `core/story_worker.py` *(MUST remain 100% standalone pure stdlib — zero `core.*` imports!)*
6. `core/story_kyouka.py`
7. `core/story_workflow.py`
8. `core/story_dashboard.py`
9. *(No protected desktop files: zero edits to `misora.py`, `ui/**`, `core/story_ast.py`, `core/adv_*`, `story.bat`.)*

---

## 2. Detailed Line-Level Changes & Invariants

### A1. `core/story_apply.py` (Seg 1 — Durable Undo & Clearable Blocked Receipts)
- **Fix `undo()` crash window (`F-01` / `BUG-01`, P1/BLOCK, `:234-246`):**
  - Add `"undo_pending"` to the valid receipt states in `_receipt_destination()` (`("pending", "installed", "undone", "blocked", "undo_pending")`).
  - Inside `undo()`: after confirming `dest = owned_output(...)`, durably `save(journal, receipt | {"state": "undo_pending"})` **before** calling `dest.unlink()`. Then `dest.unlink()`, `fsync_directory_best_effort(dest.parent)`, and `save(journal, receipt | {"state": "undone"})`.
  - In `_inspect()` (`:173-204`): handle `state == "undo_pending"`:
    - If `dest` is absent (`FileNotFoundError` from `os.lstat(dest)`): return `"recoverable_clear", dest, "interrupted undo after unlink", receipt`.
    - If `dest` exists and `_matches_output(dest, receipt)`: return `"recoverable_undo", dest, "interrupted undo before unlink", receipt`.
    - Else: return `"conflict_blocked", dest, "undo_pending receipt conflicts with destination", receipt`.
  - In `reconcile_pending_receipt()`:
    - For `"recoverable_undo"`: if called during `undo()`, finish `dest.unlink()` + `fsync_directory_best_effort(dest.parent)` + `save(journal, receipt | {"state": "undone"})` and return `"cleared_unpublished", dest` (or accept a keyword `for_undo=False`: on `apply()`, `"recoverable_undo"` promotes back to `"installed"` or clears if `for_undo=True`, guaranteeing neither `apply` nor `undo` ever gets permanently trapped!).
- **Fix terminal `"blocked"` receipt trap (`BLK-01`, BLOCK, `:191-192`):**
  - In `_inspect()`: when `state == "blocked"`, check `os.lstat(dest)` — if `FileNotFoundError` (the colliding file was removed), return `"recoverable_clear", dest, "collision cleared", receipt`; if `dest` still exists, keep returning `"conflict_blocked", dest, "publish collision blocked", receipt`.
- **Keep legacy 3-key receipt compatibility (`F-02` guardrail):**
  - Preserve legacy `{"sha", "file", "state"}` acceptance so existing `test_story_workflow_headless_contract.py` legacy-receipt tests stay 100% green. Keep strict matching whenever `"sid"`/`"source_sha"`/`"run"` ARE present on the receipt.

### A2. `core/glossary_v4/catalog.py`, `units.py`, & `core/story_packet.py` (Seg 1)
- **`catalog.py:_load()` (`F-03`, P2, `:92-104`):**
  - Add a pure-stdlib helper `_assert_no_reparse_ancestors(path: Path)` (without importing `core.story_files`!) that walks `Path(os.path.abspath(str(path)))` from root to leaf calling `os.lstat(cur)` and rejecting `stat.S_ISLNK(st.st_mode)` or Windows `FILE_ATTRIBUTE_REPARSE_POINT` (`getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)`). Call it on `root` before reading JSON files.
- **`units.py:resolve()` (`BUG-02` & `BUG-06`, P2, `:115, 132-135`):**
  - Reject symlink/reparse components on `db` before `Path(db).resolve().as_uri()` (reuse `_assert_no_reparse_ancestors` from `.catalog`).
  - Before querying `unit_data LEFT JOIN unit_profile`, check `sqlite_master` for both `"unit_data"` and `"unit_profile"` (matching the existing comment-table check at `:140-146`), raising `ValueError("Missing required DB table: ...")` instead of leaking raw `sqlite3.OperationalError`.
- **`story_packet.py:fields()` (`BUG-05`, P2, `:78, 83`):**
  - Normalize stripped text with `unicodedata.normalize("NFKC", args[0].strip())` before `re.fullmatch(r"[+-]?\d+", ...)` so full-width signs (`＋１２３`, `－５`) are guarded identically to ASCII signs.

### A3. `core/story_worker.py` (Seg 2 — Standalone Pure Stdlib, Zero `core.*` Imports)
- **Fix asymmetric `@@` unescaping (`S2-01` / `F1`, P1/P2, `:89-93`):**
  - Remove the `unescape_body` global `body.replace("@@", "@")` branch! Both `parse_block_reply()` and `parse_direct_block_reply()` MUST strip ONLY one leading `@` when `body.startswith("@@")` (`body[1:] if body.startswith("@@") else body`, matching `body.removeprefix("@")` after the leading-`@` guard).
- **Unify `@hold` validation (`S2-06`, P2, `:67-73`):**
  - Call `_check_hold(key, reason)` on every hold entry inside `parse_block_reply()` as well as `parse_direct_block_reply()`.
- **Re-validate cached checkpoint entries (`S2-02`, P2, `:555-592`):**
  - In `run_worker()`, before accepting `state["t"]` entries as valid or writing `results/<sid>.json`, re-run `_preview(packet, lines[k], v)` on each cached `t[k]` (and `_check_hold(k, reason)` on each `hold[k]`). If any cached `t[k]` fails `_preview()`, move it into `isolated[k]` (or raise on invalid `hold[k]`) instead of emitting a corrupt/empty `<sid>.json` with `Ready for collection`!
- **Fix per-episode replay tracking (`F3`, P2, `:574-575, 600-604`):**
  - Store `last_receipts` across episodes (e.g., dict/set of `(batch_token, sha)` from all non-`"seed"` `state["last"]` entries across `job["ids"]`), so replaying a completed earlier episode's batch receipt returns `{"replay": true}` even after a later episode has begun!
- **Python `< 3.12` compatibility (`B1`, BLOCK, `:49`):**
  - Replace `path.is_junction()` with `getattr(path, "is_junction", lambda: False)()`.
- **Tighten `WIRE_ECHO`, `JUNK`, and validator gaps (`S2-04`, `S2-05`, `B2`, P2/BLOCK):**
  - `WIRE_ECHO` (`:222-225`): anchor `@batch`/`@end`/`@hold` to line-start (`^(?:@batch\s+[0-9a-f]{8}\b|@end\b|@hold\s+\d+\b)`) and require JSON object/key framing (`"(?:arc_overview|term_rules|unconfirmed|suffixes|speakers)"\s*:`) so ordinary English prose like `"speakers" are important` or `Hello @end marker` is NOT falsely quarantined! *(Verify existing unit tests expecting `@batch deadbeef`, `@end`, `'{"version":4,"lines":{}}'`, and `'"arc_overview"'` — keep `'"arc_overview"'` or adjust only what doesn't break existing tests; wait: note `test_wire_echo_guard_collapse_and_partial_host_audit` tests `("@batch deadbeef", '{"version":4,"lines":{}}', '"arc_overview"')` and `test_mixed_install_quarantine_retry_and_resolution` uses `" @end"`! Be VERY CAREFUL: keep `r"(?:^|\s)@(?:batch\s+[0-9a-f]{8}|end\s*$|hold\s+[1-9][0-9]*\b)"` so `" @end"` at end-of-string and `"@batch deadbeef"` STILL trigger as existing tests assert, while `Hello @end marker.` and `"speakers" are important.` do NOT, and keep `"arc_overview"`/`"term_rules"`/`"unconfirmed"`/`"suffixes"` matched while requiring `:` after `"speakers"`!)*
  - `JUNK` (`:15`): keep `TODO`/`TBD`/`FIXME` matching standalone/bracketed notes (`^\s*(?:TODO|TBD|FIXME|N/A|xxx|test translation)\b`) while avoiding false positives on ordinary dialogue sentences containing `"dummy"` or `"placeholder"` (e.g., require `dummy`/`placeholder`/`untranslated` to be whole-line or bracketed `[dummy]` / `TL note`, while keeping `"TODO"` alone rejected as existing `test_mixed_slot_isolation_holds_replay_and_healthy_episode_progress` expects!).
  - Invisible format chars & short JP lines (`S2-05`): reject embedded `\ufeff` / `\u200b` / `\u200c` / `\u200d` unless present in `src`; for short JP sources (`len(jp_chars) <= 2`), reject purely punctuation-only translations (`...`, `!`, `—`) when `src` contains actual kana/kanji (exempt only when `src` itself is purely punctuation/ellipsis/interjection without lexical kana/kanji, or require at least 1 ASCII letter/digit when `src` has >= 1 kana/kanji and `dst` is pure punctuation).

### A4. `core/story_kyouka.py` (Seg 3)
- **`update_master_db()` (`:377`, P1):** change `truth = data["truth_version"]` -> `truth = data.get("truth_version")`.
- **`sync_story_bundles()` (`:317-365`, P2):** if any result item has `integrity_passed is False`, record an error in `errors` and set `complete = False` so `report.status` degrades to `"partial"` / `"error"` instead of `"ok"`.
- **`_bundle_chunks()` (`:296`, P2):** add `or "\x00" in name` to the literal bundle name rejection predicate.

### A5. `core/story_workflow.py` (Seg 3, 4, 5)
- **Corrupt cache `TypeError` (`S3-01`, P1/BLOCK, `:985`):** change `raise TypeError("Invalid Kyouka inventory family")` back to `raise ValueError("Invalid Kyouka inventory family")`.
- **Empty `manifests/` baseline bug (`S3-02`, P2, `:1403-1412`):** replace `if not (cdn / "manifests").is_dir():` with a per-family check verifying whether `_latest_manifest(cdn, family)` finds a usable on-disk manifest (save first-discovery baseline whenever no usable on-disk manifest exists for that family!).
- **`_read_zip()` (`:1191, 1214`, P2):** catch `zipfile.BadZipFile` on both `ZipFile(...)` open and `archive.read(item)` and normalize to `ValueError("corrupt or invalid ZIP archive")`.
- **`_sync_ids()` (`:1051`, P2):** normalize iterable tokens too: `tokens = [str(t).strip().lower() for t in ids]`.
- **`resolve_workflow_paths()` (`:375`, P2):** use `Path(text).expanduser().absolute()` so `~` works consistently.
- **`save_workflow_config()` (`:206`, P2):** avoid `UnicodeEncodeError` if unrelated keys in `misora_config.json` contain escaped lone surrogates (try `ensure_ascii=False` and fall back to `ensure_ascii=True` on `UnicodeEncodeError`).
- **`_publish_dispatch()` (`:1160-1165`, P2/OVERENG):**
  - Only move `dest -> backup` when `staged.exists()` (never vanish `dest` when no staged replacement exists!).
  - After yielding cleanly, prune old `jobs/<run>/previous-*` directories beyond the newest 2 per run (and add a prune pass inside `clear` so backups do not grow unbounded).
- **CRITICAL — `remove("cancel")` (`F1`, P1 Data Loss, `:2543-2548`):**
  - Always `return 0` after `record["active"] = False; self.persist(record)` regardless of `record.get("batches")`! Never destroy collected replies/checkpoints on `cancel` (keep deletion exclusively in `clear`!).
- **Web vs Local Hybrid precedence & resilient `_web_results()` (`S4-03` / `F2` / `F3` / `F4`, P2/BLOCK):**
  - In `_web_results()` (`:2395-2411`): read `remote` (worker branch) and `legacy` (`main`) inside independent `try/except` blocks so a corrupt/unsafe `main` entry never prevents reading a valid worker-branch reply! When both succeed, compare semantically via `not _same_reply(old, new)` instead of raw bytes `old != new`.
  - In `_apply_prepared()` (`:1984-1988`): apply Web `blocked[sid]` ONLY when `not path.exists()` (or if the local reply itself fails review) — NEVER let an unsafe Web duplicate veto an already-validated local Agent or Hybrid ZIP reply!
- **Two-phase durable Web publish intent (`S4-01` / `F5`, P2, `:2284-2295, 2339-2360`):**
  - Before calling `_publish_web()`, persist `pending_web` intent (`exchange`, `web_slug`, per-batch `web_prefix`/`web_branch`/`web_url`) into the run record (`self.persist(...)`) with `web_publish_state="pending"`, then run `_publish_web()`; on success update `web_publish_state="published"` and persist; on failure roll back the pending Web fields and persist cleanly. That way if post-push `persist` fails after remote push succeeded, `collect()` still has `exchange` and can find worker results!
- **Explicit Web isolated-retry warning (`S4-02` / `F7`, P2, `:2199`):**
  - When `retry_isolated(..., via="web")` runs for episodes that have non-empty `preserved_lines`, print an explicit clear warning: `"Warning: Web retry does not pre-seed preserved partial lines; the Web worker will re-translate the episode from scratch."`
- **Prompt & `AGENTS.md` consistency (`S5-01`, `B1`, BLOCK, `:655-735`):**
  - In `render_agents_md()`:
    - For `via == "web"`, emit direct Web instructions (do NOT emit the local `worker.py` loop!).
    - Replace `"Leave packets, worker and checkpoints untouched."` with `"Do not manually edit or delete packets, worker.py, or checkpoint files; worker.py manages checkpoints automatically (include results/.ckpt_<id>.json in a ZIP return only when PROMPT.txt explicitly requests it for isolated episodes)."`
    - Clarify `"No new scripts or helper code (run only the provided worker.py when using worker mode)."` and `"Work silently between batches; output only the final status summary or blocker."`
    - Mention `(max 240 printable chars)` for `@hold` in `AGENT` as well as `DIRECT`.
    - In `_web_prompt()`, add fallback note `"Use push_files (or equivalent single-commit branch push tool) on branch {branch}."` so Web runtimes without a literal `push_files` tool name still know the exact Git contract.
- **CLI & Launcher UX fixes (`S5-02`..`S5-04`, `F1/F2`, `B2..B10`, BLOCK):**
  - Reject action-irrelevant CLI options in `main()`: `--via` rejected outside `("new", "resume", "retry-isolated")`; `--zip` rejected outside `("collect", "apply")`; `--run` rejected with `"new"`.
  - In `_settings()`: if `sources` shows a CLI `--word-wrap` override is active, print a clear notice explaining `--word-wrap` overrides saved config for the current session instead of silently toggling an overridden flag; wrap `int()` token inputs in `try/except ValueError` per key so earlier valid edits still save.
  - In `_choose_dispatch()`: wrap `int()` parsing in a clear `ValueError("Enter a token budget (4000..500000) or #N episodes (1..500)")`; when `via == "hybrid"` and `web_repo_dir` is unset, print a 1-line note that Web publish is skipped until configured in Settings.
  - Normalize `y`/`yes` confirmations in `_collect_now()` and `_start()`.
  - Print explicit invalid-command feedback on unknown non-empty input at top-level `Story >` AND in post-handoff `_menu()`.
  - Forward `launch=not args.no_open` in launcher error-retry `S` (`Library(paths, wrap, family, launch=not args.no_open)`).
  - Harden `_undo_latest()` (`:2745-2747`): iterate `record.get("bindings", {})` and `continue` with a warning on foreign/invalid SID instead of raising `KeyError`/`ValueError` and aborting Undo globally.

### A6. `core/story_dashboard.py` (Seg 5)
- **Fix premature `Dispatched` mark (`S5-05` / `F4`, P2, `:133-142`):** Move `if(group===controls && mark)mark();` INSIDE the `try` block **after** `await navigator.clipboard.writeText(text);` succeeds (never before `await`!).
- **Fix batch `done` & `sentKey` (`F3` / `F5`, P2, `:103, 189, 198`):**
  - `const sentKey = data.run ? "misora_sent_" + data.run : null;` (skip `localStorage` persistence when `sentKey` is null).
  - `const totals = (b.counts && b.counts.Installed != null) ? b.counts : (perBatch.get(b.id) || {});`
  - `done: Number(b.count) > 0 && Number(totals.Installed) === Number(b.count)`
- **Fix `clip.exe` UTF-16 BOM (`F6`, P2, `:14`):** encode clipboard input as `text.encode("utf-16")` (includes `FF FE` BOM so `clip.exe` never mis-decodes CJK as ANSI).

---

## 3. End-of-Batch Check (Fast Only — No Full Tests Yet)
1. BOM-safe UTF-8-SIG in-memory compile on all 8 modified `.py` files (`py -3.12 -B -W error::SyntaxWarning`).
2. Fresh-process Rule 22 check (`import core; import core.story_worker; import core.story_dashboard; import core.story_workflow` -> neither `tkinter` nor `UnityPy` loaded).
3. Standalone `core/story_worker.py` check (0 `core.*` imports).
4. Verify `0` new `.pyc` files and create local checkpoint commit: `git commit -m "fix(v1.6.0): batch A — Auto Story pipeline hardening"` (DO NOT push).
