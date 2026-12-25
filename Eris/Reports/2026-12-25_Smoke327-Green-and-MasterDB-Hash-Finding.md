# Verification Report — `smoke-327` 5/5 GREEN & `master_jp.db` Hash Rotation Finding

- **Date:** 2026-12-25
- **PR #7 (`fix/smoke-327-artifact-path`):** https://github.com/ImaterialC/Eris/pull/7 (`538cddc`)
- **`smoke-327` Run:** https://github.com/ImaterialC/Eris/actions/runs/51815769801 — **5/5 SUCCESS**
- **Pack CI Run (post-PR #6 merge on `main` @ `3c42e9e`):** https://github.com/ImaterialC/Eris/actions/runs/51815039567 — `Compiler Tests & C++ Contract Parity` **PASS**, `Build & Validate` **FAIL** (caught real hash rotation via fail-fast)

## 1. Real Stock `327` (`smoke-327`) — 5/5 GREEN

All 5 jobs in `Patcher CI` passed end-to-end on real stock `jp.co.cygames.princessconnectredive` `12.9.7` (`327`):
- Stock 327 multi-part `.z01/.z02/.zip` reassembled cleanly via Python streaming inflater (`SHA-256 = f3069e8c3c680cf7ba10b0c0e941182612677c343c7bb11ebabbc3d2e19b63cc`).
- Senbei unpacked `libil2cpp.so` & `libnative.so`, stripped `lib__1b40__.so`, injected `ErisApplication` (`classes5.dex`) + `liberis.so`, 16 KB aligned, and signed v2+v3.
- Passed `eris-patcher-cli verify-apk`, `zipalign -c -P 16 -v 4`, and `apksigner verify --verbose --min-sdk-version 24` on every split.
- **Uploaded Artifacts:**
  - `eris-priconne-327-patched-xapk` (`103,225,949` bytes, 3-day retention, expires `2026-12-28T16:40:29Z`)
  - `smoke-327-il2cpp-audit` (`il2cpp-symbol-audit.json`)
  - `eris-patcher-cli`, `senbei-bridge`, `liberis-arm64-v8a`

### `il2cpp-symbol-audit.json` (Real Unpacked Stock `327` `libil2cpp.so`)
```json
{
    "file": "libil2cpp.unpacked.so",
    "passed": true,
    "bootstrap_il2cpp_init_present": true,
    "required_resolved": 6,
    "required_total": 6,
    "optional_resolved": 21,
    "optional_total": 22,
    "total_resolved": 27,
    "total_checked": 28,
    "missing_required": [],
    "missing_optional": [
        "il2cpp_method_get_pointer"
    ],
    "total_exported_il2cpp_dynsyms": 241
}
```
*(Note: `il2cpp_method_get_pointer` is already handled by `Il2CppApi`'s built-in `*(void**)method` fallback in `runtime/src/il2cpp/il2cpp_api.cpp`.)*

## 2. Pack CI (`51815039567`) — Real `master_jp.db` Hash Rotation Confirmed

- `fetch_master_db()` downloaded the full `105,508,864`-byte SQLite 3 database from `media.githubusercontent.com` (`total_sqlite_tables=2025`, i.e., `2,024` `v1_*` twin tables + metadata).
- PR #6's fail-fast guard caught `hashed=0, plain=0` because Cygames rotated the `v1_<sha256>` table/column hashes relative to `compiler/data/master_queries.json` (and `runtime/src/il2cpp/master_tables.inl`).

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:** `.github/workflows/patcher-ci.yml` on PR #7 (`538cddc`): flattened `senbei-bridge` artifact staging (`dist/senbei-bridge/*`), upgraded remaining `setup-java@v4` to `v5`, replaced `zip -s 0` with deterministic Python streaming multi-part extraction.
- **Test Focus:** `smoke-327` (`51815769801`) 5/5 green; `eris-priconne-327-patched-xapk` ready for physical non-root Android sideload test.
- **Remaining Chores:**
  1. Merge PR #7 (`fix/smoke-327-artifact-path` -> `main`).
  2. Update `compiler/data/master_queries.json` (or generate `master_tables.json` overlay via anchor/hash mapping) so live `master_jp.db` extracts `master_tables > 0` in `Pack CI`.
  3. Proceed to Phase 3B (Android App `dev.imaterial.cornelia.eris`) & Phase 4 hardware test.
