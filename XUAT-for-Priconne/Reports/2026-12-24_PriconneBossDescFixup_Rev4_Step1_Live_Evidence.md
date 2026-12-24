# PriconneBossDescFixup Rev 4 · Step 1 Live Observation Evidence Report

- **Date:** 2026-12-24
- **Build Observed:** `PriconneBossDescFixup.dll` `1.0.0` (Rev 4 Step 1 Observe-only, SHA-256 `0AA03BD349F873A0AE75361987F28AE9DD6AF6692E620BBFF4C86486DC57E137`)
- **Client Runtime:** Unity `6000.0.75f1`, BepInEx `6.0.0`, XUAT `5.6.1.0`, `PriconneTLFixup.dll` absent (pure native behavior observed)
- **Approved Plan:** [2026-12-24_PriconneBossDescFixup_Rev4_MasterDB_Redesign_Plan.md](../Plans/2026-12-24_PriconneBossDescFixup_Rev4_MasterDB_Redesign_Plan.md) (`18251af0`)
- **Step 1 Handoff:** [2026-12-24_PriconneBossDescFixup_Rev4_Step1_Observe.md](./2026-12-24_PriconneBossDescFixup_Rev4_Step1_Observe.md) (`ffe8210d`)
- **Gate Verdict:** **`GATE 1 PASSED — READY FOR STEP 2 (ACTIVE)`**

---

## 1. Startup Probe Attachment (`VERIFIED`)

All **24/24** passive probes attached cleanly in `Observer.Install`:
- Dialog entry points: `InitializeParam`, `InitializeGuest`, `InitializeRoboLlama`, `initializeRageLegion`, `initializeTrialBattle`, `initializeStoryRaidEvent`, `initializeMiroku`, `initializeArachneBattle`, `initializeEmpress`, `OnDestroy`
- Upstream builders: `createDetailStringList`, `createGuestDetailStringList`, `commentToLineStringList`, `noColorStringToLineStringList`, `colorStringToLineStringList`, `createBossSkillDescription`, `createShadowSkillDescription`, `addBossSkillDescription`, `getBossSkillDescription`
- Controller & plates: `PartsMonsterDetailTextController.Initialize`, `PartsMonsterDetailTextPlate.SetHeader`, `SetEnemyTags`, `setAllPartsDisable`, `OnDestroy`

---

## 2. Three Representative Live Panels (`VERIFIED`)

### Panel A — Modern Multi-Skill Boss: Sagittarius (`unit_id=301803`, `enemy_id=401911407`, `initializeTrialBattle`)
- **Call Graph:** `InitializeParam` → `initializeTrialBattle` → `createDetailStringList` →
  1. `commentToLineStringList` → `noColorStringToLineStringList(comment, false)` (`len=141`, real LF `\n`, SHA-256 `BE52BF30...` → 10 lines, list `0x1D41C8FF990`)
  2. `createBossSkillDescription(301803, 401911407)` → 7 calls to `addBossSkillDescription(list, skillId, slotStr)` (`3018031`..`3018037`; 2 empty):
     - **CRITICAL FINDING:** `getBossSkillDescription` was patched cleanly at startup, **but NEVER fired** at runtime (inlined by IL2CPP into `addBossSkillDescription`).
     - **VERIFIED CAPTURE POINT:** Inside each non-empty `addBossSkillDescription`, the game calls `noColorStringToLineStringList(line, isIndent)` **once per original DB line BEFORE 22-char wrapping**:
       - Header line (`isIndent=False`): `"【ユニオンバースト】"`, `"【スキル１】"`, ..., `"【スキル４】"` (slot `{0}` already substituted to full-width `１`..`４`).
       - Each bullet line (`isIndent=True`): full unwrapped line (e.g. `len=27` `"・前から１番目の敵と周囲に魔法ダメージ（飛行効果無視）"`), which `noColorStringToLineStringList` then chops to 22 chars + `"\u3000..."`.
     - Joining the raw inputs to `noColorStringToLineStringList` (and `colorStringToLineStringList` if called) collected within one `addBossSkillDescription` invocation with `"\n"` reconstructs the exact MasterDB `skill_data.description` 1:1 (with native `{0}` substitution) and pairs cleanly with the newly appended `BossSkillDescription` (and its `DispOrder`) on `addBossSkillDescription` Postfix!
- **Handoff:** The exact same `List<string>` pointer (`0x1D41C8FF990`, `count=38`) flows from `commentToLineStringList` → `createDetailStringList` → `PartsMonsterDetailTextController.Initialize`.
- **Plate Types:** `infos` `count=38`, all `TEXT` (`sizes` all `24`).

### Panel B — 1-Block Comment + `HEADER`/`ENEMY_TAG` + Close: Dark Gargoyle (`unit_id=303306`, `enemy_id=770333201`, `InitializeParam`)
- **Call Graph:** `InitializeParam` → `createDetailStringList` → `commentToLineStringList` → `noColorStringToLineStringList(comment, false)` (`len=241`, real LF `\n` → 17 lines) → `createBossSkillDescription` (3 `addBossSkillDescription` calls, all empty → `count=0`).
- **Plate Ordering (`VERIFIED`):** `infos` `count=20`, `sizes` `count=20`:
  - `[0]` `HEADER` (`size=34`): `"モンスターへの有効効果"`
  - `[1]` `ENEMY_TAG` (`size=40`): 3 tag pills (`Tank`, `Object protection down`, `Magic Defense Down`)
  - `[2]` `HEADER` (`size=34`): `"詳細"`
  - `[3..19]` `TEXT` (`size=24` each): 17 wrapped lines. **Zero plates follow `TEXT`.**
- **Close / Lifecycle (`VERIFIED`):** On dialog close (`frame=2713`), `PartsDialogMonsterDetail.OnDestroy` fires followed by `PartsMonsterDetailTextPlate.OnDestroy` for every active cloned plate AND the inactive template plate `PartsDialogMonsterDetail(Clone)/PartsMonsterDetailTextPlate` (`mOverflow=ClampContent`, `mHeight=24`). Dialogs are destroyed on close rather than pooled across monsters.

### Panel C — Dynamic Playable-Skill Shadow: Yui Shadow (`unit_id=600201`, playable `100201`, `enemy_id=924030305`, `InitializeParam`)
- **Call Graph:** `InitializeParam` → `createDetailStringList` →
  1. `commentToLineStringList` → `noColorStringToLineStringList("ユイの姿をした特殊な魔物", false)` (`len=12`, `count=1`, list `0x229EA4C6DE0`).
  2. `createShadowSkillDescription(_enemy_id=924030305, _unit_id=600201 | 100201)`:
     - Calls `noColorStringToLineStringList(text, true)` **3 times** — once per playable skill (UB `len=122`, S1 `len=36`, S2 `len=71`), **with a game-synthesized leading `"・"` prepended** to each playable `skill_data.description` before 22-char wrapping!
     - Example raw input: `"・味方全体のＨＰを中回復、物理・魔法防御力を大アップ..."` (`len=122`, zero internal `\n`, chopped by native wrapper into 6 fragments starting with `\u3000`, which caused live MTL garbage like `"I'll make her pout."` and `"I'll get her back."`).
     - Returns `count=13`: `[0] ""` (blank separator) + 6 + 2 + 4 wrapped lines.
  3. `createDetailStringList` appends those 13 lines to `0x229EA4C6DE0` (`count=14`) and passes the exact same list pointer to `PartsMonsterDetailTextController.Initialize`.
- **Synthetic Bullet Rule (`VERIFIED`):** Inside `createShadowSkillDescription`, stripping a single leading `"・"` from each captured `noColorStringToLineStringList` input (setting `HasSyntheticBullet = true` and rendering a separate hanging-indent XUAT-ignored bullet) yields exact 1:1 MasterDB / Mimi `0_MasterDB/Units/Yui.txt` & `Skills_Shared.txt` keys.

---

## 3. UI Geometry, Drag Input & Prefab Baseline (`VERIFIED`)

- **Viewport-Wide Drag Collider (No Custom Colliders Needed):**
  - `DragArea` (`layer=5` at init, `layer=9` when shown) carries `UIDragScrollView` (wired to `curUIScrollView`) + `UnityEngine.BoxCollider` with `center=(0,0,0)`, `size=(566, 304, 0)` — matching `UIPanel.mClipRange=(0, 0, 566, 304)` verbatim.
  - Neither `PartsMonsterDetailTextPlate(Clone)` nor `DetailLabel` has a `BoxCollider`. Dragging anywhere in the viewport works natively without adding or resizing any colliders.
- **`DetailLabel` Clean Prefab Baseline (at `SetText` Before `n=1`):**
  - Full path: `.../DialogCommonBig(Clone)/Main/PartsParent/PartsDialogMonsterDetail(Clone)/GUIPanel_DialogCommonSmall/GUIGroup_DialogContents/ScrollContent/ScrollView/WrapContent/PartsMonsterDetailTextPlate(Clone)/TextPlate/DetailLabel` (matches `_02.resizer.txt:43` `ChangeFontSize(20)`).
  - `local=(-10, 0, 0)`, `scale=(1, 1, 1)`, `mPivot=Center`, `mWidth=520`, `mHeight=28`, `mFontSize=20`, `mSpacingX=0`, `mSpacingY=3`, `mOverflow=ShrinkContent`, `mMaxLineCount=0`, `autoResizeBoxCollider=False`.
  - All 4 anchors (`left/right/top/bottom`) have `target=null`.
- **Scroll & Wrap Settings:**
  - `UIWrapVariableContent`: `cullContent=True`, `itemSize=100` (must set `cullContent=False` for Active stacked plate so tall text plates are never culled mid-scroll!).
  - `UIScrollView`: `disableDragIfFits=False`.
  - `SetText` runs synchronously inside `PartsMonsterDetailTextController.Initialize` via `callbackContentSetData`.
- **Root Cause of Native Visual Shrink:** `mOverflow=ShrinkContent` forced `mScale=0.6..0.9` on translated English lines across all 3 panels; switching to `ResizeHeight (3)` + `maxLineCount = 0` eliminates shrinking completely.

---

## 4. Remaining Unobserved Paths (Keep Native in Step 2)

- `InitializeGuest`, `InitializeRoboLlama`, `initializeRageLegion`, `initializeStoryRaidEvent`, `initializeMiroku`, `initializeArachneBattle`, `initializeEmpress`, and `colorStringToLineStringList` were not exercised in these 3 captures. Step 2 should stay strictly scoped to observed `createDetailStringList` captures (and keep any uncaptured path native with zero mutation, plus support `colorStringToLineStringList` safely if it shares the same signature).
