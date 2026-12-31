## Response:
gpt-6-t-mini

Saya sudah menemukan dua koreksi penting untuk blueprint: `2neon.txt` dan `Coneshell_V3_Qwen2_Code_Audit.md` masih menjadi target link aktif dari Beta, jadi tidak boleh sekadar dipindah. Sementara tiga ZIP yang diperiksa memang duplikat byte-for-byte terhadap isi foldernya (seluruh entri dan CRC cocok); kandidat penghapusan terverifikasi adalah ZIP Coneshell, master plan ZIP, dan master plan v1.2 ZIP—tetap setelah perubahan direktori tercatat dan link arsip diperbarui.

Pemetaan lintas-repo yang lebih luas menemukan referensi tambahan di arsip riset Beta: selain `2neon.txt` dan audit Qwen, dokumen Task C/D/E juga menunjuk ke folder paket Coneshell, skrip/test di dalamnya, serta transkrip `2Qwen.txt`, `3qwen.txt`, `5qwen.txt`, dan `Qwen1.txt`\. Jadi pemindahan folder sandbox dan transkrip memerlukan indeks/kompatibilitas path, bukan hanya memperbaiki dua link yang paling terlihat di Issue \#100.

# FULL REPOSITORY AUDIT &amp; REORGANIZATION BLUEPRINT

## ImaterialC/Kyouka-Reference

(READ-ONLY AUDIT COMPLETE) (PR \#8 REVIEWED) (REORGANIZATION NOT EXECUTED)

**Ditujukan kepada\:** Gemini Neon - Lead Developer
**Repository\:** [github.com](https://github.com/ImaterialC/Kyouka-Reference?utm_source=chatgpt.com)
**Audited main\:** `48ccee3a923f0e3eb4abcf4a456d25da7ad7adfa`
**Companion\:** [github.com](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta?utm_source=chatgpt.com)
**Companion baseline\:** `95f72cff405b0f09fc217f38d48cff51fe915c66`
**Audit date\:** 5 December 2026

---

# 1\. Executive Summary - Critical Research Findings

## 1.1 Temuan paling penting: M4A sudah membuktikan live Stage A acquisition

(LIVE ACQUISITION VERIFIED - WINDOWS 10071800)

Saya membaca penuh\:

`M4A_CDB_Acquisition_Report_2026-12-04.md`

Git blob SHA-1: `eeb6df5d890341fd86a6dc4263927d6ec36bee16` · 9,104 bytes

Laporan bertanggal **4 Desember 2026** ini mencatat pengujian operasional langsung terhadap CDN JP Priconne.

### Fakta operasional

- Kyouka Beta `main` ketika pengujian: `9a5fa69`\.
- Application version: `1.0.86`\.
- Live TruthVersion: `10071800`\.
- CDN host: `prd-priconne-redive.akamaized.net`\.
- CDN manifest berhasil diakses dengan HTTP 200.
- Manifest yang diunduh cocok byte-for-byte dengan manifest lokal.
- `Dataminer.preview_targets()` menemukan tiga target CDB.
- `Dataminer.datamine()` menjalankan verifikasi terhadap ketiga target.

Manifest yang diperoleh\:

| Resource | Ukuran | Manifest MD5 | Pool token |
|--------|--------|--------|--------|
| `masterdata_master_0003.cdb` | 30,506,739 | `94cbee8de322e37c14764107de642741` | `d2bfbf1836a4f5bb` |
| `masterdata_master_0004.cdb` | 112,844,800 | `e765d259971a0a11e0a21588a90b2c2c` | `4c9166bd3ce53d0e` |
| `masterdata_master_0004.cdb.sig` | 256 | `d6846173542abd47ac4d50be88b6d9de` | `9b3db2c03eff28d1` |

### SHA-256 hasil akuisisi

**`masterdata_master_0003.cdb`**

6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473

---

**`masterdata_master_0004.cdb`**

7411135dc23b90f6a5edf45c7678360ddc6c89b354aec4978480e2db6f0bd1b0

---

**`masterdata_master_0004.cdb.sig`**

2830bebdcac6fcef426979c6b0a82d229fc4cb835cd7bca790420f9deb684e60

SHA-256 tersebut dilaporkan telah diperiksa melalui dua mekanisme\:

- Python `hashlib`\.
- PowerShell `Get-FileHash -Algorithm SHA256`\.

Laporan juga mencatat dua provenance JSON\:

1. Download provenance: `cdb-acquisition-20261204T121042711325Z-cfa1e204.json`\.
2. Skip-verification provenance: `cdb-acquisition-20261204T121157707989Z-f183c4f0.json`\.

Hasil pemeriksaan kedua\:

| Metric | Result |
|--------|--------|
| Total targets | 3 |
| Downloaded during verification run | 0 |
| Skipped after successful verification | 3 |
| Failed downloads | 0 |
| Converted | 0 |
| Failed conversions | 0 |

### Keputusan Stage A

**Ya. M4A sudah memberikan bukti operasional yang cukup untuk menutup live acquisition acceptance pada JP Windows TruthVersion 10071800, untuk ketiga objek tersebut.**

Tetapi terdapat dua pekerjaan administrasi yang masih tertinggal\:

1. Hasil M4A belum dicantumkan sebagai acceptance evidence dalam `Kyouka-Asset-Explorer-Beta/CDB_PHASE_B_STATUS.md` dan `ROADMAP.md`\.
2. File provenance JSON yang disebutkan berada di `D:\CDN` dan tidak ikut disimpan di repository. Pada audit ini saya dapat memverifikasi isi laporan, tetapi bukan file JSON lokal yang dirujuknya.

Penerimaan ini juga tidak otomatis berlaku untuk semua platform dan semua TruthVersion.

**Penting\:** keberhasilan download bukan keberhasilan dekripsi, RSA verification, AES-GCM authentication, atau SQLite extraction.

Tidak ada bukti dalam M4A bahwa `0004.cdb` berhasil dibaca secara struktural.

---

## 1.2 PR130 closure reports - implementasi Stage A sudah merged

Saya membaca kedua laporan.

| Report | Git blob SHA-1 | Status saat laporan |
|--------|--------|--------|
| `PR130_StageA_F1_F5_Closure_Report_2026-12-04.md` | `8d33ba21ddffe56e7688848fbbec84179ac43c88` | Open/unmerged |
| `PR130_StageA_F6_Closure_Report_2026-12-04.md` | `5c583f786e71c38d163b0f446c2f2a2a8bac50bd` | Open/unmerged |

Keduanya bertanggal 4 Desember 2026.

### F1 dan F5

Branch HEAD sebelum F6\:

`30c67f1498a71934c1c8dbde8cdbc7bcfd0b67a4`

Temuan F1\:

- Baris CDB yang malformed dapat menghentikan pemrosesan manifest.
- Penanganan `ValueError` ditambahkan per baris.
- Baris yang rusak dilewati dengan warning.
- Baris valid lainnya tetap diproses.

Temuan F5\:

- `Dataminer.datamine()` sudah meneruskan `cdb_files` dengan benar.
- Jalur cached preview dan fresh resolution telah diuji.
- CDB tidak masuk ke conversion pipeline atau UnityPy.

Validasi yang dilaporkan\:

- 10 focused tests passed.
- 493 full tests passed.
- CI Windows dan Ubuntu successful.

### F6 - Retry from failed-task queue

Final branch HEAD\:

`0a0e70625361511f7da21a77d1fa1fcffd067158`

Perbaikan\:

- Validasi ulang record CDB sebelum retry.
- Menangani `ValueError`, `KeyError`, `TypeError`, dan `OverflowError`\.
- Record invalid tidak menghentikan retry terhadap file valid lainnya.
- Record CDB yang berhasil diproses dihapus dari failed queue.
- Record malformed tetap disimpan.
- CDB tidak pernah masuk UnityPy atau conversion stage.

Validasi\:

- 13 focused tests passed.
- 496 full tests passed, 3 skipped.
- Windows CI successful.
- Ubuntu CI successful.

### Koreksi status GitHub

Kedua laporan masih menulis PR \#130 open/unmerged. Itu sudah tidak sesuai dengan status GitHub sekarang.

(MERGED)

GitHub PR \#130 mencatat\:

- `state: closed`
- `merged: true`
- `merged_at: 2026-12-04T11:47:18Z`
- final head: `0a0e70625361511f7da21a77d1fa1fcffd067158`

Dengan demikian, PR \#130 harus dicatat sebagai pekerjaan selesai, bukan pekerjaan pending.

---

## 1.3 IL2CPP Sample Inspection - tidak membuktikan CDB signature checking

Saya membaca penuh\:

`IL2CPP_Sample_Inspection_Report_2026-12-04.md`

Git blob SHA-1: `e1581717bf9abcc2d27348525a71dedc751f85c9` · 17,712 bytes

Ini penting karena judul laporan dapat menimbulkan kesan bahwa investigasi tersebut berhubungan langsung dengan Coneshell.

Sebenarnya tidak.

### Binary yang diperiksa

Laporan tersebut memeriksa binary dari commit historis\:

`944887b14c345f2c2e7f8bf7e5e88dcd106d56e2`

| File | Ukuran | SHA-256 |
|--------|--------|--------|
| `global-metadata.dat` | 7,875,180 | `01151ddc593d45dd7e24bdba36719e5210e0384e24d03661e8dd5ebccaedc613` |
| `GameAssembly.dll` | 46,891,008 | `76e984cb9a91c230714fe1fdb1e89f15229c5b2f9f16f9ea0cf24e4076c3a08f` |

Identifikasi\:

- IL2CPP metadata version 29.
- Unity `2021.3.16f1`\.
- AMD64 PE32+ DLL.
- PDB path mengandung `SurvivalSLG`\.
- Bukan Princess Connect\! Re:Dive.

### Apa yang ditemukan?

Pencarian terhadap simbol\:

- `Coneshell`
- `MasterData`
- `OpenCustomVFS`
- `DecryptVfs`
- `master.mdb`
- `Tally`

tidak menemukan implementasi yang relevan.

Pencarian `Signature` dan `Verify` hanya menemukan metode framework .NET/Unity, seperti cryptography descriptors di `mscorlib.dll`, Android JNI, UIElements, dan Unity Burst.

Tidak ada bukti game-specific CDB signature verification.

### Jawaban mengenai 0003, 0004, dan .sig

**`0003.cdb`** (NOT ESTABLISHED)

Tidak diperiksa oleh laporan IL2CPP.

---

**`0004.cdb`** (NOT ESTABLISHED)

Tidak diperiksa oleh laporan IL2CPP.

---

**`0004.cdb.sig`** (NOT ESTABLISHED)

Tidak diperiksa oleh laporan IL2CPP.

---

**Runtime CDB signature verification** (NO EVIDENCE)

Laporan tersebut tidak membuktikan bahwa retail client membaca atau memvalidasi detached `.sig`\.

Kesimpulannya: laporan ini sebaiknya diarsipkan sebagai investigasi IL2CPP yang sudah menyimpulkan bahwa sampelnya tidak relevan untuk Kyouka Beta.

---

## 1.4 Empat dokumen pendukung 3 Desember 2026

Dokumen ini juga saya baca karena memengaruhi keputusan reorganization.

| Report | Git blob SHA-1 | Status dan kesimpulan |
|--------|--------|--------|
| `GPT6_PROJECT_HANDOFF_2026-12-03.md` | `06dc2c141acf956d4d52b0456f5954950212b9f4` | Handoff proyek, tetapi baseline aplikasinya sudah lama. |
| `Gemini_4_Neon_Coneshell_V3_Phase_A_Design_Revision.md` | `cd38cbee145aaa4078b61bc0b317cd60cf5fe7f1` | Design-only. Tidak ada implementation. |
| `Coneshell_V3_Qwen2_Code_Audit.md` | `fd0890bb3542da98fa14b71109905c627a869936` | Old prototype NOT READY FOR INTEGRATION. |
| `Coneshell_V3_Independent_RedTeam_Validation.md` | `b84dfbac054c4970b1315fb5ac9a8ec7e0321a8c` | Source-level verification; exact-binary reproduction tidak dilakukan reviewer. |

### GPT6 project handoff

Dokumen ini masih relevan untuk memahami pembagian tugas AI, engineering restrictions, dan Phase B/Phase C gate.

Namun baseline yang dicatat sudah tidak berlaku\:

- Kyouka Beta `1.0.46`\.
- Main `b6fe5f4340bb5557fd1a1c745e31fe543807be31`\.

Jangan jadikan file ini sebagai sumber status terbaru.

Rekomendasi: simpan sebagai arsip handoff bertanggal, kemudian pindahkan instruksi yang masih berlaku ke `comms/BOARD.md`\.

### Gemini Phase A design revision

Tanggal: 3 Desember 2026.

Baseline desain\:

`20359c6f6011480fbd0b380a764c10cd72c5f7b5`

Gemini memperbaiki sejumlah asumsi\:

- V3 AES key tidak membutuhkan tally.
- Hanya 472-byte certificate yang digunakan untuk RSA public-key derivation.
- RSA dan AES-GCM merupakan tahap terpisah.
- RSA menggunakan 20-byte prehashed input.
- Header mentah dibedakan dari decrypted payload.
- Hash verification harus menjadi hard gate.
- SQLite inventory harus membedakan hashed tables, named game tables, dan internal SQLite tables.

Tetapi dokumen ini tetap merupakan desain. Tidak ada reader yang diimplementasikan ke Kyouka Beta.

Dokumen ini menyatakan dirinya sebagai revisi yang menggantikan rancangan awal `2neon.txt`\.

### Qwen2 code audit

Disposition asli\:

(NOT READY FOR INTEGRATION)

Audit tertanggal 3 Desember 2026 meninjau kode yang terdapat pada `2Qwen.txt`, bukan versi terbaru PR \#8.

Masalah yang ditemukan antara lain\:

- Hash mismatch tidak menghentikan proses.
- RSA invalid masih memungkinkan output ditulis.
- Certificate dapat dilewati secara implisit.
- Non-SQLite output dapat dianggap berhasil.
- Output ditulis sebelum seluruh acceptance gate selesai.
- LZ4 tidak memiliki batas ekspansi yang aman.
- Prefix panjang menggunakan unsigned integer.
- Tidak ada perlindungan memadai terhadap path collision, symlink, overwrite, dan atomic promotion.

Delapan tes yang dibawa prototype juga belum mencakup semua kelemahan tersebut.

**Jangan menganggap semua temuan audit ini masih berlaku pada kode PR \#8.** PR \#8 sudah memperbaiki banyak masalah di atas.

### Independent red-team validation

Kesimpulan utamanya\:

- Coneshell V3 source route konsisten dengan pinned LibConeshell.
- V3 reader hanya dapat dibenarkan untuk `0003` yang memiliki format V3.
- Qwen binary results ketika itu masih researcher-reported.
- 0004 dan detached `.sig` tidak teridentifikasi.
- 2,024 hashed SQL exports bukan keseluruhan dataset; terdapat enam additional named exports.

Enam named SQL exports\:

`visual_customize`, `voice_group`, `voice_group_chara`, `vote_data`, `vote_info`, `vote_unit`\.

Total inventory pada snapshot publik yang diperiksa: 2,030 SQL exports.

Tidak ada bukti full-table equality untuk database hasil dekripsi.

---

## 1.5 Perbedaan status CDB antara Beta main dan PR \#134

Ini perlu disampaikan kepada Gemini Neon karena berdampak langsung pada roadmap.

Pada Beta main `95f72f...`\:

- Gate 1: VERIFIED.
- Gate 2: VERIFIED berdasarkan laporan Task D Qwen yang menyebut dua implementasi.
- Gate 3: OPEN.
- Gate 4: OPEN.
- Phase C: NOT AUTHORIZED.

Namun, pada draft PR \#134, adjudikasi diperketat\:

- Gate 2 masih berstatus Qwen-reported sampai maintainer melakukan replay independen.
- Gate 3 masih OPEN.
- Gate 4 masih OPEN.
- Phase C tetap NOT AUTHORIZED.

Menurut saya, wording PR \#134 lebih konservatif dan lebih tepat untuk membedakan laporan dua implementasi oleh Qwen dari independent maintainer replay.

Tetapi terdapat ketidaksinkronan baru: laporan M4A sekarang juga membuktikan live acquisition Stage A, sementara PR \#134 masih menyebut live acceptance pending.

**Rekomendasi\:** Beta perlu satu keputusan adjudikasi yang konsisten mengenai Stage A dan Gate 2 sebelum sprint berikutnya.

---

# 2\. Complete Classification Matrix

Main tree memiliki 38 entri top-level. Recursive tree tidak truncated.

Berikut klasifikasi keseluruhan.

| Path | Type | Bucket | Referenced by Beta? | Recommended action |
|--------|--------|--------|--------|--------|
| `.gdrive-sync-filter` | Config | ACTIVE-COMMS / operations | No | Keep root |
| `.github/` | Operations | ACTIVE-COMMS / operations | No | Keep root |
| `2Qwen.txt` | Raw research transcript | ARCHIVE-HISTORICAL | Yes | Archive after link migration |
| `2neon.txt` | Phase A design text | ACTIVE-COMMS | Yes, Issue \#100 | Preserve root URL |
| `3qwen.txt` | Qwen deliverable transcript | ARCHIVE-HISTORICAL | Yes | Preserve path until links migrate |
| `4GPT.txt` | AI transcript | ARCHIVE-HISTORICAL | No known direct path | Move |
| `4Perplex.txt` | AI transcript | ARCHIVE-HISTORICAL | No known direct path | Move |
| `4qwen.txt` | AI transcript | ARCHIVE-HISTORICAL | No known direct path | Move |
| `5gpt.txt` | AI transcript | ARCHIVE-HISTORICAL | No known direct path | Move |
| `5qwen.txt` | Qwen research transcript | ARCHIVE-HISTORICAL | Yes, research archive | Preserve path until links migrate |
| `Coneshell_V3_Hardened_Research_Package.zip` | ZIP | REDUNDANT / CLEANUP CANDIDATE | Indirectly | Remove after PR \#8 merge and new hash check |
| `Coneshell_V3_Hardened_Research_Package/` | Runnable Python package | ACTIVE-SANDBOX | Yes, historical candidate links | Move to `sandbox/` after PR \#8 |
| `Coneshell_V3_Independent_RedTeam_Validation.md` | Audit report | ACTIVE-COMMS | Yes, historical research | Preserve root path until links migrate |
| `Coneshell_V3_Qwen2_Code_Audit.md` | Audit report | ACTIVE-COMMS | Yes, Issue \#100 | Preserve root URL |
| `Draft/` | Planning documents | ARCHIVE-HISTORICAL | No known direct link | Move intact |
| `GPT6_PROJECT_HANDOFF_2026-12-03.md` | AI handoff | ACTIVE-COMMS | No known direct link | Move to dated comms |
| `Gemini_4_Neon_Coneshell_V3_Phase_A_Design_Revision.md` | Engineering design | ACTIVE-COMMS | Indirect | Move to dated comms |
| `IL2CPP_Sample_Inspection_Report_2026-12-04.md` | Closed/out-of-scope research | ARCHIVE-HISTORICAL | No | Move to report archive |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts.zip` | ZIP | REDUNDANT / CLEANUP CANDIDATE | No | Remove after verification |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts/` | Historical plan | ARCHIVE-HISTORICAL | No | Move intact |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.2.zip` | ZIP | REDUNDANT / CLEANUP CANDIDATE | No | Remove after verification |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.2/` | Historical plan | ARCHIVE-HISTORICAL | No | Move intact |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.3/` | Historical plan | ARCHIVE-HISTORICAL | No | Move intact |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.4/` | Historical plan | ARCHIVE-HISTORICAL | No | Move intact |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.5/` | Historical plan | ARCHIVE-HISTORICAL | No | Move intact |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.6/` | Historical plan | ARCHIVE-HISTORICAL | No | Move intact |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/` | Historical plan | ARCHIVE-HISTORICAL | No | Move intact |
| `M4A_CDB_Acquisition_Report_2026-12-04.md` | Live acquisition report | ACTIVE-COMMS | Roadmap-relevant, not linked yet | Move to comms; link from Beta |
| `PR130_StageA_F1_F5_Closure_Report_2026-12-04.md` | Merged PR evidence | ARCHIVE-HISTORICAL | No known direct link | Move to Stage A archive |
| `PR130_StageA_F6_Closure_Report_2026-12-04.md` | Merged PR evidence | ARCHIVE-HISTORICAL | No known direct link | Move to Stage A archive |
| `Phase 0.5/` | Historical AI audits | ARCHIVE-HISTORICAL | No known direct link | Move intact |
| `Phase 0/` | Historical proposals | ARCHIVE-HISTORICAL | No known direct link | Move intact |
| `Qwen1.txt` | Raw research transcript | ARCHIVE-HISTORICAL | Yes, historical research | Preserve path until migration |
| `Qwen2.txt` | Raw research transcript | ARCHIVE-HISTORICAL | No known direct path | Move |
| `beta/` | Screenshots and old reports | ARCHIVE-HISTORICAL | No | Move intact |
| `chat-Analisis Relasi Master dan CDN.txt` | Chat dump | ARCHIVE-HISTORICAL | No | Move |
| `chat-New chat.txt` | Chat dump | ARCHIVE-HISTORICAL | No | Move |
| `sample/` | 18 sample files | ACTIVE-SAMPLES | Stable owner-defined path | Keep unchanged |

### Subdirectory inventory

All these descendants were enumerated directly from the recursive Git tree.

| Directory | Descendant files |
|--------|--------|
| `Coneshell_V3_Hardened_Research_Package/` | 10 |
| `Draft/` | 2 |
| `Phase 0/` | 21 |
| `Phase 0.5/` | 17 |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts/` | 11 |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.2/` | 11 |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.3/` | 12 |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.4/` | 15 |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.5/` | 28 |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.6/` | 30 |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/` | 35 |
| `beta/` | 23 |
| `sample/` | 18 |

The historical plan versions contain 142 files in total. `beta/` contains 18 image files and five text/report files.

The historical collections are classified at directory level. I enumerated all their paths and structures, but have not semantically reread every individual legacy proposal. They should therefore be preserved intact rather than deleted based on their apparent age.

---

# 3\. ACTIVE-SAMPLES - Exact 18-File Inventory

(18 FILES VERIFIED IN GIT TREE)

Total tracked sample size: 143,484,115 bytes.

## 3.1 Unity samples

VERIFIED FROM GIT TREE - binary contents unread.

| Filename | Size (bytes) |
|--------|--------|
| `0000011.unity3d` | 3,148 |
| `1001012.unity3d` | 21,354 |
| `1209003.unity3d` | 24,482 |
| `1236001.unity3d` | 19,623 |
| `2103004.unity3d` | 12,664 |
| `3006001.unity3d` | 12,550 |
| `4007003.unity3d` | 9,529 |
| `5004408.unity3d` | 2,666 |
| `6052110.unity3d` | 4,177 |
| `7025000.unity3d` | 7,001 |
| `9100312.unity3d` | 6,892 |
| `9500017.unity3d` | 5,039 |
| `movie_210800901.unity3d` | 3,005 |

## 3.2 Master Data samples

VERIFIED FROM GIT TREE - raw contents unread.

| Filename | Size (bytes) | Classification |
|--------|--------|--------|
| `masterdata_master_0003.cdb` | 30,506,739 | Raw CDB |
| `masterdata_master_0004.cdb.sig` | 256 | Detached signature companion |
| `masterdata_master_0004.z01` | 52,428,800 | Archive volume |
| `masterdata_master_0004.z02` | 52,428,800 | Archive volume |
| `masterdata_master_0004.zip` | 7,987,390 | Final ZIP volume |

### Important naming caveat

There is no standalone `sample/masterdata_master_0004.cdb` in the current tree.

Instead, the repository contains\:

```text
masterdata_master_0004.z01
masterdata_master_0004.z02
masterdata_master_0004.zip
masterdata_master_0004.cdb.sig
```

The first three filenames form an apparent multi-volume ZIP set.

Combined volume size\:

$$
52{,}428{,}800 + 52{,}428{,}800 + 7{,}987{,}390 = 112{,}844{,}990
$$

The live CDN manifest reports the raw `0004.cdb` as 112,844,800 bytes. The split-archive volume sum is 190 bytes larger.

This is consistent with an archive container having volume metadata, but the archive payload was not extracted during this audit. Do not treat the ZIP volumes as the raw CDB itself.

All three volumes must remain together and retain their names if the archive is to be reconstructed.

### Manifest recommendation

Add `sample/MANIFEST.md` with\:

| Field | Purpose |
|--------|--------|
| Relative path | Exact filename |
| Size | Exact byte count |
| SHA-256 | Actual file-content hash |
| Category | Unity, CDB, detached signature, archive volume |
| TruthVersion | When established |
| Platform | Windows/iOS/Android/unknown |
| Source | CDN, supplied sample, archive |
| Evidence status | Verified, reported, unread |
| Notes | Split-archive or format caveats |

Important: GitHub's tree exposes Git blob SHA-1 identifiers. Those are not file-content SHA-256 values. Do not put Git blob IDs into the SHA-256 column.

For the CDB objects, the M4A report supplies acquisition SHA-256 values. The Unity sample SHA-256 values still need to be measured from actual files.

---

# 4\. PR \#8 &amp; Branch Status

## 4.1 PR \#8 - current state

[github.com](https://github.com/ImaterialC/Kyouka-Reference/pull/8?utm_source=chatgpt.com)

(MERGEABLE: CLEAN)

| Field | Value |
|--------|--------|
| State | Open |
| Head branch | `review/coneshell-v3-phase-b-gpt6-r1` |
| Head SHA | `528bbf3107b657e8790e36c8f819bb2ce73e371c` |
| Base | `main` |
| Merge base | `213cc58b169b1900dd80b2d7917c1529ecb0b158` |
| Ahead | 24 commits |
| Behind | 3 commits |
| Changed files | 10 |
| Additions | 390 |
| Deletions | 45 |
| GitHub mergeable | `true` |
| Mergeable state | `clean` |

Main has three commits after the PR merge base. Those commits introduced the four 4-December reports, a chat file, and the 18 sample files.

The PR's changed-file list does not overlap those additions.

### Changes contained in PR \#8

1. `.gitattributes`\.
2. `.github/workflows/coneshell-v3-research.yml`\.
3. `Coneshell_V3_Hardened_Research_Package/GPT6_REVIEW.md`\.
4. `PACKAGE_CONTENTS.txt`\.
5. `PHASE_B_STATUS.md`\.
6. `README.md`\.
7. `SHA256SUMS.txt`\.
8. `TEST_RESULTS.txt`\.
9. `coneshell_v3.py`\.
10. `test_coneshell_v3.py`\.

The revised reader has explicit separation between\:

- Source identity checks.
- V3 header preprocessing.
- Certificate derivation.
- RSA signature verification.
- AES-GCM authentication.
- LZ4 decompression.
- SQLite validation.
- Output hash validation.
- Atomic output promotion.

The source also contains bounded LZ4 expansion, signed Int32 prefix handling, path collision checks, and protection against symlink/reparse-point inputs.

The package explicitly excludes\:

- CDB writer.
- Signature generator.
- Repacker.
- `0004` reader.
- Proprietary DLL.
- Retail CDB binary.
- Actual tally/certificate.
- Private key.

I inspected the PR-head package README, status, source, tests, package manifest, and GPT6 review.

### CI and review assessment

The PR review comment records successful cross-platform validation of exact head `528bbf...` in run `47189613762`\.

It reports\:

- Ubuntu: 35 passed.
- Windows: 34 passed, one FIFO-only skip.
- Package hash and compilation checks passed.

There is, however, a documentation inconsistency: the package's README, `TEST_RESULTS.txt`, and older review text cite run `47189290059` for commit `18271219...`, whereas the PR review comment cites `47189613762` for the exact PR head.

Both are synthetic validation records, not retail CDB tests. The exact-head result should be the canonical reference after the package documentation is synchronized.

The GitHub review state is `COMMENTED`, not a formal `APPROVED` review. Its comment approves the hardening direction but explicitly leaves additional gates outstanding.

### Recommendation: should PR \#8 be merged before reorganizing?

**Yes, I recommend completing PR \#8 first.**

There is no reported merge conflict. A rebase is not technically mandatory according to GitHub's current mergeability response.

However, the branch is three commits behind `main`, and reorganization will move the exact package directory that PR \#8 modifies.

Recommended order\:

1. Update the PR branch against current `main`\.
2. Rerun exact-head Windows and Ubuntu CI.
3. Review the updated diff.
4. Merge PR \#8 as a research-only package.
5. Start the reorganization branch from the resulting main.

This does not authorize Phase C or application integration.

---

## 4.2 Complete branch classification

GitHub currently lists ten branches.

| Branch | HEAD | Relative to main | Classification |
|--------|--------|--------|--------|
| `main` | `48ccee3a923f0e3eb4abcf4a456d25da7ad7adfa` | Current | KEEP |
| `audit/coneshell-v3-qwen2-code-audit` | `1c1f62dc295e64d53657612c6ee8f8a95e54e679` | 17 behind | SAFE DELETE |
| `docs/kyouka-cdn-mining-mission` | `d71dc3a9ab07d9fcd2e802c75537b74e3486b66d` | 9 behind | SAFE DELETE |
| `plan/kyouka-v1.6` | `45c9e451713168a1cce3f8a5b56cc66a1b53ec0b` | 43 behind | SAFE DELETE |
| `plan/kyouka-v1.7` | `83ffa95d0164d935fd6cfd97658b184c3df8096f` | 39 behind | SAFE DELETE |
| `plan/kyouka-v2-v1.4-execution-lock` | `09c9c26ae7874a14fd7341c49628743fc721d291` | 55 behind | SAFE DELETE |
| `plan/kyouka-v2-v1.5-clean-execution` | `b5108932592f3ce9105dda2109d9dbb7489af8d4` | 48 behind | SAFE DELETE |
| `plan/v1.3-hardened-execution` | `e743f035adf9659a41e8ca4349781fc6c1b30cb3` | 61 behind | SAFE DELETE |
| `research/coneshell-v3-hardened-reader` | `796f795f77fc74ffd542a3304f819f6f7b4a416c` | 5 behind | SAFE DELETE |
| `review/coneshell-v3-phase-b-gpt6-r1` | `528bbf3107b657e8790e36c8f819bb2ce73e371c` | 24 ahead / 3 behind | KEEP |

The eight branches marked safe have `ahead_by = 0` against current main. Their branch tips are already ancestors of main.

There is only one open PR in Kyouka-Reference: PR \#8.

### Important exception

Even after PR \#8 merges, do not immediately delete\:

`review/coneshell-v3-phase-b-gpt6-r1`

I found a Beta archived research document that references the branch by name\:

```text
https://github.com/ImaterialC/Kyouka-Reference/tree/review/coneshell-v3-phase-b-gpt6-r1/Coneshell_V3_Hardened_Research_Package
```

Deleting the branch would break that branch-based URL.

Keep it until the Beta reference is migrated to a fixed commit URL or another permanent location.

The eight old branches can be deleted after the normal open-PR and external-link checks.

---

# 5\. Cross-Repository Link Audit

Saya memeriksa 53 file dokumentasi/text Beta pada supplied baseline, termasuk\:

- `CDB_PHASE_B_STATUS.md`
- `README.md`
- `ROADMAP.md`
- `docs/research/CDB_10071800_RESEARCH_SYNTHESIS.md`
- `Issue #100`
- `PR #134`
- Archived Task C, D, dan E reports.

## 5.1 Directly linked Reference paths

| Beta source | Kyouka-Reference target | Treatment |
|--------|--------|--------|
| Issue \#100 | `Coneshell_V3_Qwen2_Code_Audit.md` | Must preserve |
| Issue \#100 | `2neon.txt` | Must preserve |
| Issue \#100 | PR \#8 | Keep PR |
| `CDB_PHASE_B_STATUS.md` | PR \#8 | Keep PR |
| `CDB_PHASE_B_STATUS.md` | Actions run `47189613762` | Preserve workflow run |
| `CDB_10071800_RESEARCH_SYNTHESIS.md` | PR \#8 | Keep PR |
| `CDB_10071800_RESEARCH_SYNTHESIS.md` | Actions run `47189613762` | Preserve workflow run |
| Beta archived Task C | `Coneshell_V3_Hardened_Research_Package/coneshell_v3.py` | Preserve commit-pinned source |
| Beta archived Task C | `Coneshell_V3_Hardened_Research_Package/test_coneshell_v3.py` | Preserve commit-pinned source |
| Beta archived Task C | `Coneshell_V3_Independent_RedTeam_Validation.md` | Preserve |
| Beta archived Task C/D | `Coneshell_V3_Qwen2_Code_Audit.md` | Preserve |
| Beta archived Task D | PR-head `GPT6_REVIEW.md` | Preserve commit-pinned document |
| Beta archived Task D | `.github/workflows/coneshell-v3-research.yml` | Preserve commit-pinned workflow |
| Beta archived Task E | `Coneshell_V3_Hardened_Research_Package/` | Preserve |
| Beta archived Task E | `review/coneshell-v3-phase-b-gpt6-r1` | Keep branch |
| Beta archived research | `2Qwen.txt` | Preserve |
| Beta archived research | `3qwen.txt` | Preserve |
| Beta archived research | `5qwen.txt` | Preserve |
| Beta archived research | `Qwen1.txt` | Preserve |

The historical Beta research documents also use the package's README, Phase B status, package contents, source checksum manifest, source code, and tests.

### What was not referenced

On the audited Beta main and inspected PR \#134\:

- Beta `README.md` does not directly link to Kyouka-Reference files.
- PR \#134's description refers to Kyouka-Reference PR \#8, but does not introduce additional direct root-file links.
- `CDB_PHASE_B_STATUS.md` links to PR \#8 and its workflow; its reference to the Qwen audit is not itself a separate direct-file hyperlink.

This distinction matters: references in archived Beta reports still count as dependencies even though they are not on the active startup path.

## 5.2 Exact safe-link policy

Because the companion repository is read-only in this task, do not move or rename these existing link targets yet\:

```text
2neon.txt
2Qwen.txt
3qwen.txt
5qwen.txt
Qwen1.txt
Coneshell_V3_Qwen2_Code_Audit.md
Coneshell_V3_Independent_RedTeam_Validation.md
```

Also retain\:

```text
review/coneshell-v3-phase-b-gpt6-r1
```

until Beta's branch-based reference is updated.

A GitHub filename rename does not create an automatic redirect to the new path.

A small root compatibility file could provide a pointer, but it does not preserve the old document's content for an application or agent that expects to read the original file. Keeping the original paths unchanged is the safest immediate option.

---

# 6\. Proposed Target Directory Structure

The final structure should make three operational roles immediately obvious, without deleting historical evidence.

I recommend\:

```text
Kyouka-Reference/
│
├── README.md
│
├── .gdrive-sync-filter
├── .github/
│   ├── FUNDING.yml
│   ├── scripts/
│   │   └── build_gemini_index.py
│   └── workflows/
│       └── backup-to-gdrive.yml
│
├── comms/
│   ├── BOARD.md
│   │
│   ├── 2026-12-03/
│   │   ├── 2026-12-03_GPT6_Project-Handoff.md
│   │   ├── 2026-12-03_Gemini_Coneshell-V3-Phase-A.md
│   │   ├── 2026-12-03_GPT6_Coneshell-V3-RedTeam.md
│   │   └── 2026-12-03_Qwen2_Coneshell-V3-Code-Audit.md
│   │
│   └── 2026-12-04/
│       ├── 2026-12-04_Operator_CDB-Acquisition-Stage-A.md
│       ├── 2026-12-04_Implementer_PR130-F1-F5-Closure.md
│       └── 2026-12-04_Implementer_PR130-F6-Closure.md
│
├── sandbox/
│   └── coneshell-v3/
│       ├── README.md
│       ├── PHASE_B_STATUS.md
│       ├── GPT6_REVIEW.md
│       ├── PACKAGE_CONTENTS.txt
│       ├── SHA256SUMS.txt
│       ├── TEST_RESULTS.txt
│       ├── LICENSE
│       ├── requirements.txt
│       ├── requirements-dev.txt
│       ├── coneshell_v3.py
│       └── test_coneshell_v3.py
│
├── sample/
│   ├── MANIFEST.md
│   └── [18 existing sample files]
│
└── archive/
    │
    ├── plans/
    │   ├── draft/
    │   ├── phase-0/
    │   ├── phase-0.5/
    │   └── masterplans/
    │       ├── original/
    │       ├── v1.2/
    │       ├── v1.3/
    │       ├── v1.4/
    │       ├── v1.5/
    │       ├── v1.6/
    │       └── v1.7/
    │
    ├── transcripts/
    │   ├── qwen/
    │   ├── gemini/
    │   ├── gpt/
    │   ├── perplexity/
    │   └── chat-dumps/
    │
    ├── beta-legacy/
    │   ├── images/
    │   └── reports/
    │
    └── reports/
        └── 2026-12-04/
            └── il2cpp/
```

The tree above represents the intended canonical structure. Existing cross-referenced root files should remain in place until their external links have been migrated.

## 6.1 Communication naming convention

All newly created active communications must follow\:

```text
<YYYY-MM-DD>_<AI>_<topic>.md
```

Examples\:

```text
2026-12-05_GPT6_Repository-Audit.md
2026-12-05_Gemini_Stage-A-Adjudication.md
2026-12-05_Qwen_0004-Format-Investigation.md
2026-12-05_GPT6_PR8-Review.md
```

Keep original report contents intact when moving them. Renaming should not become an excuse to rewrite research conclusions.

## 6.2 `comms/BOARD.md` blueprint

`BOARD.md` should become the single operational handoff for AI contributors.

Recommended status table\:

| Workstream | Current state | Next action |
|--------|--------|--------|
| Stage A acquisition | VERIFIED for Windows 10071800 | Record M4A acceptance in Beta |
| PR130 F1/F5/F6 | MERGED | Historical archive |
| Coneshell V3 candidate | Research sandbox / PR \#8 | Complete PR review |
| CDB Phase B Gate 1 | VERIFIED per Beta research adjudication | Retain synthetic-vector evidence |
| CDB Phase B Gate 2 | Qwen dual-implementation report; maintainer replay distinction unresolved | Adjudicate evidence level |
| CDB Phase B Gate 3 | OPEN | Full SQL reconciliation |
| CDB Phase B Gate 4 | OPEN | Independent exact-head security review |
| Phase C | NOT AUTHORIZED | Wait for all gates and explicit approval |
| `0004.cdb` | UNKNOWN | Independent format investigation |
| `0004.cdb.sig` | UNKNOWN | Determine role and runtime loading path |
| IL2CPP tooling | Out of Kyouka scope | Archive |

Each active report should additionally record\:

- Target repository and exact HEAD.
- Research date.
- Author/AI.
- Input file identity and platform.
- TruthVersion.
- SHA-256 values.
- Pinned external source commits.
- Evidence classification.
- Known limitations.
- Explicit next owner/action.

---

# 7\. README.md Blueprint

There is currently no top-level `README.md` in the Kyouka-Reference main tree.

That is a significant usability issue.

The root README should explain the repository within the first screen.

Suggested content\:

```markdown
# Kyouka Reference

Research, AI communication, experimental prototypes,
and reproducible samples for Kyouka Asset Explorer.

This repository is not the Kyouka application repository.

## Repository Roles

### 1. Sandbox
Runnable, isolated research prototypes.
No prototype is automatically a production Kyouka feature.

### 2. Sample Staging
Original samples remain under ./sample.
See sample/MANIFEST.md for hashes, sizes, origins,
platforms, and sample categories.

### 3. AI Communications
Current research decisions and cross-AI handoffs.
Start at ./comms/BOARD.md.

### 4. Historical Archive
Superseded plans, conversations, previous AI reports,
and historical project screenshots.
Preserved without modification.

## Current Research

- Stage A raw CDB acquisition: verified for Windows 10071800.
- Coneshell V3: research-only reader candidate.
- CDB Phase B: open.
- 0004.cdb: unsupported / unknown.
- Detached 0004.cdb.sig: unknown.
- CDB writer: not implemented.

## Evidence Classification

VERIFIED FROM FILE CONTENT:
Directly inspected source or report evidence.

SOURCE-VERIFIED:
Confirmed through pinned source comparison.

RESEARCHER-REPORTED:
Reported by an experimenter, not independently reproduced.

UNREAD / BINARY:
Raw binary contents have not been examined in the current audit.

## Important Restrictions

- No CDB writer or signature generator.
- No proprietary Cygames DLL.
- No game-data redistribution without appropriate rights.
- No Phase C integration without explicit approval.

## Starting Point

1. Read comms/BOARD.md.
2. Inspect the exact active research package.
3. Check its evidence and blockers.
4. Consult archive only when historical context is necessary.
```

---

# 8\. Repository Hygiene and Risk

## 8.1 Public repository exposure

(PUBLIC REPOSITORY - BINARY REDISTRIBUTION RISK)

GitHub metadata confirms\:

```text
private: false
visibility: public
license: null
default_branch: main
```

Therefore every file in `sample/` is publicly accessible.

This includes\:

- Raw CDB.
- `.sig`\.
- Split archive volumes.
- Unity AssetBundle samples.
- Historical screenshots and images.

The repository itself has no declared GitHub license.

The Coneshell research package contains its own MIT license, but that license applies to the relevant code attribution, not to game assets or Cygames content.

**Moving `sample/` or `beta/` into `archive/` does not make the contents private.**

If redistribution rights are not established, the safest option is to make the repository private or keep protected binary data outside the public repository, preserving hashes and synthetic fixtures for reproducibility.

## 8.2 Google Drive backup

`.gdrive-sync-filter` currently excludes Git internals and common local caches.

However, its binary exclusions are commented out\:

```text
# - *.zip
# - *.db
# - *.unity3d
```

The backup workflow performs an uncompressed `rclone sync`\.

Consequently, moving samples into archive does not remove them from Google Drive synchronization. The current filter includes them by default.

## 8.3 Gemini index generator

`.github/scripts/build_gemini_index.py` currently\:

- Includes `.md` and `.txt` content.
- Allows up to 200 KB per file.
- Has a 5 MB total text-bundle cap.
- Builds a repository file tree.
- Does not exclude `archive/` from its normal text collection.

Moving hundreds of historical documents into `archive/` without changing this script can flood the generated AI bundle with obsolete proposals and transcripts.

Recommended change\:

- Keep archive paths visible in `00_REPO_TREE.txt`\.
- Exclude historical archive contents from `01_ALL_CODE_BUNDLE.txt`\.
- Include current `comms/`, `sandbox/`, and sample manifest.
- Keep the existing total bundle cap.

This is a documentation/index behavior change, not a need to alter the actual historical files.

---

# 9\. Redundant ZIP Verification

Three ZIPs were examined using their central directories and extracted-file CRC32 comparisons against the corresponding tracked directories.

| ZIP | Extracted directory | Entry checks |
|--------|--------|--------|
| `Coneshell_V3_Hardened_Research_Package.zip` | `Coneshell_V3_Hardened_Research_Package/` | 10/10 matching |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts.zip` | `Kyouka_v2_MasterPlan_and_All_Phase_Prompts/` | 11/11 matching |
| `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.2.zip` | `Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.2/` | 11/11 matching |

The results strongly support that these are redundant archives of the existing folders.

However, the checks performed here use ZIP entry names and CRC32, not cryptographic SHA-256 comparison of every extracted member. Before permanent deletion, run `unzip -t`, extract to a temporary directory, and compare SHA-256 against the Git-tracked files.

### Special handling for Coneshell ZIP

Do not delete it based on the current comparison before PR \#8 is resolved.

PR \#8 changes the package contents and adds `GPT6_REVIEW.md`\.

Therefore, the ZIP on current `main` will no longer represent the updated candidate after PR \#8 merges.

It should either be rebuilt from the final sandbox directory or removed after verifying the updated package.

---

# 10\. Exact Safe Execution Sequence

The following sequence preserves the research evidence and external links.

No sequence below has been executed.

## Step 0 - Protect the baseline

Record\:

```text
main = 48ccee3a923f0e3eb4abcf4a456d25da7ad7adfa
```

Also record the exact SHA-256 of all 18 sample binaries before any reorganization.

Do not begin file movement until the baseline and branch status are captured.

## Step 1 - Complete PR \#8

1. Update `review/coneshell-v3-phase-b-gpt6-r1` against current main.
2. Rerun exact-head Windows and Ubuntu CI.
3. Reconcile the documented workflow run IDs.
4. Review the final 10-file diff.
5. Merge as a research-only sandbox candidate.

Do not authorize Phase C.

## Step 2 - Create the reorganization branch

Start from the resulting main.

Suggested name\:

```text
docs/reference-reorganization-20261205
```

## Step 3 - Create the three entry points

Add\:

```text
README.md
comms/BOARD.md
sample/MANIFEST.md
```

These should exist before anything moves.

## Step 4 - Move the Coneshell package

After PR \#8 is merged\:

```bash
git mv Coneshell_V3_Hardened_Research_Package \
       sandbox/coneshell-v3
```

Preserve all package files, including LICENSE and SHA256SUMS.

## Step 5 - Archive historical planning collections

```bash
git mv Draft archive/plans/draft
git mv "Phase 0" archive/plans/phase-0
git mv "Phase 0.5" archive/plans/phase-0.5
```

Move the seven master-plan directories into\:

```text
archive/plans/masterplans/
```

Keep their internal relative structure intact.

## Step 6 - Archive old Beta materials

```bash
git mv beta archive/beta-legacy
```

Preserve all 23 files unchanged.

## Step 7 - Move historical reports and conversations

Move the two PR130 closure reports into\:

```text
archive/reports/2026-12-04/stage-a/
```

Move the IL2CPP report into\:

```text
archive/reports/2026-12-04/il2cpp/
```

Move unreferenced historical chat logs to\:

```text
archive/transcripts/
```

Do not move the Beta-linked paths listed in Section 5 until their cross-repository references have been migrated.

## Step 8 - Move active communications

Move the M4A report, GPT6 handoff, Gemini revision, and active audit reports into appropriately dated `comms/` files.

Keep a root compatibility copy at every path that still has an external dependency.

Do not silently replace a full report with a pointer file and call that a successful link migration.

## Step 9 - Remove redundant ZIPs

After completing the archive and cryptographic hash comparisons, remove\:

```text
Coneshell_V3_Hardened_Research_Package.zip
Kyouka_v2_MasterPlan_and_All_Phase_Prompts.zip
Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.2.zip
```

For the Coneshell package, do this only after deciding whether a refreshed archive is necessary.

## Step 10 - Update Gemini indexing

Modify the index generator so that\:

- The tree still includes archive inventory and sizes.
- Historical archive text is excluded from the AI content bundle.
- Current comms and sandbox code remain indexed.
- Sample binary content is never mistaken for readable source.

## Step 11 - Validate zero-broken-link behavior

Before moving any remaining compatibility path\:

1. Scan all Markdown and text references in Kyouka-Reference.
2. Scan the 53 text/document files in the audited Beta baseline.
3. Preserve fixed-SHA GitHub URLs.
4. Preserve or migrate the Beta `review/...` branch URL.
5. Check old and new relative links.
6. Confirm all moved documents retain their original content hashes.
7. Confirm no external Beta link resolves to a missing path.

The companion repository must be updated in a separate, explicitly authorized change if links need migration there.

## Step 12 - Final validation

Require\:

- Sample SHA-256 unchanged across all 18 files.
- No binary modified.
- No report content silently changed.
- All archive directories present.
- All current communication documents discoverable from BOARD.
- Sandbox tests still pass.
- Gemini index generation successful.
- Link scan passes.
- GDrive filtering reviewed.
- Final diff shows moves and documentation/index changes only.

---

# 11\. Exact Branch Cleanup Recommendation

After PR \#8 and reorganization are complete, the following eight branch names are safe deletion candidates based on their current ancestry relationship with main\:

```text
audit/coneshell-v3-qwen2-code-audit
docs/kyouka-cdn-mining-mission
plan/kyouka-v1.6
plan/kyouka-v1.7
plan/kyouka-v2-v1.4-execution-lock
plan/kyouka-v2-v1.5-clean-execution
plan/v1.3-hardened-execution
research/coneshell-v3-hardened-reader
```

Before deleting each one\:

- Confirm the branch still has zero commits ahead of main.
- Confirm there is no newly opened PR.
- Confirm no CI or external document relies on its branch URL.

Retain\:

```text
main
review/coneshell-v3-phase-b-gpt6-r1
```

The review branch should remain available until Beta's branch-based reference is changed.

---

# 12\. Final Assessment for Gemini Neon

**Recommended ownership boundaries**

**Sandbox** (CLEAR)

One isolated Coneshell V3 research package.

---

**Sample staging** (CLEAR)

Preserve `sample/` and all 18 file paths. Add the manifest.

---

**AI communications** (NEEDS INDEX)

One dated naming convention, BOARD, and evidence status.

---

**Historical archive** (READY TO ORGANIZE)

Move old plans, transcripts, Beta images, and closed reports intact.

### Decisions that should not be lost

1\. **M4A is meaningful new evidence.** It records real live Windows acquisition of `0003.cdb`, `0004.cdb`, and the detached `.sig`, with size, manifest MD5, and independently checked SHA-256. Beta's Stage A status documentation should be synchronized.

2\. **0004 remains unknown.** Its successful acquisition does not establish its format. The detached `.sig` is not proven to be the embedded RSA signature used in the V3 reader.

3\. **IL2CPP research is unrelated to CDB verification.** Archive it, but do not use it as evidence of retail CDB signature checking.

4\. **PR \#8 should be resolved before moving its package.** GitHub reports a clean merge state, but its candidate must remain research-only.

5\. **Issue \#100 remains a gate.** SQL reconciliation and independent security review are still outstanding, and Phase C is not authorized.

6\. **The repository being public is a bigger risk than its folder organization.** Reorganization alone does not protect raw game data.

7\. **Preserve every Beta-dependent path.** In particular, keep the `review/...` branch and existing report paths until their references are migrated.

### Final audit disposition

(REORGANIZATION PLAN READY)

`Kyouka-Reference` memang memiliki struktur yang terlalu berorientasi pada histori percakapan dan versi perencanaan. Pemisahan menjadi `sandbox/`, `sample/`, `comms/`, dan `archive/` layak dilakukan.

Namun urutannya harus mengikuti dependensi PR \#8 dan cross-repository links, bukan sekadar memindahkan folder berdasarkan ekstensi atau nama file.

**Tidak ada file, branch, ZIP, atau PR yang dimodifikasi, dihapus, di-push, atau di-merge selama audit ini.**



---
Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)