# `SUB-01` Tests, Hygiene, N-4 Sync & Branch Push Report

- **Date:** 2026-12-23
- **Worktree / Branch:** `D:\Misora-Editor-sub-01` · `feat/sub-01-core-io` @ `cd673f13397db459f215ddecc7d5d4d0e7daca18` (off `origin/main@f77c983c4f460e6fd2f05129c001b876b4f31f2c`)
- **Commits Pushed:**
  1. `355dbc5` — `feat(SUB-01): core Elements.SubtitleData model, TypeTree I/O, codecs, undo & search` (15 files, `+2092 / -15`)
  2. `cd673f1` — `docs: regenerate N-4 symbol index for SUB-01` (`docs/architecture/MISORA_SYMBOL_INDEX.md`, `+103 / -43`)
- **PR URL:** https://github.com/ImaterialC/Misora-Editor/pull/new/feat/sub-01-core-io (`gh` CLI not authenticated in this shell; branch pushed cleanly — do not merge directly to `main`, open PR for Hosted CI 3/3)
- **Main Worktree (`D:\Misora-Editor`):** Untouched (pre-existing `M core/story_packet.py` preserved).

## Changes Added in Chores Pass
- `tests/test_sub01_subtitle_model_and_codecs.py` (**NEW**): 15 unit tests covering Rule 22 lazy-import hygiene, IEEE-754 `float32` canonicalization/rejection, `parse_movie_id`, `contains_japanese`, lossless CDN anomaly/whitespace handling, diagnostics, structural/timing mutations, snapshot/repeat siblings/checkpoint digest, Glossary v4 CLI slot bridge, and `.srt` / Kyouka Schema v1 `.subtitle.json` / numbered AI script codecs.
- `tests/test_sub01_subtitle_io_and_search.py` (**NEW**): 15 unit tests covering `verify_subtitle_typetree` (incl. 1-ULP `float32` rejection), mocked `save_bundle_subtitle` reuse of `core/monobehaviour_io.py`, `opened_subtitle` disposal on error, `inspect_subtitle_bundle`, `SubtitleEditDelta` coalescing, `SubtitleRowsDelta` labels, `ProjectSearchEngine.search_file` `NoTextAssetBundleError` fallback & `MonoBehaviourNotFoundError` silent skip, and optional `MISORA_CDN_ROOT`-gated real-bundle smoke test (no-op, UTF-8 text edit, `float32` timing edit, row insert, reopen parity).
- `.github/workflows/ci-headless.yml` (**MODIFY**): registered `tests.test_sub01_subtitle_model_and_codecs` and `tests.test_sub01_subtitle_io_and_search` in Step D (`40 -> 42` suites).
- Governance suite-count pins updated in sync (`40 -> 42`):
  - `tests/test_pa04_headless_contract.py`
  - `tests/test_pa05b_headless_contract.py`
  - `tests/test_mecab_ruby_headless_contract.py` (incl. `len(registered), 42` cross-check)
  - `tests/test_glossary_v3_headless_contract.py`
- `docs/architecture/MISORA_SYMBOL_INDEX.md` (**REGENERATED** via `tools/generate_symbol_index.py`, verified with `--check`).

## Verification Results (`py -3.12 -B -W error::SyntaxWarning`, Windows 11)
| Check | Result |
|---|---|
| `SUB-01` unit suites + real CDN smoke (`MISORA_CDN_ROOT` set) | **30 / 30 PASS** (`1.973s`, incl. real UnityPy `save_bundle_subtitle` no-op/edit/timing/insert round-trip) |
| Full 42-suite CI headless run (before pin update) | **451 PASS / 2 SKIP / 4 FAIL** (all 4 failures were the `40 -> 42` CI suite-count pins) |
| Re-run of 4 updated governance lock tests | **4 / 4 PASS** (`0.191s`) |
| N-4 symbol index (`generate_symbol_index.py` + `--check`) | **WROTE & CHECK PASS** |
| Hardcoded path check (`D:\CDN`, `D:\Reference`) | **0 hits** (`NO_HARDCODED_PATHS`) |
| `.pyc` bytecode check | **0 `.pyc` files** |

## Limitations & Next Step
- Open the PR on GitHub (`feat/sub-01-core-io` → `main`) to run Hosted CI (Ubuntu + Windows, Python 3.12) and merge after 3/3 green.
- Live *Princess Connect! Re:Dive* client QA under `PrincessRedirector 2.0.0` remains pending (tracked in `SUB-02` / `MANUAL_QA.md`).
