# Wave 2 Implementation Plan — Security, Search ReDoS, XUAT Sync, Glossary v4 & MTL/MeCab/Logger Backend (`Seg 10 + 11`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Shared Integration Branch:** `fix/v1610-v169-audit-remediation` (stacks directly on top of Wave 1 commit)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Source Ledger:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md`
- **Scope:** `S10-B01..B09` and `S11-B01..B15` (with explicit ABI guardrail on `S11-B12` and XUnity parity guardrail on `S10-B06`).
- **Execution Discipline:** Coding + in-memory `compile()` + 1 local commit on `fix/v1610-v169-audit-remediation`. **ZERO** full Tier-2 runs, **ZERO** N-4 regeneration, **ZERO** push/PR.

---

## 0. Mandatory Guardrails & Agent Traps

1. **Rule 22:** ZERO `tkinter` imports anywhere in `core/**`.
2. **`TRAP-ABI` (`S11-B12` — `core/mtl_plugins/atlas_worker.py:143-185`):**
   - Do **NOT** blindly replace `ctypes.string_at(outp.value)` with `ctypes.string_at(outp.value, size.value)`! On 32-bit `AtleCont.dll`, `size` may represent capacity or wchar count rather than exact Shift-JIS byte length. Keep NUL-bounded decoding safely capped at `size.value` ONLY if `size.value > 0` (`raw = ctypes.string_at(outp.value, size.value).split(b"\x00", 1)[0]` if `size.value > 0` else `ctypes.string_at(outp.value)`), which prevents both overread AND trailing-NUL corruption! Verify with a note for Windows ATLAS Tier-3 QA.
3. **`TRAP-XUAT-PARITY` (`S10-B06` — `core/xunity_sync.py:217-236` & `core/xuat_index.py:90-101`):**
   - Inspect `tests/test_stab_w1_07_xuat_norm_escape_index.py` (MAP-063) BEFORE touching `escape_xuat_value` / `unescape_xuat_value`. Preserve 100% compatibility with XUnity.AutoTranslator's C# parser and existing MAP-063 test vectors; fix only genuine round-trip corruption that does not break MAP-063 (or document exact non-bijective XUnity wire constraint if XUnity itself forbids single `\n` literal).

---

## 1. Authorized File Allowlist (Wave 2)

`core/search_engine.py`, `core/xunity_sync.py`, `core/xuat_index.py`, `core/text_encoding.py`, `core/glossary_v4/masking.py`, `core/glossary_v4/catalog.py`, `core/mtl_engine.py`, `core/ngui_tags.py`, `core/mtl_plugins/__init__.py`, `core/mtl_plugins/atlas_supervisor.py`, `core/mtl_plugins/atlas_worker.py`, `core/mtl_plugins/custom_cli_plugin.py`, `core/mecab/formatter.py`, `core/mecab/python_backend.py`, `core/mecab/runtime.py`, `core/security.py`, `core/logger.py`, `core/setup_wizard.py`, `core/win32_process.py`, plus lean regression tests in `tests/test_bugfix_w3b_audit_hardening.py`, `tests/test_s9a_search_unicode.py`, `tests/test_glossary_v4_core.py`, `tests/test_mecab_ruby_headless_contract.py`, `tests/test_stab_w1_07_xuat_norm_escape_index.py`.

---

## 2. Surgical Implementation Specs

### Task W2-1 — Search ReDoS, XUAT Sync/Index & Glossary v4 (`Seg 10`: `S10-B01..B09`)
1. **`core/search_engine.py` (`S10-B01`, `S10-B07`, `S10-B08`):**
   - `validate_safe_regex_pattern` (`L488-583`): lower adjacent overlapping unbounded-repeat rejection threshold from `len(unbounded_run) >= 3` to **`>= 2`** when followed by another token/anchor or overlapping character class so `a*a*Z`, `a*a*b`, `.*.*Z` are rejected (`S10-B01`).
   - `_check_raw_folded_alternations` / `_check_branch_list_overlap` (`L265-485`): exempt disjoint first-character alternations (e.g. `(a|b)+c`) and small fixed bounded repeats (`(a|a){2}`) from false rejection; fix misleading `"quantified nullable alternation"` error text when branches are non-nullable (`S10-B07`).
   - `_norm_search_with_spans` (`L739-796`): normalize consistently with `story_ast.norm_search()` on cross-token NFKC sequences (e.g. decomposed Hangul jamo `가`) by grouping/checking cross-boundary composition or normalizing full non-tag runs while maintaining accurate char-span mapping (`S10-B08`).
   - Raise `re.error` consistently from `validate_safe_regex_pattern` (preserving `ui/mixins/search_replace.py` `except re.error:` contract).
2. **`core/xunity_sync.py` (`S10-B02`, `S10-B06`):**
   - `batch_sync` (`L788-829`): track `committed_originals: dict[Path, bytes]` as each file is written in Stage 5; if a later file fails for a multi-file token, restore previously mutated files for that token (or roll back the failing batch files from their captured original bytes, matching `xuat_cleanup.execute_cleanup` discipline) and record rollback outcome cleanly so a token is never reported `io_failed` while silently leaving `a.txt` mutated on disk (`S10-B02`).
   - Check `escape_xuat_value`/`unescape_xuat_value` against `test_stab_w1_07_xuat_norm_escape_index.py` per `TRAP-XUAT-PARITY` (`S10-B06`).
3. **`core/xuat_index.py` (`S10-B03`):**
   - `resolve_xuat_text_roots._add()` (`L160-171`): validate `_canonical(p)` (no symlink/reparse ancestors) **before** adding `p.resolve()` to `seen`, OR deduplicate pre-validation lexically and deduplicate canonically only after acceptance — so a rejected symlink alias listed before a real root never suppresses the real root (`S10-B03`).
4. **`core/text_encoding.py` (`S10-B09`):**
   - `detect_encoding_and_decode` (`L83-157`): reject UTF-8 decodes containing embedded `\x00` NUL bytes (or detect BOM-less UTF-16LE/BE via null-byte parity heuristic when `\x00` ratio is high) and align the `UnicodeDecodeError` message with the actual encodings attempted (`S10-B09`).
5. **`core/glossary_v4/masking.py` & `catalog.py` (`S10-B04`, `S10-B05`):**
   - `masking.py` (`L48-65`): add a bare URI branch (`https?://[^\s<>"'\]「」『』（）()]+` trimming trailing sentence punctuation) to `PROTECTED_SPAN_RE` (and `_PROTECTED_SPAN_RE_V1` if versioned — verify adapter version compatibility in `tests/test_glossary_v4_core.py`!) so raw URLs containing Japanese glossary surfaces are never masked (`S10-B04`).
   - `catalog.py` (`L140-211`): enforce the same `MAX_BUNDLE_BYTES` (32 MiB) aggregate serialized byte limit inside `export_snapshot_bundle()` so export can never emit a bundle rejected by `load_snapshot_bundle()` (`S10-B05`).

### Task W2-2 — MTL Security, TagMasker, MeCab, ATLAS, Logger & Win32 (`Seg 11`: `S11-B01..B15`)
1. **`core/mtl_engine.py` (`S11-B01`, `S11-B04`, `S11-B07`, `S11-B10`):**
   - `_validate_llm_endpoint_url` (`L175-200`): reject any URL containing `parsed.username` or `parsed.password` (userinfo), AND reject credential-bearing query parameters (`api_key`, `apikey`, `api-key`, `key`, `token`, `access_token`, `auth`, `secret`, `password`, `client_secret`) on non-loopback HTTP — or reject URL-embedded credentials outright (`S11-B01`).
   - `MTLConfig.from_dict` (`L354-356`): validate numeric settings (`timeout_sec`, delays, etc.) with `math.isfinite(val)` and clamp/reject out-of-range values (e.g. `1e309` -> fallback default, `S11-B04`). Also add `math.isfinite` guard in `atlas_supervisor.py:400-418`.
   - `_translate_llm`, `_translate_deepl`, `_test_deepl_usage` (`L497-587`): add fail-closed `dpapi:` unresolved-ciphertext send guard (mirroring `custom_http_plugin.py`) so undecryptable `dpapi:...` strings are never sent to external APIs (`S11-B10`).
   - `MTLEngine.translate` (`L377-455`): apply uniform post-unmask foreign-marker check across ALL engines (`S11-B07`).
2. **`core/ngui_tags.py` & `core/mecab/formatter.py` (`S11-B03`, `S11-B06`, `S11-B07`):**
   - `TagMasker.TOKEN_REGEX` (`ngui_tags.py:128-138`): protect empty-annotation ruby `\[rub:[^\]]*\](?:.*?)\[/rub\]`, standalone orphan `\[/rub\]`, and bare `\r` (`\r\n|\r|\n`) (`S11-B06`). Keep `mecab/formatter.py:26-33` compatible (no `RuntimeError` if `_WIDENED_PATTERN` expects the old string — update `formatter.py` simultaneously to consume the shared pattern cleanly!).
   - `TagMasker.unmask(strict=True)` (`ngui_tags.py:199-228`): reject any `__\s*[Mm]_\s*(\d+)\s*__` match whose key is NOT in `tag_map` (`RuntimeError("unexpected foreign protected tag marker")`, `S11-B07`). Note: still allow literal markers that were ALREADY present in the original source text if tracked, or verify against `test_bugfix_w3b_audit_hardening.py` collision tests!
   - `core/mecab/formatter.py` (`L157-187,536-557`): generalize `split_cp932_encodable(text)` to `split_charset_encodable(text, charset)` (keeping `split_cp932_encodable` as a thin alias!) and route all non-UTF-8 charsets (including `euc-jp`) through it so non-EUC-JP chars (like emojis) stay verbatim instead of raising `UnicodeEncodeError` (`S11-B03`).
3. **`core/mtl_plugins/__init__.py` & `core/security.py` (`S11-B08`, `S11-B09`):**
   - `scrub_secrets` (`core/mtl_plugins/__init__.py:29-52`): expand `_QUERY_SECRET_RE` to cover `api_key|apikey|api-key|auth_key|key|token|access_token|password|secret|auth|client_secret` (`S11-B08`).
   - `core/security.py` (`L33-77`): keep Windows DPAPI fail-closed; on non-Windows, document clearly or fail-closed unless `allow_plaintext_non_windows` / existing CI tests expect plaintext pass-through — **check `tests/test_bugfix_w3b_audit_hardening.py` & `tests/test_pa05b_headless_contract.py` on Ubuntu CI before changing non-Windows behavior so Linux CI stays green!** (`S11-B09`).
4. **`core/logger.py` (`S11-B02`, `S11-B11`):**
   - Fix lock-order inversion (`S11-B11`): NEVER hold `self._writer_lock` across `t.join(timeout=1.0)` in `close()`. Release `_writer_lock` before joining the writer thread.
   - Fix dropped-entry undercount (`S11-B02`): in `_file_writer_loop`, when `entry is not None and self._stop_event.is_set()`, increment a thread-safe worker-side dropped counter (`self._dropped_by_worker += 1` under `_lock`) before `task_done()`, include it in `dropped_on_close_count`, and return `False` from `close()` whenever total dropped > 0.
5. **Remaining Targeted Fixes (`S11-B05`, `S11-B12`, `S11-B13`, `S11-B14`, `S11-B15`):**
   - `core/mecab/runtime.py:602-636` (`S11-B05`): invoke `python_backend.shutdown` after bounded join or with non-blocking lock acquisition / clear documentation so teardown doesn't bypass the 1.5s budget unnecessarily.
   - `core/mtl_plugins/atlas_worker.py:143-185` (`S11-B12`): apply `TRAP-ABI`-safe bounded NUL read (`ctypes.string_at(outp.value, size.value).split(b"\x00", 1)[0]` if `size.value > 0` else `ctypes.string_at(outp.value)`).
   - `core/setup_wizard.py:190-245` (`S11-B13`): use public entry-count accessor instead of `snapshot._index` and catch `(ValueError, OSError, AttributeError, RuntimeError)` around `resolve()`/loader.
   - `core/mtl_plugins/custom_cli_plugin.py:91-95,153-158` (`S11-B14`): wrap `kill()`/`child.wait(timeout=2)` in `try/except Exception` inside `finally` so teardown never masks the primary exception.
   - `core/win32_process.py:505-520` (`S11-B15`): check `res == _WAIT_FAILED` (`0xFFFFFFFF`) explicitly instead of returning `(True, None)` as finished.

---

## 3. Wave 2 Stop Condition
1. Run BOM-safe in-memory `compile()` on all modified `.py` files + fresh-process Rule 22 check.
2. Confirm `0 .pyc` files and create ONE local commit on `fix/v1610-v169-audit-remediation` (`fix(v1.6.10): Wave 2 — security, ReDoS, XUAT rollback, Glossary v4, MTL/MeCab & logger`).
3. Do NOT run full Tier-2, regenerate N-4, or push. Proceed directly to **Wave 3**.
