# Misora/Reviews/v169_audit/2027-01-01_Seg14_AutoStory_Config_Launcher_Dashboard_Qwen.md

Segment 14 — Blind adversarial audit of `ImaterialC/Misora-Editor` @ `main` (`8ced16c5a67a`, `v1.6.9`).
Scope (no UnityPy): `core/story_kyouka.py`, `story.bat` (canonical unsplit @ `8ced16c5a67a`); monoliths `core/story_config.py`, `core/story_launcher.py`, `core/story_dashboard.py` via Riri slice indexes @ `83794b7d0d3e`.

Methodology / provenance:
- Canonical `story_kyouka.py` reconstructed byte-exact (21749 B / 527 lines) and `story.bat` byte-exact (270 B / 11 LF lines, verified by base64 decode of the GitHub blob).
- `story_dashboard.py` reconstructed byte-exact (36988 B / 809 lines); `_UNIFIED_PAGE` begins L309, `<script nonce>` L406.
- `story_config.py` reconstructed from main (50490 B / 1189 lines vs canonical 50491 / 1188 — a single blank-line drift inside the slice‑02 region; slice‑01 line numbers L1–417 are exact, slice‑02/03 numbers below may carry +1).
- `story_launcher.py` line numbers follow the slice "Orig Lines" map (1–2435).
- Sandbox: Python 3.10.9 (target 3.12); `hashlib.file_digest` polyfilled; out-of-scope siblings (`story_files`, `story_family`, `story_parallel`, `story_resilience`, `story_progress`, `story_worker`, `boot_guard`) stubbed. No JS runtime (node/deno/quickjs absent) → dashboard JS is SOURCE-OBSERVED (brace/paren/bracket balance = 0); Python render/escape/CSP and the live loopback HTTP server were executed for real. Windows-only paths (`_win32_lock_fd`, `clip.exe`, `py`) are SOURCE-OBSERVED.
- Labels: `PROVEN-IN-SANDBOX` = executed against reconstructed canonical source; `SOURCE-OBSERVED` = read from source, not executed.

---

## 1. BUG (P0/P1/P2)

### [BUG-S14-01] P1 — CSP nonce-only `style-src` blocks every inline `style=` attribute in the unified dashboard — PROVEN-IN-SANDBOX
- Where: `core/story_dashboard.py` `render_unified` L84–105 (CSP string L91–95); `_UNIFIED_PAGE` L309; `<meta http-equiv="Content-Security-Policy" content="@CSP@">` L311; `<style nonce="@NONCE@">` L313; inline attrs L364 `style="margin:0"`, L367 `style="cursor:pointer"` + `style="width:auto"`, L383/L385 `style="margin:0"`.
- Evidence: rendered offline+live HTML for a 150-batch Hybrid run; extracted CSP = `default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'nonce-…'; script-src 'nonce-…'` (+`connect-src 'self'` when live). No `unsafe-inline`, no `unsafe-hashes`, no `style-src-attr`. Static markup carries 5 `style="…"` attributes.
- Mechanism: per CSP3 a nonce authorizes `<style>` elements, not `style` attributes; `style-src-attr` falls back to `style-src` and a nonce never matches an attribute → all 5 attrs are refused. The `input{width:min(100%,340px)}` rule then makes the auto-refresh checkbox 340 px wide, wrecking the header live-bar; `.controls` margin reset and `cursor:pointer` are dropped.
- Impact: functional rendering/UX degradation on every open (file:// and loopback). Not a security hole (CSP is stricter than needed).
- Fix: move the five inline styles into the nonce’d `<style>` block (`.controls.flush{margin:0}`, `#autoWrap{cursor:pointer}`, `#chkAuto{width:auto}`), or add `style-src-attr 'unsafe-inline'` (weaker; prefer classes).
- Repro: `render_unified([view])` → `"unsafe-inline" not in csp` and `len(re.findall(r'style="', html)) == 5`.

### [BUG-S14-02] P2 — Sequential `str.replace` template injection: literal `@LIVE_CONFIG@` in any snapshot string corrupts the snapshot JSON and leaks the loopback token into persisted HTML — PROVEN-IN-SANDBOX
- Where: `core/story_dashboard.py` `render_unified` L100–105 (`.replace("@CSP@",…)→…("@NONCE@",…)→…("@SNAPSHOT@",…)→…("@LIVE_CONFIG@",…)`); `_json_script_payload` L79–81. Persisted via launcher `_open_unified_dashboard` / `handoff` → `latest_dashboard.html`.
- Evidence: episode title `EVIL @LIVE_CONFIG@ MARKER` rendered with `live_config={"live":True,"apiUrl":"/api/health","token":"TOK123"}` → snapshot `<script id="snapshot">` block contains `TOK123` + raw live-config JSON and no longer parses (`json.loads` → `JSONDecodeError: Expecting ',' delimiter`). The first JS line `let state=JSON.parse(byId("snapshot").textContent)` (L408) then throws → whole dashboard dead.
- Mechanism: `str.replace` is global; the `@LIVE_CONFIG@` pass runs after the snapshot is spliced, so any sentinel occurrence inside game/user strings (titles, reasons, prompts, folder paths) is substituted with unescaped JSON mid-string. `@CSP@`/`@NONCE@` are safe only by ordering accident.
- Severity: P2 robustness/DoS (needs the literal sentinel in data); token “leak” is into the same user’s local HTML but is persisted to disk.
- Fix: single-pass substitution (`re.sub` callback over `@CSP@|@NONCE@|@SNAPSHOT@|@LIVE_CONFIG@`, or `string.Template`), or escape sentinels in payloads before splicing. Add regression test with `@LIVE_CONFIG@` in a title.

### [BUG-S14-03] P2 — `checkHealth` stale-run notice latches after recovery — SOURCE-OBSERVED (JS not executed; no JS runtime)
- Where: `core/story_dashboard.py` `_UNIFIED_PAGE` `checkHealth` L763–793; notice logic L775–783; banner render L483–484.
- Analysis: when the selected run disappears, `staleNotice="Run X was reset or removed. Switched to active run Y."`. On later successful polls the only clearing branch is `else if(staleNotice && staleNotice.startsWith("Live session ended"))`; the “Run … was reset” notice lacks that prefix and, once the new `selectedRun` exists, the first branch is skipped → the reset banner persists forever after full recovery. Symmetric latch possible for “Live session ended” after a run-switch.
- Fix: clear `staleNotice` unconditionally at the top of a successful poll (or track notice kind).

### [BUG-S14-04] P2 — `validate_output_subdir` neither collapses repeated separators nor itself rejects drive-qualified subpaths — PROVEN-IN-SANDBOX (config-level) / SOURCE-OBSERVED (downstream)
- Where: `core/story_config.py` `validate_output_subdir` L110–124 (`normalized = str(raw).strip().replace("\\","/").rstrip("/")`).
- Evidence: `"Auto\\Misora"→"Auto/Misora"`, `"Auto/Misora/"→"Auto/Misora"` (good); but `"Auto//Misora"→"Auto//Misora"` (empty middle segment survives; per-segment loop only checks dot-prefix/ignored names, `"".startswith(".")` is False). `"C:\\abs"→"C:/abs"` accepted by config-level logic (segments `C:`,`abs` pass); final rejection depends on out-of-scope `story_files.validate_safe_relative_path`. On Windows `Path(base)/"C:/abs"` would reset to drive root if it reached joining.
- Impact: low in practice (pathlib collapses `//`; real validator likely rejects `C:/abs`) → P2 defense-in-depth: reject segments containing `:`, collapse `//`, reject empty segments.

### [BUG-S14-05] P2 — `story.bat` leaves console code page changed; no `py` fallback; LF-only — SOURCE-OBSERVED (Windows batch not executable in sandbox)
- Where: `story.bat` L3 `chcp 65001 >nul 2>&1`, L7 `py -3.12 -B -W error::SyntaxWarning -m core.story_workflow %*`, L9–10 pause only when no args + non-zero exit.
- Analysis: `chcp` is console-global; `setlocal` does not restore it → user’s cmd stays on 65001 after exit. Missing `py`/3.12 fails with the launcher’s message; with args there is no pause. File is LF-only (verified 270 B / 11 LF lines); cmd tolerates straight-line scripts but this is fragile if `goto`/labels are added later. No functional break proven.
- Fix: capture/restore prior code page (`for /f … in ('chcp') …`), optional `python -3.12` fallback, normalize to CRLF.

### Clean bills of health (probed, no bug) — PROVEN-IN-SANDBOX
- `story_kyouka._decode_strict_json` L139–158: empty/whitespace/truncated/NaN/Infinity/1e999/duplicate-key/lone-surrogate/non-object/bad-UTF-8/2000-deep all raise `ValueError`; valid object passes. `validate_timeout` L94–97 rejects 9/3601/True/300.0/"300".
- `story_config.load_misora_config` L155–168: UTF-8 BOM accepted (`utf-8-sig`); cp1252 bytes rejected with clear `ValueError`; truncated/non-object rejected; missing → `{}`.
- `story_config.manifest_rows` L693–708 / `select_targets` L658–690: non-story filtered; duplicate SID/short MD5/empty rejected; range/prefix/all/new correct; reversed/wrong-width ranges rejected.
- `story_config._read_kyouka_inventory`/`_load_kyouka_inventory` L823–858: corrupt cache rejected; cross-CDN-root → `(None,{},{})`; `schema_version≠1` rejected. Defaults verified (400000/120000/18000/25000/18000/300/0/Auto/Misora); out-of-range/bool rejected by `WorkflowPaths.__post_init__`.
- `story_dashboard` loopback (L125–235, 238–307): GET / 200; `/api/health` no/wrong token 401, correct 200; `Sec-Fetch-Site: cross-site` 403; duplicate `X-Misora-Token` 401; POST/PUT/DELETE/PATCH/OPTIONS 405 + `Allow: GET`; HEAD 405 no body; `Host: evil.com` 403; `Host: localhost:<port>` 200; unknown 404; clean `stop()`. XSS (`</script><script>alert("XSS")</script>`, backticks, quotes, `<img onerror>`, `&`, CJK/emoji) neutralized by `_json_script_payload` (`<,>,&→\u003c/\u003e/\u0026`, `ensure_ascii`) + textContent-only DOM. 150 batches / 300 wXX segments / 300 aXX groups render; snapshot JSON parses.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### [OVERENG-S14-01] Hand-rolled Win32 `LockFileEx` via ctypes beside fcntl — SOURCE-OBSERVED
`core/story_config.py` `_win32_lock_fd` L730–762 + `lock` L765–816: full `_OVERLAPPED` struct, argtypes/restype wiring, `GetLastError` fallback to dodge the `msvcrt.locking` 10 s sleep; ~85 lines of FFI for one advisory lock. `msvcrt.locking(fd, LK_NBLCK, 1)` + short retry, or `O_EXCL` lockfile + stale-PID probe, is far less surface. The `.lock.info` sidecar is nice UX but duplicates OS-lock state. Keep only if zero-sleep is a hard requirement.

### [OVERENG-S14-02] Five-budget token taxonomy with overlapping ranges — SOURCE-OBSERVED
`core/story_config.py` L36–47 + `story_launcher.py` `_settings` “tokens” branch: agent 400000 / aXX 120000 / hybrid 18000 / zip 25000 / web 18000, two validators, three UI labels (bXX/aXX/wXX) + ZIP/WEB. The aXX “sub-group” uses the generic batch validator (4000..500000) while its default sits in the agent tier’s mental model. Heavy knob surface for a $0-budget local pipeline; consider two numbers (agent cap, web/zip cap) + fixed sub-group fraction.

### [OVERENG-S14-03] 500-line inline HTML/CSS/JS template with manual placeholder splicing — SOURCE-OBSERVED
`core/story_dashboard.py` `_UNIFIED_PAGE` L309–809. Offline/no-assets is a good constraint, but the `.replace` chain (L100–104) caused BUG-S14-02 and the hand-written CSP disagrees with the markup (BUG-S14-01). A single-pass tokenizer + a build-time “every style attr is CSP-covered” check would catch both. The nested batch→agent_groups→segments rendering itself is justified for 150 batches (not overeng).

### [OVERENG-S14-04] `_run_kyouka_streaming` dual reader threads + overflow Event + spinner polling — SOURCE-OBSERVED
`core/story_kyouka.py` L188–276: two daemon threads, live 32 MiB cap, stderr last-line extraction, terminate→wait(2)→kill, `progress()` TypeError fallback. `subprocess.run(capture_output, timeout)` + post-hoc size check gives most guarantees; the streaming complexity is only warranted by the launcher’s live spinner. Acceptable, but note maintenance cost.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

### 3.1 Security posture is strong — keep it, but test it
Loopback peer-IP + Host allowlist + single-token `compare_digest` + `Sec-Fetch-Site` + read-only method whitelist is a genuinely good local-health design; snapshot escaping is correct. Saran: add a stdlib `unittest` asserting (a) no `style=` survives outside the nonce’d `<style>`, and (b) a title containing `@LIVE_CONFIG@` still yields a parseable snapshot. Both §1 bugs are one test away from being caught.

### 3.2 Launcher UX
`choose`/`_confirm_preflight` (W/B/G toggles, CLI-override locks, UX-13…20 comments) shows real care. Nits: (a) `_settings` re-resolves paths every loop when `args is not None` — cache until a save changes state; (b) `_installed_action`/`_confirm_batch` accept only `y` while other prompts accept `y`/`yes` — inconsistent muscle memory. Neither is a bug.

### 3.3 Config normalization
`normalize_workflow_config` preserves unknown keys (verified `unknown_key:5` passes) — good forward-compat, but a typo’d budget key is silently kept. Saran: non-fatal warning on unknown `story_workflow` keys at load so misconfiguration surfaces before dispatch.

### 3.4 Windows-first ergonomics
`PYTHONUTF8=1` + `chcp 65001` + `-W error::SyntaxWarning` is right for a JP-text pipeline; cp1252 rejection (verified) is correct and names the file. Saran: add “save as UTF-8” to that error string and restore the console code page on exit (§1.5).

### 3.5 Methodology & limits (blind audit)
Canonical kyouka/bat byte-verified; dashboard byte-exact; config within 1 B/1 line (slice‑01 lines exact, slice‑02/03 may be +1); launcher lines per slice map. Python 3.10 sandbox with stubbed siblings and `file_digest` polyfill; no JS runtime → JS SOURCE-OBSERVED (balance check 0), Python render/CSP/HTTP executed; Windows-only paths SOURCE-OBSERVED.

### 3.6 Verdict
Segment 14 is healthy: the Kyouka JSON client and config loader passed every corruption probe; loopback auth is sound. The two real defects live in the dashboard’s hand-spliced template layer (CSP/style mismatch P1, placeholder injection P2) and are cheap to fix via single-pass substitution + a CSS-class refactor. Add the two regression tests and this segment is Feature-Freeze-ready.