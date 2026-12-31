## Response:
gpt-6-t-mini

Saya akan membaca seluruh materi review di `Kyouka-Reference`, lalu memperbarui arah desain berdasarkan dua koreksi penting: Kyouka bukan alat penerjemahan, dan pusat UI adalah penemuan serta pemahaman aset teks. Panel kanan akan saya perlakukan sebagai **context/metadata drawer**, bukan image preview; area utama akan lebih lebar untuk daftar aset dan struktur CDN.

Saya sudah membaca materi di `Kyouka-Reference` dan membandingkan proposal ChatGPT, Claude, Gemini R1, Gemini R2, serta file yang diberi nama Qwen.

Menurut saya, arahnya sekarang semakin jelas. Saya juga setuju dengan koreksi Anda mengenai UI. Desain sebelumnya terlalu menempatkan preview visual sebagai bagian utama, padahal masalah terbesar dalam datamine Priconne bukan menemukan gambar, melainkan **mengetahui sebenarnya aset yang sedang kita lihat itu berhubungan dengan apa.**

Kita bisa menemukan file bernama\:

`storydata_storydata_1058001.unity3d`

Tetapi nama tersebut belum menjawab\:

- Cerita siapa?
- Episode keberapa?
- Bagian dari main story, bond story, event, atau side story?
- Berhubungan dengan event apa?
- Kapan cerita tersebut dirilis atau tersedia?
- Apakah ada aset suara, CG, atau subtitle yang berkaitan?
- Dari tabel database mana informasi tersebut diperoleh?

Menurut saya, inilah identitas utama Kyouka yang harus kita bangun: **Asset Discovery &amp; Context Explorer**, bukan sekadar downloader dan extractor.

## 1\. Hasil perbandingan semua proposal AI

Ringkasan hasil pemeriksaan dokumen di Kyouka-Reference

| Reviewer | Kontribusi penting |
|--------|--------|
| ChatGPT R1 | Pemisahan Download / Extract / Convert, desktop GUI, database, delta |
| Claude R1 | Snapshot acknowledgement, virtual tree rules, dry-run, watch rules |
| Gemini R1 | Unity 6, pembaruan format manifest, PySide6, integrasi komponen |
| Gemini R2 | Audit teknis lebih mendalam, perbandingan C\# vs Python, arsitektur gabungan |
| Qwen R1 | File yang tersedia ternyata hanya memuat prompt awal, belum ada jawaban teknis Qwen |

(Konsensus utama)

Empat dokumen yang berisi tanggapan teknis secara umum menyepakati\:

1. Membuat kerangka baru dan mempertahankan komponen lama yang terbukti berguna.
2. Menggunakan desktop window dengan virtual folder tree.
3. Memisahkan Download, Extract, dan Convert.
4. Menggunakan database dan glossary sebagai sumber konteks aset.
5. Menyimpan snapshot manifest agar Delta Update dapat bekerja.
6. Mengarsipkan implementasi lama sebelum membersihkan repository.

Saya menemukan tiga hal yang harus kita koreksi sebelum menggabungkan proposal tersebut.

**Pertama - scope translation.**

Proposal lama terlalu jauh memasukkan fitur CAT tools, translation editor, translation carry-over, dan DB reinjection. Itu bukan pekerjaan Kyouka.

**Kedua - UI harus context-oriented.**

Panel kanan seharusnya menjadi metadata drawer yang menghubungkan aset dengan informasi database dan glossary. Preview visual bukan fokus utama.

**Ketiga - klasifikasi harus memprioritaskan teks.**

Textures tetap penting, tetapi posisinya sebagai target datamine sekunder setelah teks dan data yang berhubungan dengannya.

---

## 2\. Desain UI yang saya rekomendasikan sekarang

Saya ingin mempertahankan konsep tiga area, tetapi mengubah proporsi dan fungsi setiap area.

**KYOUKA ASSET EXPLORER** (JP CDN Connected)

(DB: Current) (CDN: Synced) (New Assets: 126)

Search asset, story ID, character, codename...

---

**Asset Catalog**

▼ Text &amp; Stories

□ Main Story

▼ Character Story

□ Bond Story

□ Character Episodes

□ Event Story

□ Side Story

□ Movie Subtitles

□ Other TextAssets

---

▼ Textures

▼ Movies (Opt-in)

▼ Audio (Opt-in)

▼ Unknown

---

**Asset List**

Example: Character Bond Story

**storydata\_1058001**

Resolved: Character / Episode 1

(Downloaded)

**storydata\_1058002**

Resolved: Character / Episode 2

(New)

**storydata\_1058003**

Story context unavailable

(Unknown)

---

**Context Drawer**

(Context) (Glossary)

---

**Story Information**

Story ID: 1058001

Story Type: Bond Story

Character: Resolved from DB

Episode: 01

Release: Unknown

---

**Related Assets**

Voice assets

Story CG

Related DB records

---

Metadata Source: master.db

---

**Operation Queue**

(Download) (Extract) (Convert) (Completed)

Progress · Errors · Retry · Cancel · Logs

Revised conceptual wireframe. The center asset list receives the largest area; the right-hand drawer is a contextual information panel, not a large image viewer.

ผมแนะนำสัดส่วนเริ่มต้นประมาณนี้ โดยปรับขนาดได้\:

| Area | สัดส่วนเริ่มต้น |
|--------|--------|
| Left: Asset Tree | 17% |
| Center: Asset List | 63% |
| Right: Context Drawer | 20% |

รายละเอียดเพิ่มเติม\:

- Context Drawer สามารถยุบหรือขยายได้
- เปิดแถบ Context เป็นค่าเริ่มต้น
- มีแท็บ Glossary และ Raw Metadata
- หากเลือก TextAsset ให้แสดงข้อมูลข้อความที่ extract แล้ว
- หากเลือก Texture ให้แสดง thumbnail ขนาดเล็กใน drawer
- ไม่ต้องมี image preview ขนาดใหญ่ตลอดเวลา

นี่จะทำให้ Kyouka ดูเหมือนเครื่องมือวิเคราะห์ข้อมูลเกม มากกว่าโปรแกรมจัดการรูปภาพ

## 3\. Metadata Drawer: fitur yang akan membedakan Kyouka

Saya ingin menjadikan bagian ini salah satu komponen terpenting, bukan fitur tambahan.

Drawer kanan sebaiknya memiliki tiga tab\:

(Context) (Glossary) (Raw Metadata)

**Tab 1 - Context**

[![How to make quick progress in Princess Connect! Re: Dive - Rice Digital](https://images.openai.com/static-rsc-4/Q7b6u3LMnbj_udxxnZn7XWyCfOXkUl-dnEu2JGqcnhYRjDEJjzquQNFXRyH-MBuhwyyVZDU89cSpdJwVpaLCUqEoUekapVgyWvJqmWOlQ23xaBz5qSQMv-kWxuwBgJexsy3nApZQgBdd6_mKbMEgrMpBHL7Tro2bDAWJsmCstQIqToOoqfU4FqtnWE8eQJDY?purpose=fullsize)](https://ricedigital.co.uk/princess-connect-re-dive-guide/)

Informasi hubungan aset\:

- Story title
- Character / Unit
- Story type
- Chapter / Episode
- Event name
- Release or availability period
- Related story IDs
- Related CDN assets
- Database source records

---

**Tab 2 - Glossary Legend**

| Developer code | Human-readable meaning |
|--------|--------|
| `hatsune` | Event Story |
| `shiori` | Side Story |
| `storydata` | ADV Story Script |
| `room` | Guildhouse |
| `still` | Story CG |
| `mypage` | Home Screen |
| `telop` | Story Title Overlay |
| `spine` | Spine Animation |

---

**Tab 3 - Raw Metadata**

- Original CDN path
- MD5
- File size
- CDN version
- AssetBundle name
- Unity object name
- Unity object type
- Path ID
- Local file status
- Metadata provenance

### Relasi data yang perlu dibangun

Contoh untuk storydata\:

**storydata\_1058001.unity3d**

CDN Asset

**Story ID: 1058001**

Resolved from asset filename

**master.db**

story\_detail / event\_story\_detail / other verified relationships

**Story Context**

Title, episode, character, event

**Related Assets**

Voice, CG, subtitle, related IDs

Ada satu detail yang penting: kita harus membedakan **cerita terjadi kapan** dengan **event tersebut tersedia kapan**\.

Misalnya database hanya mengetahui judul dan episode. Kita tidak boleh mengarang tanggal rilis. Drawer bisa menampilkan\:

- Story chronology: Unknown
- Release date: Unknown
- First observed CDN version: Vxxxx

Tanggal hanya ditampilkan apabila benar-benar dapat diverifikasi.

Setiap informasi juga harus memiliki provenance, seperti `DATABASE`, `GLOSSARY`, `CDN_MANIFEST`, atau `UNITY_METADATA`\.

Dengan begitu, pengguna tahu mana informasi asli database dan mana hasil interpretasi Kyouka.

---

## 4\. Perubahan scope proyek

Saya akan mengubah definisi Kyouka sebagai berikut.

**Kyouka Asset Explorer**

# Datamine first.

A tool for discovering, identifying, downloading, extracting, and organizing Priconne JP game assets.

---

**IN SCOPE**

- CDN asset discovery
- Text and story asset extraction
- Texture extraction
- Developer glossary
- Database integration
- Asset relationship mapping
- Database version management
- CDN version tracking
- Delta update
- Movie downloading (optional)
- Audio downloading (optional)

---

**OUT OF SCOPE**

- Translation editor
- Translation management
- CAT tool integration
- Translation carry-over
- Translation project packaging
- Translation database reinjection

Database tetap memiliki kemampuan pencarian dan pembacaan data karena sangat penting untuk memahami konteks aset. Namun, `master.db` berfungsi sebagai sumber referensi, bukan tempat mengelola terjemahan.

Untuk `db_explorer.py`, kita pertahankan bagian schema discovery, query, full-text search, dan hubungan tabel yang berguna. Fitur export translation dan reinjection tidak perlu masuk ke aplikasi baru.

Keluaran Kyouka nantinya bisa digunakan oleh program penerjemahan Anda yang sudah ada.

## 5\. Temuan teknis Gemini R2 yang harus masuk ke rancangan final

Ada tiga temuan yang saya anggap sangat penting.

| Temuan | Dampak terhadap Kyouka |
|--------|--------|
| PAE sudah menggunakan Unity 6, dengan `UnityPy 1.25.0` dan fallback `6000.0.58f2` | Kyouka harus diperbarui agar kompatibel dengan format aset sekarang |
| Format manifest mempunyai `old_hash` dan `new_hash` | Parser Kyouka lama harus diperbaiki |
| SQLite menggunakan `-wal` dan `-shm` sidecar | DB reader harus dirancang agar tidak mencemari file database |

Khusus manifest, implementasi PAE yang diperiksa membaca\:

```python
path, old_hash, new_hash, _, size, *_ = row.split(",")

asset_hash = new_hash
asset_size = int(size)
```

Sedangkan `cdn_bridge.py` Kyouka lama mengambil hash dari indeks 1 dan ukuran dari indeks 3. Ini merupakan ketidakcocokan yang harus dibereskan.

Sumber\:

- [github.com](https://github.com/ImaterialC/priconne-asset-extractor/blob/main/src/manifests/manifest.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/priconne-asset-extractor/blob/main/src/config.py?utm_source=chatgpt.com)
- [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/modules/cdn_bridge.py?utm_source=chatgpt.com)

Untuk SQLite, gunakan akses immutable read-only apabila kondisi database memungkinkan. Ini juga perlu diuji pada database aktual beserta kondisi journal-nya.

---

## 6\. Keputusan arsitektur Delta Update

Saya ingin mempertahankan ide terbaik Claude dan Gemini R2: **Acknowledged Baseline**\.

Contoh\:

**CDN Update History** (3 snapshots)

1. **Version 100 - Baseline**
   
   Last acknowledged snapshot
2. **Version 101 - Synced**
   
   34 new · 12 modified · 5 removed
   
   (Pending review)
3. **Version 102 - Latest**
   
   56 new · 18 modified · 9 removed
   
   (Pending review)

---

**Current Delta Since Baseline 100**

# 90

Added

# 30

Modified

# 14

Removed

Illustrative values, not actual Priconne CDN results.

Mengapa baseline harus diakui secara manual?

Karena kalau pengguna melewatkan dua atau tiga update, Kyouka tetap harus mengetahui seluruh perubahan yang belum pernah ditinjau.

Sinkronisasi manifest tidak boleh otomatis menghapus status perubahan yang belum dilihat.

Ada satu peningkatan lagi yang saya anggap layak\:

**Deep AssetBundle Delta.**

Manifest CDN hanya memberitahukan bahwa sebuah `.unity3d` berubah. Ia belum tentu memberitahukan objek TextAsset baru yang berada di dalam bundle tersebut.

Karena itu\:

1. Bandingkan manifest lama dan terbaru.
2. Identifikasi bundle yang baru atau berubah.
3. Download hanya bundle yang perlu diperiksa.
4. Bandingkan inventaris objek Unity di dalam bundle lama dan baru.
5. Identifikasi TextAsset atau objek baru, berubah, dan dihapus.
6. Tampilkan hasilnya di Delta Explorer.

Dengan begitu, Kyouka tidak hanya mengetahui bundle mana yang berubah, tetapi juga dapat menunjukkan konten internal apa yang berubah.

Pemeriksaan mendalam ini cukup dilakukan pada bundle yang berubah, bukan seluruh CDN.

---

## 7\. Pilihan teknologi

Ada perbedaan pendapat antara proposal Claude, ChatGPT, dan Gemini.

| Stack | Penilaian saya |
|--------|--------|
| Tkinter | Tidak saya rekomendasikan untuk kebutuhan ini |
| Python + PySide6 + UnityPy | Risiko implementasi paling rendah berdasarkan kode yang sudah ada |
| C\# + Avalonia + AssetsTools.NET | Kandidat sangat menarik untuk clean rebuild |
| Rust + Tauri | Belum menjadi pilihan utama karena membutuhkan backend Unity tambahan |

Saya cenderung mempertahankan dua kandidat untuk Phase 0\:

- Python + PySide6 + UnityPy, sebagai baseline yang sudah memiliki implementasi kompatibel dengan Unity 6 di PAE.
- C\# + Avalonia + AssetsTools.NET, sebagai kandidat yang diuji sebelum keputusan akhir.

Sebelum memilih C\#, agent harus menguji setidaknya tiga aset JP asli: Story TextAsset, Movie Subtitle MonoBehaviour, dan Texture2D/Sprite.

Tidak cukup hanya membuktikan bahwa bundle bisa dibuka. Kita harus membuktikan hasil ekstraksinya benar.

---

## 8\. Revised proposal untuk komunikasi AI dan coding agent

Berikut revisi yang menurut saya paling tepat untuk menjadi dasar pembahasan selanjutnya.

(KAE-UNIFY-002 - Revised Draft)

```markdown

# KYOUKA ASSET EXPLORER
# UNIFIED DATAMINE ARCHITECTURE - REVISED PROPOSAL

**Proposal ID:** KAE-UNIFY-002
**Version:** 0.2
**Date:** 2026-11-30
**Status:** PENDING OWNER AND INDEPENDENT REVIEW
**Target:** Princess Connect! Re:Dive - JP Server

---

# 1. PROJECT IDENTITY

Kyouka Asset Explorer is a desktop application dedicated
to discovering, identifying, downloading, extracting,
and organizing Princess Connect! Re:Dive game assets.

Its primary purpose is datamining, not translation.

The application must make cryptic Cygames asset names
understandable by combining CDN manifests, master.db,
developer glossary definitions, and extracted Unity metadata.

Kyouka must help users answer:

- What is this asset?
- What game feature does it belong to?
- Which character or story is associated with it?
- Which episode or event does it belong to?
- When was it released or made available, if verifiable?
- Which database records describe it?
- Which other CDN assets are related to it?
- Is it new or modified after a game update?

# 2. PROJECT PRIORITIES

## P0 - Primary Objectives

1. Text-based CDN asset discovery.
2. ADV story and movie subtitle discovery.
3. Human-readable asset context and relationship mapping.
4. Developer codename glossary.
5. master.db integration and version checking.
6. CDN manifest synchronization.
7. Delta Update.
8. Selective download without editing source code.

## P1 - Secondary Objectives

1. Texture and illustration datamining.
2. UI and visual asset extraction.
3. Database record change detection.
4. Deep Unity AssetBundle inventory comparison.

## P2 - Optional Objectives

1. Movie downloading and conversion.
2. Audio downloading and conversion.
3. Experimental asset format support.

Movies and audio must not dominate the default workflow.

# 3. STRICT SCOPE BOUNDARIES

Kyouka is NOT a translation application.

The following features are OUT OF SCOPE:

- Translation editor.
- Translation management.
- CAT tool integration.
- Translation carry-over.
- Translation project packaging.
- Translation database reinjection.
- Translation collaboration.

The application must not duplicate functionality
already provided by the owner's separate translation software.

Kyouka may extract readable text into files that can
be processed by external applications.

master.db is a reference and metadata source.

Database text search is permitted for discovering
and identifying game content.

# 4. GUI DESIGN

Recommended concept: desktop application with
a virtual CDN browser and a contextual metadata drawer.

## 4.1 Window Layout

The main window should have:

- Top Toolbar
- Left Asset Tree
- Center Asset List
- Right Context Drawer
- Bottom Operation Queue

Suggested default width distribution:

- Left Asset Tree: 17%
- Center Asset List: 63%
- Right Context Drawer: 20%

Panels must be resizable.

The right drawer must be collapsible.

The center asset list must receive the largest working area.

Large image previews must NOT be the primary purpose
of the interface.

## 4.2 Top Toolbar

Display:

- master.db status and version.
- CDN server version.
- Last manifest synchronization.
- Check for Updates.
- Synchronize CDN.
- Delta Update.
- Global Search.

## 4.3 Left Panel - Asset Catalog

Default view: TEXT PRIORITY.

Suggested logical catalog:

Asset Catalog
|
+-- Text & Stories
|   |
|   +-- Main Story
|   +-- Character / Bond Story
|   +-- Event Story (hatsune)
|   +-- Side Story (shiori)
|   +-- Guild Story
|   +-- Tower Story
|   +-- Special Story
|   +-- Movie Subtitles
|   +-- Other TextAssets
|
+-- Textures & Illustrations
|   +-- Backgrounds
|   +-- Story CG
|   +-- Character Art
|   +-- UI
|   +-- Icons
|
+-- Movies (Opt-in)
|
+-- Audio (Opt-in)
|
+-- Unknown / Unclassified
|
+-- New & Modified (Delta)
|
+-- Database-Linked Assets

The hierarchy is virtual.

It must not falsely represent synthetic categories
as physical CDN directories.

Provide a toggle between:

1. Grouped Catalog View
2. Raw CDN Path View

## 4.4 Center Panel - Asset List

Display:

- Original Asset Name.
- Human-Readable Description.
- Asset Type.
- Related Story or Character.
- File Size.
- CDN Version.
- Update Status.
- Download Status.
- Extraction Status.
- Conversion Status.

Users must be able to select:

- Individual assets.
- Multiple assets.
- Entire folders.
- Entire subtrees.

Support tri-state folder selection.

Default sorting should prioritize text-related
assets and new or modified items.

Provide filters for:

- Text / Story.
- Subtitle.
- TextAsset.
- Texture.
- Movie.
- Audio.
- New.
- Modified.
- Removed.
- Downloaded.
- Not Downloaded.
- Extracted.
- Not Extracted.
- Unknown.

## 4.5 Right Panel - Context Drawer

The context drawer is a central feature of Kyouka.

It must explain relationships between the selected
asset, master.db, the glossary, and other assets.

Provide three tabs:

### A. Context

Show available information:

- Asset Category.
- Story Type.
- Story Title.
- Story ID.
- Character / Unit.
- Episode / Chapter.
- Event Name.
- Related Story IDs.
- Release / Availability Date, if verified.
- Earliest Observed CDN Version.
- Related CDN Assets.
- Related Database Records.

Do not invent unavailable information.

Distinguish story chronology from the real-world
event release or availability date.

### B. Glossary Legend

Show developer codename explanations.

Examples:

| Code | Meaning |
|---|---|
| hatsune | Event Story |
| shiori | Side Story |
| storydata | ADV Story Script |
| room | Guildhouse |
| still | Story CG |
| mypage | Home Screen |
| telop | Story Title Overlay |
| spine | Spine Animation |

The glossary must be searchable.

### C. Raw Metadata

Show technical information:

- Original CDN Path.
- Manifest Name.
- Asset Hash.
- File Size.
- CDN Pool.
- CDN Version.
- Unity Object Type.
- Unity Object Name.
- Path ID.
- Container Metadata.
- Local File Paths.
- Processing History.

Every human-readable label must record
its metadata source.

Supported provenance labels:

- DATABASE
- GLOSSARY
- CDN_MANIFEST
- UNITY_METADATA
- USER_OVERRIDE
- UNKNOWN

The UI should expose the reason for a resolved
relationship wherever practical.

## 4.6 Bottom Panel - Operation Queue

Display:

- Current Task.
- Download Progress.
- Extraction Progress.
- Conversion Progress.
- Completed Jobs.
- Failed Jobs.
- Error Messages.

Provide Retry, Pause, and Cancel where supported.

Long-running tasks must never freeze the GUI.

# 5. MASTER.DB INTEGRATION

Database provider:

https://roboninon.win/db/download

master.db must be used for:

1. Human-readable story information.
2. Character and unit identification.
3. Event and story metadata.
4. Asset relationship resolution.
5. Database-backed asset search.
6. Database version tracking.
7. Database change detection.

The database is a reference source, not a translation workspace.

## 5.1 Database Updater

Implement:

- Check Latest Database.
- Compare Local Database.
- Download Latest Database.
- Validate Database.
- Preserve Previous Database.
- Update Active Database.

Investigate the actual provider protocol first.

Do not assume a formal version API exists.

Use available provider metadata such as:

- ETag.
- Last-Modified.
- Content-Length.
- Filename/version.
- SHA-256.

A database update must:

1. Download to a temporary location.
2. Validate the file format.
3. Check SQLite integrity.
4. Inspect expected schema.
5. Back up the previous database.
6. Replace the active database atomically.
7. Record the new database identity.

Use safe immutable read-only access where applicable.

Do not create unwanted WAL/SHM sidecars.

## 5.2 Database Relationship Resolver

Implement a dedicated resolver.

Example:

CDN Asset
    |
    +-- Story ID
           |
           +-- master.db lookup
                  |
                  +-- Story Title
                  +-- Character
                  +-- Episode
                  +-- Event
                  +-- Related Records

A relationship must be based on verified identifiers,
database joins, or deterministic metadata matching.

Unresolved relationships must remain explicitly unknown.

# 6. CDN CATALOG

PAE's hierarchical manifest discovery should be
the initial reference implementation.

Supported pools:

- AssetBundles.
- Sound.
- Movie.

The manifest parser must support the current JP format
verified against actual CDN manifest fixtures.

The PAE implementation currently reads:

    path, old_hash, new_hash, unused, size, ...

Use the correct new hash for downloads.

The catalog must retain:

- CDN Version.
- Manifest Name.
- CDN Pool.
- Logical Asset Path.
- New Hash.
- Size.
- Asset Classification.
- Raw Manifest Metadata.

Provide automatic manifest discovery and manual
manifest import as a fallback.

## 6.1 Virtual Folder Grouping

Many CDN asset paths are flat.

A naive slash-based folder tree is insufficient.

Build synthetic catalog folders using:

- Verified developer prefixes.
- Asset naming conventions.
- Database identifiers.
- Configurable grouping rules.

Grouping rules must be external and editable.

Users must always be able to inspect
the original raw CDN path.

Use lazy loading and indexed queries.

Never load the entire catalog into the GUI at once.

# 7. METADATA AND RELATIONSHIP ENGINE

This is a defining Kyouka feature.

The engine must enrich assets using several sources:

1. Developer glossary.
2. master.db.
3. CDN manifest.
4. Unity AssetBundle metadata.
5. Previously extracted information.
6. Optional user-defined labels.

Examples:

storydata_1058001
    -> Story ID 1058001
    -> Story Category
    -> Character
    -> Episode
    -> Related Database Record

movie_subtitle_*
    -> Movie Subtitle Data
    -> Associated Movie
    -> Related Story or Character, if verifiable

still_*
    -> Story / Character Illustration
    -> Related Story ID, if identifiable

Provide reverse lookup where possible:

Database Record -> Related CDN Assets

Text Search Result -> Related AssetBundle

AssetBundle -> Internal Unity Objects

Unknown entries must remain searchable.

# 8. DOWNLOAD / EXTRACT / CONVERT PIPELINE

These are separate operations.

## 8.1 Download Only

Download original CDN files.

- Preserve original filename and logical path.
- Verify the manifest hash.
- Support retries.
- Support resume where possible.
- Skip verified existing files.
- Preserve original assets.

## 8.2 Extract Only

Extract contents without specialized format conversion.

Examples:

- Raw TextAsset payload.
- Unity object metadata.
- Original binary story payload.
- Raw extracted container data.

## 8.3 Convert

Convert supported extracted assets into
readable or commonly usable formats.

Examples:

- ADV story binary -> readable text.
- Subtitle records -> structured JSON.
- Texture2D / Sprite -> PNG.
- USM -> MP4, optional.

Each asset handler must define its actual stages.

For example, exporting a Unity Texture2D to PNG
can be the extraction output itself.

Do not introduce meaningless conversion stages.

## 8.4 Local Processing

Users must be able to:

- Extract previously downloaded files.
- Convert previously extracted files.
- Reprocess selected assets.
- Rebuild local metadata.

No additional CDN download should be required.

Never overwrite original CDN assets.

# 9. DELTA UPDATE ENGINE

This is a flagship feature.

Keep historical CDN manifest snapshots.

Classification:

| Status | Meaning |
|---|---|
| ADDED | New logical CDN path |
| MODIFIED | Existing path has a different content hash |
| REMOVED | Path no longer exists |
| UNCHANGED | Same path and hash |

Use `(pool, logical_path)` as the primary asset identity.

## 9.1 Acknowledged Baseline

The delta baseline must not automatically advance
when a new manifest is synchronized.

Users must explicitly acknowledge a reviewed baseline.

This prevents missed updates when multiple game
patches occur between user sessions.

Historical snapshots must remain available.

## 9.2 Delta Explorer

Display:

- New assets.
- Modified assets.
- Removed assets.
- Changed manifest groups.
- Related new database records.
- Text-priority changes.
- Texture changes.
- Optional movie changes.

Allow users to select and download only new
or modified assets.

Removed assets must be reported, not downloaded.

## 9.3 Deep AssetBundle Delta

For new or modified Unity AssetBundles:

1. Inspect the internal Unity object inventory.
2. Record object type, name, Path ID, and metadata.
3. Compare against an earlier inventory when available.
4. Identify new, modified, and removed internal objects.
5. Highlight newly discovered TextAssets first.

Only inspect bundles that are new or modified.

Do not rescan the entire CDN unnecessarily.

## 9.4 Dry-Run

Before downloading, show:

- Selected File Count.
- Total Download Size.
- Already Cached Size.
- Expected New Download Size.
- Available Disk Space.

Allow the user to confirm the operation.

# 10. LOCAL DATA ORGANIZATION

Suggested structure:

Kyouka/
|
+-- data/
|   |
|   +-- database/
|   |   +-- master.db
|   |   +-- history/
|   |
|   +-- manifests/
|   |   +-- JP/
|   |       +-- snapshots/
|   |
|   +-- state/
|       +-- kyouka_state.sqlite3
|
+-- workspace/
|   |
|   +-- raw/
|   +-- extracted/
|   +-- converted/
|
+-- config/
|   +-- glossary.json
|   +-- tree_rules.json
|   +-- user_labels.json
|
+-- logs/
|
+-- tests/
|
+-- src/

The state database must remain separate from master.db.

Preserve the original CDN directory identity
throughout local storage.

# 11. ARCHITECTURE AND TECHNOLOGY DECISION

Keep the internal architecture independent from
the chosen UI framework.

Phase 0 must compare:

A. Python + PySide6 + UnityPy 1.25.x baseline.

B. C# + Avalonia + AssetsTools.NET candidate.

Test actual JP Unity 6 assets:

- Story TextAsset.
- Movie Subtitle MonoBehaviour.
- Texture2D and Sprite.

Verify extraction correctness and format compatibility.

Do not select a framework solely because
of theoretical performance or packaging advantages.

Tkinter is not the preferred GUI option.

# 12. REPOSITORY CLEANUP

Before modifying the active repository:

1. Create a verified legacy archive.
2. Record the existing branch and commit.
3. Create characterization tests for reusable modules.
4. Build a keep / port / replace / archive inventory.
5. Preserve licensing attribution when porting PAE.
6. Remove redundant legacy files only after backup.
7. Prevent database, runtime asset, and cache files
   from being committed.

Do not rewrite Git history without explicit approval.

# 13. IMPLEMENTATION PHASES

PHASE 0 - Source Audit and Technology Spike

- Review all existing repositories.
- Archive legacy code.
- Validate Unity 6 compatibility.
- Verify current manifest parsing.
- Investigate database provider protocol.
- Compare candidate desktop frameworks.

PHASE 1 - Core CDN Catalog

- Manifest discovery.
- Version resolver.
- Current manifest parser.
- Historical snapshots.
- Virtual folder tree.
- Search and selection.

PHASE 2 - Context Engine

- master.db integration.
- Glossary resolver.
- Story and character identification.
- Asset relationship mapping.
- Context Drawer.

PHASE 3 - Download and Extraction

- MD5 verified downloader.
- Raw download.
- Text extraction.
- Story codec integration.
- Subtitle extraction.
- Texture extraction.

PHASE 4 - Delta Update

- Historical inventory.
- Added / Modified / Removed comparison.
- Acknowledged baseline.
- Selective download.
- Deep AssetBundle comparison.

PHASE 5 - Desktop GUI Completion

- Asset Browser.
- Context Drawer.
- Glossary Legend.
- Delta Explorer.
- Database Status.
- Operation Queue.

PHASE 6 - Optional Formats and Release

- Movie support.
- Audio support.
- Additional asset formats.
- Packaging and documentation.
- Reliability testing.

# 14. ACCEPTANCE CRITERIA

[ ] No code editing is needed to select CDN assets.

[ ] CDN assets can be browsed through a virtual folder tree.

[ ] Text assets receive the highest discovery priority.

[ ] Textures remain accessible as secondary targets.

[ ] Movies remain optional.

[ ] master.db provides verifiable asset context.

[ ] Context Drawer resolves story and character information
    whenever reliable relationships exist.

[ ] Glossary Legend explains internal developer codenames.

[ ] Unknown assets remain visible and searchable.

[ ] Metadata provenance is displayed.

[ ] Download, Extract, and Convert remain independent.

[ ] Local assets can be processed without redownloading.

[ ] Original CDN files are never overwritten.

[ ] Database update checking works safely.

[ ] CDN historical snapshots are retained.

[ ] Delta correctly identifies added, modified,
    removed, and unchanged assets.

[ ] Unacknowledged changes persist across sessions.

[ ] Newly discovered internal bundle objects can be
    identified when deep comparison is performed.

[ ] The default interface is text-oriented.

[ ] The application contains no translation editor
    or translation management functionality.

[ ] All UI, comments, logs, and documentation
    are written in English.

---

# 15. REVIEW INSTRUCTIONS

Review this revised architecture against the actual
Kyouka and PAE source code.

The new owner requirements supersede any conflicting
features from earlier proposals.

In particular:

- Do not reintroduce translation management features.
- Do not make image preview the main interface.
- Prioritize text discovery and contextual metadata.
- Evaluate the right-hand Context Drawer as a primary feature.
- Verify database relationships instead of assuming them.
- Do not invent release dates or story relationships.
- Verify Unity 6 compatibility before selecting the final stack.

Classify findings as:

VERIFIED
ASSUMPTION
RECOMMENDATION
RISK
OPEN QUESTION

Provide an overall verdict:

ACCEPT
ACCEPT WITH MODIFICATIONS
REJECT

No production implementation should begin until
the consolidated architecture has been reviewed.
```

---

## 9\. Kesimpulan saya

Saya justru semakin menyukai arah baru ini karena Kyouka mempunyai identitas yang lebih spesifik.

PAE sudah membuktikan kemampuan download dan extract. Kyouka tidak perlu membuat ulang semua hal tersebut dengan pendekatan yang sama.

Keunggulan Kyouka seharusnya ada pada tiga hal\:

1. **Discovery\:** menemukan aset baru melalui CDN folder tree dan Delta Update.
2. **Understanding\:** memahami arti aset melalui database, glossary, dan Context Drawer.
3. **Processing\:** mendapatkan file original, extracted, atau converted sesuai kebutuhan.

Sementara penerjemahan tetap menjadi tanggung jawab program Anda yang lain.

**Satu hal yang ingin saya pertahankan sebagai prioritas desain: Context Drawer harus diperlakukan setara pentingnya dengan Asset Browser.** Jangan sampai nanti kita berhasil membuat downloader yang bagus, tetapi pengguna masih harus membuka database, mencari glossary secara manual, dan menebak-nebak hubungan antarfile.

Itu justru masalah yang ingin diselesaikan oleh Kyouka.

Saya belum mengubah repository maupun mengirim revisi ke GitHub. Dokumen di atas merupakan rancangan konsolidasi setelah koreksi kebutuhan Anda dan review AI lainnya.



---
Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)