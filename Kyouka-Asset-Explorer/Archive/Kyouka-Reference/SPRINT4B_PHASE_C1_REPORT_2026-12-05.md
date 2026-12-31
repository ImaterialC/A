# Sprint 4B Report — Phase C1 (`1.0.97`) Read-Only Coneshell V3 Reader Integration

**Date:** 2026-12-05  
**Lead Developer:** Gemini Neon  
**Target Repo:** `D:\Kyouka-Asset-Explorer-Beta` (branched from `origin/main` `0d2df43098bfd967bee9f304e82a36da7cf81e94`, `1.0.96`; `D:\Kyouka-Reference` pulled to `28bdb477da3c8338deb3cc34b45a2372aac79ac7`)

---

## 1. Branch, Commit, & Diff Summary

- **Branch:** `feat/cdb-v3-readonly-reader-1.0.97` (pushed to `origin`; `main` untouched and unmerged)
- **Pushed Commit SHA:** `49d6780300fac9401f13aab20ea9c93dcd763821`
- **`git diff --stat origin/main...HEAD`:**
  - `15 files changed, 2660 insertions(+), 59 deletions(-)`
  - Created: `THIRD_PARTY_NOTICES.md` (`30` lines), `src/coneshell_v3.py` (`1128` lines), `tests/test_coneshell_v3.py` (`901` lines)
  - Modified: `requirements.txt` (`+1`), `src/__init__.py` (`1.0.96 -> 1.0.97`), `src/parser_lab.py` (`+271/-...`), `src/cli.py` (`+130/-...`), `tests/test_parser_lab.py` (`+198`), `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `CDB_PHASE_B_STATUS.md`, `ROADMAP.md`, `docs/ledger/MASTER_DB.md`, `docs/ledger/UNITY_PIPELINE.md`
  - `src/gui.py` untouched; zero `.cdb`, `.sig`, `.sqlite`, `.db`, `.unity3d`, or tally/certificate binaries committed.

---

## 2. Gate 4 P2 Fixes (`QWEN-G4-01`..`05`) & CLI Flags

### Implemented P2 Hardening Fixes (`src/coneshell_v3.py` & docs)
1. **`QWEN-G4-01` (Exact LE magic):** All docstrings, errors, and ledger docs state exact little-endian magic `0x03007ADA` (`DA 7A 00 03`).
2. **`QWEN-G4-02` (Pre-promote identity re-check & non-fatal post-link cleanup):** `_atomic_promote()` re-verifies staged file `lstat`/`samestat`, size, and `mtime_ns`/`ctime_ns` immediately before promotion; if post-`os.link(..., follow_symlinks=False)` `unlink()` raises `OSError` after `destination` is promoted, `report["output"]["promoted"]` stays `True` and a non-fatal warning is recorded in `report["warnings"]` / `stages["atomic_output_write"]["warnings"]`.
3. **`QWEN-G4-03` (Fail-closed hardening docs):** Module docstring and `docs/ledger/MASTER_DB.md` explicitly document intentional fail-closed RSA-2048 enforcement and exact LZ4 decoded byte-length enforcement (`len(output) == expected_size`).
4. **`QWEN-G4-04` (Dead helper removal):** Removed unused `_read_certificate_path`.
5. **`QWEN-G4-05` (SQLite bounds & ancillary report errors):** Added `ReadLimits.max_schema_name_bytes` (`8 MiB`), `ReadLimits.max_sqlite_progress_ticks` (`2,000,000` ticks at `1,000`-opcode intervals via `set_progress_handler`), and `PRAGMA query_only = ON` in `validate_obfuscated_sqlite()`; preserved explicit `report_write_error` + `stages["report_write"]` failure reporting on both `complete` and `partial` runs when JSON report persistence fails after valid promotion.
- **Lazy `cryptography` import:** `verify_v3_rsa_signature` and `decrypt_v3_aes_gcm` lazy-import `cryptography>=42.0.0` via `_load_cryptography_crypto()` so GUI/Unity workflows do not break if `cryptography` is absent.

### Parser Lab & CLI Integration (`src/parser_lab.py`, `src/cli.py`)
- `run_parser_lab()` inspects the 4-byte magic of `.cdb` inputs without touching `UnityPy`: Coneshell V3 (`0x03007ADA`) dispatches to `src/coneshell_v3.py`; `0004.cdb` (`76 4E 6F B8`), V2, and `.sig` return `unsupported` (exit `3`).
- Added CLI flags in `src/cli.py` (preserving exit codes `0`=complete, `1`=failed, `2`=partial, `3`=unsupported, and never loading `RuntimeSettings`):
  - `--inspect-cdb PATH` / `--extract-cdb PATH` (and existing `--validate-sample PATH`)
  - `--cdb-cert PATH` / `--cdb-tally PATH` / `--cdb-skip-signature`
  - `--cdb-output PATH` / `--cdb-overwrite`
  - `--expected-size N`, `--expected-md5 HEX`, `--expected-sha256 HEX`, `--expected-output-sha256 HEX`
  - `--report PATH` (alias of `--report-json PATH`)

---

## 3. Dual Local Validation & Real-Sample Hash Preservation

### Mode A — Public CI Simulation (empty `KYOUKA_STORY_SAMPLE_DIR` & `KYOUKA_CDB_SAMPLE_DIR`)
- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` -> **PASS (exit 0)**
- `python -c "import src.gui; from assets import KyoukaSplashScreen, SupportAuthorDialog, apply_window_icon; print('GUI import OK')"` -> **PASS (`GUI import OK`)**
- `python -m unittest discover -s tests -v` -> **`Ran 561 tests in 62.486s — OK (skipped=23)`** (`0` failures, `0` errors; skipped tests are Windows `os.mkfifo`/unprivileged symlink + external sample tests when env dirs are empty)

### Mode B — Real External Samples (`D:\Kyouka-Reference\sample`)
- `python -m unittest tests.test_coneshell_v3 tests.test_parser_lab tests.test_story_sample_acceptance -v` -> **`Ran 87 tests in 76.596s — OK (skipped=2)`** (`0` failures, `0` errors; 2 skipped are `os.mkfifo` and unprivileged Windows symlink creation)
- Verified real external sample acceptance & raw SHA-256 preservation:
  - `masterdata_master_0003.cdb`: `skip_signature=True` -> `outcome="partial"`, exit `2`, `aes_gcm="authenticated"`, decoded SQLite output SHA-256 `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`, `quick_check="ok"`, `v1_table_count=2024`; raw `0003.cdb` SHA-256 unchanged (`6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473`).
  - `masterdata_master_0004.cdb.sig`: `outcome="unsupported"`, exit `3`; raw `.sig` SHA-256 unchanged (`2830bebdcac6fcef426979c6b0a82d229fc4cb835cd7bca790420f9deb684e60`).
