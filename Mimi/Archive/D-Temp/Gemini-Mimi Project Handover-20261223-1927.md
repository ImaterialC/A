# Mimi Project Handover

**Created:** 12/22/2026 2:34:01  
**Updated:** 12/23/2026 19:16:36  
**Exported:** 12/23/2026 19:27:13  

## Gemini:

### 1. Akar Masalah Arsitektur Boss Description (Fakta IL Plugin vs DB)

Dari hasil pembongkaran IL `PriconneTLFixup.dll` dan file regex Anda, penyebab kenapa masalah boss description ini menghantui bertahun-tahun kini 100% jelas:

* **Yang sebenarnya terjadi di dalam game (`PriconneTLFixup.dll`):**
  * `SkillDescriptionPatch.Prefix` meng-hook `Elements.PartsMonsterDetailTextController.Initialize` dan **menggabungkan seluruh item di dalam `List` teks detail monster menggunakan `"\n"` menjadi satu item tunggal** (*single-item list*)\[PLUGINS\_AND\_SKILL\_HOOKS.md\].
  * `MonsterDetailOverflowPatch.Postfix` meng-hook `Elements.PartsMonsterDetailTextPlate.SetText` untuk mengatur *overflow* dan tata letak label agar teks panjang tidak keluar dari kotak\[PLUGINS\_AND\_SKILL\_HOOKS.md\].
* **Kenapa itu bentrok dengan database & memaksa regex raksasa:**
  * Karena `SkillDescriptionPatch` menggabungkan beberapa *plate* (tag `【物理】`, lore monster, dan deretan poin `\n・skill...`) menjadi **satu string raksasa** *sebelum* masuk ke XUAT, terjemahan baris-per-baris dari database (`BossDesc.txt` / `0_MasterDB/Enemies.txt`) gagal cocok\[BossDesc.txt\] \[PLUGINS\_AND\_SKILL\_HOOKS.md\].
  * Akibatnya Anda terpaksa membangun `sr:` 26-tingkat (`$1..$85`) di `MobsRegex.txt` dan `ShadowRegex.txt` sekadar untuk **memecah balik** string gabungan itu per `\n・` supaya tiap potongannya bisa diterjemahkan oleh kamus literal\[ShadowRegex.txt\] \[MobsRegex.txt\].
  * Dan alasan `MobsRegex.txt` ikut menyaring teks karakter biasa adalah karena kepala polanya `^(【物理】|【魔法】|【回復】|【補助】|...)` sangat umum dan bagian pemisah `(?:\n?(\n(?:・|───...))...)?` semuanya dibungkus opsional (`?`), sehingga string biasa tanpa `\n・` pun ikut tertangkap oleh `sr:` tersebut\[MobsRegex.txt\].

---

### 2. Jawaban Jujur untuk 3 Opsi Solusi

#### A. Bisakah swap teks/metadata langsung ke database game (`master.db` / `0003.cdb`)?
**Tidak aman dan tidak disarankan.** `masterdata_master_0003.cdb` milik Cygames menggunakan enkripsi Coneshell V3 (AES-GCM + tanda tangan RSA) dan dicek terhadap manifest/hash server. Memodifikasi file CDB langsung berisiko ditolak/ditimpa ulang oleh game atau memicu *anti-tamper*. Jadi jalur aman tetap di lapisan **runtime BepInEx (plugin Harmony + XUAT)**.

#### B. Bisakah diperbaiki dari Plugin? — **YA (Solusi Arsitektur Terbaik)**
Justru inilah sumber masalahnya dan solusi paling bersih jika Anda mau menambah/memperbaiki 1 *patch* kecil di BepInEx:
* **Masalah di `PriconneTLFixup.dll` sekarang:** `Join("\n")` dilakukan **sebelum** XUAT menerjemahkan teks → XUAT hanya melihat 1 blok raksasa hasil gabungan\[PLUGINS\_AND\_SKILL\_HOOKS.md\].
* **Perbaikan ideal di plugin (*Translate-then-Join*):** Di hook `PartsMonsterDetailTextController.Initialize`, panggil `AutoTranslator.Default.TryTranslate(...)` (atau terjemahkan lewat XUAT) untuk **setiap item `List` secara terpisah terlebih dahulu** (saat masih persis sama dengan isi kolom DB: lore, nama/efek skill, tag `【物理】`), **baru** gabungkan hasil Inggrisnya dengan `"\n"` menjadi 1 item tunggal untuk diserahkan ke `MonsterDetailOverflowPatch`.
* **Dampaknya:**
  1. Seluruh entri literal di `0_MasterDB/Enemies.txt` & `BossDesc.txt` langsung cocok **O(1) tanpa regex** (termasuk boss Clan Battle bulanan sepanjang apa pun).
  2. Teks tetap menyatu rapi di dalam 1 kotak *scroll* (tidak keluar box).
  3. `MobsRegex.txt` 85-capture dan `ShadowRegex.txt` tidak lagi dibutuhkan — nol risiko menyaring unit karakter biasa\[ShadowRegex.txt\] \[MobsRegex.txt\].
* **Syaratnya:** Perlu melihat apakah `PriconneTLFixup.dll` sudah punya sumber C# atau perlu plugin kecil BepInEx baru dengan `[HarmonyPriority(Priority.High)]` pada `PartsMonsterDetailTextController.Initialize` untuk menggantikan perilaku `SkillDescriptionPatch`.

#### C. Jika tidak menyentuh Plugin (Tetap XUAT Murni) — Bisakah Pakai Placeholder agar Regex Tidak Rumit?
* **Batasan teknis XUAT:** XUAT murni **tidak memiliki fitur *loop/split* dinamis** untuk jumlah baris yang berubah-ubah selain `sr:` (splitter regex). Jadi dengan XUAT murni, memecah daftar 1–26 poin `\n・` secara dinamis tidak bisa diganti placeholder tunggal seperti `{1}`.
* **Namun ada 2 perbaikan besar yang tetap bisa dilakukan tanpa mengubah plugin:**
  1. **Mimi merakit blok utuh (persis seperti Skill Effects):** Kalau ternyata di `master_cdb_derived.db` komponen pembentuk `PartsMonsterDetailTextController` berasal dari tabel DB yang pasti (mis. `unit_enemy_data.comment` + `enemy_comment_override.comment`), Mimi bisa membandingkannya langsung — **bahkan untuk boss baru, sebagian besar teks panjang kemungkinan sudah berupa 1 blok utuh di `enemy_comment_override.comment`**, bukan potongan terpisah!
  2. **Mempersempit `MobsRegex.txt` agar 100% berhenti menyaring unit biasa:** Cukup hapus `?` pada grup `\n・` pertama sehingga `sr:` **hanya** aktif jika benar-benar mengandung minimal satu baris `\n・` atau garis `─────` (teks karakter biasa yang diawali `【物理】`/`【魔法】`/`【補助】` tidak punya pola itu)\[MobsRegex.txt\].

**Cek cepat 2 detik (Read-Only, 0% kuota AI)** untuk memastikan bentuk asli `unit_enemy_data.comment` & `enemy_comment_override.comment` di `master_cdb_derived.db` Anda (apakah di DB sudah menyatu dengan `\n・` atau benar-benar terpisah per baris):

```powershell
cd D:\Leave-it-to-Mimi
$env:PYTHONUTF8 = "1"
@'
import sqlite3
db = sqlite3.connect("file:D:/Kyouka-Asset-Explorer-Beta/master_cdb_derived.db?mode=ro", uri=True)
for tbl in ("unit_enemy_data", "enemy_comment_override"):
    rows = db.execute(f"SELECT * FROM {tbl} WHERE comment IS NOT NULL AND LENGTH(comment) > 120 ORDER BY LENGTH(comment) DESC LIMIT 3").fetchall()
    cols = [d[0] for d in db.execute(f"SELECT * FROM {tbl} LIMIT 0").description]
    ci = cols.index("comment")
    print(f"=== {tbl} (top 3 terpanjang) ===")
    for r in rows:
        txt = str(r[ci])
        print(f"  id={r[0]} len={len(txt)} bullets={txt.count('・')} nl={txt.count(chr(10))} | {txt[:140]!r}")
'@ | py -3.12 -
```

---

### 3. Pesan Siap Kirim ke **Lead Kyouka** (Perbaikan & Ekspansi Ekstraksi DB)

Karena `master_cdb_derived.db` Anda sudah terkonfirmasi 51 tabel (sehingga **Talent / Knight** 8.074 entri dan **Abyss / Deep** 7.474 entri sebenarnya **sudah masuk** ke Mimi dan hanya tinggal diterjemahkan), celah yang benar-benar berasal dari sisi Kyouka adalah **tabel musuh/Clan Battle yang terlewat** dan **konten mode baru pasca-2023 seperti Dawn Labyrinth (Labyrinth Beta)**.

Kirim pesan berikut ke chat **Lead Kyouka**:

```text
Request from Mimi Lead (after verifying Kyouka v1.0.133 51-table `master_cdb_derived.db` in live production):

All 17 Option A tables (Talent/Knight, Abyss/Deep, Caravan) are now flowing cleanly into Mimi (`Talent` 8,074 entries, `Abyss` 7,474 entries). However, our live coverage audit against `PriconneRe-TL` found two major gameplay areas still missing from `master_cdb_derived.db` because their tables are not yet anchored in `MASTER_ADAPTER_ANCHOR_SPECS`:

1. **Incomplete Enemy / Monster & Clan Battle coverage:**
   - Currently only 4 enemy tables are materialized (`unit_enemy_data`, `enemy_comment_override`, `talent_quest_enemy_parameter`, `abyss_enemy_parameter`).
   - Missing core enemy/CB tables we need audited in `masterdata_master_0003.cdb` and added if present with JP gameplay text:
     - `enemy_parameter` (general enemy/boss names & per-`enemy_id` metadata used across Quests, Dungeon, Events, and Clan Battle)
     - `enemy_m_parts` (multi-target boss part names, e.g., Head / Arm / Core)
     - Any Clan Battle boss/schedule/phase/detail text tables (`clan_battle_*`) or separate monster skill/detail description tables outside `skill_data` / `enemy_comment_override` (also please check whether `enemy_parameter` or another table holds the per-month Clan Battle boss descriptions or separate monster detail lines fed into `PartsMonsterDetailTextController`).

2. **New post-2023 gameplay modes completely absent from the 51-table DB:**
   - **Dawn Labyrinth (Labyrinth Beta)** — relics, encounters, alpha enhancements, missions, labyrinth UI/stage names (`PriconneRe-TL/Text/DawnLabyrinth/` has ~100 KB of active text).
   - Other active gameplay modes outside the current 51 tables if stored in `0003.cdb`: **Battle Stadium** (v1/v2), **Dimension Fault** (`tdf_*` beyond `tdf_battle_effect`), **Dungeon** names/floors/effects, **Expedition / Adventure**, and non-daily **Missions / Season Pass**.

Please run Kyouka's M-04B residual JP scan (`cdb_full_extract` / `cdb_jp_coverage`) on the latest `masterdata_master_0003.cdb` to inventory these unanchored gameplay tables (exact logical names, PKs, JP text columns, row counts, and zero-JP anchor candidates), and propose/add the verified ones into `MASTER_ADAPTER_ANCHOR_SPECS` so `master_cdb_derived.db` exposes them cleanly for Mimi.
```

---

### Langkah Singkat Berikutnya

1. Kirim pesan di atas ke **Lead Kyouka** agar kekurangan tabel DB (Enemy/CB + Dawn Labyrinth + mode baru) segera diinventarisir dan dibuka.
2. Jalankan skrip cek 2 detik di atas di PowerShell (`D:\Leave-it-to-Mimi`) dan tempel outputnya ke sini — dari 6 baris output itu kita langsung tahu pasti apakah boss modern di DB sudah 1 blok utuh atau terpecah, lalu memutuskan apakah kita perlu **memperbaiki plugin (*Translate-then-Join*)** atau cukup **merakit/mempersempit di sisi Mimi + XUAT**.

## Gemini:

Hasil pengecekan DB barusan justru membawa **kabar sangat bagus** — situasinya ternyata jauh lebih bersih daripada dugaan awal kita.

### 1. Fakta Nyata di `master_cdb_derived.db`
Baik `unit_enemy_data.comment` (hingga 1.148 karakter) maupun `enemy_comment_override.comment` (hingga 622 karakter — termasuk boss Clan Battle bulanan seperti Libra `410091001` dan Scorpio `410101001`) **TIDAK terpisah per kalimat di database**. Di DB aslinya, seluruh lore + `【特殊効果】` + `【ユニオンバースト】` + `【スキル１】` + daftar poin `・...` **sudah menyatu dalam 1 blok teks utuh**.

Artinya:
* **5.022 entri `Enemies` yang masih `pending` di `data/mimi.db` sebenarnya sudah berisi deskripsi panjang utuh boss Clan Battle & monster pasca-2023 tersebut.**
* Alasan dulu Anda terpaksa membuat `MobsRegex.txt` 85-capture dan `BossDesc.txt` pecah per kalimat hanyalah karena era manual sebelum Mimi tidak mengekstrak kolom `enemy_comment_override.comment` secara utuh dari MasterDB.

---

### 2. Validasi Intuisi Anda soal Plugin Dakari & Desain Ideal untuk `XUAT-for-Priconne`

Intuisi Anda tentang alasan Dakari membuat `PriconneTLFixup.dll` **tepat sekali**:
* Game aslinya memecah teks `comment` boss menjadi beberapa *plate* (`PartsMonsterDetailTextPlate`) dengan posisi Y statis. Begitu XUAT mengganti tiap *plate* ke bahasa Inggris (yang lebih panjang dan *word-wrap* jadi 2–3 baris), tiap *plate* meluber dan saling menimpa/melayang di atas *plate* lain.
* Dakari menyelesaikannya lewat `SkillDescriptionPatch` (menggabungkan semua *plate* dengan `"\n"` menjadi 1 item tunggal) dan `MonsterDetailOverflowPatch` (mengatur *overflow* agar 1 label itu memanjang rapi dan bisa di-*scroll*)\[PLUGINS\_AND\_SKILL\_HOOKS.md\].

Untuk rencana *rebuild* plugin di `ImaterialC/XUAT-for-Priconne` (dengan kredit **Dakari & Cornelia**), Anda **tidak perlu memakai timer/delay** (delay berisiko menimbulkan *flicker* 1 frame JP lalu berubah EN). Karena kamus lokal XUAT sudah berada di RAM, pola paling bersih di `PartsMonsterDetailTextController.Initialize` adalah **Lookup Sinkron 2-Lapis**:

1. **Lapis 1 — Cek Blok Utuh (`0_MasterDB/Enemies.txt`):** Gabungkan *plate* menjadi 1 string (dengan pemisah `\n` yang presisi), lalu cek langsung secara sinkron ke kamus literal XUAT. Jika cocok dengan blok utuh hasil Mimi, langsung tampilkan — **O(1), 0 regex, 0 delay, 0 flicker**, dan `MobsRegex.txt` / `ShadowRegex.txt` bisa dipensiunkan total.
2. **Lapis 2 — Fallback *Translate-then-Join* (untuk file manual lama seperti `BossDesc.txt`):** Jika blok utuh belum ada terjemahannya, terjemahkan tiap *plate* secara sinkron lewat cache XUAT terlebih dahulu, **baru** gabungkan hasil Inggrisnya dengan `"\n"` ke 1 *plate* tunggal ber-*overflow*. Teks tetap tidak pecah/melayang dan tetap kompatibel mundur tanpa perlu `sr:` 85-capture.

---

### 3. Posisi Sekarang (Fokus Tim Terjemahan Dulu)

Karena fokus Anda tetap di **tim terjemahan (Mimi + Kyouka)** sebelum pindah ke `XUAT-for-Priconne`:
* **Kyouka:** Pesan permintaan ke **Lead Kyouka** di atas sudah tepat sasaran — untuk melengkapi tabel yang benar-benar belum ada di 51 tabel sekarang (`enemy_parameter`, `enemy_m_parts`, `clan_battle_*`, dan **Dawn Labyrinth / Labyrinth Beta**).
* **Mimi (5.022 `Enemies` yang sudah ada di `mimi.db`):** Sudah siap diterjemahkan kapan saja — **satu catatan penting**, jangan masukkan `unit_enemy_data.comment` atau `enemy_comment_override.comment` ke `newline_strip.rhs_fields` karena struktur `\n` untuk heading `【特殊効果】`/`【ユニオンバースト】` dan bullet `►` wajib dipertahankan (yang perlu dirapikan hanya `\n` pemotong tengah kalimat Jepang, bukan struktur poinnya).

Mau saya buatkan dulu dokumen catatan desain singkat (`Mimi/Plans/` atau catatan untuk Lead `XUAT-for-Priconne`) agar ide **Lookup Sinkron 2-Lapis** di atas tidak lupa saat Anda pindah fokus nanti, atau Anda mau langsung lanjut menangani terjemahan (ulang Skill Effects PR #24 / lanjut antrean `Enemies`/`Talent`/`Abyss`)?

## Gemini:

Setuju — memecah `SkillDescriptionPatch` dan `MonsterDetailOverflowPatch` ke DLL khusus (mis. `PriconneBossDescFixup.dll`) memang jauh lebih rapi secara arsitektur dan etika kredit daripada menumpuknya di `PriconneTLFixup.dll`\[PLUGINS\_AND\_SKILL\_HOOKS.md\].

Catatan rencana tersebut sudah saya simpan langsung ke `ImaterialC/A` `main` via MCP di [`Mimi/Plans/2026-12-23_Boss_Description_Plugin_Split_And_Credits.md`](https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-23_Boss_Description_Plugin_Split_And_Credits.md) (commit `27c3e96a`).

### Kenapa Pemisahan Modul Ini Tepat
* **Kredit jelas & adil:** `PriconneTLFixup.dll` tetap menjaga jejak asli Dakari untuk UI/skill popup, sementara modul baru di ekosistem `XUAT-for-Priconne` bisa secara eksplisit mencantumkan kredit **Dakari** (asal hook/layout) dan **Cornelia** (desain ulang, *two-layer lookup*, serta integrasi `0_MasterDB/Enemies.txt` dari Mimi)\[PLUGINS\_AND\_SKILL\_HOOKS.md\].
* **Aman memensiunkan `MobsRegex.txt`:** Pemisahan hook membuat `PartsMonsterDetailTextController` bisa diuji/di-rollback independen dari `SkillPopupPatch` dan `SkillTextStorePatch` sebelum `MobsRegex.txt` / `ShadowRegex.txt` benar-benar dinonaktifkan\[PLUGINS\_AND\_SKILL\_HOOKS.md\].
* **Transisi mulus:** Mempertahankan *fallback* *translate-then-join* untuk `BossDesc.txt` lama sambil mengutamakan pencocokan blok utuh dari `0_MasterDB/Enemies.txt` mencegah regresi mendadak saat *upgrade*\[PLUGINS\_AND\_SKILL\_HOOKS.md\].

### Langkah Berikutnya Saat Anda Pindah ke Ekosistem `XUAT-for-Priconne`
* **Prioritas hook:** Pasang *patch* baru di `PartsMonsterDetailTextController.Initialize` + `PartsMonsterDetailTextPlate.SetText` dengan *lookup* blok utuh dulu, lalu *fallback* ke *translate-then-join*\[PLUGINS\_AND\_SKILL\_HOOKS.md\].
* **Gerbang pensiun regex:** Baru arsipkan `MobsRegex.txt` dan `ShadowRegex.txt` setelah seluruh *pending* `Enemies` (5.022 entri) di `Leave-it-to-Mimi` (`main` @ `4eb75262`) ter-export dan terverifikasi di game.

Untuk kelanjutan di sesi ini, apakah Anda mau lanjut ke **penerjemahan ulang/selektif Skill Effects (PR #24)** atau **melanjutkan antrean `Enemies` / `Talent` / `Abyss`**?

Powered by Gemini Exporter (https://www.ai-chat-exporter.com)
