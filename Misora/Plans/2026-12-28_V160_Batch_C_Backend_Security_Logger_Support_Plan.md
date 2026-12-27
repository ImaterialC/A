# Tempered Execution Plan — `v1.6.0` Batch C: Backend Security, XUAT Cleanup, MTL, ATLAS, Search, Logger & Support (Segments 8 & 10)

- **Status:** TEMPERED & EXECUTION-READY (v2 — Incorporates Full Qwen Seg 10 Audit + `MAP-063` Protection)
- **Branch / Worktree:** Continue on `release/v160-audit-remediation` (`D:\Misora-Editor-v160`) right on top of Batch B's local checkpoint commit.
- **Batch Rules:** Production fixes ONLY. NO test authoring, NO full test run, NO `__init__.py` bump, NO `Audit_2026-12-27/` deletion, NO N-4 regen, NO push. End with BOM-safe compile + fresh-process Rule 22 + 1 local checkpoint commit `fix(v1.6.0): batch C — Backend security, XUAT cleanup, MTL, ATLAS, search & logger`.

---

## 1. Exact File Scope (11 Files)
`core/xuat_cleanup.py`, `core/mtl_engine.py`, `core/ngui_tags.py`, `core/mtl_plugins/atlas_supervisor.py`, `core/search_engine.py`, `core/ai_prompt_presets.py`, `core/logger.py`, `core/win_clipboard.py`, `core/boot_guard.py`, `tools/generate_symbol_index.py`, `misora_console.bat`.

**DO NOT TOUCH:** `core/xunity_sync.py` or `core/xuat_index.py` (`MAP-063` backslash parity is verified intentional and passing).

---

## 2. Surgical Line-by-Line Specifications & Existing-Test Guardrails

### C1. XUAT Cleanup Security & Archive Fidelity (`Seg 8` — `core/xuat_cleanup.py`)
1. **CRITICAL — Close parent-symlink TOCTOU (`S8-XUAT-001` / `SEG8-01`, P1, `:704-738, 945-967, 1065-1097`):**
   - Pass validated `allowed_roots` (normalized absolute paths from `execute_cleanup` / preflight roots) into both preflight reads AND `_atomic_write_verified_bytes()`.
   - Before reading at preflight (`:945-967`), verify `assert_no_reparse_in_path(abs_src, must_exist=True)` AND `abs_src.resolve(strict=True).is_relative_to(root_resolved)` for at least one allowed root.
   - Inside `_atomic_write_verified_bytes()` (`:704-738`) and commit verification (`:1065-1097`):
     - Re-run `assert_no_reparse_in_path(abs_src, must_exist=True)` and root-containment check right before staging AND right before replace.
     - On POSIX (`hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW")`): open `dir_fd = os.open(abs_src.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)`, verify `os.path.samestat(os.fstat(dir_fd), os.lstat(abs_src.parent))`, verify `os.lstat(abs_src.name, dir_fd=dir_fd)` is a regular non-symlink file, create/fsync the temp file inside `dir_fd` (`os.open(..., dir_fd=dir_fd)`), and perform `os.replace(tmp_name, abs_src.name, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)`! This makes parent-directory symlink substitution **impossible** even between check and replace!
     - On Windows (`os.name == "nt"`): re-verify `assert_no_reparse_in_path(abs_src, must_exist=True)`, `abs_src.resolve(strict=True).is_relative_to(root_resolved)`, and `(st_dev, st_ino)` identity immediately before `os.replace()`.
2. **Preserve mixed per-line EOLs in per-source archive (`P2-7`, `:394` area):**
   - Store original `(line, eol)` pairs in `_write_per_source_archive()` and re-emit verbatim `"".join(f"{line}{eol}" for line, eol in pairs)` instead of `src_nl.join(...)` so mixed-EOL files are archived byte-faithfully.

### C2. Generic MTL Tag Marker Integrity (`Seg 8` — `core/mtl_engine.py`, `core/ngui_tags.py`)
1. **CRITICAL — Fail closed on lost, duplicated, or structurally broken markers (`S8-MTL-001`, P1, `mtl_engine.py:399-403`, `ngui_tags.py:158-167`):**
   - In `core/ngui_tags.py`: add `TagMasker.validate_markers(text: str, tag_map: Mapping[str, str]) -> Optional[str]` (or `unmask(..., strict: bool = False)`):
     - Scan all marker tokens in `text` matching `__\s*[Mm]_\s*(\d+)\s*__` (only IDs belonging to `tag_map`).
     - Reject if any expected ID in `tag_map` has `count == 0` (`"missing protected tag marker"`), or `count > 1` (`"duplicated protected tag marker"`).
     - Check paired tag balance after substitution (e.g. if `tag_map` contains an opening tag `[b]`/`[i]`/`[color=...]`/`[size=...]`/`[rub:...]` and its matching closer `[/b]`/`[/i]`/`[/color]`/`[/size]`/`[/rub]`, verify the closer never precedes its opener!).
   - In `core/mtl_engine.py:translate()` (`:399-403`, when `self.config.protect_tags` is True and `tag_map` is non-empty): call `TagMasker.unmask(raw_result, tag_map, strict=True)` and raise `RuntimeError` / `MTLError` (matching the existing error class expected by `test_bugfix_w2b_mtl_concurrency_drawer.py` & `test_phase5_mtl_security_preview.py` — check read-only first!) if marker validation fails!
   - **Existing-test guardrail:** Keep default `TagMasker.unmask(text, tag_map)` with `strict=False` so any existing unit test testing partial unmask directly stays green, while `MTLEngine.translate()` enforces `strict=True`!

### C3. ATLAS Supervisor Thread-Safety & Pipe Hardening (`Seg 8` — `core/mtl_plugins/atlas_supervisor.py`)
1. **Atomic termination & Win32 handle locks (`S8-ATLAS-001` / `P2-3`, P2, `:400-413, 594-610`):**
   - Mirror `core/mecab/supervisor.py`'s proven pattern:
     - Add `self._close_lock = threading.Lock()` in `_WorkerHandle.__init__`; guard `if self._closed: return; self._closed = True` inside `with self._close_lock:` in `terminate()`.
     - Add `proc_lock = threading.Lock()` inside `_spawn_win32_atlas_worker()` protecting `proc_ref[0]` and `job_ref[0]` snapshot-and-clear inside `_kill()` so `TerminateProcess` and `CloseHandle` execute at most once even under concurrent `shutdown()`, idle timer, and request finalizer races.
2. **Reader-owned stream closure & 64 KiB pipe buffer (`P2-4`, `P2-5`, `:340-450`):**
   - Move `stdout_file.close()` and `stderr_file.close()` into the `finally:` blocks of `_read_stdout_loop` and `_read_stderr_loop` (matching MeCab; `terminate()` only kills the process and closes `stdin_file`), eliminating cross-thread `BufferedReader` close races.
   - Change Windows `CreatePipe` buffer size from `0` to `65536` (`PIPE_BUFFER_SIZE`, matching MeCab and `MAX_REQUEST_BYTES`).

### C4. Search Unicode & ReDoS + Loopback URL Hardening (`Seg 8` — `core/search_engine.py`, `core/mtl_engine.py`, `core/ai_prompt_presets.py`)
1. **Unicode combining-mark parity (`SEG8-02`, P2, `core/search_engine.py:37-40, 612-629`):**
   - In `_norm_search_with_spans()`: instead of matching only hardcoded combining ranges (`U+0300–036F`, `U+3099–309A`, `U+FF9E–FF9F`), group any character with `unicodedata.category(ch).startswith("M")` (plus `U+FF9E`, `U+FF9F`) onto the preceding base character before NFKC-normalizing the cluster and mapping spans back to original indices. Guarantees parity with `core.story_ast.norm_search()` for Arabic, Latin, Indic, and Kana combining marks!
2. **Regex ReDoS line cap & guard (`P2-2` / `BLOCK-1`, P2, `core/search_engine.py`):**
   - Enforce a safe per-line cap (e.g. skip/flag lines `> 65536` chars during regex `finditer` or check `should_cancel()` cleanly) and reject obvious polynomial alternation+quantifier+suffix patterns only where safe without breaking any existing test in `tests/test_s9a_search_unicode.py` or `tests/test_bugfix_w2a_search_engine_mixin.py`!
3. **Drop `*.localhost` wildcard (`BLOCK-2`, `core/mtl_engine.py:154`, `core/ai_prompt_presets.py`):**
   - Allow plaintext HTTP loopback ONLY for exact `"localhost"`, `"127.0.0.1"`, or `"::1"` (reject `evil.localhost` / `*.localhost`). Check `tests/test_pa03_headless_contract.py` & `tests/test_bugfix_w3b_audit_hardening.py` read-only first to verify no test expects `foo.localhost` to be accepted!

### C5. Logger Freeze/Race/Clear + Win32 Clipboard + Boot Guard + Console & Symbol Index (`Seg 10`)
1. **CRITICAL — `core/logger.py` (`BL-01` P1, `B-02` P2, `S10-01` P2):**
   - **Fix `BL-01` (Lock-held console print freeze, `:238-255`):** Format `console_line = entry.format_line()` inside (or from immutable `entry`), **EXIT `with self._lock:`**, and ONLY THEN run `try: print(console_line, file=sys.stdout, flush=True) except Exception: pass`! Never perform blocking console I/O while holding `self._lock`!
   - **Fix `B-02` (Unlocked writer-thread mutation, `:282, 289`):** Inside `_write_entry_to_file()`, acquire `with self._lock:` when setting `self.log_to_file = False` and appending/trimming `warn_entry` into `self._history`.
   - **Fix `S10-01` (`flush()` timeout & `clear_log_file()` race, `:109-121, 333-339`):**
     - Make `MisoraLogWriter.flush(timeout=1.0) -> bool` and `MisoraLogger.flush(timeout=1.0) -> bool` return `True` ONLY when the queue actually drained before the deadline, and `False` on timeout!
     - In `clear_log_file() -> bool`: if `not self.flush(timeout=1.0)`: log/emit diagnostic safely and `return False` **without** truncating the file!
2. **`core/win_clipboard.py` (`B-08`, `BL-02`, P2, `:87-172`):**
   - Cap total wall-clock wait inside `win32_clipboard_set()` and `win32_clipboard_get()` retry loops at `<= 0.5s` (`deadline = time.monotonic() + 0.5`) while preserving the `retries`/`delay` signature for backward compatibility.
   - In `win32_clipboard_get()` (`:150-151`): when `IsClipboardFormatAvailable(CF_UNICODETEXT)` is false, check `IsClipboardFormatAvailable(1)` (`CF_TEXT`) — if `CF_TEXT` IS available, return `None` (signaling caller to fall back to Tk's ANSI->Unicode synthesis instead of silently pasting `""`!).
3. **`core/boot_guard.py` (`B-09`, P3, `:22-24, 128-129`):**
   - In `_open_crash_stream()` / `install_boot_guard()`: if the app directory is unwritable (`OSError`), fall back to `Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()) / "Misora" / "misora_boot_crash.log"`.
   - Enable `faulthandler.enable(file=stream)` (best-effort `try/except`) when a real file stream is opened so native Tk/ctypes access violations leave a traceback.
4. **`misora_console.bat` (`BL-04`, P2):**
   - Add `set "PYTHONUTF8=1"` and `set "PYTHONIOENCODING=utf-8"` right after `setlocal` so redirected console diagnostics never lose Japanese lines to `UnicodeEncodeError`.
5. **`tools/generate_symbol_index.py` (`B-07`, P2, `:63, 121`):**
   - Decode tracked `.py` files with `encoding="utf-8-sig"` (`:121`) matching CI Step A's BOM policy.
   - Strip surrounding quotes on `git status --porcelain` lines (`:63`) before checking `.endswith(".py")`.
   - **Existing-test guardrail:** Keep `INDEXED_PATHSPECS` unchanged unless verified no test asserts exact indexed file count `85`.
