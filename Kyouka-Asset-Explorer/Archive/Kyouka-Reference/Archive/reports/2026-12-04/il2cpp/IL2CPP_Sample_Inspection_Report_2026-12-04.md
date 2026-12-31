# IL2CPP Sample Inspection & Update-Breakage Report

**Date:** 2026-12-04  
**Scope:** Read-only datamining inspection of `sample/global-metadata.dat` and `sample/GameAssembly.dll`  
**Output location:** `D:\Kyouka-Reference\IL2CPP_Sample_Inspection_Report_2026-12-04.md`  
**Guardrails observed:** Read-only inspection only; no execution of `GameAssembly.dll`; no game modification; no hook implementation; no Kyouka source changes; no CDB decryption; no redistribution of proprietary binaries.

---

## Executive Summary

1. **Sample identity & provenance:** At repository `HEAD` (`bd42ab7f835f3706afad03e1d1cb996b337f8e13`, message `up`), `sample/` has zero files in the working tree because the proprietary binaries added in commit `944887b14c345f2c2e7f8bf7e5e88dcd106d56e2` were removed from `HEAD`. Both target files were inspected read-only directly from git blob `944887b14c345f2c2e7f8bf7e5e88dcd106d56e2` without restoring them to disk.
2. **Critical sample mismatch:** `sample/global-metadata.dat` (IL2CPP metadata **version 29**) and `sample/GameAssembly.dll` (Unity **2021.3.16f1**, x64 PE32+ DLL) belong to **`SurvivalSLG`**, **not** *Princess Connect! Re:Dive*. This is directly evidenced by the CodeView RSDS PDB path in `sample/GameAssembly.dll` (`C:\Users\rssoft\Documents\Unity\SurvivalSLG\Library\Bee\artifacts\WinPlayerBuildProgram\u1oik\GameAssembly.pdb`) and `Assembly-CSharp.dll` namespaces (`SurvivalSLG`, `GFramework`, `Live2D.Cubism.*`).
3. **Target symbol search result:** Because the supplied `sample/` pair is from `SurvivalSLG`, **none** of the Princess Connect / Coneshell / CDB symbols (`Coneshell`, `MasterData`, `OpenCustomVFS`, `DecryptVfs`, `master.mdb`, `Tally`) exist in `sample/global-metadata.dat`. The only `Cdb`, `Signature`, and `Verify` hits are standard .NET `mscorlib.dll` cryptography/reflection/parsing methods, `UnityEngine._AndroidJNIHelper::GetSignature`, `UnityEngine.UIElements.IMGUIContainer::VerifyBounds`, `Unity.Burst.BurstCompiler::VerifyDelegate*`, and `DecalRendererFeature::IsAutomaticDBuffer` (substring `cdb`).
4. **Cross-version diff blocked:** Only **one** sample pair exists in `sample/` (and it is not Priconne). A concrete cross-version RVA/offset diff requires a second sample pair from another game version—and specifically requires actual *Princess Connect! Re:Dive* binaries/dumps for PriconneRe-TL hook analysis.
5. **Recommendation:** **Keep IL2CPP hook-target resolution, interop maintenance, and cross-version RVA diffing as `PriconneRe-TL` tooling**, rather than adding an IL2CPP inspector/hook resolver to Kyouka Beta.

---

## Step 0 — Binary Identification

Inspected read-only from git commit `944887b14c345f2c2e7f8bf7e5e88dcd106d56e2`:

### `sample/global-metadata.dat`

| Property | Observed Value |
| :--- | :--- |
| Exact byte size | `7,875,180` bytes (`0x782A6C`) |
| SHA-256 | `01151ddc593d45dd7e24bdba36719e5210e0384e24d03661e8dd5ebccaedc613` |
| First 8 bytes (hex) | `af 1b b1 fa 1d 00 00 00` |
| IL2CPP sanity magic (`uint32` LE) | `0xFAB11BAF` (valid) |
| Metadata version (`int32` LE) | `29` (`0x1D`) |

### `sample/GameAssembly.dll`

| Property | Observed Value |
| :--- | :--- |
| Exact byte size | `46,891,008` bytes |
| SHA-256 | `76e984cb9a91c230714fe1fdb1e89f15229c5b2f9f16f9ea0cf24e4076c3a08f` |
| Container / format | PE32+ (`OptionalHeader.Magic = 0x020B`), DLL (`Characteristics = 0x2022`, `IMAGE_FILE_DLL` set) |
| Architecture | x64 / AMD64 (`Machine = 0x8664`) |
| `ImageBase` | `0x7FF965F50000` |
| `TimeDateStamp` | `0x6850C5CF` (`2025-06-17T01:33:03+00:00`) |
| PE sections (6) | `.text` (`VA=0x1000`), `il2cpp` (`VA=0x3E9000`), `.rdata` (`VA=0x1DC6000`), `.data` (`VA=0x25AC000`), `.pdata` (`VA=0x2A61000`), `.reloc` (`VA=0x2BFA000`) |
| Export table | `GameAssembly.dll`, `391` named exports (e.g., `il2cpp_init` at RVA `0x30E740`, `il2cpp_assembly_get_image` at `0x30DF30`, `il2cpp_class_from_name` at `0x30DFA0`, `il2cpp_class_get_method_from_name` at `0x30E080`, `il2cpp_resolve_icall` at `0x30EB50`) |
| PE `RT_VERSION` resource | **Absent** (Data Directory `[2]` Resource is empty/zero) |
| Embedded Unity version string (`.rdata`) | `2021.3.16f1` |
| Debug Directory (`RSDS`, RVA `0x247FF44`) | GUID `f68e2e89f9066a4fa911e5fe83fd4aa0`, age `183`, PDB: `C:\Users\rssoft\Documents\Unity\SurvivalSLG\Library\Bee\artifacts\WinPlayerBuildProgram\u1oik\GameAssembly.pdb` |

### Contrast with Local `C:\[Gacha]\priconner` Installation (Read-Only Check)

To verify whether `sample/` matched the local *Princess Connect! Re:Dive* JP client:
- `C:\[Gacha]\priconner\GameAssembly.dll` is `171,395,480` bytes (SHA-256 `9d6ff4735c6b51af9e07f20a21649365c3a1a52495cf768cde2e67bc9bc4915d`, `TimeDateStamp = 0x6B068308`, 371 exports, packed/atypical raw section layout starting at `0x624E000`).
- `C:\[Gacha]\priconner\PrincessConnectReDive_Data\il2cpp_data\` contains only `Resources\` (no loose `Metadata\global-metadata.dat`).
- `C:\[Gacha]\priconner\BepInEx\LogOutput.log` records `Running under Unity 6000.0.75f1`, `106` interop DLLs under `BepInEx\interop\` (with `Assembly-CSharp.dll` at `76,891,136` bytes), vs `65` assemblies (`Assembly-CSharp.dll` with `888` types) in `sample/global-metadata.dat`.

---

## Step 1 — Bounded `global-metadata.dat` (v29) Inspection

### Header & Section Counts

`sample/global-metadata.dat` has a `256`-byte (`0x100`) v29 header: `magic` (4B) + `version` (4B) + `31` `(offset, size)` `uint32` pairs spanning the exact `7,875,180`-byte file.

| Index | Section | File Offset | Size (bytes) | Element Size | Count |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | `stringLiteral` | `0x000100` | `75,728` | 8 | `9,466` |
| 1 | `stringLiteralData` | `0x0128D0` | `271,772` | blob | — |
| 2 | `string` | `0x054E6C` | `1,139,052` | UTF-8z blob | `65,943` strings |
| 3 | `events` | `0x16AFD8` | `2,832` | 24 | `118` |
| 4 | `properties` | `0x16BAE8` | `259,260` | 20 | `12,963` |
| 5 | `methods` | `0x1AAFA4` | `2,172,512` | 32 | `67,891` |
| 6 | `parameterDefaultValues` | `0x3BD604` | `27,876` | 12 | `2,323` |
| 7 | `fieldDefaultValues` | `0x3C42E8` | `116,076` | 12 | `9,673` |
| 8 | `fieldAndParameterDefaultValueData` | `0x3E0858` | `123,228` | blob | — |
| 9 | `fieldMarshaledSizes` | `0x3FE9B4` | `39,144` | 12 | `3,262` |
| 10 | `parameters` | `0x40829C` | `927,624` | 12 | `77,302` |
| 11 | `fields` | `0x4EAA24` | `489,972` | 12 | `40,831` |
| 12 | `genericParameters` | `0x562418` | `77,952` | 16 | `4,872` |
| 13 | `genericParameterConstraints` | `0x575498` | `2,684` | 4 | `671` |
| 14 | `genericContainers` | `0x575F14` | `44,160` | 16 | `2,760` |
| 15 | `nestedTypes` | `0x580B94` | `12,872` | 4 | `3,218` |
| 16 | `interfaces` | `0x583DDC` | `17,544` | 4 | `4,386` |
| 17 | `vtableMethods` | `0x588264` | `331,352` | 4 | `82,838` |
| 18 | `interfaceOffsets` | `0x5D90BC` | `74,544` | 8 | `9,318` |
| 19 | `typeDefinitions` | `0x5EB3EC` | `752,752` | 88 | `8,554` |
| 20 | `images` | `0x6A305C` | `2,600` | 40 | `65` |
| 21 | `assemblies` | `0x6A3A84` | `4,160` | 64 | `65` |
| 22 | `fieldRefs` | `0x6A4AC4` | `1,456` | 8 | `182` |
| 23 | `referencedAssemblies` | `0x6A5074` | `1,464` | 4 | `366` |
| 24 | `attributeData` | `0x6A562C` | `633,716` | blob | — |
| 25 | `attributeDataRange` | `0x7401A0` | `207,456` | 8 | `25,932` |
| 26 | `unresolvedIndirectCallParameterTypes` | `0x772C00` | `33,204` | 4 | `8,301` |
| 27 | `unresolvedIndirectCallParameterRanges` | `0x77ADB4` | `24,136` | 8 | `3,017` |
| 28 | `windowsRuntimeTypeNames` | `0x780BFC` | `0` | 8 | `0` |
| 29 | `windowsRuntimeStrings` | `0x780BFC` | `0` | blob | — |
| 30 | `exportedTypeDefinitions` | `0x780BFC` | `7,792` | 4 | `1,948` |

Also verified in `sample/GameAssembly.dll`:
- `Il2CppCodeGenModules` pointer array (`65` modules) at file offset `0x25CD6A0` (VA `0x7FF96851D6A0`).
- `Il2CppCodeRegistration` at RVA `0x1E139A8`.
- `Il2CppMetadataRegistration` at RVA `0x22805E0` (`genericClassesCount=15,929`, `genericInstsCount=13,112`, `genericMethodTableCount=93,475`, `typesCount=37,054`, `methodSpecsCount=111,458`, `fieldOffsetsCount=8,554`, `typeDefinitionsSizesCount=8,554`).

### Bounded Keyword Search (`Coneshell`, `Cdb`, `MasterData`, `OpenCustomVFS`, `DecryptVfs`, `master.mdb`, `Signature`, `Verify`, `Tally`)

| Keyword (case-insensitive) | String Table / Literal Hits | Type / Method Hits | Sample Bounded Method Matches (`Assembly`, `Type::Method`, Token, RVA) |
| :--- | :--- | :--- | :--- |
| `Coneshell` | 0 | 0 | — |
| `Cdb` | 9 string-table substrings (`CDBurning`, `IsAutomaticDBuffer`, hex hashes) | 1 URP method (`IsAutomaticDBuffer`) | `Unity.RenderPipelines.Universal.Runtime.dll` · `UnityEngine.Rendering.Universal.DecalRendererFeature::IsAutomaticDBuffer` · `0x06000664` · RVA `0x1A139D0` |
| `MasterData` | 0 | 0 | — |
| `OpenCustomVFS` | 0 | 0 | — |
| `DecryptVfs` | 0 | 0 | — |
| `master.mdb` | 0 | 0 | — |
| `Signature` | 30+ string-table hits, 24 literal hits (all standard .NET / Unity JNI) | 21 types (`mscorlib.dll`); 0 in `Assembly-CSharp.dll`; 3 in `AndroidJNIModule` | `mscorlib.dll` · `System.Security.Cryptography.RSAPKCS1SignatureDescription::.ctor` · `0x060016A9` · RVA `0x13FA8A0`<br>`mscorlib.dll` · `RSAPKCS1SHA256SignatureDescription::.ctor` · `0x060016AB` · RVA `0x13FA7B0`<br>`mscorlib.dll` · `RSAPKCS1SignatureDeformatter::.ctor` · `0x06001710` · RVA `0x3F01F0`<br>`mscorlib.dll` · `System.Type::get_IsSignatureType` · `0x0600098C` · RVA `0x46ED00`<br>`UnityEngine.AndroidJNIModule.dll` · `UnityEngine._AndroidJNIHelper::GetSignature` · `0x06000040`–`0x06000042` |
| `Verify` | 10 string-table hits, 2 literal hits (standard .NET / Unity) | 8 methods (`mscorlib.dll`, `UIElementsModule`, `Unity.Burst`); 0 in `Assembly-CSharp.dll` | `mscorlib.dll` · `System.DateTimeParse::VerifyValidPunctuation` · `0x06000631` · RVA `0x15229A0`<br>`mscorlib.dll` · `System.Globalization.IdnMapping::VerifyLength` · `0x0600248D` · RVA `0x14C72C0`<br>`UnityEngine.UIElementsModule.dll` · `UnityEngine.UIElements.IMGUIContainer::VerifyBounds` · `0x06000126` · RVA `0x1C82F80`<br>`Unity.Burst.dll` · `Unity.Burst.BurstCompiler::VerifyDelegateIsNotMulticast` · `0x0600001D` · RVA `0x0` |
| `Tally` | 1 string substring (`FitHorizontally`) | 0 | — |

**Conclusion for Step 1:** Coneshell, CDB-loading, `MasterData`, `master.mdb`, and game signature/tally symbols were **not** located in `sample/` because `sample/` is an unrelated `SurvivalSLG` Unity 2021.3.16f1 build.

---

## Step 2 — Update-Breakage Mechanism (IL2CPP v29 & PriconneRe-TL Runtime)

### Version-Bound Artifacts

1. **Metadata version & `Il2CppInterop` / `Cpp2IL` layout (`global-metadata.dat` v29):**
   - Metadata version `29` fixes the 256-byte header table order and binary record strides (`typeDefinitions` = 88B, `methods` = 32B, `properties` = 20B, `images` = 40B) as well as the `Il2CppCodeRegistration` (`codeGenModules`) and `Il2CppMetadataRegistration` layouts inside `GameAssembly.dll`.
   - When a game upgrades Unity versions (e.g., `2021.3.x` v29 vs live *Princess Connect! Re:Dive* on Unity `6000.0.75f1`) or adds metadata protection/packing, `BepInEx` / `Il2CppInterop` cannot automatically regenerate interop proxies or locate runtime symbols (`Class::Init` native pattern scans).
   - **Observed in `C:\[Gacha]\priconner\BepInEx\LogOutput.log`:**
     - `[Info   :InteropManager] Detected outdated interop assemblies, will regenerate them now`
     - `[Info   :InteropManager] This version cannot generate interops`
     - `[Warning:Il2CppInterop] Class::Init signatures have been exhausted, using a substitute!`

2. **Generated `Il2CppInterop` proxy assemblies (`BepInEx\interop\*.dll`):**
   - `BepInEx` generates managed proxy DLLs (`106` DLLs in `C:\[Gacha]\priconner\BepInEx\interop\`, including a `76.89 MB` `Assembly-CSharp.dll`) directly from `global-metadata.dat` + `GameAssembly.dll` registrations.
   - Across game updates, type indices, field offsets (`Il2CppMetadataRegistration.fieldOffsets`), vtable slots (`vtableMethods`), method tokens (`0x06xxxxxx`), and generic instantiation tables (`methodSpecs`, `genericMethodTable`) shift whenever C# code is modified or re-stripped. Cached interop DLLs from a prior build become misaligned until regenerated against the new build.

3. **Method RVAs and codegen pointers (`Il2CppCodeGenModule.methodPointers`):**
   - In v29+, each method definition's metadata token RID (`token & 0x00FFFFFF`) indexes into its module's `Il2CppCodeGenModule.methodPointers` array in `GameAssembly.dll` (and generic methods resolve via `genericMethodTable` / `methodSpecs`).
   - Every `GameAssembly.dll` rebuild shifts `.text` / `il2cpp` code addresses, inlining decisions, and registration table RVAs (`Il2CppCodeRegistration`, `Il2CppMetadataRegistration`). Any plugin relying on hardcoded RVAs, raw offsets, or fragile prologue byte patterns breaks immediately on update.

4. **XUnity.AutoTranslator / XUnity.ResourceRedirector / Asset-Swap Hook Targets:**
   - Runtime hooks (`XUnity.AutoTranslator`, `XUnity.ResourceRedirector`, `PrincessRedirector`, `PriconneTLFixup`, `PriconneSkillTLFixup`, `AlphaSwap`) resolve managed classes/methods at runtime via `Il2CppInterop` + HarmonyX (backed by `il2cpp_class_from_name`, `il2cpp_class_get_method_from_name`, etc.).
   - Even symbol-based hooks break across updates when:
     - Engine or UI framework types/members are removed, stripped, or changed (observed in `LogOutput.log`: `An error occurred while resolving type: UnityEngine.WWW`, `Nested type ToolbarButtonSize on GUI not found!`, `Could not hook 'UISprite_material_Hook'`).
     - Game-specific types, namespaces, method signatures, or overloads in `Assembly-CSharp.dll` / `Cute.*` change.
     - `global-metadata.dat` is embedded/protected inside `GameAssembly.dll` (requiring a custom preloader such as `Initializer.Preloader` and updated interop dumps).

### Cross-Version Diff Status

- **Blocked on missing samples:** Only **one** sample pair exists in `sample/` (from git commit `944887b`, and it is `SurvivalSLG`, not *Princess Connect! Re:Dive*).
- Rather than guessing cross-version RVA/offset shifts, request:
  1. An actual *Princess Connect! Re:Dive* `global-metadata.dat` + `GameAssembly.dll` pair (or an unencrypted runtime metadata dump if the live Unity `6000.0.75f1` client embeds/protects `global-metadata.dat` inside `GameAssembly.dll`), **and**
  2. A **second** `global-metadata.dat` + `GameAssembly.dll` pair from a different game version so a concrete cross-version diff (assembly/type counts, token changes, field-offset shifts, and method RVA shifts) can be measured directly.

---

## Step 3 — Summary & Recommendation

### Summary Checklist

- **Metadata version:** `29` (`0xFAB11BAF`, Unity `2021.3.16f1`) for `sample/global-metadata.dat`.
- **SHA-256:**
  - `sample/global-metadata.dat`: `01151ddc593d45dd7e24bdba36719e5210e0384e24d03661e8dd5ebccaedc613` (`7,875,180` bytes)
  - `sample/GameAssembly.dll`: `76e984cb9a91c230714fe1fdb1e89f15229c5b2f9f16f9ea0cf24e4076c3a08f` (`46,891,008` bytes)
- **Coneshell / CDB-loading / signature symbols:** **Not found** in `sample/` because `sample/` is `SurvivalSLG` (`C:\Users\rssoft\Documents\Unity\SurvivalSLG\...\GameAssembly.pdb`), not *Princess Connect! Re:Dive*. Only standard .NET/Unity framework `Signature`/`Verify`/`IsAutomaticDBuffer` symbols exist, with RVAs verified via `Il2CppCodeGenModules` as a proof of method-RVA resolution.
- **What an asset-swap / runtime plugin must re-resolve per update:**
  1. `Il2CppInterop` proxy assemblies (`BepInEx\interop\*.dll`) whenever `global-metadata.dat` / `GameAssembly.dll` changes (or obtain fresh interop dumps when `InteropManager` cannot regenerate them on Unity 6000 / protected builds).
  2. Native runtime registration/initialization signatures (`Class::Init`, `Il2CppCodeRegistration`, `Il2CppMetadataRegistration`) if the Unity/IL2CPP version changes.
  3. Managed hook target signatures (type namespace/name, method name, parameter list, and property/overloads) for XUnity/ResourceRedirector/asset-swap hooks, avoiding hardcoded RVAs entirely and failing gracefully when engine types are stripped or renamed.

### Recommendation: Kyouka vs. PriconneRe-TL

**Recommendation: Keep IL2CPP metadata / `GameAssembly.dll` inspection, interop generation, and hook-target resolution as `PriconneRe-TL` tooling.** Do **not** add an IL2CPP / `GameAssembly.dll` inspector or hook-maintenance pipeline to Kyouka Beta.

Rationale:
1. **Strict repository responsibility boundary (`AGENTS.md`, `PROJECT_BRIEF.md`, `ROADMAP.md`):** Kyouka's scope is **CDN datamining** (manifest delta discovery, bounded raw acquisition, original byte retention, and inspecting/indexing datamined CDN resources). BepInEx, `Il2CppInterop`, `XUnity.AutoTranslator`, and asset-swap hook resilience belong downstream to `PriconneRe-TL`.
2. **Operational reality of live Priconne JP:** As observed in `C:\[Gacha]\priconner`, the live Unity `6000.0.75f1` client does not ship a loose `il2cpp_data\Metadata\global-metadata.dat`, and `GameAssembly.dll` (`171.4 MB`) uses a packed/protected layout that already requires BepInEx-side preloading (`Initializer.Preloader`) and prebuilt interops. Solving update-breakage there is inherently runtime/injector tooling inside `PriconneRe-TL`, not static CDN bundle mining in Kyouka.
3. **Narrow future exception (research-only):** If Stage B Coneshell research (`Issue #100`) ever needs to verify the source of a game-derived tally/certificate from a user-supplied metadata dump, a small standalone read-only script in `Kyouka-Reference` / `PriconneRe-TL` tooling suffices without expanding Kyouka Beta's product surface.
