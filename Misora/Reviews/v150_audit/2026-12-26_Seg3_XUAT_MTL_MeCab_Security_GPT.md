# Misora Editor v1.5.0 — Segment 3 Adversarial Audit (GPT)

**Date:** 2026-12-26  
**Scope:** XUAT provenance/sync/cleanup; MTL engine and offline plugins; MeCab furigana; setup wizard; search; logging; security and path containment.  
**Audited source:** `ImaterialC/Misora-Editor` `main` / `v1.5.0` at `bc064248a3daf9fddd31206830be6dfd473ef36f`.  
**Audit destination:** `ImaterialC/A` `main`, `Misora/Reviews/v150_audit/2026-12-26_Seg3_XUAT_MTL_MeCab_Security_GPT.md`.

## 1. Executive summary

**Four findings:** one P1 silent translation-data corruption defect and three P2 reliability/data-safety defects. No P0 finding was reproduced.

| ID | Severity / evidence | Finding | Primary location |
|---|---|---|---|
| S3-01 | **P1** `[SANDBOX-REPRODUCED]` | Literal `__M_n__` text collides with generated `TagMasker` placeholders; ordinary MTL translation silently rewrites the literal text to a formatting tag. | `core/mtl_engine.py:302-310,336-338`; `core/ngui_tags.py:136-160` |
| S3-02 | **P2** `[SANDBOX-REPRODUCED]` | XUAT batch sync's pre-write freshness test trusts size/mtime/inode/device only; a same-size edit with restored mtime evades it and is overwritten from the earlier snapshot while the result is marked successful. | `core/xunity_sync.py:502-567,686-735` |
| S3-03 | **P2** `[SANDBOX-REPRODUCED]` | `MisoraLogger.close()` can discard queued file-log records after a fixed one-second flush timeout. | `core/logger.py:88-106,108-146` |
| S3-04 | **P2** `[SANDBOX-REPRODUCED]` | User-supplied regexes run through unbounded stdlib `re.finditer`; catastrophic backtracking pins the search matcher. | `core/search_engine.py:186-204` |

The following controls passed their applicable sandbox checks: three-category XUAT provenance isolation; XUAT index symlink exclusion; cleanup's SHA-256 stale-source guard; mixed-EOL/BOM regression tests; selected immutable-JP provenance/clearance workflows; setup-wizard rejection of relative, NUL, missing, and symlink paths; Quick Launch URL checks; `story_workflow` config merge preservation; fail-closed MTL dispatch; AUDIT-002 plaintext-HTTP credential checks; offline HTTP loopback restrictions; secret scrubbing; and MeCab headless/render-only contract tests.

## 2. Baseline, evidence and limitations

### 2.1 Baseline identity

GitHub reports `ImaterialC/Misora-Editor` `main` at `bc064248a3daf9fddd31206830be6dfd473ef36f`, matching the charter's release baseline. I independently computed Git blob SHA-1 values from the extracted archive and compared them with GitHub `fetch_file` results at that exact commit. **All 21 checked files matched byte-for-byte**, including:

- `core/xuat_index.py`, `core/xuat_cleanup.py`, `core/xunity_sync.py`
- `core/mtl_engine.py`, `core/security.py`, `core/setup_wizard.py`
- `core/search_engine.py`, `core/logger.py`, `core/boot_guard.py`
- `core/mtl_plugins/__init__.py`, `atlas_supervisor.py`, `http_transport.py`, `custom_http_plugin.py`
- `core/mecab/supervisor.py`, `formatter.py`, `python_backend.py`
- `core/ai_prompt_presets.py`, `core/story_workflow.py`, `core/ngui_tags.py`
- `core/inject_workflow.py`, `core/story_files.py`

This establishes that the tested source files are the pinned release code, not a drifting working tree.

### 2.2 Sandbox boundary

- Runtime: Linux x86_64, Python 3.13.5, Xvfb for Tk-dependent tests. The project's technical specification identifies the supported application environment as a Windows desktop app with Python 3.12/Tkinter.
- The supplied zip includes all four named `.unity3d` samples. It does **not** contain a file named `master.db` or a separate Native Glossary v4 data pack. It contains `masterdata_master_0003.cdb`, `master_cdb_derived.db`, and the repository's `core/glossary_v4/` Python source package. Therefore this audit does not claim testing against the absent `master.db` or a real external glossary-v4 data set.
- Win32 DPAPI, `CreateProcessW`, Job Objects, Windows reparse attributes/junctions, UNC and NTFS ADS behavior were not executable in this Linux sandbox. Linux cannot establish the Windows-specific behavior. The MeCab/ATLAS test suites include platform skips for native Windows paths.
- A chmod-to-zero permission-denied probe was inconclusive because this sandbox runs with privileges that bypass the directory permission restriction. It is not counted as a pass or a defect.
- The documented `DEC-25` and `DEC-26` statements that Job Object supervision provides process-lifecycle containment and **is not a security sandbox** are intentional disclosures and are not findings here.

### 2.3 Severity / evidence convention

Severity follows the audit charter: P0 catastrophic data corruption/crash, P1 material functional/security/data-integrity defect, P2 bounded edge-case or reliability defect, P3 minor hygiene. Evidence is tagged `[SANDBOX-REPRODUCED]`, `[CODE-VERIFIED]`, or `[HYPOTHESIS]`. Findings below have concrete triggers and fix directions.

## 3. Findings

### S3-01 — TagMasker placeholder namespace collision silently corrupts literal input

**Severity:** P1  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected code:** `core/mtl_engine.py:302-310,336-338`; `core/ngui_tags.py:136-160`.

**Trigger and impact.** With `protect_tags=True`, an input that contains both a literal placeholder-looking string such as `__M_0__` and a rich-text tag such as `[b]` is masked. `TagMasker.mask()` generates `__M_0__` for the first real tag it sees, without first checking whether that token already occurs in the input. `TagMasker.unmask()` then replaces every matching token, including the user's original literal `__M_0__`. In the reproduced Google-engine path, the literal string was silently changed into `[b]`. This mutates content that was not a tag and can alter translation output or downstream game formatting.

The defensive collision check in `MTLEngine.translate()` is scoped to `engine_name == "ATLAS V14 (32-bit Bridge)"`; the normal Google/DeepL/LLM branch proceeds directly to masking and global unmasking. This is not an ATLAS disclosure issue: it is an ordinary MTL placeholder namespace bug.

**Exact reproduction:**

```python
from core.mtl_engine import MTLConfig, MTLEngine
cfg = MTLConfig(active_engine="Google", use_xuat_cache=False, protect_tags=True)
engine = MTLEngine(cfg)
engine._translate_google = lambda text, _cfg: text
src = "literal __M_0__ plus [b]formatted[/b]"
out = engine.translate(src, cfg)
print("input=", repr(src))
print("output=", repr(out))
print("changed_literal_marker=", "__M_0__" not in out, "corrupted_output=", out != src)
```

**Observed output:**

```text
input= 'literal __M_0__ plus [b]formatted[/b]'
output= 'literal [b] plus [b]formatted[/b]'
changed_literal_marker= True corrupted_output= True
```

**Root cause:** Generated sentinels are predictable and not proven absent from the source string. The only preflight literal-marker rejection is ATLAS-only, while unmasking applies to the entire translation result.

**Fix direction:** Before masking, reject the reserved marker namespace for every provider whenever tag masking is active, or generate per-request sentinels that are cryptographically/randomly unique and prove they do not occur in the original text. Also validate the exact expected marker multiplicity before unmasking; do not allow an input-owned token to be treated as an engine-owned placeholder. Preserve the original literal text on collision (fail closed rather than attempting a lossy repair).

### S3-02 — Batch XUAT sync metadata-only freshness check can overwrite a concurrent edit

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected code:** `core/xunity_sync.py:70-80,502-567,686-735`; production call site `misora.py:10383-10392`.

**Trigger and impact.** Stage 1 records `st_mtime_ns`, `st_size`, inode and device in `FileSnapshot` after reading the dictionary. Stage 4 only compares those metadata fields. It does not compare a content digest. A concurrent editor/process can replace a value with different bytes of the same length and restore the original mtime; the pre-write test accepts the changed file. Stage 5 then uses `snap.decoded_text` from the earlier scan to build the new content and atomically writes it over the concurrent version. The application reports the token as succeeded.

The GUI call site currently passes `backup=True`, so the immediate pre-write `.bak` copy preserves the competing edit in the backup in this reproduction. That is a recovery aid, not a correctness guarantee: the active dictionary is still overwritten and the sync result is still reported as successful instead of freshness-aborted. The direct core API also supports `backup=False`, which makes the same race destructive without that recovery copy.

**Exact reproduction:**

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import os, sys
sys.path.insert(0, str(Path("Misora-Editor-main").resolve()))
import core.xunity_sync as xs
from core.xunity_sync import XUnitySyncManager, BatchSyncTarget
from core.xuat_index import normalize_xuat_key

with TemporaryDirectory() as td:
    game = Path(td) / "Game"
    root = game / "BepInEx" / "Translation" / "en" / "Text"
    root.mkdir(parents=True)
    p = root / "strings.txt"
    p.write_bytes(b"IMMUTABLE_JP=Old\r\nKEEP=Value\r\n")
    original_stat = os.stat(p)
    target = BatchSyncTarget(
        "tok-1", 1, "IMMUTABLE_JP",
        normalize_xuat_key("IMMUTABLE_JP", strip_ngui=False), "New", 0
    )
    backup_dir = Path(td) / "backup"
    backup_dir.mkdir()
    real_stat = os.stat
    calls = {"target": 0, "same_meta_at_check": False}

    def race_stat(path, *args, **kwargs):
        try:
            same = Path(path) == p
        except Exception:
            same = False
        if same:
            calls["target"] += 1
            if calls["target"] == 2:
                # Concurrent same-length edit; restore all checked metadata.
                p.write_bytes(b"IMMUTABLE_JP=Bad\r\nKEEP=Value\r\n")
                os.utime(p, ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns))
                probe = real_stat(p)
                calls["same_meta_at_check"] = (
                    probe.st_mtime_ns == original_stat.st_mtime_ns
                    and probe.st_size == original_stat.st_size
                    and probe.st_ino == original_stat.st_ino
                    and probe.st_dev == original_stat.st_dev
                )
        return real_stat(path, *args, **kwargs)

    xs.os.stat = race_stat
    try:
        result = XUnitySyncManager().batch_sync(
            [target], [root], backup=True, backup_dir=backup_dir
        )
    finally:
        xs.os.stat = real_stat

    backups = list(backup_dir.glob("*"))
    print("target_stat_calls=", calls["target"])
    print("same_size=", len(b"IMMUTABLE_JP=Bad\r\nKEEP=Value\r\n") ==
          len(b"IMMUTABLE_JP=Old\r\nKEEP=Value\r\n"))
    print("same_metadata_at_prewrite_check=", calls["same_meta_at_check"])
    print("freshness_failed=", sorted(result.freshness_failed_tokens))
    print("succeeded=", sorted(result.succeeded_tokens))
    print("disk_after_sync=", repr(p.read_bytes()))
    print("backup_count=", len(backups),
          "backup_content=", repr(backups[0].read_bytes()) if backups else None)
```

**Observed output:**

```text
target_stat_calls= 5
same_size= True
same_metadata_at_prewrite_check= True
freshness_failed= []
succeeded= ['tok-1']
disk_after_sync= b'IMMUTABLE_JP=New\r\nKEEP=Value\r\n'
backup_count= 1 backup_content= b'IMMUTABLE_JP=Bad\r\nKEEP=Value\r\n'
```

**Root cause:** Unlike `core/xuat_cleanup.py` (which fingerprints sources with SHA-256 and rechecks both the full file and prepared raw bytes before archive/write), batch sync uses a metadata-only freshness token. Same-size writes with restored timestamps can evade it.

**Fix direction:** Add a SHA-256 digest of the exact raw bytes to `FileSnapshot` and re-hash the current file immediately before backup and publication. On mismatch, populate `freshness_failed_tokens` and abort that file. Prefer a handle/identity-aware verification and an exclusive coordination strategy around the final replace to close the residual hash-then-write race; keep the existing backup as recovery, not as a substitute for stale-source detection.

### S3-03 — Logger shutdown drops queued file records after flush timeout

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected code:** `core/logger.py:88-106,108-146`.

**Trigger and impact.** `close()` calls `flush(timeout=1.0)`, unconditionally sets `_stop_event`, then joins the writer. `_file_writer_loop()` checks `_stop_event` immediately after dequeuing an entry and exits after `task_done()` without writing that entry. If the current disk write takes longer than one second, remaining entries are discarded. When the writer exits, `close()` drains the queue and calls `task_done()` on those entries without recording that they were lost. Thus queue accounting reaches zero while the on-disk log is incomplete.

**Exact reproduction:**

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib, io, threading, time
from core.logger import MisoraLogger

with TemporaryDirectory() as td:
    logger = MisoraLogger(Path(td) / "x.log")
    logger.configure(log_to_file=True)
    wrote = []
    entered = threading.Event()
    def slow_write(entry):
        entered.set()
        time.sleep(1.25)
        wrote.append(entry.message)
    logger._write_entry_to_file = slow_write
    with contextlib.redirect_stdout(io.StringIO()):
        for i in range(8):
            logger.info("UI / Theme / Config", f"msg-{i}")
        entered.wait(1)
        t0 = time.monotonic()
        logger.close()
        elapsed = time.monotonic() - t0
    print("logged=8", "written=", len(wrote), "written_messages=", wrote,
          "close_seconds=", round(elapsed, 2),
          "queued_after_close=", logger._file_queue.qsize(),
          "unfinished=", logger._file_queue.unfinished_tasks,
          "writer_alive=", bool(logger._writer_thread and logger._writer_thread.is_alive()))
```

**Observed output:**

```text
logged=8 written= 1 written_messages= ['msg-0'] close_seconds= 1.25 queued_after_close= 0 unfinished= 0 writer_alive= False
```

**Root cause:** A timeout from `flush()` is not surfaced to the caller and does not prevent shutdown from discarding unprocessed queue elements. The worker's `_stop_event` check is treated the same as a sentinel, even if the dequeued element is a valid log record.

**Fix direction:** Give shutdown a drain contract: stop accepting new entries, wait until `unfinished_tasks == 0` (or return an explicit timeout/failure without silently draining), then enqueue a sentinel and join. The writer should exit on sentinel only; it should not discard a real entry merely because the stop flag was set. Expose incomplete flush status to teardown diagnostics.

### S3-04 — Search regex can monopolize a search worker via catastrophic backtracking

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected code:** `core/search_engine.py:186-204`.

**Trigger and impact.** When `SearchOptions.use_regex` is true, the user-supplied pattern is compiled by Python's standard `re` engine and each candidate text is passed to `rx.finditer(text)`. There is no pattern complexity limit, text-size bound, or matcher timeout. The pattern `(a+)+$` against a line consisting of many `a` characters followed by `!` demonstrates exponential backtracking. Since the `finditer()` call is synchronous and not interruptible by a cancellation event, a single query can hold a search worker/operation for an unbounded interval. This is a local user-triggered availability defect, not a remote unauthenticated attack.

**Exact reproduction:**

```python
import subprocess, sys
root = "Misora-Editor-main"
code = (
    "from core.search_engine import ProjectSearchEngine, SearchOptions; "
    "m=ProjectSearchEngine._compile_matcher(" 
    "SearchOptions(query=r'(a+)+$', use_regex=True, match_case=True)); "
    "print('START', flush=True); m('a'*40+'!'); print('DONE', flush=True)"
)
try:
    p = subprocess.run([sys.executable, "-c", code], cwd=root,
                       capture_output=True, text=True, timeout=2)
    print("exit=", p.returncode, "stdout=", repr(p.stdout),
          "stderr_tail=", repr(p.stderr[-200:]))
except subprocess.TimeoutExpired as e:
    print("timed_out_after_2s=True", "stdout=",
          repr(e.stdout.decode() if isinstance(e.stdout, bytes) else e.stdout))
```

**Observed output:**

```text
timed_out_after_2s=True stdout= 'START\n'
```

**Root cause:** The standard `re` engine has no per-match timeout, and `finditer()` does not yield control during catastrophic backtracking.

**Fix direction:** Run user regexes through a timeout-capable engine (for example, a compatible engine with match deadlines) or an isolated cancellable worker process. Bound pattern length and per-line input size as defense-in-depth. Do not rely on a UI cancellation flag alone to interrupt a currently executing stdlib `re` match.

## 4. Controls and areas with no confirmed finding

### 4.1 XUAT provenance, isolation, cleanup and JP-key workflow

- **Three-category cache isolation:** `Active Game`, `BackUp Translation`, and `XUAT Cleanup Archive` produced distinct provenance rows for the same Japanese key; the returned categories remained distinct. A symlink entry targeting an external file was not indexed and was reported as an excluded unsafe path. This matches the intended category split in `core/xuat_index.py`.
- **Stale-source SHA-256 rollback safety in cleanup:** `capture_source_fingerprints()` and `verify_source_fingerprints()` compute and compare SHA-256 digests. A source modified after its fingerprint was captured caused `StaleSourceError`; source bytes remained unchanged and no archive directory was published in the manual probe. The dedicated cleanup suite also passed.
- **BOM/mixed line endings:** the dedicated mixed-EOL safety tests passed (7/7); XUAT normalization/escape/index tests passed (6/6). Cleanup archive tests passed (9/9), including stale-source and archive-first coverage.
- **Batch sync conflict and JP-key behavior:** the batch-sync suite passed (5/5), and the XUAT integrity suite passed (4/4). Five separately selected methods from `test_stab_w1_09_jpkey_provenance_xuat_clear.py` passed; its `test_06_unregister_hygiene_all_paths` exceeded the 22-second per-test sandbox timeout and is not claimed as passing. No immutable-JP-key overwrite was reproduced in the executed tests.
- **Decision-label note:** In the pinned `docs/project/DECISIONS.md`, `DEC-19` describes the S11b2 clearable-set/ineligible-box status contract, not the immutable-JP-key origin rule. The immutable-key behavior is described in the release history as `XUAT-JP-KEY-OVERWRITE` / `BUG-25` and implemented through `_original_jp_by_uid` plus `XUnitySyncManager.register_jp_key()` / `get_jp_key()`. I tested the actual immutable-key code path rather than treating the charter's DEC-19 label as authoritative for that behavior.
- **Remaining defect:** S3-02 is specifically the gap between cleanup's content-digest protection and batch sync's metadata-only freshness check.

### 4.2 MTL engines, offline plugins and secrets

- **Fail-closed dispatch / zero silent Google fallback:** unknown engine names raise `ValueError("Unsupported or unknown MTL engine: ...")`; a monkeypatched Google fallback was not invoked. `MTLEngine.translate()` explicitly dispatches Google/DeepL/LLM/XUAT or a registered offline plugin and raises for an unknown plugin.
- **AUDIT-002:** remote plaintext HTTP with a non-empty LLM API key was rejected; loopback HTTP and remote HTTPS passed validation. Keyless remote HTTP remains allowed by the current AUDIT-002 contract.
- **Offline HTTP:** numeric loopback (`127.0.0.1`) passed. `localhost` DNS name, non-loopback IP, port 0, and URL userinfo were rejected. Code also disables proxies, rejects redirects, bounds request/response sizes and checks consent before I/O; no DEC-25 disclosure was treated as a finding.
- **Secret redaction:** direct `scrub_secrets()` probe redacted bearer and DeepL header tokens. No test leak was observed in the checked connection-error path.
- **DPAPI limitation:** `protect_secret()` intentionally returns the plaintext unchanged when `sys.platform != "win32"`. The `test_phase5_mtl_security_preview.py::test_02_security_dpapi_and_redaction` assertion that `protect_secret()` must differ from the input therefore failed under Linux (`1 failed, 6 passed`); this is not a valid Windows DPAPI verdict. The project declares a Windows desktop runtime. A real Windows DPAPI round-trip/failure-path run remains required.
- **Confirmed defect:** S3-01 is the only MTL output-corruption defect reproduced in this pass.

### 4.3 ATLAS, MeCab and subprocess lifecycle

- The MeCab headless/render-only contract suite passed **41 tests**, skipped **2** platform-specific tests, and reported **19 passing subtests**. This covered render formatting and non-mutation contracts. No MeCab dictionary/story mutation was reproduced.
- `test_p3_s11_mtl_threading.py` passed (9/9); `test_p3_s12_lifecycle_security.py` passed (5) with 2 skips. These results support the queue/cancel/teardown contract tests that run on this platform.
- Native Win32 Job Object creation/assignment/kill-on-close and descendant-process termination were not executed on Linux. They remain a manual Windows acceptance item, not a finding. `DEC-25` / `DEC-26` expressly state that Job Objects provide process lifecycle containment, not a security sandbox; that intentional caveat is excluded from findings.

### 4.4 Setup Wizard, path containment, Quick Launch and config

- `validate_game_folder()` accepted a valid absolute directory and rejected a relative path, embedded NUL, missing directory and symlink path. Path validation delegates to `validate_inject_destination_dir()`, which performs root-first `lstat` reparse checks and rejects Windows UNC/device paths, NTFS ADS, `..` traversal and existing non-directory targets on the native Windows path.
- Permission-denied handling could not be meaningfully tested: chmod-to-zero was bypassed by sandbox privileges. UNC/ADS/reparse attribute paths are Windows-specific and remain unverified on a native Windows host.
- Quick Launch URL checks accepted HTTPS and loopback HTTP; rejected remote plaintext HTTP, embedded credentials, `javascript:`, port 0, IPv6 zone identifiers and leading whitespace. Unicode IDN host labels are rejected by the strict hostname validator; this was recorded as a compatibility limitation, not security finding.
- `save_workflow_config()` preserved unrelated top-level config, `word_wrap`, `no_db`, and unknown future workflow keys when updating `cdn_root`. No config-clobbering defect was reproduced.

### 4.5 Search and logging

- Unicode normalization search tests passed (6/6). The distinct regex complexity issue is S3-04.
- S3-03 is the only logger shutdown issue reproduced. Ordinary flush/lifecycle coverage in `test_p3_s12_lifecycle_security.py` passed, but the custom slow-writer experiment demonstrates a backlog timing condition that the standard test does not exercise.

## 5. Sandbox experiment log

All commands below were run against the extracted uploaded repository. Tk-dependent tests were run through Xvfb. Manual experiment scripts are included to make the repros independently repeatable.

### 5.1 Test-suite commands and results

| Command / test file | Result |
|---|---:|
| `xvfb-run -a python -m pytest -q tests/test_p3_s10_xuat_integrity.py` | **4 passed** |
| `xvfb-run -a python -m pytest -q tests/test_stab_w1_06_xuat_mixed_eol_safety.py` | **7 passed** |
| `xvfb-run -a python -m pytest -q tests/test_stab_w1_07_xuat_norm_escape_index.py` | **6 passed** |
| `xvfb-run -a python -m pytest -q tests/test_v15_s07_xuat_cleanup_archive.py` | **9 passed** |
| `xvfb-run -a python -m pytest -q tests/test_v15_s11b2_xuat_batch_sync.py` | **5 passed** |
| `xvfb-run -a python -m pytest -q tests/test_p3_s11_mtl_threading.py` | **9 passed** |
| `xvfb-run -a python -m pytest -q tests/test_p3_s12_lifecycle_security.py` | **5 passed, 2 skipped** |
| `xvfb-run -a python -m pytest -q tests/test_s9a_search_unicode.py` | **6 passed** |
| `python -m pytest -q tests/test_mecab_ruby_headless_contract.py` | **41 passed, 2 skipped, 19 subtests passed** |
| `xvfb-run -a python -m pytest -q tests/test_phase5_mtl_security_preview.py` | **6 passed, 1 failed**; failure is Windows-DPAPI expectation on Linux as detailed above |
| Five individually selected methods in `tests/test_stab_w1_09_jpkey_provenance_xuat_clear.py` (`test_01`, `test_02`, `test_03`, `test_04`, `test_07`) | **1 passed each** |
| `test_06_unregister_hygiene_all_paths` selected individually | **timed out at 22s**; no pass/fail assertion result claimed |

The test suite was not run in full. One earlier broad Tk-dependent attempt without a display exceeded the command timeout; subsequent GUI test runs used Xvfb.

### 5.2 Exact combined path / XUAT / cleanup / TagMasker / logger / regex / workflow probe

Script: `run_probes.py` (uses a temporary directory per experiment; it does not write to repository files).

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import os, time, threading, json, contextlib, io, hashlib, subprocess, sys
ROOT = Path(__file__).parent / "Misora-Editor-main"
sys.path.insert(0, str(ROOT))

print("=== SETUP WIZARD PATHS ===")
from core.setup_wizard import validate_game_folder
with TemporaryDirectory() as td:
    d = Path(td) / "game"; d.mkdir()
    outside = Path(td) / "outside"; outside.mkdir()
    link = Path(td) / "link"
    try: link.symlink_to(outside, target_is_directory=True)
    except OSError: link = None
    for label, raw in [("valid_dir", str(d)), ("relative", "relative/path"),
                       ("nul", str(d) + "\x00"), ("missing", str(Path(td)/"missing")),
                       ("symlink", str(link) if link else "")]:
        try:
            r = validate_game_folder(raw)
            print(label, "ok=", r.ok, "path=", r.path, "error=", r.error)
        except Exception as e:
            print(label, "RAISED", type(e).__name__, str(e))
    try: os.chmod(d, 0)
    except Exception: pass
    try:
        r = validate_game_folder(str(d))
        print("permission_denied_simulated", "ok=", r.ok, "error=", r.error)
    except Exception as e:
        print("permission_denied_simulated", "RAISED", type(e).__name__, str(e))
    try: os.chmod(d, 0o700)
    except Exception: pass

print("\n=== QUICK LAUNCH URL VALIDATION ===")
from core.ai_prompt_presets import validate_quick_launch_url
for raw in ["https://example.com/path", "http://127.0.0.1:3000", "http://example.com",
            "https://user:pass@example.com", "javascript:alert(1)", "https://127.0.0.1:0",
            "https://[fe80::1%25eth0]/", " https://example.com", "https://例え.テスト"]:
    try: print(repr(raw), "=>", validate_quick_launch_url(raw))
    except Exception as e: print(repr(raw), "RAISED", type(e).__name__, str(e))

print("\n=== XUAT INDEX 3-CATEGORY ISOLATION + SYMLINK ===")
from core.xuat_index import build_xuat_index, CacheSources, CacheSnapshot
with TemporaryDirectory() as td:
    base = Path(td); game = base/"Game"
    active = game/"BepInEx"/"Translation"/"en"/"Text"; active.mkdir(parents=True)
    backup = game/"BackUp Translation"; backup.mkdir()
    archive = game/"backups"/"xuat_archive"; archive.mkdir(parents=True)
    (active/"a.txt").write_text("same JP=active\n", encoding="utf-8")
    (backup/"b.txt").write_text("same JP=backup\n", encoding="utf-8")
    (archive/"c.xuat.old").write_text(
        "# [2026-12-26] op=x | source=x | encoding=utf-8 | bom=false | newline=LF | story=x | reason=x\nsame JP=archived\n",
        encoding="utf-8")
    external = base/"external.txt"; external.write_text("outside JP=secret\n", encoding="utf-8")
    symlink_ok = True
    try: (active/"linked.txt").symlink_to(external)
    except OSError as e: symlink_ok = False; print("symlink_creation_unavailable", repr(e))
    game_idx = build_xuat_index([game])
    snap = CacheSnapshot.build(CacheSources(active=True, backup=backup, archive=archive), game_idx)
    rows = snap.lookup_provenance("same JP")
    print("cache_complete=", snap.complete, "game_health=", game_idx.health.value,
          "categories=", [(x.category, x.value, x.file_path.name) for x in rows])
    print("same_key_category_count=", len({x.category for x in rows}))
    if symlink_ok:
        print("symlink_entry_indexed=", any(x.raw_key == "outside JP" for x in game_idx.entries),
              "health=", game_idx.health.value, "excluded_count=", len(game_idx.excluded_paths),
              "blocking_skips=", len(game_idx.blocking_skipped_files))

print("\n=== XUAT CLEANUP SHA256 STALE REJECTION ===")
from core.xuat_cleanup import CleanupCandidate, capture_source_fingerprints, execute_cleanup, StaleSourceError
with TemporaryDirectory() as td:
    base = Path(td); text = base/"Game"/"BepInEx"/"Translation"/"en"/"Text"; text.mkdir(parents=True)
    f = text/"strings.txt"; f.write_bytes(b"JP=old\r\nKEEP=same\r\n")
    fps = capture_source_fingerprints([f]); expected = fps[f]
    cand = CleanupCandidate(f, "strings.txt", 1, "JP", "old", "old", "applied", True, "test")
    f.write_bytes(b"JP=new\r\nKEEP=same\r\n")
    before = f.read_bytes(); archive = base/"archive"
    try: execute_cleanup([cand], fps, archive, xuat_roots=[text])
    except StaleSourceError:
        print("stale_rejected=True", "expected_sha=", expected[:12],
              "actual_sha=", hashlib.sha256(before).hexdigest()[:12])
    except Exception as e: print("unexpected_exception=", type(e).__name__, str(e))
    else: print("stale_rejected=False")
    print("source_unchanged=", f.read_bytes() == before, "archive_exists=", archive.exists())

print("\n=== TAGMASKER COLLISION THROUGH MTL ENGINE ===")
from core.mtl_engine import MTLConfig, MTLEngine
cfg = MTLConfig(active_engine="Google", use_xuat_cache=False, protect_tags=True)
engine = MTLEngine(cfg); engine._translate_google = lambda text, _cfg: text
src = "literal __M_0__ plus [b]formatted[/b]"
out = engine.translate(src, cfg)
print("input=", repr(src)); print("output=", repr(out))
print("changed_literal_marker=", "__M_0__" not in out, "corrupted_output=", out != src)

print("\n=== LOGGER CLOSE UNDER SLOW WRITER BACKLOG ===")
from core.logger import MisoraLogger
with TemporaryDirectory() as td:
    logger = MisoraLogger(Path(td)/"x.log"); logger.configure(log_to_file=True)
    wrote = []; entered = threading.Event()
    def slow_write(entry):
        entered.set(); time.sleep(1.25); wrote.append(entry.message)
    logger._write_entry_to_file = slow_write
    with contextlib.redirect_stdout(io.StringIO()):
        for i in range(8): logger.info("UI / Theme / Config", f"msg-{i}")
        entered.wait(1); t0 = time.monotonic(); logger.close(); elapsed = time.monotonic()-t0
    print("logged=8", "written=", len(wrote), "written_messages=", wrote,
          "close_seconds=", round(elapsed, 2), "queued_after_close=", logger._file_queue.qsize(),
          "unfinished=", logger._file_queue.unfinished_tasks,
          "writer_alive=", bool(logger._writer_thread and logger._writer_thread.is_alive()))

print("\n=== SEARCH REGEX SAFETY (BOUNDED CHILD PROCESS TEST) ===")
code = "from core.search_engine import ProjectSearchEngine, SearchOptions; import time; m=ProjectSearchEngine._compile_matcher(SearchOptions(query=r'(a+)+$',use_regex=True,match_case=True)); print('START',flush=True); m('a'*40+'!'); print('DONE',flush=True)"
try:
    p = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT), capture_output=True, text=True, timeout=2)
    print("exit=", p.returncode, "stdout=", repr(p.stdout), "stderr_tail=", repr(p.stderr[-200:]))
except subprocess.TimeoutExpired as e:
    print("timed_out_after_2s=True", "stdout=", repr(e.stdout.decode() if isinstance(e.stdout, bytes) else e.stdout))

print("\n=== STORY WORKFLOW CONFIG MERGE ===")
from core.story_workflow import save_workflow_config
with TemporaryDirectory() as td:
    p = Path(td)/"misora_config.json"
    original = {"other_top_level":{"preserve":True}, "story_workflow":{
        "cdn_root":"old", "word_wrap":True, "no_db":True,
        "custom_future_flag":{"x":1}, "output_subdir":"old"}}
    p.write_text(json.dumps(original), encoding="utf-8")
    result = save_workflow_config(p, {"cdn_root":"new"})
    read = json.loads(p.read_text(encoding="utf-8"))
    print("returned=", result)
    print("unknown_workflow_key_preserved=", read["story_workflow"].get("custom_future_flag")=={"x":1},
          "word_wrap_preserved=", read["story_workflow"].get("word_wrap") is True,
          "no_db_preserved=", read["story_workflow"].get("no_db") is True,
          "unrelated_top_level_preserved=", read.get("other_top_level")=={"preserve":True})
```

**Exact observed output:**

```text
=== SETUP WIZARD PATHS ===
valid_dir ok= True path= /tmp/tmpez2nlsu6/game error= 
relative ok= False path= None error= Game folder path must be an absolute folder path.
nul ok= False path= None error= Game folder path contains a NUL byte.
missing ok= False path= None error= Game folder does not exist: '/tmp/tmpez2nlsu6/missing'
symlink ok= False path= None error= Symlink or reparse point rejected at '/tmp/tmpez2nlsu6/link'.
permission_denied_simulated ok= True error= 

=== QUICK LAUNCH URL VALIDATION ===
'https://example.com/path' => (True, 'https://example.com/path', '')
'http://127.0.0.1:3000' => (True, 'http://127.0.0.1:3000', '')
'http://example.com' => (False, '', 'Plaintext http:// is only allowed for local loopback hosts (localhost, 127.0.0.0/8, ::1).')
'https://user:pass@example.com' => (False, '', 'URLs with embedded credentials (userinfo) are not allowed.')
'javascript:alert(1)' => (False, '', 'Only https:// URLs (or http:// on local loopback) are allowed.')
'https://127.0.0.1:0' => (False, '', 'Port must be an integer between 1 and 65535.')
'https://[fe80::1%25eth0]/' => (False, '', 'IPv6 zone identifiers are not allowed.')
' https://example.com' => (False, '', 'URL contains forbidden whitespace, control, quote, or path characters.')
'https://例え.テスト' => (False, '', 'Invalid hostname label.')

=== XUAT INDEX 3-CATEGORY ISOLATION + SYMLINK ===
cache_complete= True game_health= excluded unsafe path categories= [('Active Game', 'active', 'a.txt'), ('BackUp Translation', 'backup', 'b.txt'), ('XUAT Cleanup Archive', 'archived', 'c.xuat.old')]
same_key_category_count= 3
symlink_entry_indexed= False health= excluded unsafe path excluded_count= 1 blocking_skips= 0

=== XUAT CLEANUP SHA256 STALE REJECTION ===
stale_rejected=True expected_sha= cce630302fc4 actual_sha= 37f218714e67
source_unchanged= True archive_exists= False

=== TAGMASKER COLLISION THROUGH MTL ENGINE ===
input= 'literal __M_0__ plus [b]formatted[/b]'
output= 'literal [b] plus [b]formatted[/b]'
changed_literal_marker= True corrupted_output= True

=== LOGGER CLOSE UNDER SLOW WRITER BACKLOG ===
logged=8 written= 1 written_messages= ['msg-0'] close_seconds= 1.25 queued_after_close= 0 unfinished= 0 writer_alive= False

=== SEARCH REGEX SAFETY (BOUNDED CHILD PROCESS TEST) ===
timed_out_after_2s=True stdout= 'START\n'

=== STORY WORKFLOW CONFIG MERGE ===
returned= {'word_wrap': True, 'no_db': True, 'custom_future_flag': {'x': 1}, 'cdn_root': 'new', 'output_subdir': 'old'}
unknown_workflow_key_preserved= True word_wrap_preserved= True no_db_preserved= True unrelated_top_level_preserved= True
```

The permission-denied line is included as observed, but is explicitly inconclusive because the process privileges bypassed the permission restriction.

### 5.3 Exact fail-closed / AUDIT-002 / offline HTTP / secret-redaction probe

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path("Misora-Editor-main").resolve()))
from core.mtl_engine import MTLConfig, MTLEngine, _validate_llm_endpoint_url
from core.mtl_plugins.http_transport import validate_offline_loopback_url
from core.mtl_plugins import scrub_secrets

cfg = MTLConfig(active_engine="Unknown Engine", use_xuat_cache=False, protect_tags=False)
eng = MTLEngine(cfg)
def forbidden_google(*a, **k):
    raise AssertionError("Google fallback was invoked")
eng._translate_google = forbidden_google
try:
    eng.translate("hello", cfg)
except Exception as exc:
    print("unknown_engine=", type(exc).__name__, str(exc))

for raw, key in [("http://192.0.2.5/v1", "secret"),
                 ("http://127.0.0.1:11434/v1", "secret"),
                 ("https://api.example.test/v1", "secret"),
                 ("http://api.example.test/v1", "")]:
    try: print("AUDIT_002", raw, "=>", _validate_llm_endpoint_url(raw, key))
    except Exception as exc: print("AUDIT_002", raw, "=>", type(exc).__name__, str(exc))
for raw in ["http://127.0.0.1:8080/translate", "http://localhost:8080/translate",
            "http://192.0.2.5/translate", "http://127.0.0.1:0/translate",
            "http://user:pw@127.0.0.1/"]:
    try: print("OFFLINE_HTTP", raw, "=>", validate_offline_loopback_url(raw))
    except Exception as exc: print("OFFLINE_HTTP", raw, "=>", type(exc).__name__, str(exc))
print("scrubbed=", scrub_secrets(
    "Authorization: Bearer top-secret-token DeepL-Auth-Key deep-secret-123",
    ["known-api-secret"]))
```

**Exact observed output:**

```text
unknown_engine= ValueError Unsupported or unknown MTL engine: 'Unknown Engine'
AUDIT_002 http://192.0.2.5/v1 => ValueError Refusing to send LLM API key over insecure plaintext HTTP to a non-loopback host. Use https:// or a local loopback endpoint.
AUDIT_002 http://127.0.0.1:11434/v1 => http://127.0.0.1:11434/v1
AUDIT_002 https://api.example.test/v1 => https://api.example.test/v1
AUDIT_002 http://api.example.test/v1 => http://api.example.test/v1
OFFLINE_HTTP http://127.0.0.1:8080/translate => http://127.0.0.1:8080/translate
OFFLINE_HTTP http://localhost:8080/translate => ValueError Offline HTTP endpoints require a numeric loopback IP literal (e.g. 127.0.0.1 or [::1]); DNS hostnames including 'localhost' are rejected.
OFFLINE_HTTP http://192.0.2.5/translate => ValueError Offline HTTP endpoint '192.0.2.5' is not a loopback IP literal (127.0.0.0/8 or [::1]).
OFFLINE_HTTP http://127.0.0.1:0/translate => ValueError Port 0 is not permitted for offline HTTP URLs.
OFFLINE_HTTP http://user:pw@127.0.0.1/ => ValueError Offline HTTP URL must not contain userinfo credentials.
scrubbed= Authorization: Bearer [REDACTED] DeepL-Auth-Key [REDACTED]
```

## 6. Recommended remediation order

1. **S3-01 first:** eliminate the `__M_n__` namespace collision across every MTL provider and add literal-token regression tests for Google, DeepL, LLM and each offline plugin's marker validation.
2. **S3-02 next:** make XUAT batch sync content-aware (SHA-256 and stable-handle checks) and add a deterministic test that mutates a same-length file while restoring mtime between scan and write. The test should assert `freshness_failed_tokens` and unchanged active source bytes.
3. **S3-03:** make close/flush semantics loss-aware and add a slow-writer backlog teardown test; `close()` must not report completion while dropping queued records.
4. **S3-04:** add bounded regex execution and test exponential-backtracking patterns with explicit deadlines and cancellation.
5. **Windows acceptance gate:** run the documented Python 3.12 test suite on Windows, including DPAPI round-trip/failure, DPAPI ciphertext preservation, Win32 Job Object child/grandchild kill, MeCab process cancel/timeout/orphan cleanup, UNC/ADS/reparse/permission-denied path validation, and Quick Launch native path integration.

## 7. References

- Audit charter: `ImaterialC/A` — `Misora/Plans/2026-12-26_V150_Dual_AI_Audit_Charter.md` at `4cf756c8331bf04444cf40a5f0208d337574a5f0`.
- Audited source: `ImaterialC/Misora-Editor` — `bc064248a3daf9fddd31206830be6dfd473ef36f`.
- Release technical contracts: `docs/specs/TECHNICAL_SPEC.md`, `docs/project/DECISIONS.md`, and `docs/archive/PROJECT_STATE_v1.4_PRE_ENV01.md` in the audited commit.

---

**Disposition:** Four reproducible findings recorded. No documented DEC-25/DEC-26 non-sandbox disclosure or cosmetic issue is reported as a defect. Native Windows acceptance remains outstanding.