# Repository Mode v2.2.1 — Opt-In `README.md` / `AGENTS.md` Banner Injection (Proposal P7) Implementation Report

- **Branch:** `feat/repo-mode-v2.2.1-doc-banner`
- **Base Commit:** `origin/main` @ `bfab443863040d58fa8fca22f846e3c2cf9c3149` (`v4.0.60`)
- **Commit SHA:** `f6c805c0df70a4b8aa561fe4a797f3094de05b1b`
- **Issue Reference:** `Part of #68` (Revised brief incorporating B1–B5, S1–S3, and parser/FS hardening)
- **Push Status:** Pushed to `origin/feat/repo-mode-v2.2.1-doc-banner` (not merged; ready for PR #2 and Lead Gemini audit)

---

## Summary of Implemented Invariants

1. **Dedicated Stdlib Module (`src/riri_splitter/repo_doc_banner.py`):**
   - Exact-case `os.scandir` matching on root `README.md` and `AGENTS.md` only (`skipped: case_variant (<name>)`, `skipped: symlink`, never auto-creates missing docs).
   - `O_NOFOLLOW` + `fstat` identity verification, `st_nlink <= 1`, non-readonly (`FILE_ATTRIBUTE_READONLY` / `S_IWUSR` + `W_OK`), `<= 2 MiB`, strict UTF-8.
   - CommonMark `(fence_char, fence_len)` + 4-space/tab indented-code awareness, full-line anchored marker matching (`^ {0,3}<!--\s*RIRI:SLICE_BANNER`), strict YAML frontmatter detection (no Setext/HR false positives), and byte-exact invertibility across all 5 boundary files (`b""`, single-line without trailing LF, user leading blank lines, frontmatter-only without trailing LF, EOF-relocated banner).
   - Draft 3 Split Style templates linking ONLY to `<handoff_rel>/00_MAP.md` with LF-normalized `sha256=<12hex>`, rejecting `--` and `..` in `handoff_rel`, and failing closed (exit `3`) on legacy `<!-- RIRI:SLICE_BANNER -->`, cross-handoff banners, duplicates, or Path B edits/formatter wraps.
   - Hardened atomic replacement (`mkstemp` `.riri-doc-banner-*.tmp`, `os.fchmod`/`os.chmod`, `fsync`, `st_ino != 0` + pre-write raw SHA-256 TOCTOU guard, wrapped in `_retry_operation()`).

2. **B1 — Inventory Exclusion & `C1` Freshness (`repo_inventory.py`, `repo_handoff.py`):**
   - Actively managed root docs (scheduled for injection or deselection strip) are excluded from `selected_files` with category `doc_banner_managed` so `verify --check-stale` passes immediately after publish and 298->302-line refreshes never hit split-threshold deadlocks.
   - `_probe_git_dirty()` runs before banner injection; `00_MAP.md` discloses `Injected docs:` and appends `":(exclude)..."` to the `C1` `git diff` self-check for actually-injected docs.

3. **B2 + S2 — Fail-Closed Clean Order & Ledger Protection (`repo_ledger.py`, `repo_handoff.py`):**
   - `doc_injections` stored separately from `owned_artifacts` (absent from `list_owned_paths_for_repo()`), with `0o700` `<ledger_dir>/backups/` and `0o600` `.bak` snapshots.
   - Clean pre-flights ALL targets under locks -> persists `pending_clean = True` -> removes/recycles `ai-code-slices/` + `AI_CODE_SLICES.md` FIRST (resetting `pending_clean = False` if Recycle Bin fails before removing anything; NEVER moving `README.md`/`AGENTS.md` to Recycle Bin) -> strips verified docs in-place SECOND (updating `ledger["doc_injections"]` BEFORE unlinking each `.bak`) -> deletes ledger LAST.
   - `inspect_handoff_against_ledger()` never returns `"absent"` while `entry.get("doc_injections")` is non-empty.

4. **B3 + S3 — Roll-Forward-After-Swap Recovery (`repo_publish.py`):**
   - `reclaim_v2_orphans()` sweeps stale `.riri-doc-banner-*.tmp` files; rolls back + unlinks aborted first-run `.bak` when `not (new_dir_live and new_ptr_live)`; ALWAYS rolls forward remaining pending doc injects/strips (guarded by pre-action SHA-256) when `new_dir_live and new_ptr_live`.
   - Holds exact pre-run in-memory bytes (`<= 2 MiB`) for `previous_root_pointer` and mutated docs for clean in-process unwind on exception.
   - Preserves existing `.bak` + first `original_sha256` only when `previous_entry["doc_injections"]` actively matches it; fails closed (exit `3`) on Machine B Full-Integrity refresh over an existing banner.

5. **B4 — Machine B Clean & `CleanPlan` (`engine.py`, `repo_handoff.py`, `gui.py`):**
   - Added validated optional `"restore_in_place"` to `CleanPlan`, `parse_clean_protocol_line()`, `format_clean_confirmation_text()` (`"Restore (strip Riri banner in-place):"`), and `_show_clean_preview()`.
   - Machine B absent-handoff and Full-Integrity Clean scan `detect_self_verifying_banners()` strictly filtered by `handoff == requested_handoff_rel` (sibling isolation).

6. **B5 + S1 — Single Typed `RepoDecision` Confirmation (`engine.py`, `gui.py`, `profiles.py`):**
   - Profile field `repo_inject_doc_banner` (`"off" | "readme" | "agents" | "both"`, default `"off"`, reset to `"off"` in `6 · Default`).
   - CLI `--inject-doc-banner {off,readme,agents,both}` and `--yes` both added to `repo_only_flags` (exit `2` outside `--repo-mode`); `--dry-run` Estimate never prompts or writes `.bak`; `--yes` is strictly isolated from `--confirm-broad-run`, `--include-untracked`, `--recover-orphans`, and `--on-collision=sibling`.
   - Doc preflight runs in `_repo_mode_preflight()` after all other gates (covering injection + deselection); non-TTY emits `RepoDecision(reason="requires_doc_banner_confirmation", retry_flag="--yes", ...)` and exits `3`, routed through GUI `_handle_repo_split_refusal()` with zero `repo_doc_banner` imports in `gui.py`.
   - Reconciled `check_repo_doc_banners()` reminder copy and Draft 3 clipboard snippets in `gui.py`.

---

## Changed Files (`git diff --name-only origin/main...HEAD`)

All 13 files are strictly within Issue #68 Section 4's allowlist (zero forbidden files touched, zero third-party dependencies):
- `README.md`
- `docs/technical/SPECIFICATION.md`
- `docs/user/GETTING_STARTED.md`
- `src/riri_splitter/engine.py`
- `src/riri_splitter/gui.py`
- `src/riri_splitter/profiles.py`
- `src/riri_splitter/repo_doc_banner.py` *(new)*
- `src/riri_splitter/repo_handoff.py`
- `src/riri_splitter/repo_inventory.py`
- `src/riri_splitter/repo_ledger.py`
- `src/riri_splitter/repo_publish.py`
- `tests/test_repo_doc_banner.py` *(new)*
- `tests/test_startup_filesystem_safety.py`

---

## Verification Results

- `PYTHONPATH=src py -3 -m compileall -q src/riri_splitter tests`: **PASS (exit 0)**
- `PYTHONPATH=src py -3 -m unittest discover -s tests -v`: **PASS — Ran 478 tests in 155.949s — OK (skipped=38)** (POSIX/symlink-privilege-specific skips on Windows; 0 failures, 0 errors).
