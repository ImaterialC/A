# Session Handover — `XUAT-for-Priconne` (`PriconneBossDescFixup` v1.0.0 & `PrincessRedirector` v2.0.0) + `PriconneRe-TL` Ecosystem

- **Date:** 2026-12-24
- **Role:** Lead Web AI (Tier 1) — `@task-delegator`, `@agent-delegator`, `@web-ai`, `@context-handover`
- **Owner Policies (CRITICAL — DO NOT VIOLATE):**
  - **Durable docs policy:** Permanent specs, audits, blueprints, and plans MUST live in the primary repos (`ImaterialC/XUAT-for-Priconne/docs/` and alongside audited binaries in `ImaterialC/PriconneRe-TL/src/BepInEx/plugins/`), NOT solely in `ImaterialC/A` (`ImaterialC/A` is temporary coordination/mailbox only).
  - **No binary edits to Dakari's `PriconneTLFixup.dll`:** Preserve Dakari's credit and keep all non-monster hooks untouched; handle coexistence strictly at runtime via verified Harmony selective unpatch.
  - **Local worktree safety:** Never touch/reset/stash/pull the user's main local `PriconneRe-TL` worktree without explicit approval; use isolated temporary `git worktree` for Chores.
  - **Real-program-first > synthetic test churn;** enforce Auto-Merge Hard Gate (exact-head CI green required).

---

## 1. Pinned Repository State (Verified 2026-12-24)

| Repository | Branch / PR | Pinned Commit SHA | Key State |
| :--- | :--- | :--- | :--- |
| `ImaterialC/XUAT-for-Priconne` | `priconne/sandbox` | `9bc34f339a8111babf8703d12d83ee6415f754d3` | **`PriconneBossDescFixup` v1.0.0 (`Rev 3`) BUILT & VERIFIED** (`0W/0E`, 12/12 xUnit PASS, single 32 KB DLL) + **`PrincessRedirector` v2.0.0** (`9c83055a`, 25/25 xUnit + real-bundle smoke PASS). |
| `ImaterialC/XUAT-for-Priconne` | `master` | `7630be708c7a0df8c2c02330fad6977e07520381` | Upstream XUAT `5.6.4` base + durable `docs/PRICONNE_FRAMEWORK_SPEC.md` & `docs/audits/2026-12-21_PrincessRedirector_IL_Audit.md`. |
| `ImaterialC/PriconneRe-TL` | `master` | `fd33c3d0a15d68b57409ae23369e1d08fbb4326f` | **PR `#128` (`Wurm→Wyrm`, `Riri→Lily`) MERGED** (2026-12-22T18:43:59Z). Distribution target (`src/BepInEx/`). |
| `ImaterialC/A` | `main` | `0ed534cf56025e304b4d3a39186a0f142a783d6a` | `PriconneBossDescFixup` Rev 3 verification report (`XUAT-for-Priconne/Reports/2026-12-24_PriconneBossDescFixup_Rev3_Verification.md`), Glossary v4 Plan 2 (`4c8f627f`), Mimi boss split plan (`27c3e96a`). |
| `ImaterialC/Leave-it-to-Mimi` | `main` | `4eb75262` (per Mimi handover) | Experimental — owner confirmed Mimi & Misora will restart from scratch for Glossary v4; 51-table `master_cdb_derived.db` active. |
| Local DB | `D:\A\Glossary\master_cdb_derived.db` | SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562` | 51 SQLite tables; verified `unit_enemy_data.comment` & `enemy_comment_override.comment` store boss descriptions as single `\n`-separated blocks. |

---

## 2. Completed Milestones (Do Not Repeat)

1. **`PriconneBossDescFixup.dll` v1.0.0 (`priconne/sandbox` @ `9bc34f33`):**
   - Split monster/boss description handling cleanly out of Dakari's `PriconneTLFixup.dll` (`1.7.0`, GUID `PriconneTLFixup`, Harmony owner `com.github.kevga.priconnetlfixup`, SHA-256 `81935febcf3682ac580504cbf95a96319a1420723c684f626115c1b3b53ff1c6`) with dual attribution (**Dakari** + **Cornelia**).
   - Covers all **4 coupled legacy monster hooks** verified from IL (`PartsMonsterDetailTextController.Initialize`, `PartsMonsterDetailTextPlate.SetText`, `PartsDialogMonsterDetail.InitializeParam`, `PartsDialogMonsterDetail.OnDestroy`).
   - Uses XUAT's in-memory `TextTranslationCache.TryGetTranslation` (5-arg, `allowRegex=false, allowToken=false`) directly with temporary `UntranslatedText` construction (no `CachedKeys` mutation) and single `Untemplate` on HIT — zero second `.txt` parser, zero duplicate quarantine.
   - Delivers EN via `ITranslator.RegisterOnTranslatingCallback` / `OverrideTranslatedText` while keeping raw JP in-game for `Alt+T` parity; `Strict` Layer 2 partial policy locked for v1.0.0; bounded `Layout.Tick` height watcher via `BasePlugin.AddComponent<FrameDriver>()` handles in-place `Alt+T` reflow.
   - Single deployable DLL verified (`src\PriconneBossDescFixup\bin\Release\net6.0\PriconneBossDescFixup.dll`, `32,768 B`, `0 Warning, 0 Error`, `12/12` linked-source xUnit tests PASS).
   - Modes: `Disabled` (default), `Observe` (passive read-only logger), `Standalone`, `TakeOverVerified` (verifies exact legacy GUID/version/SHA/4 hooks before selective `Harmony.Unpatch(MethodBase, MethodInfo)`; refuses with `CONFLICT` on any mismatch).
   - Durable plan mirrored at `ImaterialC/XUAT-for-Priconne/docs/plans/2026-12-23_PriconneBossDescFixup_Rev3.md` (`471ed45`).
2. **`PrincessRedirector.dll` v2.0.0 (`priconne/sandbox` @ `9c83055a`):**
   - Open-source replacement built & verified (`0W/0E`, `25/25` xUnit + real-bundle smoke test PASS).
   - Zero `Assembly-CSharp.dll`, zero `System.Windows.Forms`, zero `classdata.tpk`; NuGet `AssetsTools.NET 3.0.0`.
   - `TargetPlatform in {5, 19}` zero-rewrite pass-through; atomic LZ4 sidecar cache (`BepInEx/cache/PrincessRedirector/`) for Android `13`; custom source-organized subfolders enabled by default (`FolderPriorityOrder = ., Manual, Global, *, Auto`), non-fatal first-wins duplicates with `[PrincessRedirector:<Module>]` `USED`/`IGNORED` warnings, `Alt+R` live index reload.
   - Build output: `src\PrincessRedirector\bin\Release\net6.0\` (`PrincessRedirector.dll`, `Priconne.Redirector.Core.dll`, `AssetsTools.NET.dll`).
3. **`Wurm → Wyrm` & `Riri → Lily` Rename (`PriconneRe-TL` PR `#128`):** Merged to `master`.
4. **Glossary v4 (Option B — Native Multi-File) Architecture (`ImaterialC/A@4c8f627f`):**
   - Plan 2 selected and tempered (`PriconneRe-TL/Plans/2026-12-22_Glossary_v4_OptionB_Architecture.md`). Ready for Stage 2A (workflow bootstrap) & Stage 2B (v4 migration in `PriconneRe-TL`) when prioritized.

---

## 3. Active Slice & Immediate Next Actions

### Active Track 1 — Live Client Verification of `PriconneBossDescFixup.dll` v1.0.0 (`UNVERIFIED` in live game)
1. **Step 1 (`Mode = Observe`):** Owner copies `src\PriconneBossDescFixup\bin\Release\net6.0\PriconneBossDescFixup.dll` to game `BepInEx\plugins\` alongside untouched `PriconneTLFixup.dll`, sets `Mode = Observe` and `TraceMonsterDetails = true` in `BepInEx\config\PriconneBossDescFixup.cfg`, opens 1 boss detail panel, and pastes `BepInEx\LogOutput.log` lines.
   - **Watch for 2 audited runtime caveats:**
     - `Layout.cs:99` (`Tick()`): drops panel if `!x.Controller.gameObject.activeInHierarchy` even when `!x.Ready` (if `Initialize` fires while dialog is inactive, log will show `Initialize` without `SetText`/`callback` — 1-line fix).
     - `Plugin.cs:42`: `Install()` runs on first `FrameDriver.Update()`; if XUAT `5.6.1.0` initializes later, it logs `CONFLICT preflight` safely (needs defer if triggered).
2. **Step 2 (`Mode = TakeOverVerified`):** Once `Observe` confirms plate boundaries (`【物理】` placement) and callback order, switch to `Mode = TakeOverVerified` and test modern Clan Battle boss, legacy `BossDesc.txt` boss, `Alt+T` toggle & Y-reflow while open, scrolling, `Alt+R` reload, and verify other Dakari hooks (`SkillPopupPatch`, `SkillBubblePatch`) remain intact.
3. **Regex Retirement Gate (Separate Corpus Track):** Do NOT remove `MobsRegex.txt` / `ShadowRegex.txt` until: (a) Mimi `Enemies` export covers whole-block descriptions, (b) non-splitter literals (67 mappings in `MobsRegex.txt`), numeric TP regex, and `のシャドウ` name rules outside monster detail dialogs are migrated cleanly.

### Active Track 2 — Live Client Verification of `PrincessRedirector` v2.0.0 (`UNVERIFIED` in live game)
- Deploy 3 DLLs (`PrincessRedirector.dll`, `Priconne.Redirector.Core.dll`, `AssetsTools.NET.dll`) for Phase A (`TraceAssetPaths=true`, `TraceAssetBundleLoads=true`, `TraceFilterRegex=lipsync|storydata`, `storydata` + `SanitizeStory` + Skip `fontSize=17`) and Phase B (`lipsyncothers_lipsync_love_1005/1413.unity3d` swap, `Alt+R`, `Alt+T`).

### Active Track 3 — Upcoming Framework & Glossary Work
- **Glossary v4 (Option B):** Execute Stage 2A (`.github/workflows/glossary-validation.yml` multi-file support) & Stage 2B (convert `docs/glossary/` to native v4 + Rin Shibuya `112501` & Maho Nishizumi `139301` entries, archiving durable contract in `PriconneRe-TL/docs/glossary/`).
- **`XUAT-for-Priconne` Phase 0B & Phase 1:** IL audit remaining legacy binaries (`AlphaSwap.dll`, `PrincessDumper.dll`, `Initializer.Preloader.dll`, `IMGUIModule.Il2Cpp.CoreCLR.Patcher.dll`), then trim non-IL2CPP projects and set up CI.
