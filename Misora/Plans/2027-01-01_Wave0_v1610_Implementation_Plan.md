# Wave 0 (`v1.6.10`) Implementation Plan (Rev 2 — Surgical, Trap-Proof Blueprint)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Base Baseline:** `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Target Version:** `1.6.10` (`__init__.__version__ = "1.6.10"` per `DEC-31`)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Scope:** Wave 0 ONLY — `S15-B01..B07`, `S15-B09..B12`, `S15-OP03` (tautological `test_contexts` fix), and `LIVE-B01` (`youagain` multi-segment ADV spacing prevention + existing-bundle detection/repair).

---

## 0. Explicitly Excluded & Disproven Traps (DO NOT TOUCH)

1. **`S15-B08` (`backup-to-gdrive.yml` `COMMIT_SHA`) — FALSE POSITIVE (`ADJ-06`):** Verified verbatim at commit `6176c162` lines 41–42 (`COMMIT_SHA: ${{ github.sha }}`, `COMMIT_MSG: ${{ github.event.head_commit.message }}`). **Do NOT modify `.github/workflows/backup-to-gdrive.yml` in Wave 0.**
2. **Existing CI Governance Locks (`tests/test_mecab_ruby_headless_contract.py:1229-1239`, `tests/test_pa04_headless_contract.py`, `tests/test_pa05b_headless_contract.py`):**
   - `.github/workflows/ci-headless.yml` MUST retain `permissions:\n  contents: read`, `-m tests.run_tier`, and ZERO `upload-artifact` strings.
   - `tests/test_mecab_ruby_headless_contract.py:1229` asserts `mtl_engine.APP_VERSION == __version__` — verify `core/mtl_engine.py` reads `__init__.py` dynamically (or stays synced with `"1.6.10"`).
3. **`tests/test_architecture_guard.py:97-102` HARD LOCK:**
   - Currently asserts `":(glob)core/*.py"` is in `tools.generate_symbol_index.INDEXED_PATHSPECS`. Updating `generate_symbol_index.py` to recursive `":(glob)core/**/*.py"` MUST update `test_architecture_guard.py:101` in the same commit!
4. **Two-Commit N-4 Rule (`tools/generate_symbol_index.py:48-69`):**
   - `check_clean_indexed_sources()` refuses to run if any indexed `.py` file has uncommitted changes! You MUST commit all `.py`/workflow/test/doc changes first (**Commit 1**), then run `tools/generate_symbol_index.py` + `--check`, then commit `docs/architecture/MISORA_SYMBOL_INDEX.md` (**Commit 2**).
5. **No Out-of-Scope Edits:** Do NOT touch Wave 1–5 bugs (`Seg 01–14` other than `LIVE-B01`), do NOT add Tkinter widget tests or proprietary `.unity3d` fixture tests, and keep `core/story_worker.py` 100% stdlib-only and `core/**` 100% `tkinter`-free (Rule 22).

---

## 1. Authorized File Allowlist (Wave 0)

| File | Role in Wave 0 |
|---|---|
| `.github/workflows/ci-headless.yml` | Task W0-1 (soften prose byte-budget to warning, compile `.github/scripts/*.py`, cross-OS `td04-temp`, resilient `assets.icon` import, `workflow_call.inputs.test_tier`) |
| `.github/workflows/release.yml` | Task W0-2 (`manual_ci` passes `with: test_tier: "2"`) |
| `tests/run_tier.py` | Task W0-2 (move `__init__.py` -> `_TIER2_EXACT`; fix `core/mecab_` -> `core/mecab/`; drop dead `core/atlas_`; promote `misora.py`, `core/search_engine.py`, `core/inject_workflow.py`, `.github/workflows/release.yml`, `tools/generate_symbol_index.py` -> Tier 2; protect `requirements*.txt` -> Tier 1) |
| `core/word_wrap.py` | Task W0-3 (add pure helper `needs_inter_segment_space(prev_text, next_text, *, break_char="\n") -> bool`) |
| `core/__init__.py` | Task W0-3 (export `needs_inter_segment_space` alongside `unwrap_text`/`wrap_text`) |
| `core/bundle_integrity.py` | Task W0-3 (`_adv_health_metrics` detects glued multi-segment Latin boundaries; `Health.glued_multiseg_boxes` + `can_revert_wrap` + `revert_autowrap` preserves/repairs inter-segment space after unwrapping) |
| `ui/kernels/word_wrap_kernel.py` | Task W0-3 (`revert_auto_word_wrap` preserves/repairs inter-segment space across multi-segment boxes) |
| `core/story_apply.py` | Task W0-3 (`inject` adds post-loop same-box inter-segment Latin space guard before `apply_auto_insert_boxes` / `to_binary`) |
| `core/story_qc.py` | Task W0-3 (`check_compiled_bundle_health` flags `glued_multisegment_boundary` on compiled ADV boxes) |
| `.gitignore` | Task W0-4 (fix `# Windows System`, replace `*.ini` -> `desktop.ini`, add `dist/`, `build/`, `*.spec`, `*.exe`) |
| `tools/generate_symbol_index.py` | Task W0-4 (`:(glob)core/**/*.py` + recursive `rglob("*.py")` for `core/`) |
| `tests/test_architecture_guard.py` | Task W0-4 (update expected pathspec `:(glob)core/**/*.py` + strengthen MRO exact-prefix/count check only if compatible) |
| `tools/release/__init__.py` | Task W0-4 (`read_repo_version()` accepts 3-part, 4-part, or pre-release tags) |
| `tools/release/release_notes.py` | Task W0-4 (`previous_tag()` matches same version regex as `read_repo_version()`) |
| `tools/release/misora_announce.py` | Task W0-4 (bounded HTTP `429` retry respecting `Retry-After` capped at `10s`, max 2 retries; remove `AttributeError` from catch tuple; NEVER retry `5xx`/timeouts) |
| `tests/test_release.py` | Task W0-4 (fix tautological `test_contexts` date `2027-04-05` -> neutral non-birthday date; add tests for `read_repo_version`, `429` retry, `run_tier` classification) |
| `tests/test_v162_integrity_and_translation_inspection.py` & `tests/test_story_workflow_headless_contract.py` | Task W0-3 (focused headless regression tests for `LIVE-B01` `youagain` across `needs_inter_segment_space`, `revert_autowrap`, `revert_auto_word_wrap`, `story_apply.inject`, and `story_qc`) |
| `__init__.py`, `AGENTS.md`, `PROJECT_STATE.md`, `CHANGELOG.md`, `docs/project/TEST_DEBT.md` | Task W0-1/W0-4 (`__version__ = "1.6.10"`, sync tier docs, trim `AGENTS.md` cleanly, update `PROJECT_STATE.md` & `CHANGELOG.md`) |
| `docs/architecture/MISORA_SYMBOL_INDEX.md` | **Commit 2 ONLY** (auto-generated via `tools/generate_symbol_index.py` + `--check`) |

---

## 2. Surgical Implementation Specs

### Task W0-1 — Unblock CI Step B & Close CI Parity Gaps (`S15-B01`, `S15-B06`, `S15-B11`, `S15-B12`)

1. **`.github/workflows/ci-headless.yml`:**
   - **Triggers (`workflow_call`):** Add `inputs.test_tier` (type `string`, default `"auto"`, required `false`) under `workflow_call:` so `release.yml` can force Tier 2.
   - **Step A (compile):** Extend tracked-file selection from `path.parts[0] in {"core", "ui", "assets", "tools", "tests"}` to ALSO include `path.as_posix().startswith(".github/scripts/")` (catches syntax errors in `build_gemini_index.py`).
   - **Step B (hygiene & smoke):**
     - Replace hard `assert size <= limit` on `PROJECT_STATE.md` (`15_360`) and `AGENTS.md` (`8_192`, raised from `6_144`) with non-blocking soft warnings:
       ```python
       limits = {"PROJECT_STATE.md": 15_360, "AGENTS.md": 8_192}
       for name, limit in limits.items():
           size = (root / name).stat().st_size
           if size > limit:
               print(f"::warning::{name}: {size} bytes exceeds soft budget {limit}")
       ```
     - Keep `0 .pyc` assertion and `misora_config.default.json` JSON validation **strict**.
     - Keep `import assets` strict; wrap `import assets.icon` so `ModuleNotFoundError` specifically for `_tkinter` / `tkinter` logs a notice instead of crashing headless Linux runners without Tk, while still failing on `SyntaxError` or any other exception.
   - **Step D temp dir (`S15-B11`):** Remove `if: runner.os == 'Windows'` from the `td04-temp` preparation step (use cross-platform `shell: bash` + `python -B -c ...` creating `Path(os.environ["RUNNER_TEMP"]) / "td04-temp"`) so both Ubuntu and Windows create and use `td04-temp`.
   - **Step D `TEST_TIER`:** Change:
     ```yaml
     TEST_TIER: ${{ inputs.test_tier || 'auto' }}
     ```
     (Works identically for `workflow_dispatch`, `workflow_call`, `push`, and `pull_request`.)
2. **`AGENTS.md`:**
   - Remove redundant wording so file stays comfortably compact (`< 6,144 B` as good hygiene even after raising the CI soft warning to `8_192 B`), while preserving the user's `ImaterialC/A` `main`-only rule and updating the Tier 0/2 bullet so `__init__.py` is documented as Tier 2.

---

### Task W0-2 — Fix `tests/run_tier.py` Routing & Close the Tier-0 Release Gap (`S15-B02`, `S15-B03`)

1. **`tests/run_tier.py`:**
   - Remove `"__init__.py"` from `_TIER0_EXACT`.
   - In `_TIER2_PREFIXES`:
     - Replace `"core/mecab_"` with `"core/mecab/"`.
     - Remove dead `"core/atlas_"`.
   - In `_TIER2_EXACT`:
     ```python
     _TIER2_EXACT: frozenset[str] = frozenset(
         {
             "__init__.py",
             "misora.py",
             "core/search_engine.py",
             "core/inject_workflow.py",
             "tools/generate_symbol_index.py",
             ".github/workflows/ci-headless.yml",
             ".github/workflows/release.yml",
             "tests/run_tier.py",
         }
     )
     ```
   - In `classify_path(raw_path: str) -> int`:
     - Before checking `_TIER0_SUFFIXES`, classify any `requirements*.txt` filename (`Path(path).name.lower().startswith("requirements") and path.lower().endswith(".txt")`) as Tier `1` so new dependency lock/dev files are never silently treated as Tier 0 `.txt`.
     - Verify `classify_path("__init__.py") == 2`, `classify_path("core/mecab/formatter.py") == 2`, `classify_path("misora.py") == 2`, `classify_path("core/search_engine.py") == 2`, `classify_path("core/inject_workflow.py") == 2`, `classify_path("docs/release.md") == 0`.
2. **`.github/workflows/release.yml`:**
   - Update `manual_ci` job:
     ```yaml
     manual_ci:
       if: github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'
       uses: ./.github/workflows/ci-headless.yml
       with:
         test_tier: "2"
     ```
   - Because `__init__.py` is now in `_TIER2_EXACT`, automatic `push` version-bump releases ALSO run all 37 Tier-2 suites deterministically.

---

### Task W0-3 — Fix Live In-Game Multi-Segment ADV Spacing Bug `youagain` (`LIVE-B01`)

#### A. Shared Pure-Python Boundary Predicate (`core/word_wrap.py`)
Add `needs_inter_segment_space(prev_text: str, next_text: str, *, break_char: str = "\n") -> bool` (exported via `core/__init__.py`):
1. Return `False` immediately if `not prev_text or not next_text`.
2. Check physical/logical edge separators:
   - Normalize `break_char` (if non-empty and != `"\n"`) and literal `"\\n"` on boundary inspection: if `prev_text` ends with any whitespace (`" "`, `"\t"`, `"\u3000"`), `"\n"`, `"\r"`, `"\\n"`, or `break_char` -> return `False`.
   - If `next_text` starts with any whitespace, `"\n"`, `"\r"`, `"\\n"`, or `break_char` -> return `False`.
3. Tokenize `prev_text` and `next_text` with existing `_tokenize_line()` and locate `p_vis = _prev_visible_idx(prev_tokens, len(prev_tokens), 0)` and `n_vis = _next_visible_idx(nxt_tokens, 0)`.
   - If `p_vis is None or n_vis is None` -> return `False`.
   - `p_tok = prev_tokens[p_vis]`, `n_tok = nxt_tokens[n_vis]`.
   - If `p_tok.kind == "space" or n_tok.kind == "space"` -> return `False` (catches tag-hidden spaces like `"you [-]"`, `"[-] again"`).
   - If `p_tok.kind == "cjk" or n_tok.kind == "cjk"`:
     - Exception matching `_join_unwrap_lines`: if `p_tok.raw == "…"` and `n_tok.kind in ("latin", "placeholder")` and `n_tok.raw not in _NO_LEADING_SPACE_CHARS` -> return `True`.
     - Otherwise return `False`.
4. Punctuation / attachment rules (preventing false spaces on contractions, hyphens, quotes, notes, ellipsis):
   - `_NO_TRAILING_SPACE_CHARS = frozenset("([{\"“‘'—-–/")` -> if `p_tok.raw in _NO_TRAILING_SPACE_CHARS` -> return `False`.
   - `_NO_LEADING_SPACE_CHARS = frozenset(".,!?;:)]}\"”’'…—-–/%♪☆♡♥~〜")` -> if `n_tok.raw in _NO_LEADING_SPACE_CHARS` -> return `False`.
5. Otherwise (e.g. Latin word/digit/terminal-punct/placeholder meeting Latin word/digit/placeholder/opening-quote/open-paren across optional NGUI tags) -> return `True`.

*(Sanity trace on exact cases)*:
- `"We're counting on you"` + `"again this year too♪"` -> `p_tok='u'`, `n_tok='a'` -> **`True`**.
- `"[FF0000]you[-]"` + `"[00FF00]again[-]"` -> `p_tok='u'`, `n_tok='a'` -> **`True`**.
- `"Hello!"` + `"Let's go!"` -> `p_tok='!'`, `n_tok='L'` -> **`True`**.
- `"Wait"` + `"..."` -> `n_tok='.'` in `_NO_LEADING_SPACE_CHARS` -> **`False`**.
- `"Don"` + `"'t"` -> `n_tok="'"` in `_NO_LEADING_SPACE_CHARS` -> **`False`**.
- `"Kishi"` + `"-san"` -> `n_tok='-'` in `_NO_LEADING_SPACE_CHARS` -> **`False`**.
- `"今年もよろしく"` + `"ね♪"` -> CJK -> **`False`**.
- `"We're counting on you "` + `"again"` -> ends with `" "` -> **`False`**.
- `"We're counting on you\n"` + `"again"` -> ends with `"\n"` -> **`False`**.
- `"We're counting on you\\n"` + `"again"` -> ends with `"\\n"` -> **`False`**.

#### B. Detect & Repair in `core/bundle_integrity.py` (`Check Health` + `revert_autowrap`)
1. **In `Health` dataclass (`core/bundle_integrity.py:32-77`):**
   - Add optional defaulted field `glued_multiseg_boxes: int = 0`.
   - Include `self.glued_multiseg_boxes` in `has_health_issues`, `can_revert_wrap`, and `_health_issue_reason` (label: `f"Glued multi-seg ({glued_multiseg_boxes})"`).
2. **In `_adv_health_metrics(view, original)` (`core/bundle_integrity.py:101-154`):**
   - Using the already-computed `boxes` dict (multi-segment dialogue/narration boxes sorted by `(s.segment, s.index)`), for each box with `len(segs) > 1`, check each adjacent pair `(prev_s, next_s)`:
     - Skip if `original` is present and the corresponding original pair `(orig_prev, orig_next)` ALREADY satisfied `word_wrap.needs_inter_segment_space(orig_prev.text, orig_next.text)` (avoids false positives on intentional original ASCII splits).
     - Otherwise if `word_wrap.needs_inter_segment_space(prev_s.text, next_s.text)` is `True`, count this box in `glued_multiseg_boxes` (once per box).
   - Return the 7-tuple (or keep internal callers in sync — check all callers of `_adv_health_metrics` in `bundle_integrity.py` and tests!). **Check:** grep `_adv_health_metrics` in `tests/` first; if any test unpacks the 6-tuple directly, keep `_adv_health_metrics` returning 6-tuple and compute `glued_multiseg_boxes` in a sibling helper `_adv_glued_multiseg_count(view, original)`! That guarantees 100% backward compatibility with existing tests.
3. **In `revert_autowrap()` (`core/bundle_integrity.py:688-785`):**
   - After the per-slot unwrap loop finishes, group surviving dialogue/narration slots by `s.box` (sorted by `(s.segment, s.index)`).
   - For each box with `len(segs) > 1`, for each adjacent pair `(prev_s, next_s)`:
     - Read current live texts `prev_val = doc.records[prev_s.index].args[prev_s.arg]` and `next_val = doc.records[next_s.index].args[next_s.arg]`.
     - Skip if `orig_by_key` has both original slots and the original JP pair already matched `needs_inter_segment_space(orig_prev.text, orig_next.text, break_char=brk)` (original intentional ASCII split).
     - If `word_wrap.needs_inter_segment_space(prev_val, next_val, break_char=brk)` is `True`:
       - Set `doc.records[prev_s.index].args[prev_s.arg] = prev_val + " "` and increment `fixed_glued_boundaries` (and count it in the "anything changed?" check so already-glued bundles like the user's screenshot can be repaired directly with 1 click!).
   - Return `"fixed_glued_boundaries": fixed_glued_boundaries` in the result dict alongside existing keys.

#### C. Protect Multi-Segment Boundaries in `ui/kernels/word_wrap_kernel.py` (`revert_auto_word_wrap`)
- In `revert_auto_word_wrap()` (`ui/kernels/word_wrap_kernel.py:560-605`), in the `if len(box.segs) > 1:` branch:
  - After unwrapping each segment in `new_segs`, inspect consecutive pairs `(new_segs[k], new_segs[k + 1])` for `k in range(len(new_segs) - 1)`.
  - If `host.needs_inter_segment_space(new_segs[k], new_segs[k + 1], break_char="\n")` is `True` (and `old_segs` either had a break stripped or was already glued with Latin English):
    - Set `new_segs[k] = new_segs[k] + " "`.
  - Keep existing `doc.inject_box(b_idx, old_sp, "".join(new_segs), seg_texts=new_segs)` and Undo delta recording intact!

#### D. Prevent Glued Boundaries in `core/story_apply.py` (`inject`) & Catch in `core/story_qc.py`
1. **In `core/story_apply.py` (`inject`):**
   - After the `for field in addresses:` loop finishes writing translated segments (and before returning `modified_uids`), capture original boundary map from `addresses` grouped by `box` (if `field.get("box") is not None` and `field.get("role") in ("dialogue", "narration")`), then iterate `doc.boxes`:
     - For each `box` with `len(box.segs) > 1` where at least one `seg.record.uid in modified_uids`:
       - For each adjacent pair `(prev_seg, next_seg)` in `box.segs`:
         - Determine `prev_rec = prev_seg.record`, `prev_arg = 1 if prev_rec.cmd_name == "print" else 0` (guard bounds).
         - Determine `next_rec = next_seg.record`, `next_arg = 1 if next_rec.cmd_name == "print" else 0` (guard bounds).
         - Skip if original source pair already triggered `needs_inter_segment_space` (original ASCII-ASCII token split).
         - If `needs_inter_segment_space(prev_rec.args[prev_arg], next_rec.args[next_arg], break_char=doc.break_char or "\n")`:
           - Set `prev_rec.args[prev_arg] = prev_rec.args[prev_arg] + " "`.
   - **Ordering check:** Because `inject()` runs BEFORE `apply_auto_insert_boxes()` (which skips multi-segment boxes anyway) and BEFORE `doc.to_binary()` and `check_compiled_bundle_health()`, the added space is preserved in binary AND verified by `story_qc`!
2. **In `core/story_qc.py` (`check_compiled_bundle_health`):**
   - In the `if family is ADV:` section after per-field checks, iterate `doc.boxes` for boxes with `len(box.segs) > 1`:
     - Check adjacent segments `(prev_seg, next_seg)` where at least one segment's record index corresponds to a translated `addresses` row (`role in ("dialogue", "narration")`).
     - If `word_wrap.needs_inter_segment_space(prev_seg.text, next_seg.text, break_char=doc.break_char or "\n")` is `True` (and original source pair did NOT trigger it) AND both boundary visible tokens are alphanumeric (`[A-Za-z0-9]` meeting `[A-Za-z0-9]` — zero false positives!):
       - Append `QCFinding("qc", "error", "glued_multisegment_boundary", f"box #{box_idx + 1}: missing space across multi-segment boundary ({prev_tail!r} + {next_head!r})")`.
   - Zero false positives guaranteed because alphanumeric-to-alphanumeric across a translated English multi-segment boundary is NEVER valid English prose (`youagain`), and `story_apply.inject()` already auto-inserts `" "` so normal runs pass cleanly while any bypass is caught hard.

---

### Task W0-4 — Fix `.gitignore`, Recursive Symbol Index, Release Helpers & Docs (`S15-B04`, `S15-B05`, `S15-B07`, `S15-B09`, `S15-B10`, `S15-OP03`)

1. **`.gitignore` (`S15-B05`):**
   - Change bare `Windows System` -> `# Windows System`.
   - Replace `*.ini` -> `desktop.ini` (preserve `Thumbs.db` / `.DS_Store`).
   - Add PyInstaller build output ignores:
     ```gitignore
     # Release / PyInstaller outputs
     dist/
     build/
     *.spec
     *.exe
     ```
2. **`tools/generate_symbol_index.py` + `tests/test_architecture_guard.py` (`S15-B07`):**
   - Change `INDEXED_PATHSPECS` from `":(glob)core/*.py"` -> `":(glob)core/**/*.py"`.
   - Update `indexed_paths(root)` so `core/` uses `rglob("*.py")` (matching `ui/`), while `assets/` keeps `glob("*.py")` (matching `:(glob)assets/*.py`).
   - Update `tests/test_architecture_guard.py:101` required tuple from `":(glob)core/*.py"` -> `":(glob)core/**/*.py"` (and assert `core/mecab/formatter.py`, `core/glossary_v4/masking.py`, `core/mtl_plugins/sugoi_plugin.py` appear in `indexed_paths(REPO_ROOT)`).
3. **`tools/release/__init__.py` & `tools/release/release_notes.py` (`S15-B09`):**
   - Export `VERSION_RE = r"\d+\.\d+\.\d+(?:\.\d+)?(?:-[0-9A-Za-z.-]+)?"` in `tools/release/__init__.py`.
   - Use `rf'^__version__\s*=\s*"({VERSION_RE})"\s*$'` in `read_repo_version()`.
   - Use `rf"v{VERSION_RE}"` in `tools/release/release_notes.py:previous_tag()`.
   - Confirm `tools/release/misora_announce.py:24` `greeting()` handles 4-part/RC tags gracefully (already falls back to `series = meta["tag"]`).
4. **`tools/release/misora_announce.py` (`S15-B10`):**
   - In `send(message: dict)`:
     - Retry **ONLY** on `HTTPError` with `error.code == 429` (max 2 retries = 3 total attempts). Parse `Retry-After` header (or JSON `retry_after` field), clamp sleep to `min(max(wait, 0.5), 10.0)` seconds via `time.sleep(...)`. NEVER retry `5xx` or network timeouts (avoids duplicate posts).
     - Remove `AttributeError` from the `except` tuple -> `except (OSError, ValueError, HTTPException):` so programming bugs surface instead of being masked as "delivery unconfirmed".
5. **`tests/test_release.py` (`S15-OP03` + W0 tests):**
   - Fix `test_contexts`: use neutral non-birthday date `date(2027, 2, 1)` (not `2027-04-05`, which is Yui's birthday!) and assert each context (including `"Discord"`) produces a non-empty greeting containing one of its context lines.
   - Add unit tests for:
     - `read_repo_version()` accepting `1.6.10`, `1.6.10.1`, `1.7.0-rc1` and rejecting invalid strings.
     - `misora_announce.send()` retrying HTTP `429` once then succeeding (mocking `build_opener` + `time.sleep`) and NOT retrying HTTP `500` or `OSError`.
     - `tests/run_tier.py` `classify_path()` verifying `__init__.py == 2`, `core/mecab/formatter.py == 2`, `misora.py == 2`, `core/search_engine.py == 2`, `core/inject_workflow.py == 2`, `requirements-dev.txt == 1`, `docs/release.md == 0`.
6. **Version Bump & Docs (`S15-B04`):**
   - `__init__.py`: `__version__ = "1.6.10"`.
   - `CHANGELOG.md`: add `## [1.6.10] — 2027-01-01` summarizing Wave 0 fixes (CI/release unblock, Tier-2 release gate & routing, `youagain` multi-segment ADV spacing fix, recursive symbol index, release announce `429` backoff, `.gitignore`).
   - `PROJECT_STATE.md`: update snapshot & version authority to `1.6.10`, replace stale `v1.6.4` "uncommitted/pending" tier paragraph with observed `v1.6.10` verification counts.
   - `docs/project/TEST_DEBT.md`: move `__init__.py` from Tier 0 to Tier 2 in the active policy summary.

---

## 3. Exact Verification & Delivery Protocol (Two-Commit Flow)

1. **Smart Agent (Core/CI/Docs/Focused Tests — Stop After Compile + Targeted Tests OR Hand Off Full Gate to Chores):**
   - Branch off `origin/main` (`8ced16c5a67a`): `git checkout -b fix/v1610-wave0-ci-youagain-hygiene`.
   - Implement Tasks W0-1 through W0-4 cleanly.
   - Run targeted verification (`PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1`):
     - `py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_architecture_guard tests.test_release tests.test_v162_integrity_and_translation_inspection tests.test_story_workflow_headless_contract`
     - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2` (all 37 suites must PASS).
     - BOM-safe in-memory compile across all tracked `.py` files including `.github/scripts/build_gemini_index.py`.
2. **Two-Commit Finalization & Hosted CI Gate:**
   - **Commit 1:** Stage all Wave 0 code, workflow, test, and doc changes (EXCLUDING `docs/architecture/MISORA_SYMBOL_INDEX.md`) -> commit `fix(v1.6.10): Wave 0 — unblock CI/release, fix multi-segment ADV spacing, tier routing & hygiene`.
   - **Regenerate N-4:** Run `py -3.12 -B tools/generate_symbol_index.py` followed by `py -3.12 -B tools/generate_symbol_index.py --check` (`CHECK PASS`).
   - **Commit 2:** Stage ONLY `docs/architecture/MISORA_SYMBOL_INDEX.md` -> commit `docs(architecture): regenerate recursive symbol index for v1.6.10`.
   - Verify `0 .pyc` files and `0 __pycache__` directories.
   - Push branch -> open PR -> verify **Hosted CI (`ubuntu-latest` + `windows-latest`) ALL 5 STEPS GREEN** -> merge to `main` -> verify `release.yml` builds & publishes `v1.6.10` cleanly!
