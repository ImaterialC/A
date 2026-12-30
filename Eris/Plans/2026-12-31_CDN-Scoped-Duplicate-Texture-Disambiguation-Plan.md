# CDN-Scoped Duplicate Texture Disambiguation Plan

- **Date:** 2026-12-31 (WIB)
- **Target Repo:** `ImaterialC/Eris` (`main@90d648f867c805345db8d41de268d4cb7b3ecb`)
- **Upstream Corpus:** `ImaterialC/PriconneRe-TL` (`src/BepInEx/config/AutoTranslatorConfig.ini`, `src/BepInEx/Translation/en/`)
- **CDN Sources:** Local `D:\CDN` (`manifests/10071920/` + `D:\CDN\a/`), `ImaterialC/Kyouka-Asset-Explorer` (`--list-bundles --json`), and live Akamai JP CDN delta manifests in `Pack CI`

## Goal Description

Upgrade Project Eris's duplicate-texture disambiguation pipeline (`compiler/` + `runtime/` + `Pack CI`) from heuristic folder-ordinal guessing and primary GPU `sig8` pixel matching to **deterministic CDN bundle-scope resolution** grounded in:

1. **`PriconneRe-TL`'s authoritative `[Texture]` config** (`src/BepInEx/config/AutoTranslatorConfig.ini`: `DuplicateTextureNames`, `TextureHashGenerationStrategy`, `TextureHashDataPattern`, `LoadUnmodifiedTextures`).
2. **The real Priconne JP CDN bundle tree** (`D:\CDN` + `ImaterialC/Kyouka-Asset-Explorer` manifests, plus live Akamai JP CDN delta manifests in `Pack CI`).

### Empirical Audit Findings on Current Design (`main@90d648f`)

Direct inspection of `ImaterialC/PriconneRe-TL`, `ImaterialC/Eris`, `D:\CDN` (`manifests/10071920/` + `D:\CDN\a/`), and live Android QA logs revealed **six concrete structural defects** in the current implementation:

| # | Defect in Current Design | Real Empirical Evidence |
|---|---|---|
| 1 | **Ignores `AutoTranslatorConfig.ini` (`DuplicateTextureNames`, `TextureHashDataPattern`)** | **10 single-variant `DuplicateTextureNames`** (`event_logo`, `quest_boss_02`, `Rvl_EvQuest_BOSS`, `event_icon_storynumber_ep`, `abyss_logo`, `story_thumb_010`, `story_thumb_011`, `logo_secret_dungeon_teaser`, `spdungeon_logo`, `logo_secret_dungeon_end`) leak into flat `index["textures"]` and overwrite textures in *other* events/seasons (e.g. Event `10201`'s `quest_boss_02` and `story_thumb_010..011` leak onto Event `10213`). |
| 2 | **Dead Atlas bloat + broken non-duplicate multi-file stems** | **45 historical `Atlas*` dumps** in `Texture/` root (`TextureHashDataPattern=^Atlas`, e.g., `AtlasAbnormalState` ×46, `AtlasCommon` ×28) bloat `index["duplicates"]`. Worse, **20 non-duplicate multi-file stems** (`battle_skip_00001..00004`, `event_banner_10203..10205/10208`, `event_logo_20036/20062`, `fbs_logo`, `gacha_banner_30484`, `third_login_bonus_text`, `thumb_floorlist_006_1..010_1`, `comic_s_131001_01`) are emitted as duplicate pairs with identical bytes or same XUnity hash → `sig8` margin `0.000` → **all 20 refuse to translate at runtime**. |
| 3 | **Fake manual folder scopes & weak sibling-banner heuristic** | `Event/104` produces `bundle_scope="event/104"` (a sequential folder ordinal that never matches Unity bundle `seven_eventdata_10222` or `seven_eventstorytop_10222`). Only **7 of 17** `Event/<N>` folders even contain a sibling banner ID (`Event/83, 84, 85, 88, 97, 98, 99, 100, 101, 104` and `Event/83/New folder` have none!). |
| 4 | **115 unmodified JP dumps in `Texture/` root poison `sig8` and waste bandwidth** | Out of 119 `DuplicateTextureNames` PNGs sitting directly in `Texture/` root, **115 have RMS `< 1.5` (0.00% changed pixels)** against stock JP CDN (only 4 are translated: `abyss_logo`, 2× `clanbattle_logo`, `logo_secret_dungeon_end`). **22 `(stem, xunity_hash)` pairs** exist in *both* `Texture/` root (unmodified JP dump, `dist=0.000`) and `Texture/Event/84..91/` (translated EN PNG), causing `sig8` to either pick the untranslated JP dump or fail on margin! |
| 5 | **`sig8` cannot reliably match heavily redrawn EN logos or shared JP art** | Translated `obj_texture` (`Event/101`: `0.298`, `Event/103 Uma`: `0.372`), `event_logo_00000` (`Event/84`: `0.326` mis-scored closer to `10209` than `10202`; `Event/85`: `0.359` mis-scored to `10220`), and `event_icon_storynumber_01..05` (`Event/83`: `0.380–0.532`) fail `sig8` thresholds even against the exact JP bundle. Meanwhile, JP CDN reuses **bit-for-bit identical** `Btn_EvGacha` across 8 events (`10202..10207, 10209, 10222` — including Event 104!) and 9 other events (`10210..10212, 10214..10215, 10217..10220`), and reuses identical `"Mini content"` `Btn_SubContents_lock`/`lockBack` across `10207` and `10209`. |
| 6 | **Two distinct CDN bundle archetypes require different matching rules** | **Archetype A (Immutable Versioned Bundles)** like `seven_eventdata_<102xx>`, `seven_eventstorytop_<102xx>`, `invasion_invasion_logo_<10xx>` uniquely identify the exact asset by `(bundle_scope, texture_name)` forever. **Archetype B (Mutable In-Place Rotating Bundles)** like `clanbattle_clanbattle_logo`, `abyss_abyss_logo`, `dungeon_spdungeon_logo`, `icon_logo_secret_dungeon_teaser`, `icon_logo_secret_dungeon_end` are **overwritten in-place by Cygames every season** under the same bundle filename — so `bundle_scope` alone would wrongly display last season's logo on a brand-new untranslated season! |

---

## Architecture, Opinions & Design Trade-offs

### 1. Reproducible CI When `D:\CDN` Is Local-Only

> [!IMPORTANT]
> **Recommended Approach (Option A — Hybrid Committed Catalog + Opt-In Live CDN Delta Fetch):**
> Follow the exact proven pattern of `compiler/data/master_anchors.json` + `eris-compile refresh-master-anchors`, upgraded with lightweight Akamai CDN delta discovery for new monthly events.

| Option | How It Works | Pros | Cons / Verdict |
|---|---|---|---|
| **A. Committed Compact Catalog + Opt-In Live CDN Delta Fetch (Recommended)** | Commit `compiler/data/texture_bundle_catalog.json` (~20–30 KB, pure metadata — zero copyrighted image bytes) built from `D:\CDN` via `eris-compile refresh-texture-catalog`. In weekly `Pack CI`, pass `--fetch-cdn-texture-scopes` (using the already-pinned `TruthVersion` and `/tmp/eris-cache`) to fetch `seven2_assetmanifest` (~4 KB) and download **only** brand-new event bundles not yet in the committed catalog (~2 bundles / ~5 MB per new monthly event). | 100% deterministic & offline in PR CI and unit tests; **zero monthly manual refresh toil** when Event 105 (`10223`) drops; mirrors `master_anchors.json` + `--fetch-const-text` conventions already in `Eris`. | Small amount of delta-fetch code in `extractors.py` (reusing existing Akamai manifest/pool helpers). **Best overall balance.** |
| **B. Static Committed Catalog Only** | Only use `compiler/data/texture_bundle_catalog.json`; refresh manually from `D:\CDN` via PR whenever a new event arrives. | Simplest CI; zero extra CDN traffic in `Pack CI`. | **High operational drag**: every monthly event (`Event/105`, `106`...) breaks scope resolution until someone manually runs the refresh script locally and merges a PR. |
| **C. Pure Live CDN Download in CI** | No committed catalog; `Pack CI` downloads all 44+ `seven_*` bundles (~117 MiB) + mode bundles on every cold run. | No catalog file in git. | Slow, wastes ~120 MiB bandwidth on cold cache, breaks offline/PR builds, fragile to CDN hiccups. **Reject.** |

**Kyouka-Asset-Explorer integration:** `eris-compile refresh-texture-catalog` should support reading directly from:
- `--cdn-dir D:\CDN` (reading `manifests/<latest>/*_assetmanifest` + local `a/<group>/assetbundle/*.unity3d`, with fallback to `rglob`), and
- optionally `--kyouka-bundles-json <file>` (output of `Kyouka-Asset-Explorer --list-bundles --json`) so it cleanly interoperates with Kyouka's manifest pipeline without coupling `eris-compiler` to Kyouka as a Python import dependency.

### 2. Handling Single-Variant `DuplicateTextureNames`

> [!WARNING]
> **Critical Rule:** Any texture stem listed in `AutoTranslatorConfig.ini`'s `DuplicateTextureNames` **MUST NEVER** be placed into flat unscoped `index["textures"]`, even when `PriconneRe-TL` currently has only **1** file for it!

- Relax the duplicate array minimum from `>= 2` to **`>= 1`** in:
  - `compiler/eris_compiler/builders/textures.py`
  - `compiler/eris_compiler/validator.py`
  - `runtime/src/data/texture_index.cpp` (`TextureIndex::Parse`)
  - `runtime/src/unity/texture_manager.cpp` (`Duplicate()`)
  - (Confirmed: Kotlin `TextureSync.kt` already iterates `rows.jsonArray.forEach(::add)` with no size `>= 2` check, so zero Android patcher changes are required!)
- **Behavior split by bundle archetype for single-variant duplicates:**
  - **Immutable versioned bundle** (e.g., `event_logo` → `["seven_eventdata_10201"]`, `quest_boss_02` → `["seven_eventdata_10201"]`, `Rvl_EvQuest_BOSS` → `["seven_eventdata_10201"]`, `event_icon_storynumber_ep` → `["seven_eventstorytop_10201"]`, `story_thumb_010` → `["seven_eventstorytop_10201"]`, `story_thumb_011` → `["seven_eventstorytop_10201"]`):
    - Resolves **deterministically by exact `bundle_scope` with zero GPU readback** when in Event `10201`.
    - Stays **cleanly stock JP** in Event `10213` (which also contains `quest_boss_02`, `Rvl_EvQuest_BOSS`, `story_thumb_010..011`) because `seven_eventdata_10213` is not in `bundle_scopes`.
  - **Mutable in-place rotating bundle** (e.g., `abyss_logo` → `["abyss_abyss_logo"]`, `spdungeon_logo` → `["dungeon_spdungeon_logo"]`, `logo_secret_dungeon_teaser` → `["icon_logo_secret_dungeon_teaser"]`, `logo_secret_dungeon_end` → `["icon_logo_secret_dungeon_end"]`):
    - Marked `scope_mutable: true`.
    - Even though `bundle_scope` matches, runtime **requires `sig8` pixel confirmation** before swapping — so when next season's Abyss or Secret Dungeon overwrites `abyss_abyss_logo.unity3d` with new artwork, it fails `sig8` and stays cleanly stock JP!

### 3. Role of Runtime `sig8` Fallback (Keep, Demote, and Harden)

Do **not** delete runtime `sig8` — demote it from *primary matcher* to **three well-defined safety roles**:

```mermaid
flowchart TD
    A["Duplicate Texture Lookup (name, live_scope)"] --> B{"Live bundle_scope known?"}
    B -- "Yes" --> C{"Exact match in variant.bundle_scopes?"}
    C -- "Unique match & !scope_mutable" --> D["ACCEPT immediately (reason=bundle_scope, 0 GPU cost)"]
    C -- "Match(es) with scope_mutable=true" --> E["Filter to matching scope variants -> run sig8 check (reason=scope_sig8)"]
    C -- "No match in any variant.bundle_scopes" --> F{"Any uncataloged variants (empty bundle_scopes)?"}
    F -- "No (all variants scoped)" --> G["REJECT -> stock JP (reason=scope_miss, 0 GPU cost)"]
    F -- "Yes (e.g. uncataloged new event)" --> H["Filter to uncataloged variants only -> run sig8 check"]
    B -- "No (scope empty / unhooked load path)" --> I["Run sig8 across all variants (reason=sig8_fallback)"]
```

1. **Mandatory Season Guard for Mutable Bundles (`scope_mutable: true`):** Protects `clanbattle_logo`, `abyss_logo`, `spdungeon_logo`, `logo_secret_dungeon_teaser`, `logo_secret_dungeon_end` against Cygames overwriting those bundles in-place every season.
2. **Graceful Uncataloged-Variant Fallback:** If a build runs offline without `--fetch-cdn-texture-scopes` on a brand-new `PriconneRe-TL` event folder whose ID isn't yet in `texture_bundle_catalog.json`, only variants with empty `bundle_scopes` remain eligible for `sig8` fallback — **never** allowing a known Event 103 variant to bleed into Event 105!
3. **Empty-Scope Safety Net:** If Unity ever loads a `DuplicateTextureNames` texture through an indirect path where `bundle_hook.cpp` could not tag its `AssetBundle`, `sig8` provides a conservative fallback (still gated by strict threshold + margin).

**Bonus improvement on `sig8` accuracy:** For cataloged mutable-bundle variants (like `clanbattle_logo`, `abyss_logo`, `logo_secret_dungeon_end`), storing optional `jp_sig8` (computed from the matched JP CDN source texture) yields near-`0.00–0.02` distance against the live Android JP texture while keeping a tight `0.085` rejection threshold against future seasons (falling back to EN `sig8` when `jp_sig8` is absent).

### 4. Cleaning Up `PriconneRe-TL` Quirks & Removing Hardcoded C++ Hacks

1. **Deduplicate `(stem, xunity_hash)` collisions & respect `LoadUnmodifiedTextures=False`:**
   - When the same `(stem, xunity_hash)` appears in both `Texture/` root and `Texture/Event/<N>/` (22 pairs in current `PriconneRe-TL`), keep the organized folder version (`_tex2d_priority`, which prefers `Event/<N>/` over root `.`), dropping the redundant root dump!
   - When CDN verification confirms a `Texture/` root file is **byte/pixel-unmodified** (`max_channel_rms < 1.5` vs its JP CDN source, currently 115 files in `Texture/` root) and `AutoTranslatorConfig.ini` has `LoadUnmodifiedTextures=False`, omit it from `textures-index.json` (recording the count in `build-report.json`) so Android never wastes bandwidth downloading and replacing a stock JP texture with an identical JP PNG!
2. **Respect `TextureHashDataPattern=^Atlas` and non-duplicate deduplication:**
   - Ignore `Texture/` root files matching `TextureHashDataPattern` (`^Atlas`) whose clean stem is already in `index["atlases"]` (or is a `(Fixup)` variant of an atlas), eliminating all 45 dead `Atlas*` duplicate groups.
   - For non-`DuplicateTextureNames` stems with multiple files (the 20 stems like `battle_skip_00001..00004`, `event_banner_10203..10208`, `fbs_logo`, `gacha_banner_30484`, `third_login_bonus_text`, `thumb_floorlist_006_1..010_1`, `comic_s_131001_01`), deduplicate deterministically by `_tex2d_priority` into `index["textures"]` (with a build-report warning if bytes/hashes differ, e.g., `comic_s_131001_01`).
3. **Eliminate all hardcoded event-name C++ hacks in `texture_index.cpp`:**
   - Remove the fake `event_<digits>` → `event/<digits>` rewriting in `BundleScope()` (verified: 0 real CDN bundles match `^event_\d`, and rewriting risks mangling real bundle names).
   - Remove hardcoded `name == "obj_texture" && eventBundle("seven_eventstorytop_")`, hardcoded `name == "event_logo_00000"` special `0.220` threshold, and hardcoded `name == "Btn_SubContents_lockBack"` special veto — all replaced cleanly by data-driven `bundle_scopes` + `scope_mutable`.
4. **Re-enable `Btn_SubContents_lock` / `Btn_SubContents_lockBack` for Event `10209`:**
   - Visual inspection confirmed `Event/89/Btn_SubContents_lockBack [218892369A].png` says generic **"Mini content"** and JP CDN reuses the exact same JP asset in both `seven_eventdata_10207` and `seven_eventdata_10209`. With `bundle_scopes: ["seven_eventdata_10207", "seven_eventdata_10209"]`, both events translate cleanly just like PC XUnity!

---

## User Review Required

> [!IMPORTANT]
> Please confirm or adjust these **four design decisions** before implementation begins:
>
> 1. **CI Strategy (Option A recommended):** Commit a compact `compiler/data/texture_bundle_catalog.json` (~20–30 KB) generated from `D:\CDN`, **AND** add opt-in `--fetch-cdn-texture-scopes` to weekly `Pack CI` (fetching only `seven2_assetmanifest` + brand-new unseen event bundles ~5 MB/month into `/tmp/eris-cache`) so Event 105+ works automatically without manual catalog PRs. Prefer **Option A (Hybrid)** or **Option B (Static Catalog Only)**?
> 2. **Unmodified JP Dumps in `Texture/` Root (115 files):** When `AutoTranslatorConfig.ini` has `LoadUnmodifiedTextures=False` and CDN comparison proves a `Texture/` root duplicate file has `< 1.5` RMS difference from stock JP (0.00% pixels changed), should the compiler **omit** those 115 unmodified dumps from `textures-index.json` (saving bandwidth/cache & eliminating root-vs-Event collisions), or keep them with lowest priority? *(Recommendation: omit verified-unmodified root dumps when `LoadUnmodifiedTextures=False`, and always deduplicate same `(stem, xunity_hash)` preferring `Event/<N>/` over root.)*
> 3. **Shared JP Art (`Btn_EvGacha`, `Btn_SubContents_lock*`):** Should a single translated PNG whose JP source asset is bit-for-bit identical across multiple CDN bundles (e.g., `Btn_EvGacha [09710D8B09]` across 8 events including Event 104 / `10222`, and generic `"Mini content"` `Btn_SubContents_lockBack` across `10207` and `10209`) receive **all** matching CDN bundle scopes in `bundle_scopes` (matching PC XUnity behavior 1:1)? *(Recommendation: Yes!)*
> 4. **Runtime `bundle_hook.cpp` Scope Coverage:** Confirm whether we should also hook `AssetBundle.LoadAllAssetsAsync` / `LoadAssetWithSubAssets` (sync) alongside existing `LoadAsset*` / `LoadAllAssets` hooks in `bundle_hook.cpp`, and keep `schema_version: 1` backwards-compatible for `textures-index.json` (making `bundle_scopes` + `scope_mutable` additive fields while keeping `bundle_scope` populated for legacy readers). *(Recommendation: Yes to both.)*

---

## Proposed Changes

### Component 1: CDN Texture-Bundle Catalog & Delta Fetcher (`compiler/`)

#### [NEW] `compiler/eris_compiler/cdn_texture_catalog.py`
Encapsulates all JP CDN bundle-to-texture indexing, Kyouka manifest reading, and Re-TL variant-to-CDN resolution:
- **Catalog Schema (`compiler/data/texture_bundle_catalog.json`, `schema_version: 1`):**
  ```json
  {
    "schema_version": 1,
    "truth_version": "10071920",
    "generated_from": "D:\\CDN",
    "mutable_bundles": [
      "abyss_abyss_logo",
      "clanbattle_clanbattle_logo",
      "dungeon_spdungeon_logo",
      "icon_logo_secret_dungeon_end",
      "icon_logo_secret_dungeon_teaser"
    ],
    "bundles": {
      "seven_eventdata_10222": {
        "manifest": "seven2_assetmanifest",
        "raw_path": "a/seven_eventdata_10222.unity3d",
        "textures": {
          "Btn_EvGacha": {"width": 256, "height": 256, "jp_group": "sha256_12hex", "jp_sig8": "..."},
          "Btn_EvQuest": {"width": 512, "height": 256, "jp_group": "sha256_12hex", "jp_sig8": "..."},
          "event_logo_00000": {"width": 512, "height": 512, "jp_group": "sha256_12hex", "jp_sig8": "..."}
        }
      }
    },
    "variant_bindings": {
      "event_logo_00000": {
        "D18407C642": {
          "bundle_scopes": ["seven_eventdata_10222"],
          "source": "cdn_verified"
        }
      },
      "Btn_EvGacha": {
        "09710D8B09": {
          "bundle_scopes": [
            "seven_eventdata_10202", "seven_eventdata_10203", "seven_eventdata_10204",
            "seven_eventdata_10205", "seven_eventdata_10206", "seven_eventdata_10207",
            "seven_eventdata_10209", "seven_eventdata_10222"
          ],
          "source": "cdn_jp_group"
        }
      }
    },
    "unmodified_root_sha256": ["..."]
  }
  ```
- **CDN Scanning (`build_catalog_from_cdn`):**
  - Reads `manifests/<latest>/*_assetmanifest` (or optional `--kyouka-bundles-json` from `Kyouka-Asset-Explorer --list-bundles --json`) to discover canonical CDN `raw_path`s for duplicate-bearing manifest groups (`seven2`, `abyss2`, `clanbattle2`, `dungeon2`, `invasion2`, `icon2` logo bundles, plus any bundle containing `DuplicateTextureNames`).
  - Uses `UnityPy` to inspect `Texture2D` assets inside each bundle: records `(bundle_scope, texture_name, width, height, jp_group_hash, jp_sig8)` where `jp_group_hash` is the SHA-256 prefix of `d.get_image_data()` (identifying bit-for-bit identical JP textures shared across bundles!).
- **Deterministic Re-TL Variant-to-Bundle Resolution (`resolve_retl_variants`):**
  1. **Folder-consensus event ID resolution (with CDN verification):** For each `Texture/Event/<N>` folder (including subfolders like `Event/83/New folder`), determine its canonical 5-digit JP event ID (`10201..10222+`) by combining sibling filename event IDs and 32×32 visual consensus across the folder's `DuplicateTextureNames` textures against `seven_eventdata_<id>` / `seven_eventstorytop_<id>` JP textures in the CDN catalog. Once locked, **every** `DuplicateTextureNames` file in that folder automatically maps to the exact CDN bundle that contains that `Texture2D` name (`seven_eventdata_<id>` or `seven_eventstorytop_<id>`), **plus** any other CDN bundles sharing the exact same `jp_group` hash!
  2. **Root/Unorganized file resolution:** Single-bundle textures bind directly to their bundle (`scope_mutable: true`); multi-bundle root files resolve via 32×32 RGBA L1 distance + margin, with unmodified JP dumps (`rms < 1.5`) recorded when `LoadUnmodifiedTextures=False`.
- **Opt-In Live CDN Delta Fetch (`fetch_cdn_delta_bundles`):**
  - Reuses `extractors.py`'s Akamai CDN URL scheme (`seven2_assetmanifest` + `pool/AssetBundles/<tok[:2]>/<tok>`), downloading ONLY brand-new `seven_eventdata_*` / `seven_eventstorytop_*` bundles absent from the committed catalog, verified by MD5 + size and cached under `cache_dir / "cdn_texture_scopes" / truth_version /`. Non-fatal on network failure.

#### [NEW] `compiler/data/texture_bundle_catalog.json`
Initial verified catalog generated from `D:\CDN` (`TruthVersion 10071920`) and `c:\[Gacha]\PriconneRe-TL`.

---

### Component 2: Compiler Texture Builder, CLI, Packager & Validator (`compiler/`)

#### [MODIFY] `compiler/eris_compiler/builders/textures.py`
- Parse `en.parents[1] / "config/AutoTranslatorConfig.ini"` (`DuplicateTextureNames`, `TextureHashDataPattern`, `LoadUnmodifiedTextures`).
- Skip `Texture/` root `Atlas*` files matching `TextureHashDataPattern` when their stem is an atlas or `(Fixup)` variant.
- Deduplicate non-`DuplicateTextureNames` multi-file stems via `_tex2d_priority()` into `index["textures"]`.
- Route all `DuplicateTextureNames` stems with **`>= 1`** file into `index["duplicates"][name]` (never `index["textures"]`).
- Deduplicate same `(stem, xunity_hash)` collisions preferring organized folders over root; omit verified unmodified root dumps when `LoadUnmodifiedTextures=False`.
- Emit `bundle_scopes` (list of canonical CDN bundle scopes), `scope_mutable` (bool), `scope_source`, optional `jp_sig8`, and legacy-compatible `bundle_scope`.

#### [MODIFY] `compiler/eris_compiler/config.py`, `cli.py`, `packager.py`
- Add `eris-compile refresh-texture-catalog --cdn-dir ... --retl-dir ... --out ... [--kyouka-bundles-json ...]`.
- Add `--texture-catalog`, `--cdn-dir`, and `--fetch-cdn-texture-scopes` options to `eris-compile build`.
- Emit full disambiguation metrics in `build-report.json`.

#### [MODIFY] `compiler/eris_compiler/validator.py`
- Allow `len(variants) >= 1` for `duplicates`.
- Validate `bundle_scopes`, `scope_mutable`, optional `jp_sig8`, and non-overlapping immutable scopes per stem.

#### [MODIFY] `.github/workflows/pack-ci.yml`
- Pass `--fetch-cdn-texture-scopes` in `build-en-pack` when `SKIP_TEXTURES != true`.
- Add post-build assertions for `textures-index.json` (zero `Atlas*` in `duplicates`, single-variant `DuplicateTextureNames` kept in `duplicates`).

---

### Component 3: C++ Runtime Disambiguation & Bundle Scope Tagging (`runtime/`)

#### [MODIFY] `runtime/src/data/texture_index.h` & `runtime/src/data/texture_index.cpp`
- Extend `ImageAsset` with `std::vector<std::string> bundleScopes`, `bool scopeMutable = false`, `bool hasJpSignature = false`, `Sig8 jpSignature{}`.
- Relax `yyjson_arr_size(v) < 2` → `< 1` in `TextureIndex::Parse` and preserve backwards compatibility with legacy indexes lacking `bundle_scopes`.
- Remove legacy `event_<digits>` → `event/<digits>` mangling in `BundleScope()`.
- Implement `ResolveByScope(variants, scope)`:
  - Unique immutable match → immediate `bundle_scope` accept (**0 GPU cost**).
  - Mutable match(es) → `sig8` confirmation restricted to matching scope variants (`jpSignature` preferred when present; `reason="scope_sig8"`).
  - Scope miss with all variants scoped → immediate `scope_miss` reject to stock JP (**0 GPU cost**).
  - Scope miss with uncataloged variants → `sig8` restricted to uncataloged variants only.
  - Empty live scope → conservative `sig8_fallback`.
- Remove all hardcoded C++ texture/bundle hacks (`obj_texture`, `event_logo_00000`, `Btn_SubContents_lockBack`).

#### [MODIFY] `runtime/src/unity/texture_manager.cpp`
- Relax `rows.size() < 2` → `< 1` in `Duplicate()`.
- Invoke `ResolveByScope()` *before* `Dimensions()` / `ReadThumbnail()`, bypassing GPU readback completely on deterministic `bundle_scope` hits and `scope_miss` rejections.

#### [MODIFY] `runtime/src/hooks/bundle_hook.cpp`
- Also hook `AssetBundle.LoadAllAssetsAsync(System.Type)` and `AssetBundle.LoadAssetWithSubAssets(System.String, System.Type)` (when present) to ensure complete `TextureScope` coverage across all Unity AssetBundle load paths.

---

## Verification Plan

### Automated Tests
1. `pytest compiler/tests -v` — unit tests for `AutoTranslatorConfig.ini` parsing, single-variant duplicates, Atlas/non-dup cleanup, root-dump omission, CDN catalog builder, delta fetcher, and pack validator.
2. `cmake -S runtime -B build-test -DCMAKE_BUILD_TYPE=Debug -DERIS_BUILD_TESTS=ON && cmake --build build-test --target test_phase4c test_translation_store --parallel && ctest --test-dir build-test --output-on-failure` — C++ unit tests for `ResolveByScope`, single-variant duplicates, immutable vs mutable bundles, `jp_sig8`, `scope_miss`, empty-scope fallback, and legacy index compatibility.
3. Real dry run against `D:\CDN` + `c:\[Gacha]\PriconneRe-TL`: `eris-compile refresh-texture-catalog` → `eris-compile build` → `eris-compile validate-pack`, verifying `build-report.json` metrics.

### Manual Verification (MuMu `#0` Android QA)
1. Event 104 (`seven_eventdata_10222` / `seven_eventstorytop_10222`) + Revival/Side Story (`10209` / `10201`): confirm `reason=bundle_scope` (0 GPU cost) for all event buttons/logos/bosses/story thumbs/`Btn_SubContents_lockBack`, and `reason=scope_miss` on untranslated events.
2. Active Clan Battle / Abyss / Secret Dungeon: confirm `reason=scope_sig8` for matching season logos and clean stock JP fallback on untranslated seasons.
