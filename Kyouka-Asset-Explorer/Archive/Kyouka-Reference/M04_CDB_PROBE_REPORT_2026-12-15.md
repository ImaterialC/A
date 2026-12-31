# M-04 CDB Non-Story Text Schema and Anchor Probe

Date: 2026-12-15

## Scope and method

Read-only comparison of supplied master.db and masterdata_master_0003.cdb. The CDB was decoded with src.coneshell_v3.inspect_cdb_v3(..., skip_signature=True) into an isolated temporary directory. Both source databases were opened with mode=ro&immutable=1 and PRAGMA query_only=ON. No source text values are reproduced. Japanese Unicode scanning covered Hiragana, Katakana, and CJK Unified Ideographs. Story, ADV, dialogue, narrative, and internal/system tables were excluded from candidate probing. JP-bearing time/resource metadata is retained in the priority-group census but excluded from user-facing text anchors.

## Fixture identity and immutability

| Input | Bytes | SHA-256 before | SHA-256 after | Immutable |
| --- | ---: | --- | --- | --- |
| master.db | 52756480 | 63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e | 63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e | yes |
| masterdata_master_0003.cdb | 30506739 | 6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473 | 6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473 | yes |

Decode result: partial; SQLite validation: passed; decoded file SHA-256: e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d. Signature verification was intentionally skipped by request.

## Priority-group census

All non-excluded master.db tables with at least one JP-bearing declared TEXT column matching the requested name groups are listed. user-facing means at least one JP-bearing field had a text-oriented name after filtering time, cue, resource, and internal fields. Story/ADV/internal rows were excluded from probing.

| Table | Group | JP cells by column (counts only) | JP rows | Disposition |
| --- | --- | --- | --- | --- |
| abyss_battle_effect | B | description=3063, effect_name=3063 | 3063 | probe candidate |
| abyss_enemy_parameter | B | name=1462 | 1462 | probe candidate |
| abyss_quest_data | B | quest_name=90 | 90 | probe candidate |
| abyss_schedule | B | title=30 | 30 | probe candidate |
| acn_mission_data | C | description=13 | 13 | probe candidate |
| acn_quest_data | B | name=5 | 5 | probe candidate |
| alces_drama_script | C | param_02=53 | 53 | excluded: Story/ADV/internal |
| alces_story | C | title=32 | 32 | excluded: Story/ADV/internal |
| battlepass_limited_mission | C | description=507 | 507 | probe candidate |
| battlepass_mission | C | description=155 | 155 | probe candidate |
| bsm_mission | C | description=43 | 43 | probe candidate |
| byway_quest_data | B | detail=108, quest_name=108 | 108 | probe candidate |
| campaign_mission_data | C | description=16 | 16 | probe candidate |
| caravan_buddy | C | description=96, effect_description1=51, effect_description2=14, name=96 | 96 | probe candidate |
| caravan_buff_disp | C | description=156 | 156 | probe candidate |
| caravan_event_effect | C | description=11 | 11 | probe candidate |
| caravan_navi_comment | C | character_name=57, description=57 | 57 | probe candidate |
| caravan_rival | C | name=1 | 1 | probe candidate |
| caravan_rival_bonus | C | label_text=12 | 12 | probe candidate |
| caravan_rival_minigame_list | C | title=1 | 1 | probe candidate |
| caravan_treasure | C | description=24, name=24, new_line_name=24 | 24 | probe candidate |
| cgg_gacha_info | C | gacha_description=3, gacha_intro=3, gacha_name=3 | 3 | probe candidate |
| clan_battle_period | C | period_detail=106, period_detail_s=106 | 106 | probe candidate |
| clanprofile_content | C | name=36 | 36 | probe candidate |
| colosseum_mission_data | C | description=234 | 234 | probe candidate |
| cooperation_quest_data | B | quest_comment=6, quest_name=6 | 6 | probe candidate |
| dome_mission_data | C | description=459 | 459 | probe candidate |
| dome_quest_challenge_data | B | description=17 | 17 | probe candidate |
| dungeon_area | C | description=27, dungeon_name=27 | 27 | probe candidate |
| dungeon_area_data | C | description=7, dungeon_name=7 | 7 | probe candidate |
| emblem_mission_data | C | description=1199 | 1199 | probe candidate |
| empress_quest_data | B | name=2 | 2 | probe candidate |
| event_gacha_data | C | gacha_name=177 | 177 | probe candidate |
| gacha_data | C | description=1502, description_2=449, description_sp=46, gacha_name=1504, pick_up_chara_text=823, tab_name=79 | 1504 | probe candidate |
| gacha_pickup | C | name=1312 | 1312 | probe candidate |
| hatsune_emblem_mission | C | description=343 | 343 | probe candidate |
| hatsune_quest | B | quest_name=3374 | 3374 | probe candidate |
| hatsune_quest_area | B | area_name=437 | 437 | probe candidate |
| hatsune_special_mission_data | C | description=1168 | 1168 | probe candidate |
| hatsune_stationary_mission_data | C | description=5522 | 5522 | probe candidate |
| hunt_mission_data | C | description=70 | 70 | probe candidate |
| hunt_quest_data | B | quest_name=100 | 100 | probe candidate |
| invasion_mission_data | C | description=126 | 126 | probe candidate |
| invasion_quest_data | B | quest_name=165 | 165 | probe candidate |
| kaiser_quest_data | B | name=5 | 5 | probe candidate |
| knight_mission_data | C | description=267 | 267 | probe candidate |
| labyrinth_ex_quest_data_display | B | quest_name=95 | 95 | probe candidate |
| labyrinth_mission | C | description=155 | 155 | probe candidate |
| labyrinth_quest_data_display | B | quest_name=1508 | 1508 | probe candidate |
| legion_mission_category_data | C | name=5 | 5 | probe candidate |
| legion_mission_data | C | description=29 | 29 | probe candidate |
| legion_quest_data | B | name=5 | 5 | probe candidate |
| limited_mission_category | C | name=9, short_name=9, unknown_14=9 | 9 | probe candidate |
| limited_mission_detail | C | description=417 | 417 | probe candidate |
| limited_mission_group | C | name=10, notification=2 | 10 | probe candidate |
| limited_mission_label_setting | C | label=8 | 8 | probe candidate |
| limited_mission_move_view | C | notification=29 | 29 | metadata-only or no user-facing JP field |
| limited_mission_reminder_unit | C | unknown_2=4 | 4 | metadata-only or no user-facing JP field |
| limited_mission_step | C | name=32 | 32 | probe candidate |
| mirage_floor_quest_display | B | quest_name=12 | 12 | probe candidate |
| mirage_nemesis_quest_display | B | quest_name=35 | 35 | probe candidate |
| mre_mission_data | C | description=20 | 20 | probe candidate |
| mre_quest_data | B | name=6 | 6 | probe candidate |
| prizegacha_sp_detail | C | name=5 | 5 | probe candidate |
| quest_guide_skill_description | B | description=3 | 3 | probe candidate |
| rarity_6_quest_data | B | quest_name=72 | 72 | probe candidate |
| secret_dungeon_emblem_mission | C | mission_description=85 | 85 | probe candidate |
| secret_dungeon_enemy_info | C | enemy_name=85 | 85 | probe candidate |
| seven_common_mission_data | C | description=290 | 290 | probe candidate |
| seven_quest_data | B | quest_name=312 | 312 | probe candidate |
| seven_unique_mission_data | C | description=24 | 24 | probe candidate |
| shiori_quest | B | quest_name=1590 | 1590 | probe candidate |
| shiori_quest_area | B | area_name=206 | 206 | probe candidate |
| shiori_stationary_mission_data | C | description=1928 | 1928 | probe candidate |
| shop_item_description | C | description=2, title=2 | 2 | probe candidate |
| sre_mission_category_data | C | name=4 | 4 | probe candidate |
| sre_mission_data | C | description=87 | 87 | probe candidate |
| stationary_mission_data | C | description=2291 | 2291 | probe candidate |
| story_quest_data | B | quest_name=14 | 14 | excluded: Story/ADV/internal |
| talent | A | talent_name=5 | 5 | probe candidate |
| talent_quest_area_data | A,B | area_display_name=5, area_name=5 | 5 | probe candidate |
| talent_quest_battle_effect | A,B | description=3487, effect_name=3487 | 3487 | probe candidate |
| talent_quest_data | A,B | quest_name=500 | 500 | probe candidate |
| talent_quest_enemy_parameter | A,B | name=2568 | 2568 | probe candidate |
| talent_skill_title | A | title_text=22 | 22 | probe candidate |
| tdf_battle_effect | C | description=614, effect_name=614 | 614 | probe candidate |
| ticket_gacha_data | C | gacha_name=32 | 32 | probe candidate |
| tower_enemy_parameter | C | name=4717 | 4717 | probe candidate |
| tower_story_data | C | title=30 | 30 | excluded: Story/ADV/internal |
| tower_story_detail | C | sub_title=179, title=179 | 179 | excluded: Story/ADV/internal |
| training_quest_data | B | quest_name=40 | 40 | probe candidate |
| travel_quest_data | B | travel_quest_name=14 | 14 | probe candidate |
| trial_battle_mission_data | C | description=25 | 25 | probe candidate |
| uek_mission | C | description=16 | 16 | probe candidate |
| unit_role_mastery_slot_data | A | name=320 | 320 | probe candidate |
| unit_role_type | A | unit_role_name=8 | 8 | probe candidate |
| zodiac_mission | C | description=71 | 71 | probe candidate |
| zodiac_quest | B | quest_name=6 | 6 | probe candidate |
| zodiac_quest_battle_effect | B | description=121, effect_name=121 | 121 | probe candidate |

## Candidate source schemas, anchor fingerprints, and CDB resolution

For each probe candidate the source schema counts are total columns, INTEGER-like declarations, TEXT declarations, primary-key arity, ordered primary-key columns, and total rows. JP counts are non-empty matching rows per declared TEXT column. Anchor selection follows ascending primary key order and chooses distinct JP values where available. Digests use anchor_digest for a single-column key and anchor_digest_composite for composite keys. Only identifiers, counts, statuses, and SHA-256 values are included.

### 1. abyss_battle_effect

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| abyss_battle_effect | 5 | 2 | 3 | 1 | id | 3063 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 3063 |
| effect_name | 3063 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_563f779a7288325ac1a131012ebbabb5f58b1561edf4796afde178687f0cf683, v1_6524160acf31d8efe47d037653c853068280b74747ab74597e0088d4c81c1adf.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_563f779a7288325ac1a131012ebbabb5f58b1561edf4796afde178687f0cf683 | 5 | 2 | 3 | 1 | 3063 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_6524160acf31d8efe47d037653c853068280b74747ab74597e0088d4c81c1adf | 5 | 2 | 3 | 1 | 3063 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 75be232a080cab86e316b594a2c9fa02d0942eeb8b4462b1e915a603613f00e7.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=b26924fe4cd411a27e6df45280ecb28546abb98d7f386552cc35be4b57c03e6f
key=2 sha256=ba2237163010af0ba89d14ef8a1f7f5c181ea42fade424784a762bccb929ece8
key=3 sha256=60b6344e8f5cb7a4981ce0624caba98a2e446c67b7fbd0b0e86722558383c228
```

### 2. abyss_enemy_parameter

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| abyss_enemy_parameter | 44 | 43 | 1 | 1 | enemy_id | 1462 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 1462 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_671a123d7cb6f376ec998aeb10b480dd1b889bd68ba28296811533998ba9afb2, v1_ce0bb8864d8abb19081951a66ad4659a47f0f06b1983907a4c3d8d559c04d9f8.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_671a123d7cb6f376ec998aeb10b480dd1b889bd68ba28296811533998ba9afb2 | 44 | 43 | 1 | 1 | 1462 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_ce0bb8864d8abb19081951a66ad4659a47f0f06b1983907a4c3d8d559c04d9f8 | 44 | 43 | 1 | 1 | 1462 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB b7dd461ad6df3b7c4299c7a27a7a7b29ef47868ae62b00cf87a00563bd3a3e15.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=924010101 sha256=5505b98db08f819fb9679ede6f41b82dcb8bae87d1b6e1a218ad6870b4984968
key=924010102 sha256=6785fc3b1b9ab3ef62f432cab561eae0b63be9e35153423bdd11bac8a50a9bd3
key=924010103 sha256=b5c8d42443d6cfac0e174b60a80571eb8a2692edda1308b79288782e00dbd083
```

### 3. abyss_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| abyss_quest_data | 15 | 14 | 1 | 1 | quest_id | 90 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 90 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_7a93613b7c1fbb3b106e1d05ea805e8e96d1b9105962cbbd80aadacb1d0993dd, v1_e83035c763fbc3660b277683773b69b81a25b7b2d258ffbe52b9d03d9d0709bd.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_7a93613b7c1fbb3b106e1d05ea805e8e96d1b9105962cbbd80aadacb1d0993dd | 15 | 14 | 1 | 1 | 90 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_e83035c763fbc3660b277683773b69b81a25b7b2d258ffbe52b9d03d9d0709bd | 15 | 14 | 1 | 1 | 90 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 78420ddadd1479bb9e3274abd30120eee53040e43bdf85b5baf3cbecf604a314.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=92407010 sha256=1a5801e11dd14c79731b4dd0750320a80386d567e62eeec9f31e2b68a6910781
key=92407020 sha256=a8be43054fdee64f4cdd1ddbe3ab0d53c707b313216554b6b55b692bf7e9ddcd
key=92407030 sha256=d4e67bcec4dd1d77b5dce456019c3d92f5fbafc9a5221266f744102b55687b3a
```

### 4. abyss_schedule

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| abyss_schedule | 6 | 3 | 3 | 1 | abyss_id | 30 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| title | 30 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_452db8e51b096d0a9d51f82bb32f74019645e16cb50ee0ef1c96aa59438e7bda, v1_a43b8f4028a3d95684a245b684d5414b1d8dabdc367ad631e00835480c069cc4.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_452db8e51b096d0a9d51f82bb32f74019645e16cb50ee0ef1c96aa59438e7bda | 6 | 3 | 3 | 1 | 30 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_a43b8f4028a3d95684a245b684d5414b1d8dabdc367ad631e00835480c069cc4 | 6 | 3 | 3 | 1 | 30 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source title -> CDB a1dbc0f9cb52b70ee31ac7910ab5987f3ad60c16f246d3352fd57ca1b4189de8.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=92407 sha256=a77780de537d9c0be9492e00278c496f0ab9451607b597db1fae3c5f6ab735bc
key=92408 sha256=423c28dda30911caac8964bd5c7c26f438ea76e0c5e4ced952d965f4f10deb99
key=92409 sha256=0fa73a00841f8496bdd3be56ef3989bebb2b2b5e85e29fc19ae2657ad6ba82a6
```

### 5. acn_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| acn_mission_data | 9 | 8 | 1 | 1 | acn_mission_id | 13 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 13 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_57a656a0aac818d192c5a082990505ebde0356ddd965e4314ec35d7ea154810e, v1_b96978b4aff1d25a504d87b466a686d330486b1801ffe0215c9592d00c99c482.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_57a656a0aac818d192c5a082990505ebde0356ddd965e4314ec35d7ea154810e | 9 | 8 | 1 | 1 | 13 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b96978b4aff1d25a504d87b466a686d330486b1801ffe0215c9592d00c99c482 | 9 | 8 | 1 | 1 | 13 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 1ccaf62efd9ea561aa5c5ff2fa8c62227b4e3abfe2c2fdc3b441e19085a73a4b.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=32000101 sha256=da108b1d1276f243df18e244a3c315858f185b43fe36a78382edb7eac8c960e6
key=32000102 sha256=ddea21af36d6931b51dcfed866ab6a229659cd13e4dca6a5587b5cc128b9dd69
key=32000103 sha256=0e628e64645f0d7b947d08152aa4309bdf434cfedc691f41908e22581ef23b8c
```

### 6. acn_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| acn_quest_data | 29 | 18 | 2 | 1 | quest_id | 5 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 5 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_30cd133b943fbbe54acd9cb04db96b9e4d27f8c5fe61389edf64c6cf17a374c5, v1_6b37b5e177235cd7b04ecaa330b326479e7643c9c7e5334e5e1791524e382561.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_30cd133b943fbbe54acd9cb04db96b9e4d27f8c5fe61389edf64c6cf17a374c5 | 30 | 18 | 3 | 1 | 5 | yes | columns +1; INTEGER +0; TEXT +1; PK arity +0 |
| v1_6b37b5e177235cd7b04ecaa330b326479e7643c9c7e5334e5e1791524e382561 | 30 | 18 | 3 | 1 | 5 | yes | columns +1; INTEGER +0; TEXT +1; PK arity +0 |
Primary text anchor column mapping: source name -> CDB e331f576aa99b8c5425c6fd6cf7ed01b45a94eaa93a3badbf79c82c4ad4a649b.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1001 sha256=529ca8066e9e7174c8938847660b5edbacc8611e3e49c49b7fbb8e9b610069f1
key=1002 sha256=dd07bbd2d959a87772037ef5e82df1dd0a46aaf95d31c6640e3144324e97bcf1
key=1003 sha256=c0c319119f9568e1a3d82a6ecff5a3b8f820393c563e1efbd52591859cc7a4e2
```

### 7. battlepass_limited_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| battlepass_limited_mission | 12 | 9 | 3 | 1 | mission_id | 507 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 507 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_b2572bc32913b05d0e01df0ed15e2d6831d8f0609c8fdeb0941e11acef9d47c3, v1_ec15f3e00000d205c65d4bc707f5fd804b98be4397788e36a1cbc9b3f0cbaa24.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_b2572bc32913b05d0e01df0ed15e2d6831d8f0609c8fdeb0941e11acef9d47c3 | 12 | 9 | 3 | 1 | 507 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_ec15f3e00000d205c65d4bc707f5fd804b98be4397788e36a1cbc9b3f0cbaa24 | 12 | 9 | 3 | 1 | 507 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB dd7b4f59e76a4883bd1bbafdbe85ee277eede61086b8b8d4e9a6a5fcf57e87f3.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=260312001 sha256=6e9ac30fdbe0d0707367704ba0644d5472db433f0360ba2b6173c51a1f6dcff1
key=260312002 sha256=6c44c2d2271bb3b1b55df747526b5a63916a7aa1b092056dac2ce94e091397de
key=260312003 sha256=29596e0a857840f73e9786dd5ff159ebcba7c674dc96273554e377db48e83e47
```

### 8. battlepass_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| battlepass_mission | 10 | 9 | 1 | 1 | mission_id | 155 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 155 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_4cca6a53ae43c013fda5a15caac0b584c99e60b0c58ecc117af6e7a3eaf24222, v1_a24df668488155aca651fbd96ac7b72781ca19c9de6079a3496f7a9b25e9abc5.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_4cca6a53ae43c013fda5a15caac0b584c99e60b0c58ecc117af6e7a3eaf24222 | 10 | 9 | 1 | 1 | 155 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_a24df668488155aca651fbd96ac7b72781ca19c9de6079a3496f7a9b25e9abc5 | 10 | 9 | 1 | 1 | 155 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB b0f5378f03c16477fe8a7c0cf8967c9272e9871f5bd2c3f2246ebb83b85c9848.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=260311020 sha256=3a95522ce7eb74031ec743f5dec7a5ea7b386e3bbecc524d903af80d3dd6c946
key=260311021 sha256=070153bd59623aa2914c38b4462ed3cb9c4a95f72c4597795dbaddf688ce5913
key=260311022 sha256=8646889a4b4932eca8c3b9f231d9d283f005527a795288c48463f10686ed17fc
```

### 9. bsm_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| bsm_mission | 10 | 9 | 1 | 1 | mission_id | 43 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 43 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_0d268cdcbdfce78bedaa33462d6e50606725af4af5e87a1b11d91e0b69fee83a, v1_7a004f89953976e6454ccf8b452a7e64438c8d090c4d49671c5d120e8ef8064c.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_0d268cdcbdfce78bedaa33462d6e50606725af4af5e87a1b11d91e0b69fee83a | 10 | 9 | 1 | 1 | 43 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_7a004f89953976e6454ccf8b452a7e64438c8d090c4d49671c5d120e8ef8064c | 10 | 9 | 1 | 1 | 43 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB f661ba1da4f3de57b65d61903517775b93f61fb2ce8ec898199093d6efd695c0.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10000 sha256=c0bd6ca3b03fe913eca1662974246c0f3d4f334017142877ae62b6315103d340
key=10001 sha256=64bcb0c2342cb68fc0191dff4090c72cd411eaf75765a84257763bd25d30e94c
key=10002 sha256=10742bc4d015ecae240c69b84a83261500b7126e5f0bb72fc5a868d14871d215
```

### 10. byway_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| byway_quest_data | 24 | 21 | 3 | 1 | quest_id | 108 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| detail | 108 |
| quest_name | 108 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_2976f8658492012bf5b35020c433e668a8b787f1c4f96f5ea6f19fcc2578f632, v1_68a41779096b70d32419a55cb1edd25abaeaca06c4daa1ae4436bd3bfb1db26e.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_2976f8658492012bf5b35020c433e668a8b787f1c4f96f5ea6f19fcc2578f632 | 24 | 21 | 3 | 1 | 108 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_68a41779096b70d32419a55cb1edd25abaeaca06c4daa1ae4436bd3bfb1db26e | 24 | 21 | 3 | 1 | 108 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source detail -> CDB 642cbde4ae7c06bf23180ea2c1ba10270a0c5e5b8e7fcdaa4fea220bb3719a61.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=15063001 sha256=078ea1c05dc1e3de3edd44ebe2fdd23a024b53d5a150bcf2322830977d0520cc
key=15063002 sha256=7d956edf72965f576428936b70da602e8a67a35cf53a13490c9c1127f6e03755
key=15063003 sha256=d86b9e10fa2caf34163173ecbef20870825ea722fc25329e5f59a29c212b9f5c
```

### 11. campaign_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| campaign_mission_data | 27 | 24 | 3 | 1 | mission_id | 16 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 16 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_47cc5f8bb4bd46fdc9beaa59f8c7ef57200109330e320f5c5420396fe72771f2, v1_c4f41fa9c40e4aa4d1233e184b48bd0d02fe15c230f28533ba597e3e72c9afc2.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_47cc5f8bb4bd46fdc9beaa59f8c7ef57200109330e320f5c5420396fe72771f2 | 27 | 24 | 3 | 1 | 16 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_c4f41fa9c40e4aa4d1233e184b48bd0d02fe15c230f28533ba597e3e72c9afc2 | 27 | 24 | 3 | 1 | 16 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 312607ef56cc9c59238a294ba19be4e4375077adf63ef1093a74ca707f887423.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=30109001 sha256=b9f37219596a2b58ce49beeb8c953bbe559bc99b41f1c0c8a832657c684335ef
key=30109002 sha256=4fa2806d1ff6f74169008f58459b712c65492f4b62fd454dda4d3113bd0e62a3
key=30109003 sha256=00fe28bb35ac9c56454abad9d108debb85933ce0567a5a125bfa3c5b265d9050
```

### 12. caravan_buddy

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_buddy | 10 | 6 | 4 | 1 | buddy_id | 96 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 96 |
| effect_description1 | 51 |
| effect_description2 | 14 |
| name | 96 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_43fe94bb5a17f17e09d0d956716212bf9f0f6d9437a216ceb518cb50951b94f6, v1_7c6fe5f8e9cee7a96c618d2853e8709480b7464df3f052a06e7aa2e34a7951ab.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_43fe94bb5a17f17e09d0d956716212bf9f0f6d9437a216ceb518cb50951b94f6 | 10 | 6 | 4 | 1 | 96 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_7c6fe5f8e9cee7a96c618d2853e8709480b7464df3f052a06e7aa2e34a7951ab | 10 | 6 | 4 | 1 | 96 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB a08f3e6c607ec11fc0084bb1225f646f0c0ebca67d5f563263d7b671d2f320e2.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1001 sha256=2f3efc4c19829707c93140bb15cddc1521bf09ca72c2511bb017d3911841eb74
key=1002 sha256=cf2f54b30413c5a38192feae0d4ba6f8a2adb3a39e81b34f5c4575ebfe4e6f4e
key=1003 sha256=0d886bc3d79baee80ff7ccc7b9abc9ee5b7e1b3a93e0d914d02a94a4fe0e20ef
```

### 13. caravan_buff_disp

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_buff_disp | 8 | 7 | 1 | 1 | id | 156 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 156 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_4608ba99dfe4f8904f082c6f6602f0503b43ffe7e22a700b0138d2959851e5a5, v1_c6f3344d00cd94fbc104d37e7e109aba6a52381a1001ada3f13c42d80122202f.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_4608ba99dfe4f8904f082c6f6602f0503b43ffe7e22a700b0138d2959851e5a5 | 8 | 7 | 1 | 1 | 156 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_c6f3344d00cd94fbc104d37e7e109aba6a52381a1001ada3f13c42d80122202f | 8 | 7 | 1 | 1 | 156 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 24a0e8952dae75fd9ca69da59c55828d9e4897404b11c0eaf98dd2eb46fe79c7.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=7c3c278d2fff624eef94a62e44bef1ea458dd7b703b29dd5d44b21a2b44f37f9
key=2 sha256=b86d75b15231bfac4aa6f7aa9c1bb4ea739146b1e2542f861f59ba71ecf4a5f8
key=3 sha256=edb5e70700306ba55bb00bfb792eb55becc3ac26795a8b8f1c09c761ea496197
```

### 14. caravan_event_effect

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_event_effect | 7 | 6 | 1 | 1 | event_id | 11 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 11 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_09273708a008c8b62dcaf91133ccb5ba18c4d5ae458e275d7b66258f9385eb6b, v1_b17f311facd5881292c05b70c9dd8501eb95930f5dd03b0d73eeead855f42fc1.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_09273708a008c8b62dcaf91133ccb5ba18c4d5ae458e275d7b66258f9385eb6b | 7 | 6 | 1 | 1 | 11 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b17f311facd5881292c05b70c9dd8501eb95930f5dd03b0d73eeead855f42fc1 | 7 | 6 | 1 | 1 | 11 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 87522053af3f1d68942508383e4baea69debfba74e378073df457a14574ee718.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=d5b61fb9f9d9c5b32289911fd66c45d4b22f8b512abf93ad27601ac465e471ca
key=2 sha256=9e19ee10d84c3df823f5ae3072b1e79a0bac0bdaca6a8df9cf04a94d4fb65cea
key=3 sha256=3afe4f4554abe906876c02637822618f98ce7b24cc801c47e6e6fa58f0454a0a
```

### 15. caravan_navi_comment

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_navi_comment | 14 | 7 | 4 | 1 | comment_id | 57 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| character_name | 57 |
| description | 57 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_61f59f9a6fbcd413746ff1a2fedba4e9b7b0db0319367e751a607961dd9e1d92, v1_bc07290fbfa8c49b538b3d4b142b5855a2cf4fb231eab675f60518ec30dc7ce8.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_61f59f9a6fbcd413746ff1a2fedba4e9b7b0db0319367e751a607961dd9e1d92 | 14 | 7 | 4 | 1 | 57 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_bc07290fbfa8c49b538b3d4b142b5855a2cf4fb231eab675f60518ec30dc7ce8 | 14 | 7 | 4 | 1 | 57 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source character_name -> CDB 2a976ac374e4249904b0658e713ee3ef49f46a68acc1079010cd20ff9a1b5178.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10001 sha256=eb75ca5fa086ad3ed832f35ffcc883a964631064c2ffcbbf6365f6bcf925fb80
key=10003 sha256=6673cb2dccca5ae0661bd002c1b82a5aa7126ac31b04d0109e534dc6a72b4866
key=10005 sha256=a049709fcf038e424af416e3c9520f410d79b775f334909df22c87d58c4d759e
```

### 16. caravan_rival

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_rival | 8 | 5 | 3 | 1 | rival_id | 1 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 1 |

CDB resolution: missing in 0003.cdb; resolver reason no_matching_table; Could not uniquely locate caravan_rival via structural + SHA-256 anchor matching across 412 candidate v1_* table(s)..
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| No matching v1 candidate | - | - | - | - | - |
Flags: candidate spec optional=True, selected anchor rows < 3, source rows < 3, unresolved in 0003.cdb, possible version-gated or absent from 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=10001 sha256=d36899034ff2036e98072d4eaa1b29b8d1021441d43075cbbeb833e8dc10492d
```

### 17. caravan_rival_bonus

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_rival_bonus | 10 | 9 | 1 | 1 | id | 36 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| label_text | 12 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_f00d0a6fd3a5b97c7faf879076253f35cd3e3c21a840142802f24239be3eb8ce, v1_f7d0d9966418bf14c620f569271e2ab178d37ab485545239be8bf3c9cdd13bfd.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_f00d0a6fd3a5b97c7faf879076253f35cd3e3c21a840142802f24239be3eb8ce | 10 | 9 | 1 | 1 | 36 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_f7d0d9966418bf14c620f569271e2ab178d37ab485545239be8bf3c9cdd13bfd | 10 | 9 | 1 | 1 | 36 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source label_text -> CDB 50d21f06cd82873bf09854bb6de741a146542ac8c611cf69c7a052084dee69d4.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10003 sha256=35db7a16e6c3be4741e0c8212370568313c1b51fbaf433eb37070689457be511
key=10006 sha256=fdc1feaf68b8b2f0976e873d23b374f711e4fdbb8d37648b58840248fdb09801
key=10009 sha256=405eb9935d73017a479b225d3aa91eb53e7020ba433eb2f8275c47a89f7ad985
```

### 18. caravan_rival_minigame_list

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_rival_minigame_list | 3 | 2 | 1 | 1 | rival_minigame_id | 1 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| title | 1 |

CDB resolution: missing in 0003.cdb; resolver reason no_matching_table; Could not uniquely locate caravan_rival_minigame_list via structural + SHA-256 anchor matching across 1004 candidate v1_* table(s)..
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| No matching v1 candidate | - | - | - | - | - |
Flags: candidate spec optional=True, selected anchor rows < 3, source rows < 3, unresolved in 0003.cdb, possible version-gated or absent from 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=825bd9b4dd8eb84b8e3fad9b68f8f87ec964004ad28f7d53bd9886c11014eca5
```

### 19. caravan_treasure

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| caravan_treasure | 8 | 5 | 3 | 1 | id | 24 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 24 |
| name | 24 |
| new_line_name | 24 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_8ebe8f67e05f886e6e2f7d8d73200dbe889eeb5a0817c874b6f7bb182ae90f3f, v1_dc6ecf05a53add822f6f69a353e75ea580e8757acaa261e0d4106dade55b0de7.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_8ebe8f67e05f886e6e2f7d8d73200dbe889eeb5a0817c874b6f7bb182ae90f3f | 8 | 5 | 3 | 1 | 24 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_dc6ecf05a53add822f6f69a353e75ea580e8757acaa261e0d4106dade55b0de7 | 8 | 5 | 3 | 1 | 24 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB a6411da2e42ae9441a114d80cee5f9e707d3cf0ffe3681f958b0cd3c6a26eeb5.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=53001 sha256=00c04cc5b21d0e8cb0d324c59cb4ca7ef088aa2ce9388bb23638f2ee9d70d40d
key=53003 sha256=89c7bd166f473d9abf45179157523bab7f6808ba6886a7e8e73bffcc12860589
key=53004 sha256=aabe35b55113f146d3e89c003c282d1d32977bd4d604f2cc4c320a350af522e5
```

### 20. cgg_gacha_info

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| cgg_gacha_info | 6 | 3 | 3 | 1 | gacha_type | 3 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| gacha_description | 3 |
| gacha_intro | 3 |
| gacha_name | 3 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_7921e1fb548ae11b63587f3cfc2947d2962bf3205f5cfc26a665a02f2a678add, v1_7a005b729fa4d05bea8405859237017120d899eb182aa74ebc59a9da3e444178.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_7921e1fb548ae11b63587f3cfc2947d2962bf3205f5cfc26a665a02f2a678add | 6 | 3 | 3 | 1 | 3 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_7a005b729fa4d05bea8405859237017120d899eb182aa74ebc59a9da3e444178 | 6 | 3 | 3 | 1 | 3 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source gacha_description -> CDB 477a772e865106d8a9bf531bd10ebfaa0d15570a316c72c3f71b9025cdd394eb.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=897f78bd2c767793b124e0f99ba21aaa8d8db80229199864fbe57f2a3282adc9
key=2 sha256=dca8871d7e425ff2616fdd85dc21dab2d2f8971ef8c129342668ea52a3d77c07
key=3 sha256=879114c358d730cfdc6a7dae3237718b23bd1f3dc6877435da824b9f65424af2
```

### 21. clan_battle_period

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| clan_battle_period | 20 | 11 | 9 | 2 | period,clan_battle_id | 106 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| period_detail | 106 |
| period_detail_s | 106 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_565eafdc6e593c4b5aa7f35fd9cba28a20e9bbae7130487ac3bc1516a2e02df2, v1_f55fa37d894d55e1ead17ce99791fcdebb07b79c83c9c3a824b340bd5a4deceb.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_565eafdc6e593c4b5aa7f35fd9cba28a20e9bbae7130487ac3bc1516a2e02df2 | 20 | 11 | 9 | 2 | 106 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_f55fa37d894d55e1ead17ce99791fcdebb07b79c83c9c3a824b340bd5a4deceb | 20 | 11 | 9 | 2 | 106 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source period_detail -> CDB 076d5cfd4b39bf295eb0fa94eba246fe0192246295a7ada5517da36620fa12de.
Flags: candidate spec optional=True, composite primary key.

Verified SHA-256 anchor block (no source text):
```text
key=1,1001 sha256=d98c85eea0ce4b99e99e6c9d2a31ea7bc445a50922fd661977c9a1ac0c91e951
key=1,1002 sha256=dc609389aa1fbbb17918e5b428666e7cc3cf4bf4ba8593d8a061dbfb4e0fc4a1
key=1,1003 sha256=da4e40616336bdef287906daa43191011449e9c00dd8d4fa0aae3a9f823f82db
```

### 22. clanprofile_content

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| clanprofile_content | 5 | 2 | 3 | 1 | id | 37 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 36 |

CDB resolution: ambiguous; resolver reason ambiguous_mapping; Matched 4 twin tables for clanprofile_content (v1_08dcce200764779961c085260006f6c7312c78c8815de5036c914c04e79a196a, v1_1b5c86227c5f1510b4cbdc8d4251ab3273fa2573a6528a568f3afd91c85f5e98, v1_437af79832c87d13bc4c1ddd81c0068543b913973892ce2253b98be7a26995f9, v1_ff64cd9c8e767f57eb8defc3e336b00aa36f01036872726f03afe52f84fddf0b).
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| v1_08dcce200764779961c085260006f6c7312c78c8815de5036c914c04e79a196a | 5 | 2 | 3 | 1 | 37 |
| v1_1b5c86227c5f1510b4cbdc8d4251ab3273fa2573a6528a568f3afd91c85f5e98 | 5 | 2 | 3 | 1 | 37 |
| v1_437af79832c87d13bc4c1ddd81c0068543b913973892ce2253b98be7a26995f9 | 34 | 32 | 2 | 1 | 25 |
| v1_ff64cd9c8e767f57eb8defc3e336b00aa36f01036872726f03afe52f84fddf0b | 34 | 32 | 2 | 1 | 25 |
Flags: candidate spec optional=True, unresolved in 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=99aced9f2e882377862914a30978531fefbcd87c3d19045cfa72495bf29b0f7d
key=2 sha256=a1e0c3988f7ff28b173ff89e1d15625e0d940866ad60067cab704188fbda310f
key=3 sha256=7b71c5c3dab9f5edf8630229317323948d25720796be7e548e38c56b22a07944
```

### 23. colosseum_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| colosseum_mission_data | 9 | 8 | 1 | 1 | mission_id | 234 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 234 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_30084265941b597a0ab0ecac058a00b7e21a0ac6e364705984a1e58cde554952, v1_d0b170ffa1671be2ac35cf42d54ca20cd2bc25f17d09365b8ac27b12c4810bb5.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_30084265941b597a0ab0ecac058a00b7e21a0ac6e364705984a1e58cde554952 | 9 | 8 | 1 | 1 | 234 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_d0b170ffa1671be2ac35cf42d54ca20cd2bc25f17d09365b8ac27b12c4810bb5 | 9 | 8 | 1 | 1 | 234 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 3fc2a704bf71dbaf5796238caca645beaa9ea71aa25b315ddc4ecaa72ff3a738.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=100101 sha256=70c69f71946520ca001d92be6596f9d713298eec19de185e54382be2948a10e8
key=100102 sha256=3c480f49ac6611ef89fbf771b7c85c5f2d8285e1ad45528df066cc938f880888
key=100103 sha256=1dfd06f39d4da035797dc894b392ffbd3ce858235c28e4e3c63e919cbcca5740
```

### 24. cooperation_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| cooperation_quest_data | 55 | 47 | 8 | 1 | quest_id | 6 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_comment | 6 |
| quest_name | 6 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_9156fbc1bf4dc61decb53f07273e5e989eead81fb0263f6437361bb887101887, v1_978e74d193d0495e9ac7114dfe9dd798b0c6a309cea0571791606aaf7372bc18.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_9156fbc1bf4dc61decb53f07273e5e989eead81fb0263f6437361bb887101887 | 55 | 47 | 8 | 1 | 6 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_978e74d193d0495e9ac7114dfe9dd798b0c6a309cea0571791606aaf7372bc18 | 55 | 47 | 8 | 1 | 6 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_comment -> CDB a10cafc5b9a8713d9f60301a474659e99c863137e0fa298dfe8d953f726d17ae.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=30101001 sha256=e6cd4c94b2c763be82fd982dd35ec9fbe6c533f6b5b9ec3fc84b7da35abcd2b5
key=30101002 sha256=26824a249a8618d52316d49d72271a0b6a0f57b94d3f07710a8e7df2840a84f5
key=30101003 sha256=39604e3199a1614a1ba7b987d2374c7a16b17612910c8e9288870bb1d0b3d4f8
```

### 25. dome_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| dome_mission_data | 9 | 8 | 1 | 1 | mission_id | 459 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 459 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_3e2a2ddf9bd6f027c9fb7a6e060c5097b2f44b4329cecfbc8250ab942e198cb8, v1_ceda48af3ac2f32af5016e8fdedb5976d41b01935ed7a84ccb4c487d2dcb6d60.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_3e2a2ddf9bd6f027c9fb7a6e060c5097b2f44b4329cecfbc8250ab942e198cb8 | 9 | 8 | 1 | 1 | 459 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_ceda48af3ac2f32af5016e8fdedb5976d41b01935ed7a84ccb4c487d2dcb6d60 | 9 | 8 | 1 | 1 | 459 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 53354d8ca890da786347492cab6c4549909ad2cfa86126d01d8abdc6f3ca1411.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=100000001 sha256=947bcf7b8bced4bfc622a95ee8f64029d6433f2edd2a1a7d67756a9171011c39
key=100000002 sha256=95c487708c424b8c3c2a589273b3c0098cdc5a0095833de05faf491bd52d0c55
key=100000003 sha256=ce6bf4dc0d82941ef84213d772ab4671f6610f4825f6cd2f71cce632aae0f273
```

### 26. dome_quest_challenge_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| dome_quest_challenge_data | 4 | 3 | 1 | 1 | challenge_id | 17 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 17 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_3004d0a59aa9be64db41d478d6278bbd93df14f5a23f5fb151c7aad77df75ebb, v1_54a8849dbd5cb4c769cf990f1def33cf96f2bfcfc6db42fbc33ae8d19fbd0747.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_3004d0a59aa9be64db41d478d6278bbd93df14f5a23f5fb151c7aad77df75ebb | 4 | 3 | 1 | 1 | 17 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_54a8849dbd5cb4c769cf990f1def33cf96f2bfcfc6db42fbc33ae8d19fbd0747 | 4 | 3 | 1 | 1 | 17 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB c1a39b789b86b8bae82d9420b1f723e25fe3371cad6b804eb543dbddb75ff50b.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=100101 sha256=12193b0d10024b88b22484fb542b7ff169937d039982d7f393f0bbc6f88ccb0a
key=100102 sha256=d928ec6c32a1d21a91012bdace5a06c4a7aa8667c9a654addbfee9113ddfd338
key=100103 sha256=afb0decadfa870be15c98bec8af33e656f5d5a71eb9c09b760b7653225421c15
```

### 27. dungeon_area

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| dungeon_area | 15 | 13 | 2 | 1 | dungeon_area_id | 27 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 27 |
| dungeon_name | 27 |

CDB resolution: ambiguous; resolver reason ambiguous_mapping; Matched 4 twin tables for dungeon_area (v1_2420c8a8c4a1006c60bc410cd30c0574f0fda300004fdd661d501eb14cd03638, v1_a0c1863de81475e1d8f483b74eb18df44931665be466a670a021fa8bc7644a01, v1_e09b413ea73ba1cf40a094cbce8b11f8035fba9d642aca00f135d19fe0f00c6a, v1_eaa8a29e99ea9acbf0464888ebe7e727f1a7af7b813f2c90d6307123e3f315cc).
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| v1_2420c8a8c4a1006c60bc410cd30c0574f0fda300004fdd661d501eb14cd03638 | 15 | 13 | 2 | 1 | 27 |
| v1_a0c1863de81475e1d8f483b74eb18df44931665be466a670a021fa8bc7644a01 | 28 | 24 | 4 | 1 | 7 |
| v1_e09b413ea73ba1cf40a094cbce8b11f8035fba9d642aca00f135d19fe0f00c6a | 15 | 13 | 2 | 1 | 27 |
| v1_eaa8a29e99ea9acbf0464888ebe7e727f1a7af7b813f2c90d6307123e3f315cc | 28 | 24 | 4 | 1 | 7 |
Flags: candidate spec optional=True, unresolved in 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=31001 sha256=cc786b02900bb8020920d12a507f1b2497434978cfa49664da694fa89e5822c7
key=31002 sha256=e651a1b149d1c5b9427945ae9895b93b00f1c17f6b8d2a024bac7540af11cd27
key=31003 sha256=f6b87d35b9450747daf268983ff89289ee3d8512c066843ecb929e004eb799fe
```

### 28. dungeon_area_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| dungeon_area_data | 23 | 19 | 4 | 1 | dungeon_area_id | 7 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 7 |
| dungeon_name | 7 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_a0c1863de81475e1d8f483b74eb18df44931665be466a670a021fa8bc7644a01, v1_eaa8a29e99ea9acbf0464888ebe7e727f1a7af7b813f2c90d6307123e3f315cc.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_a0c1863de81475e1d8f483b74eb18df44931665be466a670a021fa8bc7644a01 | 28 | 24 | 4 | 1 | 7 | yes | columns +5; INTEGER +5; TEXT +0; PK arity +0 |
| v1_eaa8a29e99ea9acbf0464888ebe7e727f1a7af7b813f2c90d6307123e3f315cc | 28 | 24 | 4 | 1 | 7 | yes | columns +5; INTEGER +5; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 31d40aed3770cb62db7fe54a3708e0cdad6008429cabfe39fd7c1e2379e8a12b.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=31001 sha256=cc786b02900bb8020920d12a507f1b2497434978cfa49664da694fa89e5822c7
key=31002 sha256=e651a1b149d1c5b9427945ae9895b93b00f1c17f6b8d2a024bac7540af11cd27
key=31003 sha256=f6b87d35b9450747daf268983ff89289ee3d8512c066843ecb929e004eb799fe
```

### 29. emblem_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| emblem_mission_data | 14 | 11 | 3 | 1 | mission_id | 1298 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 1199 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_6fbf3ac828b4b8f0348efd8acfd757fdaaecefc85a142b053c777c417e4ff4df, v1_7e6ed0545dd99d7af0bee8f053493abe552a00cd7dff2e4c482fa32d7c6a575c.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_6fbf3ac828b4b8f0348efd8acfd757fdaaecefc85a142b053c777c417e4ff4df | 14 | 11 | 3 | 1 | 1298 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_7e6ed0545dd99d7af0bee8f053493abe552a00cd7dff2e4c482fa32d7c6a575c | 14 | 11 | 3 | 1 | 1298 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 22cec3dc4fa9a2d1df30805246b8a760111cac450980a87925d6199f9505bdce.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=51402001 sha256=d7637d484ab3d67bb324f26a5efbdc9edfa06d228676582714ad1cfe78aa0efd
key=51402002 sha256=f969e064848b515db88a62f1e0ae04263f8eefcc63a65c3b21c9099fb9a90212
key=51402003 sha256=d796eabe3687b6f52e2a93b1004791ca26c6838a9613965ae4d4dbe3a348ec85
```

### 30. empress_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| empress_quest_data | 17 | 12 | 3 | 1 | quest_id | 2 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 2 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_3931b591dc43f0ac742248e6fdfc875fc6b33814a8f48e4f9dd1d807541465f6, v1_8917573dd16e7b968586975187408be9a47b0783b56d96ca9f1e51da98bb953c.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_3931b591dc43f0ac742248e6fdfc875fc6b33814a8f48e4f9dd1d807541465f6 | 17 | 12 | 3 | 1 | 2 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_8917573dd16e7b968586975187408be9a47b0783b56d96ca9f1e51da98bb953c | 17 | 12 | 3 | 1 | 2 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 2e1dd909fdb33b36f6fb50dac0211b7777faba9ba5fca2c1c9fbab54502252e1.
Flags: candidate spec optional=True, selected anchor rows < 3, source rows < 3.

Verified SHA-256 anchor block (no source text):
```text
key=4007 sha256=2d4a2c6ebafac0c6b515f9a47268f5683fe1fee241cd4a4a675e584176045413
key=4008 sha256=b140ea6c3ba032a37089dedd074e2d712ba235904fbd9a2e93167b1bed4691ab
```

### 31. event_gacha_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| event_gacha_data | 7 | 6 | 1 | 1 | gacha_id | 177 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| gacha_name | 177 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_01107c808e38b0c6a211fd0318c3c9548f53a8e9ab41bcdb38916c5be34ada52, v1_680649df51c9ca2ac46efd2b3f18b361df8ab57855bd8abcae2332170105c6b8.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_01107c808e38b0c6a211fd0318c3c9548f53a8e9ab41bcdb38916c5be34ada52 | 7 | 6 | 1 | 1 | 177 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_680649df51c9ca2ac46efd2b3f18b361df8ab57855bd8abcae2332170105c6b8 | 7 | 6 | 1 | 1 | 177 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source gacha_name -> CDB 0464737eda9f2d5695a11266f7b2db98eee11faea938a803c3b2106b188f69f2.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10001 sha256=4ecc75eefef5364d04c1767be53180deb664811ba480d862e3dc4eff6b7493bf
key=10002 sha256=23323199c1f1cc72614b0da2fe7b5418b8220916169bd9d139d2df8190c24b1d
key=10004 sha256=43d8607d5fdeee336477ccd73cfe3dde18a7f35be38e6fcfed19d790754642ed
```

### 32. gacha_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| gacha_data | 40 | 23 | 17 | 1 | gacha_id | 1504 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 1502 |
| description_2 | 449 |
| description_sp | 46 |
| gacha_name | 1504 |
| pick_up_chara_text | 823 |
| tab_name | 79 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_b2293361329a7aeb65f09f36c1075d9e6fcfe3997fdf245cc4b246624dcc62c9, v1_b926cf4788df2c2423c830b39aa2bd896e2471a283afd2d972dc2cba253f8207.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_b2293361329a7aeb65f09f36c1075d9e6fcfe3997fdf245cc4b246624dcc62c9 | 42 | 25 | 17 | 1 | 1504 | yes | columns +2; INTEGER +2; TEXT +0; PK arity +0 |
| v1_b926cf4788df2c2423c830b39aa2bd896e2471a283afd2d972dc2cba253f8207 | 42 | 25 | 17 | 1 | 1504 | yes | columns +2; INTEGER +2; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source gacha_name -> CDB 8d1bc3fe4f8a346f03dc42b71abb4987a365dd0ba77ea55d7e79612ef58b8b96.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10001 sha256=726aef9e8128518da6e76982d6cdbbf6356778626b9da67200331b48243b9f39
key=20001 sha256=6f6446952336678c3a75effccb7c44dd4138b295fc500cd94535bfd710c169f2
key=30002 sha256=fec0bcf3ee06ec91e72731785b3215a53a1e346a4fa0b82c9736dca9f44a357d
```

### 33. gacha_pickup

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| gacha_pickup | 5 | 4 | 1 | 2 | id,priority | 1312 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 1312 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_7c2818028316a3f4522cbfd7d6a8c3579923843e523061afbfefb575c0d97485, v1_9cc1fb60b32bcc2dc4dff9bc4d201a1dfacf610df3b5bc7ba61e7f1e9fc3333b.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_7c2818028316a3f4522cbfd7d6a8c3579923843e523061afbfefb575c0d97485 | 5 | 4 | 1 | 2 | 1312 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_9cc1fb60b32bcc2dc4dff9bc4d201a1dfacf610df3b5bc7ba61e7f1e9fc3333b | 5 | 4 | 1 | 2 | 1312 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 18158c3fb19b7d0b2ce8e1586047314539afac1031e71247b002f0a13ee79188.
Flags: candidate spec optional=True, composite primary key.

Verified SHA-256 anchor block (no source text):
```text
key=1,1 sha256=c112b20c4d08ce7c7ba7d7870e49abb0e7e24804209052239390f00c814f3f73
key=1,2 sha256=60dfa5fb1d165fe48dd2102057eba3474eb86ffceec062f99cccc82ad9898d93
key=1,3 sha256=999da79f5e7b57bc3b09ac706ee5e5135903e2bb4da622a863d9f3c53f5280e2
```

### 34. hatsune_emblem_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| hatsune_emblem_mission | 15 | 12 | 3 | 1 | mission_id | 343 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 343 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_06adb444599055d8c7d0184c5b40c47e541fdbb60a67b26b65ff1fb8997fac59, v1_ad4de67ab3c862725c6b892224963576974a92ae5a5d814e85635257b0824a4d.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_06adb444599055d8c7d0184c5b40c47e541fdbb60a67b26b65ff1fb8997fac59 | 15 | 12 | 3 | 1 | 343 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_ad4de67ab3c862725c6b892224963576974a92ae5a5d814e85635257b0824a4d | 15 | 12 | 3 | 1 | 343 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB d5453ffe0d0fdb42198f0ffeae8ab8f26610b312f31fb7752d826d80cf7308a8.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=99001001 sha256=7fec893518149682a71519e8e466aec95b537e33bf971ee8c3c4f12f0eadc1e7
key=99001002 sha256=a8016267ad529732b3a1e2aa46df5263de995b37379f8ff6261686ebd28138d3
key=99001003 sha256=c509af239dffeaef0a8d92d19f18d9adec758685d71c94abe02ed00292a04162
```

### 35. hatsune_quest

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| hatsune_quest | 43 | 31 | 9 | 1 | quest_id | 3374 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 3374 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_0e183f35197006b3b71e956e0d1319539181abfd41ffd57c11d6ce891ab20956, v1_b946c7c243e5dfbc7cbd9d93b331eb451671c927523a6b2733700b0649921154.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_0e183f35197006b3b71e956e0d1319539181abfd41ffd57c11d6ce891ab20956 | 43 | 31 | 9 | 1 | 3374 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b946c7c243e5dfbc7cbd9d93b331eb451671c927523a6b2733700b0649921154 | 43 | 31 | 9 | 1 | 3374 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 7a5a3fd2be783a96ffab914c36d6a9dbe3d7a39ef52d32c2ad03c78833e0278d.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10001101 sha256=11029d7a471eefd0650b63f841cdd46a5fed8f7c94f00a25a6ad1029553fbb75
key=10001102 sha256=a73e5915419acab2b6a954736b178e4935e19a64a0c2720a4dd644f66c4892bc
key=10001103 sha256=8899ee8fda916deae34b6bcc25c2d601e7668db6f41c540bd76c6b382b260602
```

### 36. hatsune_quest_area

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| hatsune_quest_area | 16 | 9 | 7 | 1 | area_id | 437 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| area_name | 437 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_124adead607bb1de7fabcd6c5a4e74a1eee13f443e227bda9727f0737c0da93d, v1_508e95617b6eaf52452acb26d668501152f8730978ae50eb5f35145f4a91fc17.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_124adead607bb1de7fabcd6c5a4e74a1eee13f443e227bda9727f0737c0da93d | 16 | 9 | 7 | 1 | 437 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_508e95617b6eaf52452acb26d668501152f8730978ae50eb5f35145f4a91fc17 | 16 | 9 | 7 | 1 | 437 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source area_name -> CDB 7d0fed7052f31d81b1267b19125d7c704dbbefb15f83cf40e4f61687d6a1a21f.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10001101 sha256=7a0ee4a5668a003e90bfa1309c173fa4669c2fcdb5d3df1c3d9646524b2655b9
key=10002101 sha256=88790ddac0f01461e93073c81a4b43d2626d1cf79d077c1ba2b8a5fe48cecd66
key=10003101 sha256=ab14fd2f5a11a8f0d92d8f5cf7f7e762557d3347f9fb6bad45655c24fc40e0e9
```

### 37. hatsune_special_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| hatsune_special_mission_data | 15 | 12 | 3 | 1 | special_mission_id | 1168 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 1168 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_373425a947e0461e1526a0923f0ed5557c22003bad42a9c634d059e3cf5b8c8f, v1_e1b3e7c701b31eabd1cd41e25b77b1813ca5da2d31d63f3a53447d3e9e4e799c.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_373425a947e0461e1526a0923f0ed5557c22003bad42a9c634d059e3cf5b8c8f | 15 | 12 | 3 | 1 | 1168 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_e1b3e7c701b31eabd1cd41e25b77b1813ca5da2d31d63f3a53447d3e9e4e799c | 15 | 12 | 3 | 1 | 1168 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 11468a478e5355f129e46247bdf43888c131e67394d614af4830a3e6a551303d.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=81010001 sha256=2e1ac453291f61cf3a74bc142004048a41f364e600fbb5852aa95281157ded15
key=81010002 sha256=114616277062c0d4323f2a1058dff1ed50bb8193931391600bfacaec1da35d27
key=81010003 sha256=88c0ae2df2fdd830d58fd4406a9a0be63628cf5d490009cf07534943413a714b
```

### 38. hatsune_stationary_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| hatsune_stationary_mission_data | 14 | 11 | 3 | 1 | stationary_mission_id | 5522 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 5522 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_6b53ebd9c5d835b51589b1562c69347764fe72af904d208cb4c6360e915b7404, v1_aa1bc878ec51aef266b019b7ca95377db3117d6d6f738d01db63ab0531d655b1.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_6b53ebd9c5d835b51589b1562c69347764fe72af904d208cb4c6360e915b7404 | 14 | 11 | 3 | 1 | 5522 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_aa1bc878ec51aef266b019b7ca95377db3117d6d6f738d01db63ab0531d655b1 | 14 | 11 | 3 | 1 | 5522 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 65c17af41ab70a9cb8af7aa6da0682ecbe6fd9aae820a61fedeca0c16df3a92f.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=71001001 sha256=4864742f1bbe890602ac668ba588c563c63914f1284ee8cdc0dc9ee48ee41133
key=71001002 sha256=d621352fb6872ba915d6c2b55e1e606d89f1a7179c46765ae4b5c9e29b3a83bb
key=71001003 sha256=452579549cd62fd442f6e36e89b088c9a792d42c6d782866ac7f1f0e2205d834
```

### 39. hunt_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| hunt_mission_data | 8 | 7 | 1 | 1 | mission_id | 70 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 70 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_434bc2b74663519fa0619f69b7d90fb7a43f88a91a944edd341335417b02de16, v1_de1937e0b31c81ccf4e456630c663d1b9fcad7fef5672e468c12920560bf419b.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_434bc2b74663519fa0619f69b7d90fb7a43f88a91a944edd341335417b02de16 | 8 | 7 | 1 | 1 | 70 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_de1937e0b31c81ccf4e456630c663d1b9fcad7fef5672e468c12920560bf419b | 8 | 7 | 1 | 1 | 70 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 36fb1ca68932139351e93478d391836740c6df3ce4ad03af4b21ea6f013116b7.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10101 sha256=b00029f1da0a140b9e195df57e2954852dc1a5a2ddb23324cb395e765956bc2c
key=10102 sha256=f9cee6ae65b7dec805370d70dd31fbefd9f67a0dbe6daa4d6f729257dbbb12a5
key=10103 sha256=8c4e50cf646b1ac05137e7637bb80718d64d235ae87914028dab585cfb1b3587
```

### 40. hunt_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| hunt_quest_data | 44 | 37 | 2 | 1 | quest_id | 100 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 100 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_931fbd0b99b0f77ba0e71ef7befe923c0ee4fa99f66a6a5cd77aebdb8a2f03f6, v1_aed8bdb809d2f73210f144c38cd3729f58ff7018d4f34ae915c1999d2d5a3a30.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_931fbd0b99b0f77ba0e71ef7befe923c0ee4fa99f66a6a5cd77aebdb8a2f03f6 | 44 | 37 | 2 | 1 | 100 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_aed8bdb809d2f73210f144c38cd3729f58ff7018d4f34ae915c1999d2d5a3a30 | 44 | 37 | 2 | 1 | 100 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 22564f576ec0572a07170e53740f5d5c65237024aa8a654322f5de4aa5ad7b57.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=4100101 sha256=81b38339eb4e605a5e1e0d58e1b68bf7e1f860e92a095f443eeaad7e049b2f6b
key=4100102 sha256=f0c209ca15e0d52dddcfe19451efd74573cad386b1bbc82ccab3b5588b69f00f
key=4100103 sha256=96e4d2cea4fe52b5602c01a605ffaa669a2719de04d0815267cd3f7b8f97c3fe
```

### 41. invasion_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| invasion_mission_data | 15 | 14 | 1 | 1 | mission_id | 126 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 126 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_6132656be5ecb8eb9ef8f96cc07033968d276a51067d3bcd7fdb3d278a3ffc98, v1_b48d7466d1c5b62f9355c281bae9362d76cf20bc6e46f9eca97e945987c2b23c.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_6132656be5ecb8eb9ef8f96cc07033968d276a51067d3bcd7fdb3d278a3ffc98 | 15 | 14 | 1 | 1 | 126 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b48d7466d1c5b62f9355c281bae9362d76cf20bc6e46f9eca97e945987c2b23c | 15 | 14 | 1 | 1 | 126 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 5fa47d9d67b84ffd7e99f827e04854459e6226e7e1d6ac5c17e46bb68adc1b0c.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10011 sha256=cd4dc9bdf6e42b649bcbe8e096422e582839b14fbee0e19b222de9018a1fd95d
key=10012 sha256=53f4c20b8db9f07b68a4e50be5db664cc2f079e068e375172e3196d16fc1183f
key=10013 sha256=7232cd1f479d0c25d904ed12467ef09160fc59a533dca027b3864abcf6f3718b
```

### 42. invasion_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| invasion_quest_data | 10 | 7 | 3 | 1 | quest_id | 165 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 165 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_0b424c10e15c23967c454db93843da4ec98cb7fa214fbc48a44aca0d9f0af8ef, v1_76f89ac4257e523e8381a1c001027432ac327fbf20581bf60188f7b46f125291.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_0b424c10e15c23967c454db93843da4ec98cb7fa214fbc48a44aca0d9f0af8ef | 11 | 8 | 3 | 1 | 165 | yes | columns +1; INTEGER +1; TEXT +0; PK arity +0 |
| v1_76f89ac4257e523e8381a1c001027432ac327fbf20581bf60188f7b46f125291 | 11 | 8 | 3 | 1 | 165 | yes | columns +1; INTEGER +1; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB da4927467f35ec8d75458826cc26cc8866a5672e6a210810b6281259abed0d29.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=100111 sha256=e12cc9e11b9480f56b3a0e6d941440f64d54547b77616fecd319b464a56daa0c
key=100112 sha256=ba5c4a167e526b8eb71902553f0b33805d7d75e99905f42154f63cba00e102f2
key=100113 sha256=94ad374c31d70b0a12a63ffcbfe528348defd0f850c31c0e4c1f901f351e3661
```

### 43. kaiser_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| kaiser_quest_data | 34 | 28 | 3 | 1 | kaiser_boss_id | 5 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 5 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_5bf0b7533c5e8821ed72b273bbacc381daa8d1893346d4fa92c06ec5bd07d659, v1_fa194247d48f7227eabf6478f1be00814c8ca78030b79ae61d93783f7f8dda64.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_5bf0b7533c5e8821ed72b273bbacc381daa8d1893346d4fa92c06ec5bd07d659 | 34 | 28 | 3 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_fa194247d48f7227eabf6478f1be00814c8ca78030b79ae61d93783f7f8dda64 | 34 | 28 | 3 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 91af0a61aeab5b3198a4c9310126b905de3ab06c01fcaea2ae4121fb83b5f0d7.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1001 sha256=bb22440bf63cf9afb0f40fdf2ca1251d290cf092a7f2e54a1beef6b184433bbb
key=1002 sha256=9d67b807bbd8b8509785f25e51085c50294fceba863dc2aa12ccacb84efd25e2
key=1003 sha256=95c22e74485691e56ffe841106b507e3f169e44a3764c73e420906243d6c69f3
```

### 44. knight_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| knight_mission_data | 9 | 8 | 1 | 1 | mission_id | 267 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 267 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_335615d933ee543e2e61f7bc5f91bcbc899e1bc0091a120fa7dfd3fd463e8717, v1_36484d3e4455ed6f5f257bbd7ebfd54d31a30128a031ead496256d7d2f832474.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_335615d933ee543e2e61f7bc5f91bcbc899e1bc0091a120fa7dfd3fd463e8717 | 9 | 8 | 1 | 1 | 267 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_36484d3e4455ed6f5f257bbd7ebfd54d31a30128a031ead496256d7d2f832474 | 9 | 8 | 1 | 1 | 267 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 6e23b5e74bb00996d494c8f099937b70faa451a1171f19b5fbeeab2d0d1a502a.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1001 sha256=63c0a79842216679c0321dac3a1d0508ef5dd288600afcdb8436a306a780dfea
key=1002 sha256=9de50fef46d7ce5d0ac76d4a4bcdb72fad58634052bb3926ad652ba642644f55
key=1003 sha256=d62eb3ae22d877de33fa1b0201c5ddabc3615efc93be56749691818ba9d193ad
```

### 45. labyrinth_ex_quest_data_display

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| labyrinth_ex_quest_data_display | 25 | 16 | 3 | 1 | quest_id | 95 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 95 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_3739ab112a725e6c2785330f980c15ca9f423b9808e27f1cc4446b169db68239, v1_3a7bfd7a5585c815bd536304f6cab14c9fc62d9955b77b060ad6cd1dda7841bb.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_3739ab112a725e6c2785330f980c15ca9f423b9808e27f1cc4446b169db68239 | 25 | 16 | 3 | 1 | 95 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_3a7bfd7a5585c815bd536304f6cab14c9fc62d9955b77b060ad6cd1dda7841bb | 25 | 16 | 3 | 1 | 95 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 4c6bf560708f21a84b0fd4334a131815ad134ffc7322b2b1fee29e4c4635808a.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=770330101 sha256=0831606c4539c8a34a2d030dae7f5c4ba49373490028cf8e26b99233b959729c
key=770330102 sha256=4db3ce0d43e60da639415cc64afda736cd714bac45c0d55da8905c35b554fd87
key=770330201 sha256=ed23579f811ac8815fc58b94175d0ca6abfbfef921fbf3f8f0a0911306295afd
```

### 46. labyrinth_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| labyrinth_mission | 11 | 10 | 1 | 1 | mission_id | 155 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 155 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_149dc573209bd2c9b294df57b1c3537fe269db3da75fc69c56a9fb64b3ca3fd9, v1_559e073a608fba01544b841af6ea1388fcd2e5e868db67f80293ae43bff90e3e.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_149dc573209bd2c9b294df57b1c3537fe269db3da75fc69c56a9fb64b3ca3fd9 | 11 | 10 | 1 | 1 | 155 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_559e073a608fba01544b841af6ea1388fcd2e5e868db67f80293ae43bff90e3e | 11 | 10 | 1 | 1 | 155 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB cca67b8b184861d5e44214f465792fbbaba110e25a6d7157838c9e6b72fc0f84.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=62c334bb77e6bb1aecad15921c3ebc7b975d245af6837925abf5d1d52e050482
key=2 sha256=ae85ad8ab3bf385cb961a112c8c6b52e0196b07dd5c33c3405c7be4370733687
key=3 sha256=65c072e95dff9476e5fdff8297f2cf7248eadabb8af5617f786d9cf00602921d
```

### 47. labyrinth_quest_data_display

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| labyrinth_quest_data_display | 20 | 14 | 1 | 1 | quest_id | 1508 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 1508 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_62dc196afe082ed7f60e52d93f24ab52764e648d3d2745ee49e6844146999446, v1_d7dacff43ef65b18d3fb09d63ee926a8eb2b0bfc04a8cffc057267246ae5361a.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_62dc196afe082ed7f60e52d93f24ab52764e648d3d2745ee49e6844146999446 | 20 | 14 | 1 | 1 | 1508 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_d7dacff43ef65b18d3fb09d63ee926a8eb2b0bfc04a8cffc057267246ae5361a | 20 | 14 | 1 | 1 | 1508 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 154fbfd2cb3ede287b3349a3623ab57f1b29b23ffb71c0fbcd10a58ba77df5e0.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=770110101 sha256=6a30ce1442a898ad5e7a7a9bebe29a10835ab9ed7cc4dab94a846d558180f4d2
key=770120101 sha256=55c2f4fdaed2ece9d0d3626adf8fa9a8b39057d1aace6ee20386a23447ec239b
key=770421302 sha256=8f251fda6bb612e341cb210be65bc8d4401fa3b1b7c99d67e15b3a770e5e6a7f
```

### 48. legion_mission_category_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| legion_mission_category_data | 2 | 1 | 1 | 1 | category_id | 5 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 5 |

CDB resolution: ambiguous; resolver reason ambiguous_mapping; Matched 4 twin tables for legion_mission_category_data (v1_3cd3210b7d08816f8531b1340ae013805ddd0c9ba97319a7de7cc31f3cc27ba7, v1_6b57433f65ea20c55bbdbe0f5d2c331c6c05fdc738c06fdb8f8aed2a39534b82, v1_b168a1c8e8894416b3498f8f07f05585b1d3cefb458810eda1f0567d721a616d, v1_c4fdd86bbc4ff218c4feb8c687b9ac00a01f560f27b0be72d63f4c88b2378892).
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| v1_3cd3210b7d08816f8531b1340ae013805ddd0c9ba97319a7de7cc31f3cc27ba7 | 2 | 1 | 1 | 1 | 5 |
| v1_6b57433f65ea20c55bbdbe0f5d2c331c6c05fdc738c06fdb8f8aed2a39534b82 | 33 | 28 | 3 | 1 | 5 |
| v1_b168a1c8e8894416b3498f8f07f05585b1d3cefb458810eda1f0567d721a616d | 33 | 28 | 3 | 1 | 5 |
| v1_c4fdd86bbc4ff218c4feb8c687b9ac00a01f560f27b0be72d63f4c88b2378892 | 2 | 1 | 1 | 1 | 5 |
Flags: candidate spec optional=True, unresolved in 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=1000 sha256=3eb3890f260f44d7d0550d28e2055f583df22c874e3a4f5b3ca7dd00b3cb09a1
key=1005 sha256=15a3a8572bd4bfd007f72b8bf1a1dca283125b94ee019c87e0dd81a6d9b64418
key=1006 sha256=dce31a06c3dd858cce8d51672ce5dd0af3a0a081d76d44777d17635034801a90
```

### 49. legion_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| legion_mission_data | 11 | 7 | 4 | 1 | legion_mission_id | 29 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 29 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_e9f8ee956a2e0e5f251d70c434b8bdfea7d14cbb510ba05e74bc6d5e371ea9ce, v1_fe125dd24a44be30dc1ca0f2a876be07e586b071b0a105b71346d956e85576c2.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_e9f8ee956a2e0e5f251d70c434b8bdfea7d14cbb510ba05e74bc6d5e371ea9ce | 11 | 7 | 4 | 1 | 29 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_fe125dd24a44be30dc1ca0f2a876be07e586b071b0a105b71346d956e85576c2 | 11 | 7 | 4 | 1 | 29 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 638ce4a6a962f5cb5d53665187ca978d05137e65a7c7417b6ea93f098688eb91.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10000101 sha256=e3f08c53c0da369d95b57c717568e9a051ea437ca0c685f3e9dbdfcc2a44681c
key=10000102 sha256=8d9778fe7e3104b5e77b21bc104ee21da150f41bff96882cf5835ca191fbafcb
key=10000103 sha256=3b4209560f5316894a42220e2b349802a2ca844073a80b466f8d35b135fd8b04
```

### 50. legion_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| legion_quest_data | 33 | 28 | 3 | 1 | legion_boss_id | 5 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 5 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_6b57433f65ea20c55bbdbe0f5d2c331c6c05fdc738c06fdb8f8aed2a39534b82, v1_b168a1c8e8894416b3498f8f07f05585b1d3cefb458810eda1f0567d721a616d.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_6b57433f65ea20c55bbdbe0f5d2c331c6c05fdc738c06fdb8f8aed2a39534b82 | 33 | 28 | 3 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b168a1c8e8894416b3498f8f07f05585b1d3cefb458810eda1f0567d721a616d | 33 | 28 | 3 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB d9321d036edc3537257017e75178a1a22e993c1ceac99477233adf46b713b999.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1005 sha256=15a3a8572bd4bfd007f72b8bf1a1dca283125b94ee019c87e0dd81a6d9b64418
key=1006 sha256=dce31a06c3dd858cce8d51672ce5dd0af3a0a081d76d44777d17635034801a90
key=1007 sha256=1426997fa54227ecdf75f5ad49758c7501347f5423b64004819e242eedf0d402
```

### 51. limited_mission_category

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| limited_mission_category | 15 | 9 | 6 | 1 | category_id | 9 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 9 |
| short_name | 9 |
| unknown_14 | 9 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_8ff0ecb071596bedbcc0bc7983602acc4aee346fdf9f45b4f8fa8b9682ef1df7, v1_a0af36d74edde692e6715a218a03614913572c569c46da7a4c77c6c0ec4b0e13.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_8ff0ecb071596bedbcc0bc7983602acc4aee346fdf9f45b4f8fa8b9682ef1df7 | 15 | 9 | 6 | 1 | 9 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_a0af36d74edde692e6715a218a03614913572c569c46da7a4c77c6c0ec4b0e13 | 15 | 9 | 6 | 1 | 9 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 7cece9b75e75cb6a087c6e30236948878a9a6370f1ca02d4ba47066aeaad20d6.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=6b3aedb027e0687515b8a8f9208e09ec1c0796a38066b6625796a2adaeeca589
key=2 sha256=de9cbb41641c192bd4c34e9545b84ebe0ba8b384b51551b3546af1d728cce647
key=1017 sha256=669e094e9b7a8cad6d8a79be75b07d01ffc971059d8ebeba8798f58e9fbd17a3
```

### 52. limited_mission_detail

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| limited_mission_detail | 12 | 11 | 1 | 1 | mission_id | 417 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 417 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_75db7660a12141ea7d175c91e97d53ee02fc7f8afa8dea69b2a6ab30d27b1f28, v1_7e35ccf152d1b66c49e6bcf78402b1f796a70158ee469adb162fc84bc2f4497b.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_75db7660a12141ea7d175c91e97d53ee02fc7f8afa8dea69b2a6ab30d27b1f28 | 12 | 11 | 1 | 1 | 417 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_7e35ccf152d1b66c49e6bcf78402b1f796a70158ee469adb162fc84bc2f4497b | 12 | 11 | 1 | 1 | 417 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 08e374af8a60977e35139a0eae9284edec629cea967ab2eb7281551d9b8a940a.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10101001 sha256=c5e5de146610ce71f061c33cffd9c1ce1ca20a3c30cc4cd24b4a313cbd39004b
key=10101002 sha256=13bf6870eee37bb32972fc6faa935ee45ebec1add9860a6ed19849763da6aa59
key=10101003 sha256=17b0e96930729f7deb22274c32c4fda90c87f3d3e0e0d7bd64627b39f6e8ac30
```

### 53. limited_mission_group

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| limited_mission_group | 6 | 4 | 2 | 1 | group_id | 10 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 10 |
| notification | 2 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_01da4834e8bc02eaf7b5a01cbef9e4709fdcdb771cc46f9507fb9235cde6e42b, v1_a40d50fbdef457aa7c2994460ede9fc4eabdda22c812f096623c8c8f17504292.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_01da4834e8bc02eaf7b5a01cbef9e4709fdcdb771cc46f9507fb9235cde6e42b | 6 | 4 | 2 | 1 | 10 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_a40d50fbdef457aa7c2994460ede9fc4eabdda22c812f096623c8c8f17504292 | 6 | 4 | 2 | 1 | 10 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 63161ad4ff9a24146424e073eb8890038e89b971750a213a7e0f776e033a35a6.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=101 sha256=f2cad2b40f0940ea90d6972a6c37cebc0b51025f2c35c9d0535f7ec49b9f3d1c
key=102 sha256=e06d076e20f40aa0f6a9e551ec41e0eb7730410bbc0d3b19a5db3ef43c980c7e
key=103 sha256=57ee53c5fcee3e27b058dece273947f4911d433b1f86fd9284a0675b5da14534
```

### 54. limited_mission_label_setting

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| limited_mission_label_setting | 5 | 1 | 4 | 1 | label_type | 8 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| label | 8 |

CDB resolution: ambiguous; resolver reason ambiguous_mapping; Matched 4 twin tables for limited_mission_label_setting (v1_657e0cc6c00193a26177728a311495dc913d4f8f75aa3951cea56c9974a6590d, v1_8ff0ecb071596bedbcc0bc7983602acc4aee346fdf9f45b4f8fa8b9682ef1df7, v1_a0af36d74edde692e6715a218a03614913572c569c46da7a4c77c6c0ec4b0e13, v1_c83e8c023bfc88bafe1e8b984ac3d8016ab58606932639644ff284436ba55f93).
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| v1_657e0cc6c00193a26177728a311495dc913d4f8f75aa3951cea56c9974a6590d | 5 | 1 | 4 | 1 | 8 |
| v1_8ff0ecb071596bedbcc0bc7983602acc4aee346fdf9f45b4f8fa8b9682ef1df7 | 15 | 9 | 6 | 1 | 9 |
| v1_a0af36d74edde692e6715a218a03614913572c569c46da7a4c77c6c0ec4b0e13 | 15 | 9 | 6 | 1 | 9 |
| v1_c83e8c023bfc88bafe1e8b984ac3d8016ab58606932639644ff284436ba55f93 | 5 | 1 | 4 | 1 | 8 |
Flags: candidate spec optional=True, unresolved in 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=f472428af4cb16c4ee965a9ef8be8758055a8c747e526dec9e913af234a6ee13
key=2 sha256=0962b0275bc3fcd90aedade840e5548bcd6bf798173dd343dc2a0c158328f688
key=3 sha256=15857a1d072f69a061a0b1f5c0556768fc24bdeb1f62b7d9337bbda1aa96b5ff
```

### 55. limited_mission_step

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| limited_mission_step | 4 | 3 | 1 | 1 | step_id | 32 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 32 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_5270abfc6473ac5736bf46ece189b4eb90930c6c38b2dc995e24b7686d4571ba, v1_f454572876a4bd16a2777d2914cd6d39505f716b25ba9a9972f45f98e7ae089f.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_5270abfc6473ac5736bf46ece189b4eb90930c6c38b2dc995e24b7686d4571ba | 4 | 3 | 1 | 1 | 32 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_f454572876a4bd16a2777d2914cd6d39505f716b25ba9a9972f45f98e7ae089f | 4 | 3 | 1 | 1 | 32 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB a6f5bb1ceb2f0e70f984647bb4072e8314f398ad8f25dcb61202410f6148d6e5.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10101 sha256=4817b6e3df9b0854367a0c36d77ecf99cc346bf5d1adfa4b963a933e0cfb910d
key=10102 sha256=cdfa4feb1108934a550434e8ff2f39e1da0f3ba00ed865537f77c5e21b0a9ed2
key=10103 sha256=1b536cd510fcddb3bc2f411ed22d78f99ec610af0e419c8b2b900e16fcbee398
```

### 56. mirage_floor_quest_display

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| mirage_floor_quest_display | 10 | 6 | 3 | 1 | quest_id | 12 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 12 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_7813b88b7681a18418fc6ea40500e58e350ab4c5308a08109b0953928725137d, v1_b715cf16076fbaae431f8814cd67d4e037d6ef3fc8ef9a0b06c20921695fd014.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_7813b88b7681a18418fc6ea40500e58e350ab4c5308a08109b0953928725137d | 10 | 6 | 3 | 1 | 12 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b715cf16076fbaae431f8814cd67d4e037d6ef3fc8ef9a0b06c20921695fd014 | 10 | 6 | 3 | 1 | 12 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 02e2e359dca389b83ba25bf0631a3e5fab28f00174d8fe172cebe720477c1451.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=75000001 sha256=f3ab425a3900999d161b86c6f51a56dbe12a669fc2d2cecfd1d2b6caee5cde5c
key=75000002 sha256=2c3c31d26a0c27bd82bc51f331bac94432a64d4a4c43f93e0e2754ff0450c090
key=75000003 sha256=429ce0917ce8a8819dcf4d1b156a9eb489bbb922ed412b915c3f923e22bea6af
```

### 57. mirage_nemesis_quest_display

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| mirage_nemesis_quest_display | 18 | 13 | 3 | 1 | quest_id | 35 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 35 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_04348b969bd7d3900c0dd41b5a68b8dbc2927bf575a3fea3f3ed08c7658b31dd, v1_07caa65a27ffc65a1240fc905b5c0eace87e31975fade538bc98a206b8534796.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_04348b969bd7d3900c0dd41b5a68b8dbc2927bf575a3fea3f3ed08c7658b31dd | 18 | 13 | 3 | 1 | 35 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_07caa65a27ffc65a1240fc905b5c0eace87e31975fade538bc98a206b8534796 | 18 | 13 | 3 | 1 | 35 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 02c977750c1f2e0fc1d5622e571f99a3551ebd8a46dfd2eb3e582473dcefe6fa.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=76010001 sha256=e5dc75fc901d217f5d369d23be572bcc1dfcf586a2b54a82d2559de9c4f71e7f
key=76010002 sha256=523ce561c0f03908cbaaa8ff482a57e45a081f9bd39776c1a41f02dfa9c99f15
key=76010003 sha256=6126c7673f3bd366d36e8702ede313e1595a4deb6129a36d228faf2e8a8a661f
```

### 58. mre_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| mre_mission_data | 21 | 19 | 2 | 1 | id | 20 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 20 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_4c93f67b6611dcb45a66c3d9153f03079964bc9d892e136158d79e5978ffab39, v1_955df5a976ab73e5be119e4ed68451bc2d080bc1463a7de869a1cc15db82f753.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_4c93f67b6611dcb45a66c3d9153f03079964bc9d892e136158d79e5978ffab39 | 21 | 19 | 2 | 1 | 20 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_955df5a976ab73e5be119e4ed68451bc2d080bc1463a7de869a1cc15db82f753 | 21 | 19 | 2 | 1 | 20 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB fb5f06c1de6e0f1b9ad3904e452573cdb40b1ee66682171564ccb386adb8306f.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=20201 sha256=5ed7a22735fc25ee74489b20cc5751b915d481769d244a612cd224c1f37a7bee
key=20202 sha256=9def7ca4c5727364f7eae44f51056aa1ca2beb08624bc8b5c75aadfd67430ba1
key=20203 sha256=b00bb7caa86c17a782da4d6fca9bac09238bd3270a40e8f124a10a1defb99342
```

### 59. mre_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| mre_quest_data | 18 | 15 | 2 | 1 | quest_id | 6 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 6 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_3c548e7f3fc543ee3fb58266b3647c291098722cde2c12483ed09db0898b69d6, v1_fa7d5b93a8b4680dcf95d191694f0a9c7b993af1c5d9ac3d2c8400f690a1f9cc.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_3c548e7f3fc543ee3fb58266b3647c291098722cde2c12483ed09db0898b69d6 | 18 | 15 | 2 | 1 | 6 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_fa7d5b93a8b4680dcf95d191694f0a9c7b993af1c5d9ac3d2c8400f690a1f9cc | 18 | 15 | 2 | 1 | 6 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB abd6812d95f1ae0188efd735e3d01ba9beb426c0416d41a11f401988df06d060.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=20201001 sha256=30f3254304a8f110510ffe5b54850de47bc5f71dd4f9b4725edad27393c3e288
key=20202001 sha256=a424e5f834b3f015732b256692e20b936955c18aaf1244919e42cf2f82f1ab9b
key=20201002 sha256=b2582df02f79cebccdc30cb626a27728b91a75c002ee1ecc4f2669510b7212b7
```

### 60. prizegacha_sp_detail

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| prizegacha_sp_detail | 3 | 2 | 1 | 1 | disp_rarity | 5 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 5 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_84fe528fbd7e89234f93e5fdd3c31025d45ae29620b6e1d8324156fb860d3615, v1_dd4345a87e75bbf00c2973c61fc4552edabe19068bf5da11c7294960411ffb56.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_84fe528fbd7e89234f93e5fdd3c31025d45ae29620b6e1d8324156fb860d3615 | 3 | 2 | 1 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_dd4345a87e75bbf00c2973c61fc4552edabe19068bf5da11c7294960411ffb56 | 3 | 2 | 1 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 422b363197b85f736985c99a3fff7f2007c5857acbd7ad749044f40cfdc57f97.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=101 sha256=cec45fd5f4ceb544d1985e75cb2fd87ad7bde3df9ac06177239847672eb830e7
key=102 sha256=b52e67d1d5b4f9326105c9cb188f718bf5b3128b54523eb9add6e93719f529cb
key=103 sha256=d52a50335ddd5c5ccaf7f1bdfb1a62432dc040db23b66a75f8879e9edc0ae665
```

### 61. quest_guide_skill_description

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| quest_guide_skill_description | 4 | 3 | 1 | 1 | id | 3 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 3 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_1c1bbeb793f1facda19c8824452292c531bc7e3412b402354f2533bc14bed215, v1_b4ce267e1c67276da7eb50122e035085c31a779957266d1a54be451fade3c796.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_1c1bbeb793f1facda19c8824452292c531bc7e3412b402354f2533bc14bed215 | 4 | 3 | 1 | 1 | 3 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b4ce267e1c67276da7eb50122e035085c31a779957266d1a54be451fade3c796 | 4 | 3 | 1 | 1 | 3 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 0083487565d1d12d54cf0dc3e013048afe560b332f55914474e08206d88bbc45.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=523d1d07610f8aef863c3b4debd379f04b77346e5116493a2668185f6be10250
key=2 sha256=8fd99fdd50320e5a2a0a109fe17b65a6604cad5c48e41a59fe726497bfae61e0
key=3 sha256=9dad18d12d362d632076576486fd61d964c72618b084059a57a7406f2e0bff33
```

### 62. rarity_6_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| rarity_6_quest_data | 36 | 29 | 2 | 1 | unit_id | 72 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 72 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_36e402c4e04f8ca3fc1e4dfbfda8dd89902bbd7e4b737b5694d39cc1c807e064, v1_f2b3f06c2efd561eea20147051eb94eb405b3a365e4d4fda8c2760fbe81cf67e.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_36e402c4e04f8ca3fc1e4dfbfda8dd89902bbd7e4b737b5694d39cc1c807e064 | 36 | 29 | 2 | 1 | 72 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_f2b3f06c2efd561eea20147051eb94eb405b3a365e4d4fda8c2760fbe81cf67e | 36 | 29 | 2 | 1 | 72 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 66f4440750c3a8df3f5779e110ba6a3daca9a5d9924de85d32439cbcc005110d.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=100101 sha256=7381fef941a48503cde9e00c294cb6b4615470c4a5867c4473261d144b20f912
key=100201 sha256=5e16ab4c7c3b5067c9b15a53ed0300b743b0ca3d8cb5c8b495072ac6847f1c25
key=100301 sha256=032f242fc6c5429639fd1e56d74c12de3af7e9e29abdba9ea33e2723ac2ad724
```

### 63. secret_dungeon_emblem_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| secret_dungeon_emblem_mission | 15 | 10 | 5 | 1 | mission_id | 85 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| mission_description | 85 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_3b01b2f9f4d382b21ef238b4f1b02f6b277d60dae90e7899ecdb153ecf180e9d, v1_c4951dfa0cefb153d11964a5aefe55acdc825be1f9646d93a6a2e1552220bc65.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_3b01b2f9f4d382b21ef238b4f1b02f6b277d60dae90e7899ecdb153ecf180e9d | 15 | 10 | 5 | 1 | 85 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_c4951dfa0cefb153d11964a5aefe55acdc825be1f9646d93a6a2e1552220bc65 | 15 | 10 | 5 | 1 | 85 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source mission_description -> CDB 2c1d1e9df31fbabd98a17300ffefe03c722c65165f93b8c11143ddac7e6e5d76.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=3200101 sha256=7039c6c7c21d3f4ac872b318a1b74699fe77c7de6beb820530bb10012a10d87e
key=3200102 sha256=bfbf7d9176ddfab2efcfd2935aca01b1a1573ac8cb19a99437536069feb6018b
key=3200103 sha256=d04c17d81bbc2e1a45e51c95bb12260d81a901ec0e2c5b47c70d82f801c0f0d7
```

### 64. secret_dungeon_enemy_info

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| secret_dungeon_enemy_info | 3 | 2 | 1 | 2 | floor_num,dungeon_area_id | 85 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| enemy_name | 85 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_06357080f44d2b2220d6e1e7b0f3e1ea8ee64884ab5f53e407be33f94524019b, v1_fd86ac8e8fef3c3ed5fe14bb80ea6cdc65833b81d3d887fc1a3fa62d869d33ea.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_06357080f44d2b2220d6e1e7b0f3e1ea8ee64884ab5f53e407be33f94524019b | 3 | 2 | 1 | 2 | 85 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_fd86ac8e8fef3c3ed5fe14bb80ea6cdc65833b81d3d887fc1a3fa62d869d33ea | 3 | 2 | 1 | 2 | 85 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source enemy_name -> CDB 8ef410c9dbb9968a7137b1212c8b0109113be5e2de8c61f6e492f3803b6ed52d.
Flags: candidate spec optional=True, composite primary key.

Verified SHA-256 anchor block (no source text):
```text
key=6,32001 sha256=5dbe75c2e5f72687997cc5a799e7320debdd16fb80e1349276335386c2605d94
key=6,32003 sha256=cda5d985a2028252b30d12cf86ae4948b7de8502d0aeb2eb526464d6e87a0007
key=6,32004 sha256=8628b938f832380d78b7a600e89c9f7ed3881b02702160fc25219d691a230104
```

### 65. seven_common_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| seven_common_mission_data | 22 | 20 | 2 | 2 | mission_group_id,mission_id | 290 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 290 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_528d4d3183a4e492bf064d973f2809b92eab6c33a6fa28dd5645856d296b4c13, v1_897ed227f753d9e6124f58649ecded54b1d2c84d3ea511af13b66611c4c69eac.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_528d4d3183a4e492bf064d973f2809b92eab6c33a6fa28dd5645856d296b4c13 | 22 | 20 | 2 | 2 | 290 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_897ed227f753d9e6124f58649ecded54b1d2c84d3ea511af13b66611c4c69eac | 22 | 20 | 2 | 2 | 290 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 316e668857b147aa24f41aaa185ca7d1cdc32da6b1ac7ae81ae8c0fd6b020603.
Flags: candidate spec optional=True, composite primary key.

Verified SHA-256 anchor block (no source text):
```text
key=101,10101 sha256=c175ebd867b16a02435ff74ef951f53257f447abc7a80259622d41af563d4e3c
key=101,20101 sha256=fca4e9dad0182f837a1e5173776b30e17a046b5460c0a49b8ba08919b1f38224
key=101,20102 sha256=570bbd86b31bc1ec5a232ce1ac8f9059e9720f87bb2d7f1d32ab81112cb27ba7
```

### 66. seven_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| seven_quest_data | 35 | 31 | 4 | 1 | quest_id | 312 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 312 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_840b143e3c768351bee4eff8622bd4b07a91777c46dd673f8ea88a82bc0dc489, v1_85e858a527808de8e9a7d9aa2e7eef89e84d5c60201cc001e9042d77240a52a6.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_840b143e3c768351bee4eff8622bd4b07a91777c46dd673f8ea88a82bc0dc489 | 35 | 31 | 4 | 1 | 312 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_85e858a527808de8e9a7d9aa2e7eef89e84d5c60201cc001e9042d77240a52a6 | 35 | 31 | 4 | 1 | 312 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB d1d4675d405944759db18853ee230aca0110af46b6a0872757bac2f01cafaa37.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10201001 sha256=3929d26986b4d125b5f852e81f3adc61fe80b331f9a4eb7bd405cbec1faa0f53
key=10201002 sha256=1d028cd8da30155c8ba2d1abe2ea8d46d5a61f1e0bed56aa31623faa508c1b99
key=10201003 sha256=c143ccdd04aac145a9182c9ebdba4304d3fcb09361ccfbd32875eeaa4054ab7c
```

### 67. seven_unique_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| seven_unique_mission_data | 22 | 20 | 2 | 1 | mission_id | 24 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 24 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_75ea0df83437c49017ae2dbd5a463d4d5332136ec97ebfdbab8e33b4e90383f5, v1_ac82a8d148240f8ec7941f868a610dca90f3b8c733d7aaf165455f37a6ef79bf.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_75ea0df83437c49017ae2dbd5a463d4d5332136ec97ebfdbab8e33b4e90383f5 | 22 | 20 | 2 | 1 | 24 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_ac82a8d148240f8ec7941f868a610dca90f3b8c733d7aaf165455f37a6ef79bf | 22 | 20 | 2 | 1 | 24 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB e572228ad9ab27b3c5a23fbd0c8791934cd04ba5f379d249d1bbb67fd627cb9c.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=102011 sha256=e9bc7413d364bb1c1fab338c5358a16e41fc54da3205c24cfe627155ebcd5628
key=102012 sha256=cce8dcd9bd2613c61ec9389ad4df423af42934661ca10134da3fe88d49f4cf2b
key=102021 sha256=e740c4ce651d23cb8ad3a48e09cf25d2c909ae72e258db9bab60e8069a05974d
```

### 68. shiori_quest

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| shiori_quest | 44 | 34 | 7 | 1 | quest_id | 1590 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 1590 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_ab42ab4741e099935ec003d1f75ebc692659cc2fefe26f5ae3f3760eeb8e7a34, v1_f8f1578a8bd79010c5bba410a96c880c6aff706afcae59b516dcff0197b184f3.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_ab42ab4741e099935ec003d1f75ebc692659cc2fefe26f5ae3f3760eeb8e7a34 | 44 | 34 | 7 | 1 | 1590 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_f8f1578a8bd79010c5bba410a96c880c6aff706afcae59b516dcff0197b184f3 | 44 | 34 | 7 | 1 | 1590 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 5267df85ab744fab3a2adbba5c587b50f0e76c9f363534240bff9815bc355292.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=20001101 sha256=4fa6fac407358031b612f12a3f41faa8eb3a82c80125012c3ced769b62c60b65
key=20001102 sha256=758ba90e86f8af7364144a010e8ec43f3f676d9ff3d20971aa545d32835a5059
key=20001103 sha256=faad46cbd95c897b5e9a867c5cd812d02c6ab6ed08ac9356a5246d45c1083d41
```

### 69. shiori_quest_area

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| shiori_quest_area | 14 | 9 | 5 | 1 | area_id | 206 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| area_name | 206 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_719c64c1223cca403adc733dc633237df7fe26f4848295504990f657fefb3e56, v1_88a080e1bd06a6ea4c11f863b35c34f4842f5017c06c95461a55998ab41de0d1.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_719c64c1223cca403adc733dc633237df7fe26f4848295504990f657fefb3e56 | 14 | 9 | 5 | 1 | 206 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_88a080e1bd06a6ea4c11f863b35c34f4842f5017c06c95461a55998ab41de0d1 | 14 | 9 | 5 | 1 | 206 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source area_name -> CDB a43e38f44f45ba52435357e12803a92598d36d1cab5c702aa265d768ab9117c4.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=20001101 sha256=02fd79955894cb0a0e00b0157430b5a26dcf281d1c9366a74a8428240709dc20
key=20002101 sha256=d1083e7bbd66e5ce26d7b0e392d3d7c29cc593a30fe52fef71cb3b8d3b0d5ffb
key=20003101 sha256=423b234acbc7c835dfa670e282bb12154872ca0bfaef218c04efd22ce060a817
```

### 70. shiori_stationary_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| shiori_stationary_mission_data | 14 | 11 | 3 | 1 | stationary_mission_id | 1928 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 1928 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_42710e8ff694b76eead1a045ca500e46fbfba71918b06b7e9537a70d4c082e72, v1_6caeba2201d687dac2df27431c0378cc8467a8ae041bb83d6a49b34f4848d5c8.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_42710e8ff694b76eead1a045ca500e46fbfba71918b06b7e9537a70d4c082e72 | 14 | 11 | 3 | 1 | 1928 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_6caeba2201d687dac2df27431c0378cc8467a8ae041bb83d6a49b34f4848d5c8 | 14 | 11 | 3 | 1 | 1928 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 6dc663bd5ecbcb90468464f27b5482f06351582be1b770c1682dba79ff7cc25a.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=72001001 sha256=738d55c3d264e239a267f1e4783aa9dd76ff5042322ee9b3da9051ab73571cf3
key=72001002 sha256=d99a4668b6a4946b2283680fef8dd7ed74affa35694c5459c826085b65f00306
key=72001003 sha256=20d2e807276454734e969ad3a2ac057a33428e00a871facb8f5493c08c54083c
```

### 71. shop_item_description

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| shop_item_description | 3 | 1 | 2 | 1 | id | 2 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 2 |
| title | 2 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_0773fb2b88782206eef7195d59d3350fbe0a1c00605a8b7564519db808571915, v1_1da5a4a1b86045736f74347fb7550e46858307ff91d8069134b76943f1f6c572.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_0773fb2b88782206eef7195d59d3350fbe0a1c00605a8b7564519db808571915 | 3 | 1 | 2 | 1 | 2 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_1da5a4a1b86045736f74347fb7550e46858307ff91d8069134b76943f1f6c572 | 3 | 1 | 2 | 1 | 2 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB f75514b6b57042372ac1132784663d412efbff80de8382195e6accfd206573ec.
Flags: candidate spec optional=True, selected anchor rows < 3, source rows < 3.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=ae27eca0b1cf251fe50478697b6c98166a45a3f21e15df653415b6b2ecac7916
key=2 sha256=123def3d042f8c2f5ac0bb28823aa70bb595ef471c4e396dc842a7d344726b84
```

### 72. sre_mission_category_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| sre_mission_category_data | 2 | 1 | 1 | 1 | category_id | 4 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 4 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_762c4051bb0addc80640fd2a578fae2962462b5da92f82ecf0f1b7a4b3208981, v1_81783d743f0b8b718d2ffa14aed90dce26b9adeb4a07ee6a19fe8a88aaf935ca.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_762c4051bb0addc80640fd2a578fae2962462b5da92f82ecf0f1b7a4b3208981 | 2 | 1 | 1 | 1 | 4 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_81783d743f0b8b718d2ffa14aed90dce26b9adeb4a07ee6a19fe8a88aaf935ca | 2 | 1 | 1 | 1 | 4 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB d11d195ffe77dcc6b2fb334594b812f6a5a65c042829ec9b1a0886975cfd21f0.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1000 sha256=3eb3890f260f44d7d0550d28e2055f583df22c874e3a4f5b3ca7dd00b3cb09a1
key=1001 sha256=56b72d0b248164af259de9c04a31157b2bfb8ce23af24009bc6aa609a8bc6373
key=1002 sha256=d0dc87a57e80f1bac3f0c9ca8ab49157c83b94f8d21e2b3f3a367d51eabea9f9
```

### 73. sre_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| sre_mission_data | 12 | 8 | 4 | 1 | sre_mission_id | 87 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 87 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_d93d0d7ca06d0b63af1a9bcf88d5623ac3cda740adb8d71b597e68c6c7b26102, v1_e9204a7a2d31eb6e414bd31eda2d5f6470e21cd05b3d6b33d0135ed2ba8609d7.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_d93d0d7ca06d0b63af1a9bcf88d5623ac3cda740adb8d71b597e68c6c7b26102 | 12 | 8 | 4 | 1 | 87 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_e9204a7a2d31eb6e414bd31eda2d5f6470e21cd05b3d6b33d0135ed2ba8609d7 | 12 | 8 | 4 | 1 | 87 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB b3e5c083e2aa2c47448bfbf45a2de54d2e6849b87db1486f7082ea673599cff8.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=31000101 sha256=c3b8c0675ef66ecd489d62a15919ceb136f4be548b326ab8b1d397174f06c9ef
key=31000102 sha256=f9fd3c5af3aa2eaab374661ac70cb27692064a8fd50f4cfc8c8003236e91df3a
key=31000103 sha256=f170e6d56fa17500d3730155f5bb691747196650d2f96afd47dd5f24e5e49f2a
```

### 74. stationary_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| stationary_mission_data | 24 | 21 | 3 | 1 | stationary_mission_id | 2291 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 2291 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_1c8523e01e879d4d1c9ace5a35b5c16bc2b64b780116298a01931c88bfd346aa, v1_a4c3008846b5832191d7d14a995964c6f72ff2144368071184f404b69e7a575e.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_1c8523e01e879d4d1c9ace5a35b5c16bc2b64b780116298a01931c88bfd346aa | 24 | 21 | 3 | 1 | 2291 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_a4c3008846b5832191d7d14a995964c6f72ff2144368071184f404b69e7a575e | 24 | 21 | 3 | 1 | 2291 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 57f911b49e7ebe40f97b85b7ce2e465428edb611e97db805600dab637202f766.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=21001001 sha256=796a46ffdc129de500d6026a9eef69d7a53b622fe4b0cb21250fa7fc1672fd88
key=21001002 sha256=32a36bafb980b1cc83b941d871abc3530ac18d40d0335fb6d5d981df60035fe4
key=21001003 sha256=b0453a0c5fb06a58b17c81ecc4712aa427ad7e4f3cf3d0e4d1707b950671ee18
```

### 75. talent

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| talent | 3 | 1 | 2 | 1 | talent_id | 5 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| talent_name | 5 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_1a6f4b5bbd35e1f683ea0fea643a8bd85b5952dc60bb8f22d021751bed24cb9a, v1_9ad2231dade58083f502bc8dec1f452c2ec18b60e51408c3062ea5f49170aaa7.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_1a6f4b5bbd35e1f683ea0fea643a8bd85b5952dc60bb8f22d021751bed24cb9a | 3 | 1 | 2 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_9ad2231dade58083f502bc8dec1f452c2ec18b60e51408c3062ea5f49170aaa7 | 3 | 1 | 2 | 1 | 5 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source talent_name -> CDB 6928bdf26fd565bc170b3248fced8850190ff54a1781590b18c864dfdac183f0.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=da707ccb1e51cd70a3339e275312c4ac4f669dcda7004849ed1c9eef2736942a
key=2 sha256=caff172e62b9f323dadce668b919f835b1898341787cd6afe69a610a1aec7ebc
key=3 sha256=687e6533e74478a71ed6193668f6a41e8425bbd3f9ab76c5a7fa8a673e0934ce
```

### 76. talent_quest_area_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| talent_quest_area_data | 6 | 2 | 4 | 1 | area_id | 5 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| area_display_name | 5 |
| area_name | 5 |

CDB resolution: ambiguous; resolver reason ambiguous_mapping; Ambiguous primary text match in v1_251717d0b1f17cbd62f9f1fd907ae28b7e1f030e2273d2ea99eb1972c8709baf for talent_quest_area_data.area_display_name: 2 columns matched; Ambiguous primary text match in v1_c825eca506f501b32f67dde65321232f15d86569113805605fd7c206806b83e2 for talent_quest_area_data.area_display_name: 2 columns matched.
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| v1_251717d0b1f17cbd62f9f1fd907ae28b7e1f030e2273d2ea99eb1972c8709baf | 6 | 2 | 4 | 1 | 5 |
| v1_c825eca506f501b32f67dde65321232f15d86569113805605fd7c206806b83e2 | 6 | 2 | 4 | 1 | 5 |
Flags: candidate spec optional=True, unresolved in 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=81001 sha256=61421eeab6b1053329de9e7e4284f9df3de56f057e006077e2f0249fe3a5ad55
key=82001 sha256=879469e6a73217a642fde1ff7e482e90f835f1d6a8dcea35af42f3fdce4a855e
key=83001 sha256=370943fd6515508b94639bba76b2a4d11208f439dde246b8f5fb51f1f9952173
```

### 77. talent_quest_battle_effect

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| talent_quest_battle_effect | 5 | 2 | 3 | 1 | id | 3487 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 3487 |
| effect_name | 3487 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_f7d698f40950b92582100e2a09dfe560911f41258b3c0e29d2baded45b4d4450, v1_ffab56bb59400af41ebd0fd402a821d6158e052fef66ca9d1152977eadd3d808.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_f7d698f40950b92582100e2a09dfe560911f41258b3c0e29d2baded45b4d4450 | 5 | 2 | 3 | 1 | 3487 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_ffab56bb59400af41ebd0fd402a821d6158e052fef66ca9d1152977eadd3d808 | 5 | 2 | 3 | 1 | 3487 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB a4f9bd9ad1eb240656668ec05d7c46be422da1ac387d2776bf7fd836341a200e.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=100100101 sha256=78b774944dbf0b7f1731f571abbd38e0b70d49cdf1eb139726f03cb072031dc4
key=100100102 sha256=8f48debc61b0f4eba659e3e978345a27658cdad0b2994941edc329d1debb3a01
key=100100103 sha256=d0aacd2e902ba1023ab0b689c17b33806fdcf69841d95e824b860d5c922373ae
```

### 78. talent_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| talent_quest_data | 26 | 23 | 3 | 1 | quest_id | 500 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 500 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_a53e2ebca900146362d03c63acecee5a853489c9f26a275174857525e6c34902, v1_b7aeb46a704c017ee826dcb698c780b2fd82807c7cb2b22d52dafcd443314d21.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_a53e2ebca900146362d03c63acecee5a853489c9f26a275174857525e6c34902 | 26 | 23 | 3 | 1 | 500 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_b7aeb46a704c017ee826dcb698c780b2fd82807c7cb2b22d52dafcd443314d21 | 26 | 23 | 3 | 1 | 500 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 655cfd9eedc72f694dbf288d8f78adf121896f759fb0347a3d5d3af8dafd3eff.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=81001001 sha256=3764d1867073db4f9f40727dae775b548e73d5c73e0ab76ee1a5727a733ea1ca
key=81001002 sha256=2f1aa07b9510b81460aa0f08d712f6641e3d386f849e90a4d07de74c80f5f207
key=81001003 sha256=ccf3314bf4848cf88d0c22a341f0a0a26a88bc18a729d8c9c18c071e90dc8c55
```

### 79. talent_quest_enemy_parameter

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| talent_quest_enemy_parameter | 44 | 43 | 1 | 1 | enemy_id | 2568 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 2568 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_9223737290828e1e9cc5ecec014ebdb412622ad2014561ec6d74c0d5c9e067c1, v1_9c8143e8df032e0aaec4dcc7d193cc3037c81ff33fe3e1715edbe28ad11f281f.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_9223737290828e1e9cc5ecec014ebdb412622ad2014561ec6d74c0d5c9e067c1 | 44 | 43 | 1 | 1 | 2568 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_9c8143e8df032e0aaec4dcc7d193cc3037c81ff33fe3e1715edbe28ad11f281f | 44 | 43 | 1 | 1 | 2568 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 75e36437fa596d4d4e3c43ab3930f5658580fb559c2e3cc5512827acebf07ca8.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=810100100 sha256=d6859c96c3589aadbbb67c3730ac9f52d62d4f4ce5b1f56c3d295200200625d3
key=810100101 sha256=9191b50249a24d57d73455456f6287b3e0e9c5fe92cadee464b16ef39a40c7e5
key=810100102 sha256=88281ac38a6c986c77ad9fb31860854fcb39c87439af563667dbd9bdbfaad683
```

### 80. talent_skill_title

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| talent_skill_title | 2 | 1 | 1 | 1 | title_id | 22 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| title_text | 22 |

CDB resolution: ambiguous; resolver reason ambiguous_mapping; Matched 4 twin tables for talent_skill_title (v1_79b39412183687fab9e4aa346762a7e43f9d384ab3e162be047419b459eb6c78, v1_8cd18bf8508d3a408b398a4cdcade20f1ecccfbcc7bf1fbde5c5acfe04d7eee9, v1_b785c76a76c314b94073c52e4c5fe9aacbc4704fab7d251150e36d26f3e220d9, v1_dfafc88eec290ebd5f6b49dbe9f713efb8f0b7e5f33b076bb5e441471e0f497a).
| CDB v1 candidate | col_count | int_cols | text_cols | pk_arity | row_count |
| --- | ---: | ---: | ---: | ---: | ---: |
| v1_79b39412183687fab9e4aa346762a7e43f9d384ab3e162be047419b459eb6c78 | 2 | 1 | 1 | 1 | 25 |
| v1_8cd18bf8508d3a408b398a4cdcade20f1ecccfbcc7bf1fbde5c5acfe04d7eee9 | 2 | 1 | 1 | 1 | 22 |
| v1_b785c76a76c314b94073c52e4c5fe9aacbc4704fab7d251150e36d26f3e220d9 | 2 | 1 | 1 | 1 | 25 |
| v1_dfafc88eec290ebd5f6b49dbe9f713efb8f0b7e5f33b076bb5e441471e0f497a | 2 | 1 | 1 | 1 | 22 |
Flags: candidate spec optional=True, unresolved in 0003.cdb.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=f3e5be3dadf72d59b5bbb4f92bc67b5416034c748aac15f30142daa65eed6f59
key=2 sha256=6aaff5eff39ec906ebe7045f9786d5efbf43f303c5159ed567ac158e9cbc1387
key=3 sha256=b3f5e7ee91ff154e5354af69f90615fc91028850b32f2934cdf5e37d7d6b29cb
```

### 81. tdf_battle_effect

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| tdf_battle_effect | 5 | 2 | 3 | 1 | id | 614 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 614 |
| effect_name | 614 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_4de6e023526e890ea09658518fb5477011a11ead998a53180f8a2055abf1271b, v1_871d078ff99190aa20fe0e22f508e45f3b28c8f1a8a198eedd86eea968c0b1f2.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_4de6e023526e890ea09658518fb5477011a11ead998a53180f8a2055abf1271b | 5 | 2 | 3 | 1 | 614 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_871d078ff99190aa20fe0e22f508e45f3b28c8f1a8a198eedd86eea968c0b1f2 | 5 | 2 | 3 | 1 | 614 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB 382a63ba7b0ef54936146b3950f10b8da12644c6e1e1b9aa2bb2203c85a21426.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=4e09d25d7aaf04b86b38c5d24875dbca6c5f8009f278a82d065eac40d9355f7e
key=2 sha256=9f7041b329f1d21d4f8d7e38e3dabdd03f66a6faaa115e0103a7f2f4c1b9f114
key=3 sha256=407543061730e32f9b94d3b9d7d0088a25acb5adf8bd2f856f2b913fea8f89bb
```

### 82. ticket_gacha_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| ticket_gacha_data | 12 | 6 | 6 | 1 | gacha_id | 32 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| gacha_name | 32 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_75063608f2ec64149c62badee0390c4a47a6dac9eadce0945b61494a27d70771, v1_9271c1d669f9c76271277137600a238254ff4411aba0bc8a2bc08f8b9a8dd5d2.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_75063608f2ec64149c62badee0390c4a47a6dac9eadce0945b61494a27d70771 | 12 | 6 | 6 | 1 | 32 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_9271c1d669f9c76271277137600a238254ff4411aba0bc8a2bc08f8b9a8dd5d2 | 12 | 6 | 6 | 1 | 32 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source gacha_name -> CDB 6c93fe7b540f0bd7dee61bfde7fab0e4c7adf1fb37a45410fdef29878f692bfe.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=80001 sha256=1768abfd86e14eb95d2e9f863f4153c9296faf49bfeb1a3c1e1170803f75a33b
key=80002 sha256=4676e71654b5954a69cf375a7c25b0027fa3f76061800e654b503f581d50993d
key=80003 sha256=2fd2e9e23cc1b397dbb5d541bd4d5b50a45b919144c874a88fa9fe5b8e50b37f
```

### 83. tower_enemy_parameter

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| tower_enemy_parameter | 42 | 41 | 1 | 1 | enemy_id | 4717 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 4717 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_9bff0d295afd3e3e732a53af8c403201f5846f1484c467ea002fd2d9f6dee369, v1_d914ebb694948207b7012d975119c9d090877218d0a70763ce93cd598831f567.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_9bff0d295afd3e3e732a53af8c403201f5846f1484c467ea002fd2d9f6dee369 | 42 | 41 | 1 | 1 | 4717 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_d914ebb694948207b7012d975119c9d090877218d0a70763ce93cd598831f567 | 42 | 41 | 1 | 1 | 4717 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB 81f611724858095177212b6e64905d9cda71f3962d78a1b89109e03d546c8c27.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=710000101 sha256=299305e392bdfcdb596f863a53f456738c7909c627b2dde75e8f1bf4a9921c27
key=710000102 sha256=2ca73317a0243613aa216b63b2ec9d098d0eed0f0b214fbfa7c787c9cfa2fa71
key=710000103 sha256=fe62ee7cf74e4f0422e68a6b4f769cf688c6c1b134bb0a5e5119809bd0eebacb
```

### 84. training_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| training_quest_data | 38 | 29 | 9 | 1 | quest_id | 40 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 40 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_02c612618ac29c0f5bcb20bae6ca41d8f657d3f30ae04b34383bcf755608d87a, v1_782e5e691829cf49d5aee56b6f898d17f5730c91a227fd51f52a2c6b7bffc5f2.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_02c612618ac29c0f5bcb20bae6ca41d8f657d3f30ae04b34383bcf755608d87a | 38 | 29 | 9 | 1 | 40 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_782e5e691829cf49d5aee56b6f898d17f5730c91a227fd51f52a2c6b7bffc5f2 | 38 | 29 | 9 | 1 | 40 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 0901913ab715b9d55d5cff39ef7e38bd1dfd3e46d216ee7d559eaf9730c47983.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=21001001 sha256=2511ae202313d31540393c64d3330b635caf9adc3962702d4234ddbf828d789b
key=21001002 sha256=2ae49d1dd026f4f4d38fbd037b9d5934b4b50a5ac38d3409a144df29df668987
key=21001003 sha256=7ad790c568be4d911e0f5e8c60a075a7f24fa03f7f6e10aa20971eb55dfc0987
```

### 85. travel_quest_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| travel_quest_data | 17 | 16 | 1 | 1 | travel_quest_id | 14 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| travel_quest_name | 14 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_6962c4441f0c3abb4cba091e9252e83e3ccd2255246a3feaacc334c39dd8198e, v1_88650c6faa0cac8c613a6e5e8ddc239c604633503ec83418ca61ae74291af450.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_6962c4441f0c3abb4cba091e9252e83e3ccd2255246a3feaacc334c39dd8198e | 17 | 16 | 1 | 1 | 14 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_88650c6faa0cac8c613a6e5e8ddc239c604633503ec83418ca61ae74291af450 | 17 | 16 | 1 | 1 | 14 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source travel_quest_name -> CDB 5e36d1557f3d47e84f763f64bdfc55988d93cc3e25c81ec384bc372b70fadbb3.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=11001001 sha256=1d293dce08a291dfa9876c648feeb9e76c6393d12b717363118614671ceb004f
key=11001002 sha256=afb5f52ebd6e2a880f2b9317040593d92226aad35f260aa1653729b405051758
key=11001003 sha256=1fb94ef4596a2d8d6b519f22cb6b58c9db1f59cd745f3443d7b3ab83c76cad53
```

### 86. trial_battle_mission_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| trial_battle_mission_data | 8 | 7 | 1 | 1 | trial_mission_id | 25 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 25 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_2fd722cdf0ef6bba6daea1bcaea27a8a3d1973ea56e298abe96c5d4e291c2323, v1_8b7591901bdb19433b679fb39347480ba6b0f960d9b3c8d23ecccdbbbf1182c7.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_2fd722cdf0ef6bba6daea1bcaea27a8a3d1973ea56e298abe96c5d4e291c2323 | 8 | 7 | 1 | 1 | 25 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_8b7591901bdb19433b679fb39347480ba6b0f960d9b3c8d23ecccdbbbf1182c7 | 8 | 7 | 1 | 1 | 25 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB fbdf0aa783664325e7b05238618b8c92ce9c8a9b0edb190dc96368254f3e1705.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=110001 sha256=2f2fff5b69f736cd19d24135ef7f1ea60880dbcaca2740609af8cf46ba6f2dbf
key=110002 sha256=6f5ef51c3eb1fe47d9159335159343b8eaef3ad049d5f3abc601627636f9e5fa
key=110003 sha256=5cdb24aae2d442836b050e74e3a96ad44bbca245e8d47f12c9036e37b52b348b
```

### 87. uek_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| uek_mission | 27 | 26 | 1 | 1 | mission_id | 16 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 16 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_05cbae08bba07a62cbaee50186f091cf01b88b5b43e9a3f4a2d2e3a230bb4a60, v1_2ca2273cd5bd7927199be9ba8b9e5152b57fee92da9adfa8620a890fffe88b2f.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_05cbae08bba07a62cbaee50186f091cf01b88b5b43e9a3f4a2d2e3a230bb4a60 | 27 | 26 | 1 | 1 | 16 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_2ca2273cd5bd7927199be9ba8b9e5152b57fee92da9adfa8620a890fffe88b2f | 27 | 26 | 1 | 1 | 16 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB cbd79100c7c3853c0abf5956f4cbd21fbcb77f032dc2272c2afc87cae7afb3c2.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=10001 sha256=de10b8f4b6f4cea9b6850ee0c9a9833b5222c6f21f759f7cb5b9fd7efb673d05
key=10002 sha256=a2d19a0858b59b038a7ae23ef528d80e19613e0f5e146931e3aebaa0397f5639
key=10003 sha256=2060bee489213bf808a3422b0663b17f4c4fc5535e2240327ccd4c217f8cd1e4
```

### 88. unit_role_mastery_slot_data

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| unit_role_mastery_slot_data | 4 | 3 | 1 | 2 | slot_level,mastery_id | 320 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| name | 320 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_964923781c4da6ea89f91ab2dc20e3dcfab71eaa4e2793da43db65e2a5b9eea8, v1_9e35e6e756c299a7a68f8b4b69684489c551f47bc725da63c7feb36e3ceb8e21.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_964923781c4da6ea89f91ab2dc20e3dcfab71eaa4e2793da43db65e2a5b9eea8 | 4 | 3 | 1 | 2 | 320 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_9e35e6e756c299a7a68f8b4b69684489c551f47bc725da63c7feb36e3ceb8e21 | 4 | 3 | 1 | 2 | 320 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source name -> CDB c877d203d1edd00314b4764773459bcb6f2443cfca1691fa293d77464d9aacc5.
Flags: candidate spec optional=True, composite primary key.

Verified SHA-256 anchor block (no source text):
```text
key=1,10101 sha256=4b6f407cf34512f2f79cdc8239f48929af37696295c913c7af997d9a8aa7e0a0
key=1,10102 sha256=9cff764e373ce61694e8913c2d72a7f608a6cf4f4ef2f963aa58af6e1604b342
key=1,10103 sha256=686e8108dcbc2e67926a4035cc2618fd22222d9dd37ee4a634ecbbfaf8a9f979
```

### 89. unit_role_type

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| unit_role_type | 2 | 1 | 1 | 1 | unit_role_id | 8 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| unit_role_name | 8 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_148cc6c9f1fcc53aa4b4a17af04e29dcc7e9df88aa2360931dff703235405d33, v1_fbca5c03acf95d6ae3719e6bdf455a3e9f08f78ec4e1acab3125ee07caf03902.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_148cc6c9f1fcc53aa4b4a17af04e29dcc7e9df88aa2360931dff703235405d33 | 2 | 1 | 1 | 1 | 8 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_fbca5c03acf95d6ae3719e6bdf455a3e9f08f78ec4e1acab3125ee07caf03902 | 2 | 1 | 1 | 1 | 8 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source unit_role_name -> CDB c8342c101a1fcc70cc15d05c2911559a2eb96a9bbeb726bb945995252a26e484.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=1 sha256=b3412342cc4ca1f4162211da68840011de4e4b3920b64d1bd530ff0ed74bc57a
key=2 sha256=7eb5e7c52aca7cbce2bc3380b2c64fb662ecdcea374108f3988d6352b75a5a0a
key=3 sha256=91bcda1107dbd8bd2b52a176b83de232402d0bd69249a6c9a91cbfec80a966c5
```

### 90. zodiac_mission

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| zodiac_mission | 11 | 8 | 3 | 1 | mission_id | 71 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 71 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_f450c3a50ccde13aba06ffedadd6414727230dc54c9a6fab47711ee247be939e, v1_f56c55b20cd3daafe761df4302a6af66e251bab5e3b4d78eda00f17a0be62a77.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_f450c3a50ccde13aba06ffedadd6414727230dc54c9a6fab47711ee247be939e | 11 | 8 | 3 | 1 | 71 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_f56c55b20cd3daafe761df4302a6af66e251bab5e3b4d78eda00f17a0be62a77 | 11 | 8 | 3 | 1 | 71 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB a1ac4f8e8e36e86cfd04075a61cc21fb52bea5a41136a0a99008557409520700.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=400110011 sha256=b195bf9fea4231485c5f4176c577c5377ee39c0f7bf148e050e1ea0823ac7277
key=400110021 sha256=43eb7f59afecc68eeb9b807a61513b0e2fee10305b73a1d9a49cb6c39a52b9a8
key=400110031 sha256=26de671b7165d0a477b0db41f46d1f29550f40ad72234d0e6345e6d07e51c86b
```

### 91. zodiac_quest

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| zodiac_quest | 34 | 28 | 5 | 1 | quest_id | 24 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| quest_name | 6 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_39b3e51f5b31d6aa370a5acd211b5378b74451b58d4dc3f6c1d1fddb9f1ba336, v1_54cc2d2b562b433191d28dfc9e97bc080b12a8e692ce1365bbc8f650fe5776ad.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_39b3e51f5b31d6aa370a5acd211b5378b74451b58d4dc3f6c1d1fddb9f1ba336 | 34 | 28 | 5 | 1 | 24 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_54cc2d2b562b433191d28dfc9e97bc080b12a8e692ce1365bbc8f650fe5776ad | 34 | 28 | 5 | 1 | 24 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source quest_name -> CDB 6b9968ff9c52cbb5cc6bbbda8c6bc2047ea7a7b119afc07081e70b6477aec005.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=14011201 sha256=46d77dd08337cc232d997b7758e26b434785d3971574bc2653e8e83a2147bb27
key=14012201 sha256=5a9177523197ef0b9531425ef71e59e4b38c595749355c21de0305f0ff44d075
key=14013201 sha256=812e72c161ea7a06630df20642dd16651c9ccb1714e454e658a4e630e5016c43
```

### 92. zodiac_quest_battle_effect

| Source schema | Column count | INTEGER count | TEXT count | PK arity | Ordered PK columns | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| zodiac_quest_battle_effect | 5 | 2 | 3 | 1 | id | 121 |

| JP-bearing TEXT column | Non-empty JP rows |
| --- | ---: |
| description | 121 |
| effect_name | 121 |

CDB resolution: resolved uniquely; zero ambiguity and zero divergent-twin warnings; candidate spec optional=True; twin_count=2; row_counts_consistent=true; content_consistent=true; matched tables: v1_32476894f60841095f581bb408c937e1a782873515bc65cf4bec5e5beaf487c7, v1_680fcd4f276ff8ac77589d1749552ced1ce38b521d02430d35048cea25c108c5.

| CDB v1 table | col_count | int_cols | text_cols | pk_arity | row_count | Row-count match | Schema delta vs source |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| v1_32476894f60841095f581bb408c937e1a782873515bc65cf4bec5e5beaf487c7 | 5 | 2 | 3 | 1 | 121 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
| v1_680fcd4f276ff8ac77589d1749552ced1ce38b521d02430d35048cea25c108c5 | 5 | 2 | 3 | 1 | 121 | yes | columns +0; INTEGER +0; TEXT +0; PK arity +0 |
Primary text anchor column mapping: source description -> CDB e22436ad373e08caf7e5504b3a0fd6a2742f63b262346ee7912d128074e5df86.
Flags: candidate spec optional=True.

Verified SHA-256 anchor block (no source text):
```text
key=140111011 sha256=98e02c347eaa08fe5202702b76fabe4390b01db13cbb72ff63c9618d32053067
key=140111012 sha256=daac87b01d688b016e3cb301d737a3eabdd2d29b195f7f57a4378ca9a4692e44
key=140111013 sha256=5305efecdb0bfda18a6e5163712994a8fd89a6b75ffcd5892c9c0c34666331e2
```

## Other uncovered non-Story JP text tables (ranked)

Rows are ranked by unique source rows containing at least one eligible user-facing JP field. Field summaries show non-empty JP row counts by column.

| Rank | Table | JP rows | User-facing JP fields (counts) |
| --- | --- | --- | --- |
| 1 | enemy_parameter | 25576 | name:18761, name_jp:25576 |
| 2 | skip_monster_data | 7094 | quest_name:7094 |
| 3 | event_navi_comment | 6313 | character_name:6313, description:1919 |
| 4 | album_production_list | 3208 | title:3208 |
| 5 | album_voice_list | 3182 | title:3182 |
| 6 | notif_data | 2842 | comment:2842 |
| 7 | labyrinth_enemy_parameter | 2385 | name:2385 |
| 8 | asm_data | 2049 | detail:2049 |
| 9 | bsm_parts_bonus | 1547 | description:1547 |
| 10 | enemy_m_parts | 1267 | name:1267 |
| 11 | taq_data | 1229 | assist_detail:1175, detail:1229, detail_2:1101, word:1174 |
| 12 | hatsune_description | 1056 | description:1056 |
| 13 | asm_4_choice_data | 851 | choice_1:851, choice_2:849, choice_3:849, choice_4:850 |
| 14 | equipment_enhance_rate | 756 | description:756, equipment_name:756 |
| 15 | srt_panel | 753 | detail_text:753 |
| 16 | seven_enemy_parameter | 685 | name:685 |
| 17 | login_bonus_message_data | 624 | character_name:469, message:623 |
| 18 | hunt_battle_effect | 596 | description:596, effect_name:596 |
| 19 | hatsune_boss | 528 | quest_name:528 |
| 20 | asm_reaction_data | 523 | message:523 |
| 21 | music_content | 523 | detail:523, name:471 |
| 22 | music_list | 523 | list_name:471 |
| 23 | seven_boss_extra_effect | 482 | detail:482 |
| 24 | sre_announce_data | 409 | character_name:409, comment:409 |
| 25 | dear_reward | 400 | mission_detail:400 |
| 26 | hatsune_boss_extra_effect | 389 | detail:389 |
| 27 | sre_battle_bonus | 382 | description:382, title:382 |
| 28 | odds_name_data | 365 | description:33, name:365 |
| 29 | unit_background | 356 | bg_name:356, unit_name:356 |
| 30 | unlock_unit_condition | 356 | unit_name:356 |
| 31 | hatsune_daily_mission_data | 345 | description:345 |
| 32 | actual_unit_background | 340 | unit_name:39, unit_name_jp:340 |
| 33 | mirage_battle_effect | 332 | description:332, effect_name:332 |
| 34 | invasion_enemy_parameter | 293 | name:293 |
| 35 | hunt_enemy_parameter | 264 | name:264 |
| 36 | shiori_boss | 249 | quest_name:249 |
| 37 | asm_many_answers_data | 234 | choice_1:233, choice_2:233, choice_3:232, choice_4:231 |
| 38 | birthday_login_bonus_data | 210 | name:210 |
| 39 | unique_equipment_enhance_rate | 150 | description:150, equipment_name:150 |
| 40 | sre_enemy_parameter | 139 | name:139 |
| 41 | sjr_name_former | 131 | name:131 |
| 42 | bsm_parts | 129 | name:129 |
| 43 | legion_battle_bonus | 124 | description:124, title:124 |
| 44 | obtent_object_list | 121 | object_caption:10, object_name:121 |
| 45 | mirage_enemy_parameter | 119 | name:119 |
| 46 | labyrinth_relic | 109 | description:109, effect_description:105, name:109 |
| 47 | navi_comment | 107 | character_name:107, description:102 |
| 48 | zodiac_enemy_parameter | 106 | name:106 |
| 49 | hunt_challenge_data | 96 | description:96 |
| 50 | zodiac_challenge_data | 96 | description:96 |
| 51 | sjr_name_later | 95 | name:95 |
| 52 | stamp | 89 | description:89 |
| 53 | hatsune_unlock_unit_condition | 88 | description_1:88, description_2:88, top_description:88 |
| 54 | labyrinth_difficulty_effect | 88 | description:88, effect_name:88 |
| 55 | custom_mypage | 87 | still_name:87 |
| 56 | seven_navi_comment | 87 | character_name:87, description:87 |
| 57 | emblem_condition_description | 84 | condition_description:84 |
| 58 | glossary_detail | 81 | description:81, title:81 |
| 59 | labyrinth_enhance_information | 81 | description:81, title:81 |
| 60 | labyrinth_event_choice | 81 | description:81, unit_comment:81 |
| 61 | dear_chara | 80 | chara_name:80 |
| 62 | invasion_relic | 76 | description:76, effect_description:73, name:76 |
| 63 | login_bonus_data | 75 | name:75 |
| 64 | taq_necessary_word | 75 | necessary_word_1:15, necessary_word_2:15, necessary_word_3:13, necessary_word_4:15, necessary_word_5:14, unnecessary_word_1:14, unnecessary_word_2:23, unnecessary_word_3:28, unnecessary_word_4:27, unnecessary_word_5:20 |
| 65 | seven_boss_data | 72 | quest_name:72 |
| 66 | enemy_tag_setting | 71 | name:71 |
| 67 | bsm_chara | 70 | effect_description:70, effect_title:70, name:70 |
| 68 | psy_note | 66 | psy_product_name:66 |
| 69 | spskill_label_data | 65 | normal_label_text:65, sp_label_text:65 |
| 70 | cgg_goods_data | 63 | description:63, name:63 |
| 71 | content_release_data | 57 | dialog:57 |
| 72 | sfc_group_name | 52 | group_name:52 |
| 73 | bsm_solo_mode | 50 | machine_name:50 |
| 74 | serial_code_data | 49 | campaign_name:49 |
| 75 | hatsune_relay_data | 48 | sub_title:48 |
| 76 | srt_top_talk | 45 | talk_text:45 |
| 77 | shiori_description | 44 | description:44 |
| 78 | labyrinth_summon_unit | 43 | description:42, name:43 |
| 79 | character_love_rankup_text | 42 | name:42 |
| 80 | labyrinth_event | 42 | event_text:42 |
| 81 | shiori_unlock_unit_condition | 40 | description_1:40, description_2:40, top_description:40 |
| 82 | srt_action | 34 | talk_text:34 |
| 83 | pkb_navi_comment | 33 | character_name:29, description:33 |
| 84 | invasion_difficulty_effect | 32 | description:32, effect_name:32 |
| 85 | login_bonus_detail | 31 | character_name:31, description:16 |
| 86 | travel_ex_event_data | 31 | title:31 |
| 87 | custom_mypage_group | 30 | group_name:30 |
| 88 | dear_setting | 30 | system_name:30 |
| 89 | nbb_navi_comment | 30 | character_name:30, description:30 |
| 90 | sjr_chara | 30 | description:30 |
| 91 | sjr_ub_data | 30 | in_game_description:30, top_description:30 |
| 92 | dome_battle_effect | 29 | description:29, effect_name:29 |
| 93 | guild | 25 | description:18, guild_name:25 |
| 94 | param_type | 25 | parameter_name:25 |
| 95 | season_pack | 25 | after_text:3, receive_text:25 |
| 96 | team_skill_title | 25 | title_text:25 |
| 97 | asm_memory_gauge | 24 | completion_detail:24 |
| 98 | myprofile_content | 24 | name:24 |
| 99 | nbb_score_reward | 24 | detail:24 |
| 100 | event_reminder | 23 | btn_text:23, description_text:23, notice_text:15, title_text:23 |
| 101 | sekai_top_data | 22 | description:22, name:22 |
| 102 | obtent_deco_list | 21 | object_name:21 |
| 103 | seven_event_setting | 21 | title:21 |
| 104 | arcade_description | 20 | description:20 |
| 105 | fke_happening_list | 20 | happening_name:20 |

## Result notes

- Existing mapper inventory: 21 text-table specs plus unit_data are excluded from the uncovered census.
- Priority-group tables with JP in any declared TEXT field: 99; user-facing candidates probed: 92.
- Candidate resolver specs: 92; uniquely resolved candidates: 84; unresolved: 8.
- Resolver warnings: 0; see per-table twin counts and consistency flags above.
- Anchors are cryptographic fingerprints only; they do not publish, reconstruct, or expose source strings.
- Probe scope is this exact fixture pair and current cff0207d Beta source snapshot; results are not runtime export verification.
