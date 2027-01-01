# Implementation Plan — Marathon Track 1 of 6
## CI Safety Net, Docs-vs-EXE Decoupling, Release/Backup Hardening, Launchers, Py3.10 Compatibility & Stray-File Cleanup (`S11` + `S09 R1`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Live Verified Baseline:** `origin/main` @ `703ec9b448d7c24353cbd3ee85d3b6e1cf4a8efd` (base `v1.1.6` @ `81fcce33` + 4 misrouted audit `.md` commits `ed1d5a58`, `a4f64afe`, `66e1a317`, `703ec9b4`)
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon`
- **Audit Evidence Closed by Track 1:** `S11-01` (`B2`, `B3`, `B4`, `B18`), `S11 B5`/`B6` (docs-vs-EXE decoupling), `S11-04` (`B12`, `B13`), `S11-05` (`B9`), `S11-06`, `S11-07` (`B7`), `S11 B8`, `S11 B10`, `S11 B11`, `S11 B14`, `S11 B15`, `S11 B17`, and `S09 R1` (Python 3.10 startup crash).
- **Explicitly Deferred to Final Chores Session (Do NOT Do in Track 1):**
  - Restoring headless `tests/test_*.py` suites from `399f91a9` (`S11-02`/`B1`) and writing/running `unittest` suites.
  - Bumping `1.1.6 -> 1.1.7` in `src/__init__.py`, `README.md`, `LEDGER.md` and refreshing final test lists in `IMPLEMENTATION_STATUS.md`, `ROADMAP.md`, `docs/ledger/QUALITY_AND_REUSE.md` (done once after Track 6 + final test suite lock so zero drift reappears).

---

## 1. Live-Verified Defects & Exact Design Specifications

### 1.1 Remove 4 Misrouted Audit Reports Committed Directly to App Repo `main`
**Live evidence (`list_commits` @ `703ec9b4`):** Four GPT audit reports intended for `ImaterialC/A` were committed directly to `ImaterialC/Kyouka-Asset-Explorer` `main` (causing 4 consecutive red `windows-exe` runs) and have already been archived in `ImaterialC/A` (`9c654ffb`):
1. `Reviews/2027-01-01-audit-s01-cdb-masterdb-gpt.md` (`ed1d5a58`)
2. `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s05-media-atlas-renamer-gpt.md` (`a4f64afe`)
3. `Reviews/2027-01-01-audit-s11-release-ci-docs-gpt.md` (`66e1a317`)
4. `Reviews/2027-01-01-audit-s10-ui-tools-infra-gpt.md` (`703ec9b4`)

**Action:** Delete all four files (`git rm`) so the application repository root is clean and no longer carries stray `Reviews/` or nested `Kyouka-Asset-Explorer/Reviews/` trees.

---

### 1.2 Fix Python 3.10 Import-Time Crash (`S09 R1`)
**Live evidence (`src/bundle_renamer.py:13`):**
- `from datetime import UTC, datetime` raises `ImportError` on Python 3.10 (`datetime.UTC` was added in 3.11).
- Because `src/__init__.py` eagerly imports `dataminer -> local_bundle_reuse -> bundle_renamer`, this breaks startup on Python 3.10 even though `run_gui.bat` and `run_gui.sh` explicitly advertise Python 3.10 support.

**Action (`src/bundle_renamer.py`):**
- Replace `from datetime import UTC, datetime` with `from datetime import datetime, timezone`.
- Replace `datetime.now(UTC)` (around line 433) with `datetime.now(timezone.utc)`.
- Grep the rest of `src/` for any other `datetime.UTC` usage and fix identically if present (note: `.github/release/release.py` is addressed separately in §1.4 for `hashlib.file_digest`).

---

### 1.3 Harden Risk-Tiered Test Runner (`tests/run_tier.py` — `S11-01`, `B2`, `B3`, `B4`, `B18`)
**Live evidence (`tests/run_tier.py` @ `5b7f7f50`):**
1. **Line 104 (`lstrip("./")` bug):** `raw_path.strip().replace("\\", "/").lstrip("./")` strips ALL leading `.` characters, mutating `.github/workflows/quality.yml` → `github/workflows/quality.yml`, `.gitignore` → `gitignore`, `.github/FUNDING.yml` → `github/FUNDING.yml`. Every dotfile entry in `_TIER0_EXACT` and `_TIER2_EXACT` is dead code.
2. **Line 57 (`".txt"` suffix bug):** `_TIER0_SUFFIXES` contains `".txt"` and runs before Tier 2 checks, classifying `requirements.txt` as **Tier 0** (0 unit tests on `UnityPy`/dependency bumps!).
3. **Lines 74–97 (omitted Tier 2 parser/workflow/release modules):** Core Unity/DB/media/export modules (`src/asset_bundle.py`, `src/monobehaviour_extractors.py`, `src/typetree_provider.py`, `src/unity_text.py`, `src/unity_text_export.py`, `src/parser_lab.py`, `src/derivative_layout.py`, `src/atlas_utility.py`, `src/db_browser.py`, `src/mdb.py`, `src/master_db_translation.py`, `src/translation_export.py`, `src/delta_update.py`, `src/local_bundle_reuse.py`, `priconne_asset_extractor.py`, `kyouka_asset_explorer.py`, `.github/workflows/`, `.github/release/`) silently downgrade to Tier 1.
4. **Lines 21–39 & 148–157 (orphan `test_*.py` silent ignore):** `build_suite("1")` and `build_suite("2")` load only hardcoded module names, silently skipping any newly added or restored `tests/test_*.py` file.
5. **Lines 139–144 (unreachable `BASE_SHA` under-tiering):** When `detect_changed_files(base)` returns `None` (e.g., force-push or shallow history), `resolve_tier("auto", ...)` defaults to `"1"` instead of fail-safe `"2"`.

**Exact specification for `tests/run_tier.py`:**
1. **Path normalization (`classify_path`):**
   - Strip whitespace and convert `\` → `/`.
   - Remove ONLY literal leading `./` segments in a loop (`while path.startswith("./"): path = path[2:]`), then `path = path.lstrip("/")` (preserving leading `.` on `.github/...`, `.gitignore`, etc.).
2. **Priority order in `classify_path` (fail toward MORE validation, never less):**
   - Check **Tier 2** (`_TIER2_EXACT` and `_TIER2_PREFIXES`) **FIRST** — before Tier 0 suffixes/prefixes — so `requirements.txt` and `.github/workflows/*` can never be swallowed by `.txt` or generic doc rules.
   - `_TIER2_EXACT`: include `requirements.txt`, `tests/run_tier.py`, `.github/workflows/quality.yml`, `priconne_asset_extractor.py`, `kyouka_asset_explorer.py`.
   - `_TIER2_PREFIXES`: include `.github/workflows/`, `.github/release/`, `src/cli`, `src/coneshell`, `src/cdb`, `src/story_`, `src/cysp`, `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/db_updater.py`, `src/db_browser.py`, `src/mdb.py`, `src/master_db_translation.py`, `src/translation_export.py`, `src/asset_bundle.py`, `src/asset_inventory.py`, `src/bundle_content`, `src/monobehaviour_extractors.py`, `src/typetree_provider.py`, `src/unity_text`, `src/parser_lab.py`, `src/derivative_layout.py`, `src/atlas_utility.py`, `src/delta_update.py`, `src/files/`, and `tests/test_cli_`, `tests/test_coneshell`, `tests/test_cdb`, `tests/test_story_`, `tests/test_cysp`, `tests/test_bundle_renamer`, `tests/test_local_bundle_reuse`, `tests/test_atlas_`, `tests/test_db_browser`, `tests/test_unit_jsonl`, `tests/test_unity_text`, `tests/test_asset_inventory`, `tests/test_delta_update`, `tests/test_db_updater`, `tests/test_typetree`, `tests/test_monobehaviour`, `tests/test_parser_lab`.
   - Check **Tier 0** next (`_TIER0_EXACT`, `_TIER0_PREFIXES`, `_TIER0_SUFFIXES`) — remove bare `".txt"` from `_TIER0_SUFFIXES` OR keep `".txt"` safely below the Tier 2 check (prefer removing bare `".txt"` unless restricted to `docs/` so future root dependency/config `.txt` files cannot silently downgrade to Tier 0).
   - Default fallback for any unrecognized path: **Tier 1** (conservative).
3. **Orphan test protection (`discover_unregistered_tests` + `build_suite`):**
   - Scan `Path(__file__).resolve().parent` for `test_*.py` modules.
   - In `build_suite("2")`: load `TIER1_MODULES` + `TIER2_MODULES` + **all discovered `tests.test_*` modules not yet listed in either tuple** (sorted deterministically, printing an explicit `[run_tier] Including unregistered test module(s) in Tier 2: ...` notice). Also handle cleanly if a listed module is absent only if intentional? No — listed modules in `TIER1_MODULES`/`TIER2_MODULES` MUST exist (fail loudly if missing).
   - Keep `TIER1_MODULES` fast and focused (core safety), and make `TIER2` impossible to silently ignore newly added or restored headless suites.
4. **Safe fallback on missing diff (`resolve_tier`):**
   - When `requested == "auto"` and `detect_changed_files(base)` returns `None`, fail safe to **`"2"`** (not `"1"`).

---

### 1.4 Decouple Docs-Only Commits from Release Gate & Harden Release Pipeline (`.github/release/release.py`, `.github/release/build.py`, `.github/workflows/quality.yml` — `B5`, `B6`, `B7`, `B8`, `B14`, `B15`, `B17`, `S11-06`)
**Live evidence (`PR #209`, `PR #210`, `5b7f7f50`):**
1. **`release.py:16` import-time crash (`B14`):** `REPO = os.environ["GITHUB_REPOSITORY"]` runs at import time; importing `build.py` or `release.py` locally fails with `KeyError`.
2. **`release.py:55` Python 3.10 incompatibility (`B15`):** `hashlib.file_digest` requires Python 3.11+.
3. **`release.py:41-50` & `quality.yml` docs-only redness (`B5`):** `windows-exe` runs unconditionally on every `main` push and PR, calling `build.py` → `revision()`, which raises `ValueError("Unexpected version transition (1, 1, 6) -> (1, 1, 6)")` whenever `__version__` did not increment.
4. **`release.py:155-171` single-shot 43 MB upload (`B8`):** One `http.client.HTTPSConnection("uploads.github.com", timeout=120)` POST with zero retry on transient network/5xx error, and cross-run recovery fails if a rebuilt EXE has a new digest.
5. **`release.py:179-180` Discord `429` treated as permanent rejection (`B7`, `S11-07`):** `if 400 <= response.status < 500: return None` drops status code, body, and `Retry-After`, causing `announce()` to abort with `"Discord rejected the post. Fix the webhook before retrying."`.
6. **`quality.yml:129-131` (`B17`):** `publish` job holds `contents: write` without `persist-credentials: false` on `actions/checkout`.
7. **`build.py:24-33` (`S11-06`):** Frozen EXE smoke checks `--app-version`, `--help`, and `KyoukaData` isolation, but does not verify bundled `_MEIPASS` resource resolution or frozen parser/crypto availability.

**Exact specification:**
1. **Lazy env resolution & Py3.10+ digest (`release.py` & `build.py`):**
   - Replace module-level `REPO = os.environ["GITHUB_REPOSITORY"]` and `WEB = ...` with helper functions `_repo()` / `_web()` (preserving compatibility if existing `tests/test_release_publication.py` reads `release.WEB` or monkeypatches `os.environ` — **CRITICAL SEAM CHECK:** `tests/test_release_publication.py:34` reads `release.WEB`! Keep `REPO` / `WEB` populated when `GITHUB_REPOSITORY` is set in env at import time OR resolve dynamically via module `__getattr__` / fallback `os.environ.get("GITHUB_REPOSITORY", "")` so `import build` / `import release` works without `GITHUB_REPOSITORY` AND `test_release_publication.py`'s `release.WEB` still works seamlessly!).
   - In `digest(path)`: use `hashlib.file_digest(stream, "sha256").hexdigest()` when available (`hasattr(hashlib, "file_digest")`), else stream 1 MiB chunks into `hashlib.sha256()`.
   - In `build.py`: support `--local` (or fallback when `GITHUB_SHA` is absent) to read `__version__` directly from `src/__init__.py` for local developer builds, while CI mode still enforces `revision()`.
2. **Docs-only vs Release-required gate (`release.py` + `quality.yml`):**
   - Define a clear, conservative `is_docs_only_change(files: Sequence[str]) -> bool` predicate in `release.py`: returns `True` ONLY when `files` is non-empty and EVERY changed path is strictly documentation/meta (`*.md`, `docs/**`, `Reviews/**`, `Kyouka-Asset-Explorer/Reviews/**`, `.github/copilot-instructions.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`) — NEVER `src/**`, `assets/**`, `config/**`, `requirements.txt`, `run_*`, `tests/**`, `.github/workflows/**`, or `.github/release/**`.
   - Add a `check` / `should-release` action (or extend `quality.yml`'s `validate` / lightweight gate job) that compares `base` vs `head` (`base = github.event.pull_request.base.sha` on PR, `github.event.before` or `HEAD^1` on `push`):
     - If `old_version == new_version` AND `is_docs_only_change(changed_files)` is `True`: output `release_needed=false` (exit `0`). `windows-exe` and `publish` skip cleanly; CI stays **GREEN** and no EXE or Discord noise is produced!
     - If `old_version == new_version` AND `is_docs_only_change(changed_files)` is `False`: **fail closed** with an actionable error (`Code/config/CI changed without incrementing __version__ in src/__init__.py`).
     - If `new_version` is valid (`(1, 1, old[2] + 1)` or `(1, 0, *) -> (1, 1, 0)`): output `release_needed=true` and proceed with `windows-exe` + `publish` + `announce`.
     - If `new_version` is an invalid jump (e.g., `+2` or downgrade): **fail closed** regardless of changed files.
   - **Important compatibility check:** On `workflow_dispatch` with `recover_tag`, keep existing recovery routing intact (bypass `windows-exe`, run `publish` → `announce` only).
3. **Resilient 43 MB EXE Upload (`release.py::publish`):**
   - Retry upload up to 3 attempts with bounded backoff (`2s, 6s`) on `OSError`, `http.client.HTTPException`, `TimeoutError`, or HTTP `5xx`/`429`.
   - Before each retry attempt, re-fetch `api(endpoint)` to check if the asset actually landed on the draft (avoiding duplicate-asset `422` if the server completed the upload after a read timeout).
   - Keep the existing `verify_asset` SHA-256 verification before flipping `draft=False` and again after publication.
4. **Discord `429` Rate-Limit Handling & Diagnostics (`release.py::send` & `announce`):**
   - Preserve the anti-duplicate guarantee: invoke `before_send()` (`record("sending")`) **once** before the first POST; keep network/5xx/malformed-receipt errors as `uncertain` (`sending`) without blind retries!
   - When `response.status == 429`: read the response body (bounded, e.g., ≤ 8 KiB) and `Retry-After` header / JSON `retry_after` field. Since Discord explicitly rejected delivery with `429` (no message was created), sleep `min(max(retry_after, 1.0), 30.0)` and retry up to 2 times (total 3 attempts) within the same run. If still `429` after retries, return a distinct retryable/rate-limited rejection so `announce()` resets state to `pending` and raises a clear message including HTTP `429` and retry delay (never logging the webhook URL/token).
   - For other `4xx` (`400`, `401`, `403`, `404`, etc.): capture the HTTP status code and a short sanitized excerpt (redacting any URL/token) into the raised error after resetting state to `pending`, so operators can distinguish bad webhook (`401/404`) from payload error (`400`) from rate limit (`429`).
5. **Frozen EXE Self-Check (`build.py` — `S11-06`):**
   - Keep the existing `--app-version`, `--help`, and isolated `KyoukaData` + empty-temp-CWD assertions.
   - Add one fast, zero-network frozen smoke check that exercises `_MEIPASS` bundled resource loading (e.g., running `Kyouka.exe --resolve-alias kyouka` from the temp CWD and confirming exit `0` + valid JSON output without writing to temp CWD — Smart Agent must verify live `--resolve-alias` needs zero network and loads `RESOURCE_ROOT/config/aliases.json` cleanly in frozen mode, or propose an even cleaner built-in `--self-check` / alternative smoke if `--resolve-alias` touches DB).
6. **`quality.yml` Credentials Hygiene (`B17`):**
   - Add `persist-credentials: false` to `actions/checkout` in the `publish` job (verify `git ls-remote origin` and `gh api` continue working because `GH_TOKEN` is passed via `env:` and the repo is public — or if `git ls-remote` needs token on private forks, keep `api(...)` or pass no persisted credential).

---

### 1.5 Harden `.github/workflows/backup-to-gdrive.yml` (`S11-04`, `B12`, `B13`)
**Live evidence (`955e4465`):**
- Missing `permissions:` block (inherits default repo token scope).
- `cancel-in-progress: true` cancels active `rclone sync` mid-run on rapid pushes.
- `branches:` still lists legacy `master`.
- `|| (curl -fsSL https://rclone.org/install.sh | sudo bash)` executes unpinned remote shell script as root.
- `rclone sync ... --delete-excluded` has no `--max-delete` safety ceiling.
- `actions/checkout@v4` omits `persist-credentials: false`.

**Action (`.github/workflows/backup-to-gdrive.yml`):**
- Add top-level `permissions: { contents: read }`.
- Change `cancel-in-progress: true` → `cancel-in-progress: false`.
- Remove legacy `master` from `push.branches` (keep `main`).
- Add `with: { persist-credentials: false }` to `actions/checkout@v4`.
- Remove the `|| (curl -fsSL https://rclone.org/install.sh | sudo bash)` fallback; rely strictly on `sudo apt-get update -qq && sudo apt-get install -y -qq rclone` (fail cleanly if unavailable).
- Add `--max-delete 500` to `rclone sync` commands as a destructive-mirror guardrail (note: still allows normal cleanup while blocking accidental total-repo wipe from a filter typo).

---

### 1.6 Fix Launchers (`run_gui.bat`, `run_cli.bat`, `run_gui.sh` — `S11-05`/`B9`, `B11`)
**Live evidence (`06e8f993`, `6f0c2f2b`, `023a0acf`):**
1. **Missing `cryptography>=42.0.0` & unbounded `UnityPy>=1.10.18`:** All three launchers check/install only `requests`, `Pillow`, and `UnityPy>=1.10.18`, omitting `cryptography>=42.0.0` from `requirements.txt` (needed for Coneshell V3 `0003.cdb` decoding/export).
2. **`run_gui.sh` swallows `--cli` (`B11`):** Always executes `exec "$PY_CMD" kyouka_asset_explorer.py --gui "$@"`, so `./run_gui.sh --cli` launches the GUI instead of CLI.
3. **Branding consistency:** `run_gui.bat` & `run_cli.bat` still print `Kyouka: Asset Explorer` (colon) instead of `Kyouka Asset Explorer` (`v1.1.5` branding).
4. **Line endings (CRITICAL `.gitattributes`):** Preserve `CRLF` on `*.bat` and `LF` on `*.sh`.

**Action:**
- **`run_gui.bat` & `run_cli.bat`:**
  - Include `u.find_spec('cryptography')` in the fast-ready check alongside `requests`, `PIL`, `UnityPy`.
  - In the dependency install flow, install/verify `cryptography>=42.0.0` (if pip fails on an exotic Python version like 3.15+, print a clear non-fatal warning that `0003.cdb` decryption requires `cryptography>=42.0.0` and continue launching — matching the graceful `UnityPy` behavior).
  - Align the `UnityPy` install spec with `requirements.txt` (`UnityPy==1.25.4`, falling back or warning cleanly if unavailable on Python 3.14+/3.15+ so users aren't blocked from Raw Download mode).
  - Update echo banners to `PriconneRe:TL - Kyouka Asset Explorer [GUI]` / `[CLI]` (drop colon) while keeping existing `find_spec` fast-path semantics.
- **`run_gui.sh`:**
  - Add `cryptography` spec check + graceful install (`cryptography>=42.0.0`) and align `UnityPy==1.25.4` install.
  - Fix argument forwarding (`B11`): if `$# -eq 0`, exec `"$PY_CMD" kyouka_asset_explorer.py --gui`; if arguments are supplied (e.g., `./run_gui.sh --cli`, `--help`, `--manifest ...`), exec `"$PY_CMD" kyouka_asset_explorer.py "$@"` without prepending `--gui`.

---

### 1.7 Targeted Doc Hygiene Owned by Track 1 (`README.md`, `AGENTS.md`)
- **`README.md` (`B10` + `S09 R8`):**
  - Remove the exact duplicate 516-char boundary paragraph (`README.md:94` vs `:96`; inspect live lines first and keep one clean copy).
  - Add a 1-line note under manual Python installation mentioning that `pystray` is optional for system-tray minimization when running from source.
  - Do **NOT** bump `Version 1.1.6` yet (version sync happens once at the end of the marathon).
- **`AGENTS.md`:**
  - Update `## Versioning rule` to reflect docs-only decoupling: code, dependency, packaging, or CI-behavior merges increment `1.1.x` by 1; pure documentation PRs/commits do not require a version bump or EXE/Discord release.
  - Update `## Validation and pull-request discipline` so Tier 2 explicitly notes `requirements.txt`, workflows/release scripts, and all Unity/DB/CDB/CLI parsers, and notes that new `tests/test_*.py` modules are automatically picked up by Tier 2.

---

## 2. Files Strictly in Scope (Track 1 of 6)

- **Delete (4 stray audit files):**
  - `Reviews/2027-01-01-audit-s01-cdb-masterdb-gpt.md`
  - `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s05-media-atlas-renamer-gpt.md`
  - `Reviews/2027-01-01-audit-s11-release-ci-docs-gpt.md`
  - `Reviews/2027-01-01-audit-s10-ui-tools-infra-gpt.md`
- **Modify:**
  - `src/bundle_renamer.py` (1-line `timezone.utc` fix for Python 3.10; grep `src/` for any other `datetime.UTC`)
  - `tests/run_tier.py`
  - `.github/release/release.py`
  - `.github/release/build.py`
  - `.github/workflows/quality.yml`
  - `.github/workflows/backup-to-gdrive.yml`
  - `run_gui.bat`, `run_cli.bat`, `run_gui.sh`
  - `README.md`, `AGENTS.md`

**Strictly OUT OF SCOPE for Track 1 (reserved for Tracks 2–6 & Final Chores):**
- Any `tests/test_*.py` authoring, restoration, or execution (`unittest`/`pytest` deferred to Final Chores).
- `src/__init__.py` version bump, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `ROADMAP.md`, `docs/ledger/*` (deferred to Final Chores after Tracks 2–6 complete).
- Any production code in `src/` other than the Python 3.10 `datetime.UTC` fix in `src/bundle_renamer.py` (and any other `datetime.UTC` hit in `src/`).
- No `git push`, PR creation, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect the live files at `703ec9b4` and **challenge, simplify, or propose a cleaner solution** on any of these design points before coding inline:

1. **Docs-only detection in `quality.yml` vs `release.py`:** Is a lightweight `release-gate` job in `quality.yml` (computing `release_needed` output once and gating both `windows-exe` and `publish`) cleaner than duplicating skip logic inside `build.py` and `release.py`? Also check how `base` SHA behaves cleanly on BOTH `pull_request` (`github.event.pull_request.base.sha`) and `push` to `main` (`github.event.before`, handling first-push/zero-SHA and multi-commit pushes where prior commits were docs-only).
2. **`tests/run_tier.py` Tier 2 = `discover(tests)` vs explicit tuple + orphan union:** Since `v1.1.4` removed all brittle GUI mocks and the Final Chores Session will only restore lean headless suites (~30 files total), is making Tier 2 simply **discover all `tests/test_*.py`** (while Tier 1 stays the fast 9–12 module core subset) simpler and more drift-proof than maintaining a second static `TIER2_MODULES` tuple? Evaluate trade-offs honestly.
3. **Frozen EXE `_MEIPASS` self-check in `build.py`:** Verify live whether `Kyouka.exe --resolve-alias kyouka` is 100% offline/zero-DB-write and exercises `RESOURCE_ROOT/config/aliases.json` cleanly, or whether a different existing CLI flag (or small frozen probe) is cleaner without adding bloated CLI flags.
4. **`release.py` `REPO`/`WEB` compatibility with `tests/test_release_publication.py`:** Verify `tests/test_release_publication.py` lines 1–64 live so removing the import-time `KeyError` never breaks `release.WEB` or existing monkeypatches.
5. **Launcher `UnityPy==1.25.4` vs `UnityPy>=1.10.18`:** Weigh whether `run_gui.bat`/`run_cli.bat`/`run_gui.sh` should install `UnityPy==1.25.4` directly (matching `requirements.txt`) or run `pip install -r requirements.txt` with a fallback if `UnityPy`/`cryptography` fails on newer Python versions.
6. **GitHub Action SHA pinning (`S11-08` / `B17`):** Do NOT guess or fabricate commit SHAs for `actions/checkout`, `actions/setup-python`, or `actions/upload-artifact` if unverified offline — leave tag pins intact unless exact verified SHAs are known, and note it cleanly in the handoff report.

---

## 4. Track 1 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile src/bundle_renamer.py tests/run_tier.py .github/release/build.py .github/release/release.py`
   - Parse `.github/workflows/quality.yml` and `.github/workflows/backup-to-gdrive.yml` with `yaml.safe_load` (or verify YAML syntax cleanly).
   - Verify `run_gui.bat` / `run_cli.bat` remain CRLF and `run_gui.sh` remains LF (`bash -n run_gui.sh` if bash is present).
   - Confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on branch `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(1/6): harden CI tier runner, release/backup workflows, launchers, and Py3.10 compat`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track1-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 2 (S01) — TESTS DEFERRED]`, recording:
   - Local checkpoint SHA & changed/deleted files.
   - Exact contracts implemented (including any design improvements or pushback adopted from §3).
   - Exact Remaining Verification checklist for the Final Chores Session (unit test cases to add in `test_release_publication.py` & new `test_run_tier.py`, live Windows `.bat`/EXE checks).
