# **Proposal: Priconne Character Translation Pipeline**

Menurut saya, proyek ini sangat memungkinkan direalisasikan, bahkan tanpa API AI berbayar.

Namun, saya menyarankan **jangan membuat sistem yang langsung membaca database lalu menyuruh AI menerjemahkan semuanya sekaligus**. Kita sebaiknya membangun sistem penerjemahan berbasis antrean (*translation pipeline*), dengan database sebagai sumber, AI sebagai penerjemah, dan script sebagai pengatur serta pemeriksa hasil.

Ada satu hal menarik dari penelitian repositori: sebagian fondasi yang kita butuhkan sebenarnya sudah tersedia di Kyouka.

## **1. Temuan awal dari repositori**

[【プリコネR】キョウカの評価/適正ランクと専用装備 | 星6キョウカの性能【プリンセスコネクト】 - ゲームウィズ](https://images.openai.com/static-rsc-4/JrTFzWXKOZ7JGrg0yjmpm64_tTXZPvGdxoDP7TWANzOA9KwfTcd275sRHlXBQMX7Z0tgU2vZNwXfUlDiZzq_r61CafboLyS7ubB8O3NmjoDYsil6FVPKA6ExyJwc7Qia37i06Y-rN_2m16IfLWVx1K5KC3WSDCkVAxVr_sCKsmo?purpose=inline)

[**Kyouka Asset Explorer Beta**](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta?utm_source=chatgpt.com)

Sudah memiliki Master DB search, pemetaan relasi Unit → Skill → Action, serta ekspor translation corpus ke JSON, CSV, dan TSV.

[SQLite IntelliView - Visual Studio Marketplace](https://images.openai.com/static-rsc-4/C5QGf4Ab3U3wqw34VVIKSY3N0qNZCs4iC8P3A_-orR75drWpUZKVLBPmTOHeN8DIUSefXj0WSmBmrQa6Vs4kIXuace06lwpv4QLzWZQW2jxGoCcbQASrX72E2K7eun2xa7m4zsscam5OPF1_PcJpib0434izmtn27yml-99S1zw?purpose=inline)

[**Kyouka Reference / master.db**](https://github.com/ImaterialC/Kyouka-Reference/blob/main/sample/master.db?utm_source=chatgpt.com)

Menjadi sumber data metadata. Dokumentasi teknis Kyouka mencatat bahwa snapshot database yang pernah diperiksa memiliki 465 baris `unit_data`.

[How to make quick progress in Princess Connect! Re: Dive - Rice Digital](https://images.openai.com/static-rsc-4/aTNViGODKyZ4cJNEaof-IZUDCQlhrJQi0FpnsgHLmtgaqsaKhKkjZuDhC81D33KuWuq310kZKp-tckqgcqfXbIcY-azFCtwkrYQ_-4JEB0Peqveo9rjVbuSZUH2HTg4cjy9dALNqOXt0lYFXjWe1wEl7LC76-Rna9ZF0pVYR4oE?purpose=inline)

[**PriconneRe-TL**](https://github.com/ImaterialC/PriconneRe-TL?utm_source=chatgpt.com)

Menjadi tujuan akhir: file terjemahan yang siap dipakai oleh XUnity.AutoTranslator dan patch game.

### **Yang sudah tersedia di Kyouka**

Saya menemukan beberapa hal yang sangat relevan:

- `src/translation_export.py` membuat entry terjemahan dengan ID stabil berdasarkan tabel, record, dan lokasi field.
- `src/master_db_translation.py` sudah bisa mengekspor seluruh teks Jepang dalam suatu kategori, bukan hanya 250 hasil pencarian yang terlihat di GUI.
- Kategori `Unit skills` sudah mempertahankan hubungan antara Unit, slot skill, skill ID, action ID, dan level replacement.
- Kategori `Homescreen dialogue` menggunakan `unit_comments`.
- Kategori `Guildhouse chibi chirps` menggunakan `room_unit_comments` atau tabel alternatifnya.
- GUI sudah memiliki fungsi **Export Category Corpus**.

Artinya, kita tidak perlu mengulang penelitian dan penulisan extractor dari nol.

Referensi implementasi:

- [translation_export.py](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/main/src/translation_export.py?utm_source=chatgpt.com)
- [master_db_translation.py](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/main/src/master_db_translation.py?utm_source=chatgpt.com)
- [metadata_catalog.py](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/main/src/metadata_catalog.py?utm_source=chatgpt.com)
- [Master DB technical documentation](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/main/docs/ledger/MASTER_DB.md?utm_source=chatgpt.com)

**Koreksi kecil tentang jumlah karakter:** angka 465 adalah jumlah baris `unit_data` pada snapshot yang didokumentasikan, bukan jaminan ada 465 karakter playable yang berbeda. Bisa ada varian karakter, bentuk khusus, atau jenis Unit lainnya. Karena itu, kita harus membuat inventaris berdasarkan ID dan klasifikasi aktual, bukan mengasumsikan semua baris merupakan karakter terpisah.

## **2. Arsitektur yang saya rekomendasikan**

## **Translation pipeline**

**Master DB**

Japanese text + identifiers + relationships

**Structured Translation Corpus**

JSONL / JSON, stable IDs, source context, provenance

**Translation Job Queue**

**AI Translator**

Japanese → English

**AI Reviewer**

Accuracy + consistency

**Validation & Approval**

Completeness, duplicates, formatting, glossary, QA

**XUAT Text Generator**

Generate exact Japanese=English mappings

**PriconneRe-TL Pull Request**

Reviewed, tested, ready to integrate

Ada pemisahan tanggung jawab yang penting:

**Script mengerjakan pekerjaan deterministik. AI mengerjakan pekerjaan bahasa.**

Jangan meminta AI menghitung sendiri apakah seluruh karakter sudah selesai, mencari sendiri apakah suatu skill termasuk karakter tertentu, atau mengubah struktur file sesuka hati. Semua itu seharusnya ditentukan oleh data dan script.

AI cukup menerima tugas yang jelas: menerjemahkan sekumpulan entry tertentu dengan konteks yang sudah disediakan.

## **3. Cara membagi data per karakter**

Saya menyarankan struktur kategori seperti berikut.

| Kategori                 | Sumber metadata                 | Isi yang diterjemahkan                               |
| ------------------------ | ------------------------------- | ---------------------------------------------------- |
| Profile                  | `unit_data`, `unit_profile`     | Nama, deskripsi karakter, profil                     |
| Homescreen               | `unit_comments`                 | Komentar saat karakter berada di homescreen          |
| Guildhouse               | `room_unit_comments`            | Komentar karakter di Guildhouse                      |
| Skills                   | `unit_skill_data`, `skill_data` | Nama dan deskripsi skill                             |
| Skill Effects            | `skill_action`                  | Deskripsi efek, buff, debuff, dan action             |
| Skill Variants           | `unit_skill_data_rf`            | Perubahan skill berdasarkan level                    |
| Character Story Metadata | `story_detail`                  | Judul dan informasi story yang terhubung ke karakter |

Ada dua hal yang perlu diperhatikan.

**Pertama, skill harus dikelompokkan lewat hubungan database, bukan sekadar angka ID.**

Contohnya:

```
Character: Kokkoro
Unit ID: 100101

Union Burst
  └── Skill ID: 12345
       ├── Name
       ├── Description
       └── Action IDs
            ├── Action 1
            └── Action 2

Main Skill 1
  └── Skill ID: 12346
       └── Effects
```

Relasi ini penting karena deskripsi efek sebuah skill bisa berada di tabel berbeda dari nama dan deskripsi skill itu sendiri. Selain itu, beberapa skill dapat digunakan oleh beberapa karakter. Data tersebut perlu tetap mempertahankan relasi aslinya.

**Kedua, metadata story tidak sama dengan seluruh dialog story.**

`story_detail` dapat digunakan untuk metadata dan judul story. Untuk dialog cerita yang sesungguhnya, kita perlu jalur ekstraksi asset Unity tersendiri. Jangan sampai kita mengira seluruh dialog karakter sudah tercakup hanya karena tabel metadata berhasil diekspor.

### **Struktur file yang saya inginkan**

Saya menyarankan keluaran seperti ini:

```
Translation/
├── Characters/
│   ├── 100101_Kokkoro/
│   │   ├── Profile.txt
│   │   ├── Homescreen.txt
│   │   ├── Guildhouse.txt
│   │   ├── Skills.txt
│   │   └── SkillEffects.txt
│   │
│   ├── 100102_Pecorine/
│   │   ├── Profile.txt
│   │   ├── Homescreen.txt
│   │   ├── Guildhouse.txt
│   │   ├── Skills.txt
│   │   └── SkillEffects.txt
│   │
│   └── ...
│
├── Shared/
│   ├── CommonSkills.txt
│   └── CommonCharacterTerms.txt
│
└── translation_manifest.json
```

Saya menyarankan nama folder menggunakan Unit ID, bukan nama karakter saja. Ini menghindari benturan ketika terdapat karakter dengan versi, kostum, atau varian berbeda.

## **4. Memahami batasan XUnity.AutoTranslator**

Ini bagian yang menurut saya paling penting sebelum kita membuat ribuan file.

Format dasarnya memang sederhana:

```
日本語の文章=English translation
```

Namun, XUAT memiliki parser sendiri. Ia juga mendukung regex translation melalui `r:` dan `sr:` serta format escape tertentu.

Referensi:

- [XUnity.AutoTranslator](https://github.com/bbepis/XUnity.AutoTranslator?utm_source=chatgpt.com)
- [TextHelper.cs — parser dan escaping](https://github.com/bbepis/XUnity.AutoTranslator/blob/master/src/XUnity.AutoTranslator.Plugin.Core/Utilities/TextHelper.cs?utm_source=chatgpt.com)

Contoh:

```
こんにちは=Hello
おはようございます=Good morning
```

Namun karakter khusus tidak boleh diproses secara sembarangan.

| Isi sumber           | Penanganan                                    |
| -------------------- | --------------------------------------------- |
| `=`                  | Escape menjadi `\=`                           |
| Backslash            | Escape menjadi `\\`                           |
| Newline              | Escape menjadi `\n`                           |
| Carriage return      | Escape menjadi `\r`                           |
| `//`                 | Harus ditangani sebagai escape inline-comment |
| `{0}`, `%s`, `{{A}}` | Pertahankan placeholder                       |
| `[FFBB00]`, `[-]`    | Pertahankan markup warna                      |
| Rich text tags       | Jangan diterjemahkan atau dihapus             |

Jadi generator harus membuat formatter XUAT sendiri dan melakukan pengujian round-trip terhadap parser, bukan sekadar menulis string lalu menambahkan tanda `=`.

### **Masalah yang lebih besar: duplicate translation key**

XUAT mencari file `.txt` secara rekursif dari direktori Translation. Jadi struktur subfolder seperti yang saya usulkan dapat digunakan.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



Tetapi ada konsekuensi penting.

XUAT menggunakan teks Jepang sebagai key pencarian translation. Artinya, file:

```
Characters/Kokkoro/Homescreen.txt
Characters/Pecorine/Homescreen.txt
```

bukan dua ruang terjemahan yang terisolasi. Semuanya masuk ke sistem pencarian terjemahan yang sama. Ketika key yang sama dimuat dengan terjemahan berbeda, salah satunya dapat menimpa yang lain berdasarkan proses pemuatan.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



Contoh:

```
Characters/Kokkoro/Homescreen.txt

よろしくお願いします=Please take care of me.
```

```
Characters/Pecorine/Homescreen.txt

よろしくお願いします=Nice to meet you!
```

Kedua kalimat Jepang sama. XUAT tidak otomatis tahu bahwa baris pertama milik Kokkoro dan yang kedua milik Pecorine.

**Solusi yang saya rekomendasikan:**

- Generator harus mendeteksi semua duplicate Japanese keys.
- Jika terjemahannya sama, satukan secara otomatis atau tandai sebagai shared translation.
- Jika terjemahannya berbeda, masukkan ke laporan konflik untuk ditinjau.
- Jangan membiarkan hasil generator bergantung pada urutan pemuatan file.

Ini juga alasan mengapa kita perlu membedakan *per-character organization* dengan *per-character runtime scope*. Yang pertama bisa dilakukan melalui folder. Yang kedua tidak otomatis tersedia hanya dengan membuat folder berbeda.

Untuk perbedaan konteks yang memang membutuhkan terjemahan berbeda, XUAT perlu mekanisme scope yang benar-benar sesuai dengan konteks game atau dibutuhkan pendekatan lain seperti asset swap. Jangan memaksakan satu key memiliki beberapa arti yang bertentangan.

## **5. Sistem penerjemahan AI yang berkesinambungan**

Ini bagian yang akan menentukan keberhasilan proyek.

Saya tidak menyarankan AI langsung mengedit file `.txt` produksi. Berikan AI pekerjaan yang lebih kecil dan terstruktur.

### **A. Translation database**

Buat sebuah sumber data terpusat dengan struktur seperti:

```
{
  "entry_id": "a8f3c12...",
  "unit_id": 100101,
  "character": "Kokkoro",
  "category": "homescreen",
  "source_table": "unit_comments",
  "record_key": "id=123;unit_id=100101",
  "field_path": "description",
  "source_text": "おかえりなさいませ。",
  "translation": "",
  "status": "new",
  "review_status": "pending"
}
```

`entry_id` mengambil prinsip yang sudah digunakan Kyouka. Ini sangat berguna karena kalau database diperbarui, kita bisa mengetahui apakah suatu entry memang baru atau hanya teks lama yang masih sama.

Status pekerjaan:

1. **NEW**

   Teks baru ditemukan dari database.
2. **DRAFTED**

   Sudah diterjemahkan AI.
3. **REVIEWED**

   Sudah diperiksa model kedua atau reviewer.
4. **APPROVED**

   Sudah dianggap benar dan konsisten.
5. **COMPILED**

   Sudah diubah menjadi format XUAT.

Entry yang belum `APPROVED` tidak boleh masuk ke file produksi.

Dengan ini, jika satu sesi Gemini berhenti, kuota habis, atau agent mengalami error, pekerjaan dapat dilanjutkan dari entry yang belum selesai.

### **B. AI menerima pekerjaan dalam batch**

Jangan mengirim 10.000 baris sekaligus.

Saya akan mulai dengan batch sekitar 30–80 entry, kemudian menyesuaikan berdasarkan panjang teks dan kemampuan model.

Contoh:

```
Batch 001
Character: Kokkoro
Category: Homescreen
Entries: 50

Batch 002
Character: Kokkoro
Category: Guildhouse
Entries: 37

Batch 003
Character: Kokkoro
Category: Skills
Entries: 42

Batch 004
Character: Pecorine
Category: Homescreen
Entries: 50
```

Satu batch menjadi satu pekerjaan yang dapat diberikan kepada AI.

AI menerima sumber, konteks, dan glossary. AI hanya mengembalikan hasil terjemahan dengan `entry_id` yang sama.

Contoh respons yang diharapkan:

```
[
  {
    "entry_id": "a8f3c12...",
    "translation": "Welcome home, Master."
  }
]
```

Script akan memeriksa bahwa:

- Semua `entry_id` dikenal.
- Tidak ada entry yang hilang.
- Tidak ada entry tambahan yang tidak diminta.
- Tidak ada placeholder atau markup yang berubah.
- Tidak ada terjemahan kosong.
- Tidak ada perubahan pada teks sumber.

Kalau format hasil AI salah, batch ditolak dan tidak masuk ke database terjemahan.

### **C. Satu penerjemah, satu reviewer**

Saya justru tidak menyarankan Gemini, ChatGPT, Qwen, dan Claude menerjemahkan setiap kalimat yang sama secara bersamaan.

Hasilnya sering kali memiliki gaya dan terminologi yang berbeda.

Lebih baik:

[Gemini – Google’s AI Assistant for Smart Conversations & Productivity – Daidu.ai](https://images.openai.com/static-rsc-4/ptJvxAnbpHSz9oKwhiZCWU9MTvmPl997rGrZd4wqTgvg18xJPt8X3ASwCANnmkTN4cvnMJqTW5csYg-Wx_SyU_pL6waVf_YLfxdwlsLklzd2H22udrktQ6oVGaeLOvjKRl8y4lJCZGtYV2I-4GwcwBjAGawfKX-wZYbv6TzRORU?purpose=inline)

**Gemini Pro — Primary Translator**

Penerjemah utama untuk batch bahasa Jepang → Inggris.

[File:ChatGPT-Logo.svg - Wikimedia Commons](https://images.openai.com/static-rsc-4/iIwQvt6lHcQFgj7BguLsxseHBBrUFkMcXG5YNkmFFW4lfJVJx4j903Vj6U7eh4G1RxYAM5rcotiwXgmy1bpDjVeUGauxGKEaWacWqJ6UawIltioycNX9Ru1jiDHQJ6b718nA6kh8GV93DvtXMfEhj4O5IYd7IWQ4fxKOZEoQ6CY?purpose=inline)

**ChatGPT — QA Reviewer**

Memeriksa akurasi, naturalness, dan kesesuaian konteks.

[Alibaba Launches Open Source Qwen Image Edit: A "ChatGPT Moment" for Images](https://images.openai.com/static-rsc-4/OtVKkLJG9OcXw1r1zXC89PVMuFbVS7drqe7sIWDWDYxuXoCRKvkuWs9kJcW2Nr_wW-XSX8Y4jMOVdixpgHT9WkWmU75CEY4o2jUMIwVnu9BNtEw_xfBTQf9FzUclEyNUqtgMqDKJ5TqxbLRwU0Q5P_yWJvX9M395uAipUk53LfM?purpose=inline)

**Qwen — Secondary Reviewer**

Digunakan untuk kasus sulit, ambiguitas, dan perbandingan istilah.

[GitHub 코파일럿 AI 코딩 라이선스 구독: Pro/Business 플랜 정품 보장](https://images.openai.com/static-rsc-4/eLjHBMbzNpunLWb5Zp2LEu5ihqSbRBmWja5idXhF7SSh_SPWWVWsrzshQDjB7I0BYfi_3hnAfY6DiOUCu6NQJUsACMKi7wgZjg7kg5RTXRv33uvf-UFmOYPhA-dqW9n0ebpDIyAWOj60dqcmGMigk2Zg2wFXSVAUowReGXDq4D4?purpose=inline)

**Copilot / Codex / Antigravity**

Membangun script, menguji validator, mengelola perubahan kode, dan membantu proses PR.

Tidak semua entry perlu diperiksa tiga model. Untuk dialog yang pendek dan jelas, satu penerjemah ditambah validator deterministik mungkin sudah cukup. Reviewer kedua lebih baik difokuskan pada skill effects, kalimat ambigu, humor, dan lore.

### **D. Buat glossary dan style guide**

Ini wajib untuk proyek sebesar ini.

Contohnya:

```
Princess Connect Re:Dive Translation Style Guide

Target language: English
Spelling: American English

Rules:
- Preserve established character names.
- Preserve skill names consistently.
- Preserve placeholders and formatting codes.
- Avoid literal translations that sound unnatural.
- Character dialogue should retain personality.
- Use concise UI-friendly English.
- Do not invent information not present in the source.
```

Glosarium juga harus mencatat nama karakter, nama skill, istilah game, gelar, dan transliterasi yang sudah dipakai dalam proyek PriconneRe-TL.

Dengan begitu, Kokkoro tidak diterjemahkan menjadi beberapa gaya bahasa berbeda hanya karena batch dikerjakan pada hari yang berbeda.

## **6. Bagaimana memanfaatkan instrumen AI yang Anda miliki?**

Menurut saya, **Antigravity adalah kandidat utama untuk mengendalikan keseluruhan proyek**, sedangkan Gemini Pro digunakan sebagai penerjemah utama.

Antigravity mendukung workspace multi-folder, Git worktrees, serta subagent untuk pekerjaan yang dipisahkan. Ada juga fitur Dynamic Workflows, meskipun ketersediaan beberapa fitur orchestration tergantung paket yang digunakan.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://antigravity.google\&sz=32)

Google Antigravity Docs



Saya akan menyusun workspace seperti ini:

```
Antigravity Workspace
│
├── Kyouka-Asset-Explorer-Beta/
│
├── Priconne-Translation-Workbench/
│
└── PriconneRe-TL/
```

Tugas masing-masing agent:

| Agent                | Pekerjaan                                |
| -------------------- | ---------------------------------------- |
| Main Orchestrator    | Membagikan tugas dan memantau progres    |
| Data Engineer        | Mengembangkan exporter dan pemetaan Unit |
| Translator           | Menerjemahkan batch                      |
| Translation Reviewer | Memeriksa hasil dan glossary             |
| XUAT Validator       | Memeriksa konflik dan format output      |
| GitHub Agent         | Menyusun PR dan ringkasan perubahan      |

Namun, jangan memberikan seluruh akses tulis kepada semua agent pada direktori yang sama. Gunakan worktree terpisah untuk pekerjaan paralel agar dua agent tidak mengubah file hasil yang sama.

### **Bagaimana dengan Gemini Task?**

Gemini Tasks menarik untuk pekerjaan berulang dan task yang membutuhkan beberapa langkah. Fitur Tasks dapat membantu mengelola pekerjaan serta menggunakan sumber terhubung yang tersedia. Namun, jangan mengasumsikan ia otomatis memiliki akses ke direktori lokal Antigravity atau dapat mengubah branch Git Anda tanpa integrasi yang sesuai.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://support.google.com\&sz=32)

Gemini Apps Help



Saya akan memakainya untuk tugas yang berdiri sendiri, misalnya:

- Memeriksa konsistensi terjemahan sebuah batch.
- Membandingkan istilah dengan glossary.
- Membuat laporan QA.
- Melakukan review terhadap sejumlah entry.

Sedangkan untuk membaca dan menulis file lokal serta mengelola proses repository, tetap gunakan Antigravity atau GitHub Copilot.

**Catatan mengenai API:** tidak adanya API berbayar bukan hambatan untuk membangun pipeline. Script Python tetap bisa melakukan seluruh pekerjaan ekstraksi, pembagian batch, penyimpanan, validasi, dan pembuatan file. Yang tidak bisa diasumsikan adalah bahwa login gratis ke aplikasi Gemini, ChatGPT, atau Claude otomatis memberi akses API. Gunakan antarmuka resmi yang tersedia dan kuota masing-masing akun; jangan membangun sistem berdasarkan scraping sesi login atau penggunaan cookie browser.

## **7. Bagaimana GitHub PR digunakan?**

Saya akan membuat tiga lapisan repository dengan tugas yang jelas.

| Repository                     | Isi                                                             |
| ------------------------------ | --------------------------------------------------------------- |
| Kyouka Asset Explorer          | Perbaikan fitur exporter, pemetaan Unit dan database            |
| Priconne Translation Workbench | Script pipeline, konfigurasi, glossary, prompt, laporan progres |
| PriconneRe-TL                  | File `.txt` hasil terjemahan yang sudah disetujui               |

Saya tidak menyarankan memasukkan seluruh database dan intermediate translation corpus ke dalam PriconneRe-TL. Repository tersebut sebaiknya hanya menerima hasil yang siap digunakan.

WorkBench bisa dimulai sebagai folder lokal terlebih dahulu. Setelah pipeline stabil, baru dibuat repository tersendiri. Database game dan asset mentah tidak perlu disalin ke repository publik.

### **Siklus pekerjaan setiap batch**

1. Script mengambil entry baru atau berubah dari database.
2. Script membentuk batch sesuai Unit dan kategori.
3. Agent mengirim batch ke AI translator.
4. AI reviewer melakukan pemeriksaan.
5. Script memvalidasi lalu menyimpan entry yang disetujui.
6. XUAT compiler membuat file `.txt`.
7. GitHub Agent membuat PR ke PriconneRe-TL.
8. QA melakukan pengecekan akhir sebelum merge.

Untuk ukuran PR, saya akan memulai dengan 3–5 karakter per PR pada masa pilot. Setelah prosesnya terbukti stabil, bisa dinaikkan menjadi 5–10 karakter per PR atau dibagi berdasarkan satu kategori, tergantung jumlah entry.

Contoh:

```
PR #1 - Kokkoro - Homescreen and Guildhouse
PR #2 - Kokkoro - Skills and Effects
PR #3 - Pecorine - Homescreen and Guildhouse
PR #4 - Pecorine - Skills and Effects
```

Dengan pola ini, satu PR gagal tidak membuat seluruh proyek terjemahan terhenti.

## **8. Tahapan realisasi yang saya rekomendasikan**

Saya tidak akan langsung menerjemahkan 400 karakter. Saya akan membuktikan pipeline terlebih dahulu.

Tahap 1

**Database Inventory & Coverage Audit**

Script membaca database dan menghasilkan laporan:

- Jumlah Unit ID dan klasifikasinya.
- Jumlah entry per kategori.
- Jumlah teks Jepang.
- Jumlah relasi skill/action.
- Duplicate source text.
- Entry tanpa hubungan karakter yang bisa dipastikan.

Output: inventory.json dan coverage.csv

Tahap 2

**Exporter Enhancement**

Pengembangan Kyouka agar dapat mengekspor data secara streaming per Unit ID dan kategori, termasuk skill dan action yang terkait.

Ini juga harus mengatasi batasan ekspor Specific Unit (ID) saat ini yang mengandalkan hasil pencarian yang tampil di GUI.

Output: corpus JSONL dengan provenance dan stable ID

Tahap 3

**Translation Workbench & XUAT Compiler**

Membuat sistem batch, status pekerjaan, glossary, prompt template, duplicate checker, formatter, serta validator XUAT.

Output: antrean penerjemahan dan file `.txt` tervalidasi

Tahap 4

**Pilot Translation**

Pilih tiga karakter:

- Satu karakter dengan struktur data relatif sederhana.
- Satu karakter yang memiliki beberapa varian.
- Satu karakter dengan relasi skill/action yang cukup kompleks.

Terjemahkan Homescreen, Guildhouse, dan Skills. Masukkan hasil ke game dan periksa apakah teks benar-benar tertangkap oleh XUAT.

Tahap 5

**Continuous Production**

Mulai menerjemahkan seluruh roster melalui batch berkelanjutan. Setiap batch menghasilkan PR tersendiri dengan laporan coverage, konflik, dan status review.

Output: pertumbuhan bertahap translation repository

Tahap 4 tidak boleh dilewati. Teks yang ada di Master DB belum tentu sama persis dengan teks yang diterima XUAT ketika game berjalan. Ada teks yang dapat diubah, diberi placeholder, disusun ulang, atau berasal dari asset gambar. Kita perlu membuktikan setidaknya tiga kategori benar-benar bekerja di dalam game sebelum memproduksi ratusan file.

## **9. Contoh prompt penerjemah**

Ini contoh instruksi dasar yang nantinya ditempelkan pada setiap batch AI.

# Princess Connect Re:Dive — Translation Batch

You are a Japanese-to-English game localization translator for Princess Connect! Re:Dive.

## Objective

Translate the supplied Japanese entries into natural, contextually accurate English suitable for the existing PriconneRe-TL project.

## Context

Each entry contains:

- entry_id
- character / Unit ID
- category
- source_table
- field_path
- source_text
- contextual metadata

Use the supplied context to understand the character, skill, action, or dialogue.

## Translation Rules

1. Preserve every entry_id exactly.
2. Translate only source_text.
3. Do not invent context or information absent from the source.
4. Use natural English rather than mechanically literal translations.
5. Preserve the character's established personality and voice.
6. Follow the supplied glossary and terminology rules.
7. Maintain consistency with existing PriconneRe-TL translations.
8. Keep translations concise where the source is UI text.
9. Preserve all placeholders, numbers, identifiers, color tags, rich-text tags, and formatting markers.
10. Never remove or modify formatting tokens such as {0}, {{A}}, %s, [FFBB00], [-], or escaped newlines.
11. Do not turn ordinary text into XUnity regex directives.
12. When the source is ambiguous, flag it for review rather than inventing a translation.

## Required Output

Return only a JSON array.

Every input entry must appear exactly once, with:

- entry_id
- translation
- review_note (empty string when no concern exists)

Do not omit, duplicate, rename, or invent entry IDs.

Do not generate XUnity .txt files. The downstream compiler handles formatting and escaping.

## Quality

Prioritize semantic accuracy, character voice, terminology consistency, and preservation of game formatting over stylistic creativity.

Prompt ini akan menjadi template umum. Setiap batch nanti juga akan menerima glossary, character context, dan kategori khusus.

## **10. Rekomendasi akhir saya**

Dari semua pendekatan yang tersedia, saya memilih kombinasi berikut:

## **Recommended setup**

**Kyouka**

Existing foundation

Ekstraksi metadata, relasi karakter, skill, dan ekspor corpus.

**Python Translation Workbench**

Build this

Pembagian batch, persistent progress, duplicate detection, validation dan XUAT compiler.

**Gemini Pro + ChatGPT**

Use existing access

Satu sebagai penerjemah utama, yang lain sebagai reviewer.

**Antigravity**

Main orchestrator

Mengelola pengembangan, file lokal, agent, pengujian, dan batch workflow.

**PriconneRe-TL**

Final destination

Hanya menerima terjemahan yang sudah lulus validasi dan review melalui PR.

Ada satu poin yang ingin saya tekankan: **jangan menjadikan GitHub PR sebagai sistem antrean penerjemahan. Jadikan translation database sebagai sumber status pekerjaan, sementara PR menjadi mekanisme publikasi hasilnya.**

Dengan cara ini, kita tidak harus menerjemahkan semua karakter dalam satu proyek besar. Kita dapat menghentikan pekerjaan kapan saja, mengganti model AI, meneruskan batch yang tertunda, memperbarui metadata, dan tetap mempertahankan progres yang sudah selesai.

Saya belum memeriksa isi binary `master.db` secara langsung karena ukuran respons file melebihi batas pengambilan konten. Jadi jumlah aktual entry, kategori yang tersedia pada snapshot tersebut, dan hubungan yang belum tercakup masih perlu dibuktikan melalui inventory script. Rancangan di atas didasarkan pada source code dan dokumentasi Kyouka yang berhasil diperiksa.

**Urutan eksekusi paling tepat menurut saya adalah memulai dari Tahap 1 dan Tahap 2, bukan langsung membangun AI translator.** Kita perlu tahu persis apa yang akan diterjemahkan, siapa pemilik datanya, dan bagaimana output-nya akan dikenali oleh XUAT sebelum mengotomatisasi pekerjaan bahasa.

If you want, I can:

- Rancang script ekstraksi terstruktur
- Buat protokol batch terjemahan AI
- Susun kerangka kerja QA terjemahan AI