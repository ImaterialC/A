# Sprint 4 Track A: `v1_<hash>` Deobfuscation Map & `0004.cdb` Structural Probe (Read-Only)

**Date:** 2026-12-05  
**Executor:** Antigravity (local read-only inspection)  
**Lead Developer:** Gemini Neon  
**Mode:** Strictly read-only research (`?mode=ro&immutable=1` on SQLite inputs; no tracked files modified in `D:\Kyouka-Asset-Explorer-Beta` or `D:\Kyouka-Reference`; no Phase C code added to Beta)

---

## 1. Part 1 — Deterministic `v1_<hash>` Table & Column Mapping (`master_0003_decoded.sqlite` vs `master.db`)

**Inputs inspected (read-only):**
- `D:\kyouka_sprint2_tmp\cdb_gate2\master_0003_decoded.sqlite` — SHA-256 `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d` (`112,132,096` bytes; `2,025` tables = `2,024` `v1_<64hex>` tables + `sqlite_stat1`; `1,362` indexes)
- `D:\Kyouka-Asset-Explorer-Beta\master.db` — SHA-256 `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e` (`998` tables)

### Key Structural Discovery: Twin-Pair `v1_<hash>` Layout
Every logical table in `master_0003_decoded.sqlite` appears **twice** (`2,024` `v1_<64hex>` tables = `1,012` twin pairs). Across all `1,012` `(col_count, row_count)` buckets, every bucket count is even (`(2, 647), (4, 66), (6, 27), (8, 9), (10, 7), (12, 1), (14, 3), (16, 2), (18, 3), (22, 1)`). Each twin pair contains identical row multisets and equivalent index structures, but uses two distinct `v1_<64hex>` table names, permuted column orders, and completely disjoint 64-hex column hashes (without `v1_` prefix on column names).

### 8-Table Mapping Summary

All 8 target tables matched **100% of rows** verbatim on key and Japanese text columns (note: in `master.db`, `skill_data` and `unit_data` carry downstream translation columns `name_jp`, `description_jp`, and `unit_name_jp` with English text in `name`/`description`/`unit_name` for translated rows; `0003` matches the `*_jp` columns `8,192/8,192` and `465/465`). `story_detail` in `0003` has 1 additional `INTEGER NOT NULL` column (`0dc384b3...`, values `0`×3048, `1`×3) not present in `master.db`.

| Plaintext Table | `v1_<hash>` Table (Copy 1 / Copy 2) | Rows (`0003` vs `master.db`) | Key & Text Columns Mapped (Copy 1 `col_idx: hash` / Copy 2 `col_idx: hash`) | 3-Row Exact Match? |
|---|---|---:|---|---|
| `unit_comments` | **C1:** `v1_2d3c80210d1a2d394afce49dd350281d0753b0a4275637e20abf6c34b27b5fff`<br>**C2:** `v1_e220ad9bb5aed052a3af23ae17901324256deb59df107e8bb846c15d0cc7b378` | `4,659` / `4,659` (16 cols) | `id` (PK): `8:4ac556f6...` / `2:dfcda301...`<br>`unit_id`: `3:76b6893d...` / `4:f2d5ef4d...`<br>`voice_id`: `7:aa44e230...` / `3:c65d5d1a...`<br>`description`: `10:05a5937d...` / `7:a0689f22...` | **YES** (4,659/4,659; 3 JP rows verified verbatim, e.g. `id=1001001..1001003`) |
| `room_unit_comments` | **C1:** `v1_4277ab78772940d1077ab778228c21e6ad649b0d02b869eaed13ba88cdadc5db`<br>**C2:** `v1_c52b91ea100577c01fd75c80835ee30722158c89c4db027670735bae1cf87fe5` | `9,373` / `9,373` (9 cols) | `unit_id` (PK1): `2:0af1dcd2...` / `5:e588054c...`<br>`trigger` (PK2): `8:14f9f7c1...` / `1:838b8e1e...`<br>`voice_id` (PK3): `6:ffbaea6c...` / `8:6b5b2f56...`<br>`time` (PK4): `3:860bdec2...` / `7:f2fc9b59...`<br>`id`: `0:ba8da6ef...` / `6:cc75950a...`<br>`description`: `7:57ffa866...` / `0:d9fa1284...` | **YES** (9,373/9,373; 3 JP rows verified verbatim, e.g. `id=10464, 3204, 10461`) |
| `skill_data` | **C1:** `v1_252418e9934d816798f32c28d29587a68f9b34003ccbaca9494d252b1669fe51`<br>**C2:** `v1_febe932bb349508650ebbbb4753688afc44fa28ad0741dc22c97018cc4d881eb` | `8,192` / `8,192` (48 cols vs 50 TL) | `skill_id` (PK): `29:25cedf16...` / `44:12aa6235...`<br>`name` (`name_jp`): `33:0ffb9e8b...` / `40:e6e76401...`<br>`description` (`description_jp`): `28:c3581b6f...` / `2:c3dc38a2...` | **YES** (8,192/8,192 vs `*_jp`; 3 JP rows verified verbatim, `skill_id=1001001..1001003`) |
| `skill_action` | **C1:** `v1_24a9312c7e971f8f6f2875ac8905a3947de09f104a05003207d9dc5514fe941b`<br>**C2:** `v1_d8cf7acb64da141c2c70c66935b2d438ef22c067f9231172e1bc580efcd1eefb` | `24,925` / `24,925` (21 cols) | `action_id` (PK): `17:2c4023c7...` / `1:3c89e772...`<br>`level_up_disp`: `1:495e4f01...` / `14:29a59fef...`<br>`description`: `14:886009bf...` / `6:eb8a5263...` | **YES** (24,925/24,925; 3 JP rows verified verbatim, `action_id=100100101, 100100103, 100100201`) |
| `unit_enemy_data` | **C1:** `v1_1832906ca69b00b396392c6b062066dbdb4caedb9fa8d3308ee86ba4e22d123a`<br>**C2:** `v1_6765820aa815dae20c20c2c16a97cf9b6cd77574e674348ff3d246385b82b63e` | `2,482` / `2,482` (13 cols) | `unit_id` (PK): `4:db693a5f...` / `0:198080fc...`<br>`unit_name`: `0:c4ade76a...` / `12:886f2bad...`<br>`comment`: `8:59f12e77...` / `7:8f81ff32...` | **YES** (2,482/2,482; 3 JP rows verified verbatim, `unit_id=200100, 200101, 200200`) |
| `enemy_comment_override` | **C1:** `v1_1bfe29c29f6bc18674e44520999265c39c642f1d8b74910bd3390878363e6290`<br>**C2:** `v1_eb435260eca584735513f4a4a6938f5ba38b90555a9d9872fa262cf1d08e729a` | `261` / `261` (2 cols) | `enemy_id` (PK): `1:32b85180...` / `0:faa2ab2a...`<br>`comment`: `0:09034af9...` / `1:bebb474a...` | **YES** (261/261; 3 JP rows verified verbatim, `enemy_id=105790401, 105790601, 105800101`) |
| `unit_data` *(anchor)* | **C1:** `v1_1e83e7e56ec98837186bca2bf1c7f12329dbd9a381e8de0fa4a279c8987d5ea5`<br>**C2:** `v1_bbc4b012ab5d83ce83b76cd2a1474b8fe57a28552ca1150e7e07bb3d975edf46` | `465` / `465` (25 cols vs 26 TL) | `unit_id` (PK): `16:f752d24b...` / `15:0a413791...`<br>`unit_name` (`unit_name_jp`): `24:13f09af4...` / `11:43597e0b...`<br>`kana`: `23:3ff3ef3a...` / `7:27dc13bd...`<br>`comment`: `1:a9eeec1d...` / `12:403462ba...` | **YES** (465/465 vs `unit_name_jp`/`kana`/`comment`; 3 JP rows verified verbatim, `unit_id=100101, 100201, 100301`) |
| `story_detail` *(anchor)* | **C1:** `v1_8698b811673b18f0bca3f695e2e53b81adcd93466fbc4902f868100425e13c44`<br>**C2:** `v1_d3183ecac4ef81487617a2f4e6e9ac4ab9fd8dc952ebc722cd8cc4c90aa83e01` | `3,051` / `3,051` (30 cols vs 29) | `story_id` (PK): `17:d7168f6c...` / `12:2a362b6b...`<br>`story_group_id`: `5:b7871e2d...` / `2:dbc40b0f...`<br>`title`: `13:c8eee193...` / `8:bb56a473...`<br>`sub_title`: `16:843dc037...` / `25:6808b327...` | **YES** (3,051/3,051; 3 JP rows verified verbatim, `story_id=1001001..1001003`) |

<details>
<summary>Exact Copy-1 <code>CREATE TABLE</code> DDLs recorded from <code>master_0003_decoded.sqlite</code> (click to expand)</summary>

1. **`unit_comments`**
```sql
CREATE TABLE 'v1_2d3c80210d1a2d394afce49dd350281d0753b0a4275637e20abf6c34b27b5fff' ('9693e42422474eb692a675ea08138bb78d41e040267ab82853c1a83dd60fd13c' INTEGER NOT NULL, '3a783322485c604b80c634b815ae59461c3a6e25ea5ae1296a75c165084c0695' INTEGER NOT NULL, 'e528ebf854a52d70de89a3e9b440ec78bd3ea4c02cf7bab01a2361f8ee1de7f7' REAL NOT NULL, '76b6893d199afa38ea88a0d99cee1f76dbafa279b6fb0c6918a9c22b61872f38' INTEGER NOT NULL, '1cc634d930019cb7c50e6da54761b96bb83f28eb6bc86c29823fb7b557f5d6d7' INTEGER NOT NULL, '5f5b2b4646b957e9adf08980cce328cfac095ed0dd5f46c8e65eae82987ee5f3' INTEGER NOT NULL, '73970df6d0965d77492148cdee10a2c994506f800a391e1ef479d8da7528aeec' INTEGER NOT NULL, 'aa44e230ee2433fb8a8b5758295ce891a02cb85ba351163581f427d7558aa223' INTEGER NOT NULL, '4ac556f631c38f5a0d9acd469aacfd96a93480bc9a3b1cc1c51ec13c6d74f23f' INTEGER NOT NULL, 'f9ed0f9e7a98346fc1eb27c2ae2be2051fda400f53e283d3632857c54d354262' INTEGER NOT NULL, '05a5937d95e7021691c36101583eb49adc816e217a1696d910a137be777f8d27' TEXT NOT NULL, 'cdb523f38a2d0ebbc980f85f491227888fb2e60a81d24ad3647adbf6ca87295f' REAL NOT NULL, 'e1e6b0dfd9510c4928505eecb9f4c75554fddc89b57a5ae33c3e2f4ea5f99512' INTEGER NOT NULL, '434e53fb3be5d4558963f11c67685a96b2a13e4a6c3e4e9b731393dcdf593983' INTEGER NOT NULL, '841770ef88540efb9c36259c3919960dca48f264b08d00908107739dff9fdf83' INTEGER NOT NULL, '3c6ddff666fe64062fadaaf71419ed9be9c5c4170351d74871a58feb66349ed7' REAL NOT NULL, PRIMARY KEY('4ac556f631c38f5a0d9acd469aacfd96a93480bc9a3b1cc1c51ec13c6d74f23f'))
```
2. **`room_unit_comments`**
```sql
CREATE TABLE 'v1_4277ab78772940d1077ab778228c21e6ad649b0d02b869eaed13ba88cdadc5db' ('ba8da6efc454e6ebe9ad4456c83c53ace5871b323cab3baa97a3b988368bb38e' INTEGER NOT NULL, '22a6570c97ae0ac270ea91ec593346246208a3033b8b4c0df0fbd0d395b0f734' INTEGER NOT NULL, '0af1dcd2021e23cd89ab59bfaf96169a7e753d4e85a353031117b8fc39a69f65' INTEGER NOT NULL, '860bdec225e96b5d3fcfee55e02ece890c786663908f6dd6b76b172fbd2967e0' INTEGER NOT NULL, '7cf0c9f39e7a977e606e889cdbdf1f3c0d4bfcd3c8b681b48fd51e3ed5d7ad96' INTEGER NOT NULL, 'a60dde5d0af93c733a15332339ef8e1ee7a9f7740f1e14fef3a70ba626f6df2b' INTEGER NOT NULL, 'ffbaea6cf7427fa3007710648312b779c0c65fc671403e019f8f14dead7ee65f' INTEGER NOT NULL, '57ffa866f8887573c56986d41b7bbfe4fe8cc4cb2e22839b20545336a1eb1619' TEXT NOT NULL, '14f9f7c13682b8321f063041dc3da16aaaec5f93cf6d664a09df40615ea36100' INTEGER NOT NULL, PRIMARY KEY('0af1dcd2021e23cd89ab59bfaf96169a7e753d4e85a353031117b8fc39a69f65','14f9f7c13682b8321f063041dc3da16aaaec5f93cf6d664a09df40615ea36100','ffbaea6cf7427fa3007710648312b779c0c65fc671403e019f8f14dead7ee65f','860bdec225e96b5d3fcfee55e02ece890c786663908f6dd6b76b172fbd2967e0'))
```
3. **`skill_data`**
```sql
CREATE TABLE 'v1_252418e9934d816798f32c28d29587a68f9b34003ccbaca9494d252b1669fe51' ('49b92944716d4aa022f61291f5d3019f53873b01b646093a38f33c4313a83f0d' INTEGER NOT NULL, '714c69faa235141f82fc8aab8d3ef43b38c54efc85aed97c08de548329fd3c37' INTEGER NOT NULL, '1f35859ce8c56eec061d387a4b015984661c1f53f2f8141c201823d519d59d64' INTEGER NOT NULL, '8608977ec287f1524687d90034dd6a4fd511da6d1fd545ff9841cb7f885236bc' INTEGER NOT NULL, '70ecce0521dc460fc66b9d3d79389cefc055292caf776a1b1b871ab73688af1c' INTEGER NOT NULL, 'a67666a15113b8fc61b1a5bc65c7a2d742dca3a838c90babc211de8a19b35a76' INTEGER NOT NULL, '8a189890c440460323a708001a1589b5509c0a92cde8cb8f08c1a643b8bc2f09' INTEGER NOT NULL, 'c7e0188688df0092a6f5a2995e44bdfbc3b429073239526eebf497e231491c76' INTEGER NOT NULL, '16c4dd48eb63eeeaa4e46ebaf68464c32f57239f9c3333874b09e38ca6607610' INTEGER NOT NULL, '8542bd9b7465ee51f7212faa2c2c0f870793178e5feda401f74554467cb9e6a0' INTEGER NOT NULL, '1993ba52b03b593682a811a8a399bad364a4bf5b9f12408decb2af8063ffd61e' INTEGER NOT NULL, '9c9d0bbde9a01fed0b5b6caac86c46d8651d8a07f9aa42c88dee273ddd89217b' INTEGER NOT NULL, 'f0deb6950d6bd0f5dcfe6a5d0c91e5d2eee1431dfdc5e7f098554c614908321f' INTEGER NOT NULL, 'e73a02156236cdd65f7bca01db1f53ab324b5fec888e371eef9582a42c8feff3' INTEGER NOT NULL, 'e9eee198bfba9340b5a0ced1d8228e6c75b60e2b8a19d4be39595375a3695b1a' INTEGER NOT NULL, 'ac94b7e63f4210a87256ad3cd2d1f946a10330c225b375fb0de4781b12a2c0d5' INTEGER NOT NULL, '9101e105037190681d7f4f800fae2b7bd47d2747eeabe32376958ea71a41b726' INTEGER NOT NULL, '895ed5309e66ecb39fa3abe6ea9e4981a11465ebcd7ed88914a0f4b4915e77b0' INTEGER NOT NULL, '20a7a533f925dcbb41040bfcc1043847f4b3bab800f88af2e6b38ef4d0a60ccb' INTEGER NOT NULL, '008753118f8acc004688111e01f01f0cf96b4f55b352c36d2eaa3280a323443c' INTEGER NOT NULL, '7c2d71309c049409ba7e22492cf87ac163cb10fdf744242e2b0b2ef8dac750de' INTEGER NOT NULL, '7cdea7d89830c3c0c2fe2640d088bd989908a40d3d505714471c8d4c0044fd3f' INTEGER NOT NULL, '638c4027c012c33403974393c961cd6544fc7f987142166972f321ea482f5852' REAL NOT NULL, '6373ed39470272653d2e3b415d8401f8ab1d6e9d6e6231d3bd83d321874db7d5' INTEGER NOT NULL, 'ebf4aab9fce28866deb4641d7dd9a0907eca0c9523a456265b6e8f94f59653a8' INTEGER NOT NULL, '11e864882f058c17010ad399f693743b200e7336c41bf112c2100d580d11d055' INTEGER NOT NULL, 'f8165f02ff641c229c65b158977940a9a6bdff0cea5ff67131036d7d1b05d089' INTEGER NOT NULL, '7df9bc18f177097c5d99ca580d1f537d722797460ab40f9c9c5b0daf102b2375' INTEGER NOT NULL, 'c3581b6fa3e5e34de8da2528f0f6782ec49f1f953695a0e7dcd8ea145963f2e1' TEXT NOT NULL, '25cedf169aaef1ee2ae51ec4572bb57aa629f9a92c3ca06387865ea2eb36e244' INTEGER NOT NULL, '84167054a458ccdcef171d0a382d0ce6225446f063d8d1fb8d07dc3441f6de87' INTEGER NOT NULL, 'dae4fb7203f7a961e0a78c6cab64cdc2a36c05b3a7a434be80354a4fa016dd81' INTEGER NOT NULL, '44faad80f2e686a1303fba2dfd82c7ef1fed68796142da0143c3c14f517fb90e' INTEGER NOT NULL, '0ffb9e8b446376fbeb79f6d30a9680237fd6b65959a21b46c623cd08b49d37df' TEXT , '2b764cb9de6d0a2b474069f175d12671d6eea33d40c0e2e01f7d2dd8b3cd3f22' INTEGER NOT NULL, '0df88c18eaec2850da195cea455af017f0ca174a8db273d14459101c997912c6' INTEGER NOT NULL, '951120d06a7a70abc1f04f9e8bcb1fb8e5cae93d693b945f66dbdd542dda9f63' INTEGER NOT NULL, '139b9f68dbe4c6d529c91209c2e091832c0fb219d7728d747bb9041425f13f99' INTEGER NOT NULL, 'd49acb3bb940284f0871275d3364a2df50acec1ed5e5c7823dcb531475c3032f' INTEGER NOT NULL, 'a122a7bb62cdfe0e7ab335b0192b00a0496572d87b3e9eaac114786a323a8d97' INTEGER NOT NULL, 'e24c31253b42c59285e03e5b8dcfd94849d905edb16ad002d3e8d1cdd8ebdcbe' INTEGER NOT NULL, 'd01b735d488cff49bdf1523baa9f822449126510b280efa55ef948267cb6e92c' INTEGER NOT NULL, 'cad82cd69c254c5a29da687537f9388d00a5326f171caedf941e4d81161c2574' INTEGER NOT NULL, '51df3664e4f2f930a3e9aef7d0a09c388132d309f7be8fd0cd18603ba254511d' INTEGER NOT NULL, '0f3dbd442de0c1c3e63afe633e9dbd59fdc6049d8e58878bef8b01101b055805' INTEGER NOT NULL, '863160fbf848acf29a97cdb478f60f7f2bb0174a623183a8ca4425353be1499e' INTEGER NOT NULL, '3efc0975362e3555ce2e34dac9d611378f6ab79cd01bd4323a591990851169b6' REAL NOT NULL, '634989651e842659a0f7201a88619cbbce1252200284c7ad60b12d940d6653dc' INTEGER NOT NULL, PRIMARY KEY('25cedf169aaef1ee2ae51ec4572bb57aa629f9a92c3ca06387865ea2eb36e244'))
```
4. **`skill_action`**
```sql
CREATE TABLE 'v1_24a9312c7e971f8f6f2875ac8905a3947de09f104a05003207d9dc5514fe941b' ('09a34514b880e21d05b8833ee3c279595fd34dcb8507ce8c3ab7f18875eb1cee' INTEGER NOT NULL, '495e4f01904429690ed284c25a931a4dd2b84c25b26cabaa2607f3712a5c5f58' TEXT NOT NULL, 'e83a60bd17d286ca3d7c2262921ac8f23386d3d5c5c12a375364da1f585afb31' INTEGER NOT NULL, '3f30b142db3eac2fdc1797045c5d696a7e824045f3b0f04272983224ca626025' REAL NOT NULL, '61f71d6e1feb8cd707caf872139a0f0829776f8aa3c0eb8c138e94562f59f60e' INTEGER NOT NULL, '923e23585f18fea1239a92632263c2bb28303444157b997b4dd941d6732cd961' REAL NOT NULL, '03268a9425c215f221806f3fce774abc6a4d49c3c6e02ac489561b5ac70410ba' INTEGER NOT NULL, '8ec2196ac9437e998f6bfb460c3bf222059e98e4b7b9efc28b9ef0f00c5bc7d8' INTEGER NOT NULL, '86eb29849d9dd06927046ba5ffaea604daca395dc000a5b341921a03ab8f1002' REAL NOT NULL, '8c0e8ff2bf65625f578f2b9a47cbbe5806288e3a5d6702884e9e01e629d14976' INTEGER NOT NULL, 'c579b9a320f31a61f2b5c3a73e8704d65f8f4a568b918d56dc08173986064993' INTEGER NOT NULL, '31d5a471fd94715535a3adc725381aa8f1a6f558962ef7157d5f72ec3ee15061' REAL NOT NULL, 'ffd40c1dc64d51a48998d0257016fc31ca5e8336f6d0771aaaeb3681816cd4ad' INTEGER NOT NULL, 'ad5f2e655ab78325b87ee0dd1365b224602401097705e04767d5c25aface6a18' INTEGER NOT NULL, '886009bff5635379ba80003aee4247899ada49e55a00b0d62deb35a4d66aa650' TEXT NOT NULL, 'e53ce8edae6ba3311e5e4f8c164ea4b8d50f9355bb584f79a415a4a290ac1f23' REAL NOT NULL, '041638571230443146274d3fb2abcb80216aac335a7e58b07f1e611cb79f3b52' INTEGER NOT NULL, '2c4023c7584e8ef23eea988fbd4f790b997feb8bb20c23e4d1ef9ba7b73d7268' INTEGER NOT NULL, '2adcb42a84d6311a679ed1cc500aa5c8e7e0b967145077c3cec86a4eaafea589' REAL NOT NULL, '1ede956067f62a2881e54fde8b8ca563a9571ff6399850c2f73649ee3bc26779' REAL NOT NULL, '393d8d04e2ae7066ce7c251baa73c61869b8de1a1afd04e15b6ae9701879623b' INTEGER NOT NULL, PRIMARY KEY('2c4023c7584e8ef23eea988fbd4f790b997feb8bb20c23e4d1ef9ba7b73d7268'))
```
5. **`unit_enemy_data`**
```sql
CREATE TABLE 'v1_1832906ca69b00b396392c6b062066dbdb4caedb9fa8d3308ee86ba4e22d123a' ('c4ade76a4d103cceb03563ce55eb354488ec6e15e7210fd2f4d6edd41d77ab53' TEXT NOT NULL, '1320f5049cedd01b991f6a08a81e1a9ff016f487c68902601c207bbaa6fffc53' INTEGER NOT NULL, '8d8116f26e10393503a70bb5c80cac7abbbdb4ef096685321167951e8b98933e' INTEGER NOT NULL, 'cf81df3a35e6663bc12a2a1e2f1fd4e32358062c3dcae940bc439293b32d9db8' REAL NOT NULL, 'db693a5f12355d44a3c5b2289d454168494b603910bfb6ccdf6ecea078af72cb' INTEGER NOT NULL, '053ed7d45f7f3e3cb2df9c2a25b80d6c4874e934f0e752fb0a8c29c077e82794' INTEGER NOT NULL, 'b941ce22cf9ae756b80d362b4ae43b533f3c2485c046ff04793ca3ebaa7c359b' INTEGER NOT NULL, 'd3b7da6d732f2c527960347b4039c380390d1d4eaf304e205669001980838950' INTEGER NOT NULL, '59f12e776589a9901836f3941ee38f274da96dc9238b15608d0c8818d8143b6e' TEXT NOT NULL, 'aa1794d2a4fb728d8e7fbbfe030bae87fcc02326484af34fbebd50391a861909' INTEGER NOT NULL, 'a1048ff4c5ddb830fee5ec7ee4e8898cb8f0edecff92b1c2c3aff748db8a3f01' INTEGER NOT NULL, 'b7ac1970927d10d4815a8612495be34932284e9eb202772e9183898846cf09a0' INTEGER NOT NULL, '195a653e99414726cb03395a24f2cc7d10f4dd96d2879b02823020710d4a50a8' INTEGER NOT NULL, PRIMARY KEY('db693a5f12355d44a3c5b2289d454168494b603910bfb6ccdf6ecea078af72cb'))
```
6. **`enemy_comment_override`**
```sql
CREATE TABLE 'v1_1bfe29c29f6bc18674e44520999265c39c642f1d8b74910bd3390878363e6290' ('09034af9f938f41a2b57604b8c85735124d66002076d1572f0760874908e9a7a' TEXT NOT NULL, '32b85180d8f7d7d39778f11264afeee39a05f0f7d14a6882e08b99da4ed96906' INTEGER NOT NULL, PRIMARY KEY('32b85180d8f7d7d39778f11264afeee39a05f0f7d14a6882e08b99da4ed96906'))
```
7. **`unit_data`**
```sql
CREATE TABLE 'v1_1e83e7e56ec98837186bca2bf1c7f12329dbd9a381e8de0fa4a279c8987d5ea5' ('001517e47a358f92b14a52cc91b7e2573ef21e3a3a66906449ce22b735249090' INTEGER NOT NULL, 'a9eeec1da600fababf0f2dd76629abd3ac12202e7402f60132435bc909137196' TEXT NOT NULL, '8c5be98d513ae5d62e954a262301c0e55c2ed1cc43e22331beced0b0c74f7486' INTEGER NOT NULL, '6bfa2d905c4e8b0120b9a66d0c1a8aa19f29aceeea425f4e09202b0fd523e194' INTEGER NOT NULL, '5364469bd86046793ba25b855d264c459b311127f00eb65e037d717266c8d88e' INTEGER NOT NULL, 'e5f8c600e8477446a770f2adfbad662f114181bdb922cdb95e0e035e34ede817' INTEGER NOT NULL, '55c80b62734ee930f90a1014be2448ef7bc71f390ec02ffba385906546f445ca' REAL NOT NULL, '8850f71bcfb83aa6df4292ac7bd35fb020368273a16bbba834d75f9218324839' INTEGER NOT NULL, '1bb4beb23a3c0016193ecaf47d1f9b88b8fee452c12ffbafa4ff028ed66d2758' INTEGER NOT NULL, '986f14c60446fa1ed570d640a0e28bfe2bed1c876b5ba11dec67633c4ce4866a' INTEGER NOT NULL, 'fa8e0d5a6bd6c5204136b7a0ba5f255d47fb7b7190bc434591e7c4fbc882442e' INTEGER NOT NULL, 'b865181ab7bc4f1a06889f495a913a19a1a9dd9bd45a04c163a04a38bc671511' TEXT NOT NULL, 'd64fc1c0e4c70e02f894ce73d34cf8ff9127be9a42207c370995cb48fe4b1a06' INTEGER NOT NULL, '2b4d9196587660aa1530e9b5048ff2e167cba8b81f2100c286c682d58d0c6187' INTEGER NOT NULL, 'd41a67bc811eab7e3c6f1c7b4c252daf558c24db062329885eb8a437545da458' INTEGER NOT NULL, '546e7ed78e4fe07fd9faab020c41476e6bfcd260b7330b86445b5ac5796c67e8' INTEGER NOT NULL, 'f752d24b8ac93ad41ab1766b215f9bc2108ee4b9b9308aefb35d189dce5c7c6c' INTEGER NOT NULL, '3364bc7950a508f9f528d26e5eb707907561e17d2af2abe32497ee5432f49413' INTEGER NOT NULL, '2036ebc14f9cc8c736b490442df944b1f8e79d8132ff80a8e206a1b6e1d821ef' INTEGER NOT NULL, '277388c8c3795c46f5740d9136ec6eb6b15855b4dd9b834ade5be83188ebcde3' INTEGER NOT NULL, '03a158d8a6432fef516737ce524ffcf7df58ee6173d9645754dc4cb6c209c4c1' INTEGER NOT NULL, '45d091c437c4908e3b5eb8ffb8d919af76c725667325451a65609d5d08198658' TEXT NOT NULL, '070d643d6adcd3a6d78565d2baec84945973fb7663c8a60655cb2fd32e2f9d08' INTEGER NOT NULL, '3ff3ef3a04f208e09d2db7e186e771ee0fae68ded54240c8b8982e32d89e03af' TEXT NOT NULL, '13f09af4c68fb50137cc8ca9c9fbc5d1b37f5a38e708b2d44b9829644137420a' TEXT NOT NULL, PRIMARY KEY('f752d24b8ac93ad41ab1766b215f9bc2108ee4b9b9308aefb35d189dce5c7c6c'))
```
8. **`story_detail`**
```sql
CREATE TABLE 'v1_8698b811673b18f0bca3f695e2e53b81adcd93466fbc4902f868100425e13c44' ('62c33f763309cad02e0be42d8cc92d9887ca8b2deecba57daf12ad20dc374729' TEXT NOT NULL, 'b9cfb5ab75a39e19700a0ad5a4e2705512b23ca8e9efc24ec31ad94e21ec6fd9' INTEGER NOT NULL, '375f11d91f25ce11c40ce83abbbc13b3e83243f41e47d302e7c68d8d6716766e' INTEGER NOT NULL, '58f5fa7a6f300c574a62b23d7f6cca1e8488abc451786be064e5ecaf251b1ef7' INTEGER NOT NULL, 'ab77035cf1e392ddb4b550b197494989a9c0ee8e951b56b5da2d264445cf03d3' INTEGER NOT NULL, 'b7871e2dc6ed290e669be1c80cb92cf983bd17ad8ed189bb0e64f1baaeedf2df' INTEGER NOT NULL, '22ad5776373ad64ad7975cce5955174fd419c95dfcbf2f8cf2c156fdad45770f' INTEGER NOT NULL, 'ebad72b42d647da8759452345ff8902fba00ef694cfc311c2aebf2a2fbaa1f17' INTEGER NOT NULL, '70e663ec7526f37690c0b8e21e8841fab67679fb8f7cac29069bbb8f9ea56e13' INTEGER NOT NULL, 'd1f06d0274bf2394da18c42e04d57cdeee4097f6f18a3d8a6a71dca1d5b56eda' INTEGER NOT NULL, 'ec92ba8ece9b58c7b7ad53b979c353c46e7a29ecefa3d0c53676f0571934afc6' INTEGER NOT NULL, '2bbfc87a364336ea56521f862bf260d4bd0840bce4cccb5103ae6e912a927f86' INTEGER NOT NULL, 'd0f40e512da47fed039f1e8031be9e0d14e3e1e6b0431d06c8a3d27bee903b5a' INTEGER NOT NULL, 'c8eee19388f9c0e046d7bf047698dabda3580d28d55fd45c41f0cdd77a34ac1d' TEXT NOT NULL, '9e97edf407644ee22db64b319d3247d5703d7b6707bf50c6acf10289a5874acc' INTEGER NOT NULL, 'f41164d095c0797502e2503fbacce6938a87309e006865a8c65d8b689d07aa5f' TEXT NOT NULL, '843dc037e291e20429d2e4f1ca848695978f0bfb62cecf106eda13dba7020e6e' TEXT NOT NULL, 'd7168f6c2874bb2c1899710790ebad1d2864bca7013fead20cc159daf5a178a7' INTEGER NOT NULL, 'c4aefb1d05cf31cbac16a3b9284721a461f864b55e95a755459704dbdcf4007e' INTEGER NOT NULL, '17d5033abd94885df8445ab04a5ea07e497ab655be2d931bc12469dd00e72761' INTEGER NOT NULL, '70b4b5fa3f6bde866fbabda7c9797a2b12e829812fc831326fff02e2538fcec9' INTEGER NOT NULL, 'fadffe375589f1c1f9caeb0546ff353797cc3ab5fc89ef1ccf5d1a54f0d9c8b3' INTEGER NOT NULL, '0211dfa5b74a4e6eda6b01c9597a5192e33b76737f35e0d7d9a752564c6acbb4' TEXT NOT NULL, '3ce796ce2bfe8d748ec452082a5fda8abe4795b7a6180275b6ffeac0ea8d9cb9' INTEGER NOT NULL, 'ea009f91f39cbfe43d62f0bf40e8213a24e93ad644fb2782e42aae7d50e3b659' INTEGER NOT NULL, '5458d57cf028bc06ad8c5615bb50c51aec3e1f94721c4c2e62dd1da0f692ef97' INTEGER NOT NULL, '0849357780204b0909ac3f9bfbf1141b93c6bbe738f3690f29a3faa02a09a9e9' INTEGER NOT NULL, '0dc384b3543f6b66139787140c491e0e0f02529816deb7bd82f09d92b75b15d9' INTEGER NOT NULL, '82b574f9c2f98e60465a20d1cf7c1beacf42cb5f64b93b9d5d2f1e1e5a17effa' INTEGER NOT NULL, '2cdf9a69a18e5cec03ff39b2761705ffdd9bb69cd357aedd648cbf3aada980a3' TEXT NOT NULL, PRIMARY KEY('d7168f6c2874bb2c1899710790ebad1d2864bca7013fead20cc159daf5a178a7'))
```

</details>

---

## 2. `v1_<hash>` Formula Verdict & Standalone Feasibility Assessment

### Hash Formula Verdict: **`SALTED_OR_UNKNOWN_HASH`**
- Plaintext `SHA-256`, `SHA3-256`, `BLAKE2b-256`, `BLAKE2s-256`, and simple `HMAC-SHA256` guesses (testing `table_name`, `v1_{table}`, `table.col`, `table_hash + col`, and `10071800`/`v1`/`master`/`cygames`/`priconne`/`redive` delimiters) produced **zero hits**.
- Same logical column names (e.g., `description`, `comment`, `id`, `unit_id`) produce **different** 64-hex hashes in every table **and** between Copy 1 and Copy 2 of the same table.
- All `1,012` logical tables exist in duplicate twin pairs with distinct `v1_<64hex>` names, permuted column orders, and disjoint column hashes. This demonstrates a salted/keyed per-table/per-copy hash (with two active obfuscation mappings emitted simultaneously), so Kyouka **cannot** compute `v1_<hash>` deterministically from plaintext names alone without recovering the client-side salt/key.

### Feasibility for Future TruthVersions (e.g., `10071900`) Without Robo Ninon
1. **Deterministic hash computation alone:** **NOT FEASIBLE** without extracting Cygames's obfuscation salt/key.
2. **Structural + Anchor Fingerprinting on decrypted `0003.cdb`:** **FEASIBLE with bounded caveats** (assuming Phase B/C decryption of `0003.cdb` is eventually authorized and implemented):
   - **How it works:** Using a small static seed of immutable historical `(PK, Japanese text)` anchor rows (e.g., `unit_comments.id=1001001`, `room_unit_comments.id=3204`, `skill_data.skill_id=1001001`, `skill_action.action_id=100100101`, `unit_enemy_data.unit_id=200100`, `enemy_comment_override.enemy_id=105790401`), Kyouka can scan `TEXT`-bearing `v1_<hash>` tables whose column types and `PK` arity match, locate the target **twin pair**, and uniquely map the PK and text-bearing columns (`description`, `name`, `level_up_disp`, `unit_name`, `comment`) **even if Cygames rotates all `v1_<hash>` salts on a future TruthVersion**.
   - **Mandatory constraints / caveats:**
     - **Schema drift tolerance:** Match `col_count >= expected` (not strict equality), since Cygames occasionally adds columns (as observed in `story_detail`: 30 cols in `0003` vs 29 in `master.db`).
     - **Twin-pair deduplication:** Every table yields 2 identical-data copies; pick one deterministically (or verify both match).
     - **Identical-value column ambiguity:** Auxiliary integer/flag columns with identical values across all rows (e.g., `unit_enemy_data.cutin` vs `cutin_star6`) cannot be disambiguated by row values alone, though all key and text-bearing columns of the 6 target tables resolved unambiguously (`100%` unique mapping).
     - **Seed dependency:** Requires maintaining a tiny static anchor fixture of known historical rows (does not require Robo Ninon at runtime, only historical anchor constants).

---

## 3. Part 2 — Read-Only Structural Probe of `masterdata_master_0004.cdb` & `.sig`

### Extraction & M4A Hash Verification
- Extracted `masterdata_master_0004.cdb` into `D:\kyouka_sprint4_tmp\probe_0004\masterdata_master_0004.cdb` via `7z.exe` from `D:\Kyouka-Reference\sample\masterdata_master_0004.zip` (`.z01`, `.z02`, `.zip`).
- **Size:** `112,844,800` bytes (exact match to M4A report).
- **SHA-256:** `7411135dc23b90f6a5edf45c7678360ddc6c89b354aec4978480e2db6f0bd1b0` — **EXACT MATCH** to M4A live acquisition report.
- **Detached `.sig`:** `256` bytes (`D:\Kyouka-Reference\sample\masterdata_master_0004.cdb.sig`, SHA-256 `2830bebdcac6fcef426979c6b0a82d229fc4cb835cd7bca790420f9deb684e60`).

### Hex Dumps

**`0004.cdb` first 128 bytes:**
```text
00000000: 76 4e 6f b8 e7 4d 51 b6 87 26 04 8c cb 8f 9f e6  |vNo..MQ..&......|
00000010: 10 00 01 01 20 40 20 20 54 2b 19 d1 a9 57 ff 3d  |.... @  T+...W.=|
00000020: 28 9d e5 ce 6e 9c 4b 7b 85 ad af 2c f1 68 95 7b  |(...n.K{...,.h.{|
00000030: 81 32 b5 46 ea 39 e0 fe a8 98 78 79 17 69 bf d7  |.2.F.9....xy.i..|
00000040: b1 29 c4 f9 76 38 98 2b 23 57 3f 6e ba a2 6e c1  |.)..v8.+#W?n..n.|
00000050: 71 6d 04 18 05 bd 65 20 64 ac 0f 77 19 8a 5d 52  |qm....e d..w..]R|
00000060: e6 ad 39 2d 00 33 f4 4f 57 48 b4 3b 71 d5 c5 8f  |..9-.3.OWH.;q...|
00000070: cf 10 70 c6 63 67 af c3 dd 55 20 33 8e 30 f6 41  |..p.cg...U 3.0.A|
```

**`0004.cdb` last 128 bytes (`0x06b9df80`–`0x06b9dfff`):**
```text
06b9df80: c3 4f 62 27 c1 8a c9 b1 8e e3 31 cb c5 b2 42 f1  |.Ob'......1...B.|
06b9df90: 03 0c 71 2f ed 96 97 59 22 93 f6 40 41 0a 05 1d  |..q/...Y"..@A...|
06b9dfa0: 74 81 46 f6 35 dc a2 4d a6 7e b1 4f 54 19 48 4e  |t.F.5..M.~.OT.HN|
06b9dfb0: 28 95 e7 3b 2e 24 e5 b1 73 c7 cf 5d d2 35 3d 3e  |(..;.$..s..].5=>|
06b9dfc0: 2e 2e e6 36 98 34 b9 b4 8a db d1 2e 46 2e e3 7b  |...6.4......F..{|
06b9dfd0: 1e 40 e0 09 fd bd 1c e1 92 d7 94 42 ed 07 02 88  |.@.........B....|
06b9dfe0: 9a d4 7a 0a f3 fb 9b 37 a7 28 0f 6e 59 f6 58 46  |..z....7.(.nY.XF|
06b9dff0: 1e 51 4a 26 7a 41 b4 03 4c 83 a5 14 44 22 45 ad  |.QJ&zA..L...D"E.|
```

**`0004.cdb.sig` first 64 bytes (256 bytes total; entropy `7.1988` bits/byte):**
```text
00000000: 85 69 8c 51 b8 2e ec 7d 39 56 43 ca bf f9 40 bd  |.i.Q...}9VC...@.|
00000010: ee 1b b4 51 eb fa fe 7e 1e 54 5d 01 2b 20 df 2e  |...Q...~.T].+ ..|
00000020: e9 4d 40 da 66 a9 5d bd 48 b4 c2 10 99 d3 b2 b2  |.M@.f.].H.......|
00000030: 93 fc 22 fb b8 70 df e3 15 e8 39 ef de 06 d0 c9  |.."..p....9.....|
```

### Page Structure, Plaintext SQLite Header Fragment (`[16:24]`), & Entropy Profile
- **Exact 4096-byte paging:** `112,844,800 % 4096 == 0` (`27,550` pages vs `27,376` pages in `master_0003_decoded.sqlite`; delta = `+712,704` bytes = `+174` pages).
- **Critical observation — Unencrypted SQLite header bytes `[16:24]`:**
  - `0003.sqlite [0:32]`: `53514c69746520666f726d6174203300` **`1000010100402020`** `0000000600006af0` (`"SQLite format 3\x00"`, `page_size=4096`, write/read=`1/1`, `reserved_per_page=0x00=0`, payload fractions `64/32/32`)
  - `0004.cdb    [0:32]`: `764e6fb8e74d51b68726048ccb8f9fe6` **`1000010120402020`** `542b19d1a957ff3d`
  - Bytes `[16:24]` in `0004.cdb` (`10 00 01 01 20 40 20 20`) are **literal plaintext SQLite Format 3 header fields**, differing from `0003.sqlite` *only* at byte `[20]`, which is **`0x20` (`32` bytes)** reserved per page instead of `0x00`.
  - Bytes `[0:16]` (`764e6fb8e74d51b68726048ccb8f9fe6`) appear random (replacing the `"SQLite format 3\x00"` magic), and bytes `[24:]` (including page count at `[28:32]`) appear encrypted/random.
- **Entropy & Uniformity Scan (all `112,844,800` bytes / `7,052,800` aligned 16-byte blocks):**
  - Full-file Shannon entropy: **`7.99999829` bits/byte** (`chi2(df=255) = 266.87`, min byte count `438,539`, max `442,394`, expected `440,800.0`).
  - Region entropy: Page 0 = `7.950026`, Pages 0..9 = `7.995015`, Middle 10 pages = `7.995163`, Last 10 pages = `7.995355`, Last page = `7.958985` bits/byte.
  - Low-entropy pages (`< 7.85`): **0**. Zero-filled tails (`>= 16` zero bytes): **0**. All-zero 16-byte blocks: **0**.
  - Repeated 16-byte aligned blocks: **0** (rules out ECB mode). Printable ASCII strings `>= 8` bytes: only random 8–10 byte coincidences (`30` sampled; no metadata/SQLite strings).
  - Boundary head/tail bytes of pages `0, 1, 2, 3, 13775, 27549` are uniformly high-entropy with no visible constant header/footer markers.

### Structural `HYPOTHESIS` (Not a Proven Decoder)
- **HYPOTHESIS:** `masterdata_master_0004.cdb` is an **in-place page-encrypted SQLite 3 database** (SQLite Encryption Extension [SEE]-style / custom SQLite page-codec VFS, rather than a whole-file Coneshell blob like `0003.cdb`) configured with **`page_size = 4096`** and **`reserved_bytes_per_page = 32` (`0x20`)**.
- **Supporting arithmetic:** Leaving `32` bytes reserved at the end of every 4096-byte page (consistent with a per-page IV/nonce + MAC/GCM tag, e.g. 16B IV + 16B tag or 12B IV + 16B tag + 4B flags/padding) reduces usable payload to `4,064` bytes/page. `27,550 × 4,064 = 111,963,200` usable bytes vs `112,132,096` bytes in `0003.sqlite` (within `0.15%` / ~41 pages, consistent with minor B-tree repacking/vacuum differences), while adding `27,550 × 32 = 881,600` bytes of per-page trailers. Leaving bytes `[16:24]` unencrypted matches SQLite pager/SEE conventions so the SQLite VFS/codec knows `page_size` and `reserved_bytes` before decrypting page payloads.
- **HYPOTHESIS (`.sig`):** `masterdata_master_0004.cdb.sig` (`256` bytes) is consistent in length with a detached `2048`-bit RSA signature over `0004.cdb` (or its digest), though signing algorithm, padding, and key identity remain **UNKNOWN**.

---

## 4. Integrity & Cleanliness Verification

Verified after probe completion and cleanup of temporary `.py` scripts from `D:\kyouka_sprint4_tmp\`:
- `master_0003_decoded.sqlite` SHA-256 unchanged: `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d`
- `D:\Kyouka-Asset-Explorer-Beta\master.db` SHA-256 unchanged: `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e`
- `D:\Kyouka-Reference\sample\masterdata_master_0004*` SHA-256s unchanged (`0004.cdb.sig`, `.z01`, `.z02`, `.zip`).
- Both `D:\Kyouka-Asset-Explorer-Beta` (`f50f46387db6501afbb4da62b8e4e5aeed92a02e`) and `D:\Kyouka-Reference` (`ceb660cb6ad6fea183a8176bcbf4f081a3a7d8f7`) have zero modified tracked files (`git diff --stat` empty).
