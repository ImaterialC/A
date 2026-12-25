# Misora Editor v1.5.0 — Segment 3 Independent Adversarial Audit
## XUAT Provenance · MTL Engines · Offline Plugins · MeCab Furigana · Setup Wizard · Security/Path Containment

- Auditor: Independent adversarial AI (Qwen slot), Segment 3
- Date: 2026-12-26
- Baseline: main @ `bc064248a3daf9fddd31206830be6dfd473ef36f` · sliced mirror `ai-slices` @ `a66f02c62db51d28d914803d46cb7a230b184591`

## 0. INTEGRITY DISCLOSURE
- Uploaded sandbox pack was NOT present in this sandbox (0 filesystem hits).
- Reconstructed exact pinned release via GitHub API tarball + contents API (`bc064248`) and verified LF-SHA256 freshness prefixes against `ai-code-slices/00_MAP.md` (ALL MATCH).
- Fully line-audited: `xuat_index`, `xuat_cleanup`, `xunity_sync`, `text_encoding`, `ngui_tags`, `mtl_engine`, `mtl_plugins/__init__`, `security`, `setup_wizard`, `inject_workflow` (path guard), `story_files`.
- Downloaded + import-verified (all 26 modules OK on Linux stdlib) but NOT line-audited due to tool quota: `http_transport`, `sugoi_plugin`, `custom_http_plugin`, `atlas_*`, `mecab/*`, `search_engine`, `logger`, `boot_guard`, `ai_prompt_presets`.

## 1. FINDINGS

### S3-01 — P1 — `[CODE-VERIFIED]` — `TagMasker` literal-marker collision guard is ATLAS-only → silent text corruption on every other engine
- **Location:** `core/mtl_engine.py:45, 306-310, 337-338`; `core/ngui_tags.py:136-161`.
- **Root cause:** `_MARKER_COLLISION_RE` pre-check runs ONLY for `"ATLAS V14 (32-bit Bridge)"`. For Google, DeepL, LLM, Sugoi, and Custom Offline HTTP, literal `__M_0__` in source collides with generated `__M_0__` and gets silently overwritten by `[b]` on unmask.
- **Fix:** Apply collision guard (or unique non-colliding sentinels) to all engines whenever `protect_tags=True`.

### S3-02 — P2 — `[CODE-VERIFIED]` — LLM/DeepL credential leak via `urllib` auto-redirect (`Authorization` forwarded cross-host / `https -> http`)
- **Location:** `core/mtl_engine.py:91-122, 396, 439-440`.
- **Root cause:** `_validate_llm_endpoint_url` validates the initial URL, but `urllib.request.urlopen` follows HTTP 3xx redirects carrying `Authorization: Bearer <key>` to arbitrary redirect targets, including plaintext `http://` downgrades or third-party hosts.
- **Fix:** Use a custom opener blocking `https->http` downgrades, re-validating redirect targets, and stripping `Authorization` on cross-origin redirects.

### S3-03 — P2 — `[CODE-VERIFIED]` — `find_and_update` (`DEC-20` legacy sync) has no pre-write freshness check
- **Location:** `core/xunity_sync.py:325-431`.
- **Root cause:** Unlike `batch_sync` Stage 4 and `xuat_cleanup`, `find_and_update` performs no pre-write fingerprint/stat re-check, silently overwriting concurrent XUAT writes. Compatible with `DEC-20` to add internal freshness check without changing signature.

### S3-04 — P2 — `[CODE-VERIFIED]` — `delete_empty_xuat_files` lacks delete-time emptiness/SHA re-verification (TOCTOU) and reports absent files as deleted
- **Location:** `core/xuat_cleanup.py:1144-1175`.
- **Root cause:** Unlinks paths confirmed by user without re-running `is_xuat_file_meaningfully_empty()` or SHA-256 check; appends vanished files to `deleted` even when `lp.is_file()` is `False`.

### S3-05 — P2 — `[HYPOTHESIS]` — Sync write paths lack `xuat_index` reparse/symlink containment
- **Location:** `core/xunity_sync.py` (`find_and_update`, `preview_matches` using `rglob`).
- **Root cause:** Sync paths do not share `xuat_index._canonical` / `assert_no_reparse_in_path`; verify `rglob` junction descent on Windows Python 3.12.

### S3-06 — P3 — `[CODE-VERIFIED]` — Inconsistent non-Windows secret-at-rest policy
- **Location:** `core/mtl_engine.py:162-174`; `core/security.py`. `to_dict(secure=True)` wipes `custom_offline_http_token` on non-Windows while persisting `deepl_api_key`/`llm_api_key` plaintext (Windows DPAPI fails closed properly).

### S3-07 — P3 — `[HYPOTHESIS]` — `validate_inject_destination_dir` lacks reserved device name & trailing-dot/space segment checks
- **Location:** `core/inject_workflow.py:100-154` vs `core/story_files.py:51-53, 178-179`.

## 2. VERIFIED-SAFE CONTROLS
- `[PASS]` 3-category cache isolation (`xuat_index.py`), read-side symlink/reparse/hardlink/handle-identity containment, `DEC-19` immutable JP-key first-wins, mixed-EOL/BOM preservation (`text_encoding.py`), triple-verify SHA-256 + 3-state rollback (`xuat_cleanup.py`), `batch_sync` C1/C3 conflict fail-closed, offline consent runtime fail-closed, secret redaction, Windows DPAPI fail-closed.

## 3. EXPERIMENT LOG
- E1–E6 executed: verified empty sandbox, fetched exact `bc064248` tarball (445 members, 129 test files), verified 6 split-file SHA-256 hashes match `00_MAP.md`, and confirmed all 26 Segment-3 stdlib modules import cleanly.
