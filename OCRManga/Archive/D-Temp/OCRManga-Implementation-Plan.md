# OCRManga | Draft implementasi ON/OFF satu klik

19 Desember 2026 · Windows, Chrome MV3, RawKuma, Sugoi melalui YOJET · Acuan 0.2.1

**Keputusan produk.** Setelah pemasangan awal, pengguna membuka bab RawKuma dan mengeklik ikon OCRManga sekali. Panel yang terlihat langsung masuk antrean dan hasil menggantikan gambar di tempat. Klik ikon sekali lagi untuk mengembalikan gambar asli, membatalkan pekerjaan dan mematikan proses yang dimulai OCRManga. YOJET tetap berjalan di bawah kendali pengguna.

**Batas pekerjaan.** Ini rencana untuk agen pelaksana. Belum ada perubahan produk atau verifikasi langsung pada Windows. Versi rilis mengikuti sumber terbaru. Prioritas pertama adalah menyelesaikan satu siklus ON → terjemahan → OFF → ON pada mesin sasaran.

## 1. Kontrak pengalaman pengguna

| Saat | Yang dilihat pengguna | Perilaku wajib |
|---|---|---|
| Instalasi awal | Pemasang per pengguna dan persetujuan bawaan Chrome bila diminta | Temukan instalasi yang benar, pasang penghubung lokal, cek identitas ekstensi dan siapkan pemulihan. Tanpa menyalin token, mengetik domain atau menebak port. |
| OFF | Ikon abu-abu bertuliskan OFF | Tidak ada OCR, pemantauan halaman, pemeriksaan berkala, unduhan gambar atau startup otomatis. |
| Klik saat OFF | Badge … dan keterangan “Menyiapkan penerjemah” | Langsung beri umpan balik. Mulai atau gunakan kembali backend, autentikasi, periksa worker dan YOJET secara otomatis. Klik lagi selama persiapan membatalkan startup. |
| ON | Badge ON dan jumlah panel yang sedang diproses di tooltip | Aktif di seluruh tab bab RawKuma pada profil ini. Utamakan tab dan panel yang terlihat. Bab baru otomatis ikut. Di situs lain jangan membaca gambar. |
| YOJET belum siap | Badge WAIT dan pesan “Menunggu YOJET. Klik untuk berhenti.” | Periksa ulang secara hemat selama pengguna masih menginginkan ON. Saat siap, lanjut sendiri tanpa Refresh. |
| Klik saat ON atau WAIT | Gambar asli kembali segera. Badge … lalu OFF | Batalkan pekerjaan dan tunggu konfirmasi penghentian proses milik sesi. Tetap berfungsi saat backend bermasalah. |
| Gagal | Badge ! dan penyebab singkat dengan satu tindakan pemulihan | Bila startup gagal, bersihkan proses milik sesi. Bila penghentian gagal, tampilkan “Belum berhenti” dan jadikan klik berikutnya percobaan OFF lagi. |

Usulan default yang perlu diuji bersama pengguna adalah sakelar global per profil, OFF pada sesi Chrome baru, dan ON tetap aktif saat berpindah bab atau ketika service worker MV3 dimuat ulang dalam sesi yang sama. Menutup satu tab cukup melepaskan pekerjaan tab tersebut. Diagnostik tersedia melalui Options. Hilangkan popup dari klik utama.

## 2. Bekukan acuan sebelum menulis kode

Seluruh 44 berkas payload ZIP cocok byte demi byte dengan salinan kerja 0.2.1 yang dipakai untuk draft ini.

| Berkas referensi | SHA-256 |
|---|---|
| `OCRManga(1).rar` | `c6263b66ec7756ea6016a0947910db9d2992a58d5fc889cde6a92526787cd01b` |
| `OCRManga-0.2.1-Patch.zip` | `75d06e2ca192cce49edefaee0c1712e8a6a1aa2c620ba3afcc99bc084dddac1e` |

1. Gunakan unggahan terbaru atau salinan kerja terbaru yang ditunjuk pemilik sebagai sumber utama. Bandingkan dengan hasil 0.2.1. Jangan menimpa perubahan baru dengan patch lama. Jika sumber terbaru belum ada, siapkan pengujian pada salinan terisolasi dan tandai integrasi tertunda.
2. Inventarisasi root, `ocrmanga-extension/` dan repo terpisah `manga-image-translator/`, termasuk berkas belum terlacak. Ekstensi aktif dibangun ke `ocrmanga-extension/dist`. Jangan salah mengedit ekstensi lama. Simpan status Git, diff, hash, cadangan dan cara memulihkan kedua pohon.
3. Buktikan hambatan awal. Manifest menetapkan `default_popup`. Popup menunggu token dan menyediakan pemilih satu gambar. Options meminta origin manual. `start_translator.bat` menjalankan server di konsol. `GET /health` 200 membuktikan API menjawab. Uji kesiapan worker, pairing dan hasil terjemahan secara terpisah.

## 3. Urutan implementasi

### A. Selesaikan ON dan OFF sebelum menambah otomasi panel

**Ekstensi.** Ubah `public/manifest.json`, `src/background/service-worker.ts`, `src/shared/{storage,protocol,types}.ts`, popup dan options. Lepas `action.default_popup` agar `chrome.action.onClicked` menerima klik. Daftarkan listener di tingkat teratas. Sediakan status lewat badge, tooltip dan pesan singkat pada reader. Jangan mewajibkan membuka pengaturan.

- Pisahkan niat pengguna (`desiredOn`) dari keadaan nyata (`OFF, STARTING, WAITING, ON, STOPPING, ERROR`). Simpan nomor sesi dan generasi operasi. Urutkan perubahan niat, jangan menahan kunci selama menunggu jaringan. Keputusan terakhir menang. Tolak hasil dari generasi lama.
- Saat worker MV3 aktif kembali, cocokkan status sesi dengan penghubung lokal. Jangan menjalankan proses dua kali. Pastikan alarm rekonsiliasi yang sekarang dibuat pada install/startup hanya aktif saat diperlukan. Saat OFF, tolak juga permintaan dari port lama.
- Jadikan klik OFF sebagai operasi eksplisit di `job-coordinator.ts`. Saat ini putusnya port hanya melepaskan pelanggan. Hentikan penerimaan job, batalkan fetch dan antrean, lepaskan setiap pelanggan sesi, lalu gunakan pembatalan yang ada untuk pekerjaan yang tidak lagi dipakai. Jaga pekerjaan bersama milik klien lain. Abaikan hasil terlambat meski inferensi eksternal tak bisa dihentikan.

**Windows.** Usulan utama adalah Chrome Native Messaging dengan host khusus OCRManga. Uji prototipe minimal pada Chrome Windows terlebih dahulu. Jangan memasang servis permanen atau menjadwalkan startup Windows.

1. Pemasang mendaftarkan host di HKCU untuk pengguna sekarang. Batasi `allowed_origins` ke ID ekstensi pemasangan yang benar. Verifikasi ID untuk build unpacked, termasuk saat folder pindah. Jangan menebak ID dari tangkapan layar. Pastikan instal ulang dan uninstall memulihkan registrasi sebelumnya. Jika host hilang, arahkan ke satu aksi perbaikan pemasangan.
2. Izinkan hanya operasi tetap seperti buka sesi, lihat status dan tutup sesi melalui service worker tepercaya. Tidak menerima perintah shell, jalur executable, URL atau PID dari halaman. Gunakan kanal lokal terverifikasi untuk autentikasi otomatis berbatas sesi. Pertahankan pemeriksaan token, origin dan akses API. Jangan meletakkan token utama dalam bundle, URL, log, konten halaman atau artefak.
3. Gunakan lokasi relatif instalasi, Python .venv, opsi GPU dan lingkungan offline yang benar dari launcher. Hindari konsol interaktif. Kunci startup lintas proses. Verifikasi layanan yang sudah aktif sebelum digunakan. Untuk port yang dipakai proses asing, berhenti dengan pesan jelas. Jangan kirim kredensial ke listener yang identitasnya belum terbukti.
4. Catat siapa yang memulai backend dan worker, identitas proses, generasi dan pemakai aktif. Lacak worker pengganti melalui `server/instance.py`. Di `server/main.py`, hentikan penerimaan job dan respawn, matikan secara tertib lewat kanal kontrol privat, lalu tunggu proses keluar. Usulan batas waktu 10 detik. Jika perlu, terminasi terbatas hanya pada proses milik sesi yang terverifikasi dan tidak dipakai klien lain. Dilarang membunuh proses berdasarkan nomor port atau nama Python.
5. Bedakan putusnya host dari perintah OFF. Uji sambungan `connectNative`, pemulihan sesi dan masa tenggang terbatas ketika Chrome crash, ekstensi dinonaktifkan atau koneksi terputus. Pastikan proses tidak tertinggal. Bila backend dimulai manual, tampilkan “OFF · backend eksternal tetap berjalan”. Jangan pernah mematikan YOJET atau Toolkit.

### B. Temukan YOJET yang sudah berjalan

Kerjakan di `manga-image-translator/manga_translator/utils/sugoi_providers.py`, `manga_translator/translators/sugoi.py`, `server/main.py` dan `ocrmanga_check.py`. Ekstensi hanya menghubungi OCRManga. Jangan berikan akses langsung ke port provider.

- Untuk profil otomatis pengguna ini, utamakan YOJET. Hormati pilihan eksplisit CLI > environment > konfigurasi tersimpan > default. Bedakan default Toolkit lama dari pilihan eksplisit. Migrasikan default lama secara reversibel. Jangan menimpa konfigurasi khusus atau berpindah mesin diam-diam.
- Gunakan konfigurasi lokal tepercaya untuk menemukan endpoint. Acuan YOJET adalah `C:\Tool\YOJET` dan loopback 14467. Verifikasi pemilik proses, konfigurasi, model, `GET /status` bernilai READY, `GET /config` untuk ja → en, lalu uji singkat `POST /translate` sekali per generasi yang perlu diverifikasi. Jangan mengirim gambar untuk pengujian.
- Port 14366 yang terlihat aktif di log adalah kandidat Toolkit. Port 14467 juga bisa dipakai komponen lain. Port terbuka saja tidak cukup. Jangan kirim permintaan terjemahan ke bridge clipboard. Jangan mengubah firewall, port, aset, instalasi eksternal atau menjalankan salinan kedua.
- Batasi durasi setiap pemeriksaan. Saat YOJET belum hidup, gunakan jeda bertahap sampai maksimal 30 detik antarpemeriksaan. Hentikan pemeriksaan pada OFF. Saat identitas berubah, validasi ulang sebelum pekerjaan baru dan pisahkan cache berdasarkan fingerprint.

### C. Hilangkan formulir izin dan terjemahkan langsung di RawKuma

1. Deklarasikan akses minimal ke `https://rawkuma.net/*` dan `https://cdn.rawkuma.com/*` di manifest bersama akses loopback backend yang diperlukan. Keduanya sudah tampak diizinkan pada tangkapan layar. Hapus permintaan izin runtime, formulir domain, tombol Grant/Revoke dan pola opsional luas yang tidak dipakai. Pertahankan pemeriksaan akses aktual. Jika Chrome mencabut akses, hormati keputusan tersebut dan jelaskan kendala sekali. Jangan memunculkan permintaan berulang. Persetujuan bawaan Chrome saat pemasangan atau pembaruan tetap berlaku.
2. Cocokkan struktur bab dan URL gambar dengan contoh aktual yang sah. Jalankan skrip hanya pada dokumen utama reader yang didukung saat ON. Suntikkan pada tab yang sudah terbuka serta tangani tab baru, navigasi antarbab dan pemuatan dinamis. Gunakan satu instance per dokumen. Tidak perlu reload halaman. Jangan menyuntik ke CDN atau situs lain.
3. Gunakan kembali `src/content/{client,single-image}.ts`, `src/background/{image-fetcher,trust-validator,job-coordinator}.ts` dan pipeline `vite.content.config.ts`. Pantau gambar bab dengan IntersectionObserver dan MutationObserver. Tangani lazy load, currentSrc, srcset serta elemen yang dipakai ulang. Lewati logo, iklan, avatar, thumbnail dan gambar yang belum siap. Untuk canvas atau iframe yang belum didukung, sampaikan keterbatasan secara spesifik.
4. Mulai dengan satu pekerjaan inferensi aktif dan antrean terbatas. Utamakan panel yang terlihat. Deduplicasi berdasarkan identitas gambar dan model. Pertahankan autentikasi, validasi pengalihan, batas muatan, kebijakan cache dan idempotensi. Saat CDN gagal, biarkan gambar asli dan lanjutkan panel lain. Hindari retry tanpa batas.
5. Tampilkan hasil pada posisi dan ukuran asli tanpa menggeser halaman. Simpan keadaan asli. Saat OFF, navigasi atau sumber berubah, lepaskan observer dan listener, hapus overlay, cabut object URL dan pulihkan DOM tanpa menimpa perubahan terbaru dari reader.

## 4. Uji penerimaan yang wajib dilaporkan

| ID | Skenario | Bukti lulus |
|---|---|---|
| U01 | Profil bersih dan peningkatan dari 0.2.1 | Setelah instalasi, satu klik ikon. Nol isian token/domain, nol permintaan izin dari UI ekstensi, nol tindakan terminal, Refresh, Test atau Select. Catat dialog Chrome secara terpisah. |
| U02 | Backend mati, YOJET sudah aktif, bab terbuka | Satu backend dan satu worker siap. Terjemahan nyata muncul di tempat tanpa reload. Catat waktu klik hingga panel pertama. |
| U03 | YOJET dibuka belakangan atau port ditempati layanan lain | WAIT pulih otomatis saat YOJET valid. Layanan yang salah tidak menerima teks atau kredensial. Tidak ada fallback diam-diam. |
| U04 | OFF saat startup, unduhan, inferensi dan sesudah hasil tampil | Gambar asli kembali. Tidak ada job baru, hasil susulan, polling atau proses milik sesi yang tertinggal. YOJET tetap dapat digunakan. Catat waktu hingga berhenti. |
| U05 | Backend manual dan dua tab berbagi gambar | Menutup satu tab tidak membatalkan pekerjaan tab lain. OFF melepaskan semua tab profil. Backend manual dan klien lain tetap hidup. |
| U06 | ON → OFF → ON cepat, restart MV3, Chrome crash, disable | Keputusan terakhir konsisten. Tidak ada proses ganda atau yatim. Sesi Chrome baru dimulai OFF. |
| U07 | Scroll panjang, ganti bab, CDN menolak akses, domain tak dikenal | Panel benar, tanpa duplikasi dan lompatan posisi. Panel gagal tetap asli. Tidak ada permintaan izin berulang atau perluasan akses. |
| U08 | Host hilang, registrasi salah, autentikasi ditolak, worker gagal berhenti | Pesan akurat, tidak ada status sukses palsu atau rahasia dalam log. OFF tetap tersedia saat ada proses yang harus dibereskan. |
| U09 | Pemasangan ulang, lokasi dengan spasi dan pemulihan | Build, registrasi milik aplikasi dan berkas semula dapat dipulihkan. Perubahan pengguna tetap utuh. |

Jalankan dari folder ekstensi `npm run typecheck`, `npm test`, `npm run build`. Periksa manifest dan bundle hasil build. Dari folder backend jalankan dengan Python .venv yang sesuai.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s test -p "test_server_lifecycle.py" -v
.\.venv\Scripts\python.exe -m unittest discover -s test -p "test_sugoi*.py" -v
```

Tambahkan tes baru untuk host Windows, pembatalan, perubahan status, DOM dan perilaku izin. Ulangi pemeriksaan paritas konfigurasi yang tersedia. Hasil historis 47 tes ekstensi dan 42 tes Python dengan sebagian dependensi disimulasikan hanya menjadi pembanding. Uji sungguhan wajib dibedakan dari simulasi. Laporkan PASS, FAIL atau BELUM DIUJI per baris dengan bukti yang disamarkan. Pertahankan pelaporan gerbang M2.5 yang relevan.

## 5. Serah terima

- Berikan perubahan sumber kedua repo termasuk berkas baru, build dist, pemasang dan pemulih yang diuji, checksum, panduan satu halaman serta laporan hasil U01–U09. Sertakan cara darurat menghentikan hanya proses milik aplikasi bila Chrome tidak merespons.
- Jangan mengemas .venv, node_modules, model, token, log privat atau target junction. Jangan membersihkan instalasi lama. Jangan menandai siap pakai sebelum siklus ON → hasil nyata → OFF terbukti di Windows, Chrome, RawKuma dan YOJET.
- Jika ada konflik dengan sumber baru, jelaskan berkas yang berubah dan sesuaikan implementasi. Pisahkan masalah yang berhasil direproduksi dari asumsi.

### Referensi implementasi Chrome

- [Action dan perilaku popup saat ikon diklik](https://developer.chrome.com/docs/extensions/reference/api/action)
- [Native Messaging, registrasi Windows dan masa hidup koneksi](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
- [Deklarasi akses situs dan peringatan Chrome](https://developer.chrome.com/docs/extensions/develop/concepts/declare-permissions)
