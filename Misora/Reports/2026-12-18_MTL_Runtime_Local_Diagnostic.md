# Misora Editor — MTL & XUAT Runtime Local Diagnostic (Step 1 / Issue #51)

- **Date:** 2026-12-18 (Asia/Bangkok)
- **Execution Pack Reference:** `ImaterialC/A` `Misora/Plans/2026-12-18_MTL_Runtime_Recovery_Execution_Pack.md` (`e1f8d65`)
- **Target Issue:** `ImaterialC/Misora-Editor` Issue #51 (`MTL-RUNTIME-01`, Step 1 read-only diagnostic)
- **Local Repo:** `D:\Misora-Editor` (`main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`, strictly read-only)
- **Python Runtime:** `py -3.12 -B` (`Python 3.12.10`, bytecode writes disabled)

---

## 1. Executive Summary & Root Cause Verdict

| Check | Status | Key Finding |
|---|---|---|
| Repo baseline & branch audit | **PASS** | `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b`, clean working tree, no local `global` branch (`NOT_FOUND`). |
| Target path existence pre-check | **PASS** | All 4 required local files/directories exist and are readable. |
| Active `misora_config.json` (redacted) | **PASS** | `project_folder = C:\[Gacha]\PriconneRe-TL`, `xuat_cache_enabled = {active: true, backup: true, archive: true}`, `mtl.use_xuat_cache = true`, `mtl.active_engine = "Google"`; ATLAS paths/consent are currently blank/`false`; all 3 secret fields are empty & redacted. |
| Step 1 — `build_xuat_index` (direct & configured) | **FAIL (Root Cause Confirmed)** | **1,821 scanned / 1,820 indexed / 220,490 entries / 0 excluded**, but **`1` skipped file** (`Event\98\98_GnPEvent.txt`) fails strict decoding (`UnicodeDecodeError` at byte offset `4748`), poisoning the entire `Active Game` index with `ScanHealth.ERROR` (`read or traversal error`) and `CacheSnapshot.state = FAILED`. |
| Step 2 — `CheerUpHeroes.txt` audit | **PASS** | Exists, zero reparse points/symlinks/junctions across all 11 path components, indexed cleanly (`284` rows), and line 13 parsed cleanly (`CheerUpHeroes.txt:13`). |
| Step 3 — `7023000.unity3d` Box 1 lookup & `match_box` | **CONFIRMED** | Box 1 (`uid=11`) matches `CheerUpHeroes.txt:13` via `lookup_provenance()`, **but** `match_box()` sets `problem="Active Game (read or traversal error)"` and therefore returns `preferred=None`. |
| Step 4 — `MTLEngine.test_connection` (`Google`, `use_xuat_cache=False`) | **PASS** | `(True, "Success: 'こんにちは、騎士君！' -> 'Hello, knight!'")` in `0.506s` — Google works independently when XUAT gating is bypassed. |
| Step 4 — `MTLEngine.test_connection` (`ATLAS V14 (32-bit Bridge)`, `use_xuat_cache=False`) | **FAIL (Unconfigured S1 Consent)** | `(False, "ATLAS V14 (32-bit Bridge) requires saved user consent for the configured 32-bit Python and ATLAS directory (configure and save in MTL Settings).")` in `0.0s` — expected fail-closed gate because active `misora_config.json` has blank `atlas_python32_path` / `atlas_dll_dir` and `atlas_trusted: false`. Live ATLAS bridge execution itself is **UNVERIFIED** under the current blank config. |
| Leftover 32-bit `atlas_worker.py` processes | **PASS** | `0` processes found (`Win32_Process` CIM query returned empty). |
| Read-only workspace & `.pyc` hygiene | **PASS** | `D:\Misora-Editor` `git status --short` unchanged (empty) and `0` new `.pyc` files (`75` before -> `75` after). |

### Confirmed Root Cause of `Active Game (read or traversal error)`

1. **Exact failing file:** `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Event\98\98_GnPEvent.txt` (`4,789` bytes).
2. **Exact exception caught in `core/xuat_index.py:_scan()` (line 626):**
   ```text
   'utf-8' codec can't decode byte 0x81 in position 4748: Strict decoding failed for utf-8, utf-16, and cp932: invalid start byte
   ```
3. **Byte-level inspection of `98_GnPEvent.txt`:**
   - The file is otherwise valid UTF-8 (starts with `e6 88 a6 e8 bb 8a e3 80 ...` = `戦車...`).
   - On **line 33**, at byte offsets **4748–4749**, two orphaned UTF-8 continuation bytes (`81 ae`) immediately follow literal `\n` (`5c 6e`) and precede `e3 81 8a e5 8f 82 e3 82 8a` (`お参り=A Heart-Pounding Shrine Visi...`) — a truncated UTF-8 `の` (`e3 81 ae` missing its leading `0xe3`).
   - Strict decoding fails across `utf-8`, `utf-8-sig`, `utf-16`, `cp932`, `shift_jis`, and `cp1252`.
4. **Cascade into MTL / XUAT Cache:**
   - `_scan()` catches `Exception` on `detect_encoding_and_decode(raw)` and sets `idx.health = ScanHealth.ERROR` (`read or traversal error`) for the entire `Active Game` index, even though **1,820 / 1,821 files (220,490 entries)** — including `CheerUpHeroes.txt` — parsed and indexed cleanly.
   - Because `idx.complete` becomes `False`, `CacheSnapshot.complete` is `False`, `CacheSnapshot.state` is `CacheState.FAILED`, and `CacheSnapshot.problem` is `"Active Game (read or traversal error)"`.
   - Consequently, `match_box()` suppresses the valid hit (`preferred = None`) and `MTLEngine` with `use_xuat_cache=True` is fail-closed blocked despite `Google` itself working normally (`0.506s`).

---

## 2. Local Repository & Path Pre-Check

### `D:\Misora-Editor` Git State

- **Current branch:** `main`
- **HEAD SHA:** `ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (`DOCS-11: synchronize post-Issue #46 project ledgers to main@9a1b1e66 (#48)`)
- **`git status --short` (before & after):** *(empty — clean working tree)*
- **Local branch `global` check (`git show-ref --verify --quiet refs/heads/global`):** `NOT_FOUND` (does not exist)
- **`.pyc` count in `D:\Misora-Editor` (`fd -e pyc --hidden --no-ignore . | wc -l`):** `75` before, `75` after (**`0` new `.pyc` files**)

<details>
<summary>Full <code>git branch -a</code> output (15 local branches + remote tracking refs)</summary>

```text
  codex/pa-05a-xuat-provenance
  docs/package-a-proposal
  docs/t15-qa-closeout-def10-next
  feat/pa-01-menu-ribbon-layout
  feat/pa-02a-bottom-dock-debug-pyw
  feat/pa-02b-dual-view-options-modal
  feat/pa-03-ai-prompt-right-drawer
  feat/pa-04-experimental-continuation-box
  feat/pa-05a-xuat-cache-provenance
  feat/pa-05b-offline-mtl-plugins
  feature/gloss-01
  imaterialc-github-documentation-audit
* main
  refactor/mod-01-ui-foundation-geometry-theme
  refactor/mod-02-ui-widgets
  refactor/mod-03-ui-dialogs-common
  refactor/mod-04-ui-dialogs-mtl
  remotes/origin/HEAD -> origin/main
  remotes/origin/ai-slices
  remotes/origin/audit/source-review-2026-12-05
  remotes/origin/ci/td-04-headless-github-actions
  remotes/origin/codex/pa-05a-xuat-provenance
  remotes/origin/docs/agent-first-documentation-map-20261204
  remotes/origin/docs/ai-ledger-reorg-20261203
  remotes/origin/docs/docs-04-ledger-sync
  remotes/origin/docs/docs-06-post-pa02-ledger-sync
  remotes/origin/docs/docs-07-post-pa03-ledger-sync
  remotes/origin/docs/docs-08-post-pa04-ledger-sync
  remotes/origin/docs/docs-09-post-pa05a-ledger-sync
  remotes/origin/docs/docs-10-post-pa05b-ledger-sync
  remotes/origin/docs/docs-11-post-issue46-ledger-sync
  remotes/origin/docs/package-a-proposal
  remotes/origin/docs/qa-closeout-and-new-issues-20261203
  remotes/origin/docs/t15-qa-closeout-def10-next
  remotes/origin/feat/mecab-render-ruby-dec26
  remotes/origin/feat/pa-01-menu-ribbon-layout
  remotes/origin/feat/pa-02a-bottom-dock-debug-pyw
  remotes/origin/feat/pa-02b-dual-view-options-modal
  remotes/origin/feat/pa-03-ai-prompt-right-drawer
  remotes/origin/feat/pa-04-experimental-continuation-box
  remotes/origin/feat/pa-05b-offline-mtl-plugins
  remotes/origin/feature/gloss-01
  remotes/origin/fix/bugfix-w1a-core-data-safety
  remotes/origin/fix/bugfix-w1b-replace-undo-save-kernel
  remotes/origin/fix/bugfix-w2a-search-engine-mixin
  remotes/origin/fix/bugfix-w2b-mtl-concurrency-drawer
  remotes/origin/fix/bugfix-w3a-ui-shell-codec
  remotes/origin/fix/bugfix-w3b-audit-hardening
  remotes/origin/imaterialc-github-documentation-audit
  remotes/origin/main
  remotes/origin/pr42-ai-slices
  remotes/origin/pr43-ai-slices
  remotes/origin/pr44-ai-slices
  remotes/origin/pr45-ai-slices
  remotes/origin/pr47-ai-slices
  remotes/origin/pr48-ai-slices
  remotes/origin/pr50-ai-slices
  remotes/origin/refactor/mod-01-ui-foundation-geometry-theme
  remotes/origin/refactor/mod-02-ui-widgets
  remotes/origin/refactor/mod-03-ui-dialogs-common
  remotes/origin/refactor/mod-04-ui-dialogs-mtl
  remotes/origin/refactor/mod-05-ui-dialogs-xuat
  remotes/origin/refactor/mod-06-ui-mixins-chrome
  remotes/origin/refactor/mod-07-ui-mixins-panels
  remotes/origin/refactor/mod-08-ui-mixins-side-drawer
  remotes/origin/refactor/mod-09-ui-mixins-speaker-autocomplete
  remotes/origin/refactor/mod-10-ui-mixins-all-script-view
  remotes/origin/refactor/mod-11-ui-mixins-shell-integration
  remotes/origin/refactor/mod-12-ui-mixins-mtl-drawer
  remotes/origin/refactor/mod-13-ui-mixins-search-replace
```

</details>

### Verified Target Paths

| Path | `exists` | `lexists` |
|---|---|---|
| `D:\Misora-Editor\misora_config.json` | `True` | `True` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text` | `True` | `True` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Story\Tower of Luna\CheerUpHeroes.txt` | `True` | `True` |
| `D:\A\Misora\sample\7023000.unity3d` | `True` | `True` |

---

## 3. Active `misora_config.json` Inspection (Redacted)

All secret fields (`deepl_api_key`, `llm_api_key`, `custom_offline_http_token`) were redacted in-memory prior to output.

```json
{
  "config_version": 4,
  "xuat_cache_enabled": {
    "active": true,
    "backup": true,
    "archive": true
  },
  "project_folder": "C:\\[Gacha]\\PriconneRe-TL",
  "bepinex_project_folder": "C:\\[Gacha]\\PriconneRe-TL",
  "xuat_search_roots": "<MISSING>",
  "backup_folder": "",
  "xuat_archive_dir": "<MISSING>",
  "xuat_cleanup": {
    "safety_backup_enabled": true,
    "archive_dir": "",
    "archive_ext": ".xuat.old",
    "archive_strategy": "combined"
  },
  "sync_xuat": true,
  "mtl_drawer_enabled_engines": {
    "XUAT Cache": true,
    "Google": true,
    "DeepL": true,
    "Local / Sugoi": true,
    "Custom Offline HTTP": false,
    "ATLAS V14 (32-bit Bridge)": true,
    "LLM / OpenAI": false
  },
  "mtl": {
    "active_engine": "Google",
    "src_lang": "ja",
    "tgt_lang": "en",
    "deepl_api_key": "<REDACTED len=0 empty=True>",
    "deepl_use_pro": false,
    "local_mtl_url": "http://127.0.0.1:14366",
    "local_mtl_trusted": false,
    "local_mtl_trusted_url": "",
    "custom_offline_http_url": "http://127.0.0.1:8080/translate",
    "custom_offline_http_token": "<REDACTED len=0 empty=True>",
    "custom_offline_http_trusted": false,
    "custom_offline_http_trusted_url": "",
    "atlas_python32_path": "",
    "atlas_dll_dir": "",
    "atlas_trusted": false,
    "atlas_trusted_identity": "",
    "llm_base_url": "http://127.0.0.1:11434/v1",
    "llm_api_key": "<REDACTED len=0 empty=True>",
    "llm_model": "qwen2.5:7b",
    "llm_system_prompt": "You are an expert Japanese-to-English visual novel and game localization translator for 'Princess Connect! Re:Dive'. Translate the dialogue naturally while maintaining character voice and personality. Strictly preserve all placeholders and tags such as __TAG_0__, __VAR_0__, {playername}, and {0}. Output only the translated dialogue without commentary.",
    "protect_tags": true,
    "use_xuat_cache": true,
    "timeout_sec": 12.0,
    "rate_limit_delay": 0.4,
    "ai_prompt_include_header": true,
    "ai_prompt_include_speaker": true
  }
}
```

### Derived Runtime Source Paths (Matching `misora.py`)

- `configured_candidates` (`_xuat_candidates()`): `["C:\\[Gacha]\\PriconneRe-TL"]`
- `resolve_xuat_text_roots(configured_candidates)`: `["C:\\[Gacha]\\PriconneRe-TL\\src\\BepInEx\\Translation\\en\\Text"]`
- `managed_backup_dir`: `D:\Misora-Editor\backups\BackUp Translation` (`exists=False` -> benign `ScanHealth.MISSING`)
- `archive_dir`: `D:\Misora-Editor\backups\xuat_archive` (`exists=False` -> benign `ScanHealth.MISSING`)

---

## 4. Diagnostic Step 1 — `core.xuat_index.build_xuat_index` & `CacheSnapshot`

| Metric | Direct `en\Text` Root | Configured Roots (`project_folder`) |
|---|---|---|
| Input root(s) | `[Path(r"C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text")]` | `[Path(r"C:\[Gacha]\PriconneRe-TL")]` |
| Resolved `idx.roots` | `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text` | `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text` |
| `health` | `ERROR (read or traversal error)` | `ERROR (read or traversal error)` |
| `complete` | `False` | `False` |
| `files_scanned` | `1821` | `1821` |
| `len(files_indexed)` | `1820` | `1820` |
| `entry_count` (`entries_read`) | `220490` | `220490` |
| `excluded_paths` | `[]` (`0`) | `[]` (`0`) |
| `len(skipped_files)` | `1` | `1` |
| Elapsed | `10.619s` | `8.886s` |

### Full `skipped_files` List (Identical in Both Runs)

1. **Path:** `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Event\98\98_GnPEvent.txt`
   **Reason:** `'utf-8' codec can't decode byte 0x81 in position 4748: Strict decoding failed for utf-8, utf-16, and cp932: invalid start byte`

### `CacheSnapshot.build(sources, idx_configured)`

- **`state`:** `FAILED`
- **`complete`:** `False`
- **`problem`:** `"Active Game (read or traversal error)"`
- **`summary()`:** `"XUAT · Active Game: 220490 entries, 1820 files (read or traversal error) | BackUp Translation: 0 entries, 0 files (missing optional directory) | XUAT Cleanup Archive: 0 entries, 0 files (missing optional directory)"`
- **`backup` (`D:\Misora-Editor\backups\BackUp Translation`):** `MISSING (missing optional directory)`, `complete=True`, `0` files / `0` entries
- **`archive` (`D:\Misora-Editor\backups\xuat_archive`):** `MISSING (missing optional directory)`, `complete=True`, `0` files / `0` entries

### Byte-Level Evidence for `Event\98\98_GnPEvent.txt`

- **Size:** `4,789` bytes; leading bytes: `e6 88 a6 e8 bb 8a e3 80` (valid UTF-8, no BOM).
- **All UTF-8 errors in file:** `[(4748, 4749, '81', line 33), (4749, 4750, 'ae', line 33)]`.
- **Context around offset 4748 (`utf-8` with `errors='replace'`):**
  `'I’ll take good care of you, okay?♪\\nお参り=A Heart-Pounding Shrine Visi'`
- **Raw hex around offset 4748:**
  `... e2 99 aa 5c 6e [81 ae] e3 81 8a e5 8f 82 e3 82 8a 3d ...`
  (`5c 6e` = literal `\n`, followed by orphaned `81 ae` instead of `e3 81 ae` = `の`, followed by `お参り=`).
- **Strict codec matrix:** `utf-8` FAIL, `utf-8-sig` FAIL, `utf-16` FAIL (`truncated data`), `cp932` FAIL (`byte 0x81 in position 23`), `shift_jis` FAIL (`byte 0x80 in position 7`), `cp1252` FAIL (`byte 0x81 in position 8`).

---

## 5. Diagnostic Step 2 — `CheerUpHeroes.txt` Verification

- **Path:** `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Story\Tower of Luna\CheerUpHeroes.txt`
- **Existence:** `exists=True`, `lexists=True`, `resolve()` identical, `size=48,487` bytes, `encoding='utf-8'`, `309` lines.
- **Presence in indexes (both direct and configured):**
  - `files_indexed`: **`True`** (`284` parsed rows in `idx_direct.file_rows`)
  - `skipped_files`: `[]`
  - `excluded_paths`: `[]`

### `lstat` & Reparse Attributes Across Every Parent Component

| Component | `st_mode` | Type | `is_lnk` | `st_nlink` | `st_file_attributes` | `FILE_ATTRIBUTE_REPARSE_POINT` | `st_reparse_tag` |
|---|---|---|---|---|---|---|---|
| `C:\` | `0o40777` | dir | `False` | `1` | `0x16` | `False` | `0x0` |
| `C:\[Gacha]` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Story` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Story\Tower of Luna` | `0o40777` | dir | `False` | `1` | `0x10` | `False` | `0x0` |
| `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\Story\Tower of Luna\CheerUpHeroes.txt` | `0o100666` | reg | `False` | `1` | `0x20` | `False` | `0x0` |

### Line 13 Parse Verification

- **Raw line 13 (`repr`):**
  `'{playername}とヒヨリは\\nルナの塔を入り口から見上げていた。=From its entrance, {playername} and Hiyori were looking up at the Tower of Luna.'`
- **`split_xuat_line` result:**
  - Key: `"{playername}とヒヨリは\\nルナの塔を入り口から見上げていた。"`
  - Value: `"From its entrance, {playername} and Hiyori were looking up at the Tower of Luna."`
- **Parsed inside `idx_direct.file_rows`:** **YES** (`1` entry at `line_number=13`, `provenance="CheerUpHeroes.txt:13"`).

---

## 6. Diagnostic Step 3 — Bundle `7023000.unity3d` Box 1 Lookup & `match_box`

- **Bundle path:** `D:\A\Misora\sample\7023000.unity3d`
- **`load_bundle_story` metadata:** `asset_name = "storydata_7023000"`, `len(doc.boxes) = 33`, `box0.uid = 11`, `box0.speaker = "ナレーション"` *(UnityPy emitted expected `UnityVersionFallbackWarning` -> `2021.3.20f1` on stderr)*.
- **`repr(doc.boxes[0].clean_text)`:**
  `'{playername}とヒヨリは\nルナの塔を入り口から見上げていた。'`
- **`lookup_provenance(box1_text)` results (identical across `idx_direct`, `idx_configured`, and `snapshot_configured`):**
  - **Count:** `1`
  - **Hit:** `CheerUpHeroes.txt:13` (`rel_path = "Story\\Tower of Luna\\CheerUpHeroes.txt"`, `category = "Active Game"`, `value = "From its entrance, {playername} and Hiyori were looking up at the Tower of Luna."`)
- **`core.xuat_index.match_box(snapshot, box0.uid, box1_text, {})` results (both `snapshot_configured` and active-only `CacheSnapshot`):**
  - `uid`: `11`
  - `registered`: `False`
  - `conflict`: `False`
  - `rows_count`: `1` (`CheerUpHeroes.txt:13`)
  - **`problem`:** `"Active Game (read or traversal error)"`
  - **`preferred`:** `None` *(suppressed solely because `match.problem` is non-empty)*

---

## 7. Diagnostic Step 4 — Independent `MTLEngine.test_connection()` (`use_xuat_cache=False`)

Using `MTLConfig.from_dict(raw_cfg["mtl"])` with `use_xuat_cache = False` and `OfflinePluginRuntime(cfg)` (with `rt.shutdown()` in `finally`):

| Engine | Result | Exact `(ok, message)` | Elapsed |
|---|---|---|---|
| `"Google"` | **PASS** | `(True, "Success: 'こんにちは、騎士君！' -> 'Hello, knight!'")` | `0.506s` |
| `"ATLAS V14 (32-bit Bridge)"` | **FAIL** *(expected S1 consent gate; unconfigured in active `misora_config.json`)* | `(False, "ATLAS V14 (32-bit Bridge) requires saved user consent for the configured 32-bit Python and ATLAS directory (configure and save in MTL Settings).")` | `0.000s` |

### Process Cleanup Verification

- Post-run `Win32_Process` CIM check for any command line matching `*atlas_worker.py*`: **`RC=0`**, **`MATCHES=''`** (**`0` leftover 32-bit `atlas_worker.py` processes**).

---

## 8. Exact Commands Run & Hygiene Confirmation

1. Git baseline & branch check (`D:\Misora-Editor`):
   - `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git status --short && git branch -a`
   - `git show-ref --verify --quiet refs/heads/global` -> `NOT_FOUND`
   - `fd -e pyc --hidden --no-ignore . | wc -l` -> `75` (before)
2. Path existence & redacted `misora_config.json` inspection (`D:\Misora-Editor`):
   - `py -3.12 -B -c "..."` (checked all 4 target paths; redacted `deepl_api_key`, `llm_api_key`, `custom_offline_http_token`)
3. Read-only diagnostic runner (placed in artifact scratch directory, never inside `D:\Misora-Editor`):
   - `py -3.12 -B "<artifact_scratch>\diag_step1.py" > "<artifact_scratch>\diag_output.json"`
4. Byte-level inspection of the single skipped file `Event\98\98_GnPEvent.txt`:
   - `py -3.12 -B -c "..."` (read-only `Path.read_bytes()` + offset `4748` UTF-8/CP932/CP1252/UTF-16 checks)
5. Post-run process & workspace hygiene checks (`D:\Misora-Editor`):
   - `Win32_Process` CIM check via `py -3.12 -B` + `powershell -NoProfile -EncodedCommand ...` -> `0` `atlas_worker.py` processes
   - `git status --short --untracked-files=all` -> *(empty — unchanged)*
   - `fd -e pyc --hidden --no-ignore . | wc -l` -> `75` (`0` new `.pyc` files)

---

## 9. Handoff Implications for Step 2 (`MTL-RUNTIME-01` Implementation)

1. **Primary defect confirmed:** `Active Game (read or traversal error)` is NOT a symlink/reparse problem and NOT a `CheerUpHeroes.txt` parsing problem. It is caused by a single corrupt 2-byte UTF-8 sequence (`0x81 0xae` at byte 4748, line 33) in `Event\98\98_GnPEvent.txt` (1 of 1,821 `.txt` files), which triggers `UnicodeDecodeError` in `detect_encoding_and_decode(raw)` and poisons the entire `XuatIndex` with `ScanHealth.ERROR`, causing `match_box()` to nullify `preferred` and blocking `use_xuat_cache=True` across all 1,820 healthy files.
2. **Google MTL is healthy:** Independent `Google` translation succeeds in `0.506s` when `use_xuat_cache=False`.
3. **ATLAS V14 note:** Active `D:\Misora-Editor\misora_config.json` currently has blank `atlas_python32_path`/`atlas_dll_dir` and `atlas_trusted=false`, so `ATLAS V14 (32-bit Bridge)` fails closed at the S1 consent gate as designed (`0` worker processes spawned). Live ATLAS bridge execution remains **UNVERIFIED** until configured with the user's 32-bit Python & ATLAS directory + saved consent.
