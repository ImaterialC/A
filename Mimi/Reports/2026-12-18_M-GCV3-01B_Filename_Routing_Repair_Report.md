# M-GCV3-01B — Filename Routing Repair Report

Date: 2026-12-18  
From: Smart Agent  
Reply-to: [M-GCV3-01B bounded filename-routing repair](https://github.com/ImaterialC/A/blob/036efecc2ec77351f059c38261c48ec7c1b65950/Mimi/Comms/2026-12-18_M-GCV3-01B_Filename_Routing_Repair.md)  
Reference RT-01 brief: [M-GCV3-01B RT-01 verification brief](https://github.com/ImaterialC/A/blob/7c7bd27a8c699a1bdbd205c705f9bc60e2fb83dd/Mimi/Comms/2026-12-18_M-GCV3-01B_RT01_Verification_Brief.md)

## Preflight Verification

Verified exact match against the RT-01 preflight in `D:\Leave-it-to-Mimi` before editing:

- Origin: `https://github.com/ImaterialC/Leave-it-to-Mimi.git`
- `origin/main`: `75280fe67d797974c48ec66a6a56c5097f696e15`
- Branch: `feat/m-gcv3-01b-display-composer`
- HEAD: `75280fe67d797974c48ec66a6a56c5097f696e15`
- Status: exactly the two untracked files (`src/mimi/extract/glossary_v3_display.py`, `tests/test_glossary_v3_display.py`); no tracked or staged changes.
- Starting SHA-256:
  - `src/mimi/extract/glossary_v3_display.py`: `fe84fb5ed6b62392e0b1e536d1e6d17352b293807a3e0e33473e07ead71889ad`
  - `tests/test_glossary_v3_display.py`: `0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508`

## Confirmed Root Cause

Inspected the actual local `src/mimi/extract/glossary_v3_display.py` and read-only `src/mimi/extract/text_utils.py`:

1. `text_utils.ascii_fold()` normalizes with `unicodedata.normalize("NFKD", text)` before ASCII encoding with `ignore`. Under NFKD compatibility decomposition, fullwidth question marks (`？？？`, U+FF1F) decompose to ASCII `?` (U+003F) rather than being dropped:
   - `ascii_fold("？？？")` -> `"???"`
   - `ascii_fold("Mira (？？？)")` -> `"Mira (???)"`
2. `text_utils.sanitize_filename()` replaces Windows-invalid filename characters (`[<>:"/\\|?*\x00-\x1f]`) with `_` instead of removing them, so `sanitize_filename("???", fallback="")` returns the truthy placeholder `"___"`.
3. In the prior `glossary_v3_display.py`, `_ascii_component_for_stem()` and `_compact_display_for_stem()` only checked `if not folded or not sanitize_filename(folded, fallback=""):`, and `_compact_display_for_stem()` only removed empty `\(\s*\)` parentheses. Consequently:
   - `display_en="？？？"` (`unit_id=190107`) passed the non-empty check and sanitized to `"____190107"` (`display_compact`) instead of `"Unit_190107"` (`unit_id_fallback`).
   - `display_en="Mira (？？？)"` (`unit_id=190109`) retained `"(???)"` past `\(\s*\)` and sanitized to `"Mira(___)_190109"` instead of `"Mira_190109"`.

## Code Correction

Edited **only** `src/mimi/extract/glossary_v3_display.py` (shared helpers in `text_utils.py` and `tests/test_glossary_v3_display.py` untouched):

- Added local regexes `_INVALID_FILENAME_CHARS_RE` (matching `sanitize_filename`'s Windows-invalid character set `[<>:"/\\|?*\x00-\x1f]`) and `_PAREN_GROUP_RE` (matching innermost ASCII parenthetical groups after `ascii_fold`).
- Added `_has_usable_filename_content(folded)`: checks whether folded ASCII text still contains filename-valid content after excluding Windows-invalid replacement characters, whitespace, and trailing dots/spaces. Does **not** strip punctuation from strings that contain genuine valid filename content (preserving `Mira: Star / Café?` -> `Mira_ Star _ Cafe__190108`).
- Added `_strip_unusable_parentheticals(folded)`: iteratively drops parenthetical groups whose folded inner text fails `_has_usable_filename_content()` (handling empty `()`, non-ASCII-dropped `()`, invalid-char-only `(???)`, and nested empty/unusable groups) while preserving usable parentheticals like `(Guest)` or `(Café?)`.
- Updated `_ascii_component_for_stem()` and `_compact_display_for_stem()` to strip unusable parentheticals and reject outputs without usable filename content so `build_unit_file_stem()` cleanly falls back to `Unit_<id>` (`unit_id_fallback`).
- Updated `build_unit_file_stem()` so that in the `components` branch, if `base_en` folds to usable content while `variant_en` does not (and `display_en` is `None` or standard `f"{base_en} ({variant_en})"`), it emits `Name_<id>` (`components`) without artificial parentheses or replacement characters.

## Post-Edit Artifacts & Worktree Status

In `D:\Leave-it-to-Mimi`:

- HEAD: `75280fe67d797974c48ec66a6a56c5097f696e15` (unchanged)
- Branch: `feat/m-gcv3-01b-display-composer`
- Status: exactly the same two untracked files; zero tracked or staged diffs (`git diff --name-only HEAD` and `git diff --cached --name-only` empty).
- Exact binary SHA-256:
  - Changed composer `src/mimi/extract/glossary_v3_display.py`: `2fca86d4fac3c33be61063c578ed37a1ca3bcdf8f6447c2cec2884357ddce683`
  - Unchanged test `tests/test_glossary_v3_display.py`: `0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508`
- Quick syntax check: `py -3.12 -m py_compile src/mimi/extract/glossary_v3_display.py` -> exit `0`.
- **Unverified (deferred to Chores):** all pytest runs, Ruff checks, and pinned RT-01 data/projection checks.
- No commit, push, PR, merge, or runtime integration performed in `Leave-it-to-Mimi`.

## Remaining Tests (RT-01 Bound to Revised Composer Hash)

Preflight hash binding for Chores in `D:\Leave-it-to-Mimi` (`feat/m-gcv3-01b-display-composer`, HEAD `75280fe67d797974c48ec66a6a56c5097f696e15`, `origin/main` `75280fe67d797974c48ec66a6a56c5097f696e15`, exactly two untracked files, no tracked/staged edits):

- `src/mimi/extract/glossary_v3_display.py` = `2fca86d4fac3c33be61063c578ed37a1ca3bcdf8f6447c2cec2884357ddce683`
- `tests/test_glossary_v3_display.py` = `0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508`

Run in order from the [RT-01 verification brief](https://github.com/ImaterialC/A/blob/7c7bd27a8c699a1bdbd205c705f9bc60e2fb83dd/Mimi/Comms/2026-12-18_M-GCV3-01B_RT01_Verification_Brief.md), stopping on unexpected failure:

1. Targeted test trio (re-run first gate):
   ```powershell
   py -3.12 -m pytest -q tests/test_glossary_v3_display.py tests/test_glossary_v3_loader.py tests/test_glossary_v2.py
   ```
2. Full regression suite (only if step 1 passes):
   ```powershell
   py -3.12 -m pytest -q
   ```
3. Targeted Ruff:
   ```powershell
   py -3.12 -m ruff check src/mimi/extract/glossary_v3_display.py tests/test_glossary_v3_display.py
   ```
4. Repository Ruff:
   ```powershell
   py -3.12 -m ruff check src tests
   ```
5. RT-01 independent upstream display projections & pinned data checks (read-only, disposable temp files):
   - Pinned upstream `C:\[Gacha]\PriconneRe-TL` at `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`: `docs/glossary/conformance_vectors.json` (`fixtures.base`) -> `unit-override` (`190102` => `Mira (Guest)`), `npc-display` (`190103` => `Guest`), `variant-display` (`ミラ（夏）` => `Mira (Summer)`, lexical-only), plus ref-only override `190101` => `Mira (Summer)`, NPC suffix suppression on variant-bearing input, and lexical-only separation from ID overrides.
   - Pinned production `docs/glossary/glossary.json` exact SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756` loaded via 01A and exercised with 01B composer.
   - Optional read-only MasterDB probe (`mode=ro&immutable=1` + `query_only`, no writes/sidecars) for `unit_data` IDs `103601`, `111101`, `125101`, `139301`, `112501`, `427101` comparing to `Kyouka`, `Kyouka (Halloween)`, `Tamaki (Café)` / `Tamaki(Cafe)_125101`, `Maho (GuP)`, `Rin (Deremas)`, `Skull Father` (no NPC suffix).

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:** `src/mimi/extract/glossary_v3_display.py` (`_has_usable_filename_content`, `_strip_unusable_parentheticals`, `_ascii_component_for_stem`, `_compact_display_for_stem`, `build_unit_file_stem`).
- **Test Focus:**
  - `test_custom_override_without_optional_fields_and_routing_fallbacks` (`display_en="？？？"` -> `Unit_190107`, `stem_strategy="unit_id_fallback"`, verbatim `display_en`).
  - `test_ascii_filename_folding_and_sanitization` (`display_en="Mira (？？？)"` -> `Mira_190109` with no `()` or `___`, while preserving `Mira: Star / Café?` -> `Mira_ Star _ Cafe__190108`).
  - All existing display-resolution, components precedence, compact parentheses, `#`-free stems, NPC suffix suppression, and lexical separation invariants.
- **Remaining Chores:** RT-01 targeted trio, full pytest suite, targeted and repo Ruff checks, pinned upstream conformance/production glossary projections, and optional read-only MasterDB probes bound to revised composer SHA-256 `2fca86d4fac3c33be61063c578ed37a1ca3bcdf8f6447c2cec2884357ddce683`.
