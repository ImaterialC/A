# Misora/Reviews/v169_audit/2027-01-01_Seg11_MTL_Plugins_MeCab_Security_Win32_Qwen.md

Blind adversarial audit — Segment 11
Repo: ImaterialC/Misora-Editor @ main 8ced16c5a67a0bab8b144685a136009941e8a8e9 (v1.6.9)
Scope: no UnityPy, Linux headless. Monolith line numbers cited from the Riri slice indexes (base 8ced16c); unsplit-file line numbers from the commit raw source. Sandbox replicas rebuilt from GitHub API base64 at 8ced16c and git-blob-sha1-verified where the full blob was retrievable; oversized blobs truncated by the fetch tool were reconstructed from raw text + slice files and cross-checked against the authoritative source. Windows-only paths (win32_process spawn, atlas/mecab supervisors, win_chrome, win_clipboard) are SOURCE-OBSERVED.

Citation basis: PROVEN-IN-SANDBOX = executed in the Linux sandbox against a sha-verified (or source-cross-checked) replica. SOURCE-OBSERVED = read from the commit source, not executed.

---

## 1. BUG (P0/P1/P2)

### BUG-11.1 [P2][PROVEN-IN-SANDBOX] TagMasker.mask leaves orphan `[/rub]`, empty `[rub:]…[/rub]`, and bare `\r` UNPROTECTED
- core/ngui_tags.py `TagMasker.TOKEN_REGEX` L128–138, `TagMasker.mask` L144–166.
- The ruby alternative is `\[rub:[^\]]+\](?:.*?)\[/rub\]` (requires a NON-empty annotation and a complete closing tag). There is no standalone `[/rub]` alternative, and the EOL alternative is `\r\n|\r?\n` (bare CR not covered).
- Sandbox (replica of ngui_tags.py):
      mask("[rub:a]x[/rub] tail [/rub]") -> ('__M_0__ tail [/rub]', {'0': '[rub:a]x[/rub]'})
      mask("[rub:]base[/rub]")           -> ('[rub:]base[/rub]', {})
      mask("a\rb")                       -> ('a\rb', {})
- Impact: orphan closing ruby tags, empty-ruby spans, and bare CR are handed to the MT engine verbatim and can be dropped/normalized, corrupting NGUI markup on unmask. core/mecab/formatter.py L26–33 explicitly widens `[rub:[^\]]+\]`→`[rub:[^\]]*\]` ("allow empty [rub:]…[/rub] spans as well"), proving the mask gap is known but unfixed in the MTL path.
- Fix: add standalone `[/rub]` and empty-annotation ruby alternatives to TOKEN_REGEX; cover bare `\r` in the EOL alternative (align with formatter `_EOL_RE = \r\n|\r|\n`).

### BUG-11.2 [P2][PROVEN-IN-SANDBOX] TagMasker.unmask(strict=True) fails OPEN on foreign/invented markers; MTLEngine.translate has no output marker post-check for LLM/Google/DeepL
- core/ngui_tags.py `TagMasker.unmask` L199–228; core/mtl_engine.py `MTLEngine.translate` L377–455 (demask step ~L446–452).
- strict unmask skips keys not in tag_map when building `order`/`seen`, then only asserts `len(seen)==len(tag_map)` and `count==len(tag_map)`. An engine-invented `__M_99__` (not in the map) is neither restored nor rejected.
- Sandbox:
      unmask("__M_0__ __M_99__", {"0":"[b]"}, strict=True) -> '[b] __M_99__'   (no raise)
      unmask("no markers", {"0":"[b]"}, strict=True)        -> RuntimeError missing protected tag marker
      unmask("__M_0__ __M_0__", {"0":"[b]"}, strict=True)   -> RuntimeError duplicated protected tag marker
- MTLEngine.translate pre-checks `_MARKER_COLLISION_RE` on INPUT only for ATLAS/CLI (L416–420); for LLM/Google/DeepL it returns the strict-unmask result with no foreign-marker scan, so stray `__M_<n>__` tokens leak into final text.
- Fix: in strict unmask, reject any `__\s*[Mm]_\s*\d+\s*__` occurrence whose key is not in tag_map; add a uniform output marker-integrity check in MTLEngine.translate for all engines.

### BUG-11.3 [P2][PROVEN-IN-SANDBOX] scrub_secrets query-secret pattern is too narrow — `apikey` / `password` / `secret` / `auth` leak in diagnostics
- core/mtl_plugins/__init__.py `_QUERY_SECRET_RE` L29–33, `scrub_secrets` L36–52.
- Pattern only matches `api_key|auth_key|key|token|access_token` after `[?&]`.
- Sandbox:
      scrub_secrets("https://x/?apikey=SECRET123")   -> 'https://x/?apikey=SECRET123'    (NOT redacted)
      scrub_secrets("https://x/?password=SECRET123") -> '…password=SECRET123'            (NOT redacted)
      scrub_secrets("https://x/?secret=SECRET123")   -> '…secret=SECRET123'              (NOT redacted)
      scrub_secrets("https://x/?api_key=SECRET123")  -> '…api_key=[REDACTED]'            (ok)
      scrub_secrets("Authorization: Bearer SECRET")  -> 'Bearer [REDACTED]'              (ok)
- Impact: provider error payloads/URLs echoed through scrub_secrets can expose keys using common param names. custom_http_plugin passes known_secrets so its own token is safe, but sugoi/LLM error paths rely on the pattern.
- Fix: extend the alternation (apikey, api-key, password, secret, auth, code, client_secret) and keep the known_secrets literal pass.

### BUG-11.4 [P2][PROVEN-IN-SANDBOX] security.protect_secret is fail-OPEN on non-Windows (returns plaintext); "DPAPI fail-closed" holds only on Windows
- core/security.py `protect_secret` L33–77 (non-Windows return L43–44), `unprotect_secret` L80–131 (returns ciphertext L90–91, L121, L128), `DPAPISecurityError` L15.
- Sandbox (Linux):
      protect_secret("sk-abc123")      -> 'sk-abc123'          (plaintext stored)
      unprotect_secret("dpapi:QUJD")   -> 'dpapi:QUJD'         (ciphertext preserved)
      protect_secret("dpapi:QUJD")     -> 'dpapi:QUJD'         (no re-encrypt)
- On Windows a CryptProtectData failure raises DPAPISecurityError (fail-closed, correct). On non-Windows the function silently returns plaintext, contradicting the Rule-17 "fail-closed" expectation for any cross-platform/dev/CI use.
- Fix: raise (or require an explicit opt-in) on non-Windows instead of returning plaintext; document the dev fallback loudly.

### BUG-11.5 [P2][SOURCE-OBSERVED] LLM / DeepL send paths transmit unresolved `dpapi:` ciphertext as credentials on decrypt failure (no dpapi guard)
- core/mtl_engine.py `_translate_llm` L547–587 (Authorization: Bearer cfg.llm_api_key.strip()), `_translate_deepl` L497–534 (DeepL-Auth-Key), `MTLConfig.from_dict` L307–357 (auto unprotect_secret); core/security.py `unprotect_secret` L121/L128 returns ciphertext on failure.
- custom_http_plugin.translate explicitly rejects tokens starting with "dpapi:"; the LLM and DeepL paths do not. If DPAPI decryption fails (profile move, machine change), from_dict leaves cfg.llm_api_key == "dpapi:…" and the engine sends that ciphertext to the provider (auth failure + ciphertext exfiltration to a third party).
- Fix: add the same `dpapi:` fail-closed guard used by custom_http_plugin to _translate_llm/_translate_deepl/_test_deepl_usage.

### BUG-11.6 [P2][SOURCE-OBSERVED] logger.close() undercounts dropped entries (popped-and-discarded entry is not counted)
- core/logger.py `_file_writer_loop` (~L92–113: `if entry is None or self._stop_event.is_set(): task_done(); break`), `close` phase-2 drain (~L150–186).
- After close() sets _stop_event, the writer may pop a real entry, see stop_event, and discard it via task_done() WITHOUT writing. close() only counts items still remaining in the queue, so the popped-and-discarded entry is lost but not added to dropped_on_close_count. The "explicit dropped" accounting is therefore off by ≥1 under timeout abort.
- Fix: count the discarded in-flight entry (e.g., increment a writer-side dropped counter) or drain-before-stop.

### BUG-11.7 [P2][SOURCE-OBSERVED] logger lock-order inversion (_lock vs _writer_lock) can stall all producers ~2 s
- core/logger.py `log`/`_start_writer_thread_if_needed` (holds _lock, then acquires _writer_lock), `close` (holds _writer_lock across t.join(timeout=1.0) twice), `_write_entry_to_file` error path (acquires _lock).
- Cycle: producer holds _lock and waits _writer_lock (held by close); close joins the writer; the writer's file-error path waits _lock (held by producer). The two join(1.0) timeouts bound the stall (~2 s) rather than deadlocking forever, but every log producer (including the UI thread) blocks behind _lock for that window — violating the "never blocks the UI thread" contract.
- Fix: never hold _writer_lock while joining; establish a single lock order (_lock → _writer_lock) or move the writer error notification off _lock.

### BUG-11.8 [P2][SOURCE-OBSERVED] atlas_worker.translate ignores the TranslatePair `size` out-param (NUL-terminated overread)
- core/mtl_plugins/atlas_worker.py `_AtlasEngineSession.translate` (~L150–185): declares `size = ctypes.c_size_t()` and passes byref(size) to TranslatePair, then reads `ctypes.string_at(outp.value)` (NUL-terminated) instead of `ctypes.string_at(outp.value, size.value)`.
- If AtleCont.dll returns a non-NUL-terminated buffer with an explicit length, string_at overreads into adjacent memory (crash / garbage / info leak in the 32-bit worker). The size out-param exists precisely to avoid this.
- Fix: use the returned size; fall back to NUL-scan only when size==0.

### BUG-11.9 [P3][SOURCE-OBSERVED] setup_wizard.validate_glossary_v4_folder reaches into private `snapshot._index` and under-catches
- core/setup_wizard.py `validate_glossary_v4_folder` (~L190–210): `entry_count = len(snapshot._index)`; only `(ValueError, OSError)` are caught. If load_directory returns a snapshot without `_index`, AttributeError escapes the validator. `_discover_glossary_v4_dir` (~L212–245) calls `child.resolve()` catching only OSError (RuntimeError on a symlink loop is uncaught on some platforms).
- Fix: use a public count API; broaden except to (AttributeError, RuntimeError, OSError).

### BUG-11.10 [P3][SOURCE-OBSERVED] custom_cli._exchange finally-block kill() can mask the original exception
- core/mtl_plugins/custom_cli_plugin.py `_spawn.kill` L91–95 (`child.wait(timeout=2)`), `_exchange` finally L153–158.
- On POSIX, if killpg races (process already reaped by poll() → ProcessLookupError caught) but child.wait(timeout=2) raises subprocess.TimeoutExpired, that exception propagates from the finally block and replaces the original TimeoutError/ValueError. Edge-case, but it degrades diagnostics.
- Fix: wrap kill()/wait in try/except inside finally.

### BUG-11.11 [P3][SOURCE-OBSERVED] win32_process._poll_exit reports "finished" on WAIT_FAILED
- core/win32_process.py `_poll_exit` (~L505–520): `return res != _WAIT_TIMEOUT, None` treats any non-WAIT_TIMEOUT result (including WAIT_FAILED) as finished with code None. A failed wait could prematurely signal exit to the supervisor.
- Fix: treat WAIT_FAILED explicitly (return not-finished or raise).

### Verified-SOLID (no bug found) — PROVEN-IN-SANDBOX
- custom_cli_plugin.py guards: consent fail-closed on revoke (translate/check L167–186), symlink ancestor rejection + traversal + relative + NUL rejection (validate_executable L58–77, parse_arguments L24–35), timeout SIGKILL at 0.30 s (min(120,max(0.1,timeout)) L189; os.killpg L92), marker-tamper rejection (L199–202). All probes passed.
- http_transport.validate_offline_loopback_url: 25-case battery — rejects localhost/DNS/decimal/octal/hex/short-dotted/userinfo/IPv6-zone/port-0/backslash/fragment/whitespace/non-loopback; accepts 127.0.0.0/8 and [::1]. Proxy-free + redirect-free + deadline + byte caps intact.
- ai_prompt_presets.validate_quick_launch_url (L~234–329; _FORBIDDEN_RAW_CHARS L40, _DNS_LABEL_RE L41): 28-case battery — whitespace/control/backslash/quote/userinfo/port-0/over-range/non-canonical-IPv4/IDN-homograph/trailing-dot/percent/javascript/file all rejected; https allowed for valid hosts, http restricted to loopback. No bypass found.
- TagMasker.mask collision-skip works: literal "__M_0__" in source forces tag ids to start at 1 (used_ids pre-scan via _EXISTING_MARKER_ID_RE L141).

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- OVERENG-11.1 Two near-duplicate supervisors. core/mtl_plugins/atlas_supervisor.py (888 L) and core/mecab/supervisor.py (1043 L) reimplement the same machinery: _WorkerHandle reader threads, _acquire_slot FIFO waiters, generation/idle_seq idle timers, _send_and_wait/tokenize_line framing, consent re-checks at 4 boundaries. ~1900 lines of parallel logic that will drift. Extract a shared SingleFlightSupervisor base (slot + idle + generation + reader) and keep only the protocol/PE-validation deltas.
- OVERENG-11.2 logger.py complexity is the direct cause of BUG-11.6/11.7. A dedicated _file_queue + _writer_thread + _writer_lock + _stop_event + flush barrier + clear_log_file double-flush + dropped_on_close_count is a lot of state for an append-only debug log. The lock inversion and drop-undercount are costs of this design; a single queue with a sentinel and one lock would be simpler and correct.
- OVERENG-11.3 Triple consent redundancy in the CLI path. OfflinePluginRuntime._cli_identity AND cfg.custom_cli_trusted AND config_identity(cfg) recomputed every 20 ms inside _exchange.check (L170–186). Defensible for S1, but the per-tick identity re-serialization (json.dumps of exe+args+protocol) is wasteful; cache the identity and invalidate on config change (MTLConfig.__setattr__ already resets trust on exe/args/protocol change, mtl_engine.py L249–254).
- OVERENG-11.4 win32_process.spawn_contained_process is thorough but heavy for a translator worker: suspended CreateProcessW + PROC_THREAD_ATTRIBUTE_HANDLE_LIST + JOB_LIST + IsProcessInJob verification + KILL_ON_JOB_CLOSE + _terminate_and_close 1 s ActiveProcesses polling. The child environment is stripped to SystemRoot only (env_buf relies on ctypes' implicit extra NUL for double-NUL termination — correct but fragile). Justified by the "not a security sandbox" disclosure (mecab/config.py NON_SANDBOX_DISCLOSURE), but the polling teardown could be a single WaitForSingleObject on the job.
- OVERENG-11.5 formatter._WIDENED_PATTERN runtime guard. core/mecab/formatter.py L26–33 derives its protected regex from TagMasker.TOKEN_REGEX.pattern via string .replace and raises RuntimeError if the expected segment is absent. This is a brittle coupling to ngui_tags' internal regex text; a shared exported pattern constant would remove the runtime guard and the mask/formatter divergence behind BUG-11.1.
- OVERENG-11.6 _call_with_supported_kwargs + urlopen-patch bypass. mtl_engine.py L132–141 inspects signatures to forward kwargs, and _open_url_safe L115–129 falls back to plain urlopen whenever urllib.request.urlopen is not the stdlib original. The redirect hardening therefore silently disappears under any urlopen monkeypatch. The introspection helper is fine; the "harden only when unpatched" branch is an unpractical correctness trap (see OPINION).

---

## 3. OPINI / KRITIK / SARAN (OPINION)

- OPINION-11.1 Fail-closed must be uniform. DPAPI (BUG-11.4), the dpapi: send guard (BUG-11.5), and strict-unmask foreign markers (BUG-11.2) all fail open in specific paths while adjacent paths fail closed. Adopt one rule: any unresolved secret or unexpected marker aborts the operation, on every platform and every engine.
- OPINION-11.2 Make TagMasker the single source of protection truth. Export one compiled TOKEN pattern (covering orphan [/rub], empty [rub:], bare \r) consumed by both mask() and formatter; delete the _WIDENED_PATTERN string-replace guard. Add a foreign-marker rejection to strict unmask and a uniform output integrity check in MTLEngine.translate.
- OPINION-11.3 Simplify logger to one lock + one queue + sentinel; drain-before-stop and count every discarded entry. This removes BUG-11.6/11.7 by construction and honors the "never blocks the UI thread" contract.
- OPINION-11.4 Unify the supervisors (OVERENG-11.1). The mecab supervisor's validate_resolved_path_with_dotdot_no_reparse (L148–198) — validating every prefix BEFORE stepping over '..' — is genuinely good and should be preserved in the shared base; the atlas path validation (validate_no_reparse_points L56–65) is the weaker cousin.
- OPINION-11.5 atlas_worker should honor the TranslatePair size out-param (BUG-11.8). The FD1→FD2 stdout isolation (_isolate_protocol_pipes) and the bounded NDJSON protocol are well done; the string_at overread is the one native-memory footgun.
- OPINION-11.6 Remove the _open_url_safe urlopen-patch bypass (OVERENG-11.6). Redirect hardening should not be conditional on whether a test patched urlopen; inject an opener explicitly instead of sniffing the global.
- OPINION-11.7 setup_wizard should not touch snapshot._index (BUG-11.9) and should broaden exception handling around resolve()/loader calls. The delegation to inject_workflow.validate_inject_destination_dir (rejects UNC/device/ADS/reserved/trailing-dot-space/'..'/reparse) is solid and worth keeping as the canonical path gate.
- OPINION-11.8 Positive notes worth keeping: custom_cli's shell=False + start_new_session + killpg + per-tick consent + marker integrity is a model CLI sandbox; the offline loopback validator and Quick Launch validator are genuinely fail-closed; sugoi's YOJET/Libre routing + legacy fallback re-checks consent before the fallback; atlas_plugin's CP932 compat mapping + strict pre-encode + marker integrity tail are correct. These are the patterns the weaker paths should converge toward.