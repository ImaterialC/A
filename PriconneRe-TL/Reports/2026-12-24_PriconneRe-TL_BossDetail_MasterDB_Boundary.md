# PriconneRe-TL Boss Detail MasterDB Boundary Inspection

Read-only inspection report. Source database and deployed interop DLL were not modified.

- MasterDB: `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (SQLite URI `mode=ro`)
- Interop DLL: `C:\[Gacha]\priconner\BepInEx\interop\Assembly-CSharp.dll` (Mono.Cecil, in-memory read)
- Source table keys: `unit_enemy_data.unit_id`, `unit_skill_data.unit_id`, `skill_data.skill_id`
- Text values below preserve literal backslash-n sequences stored in SQLite.

## Exact Assembly-CSharp.dll signatures

### Elements.PartsDialogMonsterDetail

```text
public instance System.Void InitializeParam(Elements.ParamDialogCommonAbstract _param)
public instance Il2CppSystem.Collections.Generic.List`1<System.String> createDetailStringList(Elements.Data.MasterUnitEnemyData/UnitEnemyData _monsterInfo, Elements.Data.MasterEnemyParameter/EnemyParameter _enemyParameter)
public instance Il2CppSystem.Collections.Generic.List`1<System.String> createGuestDetailStringList(System.String _comment, Elements.Data.MasterEnemyParameter/EnemyParameter _enemyParameter, System.Int32 _unitId)
public instance Il2CppSystem.Collections.Generic.List`1<System.String> commentToLineStringList(System.String _comment)
public instance Il2CppSystem.Collections.Generic.List`1<System.String> noColorStringToLineStringList(System.String _string, System.Boolean _isNeedSpace)
public instance Il2CppSystem.Collections.Generic.List`1<System.String> colorStringToLineStringList(System.String _comment)
public instance System.String buildColoredLine(Il2CppSystem.Collections.Generic.List`1<Elements.PartsDialogMonsterDetail/ColoredCharacter> _line, System.String _defaultColorTag)
public instance Il2CppSystem.Collections.Generic.List`1<System.String> createBossSkillDescription(System.Int32 _unitId, System.Int32 _enemyId)
public instance System.Void addBossSkillDescription(Il2CppSystem.Collections.Generic.List`1<Elements.PartsDialogMonsterDetail/BossSkillDescription> _skillDescription, System.Int32 _skillId, System.String _displaySkillNumber)
public instance System.String getBossSkillDescription(System.Int32 _skillId, System.String _displaySkillNumber, System.Int32& _dispOrder)
public instance Il2CppSystem.Collections.Generic.List`1<System.String> createShadowSkillDescription(Elements.Data.MasterEnemyParameter/EnemyParameter _enemyParameter, System.Int32 _unitId)
public instance Il2CppSystem.Collections.Generic.Dictionary`2<System.Int32,System.Int32> createBossSkillLevelDictionary(Elements.Data.MasterUnitSkillData/UnitSkillData _unitSkillData, System.Int32 _enemyId)
```

### Elements.PartsMonsterDetailTextController

```text
private static System.Void .cctor()
public instance System.Void Initialize(Il2CppSystem.Collections.Generic.List`1<System.String> _monsterDetailTextList, System.Int32 _enemyId, System.Int32 _enemyUnitId, Elements.PartsEnemyTag/TagUnitInfo _tagUnitInfo)
public instance System.Void callbackContentSetData(Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray`1<Elements.CustomUIScrollContentObject> _contentObjArray, System.Int32 _dataIndex)
public instance System.Void .ctor()
public instance System.Void .ctor(System.IntPtr pointer)
public instance Il2CppSystem.Collections.Generic.List`1<Elements.PartsMonsterDetailTextController/PlateInfo> get_plateInfos()
public instance System.Void set_plateInfos(Il2CppSystem.Collections.Generic.List`1<Elements.PartsMonsterDetailTextController/PlateInfo> )
public instance Il2CppSystem.Collections.Generic.List`1<System.Int32> get_plateSizeList()
public instance System.Void set_plateSizeList(Il2CppSystem.Collections.Generic.List`1<System.Int32> )
public instance Elements.Data.MasterEnemyTagData/EnemyTagData get_enemyTagData()
public instance System.Void set_enemyTagData(Elements.Data.MasterEnemyTagData/EnemyTagData )
public instance Elements.PartsEnemyTag/TagUnitInfo get_tagUnitInfo()
public instance System.Void set_tagUnitInfo(Elements.PartsEnemyTag/TagUnitInfo )
```

Properties (public get and public set):

```text
Il2CppSystem.Collections.Generic.List`1<Elements.PartsMonsterDetailTextController/PlateInfo> plateInfos
Il2CppSystem.Collections.Generic.List`1<System.Int32> plateSizeList
Elements.Data.MasterEnemyTagData/EnemyTagData enemyTagData
Elements.PartsEnemyTag/TagUnitInfo tagUnitInfo
```

### Elements.PartsMonsterDetailTextPlate

```text
private static System.Void .cctor()
public instance System.Void setAllPartsDisable()
public instance System.Void SetText(System.String _detailText)
public instance System.Void SetEnemyTags(Elements.Data.MasterEnemyTagData/EnemyTagData _enemyTagData, System.Int32 _startIndex, Elements.PartsEnemyTag/TagUnitInfo _tagUnitInfo)
public instance System.Void SetHeader(System.String _headerText)
public instance System.Void OnDestroy()
public instance System.Void .ctor()
public instance System.Void .ctor(System.IntPtr pointer)
public static System.Int32 get_TEXT_PLATE_HEIGHT()
public static System.Void set_TEXT_PLATE_HEIGHT(System.Int32 )
public static System.Int32 get_ENEMY_TAG_PLATE_HEIGHT()
public static System.Void set_ENEMY_TAG_PLATE_HEIGHT(System.Int32 )
public static System.Int32 get_HEADER_PLATE_HEIGHT()
public static System.Void set_HEADER_PLATE_HEIGHT(System.Int32 )
public static System.Int32 get_ENEMY_TAG_COLUMN_COUNT()
public static System.Void set_ENEMY_TAG_COLUMN_COUNT(System.Int32 )
public instance UnityEngine.GameObject get_textPlateParent()
public instance System.Void set_textPlateParent(UnityEngine.GameObject )
public instance Elements.CustomUILabel get_detailText()
public instance System.Void set_detailText(Elements.CustomUILabel )
public instance UnityEngine.GameObject get_enemyTagPlateParent()
public instance System.Void set_enemyTagPlateParent(UnityEngine.GameObject )
public instance Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray`1<Elements.PartsEnemyTag> get_partsEnemyTags()
public instance System.Void set_partsEnemyTags(Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray`1<Elements.PartsEnemyTag> )
public instance UnityEngine.GameObject get_headerPlateParent()
public instance System.Void set_headerPlateParent(UnityEngine.GameObject )
public instance Elements.CustomUILabel get_headerText()
public instance System.Void set_headerText(Elements.CustomUILabel )
```

Properties (public get and public set unless marked static):

```text
static System.Int32 TEXT_PLATE_HEIGHT
static System.Int32 ENEMY_TAG_PLATE_HEIGHT
static System.Int32 HEADER_PLATE_HEIGHT
static System.Int32 ENEMY_TAG_COLUMN_COUNT
UnityEngine.GameObject textPlateParent
Elements.CustomUILabel detailText
UnityEngine.GameObject enemyTagPlateParent
Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray`1<Elements.PartsEnemyTag> partsEnemyTags
UnityEngine.GameObject headerPlateParent
Elements.CustomUILabel headerText
```

## Exact MasterDB rows

The target Sagittarius live boss row is unit 301803. Its linked non-empty skill descriptions include the specified `黒星` text.

```text
unit_enemy_data: unit_id=301801
unit_name='サジタリウス'
comment='【物理】星穹の神殿を守護する射手座の魔星獣。\n万象を射抜く一閃は、紫電煌めく神域の絶技。\n\n【特殊効果】\n・自身に物理／魔法防御力アップ（ダウン不可）\n・全スキルダメージクリティカル確定'

unit_enemy_data: unit_id=301802
unit_name='サジタリウス'
comment='【物理】星穹の神殿を守護する射手座の魔星獣。\n万象を射抜く一閃は、紫電煌めく神域の絶技。\n\n【特殊効果】\n・自身に物理／魔法防御力アップ（ダウン不可）\n・ＴＰ増加不可無効\n・全スキルダメージクリティカル確定'

unit_enemy_data: unit_id=301803
unit_name='サジタリウス'
comment='【物理】星穹の神殿を守護する射手座の魔星獣。\n万象を射抜く一閃は、紫電煌めく神域の絶技。\n\n【特殊効果】\n・自身に物理／魔法防御力アップ（ダウン不可）\n・自身にＴＰダウン無効\n・敵全体にＴＰ上昇ダウン\n・敵全体にＨＰ吸収ダウン\n・ＴＰ増加不可無効\n・全スキルダメージクリティカル確定'

unit_enemy_data: unit_id=301804
unit_name='サジタリウス'
comment='【物理】星穹の神殿を守護する射手座の魔星獣。\n万象を射抜く一閃は、紫電煌めく神域の絶技。\n\n【特殊効果】\n・全スキルダメージクリティカル確定\n・全スキルダメージＴＰ回復不可'
```

Joined `unit_skill_data` and `skill_data` rows for `unit_skill_data.unit_id=301803` (each description is the raw `skill_data.description` value):

```text
slot=main_skill_1; skill_id=3018032; name=''; description='【スキル{0}】\n・前から１番目の敵と周囲に魔法ダメージ（飛行効果無視）\n・自身に【黒星】を１個追加\n・範囲内の敵が多いほど：追加数アップ'
slot=main_skill_2; skill_id=3018033; name=''; description='【スキル{0}】\n・前から敵２体に物理ダメージ\n・前から敵２体にスタン（必中）\n・敵全体の召喚体か分身を消滅\n・対象が消滅：自身に全ダメージカット\n・自身にＴＰ回復'
slot=main_skill_3; skill_id=3018034; name=''; description='【スキル{0}】\n・前から敵１体に物理ダメージ（召喚体無視）'
slot=main_skill_4; skill_id=3018035; name=''; description='【スキル{0}】\n・敵全体にバリア解除（飛行効果無視・必中）\n・敵全体に魔法ダメージ（飛行効果無視）\n・周囲の敵全体に魔法ダメージ（飛行効果無視）\n・自身に物理無効バリア\n・自身に魔法無効バリア\n・自身の【黒星】の数が多いほど：バリア耐久量アップ'
slot=union_burst; skill_id=3018031; name=''; description='【ユニオンバースト】\n・敵全体にバリア解除（飛行効果無視・必中）\n・敵全体に魔法ダメージ（飛行効果無視）\n・自身がバリア状態：ダメージアップ\n・敵全体に被クリダメアップ（飛行効果無視・必中）\n・自身の【黒星】の数が多いほど：アップ量上昇'
```

Wild Gryphon row:

```text
unit_enemy_data: unit_id=302002
unit_name='ワイルドグリフォン'
comment='【物理】過酷な環境で進化したプチグリフォン。\n竜巻で獲物を巻き上げ、空で狩りをする。\n\n【特殊効果】\n・飛行効果無視\n・自身に物理／魔法防御力アップ（ダウン不可）\n・自身にＴＰダウン無効\n・敵全体にＴＰ上昇ダウン\n・敵全体にＨＰ吸収ダウン\n【ユニオンバースト】\n・前から敵５体に魔法ダメージ\n・前から敵５体をノックバック（必中）\n・前から敵５体にスタン（必中）\n【スキル１】\n・前から敵５体に魔法ダメージ\n・前から敵５体に魔法防御力ダウン（必中）\n・前から敵５体に物理／魔法クリティカルダメー\n　ジダウン（必中）'
```

## Boundary note

The signatures above are from the interop metadata. Method bodies in this IL2CPP interop DLL forward through `il2cpp_runtime_invoke`; this report makes no claim about native method implementation beyond the metadata signature.