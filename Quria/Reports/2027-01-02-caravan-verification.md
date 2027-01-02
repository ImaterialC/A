# Verifikasi dan merge Caravan

- [PR #12](https://github.com/ImaterialC/Quria-Texture-Studio/pull/12) menggabungkan commit fitur `0d67a38` pada `815b422`. Bump otomatis menetapkan `0.1.12` pada `5c85556`.
- Pytest lokal lulus 157 tes dan 68 subtes. GUI offscreen dapat beralih ke Caravan. Data JP lokal menghasilkan 16 draf valid dan 83 skip manual dari 99 tekstur.
- Pada salinan sementara, CLI lulus Run, Preview, dry-run, penolakan apply tanpa ID, dan Promote per ID. Manual baru menghentikan Promote untuk ID terkait. Konflik manual dan berkas yang sudah terpasang mempertahankan keduanya.
- CI PR dan [CI main pada commit merge](https://github.com/ImaterialC/Quria-Texture-Studio/actions/runs/53224680625) lulus. Workflow close untuk mirror gagal memvalidasi GITHUB_REF. [Teardown manual](https://github.com/ImaterialC/Quria-Texture-Studio/actions/runs/53224760979) berhasil.
- Branch fitur, mirror PR, dan artefak sementara khusus Caravan dibersihkan. Perubahan lokal awal pada AGENTS.md dipertahankan. Verifikasi ini tidak mencakup tampilan dalam gim atau persetujuan visual seluruh draf. Promote diuji di salinan sementara.
