# Blind Adversarial Audit — Segment 11

**Source:** ImaterialC/Misora-Editor, main, `8ced16c5a67a0bab8b144685a136009941e8a8e9` (v1.6.9)  
**Review date:** 2027-01-01  
**Execution:** Linux headless; canonical source fetched at the pinned commit. No UnityPy, GUI, proprietary ATLAS DLL, Windows process APIs, or native Windows DPAPI runtime was used.

**Evidence labels:** PROVEN-IN-SANDBOX means a focused executable probe or source-faithful reduced harness reproduced the behavior in this Linux sandbox. SOURCE-OBSERVED means the finding follows directly from the pinned implementation but depends on a Windows/native/runtime condition that could not be executed here.

## 1. BUG (P0/P1/P2)

### BUG-11-01 — P1 — LLM plaintext-HTTP guard can be bypassed with credentials in the URL

**Evidence: PROVEN-IN-SANDBOX**

- [core/mtl_engine.py:175-200 — _validate_llm_endpoint_url](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_engine.py#L175-L200)
- [core/mtl_engine.py:547-582 — MTLEngine._translate_llm](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_engine.py#L547-L582)

_validate_llm_endpoint_url rejects non-loopback HTTP only when the separate api_key argument is non-empty. It parses the hostname and port but never rejects URL userinfo or inspects the query string. _translate_llm then uses that URL as the request endpoint, preserving its query string. Consequently, a URL such as http://example.com/v1?api_key=URL_SECRET is accepted when llm_api_key is empty, and the query credential is sent to a non-loopback host over plaintext HTTP. This defeats the stated credential-bearing plaintext-HTTP guard. The HTTPS redirect validator repeats the same incomplete predicate.

**Probe:** a source-faithful copy of the validator accepted a non-loopback HTTP URL containing ?api_key=URL_SECRET with an empty separate key; it rejected the same host when the separate key was populated. Numeric loopback HTTP and ordinary HTTPS remained accepted.

**Fix:** reject URL userinfo, and reject credential-bearing query parameters on non-loopback HTTP (preferably reject credentials embedded in URLs altogether and require the dedicated API-key field). Add regression cases for userinfo and common query credential names.

### BUG-11-02 — P2 — Logger close can silently discard a queued entry and still return True

**Evidence: PROVEN-IN-SANDBOX (source-faithful concurrency harness)**

- [core/logger.py:89-107 — MisoraLogger._file_writer_loop](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/logger.py#L89-L107)
- [core/logger.py:122-192 — MisoraLogger.close](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/logger.py#L122-L192)

After a drain timeout, close sets _stop_event (lines 156-158). If the writer subsequently dequeues a pending LogEntry, _file_writer_loop sees the stop flag, calls task_done(), and exits without writing or incrementing dropped_on_close_count (lines 99-101). The close-side drain only counts entries still in the queue (lines 167-180). In this interleaving the skipped entry is no longer present to count, dropped remains zero, the writer has exited, and close returns True (lines 181-192), despite the documented True == all entries drained contract.

**Probe:** held the first write in flight, enqueued a second entry, forced close into its timeout path, then released the writer. The second entry was dequeued and skipped; close returned True, dropped_on_close_count stayed zero, and the queue's unfinished-task count reached zero.

**Fix:** make the worker report each stop-flag-skipped non-sentinel entry to a synchronized dropped counter/result, and make close return False whenever any entry was abandoned. Preserve correct task accounting for the sentinel and entries skipped after the stop flag.

### BUG-11-03 — P2 — EUC-JP MeCab dictionaries do not preserve characters outside the selected charset

**Evidence: PROVEN-IN-SANDBOX (branch-equivalent encoding probe)**

- [core/mecab/supervisor.py:50-60 — normalize_mecab_charset supported metadata context](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mecab/supervisor.py#L50-L60)
- [core/mecab/supervisor.py:967-970 — MecabSupervisor.tokenize_line strict encoding](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mecab/supervisor.py#L967-L970)
- [core/mecab/formatter.py:157-187 — split_cp932_encodable](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mecab/formatter.py#L157-L187)
- [core/mecab/formatter.py:536-557 — format_mecab_text charset routing](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mecab/formatter.py#L536-L557)

The MeCab metadata parser supports euc-jp, and the supervisor strictly encodes each input line using the probed charset. The formatter, however, only splits unencodable characters when the charset is a CP932 alias (lines 536, 549). For EUC-JP it passes the entire plain span to MeCab. A span containing otherwise valid Japanese text plus a character not representable in EUC-JP (for example, an emoji) therefore raises UnicodeEncodeError in the supervisor and fails the whole formatting operation. The CP932 path already has the intended behavior: encodeable runs go to MeCab and non-encodeable characters are kept verbatim.

**Probe:** for EUC-JP and かな😀, the formatter branch kept the entire span in a single encodable run; the subsequent strict EUC-JP encode raised UnicodeEncodeError. The CP932 control split the same text into a Japanese run and a verbatim emoji run.

**Fix:** generalize the run splitter to accept the active charset (rather than hard-code CP932), and apply it to every non-UTF-8 backend charset before chunking/tokenization. Add an EUC-JP regression fixture asserting exact surface parity and preserved unencodable spans.

### BUG-11-04 — P2 — Non-finite persisted timeout can disable the ATLAS request deadline

**Evidence: SOURCE-OBSERVED; numeric boundary confirmed in sandbox**

- [core/mtl_engine.py:354-356 — MTLConfig.from_dict timeout loading](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_engine.py#L354-L356)
- [core/mtl_plugins/atlas_supervisor.py:400-418 — AtlasSupervisor.translate_span deadline creation](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/atlas_supervisor.py#L400-L418)
- [core/mtl_plugins/atlas_supervisor.py:371-380 — _send_and_wait deadline loop](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/atlas_supervisor.py#L371-L380)

MTLConfig.from_dict accepts any int/float timeout without math.isfinite or a range check. A persisted JSON number such as 1e309 is accepted by Python's JSON decoder as positive infinity. AtlasSupervisor.translate_span computes max(1.0, float(timeout_sec or 12.0)); infinity survives, so its deadline is infinity. _send_and_wait then never reaches its rem <= 0 timeout branch if a worker stays alive but stops responding. The settings widget's ordinary 3-60 second range is not a load-time integrity check and does not protect edited or malformed persisted configuration.

**Probe:** Python's JSON decoder converted 1e309 to inf; the corresponding deadline remained infinite after advancing the monotonic clock.

**Fix:** validate finite, bounded numeric settings in MTLConfig.from_dict (and at the supervisor boundary as defense in depth). Reject or normalize NaN and infinities before they reach deadlines.

### BUG-11-05 — P2 — A stuck native Python MeCab call can block application teardown indefinitely

**Evidence: SOURCE-OBSERVED**

- [core/mecab/python_backend.py:85-105 — PythonMecabBackend.tokenize_line](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mecab/python_backend.py#L85-L105)
- [core/mecab/python_backend.py:121-125 — PythonMecabBackend.shutdown](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mecab/python_backend.py#L121-L125)
- [core/mecab/runtime.py:602-636 — MecabRuntime.shutdown](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mecab/runtime.py#L602-L636)

tokenize_line holds the backend RLock while invoking fugashi's native tagger or MeCab.Tagger.parse. shutdown needs the same lock to mark the backend closed and drop the tagger. MecabRuntime.shutdown calls python_backend.shutdown synchronously (line 626) before its worker-thread join timeout (line 631). If the native call is stuck, the teardown caller blocks waiting for the RLock; the later 1.5-second join limit does not bound this earlier wait. Unlike the supervised executable backend, an in-process native extension cannot be terminated safely from another thread.

**Fix:** if bounded shutdown is a hard requirement, isolate the Python binding in a killable worker process. Otherwise document that this backend has a non-interruptible native-call teardown limitation and avoid claiming deterministic bounded teardown for it.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### OVERENG-11-01 — Generic contained-process environment is too restrictive for Custom Offline CLI

**Evidence: SOURCE-OBSERVED**

- [core/win32_process.py:462-481 — spawn_contained_process environment construction](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/win32_process.py#L462-L481)
- [core/mtl_plugins/custom_cli_plugin.py:79-103 — Custom CLI spawn path](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/custom_cli_plugin.py#L79-L103)

The shared Win32 launcher passes an environment block containing only SystemRoot. This is a defensible isolation default for the fixed ATLAS/MeCab worker environment, but the same helper is used for arbitrary user-selected Custom Offline CLI executables. Common command-line tools may depend on PATH, TEMP/TMP, USERPROFILE, or application-specific variables and will fail in ways unrelated to their configured argv. This makes the generic CLI integration unexpectedly brittle.

**Suggestion:** keep the strict default for bundled/native bridges, but allow Custom CLI to opt into a documented, explicit environment allowlist (or a clear inherit-environment setting tied to its saved consent identity). Do not silently inherit the entire environment without a user-facing trust choice.

## 3. OPINI / KRITIK / SARAN (OPINION)

### OPINION-11-01 — Clarify the Custom CLI trust boundary: consent is not a sandbox

**Evidence: SOURCE-OBSERVED**

- [core/mtl_plugins/custom_cli_plugin.py:1 — module contract](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/custom_cli_plugin.py#L1)
- [core/mtl_plugins/custom_cli_plugin.py:58-103 — executable validation and spawn](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/custom_cli_plugin.py#L58-L103)
- [core/mtl_plugins/custom_cli_plugin.py:167-203 — consent-bound invocation](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/custom_cli_plugin.py#L167-L203)

The argv list plus shell=False prevents shell metacharacters from becoming shell syntax, and consent is bound to the executable/arguments/protocol identity. However, the executable still runs with the user's rights. Win32 Job Object containment is for process lifecycle/descendant cleanup, not a filesystem, network, privilege, or token sandbox. The module's opening comment says the selected program runs with the user's rights; keep that disclosure prominent in the UI and consent text.

### OPINION-11-02 — Use the ATLAS output length only after confirming the native ABI contract

**Evidence: SOURCE-OBSERVED**

- [core/mtl_plugins/atlas_worker.py:143-162 — AtlasEngine.translate](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/atlas_worker.py#L143-L162)

TranslatePair receives a pointer to a size_t output parameter, but the worker ignores size.value and calls ctypes.string_at(outp.value) with no explicit length. If the documented ABI guarantees a NUL-terminated result, this may be correct; if size is the returned byte length, using it would avoid relying on termination and would bound the read. Verify the vendor ABI before changing this; do not assume the parameter's meaning from the Python signature alone.

### OPINION-11-03 — Path checks remain vulnerable to same-user filesystem races

**Evidence: SOURCE-OBSERVED**

- [core/mtl_plugins/custom_cli_plugin.py:58-76 — validate_executable](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/mtl_plugins/custom_cli_plugin.py#L58-L76)
- [core/win32_process.py:473-484 — CreateProcessW by path](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/core/win32_process.py#L473-L484)

The implementation validates path components and reparse points before launching, but it does not pin the inspected file by an open handle or file identity through CreateProcessW. A process with write access to the selected directory could replace the executable between validation and launch. This is a narrow same-user/local-race threat, not a demonstrated remote exploit; decide whether that threat belongs in the trust model before adding more machinery (for example, verify file identity/hash immediately before launch and recommend non-user-writable executable directories).

### Checks that held up

- **Offline HTTP transport:** the URL validator accepted numeric loopback IPv4/IPv6 and rejected DNS names (including localhost), non-loopback addresses, userinfo, port 0, IPv6 zone IDs, and fragments. Source review confirmed proxy disabling, redirect rejection, default certificate verification, consent recheck before I/O, request/response caps, and a shared read deadline. No bypass was found in this transport.
- **Custom CLI argument/path guards:** JSON argument parsing rejects NULs and malformed/non-array input; canonical identity rejects traversal; the launch passes an argv list with shell=False. The source-faithful argv probe kept shell metacharacters inside one argument and rejected NUL/traversal cases. The executable itself was not spawned in this Linux probe.
- **Quick Launch URL validator:** source-faithful probes accepted HTTPS and loopback HTTP, and rejected remote HTTP, userinfo, noncanonical numeric hosts, unspecified IPs, port 0, whitespace/control characters, and javascript URLs.
- **DPAPI:** mocked CryptProtectData failure raised DPAPISecurityError instead of returning plaintext; mocked CryptUnprotectData failure preserved the ciphertext and warned. Native Windows DPAPI was not executed.
- **TagMasker:** collision avoidance selected IDs not already present in literal marker-like source text; strict unmask restored exact source and rejected missing and duplicate generated markers.
- **PE validation:** synthetic x86/x64 CUI headers passed and a GUI-subsystem image was rejected. This covered the pure PE parser only; CreateProcessW, Job Object setup, handle transfer, and cancellation races were not run on Windows.
- **MeCab formatter:** exact-surface fallback and protected-span logic were source reviewed; the EUC-JP unencodable-span case above is the exception found.
- **Setup wizard, Win32 chrome/clipboard, boot guard, and font manager:** source reviewed for path validation, ownership checks, bounded retries, crash logging, SFNT bounds, and private-font cleanup. No independently reproducible defect was established in this pass.

**Execution limits:** no full application run or full test suite was performed. The Windows-only process/clipboard/chrome/font paths, actual DPAPI, actual MeCab native libraries, and ATLAS DLL were not executable in this Linux headless sandbox. All unexecuted platform behavior is explicitly marked SOURCE-OBSERVED rather than represented as a successful runtime test.
