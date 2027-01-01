# Wave 0 Implementation Plan (Rev 3 — Coding Slice Only on Shared Branch `fix/v1610-v169-audit-remediation`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Base Baseline:** `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Shared Branch:** `fix/v1610-v169-audit-remediation` (Wave 0 creates this branch; Waves 1–5 stack onto the SAME branch)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md` (Rev 3)
- **Scope:** Wave 0 ONLY — `S15-B01..B07`, `S15-B09..B12`, `S15-OP03`, and `LIVE-B01` (`youagain` multi-segment ADV spacing prevention + existing-bundle detection/repair).
- **NO Per-Wave Test / Chores Overhead:** Do **NOT** run full Tier-2 test suites, do **NOT** invoke Chores Agent, do **NOT** regenerate `MISORA_SYMBOL_INDEX.md`, do **NOT** bump `__init__.__version__` / `CHANGELOG.md` / `PROJECT_STATE.md`, and do **NOT** open a PR yet. Full verification, N-4 regeneration, version bump (`1.6.10`), and PR happen **ONCE** after the final coding wave completes.

---

## 0. Explicitly Excluded & Disproven Traps (DO NOT TOUCH)

1. **`S15-B08` (`backup-to-gdrive.yml` `COMMIT_SHA`) — FALSE POSITIVE (`ADJ-06`):** Verified verbatim at commit `6176c162` lines 41–42 (`COMMIT_SHA: ${{ github.sha }}`, `COMMIT_MSG: ${{ github.event.head_commit.message }}`). **Do NOT touch `.github/workflows/backup-to-gdrive.yml`.**
2. **Existing CI Governance Locks (`tests/test_mecab_ruby_headless_contract.py:1229-1239`):**
   - `.github/workflows/ci-headless.yml` MUST retain `permissions:\n  contents: read`, `-m tests.run_tier`, and ZERO `upload-artifact` strings.
3. **`tests/test_architecture_guard.py:97-102` HARD LOCK:**
   - Currently asserts `":(glob)core/*.py"` is in `tools.generate_symbol_index.INDEXED_PATHSPECS`. Update `test_architecture_guard.py:101` to `":(glob)core/**/*.py"` alongside `tools/generate_symbol_index.py`.
4. **Defer Final-Gate Artifacts Until After Wave 5:**
   - Do NOT edit `__init__.py`, `CHANGELOG.md`, `PROJECT_STATE.md`, or `docs/architecture/MISORA_SYMBOL_INDEX.md` in Wave 0 (avoids pointless version churn and N-4 re-runs across waves).
5. **Architecture Invariants:** Zero `tkinter` in `core/**` (Rule 22), zero `core.*` in `core/story_worker.py`, zero module-scope `import misora` in `ui/**`, zero new Tkinter widget or proprietary `.unity3d` tests, and `0 .pyc` files (`PYTHONDONTWRITEBYTECODE=1`).

---

## 1. Authorized File Allowlist (Wave 0)

| File | Role in Wave 0 |
|---|---|
| `.github/workflows/ci-headless.yml` | Task W0-1 (soften prose byte-budget to warning, compile `.github/scripts/*.py`, cross-OS `td04-temp`, resilient `assets.icon` import, `workflow_call.inputs.test_tier`) |
| `.github/workflows/release.yml` | Task W0-2 (`manual_ci` passes `with: test_tier: "2"`) |
| `tests/run_tier.py` | Task W0-2 (move `__init__.py` -> `_TIER2_EXACT`; fix `core/mecab_` -> `core/mecab/`; drop dead `core/atlas_`; promote `misora.py`, `core/search_engine.py`, `core/inject_workflow.py`, `.github/workflows/release.yml`, `tools/generate_symbol_index.py` -> Tier 2; protect `requirements*.txt` -> Tier 1) |
| `core/word_wrap.py` | Task W0-3 (add pure helper `needs_inter_segment_space(prev_text, next_text, *, break_char="\n") -> bool`) |
| `core/__init__.py` | Task W0-3 (export `needs_inter_segment_space`) |
| `core/bundle_integrity.py` | Task W0-3 (detect `glued_multiseg_boxes` via sibling helper without breaking `_adv_health_metrics` 6-tuple; expose on `Health`/`can_revert_wrap`; repair & preserve inter-segment space in `revert_autowrap`) |
| `ui/kernels/word_wrap_kernel.py` | Task W0-3 (`revert_auto_word_wrap` preserves/repairs inter-segment space across multi-segment boxes) |
| `core/story_apply.py` | Task W0-3 (`inject` adds post-loop same-box inter-segment Latin space guard before `apply_auto_insert_boxes` / `to_binary`) |
| `core/story_qc.py` | Task W0-3 (`check_compiled_bundle_health` flags `glued_multisegment_boundary` on compiled ADV boxes) |
| `.gitignore` | Task W0-4 (fix `# Windows System`, replace `*.ini` -> `desktop.ini`, add `dist/`, `build/`, `*.spec`, `*.exe`) |
| `tools/generate_symbol_index.py` | Task W0-4 (`:(glob)core/**/*.py` + recursive `rglob("*.py")` for `core/`) |
| `tests/test_architecture_guard.py` | Task W0-4 (update expected pathspec `:(glob)core/**/*.py`) |
| `tools/release/__init__.py` | Task W0-4 (`VERSION_RE` & `read_repo_version()` accepting 3-part, 4-part, or pre-release tags) |
| `tools/release/release_notes.py` | Task W0-4 (`previous_tag()` uses shared `VERSION_RE`) |
| `tools/release/misora_announce.py` | Task W0-4 (bounded HTTP `429` retry respecting `Retry-After` capped at `10s`, max 2 retries; remove `AttributeError` from catch tuple; NEVER retry `5xx`/timeouts) |
| `tests/test_release.py` | Task W0-4 (fix tautological `test_contexts` date `2027-04-05` -> neutral `date(2027, 2, 1)`; add lean tests for `read_repo_version`, `429` retry, `run_tier.classify_path`) |
| `tests/test_v162_integrity_and_translation_inspection.py` & `tests/test_story_workflow_headless_contract.py` | Task W0-3 (lean headless regression tests for `LIVE-B01` `youagain`) |
| `AGENTS.md`, `docs/project/TEST_DEBT.md` | Task W0-1/W0-2 (keep `AGENTS.md` crisp & `< 6,144 B` preserving `ImaterialC/A` `main`-only rule; sync Tier 0/2 docs moving `__init__.py` to Tier 2) |

---

## 2. Surgical Implementation Specs

### Task W0-1 — Unblock CI Step B & Close CI Parity Gaps (`S15-B01`, `S15-B06`, `S15-B11`, `S15-B12`)
1. **`.github/workflows/ci-headless.yml`:**
   - Add `inputs.test_tier` (`type: string`, `default: "auto"`, `required: false`) under `workflow_call:`.
   - Step A compile: include `path.as_posix().startswith(".github/scripts/")` alongside `{"core", "ui", "assets", "tools", "tests"}`.
   - Step B hygiene: convert `PROJECT_STATE.md` (`15_360`) and `AGENTS.md` (`8_192`) byte-budget check from hard `assert` to non-blocking `print(f"::warning::{name}: {size} bytes exceeds soft budget {limit}")`. Keep `0 .pyc` and `misora_config.default.json` strict. Wrap `import assets.icon` so `ModuleNotFoundError` specifically on `_tkinter`/`tkinter` logs a notice rather than failing headless Linux without Tk.
   - Step D temp dir: remove `if: runner.os == 'Windows'` so `td04-temp` is created on both Ubuntu and Windows (`shell: bash`, `Path(os.environ["RUNNER_TEMP"]) / "td04-temp"`).
   - Step D `TEST_TIER`: use `TEST_TIER: ${{ inputs.test_tier || 'auto' }}`.
2. **`AGENTS.md`:** Tighten wording cleanly (`< 6,144 B`), preserving `ImaterialC/A` `main`-only rule and updating `__init__.py` to Tier 2.

### Task W0-2 — Fix `tests/run_tier.py` Routing & Close the Tier-0 Release Gap (`S15-B02`, `S15-B03`)
1. **`tests/run_tier.py`:**
   - Remove `"__init__.py"` from `_TIER0_EXACT`.
   - Replace `"core/mecab_"` -> `"core/mecab/"` and remove dead `"core/atlas_"` in `_TIER2_PREFIXES`.
   - Add `"__init__.py"`, `"misora.py"`, `"core/search_engine.py"`, `"core/inject_workflow.py"`, `"tools/generate_symbol_index.py"`, `".github/workflows/release.yml"` to `_TIER2_EXACT`.
   - Classify any `requirements*.txt` filename as Tier `1` before checking `_TIER0_SUFFIXES`.
2. **`.github/workflows/release.yml`:** Pass `with: test_tier: "2"` on `manual_ci` (`uses: ./.github/workflows/ci-headless.yml`).

### Task W0-3 — Fix Live In-Game Multi-Segment ADV Spacing Bug `youagain` (`LIVE-B01`)
1. **`core/word_wrap.py` + `core/__init__.py`:**
   - Add `needs_inter_segment_space(prev_text: str, next_text: str, *, break_char: str = "\n") -> bool`:
     - False if either side is empty or already has boundary whitespace / `\n` / `\r` / `\\n` / `break_char` (raw or hidden behind NGUI tags via `_tokenize_line` + `_prev_visible_idx` / `_next_visible_idx`).
     - False if either boundary visible token is CJK (except `…` followed by Latin/placeholder matching `_join_unwrap_lines`).
     - False if `p_tok.raw` in `frozenset("([{\"“‘'—-–/")` or `n_tok.raw` in `frozenset(".,!?;:)]}\"”’'…—-–/%♪☆♡♥~〜")`.
     - True otherwise (`you`+`again`, `[FF0000]you[-]`+`[00FF00]again[-]`, `Hello!`+`Let's`).
2. **`core/bundle_integrity.py`:**
   - Add defaulted `glued_multiseg_boxes: int = 0` to `Health` (included in `has_health_issues`, `can_revert_wrap`, `_health_issue_reason` as `Glued multi-seg (N)`).
   - Compute `glued_multiseg_boxes` in a sibling helper `_adv_glued_multiseg_count(view, original)` so existing 6-tuple `_adv_health_metrics` callers stay unbroken; skip pairs where the original JP already satisfied `needs_inter_segment_space`.
   - In `revert_autowrap()`: after per-slot unwrap, group surviving dialogue/narration slots by `s.box` (sorted by `(s.segment, s.index)`). For adjacent pairs where `needs_inter_segment_space(prev_val, next_val, break_char=brk)` is `True` (and original JP pair was not already split ASCII), append `" "` to `prev_val` and count `fixed_glued_boundaries` (included in the change check and returned dict so already-glued bundles like the live screenshot are repairable in 1 click).
3. **`ui/kernels/word_wrap_kernel.py` (`revert_auto_word_wrap`):**
   - In the `len(box.segs) > 1` branch, after unwrapping `new_segs`, inspect consecutive pairs `(new_segs[k], new_segs[k+1])`; when `needs_inter_segment_space` is `True`, append `" "` to `new_segs[k]` before `doc.inject_box(...)`.
4. **`core/story_apply.py` (`inject`) & `core/story_qc.py` (`check_compiled_bundle_health`):**
   - In `inject()`: after writing bound arguments, inspect multi-segment ADV boxes containing any `modified_uids`; for adjacent `print`/`tag` segments where `needs_inter_segment_space` is `True` (and original source pair was not already split ASCII), append `" "` to `prev_rec.args[prev_arg]`.
   - In `check_compiled_bundle_health()` (`family is ADV`): check multi-segment translated boxes for alphanumeric-to-alphanumeric (`[A-Za-z0-9]` meeting `[A-Za-z0-9]`) glued boundaries (when `needs_inter_segment_space` is `True` and original source was not split ASCII) and emit `QCFinding("qc", "error", "glued_multisegment_boundary", ...)`.
5. **Lean headless tests:** Add focused cases in existing `tests/test_v162_integrity_and_translation_inspection.py` and `tests/test_story_workflow_headless_contract.py` (exact `[345] "We're counting on you"` + `[346] SE` + `[347] "again this year too♪"`, tag-wrapped boundary, plus negative cases: CJK, `"Don"+"'t"`, `"Wait"+"..."`, `"Kishi"+"-san"`, existing space/newline).

### Task W0-4 — Fix `.gitignore`, Recursive Symbol Index & Release Helpers (`S15-B05`, `S15-B07`, `S15-B09`, `S15-B10`, `S15-OP03`)
1. **`.gitignore`:** Fix `# Windows System`, change `*.ini` -> `desktop.ini`, add `dist/`, `build/`, `*.spec`, `*.exe`.
2. **`tools/generate_symbol_index.py` + `tests/test_architecture_guard.py`:** Switch `INDEXED_PATHSPECS` `":(glob)core/*.py"` -> `":(glob)core/**/*.py"`, use `rglob("*.py")` for `core/` in `indexed_paths()`, update `test_architecture_guard.py:101` to match.
3. **`tools/release/__init__.py` & `release_notes.py`:** Define shared `VERSION_RE = r"\d+\.\d+\.\d+(?:\.\d+)?(?:-[0-9A-Za-z.-]+)?"` used by both `read_repo_version()` and `previous_tag()`.
4. **`tools/release/misora_announce.py`:** Retry ONLY on HTTP `429` (max 2 retries, `Retry-After` clamped `0.5..10.0s`; NEVER retry `5xx`/timeouts); remove `AttributeError` from `except` tuple.
5. **`tests/test_release.py`:** Fix tautological `test_contexts` date (`date(2027, 2, 1)`), cover `"Discord"`, `read_repo_version`, `429` retry vs non-retry `500`, and `run_tier.classify_path`.

---

## 3. Wave 0 Stop Condition (Fast — Zero Test-Runner Overhead)
1. Run BOM-safe in-memory `compile()` on all modified `.py` files (plus `.github/scripts/build_gemini_index.py`) with `PYTHONDONTWRITEBYTECODE=1 py -3.12 -B -W error::SyntaxWarning`.
2. Confirm `0 .pyc` files.
3. Commit Wave 0 locally on branch `fix/v1610-v169-audit-remediation` (do NOT push, do NOT open PR, do NOT run Tier-2 or Chores, do NOT regenerate `MISORA_SYMBOL_INDEX.md`) and stop cleanly so **Wave 1** can stack immediately onto the same branch.
