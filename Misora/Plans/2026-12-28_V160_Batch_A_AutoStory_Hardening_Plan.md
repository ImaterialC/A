# Tempered Execution Plan — `v1.6.0` Batch A: Auto Story Pipeline Hardening (Segments 1–5)

- **Status:** TEMPERED & EXECUTION-READY (v2 — Contract-Checked Against All Existing Test Suites)
- **Branch / Worktree:** `release/v160-audit-remediation` at `D:\Misora-Editor-v160` (base `origin/main` @ `d9715499`)
- **Batch Rules:** Production fixes ONLY. NO test authoring, NO full test run, NO `__init__.py` bump, NO `Audit_2026-12-27/` deletion, NO N-4 regen, NO push. End with BOM-safe compile + fresh-process Rule 22 + standalone `story_worker.py` check + 1 local checkpoint commit `fix(v1.6.0): batch A — Auto Story pipeline hardening`.

---

## 1. Exact File Scope (8 Files)
`core/story_apply.py`, `core/glossary_v4/catalog.py`, `core/glossary_v4/units.py`, `core/story_packet.py`, `core/story_worker.py`, `core/story_kyouka.py`, `core/story_workflow.py`, `core/story_dashboard.py`.

---

## 2. Surgical Line-by-Line Specifications & Existing-Test Guardrails

### A1. `core/story_apply.py` (Seg 1 — `F-01`/`BUG-01` P1/BLOCK, `BLK-01` BLOCK, `F-02` P2)
1. **Valid receipt states (`_receipt_destination`, `:149-168`):**
   - Extend allowed states to `("pending", "installed", "undone", "blocked", "undo_pending")`.
   - **Existing-test guardrail (`F-02`):** Legacy 3-key receipts `{"sha", "file", "state"}` MUST remain accepted by `_receipt_destination()` even when callers pass `expected_run` / `expected_source_sha` (existing `test_receipt_provenance_hash_leaf_reparse_and_legacy_compatibility` asserts this). Keep strict equality checks whenever `"sid"`/`"source_sha"` or `"run"` ARE present, AND add an opt-in keyword `require_provenance: bool = False` so callers that know a run is `v1.5.6+` can enforce mandatory provenance when desired without breaking legacy undo.
2. **Two-phase crash-safe `undo()` (`:230-246`):**
   - Flow inside `undo(sid, output, journal, *, expected_run=None, expected_source_sha=None)`:
     1. Reconcile via `reconcile_pending_receipt(..., for_undo=True)`. If status in `("missing", "cleared_unpublished")`: return cleanly. If `"conflict_blocked"`: raise `ValueError("ownership uncertain, missing or edited")`.
     2. Read verified `receipt = read(assert_no_reparse_in_path(journal, must_exist=True))` and `dest = owned_output(sid, output, receipt, expected_run=expected_run, expected_source_sha=expected_source_sha)`.
     3. **Write transitional intent BEFORE unlink:** `save(journal, receipt | {"state": "undo_pending"})` (atomic fsynced write via `story_worker.save`).
     4. `dest.unlink()`, `fsync_directory_best_effort(dest.parent)`, then `save(journal, receipt | {"state": "undone"})`.
3. **Inspect & Reconcile recovery matrix (`_inspect`, `:173-204`; `reconcile_pending_receipt`, `:210-223`):**
   - `state == "undo_pending"`:
     - `os.lstat(dest)` raises `FileNotFoundError` -> return `"recoverable_clear", dest, "interrupted undo after unlink", receipt`.
     - `dest` exists and `_matches_output(dest, receipt)` -> return `"recoverable_undo", dest, "interrupted undo before unlink", receipt`.
     - `dest` exists and does NOT match -> return `"conflict_blocked", dest, "undo_pending receipt conflicts with destination", receipt`.
   - `state == "blocked"`:
     - `os.lstat(dest)` raises `FileNotFoundError` -> return `"recoverable_clear", dest, "collision cleared", receipt` (unblocks `BLK-01` once user deletes colliding file!).
     - `dest` still exists -> keep `"conflict_blocked", dest, "publish collision blocked", receipt` (preserves `test_publish_collision_blocks_equal_byte_adoption`!).
   - In `reconcile_pending_receipt(..., for_undo=False)`:
     - `"recoverable_promote"` -> `save(journal, receipt | {"state": "installed"})`, return `"promoted", dest`.
     - `"recoverable_clear"` -> `save(journal, receipt | {"state": "undone"})`, return `"cleared_unpublished", dest`.
     - `"recoverable_undo"`:
       - If `for_undo=True`: `dest.unlink()`, `fsync_directory_best_effort(dest.parent)`, `save(journal, receipt | {"state": "undone"})`, return `"cleared_unpublished", dest`.
       - If `for_undo=False` (called by `apply()`): `save(journal, receipt | {"state": "installed"})`, return `"promoted", dest` (output still matches verified receipt!).
   - In `story_workflow.py:_RECEIPT_ALERTS`: include `"recoverable_undo"` alongside `"recoverable_clear"`, `"recoverable_promote"`, `"conflict_blocked"`, and in `_undo_latest()` include `"undo_pending"` alongside `("installed", "pending")` so an interrupted undo remains discoverable by Option 3!

### A2. `core/glossary_v4/catalog.py`, `units.py`, & `core/story_packet.py` (Seg 1 — `F-03`, `BUG-02`, `BUG-05`, `BUG-06`)
1. **`core/glossary_v4/catalog.py` (`F-03`, `:92-104`):**
   - Add pure-stdlib `_reject_reparse_ancestors(path: Path) -> Path` (zero dependency on `core.story_files`!):
     - Compute `raw = Path(os.path.abspath(str(path)))` (NEVER call `.resolve()` before walking!).
     - Walk every prefix from `raw.anchor` down to `raw` (skipping bare drive root `C:\` / `/` if `lstat` on root has OS quirks, checking all child components): `st = os.lstat(cur)`; reject if `stat.S_ISLNK(st.st_mode)` or `(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))` -> raise `ValueError(f"Symlink or reparse point rejected: {cur}")`.
   - Call `_reject_reparse_ancestors(root)` at the top of `_load(root)` AND verify each leaf JSON file passes `not os.path.islink` / `S_ISREG`.
2. **`core/glossary_v4/units.py` (`BUG-02`, `BUG-06`, `:115, 132-135`):**
   - Import `_reject_reparse_ancestors` from `.catalog` and call it on `Path(db)` before `Path(db).resolve().as_uri()`.
   - Before executing `SELECT ... FROM unit_data LEFT JOIN unit_profile`, query `SELECT name FROM sqlite_master WHERE type='table' AND name IN ('unit_data', 'unit_profile')`. If either table is missing, raise `ValueError(f"Master DB missing required table(s): {', '.join(sorted(missing))}")`.
3. **`core/story_packet.py` (`BUG-05`, `:78, 83`):**
   - Import `unicodedata` and normalize `text_norm = unicodedata.normalize("NFKC", args[0].strip())` before `re.fullmatch(r"[+-]?\d+", text_norm)` on META (`cmd 0/1/32`) and `cmd 11`/`100` numeric guards.

### A3. `core/story_worker.py` (Seg 2 — MUST Stay 100% Standalone Pure Stdlib, Zero `core.*` Imports!)
1. **Unify `@@` unescaping (`S2-01` / `F1`, P1/P2, `:89-93`):**
   - Delete the `unescape_body` parameter from `_parse_slots(rows)`.
   - In BOTH `parse_block_reply()` and `parse_direct_block_reply()`, after rejecting single leading `@` (`body.startswith("@") and not body.startswith("@@")`), unescape ONLY the leading escape pair: `value = body[1:] if body.startswith("@@") else body`. Mid-line `foo@@bar` stays `foo@@bar`; `@@@@` becomes `@@@` consistently across `@batch` and `@v4`!
2. **Unify `@hold` validation (`S2-06`, P2, `:67-73`):**
   - Call `_check_hold(key, reason)` on every hold item inside `parse_block_reply()` as well as `parse_direct_block_reply()`.
3. **Python `< 3.12` compatibility (`B1`, `:49`):**
   - Replace `path.is_junction()` with `getattr(path, "is_junction", lambda: False)()`.
4. **Re-validate cached checkpoint values (`S2-02`, P2, `:555-592`):**
   - Inside `run_worker()`, when loading an existing matching-job `.ckpt_<sid>.json`:
     - Validate every `k, reason` in `held.items()` via `_check_hold(k, reason)` (raise `ValueError(f"{sid}: invalid checkpoint")` if corrupt).
     - Validate every `k, val` in `list(saved.items())` via `_preview(packet, lines[k], val)`: if `_preview()` raises `ValueError as exc`, move `k` out of `saved` into `isolated[k] = {"reason": f"invalid cached value: {exc}", "candidate": str(val)[:500]}` and persist the cleaned checkpoint before proceeding! Never emit an unvalidated `results/<sid>.json` with `Ready for collection`!
     - Also run `_collapse(lines, saved)` on cached `saved` before emitting a recovered `results/<sid>.json` (keeping cross-window collapse enforced on resume).
5. **Multi-episode replay idempotency (`F3`, P2, `:574-575, 600-604`):**
   - Collect `seen_receipts = set()` of `(st_last.get("batch"), st_last.get("sha"))` for every episode whose `state.get("last")` is a dict with `batch != "seed"`.
   - When `payload is not None`, if `(receipt["batch"], receipt["sha"]) in seen_receipts`, emit `("ok", {"replay": True})` and continue to print the current window / final status — even if a later episode in the same job already advanced `last`!
6. **Precision tuning for `WIRE_ECHO`, `JUNK`, & validator gaps (`S2-04`, `S2-05`, `B2`):**
   - **`WIRE_ECHO` (`:222-225`):**
     - Replace broad `"speakers"` / mid-sentence `@end` with:
       ```python
       WIRE_ECHO = re.compile(
           r'(?:^|\s)@(?:batch\s+[0-9a-f]{8}\b|hold\s+[1-9][0-9]*\b|end[ \t]*$)'
           r'|\{\s*"(?:batch"\s*:|version"\s*:\s*4\b)'
           r'|"(?:arc_overview|term_rules|unconfirmed|suffixes)"'
           r'|"speakers"\s*:'
           r'|\[\s*"(?:batch|rule)"\s*,'
       )
       ```
     - **Contract check:** STILL catches all existing tests (`"@batch deadbeef"`, `'{"version":4,"lines":{}}'`, `'"arc_overview"'`, `" @end"`), while stopping false positives on `'The "speakers" are important.'` and `'Hello @end marker.'`!
   - **`JUNK` (`:15`):**
     - Split standalone placeholders (`TODO|TBD|FIXME|N/A|xxx|test translation|untranslated|lorem ipsum`) from narrative English words (`dummy|placeholder`) so `"She set down the dummy mannequin."` passes while standalone `"TODO"`, `"dummy"`, `"placeholder"`, `"[TODO]"`, `"TL note: ..."` still fail!
   - **Invisible format chars & short-JP punctuation-only (`S2-05`):**
     - In `_validate_value()`: reject `"\ufeff"`, `"\u200b"` (and `"\u200c"`, `"\u200d"` unless present in `src`) with `ValueError("unexpected invisible format character")`.
     - In `check_line(src, dst)`: if `src` contains >= 1 kana/kanji (`re.search(r"[ぁ-んァ-ヶ一-龥]", src)`) and `dst` stripped of tags/masks contains ZERO ASCII letters/digits (`not re.search(r"[A-Za-z0-9]", plain_dst)`), return `"empty translation"` even when `len(jp_chars) <= 2` (so `はい。` -> `...` or `!` is caught, while pure-punctuation sources like `……！` -> `...!` remain valid!).

### A4. `core/story_kyouka.py` (Seg 3 — P1 `KeyError`, P2 Integrity & NUL)
1. `update_master_db()` (`:377`): `truth = data.get("truth_version")` (never `data["truth_version"]`).
2. `sync_story_bundles()` (`:317-365`): if any `row` has `checks["passed"] is False`, append `f"{name}: integrity check failed"` to `errors` and set `complete = False` so `report.status` becomes `"partial"` or `"error"`, never `"ok"`.
3. `_bundle_chunks()` (`:296`): add `or "\x00" in name` to the rejection condition.

### A5. `core/story_workflow.py` (Seg 3, 4, 5 — Critical Data Safety, Resilience & UX)
1. **Cache & Config Hardening (Seg 3):**
   - `_load_kyouka_inventory()` (`:985`): change `raise TypeError(...)` -> `raise ValueError("Invalid Kyouka inventory family")`.
   - `sync_cdn()` (`:1403-1412`): replace `if not (cdn / "manifests").is_dir():` with a helper `_has_disk_manifest(cdn, family)` that tries `_latest_manifest(cdn, family)` (catching `ValueError`) — persist first-discovery baseline for any family lacking a usable on-disk manifest (fixes empty `manifests/` dir `S3-02`!).
   - `_read_zip()` (`:1191, 1214`): catch `zipfile.BadZipFile` around BOTH `zipfile.ZipFile(checked(path))` open AND `archive.read(item)` and raise `ValueError("corrupt ZIP archive") from exc`.
   - `_sync_ids()` (`:1051`): normalize iterable tokens with `[str(t).strip().lower() for t in ids]`.
   - `resolve_workflow_paths()` (`:375`): `Path(text).expanduser().absolute()` (fixes `~` inconsistency).
   - `save_workflow_config()` (`:206`): guard lone surrogates in unrelated keys: encode with `ensure_ascii=False`; on `UnicodeEncodeError`, fall back to `json.dumps(data, indent=2, ensure_ascii=True) + "\n"`.
2. **CRITICAL — Non-Destructive `cancel` (`F1`, P1, `:2543-2548`):**
   - In `Library.remove()`:
     ```python
     if action == "cancel":
         record["active"] = False
         self.persist(record)
         return 0
     ```
   - NEVER fall through to delete collected replies/checkpoints on `cancel` for batched runs! Deletion stays exclusively in `action == "clear"`. *(Check `test_cancel_and_clear_remove_returns_from_all_hybrid_batches` — it calls `cancel`, asserts `active == False`, then calls `clear` and asserts files deleted. Keeping `cancel` non-destructive and `clear` deleting files matches that test 100%!)*
3. **`_publish_dispatch()` Safety & Backup Pruning (`S4-04`, Seg 3 P2, `:1152-1173`):**
   - Only rename `dest -> backup` when `staged.exists()` (if `staged` is absent, leave `dest` untouched!).
   - After `yield` succeeds cleanly, prune `jobs/<run>/previous-*` directories keeping only the newest 2 by `mtime_ns` (`shutil.rmtree(..., ignore_errors=True)`). Also prune `previous-*` inside `remove(run, "clear", ...)`.
4. **Cross-Lane Hybrid Precedence & Resilient `_web_results()` (`S4-03`, `F2`, `F3`, `F4`, `:1984-1988, 2395-2411`):**
   - In `_web_results()`: evaluate `new` (worker branch) and `old` (`main`) inside **separate** `try/except (OSError, ValueError)` blocks!
     - If worker branch succeeds (`new is not None`) and legacy `main` failed: yield `new` cleanly (do NOT block on corrupt legacy `main`!).
     - If both succeed: compare via `not _same_reply(old, new)` (NOT raw bytes `old != new`!) before invoking `_web_preference()`.
     - Populate `blocked[names[name]]` ONLY when no valid Web blob could be obtained (or on genuine diverged conflict).
   - In `_apply_prepared()` (`:1984-1988`): move or guard the `if blocked and sid in blocked:` check with `and not path.exists()` (and if `path.exists()` later fails review, surface `blocked[sid]` as the reason) — so a bad Web duplicate NEVER vetoes an independently validated local Agent or Hybrid ZIP reply!
5. **Two-Phase Durable Web Publish Intent (`S4-01` / `F5`, `:2284-2295, 2339-2360`):**
   - Inside `_publish_packets(record, packets)`: before calling `_publish_web()`, persist `published | {"web_publish_state": "pending"}` via `self.persist(...)`. Then run `_publish_web(...)`.
   - If `_publish_web()` raises, restore `record` via `self.persist(record)` and re-raise.
   - If `_publish_web()` succeeds, return `published | {"web_publish_state": "published"}` (caller persists final state; even if final persist fails with disk-full, `exchange` and per-batch `web_prefix`/`web_branch` are already durably on disk so `collect()` can still discover worker results!).
6. **Explicit Web Retry Warning (`S4-02` / `F7`, `:2199`):**
   - In `retry_isolated(..., via="web")`, if any chosen episode has non-empty `preserved_lines`, print:
     `"Warning: Web retry does not pre-seed preserved partial lines; the Web worker will translate these episodes from scratch."`
7. **Prompt & `AGENTS.md` Harmony (`S5-01`, `S5-06`, `B1`, `:655-735`):**
   - `render_agents_md(run, family, *, via="agent")`:
     - If `via == "web"`: emit Web-only rules + `DIRECT` (NO `worker.py` loop!).
     - Replace `"Leave packets, worker and checkpoints untouched."` with `"Do not manually edit or delete packets, worker.py, or checkpoints; worker.py manages checkpoints automatically (include results/.ckpt_<id>.json in a ZIP return only when PROMPT.txt explicitly requests it for isolated episodes)."`
     - Reword `"No scripts, helpers..."` -> `"No new scripts or helpers (run only the provided worker.py in worker mode)."` and `"Work silently between batches; report only final counts or blockers."`
   - Add `(240 printable chars max)` to `AGENT`'s `@hold` description.
   - In `_web_prompt()`: change `"in ONE push_files call"` -> `"in ONE push_files call (or equivalent single-commit push to branch {branch})"` so Web AI runtimes without an exact `push_files` tool name still have unambiguous instructions.
8. **CLI Strict Allowlist & Launcher UX (`S5-02..04`, `F1/F2`, `B2..B10`):**
   - In `main()`:
     - Reject `args.via is not None` when `args.action not in ("new", "resume", "retry-isolated")`.
     - Reject `args.zip is not None` when `args.action not in ("collect", "apply")`.
     - Reject `args.run is not None` when `args.action == "new"`.
   - In `_settings()`:
     - If `action == "wrap"` and `sources` (or CLI `args.word_wrap`) indicates a CLI override, print `"CLI --word-wrap overrides saved settings for this session; restart without --word-wrap to use the saved value."` before/instead of silently toggling.
     - In `action == "tokens"`: wrap `int(value)` + `validate_batch_tokens` per key in `try/except ValueError as exc: print(f"Invalid {label}: {exc}")` and save all valid keys instead of discarding earlier valid edits!
   - In `_choose_dispatch()`: wrap `int(...)` with clear `ValueError("Enter a token budget (4000..500000) or #N episodes (1..500)")`; when `via == "hybrid"` and not `lib.paths.web_repo_dir`, print `"Note: web_repo_dir is not configured — Hybrid batches will stay local (Agent + ZIP). Configure Web checkout in 5. Settings to enable Web publishing."`
   - Normalize confirmations in `_collect_now()` (`:2684`) and `_start()` (`:2734`) to `in ("y", "yes")`.
   - Print `"Invalid command. Enter 1, 2, 3, 4, 5, 6, S, or 0."` on unknown non-empty input at top-level `Story >` AND `"Unknown option."` on unknown non-empty input in post-handoff `_menu()`.
   - Fix launcher error-retry `S` (`:2900`): `lib = lib or Library(paths, wrap, family, launch=not args.no_open)`.
   - Harden `_undo_latest()` (`:2745-2747`): `for sid in record.get("bindings", {}):` and `if not re.fullmatch(lib.family.pattern, sid): print("Skipping invalid receipt ID:", sid); continue`.

### A6. `core/story_dashboard.py` (Seg 5 — `S5-05`/`F4`, `F3`, `F5`, `F6`)
1. `copy_to_clipboard()` (`:14`): change `text.encode("utf-16-le")` -> `text.encode("utf-16")` (includes `FF FE` BOM for Windows `clip.exe` CJK safety).
2. In `_PAGE` JS:
   - `const sentKey = data.run ? "misora_sent_" + data.run : null;` — skip `localStorage.getItem`/`setItem` if `!sentKey`.
   - Move `if(group===controls && mark)mark();` INSIDE `try { await navigator.clipboard.writeText(text); if(group===controls && mark)mark(); feedback.textContent="Copied"; }` (never mark Dispatched when clipboard copy rejects!).
   - Fix `totals` & `done`: `const totals = (b.counts && b.counts.Installed != null) ? b.counts : (perBatch.get(b.id) || {});` and `done: Number(b.count) > 0 && Number(totals.Installed) === Number(b.count)`.
