# Rilis EXE dan pengumuman Discord Kyouka

Pengguna Kyouka Asset Explorer bisa mengunduh EXE Windows setiap kali ada pembaruan. Di Discord, Kyouka mengabarkan apa yang berubah dengan tutur kata yang sesuai dengan kepribadiannya dan situasi tiap rilis.

## Ruang lingkup

- Sediakan EXE untuk setiap pembaruan Kyouka. Pelajari alur rilis Misora-Editor sebagai acuan.
- Umumkan rilis melalui Discord dengan secret `KYOUKA_DISCORD_WEBHOOK` yang sudah disiapkan pemilik.
- Pelajari contoh Misora dan Kokkoro di PriconneRe-TL. Gunakan lore dan dialog Kyouka di `A/Glossary` untuk menentukan cara menyapa, pilihan kata, dan variasi nada.

## Pertanyaan terbuka

- Jika sebuah versi hanya mengubah dokumentasi, apakah EXE dan pengumuman Discord tetap perlu terbit?
- Apakah pengguna perlu satu berkas EXE atau boleh mengunduh ZIP berisi EXE dan berkas pendukung?
- Bahasa dan sapaan apa yang cocok untuk pembaca Discord Kyouka?

## Acuan untuk keputusan pertama

Pada [Kyouka 1.0.154](https://github.com/ImaterialC/Kyouka-Asset-Explorer/tree/5cd8704284ea2622a6c6551bc8bc770d128357d1) cabang `main` dan HEAD lokal `chore/kyouka-release-name` menunjuk commit yang sama saat pemeriksaan. [Aturan versi](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/AGENTS.md#versioning-rule) menaikkan patch untuk setiap PR yang digabung, termasuk dokumentasi. [Pemeriksaan Windows dan Ubuntu](https://github.com/ImaterialC/Kyouka-Asset-Explorer/actions/runs/52328267115) lulus pada commit tersebut. Hasil ini belum menguji EXE.

Usulan awal untuk dibahas adalah menyediakan EXE bagi setiap versi yang lolos pemeriksaan dan mengumumkannya setelah unduhan tersedia. Jika pembaruan hanya menyentuh panduan, Kyouka bisa menyebut bagian yang diperjelas tanpa mengesankan ada fitur baru. Alternatifnya, pertahankan EXE setiap versi dan batasi pengumuman pada perubahan aplikasi.
