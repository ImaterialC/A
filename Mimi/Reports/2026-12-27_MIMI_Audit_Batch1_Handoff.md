# Mimi · Post-Slice 4 Audit Remediation Batch 1

**Handoff 2026-12-27 — ready for testing and chores.** Runtime behavior remains unverified. No Mimi commit, merge or push.

## State and evidence

- Source workspace `D:\Leave-it-to-Mimi` on `fix/audit-batch1-guards-undo-hygiene`. Checked out `main`, pulled `--ff-only origin main` and branched from [origin/main at e1289dc](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/e1289dc069de01d51cc991fc1fa251c481014b85). Inspect `git diff HEAD`. The 16 deletions are staged, the 15 modifications unstaged. The branch currently tracks `origin/main`.
- [Implementation plan](https://github.com/ImaterialC/A/blob/0a840297e165fc31075536c023981805e3f49067/Mimi/Plans/2026-12-27_MIMI_Audit_Batch1_Guards_Undo_Hygiene_Plan.md) and [audit synthesis](https://github.com/ImaterialC/A/blob/dfcb225071cb3151989d0ab2a5a86d5e60774715/Mimi/Reviews/2026-12-27_MIMI_Dual_AI_6Segment_Mass_Audit_Synthesis.md). Followed the enumerated IDs, four P1 and nine P2. The plan summary counts eight P2.
- Preserved schema `"2"`, Python 3.12 stdlib runtime and decision #2 on omitting defective single-entry candidates in mixed success. Batch 2 and Slice 5 excluded.
- **PASS** `py -3.12 -m py_compile @files` once, exit 0. `$files = @(git diff HEAD --name-only --diff-filter=ACMR -- '*.py')` covered the 13 Python files below.
- **PASS** `py -3.12 -` AST walk over every `Import` and `ImportFrom` in `src/mimi/ops/protocol.py`, exit 0. All 20 distinct roots in `sys.stdlib_module_names`, zero `mimi` or relative imports.
- No failures in either check. **UNVERIFIED** CLI, worker, undo, reset, regression suites, lint, CI and post-run hash parity. No live game testing.

## Contracts and test hooks

Paths starting with a package name are relative to `src/mimi/`.

| ID | Changed files and hooks | Contract and focused probes |
|---|---|---|
| M-P1-01 | `ops/protocol.py` · `detect_wire_echo_leak`, `workpack/validator.py` · `_detect_wire_echo_leak` alias, `workpack/importer.py` | One detector for worker, host and fanout. Step over recognized NGUI/Unity tags, quotes, whitespace and fences per line. Check the wire prefix and exempt the actual payload verbatim in JP, retaining interior tags. Exercise `[FF0000]["batch","x"][-]`, `[-]["status","ok"]`, numeric rows, partial echoes, nested fences and Unity `%3D`. With matching JP tags a leak must still reach `WIRE_ECHO_LEAK` and never become REVIEWED. Preserve literal `[Poison]`, `[1, 2]` and exact JP payloads. Cover ordinary, rescue and fanout paths. |
| M-P1-02 | `xuat/archiver.py` · `_plan_undo_actions`, `_execute_undo_actions` | Execute planned `unlink` before backup restore, including metadata-only files absent at archive time. Preserve forced created/recreated removal, removal counts and empty-directory pruning. Absent destination is a no-op, drift needs force, forced metadata-only restore to a directory fails during planning. Test full and selective parity. |
| M-P1-04 | `ops/reset.py` · `_collect_agent_job_targets`, `_is_verified_mimi_job_run_dir`, `ResetTarget.agent_job`, `_delete_target` | Only direct children of configured `manifest.agent_jobs_root(cfg)` qualify for external job cleanup. Dispatch paths and known IDs confer no authority. A canonical timestamp plus 12 lowercase hex run must contain only worker directories (`wXX` or `bXX`), at least one. Every worker needs safely readable `ASSIGNMENT.json` with matching run/worker, integer version 1 or 2, nonempty assignment ID and packs list, plus `worker.py` containing the exact frozen SHA-256 line bound to those bytes. Recheck before removal. Preserve empty, mixed, partial, prompt-only, unbound legacy and mismatched runs. This checks consistency of local files. A party able to forge both files can reproduce the binding. |
| M-P1-06 | `ops/reset.py` · `_clear_jobs_in_db` | Use `WORKPACK_BINDING_META_PREFIX` for exact `workpack_binding:{wid}` keys of OPEN packs in chunks of 500. Count actual rows removed. Preserve unrelated and non-OPEN bindings. No speculative legacy `v1:` cleanup. Test missing keys and >500 IDs. |
| M-P2-01 | `db/store.py` · `WorkspaceStore.transaction` | Roll back on `BaseException` and re-raise. Inject `KeyboardInterrupt` and `SystemExit`, check transaction closed, call `set_meta`, reopen and prove interrupted writes stayed absent. |
| M-P2-02 | `mimi.bat` | Argument path propagates Python exit status outside the parsed conditional block. Preserve no-argument launcher. |
| M-P2-03 | `audit/auditor.py` · `audit_priconnere_tl` | Check raw RHS with `find_unescaped_equals`. Valid `Key=ATK\=100` and `%3D` stay out of error/fix output. Keep unescaped separators actionable, including earlier malformed syntax handling. |
| M-P2-04 | `extract/global_masterdb.py` · `compute_global_import_fingerprint` | Include newline-strip enabled state and sorted LHS/RHS field lists even when disabled. Reordering is stable, changing either set or the switch invalidates reuse. Expect prior fingerprints to change once. |
| M-P2-06 | `ops/protocol.py` · `check_answer` | Match host Gate 3 via tag multisets. Interleaving is allowed, missing/extra duplicates still fail. Keep other placeholder and newline checks. |
| M-P2-07 | `ops/capacity.py` · `_pack_cohort_key`, `ops/protocol.py` · `_pack_unit_key` | Match `_u?(\d{6})_p\d+_` in both paths. Compare `skills_u100601_p01_…` and plain IDs, explicit unit precedence, shared/unowned cases and bounded partitions. Host key is numeric, worker key textual. |
| M-P2-09 | `config.py` · `load_lexicon`, `tests/test_slice3_five_class_safety_and_lexicon.py`, `tests/test_pr6a_worker_protocol.py` | Normalize CRLF and lone CR to LF before cached parsing and hashing. LF pin for `config/mimi_lexicon.json` is `5b714de221b4d04e3bc14ad7e6af221d51a7d78819de30bd2d6250da7c3c12e8`. Prior raw CRLF identities may differ. Updated pin and selected `protocol.checkpoint_name_for("p1", "e1")` directly in the existing BOM/block test. No new regressions authored. |
| M-P2-10 | `skill/compiler.py` · `dotnet_replacement_to_en` | Single-pass substitution for `$$`, `$n` and `${n}`. Exercise adjacent tokens, literal dollars and literal `\x00MIMI_DOLLAR\x00` without a sentinel collision. |
| M-P2-11 | `config/default_config.json` and `config.py` | Removed inert `require_clean_staged_validation` from defaults, config model and parsing. Legacy JSON key is ignored. Even false cannot disable `require_valid_tree(staging_dir)` before glossary activation. Test invalid staging with both old flag values. |

## Removed files

`git rm -- FETCH_HEAD git py 'Audit/*'` removed three tracked zero-byte root files and the following 13 tracked temporary files. `Audit/` was absent afterward.

```text
Audit/Leave-it-to-Mimi-cross-slice-audit.md
Audit/QwenS1.txt
Audit/QwenS2.txt
Audit/QwenS3.txt
Audit/QwenS4.txt
Audit/QwenS5.txt
Audit/QwenS5b.txt
Audit/QwenS5c.txt
Audit/QwenS6.txt
Audit/leave_it_to_mimi_segment1_audit.md
Audit/leave_it_to_mimi_segment2_audit.md
Audit/segment3_audit_report.md
Audit/segment4_code_audit.md
Audit/segment5-code-audit-e060246.md
```

## Remaining verification

**Known fixture conflict from inspection.** `tests/test_reset.py` seeds `{}` and a lone `PROMPT.txt` in `_seed_jobs_and_staging`, then expects removal in jobs/all. Keep those as preservation negatives. Build positive cases from real exported assignments with `manifest._bind_agent_helper` or the exporter. Replace the positive `workpack_binding:v1:wp_open` seed/assertion with the canonical OPEN key and a non-OPEN control. Assert exact deletion counts. These are predicted conflicts, not observed test failures.

**Protected inputs, pre-edit SHA-256**. Read hashes only. If a baseline differs, record it and do not overwrite or restore the original.

```text
DE49CFE1D653523E60823024D3144C3F51925CC0258A42734B86AAD13BE5310D  D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db
7F8E215784DAC732BC01CD951F1A8482AD996DCC447B74DBBCA0268956B083F4  D:\Leave-it-to-Mimi\data\mimi.db
76A71AC1D06AF481C2B5C9F7231B6D83817AC6B139B310FA0283A6494F69856F  D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak
```

## Prompt untuk agen tester

Salin instruksi berikut bersama tautan permanen laporan ini.

> Anda menangani verifikasi dan chores Post-Slice 4 Audit Batch 1 di `D:\Leave-it-to-Mimi`. Baca laporan ini beserta plan dan synthesis yang ditautkan. Lanjutkan perubahan lokal pada `fix/audit-batch1-guards-undo-hygiene` berbasis `e1289dc069de01d51cc991fc1fa251c481014b85`. Periksa branch, HEAD, `git status`, diff staged dan unstaged serta hash awal sebelum bekerja. Pertahankan semua perubahan yang ada. Jangan checkout ulang, reset atau pull di atas pekerjaan lokal ini.
>
> **Isolasi wajib.** Gunakan salinan program yang mencakup perubahan lokal, fixture sintetis dan direktori kerja sekali pakai. Bersihkan pengaruh variabel `MIMI_*` hanya di proses anak. Pastikan konfigurasi efektif mengarahkan DB, TL, jobs, archive, staging, workpacks, cache, laporan dan semua keluaran ke area uji. Letakkan `--config <file-uji> --json` sebelum subcommand yang memakainya. Jangan mengubah tiga file ber-hash di atas, `C:\[Gacha]\PriconneRe-TL`, `local_config.json`, `GlobalMasterData/`, `D:\Mimi\jobs\` atau file lokal lain milik pengguna. Dilarang `rm -rf`, `mktemp` dan `git clean`. Tidak ada pengujian live game.
>
> **Jalankan program nyata lebih dahulu.** Gunakan checklist berikut dan catat perintah, exit code serta bukti setiap hasil.
>
> - [ ] Di Windows bandingkan `.\mimi.bat --version` dan subcommand tidak valid dengan `py -3.12 -P -m mimi` memakai argumen yang sama dan `PYTHONPATH` ke salinan `src`. Harapkan 0 dan 2. Periksa launcher tanpa argumen secara terisolasi.
> - [ ] Ekspor job sungguhan, jalankan `worker.py batch` dan `worker.py step` lalu impor hasil. Uji wire leak, tag, cohort dan mixed success sesuai tabel. Jalankan `audit --emit-fix-workpacks --out-dir <scratch>` pada TL sintetis dan periksa isi hasil.
> - [ ] Di fixture terpisah jalankan `reset --scope jobs --dry-run` lalu reset aktual. Ulangi untuk `all`. Bandingkan target dengan hasil, binding DB dan jumlah penghapusan. Uji manifest yang menunjuk ke direktori kontrol di luar jobs tetapi masih di scratch, folder bernama run yang palsu, marker berubah setelah perencanaan, dan worker sah bercampur worker cacat.
> - [ ] Buat arsip dan kondisi pemulihan di salinan uji terpisah. Coba tanpa force, `undo --latest --force`, `undo --recover --dry-run --force` dan `undo --recover --force`. Bandingkan file, direktori, penghitung, status pemulihan dan backup. Pastikan dry-run tidak menulis.
> - [ ] Sesuaikan fixture reset sesuai catatan, tambahkan regresi terarah untuk setiap baris tabel dan jalankan suite terkait. Jangan melemahkan assertion. Lanjutkan dengan `py -3.12 -m pytest`, `py -3.12 -m ruff check .`, `git diff --check HEAD` dan pemeriksaan CI repo yang relevan. Catat jumlah pass, skip, gagal, alasan dan gate yang belum dijalankan. Periksa ulang hash, status, cakupan diff dan AST protokol pada hasil akhir.
> - [ ] Batasi koreksi pada Batch 1. Pertahankan `SCHEMA_VERSION = "2"`, runtime Python 3.12 stdlib, nol impor `mimi` di `protocol.py` dan keputusan pemilik #2. Jangan mengerjakan M-P1-03/05, M-P2-05/08/12–17 atau Slice 5.
> - [ ] Laporkan **semua kegagalan**, termasuk yang berhasil diperbaiki, beserta reproduksi, bukti, dampak, hasil ulang dan status UNVERIFIED. Jika gate wajib gagal atau belum terverifikasi, pertahankan bukti dan tahan publikasi yang bergantung padanya. Hanya setelah semua pemeriksaan lokal hijau, Anda diizinkan commit dan push branch secara eksplisit. Verifikasi CI yang berlaku pada SHA tersebut sebelum merge dan push main. Tanpa force push. Setelah seluruhnya hijau dan hasil merge terverifikasi, bersihkan hanya artefak kerja sendiri dan branch yang sudah terintegrasi. Terbitkan laporan verifikasi ke `ImaterialC/A` dan kembalikan URL, SHA, hasil CI dan status akhir.
