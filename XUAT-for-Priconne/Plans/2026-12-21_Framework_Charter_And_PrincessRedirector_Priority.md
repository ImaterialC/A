# XUAT-for-Priconne — Framework Charter & Urgent P0 (`PrincessRedirector.dll`)

- **Date:** 2026-12-21
- **Owner / Coordinator:** Lead Web AI (Tier 1)
- **Status:** `ACTIVE — P0-A (PrincessRedirector.dll IL Audit) ROUTED TO TIER 3`
- **Canonical Sandbox Spec:**
  - `ImaterialC/XUAT-for-Priconne` (`master` & `priconne/sandbox`): `docs/PRICONNE_FRAMEWORK_SPEC.md`
- **Pinned Source Baselines (Verified via GitHub MCP):**
  - `ImaterialC/PriconneRe-TL` (`master` @ `a0c905458c3fd58ac8f047494e950ef563ea257b`):
    - `src/BepInEx/plugins/PrincessRedirector.dll` (`12,800 B`, git blob `d2cc0b59266649f904600301ef55e297a2d5902a`, last touched commit `8fd204fb084a95ebbc7b7bed1378c6989ee5e970`)
    - `src/BepInEx/plugins/XUnity.ResourceRedirector/XUnity.ResourceRedirector.dll` (`65,536 B`, git blob `5b6279e6f89ac683d9aa797173020e8edd0fb81c`)
    - `src/BepInEx/interop/Assembly-CSharp.dll` (`76,891,136 B`, git blob `f9093ff3c2b4f79fd2a4f344c551c322f1a046e5`)
    - `src/BepInEx/interop/UnityEngine.AssetBundleModule.dll` (`31,232 B`, git blob `87be260dd0ef0ade43a64dc608c4e607742c4b88`)
    - Prior IL audits for sibling plugins: `src/BepInEx/plugins/README_PLUGINS_RUNTIME.md` and `src/BepInEx/plugins/2026-12-21_M-SKILL-01_Plugin_IL_Verification.md`
  - `ImaterialC/XUAT-for-Priconne`:
    - Upstream base: `bf294dcb991dbad8b6ca69165be2ffc5f32483d2` (XUAT `5.6.4`)
    - Active sandbox branch: `priconne/sandbox`

---

## 1. Framework Summary (Synced Scope)

- **Target runtime:** Princess Connect! Re:Dive JP (64-bit Unity IL2CPP), BepInEx 6 IL2CPP (`.NET 6`).
- **Active `[TextFrameworks]`:** `NGUI=True`, `TextMesh=True`; `UGUI`, `TextMeshPro`, `FairyGUI`, `IMGUI` all `False` (verify whether `IMGUIModule.Il2Cpp.CoreCLR.Patcher.dll` is still needed for XUAT overlay UI).
- **Retained:** `Core`, `BepInEx-IL2CPP`, `ResourceRedirector`, `XUnity.Common`, `ExtProtocol`, **all `src/Translators/*` (MTL support)**, Font/Resizer, Atlas per-sprite replacement.
- **Trimmed (non-Priconne):** Non-IL2CPP loaders (Mono BepInEx, IPA, MelonMod, UnityInjector), Koikatsu projects, legacy installers (`Setup*`, `AutoTranslator.Patcher`), unused UI text framework hooks.
- **Known Image Swap Issues Recorded:**
  - `FromImageData` GPU-vendor hash drift verified in `ComponentExtensions.cs` (`ReadPixels` + `EncodeToPNGEx` after GPU decompression).
  - Target: CPU-raw / CDN-reproducible GPU-independent hashing + complete texture capture + safe large-texture loader to eventually retire `AlphaSwap.dll`.
- **Architecture:** 3 layers (`PriconneTL.Core`, `PriconneTL.GameAdapter`, `PriconneTL.Diagnostics` with Startup Health Report and opt-in runtime tracer).

---

## 2. Urgent Priority 0: `PrincessRedirector.dll` Audit & Replacement

### Why Priority 0
- `PrincessRedirector.dll` is a black-box 12.8 KB binary with no source code and currently covers **`storydata` only**.
- Additional non-`storydata` assets need to be swapped urgently, and existing `RedirectedResources` flat-folder behavior (`storydata_XXXX.unity3d` + `!!Index.md`) must remain 100% backwards-compatible (Zero-Breaking).

### Execution Plan & Tier Routing

| Step | Owner | Deliverable | Gate |
| :--- | :--- | :--- | :--- |
| **P0-A: Static IL Audit** | **Tier 3 (Chores Agent)** | `ImaterialC/A/XUAT-for-Priconne/Reports/2026-12-21_PrincessRedirector_IL_Audit.md` | Exact SHA-256, assembly/TFM, all Harmony patches & CIL behavior of `PrincessRedirector.dll`, plus cross-checked target method signatures in `Assembly-CSharp.dll` / `XUnity.ResourceRedirector.dll` and exact reason it is restricted to `storydata`. |
| **P0-B: Target Asset Scope** | **User + Lead Web AI** | Confirm non-`storydata` asset categories/paths to swap | Explicit list of asset bundle types/paths beyond `storydata` (plus any flat vs opt-in subfolder expectations). |
| **P0-C: New `PrincessRedirector` Design & Build** | **Tier 4 (Smart Agent)** | `Plan` -> clean `.NET 6` BepInEx 6 IL2CPP implementation in `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`) | Zero-breaking compatibility with existing `storydata_*.unity3d`, support for requested non-`storydata` assets, defensive hook registration + startup health/trace logging, verified in real client. |

---

## 3. Verified vs. Unverified Boundaries

- **VERIFIED:** Binary existence, size (`12,800 B`), git blob SHA (`d2cc0b59266649f904600301ef55e297a2d5902a`), sibling `interop/Assembly-CSharp.dll` presence in `ImaterialC/PriconneRe-TL@a0c905458c3fd58ac8f047494e950ef563ea257b`, and upstream `XUnity.ResourceRedirector` source in `ImaterialC/XUAT-for-Priconne`.
- **UNVERIFIED (Blocked on P0-A):** Internal classes, Harmony patch targets, IL logic, `XUnity.ResourceRedirector` API calls, and exact `storydata` filter inside `PrincessRedirector.dll`.
- **OPEN (Blocked on P0-B):** Exact list of non-`storydata` asset categories/paths to support in the new redirector.
