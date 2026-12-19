# Implementation Plan — M-OPS-01: Operational Worker Dispatch, Dual Delivery, Monitoring Dashboard & 1-Click Collect

- **Date:** 2026-12-20 (Rev 1 — For Owner Review & Decision Lock)
- **Author:** Antigravity (Plan Mode)
- **Target Core Repository:** `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`, baseline `main@ed40c743db11d985208a7047c84bce8f3ed1e9c6`)
- **Worker Ecosystem Repository:** `ImaterialC/Mimi` (baseline `cc12f960d79f9fb69a1081de21da716369513655` — **must be switched Private and cleared before live JP push**)
- **Requirements Anchor:** `ImaterialC/A@4b118881dbd12c757237ee367a66d183694e1c76` (`Mimi/Plans/2026-12-20_M-OPS-01_Worker_Ecosystem_And_SkillEffect_Wishlist.md`)
- **Locked Core Invariants Preserved:**
  - Python 3.12 **stdlib-only runtime** (`pyproject.toml` `dependencies = []`; zero `requests`, `PyGithub`, `jinja2`).
  - `$0` external LLM API budget.
  - **Zero SQLite schema bump** (`SCHEMA_VERSION = "2"`; `src/mimi/db/schema.sql` & `src/mimi/db/store.py` untouched).
  - Strict two-repo isolation: `ImaterialC/Leave-it-to-Mimi` stays strictly local/invisible to workers; `v3-safe-external-1` omits full glossary, voice profiles, and reserved deterministic names from all external payloads.
  - Dual-profile compatibility: `v2` remains default; `v3-safe-external-1` explicit opt-in with pre-`WorkspaceStore` read-only snapshot/profile guards (`exit 4`).
  - Authoritative local validation: all collected responses pass existing `import_responses()` anti-drift preflight + 7-Gate validator (`ack_warnings=False`); workers never invoke `approve --ack-warnings`, `sync-edits --ack-warnings`, or `export --apply`.

---

## 1. Goal Description

Eliminate manual "mule" file-shuttling in `Leave-it-to-Mimi` by introducing a cohesive operational dispatch-and-collect layer (`src/mimi/ops/`) exposed via two CLI subcommands (`mimi dispatch` and `mimi collect`) and thin interactive `.bat` menu entry points in `mimi.bat`.

The workflow supports **two complementary worker delivery modes** under one unified dispatch manifest, one self-contained local HTML dashboard (`workspace/worker_dashboard.html`), and one idempotent 1-click collect/validate command:

1. **Mode 1 — Remote GitHub MCP Worker (`ImaterialC/Mimi`):**
   - Prepares/reuses snapshot-bound workpacks, bin-packs them into balanced worker assignments, syncs & pushes `runs/<dispatch_id>/` + compact `WORKER_RULES.md` to private `ImaterialC/Mimi` via local `git` (using Windows Git Credential Manager; zero extra auth CLI required).
   - Generates and opens `workspace/worker_dashboard.html` with 1-click **Copy Prompt** buttons and live **Refresh Status** (querying GitHub REST API directly with an opt-in Fine-Grained Read-Only PAT stored only in browser `localStorage`, plus a zero-PAT local Git status fallback).
   - Each remote AI worker operates on its own branch `worker/<dispatch_id>/w<NN>`, writes strictly disjoint files under `runs/<dispatch_id>/responses/w<NN>/<workpack_id>.json`, opens a PR, and attempts squash-merge (falling back gracefully to leaving the PR open if merge is blocked/unavailable).
2. **Mode 2 — ZIP Round-Trip Worker (High-Reasoning Sandbox AIs):**
   - Bundles larger batches of `.workpack.json` files + compact `README_WORKER.md` + `ASSIGNMENT.json` + lightweight stdlib pre-submission checker (`check_bundle.py`) into per-worker archives (`worker_01.zip`, ...), paired with matching Copy Prompt cards and local progress checklists in the same `worker_dashboard.html`.
   - Maintainer drops returned `.zip` files into `workspace/inbox/` and runs 1-click Collect to safely extract (zip-slip/bomb-protected, filtering out re-zipped input packs & `__MACOSX` clutter), deduplicate, import, and 7-Gate validate into `mimi.db`.

---

## 2. Critical Evaluation, Codebase Constraints & Alternative Approaches

Before locking implementation details, deep inspection of `D:\Leave-it-to-Mimi@ed40c743` surfaced **six concrete technical constraints and failure modes** that directly shape this design:

### 2.1 Skewed Workpack Sizes Break Pure "N Packs per Worker" Assignment
- **Observed constraint:** `split_workpacks()` groups strictly by `(category, unit_id, grp_label)`. In real workspace dumps (`g0001` vs. `g0002`), `Character` packs average **2 entries (~2–6 KB)** each, while `Items` packs hold **39–80 entries (~34–60 KB)** each.
- **Criticism of naive pack-count splitting:** Assigning a fixed `--packs-per-worker 5` produces 10-entry micro-jobs for `Character` (wasting entire AI worker sessions) and 400-entry mega-jobs for `Items`/`Skills` (causing context fatigue, dropped entries, or truncated JSON in GitHub MCP tabs).
- **Recommended design:** Bin-pack workpacks using **triple budgets** (`max_entries_per_worker`, `max_jp_chars_per_worker`, `max_packs_per_worker`) while keeping same-category/unit packs contiguous. Still allow explicit `--packs-per-worker N` or `--workers N` overrides when manual sharding is desired.

### 2.2 Private `ImaterialC/Mimi` + `file://` HTML Dashboard Authentication Reality
- **Observed constraint:** Once `ImaterialC/Mimi` is flipped to **Private**, unauthenticated `fetch("https://api.github.com/repos/ImaterialC/Mimi/...")` returns **`404 Not Found`**. Meanwhile, hardcoding a PAT inside `worker_dashboard.html` on disk is unsafe (easily leaked if the HTML is shared/copied), and Chromium's `localStorage` on `file://` is scoped per file path (so a new HTML filename per dispatch would forget the token every run).
- **Recommended design (Zero-Secret Hybrid):**
  1. Always publish the live dashboard to a **stable path** `workspace/worker_dashboard.html` (with an archived copy under `workspace/dispatch/<dispatch_id>/worker_dashboard.html`).
  2. Provide a masked **"Connect GitHub Read-Only Token"** input inside the dashboard UI instructing a **Fine-Grained PAT** scoped exclusively to `ImaterialC/Mimi` with **`Contents: Read` + `Pull requests: Read`** (zero write scopes), persisted only in browser `localStorage` (or session-only `sessionStorage`) with a 1-click **Clear Token** button.
  3. Fetch full status for all workers in just **2 API calls per refresh**:
     - `GET /repos/{owner}/{repo}/pulls?state=all&per_page=100` (maps `worker/<dispatch_id>/w<NN>` -> `OPEN` / `MERGED` / `CLOSED` PR number & URL).
     - `GET /repos/{owner}/{repo}/git/trees/main?recursive=1` (counts exact landed `runs/<dispatch_id>/responses/w<NN>/*.json` files on `main` regardless of worker count).
  4. Provide a **Zero-PAT Fallback**: `mimi dispatch --status` and `mimi collect --dry-run` inspect `ImaterialC/Mimi` directly over `git fetch` using Windows Git Credential Manager (already verified working on this machine without `gh auth login`) and refresh a local status snapshot embedded in `worker_dashboard.html`.
- **Alternative considered:** Running a local stdlib HTTP proxy (`http://127.0.0.1:<port>`) backed by `git` so the browser needs no PAT at all. *Verdict:* Keep the static self-contained HTML as default (zero background daemon to manage/kill), and optionally add a tiny `mimi dispatch --serve` helper later only if `file://` `localStorage` ever hits browser restrictions.

### 2.3 Incremental Multi-Worker Collection vs. Existing `importer.py` All-or-Nothing Gate
- **Observed constraint:** In `src/mimi/workpack/importer.py`:
  - `require_complete_packs=False` accepts *truncated partial single packs* (e.g., 35/39 entries -> status `IMPORTED`), which is undesirable for worker QA.
  - `require_complete_packs=True` with all generation IDs aborts the **entire** import with zero DB writes if even 1 worker is still running.
  - Re-importing an already-`VALIDATED` workpack raises a drift rejection (`importer.py:368-373`), and any stray `.json`/`.md` file (like `README.md` or `DISPATCH_MANIFEST.json`) in `responses_dir` causes a `parse_error`.
- **Recommended design (Zero Regression to `importer.py`):**
  - `mimi collect` stages ONLY verified, non-duplicate, dispatch-matching response files for **not-yet-`VALIDATED`** workpacks into a clean isolated directory `workspace/responses/collect_<dispatch_id>_<ts>/` (skipping already-`VALIDATED` packs cleanly as `already_collected`).
  - It then calls existing `import_responses(..., expected_packs=newly_submitted_ids, require_complete_packs=True)`!
  - **Result:** Every submitted pack is enforced 100% entry-complete and atomic; completed workers can be banked incrementally while remaining workers finish; passing `--require-all` enforces 100% dispatch completion; and `importer.py` needs zero breaking edits!

### 2.4 GitHub MCP Worker Merge Failures & Unmerged PR Recovery
- **Criticism of merge-only collection:** AI workers using GitHub MCP occasionally hit a transient `409`/`405` base-branch race when two workers merge in the same second, or run on an MCP server without `merge_pull_request` permissions.
- **Recommended design:**
  - Disjoint per-worker paths (`runs/<dispatch_id>/responses/w<NN>/<workpack_id>.json`) guarantee zero textual merge conflicts.
  - Worker prompt instructs: branch -> commit -> open PR -> attempt squash-merge (retry once if base branch moved) -> if still blocked, **leave PR open and stop** (never push directly to `main` or force-push).
  - `mimi collect` checks `origin/main` **and** scans unmerged `origin/worker/<dispatch_id>/w*` refs via `git ls-remote` / `git ls-tree`. It reports any ready unmerged worker branches clearly and supports `--include-unmerged` (and an interactive prompt in `.bat`) to collect their files via `git show` so zero AI work is ever lost.

### 2.5 Ship `.workpack.json` (Not `.prompt.md`) + Sandbox `check_bundle.py`
- **Observed constraint:** `.workpack.json` is already sanitized under `v3-safe-external-1` (no `_linked_entries`, no `glossary_v3_name`, no voice profiles, 100% batch-matched `relevant_glossary`). Shipping both `.workpack.json` and `.prompt.md` wastes ~40% extra repo/ZIP bytes and confuses sandbox scripts.
- **Recommended design:**
  - Ship **`.workpack.json` only** in `ImaterialC/Mimi` and Mode 2 ZIPs, paired with one compact `WORKER_RULES.md` (Mode 1) or `README_WORKER.md` (Mode 2).
  - In Mode 2 ZIPs, include a lightweight ~90-line stdlib `check_bundle.py` (strictly labeled *pre-submission structural check only*; zero full glossary, zero Mimi internals) that lets ChatGPT/Astra verify exact `workpack_id`, exact `binding_sha256`, 100% `entry_id` coverage, placeholder/tag parity, and auto-create `worker_<NN>_responses.zip` before download. This eliminates the #1 cause of wasted sandbox round-trips (1 dropped entry or 1 mistyped hex char).

### 2.6 Keep `mimi.bat` Thin; Put Interactive UX in Python (`wizard.py`)
- **Criticism of complex `.bat` menus:** Windows `cmd.exe` batch scripting is brittle with UTF-8, spaces, parentheses, delayed expansion, and live DB queries.
- **Recommended design:** Keep `mimi.bat` as a clean launcher calling `py -3.12 -m mimi dispatch --interactive` and `py -3.12 -m mimi collect --interactive`. All menus, live `mimi.db` untranslated category counts, preset previews, validation, and browser auto-open live in pure Python (`src/mimi/ops/wizard.py`) backed by 100% scriptable, unit-testable non-interactive CLI flags.

---

## 3. User Review Required & Open Decisions

> [!IMPORTANT]
> **Manual GitHub Prerequisite (`ImaterialC/Mimi`):** Before running any live Mode 1 `git push`, `ImaterialC/Mimi` (currently **Public** at `cc12f960` with legacy `docs/`, `schemas/`, `src/`, `tests/`) must be switched to **Private** in GitHub Settings. As a fail-closed guardrail, `mimi dispatch` will refuse to push until `"worker_repo_confirmed_private": true` is explicitly set in `local_config.json` (or `--confirm-private` is passed).

> [!NOTE]
> Please confirm or adjust these **4 design decisions** before execution starts (all have recommended defaults):
> 1. **Dashboard Auth on Private `ImaterialC/Mimi`:** Approve the **Fine-Grained Read-Only PAT in browser `localStorage`** (at stable `workspace/worker_dashboard.html`) + zero-PAT local `git` CLI fallback (`mimi dispatch --status`), or prefer a local `127.0.0.1` Python HTTP dashboard server (`mimi dispatch --serve`) instead? *(Recommended: static HTML + `localStorage` Read-Only PAT + local CLI fallback.)*
> 2. **Worker Capacity Assignment:** Approve **triple-budget bin-packing** (`entries` + `jp_chars` + `packs` caps) with 3 presets (`precision`, `standard`, `bulk-zip`) plus `--packs-per-worker` / `--workers` overrides? *(Recommended: Yes.)*
> 3. **Mode 2 Sandbox Pre-Checker (`check_bundle.py`):** Include the lightweight stdlib structural pre-checker & auto-zipper inside each `worker_<NN>.zip`? *(Recommended: Yes — catches dropped entries & `binding_sha256` typos before download while local 7-Gate remains authoritative.)*
> 4. **Unmerged Worker Branches in Mode 1:** Should `mimi collect` collect merged `origin/main` responses by default and prompt/offer `--include-unmerged` for open worker PR branches (never auto-merging remote PRs from local `collect`), or should `collect` stay strictly `origin/main`-only? *(Recommended: `origin/main` default + clear reporting of open worker branches + opt-in `--include-unmerged`.)*

---

## 4. End-to-End Architecture & Workflows

```mermaid
flowchart LR
    subgraph Local["D:\\Leave-it-to-Mimi (Local Core Engine — Never Shared)"]
        DB[(data/mimi.db)]
        Split["mimi split + env-init\n(v3-safe-external-1 / v2)"]
        Dispatch["mimi dispatch\n(bin-pack + manifest + dashboard)"]
        Dash["workspace/worker_dashboard.html\n(Copy Prompt + GitHub API Refresh)"]
        Collect["mimi collect\n(fetch/extract + dedup + stage)"]
        Import["import_responses()\n(Anti-Drift + 7-Gate Validator)"]
        Stage["export --stage / --apply\n+ effective-map --staged"]
    end

    subgraph Mode1["Mode 1: ImaterialC/Mimi (Private Repo)"]
        MMain["main: runs/<id>/packs/*.workpack.json\n+ WORKER_RULES.md"]
        WBranch["worker/<id>/w01..wNN\n-> PR -> squash-merge"]
        MResp["main: runs/<id>/responses/wNN/*.json"]
    end

    subgraph Mode2["Mode 2: ZIP Round-Trip (Sandbox AIs)"]
        OutZip["workspace/dispatch/<id>/zips/\nworker_01.zip .. worker_NN.zip"]
        Sandbox["ChatGPT / Astra Sandbox\n(+ check_bundle.py)"]
        Inbox["workspace/inbox/\nworker_01_responses.zip"]
    end

    DB --> Split --> Dispatch
    Dispatch --> Dash
    Dispatch -- "git push (Mode 1)" --> MMain
    MMain --> WBranch --> MResp
    MResp -. "Live Status (Read-Only PAT)" .-> Dash
    MResp -- "git fetch (Mode 1)" --> Collect

    Dispatch -- "zipfile (Mode 2)" --> OutZip
    OutZip --> Sandbox --> Inbox
    Inbox -- "safe extract (Mode 2)" --> Collect

    Collect --> Import --> DB --> Stage
```

### Capacity Presets Matrix (`src/mimi/ops/presets.py`)

| Preset | Target Mode / Models | Split Budgets (`--prepare`) | Worker Assignment Budgets | Typical Workload |
| :--- | :--- | :--- | :--- | :--- |
| `precision` | Mode 1 (Skills, Character dialogue, tricky flavor) | `25` entries / `2,500` JP chars / `60` terms | `50` entries / `4,500` JP chars / `4` packs | High-care, nuanced JP->EN |
| `standard` | Mode 1 default (Gemini Helium/Neon High via GitHub MCP) | `50` entries / `4,500` JP chars / `60` terms | `100` entries / `9,000` JP chars / `5` packs | General mixed batches |
| `bulk-zip` | Mode 2 default (ChatGPT / Astra 6.3 High sandbox) | `80` entries / `6,000` JP chars / `60` terms | `320` entries / `24,000` JP chars / `12` packs | Items, UI, Equipment, bulk catalogs |

*(All budgets can be overridden individually via `--workers`, `--packs-per-worker`, `--max-entries-per-worker`, `--max-jp-chars-per-worker`, or interactively in `mimi.bat`.)*

### Remote `ImaterialC/Mimi` Repository Layout (Clean Worker Board)

```text
ImaterialC/Mimi/ (Private)
├── README.md                              # Worker-board overview (zero mention of Leave-it-to-Mimi internals)
├── WORKER_RULES.md                        # Compact v3-safe-external-1 translation, tag & JSON schema rules
├── ACTIVE_DISPATCH.json                   # Pointer to latest dispatch_id & run path
└── runs/
    └── <dispatch_id>/                     # e.g. d_20261220_061500_g0003_9f4a2b
        ├── DISPATCH_MANIFEST.json         # Public assignment manifest (workers, pack IDs, binding_sha256s)
        ├── packs/
        │   └── <workpack_id>.workpack.json
        └── responses/
            └── .gitkeep                   # Workers write runs/<dispatch_id>/responses/w<NN>/<workpack_id>.json
```

---

## 5. Proposed Changes (Component by Component)

### Component 1: Configuration (`config/default_config.json`, `src/mimi/config.py`)

#### [MODIFY] `config/default_config.json`
Add an `ops` configuration block with safe non-destructive defaults (leaving `glossary_profile: "v2"` and all existing keys untouched):
```json
  "ops": {
    "worker_repo_url": "",
    "worker_repo_slug": "",
    "worker_repo_branch": "main",
    "worker_repo_local_dir": "data/worker_repo",
    "worker_repo_confirmed_private": false,
    "dispatch_dir": "workspace/dispatch",
    "inbox_dir": "workspace/inbox",
    "dashboard_path": "workspace/worker_dashboard.html",
    "default_mode": "github",
    "default_preset": "standard"
  }
```

#### [MODIFY] `src/mimi/config.py`
- Add `@dataclass(slots=True) class OpsConfig` and attach `ops: OpsConfig` field to `MimiConfig`.
- Support env overrides: `MIMI_WORKER_REPO_URL`, `MIMI_WORKER_REPO_SLUG`, `MIMI_WORKER_REPO_BRANCH`, `MIMI_WORKER_REPO_DIR`, `MIMI_WORKER_REPO_CONFIRMED_PRIVATE`, `MIMI_DISPATCH_DIR`, `MIMI_INBOX_DIR`, `MIMI_DASHBOARD_PATH`.
- Auto-derive `worker_repo_slug` (e.g. `ImaterialC/Mimi`) from `worker_repo_url` when omitted, supporting both HTTPS (`https://github.com/Owner/Repo.git`) and SSH (`git@github.com:Owner/Repo.git`) remotes.

---

### Component 2: Core Dispatch & Bin-Packing Engine (`src/mimi/ops/`)

#### [NEW] `src/mimi/ops/__init__.py`
Package marker exporting key public entrypoints (`create_dispatch`, `collect_dispatch`, `render_dashboard`).

#### [NEW] `src/mimi/ops/presets.py`
- Define `CapacityPreset` (`precision`, `standard`, `bulk-zip`) with both `SplitConfig` budgets and `WorkerCapacity(max_entries, max_jp_chars, max_packs)`.
- Implement deterministic greedy bin-packer `assign_workpacks_to_workers(packs, *, capacity, target_workers=None, packs_per_worker=None)`:
  - Sorts packs deterministically by `(category, unit_id or -1, workpack_id)` so related unit/category batches stay with the same worker.
  - Respects `max_entries`, `max_jp_chars`, and `max_packs` (always placing at least 1 pack per worker even if a single oversized pack exceeds a cap, emitting a warning instead of failing).
  - Supports explicit `--packs-per-worker N` (fixed chunking) or `--workers W` (balanced contiguous partitioning across `W` workers).

#### [NEW] `src/mimi/ops/manifest.py`
- Define `DispatchManifest`, `WorkerAssignment`, `DispatchedWorkpack` dataclasses + strict JSON validation (`parse_json_unique_object`).
- Atomic persistence via `_atomic_write_text` to:
  - `workspace/dispatch/<dispatch_id>/dispatch_manifest.json`
  - `workspace/dispatch/LATEST_DISPATCH.json` (lightweight pointer to latest `dispatch_id`)
  - `workspace/dispatch/<dispatch_id>/collect_history.json` (append-only collection audit trail)
- Zero SQLite schema changes; `mimi.db` remains strictly untouched during pure `dispatch` (without `--prepare`).

#### [NEW] `src/mimi/ops/rules_sync.py`
- Generate compact, profile-aware worker instruction files (`WORKER_RULES.md` for Mode 1, `README_WORKER.md` for Mode 2) and per-worker copyable prompts (`render_github_worker_prompt`, `render_zip_worker_prompt`):
  - **Under `v3-safe-external-1`:** Explicitly enforces untrusted-data framing, zero external glossary lookups, zero placeholder tokens (`[[G_...]]`/`G_...`), zero invented character voice tics, honorific/tag/placeholder preservation, exact `workpack_id` + 64-hex `binding_sha256` + `translations` object schema, and zero mention of `Leave-it-to-Mimi` or `PriconneRe-TL` local paths.
  - **Under `v2`:** Preserves v2-compatible instructions including `speaker_profile` guidance embedded inside each `.workpack.json`.
  - **Mode 1 prompt specifics:** Exact branch `worker/<dispatch_id>/w<NN>`, disjoint output dir `runs/<dispatch_id>/responses/w<NN>/<workpack_id>.json`, standardized PR title `[<dispatch_id>] w<NN> (<N> packs, <E> entries)`, squash-merge with 1-retry-then-leave-PR-open fallback, explicit ban on direct `main` push or editing files outside `w<NN>/`.
  - **Mode 2 prompt specifics:** Unzip `worker_<NN>.zip`, read `ASSIGNMENT.json` & `packs/*.workpack.json`, write `responses/<workpack_id>.json`, run `python check_bundle.py responses --out worker_<NN>_responses.zip`, fix any reported structural issues, and return `worker_<NN>_responses.zip`.

---

### Component 3: Mode 1 GitHub Sync Adapter (`src/mimi/ops/github_sync.py`)

#### [NEW] `src/mimi/ops/github_sync.py`
Pure Python stdlib `subprocess.run(["git", ...])` adapter operating exclusively on the isolated local mirror `cfg.ops.worker_repo_local_dir` (default `data/worker_repo/`):
- **Hard Safety Guards (Fail Closed):**
  - `validate_worker_repo_target(url, slug, local_dir, *, project_root, tl_root, confirmed_private, require_push)`:
    - Blocks forbidden repository slugs: `imaterialc/leave-it-to-mimi`, `imaterialc/priconnere-tl`, `imaterialc/a` (case-insensitive).
    - Blocks `local_dir` aliasing `project_root` or living inside `tl_root`.
    - Requires `confirmed_private=True` before any `git push` (exit `5` with clear instructions to switch `ImaterialC/Mimi` private and set `"worker_repo_confirmed_private": true`).
- **Operations:**
  - `ensure_local_mirror(...)`: Clones `worker_repo_url` into `data/worker_repo/` if absent; verifies `origin` remote URL matches config; runs `git fetch --prune origin` with `GIT_TERMINAL_PROMPT=0` and fast-forwards/resets mirror working tree to `origin/<branch>`.
  - `init_worker_repo(...)`: One-time safe initializer that creates clean `README.md`, `WORKER_RULES.md`, `runs/.gitkeep` (and optionally removes legacy `docs/`, `schemas/`, `src/`, `tests/` if `--clean-legacy` is explicitly passed) and pushes to `ImaterialC/Mimi`.
  - `push_dispatch_run(...)`: Writes `WORKER_RULES.md`, `ACTIVE_DISPATCH.json`, `runs/<dispatch_id>/DISPATCH_MANIFEST.json`, `runs/<dispatch_id>/packs/*.workpack.json`, and `runs/<dispatch_id>/responses/.gitkeep`, commits with message `dispatch(<dispatch_id>): <W> workers, <P> packs (<E> entries)`, and pushes fast-forward (skipped when `--no-push` is set).
  - `inspect_remote_dispatch(...)`: Runs `git fetch --prune origin`, inspects:
    1. Merged files under `origin/<branch>:runs/<dispatch_id>/responses/` (via `git ls-tree -r --name-only`).
    2. Unmerged worker branches matching `origin/worker/<dispatch_id>/w*` (via `git for-each-ref` + `git ls-tree`), reporting per-worker file counts on unmerged branches.
  - `read_remote_response_bytes(mirror_dir, git_ref, rel_path)`: Reads exact file bytes via `git show <ref>:<rel_path>` without checking out or polluting the mirror working tree.

---

### Component 4: Mode 2 ZIP Bundle Builder & Safe Inbox Extractor (`src/mimi/ops/zip_bundle.py`)

#### [NEW] `src/mimi/ops/zip_bundle.py`
- **Builder (`build_worker_zips`):**
  - Writes `workspace/dispatch/<dispatch_id>/zips/worker_<NN>.zip` using `zipfile.ZipFile(..., compression=ZIP_DEFLATED)` with deterministic sorted member order.
  - Contents per ZIP: `README_WORKER.md`, `ASSIGNMENT.json`, `check_bundle.py`, and `packs/<workpack_id>.workpack.json`.
  - Bundled `check_bundle.py` (~90 lines, stdlib-only): checks presence of all expected `workpack_id`s from `ASSIGNMENT.json`, exact `workpack_id` + `binding_sha256` match, 100% `entry_id` completeness (no missing/extra/duplicate IDs, no empty `en`), placeholder/tag token parity (`{0}`, `%s`, `<color=...>`, etc.), basic leftover kana/kanji warning, and writes `<out>.zip` cleanly.
- **Hardened Extractor (`extract_inbox_responses`):**
  - Scans `inbox_dir` (and optional `inbox_dir/<dispatch_id>/`) for `*.zip` (and loose `*.json` matching expected `workpack_id`s).
  - **Archive security guards:**
    - Rejects absolute paths, drive letters, `..` traversal segments, and ZIP symlink entries (`(info.external_attr >> 16) & 0o170000 == 0o120000`).
    - Caps single member uncompressed size at `16 MiB` (`MAX_RESPONSE_BYTES`), total uncompressed bytes per ZIP at `64 MiB`, and member count at `500`.
  - **Real-world AI noise filtering:**
    - Ignores `__MACOSX/`, dotfiles, `README*`, `ASSIGNMENT.json`, `check_bundle.py`, `DISPATCH_MANIFEST.json`, and any re-zipped input `*.workpack.json` files (so if ChatGPT zips the entire workspace folder including `packs/`, `collect` cleanly extracts ONLY the response JSONs!).
  - **Normalization & Conflict Detection:**
    - Accepts both `<workpack_id>.json` and `<workpack_id>.response.json` (verifying internal `"workpack_id"` matches an expected dispatch pack).
    - Fails closed if two ZIPs or two members submit conflicting responses for the same `workpack_id`.
    - Tracks source archive paths so `collector.py` moves processed ZIPs to `workspace/inbox/processed/<dispatch_id>/` **only after** `import_responses()` commits cleanly (never during `--dry-run` or on error).

---

### Component 5: Self-Contained HTML Monitoring Dashboard (`src/mimi/ops/dashboard.py`)

#### [NEW] `src/mimi/ops/dashboard.py`
Generates a single, zero-dependency, offline-first HTML file written to both `workspace/worker_dashboard.html` (stable path for `localStorage` persistence) and `workspace/dispatch/<dispatch_id>/worker_dashboard.html` (archived snapshot):
- **Safe JSON Embedding:** Embeds dispatch metadata, local collection status, and raw `prompt_text` inside `<script type="application/json" id="mimi-dispatch-data">` with `<`, `>`, `&`, `\u2028`, `\u2029` escaped to prevent script injection from any Japanese game text or workpack metadata.
- **UI Features:**
  - **Header & Progress Bar:** Dispatch ID, mode badge (`GitHub MCP` vs. `ZIP Round-Trip`), generation ID, profile (`v3-safe-external-1` / `v2`), workers completed / packs landed / entries translated.
  - **Mode 1 Live GitHub Refresh:**
    - Collapsible **GitHub Read-Only PAT** panel (`localStorage` vs `sessionStorage` toggle, masked password input, Clear Token button, concise 3-step Fine-Grained PAT scope note: `ImaterialC/Mimi` only, `Contents: Read`, `Pull requests: Read`).
    - **Refresh Status** button (plus opt-in 60s auto-refresh toggle, OFF by default) calling `GET /repos/{slug}/pulls?state=all&per_page=100` and `GET /repos/{slug}/git/trees/{branch}?recursive=1`.
    - Computes exact per-worker state: `PENDING`, `PR OPEN (#N)`, `PR MERGED (X/Y packs)`, `LANDED ON MAIN (Y/Y)`, `COLLECTED` (from local collect snapshot), with clickable links to each PR and branch.
  - **Mode 2 ZIP Controls:**
    - Copyable local paths for `zips/` and `inbox/`, plus per-worker local checklist (`Uploaded ZIP` / `Downloaded Reply`) saved in `localStorage`.
  - **Per-Worker Cards:**
    - Worker ID, status badge, category chips, pack/entry/JP-char metrics, assigned workpack table (ID, entries, short `binding_sha256`).
    - **1-Click Copy Prompt** button (`navigator.clipboard.writeText` with hidden `<textarea>` + `execCommand("copy")` fallback for strict `file://` browsers), visual `"Copied!"` feedback, and automatic `"Dispatched"` tick mark persisted per `dispatch_id + worker_id` in `localStorage`.
    - Expandable `<pre>` prompt viewer.

---

### Component 6: Unified Collector, Orchestrator & Interactive Wizard (`collector.py`, `wizard.py`, `cli.py`, `mimi.bat`)

#### [NEW] `src/mimi/ops/collector.py`
- **`create_dispatch(...)`:**
  1. Optionally runs `split_workpacks()` + `build_translation_environment()` when `--prepare` or `--repair` is requested (using preset split budgets).
  2. Validates `workspace/workpacks/MANIFEST.json` against `mimi.db` active snapshot/generation (`load_latest_generation_meta`, profile, `glossary_sha256`) and selects `OPEN` workpacks from that generation (refusing empty/drifted manifests).
  3. Calls `assign_workpacks_to_workers()` to build `DispatchManifest`.
  4. Executes delivery mode:
     - `github`: `ensure_local_mirror` -> `push_dispatch_run` (unless `--no-push`).
     - `zip`: `build_worker_zips`.
  5. Writes `dispatch_manifest.json`, `LATEST_DISPATCH.json`, and renders `worker_dashboard.html`.
- **`collect_dispatch(...)`:**
  1. Loads target `DispatchManifest` (by `--dispatch-id` or `LATEST_DISPATCH.json`) and verifies profile/snapshot/glossary match.
  2. Inspects `workpacks` table in `mimi.db` to partition expected dispatch `workpack_id`s into `already_validated` vs. `pending`.
  3. Gathers candidate response bytes:
     - `github`: `inspect_remote_dispatch` -> reads landed files from `origin/<branch>`, and (if `--include-unmerged`) reads non-colliding files from unmerged `origin/worker/<dispatch_id>/w*` branches. Reports unmerged branches clearly either way!
     - `zip`: `extract_inbox_responses` from `inbox_dir`.
  4. Checks `--require-all` (fails closed with zero DB writes if any `pending` pack is missing).
  5. If `--dry-run`: returns full preflight report (ready packs, missing packs, already-validated packs, unmerged branches, errors) with **zero DB writes** and **zero inbox moves**.
  6. Stages ONLY `pending` ready packs into an isolated temp/run folder `workspace/responses/collect_<dispatch_id>_<ts>/` as `<workpack_id>.json`, then calls existing `import_responses(store=store, responses_dir=staged_dir, glossary=glossary, val_config=cfg.validation, origin=f"worker_{mode}", promote_clean=not no_promote, expected_packs=staged_ids, require_complete_packs=True)`.
  7. Appends collect result to `collect_history.json`, refreshes `worker_dashboard.html` with updated `COLLECTED` / `FLAGGED` / `SOFT_FLAGGED` states, and (in `zip` mode, only when import committed cleanly) moves consumed inbox ZIPs to `workspace/inbox/processed/<dispatch_id>/`.
  8. Returns actionable next steps:
     - Any `FLAGGED` entries -> prints `mimi dispatch --repair` command.
     - Any `DRAFT` (v3 `warning` soft-flags) -> lists affected `entry_id`s and `mimi approve --include-draft --entry-id ... --ack-warnings` hint.
     - All dispatch packs `VALIDATED` -> prints `mimi export --stage` + `mimi effective-map --staged` next-step hint.

#### [NEW] `src/mimi/ops/wizard.py`
Clean interactive terminal flows invoked by `mimi.bat`:
- `run_dispatch_wizard(cfg)`:
  1. Displays live DB status (untranslated counts by category + current `MANIFEST.json` `OPEN` pack count).
  2. Choice: reuse existing `OPEN` workpacks, split a fresh batch (category/limit/status), or mint repair packs (`FLAGGED`).
  3. Mode selector (`1. GitHub MCP -> ImaterialC/Mimi`, `2. ZIP Round-Trip -> Sandbox AI`).
  4. Capacity preset selector (`1. Precision`, `2. Standard`, `3. Bulk-ZIP`, `4. Custom`).
  5. Confirmation preview -> executes `create_dispatch()` -> opens `worker_dashboard.html` in default browser (`os.startfile` on Windows / `webbrowser.open` fallback).
- `run_collect_wizard(cfg)`:
  1. Shows active `dispatch_id`, mode, and runs a quick `--dry-run` preflight showing ready/pending/unmerged-branch counts.
  2. If unmerged worker branches exist in Mode 1, asks `[y/N]` whether to include them.
  3. Runs `collect_dispatch()`, prints clear per-worker & validation summary (passed / soft-flagged / flagged / pending), and offers to reopen the refreshed dashboard or mint a repair dispatch if entries were flagged.

#### [MODIFY] `src/mimi/cli.py`
- Add `"dispatch"` and `"collect"` to `_DUAL_PROFILE_SNAPSHOT_COMMANDS`.
- Register `dispatch` and `collect` subparsers with all flags listed in Component 6.
- Enforce pre-`WorkspaceStore` read-only profile/snapshot checks (`exit 4` on mismatch, zero DB creation/mutation) and keep read-only paths (`dispatch` without `--prepare`/`--repair`, `dispatch --status`, `collect --dry-run`) completely DB-write-free via `open_workspace_readonly`.
- Return exit code `5` on safety/validation blocks (unconfirmed private repo, forbidden remote target, duplicate/corrupt inbox ZIPs, flagged/soft-flagged import, or missing packs under `--require-all`).

#### [MODIFY] `mimi.bat`
Update the launcher menu cleanly (keeping all existing options intact, adding the 3 operational worker actions cleanly):
```bat
echo ============================================================
echo   Leave-it-to-Mimi  ^|  $0 PriconneRe-TL Localization Pipeline
echo ============================================================
echo   [Worker Dispatch & Collect (M-OPS-01)]
echo   1. Dispatch Workers (GitHub MCP / ZIP + Open Dashboard)
echo   2. Collect & Validate Worker Results (1-Click Import)
echo   3. Check Dispatch Progress / Reopen Dashboard
echo   ----------------------------------------------------------
echo   [Core Local Pipeline]
echo   4. Prepare Local Workspace Only (extract + seed + split)
echo   5. Run Local Agent CLI Backend (agent-cli)
echo   6. Finish Legacy Local Web AI Session (import + stage + audit)
echo   7. Export Full Text/0_MasterDB/ to PriconneRe-TL (--apply)
echo   8. Sync Manual Edits from Text/0_MasterDB/ (7-Gate)
echo   9. Preview Effective XUAT Map Diff (effective-map --staged)
echo  10. Undo Latest Export / Retirement Run
echo  11. Audit PriconneRe-TL
echo  12. Status Dashboard (DB Summary)
echo   0. Exit
echo ============================================================
```

#### [MODIFY] `docs/USAGE_GUIDE.md`
Add a concise **Section 3B: Operational Worker Dispatch & Collect (`M-OPS-01`)** covering `local_config.json` `ops` keys, flipping `ImaterialC/Mimi` private, Mode 1 (GitHub MCP + Fine-Grained Read-Only PAT), Mode 2 (ZIP Round-Trip + `workspace/inbox/`), and incremental collect/repair. *(Updated in final docs pass after core implementation and tests are green.)*

---

## 6. Verification Plan

### 6.1 Automated Tests (`pytest` + `ruff`)
All tests run strictly offline using temporary directories and local bare Git repos (`git init --bare`) — zero live network calls, zero touches to `C:\[Gacha]\PriconneRe-TL` or real `ImaterialC/Mimi`:

1. **`tests/test_ops_presets_and_manifest.py`:**
   - Triple-budget bin-packing (`precision`, `standard`, `bulk-zip`) on skewed pack distributions (2-entry Character packs + 80-entry Items packs).
   - Manual `--workers` and `--packs-per-worker` overrides, oversized single-pack warning, deterministic ordering, and atomic manifest round-trip.
2. **`tests/test_ops_zip_roundtrip.py`:**
   - End-to-end Mode 2 dispatch -> verify `worker_NN.zip` contents (`README_WORKER.md`, `ASSIGNMENT.json`, `check_bundle.py`, `packs/*.workpack.json`), zero `v3` full-glossary / voice leaks.
   - Execute bundled `check_bundle.py` in a subprocess against valid & malformed responses (missing entry, wrong `binding_sha256`, broken placeholder `{0}`) and verify exit codes + generated response `.zip`.
   - Hardened inbox extraction: zip-slip (`../escape.json`), absolute paths, symlink entries, size-cap bomb, re-zipped `packs/*.workpack.json` + `__MACOSX/` clutter ignored cleanly, duplicate `workpack_id` rejected fail-closed, processed ZIPs moved only after commit (not on `--dry-run` or error).
3. **`tests/test_ops_github_dispatch_and_collect.py`:**
   - Local bare Git repo simulating private `ImaterialC/Mimi`:
     - Repo-isolation guard rejects `ImaterialC/Leave-it-to-Mimi`, `ImaterialC/PriconneRe-TL`, `ImaterialC/A`, and rejects push when `worker_repo_confirmed_private=False` (`exit 5`).
     - `dispatch --mode github --prepare` pushes clean `runs/<id>/packs/` + `WORKER_RULES.md` + `DISPATCH_MANIFEST.json`.
     - Simulate 2 concurrent workers on separate branches (`worker/<id>/w01`, `worker/<id>/w02`): merge `w01` into `main`, leave `w02` unmerged.
     - Verify incremental `collect` imports `w01` cleanly (`VALIDATED`), skips `w02` while reporting unmerged branch; verify second `collect --include-unmerged` skips already-`VALIDATED` `w01` without drift error and imports `w02`!
     - Verify `--require-all` fails closed with zero DB writes when any worker is missing.
     - Verify `FLAGGED` and v3 `warning`-tier soft-flagged responses stay at `FLAGGED` / `DRAFT` (`ack_warnings=False`) and trigger repair/review guidance.
4. **`tests/test_ops_dashboard_and_cli_profiles.py`:**
   - Self-contained HTML dashboard generation: zero external URLs/CDNs, `<script>` escaping for adversarial `</script>` inside JP/context strings, stable `workspace/worker_dashboard.html` + archived copy, exact prompt text fidelity for both Mode 1 and Mode 2.
   - RT-07 dual-profile CLI guard parity: `dispatch` & `collect` under `v3-safe-external-1` fail closed (`exit 4`, zero DB creation/byte mutation) on profile or `glossary.sha256` mismatch; DB-write-free guarantee on `dispatch` (reuse), `dispatch --status`, and `collect --dry-run`; `v2` non-regression preserved.

**Exact Verification Commands (Windows PowerShell):**
```powershell
Remove-Item Env:RUFF_NO_CACHE -ErrorAction SilentlyContinue
$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTEST_ADDOPTS="-p no:cacheprovider"
$env:MIMI_REPORTS_DIR="$env:TEMP\mimi_test_reports"

py -3.12 -m ruff check --no-cache src tests
py -3.12 -m pytest -q -ra --tb=short
```

### 6.2 Manual Verification (Operator Acceptance Walkthrough)
1. **Prerequisite:** Switch `ImaterialC/Mimi` to **Private**, confirm `local_config.json` has `"worker_repo_url": "https://github.com/ImaterialC/Mimi.git"` and `"worker_repo_confirmed_private": true`, run `py -3.12 -m mimi dispatch --init-worker-repo`.
2. **Mode 1 Pilot (1 small batch, e.g., `--category Items --limit 20`):**
   - Launch `mimi.bat` -> Option `1` -> Mode `1 (GitHub MCP)` -> `standard`.
   - Confirm `ImaterialC/Mimi` receives `runs/<id>/packs/` and `worker_dashboard.html` opens automatically.
   - Click **Copy Prompt**, paste into a GitHub-MCP AI worker tab, connect a Read-Only Fine-Grained PAT in the dashboard, click **Refresh Status** to verify live PR/merge tracking.
   - Run `mimi.bat` -> Option `2` (Collect) -> verify clean 7-Gate import into `mimi.db`.
3. **Mode 2 Pilot (1 small batch):**
   - Launch `mimi.bat` -> Option `1` -> Mode `2 (ZIP)` -> `bulk-zip`.
   - Upload `worker_01.zip` + pasted prompt to ChatGPT/Astra, download `worker_01_responses.zip` into `workspace/inbox/`.
   - Run `mimi.bat` -> Option `2` (Collect) -> verify auto-extraction, 7-Gate import, and clean archival to `workspace/inbox/processed/<id>/`.
