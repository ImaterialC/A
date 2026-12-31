# Sprint 4C Phase C2 Report (`1.0.98`) — Standalone Non-Story Text Extraction from `0003.cdb`

**Date:** 2026-12-05  
**Lead Developer:** Gemini Neon  
**Executor:** Antigravity (Local Executor)  
**Target Repository:** `D:\Kyouka-Asset-Explorer-Beta`

---

## 1. Branch, Commit SHA & `git diff --stat`

- **Base `origin/main`:** `372e63e` (PR #143, Phase C1 `1.0.97` merged)
- **Branch:** `feat/cdb-nonstory-anchor-extractor-1.0.98` (pushed to `origin/feat/cdb-nonstory-anchor-extractor-1.0.98`)
- **Pushed Commit SHA:** `08a668a9387fe7f881edb2c1d5d86ed713260aa9`
- **Hard-rule checks:** `main` not modified directly; not merged; `src/gui.py` untouched; zero `.cdb`, `.sig`, `.sqlite`, `.db`, or `.unity3d` binaries committed.

```text
 CDB_PHASE_B_STATUS.md        |   17 +-
 IMPLEMENTATION_STATUS.md     |    7 +-
 LEDGER.md                    |    2 +-
 README.md                    |    2 +-
 ROADMAP.md                   |   10 +-
 docs/ledger/MASTER_DB.md     |   24 +
 src/__init__.py              |    2 +-
 src/cdb_anchor_map.py        | 1262 ++++++++++++++++++++++++++++++++++++++++++
 src/cli.py                   |  121 +++-
 src/translation_export.py    |    6 +-
 tests/test_cdb_anchor_map.py |  765 +++++++++++++++++++++++++
 11 files changed, 2186 insertions(+), 32 deletions(-)
```

---

## 2. Zero Copyrighted Dialogue Confirmation & CLI Syntax

- **Zero raw Japanese game dialogue strings in `src/cdb_anchor_map.py`:** Confirmed both by design (`DEFAULT_ANCHOR_SPECS` stores only integer keys and `sha256(f"{key_int}|{text_val}".encode("utf-8")).hexdigest()` digests) and by `test_default_anchor_specs_contain_zero_japanese_dialogue` regex scan (`[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff66-\uff9d]`) over `src/cdb_anchor_map.py`.
- **Read-only SQLite access:** `src/cdb_anchor_map.py` opens decoded SQLite strictly via `file:<uri>?mode=ro&immutable=1` + `PRAGMA query_only = ON` with a bounded `set_progress_handler`.
- **Twin-pair deduplication:** Detects both `v1_<hash>` twin copies, verifies row counts agree (emits a warning if twins diverge), and deterministically selects `sorted(matched)[0]` as canonical.
- **CSV/TSV formula hardening:** Reuses `spreadsheet_safe_cell` in `src/translation_export.py`.

### User CLI Command Syntax

```bash
# 1. From V3 0003.cdb with 472-byte VFS certificate + full manifest identity (exit 0 when complete):
python kyouka_asset_explorer.py --export-cdb-text path/to/masterdata_master_0003.cdb --export-dir out_text --export-format csv --cdb-cert cert.bin --expected-size N --expected-md5 HEX --expected-sha256 HEX

# 2. From V3 0003.cdb without RSA certificate, preserving partial outcome (exit 2):
python kyouka_asset_explorer.py --export-cdb-text path/to/masterdata_master_0003.cdb --export-dir out_text --export-format all --cdb-skip-signature

# 3. Subset of categories + optional retained decoded SQLite (--cdb-output):
python kyouka_asset_explorer.py --export-cdb-text path/to/masterdata_master_0003.cdb --export-dir out_text --export-format tsv --export-categories homescreen,skill --cdb-tally tally.bin --cdb-output decoded.sqlite

# 4. Directly from an already-decoded obfuscated .sqlite file (exit 0):
python kyouka_asset_explorer.py --export-cdb-text path/to/decoded_0003.sqlite --export-dir out_text --export-format json
```

Supported flags:
- `--export-cdb-text PATH` (V3 `.cdb` or decoded obfuscated `.sqlite`)
- `--export-dir PATH` (destination for `<category>.{csv,tsv,json}` and `cdb_text_export_provenance.json`)
- `--export-format {csv,tsv,json,all}` (default: `csv`)
- `--export-categories LIST` (comma-separated subset of `homescreen,guildhouse,skill,monster`; default: all 4)
- Reuses `--cdb-cert`, `--cdb-tally`, `--cdb-skip-signature`, `--cdb-output`, `--cdb-overwrite`, `--expected-size`, `--expected-md5`, `--expected-sha256`, `--expected-output-sha256`, `--report-json` / `--report` (exit codes: `0` complete, `1` failed, `2` partial, `3` unsupported).

---

## 3. Dual Local Validation & Real `0003.cdb` Extraction Results

### Mode A — Public CI Simulation (empty `KYOUKA_STORY_SAMPLE_DIR` & `KYOUKA_CDB_SAMPLE_DIR`)
- `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`: **exit 0**
- `python -m unittest discover -s tests -v`: **Ran 569 tests in 62.139s — `OK (skipped=24)`** (0 failures, 0 errors)

### Mode B — Real External Samples (`D:\Kyouka-Reference\sample`)
- `python -m unittest tests.test_cdb_anchor_map tests.test_coneshell_v3 tests.test_parser_lab tests.test_story_sample_acceptance -v`: **Ran 95 tests in 117.752s — `OK (skipped=2)`** (only Windows POSIX-unavailable `mkfifo`/`symlink` tests skipped; all real-sample CDB, sig, Story, and movie subtitle acceptance tests passed).

### Real `masterdata_master_0003.cdb` Exported Counts & Provenance (`skip_signature=True`, exit `2` / `partial`)
- **Decoded SQLite SHA-256:** `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d` (`2,024` `v1_*` tables; `2` twin copies detected for all 7 logical tables including `unit_data`)
- **Exported Counts by Category & Table:**
  - `homescreen`: **4,659** table rows -> **4,659** exported entries (`unit_comments`: `4,659` rows, `description`: `4,659`)
  - `guildhouse`: **9,373** table rows -> **9,373** exported entries (`room_unit_comments`: `9,373` rows, `description`: `9,373`)
  - `skill`: **33,117** table rows -> **19,203** exported entries
    - `skill_data`: **8,192** rows (`name`: `2,886`, `description`: `2,935` -> `5,821` non-empty entries)
    - `skill_action`: **24,925** rows (`level_up_disp`: `4,968`, `description`: `8,414` -> `13,382` non-empty entries)
  - `monster`: **2,743** table rows -> **4,928** exported entries
    - `unit_enemy_data`: **2,482** rows (`unit_name`: `2,482`, `comment`: `2,185` -> `4,667` non-empty entries)
    - `enemy_comment_override`: **261** rows (`comment`: `261` -> `261` entries)
  - **Totals:** `49,892` table rows -> `38,163` non-empty exported text entries
- **Raw `masterdata_master_0003.cdb` SHA-256 Preservation:**
  - Before & after acceptance test + CLI export: `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` (unchanged).
