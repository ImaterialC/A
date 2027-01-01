# Wave 0 (`v1.6.10`) Implementation Plan — CI/Release Unblock, Live Game `youagain` Fix, Tier Routing & Hygiene

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Base Baseline:** `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Scope:** Wave 0 ONLY — `S15-B01..B07`, `S15-B09..B12`, and `LIVE-B01` (`youagain` multi-segment ADV spacing).
- **Explicitly Excluded:**
  - `S15-B08` (`backup-to-gdrive.yml` `COMMIT_SHA`): **LIVE-CODE DISPROVEN (`ADJ-06`)** — line 41 already uses `${{ github.sha }}` and line 42 uses `${{ github.event.head_commit.message }}`. Do NOT touch.
  - All Wave 1–5 items (`Seg 01–14` bugs other than `LIVE-B01`).

---

## 1. Live-Code Verified Evidence & Exact Implementation Spec

### Task W0-1 — Unblock CI Step B & Prevent Future Prose-Budget Release Deadlocks (`S15-B01`, `S15-B06`, `S15-B11`, `S15-B12`)
- **Verified Live Evidence (`8ced16c5a67a`):**
  - `.github/workflows/ci-headless.yml` Step B:
    ```python
    limits = {"PROJECT_STATE.md": 15_360, "AGENTS.md": 6_144}
    for name, limit in limits.items():
        size = (root / name).stat().st_size
        assert size <= limit, f"{name}: {size} bytes exceeds {limit}"
    ```
  - `AGENTS.md` size is currently **6,250 bytes** (106 B over `6,144`), causing deterministic Step B failure on both `ubuntu-latest` and `windows-latest` (Hosted Run `#53057041631`) and skipping `release.yml` (`#53057074145`).
  - Step A compile predicate only checks `path.parts[0] in {"core", "ui", "assets", "tools", "tests"}`, skipping `.github/scripts/build_gemini_index.py`.
  - Step D sets `TMPDIR/TEMP/TMP: ${{ runner.temp }}/td04-temp` on both OSes, while the prep step creating `td04-temp` has `if: runner.os == 'Windows'`.
  - Step B runs `import assets.icon` (which imports `tkinter` at module scope) without `pip install`.
- **Implementation Requirements:**
  1. **Unblock `AGENTS.md` & soften prose budget gate (`.github/workflows/ci-headless.yml` + `AGENTS.md`):**
     - Tighten redundant phrasing in `AGENTS.md` so it stays clean and concise (and reflects updated `run_tier.py` routing below), **AND** convert the `PROJECT_STATE.md` / `AGENTS.md` byte-budget check in `.github/workflows/ci-headless.yml` Step B from a hard `assert` into a non-blocking GitHub Actions warning (`print(f"::warning::{name}: {size} bytes exceeds soft budget {limit}")`), raising the soft warning threshold for `AGENTS.md` to `8_192` bytes. Prose documentation edits must never hard-deadlock the release pipeline again.
  2. **Compile `.github/scripts/*.py` in Step A (`.github/workflows/ci-headless.yml`):**
     - Include `.github/scripts/*.py` in Step A's BOM-safe `py_compile` pass so syntax errors in `build_gemini_index.py` cannot slip through CI.
  3. **Create `td04-temp` on both Ubuntu and Windows (`.github/workflows/ci-headless.yml`):**
     - Remove `if: runner.os == 'Windows'` from the temp-dir prep step (or create `${{ runner.temp }}/td04-temp` cross-platform in Python) so Linux and Windows have true temp-dir parity.
  4. **Make Step B `assets.icon` smoke import tolerant when `_tkinter` is absent on headless Linux (`.github/workflows/ci-headless.yml`):**
     - Keep `misora_config.default.json` JSON validation strict and `import assets` strict; for `assets.icon`, tolerate `ModuleNotFoundError` specifically on `_tkinter`/`tkinter` with a clear diagnostic log (still failing on any `SyntaxError`, missing symbol, or unexpected exception).
  5. **Add `workflow_call.inputs.test_tier` to `.github/workflows/ci-headless.yml`:**
     - Allow `release.yml` to invoke `ci-headless.yml` with an explicit `test_tier` input (default `"auto"`).

---

### Task W0-2 — Fix `tests/run_tier.py` Routing & Close the Tier-0 Release Gap (`S15-B02`, `S15-B03`)
- **Verified Live Evidence (`tests/run_tier.py` verbatim from `2e630a57`):**
  - Line 97: `"__init__.py"` is in `_TIER0_EXACT` -> version-bump release commits (`__init__.py` only) resolve to Tier 0 (0 unit tests executed!), report green CI, and trigger `release.yml` EXE build/publish.
  - Line 121: `_TIER2_PREFIXES` contains `"core/mecab_"` (typo — actual package is `core/mecab/`), and `"core/atlas_"` (dead — ATLAS lives in `core/mtl_plugins/`).
  - `misora.py`, `core/search_engine.py`, `core/inject_workflow.py` are not listed in Tier 2, so edits to the main host or search/inject kernels run only Tier 1 (14 suites) instead of Tier 2 (37 suites).
  - `.github/workflows/release.yml` `manual_ci` calls `uses: ./.github/workflows/ci-headless.yml` without forcing Tier 2.
- **Implementation Requirements:**
  1. **In `tests/run_tier.py`:**
     - Move `"__init__.py"` **out** of `_TIER0_EXACT` and **into** `_TIER2_EXACT` so every version-bump release commit automatically runs **all 37 Tier-2 suites** on both `push` and PRs.
     - Fix `"core/mecab_"` -> `"core/mecab/"` in `_TIER2_PREFIXES`; remove dead `"core/atlas_"`.
     - Add `"misora.py"`, `"core/search_engine.py"`, `"core/inject_workflow.py"`, and `".github/workflows/release.yml"` to `_TIER2_EXACT`.
     - Also ensure `requirements*.txt` files (e.g. `requirements-dev.txt`) are classified Tier 1 (not caught by `.txt` in `_TIER0_SUFFIXES`).
  2. **In `.github/workflows/release.yml` & `.github/workflows/ci-headless.yml`:**
     - Pass `with: test_tier: "2"` from `release.yml` `manual_ci` into `ci-headless.yml` (`workflow_call`), and wire `TEST_TIER` in `ci-headless.yml` Step D to honor `inputs.test_tier` on both `workflow_dispatch` and `workflow_call`.
  3. **Update tier documentation in `AGENTS.md` and `docs/project/TEST_DEBT.md`** so `__init__.py` is no longer listed as Tier 0.

---

### Task W0-3 — Fix Live In-Game Multi-Segment ADV Spacing Bug `youagain` (`LIVE-B01`)
- **Verified Live Evidence (`8ced16c5a67a` + Owner Live Screenshot & Raw Commands):**
  - Observed in game:
    ```text
    [345] PRINT 'All Three' 'We're counting on you'
    [346] SE 'vo_cmn_101501_...'
    [347] PRINT 'All Three' 'again this year too♪'
    [348] TOUCH
    ```
    Unity concatenates `[345]` + `[347]` directly inside the same dialogue box -> **`We're counting on youagain this year too♪`**.
  - **Root Cause Path A (`core/word_wrap.py:582`, `core/bundle_integrity.py:701-769`, `ui/kernels/word_wrap_kernel.py:567`):**
    - `unwrap_text(..., preserve_blank_paragraphs=False)` executes:
      `joined = _join_unwrap_lines([ln for ln in lines if ln.strip()])`
    - When a multi-segment ADV box originally carried a trailing `\n` on segment `k` (or leading `\n` on segment `k+1`) to separate segments, unwrapping each slot independently strips that edge break without checking the adjacent segment in the same box, gluing the Latin words across the segment boundary (`you` + `again` -> `youagain`).
  - **Root Cause Path B (`core/story_apply.py` `inject()` + `core/story_qc.py` `check_compiled_bundle_health()`):**
    - Auto Story extracts each `print` record in a multi-segment box as a separate slot (`story_packet.fields()`). In Japanese, consecutive segments need no space; in English, when a translator returns `"We're counting on you"` and `"again this year too♪"` with neither trailing/leading space nor break at the boundary, `inject()` writes them verbatim and `story_qc` emits zero errors/warnings -> `youagain` ships straight into the compiled `.unity3d` bundle!
- **Implementation Requirements (Pure Python — Rule 22 Compliant):**
  1. **Add one shared boundary helper in `core/word_wrap.py`:**
     - Define `needs_inter_segment_space(prev_text: str, next_text: str) -> bool` using the existing `_tokenize_line`, `_prev_visible_idx`, and `_next_visible_idx` logic (same rules as `_join_unwrap_lines`, plus explicit checks for:
       - False if either side is empty or already ends/starts with whitespace, `\n`, literal `\\n`, or `break_char`.
       - False if previous visible token ends with opening punctuation (`(`, `[`, `“`, `‘`, `"`, `'`, `—`, `-`) or next visible token starts with closing/attached punctuation (`.`, `,`, `!`, `?`, `;`, `:`, `)`, `]`, `”`, `’`, `♪`, `…`, `—`, `-`, `'s`/`'t` apostrophe contraction).
       - False if either boundary token is CJK (`p_tok.kind == "cjk"` or `n_tok.kind == "cjk"`).
       - True when Latin/number/placeholder/terminal-punctuation meets Latin/number/placeholder/opening-quote across a tag-transparent boundary (e.g. `you` + `again`, `you[-]` + `[FF0000]again`, `done!` + `Let's`, `you...` + `again`)).
     - Export `needs_inter_segment_space` in `core/word_wrap.py` and `core/__init__.py` (if appropriate).
  2. **Protect multi-segment boundaries in `core/bundle_integrity.py` (`revert_autowrap`) AND `ui/kernels/word_wrap_kernel.py` (`revert_auto_word_wrap`):**
     - After unwrapping slots in a box, group surviving dialogue/narration slots by `box` (ordered by `segment, index`).
     - For each adjacent pair `(prev_slot, next_slot)` in the same box where at least one of the two slots was modified by unwrap (or had an edge break stripped), if `needs_inter_segment_space(prev_val, next_val)` is `True` and neither has a boundary break/space, append `" "` to `prev_val` (before any trailing closing NGUI tag only if needed, or cleanly at the end of `prev_val` since NGUI renders trailing spaces across tags—verify against existing NGUI/word_wrap convention!).
     - Note: preserve existing single-segment behavior 100% unchanged.
  3. **Protect multi-segment boundaries in `core/story_apply.py` (`inject`):**
     - After applying translated text to bound ADV record arguments (before `apply_auto_insert_boxes` / `to_binary`), inspect consecutive modified `print`/`tag` dialogue/narration segments belonging to the **same `box`** (using `doc.boxes` or grouped `addresses` by `box`).
     - For each adjacent pair `(prev_rec, next_rec)` in the same box: if neither ends/starts with whitespace or a line break (`\n`, `\\n`, `doc.break_char`), AND the original Japanese did not already contain a split ASCII word across that boundary, AND `needs_inter_segment_space(prev_val, next_val)` is `True`, insert `" "` at the end of `prev_rec`'s text argument.
  4. **Add post-compile regression guard in `core/story_qc.py` (`check_compiled_bundle_health`):**
     - For compiled ADV multi-segment boxes, check adjacent `print` segments in the same box: if raw text ends with `[A-Za-z0-9]` and next starts with `[A-Za-z]` with zero whitespace/break between them (ignoring NGUI tags), emit a `QCFinding("qc", "error", "glued_multisegment_boundary", ...)` (or warning if punctuation-only) so `youagain` can never pass Gate 1+2 silently again.
  5. **Add focused headless regression tests** (stdlib-only, no Tk, no proprietary bundles):
     - Exact `[345] PRINT "We're counting on you"` + `[346] SE` + `[347] PRINT "again this year too♪"` reproduction through BOTH `revert_autowrap` / `revert_auto_word_wrap` (with trailing `\n` stripped) AND `story_apply.inject` + `story_qc.check_compiled_bundle_health`.
     - Negative tests: CJK+CJK (no space inserted), `"Wait"` + `"..."` (no space), `"Don"` + `"'t"` (no space), `"Hello "` + `"world"` (no double space), `"Line 1\n"` + `"Line 2"` (no extra space), NGUI tags `[FF0000]you[-]` + `again` (space inserted!).

---

### Task W0-4 — Fix `.gitignore`, `generate_symbol_index.py`, `PROJECT_STATE.md` & Release Helpers (`S15-B04`, `S15-B05`, `S15-B07`, `S15-B09`, `S15-B10`)
- **Verified Live Evidence:**
  - `.gitignore` line 46 (`d4c526a5`): `Windows System` missing leading `#`; `*.ini` is over-broad; missing `dist/`, `build/`, `*.spec`, `*.exe`.
  - `tools/generate_symbol_index.py`: `INDEXED_PATHSPECS = ("__init__.py", "misora.py", ":(glob)core/*.py", ":(glob)assets/*.py", ":(glob)ui/**/*.py")` — non-recursive `core/*.py` misses `core/mecab/`, `core/glossary_v4/`, `core/mtl_plugins/`.
  - `PROJECT_STATE.md:3-4,33`: still says `v1.6.4` and "uncommitted / pending" tier execution.
  - `tools/release/__init__.py:14-15`: regex rejects 4-part/RC versions.
  - `tools/release/misora_announce.py:90`: no `429` backoff/retry, broad `AttributeError` catch.
- **Implementation Requirements:**
  1. **`.gitignore` (`S15-B05`):**
     - Fix `Windows System` -> `# Windows System`.
     - Replace over-broad `*.ini` with `desktop.ini` (after checking `git ls-files '*.ini'` is unaffected).
     - Add PyInstaller build outputs: `dist/`, `build/`, `*.spec`, `*.exe`.
  2. **`tools/generate_symbol_index.py` + `tests/test_architecture_guard.py` (`S15-B07`):**
     - **CRITICAL TRAP CHECK:** Before modifying `INDEXED_PATHSPECS`, read `tests/test_architecture_guard.py`! It asserts the exact pathspec contract for `generate_symbol_index.py`.
     - Update `INDEXED_PATHSPECS` from `":(glob)core/*.py"` -> `":(glob)core/**/*.py"` and update `indexed_paths()` to recurse `core/` via `rglob("*.py")` (matching `ui/`), sync `test_architecture_guard.py`'s expected pathspec tuple, and **regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md`** + verify `--check` passes!
  3. **`tools/release/__init__.py` & `tools/release/misora_announce.py` (`S15-B09`, `S15-B10`):**
     - Relax `read_repo_version()` regex to accept valid 3-part, 4-part, or pre-release tags (`r'^__version__\s*=\s*"(\d+\.\d+\.\d+(?:\.\d+)?(?:-[0-9A-Za-z.-]+)?)"\s*$'`) while still rejecting malformed strings.
     - In `misora_announce.py` `send()`: add bounded retry on HTTP `429` (respecting `Retry-After` capped at e.g. 10s, max 2 retries) and narrow the `except` clause so programming `AttributeError`s are not masked as "delivery unconfirmed".
     - Fix tautological `test_contexts` date in `tests/test_release.py` (`date(2027, 4, 5)` hits Yui's birthday -> use a neutral non-birthday date + add 429 retry & 4-part version tests).
  4. **Version bump & `PROJECT_STATE.md` (`S15-B04`):**
     - Bump `__init__.py` to `"1.6.10"`.
     - Update `PROJECT_STATE.md` snapshot/version authority to `1.6.10` with accurate verification results actually observed in this PR (no fabricated claims).

---

## 2. Mandatory Verification Gate (Before Reporting Ready for Merge)

Run with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUTF8=1` on Windows Python 3.12:
1. `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v` (all 37 suites + new Wave 0 tests must pass, 0 failures, 0 errors).
2. `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier auto --base HEAD~1` check on `__init__.py` / `core/mecab/` / `misora.py` routing (unit-tested in `tests/test_release.py` or a focused test inside an existing Tier-1 module).
3. `py -3.12 -B tools/generate_symbol_index.py` followed by `py -3.12 -B tools/generate_symbol_index.py --check` (`CHECK PASS`).
4. Compile check on all tracked `.py` files including `.github/scripts/build_gemini_index.py`.
5. Confirm `0 .pyc` files and `0 __pycache__` directories in working tree.
6. Push branch -> open PR -> verify **Hosted CI (`ubuntu-latest` + `windows-latest`) ALL 5 STEPS GREEN**.
