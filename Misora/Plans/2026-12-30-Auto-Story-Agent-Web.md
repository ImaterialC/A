# Misora Auto Story — Konteks dan kualitas terjemahan Agent dan Web

Misora Auto Story perlu menjaga makna, pembicara, dan pilihan pemain saat menerjemahkan cerita panjang. Rencana ini meninjau cara Agent dan Web memakai konteks cerita dan memeriksa hasil sebelum diterapkan.

## Cakupan

- **Agent.** Evaluasi konteks yang tersedia saat menerjemahkan dan saat mengulang bagian bermasalah. Gunakan [audit b01](https://github.com/ImaterialC/A/blob/main/Misora/Reviews/2026-12-30-Auto-Story-b01-fastsh.md) sebagai acuan.
- **Web.** Evaluasi format hasil dan kecocokan dialog dengan penutur serta pilihan pemain. [Audit b24 dan b25](https://github.com/ImaterialC/A/blob/main/Misora/Reviews/2026-12-30-Auto-Story-Web-b24-b25.md) menemukan salah penutur pada 1390003 meski validasi teknis lolos.

Tangkapan layar menunjukkan 67,2K dari 512K token terpakai pada satu saat. Belum diketahui berapa banyak konteks cerita yang sampai ke setiap langkah atau berapa pemakaian puncaknya.

## Pertanyaan terbuka

- Apakah tahap pertama juga mencakup pemulihan hasil lama b01, b24, dan b25, atau hanya perbaikan untuk pengiriman berikutnya?
- Jika ada dugaan salah penutur, bagian mana yang perlu diperiksa ulang sebelum hasil diterapkan?
