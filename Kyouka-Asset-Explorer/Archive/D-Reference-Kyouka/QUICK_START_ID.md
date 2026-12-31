# Panduan Mulai — Misora Reference Baru

## Sebelum rapat

1. Ekstrak `Misora-Reference-Starter-Kit.zip`.
2. Buka `INSTALL_TO_GITHUB_PROMPT.md`, salin ke Antigravity, dan izinkan Antigravity memasang dokumen ke checkout lokal `Misora-Reference`.
3. Pastikan Antigravity tidak mengubah `Misora-Editor`, tidak menghapus arsip/gambar, dan belum melakukan commit/push.
4. Selesaikan inventaris RAR di Phase 0 terlebih dahulu. Jangan mulai debat bug sebelum file akses semua AI dinyatakan lengkap.

## Cara mengundang AI

### Phase 0

Setiap AI mendapat dua file: `prompts/phase0/PHASE0_COMMON_RULES.md` dan file khusus model masing-masing (`CHATGPT.md`, `GEMINI.md`, `CLAUDE.md`, `QWEN.md`, `DEEPSEEK.md`, `KIMI.md`, `GROK.md`, atau `META_AI.md`).

### Phase 1–4

Semua AI mendapat prompt shared yang persis sama:

- Phase 1: riset mandiri.
- Phase 2: debat silang dan rekonsiliasi bukti.
- Phase 2.5: daftar lengkap bug/fitur, cek tidak ada yang tertinggal.
- Phase 3: menyepakati urutan implementasi dan prompt per sesi untuk Antigravity.
- Phase 4: Anda mengirim prompt yang disetujui ke Antigravity; tidak ada debat AI.

## Aturan file hasil

Setiap AI harus menamai file hasil dengan fase dan model, misalnya `PHASE1_QWEN.md`. Jangan menimpa laporan lama. Semua pesan untuk AI lain harus berbahasa Inggris dan berupa blok Markdown yang dapat disalin atau file `.md` jika fitur lampiran benar-benar tersedia.

## Rekomendasi saya

Mulai dengan 3–4 AI yang benar-benar dapat memeriksa file, bukan semua model sekaligus. Tambahkan reviewer setelah Phase 0 jika mereka mampu mengakses snapshot yang sama. Untuk mencegah bias, jangan beri hasil AI lain kepada reviewer pada Phase 1. Catatan bug manual Anda juga baru dibuka pada Phase 2.
