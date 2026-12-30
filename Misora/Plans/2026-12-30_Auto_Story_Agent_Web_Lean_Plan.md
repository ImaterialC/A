# Misora Auto Story — Detailed Engineering Plan (Agent Mode + Web Mode + QC Hardening)

**Tanggal:** 2026-12-30  
**Target Repo:** `ImaterialC/Misora-Editor` (baseline `v1.6.4` / `c8b9db91`)  
**Status:** Detailed Plan v2 (menunggu persetujuan owner sebelum implementasi kode)

---

## 1. Goal Description & Forensic Root-Cause Analysis

### 1.1 Data Empiris 216 Episode Nyata (`20261230-3d2a2f95ae`)

Hasil pengukuran langsung pada paket lokal di `D:\Reference\Misora-Reference\exchange\20261230-3d2a2f95ae\`:

| Batch | Tipe Isi | Episode | Total Slot | Slot / Episode (`min / med / p90 / max`) | Est. Token / Episode (`min / med / p90 / max`) | Total Est. Token |
|---|---|---:|---:|---|---|---:|
| `b01` | Tutorial + Early Char | 112 | 13.427 | `2 / 55 / 397 / 601` | `500 / 1.818 / 8.843 / 12.472` | 379.251 |
| `b24` | Modern Char / Event | 48 | 16.344 | `190 / 335 / 412 / 539` | `4.823 / 7.917 / 10.079 / 11.937` | 379.722 |
| `b25` | Modern Char / Event | 56 | 16.360 | `185 / 281 / 391 / 440` | `4.940 / 6.735 / 8.955 / 10.738` | 390.124 |

### 1.2 Lima Akar Masalah Nyata yang Ditemukan di Kode & Data

1. **Akar Masalah #1 — Pembalikan JP (SOV) → EN (SVO) di Dalam Kotak Dialog Multi-Segmen Merusak Terjemahan Saat Retry (`b01`: 33/33 kasus kehilangan token):**
   - Di Priconne ADV, satu kotak dialog visual (`box`) bukan satu `print` panjang, melainkan **2–7 record `print` berurutan (`segment: 0..N`)** — di `b01` terdapat **2.986 kotak multi-segmen** (vs hanya 43 field multi-baris).
   - Contoh terverifikasi dari `jobs/20261230-3d2a2f95ae/*.json` & `.ckpt_*.json`:
     - `1010500` **box 10** (`#71` seg 6, `#72` seg 7, `#73` seg 8): `#71` (`うちと[[G_M_2005]]をお祝いする、`) diterjemahkan `"A sky full of blooming fireworks"`, `#72` `"celebrating me"`, lalu AI menaruh `[[G_M_2005]]` di `#73` (`大花火どす♪`) karena urutan bahasa Inggris SVO.
     - `0000106` **box 1** (`#1–3`), `1008402` **box 82** (`#253–254`), `1009011` **box 59** (`#293–294`): pola identik 100%.
   - `core/story_packet.py` menghitung `field["box"]`, tetapi membuangnya saat membuat `packet["lines"][k]`. `core/story_worker.py` menolak `#73` (`changed mask ownership or spelling`), tetap mengunci `#71` & `#72` ke `state["t"]`, lalu me-retry `#73` sendirian dengan konteks `prev` statis (`order[:order.index(slots[0])][-3:]`).
   - Empat kasus tersisa (`1008501`/`1008502` #253 & #406) adalah episode varian paralel di segmen yang sama (`w09`) yang menyalin hasil `1008402` yang sudah rusak akibat bug tersebut.

2. **Akar Masalah #2 — Window & Segmen Agent Terlalu Sempit untuk Context Window 512K:**
   - `core/story_worker.py` mengunci `_WINDOW_MAX_LINES = 120`, `_WINDOW_MAX_CHARS = 6000`, tail `150` / `7500` → episode modern standar (280–412 baris) dipecah paksa menjadi 3–4 turn terpisah dan bisa terbelah di tengah kotak dialog.
   - `core/story_config.py` memakai `DEFAULT_HYBRID_BATCH_TOKENS = 45000` untuk dua tujuan bertolak belakang: terlalu kecil untuk Agent 512K (11 segmen + sisa `w11` 117 slot; context baru terpakai 67,2K / 512K = 13%) namun terlalu besar untuk Web one-shot (4 episode = 961–1.598 slot per segmen di `b24`/`b25`).

3. **Akar Masalah #3 — 7 dari 8 Isolasi `b01` (`1008402`) Akibat `【...】` → `[...]` + Cap Self-Heal `<= 5`:**
   - `TOKEN` di `core/story_worker.py` menangkap `[...]` sebagai markup NGUI. `PROMPT` & `BATCH_RULE` tidak melarang konversi `【...】` → `[...]`. Tujuh baris gagal sekaligus melewati batas `_MAX_INLINE_SELF_HEAL = 5` → langsung isolasi permanen.

4. **Akar Masalah #4 — Kegagalan Struktural Web Mode (`b24`/`b25`: 9/104 Lolos Teknis, 20+ Episode Speaker-Shift):**
   - **40/92 berkas gagal format** karena `DIRECT` di `core/story_dispatch.py` hanya menulis `(@v4, @ID + 1 line ... @end)` tanpa contoh multi-baris.
   - **20+ episode geser pembicara/pilihan pemain** (termasuk `1390003` yang lolos validator & `1407003 #52` `やった！` → `"plenty of your favorite dishes♪"`): dipicu segmen Web 1.000–1.600 slot one-shot + belum adanya detektor shift di `core/story_qc.py` + `collect()` langsung memanggil `_apply_prepared()` tanpa `--dry-run`.

5. **Status `fastsh` & Alasan Menolak Over-Engineering Rencana Astra:**
   - Total durasi 9 perintah utama di `Log.txt` hanya 3,054 detik dari ~7m 52s (~0,6%). `fastsh` tetap dipakai untuk inspeksi ringan (`jq` 0–2 ms vs Python 64 ms), tanpa perlu eksperimen matriks 1/2/4/6 Agent atau benchmark A/B `fastsh`.

---

## 2. Keputusan Desain yang Membutuhkan Konfirmasi Owner

1. **Kebijakan Mask `[[G_...]]` Dalam Satu Kotak Dialog:**
   - **Opsi 1A (Recommended):** Pertahankan `core/glossary_v4/` (`Assignment.finish`) tetap ketat per-slot + tambahkan instruksi pin per-baris + **Box-Atomic Inline Self-Heal** + warning `box_mask_drop`. Zero risiko terhadap kontrak Tier 1 `glossary_v4`.
   - **Opsi 1B (Alternatif):** Izinkan perpindahan mask `[[G_...]]` khusus antar-slot dialog di dalam `box` & `speaker` yang sama selama total konservasi mask di kotak tetap sama (`box_ledger` opsional pada `Assignment.finish` + `story_worker.py`). `{0}`, tag, ruby, `ui`/`label`/`choice` tetap ketat per-slot.
2. **Decoupling Hybrid `agent_groups` (`a01..aK`) vs. Web `segments` (`w01..wN`):**
   - `ASSIGNMENT.json["segments"]` (`w01..wN`) diturunkan ke `<= 18.000` token & `<= 450` slot (1–2 ep, aman untuk Web/ZIP).
   - `ASSIGNMENT.json["agent_groups"]` (`a01..aK`) menargetkan `120.000` token + tail-merge `< 25%` (3–4 subagent seimbang per batch 400K, diurutkan terberat dulu), dan `worker.py --segment` menerima `aXX` maupun `wXX`.
3. **Kebijakan Parser Web & Pemulihan `b24`/`b25`:**
   - Pertahankan `decode_episode_reply()` fail-closed untuk run baru. Tambahkan `collect --dry-run` untuk menyaring kandidat bersih `b24`/`b25`, lalu alihkan episode yang gagal/geser ke Agent mode.

---

## 3. Proposed Changes

### Component 1 — `core/story_packet.py`
- Di `narrative_packet()`, tambahkan `line["box"] = field["box"]` saat `field.get("box") is not None` dan `role in ("dialogue", "narration")`. Kompatibel mundur penuh dengan paket lama (`line.get("box")` default `None`).

### Component 2 — `core/story_worker.py` (100% pure stdlib, zero `core.*`)
1. **Window & Self-Heal:** `_WINDOW_MAX_LINES = 350`, `_WINDOW_MAX_CHARS = 14000`, `_WINDOW_TAIL_MAX_LINES = 480`, `_WINDOW_TAIL_MAX_CHARS = 20000`, `_WINDOW_BOX_OVERFLOW_MAX = 15`, `_MAX_INLINE_SELF_HEAL = 12`.
2. **Box-Boundary Windowing:** `_window()` menuntaskan seluruh slot tersisa dari `box` aktif sebelum memutus window, dan `_print_window()` menyertakan `"box"` pada setiap baris.
3. **Box-Atomic Inline Self-Heal:** Pada kegagalan pertama (`1 <= len(isolated) <= 12`), tahan sibling valid di `box` yang sama ke `state["box_staged"]` dan kirim seluruh kotak untuk diperbaiki bersama. Pada kegagalan ke-2, sibling valid tetap diselamatkan ke `state["t"]` dan hanya slot cacat yang masuk isolasi permanen (patuh Technical Spec).
4. **Per-Cluster Read-Only Context (`["ctx", ...]`):** Saat retry, kirim hingga 2 baris read-only sebelum dan sesudah *setiap* cluster retry terpisah.
5. **Resolusi `aXX` & `wXX`:** `_SEGMENT_ID_RE = re.compile(r"^[aw][0-9]{2,}$")`, `_SEG_OUT_RE`, `_SEG_SEEN_RE`, validasi `agent_groups` di `check_job_hygiene()`.
6. **Instruksi `【...】` & Ringkasan QA (`["qa", ...]`):** Perbarui `BATCH_RULE` + emit peringatan non-blocking bila token `[[G_...]]` non-`self` hilang sama sekali di suatu `box`.

### Component 3 — `core/story_qc.py` (Terverifikasi Empiris 0 FP di 12.691 Baris `b01`)
1. **Helper `_sentence_start_text()`:** Hapus hanya tag format (`[color=...]`, `<b>`, `[rub:...]`), ganti `{0}`/`{playername}`/`[[G_...]]` menjadi `"X"` (terbukti mencegah 4/4 false positive `{0} and ...` di `b01`), abaikan awalan elipsis (`...`/`…`/`—`).
2. **Check 2a-4 (`choice_continuation_fragment` / `choice_length_mismatch`):** Tangkap slot `choice` yang diawali fragmen huruf kecil lanjutan atau anomali panjang ekstrem (`1407003 #52`, `1396001 #173`).
3. **Check 2a-5 (`speaker_shift_detected`):** Periksa setiap transisi batas pembicara/kotak baru; hard-reject jika `>= 2` batas bermasalah (atau `>= 1` choice + `>= 1` batas pembicara) dalam satu episode (`1390003 #40–50`); 1 batas ringan saja → `warning`.
4. **Check 2a-6 (`box_mask_drop`, warning non-blocking):** Catat kotak yang kehilangan mask non-`self` seluruhnya ke `.review.json` / dashboard `flags`.

### Component 4 — `core/story_config.py`, `core/story_dispatch.py`, `core/story_workflow.py`, `core/story_launcher.py`, `core/story_dashboard.py`
1. **`story_config.py`:** Tambah `DEFAULT_HYBRID_AGENT_SEGMENT_TOKENS = 120000`, `DEFAULT_WEB_MAX_SLOTS = 450`; ubah default `DEFAULT_HYBRID_BATCH_TOKENS = 18000` & `DEFAULT_WEB_BATCH_TOKENS = 18000` (config lama tetap valid).
2. **`story_dispatch.py`:**
   - Tambahkan aturan `【...】` & pin mask di `PROMPT`, dan contoh multi-baris verbatim `@v4\n@1\n...\n@end` + opsi JSON di `DIRECT` / `_web_prompt()`.
   - Tambah `slot_map`, `max_slots`, dan `tail_merge_ratio` di `partition_episodes_by_tokens()`.
   - Perbarui `partition_nested_hybrid()` menghasilkan `segments` (`w01..wN`, ≤ 450 slot) dan `agent_groups` (`a01..aK`, ~120K tok, tail-merge `< 25%`, terberat dulu).
   - Tambah `collect(..., dry_run=False)` untuk audit & kategorisasi tanpa side-effect / tanpa Apply.
3. **`story_workflow.py`, `story_launcher.py`, `story_dashboard.py`:**
   - Wire `--dry-run` di `collect` CLI & menu launcher **"Inspect / Dry-Run Collect (No Apply)"**.
   - Wire `hybrid_agent_segment_tokens` di Settings & CLI.
   - Tampilkan bar **Agent Parallel Groups (`a01..aK`)** dengan jumlah slot + tombol copy prompt di kartu Hybrid dashboard.

### Component 5 — Penanganan Praktis Batch Lama (`b01`, `b24`, `b25`)
- **`b01`:** Selesaikan 2 episode parsial (`1007011`, `1008402` — pertahankan 728 slot tersimpan) + perbaiki ~10 kotak prioritas kehilangan makna → `collect --dry-run` → Apply.
- **`b24`/`b25`:** `collect --dry-run` dengan `story_qc` baru → Apply hanya kandidat bersih terverifikasi → kerjakan ulang sisanya via **Agent mode**.

---

## 4. Verification Plan

1. **10 Unit Test Baru** di `tests/test_story_workflow_headless_contract.py` & `tests/test_story_cli_resilience_and_ui.py` mencakup: box-boundary windowing, box-atomic self-heal + fallback partial-save pada gagal ke-2, 7x bracket self-heal (`<= 12`), per-cluster `ctx`, `aXX`/`wXX` hygiene, Web `max_slots` + Agent tail-merge, `choice_alignment_shift` & `speaker_shift_detected` (0 FP), `collect --dry-run`, prompt verbatim, dan pure-stdlib worker boundary.
2. **Validasi Empiris Read-Only:** Uji `story_qc` baru pada seluruh 110 episode selesai `b01` (target: 0 FP hard error) dan rekonstruksi `1390003` & `1407003` (target: tertangkap hard error).
3. **CI Gates:**
   ```powershell
   python -B -W error::SyntaxWarning -m tests.run_tier --tier 1
   python -B -W error::SyntaxWarning -m tests.run_tier --tier 2
   python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
   ```
