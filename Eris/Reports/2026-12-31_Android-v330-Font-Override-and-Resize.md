# Font Override dan Font Resize di Eris Android v330

Audit 31 Desember 2026 · [Eris main 6245e351](https://github.com/ImaterialC/Eris/tree/6245e351914fe7f704c88c6a285046e083d0fcfe) · [PriconneRe-TL 89d714c](https://github.com/ImaterialC/PriconneRe-TL/tree/89d714caf6a9741b78b6ccb045e50db4bbcf3a47/src/BepInEx/Translation/en) · Android 15 ARM64, MuMu Eris_Test, Unity 6000.0.75f1.

**Hasil utama.** Paket terpasang tidak menyediakan Nunito. Semua 428 aturan ukuran sampai ke perangkat, tetapi Eris kehilangan perilaku NGUI yang menyertai perubahan ukuran di PC. Empat dari lima nama elemen masih terlalu lebar pada ukuran yang diminta dengan Nunito Bold di geometri prefab PC. Untuk Shop, pengukuran menunjukkan Normal dan Divine Amulet semestinya muat dengan Nunito pada 10 dan 11. Perlu melihat ukuran efektif di perangkat sebelum menyimpulkan mengapa keduanya masih terpotong.

**Batas bukti.** Audit membaca APK, log, konfigurasi, dump, paket terpasang, arsip rilis, kode dan prefab PC. Proses game sudah berhenti. Tidak ada perubahan source, pengaturan, APK atau paket. Percobaan serialisasi hanya dalam memori. Identitas Unity terpasang cocok dengan APK lokal. SHA-256 `liberis.so` terpasang belum dipetakan ke commit, jadi hasil pembacaan kode `6245e351` dibedakan dari observasi perangkat.

## 1. Apa yang benar-benar dimuat

- Sesi 06:41 pada 31 Desember, `Android/media/jp.co.cygames.princessconnectredive/Eris/eris.log` dan `config.json`. Pengaturan custom font, text settings dan terjemahan UI aktif. Legacy font nonaktif. Log menunjukkan paket `2026.12.30+89d714c`, `[TextSettings] Loaded 430 rules` dengan `global=1`, `ui_regex loaded=1` dan `[Font] No compatible custom font AssetBundles loaded.`
- [Arsip core](https://github.com/ImaterialC/Eris-Release/releases/download/pack-en-latest/eris-pack-en-core-2d74c532.zip) versi data 10071920, compiler `9b10153a72687606`. SHA-256 arsip `2d74c532ed91046fb39f98779a562170ec41f6cb0c7457c0a9862af31020d7f6`. Dua hash berikut identik antara isi ZIP dan perangkat.
  - `text_settings.json` · `d65f9c409363e3bbb03830288d418c4c655baae2f87256a61b5f2113c37fd8c2`
  - `ui_paths.json` · `aab477b05dc47500edfa3f184656fec7d035f348692a569e0f4405d7b8f9de2a`
- [Parser](https://github.com/ImaterialC/Eris/blob/6245e351/compiler/eris_compiler/xunity_parser.py#L493-L532) dijalankan per berkas input tanpa membuat paket. Perbandingan nama jalur dan nilai terhadap ZIP menghasilkan tabel di bawah. 417 jalur berakar di `_Game` dan 11 relatif. Tambahkan `story_dialogue`, `story_name` dan `global` untuk total 431. [RuleCount](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/data/text_settings.cpp#L338-L340) menghitung 430 karena global disimpan terpisah.

| Input di Text/ | Aturan cocok | ViewUnitTop | ViewShop |
|---|---:|---:|---:|
| _01.resizer.txt | 377/377 | 11 | 28 |
| _02.resizer.txt | 41/41 | 0 | 0 |
| _01Intro.resizer.txt | 4/4 | 0 | 0 |
| _01MedalLabel.resizer.txt | 6/6 | 0 | 0 |

Semua aturan dari empat input tersebut hanya memberi `font_size` atau `font_size_scale`. Global hanya memberi skala 1.0. [Builder](https://github.com/ImaterialC/Eris/blob/6245e351/compiler/eris_compiler/builders/ui_and_const.py#L153-L195) menghilangkan referensi font yang tidak terdaftar. Profil meminta `font_base.unity3d`. Ketujuh aturan `_01.font.txt` memilih ExtraBold untuk footer dan sebagian ViewHome, termasuk `PartsFooter/SlideBottom/**/Label`. Ketiga layar yang dilaporkan akan menggunakan Bold sebagai default jika tersedia dan teksnya memenuhi syarat.

## 2. Font dan keamanan Android

[Filter Android](https://github.com/ImaterialC/Eris/blob/6245e351/compiler/eris_compiler/builders/assets.py#L61-L94) mensyaratkan himpunan target persis `{13}`. Kedua input UnityFS v8, Unity 6000.0.62f1, serialized file v22 bertarget 19. Masing-masing memuat tepat satu Font, Material, Texture2D dan AssetBundle. Texture2D kosong 0 × 0, tanpa data gambar atau streaming. Tidak ada objek Shader atau bytecode shader DX11 tertanam. Material mengacu ke file 1, path ID 10101 di `Library/unity default resources`. Objek 10101 di APK Android adalah `GUI/Text Shader`.

| Input | Font | Byte TTF | SHA-256 TTF |
|---|---|---:|---|
| font_base.unity3d | Nunito-Bold | 170888 | `956006994b1c6d9e3edee60605d1e64953f8ba4c2265076ebeeaee3190db57ce` |
| font_nunitoextrabold.unity3d | Nunito-ExtraBold | 172524 | `33db974ad9ea4ba61e74f99a5e909f0cefab2a77d02d368960f88c199e51a08a` |

Base bernama internal `font_nunitobold.unity3d`. ExtraBold memiliki dependensi dengan nama itu dan `m_FallbackFonts[2]` menunjuk ke file 2, path ID 2018872051021174466 di CAB Bold. Nama berkas saja tidak menjelaskan dependensinya. Jangan ikut memuat varian lama 2018.4 yang berisi TTF Bold yang sama.

**Pembanding Android.** Dari [manifest Android 10071920](https://prd-priconne-redive.akamaized.net/dl/Resources/10071920/Jpn/AssetBundles/Android/manifest/font2_assetmanifest), `font_dfgtera3.unity3d` terverifikasi MD5 `ff2446f1c07930aa2aa9fa26b0a5f393`, target 13. Keempat `old_type_hash` sama dengan skema objek Nunito dan referensi shader sama. Ini mendukung konversi terbatas untuk pasangan tersebut.

**Hasil percobaan dalam memori.** Dengan UnityPy 1.25, saya menulis ulang serialized file target 13, menyamakan nama internal dengan nama keluaran, mengosongkan daftar fallback, menghapus dependensi CAB dan preload eksternal Bold, serta memperbarui tiga rentang preload menjadi empat objek. Setelah kompresi LZ4 dan buka ulang, semua pohon objek cocok dengan struktur yang dimaksud, hanya referensi sumber daya bawaan tersisa, dan kedua hash TTF tetap sama. Versi Unity asli dipertahankan.

| Nama | SHA-256 input | Byte hasil | SHA-256 hasil percobaan |
|---|---|---:|---|
| Base | `4c539a3d915879dc18131f08a199005cf3e72e7ca89885ea40b897ff0f6e4d84` | 95259 | `a7553dda44eedee6c808f0aacefd69a5427e7d6bc3f4511f4e722148ffbb4748` |
| ExtraBold | `1b2f37c36f291eb09fba374b3554a2bde19d7f188f92ecda52484140d068dacd` | 95093 | `22fd17ac48a9a5de541cabe4fb3b9e4fa486644b060c85245dd22b0a6bb3426a` |

Hasil tersebut membuktikan konsistensi serialisasi di UnityPy saja. Belum ada pemuatan atau render dari kedua hasil itu di Unity Android.

### Bukti API v330

- SHA-256 `libunity.so` ARM64 (27.282.472 byte) di APK dan perangkat sama, `b70dfdfa441e5e1c9baa048220da6023c901e94fd3a8ad5ef7b4888b6e84415a`. SHA-256 `liberis.so` perangkat adalah `fabf929ca72fdab1206103fb26d1b30df88c21ec9df931b5ff9c436465efc462`.
- String icall `UnityEngine.Font::` di libunity mencakup `Internal_CreateFontFromPath_Injected`, `Internal_CreateFont_Injected`, `Internal_CreateDynamicFont`, `get_material_Injected`, `get_dynamic_Injected`, `HasCharacter_Injected`, `RequestCharactersInTexture_Injected` dan `GetCharacterInfo_Injected`. Nama tersebut belum memberi ABI atau jaminan bahwa konstruktor managed tersedia. Saya tidak menemukan `global-metadata.dat` terpisah di APK atau direktori il2cpp eksternal yang dapat dibaca, maupun header metadata polos atau nama metode terkait dalam `libil2cpp.so` ARM64.
- Log resolusi v330 membuktikan `Font.HasCharacter(Char)` dan `(Int32)`, `RequestCharactersInTexture(String,Int32,FontStyle)`, `GetCharacterInfo(Char,CharacterInfo&,Int32,FontStyle)` serta `UILabel.MarkAsChanged()`. `Font(string)` dan `UILabel.set_fontSize(Int32)` belum terverifikasi.

**Pilihan untuk compiler.** Batasi konversi otomatis pada dua SHA input di atas. Validasi struktur, skema, PPtr, container, preload, shader, dependensi dan isi TTF sebelum dan sesudah serialisasi. Daftarkan hash byte keluaran final di `android_fonts.sha256` setelah semuanya lolos. Pertahankan penolakan bundle Windows lain. Terbitkan default dan aturan ExtraBold hanya jika aset masing-masing terdaftar. Hindari memanggil icall TTF berdasarkan tebakan signature.

**Pilihan untuk runtime.** Pertahankan jalur [font_manager.cpp](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/unity/font_manager.cpp) yang menunggu `VersionReady`, memakai `LoadFromFile(String)`, `LoadAllAssets`, `Unload(false)` dan GC handle. Verifikasi signature persis, eksekusi di thread Unity, periksa exception dan hasil null dari `il2cpp_runtime_invoke`. Kegagalan harus membiarkan font asli tetap aktif.

**Glif.** Kedua cmap memuat A dan tidak memuat ► U+25BA, あ maupun 火. [UI](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L396-L404) dan [story](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L552-L567) menangani risiko panah secara khusus. Periksa seluruh teks yang akan digambar sesudah pemrosesan markup. Untuk karakter tanpa glif, pasangan surrogate yang tidak dapat diverifikasi, panah atau pemeriksaan gagal, pulihkan font stok untuk seluruh label termasuk bitmap, material dan referensi CustomUILabel. Ulangi saat label dipakai kembali. Untuk [Monster Details](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/monster_probe.cpp#L406-L456), pilih font sebelum mengukur baris. Pertahankan pengecekan marker stok, wrapping, ClampContent dan pengecualian native `PartsMonsterDetailTextPlate/.../DetailLabel`.

## 3. Dari jalur ke ukuran efektif

**Cakupan bukti Android.** Log mencatat offset `UILabel.mFontSize=0x1a8`, `mOverflow=0x1dc`, `mShouldBeProcessed=0x25c`, `UIFont.mDynamicFontSize=0x60` dan `CustomUILabel.curTextId=0x294`. Hook `UILabel.ProcessText(bool,bool)`, `UILabel.set_text`, `CustomUILabel.set_text`, `SetText` dan `ConstText.Name/Format` terpasang. Frekuensi panggilan dan nilai efektif per tab belum terekam.

`Dumps/dumped_ui_paths.json` berisi 11 key. Ada Gacha dengan dan tanpa `WidgetOff` serta `PartsDialogEventRemainNotice/GUIGroup_Alert/Label_Time` yang berdiri sendiri. Ketiga layar sasaran tidak ada. [Filter dump](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L668-L744) hanya menangkap teks JP tertentu yang belum diterjemahkan dan tanpa ID. Akar `_Game/UI Root/ViewsArea/View/` cocok dengan `data.unity3d` Android dan dump lain. Berikut perbandingan **key terpasang dengan prefab PC target 19**. Jalur lengkap Android ketiga layar masih perlu direkam.

- `ViewUnitTop/[WidgetOff/]contents/FilterTab/TabButton_Talent_1..5/Label` memiliki 10/10 kombinasi, berurutan 16, 14, 16, 16, 16 untuk kedua varian.
- `ViewShop/Main/[WidgetOff/]SlideRight/AnchorRight/TabPos/PartsShopTab04/{group}/TabButton_{n}/State_{Normal,Active}/Label` memiliki 18/20 kombinasi berikut. Prefab PC ViewShop berakhir di TabPos. PartsShopTab04 merupakan prefab terpisah. PartsShopTab03 juga ada. Belum ada dasar menyamakan keduanya atau mengaitkan potongan “Bo” ke satu ID.

| Grup | n | Ukuran | Kombinasi yang ada |
|---|---:|---:|---|
| NormalShopTab | 1 | 10 | 4/4 |
| LimitedShopTab | 10 | 10 | 4/4 |
| MemoryPieceShopTab | 9 | 11 | 4/4 |
| ExEquipmentShopTab | 7 | 13 | 3/4, kurang WidgetOff + State_Active |
| ConnectShopTab | 8 | 13 | 3/4, kurang WidgetOff + State_Active |

**Matching.** [Eris](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/data/text_settings.cpp#L294-L327) menggabungkan global, `**`, `*` lalu exact. Hasil true bisa berasal dari global saja. `PartsTravelingQuestPlate/TravelingObj/ResultConfirmButton/Label` dan `ALERT/Label` hanya cocok bila dimulai di akar itu. Di `XUAT-for-Priconne@e431839066082113226d1654bdff43d304780f1f`, `UIResize/UIResizeCache.cs` baris 148 mulai dari segmen pertama dan `UIResizeAttachment.cs` baris 196 berhenti pada cabang yang hilang. Ada pewarisan dari parent. Tidak ditemukan pencarian suffix umum. Jika trace membuktikan kebutuhan, gunakan `**/` eksplisit untuk jalur relatif yang ditinjau, dengan batas segmen, prioritas jalur terpanjang dan exact terakhir. Nama Talent juga dipakai di tiga dialog.

**Cache dan asal teks.** [ComputeHierarchyPath](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L208-L236) menghilangkan `(Clone)`, mengganti nama numerik dengan `*` dan membatasi 32 tingkat. [ProcessText](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L646-L652) menyimpan jalur nonkosong. Jika parent berubah setelah itu, key awal bisa kedaluwarsa. [ConstText.Name](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L921-L947) mencatat pointer dan hash. EvaluateLabelText memeriksa pointer, scope, hash, lastApplied atau keberhasilan terjemahan. Layout dipulihkan jika asal tidak terbukti. Teks Inggris di layar saja belum memastikan cabang yang diambil.

**Penulisan.** [Apply](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L407-L458) menulis mFontSize langsung dan menandai mShouldBeProcessed saat berubah. Eris membaca mDynamicFontSize sebagai cadangan bila ukuran awal ≤ 0. [Hook](https://github.com/ImaterialC/Eris/blob/6245e351/runtime/src/hooks/ui_hook.cpp#L770-L842) membandingkan ukuran sebelum dan sesudah pemrosesan. Kedua setter dapat kembali lebih awal bila teks identik sesudah evaluasi. Belum ada bukti ukuran ditimpa atau setter merupakan penyebabnya.

## 4. Apakah teks akan muat?

Konfigurasi PC lokal memakai `EnableUIResizing=True` dan `ForceUIResizing=True` dengan `OverrideFont` kosong. Kode NGUI di `TextTranslationInfo.cs` baris 425–481 pada revisi XUAT di atas mengatur `useFloatSpacing=false`, `spacingX=-1`, `multiLine=true` dan `overflowMethod=0` (ShrinkContent) lalu fontSize melalui properti. Ini referensi kode, tanpa pengesahan bahwa DLL PC persis revisi tersebut. Aturan ukuran di paket Eris tidak membawa kombinasi pengaturan itu.

Angka di bawah adalah estimasi advance dari TTF Bold yang diekstrak, diukur dengan Pillow/FreeType pada 32× lalu dibagi 32 tanpa tambahan spacing. Geometri berasal dari prefab PC. Rendering, skala dan clipping NGUI Android bisa berbeda.

| Label | Kotak PC | Ukuran stok → aturan | Estimasi lebar |
|---|---:|---:|---:|
| Fire | 28 × 28 | 22 → 16 | 27,8 |
| Water | 28 × 28 | 22 → 14 | 41,1 |
| Wind | 28 × 28 | 22 → 16 | 40,8 |
| Light | 28 × 28 | 22 → 16 | 37,9 |
| Dark | 28 × 28 | 22 → 16 | 35,4 |
| Normal | 40 × 24 | 18 → 10 | 33,7 |
| Limited | 38 × 24 | 18 → 10 | 34,3 |
| Divine Amulet | 90 × 18 | 18 → 11 | 71,7 |

- **Characters.** Lima label memakai ClampContent, spacing 0 dan `strTextId=NONE`. All memiliki lebar 50 dan ShrinkContent. Prioritaskan ShrinkContent satu baris khusus lima label, dengan ukuran aturan sebagai batas atas. Periksa keterbacaan Water dan Wind. Bila terlalu kecil, periksa ruang untuk memperlebar label tanpa menimpa ikon atau area sentuh.
- **Shop.** Normal dan Limited memakai ClampContent. MemoryPiece memiliki overflow 2 saat Normal dan 1 saat Active. Verifikasi ukuran efektif dan kedua state dahulu. Tambahkan dua key yang kurang bila hierarki itu benar-benar dipakai. Terapkan shrink lokal hanya untuk label yang masih meluber.
- **Demon/Snow.** Kandidat PC `PartsStoryPlate/NormalStoryObject/select_plate/common_unit_bg/TitleObject/storyTitleLabel` berukuran 18 dalam 312 × 24. `storyDetailLabel` berukuran 26 dalam 318 × 32. Keduanya sudah memakai ShrinkContent. Tidak ada aturan PartsStoryPlate. Delapan judul deskriptif dari `StoryTitles.txt` baris 12815–12833 ditemukan di master dan ui_paths. Pada ukuran 26, lima melampaui 318, terpanjang “A Meeting at the Dinner Table of the Netherworld” sekitar 594,9. Identifikasi dulu label penerima dan clipping parent di Android. Jika ukuran efektif terlalu kecil, pertimbangkan dua baris dengan ruang vertikal yang cukup khusus kartu ini.
- **Episode.** `ui_paths.json["*"]` terpasang memuat 第1話 hingga 第5話 sebagai Episode 1 hingga Episode 5. `ui_regex.json` memuat pola 2217 `^第([0-9,.]+)話$` → `Episode $1` dan 2219 `^第(\d+)話(R)?$` → `Episode $1$2`. Data tersedia di paket baru. Tampilan Episode N pada kartu belum terkonfirmasi secara visual.

## 5. Urutan implementasi dan pembuktian

1. **Runtime lebih dulu.** Tambahkan diagnostik opsional dengan batas jumlah label dan frame, tanpa isi teks. Catat jalur segar dan cache, kelas, curTextId, sumber terjemahan, alasan restore, key spesifik yang menang, ukuran diminta, raw sebelum/sesudah ProcessText, getter efektif bila tersedia, font, overflow, lebar label dan hasil ukur hingga frame berikutnya. Rekam pembukaan awal, perubahan tab Normal/Active dan pembukaan ulang ketiga layar. Ini membedakan jalur salah, penolakan asal teks, ukuran yang dipulihkan dan label yang terlalu sempit.
2. **Koreksi sesuai bukti.** Bila parent berubah, perbarui cache saat reparent atau rebind. Bila asal hilang, perbaiki pencatatan di jalur terkait sambil mempertahankan pemeriksaan asal. Bila ukuran sudah benar tetapi geometri lama, panggil MarkAsChanged hanya saat layout berubah, termasuk setter dengan teks identik, di luar mutex dengan pelindung reentransi. Gunakan setter hanya setelah signature tervalidasi. Hindari mutasi UIFont yang dipakai bersama. Simpan dan pulihkan overflow, spacing serta ukuran setiap kali binding berubah.
3. **Lindungi pengguna versi lama.** Kirim pemeriksaan glif dan fallback stok sebelum mengaktifkan aset. Pisahkan paket uji atau tetapkan minimum runtime yang benar-benar ditegakkan karena klien lama dapat memuat font otomatis. Bandingkan profil stok, Bold dan ExtraBold, sakelar aktif/nonaktif, boot dingin, pemuatan ulang, reuse Inggris → JP → Inggris dan teks campuran.
4. **Gerbang rilis.** Pada perangkat Vulkan dan GLES, verifikasi kedua font termuat, material normal, semua tab utuh, Episode N dan delapan judul terbaca, teks JP tetap utuh dan Monster Details mempertahankan ►, wrapping serta tinggi baris. Periksa crash, exception dan kegagalan shader. Publikasi paket umum menunggu hasil tersebut. Audit struktur tidak menjamin nol crash.

Status akhir mencakup audit dan percobaan dalam memori. Belum ada implementasi, pengujian visual perangkat atau rilis.
