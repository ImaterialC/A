# Serif local OCR · Part B handoff · 2026-12-27

**Ready for testing and chores.** Both checkpoints are local on `feat/gui-usability-and-db-switch` in `D:\Quria-Texture-Studio-gui-ux-pr-a`. No source push or PR.

| Revision | SHA |
| --- | --- |
| Startup origin/main · v0.1.10 | `6386a41c6e34d87e95b01668f85d262f033166cf` |
| Checkpoint 1 · existing Part A, eight files | `6fde0dfe88300205a949723371adbac85edc8002` |
| Checkpoint 2 · Part B and cleanup | `c6ebc4c0aa3922b807b40abbf939335ac5edd69e` |

The worktree is clean and two commits ahead. At startup GitHub showed no open PRs and no Actions runs or checks for the base SHA. Hosted CI is unverified.

- Changes: `src/quria/modules/serif/ocr.py` selects missing JP from the latest Serif manifest or GUI decisions and checks image identity and SHA-256. `_ocr_worker.py` handles lazy Manga OCR or a bounded JSON subprocess. `dictionary.py` merges by unit and variant under a file lock, rechecks for concurrent edits and atomically replaces UTF-8-SIG CSV. `text_resolver.py` and `module.py` share JP lookup and dictionary discovery. `core/config.py`, `defaults/default_config.json` and root `config.example.json` round-trip `ocr`. `cli/main.py` adds `quria serif ocr`. `gui/main_window.py` adds two worker actions and searchable JP. Added `tests/test_serif_ocr.py` and narrowed scratch exclusions in `.gitignore`.
- Test Focus: Verify incremental selection, English preservation, offline failures, GUI recovery and untouched provenance folders. The CLI requires an existing local Serif pipeline run. Rerun the pipeline after OCR to regenerate reports and drafts.
- Remaining Chores: Consolidated verification after Part C, lint, docs and separately authorized source delivery. Only the following syntax check ran in Session 1. Exit 0.

```powershell
py -3.12 -m py_compile src/quria/cli/main.py src/quria/core/config.py src/quria/gui/main_window.py src/quria/modules/serif/_ocr_worker.py src/quria/modules/serif/dictionary.py src/quria/modules/serif/module.py src/quria/modules/serif/ocr.py src/quria/modules/serif/text_resolver.py tests/test_serif_ocr.py
```

## Local OCR and persistence

Main's `_work\venv_ocr\Scripts\python.exe` has Python 3.12.10, manga-ocr 0.1.16, Torch 2.11.0+cu128 and Transformers 5.27.1. A local `kha-white/manga-ocr-base` snapshot exists. Runtime and GPU loading remain unverified. Auto uses the active interpreter first, then a config-relative `_work/venv_ocr`. For disposable worktree checks set `ocr.python` to `D:\Quria-Texture-Studio\_work\venv_ocr\Scripts\python.exe`. No download or new dependencies required in the base install.

The adapter follows `run_serif_ocr.py` with cropped inverted alpha, Lanczos upscaling to at least 64 px, whitespace splitting above 6:1 and white padding of at least 24 px. Empty reads fail individually. Suspicion flags use heuristics like `audit_serif_ocr.py` because this engine provides no confidence score. Inspect suspect transcriptions before rendering.

The standalone writer risks dropping columns. The integrated writer retains row order, custom fields, notes and populated English even with `--overwrite-jp`. Verified JP lookups can fill blank EN. Exact manual entries are skipped. Only deliberate editor saves write overrides, which can trigger rerender review. Unset dictionaries use `<Serif work dir>/serif_dictionary.csv`. OCR requires a writable local CSV outside inputs and generated reports. Copy report templates elsewhere before using them as a dictionary.

Main config targets `_work/quria_serif/serif_master.csv` with 759 rows and 11 columns. Both trees retained SHA-256 `670CACDC24430D5537C5798EEB5534F9AC73EE9909A52C6A20B7B7D5A54CFDB9`. No changes to main checkout files, config, overrides, model caches, PriconneRe-TL, CDN, version or bump log.

## Disk audit

Logical decimal MB at inspection in `D:\Quria-Texture-Studio`. Totals include nested rows. The shared Git store can grow with commits.

| Path | MB | Disposition |
| --- | ---: | --- |
| Entire checkout | 6220.032666 | Includes .git 453.106320, src 2.577840, tests 1.231835 |
| `_work/` | 5763.025139 | Main untouched |
| `_work/venv_ocr/` | 5085.762252 | Ignored, retain while used. Lib 5082.800910 includes torch/lib 4280.562320 |
| `_work/quria_serif/` | 161.917656 | Reports 159.524577 include ignored gallery.html 106.240022. Master CSV 0.170913. Untracked 0.341558 excluding ignored files |
| `_work/quria_name/` | 134.228614 | Reports 134.201220 include ignored Calibration/ 21.928038. Untracked 0.269035 excluding ignored files |
| `_work/pr2-final-hriknixr/` | 113.447646 | Removed on feature branch only |
| `_work/revision_name_serif/` | 102.348532 | Same |
| `_work/pr2-seriF-dimension-audit/` | 82.760324 | Same |
| `_work/pr2-verify-c7xhg7xx/` | 82.391905 | Same |
| `_work/{merge-check.log,serif-*.log,serif-check.png,serif-verification.json}` | 0.168210 | Same, seven files |
| External `%USERPROFILE%\.cache\huggingface\hub\models--kha-white--manga-ocr-base` | 888.297875 | Shared cache retained. Includes safetensors 444.059876 and PyTorch bin 444.135475 |

Removed **5,147 tracked files totaling 381.116617 MB** from the feature worktree after checking references in source, tests and example config. No Git history rewrite. The ignored gallery and calibration outputs are candidates for regeneration after preserving needed evidence. Retire the venv or shared cache only if no longer needed. Logical sizes do not guarantee physical space recovered.

## Remaining Verification

- [ ] Run the eight mocked tests, full pytest, standard compile and offscreen PySide6 suites in the consolidated pass. Confirm base imports work without OCR or Qt.
- [ ] On disposable Windows inputs exercise CLI text and JSON, IDs, repeat no-op, JP refresh, mixed failures, stale images, concurrent CSV edits, missing models and worker timeouts. Verify cache-only startup and compare long banners and symbols with the legacy script.
- [ ] Check both GUI actions, config save/reload, table counts, close and error paths. Confirm dialog cancellation leaves files unchanged and only explicit EN saves create overrides.
- [ ] Rerun the pipeline against a copied master and fallback CSV. Verify JP matches, manual precedence, no raw JP drafts and unchanged protected assets. Complete Parts A–C integration, lint, documentation and eventual CI on the delivered head.
