# Implementation Plan (Part C / Session 2) — GitHub MCP Translation Request Generator & Auto-Detect Import

- **Date:** 2026-12-27
- **Author:** Lead Project AI (`ImaterialC/Quria-Texture-Studio`)
- **Status:** Draft Ready for Smart Agent Session 2 (executes AFTER Session 1 Part B Checkpoint 2 lands in `D:\Quria-Texture-Studio-gui-ux-pr-a`)
- **Parent Overview Plan:** `Quria/Plans/2026-12-27-serif-ocr-github-mcp-and-gui-ux.md` (`aeb86bef`)
- **Prerequisite:** Part B (`Quria/Plans/2026-12-27-part-b-local-ocr-implementation-plan.md`) committed as Checkpoint 2 on `feat/gui-usability-and-db-switch` in `D:\Quria-Texture-Studio-gui-ux-pr-a`

---

## 1. Goal & End-to-End Loop

Close the Serif localization loop so the user never depends on one specific AI chat or manual CSV copy-pasting:

1. **Generate GitHub MCP Translation Request:** From untranslated OCR'd Serif rows (`jp_text` present, `en_text` missing), Quria packages a clean batch CSV (`batches_in/YYYY-MM-DD_<batch_id>.csv`), optionally commits it to GitHub (`ImaterialC/A` `Quria/SerifTL/batches_in/`), and generates a ready-to-paste **GitHub MCP Translation Prompt** usable in any GitHub-MCP-capable AI.
2. **Auto-Detect Newly Translated Text from GitHub:** When an AI commits the translated CSV (`batches_out/YYYY-MM-DD_<batch_id>_out.csv`) to GitHub, Quria detects it automatically (on startup when enabled, or via explicit check), validates every row against Quria's anti-Japanese guardrails, and offers 1-click import into Quria's `serif_dictionary` CSV so **Run Pipeline** immediately renders the English Serif drafts.

---

## 2. Concrete Architecture & File Scope

### 2.1 Portable Config (`src/quria/core/config.py`, `src/quria/defaults/default_config.json`, `config.example.json`)
Add `GitHubTLConfig` (`github_tl` section) with zero secrets and safe portable defaults:
```json
"github_tl": {
  "enabled": false,
  "repo": "ImaterialC/A",
  "branch": "main",
  "path_prefix": "Quria/SerifTL",
  "glossary_repo": "ImaterialC/PriconneRe-TL",
  "glossary_path": "docs/glossary/glossary.json"
}
```
- Validate `repo` (`owner/name`), `branch` (non-empty safe ref), and `path_prefix` (clean POSIX relative path, no `..`).
- Must survive `save_config()` / `load_config()` / `config_to_dict()` round-trips cleanly.
- Never persist any GitHub token in `config.json`.

### 2.2 Stdlib GitHub Client (`src/quria/core/github_tl.py` — New)
Pure Python stdlib (`urllib.request`, `json`, `base64`, `subprocess` with `shell=False`, 15s bounded timeouts; zero third-party deps):

- **Unauthenticated Public Reads + `ETag` Caching:**
  - `list_directory(repo, path, branch, *, etag=None, token=None)` calls `GET https://api.github.com/repos/{repo}/contents/{path}?ref={branch}` with `If-None-Match` when cached.
  - Handles `304 Not Modified` (0 core rate-limit cost), `404 Not Found` (clean empty list when `batches_out/` has not been created yet), and rate-limit/network errors cleanly.
  - `get_file_text(repo, path, branch, *, token=None)` decodes UTF-8 content and returns `(text, blob_sha)`.
- **Optional Runtime Token Resolution (Write Path Only):**
  - Resolution order: `QURIA_GITHUB_TOKEN` -> `GITHUB_TOKEN` -> `GH_TOKEN` -> non-interactive `git credential fill` (`host=github.com`, `protocol=https`, `GCM_INTERACTIVE=never`, 10s timeout) -> `gh auth token` (10s timeout).
  - Strictly redact token values from all exception messages, logs, and JSON outputs.
  - `put_file(repo, path, branch, content, message, *, token, sha=None)` commits UTF-8 text via GitHub Contents API (`PUT /repos/{repo}/contents/{path}`) and returns `(commit_sha, blob_sha, html_url)`.

### 2.3 Translation Batch & Sync Engine (`src/quria/modules/serif/tl_sync.py` — New)

#### Batch Schemas (Consistent with `_work/quria_serif/tl_workspace/`)
- **Input batch (`<path_prefix>/batches_in/YYYY-MM-DD_<batch_id>.csv`):**
  `filename,unit_id,variant,variant_label,character,character_jp,jp_dimensions,jp_text`
- **Output batch (`<path_prefix>/batches_out/YYYY-MM-DD_<batch_id>_out.csv`):**
  `filename,en_text,lore_notes`
- **State ledger (`<serif_work_dir>/github_tl_state.json`):**
  Tracks `etag`, `last_checked_utc`, and `imported_files: {path: {blob_sha, imported_rows, imported_utc}}`.

#### Export & GitHub MCP Prompt Generation (`export_serif_tl_batch(...)`)
1. Collects untranslated Serif items that have `jp_text` (and flags count of `UNMAPPED_TEXT` rows still missing `jp_text` so the user knows to run Local OCR first if needed).
2. Writes the deterministic UTF-8-SIG CSV locally under `<serif_work_dir>/tl_batches/batches_in/YYYY-MM-DD_<batch_id>.csv`.
3. **Dual-mode GitHub MCP Prompt (works with OR without local GitHub write token):**
   - **Token-push mode (`push=True` and token resolved):** Commits `batches_in/<file>.csv` to `<repo>@<branch>` and generates a concise GitHub MCP prompt citing the exact commit-pinned GitHub URL.
   - **Zero-auth fallback mode (no local token or `push=False`):** Generates a self-contained GitHub MCP prompt that inlines the CSV rows directly (when `<= 100` rows; warns cleanly if larger) so the user can paste it straight into any GitHub-MCP-enabled AI.
4. **Prompt contents (concise, concrete, MCP-native):**
   - Exact source (`batches_in` URL or inline CSV) and exact target path `<repo>` (`branch="<branch>"`) `<path_prefix>/batches_out/YYYY-MM-DD_<batch_id>_out.csv`.
   - Instruction to read canonical glossary `<glossary_repo>` `docs/glossary/glossary.json` via GitHub MCP (`get_file_contents`) for character names/honorifics/lore terms.
   - Strict formatting rules: single-line English banner text (concise to avoid heavy horizontal squash), preserve expressive symbols (`♪`, `★`, `♥`), zero raw Japanese script, exact CSV header `filename,en_text,lore_notes`, and commit directly via GitHub MCP `create_or_update_file`.

#### Auto-Detect & Validated Import (`check_github_serif_tl(...)`, `import_serif_tl_rows(...)`)
1. **Check (`check_github_serif_tl`):**
   - Lists `<path_prefix>/batches_out/*.csv` via `github_tl.py` using cached `ETag`.
   - For files whose `blob_sha` is not yet in `imported_files` (or changed), fetches and parses rows.
   - **Row validation (fail-closed per row):**
     - `filename` parses via `CHARA_SERIF_RE` (`chara_serif_<unit_id>[_<nn>].png`).
     - `en_text` normalized to single-line, non-empty, `<= 300` chars, zero ASCII control chars, and `not contains_japanese_script(en_text)`.
     - Invalid rows are collected into `rejected_rows` with exact reason and never imported.
   - Computes net-new/actionable rows against the active `SerifTextResolver` (distinguishing rows filling currently unmapped items vs rows that would overwrite existing EN).
2. **Import (`sync_github_serif_tl` & `import_local_serif_csv`):**
   - Merges validated rows non-destructively into the configured `sources.serif_dictionary` CSV (same atomic CSV writer established in Part B; never overwrites existing non-empty `en_text` unless `force=True`).
   - Records imported `(path, blob_sha)` in `github_tl_state.json` so a second check immediately reports `0 new` (idempotent).
   - Also supports importing any local `*_out.csv` file directly (used by both CLI `--file` and GUI file-drop / file-picker fallback).

### 2.4 CLI Integration (`src/quria/cli/main.py`)
Extend `quria serif`:
- `quria serif tl-export --config config.json [--ids ...] [--push | --no-push] [--json]`
- `quria serif tl-check --config config.json [--json]`
- `quria serif tl-sync --config config.json [--apply] [--force] [--file LOCAL_CSV] [--json]`
  - Dry-run by default unless `--apply` is passed (consistent with `quria promote`), or direct apply when invoked from GUI 1-click button.

### 2.5 PySide6 GUI Integration (`src/quria/gui/main_window.py`)
- **Left Config Drawer (`GitHub • Serif Translation`):** Compact settings box for `enabled`, `repo`, `branch`, `path_prefix` (preserving existing fields and marking `Save config.json *` on edits).
- **Serif Toolbar & Status Bar:**
  - **`Request Translation (GitHub MCP)`** button: runs batch export (offering to run Local OCR first if unmapped rows lack `jp_text`), optionally pushes `batches_in` when auth is available, copies the generated MCP prompt to clipboard, and shows a clean copyable modal (with Copy Prompt, Push to GitHub status, and Show Local Batch Location).
  - **`Check GitHub TL`** button + non-blocking background startup check when `github_tl.enabled` is true (never blocking local work; discards late results on config edits/close using the same snapshot guard pattern as `JPChecker`).
  - Actionable **`Import X Translation(s)`** button when new validated rows are detected from GitHub: imports into `serif_dictionary`, marks stale Serif reviews/previews cleanly, and logs ready-to-render status so clicking **Run Pipeline** renders all new drafts immediately.
  - **Drag-and-drop `.csv` in Serif mode:** Dropping a `*_out.csv` file onto `QuriaMainWindow` in Serif mode validates it via `import_local_serif_csv` and offers 1-click import confirmation.

---

## 3. Hard Invariants & Stop Contract (Session 2)

- Do NOT edit `src/quria/version.py` or `.github/version-bumps.log`.
- Core + CLI remain Python stdlib + Pillow only (no `requests`, no PySide6 in core/CLI).
- Zero secrets stored in `config.json` or printed in logs/reports; `Manual/` and `Global/` untouched by translation sync.
- Keep unit tests lean (mocked GitHub HTTP/credential seams covering `ETag`/`304`, token-push vs zero-auth inline prompt, Japanese-script rejection, non-destructive CSV merge, idempotency, and secret redaction).
- Stop after coding, `py_compile`, and local Checkpoint 3 commit on `feat/gui-usability-and-db-switch` (NO push, NO PR); publish handoff report `Quria/Reports/2026-12-27-github-mcp-tl-part-c-handoff.md` in `ImaterialC/A` so the single consolidated **Chores Agent** can verify Parts A + B + C end-to-end and deliver PR #11 in one pass.
