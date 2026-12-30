# Misora Auto Story — Evaluasi b01/b24/b25, fastsh, & Lean Improvement Plan (Agent + Web)

**Tanggal:** 2026-12-30  
**Target Repo:** `ImaterialC/Misora-Editor` (baseline `v1.6.4` / `c8b9db91`)  
**Status:** Plan (menunggu persetujuan owner sebelum implementasi kode)

## 1. Evaluasi Ringkas: Temuan Nyata vs. Mana yang "Ngelantur" dari Astra

Berdasarkan pemeriksaan langsung pada `d:\Log.txt`, checkpoint/paket `b01` (`D:\Reference\Misora-Reference\exchange\20261230-3d2a2f95ae\b01`), konfigurasi `b24`/`b25`, laporan audit Astra di `ImaterialC/A`, serta kode sumber aktif Misora (`core/story_worker.py`, `core/story_packet.py`, `core/story_config.py`, `core/story_dispatch.py`, `core/story_web.py`, `core/story_qc.py`):

### A. Yang Valid & Terkonfirmasi di Kode + Data
1. **Batch `b01` (Agent mode) sukses besar secara teknis (99,94%: 13.419/13.427 tersimpan, 8 isolasi), namun membongkar 2 bug desain di `story_worker.py`:**
   - **Bug #1 — Retry per-slot merusak keutuhan satu kotak dialog (29 dari 33 kehilangan token terjadi dalam jarak 1–2 ID dari slot retry):**
     - Terverifikasi langsung pada `1010500` #71–73: `#71` (`うちと[[G_M_2005]]をお祝いする、`) disimpan sebagai `"A sky full of blooming fireworks"`, `#72` (`満開の`) disimpan sebagai `"celebrating me"`, sementara `#73` (`大花火どす♪`) ditolak karena mewarisi `[[G_M_2005]]` lalu di-retry sendirian menjadi `"It's a grand display of fireworks♪"`.
     - **Akar kode:** `core/story_packet.py` menghitung nomor kotak `box` di `addresses`, tetapi tidak memasukkannya ke `packet["lines"][k]`. Akibatnya `core/story_worker.py` tidak tahu batas kotak dialog, langsung mengunci `#71–72` ke `state["t"]`, dan hanya mengirim `#73` saat retry dengan `prev` statis 3 baris sebelum `slots[0]`.
   - **Bug #2 — 7 dari 8 isolasi `b01` (`1008402`) berasal dari kurung guild `【...】` → `[...]` + batas `_MAX_INLINE_SELF_HEAL = 5`:**
     - `TOKEN` di `story_worker.py:19` menangkap `[...]` sebagai NGUI tag. Karena `PROMPT`/`BATCH_RULE` tidak menyebut larangan mengubah `【...】` menjadi `[...]`, 7 baris langsung kena sekaligus → melewati batas `<= 5` → langsung diisolasi permanen tanpa 1 kali kesempatan self-heal.
2. **Batch `b24` & `b25` (Web mode) bermasalah serius — JANGAN Apply massal dulu:**
   - Hanya 9/104 episode (8,65%) lolos teknis, dan 20+ episode mengalami pergeseran pembicara/pilihan pemain (termasuk `1390003` yang lolos seluruh validator saat ini).
   - **Akar kode (3 penyebab konkret):**
     1. **Prompt Web tidak punya contoh format konkret** (`core/story_dispatch.py:39-44`): `DIRECT` hanya menulis `(@v4, @ID + 1 line ... @end)`. AI Web membacanya secara harfiah sebagai `@1 Hello` dalam satu baris → **40 dari 92 berkas langsung ditolak parser**.
     2. **Segmen Web terlalu besar untuk mode one-shot tanpa validator lokal:** Verifikasi langsung pada `b24` dan `b25` menunjukkan **setiap segmen Web berisi 4 episode = 961 s/d 1.598 slot sekaligus** (karena memakai `DEFAULT_HYBRID_BATCH_TOKENS = 45000` yang sama dengan Agent). Saat AI Web menulis 350–450 baris fragmen pendek dalam satu episode tanpa `worker.py`, melompati 1 fragmen pendek (`そっ、` / `やった！`) langsung menggeser seluruh `@ID` di bawahnya lintas pembicara & pilihan pemain.
     3. **`story_qc.py` belum punya deteksi pergeseran pembicara/pilihan** dan `collect()` langsung memanggil `_apply_prepared()` tanpa mode dry-run/inspeksi hasil Web terlebih dulu.
3. **Evaluasi `fastsh`:**
   - **Tetap pakai `fastsh`**, tapi jangan buang waktu mengetes A/B `fastsh`.
   - Total waktu 9 perintah shell di log `b01` hanya **3,05 detik** dari durasi ~8 menit (~0,6% waktu total). `fastsh` memang jauh lebih cepat untuk inspeksi file/JSON (`jq` 0–2 ms vs Python 64–84 ms), tetapi **99%+ waktu habis di generasi LLM + jumlah round-trip window `worker.py`**.

### B. Kenapa Rencana Astra (`2026-12-30-Auto-Story-Agent-Web.md`) Over-Engineered
- Mengusulkan matriks eksperimen riset 1 / 2 / 4 / 6 Agent bersamaan + pengulangan pengukuran + benchmark `fastsh` terpisah + pengukuran compact rate sebelum memperbaiki bug kode yang sudah terang-benderang penyebabnya.
- Mengusulkan kerangka pemulihan generik + UI diff untuk 216 episode lama.

---

## 2. Proposed Changes (Lean, Berdampak Tinggi)

Seluruh perubahan mempertahankan `core/story_worker.py` 100% pure stdlib (zero `core.*` imports), kompatibel mundur dengan paket lama tanpa field `"box"`, dan mematuhi Technical Spec.

### Component 1 — Agent Mode: Konteks Utuh, Box-Boundary Windowing, & Box-Atomic Self-Heal (P0)
- **`core/story_packet.py` (`narrative_packet`)**: teruskan `"box": field["box"]` ke `packet["lines"][k]` saat `box is not None`.
- **`core/story_worker.py`**:
  1. Naikkan kapasitas window dari `120` baris / `6.000` char (tail `150` / `7.500`) menjadi **`350` baris / `14.000` char** (tail **`450` baris / `18.000` char**), dan jangan pernah memutus window di tengah `box` yang sama.
  2. Naikkan `_MAX_INLINE_SELF_HEAL` dari `5` menjadi **`12`**.
  3. **Box-Atomic Inline Self-Heal:** pada kegagalan pertama (retryable), tahan sibling dalam `box` yang sama agar di-retry bersama secara utuh (memperbaiki pola `1010500` #71–73). Jika retry kedua masih gagal, sibling valid tetap disimpan ke `state["t"]` dan hanya slot cacat yang diisolasi permanen.
  4. **Per-Cluster Read-Only Context (`ctx`):** saat retry, kirim hingga 2 baris read-only sebelum dan sesudah *setiap* cluster retry terpisah (bukan hanya 3 baris sebelum `slots[0]`).
  5. **Instruksi eksplisit `【...】`:** tambahkan aturan mempertahankan kurung `【...】` (jangan diubah ke `[...]`) pada `BATCH_RULE` dan `PROMPT`.

### Component 2 — Decoupling Kapasitas Agent vs. Web & Hardening Prompt Web (P0/P1)
- **`core/story_config.py` & `core/story_dispatch.py`**:
  1. Berikan contoh format verbatim multi-baris pada `DIRECT` / `_web_prompt()` + opsi JSON eksplisit agar kesalahan `@ID text` sebaris (40/92 berkas `b24`/`b25`) tidak terulang.
  2. Kecilkan segmen Web: default **`18.000` token + cap maksimal `450` slot per segmen Web** (maksimal 1–2 episode per panggilan Web MCP, episode tunggal > 450 slot tetap utuh).
  3. Pisahkan ukuran segmen Agent agar memanfaatkan 512K context window (target `120.000` token → 3–4 segmen gemuk per batch 400K) + **tail-merge** otomatis jika segmen terakhir < 25% target (menghindari segmen mini seperti `w11` 117 slot).
  4. Tambahkan `collect(..., dry_run=False)` / `--dry-run` agar hasil Web bisa diaudit & dikategorikan tanpa langsung memanggil `_apply_prepared()`.

### Component 3 — Deteksi Pergeseran Pembicara & Pilihan Pemain di `core/story_qc.py` (P0)
- **`choice_alignment_shift`**: tolak slot `role == "choice"` yang diawali fragmen huruf kecil lanjutan klausa atau memiliki ketidakcocokan panjang ekstrem (menangkap `1407003 #52`).
- **`speaker_boundary_shift`**: deteksi transisi pembicara/pilihan di mana awal ujaran baru diawali fragmen huruf kecil non-elipsis atau anomali panjang silang ekstrem; hard-reject jika ≥ 2 batas bermasalah dalam 1 episode (menangkap `1390003 #40–50`), tanpa false positive pada terjemahan Inggris wajar.

### Component 4 — Penanganan Praktis Batch Lama (`b01`, `b24`, `b25`)
- **`b01`:** Jangan ulang seluruh batch. Perbaiki 8 isolasi (`1007011 #6` + `#5–7`, `1008402` 7 slot `【...】`) + ~10 kotak prioritas yang terbukti kehilangan makna, sambil mempertahankan 728 slot tersimpan di checkpoint 2 episode parsial.
- **`b24` & `b25`:** Tahan Apply massal. Jalankan `collect --dry-run` dengan `story_qc` baru untuk menyaring 8 kandidat bersih, lalu kirim ulang sisanya lewat **Agent mode**.

---

## 3. Verification Plan
- Unit test baru pada `tests/test_story_workflow_headless_contract.py` & `tests/test_story_cli_resilience_and_ui.py` (box-atomic self-heal, box-boundary windowing, per-cluster `ctx`, `choice_alignment_shift`, `speaker_boundary_shift`, Web `max_slots` + tail-merge, `collect --dry-run`).
- Validasi read-only `story_qc` baru terhadap sampel nyata `b01` (harus 0 false positive pada episode sehat) dan `b24`/`b25` (harus menangkap `1390003` & `1407003`).
- Jalankan `python -B -W error::SyntaxWarning -m tests.run_tier --tier 1` dan `--tier 2`.
