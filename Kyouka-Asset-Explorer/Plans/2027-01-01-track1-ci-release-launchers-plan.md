# Implementation Plan — Marathon Track 1 of 6 (Rev 2 — Sharpened Against Live Source)
## CI Safety Net, Docs-vs-EXE Decoupling, Release/Backup Hardening, Launchers, Py3.10 Compatibility & Stray-File Cleanup (`S11` + `S09 R1`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Live Verified Baseline:** `origin/main` @ `703ec9b448d7c24353cbd3ee85d3b6e1cf4a8efd` (base `v1.1.6` @ `81fcce33` + 4 misrouted audit `.md` commits `ed1d5a58`, `a4f64afe`, `66e1a317`, `703ec9b4`)
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon`
- **Audit Evidence Closed by Track 1:** `S11-01` (`B2`, `B3`, `B4`, `B18`), `S11 B5`/`B6` (docs-vs-EXE decoupling), `S11-04` (`B12`, `B13`), `S11-05` (`B9`), `S11-06`, `S11-07` (`B7`), `S11 B8`, `S11 B10`, `S11 B11`, `S11 B14`, `S11 B15`, `S11 B17`, and `S09 R1` (Python 3.10 startup crash).
- **Explicitly Deferred to Final Chores Session (Do NOT Do in Track 1):**
  - Restoring headless `tests/test_*.py` suites from `399f91a9` (`S11-02`/`B1`) and authoring/running `unittest` suites.
  - Bumping `1.1.6 -> 1.1.7` in `src/__init__.py`, `README.md`, `LEDGER.md` and refreshing final test lists in `IMPLEMENTATION_STATUS.md`, `ROADMAP.md`, `docs/ledger/QUALITY_AND_REUSE.md` (done once after Track 6 + final test suite lock so zero drift reappears).

---

## 0. Critical Live-Source Traps Caught & Locked in Rev 2

Before writing a single line, every one of these 7 live traps (verified verbatim from commits `0bd7099f`, `9642c7c3`, `5b7f7f50`, `955e4465`, `06e8f993`) MUST be honored:

1. **`RECOVER_TAG` `base == HEAD^1` invariant (`.github/release/release.py:234-245`):**
   - `release.py` recovery recomputes `base = run("git", "rev-parse", sha + "^1")` and enforces `(state["sha"], state["base"], state["tag"]) == (sha, base, tag)`.
   - Therefore, on a **releasing `push` to `main`**, `state["base"]` MUST remain `HEAD^1` — never change `state["base"]` to a different ref or `RECOVER_TAG` will break with `ValueError("Release identity conflict")`!
2. **`fix/**` development branch trap (`.github/workflows/quality.yml:6-13`):**
   - `quality.yml` triggers on `push` and `pull_request` for BOTH `main` and `fix/**` (including our own `fix/v1-1-7-audit-remediation-marathon`).
   - Do **NOT** fail `validate` on `fix/**` branches for unbumped `__version__`! The release/version gate MUST enforce version increments ONLY when `(github.event_name == 'pull_request' && github.base_ref == 'main') || (github.ref == 'refs/heads/main' && !inputs.recover_tag)`.
3. **`test_release_publication.py` `release.WEB` post-`patch.dict` seam (`tests/test_release_publication.py:13-16, 34`):**
   - `test_release_publication.py` sets `GITHUB_REPOSITORY="owner/project"` ONLY during `spec.loader.exec_module(release)`, then **exits** `patch.dict(...)` before calling `release.WEB` and `release.publish(...)`!
   - If `REPO`/`WEB` only read `os.environ` at call time without capturing any import-time env value, `test_release_publication.py` will crash with `KeyError`!
   - Use import-time capture with empty fallback (`REPO = os.environ.get("GITHUB_REPOSITORY", "").strip()`, `WEB = f"https://github.com/{REPO}" if REPO else ""`) + lazy `_repo()` / `_web()` helpers that check `REPO or os.environ.get("GITHUB_REPOSITORY", "").strip()`.
4. **`release.py::send()` catch-all swallowing explicit rejections (`.github/release/release.py:175-188`):**
   - Currently `except Exception: raise RuntimeError("Delivery uncertain...") from None` catches everything inside `try:`, and `400 <= status < 500` discards status code and `Retry-After`.
   - Separate permanent/rate-limited HTTP rejections (`4xx` including exhausted `429`) from transport/5xx/malformed-receipt `uncertain` failures so `4xx` resets state to `"pending"` with HTTP status + sanitized detail (zero webhook leakage), while network/5xx errors stay `"sending"` (preserving the anti-duplicate contract!).
5. **`tests/run_tier.py` git diff renames & quoted paths (`tests/run_tier.py:113-132`):**
   - `git diff --name-only` without `--no-renames` emits only the new path on renames (a moved Tier 2 file could classify as Tier 0) and quotes non-ASCII/spaced paths unless `-c core.quotepath=false` is passed.
   - Always invoke `git -c core.quotepath=false diff --no-renames --name-only ...`.
6. **Frozen `Kyouka.exe` `cryptography` bundling check (`.github/release/build.py`):**
   - `src/coneshell_v3.py` imports `cryptography` inside functions; `build.py` currently only runs `--app-version` and `--help`, which test neither `_MEIPASS/config/aliases.json` nor `cryptography` availability!
   - Add offline zero-write frozen smoke probes in `build.py` for BOTH `_MEIPASS` resource loading (`--resolve-alias guildhouse`) AND `cryptography` presence (inspecting a tiny dummy V3-magic temp file via `--inspect-cdb` with `--cdb-skip-signature` and asserting `"missing_dependency"` / `"cryptography"` does NOT appear in the error/report).
7. **Launcher fast-path contract & line endings (`run_gui.bat`, `run_cli.bat`, `run_gui.sh`):**
   - Keep `importlib.util.find_spec(...)` fast checks (never eager `import UnityPy`), keep `cryptography>=42.0.0` install non-fatal/graceful (matching `UnityPy` fallback on Python 3.15+), and strictly preserve `CRLF` on `*.bat` and `LF` on `*.sh`.

---

## 1. Exact File-by-File Implementation Specifications

### 1.1 Delete 4 Misrouted Audit Reports from App Repo `main`
Already safely archived in `ImaterialC/A` (`9c654ffb`). Remove via `git rm`:
1. `Reviews/2027-01-01-audit-s01-cdb-masterdb-gpt.md` (`ed1d5a58`)
2. `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s05-media-atlas-renamer-gpt.md` (`a4f64afe`)
3. `Reviews/2027-01-01-audit-s11-release-ci-docs-gpt.md` (`66e1a317`)
4. `Reviews/2027-01-01-audit-s10-ui-tools-infra-gpt.md` (`703ec9b4`)

Confirm no empty stray `Reviews/` or `Kyouka-Asset-Explorer/` directory remains in the working tree.

---

### 1.2 Fix Python 3.10 Startup Crash (`src/bundle_renamer.py` — `S09 R1`)
- In `src/bundle_renamer.py:13`: replace `from datetime import UTC, datetime` with `from datetime import datetime, timezone`.
- Replace `datetime.now(UTC)` (line ~433) with `datetime.now(timezone.utc)`.
- Grep the entire `src/` and `assets/` trees for any other `datetime.UTC` or `import UTC` usage and fix identically if any exists.

---

### 1.3 Harden Risk-Tiered Test Runner (`tests/run_tier.py` — `S11-01`, `B2`, `B3`, `B4`, `B18`)
1. **Path normalization (`_normalize_path(raw_path: str) -> str`):**
   - `path = raw_path.strip().replace("\\", "/")`
   - Strip ONLY literal leading `./` prefixes (`while path.startswith("./"): path = path[2:]`), then `path = path.lstrip("/")`.
   - Never call `.lstrip("./")`, so `.github/workflows/quality.yml`, `.gitignore`, `.github/FUNDING.yml`, and `.github/copilot-instructions.md` retain their leading dot!
2. **Classification priority in `classify_path(raw_path)` (Tier 2 checked FIRST → Tier 0 → Tier 1 default):**
   - **Tier 2 (`_TIER2_EXACT` & `_TIER2_PREFIXES` — checked BEFORE Tier 0):**
     - `_TIER2_EXACT`:
       - `".github/workflows/quality.yml"`
       - `"tests/run_tier.py"`
       - `"requirements.txt"`
       - `"priconne_asset_extractor.py"`
       - `"kyouka_asset_explorer.py"`
     - `_TIER2_PREFIXES`:
       - `".github/workflows/"`
       - `".github/release/"`
       - `"src/cli"` (covers `src/cli.py` and `src/cli_json_reports.py`)
       - `"src/coneshell"`, `"src/cdb"`, `"src/story_"`, `"src/cysp"`
       - `"src/bundle_renamer.py"`, `"src/local_bundle_reuse.py"`
       - `"src/db_updater.py"`, `"src/db_browser.py"`, `"src/mdb.py"`
       - `"src/master_db_translation.py"`, `"src/translation_export.py"`
       - `"src/asset_bundle.py"`, `"src/asset_inventory.py"`, `"src/bundle_content"`
       - `"src/monobehaviour_extractors.py"`, `"src/typetree_provider.py"`, `"src/unity_text"`
       - `"src/parser_lab.py"`, `"src/derivative_layout.py"`, `"src/atlas_utility.py"`
       - `"src/delta_update.py"`, `"src/files/"`
       - Test prefixes: `"tests/test_cli_"`, `"tests/test_coneshell"`, `"tests/test_cdb"`, `"tests/test_story_"`, `"tests/test_cysp"`, `"tests/test_bundle_renamer"`, `"tests/test_local_bundle_reuse"`, `"tests/test_atlas_"`, `"tests/test_db_browser"`, `"tests/test_unit_jsonl"`, `"tests/test_unity_text"`, `"tests/test_asset_inventory"`, `"tests/test_delta_update"`, `"tests/test_db_updater"`, `"tests/test_typetree"`, `"tests/test_monobehaviour"`, `"tests/test_parser_lab"`.
   - **Tier 0 (`_TIER0_EXACT`, `_TIER0_PREFIXES`, `_TIER0_SUFFIXES`):**
     - Remove bare `".txt"` from `_TIER0_SUFFIXES` (keep `".md"`, `".png"`, `".jpg"`, `".jpeg"`, `".gif"`, `".webp"`, `".ico"`, `".svg"`).
     - Keep `_TIER0_PREFIXES = ("assets/", "src/ui/", "docs/")` and `_TIER0_EXACT` (`.gitignore`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `run_gui.bat`, `run_cli.bat`, `run_gui.sh`, `src/__init__.py`, `.github/FUNDING.yml`, `.github/copilot-instructions.md`, `.gdrive-sync-filter`).
   - **Fallback:** Return `1` (core safety) for all other files (including `src/dataminer.py`, `src/config.py`, `src/downloader.py`, `src/version_finder.py`, `src/path_safety.py`, `src/preset_store.py`, `src/gui.py`, etc.).
3. **Git diff hardening (`detect_changed_files`):**
   - Use `["git", "-c", "core.quotepath=false", "diff", "--no-renames", "--name-only", ...]`.
   - Handle `base` unreachable/missing cleanly by returning `None`.
4. **Fail-safe default (`resolve_tier`):**
   - When `requested == "auto"` and `detect_changed_files(base)` returns `None` or empty, fail safe to **`"2"`** (never silently downgrade to `"1"` on shallow/broken history).
5. **Orphan test protection (`build_suite`):**
   - Add `discover_test_modules() -> tuple[str, ...]` scanning `Path(__file__).resolve().parent` for `test_*.py` sorted alphabetically as `f"tests.{p.stem}"`.
   - In `build_suite("1")`: load `TIER1_MODULES`.
   - In `build_suite("2")`: load `TIER1_MODULES` + `TIER2_MODULES` + **every discovered `tests.test_*` module not already in either tuple** (preserving deterministic order, deduplicating, and printing `[run_tier] Including N unregistered test module(s) in Tier 2: ...` when non-empty). Missing modules listed explicitly in `TIER1_MODULES`/`TIER2_MODULES` still fail loudly!
   - In `build_suite("all")`: keep `loader.discover(...)`.
   - *(See §3 point 2 — Smart Agent may also evaluate making `tier == "2"` always run the full discovered suite while verifying `TIER1_MODULES` exist.)*

---

### 1.4 Release Gate, Docs-vs-EXE Decoupling & Resilient Release Automation (`.github/release/release.py`, `.github/release/build.py`, `.github/workflows/quality.yml` — `B5`, `B6`, `B7`, `B8`, `B14`, `B15`, `B17`, `S11-06`)

#### A. `.github/release/release.py`
1. **Import-safe `REPO`/`WEB` + Py3.10+ `digest()` (`B14`, `B15`):**
   - `REPO = os.environ.get("GITHUB_REPOSITORY", "").strip()`
   - `WEB = f"https://github.com/{REPO}" if REPO else ""`
   - Add `_repo() -> str` and `_web() -> str` resolving `REPO or os.environ.get("GITHUB_REPOSITORY", "").strip()` (raising `ValueError("Missing GITHUB_REPOSITORY")` only when an API/URL action actually runs without it, preserving `release.WEB` for `test_release_publication.py`!).
   - In `digest(path)`: use `hashlib.file_digest(stream, "sha256").hexdigest()` when `hasattr(hashlib, "file_digest")`, else stream `1024 * 1024` byte chunks into `hashlib.sha256()`.
2. **Docs-only vs Release-required Gate (`gate` subcommand — `B5`, `B6`):**
   - Add `is_docs_only_change(files: Sequence[str]) -> bool`:
     - Normalize paths identically (`\` → `/`, strip literal `./` and `/`).
     - Return `True` iff `files` is non-empty AND EVERY path satisfies one of:
       - ends with `.md` (case-insensitive)
       - starts with `docs/`, `Reviews/`, or `Kyouka-Asset-Explorer/Reviews/`
       - exact match in `{"LICENSE", "THIRD_PARTY_NOTICES.md", ".github/copilot-instructions.md", ".github/FUNDING.yml"}`
     - NEVER return `True` if any path touches `src/`, `assets/`, `config/`, `tests/`, `requirements.txt`, `run_*`, `*.py`, `.github/workflows/`, or `.github/release/` (including `src/__init__.py`!).
   - Add `evaluate_release_gate(base_ref: str | None = None) -> tuple[bool, str, str]`:
     - Resolve `sha = run("git", "rev-parse", "HEAD")` (verify `sha == os.environ["GITHUB_SHA"]` when `GITHUB_SHA` is set).
     - Resolve `base`: use `base_ref.strip()` if provided and non-zero (`!= "0" * 40`), else `run("git", "rev-parse", "HEAD^1")`.
     - Read `old, new = version(base), version(sha)` and `files = run("git", "-c", "core.quotepath=false", "diff", "--no-renames", "--name-only", base, sha).splitlines()`.
     - **Case 1 (`old == new`):**
       - If `is_docs_only_change(files)` → return `(False, "", "docs-only change; skipping Windows EXE build and release")`.
       - Else → raise `ValueError(f"Non-documentation changes require a version bump in src/__init__.py (still {old})")` (**fail closed**!).
     - **Case 2 (valid transition `(old[:2] == (1, 0) and new == (1, 1, 0))` or `(old[:2] == (1, 1) and new == (1, 1, old[2] + 1))`):**
       - Return `(True, "v" + ".".join(map(str, new)), f"release required for v{'.'.join(map(str, new))}")`.
     - **Case 3 (any other jump/downgrade):**
       - Raise `ValueError(f"Unexpected version transition {old} -> {new}")` (**fail closed**!).
   - Expose CLI action `python .github/release/release.py gate` (accepting optional `--base` or env `BASE_SHA`): writes `release_needed=true|false` and `tag=...` to `GITHUB_OUTPUT` (when set) and prints a clear status line.
   - Keep `revision()` intact for `preview`/`publish`/`announce`, preserving `base = HEAD^1` on `push` so `RECOVER_TAG` (`sha + "^1"`) stays 100% consistent!
3. **Resilient 43 MB EXE Upload (`publish()` — `B8`):**
   - Extract `_upload_exe_asset(endpoint: str, state: dict) -> dict`:
     - Up to 3 attempts (`backoff = (2, 6)` seconds).
     - On attempts 2–3, re-fetch `current = api(endpoint)` first; if an asset named `EXE.name` with matching `size` is already attached, return `current` immediately (avoiding duplicate-asset `422` after a read timeout!).
     - Upload via `http.client.HTTPSConnection("uploads.github.com", timeout=180)` streaming `EXE.open("rb")`.
     - Retry on `OSError`, `TimeoutError`, `http.client.HTTPException`, or HTTP `429` / `5xx`; fail immediately on permanent `4xx` (other than `429`) with HTTP status included in the `RuntimeError`.
4. **Discord `429` Rate-Limit Retry & Sanitized Diagnostics (`send()` & `announce()` — `B7`, `S11-07`):**
   - Define internal `_DiscordRejectedError(RuntimeError)` carrying `status: int`, `detail: str`, `retryable: bool`.
   - Call `before_send()` (`record("sending")`) **once** before the first HTTP request.
   - Inside `send()`: loop up to 3 attempts (fresh `HTTPSConnection` per attempt):
     - If `response.status == 200`: parse JSON `id`, validate `^\d{15,22}$`, return `message`.
     - If `response.status == 429`: read bounded body (`<= 8192` bytes), parse retry delay from JSON `retry_after` or `Retry-After` header (clamped to `[1.0, 30.0]` seconds). Since `429` guarantees no message was posted, if attempts remain, sleep delay and retry; if attempts exhausted, raise `_DiscordRejectedError(429, f"HTTP 429 rate limited (retry_after={delay:.1f}s)", retryable=True)`.
     - If `400 <= response.status < 500` (non-`429`): read bounded body (`<= 512` bytes), strip any URLs/tokens, raise `_DiscordRejectedError(response.status, safe_excerpt, retryable=False)`.
     - Any `5xx`, network error, timeout, or invalid receipt → raise `RuntimeError("Delivery uncertain. Check Discord before resuming.")` (leaving state as `"sending"` so operator resolves safely without risking duplicates!).
   - In `announce()`: catch `_DiscordRejectedError as exc` → `record("pending")` → raise `RuntimeError(f"Discord rejected the post (HTTP {exc.status}): {exc.detail}")` (never logging webhook URL/token).

#### B. `.github/release/build.py` (`S11-06`, `B14`)
- Add optional `--local` flag (or auto-fallback when `GITHUB_SHA` is absent): reads `__version__` directly from `src/__init__.py` via `VERSION` regex so local developers can run `python .github/release/build.py --local` without CI env vars; in CI (when `GITHUB_SHA` is set), still validates via `revision()`.
- Inspect `src/coneshell_v3.py` live to confirm whether PyInstaller `6.16.0` automatically collects `cryptography` (or add `--collect-submodules cryptography` / `--hidden-import` if needed).
- Extend the isolated `tempfile.TemporaryDirectory(prefix="Kyouka portable ")` smoke battery after packaging `dist/Kyouka.exe`:
  1. Existing: `["--app-version"]` (contains `tag`) and `["--help"]` (contains `--cli`).
  2. **NEW `_MEIPASS` resource check:** `["--resolve-alias", "guildhouse"]` → exit `0`, valid JSON stdout containing `"room_unit_comments"` (proves `RESOURCE_ROOT/config/aliases.json` bundled and loaded inside `_MEIPASS` with zero network).
  3. **NEW frozen `cryptography` check:** write a minimal 64-byte dummy file with Coneshell V3 magic (`b"\xda\x7a\x00\x03"` + 60 zero bytes) into a *separate* temp dir `probe_dir` (NOT `other`, so `list(Path(other).iterdir()) == []` stays strict!), run `[str(EXE.resolve()), "--inspect-cdb", str(dummy_cdb), "--cdb-skip-signature"]` with `cwd=other`, and verify stdout/stderr does NOT report `"cryptography"` missing / `missing_dependency` (proves `cryptography` is bundled and importable inside frozen `Kyouka.exe`).
  4. Existing: assert `(EXE.parent / "KyoukaData").is_dir()` and `not list(Path(other).iterdir())`.

#### C. `.github/workflows/quality.yml` (`B5`, `B6`, `B17`)
- Add a fast `release-gate` job (runs only on release-eligible events: `(github.event_name == 'pull_request' && github.base_ref == 'main') || (github.ref == 'refs/heads/main' && !inputs.recover_tag)` — NEVER fails `fix/**` development pushes!):
  - `runs-on: ubuntu-latest`, `permissions: { contents: read }`, `actions/checkout@v4` (`fetch-depth: 0`, `persist-credentials: false`), `actions/setup-python@v5` (`3.12`), runs `python .github/release/release.py gate` with `BASE_SHA` (`github.event.pull_request.base.sha` on PR, empty/`HEAD^1` on `push`/`workflow_dispatch`).
  - Exposes `outputs.release_needed` and `outputs.tag`.
- Update `windows-exe`:
  - `needs: [validate, release-gate]`
  - `if: needs.release-gate.outputs.release_needed == 'true' && ((github.event_name == 'pull_request' && github.base_ref == 'main') || (github.ref == 'refs/heads/main' && !inputs.recover_tag))`
- Update `publish`:
  - Keep `needs: [validate, windows-exe]` (when `windows-exe` skips on docs-only `push` to `main`, `publish` automatically skips cleanly; when `workflow_dispatch` has `inputs.recover_tag != ''`, `publish` still runs recovery cleanly!).
  - Add `persist-credentials: false` to `actions/checkout@v4` in `publish` (`B17`) — verify `git ls-remote origin` works on public repo without persisted git credentials (or pass no persisted creds since `gh api` uses `GH_TOKEN`).

---

### 1.5 Harden `.github/workflows/backup-to-gdrive.yml` (`S11-04`, `B12`, `B13`)
Apply directly to `.github/workflows/backup-to-gdrive.yml`:
- Add top-level `permissions: { contents: read }`.
- Remove legacy `master` from `push.branches` (keep `main`).
- Change `concurrency.cancel-in-progress: true` → `false`.
- Add `with: { persist-credentials: false }` to `actions/checkout@v4`.
- Remove `|| (curl -fsSL https://rclone.org/install.sh | sudo bash)` from `Install rclone` step; use strictly `sudo apt-get update -qq && sudo apt-get install -y -qq rclone`.
- Add `--max-delete 500` to BOTH `rclone sync` invocations (`--filter-from` branch and fallback branch).

---

### 1.6 Fix Launchers (`run_gui.bat`, `run_cli.bat`, `run_gui.sh` — `S11-05`/`B9`, `B11`)
- **`run_gui.bat` & `run_cli.bat` (PRESERVE `CRLF`):**
  - Fast-ready spec check: require `requests`, `PIL`, `UnityPy`, AND `cryptography` via `importlib.util.find_spec(...)` (no eager imports).
  - After ensuring `requests>=2.31.0` and `Pillow>=10.0.0`, add a `:check_crypto` step that checks `u.find_spec('cryptography')` and installs `cryptography>=42.0.0` (verifying `import cryptography` after install; if install/import fails on an exotic Python like 3.15+, print a clear non-fatal `[WARNING]` that official `0003.cdb` decryption requires `cryptography>=42.0.0` and continue to `:check_unitypy`).
  - Align `UnityPy` install spec with `requirements.txt` (`UnityPy==1.25.4`, keeping non-fatal Raw Download fallback warning if unavailable).
  - Update banner text to `PriconneRe:TL - Kyouka Asset Explorer [GUI]` / `[CLI]` (drop colon to match `v1.1.5` branding).
- **`run_gui.sh` (PRESERVE `LF`):**
  - Add `u.find_spec('cryptography')` to fast-ready check + graceful `cryptography>=42.0.0` install step + align `UnityPy==1.25.4` install.
  - Fix argument forwarding (`B11`):
    ```sh
    if [ "$#" -eq 0 ]; then
      exec "$PY_CMD" kyouka_asset_explorer.py --gui
    else
      exec "$PY_CMD" kyouka_asset_explorer.py "$@"
    fi
    ```

---

### 1.7 Targeted Doc Hygiene Owned by Track 1 (`README.md`, `AGENTS.md`)
- **`README.md` (`B10`, `S09 R8`):**
  - Inspect lines ~90–100 and remove the exact duplicate boundary paragraph (keep one clean copy).
  - Add a concise 1-line note under manual install that `pystray` is optional for system-tray minimization when running from source.
  - Do **NOT** bump `Version 1.1.6` yet (bumped once to `1.1.7` in Final Chores Session).
- **`AGENTS.md`:**
  - Update `## Versioning rule` to codify docs-only decoupling: code, dependency, packaging, or CI-behavior merges to `main` increment `1.1.x` by 1; strictly documentation-only merges/commits do not require a version bump and skip Windows EXE/Discord release.
  - Update `## Validation and pull-request discipline` so Tier 2 explicitly covers `requirements.txt`, `.github/workflows/`, `.github/release/`, and all Unity/DB/CDB/CLI parsers, and notes that Tier 2 automatically includes any newly added/restored `tests/test_*.py` modules.

---

## 2. Files Strictly in Scope (Track 1 of 6)

- **Delete (4 stray audit files):**
  - `Reviews/2027-01-01-audit-s01-cdb-masterdb-gpt.md`
  - `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s05-media-atlas-renamer-gpt.md`
  - `Reviews/2027-01-01-audit-s11-release-ci-docs-gpt.md`
  - `Reviews/2027-01-01-audit-s10-ui-tools-infra-gpt.md`
- **Modify:**
  - `src/bundle_renamer.py` (+ any other `datetime.UTC` hit in `src/` or `assets/`)
  - `tests/run_tier.py`
  - `.github/release/release.py`
  - `.github/release/build.py`
  - `.github/workflows/quality.yml`
  - `.github/workflows/backup-to-gdrive.yml`
  - `run_gui.bat`, `run_cli.bat`, `run_gui.sh`
  - `README.md`, `AGENTS.md`

**Strictly OUT OF SCOPE for Track 1:**
- Any `tests/test_*.py` authoring, restoration, or execution (`unittest`/`pytest` deferred to Final Chores).
- `src/__init__.py` version bump, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `ROADMAP.md`, `docs/ledger/*`.
- Any production code in `src/` other than the Python 3.10 `datetime.UTC` fix.
- No `git push`, PR creation, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect the live files at `703ec9b4` and **push back, simplify, or propose a cleaner solution** on any of these points before implementing inline:

1. **`release-gate` job vs step inside `validate` (`quality.yml`):** Verify cleanly how `release-gate` behaves across ALL 5 workflow triggers: (a) `pull_request` to `main` (docs-only vs code bump vs unbumped code), (b) `pull_request` to `fix/**`, (c) `push` to `fix/**`, (d) `push` to `main` (docs-only vs release merge), and (e) `workflow_dispatch` with and without `recover_tag`. If an inline `release-gate` job has any subtle GitHub Actions `if:` edge case (remember `needs.release-gate.result == 'skipped'` when `release-gate` is skipped!), tighten the `if:` expression or propose a cleaner wiring!
2. **`tests/run_tier.py` Tier 2 = `discover(tests)` vs `TIER1 + TIER2 + unregistered`:** Evaluate whether making `build_suite("2")` simply verify `TIER1_MODULES` exist and run `discover(tests)` is cleaner than maintaining `TIER2_MODULES` + orphan union — especially since Final Chores will restore ~17 lean headless suites (zero GUI mocks).
3. **`build.py` frozen `cryptography` check (`--inspect-cdb` vs direct probe):** Inspect `src/coneshell_v3.py` and `src/cli.py::_run_noninteractive` (`--inspect-cdb`) live to verify the exact exit code / stdout output on a dummy 64-byte V3-magic file with `--cdb-skip-signature`, and verify whether `PyInstaller==6.16.0` needs `--collect-submodules cryptography` or already collects `cryptography` cleanly.
4. **Launchers `UnityPy==1.25.4` vs `pip install -r requirements.txt`:** Weigh whether `run_gui.bat`/`run_cli.bat`/`run_gui.sh` installing `UnityPy==1.25.4` could fail on Python 3.13/3.14 if wheels for `1.25.4` differ from `>=1.10.18` (check whether `UnityPy==1.25.4` has Python 3.10–3.13 wheels; if unsure, installing `UnityPy==1.25.4` with fallback to `UnityPy>=1.10.18` or keeping non-fatal fallback is safest).
5. **Discord `429` retry vs `announce()` testability:** Keep `send(text, before_send)` cleanly mockable so Final Chores can add deterministic unit tests for `429` retry + `401` rejection + `500` uncertain delivery in `tests/test_release_publication.py` without hitting real Discord.
6. **GitHub Action SHA pinning (`S11-08`):** Do NOT fabricate commit SHAs offline — keep existing `@v4`/`@v5` tags intact unless verified, and note it honestly in the handoff report.

---

## 4. Track 1 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile src/bundle_renamer.py tests/run_tier.py .github/release/build.py .github/release/release.py`
   - Parse `.github/workflows/quality.yml` and `.github/workflows/backup-to-gdrive.yml` with `yaml.safe_load` (verify valid YAML + expected job `needs:` / `if:` wiring).
   - Verify `run_gui.bat` / `run_cli.bat` remain `CRLF` and `run_gui.sh` remains `LF` (`bash -n run_gui.sh` if bash is available).
   - Run `git diff --check` and confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on branch `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(1/6): harden CI tier runner, release/backup workflows, launchers, and Py3.10 compat`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track1-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 2 (S01) — TESTS DEFERRED]`, recording:
   - Local checkpoint SHA & changed/deleted files.
   - Exact contracts implemented (including any design improvements or pushback adopted from §3).
   - Exact Remaining Verification checklist for the Final Chores Session (new unit tests for `test_run_tier.py` and `test_release_publication.py`, plus live Windows `.bat`/frozen EXE checks).
