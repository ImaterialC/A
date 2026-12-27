# Implementation Plan — `v1.6.0` Batch C: Backend Security, XUAT Cleanup, MTL, ATLAS, Search, Logger & Support (Segments 8 & 10)

- **Branch / Worktree:** Continue on existing `release/v160-audit-remediation` (`D:\Misora-Editor-v160`) immediately on top of Batch B's local checkpoint commit.
- **Testing Mode:** **NO test authoring, NO full test run, NO push, NO N-4 index regen in this batch.** Run ONLY BOM-safe UTF-8-SIG compile on touched files + fresh-process Rule 22 check, then create **1 local checkpoint commit** (`fix(v1.6.0): batch C — Backend security, XUAT cleanup, MTL, ATLAS, search & logger`).

---

## 1. Exact File Scope (10 Files Only)

1. `core/xuat_cleanup.py`
2. `core/mtl_engine.py`
3. `core/ngui_tags.py` *(strict marker validation helper for `MTLEngine`)*
4. `core/mtl_plugins/atlas_supervisor.py`
5. `core/search_engine.py`
6. `core/ai_prompt_presets.py`
7. `core/logger.py`
8. `core/win_clipboard.py`
9. `core/boot_guard.py`
10. `tools/generate_symbol_index.py` & `misora_console.bat`

*(DO NOT touch `core/xunity_sync.py` `escape_xuat_value` / `core/xuat_index.py` `unescape_xuat_value` — Qwen Seg 8 P1-1 was a confirmed false positive; `MAP-063` parity is intentional and verified!)*

---

## 2. Detailed Line-Level Changes & Invariants

### C1. XUAT Cleanup Security & Fidelity (`Seg 8` — `core/xuat_cleanup.py`)
- **CRITICAL — Parent-directory symlink TOCTOU guard (`S8-XUAT-001` / `SEG8-01`, P1, `:704-738, 945-967, 1065-1097`):**
  - Before reading the source file at preflight (`:945-967`) AND again immediately before replacement (`:1065-1097` and inside `_atomic_write_verified_bytes()`), call `assert_no_reparse_in_path(abs_path, must_exist=True)` (from `.story_files`) AND verify that `abs_path.resolve(strict=True)` stays inside one of the validated XUAT roots passed to `execute_cleanup()`!
  - On POSIX, open the parent directory with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW` (via `os.open`) and verify `os.path.samestat(os.fstat(dir_fd), os.lstat(target_path.parent))` and `os.lstat(target_path)` is a regular non-symlink file before writing/replacing (or perform `dir_fd`-anchored `os.replace(tmp_name, target_name, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)` on POSIX!). On Windows, re-verify `assert_no_reparse_in_path` + `resolve().is_relative_to(root)` + `st_ino`/`st_dev` immediately prior to `os.replace()`.
- **Preserve per-line EOLs in per-source archive (`P2-7`, `:394` area):**
  - Archive original `(line, eol)` pairs verbatim instead of joining bare bodies with single `src_nl` so mixed-EOL files preserve exact line endings in `.xuat.old` archives.

### C2. Generic MTL Tag Marker Integrity (`Seg 8` — `core/mtl_engine.py`, `core/ngui_tags.py`)
- **CRITICAL — Fail closed on missing, duplicated, or reordered markers (`S8-MTL-001`, P1, `mtl_engine.py:399-403`, `ngui_tags.py:158-167`):**
  - Add an opt-in strict check method or parameter `TagMasker.unmask(text, tag_map, *, strict: bool = False)` (default `False` so any legacy unit test calling `TagMasker.unmask` directly stays backward-compatible unless testing strict mode, OR raise a typed error inside `MTLEngine.translate()`):
    - Verify every expected marker ID in `tag_map` appears **exact count == 1** in the provider output (and reject any unexpected/extra marker IDs or corrupted marker counts).
    - Note on ordering: natural JP→EN translation CAN legitimately reorder two independent tags in a sentence (e.g. `[color=red]A[/color]` vs `[b]B[/b]` swapped by English word order), OR pair tags `[b]...[/b]` must stay balanced! Therefore:
      - ALWAYS reject **missing** markers (`count == 0`) or **duplicated** markers (`count > 1`)!
      - Reject inverted open/close tag pairs (e.g. `[/b]` appearing before `[b]`, or `[/color]` before `[color=...]`)!
      - On failure inside `MTLEngine.translate()` (`protect_tags=True`), raise `MTLError("Provider output lost, duplicated, or broke protected NGUI tag markers")` instead of silently returning mangled markup!

### C3. ATLAS Supervisor Concurrency Hardening (`Seg 8` — `core/mtl_plugins/atlas_supervisor.py`)
- **Port MeCab's proven thread-safe teardown (`S8-ATLAS-001` / `P2-3`, `P2-4`, `P2-5`, P2, `:400-413, 594-610, 722-729, 920-931`):**
  - Add `self._close_lock = threading.Lock()` on `_WorkerHandle` so `_closed` check-and-set inside `terminate()` is strictly atomic (`with self._close_lock: if self._closed: return; self._closed = True`).
  - Add `proc_lock = threading.Lock()` around `proc_ref` / `job_ref` snapshot-and-clear inside the Win32 `_kill()` closure so `TerminateProcess` and `CloseHandle` execute at most once.
  - Adopt MeCab's reader-owned stream closure pattern: let `_read_stdout_loop` / `_read_stderr_loop` close their own stream in `finally` (avoiding cross-thread `BufferedReader.close()` while blocked in `readline`), while `terminate()` kills the process and closes `stdin`.
  - Pass `65536` (`PIPE_BUFFER_SIZE`) instead of `0` to `CreatePipe` on Windows so full 64 KiB requests don't stall on tiny default pipe buffers.

### C4. Search Unicode & ReDoS + URL Wildcard Hardening (`Seg 8` — `core/search_engine.py`, `core/mtl_engine.py`, `core/ai_prompt_presets.py`)
- **Unicode combining-mark parity (`SEG8-02`, P2, `core/search_engine.py:37-40, 612-629`):**
  - Replace the narrow hardcoded combining-mark range in `_norm_search_with_spans()` with Unicode category `unicodedata.category(ch).startswith("M")` (plus halfwidth dakuten `U+FF9E`/`U+FF9F`) attached to the preceding base character so Arabic/Indic/Latin/Kana combining clusters match `norm_search()` consistently!
- **Regex ReDoS mitigation (`P2-2` / `BLOCK-1`, P2, `core/search_engine.py`):**
  - Add a bounded per-line input length guard for user regex searches (e.g., reject or cap pathological patterns / guard against `> 65536` char single-line regex match stalls) and reject unanchored-prefix + quantified-alternation + required-suffix traps where feasible without breaking valid user regexes in `test_s9a_search_unicode.py`!
- **Drop `*.localhost` wildcard in HTTP loopback guards (`BLOCK-2`, `core/mtl_engine.py:154`, `core/ai_prompt_presets.py`):**
  - Accept only exact `"localhost"` or numeric loopback literals (`127.0.0.1`, `[::1]`) for plaintext HTTP — remove `.endswith(".localhost")` / `labels[-1] == "localhost"` so `http://evil.localhost` cannot carry plaintext credentials.

### C5. Logger Freeze & Clear Race + Support Utilities (`Seg 10` — `core/logger.py`, `core/win_clipboard.py`, `core/boot_guard.py`, `tools/generate_symbol_index.py`, `misora_console.bat`)
- **CRITICAL — `core/logger.py` (`BL-01` P1, `B-02` P2, `S10-01` P2):**
  - Move `print(entry.format_line(), file=sys.stdout, flush=True)` (`:253`) **OUTSIDE** `with self._lock:` (build `line = entry.format_line()` under lock or from the immutable `entry`, release `self._lock`, then print!). Eliminates the full-app freeze under Windows QuickEdit!
  - In `_write_entry_to_file()` (`:282, 289`): acquire `self._lock` when setting `self.log_to_file = False` and appending/trimming `warn_entry` into `self._history`.
  - Make `flush(timeout=1.0) -> bool` return `True` ONLY if the queue actually drained before timeout, `False` on timeout! Update `clear_log_file()` (`:333-339`) to return `False` without truncating if `not self.flush()` (so stale pre-clear records never reappear after a reported success!).
- **`core/win_clipboard.py` (`B-08`, `BL-02`, P2):**
  - In `win32_clipboard_get()`: when `IsClipboardFormatAvailable(CF_UNICODETEXT)` is false, if `IsClipboardFormatAvailable(CF_TEXT)` (`1`) is true, return `None` (so callers fall back to Tk's `CF_TEXT` conversion instead of pasting empty `""`!).
  - Cap total wall-clock wait inside `win32_clipboard_set()` / `win32_clipboard_get()` retry loops to `<= 0.5s` (`time.monotonic()` deadline) while keeping `retries` signature backward-compatible (prevents 3.2s UI stalls).
- **`core/boot_guard.py` (`B-09`, P3):**
  - Add `faulthandler.enable(file=...)` when a writable crash log stream is opened, and fall back to `%LOCALAPPDATA%\Misora\misora_crash.log` (or `tempfile.gettempdir()`) when the app directory is read-only.
- **`misora_console.bat` (`BL-04`, P2):**
  - Add `set "PYTHONUTF8=1"` and `set "PYTHONIOENCODING=utf-8"` before invoking Python so redirected console logs never silently drop Japanese lines.
- **`tools/generate_symbol_index.py` (`B-07`, P2):**
  - Decode tracked `.py` files with `"utf-8-sig"` (`:121`) matching CI Step A's BOM policy.
  - Strip surrounding quotes on Git porcelain output (`:63`) before checking `.endswith(".py")`.
  - *(Note on `INDEXED_PATHSPECS`: keep `:(glob)core/*.py` unchanged if any existing test asserts exact file count 85; check `tests/` first — only widen to `core/**/*.py` if no test pins `85`!)*

---

## 3. End-of-Batch Check (Fast Only — No Full Tests Yet)
1. BOM-safe UTF-8-SIG in-memory compile on all modified `.py` files (`py -3.12 -B -W error::SyntaxWarning`).
2. Fresh-process Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`).
3. Verify `0` new `.pyc` files and create local checkpoint commit: `git commit -m "fix(v1.6.0): batch C — Backend security, XUAT cleanup, MTL, ATLAS, search & logger"` (DO NOT push).
