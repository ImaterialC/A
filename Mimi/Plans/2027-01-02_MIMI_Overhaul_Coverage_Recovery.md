# Perombakan Mimi untuk pemulihan otomatis dan cakupan 100%

Mimi harus melacak setiap teks yang wajib diterjemahkan hingga ada bukti bahwa terjemahannya tersedia bagi pemain. Jika proses terhenti, pengguna harus bisa melihat apa yang tertinggal, penyebabnya, dan bagaimana Mimi akan melanjutkannya.

## Ruang lingkup

- **Cakupan 100% hingga tampilan dalam game.** Telusuri sumber, ekstraksi, terjemahan, ekspor, aturan literal dan regex, perakitan teks modular, hingga hasil yang dilihat pemain. Selama ada jalur wajib yang belum terbukti, Mimi harus melaporkan cakupan belum lengkap.
- **Pemulihan otomatis.** Simpan hasil yang valid, pisahkan kegagalan yang dapat diidentifikasi, dan lanjutkan pekerjaan lain. Pulihkan kasus lama dan baru tanpa kehilangan riwayat atau mengulang pekerjaan yang sama tanpa kemajuan.
- **Rekonsiliasi 92 kelompok konflik.** Lacak setiap kelompok awal sampai seluruh kunci yang dibutuhkan memiliki hasil terverifikasi. Catat hubungan dengan kelompok awal saat satu templat menghasilkan beberapa kunci.
- **Kasus regresi monster.** Periksa deskripsi Sagittarius, Skill 2 fisik, Skill 3 sihir, dan Skill 5 Mesarthim secara terpisah. Sertakan slot di atas empat dan metadata `disp_order`.

## Titik awal

Pemeriksaan awal pada snapshot Mimi `10072000` menemukan 10.803 kasus terbuka. Angka ini menghitung baris kasus. Jumlah kunci yang hilang dari hasil akhir masih perlu diukur.

| Alasan | Kasus terbuka | Hal yang perlu dibuktikan |
|---|---:|---|
| `CONFLICT_UNRESOLVABLE` | 10.757 | Seluruh 92 kelompok awal terlacak, termasuk setelah pemisahan berdasarkan nomor skill. |
| `ASSIGNMENT_HOLD` | 40 | Setiap kasus punya jalur tindak lanjut yang dapat dijalankan. |
| `INVALID_ENEMY_SLOT` | 6 | Urutan tampilan dan nomor skill cocok dengan cara game menyusun teks. |

Skill `3003036` sudah berstatus `REVIEWED`, tetapi kunci mandiri `【スキル５】\n・前から敵１体に魔法ダメージ` tidak ditemukan di `Enemies.txt`. Teks yang sama muncul di dalam tiga deskripsi panjang. Kemunculan itu belum membuktikan bahwa game dapat menemukan terjemahan saat meminta Skill 5 saja.

Dari 92 kelompok awal, 87 merupakan konflik literal, 4 konflik `template_regex` pada `caravan_buddy`, dan 1 konflik nama yang diatur glossary V4. Empat anggota kelompok nama belum memiliki baris terjemahan. Inventaris perlu mencakup anggota tersebut agar semuanya dapat ditelusuri.

Di luar hitungan kasus terbuka, `src/mimi/xuat/ownership.py` melewati 11.186 baris aktif `skill_action_regex` pada konfigurasi standar karena perakitan beberapa efek belum terbukti. Jumlah baris ini tidak dapat langsung dijumlahkan dengan jumlah teks yang hilang.

## Usulan pembuktian cakupan

Bangun daftar teks wajib dari sumber secara terpisah dari hasil ekspor. Tautkan setiap sumber ke semua bentuk teks yang diminta game. Tampilkan jumlah yang terbukti, gagal, dan belum diperiksa pada tiap tahap untuk versi game, plugin, dan paket terjemahan yang sama.

| Tahap | Bukti yang diusulkan untuk Skill 5 Mesarthim |
|---|---|
| Ekstraksi | Unit `300303` merujuk ke skill `3003036` dan templat Jepang yang sesuai. |
| Terjemahan | Hasil Inggris tetap sesuai dengan sumber, nomor skill, target, dan jenis kerusakan. |
| Ekspor efektif | Periksa kembali paket yang dimuat, termasuk ZIP, urutan pemuatan, aturan yang menang, dan teks hasil penggantian untuk kunci mandiri Skill 5. |
| Dalam game | Cocokkan permintaan asli dengan terjemahan yang dipilih dan tampilan akhir di Monster Details. Tandai hasil terjemahan otomatis dari luar paket sebagai fallback. |

Simulator saat ini melewati ZIP dan dapat menghitung kecocokan pola tanpa memeriksa teks penggantinya (`src/mimi/xuat/simulator.py`, baris 55–67 dan 166–182). Bukti simulator saja belum memenuhi target runtime.

| Pilihan verifikasi runtime | Konsekuensi |
|---|---|
| Putar ulang setiap kunci lewat jalur penerjemahan klien, lalu periksa tampilan setiap jenis jalur | Dapat diulang untuk banyak kunci. Laporkan terpisah kunci yang sudah terlihat langsung dan yang hanya diuji lewat pemutaran ulang. |
| Amati setiap kunci pada layar aslinya | Membuktikan konteks tampilan untuk setiap kunci. Konten musiman yang tidak dapat diakses tetap belum terverifikasi. |

## Pertanyaan terbuka

1. Apakah pengujian setiap kunci melalui klien disertai verifikasi tampilan per jenis jalur cukup, atau setiap kunci harus terlihat di layar aslinya?
2. Sejauh mana Mimi boleh memilih satu terjemahan otomatis ketika arti atau terjemahan manusia yang dilindungi saling bertentangan?
3. Bagaimana Mimi harus menindaklanjuti kasus yang tetap gagal setelah pemulihan otomatis tidak lagi menghasilkan kemajuan?
