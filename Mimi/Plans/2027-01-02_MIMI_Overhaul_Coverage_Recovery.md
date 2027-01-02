# Perombakan Mimi untuk pemulihan otomatis dan cakupan 100%

Mimi harus melacak setiap teks yang wajib diterjemahkan hingga ada bukti bahwa terjemahannya tersedia bagi pemain. Jika proses terhenti, pengguna harus bisa melihat apa yang tertinggal, penyebabnya, dan bagaimana Mimi akan melanjutkannya.

## Ruang lingkup

- **Cakupan 100% di seluruh Mimi.** Telusuri hubungan antara sumber, entri terjemahan, kunci yang dibutuhkan game, dan hasil ekspor. Batas bukti di dalam game masih perlu dipilih.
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

## Pertanyaan terbuka

1. Bukti apa yang wajib tersedia sebelum Mimi boleh menyatakan cakupan 100%? Usul awalnya memverifikasi seluruh kunci wajib pada hasil ekspor dan melaporkan bukti dalam game secara terpisah.
2. Sejauh mana Mimi boleh memilih satu terjemahan otomatis ketika arti atau terjemahan manusia yang dilindungi saling bertentangan?
3. Bagaimana Mimi harus menindaklanjuti kasus yang tetap gagal setelah pemulihan otomatis tidak lagi menghasilkan kemajuan?
