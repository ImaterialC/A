# ID event Kyouka di Princess Connect! Re:Dive JP

Prioritas pencarian untuk Kyouka (Gothic) adalah event **`10215`**, *VILLAINESS　回避せよ！キョウカのへんふし破滅エンド*. Event dibuka 31 Maret 2026 pukul 12.00 JST. Unit Kyouka (Gothic) dirilis 10 April 2026. [Pengumuman event Cygames](https://priconne-redive.jp/news/event/35795/), [pengumuman rilis unit yang dilaporkan gamebiz](https://gamebiz.jp/news/424124).

## ID untuk pencarian

| Kyouka | Event JP | Event asli | Mulai (JST) | Rerun | Side Story | Grup cerita |
| --- | --- | --- | --- | --- | --- | --- |
| Gothic | VILLAINESS　回避せよ！キョウカのへんふし破滅エンド | `10215` | 2026-03-31 | Belum diverifikasi | Belum diverifikasi | `5215` |
| Spring | 花咲く季節のサンセリテ | `10144` | 2024-04-30 | `10168` | `20076` | `5144` |
| Summer | リトル・サマー・メモリーズ　渚でみつけた小さな幸せ | `10098` | 2022-07-31 | `10125` | `20053` | `5098` |
| Halloween | リトル・ブレイブ・ハロウィンナイト！ | `10025` | 2019-09-30 | `10049` | `20018` | `5025` |
| Dasar | リトル・リリカル・アドベンチャーズ！ | `10002` | 2018-04-30 | `10016` | `20002` | `5002` |

Rerun Halloween `10049` dimulai 17 September 2020. Rilis unit Kyouka (Summer) menyusul pada 15 Agustus 2022. [Spring](https://priconne-redive.jp/news/26957/), [Summer](https://dmg.priconne-redive.jp/news/18778/), [rilis unit Summer](https://priconne-redive.jp/news/information/19143/), [Halloween](https://priconne-redive.jp/news/6088/), [rerun Halloween](https://priconne-redive.jp/news/information/9884/), [Little Lyrical Adventures](https://gamewith.jp/pricone-re/article/show/99864).

## Bukti lokal

- Event dasar, Halloween, Summer, dan Spring diperiksa di `PriconneMasterDatabase_10071700.db`. `hatsune_schedule.original_event_id` menghubungkan rerun dengan event asli. `shiori_event_list.original_event_id` menghubungkan edisi Side Story. `event_story_data` menyediakan grup cerita.
- Gothic diperiksa di SQLite lokal `masterdata_master_0003.sqlite`. Tabel dengan akhiran `2eba022534` memuat judul dan ID `10215`. Tabel berakhiran `e083ec0d97` memuat ID yang sama dan periode 31 Maret sampai 23 April 2026. Tabel episode `686fb30a2a` mengaitkan event tersebut dengan episode `5215000`–`5215007`, serta `5215051` dan `5215052`. Bundle lokal `storydata_5215000.unity3d` berhasil diurai dan memuat judul pembuka yang cocok, *悪役令嬢とバニー使い魔*.

## Kandidat movie untuk pemeriksaan scene

| Grup cerita | Movie terkait | Bukti |
| --- | --- | --- |
| Gothic `5215` | `521500000`, `521500401`, `521500601`, `521500701`, `521505201` | Entri `m/t/story_<id>.usm` di `10071920/movie2manifest`, dengan ID episode yang cocok di master data |
| Spring `5144` | `1014401`, `514400601`, `514400701` | Baris tabel `movie` |
| Summer `5098` | `1009801`, `509800001`, `509800601`, `509800701` | Baris tabel `movie` |
| Halloween `5025` | `1002501`, `502500601`, `502500701`, `502500801` | Baris tabel `movie` |
| Dasar `5002` | `1000201`, `500200701` | Baris tabel `movie` |

Untuk Gothic, periksa `m/t/story_521505201.usm` sebagai kandidat pertama. Bagian `5215052` berlabel *Intro Movie* di data episode. Daftar ini mencakup kandidat dari lima event di atas. Kemunculan Kyouka dan timestamp pada masing-masing video masih perlu diperiksa.
