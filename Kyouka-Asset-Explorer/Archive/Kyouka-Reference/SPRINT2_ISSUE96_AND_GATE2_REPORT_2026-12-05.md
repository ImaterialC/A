# Sprint 2 Report — Issue #96 Bounded Windows Check (`consttext`) & Issue #100 Gate 2 Maintainer Replay

- **Date:** 2026-12-05
- **Lead Developer:** Gemini Neon
- **Mode:** Strictly read-only research & validation (zero tracked files edited in `D:\Kyouka-Asset-Explorer-Beta` or `D:\Kyouka-Reference`; all temporary scripts, venv, acquired `consttext` bundle, and decoded SQLite written strictly outside both git repos under `D:\kyouka_sprint2_tmp\`)
- **Repos verified clean:**
  - `D:\Kyouka-Asset-Explorer-Beta` (`feat/source-map-story-movie-handlers-1.0.90`, HEAD `34ce352`)
  - `D:\Kyouka-Reference` (`main`, HEAD `ceb660c`)

---

## Part 1 — Issue #96 Final Bounded Windows Check (`consttext` vs `master.db`)

### 1.1 `consttext_consttext.unity3d` Live Windows Acquisition & Provenance
Acquired **only** `a/consttext_consttext.unity3d` using Kyouka's live `AssetManifest` / `Manifest` / `RobustDownloader` (`PricoHost.JP`, `ManifestType.ASSET`) into `D:\kyouka_sprint2_tmp\issue96\`:

| Field | Value |
| :--- | :--- |
| Live Windows TruthVersion probe | `10071800` |
| Requested TruthVersion | `10071800` |
| Manifest | `consttext2_assetmanifest` |
| Raw manifest row | `a/consttext_consttext.unity3d,dc64fb548d5521d203e35066c46fb7c1,d86f65e5d9f7a393,tutorial0,197638,` |
| Pool token (field 3) | `d86f65e5d9f7a393` |
| Expected / Actual size | `197,638` / `197,638` bytes (`size_match = true`) |
| Expected field-2 MD5 / Actual MD5 | `dc64fb548d5521d203e35066c46fb7c1` / `dc64fb548d5521d203e35066c46fb7c1` (`md5_match = true`) |
| Actual local SHA-256 | `3af3b95c4cb522951643dce78d8bda719d914d26a0e2398178a9bf5283bb921b` |
| Local temporary path | `D:\kyouka_sprint2_tmp\issue96\a\consttext\assetbundle\consttext_consttext.unity3d` |

### 1.2 `Elements.ConstTextScriptableObject` Inspection
- **MonoScript:** `Elements.ConstTextScriptableObject` (`Assembly-CSharp`, `path_id = -188041873850550159`)
- **MonoBehaviour (`m_Name = "ConstText"`, `path_id = -1101300819050825061`):**
  - `dataArray` total entries: `10,092`
  - Distinct `TextString` values: `8,298`
  - Empty `TextString` entries: `141`

### 1.3 Exact Japanese String-Equality Fingerprint Checks vs `master.db` (`?mode=ro&immutable=1`)
- **Master DB:** `D:\Kyouka-Asset-Explorer-Beta\master.db` (`52,756,480` bytes, SHA-256 `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e`)

| Domain | `table.column` | Total Rows | Non-Empty Rows | Distinct Non-Empty Strings | Exact Intersection Count | Matched `TextId` Keys / Notes |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **Guildhouse** | `room_unit_comments.description` | 9,373 | 9,373 | 9,054 | **0** | `0/20` on 20-string sample; `0` on full set; `0` extra even after `\n` / strip normalization |
| **Unit Skills** | `skill_data.description` | 8,192 | 2,935 | 1,820 | **0** | `0` exact; `0` extra after normalization |
| **Unit Skills** | `skill_action.description` | 24,925 | 8,414 | 1,892 | **2** | Generic single-word combat/UI tokens only: `"UB"` (`TextId: 1155583009`, 2 rows: `action_id` `312400101`, `312400301`) and `"ダメージ"` (`TextId: 1637859529`, 9 rows e.g. `205900101`, `206000101`, ...). **0** full-sentence skill descriptions match. |
| **Monster** | `unit_enemy_data.comment` | 2,482 | 2,185 | 1,722 | **0** | `0` exact; `0` extra after normalization |
| **Monster** | `enemy_comment_override.comment` | 261 | 261 | 139 | **0** | `0` exact; `0` extra after normalization |

#### Guildhouse 20-String Sample (`room_unit_comments.description`, `ORDER BY ROWID LIMIT 20`)
All `20/20` distinct strings had `in_consttext_exact = false`:
1. `ここに困ってる人は\nいないよね…？\nよかった♪`
2. `冒険の準備準備…\nうん、忘れ物はなし！\n…あっ！`
3. `リズムを意識して…\nわんつーわんつー！\nうん、調子はバッチリ`
4. `ここで特訓していい？\n物は壊さないように\n気をつけるね！`
5. `なんか落ち着かないや\nもしかして、\n困ってる人が\n近くにいるのかな…？`
6. `えへへ…いつも\n一緒にいてくれて\nありがとねっ！`
7. `ちゃんと覚えてるよ\n騎士くんの声…\nあの時はありがとね！`
8. `あははっ！\nやったなー！\nお返しだー！\nこちょこちょこちょ…`
9. `どうしたの？\nもしかして困ってる？\nあたしにまかせて！`
10. `えっとね…しっぽは\n触っちゃダメだよ？`
11. `反応しない特訓…\nだったけど無理～！\n悔しいよぉ～！`
12. `ふぁふぃ？\nやられた～！　ほっぺ\nぷにぷにしないでぇ～`
13. `えへへ…\n騎士くんの手だ…\nあったかいな…♪`
14. `おはよー！\n今日も元気に\nいっちゃうよー！`
15. `ユイちゃんに\nおやつ作って\nもらおうかな～♪`
16. `寝るのも修行だって\nこないだレイさんが\n言ってたんだ…`
17. `ちゃんとケアして\n傷が残らないように\nしないと…`
18. `一回休むと\nこのままずるずる\nいきそう…`
19. `新しい練習相手に…\nって冗談だよ冗談！\n本気じゃないから！`
20. `落ち着くなぁ～\n心だけじゃなくて\n体もほぐれそう♪`

**Part 1 Conclusion:** On Windows JP TruthVersion `10071800`, `consttext_consttext.unity3d` (`10,092` entries / `8,298` distinct strings) is **not** the source of Guildhouse comments, Unit Skill descriptions, or Monster comments (`0` sentence-level matches across all 5 checked Master DB columns; only 2 generic single-word UI/combat tokens `"UB"` and `"ダメージ"` coincide in `skill_action.description`).

---

## Part 2 — Issue #100 Gate 2: Independent Maintainer Replay (`sandbox/coneshell-v3/coneshell_v3.py`)

### 2.1 Environment, `SHA256SUMS.txt` & Synthetic Pytest Suite
- **`D:\Kyouka-Reference` HEAD:** `ceb660c` (up to date with `origin/main`)
- **Runtime versions (isolated venv `D:\kyouka_sprint2_tmp\venv`):**
  - Python: `3.12.10 (tags/v3.12.10:0cc8128, Apr  8 2025, 12:21:36) [MSC v.1943 64 bit (AMD64)]`
  - `cryptography`: `46.0.4`
  - `sqlite3`: `3.49.1`
  - `pytest`: `9.0.2`
- **`sandbox/coneshell-v3/SHA256SUMS.txt` verification:** **7 / 7 matched**:
  - `coneshell_v3.py`: `ac400e71ca4cbecaf0b136908b8e34f8b95a8e46ef7b5ff9c9f099dc872f7235` (`match=True`)
  - `test_coneshell_v3.py`: `6cf1ae4e34e840b4fa81c87d4d281c07f76572021e44ca5c1b1408027c69ed7d` (`match=True`)
  - `README.md`: `349890498eaa2a9ac4e0c0036c892f6e1ce4a0cbb195d6a84732f5025a7fcc01` (`match=True`)
  - `PHASE_B_STATUS.md`: `51de4671e472ae92fa527f8e19c57c898f81b956da71533d8fb4c0932b7cf067` (`match=True`)
  - `LICENSE`: `699ff3418d17168f847f888aa56043dc2164053d4d585d83e08e4a270fd9e5fc` (`match=True`)
  - `requirements.txt`: `ba5dd4592ae2d0d83245ce3e3ef8be50cd4bf93fc2fb9577caf7219d2ac3800d` (`match=True`)
  - `requirements-dev.txt`: `693d97bdd0fb5283060c3efadf25a90d0c3b59be09b25fac59f5f1c68a1f993b` (`match=True`)
- **Synthetic pytest suite (`pytest -p no:cacheprovider -v test_coneshell_v3.py`):**
  - **33 passed, 2 skipped in 2.72s**
  - Skipped tests (Windows platform/privilege conditions): `test_symlink_input_is_rejected`, `test_fifo_input_is_rejected_before_read_open`

### 2.2 Local Tally / Certificate Check & Replay Execution (Case B)
- **Tally / certificate availability:** Checked project/working folders (`D:\CDN`, `D:\Reference`, `D:\Kyouka-Asset-Explorer`, `D:\priconne-asset-extractor`, `D:\priconne-asset-extractor-main`, `D:\priconneExtractorTemp`, `D:\priconne_backup_archive`, `D:\KimiData`, `D:\Tools`, `D:\Temp`) without searching outside working/project folders. No 524-byte tally or 472-byte VFS certificate file was found.
- **`RSA_REPLAY_BLOCKED: no local tally/certificate file available`**
- Executed **Case B** using the actual CLI flag `--skip-signature` (note: `coneshell_v3.py` defines `--skip-signature`, not `--skip-rsa-verify`):
  - Input: `D:\Kyouka-Reference\sample\masterdata_master_0003.cdb`
  - Output (retained for Gate 3): `D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite`
  - Report: `D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_report.json`

### 2.3 Exact Gate 2 Replay Results

| Metric | Observed Value |
| :--- | :--- |
| CLI exit code | `2` |
| `outcome` | `"partial"` |
| `message` | `"Payload was extracted and SQLite-validated, but publisher RSA verification was explicitly skipped."` |
| `rsa_signature.status` | `"skipped_by_config"` (`certificate_key_derivation: skipped`, `rsa_signature_verify: skipped`) |
| `aes_gcm.status` | `"authenticated"` (`aes_gcm_decrypt: passed`, `plaintext_bytes: 30,506,423`) |
| Input size (before & after) | `30,506,739` bytes |
| Input MD5 | `94cbee8de322e37c14764107de642741` |
| Input SHA-256 (before) | `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` |
| Input SHA-256 (after) | `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473` (raw `0003.cdb` unchanged) |
| Output SQLite size | `112,132,096` bytes (`promoted: true`) |
| Output SQLite SHA-256 | `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d` (matches `--expected-output-sha256`) |
| `PRAGMA quick_check` | `ok` |
| `PRAGMA page_size` / `PRAGMA page_count` | `4096` / `27376` (`user_version = 0`, `application_id = 0`) |
| `sqlite_master` total objects | `2,025` tables + `1,362` indexes |
| `v1_*` table count | `2,024` |
| Non-`v1_*` named game tables | `0` (`[]`) |
| `sqlite_internal` tables | `["sqlite_stat1"]` (`1` table) |

**Part 2 Conclusion:** AES-GCM decryption, raw LZ4 decompression (`30,506,419` -> `112,132,096` bytes, expansion ratio `3.6756885821308622`), SQLite validation (`quick_check = ok`, `2,024` `v1_*` tables + `sqlite_stat1`), and exact output SHA-256 (`e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`) are independently reproduced on Windows (`exit_code = 2`, `partial`). Publisher RSA signature verification remains **`RSA_REPLAY_BLOCKED: no local tally/certificate file available`**.
