# M4A Operational Report — Live Master Data CDB Acquisition (Stage A)

- **Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)
- **Date:** 2026-12-04
- **Role:** Implementer / Operator (for independent GPT reviewer audit & Lead Cornelia sign-off)
- **Scope:** Operational run against live JP Priconne CDN (`Stage A` merged via PR `#130`); **no source code changes**.

---

## 1. Step 0 — Sync & Stage A Verification

- **Branch / HEAD:** `main` at `9a5fa69` (`Merge pull request #130 from ImaterialC/fix/cdb-stage-a-raw-acquisition`), up to date with `origin/main`.
- **Application version (`src/__init__.py`):** `__version__ = "1.0.86"`.
- **Stage A components verified present:**
  - `src/files/cdb_file.py`
  - `src/cdb_provenance.py`
  - `PRESETS[0]` in `src/cli.py`: `"Master Data (CDB) — Raw CDN acquisition"` (`manifest_filter="assetmanifest"`, `assetbundle_filter=r"^masterdata_master_.*\.cdb(?:\.sig)?$"`, `cdn="a/"`, `target_family="cdb"`).
- **Dependencies:** `python -m pip install -r requirements.txt` succeeded on Python `3.12.10` (all requirements satisfied).
- **Configured app output directory (`kyouka_config.json`):** `D:\CDN` (`download_mode="skip"`, `enable_convert=true`).

---

## 2. Step 1 — CDN Reachability Probe (Gate Passed)

- **Host:** `PricoHost.JP` (`prd-priconne-redive.akamaized.net`)
- **DNS diagnostic (`socket.getaddrinfo(Config.host.value, 443)`):**
  - Succeeded: `['2001:4488:fc31::7662:5d08', '2001:4488:fc31::7662:5d0b', '23.205.70.201', '23.205.70.210']`
- **Live version detection (`version_finder.get_latest_version(Config.host)`):**
  - Returned active `TruthVersion`: **`10071800`**
- **Direct live CDN HTTP checks:**
  - `HEAD https://prd-priconne-redive.akamaized.net/dl/Resources/10071800/Jpn/AssetBundles/Windows/manifest/manifest_assetmanifest` -> `HTTP 200`
  - `GET` of `manifest_assetmanifest` (`4,446` bytes, MD5 `579ebaaef8fbfaea6b02ec67b8c47b2c`) and `masterdata_assetmanifest` (`284` bytes, MD5 `e72461b55f5b20d0d039cbfcb57a5a90`) matched the local manifest files under `D:\CDN\manifests\10071800\` byte-for-byte.

---

## 3. Step 2 — Live Preview of CDB Targets (`preview_targets`)

Executed `Dataminer.preview_targets(...)` using `PRESETS[0]` (`manifest_filter="assetmanifest"`, `assetbundle_filter=r"^masterdata_master_.*\.cdb(?:\.sig)?$"`, `cdn_path_filter="a/"`, `version=10071800`, `output_dir=D:\CDN`):

- **Matched manifests:** 47 `*assetmanifest` files; CDB rows appeared exclusively in **`masterdata_assetmanifest`** (listed in `manifest_assetmanifest` line 31 as `manifest/masterdata_assetmanifest,e72461b55f5b20d0d039cbfcb57a5a90,fbb4e831910c5b23,every,284,`).
- **Live `masterdata_assetmanifest` raw rows (3 rows total):**
  ```text
  a/masterdata_master_0003.cdb,94cbee8de322e37c14764107de642741,d2bfbf1836a4f5bb,every,30506739,
  a/masterdata_master_0004.cdb,e765d259971a0a11e0a21588a90b2c2c,4c9166bd3ce53d0e,every,112844800,
  a/masterdata_master_0004.cdb.sig,d6846173542abd47ac4d50be88b6d9de,9b3db2c03eff28d1,every,256,
  ```
- **Preview counts:** `cdb_files = 3`, `bundles = 0`, `sounds = 0`, `movies = 0`.

| Target Name | Manifest Name | Raw CDN Path | Expected Size (bytes) | Field-2 Content MD5 | Field-3 Pool Token |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `masterdata_master_0003.cdb` | `masterdata_assetmanifest` | `a/masterdata_master_0003.cdb` | 30,506,739 | `94cbee8de322e37c14764107de642741` | `d2bfbf1836a4f5bb` |
| `masterdata_master_0004.cdb` | `masterdata_assetmanifest` | `a/masterdata_master_0004.cdb` | 112,844,800 | `e765d259971a0a11e0a21588a90b2c2c` | `4c9166bd3ce53d0e` |
| `masterdata_master_0004.cdb.sig` | `masterdata_assetmanifest` | `a/masterdata_master_0004.cdb.sig` | 256 | `d6846173542abd47ac4d50be88b6d9de` | `9b3db2c03eff28d1` |

---

## 4. Step 3 — Pinned-Row Conflict (F4) Resolution

Compared the two prior research candidates for JP `10071800` `masterdata_master_0003.cdb` against the live CDN manifest row:

- **Candidate A:** `30,409,188` bytes / MD5 `70030f0182609d42e5ed6981a2003c7c` / pool `09a0933e0a0055cd`
- **Candidate B:** `30,506,739` bytes / MD5 `94cbee8de322e37c14764107de642741` / pool `d2bfbf1836a4f5bb`
- **Live CDN row (`Jpn/AssetBundles/Windows/manifest/masterdata_assetmanifest`):**
  `30,506,739` bytes / MD5 `94cbee8de322e37c14764107de642741` / pool `d2bfbf1836a4f5bb`

**F4 Verdict:** The live JP **Windows** manifest (`ManifestType.ASSET = dl/Resources/%s/Jpn/AssetBundles/Windows/manifest/%s`) for `TruthVersion = 10071800` matches **Candidate B** identically across size, field-2 content MD5, and field-3 pool token. (Kyouka only queries the Windows manifest endpoint, not iOS.)

---

## 5. Step 4 & Step 5 — Acquisition, Provenance, and Independent SHA-256 Verification

### Acquisition Execution
- Executed `Dataminer.datamine(..., preview=prev)` with `RuntimeSettings.load()` (`output_dir=D:\CDN`, `version=10071800`, `download_mode="skip"`).
- Prior to `preview_targets`, the three raw targets had already been downloaded cleanly into `D:\CDN\a\` at `2026-12-04T12:10:22Z–12:10:42Z` (recorded in the first provenance report below); our `dm.datamine(..., preview=prev)` run at `2026-12-04T12:11:57Z` ran `SKIP` verification (exact byte size + field-2 content MD5 check) across all 3 CDB targets (`total_targets=3, downloaded=0, skipped=3, failed_downloads=0, converted=0, failed_converts=0`) and emitted the second provenance JSON with `integrity_status="verified"` for every file.

### Provenance JSON Report Paths
1. **Download provenance report (`download_status="downloaded"`):**
   `D:\CDN\reports\cdb-acquisition\cdb-acquisition-20261204T121042711325Z-cfa1e204.json`
2. **Operator `datamine` verification provenance report (`download_status="skipped"`):**
   `D:\CDN\reports\cdb-acquisition\cdb-acquisition-20261204T121157707989Z-f183c4f0.json`

### Per-File Provenance & Independent SHA-256 Table

All local files sit under `D:\CDN\a\` (`TruthVersion`: `10071800`, `platform`: `JP` / `Windows` manifest path, `cdn_host`: `prd-priconne-redive.akamaized.net`, `manifest_name`: `masterdata_assetmanifest`).

| File | Raw CDN Path | Pool Token | Expected Size | Field-2 Content MD5 | Actual Local Size | Actual Local MD5 | Actual Local SHA-256 | Download UTC / Verify UTC | Integrity Status |
| :--- | :--- | :--- | ---: | :--- | ---: | :--- | :--- | :--- | :--- |
| `masterdata_master_0003.cdb` | `a/masterdata_master_0003.cdb` | `d2bfbf1836a4f5bb` | 30,506,739 | `94cbee8de322e37c14764107de642741` | 30,506,739 | `94cbee8de322e37c14764107de642741` | `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` | `2026-12-04T12:10:23+00:00` / `2026-12-04T12:11:57+00:00` | `verified` |
| `masterdata_master_0004.cdb` | `a/masterdata_master_0004.cdb` | `4c9166bd3ce53d0e` | 112,844,800 | `e765d259971a0a11e0a21588a90b2c2c` | 112,844,800 | `e765d259971a0a11e0a21588a90b2c2c` | `7411135dc23b90f6a5edf45c7678360ddc6c89b354aec4978480e2db6f0bd1b0` | `2026-12-04T12:10:42+00:00` / `2026-12-04T12:11:57+00:00` | `verified` |
| `masterdata_master_0004.cdb.sig` | `a/masterdata_master_0004.cdb.sig` | `9b3db2c03eff28d1` | 256 | `d6846173542abd47ac4d50be88b6d9de` | 256 | `d6846173542abd47ac4d50be88b6d9de` | `2830bebdcac6fcef426979c6b0a82d229fc4cb835cd7bca790420f9deb684e60` | `2026-12-04T12:10:22+00:00` / `2026-12-04T12:11:57+00:00` | `verified` |

### Independent SHA-256 Cross-Check
- Verified independently after acquisition via both Python (`hashlib.sha256` / `hashlib.md5`) and PowerShell (`Get-FileHash -Algorithm SHA256`):
  - `D:\CDN\a\masterdata_master_0003.cdb` -> `6D93BF48B4C8EF28BFF14045C92FC056F99F786DF27D6AE3D39C80F938B2A473` (exact match)
  - `D:\CDN\a\masterdata_master_0004.cdb` -> `7411135DC23B90F6A5EDF45C7678360DDC6C89B354AEC4978480E2DB6F0BD1B0` (exact match)
  - `D:\CDN\a\masterdata_master_0004.cdb.sig` -> `2830BEBDCAC6FCEF426979C6B0A82D229FC4CB835CD7BCA790420F9DEB684E60` (exact match)

### `0004` and `.sig` Acquisition Status
- **Both `masterdata_master_0004.cdb` and `masterdata_master_0004.cdb.sig` were explicitly acquired and integrity-verified** alongside `masterdata_master_0003.cdb`, with their exact manifest identities (`4c9166bd3ce53d0e` / `112,844,800` B / MD5 `e765d259971a0a11e0a21588a90b2c2c`, and `9b3db2c03eff28d1` / `256` B / MD5 `d6846173542abd47ac4d50be88b6d9de`). Both remain completely opaque raw bytes.

---

## 6. Findings & Guardrails Confirmation

- **Tool errors / defects:** None encountered during version detection, preview, acquisition, or provenance report generation. (`git status -s` in `D:\Kyouka-Asset-Explorer-Beta` shows only the runtime queue lockfile `?? .failed_tasks.json.lock` created beside `failed_tasks.json`; zero tracked files modified.)
- **Guardrails confirmed:**
  - Read-only raw CDN acquisition only; raw bytes preserved unchanged.
  - No decryption, no CDB reader, no SQLite extraction, no signature verification/generation, no writer/repack.
  - No `.cdb` or `.sig` routing through `UnityPy` (`converted=0`, `failed_converts=0`).
  - No source code edits, no version bump, no PR opened, no mirror/SQL export substituted.
