## Response:
gpt-6-t-mini

Saya akan audit struktur dan entry point kedua repository, menelusuri alur download/extract/convert serta integrasi database yang sudah ada, lalu menyusun proposal arsitektur berbahasa Inggris dalam satu blok Markdown agar bisa langsung dibandingkan oleh agent dan AI lain. Saya akan membedakan temuan yang benar-benar terlihat di repo dari rekomendasi desain yang masih perlu divalidasi.

Temuan teknis sementara: downloader Kyouka saat ini mengindeks CSV manifest (atau mencoba bridge ke `NewDataMiner`\), lalu mencari nama aset dengan substring. Sebaliknya, PAE memakai manifest versioned dan filter regex bertingkat (`manifest → asset bundle → file di dalam bundle`\) serta melakukan extract ketika dipanggil. Ini menjelaskan mengapa pengalaman “pilih folder CDN” belum benar-benar tersedia sebagai satu workflow terpadu. Saya sedang memeriksa format manifest, perilaku converter tiap tipe aset, dan cara database Kyouka menghubungkan ID/nama cerita ke aset CDN.

# Kyouka Asset Explorer - Independent Technical Proposal

**Review scope\:** Kyouka Asset Explorer, PAE (Priconne Asset Extractor), and the proposed unified datamine workflow.

(GitHub repositories accessible) (Architecture review in progress)

Saya sudah memeriksa README dan struktur repository keduanya. Ada satu kesimpulan awal yang penting: **Kyouka sebaiknya dikembangkan menjadi aplikasi utama yang menyatukan kemampuan datamine PAE dan fitur analisis/localization Kyouka, bukan sekadar menambahkan menu baru ke program lama.**

Kyouka sudah memiliki fondasi CDN bridge, database explorer, glossary, story codec, dan ekspor data. PAE memiliki implementasi downloader, manifest/datamine, serta berbagai extractor dan converter. Jadi, menggabungkan keduanya secara langsung tanpa pemisahan tanggung jawab justru berisiko mempertahankan redundansi yang ingin Anda hilangkan.

Referensi yang diperiksa\:

- [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/priconne-asset-extractor?utm_source=chatgpt.com)

## 1\. Hasil audit repository

### A. Kondisi Kyouka sekarang

Repository aktif memiliki fondasi berikut\:

| Komponen | Kondisi sekarang | Keputusan |
|--------|--------|--------|
| `db_explorer.py` | SQLite discovery, global text search, CSV/JSON export, DB reinjection | Pertahankan dan kembangkan |
| `cdn_bridge.py` | CSV manifest, pencarian nama aset, download MD5-verified | Rebuild agar memakai manifest versioned |
| `glossary.py` | Decoder codename dan ID | Pertahankan, perluas |
| `story_codec.py` | ADV story dan subtitle extraction/repacking | Pertahankan sebagai codec utama |
| `bepinex_guard.py` | Pemeriksaan duplikasi aset | Jadikan fitur opsional |
| Main CLI | Interactive terminal menu dan CLI commands | Ganti dengan desktop GUI |

**Masalah terbesar Kyouka saat ini\:**

1. CDN bridge mencari aset berdasarkan keyword, belum menyediakan browser katalog CDN berbentuk folder tree.
2. Manifest CSV dapat dimuat dari luar, tetapi belum ada pengelolaan snapshot versi CDN yang lengkap.
3. Integrasi ke PAE tidak terlihat pada implementasi aktif yang saya periksa. Kyouka memiliki downloader sendiri dan optional bridge ke `NewDataMiner`, bukan pemakaian langsung `Dataminer` milik PAE.
4. Auto-extraction Kyouka saat ini berorientasi pada story dan subtitle `.unity3d`, belum menjadi general-purpose Unity asset extractor seperti PAE.
5. Belum ada database version manager yang membandingkan versi lokal dengan database terbaru.
6. Belum ada delta inventory yang persisten antarpembaruan.

Referensi implementasi\:

- [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/Kyouka-Asset-Explorer.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/modules/db_explorer.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/modules/cdn_bridge.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/modules/story_codec.py?utm_source=chatgpt.com)

### B. Kondisi PAE sekarang

PAE memiliki mekanisme yang justru penting untuk menjadi fondasi downloader Kyouka.

PAE memiliki tiga kelompok manifest\:

| Manifest | Isi |
|--------|--------|
| Asset manifest | Daftar manifest AssetBundle |
| Sound manifest | Daftar file audio |
| Movie manifest | Daftar file video |

Untuk AssetBundle, prosesnya bertingkat\:

```text
Asset Manifest
    |
    +-- Asset Bundle Manifest
            |
            +-- AssetBundle (.unity3d)
                    |
                    +-- Texture2D
                    +-- Sprite
                    +-- TextAsset
```

PAE menggunakan `UnityPy` untuk membaca isi AssetBundle. Dari situ PAE dapat mengekstrak Texture2D, Sprite, dan TextAsset.

PAE juga mempunyai version resolver yang mencoba menemukan versi terbaru manifest melalui CDN, dengan fallback ke sumber versi eksternal.

Ini jauh lebih baik daripada hanya mengandalkan daftar CSV statis.

Namun, PAE memiliki beberapa kelemahan yang harus diperbaiki\:

- Filter manifest, bundle, dan file masih berbasis regex yang mengharuskan pengguna memahami nama internal.
- Download dan extraction terikat dalam satu proses `datamine()`\.
- Tidak mempunyai GUI maupun visual asset browser.
- Pengecekan file lokal utamanya berdasarkan ukuran, bukan verifikasi MD5.
- Movie dan audio converter dijalankan melalui perintah eksternal yang perlu direfaktor menjadi proses yang lebih aman dan mudah diawasi.
- Tidak memiliki database delta inventory yang terintegrasi dengan database localization Kyouka.

Referensi\:

- [github.com](https://github.com/ImaterialC/priconne-asset-extractor/blob/main/src/dataminer.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/priconne-asset-extractor/blob/main/src/version_finder.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/priconne-asset-extractor/blob/main/src/files/bundle_file.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/priconne-asset-extractor/blob/main/src/files/movie_file.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/priconne-asset-extractor/blob/main/src/files/sound_file.py?utm_source=chatgpt.com)

### C. Temuan redundansi

Kyouka sudah menyimpan dua direktori legacy\:

- `OLD/` berisi program lama untuk membaca database.
- `OLD2/` berisi beberapa workflow `.bat`, ADV script, ADV verification, asset registry, dan implementasi workflow lama.

Sebagian fungsinya sudah digantikan oleh modul Kyouka aktif. Akan tetapi, `OLD2/asset_registry.py` memiliki beberapa konsep menarik seperti identifikasi aset, collision detection, dan strategi penamaan untuk BepInEx.

Rekomendasi saya bukan langsung menghapus kedua direktori. Simpan seluruh sumber legacy melalui Git tag atau arsip terpisah, kemudian keluarkan implementasi yang sudah tidak dipakai dari source tree aktif.

Ada satu masalah housekeeping tambahan: root repository masih menampilkan `master.db-shm` dan `master.db-wal`\. Kedua file ini merupakan SQLite sidecar files dan seharusnya tidak menjadi bagian dari source repository. Aturan `.gitignore` yang sekarang juga belum secara eksplisit mengecualikan pola `*-shm` dan `*-wal`\.

---

## 2\. Rekomendasi desain utama

# Desktop Application

(Recommended)

Saya merekomendasikan window-based application dengan **PySide6 (Qt)**, bukan mempertahankan terminal menu.

Alasannya adalah kebutuhan utama Anda merupakan eksplorasi katalog aset bertingkat, seleksi banyak folder, preview, dan pengelolaan antrean download.

[![MediaPlace](https://images.openai.com/static-rsc-4/1R23vaVp7nbuGU_f9wXVgBi9xVQq3tXfL9Tv_xly6mFK3LaNXdgjvrtNQfC_jKEzxWKJjfRvFUhmuP9Y3MdQgan1LCNb19_qNjGO97N8Lb16kD_aE7YPFvSmeguzgYz76LLOQDZu5e55q1Pjl00LNO64QKLTGJOxVu2kBAXWUuoZP-ZYQfNCG9ioAIbUY7JX?purpose=fullsize)](https://mediaplace.io/)

Konsep layout yang saya sarankan\:

**Kyouka Asset Explorer**

(DB: Connected) (CDN: Version detected) (Delta: Available)

Search assets, paths, story IDs, codenames...

---

**Asset Catalog**

▼ AssetBundles

▼ Story

▼ Event Story

□ hatsune\_...

□ shiori\_...

▼ Textures

□ still

□ background

▼ UI

□ prefab

▼ Movie

□ USM

---

**Asset List**

Name / Type / Size / Status

storydata\_1058001

(Downloaded)

storydata\_1058002

(New)

still\_105801

(Not downloaded)

---

**Download Operations**

(Download Only) (Extract) (Convert)

Progress · Queue · Logs · Cancel

*Ini wireframe konseptual, bukan screenshot aplikasi yang sudah dibuat.*

Hal terpenting adalah tree tersebut harus menjadi **virtual CDN browser**, bukan sekadar menampilkan isi folder lokal Windows.

Manifest CDN menjadi sumber struktur utama. Database dan glossary menambahkan keterangan yang dapat dipahami manusia.

Ada satu hal yang perlu diluruskan: tidak semua folder CDN mempunyai penjelasan di `master.db`\. Database memberikan konteks untuk sebagian ID dan konten, sedangkan glossary memberikan interpretasi untuk codename tertentu. Untuk nama yang belum dikenal, aplikasi harus menampilkannya sebagai `Unknown / Unclassified`, bukan mengarang arti folder.

## 3\. Keputusan desain: pemisahan Extract dan Convert

Saya ingin menekankan bagian ini karena berpengaruh terhadap seluruh arsitektur.

Kita harus memiliki tiga proses berbeda\:

| Mode | Hasil |
|--------|--------|
| Download Only | Menyimpan file asli dari CDN tanpa memprosesnya |
| Download + Extract | Mengunduh lalu membuka isi container dan mengekspor komponen aset |
| Download + Extract + Convert | Mengunduh, mengekstrak, lalu mengubah format khusus menjadi format yang dapat dibaca atau diedit |

Selain itu, pengguna harus dapat menjalankan Extract atau Convert terhadap file yang sudah ada tanpa download ulang.

Contoh implementasinya\:

**Example: Story Asset**

`storydata_storydata_1058001.unity3d`

Original CDN AssetBundle - always preserved

**Extract**

Unpack Unity TextAsset

`storydata.bytes`

**Convert**

Kyouka Story Codec

`storydata.txt`

Editable, structured, lossless translation format

Contoh lainnya\:

| Original | Extract | Convert |
|--------|--------|--------|
| `.unity3d` texture bundle | `.png` | Not normally needed |
| `.unity3d` TextAsset | Raw `.bytes` | `.txt` / `.json` |
| `.usm` | Original `.usm` | `.mp4` |
| `.awb` | Original `.awb` | `.wav` |
| `.acb` | Original `.acb` | Optional audio extraction |

Untuk texture, proses membaca Unity Texture2D dan menyimpannya sebagai PNG termasuk tahap extraction. Kita tidak perlu membuat tahap convert tambahan jika tidak diperlukan.

**Prinsip penting\:** file original tidak pernah ditimpa oleh extraction atau conversion.

---

## 4\. Draft proposal untuk dikomunikasikan kepada AI lain

Berikut dokumen proposal yang dapat Anda salin langsung ke agent lain. Saya sengaja menggunakan bahasa Inggris seluruhnya agar setiap AI memiliki spesifikasi yang sama dan tidak terjadi perbedaan interpretasi.

(Ready for independent review)

```markdown

# KYOUKA ASSET EXPLORER
# UNIFIED DATAMINE ARCHITECTURE PROPOSAL

**Proposal ID:** KAE-UNIFY-001  
**Version:** 0.1 - Initial Architecture Draft  
**Date:** 2026-11-30  
**Status:** PENDING INDEPENDENT AI REVIEW  
**Target:** Princess Connect! Re:Dive - Japanese Server (JP)

---

# 1. PROJECT VISION

Kyouka Asset Explorer is intended to become a unified desktop
application for Princess Connect! Re:Dive asset datamining.

Its primary purpose is to help localization and translation
teams discover, identify, download, extract, inspect, and
organize game assets without manually modifying Python code.

The application must prioritize:

1. Text and localization-related assets.
2. Textures and illustrations.
3. Database-backed asset discovery and identification.
4. Incremental CDN updates and asset change detection.
5. Optional movie downloading and conversion.

The application should combine the useful capabilities of:

- Kyouka Asset Explorer
- Priconne Asset Extractor (PAE)

The result must be a unified application, not two separate
programs connected through redundant workflows.

# 2. CORE DESIGN PRINCIPLES

## 2.1 User-Driven Asset Selection

Users must be able to browse the available CDN asset catalog
through a graphical folder-tree interface.

Downloading an asset must NOT require:

- Editing Python scripts.
- Writing regular expressions.
- Knowing Cygames internal naming conventions.
- Manually guessing asset filenames.

Users should be able to select one or multiple folders,
individual files, or entire asset categories.

## 2.2 Separation of Responsibilities

The following operations must be independent:

- Discover
- Download
- Verify
- Extract
- Convert
- Index
- Preview
- Export

A user must be able to download an asset without extracting
or converting it.

Existing downloaded assets must be processable without
downloading them again.

## 2.3 Preserve Original Assets

Never overwrite original CDN files with extracted,
converted, or translated output.

All processing must preserve the original downloaded files.

## 2.4 Database-Driven Discovery

The database must provide human-readable information wherever
a reliable relationship exists.

The application must not invent descriptions for unknown
developer codenames or asset names.

Unknown entries must remain searchable and selectable.

## 2.5 English-Only Development Interface

All application UI text, buttons, labels, notifications,
tooltips, logs, error messages, source-code comments,
and docstrings must be written in English.

---

# 3. REPOSITORY AUDIT AND REUSE STRATEGY

## 3.1 Kyouka Asset Explorer

Existing components worth preserving:

| Component | Proposed Action |
|---|---|
| db_explorer.py | Preserve and improve |
| glossary.py | Preserve and expand |
| story_codec.py | Preserve as the primary ADV codec |
| cdn_bridge.py | Refactor and replace its manifest workflow |
| bepinex_guard.py | Optional integration |
| CLI interface | Replace with desktop GUI |

The existing SQLite discovery, category classification,
full-text search, and translation export functionality
should not be discarded without technical justification.

The lossless ADV story codec must be protected against
unverified replacements.

## 3.2 Priconne Asset Extractor

Reusable capabilities:

- JP CDN manifest resolution.
- Version discovery.
- AssetBundle manifest parsing.
- Sound manifest parsing.
- Movie manifest parsing.
- UnityPy AssetBundle inspection.
- Texture2D and Sprite extraction.
- TextAsset extraction.
- Optional USM and audio conversion.
- Existing Spine/CYSP reconstruction experiments.

The existing regex-driven Dataminer API must be separated
from the new user interface.

Its extraction and downloading responsibilities must become
independent services.

## 3.3 Legacy Code

Existing OLD and OLD2 directories must be preserved in an
archive or a dedicated Git tag/branch before cleanup.

Legacy programs must not remain part of the active runtime
unless an independently verified feature is required.

---

# 4. PROPOSED DESKTOP INTERFACE

Recommended framework: Python + PySide6 (Qt).

The interface should use a three-panel asset explorer.

## 4.1 Main Window

### Top Toolbar

- Database Status
- Database Version
- CDN Server Version
- Check for Updates
- Search
- Refresh Asset Catalog

### Left Panel: Asset Tree

A virtual directory tree built from CDN manifests.

Suggested organization:

Asset Catalog
|
+-- AssetBundles
|   |
|   +-- Story
|   |   +-- Main Story
|   |   +-- Character Story
|   |   +-- Event Story
|   |   +-- Side Story
|   |   +-- Guild Story
|   |
|   +-- Textures
|   |   +-- Backgrounds
|   |   +-- Illustrations
|   |   +-- Characters
|   |
|   +-- UI
|   +-- Prefabs
|   +-- Spine
|   +-- Other
|
+-- Movie
|   +-- Cutscenes
|   +-- Character Movies
|
+-- Sound
|   +-- Voice
|   +-- BGM
|   +-- Sound Effects
|
+-- New & Updated
|
+-- Database Linked Assets

Categories shown above are logical examples.
Actual classifications must be based on verified manifest
paths, database relationships, and known metadata.

### Center Panel: Asset List

Each entry should display:

- Asset Name
- Logical CDN Path
- Asset Type
- File Extension
- File Size
- Database Description
- CDN Version
- Download Status
- Extraction Status
- Conversion Status
- Update Status

Supported filters:

- Text
- Texture
- Movie
- Sound
- Downloaded
- Not Downloaded
- Extracted
- Not Extracted
- Converted
- Not Converted
- New
- Modified
- Database Linked
- Unknown

### Right Panel: Asset Information

Show:

- Original filename
- Complete CDN path
- MD5
- Size
- Asset type
- Developer codename explanation
- Related database records
- Story ID or Unit ID
- Local file location
- Download history
- Extraction and conversion information

Provide image or text preview when possible.

### Bottom Panel: Operation Queue

Show:

- Current operation
- Download progress
- Extraction progress
- Conversion progress
- Failed jobs
- Completed jobs
- Error information

Provide Pause and Cancel controls where supported.

---

# 5. CDN MANIFEST AND CATALOG SYSTEM

PAE's hierarchical manifest architecture should be adapted
as the primary source of CDN asset discovery.

Supported manifest groups:

1. AssetBundle
2. Sound
3. Movie

The catalog must understand the relationship between:

Asset Manifest
    |
    +-- AssetBundle Manifest
            |
            +-- AssetBundle
                    |
                    +-- Unity Objects

The catalog should retain:

- Logical asset path
- CDN pool
- MD5 hash
- File size
- Manifest version
- Asset category
- Associated Unity object metadata when available

The old Kyouka standalone CSV manifest importer may remain
as a compatibility/import feature.

It must not be the primary version-management mechanism.

## 5.1 Virtual Folder Tree

The application must generate a folder hierarchy from
manifest paths and verified metadata.

For AssetBundle contents, UnityPy may be required to
discover internal Texture2D, Sprite, and TextAsset objects.

The application should use lazy loading to avoid reading
all assets into memory simultaneously.

A folder should be browsable even if its human-readable
description is unknown.

---

# 6. DOWNLOAD AND PROCESSING PIPELINE

Download, extraction, and conversion must be separate
operations.

## 6.1 Download Only

Download the exact original CDN file.

Requirements:

- Preserve logical directory structure.
- Verify MD5 against the manifest.
- Use temporary files before finalizing downloads.
- Support retries and timeouts.
- Detect existing files.
- Avoid duplicate downloads when hashes match.
- Report failed downloads.

## 6.2 Extract Only

Open the downloaded container and extract supported
internal assets without running specialized converters.

Examples:

- Unity Texture2D -> PNG
- Unity Sprite -> PNG
- Unity TextAsset -> Raw bytes
- Unity asset metadata -> Indexed metadata

Keep the original AssetBundle.

## 6.3 Extract + Convert

Extract first, then execute format-specific converters.

Examples:

- Priconne ADV binary -> Kyouka lossless editable text
- Movie USM -> MP4
- Audio AWB -> WAV
- Movie subtitle data -> JSON

Use Kyouka's existing verified ADV codec as the initial
authoritative story translation codec.

Do not replace it with the PAE legacy story deserializer
without independent format verification.

## 6.4 Existing Local Files

Users must be able to:

- Extract existing downloads.
- Convert previously extracted data.
- Reprocess selected assets.
- Rebuild output indexes.

These actions must not require another CDN download.

---

# 7. DATABASE MANAGEMENT

Database source:

https://roboninon.win/db/download

The database manager must operate independently from CDN
version management.

## 7.1 Database Version Checker

Provide:

- Check Current Version
- Check Latest Version
- Download Latest Database
- Compare Local and Remote
- Update Database
- View Database Information

Determine the provider's actual version mechanism before
implementing it.

Prefer provider-reported version information.

When unavailable, retain alternative identifiers:

- ETag
- Last-Modified
- SHA-256
- File size
- SQLite PRAGMA user_version
- Schema fingerprint

Do not confuse a database version with a CDN manifest version.

## 7.2 Safe Update Process

1. Check the remote database information.
2. Compare remote and local metadata.
3. Notify the user when an update is available.
4. Download to a temporary location.
5. Verify the downloaded file.
6. Validate that it is a readable SQLite database.
7. Run PRAGMA integrity_check or quick_check.
8. Inspect its schema.
9. Preserve the previous database as a backup.
10. Replace the active database atomically.
11. Update the local database inventory.

Never overwrite a working database with an incomplete
or invalid download.

The original master.db must be opened read-only by
localization and discovery services.

## 7.3 Database Delta

Compare database snapshots using:

- Table names
- Primary keys
- Text columns
- Record identifiers
- Content hashes

Identify:

- New records
- Modified records
- Removed records
- New text
- Changed text

New story records should be linked to their corresponding
CDN story assets whenever a verified relationship exists.

---

# 8. DELTA UPDATE SYSTEM

This is one of the highest-priority features.

The application must retain historical CDN manifest
snapshots.

Example:

Previous CDN Version: V1
Current CDN Version: V2

Compare the asset inventories.

Classification:

| Change Type | Meaning |
|---|---|
| ADDED | Asset did not exist in V1 |
| MODIFIED | Existing asset has a different hash |
| REMOVED | Asset no longer exists in V2 |
| UNCHANGED | Asset identity and hash are unchanged |

The Delta Update screen must show:

- Total new assets
- Total modified assets
- Total removed assets
- Total unchanged assets
- Newly added folders
- Newly added files
- Assets related to new database records

Users should be able to select:

- Download All New
- Download All Modified
- Download Selected
- Ignore Selected
- View Removed Assets

Removed files should be reported, not downloaded.

## 8.1 Historical Inventory

Persist previous manifest snapshots.

The application must not rely solely on the current
local download directory to determine whether an asset
is new.

## 8.2 Unity Bundle Changes

When an AssetBundle changes, download and inspect that
bundle.

If an older internal object inventory exists, compare
the new objects against it.

This provides an optional deeper level of change detection
inside modified AssetBundles.

Only changed bundles should require this deeper scan.

The application should not needlessly scan the entire CDN
again to identify new objects.

---

# 9. DATABASE AND CDN METADATA RELATIONSHIP

The database and CDN inventory are independent sources.

Kyouka should enrich CDN entries using available
database records and the developer glossary.

Examples:

storydata_1058001
    |
    +-- Story ID: 1058001
    +-- Type: Character Bond Story
    +-- Character: Resolved from database if available
    +-- Story Title: Resolved from database if available

Likewise:

room_*
    -> Guildhouse

hatsune_*
    -> Event Story

shiori_*
    -> Side Story

spine_*
    -> Spine Animation

All automatic descriptions must retain their source.

Suggested metadata provenance:

- DATABASE
- GLOSSARY
- CDN_MANIFEST
- UNITY_METADATA
- USER_OVERRIDE
- UNKNOWN

Unknown descriptions must not be fabricated.

---

# 10. LOCAL STORAGE STRUCTURE

Suggested workspace:

Kyouka/
|
+-- databases/
|   +-- master.db
|
+-- cache/
|   +-- manifests/
|   |   +-- JP/
|   |       +-- version_XXXXXXXX/
|   |
|   +-- metadata/
|
+-- assets/
|   +-- raw/
|   |   +-- JP/
|   |
|   +-- extracted/
|   |   +-- JP/
|   |
|   +-- converted/
|       +-- JP/
|
+-- exports/
|   +-- database/
|   +-- translation/
|
+-- state/
|   +-- kyouka_state.sqlite3
|
+-- logs/
|
+-- config/
|
+-- Kyouka.exe

Actual CDN logical paths must be preserved beneath
the corresponding asset workspace.

The application state database is separate from master.db.

---

# 11. PROPOSED INTERNAL ARCHITECTURE

Use a modular architecture.

Suggested package structure:

src/
|
+-- app/
|   +-- main.py
|
+-- ui/
|   +-- main_window.py
|   +-- asset_tree.py
|   +-- asset_table.py
|   +-- preview_panel.py
|   +-- update_panel.py
|   +-- task_queue_panel.py
|
+-- core/
|   +-- models/
|   +-- interfaces/
|   +-- exceptions.py
|
+-- services/
|   |
|   +-- cdn/
|   |   +-- version_resolver.py
|   |   +-- manifest_parser.py
|   |   +-- catalog_service.py
|   |   +-- delta_engine.py
|   |   +-- downloader.py
|   |
|   +-- database/
|   |   +-- database_manager.py
|   |   +-- database_updater.py
|   |   +-- schema_inspector.py
|   |   +-- database_delta.py
|   |
|   +-- extraction/
|   |   +-- unity_extractor.py
|   |   +-- texture_extractor.py
|   |   +-- textasset_extractor.py
|   |
|   +-- conversion/
|   |   +-- story_converter.py
|   |   +-- subtitle_converter.py
|   |   +-- movie_converter.py
|   |   +-- audio_converter.py
|   |
|   +-- metadata/
|   |   +-- glossary.py
|   |   +-- asset_annotator.py
|   |
|   +-- persistence/
|   |   +-- state_store.py
|   |
|   +-- jobs/
|       +-- task_manager.py
|
+-- tests/
|
+-- config/

Each service should have a well-defined responsibility.

The UI must not directly implement CDN parsing,
SQLite queries, or conversion logic.

---

# 12. RELIABILITY AND SAFETY REQUIREMENTS

- Verify CDN downloads using manifest MD5.
- Use SHA-256 for local inventory fingerprints.
- Use atomic downloads and database updates.
- Preserve original files.
- Detect path collisions.
- Prevent path traversal from manifest filenames.
- Support configurable concurrency.
- Support retry, cancellation, and failure reporting.
- Avoid blocking the UI during long operations.
- Keep database access read-only wherever possible.
- Do not silently replace translated files.
- Record processing history.
- Make repeated operations idempotent.

---

# 13. IMPLEMENTATION PHASES

PHASE 0 - ARCHITECTURE AND BASELINE AUDIT

- Review both repositories.
- Identify reusable code.
- Identify legacy code.
- Establish tests for existing functionality.
- Archive legacy implementations.

PHASE 1 - UNIFIED CORE

- Implement normalized asset models.
- Implement PAE-compatible manifest parsers.
- Implement CDN version discovery.
- Implement a unified download service.
- Preserve checksum verification.

PHASE 2 - DATABASE INTEGRATION

- Implement master.db provider adapter.
- Implement version checking.
- Implement safe database updater.
- Implement schema inspection.
- Implement database-to-CDN mapping.

PHASE 3 - ASSET PROCESSING

- Separate download and extraction.
- Integrate generic UnityPy extraction.
- Preserve Kyouka ADV codec.
- Add optional movie and audio converters.
- Support existing local assets.

PHASE 4 - DELTA ENGINE

- Persist CDN manifest snapshots.
- Implement asset comparison.
- Implement new/modified/removed classifications.
- Implement selective delta downloads.
- Implement database delta.
- Implement optional deep bundle comparison.

PHASE 5 - DESKTOP GUI

- Build main window.
- Build virtual folder tree.
- Build asset information and preview panels.
- Build filtering and search.
- Build download and processing queue.
- Integrate database and CDN update controls.

PHASE 6 - TESTING AND RELEASE

- Verify extraction outputs.
- Verify lossless story round-tripping.
- Verify delta accuracy.
- Verify database update safety.
- Verify checksum failures.
- Verify path collision handling.
- Package the Windows application.

---

# 14. ACCEPTANCE CRITERIA

The project is not complete until all the following
requirements are satisfied.

[ ] No Python code editing is required to select assets.

[ ] The user can browse CDN assets in a hierarchical tree.

[ ] Folder and multi-file selection are supported.

[ ] Asset descriptions are provided where reliable metadata exists.

[ ] Unknown asset names remain accessible.

[ ] Raw downloading is independent from extraction.

[ ] Extraction is independent from specialized conversion.

[ ] Texture2D, Sprite, and relevant TextAsset objects can
    be extracted from Unity AssetBundles.

[ ] ADV story conversion preserves the original asset and
    supports verified lossless round-tripping.

[ ] Movie downloading is supported as an optional feature.

[ ] master.db version checking is available.

[ ] master.db can be updated without risking the previous copy.

[ ] CDN manifest versions are recorded.

[ ] CDN delta comparison correctly identifies new assets.

[ ] CDN delta comparison correctly identifies modified assets.

[ ] Unchanged assets are not unnecessarily downloaded again.

[ ] Database changes can be compared between snapshots.

[ ] All UI and code comments are written in English.

[ ] The application does not require multiple overlapping
    programs to perform its primary workflow.

---

# 15. OPEN TECHNICAL QUESTIONS FOR REVIEWERS

The following questions require independent investigation.

1. Is PAE's existing hierarchical manifest architecture
   suitable as the foundation for the unified CDN catalog?

2. What is the most reliable method to detect JP CDN
   manifest versions?

3. What is the actual version/update mechanism of
   https://roboninon.win/db/download?

4. How should master.db version identification work if
   the provider does not expose a formal version field?

5. What is the best approach to detect changes inside
   modified Unity AssetBundles?

6. Should all asset categories be exposed in a single tree,
   or should text, texture, movie, and sound have separate views?

7. Which parts of Kyouka and PAE should be preserved,
   refactored, rewritten, or archived?

8. Are there any format compatibility risks between
   Kyouka's story_codec and PAE's story_deserializer?

9. Is PySide6 the most maintainable GUI framework for
   this Windows-oriented application?

10. Are there any architectural problems that would make
    this proposal difficult to maintain?

---

# 16. REVIEW INSTRUCTIONS FOR OTHER AI AGENTS

This document is an architecture proposal, not an
authorization to immediately implement the software.

Review the actual source code of both repositories.

Do not assume that the proposal's technical assumptions
are correct without verification.

For each finding, classify it as:

- VERIFIED: Confirmed by source code or reproducible test.
- ASSUMPTION: Plausible but not independently verified.
- RECOMMENDATION: Proposed technical improvement.
- RISK: Potential failure or compatibility concern.
- OPEN QUESTION: Requires further investigation.

Each reviewer should provide:

1. An assessment of the current architecture.
2. A list of features worth preserving.
3. A list of redundant or obsolete implementations.
4. An alternative architecture, where appropriate.
5. A delta update implementation recommendation.
6. A database update and versioning recommendation.
7. A GUI recommendation.
8. Potential data-loss and compatibility risks.
9. A list of required tests.
10. An overall verdict:
    ACCEPT, ACCEPT WITH MODIFICATIONS, or REJECT.

Reviewers must distinguish verified facts from assumptions.

The final architecture will be decided by comparing
independent technical reviews.

No production implementation should begin before
the architecture review is consolidated.
```

---

## 5\. Keputusan yang saya rekomendasikan

Ada beberapa keputusan arsitektur yang menurut saya sebaiknya menjadi arah utama ketika AI lain memberikan tanggapan.

| Area | Rekomendasi saya |
|--------|--------|
| Application | Desktop GUI, PySide6 |
| CDN discovery | Adaptasi PAE manifest hierarchy |
| Asset management | Unified catalog and local inventory |
| Database | Dedicated database updater |
| Database access | SQLite read-only |
| Story extraction | Preserve Kyouka story codec |
| Texture extraction | UnityPy |
| Movie | Optional USM downloader/converter |
| Audio | Optional |
| Delta | Historical manifest snapshot comparison |
| Legacy | Archive, not immediate deletion |
| Download | MD5 verification |
| Local inventory | Separate SQLite state database |

**Ada tiga keputusan yang menurut saya paling penting untuk tidak salah sejak awal\:**

1. **Jangan membuat downloader dan extractor menjadi satu fungsi besar.** Ini adalah sumber redundansi yang harus dihilangkan.
2. **Jangan menjadikan database sebagai syarat untuk menampilkan semua CDN assets.** Database harus memperkaya katalog, bukan membatasi katalog.
3. **Jangan membuat Delta Update hanya berdasarkan file yang sudah ada di komputer.** Pembanding utamanya harus berupa snapshot manifest CDN yang tersimpan.

## 6\. Hal yang masih perlu diverifikasi

Ada dua batasan audit yang perlu Anda ketahui.

Pertama, saya mengaudit repository GitHub pada branch `main`, bukan filesystem lokal `D:\Kyouka-Asset-Explorer` dan `D:\priconne-asset-extractor`\. File lokal yang tidak di-commit belum termasuk pemeriksaan.

Kedua, endpoint [roboninon.win](https://roboninon.win/db/download?utm_source=chatgpt.com) belum berhasil saya akses dari lingkungan pemeriksaan ini. Karena itu saya belum bisa memastikan apakah endpoint tersebut menyediakan versi database eksplisit, HTTP metadata, redirect ke file, atau halaman indeks. Bagian tersebut harus menjadi investigasi khusus sebelum implementasi database updater.

Saya juga belum menjalankan pengujian runtime terhadap CDN JP maupun UnityPy; temuan tentang kemampuan format berasal dari implementasi source code, bukan hasil pengujian dengan aset game aktual.

## 7\. Rencana review lintas AI

Saya menyarankan urutan berikut\:

1. **Architecture Proposal v0.1**
   
   Draft di atas dikirimkan kepada Gemini, Qwen, dan AI reviewer independen lainnya.
2. **Independent Review**
   
   Masing-masing memeriksa source code dan proposal tanpa mengubah repository.
3. **Review Consolidation**
   
   Kita bandingkan rekomendasi yang berbeda, khususnya manifest, delta engine, database updater, serta extraction pipeline.
4. **Architecture v1.0**
   
   Menghasilkan satu keputusan arsitektur final yang disepakati dan siap diberikan kepada coding agent.
5. **Implementation**
   
   Baru setelah itu Antigravity atau coding agent mulai melakukan refactoring.

**Pendapat akhir saya\:** Saya mendukung rebuild arsitektur Kyouka, tetapi bukan membuang semua pekerjaan yang sudah ada. Kyouka harus menjadi satu aplikasi utama dengan satu catalog engine, satu download engine, satu processing pipeline, satu database manager, dan satu delta engine.

Dengan demikian, pengguna cukup membuka Kyouka, memilih folder atau aset yang diinginkan, menentukan apakah ingin download saja atau sekaligus extract dan convert, lalu membiarkan aplikasi menangani sisanya.

Belum ada perubahan yang saya lakukan terhadap repository. Proposal ini memang dimaksudkan untuk mendapatkan masukan independen terlebih dahulu.



---
Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)