# Explorer UX Overhaul — Stage 2 Implementation Plan (`v1.0.114`)

**Title:** Built-In Preset Overhaul & `F1` Quick Guide Alignment  
**Target Repository:** `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`)  
**Baseline:** `origin/main` @ `c3d0ddde` (Stage 1 merged, `v1.0.113`; local checkout inspected on Stage 1 tip `ddb3218e` with identical `PRESETS`, `QUICK_GUIDE_SECTIONS`, and tests) -> **Target Version:** `1.0.114`  
**Census Evidence:** `D:\Kyouka-Reference\EXPLORER_UX_CENSUS_2026-12-09.md` (`d340e976`) + live read-only `resolve_preset_targets()` dry-run against `manifests/10071800` (49 manifests)  
**Content Boundary:** English-only specification containing filenames, regexes, manifest names, byte/file counts, and module contracts only; zero raw Japanese dialogue.

---

## Scope & Non-Negotiable Guardrails

1. **Preserve raw datamining anchor:** Original downloaded bytes remain primary; presets resolve and populate filters only (never auto-download), and users explicitly run **Preview Targets** and **Start Download**.
2. **Preserve Stage A CDB lock:** `Master Data (CDB) — Raw CDN acquisition` stays pinned at `PRESETS[0]` with `manifest_filter="assetmanifest"`, `assetbundle_filter=r"^masterdata_master_.*\.cdb(?:\.sig)?$"`, `target_family="cdb"`, `cdn="a/"`.
3. **Preserve capability typing:** `resolve_preset_capability()` (`src/preset_capabilities.py:156`) resolves strictly from typed metadata (`preset_type`, `preset_kind`, `target_family`, `cdn_path_filter`/`cdn`), never from display labels or regex heuristics.
4. **Non-destructive `user_presets.json` compatibility:** Saved user recipes live in `user_presets.json` (`src/preset_store.py`) and are appended dynamically after built-ins (`[dict(DELTA_PRESET), *builtins, *saved]`, `src/gui.py:817`). Removing or renaming built-in presets never mutates, deletes, or invalidates existing saved recipes.
5. **Filter-box discipline:**
   - Every `a/` Unity AssetBundle preset puts its anchored bundle regex strictly in `assetbundle_filter` and leaves `file_filter=""`.
   - Every `v/`/`b/`/`s/`/`m/` sound or movie preset puts its anchored filename regex strictly in `file_filter` and leaves `assetbundle_filter=""`.
6. **Zero scope creep into Stage 3:** This stage modifies built-in `PRESETS` + CLI preset narrowing (`src/cli.py`), `QUICK_GUIDE_SECTIONS` (`src/gui.py`), tests, and owning docs/version metadata only. No Download-tab widget redesign or Simple/Advanced drawer changes belong in Stage 2.

---

## 1. Live Dry-Run Audit of Current `PRESETS` (`src/cli.py`, `src/preset_resolver.py`)

### 1.1 Confirmed Regex Target Surface (`AssetBundle.name` vs `raw_path`)

Source inspection (`src/files/file_container.py:54-119`, `src/asset_bundle.py:102-117`, `src/files/sound_file.py:44-47`, `src/files/movie_file.py:43-46`, `src/files/cdb_file.py:41-55`) and live execution against `manifests/10071800` confirm:

- `FileContainer.get_files(pattern)` runs `re.compile(pattern).search(file.name)` against the **basename** (`file.name`), **never** against `file.raw_path`.
  - Example (`storydata2_assetmanifest` row 0): `sample.name == 'storydata_0000011.unity3d'`, while `sample.raw_path == 'a/storydata_0000011.unity3d'`.
  - Live proof on `storydata2_assetmanifest`: `get_files(r'^storydata_\d+\.unity3d$')` matches **9,541** files; `get_files(r'^a/storydata_')` matches **0** files.
- `filter_files_by_cdn_path(files, cdn)` checks `cdn_root_from_path(file.raw_path)` (`a/`, `v/`, `b/`, `s/`, `m/`).
- Therefore, all built-in preset regexes MUST anchor on the **basename prefix** (`^storydata_...`, `^bg_bg_`, `^se_`, `^cutin_`, etc.) and rely on `cdn` for CDN-root scoping.

### 1.2 Live `resolve_preset_targets()` Dry-Run Results on `manifests/10071800`

Read-only offline run across all **49 manifests** loaded from `manifests/10071800` (`47` asset sub-manifests + `soundmanifest` + `movie2manifest`) for every current `PRESETS[0..17]` entry in `src/cli.py:37-202`:

| Idx | Current Label | `cdn` | `manifest_filter` | `assetbundle_filter` / `file_filter` | Matched Manifest(s) | Files | Total MiB | Audit Verdict |
|---:|---|---|---|---|---|---:|---:|---|
| 00 | `Master Data (CDB) — Raw CDN acquisition` | `a/` | `assetmanifest` | `af=^masterdata_master_.*\.cdb(?:\.sig)?$` | `masterdata_assetmanifest` (3) | 3 | 136.71 | **Clean (Pin at `PRESETS[0]`)** |
| 01 | `Story / Dialog Visual Novel (storydata -> .json)` | `a/` | `story` | `af=storydata` | `storydata2_assetmanifest` (19,441) | 19,441 | 2,127.70 | **LEAKY (96.4% waste):** sweeps 9,900 non-dialogue files (`2,050.83 MiB`) including `storydata_spine_still_*` (2,223 / 722.93 MiB), `storydata_still_*` (3,232 / 714.73 MiB), `storydata_spine_*` (2,099 / 576.05 MiB), `storydata_fx_*` (187 / 20.36 MiB), `storydata_icon_*` (1,663 / 15.48 MiB), `storydata_movie_*` (477 / 1.17 MiB), `storydata_btl_*` (14), `storydata_custom_*` (5). Actual scripts (`^storydata_\d+\.unity3d$`) are only **9,541 files / 76.87 MiB**. |
| 02 | `Story Event Assets (hatsune)` | `a/` | `hatsune` | `af=""` | **NONE** | 0 | 0.00 | **BROKEN (`PresetResolutionError`):** zero manifests match `hatsune` in `10071800`. |
| 03 | `Side Stories / Permanent Event Archive (shiori)` | `a/` | `shiori` | `af=""` | **NONE** | 0 | 0.00 | **BROKEN (`PresetResolutionError`):** zero manifests match `shiori` in `10071800`. |
| 04 | `Story & Bond CG Illustrations (still)` | `a/` | `story\|bg` | `af=still` | `bg2_assetmanifest` (431), `storydata2_assetmanifest` (5,455) | 5,886 | 1,665.27 | **LEAKY (57.1% non-CG/mixed):** unanchored `still` sweeps **2,223 `storydata_spine_still_*` Spine rigs (722.93 MiB)** plus **431 `bg_still_unit_*` cards (227.60 MiB)** alongside the **3,232 static `storydata_still_*` CGs (714.73 MiB)**. |
| 05 | `Story & Menu Backgrounds (bg)` | `a/` | `bg` | `af=""` | `bg2_assetmanifest` (6,273) | 6,273 | 1,614.14 | **LEAKY:** empty `af` sweeps 635 non-background files (`241.96 MiB`): `bg_still_*` (431 / 227.60 MiB), `bg_*profilecard_*` (111 / 8.47 MiB), `bg_loading_*` (8), `bg_thumb_*` (72), etc. Pure `^bg_bg_` is **5,638 files / 1,372.18 MiB**. |
| 06 | `Character Voice Audio (v/ - vo_*)` | `v/` | `^soundmanifest$` | `ff=vo_` | `soundmanifest` (25,038) | 25,038 | 30,934.89 | **Unanchored (`vo_`) & massive (30.21 GiB):** 0 non-`^vo_` files today, but should anchor `^vo_` and explicitly warn about size (`vo_adv_*` alone is 27,361.81 MiB; `vo_cmn_*` is 1,297.68 MiB; `vo_btl_*` is 248.04 MiB). |
| 07 | `Background Music / BGM (b/ - bgm_*)` | `b/` | `^soundmanifest$` | `ff=bgm_` | `soundmanifest` (2,504) | 2,504 | 4,083.61 | **Unanchored (`bgm_`):** 0 non-`^bgm_` files in `b/` today; anchor `^bgm_`. |
| 08 | `Sound Effects / SE (s/ - se_*)` | `s/` | `^soundmanifest$` | `ff=se_` | `soundmanifest` (3,359) | 3,359 | 1,544.56 | **LEAKY:** unanchored `se_` matches **14 ambient loop files** (`4.15 MiB`) via substring `noise_` / `chophouse_` / `guildhouse_` (`amb_adv_bugs_noise_01.{acb,awb}`, `amb_adv_chophouse_01.{acb,awb}`, `amb_adv_guildhouse_mist_01.{acb,awb}`, `amb_adv_noise_filed_01.{acb,awb}`, `amb_adv_room_noise[_day|_night]_01.{acb,awb}`). Anchored `^se_` is **3,345 files / 1,540.41 MiB**. |
| 09 | `Video Cutscene / Union Burst (.usm)` | `m/` | `movie2manifest` | `ff=""` | `movie2manifest` (3,899) | 3,899 | 93,273.00 | **MONOLITHIC (91.09 GiB):** empty `ff` downloads every movie in the game (`story_*` 65,225.05 MiB, `view_gacha*` 11,329.11 MiB, `character_*` 9,046.99 MiB, `new_character_*` 4,706.97 MiB, `cutin_*` 993.47 MiB, `view_story*` 680.07 MiB, `event_*` 661.52 MiB, `title_customize_*`, `p_skill_*`, `arcade_*`, `wac_*`, `view_quest*`, `vote*`). |
| 10 | `Spine2D Chibi Animation Rig (spine)` | `a/` | `spine` | `af=""` | `spine2_assetmanifest` (8,563) | 8,563 | 856.36 | **Unanchored manifest & empty `af`:** anchor `^spine2_assetmanifest$` + `^spine_` (8,563/8,563 match). |
| 11 | `Guildhouse / Furniture (room) & MyPage (mypage)` | `a/` | `room\|mypage` | `af=""` | `room2_assetmanifest` (2,655) | 2,655 | 77.84 | **MISLEADING (partial zero-match):** zero manifests match `mypage` in `10071800` (only 2 files across `animation2`/`atlasngui2` contain `mypage`). Low bulk priority; browsable via Explorer `AssetBundles -> room`. |
| 12 | `UI & System Text (consttext)` | `a/` | `^consttext2_assetmanifest$` | `af=consttext_consttext` | `consttext2_assetmanifest` (1) | 1 | 0.19 | **Clean (tighten anchor to `^consttext_consttext\.unity3d$`).** |
| 13 | `NGUI UI Texture Atlases (atlasngui)` | `a/` | `^atlasngui2_assetmanifest$` | `af=atlasngui` | `atlasngui2_assetmanifest` (580) | 580 | 138.40 | **Clean (anchor `^atlasngui_`; 580/580 match).** |
| 14 | `Movie Subtitles (storydata_movie_)` | `a/` | `^storydata2_assetmanifest$` | `af=storydata_movie_` | `storydata2_assetmanifest` (477) | 477 | 1.17 | **Clean (anchor `^storydata_movie_`; 477/477 match).** |
| 15 | `Character Icons & Skill Icons (icon)` | `a/` | `^icon2_assetmanifest$` | `af=icon` | `icon2_assetmanifest` (20,056) | 20,056 | 305.03 | **Explorer-superseded:** 20,056 mostly character/item/thumb icons; character hunts now use Explorer `Unit / Icon` chip. |
| 16 | `Character Unit Sprites & Models (unit)` | `a/` | `^unit2_assetmanifest$` | `af=unit` | `unit2_assetmanifest` (5,466) | 5,466 | 288.41 | **Explorer-superseded:** 5,466 character unit bundles; character hunts now use Explorer `Unit / Icon` + Variant chips. |
| 17 | `All CDN Targets (* — clear filters)` | `*` | `__CUSTOM__` | `""` / `""` | manual / clear | — | — | **Clean (Pin at `PRESETS[-1]`)** |

---

## 2. Pruned, High-Demand Built-In `PRESETS` Catalog (`src/cli.py`)

### 2.1 Catalog Structure (18 -> 14 Built-In `PRESETS`; 19 -> 15 GUI Rows with `DELTA_PRESET`)

- **GUI Row 0 (Pinned Top, `src/gui.py`):** `DELTA_PRESET` — `Delta Update — New / Changed Content` (`cdn="Δ"`, `manifest_filter="__DELTA__"`, unchanged).
- **`PRESETS[0]` (Pinned Top of `PRESETS`):** `Master Data (CDB) — Raw CDN acquisition` (exact Stage A contract preserved).
- **`PRESETS[1..12]` (12 High-Demand, Anchored, Non-Leaky Bulk Categories):**
  - Translation & UI bulk (`a/`, 4 entries): Story Dialogue Scripts, Movie Subtitles, UI & System Text, NGUI UI Texture Atlases.
  - Visual & Rig bulk (`a/`, 3 entries): Story & Bond CG Illustrations, Visual Novel Backgrounds, Spine2D Chibi Rigs.
  - Audio bulk (`v/`, `b/`, `s/`, 3 entries): Character Voice Audio, Background Music / BGM, Sound Effects / SE.
  - Video bulk (`m/`, 2 entries replacing the 91.09 GiB monolith): Union Burst Cut-Ins (`^cutin_`) and Story Cutscene Videos (`^story_`).
- **`PRESETS[13]` (Pinned Bottom):** `All CDN Targets (* — clear filters)` (`cdn="*"`, `manifest_filter="__CUSTOM__"`).

### 2.2 Verified Live Dry-Run Matrix on `manifests/10071800`

Every non-custom entry below was verified offline with `resolve_preset_targets()` and `resolve_preset_capability()` against `manifests/10071800`:

| Idx | Proposed Label | `cdn` | Capability | `manifest_filter` | `assetbundle_filter` | `file_filter` | Verified Manifest | Verified Files | Verified Bytes | Verified MiB |
|---:|---|---|---|---|---|---|---|---:|---:|---:|
| 00 | `Master Data (CDB) — Raw CDN acquisition` | `a/` | `cdb` | `assetmanifest` | `^masterdata_master_.*\.cdb(?:\.sig)?$` | `""` | `masterdata_assetmanifest` | 3 | 143,351,795 | 136.71 |
| 01 | `Story Dialogue Scripts (storydata -> .json)` | `a/` | `asset_bundle` | `^storydata2_assetmanifest$` | `^storydata_\d+\.unity3d$` | `""` | `storydata2_assetmanifest` | 9,541 | 80,607,870 | 76.87 |
| 02 | `Movie Subtitles (storydata_movie_)` | `a/` | `asset_bundle` | `^storydata2_assetmanifest$` | `^storydata_movie_` | `""` | `storydata2_assetmanifest` | 477 | 1,229,895 | 1.17 |
| 03 | `UI & System Text (consttext)` | `a/` | `asset_bundle` | `^consttext2_assetmanifest$` | `^consttext_consttext\.unity3d$` | `""` | `consttext2_assetmanifest` | 1 | 197,638 | 0.19 |
| 04 | `NGUI UI Texture Atlases (atlasngui)` | `a/` | `asset_bundle` | `^atlasngui2_assetmanifest$` | `^atlasngui_` | `""` | `atlasngui2_assetmanifest` | 580 | 145,126,233 | 138.40 |
| 05 | `Story & Bond CG Illustrations (storydata_still_*)` | `a/` | `asset_bundle` | `^storydata2_assetmanifest$` | `^storydata_still_` | `""` | `storydata2_assetmanifest` | 3,232 | 749,453,083 | 714.73 |
| 06 | `Visual Novel Backgrounds (bg_bg_*)` | `a/` | `asset_bundle` | `^bg2_assetmanifest$` | `^bg_bg_` | `""` | `bg2_assetmanifest` | 5,638 | 1,438,835,550 | 1,372.18 |
| 07 | `Spine2D Chibi Rigs (spine)` | `a/` | `asset_bundle` | `^spine2_assetmanifest$` | `^spine_` | `""` | `spine2_assetmanifest` | 8,563 | 897,961,464 | 856.36 |
| 08 | `Character Voice Audio (v/ - vo_*)` | `v/` | `sound` | `^soundmanifest$` | `""` | `^vo_` | `soundmanifest` | 25,038 | 32,437,581,955 | 30,934.89 |
| 09 | `Background Music / BGM (b/ - bgm_*)` | `b/` | `sound` | `^soundmanifest$` | `""` | `^bgm_` | `soundmanifest` | 2,504 | 4,281,972,216 | 4,083.61 |
| 10 | `Sound Effects / SE (s/ - se_*)` | `s/` | `sound` | `^soundmanifest$` | `""` | `^se_` | `soundmanifest` | 3,345 | 1,615,237,792 | 1,540.41 |
| 11 | `Union Burst Cut-Ins (m/ - cutin_*)` | `m/` | `movie` | `^movie2manifest$` | `""` | `^cutin_` | `movie2manifest` | 375 | 1,041,729,376 | 993.47 |
| 12 | `Story Cutscene Videos (m/ - story_*)` | `m/` | `movie` | `^movie2manifest$` | `""` | `^story_` | `movie2manifest` | 1,057 | 68,393,420,928 | 65,225.05 |
| 13 | `All CDN Targets (* — clear filters)` | `*` | `custom` | `__CUSTOM__` | `""` | `""` | — | — | — | — |

**Leakage Elimination Summary (Verified on `10071800`):**
- **Story Dialogue Scripts:** `19,441 -> 9,541` files (**-2,050.83 MiB** / 27.7x smaller; 0 CG/Spine/icon/fx/subtitle leaks).
- **Story & Bond CG Illustrations:** `5,886 -> 3,232` files (**-950.54 MiB**; 0 `storydata_spine_still_*` rigs and 0 `bg_still_unit_*` cross-manifest leaks).
- **Visual Novel Backgrounds:** `6,273 -> 5,638` files (**-241.96 MiB**; 0 `bg_still_*`/profilecard/thumb leaks).
- **Sound Effects / SE:** `3,359 -> 3,345` files (**-4.15 MiB**; 0 `amb_adv_*noise*`/`amb_adv_chophouse*` ambient leaks).
- **Union Burst Cut-Ins (split from `movie2manifest`):** `3,899 -> 375` files (**-92,279.53 MiB** / 93.9x smaller than the old 91.09 GiB monolith).

### 2.3 Disposition of Removed Legacy Entries

| Removed Entry | Reason | Replacement Workflow |
|---|---|---|
| `Story Event Assets (hatsune)` | Broken (**0 matches** on `10071800`). | **Explorer** tab (`Event` chip + `Event Assets (event_)` folder + Event Registry) or **Delta Update** for newly added events. |
| `Side Stories / Permanent Event Archive (shiori)` | Broken (**0 matches** on `10071800`). | **Explorer** tab (`Event` chip / `event_shiori_teaser_` subgroup) or **Delta Update**. |
| `Guildhouse / Furniture (room) & MyPage (mypage)` | Misleading (`mypage` matches **0 manifests**); low bulk demand. | **Explorer** tab (`AssetBundles -> room`) or custom filter + saved recipe. |
| `Character Icons & Skill Icons (icon)` | High-cardinality (20,056 bundles) character/item pool; users overwhelmingly target specific characters. | **Explorer** tab (`Unit / Icon` chip + Variant chips) or Manifests tab / saved recipe. |
| `Character Unit Sprites & Models (unit)` | High-cardinality (5,466 bundles) character pool; users target specific characters/variants (`6*`, alts). | **Explorer** tab (`Unit / Icon` chip + Variant chips) or Manifests tab / saved recipe. |

### 2.4 Exact `desc` Strings (English-Only, Accurate Sizes & Guidance)

- `PRESETS[0]` (`Master Data (CDB)`): keep existing `desc` verbatim.
- `PRESETS[1]` (`Story Dialogue Scripts (storydata -> .json)`): `"ADV story dialogue script bundles only (~9,541 targets / ~76.9 MiB; excludes CGs, Spine, and movie subtitles). Pair with Storydata (.json) conversion."`
- `PRESETS[2]` (`Movie Subtitles (storydata_movie_)`): `"Anime and cutscene subtitle bundles from storydata2_assetmanifest (~477 targets / ~1.17 MiB). Enable Storydata (.json) or TextAssets (.txt) conversion to export .subtitle.json files."`
- `PRESETS[3]` (`UI & System Text (consttext)`): `"UI and system constant text bundle from consttext2_assetmanifest (~1 target / ~0.19 MiB). Tip: pair with the Text only content profile and TextAssets (.txt) conversion."`
- `PRESETS[4]` (`NGUI UI Texture Atlases (atlasngui)`): `"NGUI UI texture atlas bundles from atlasngui2_assetmanifest (~580 targets / ~138.4 MiB). Enable Images conversion to export sprite textures and .atlas.json metadata."`
- `PRESETS[5]` (`Story & Bond CG Illustrations (storydata_still_*)`): `"Static story and character bond CG illustrations only (~3,232 targets / ~714.7 MiB; excludes Spine animated stills). Enable Images (.png/.webp); use Explorer for one character."`
- `PRESETS[6]` (`Visual Novel Backgrounds (bg_bg_*)`): `"Story and menu background bundles only (~5,638 targets / ~1,372.2 MiB; excludes unit stills and profile cards). Enable Images (.png/.webp) conversion."`
- `PRESETS[7]` (`Spine2D Chibi Rigs (spine)`): `"2D chibi skeletal animation bundles from spine2_assetmanifest (~8,563 targets / ~856.4 MiB). Use the Spine tab to assemble .skel rigs, or use Explorer for a single character."`
- `PRESETS[8]` (`Character Voice Audio (v/ - vo_*)`): `"Story dialogue and character voice audio (.acb/.awb). Very large set (~25,038 targets / ~30.2 GiB): narrow File Filter (e.g. ^vo_cmn_ or Unit ID) or use Explorer for one character."`
- `PRESETS[9]` (`Background Music / BGM (b/ - bgm_*)`): `"Game background music (.acb/.awb) from soundmanifest (~2,504 targets / ~4.0 GiB). Enable Audio (.wav) and configure Audio Codec via Settings -> Auto-Detect to convert."`
- `PRESETS[10]` (`Sound Effects / SE (s/ - se_*)`): `"UI, battle, and cutscene sound effects (.acb/.awb; ~3,345 targets / ~1.5 GiB; excludes ambient loops). Enable Audio (.wav) with vgmstream-cli to convert."`
- `PRESETS[11]` (`Union Burst Cut-Ins (m/ - cutin_*)`): `"Character Union Burst cut-in videos (.usm) from movie2manifest (~375 targets / ~993.5 MiB). Enable Video (.mp4) with UsmToolkit to convert, or use Explorer for one character."`
- `PRESETS[12]` (`Story Cutscene Videos (m/ - story_*)`): `"Anime and story cutscene videos (.usm) from movie2manifest. Very large set (~1,057 targets / ~63.7 GiB): preview or add a File Filter first, or pick episodes in Explorer; subtitles live in Movie Subtitles."`
- `PRESETS[13]` (`All CDN Targets (* — clear filters)`): keep existing `desc` verbatim.

### 2.5 CLI `_preset_download_menu()` Hygiene Fixes (`src/cli.py:506-570`)

Inspection of `_preset_download_menu()` surfaced three latent defects that MUST be fixed alongside the new anchored presets:

1. **Dynamic menu bounds (`src/cli.py:514`):** Replace hardcoded `input("\nChoose a number [0-12]: ")` with `input(f"\nChoose a number [0-{len(PRESETS)}]: ")`.
2. **Valid manual manifest examples (`src/cli.py:524`):** Replace `Example manifests: bg, story, hatsune, shiori, spine, sound, movie` with `Example manifests: bg, storydata, event, spine, unit, icon, sound, movie`.
3. **Safe `$`-anchored extra-pattern composition (`src/cli.py:548-558`):**
   - Current code does `f"{assetbundle_filter}.*{extra}"`, which produces an **impossible regex** (`^storydata_\d+\.unity3d$.*1036`) when `assetbundle_filter` ends with `$`!
   - Add pure helper `_compose_preset_extra_filter(base_filter: str, extra: str) -> str`:
     - Validate `compile_filter(extra)` first (raising `ValueError` on malformed regex so CLI prints an error and returns without starting a download).
     - If `not base_filter`: return `extra`.
     - Return `f"(?=.*(?:{extra})){base_filter}"` (verified on `storydata2_assetmanifest`: `r"(?=.*(?:1036))^storydata_\d+\.unity3d$"` matches exact 14 Kyouka 1036 story scripts including `storydata_1036001.unity3d`..`storydata_1036012.unity3d` without breaking `$` anchoring or leaking stills/spines).
   - For `selected.get("target_family") == "cdb"`, skip the `extra` prompt (printing that Master Data CDB targets are locked to exact `.cdb`/`.sig` files) to match GUI Stage A CDB lock parity.

### 2.6 Non-Destructive `user_presets.json` & Capability Compatibility

- `src/preset_store.py` validates saved recipes independently via `_normalize_preset()` (`id`, `name`, `preset_kind`, `target_family`, `cdn_path_filter`, regex validation, bounds). It has zero dependency on built-in `PRESETS` labels or indices.
- `src/gui.py:_refresh_preset_entries()` builds `[dict(DELTA_PRESET), *builtins, *saved]`; existing saved user recipes keep loading verbatim with `preset_type="custom"` and resolving via `resolve_preset_capability()`.
- `src/preset_resolver.py:resolve_preset_targets()` requires no breaking API changes; `Manifest` entries continue checking `assetbundle_filter` while `SoundManifest`/`MovieManifest` entries continue checking `file_filter`.

---

## 3. Task-First `QUICK_GUIDE_SECTIONS` (`Help -> Quick Guide`, `F1` in `src/gui.py`)

### 3.1 Reordered Task-First Outline (8 Sections -> 16 `tk.Label` Widgets)

Rewrite `QUICK_GUIDE_SECTIONS` (`src/gui.py:253-313`) around the most frequent user goals in priority order, showcasing Stage 1 Explorer & Glossary Search Aliases alongside Delta Update, CDB, and the overhauled bulk presets:

| # | Section Heading | Core Task Covered | Backticked Preset Label(s) (Exact 1:1) |
|---:|---|---|---|
| 1 | `Find One Character or Event (Explorer Tab)` | Targeted Character (UB / Bond Story / CG / Unit / Spine / Voice) & Event hunts using Stage 1 search box (names, nicknames, Romaji/Kana, `s.kyouka`, `6* kyouka`, event title/ID), What facet chips (`All`, `UB / Char`, `Bond Story`, `CG / Still`, `Unit / Icon`, `Spine`, `Voice`, `Event`), Variant chips, `Send to Download`, and `Alias Inspector` / `Edit Aliases...` banner links. | *(none)* |
| 2 | `What's New After a Game Patch (Delta Update)` | Incremental patch workflow: `Include A/V`, Bundle Content + Download Options, `Run Delta Update`, paginated review/confirmation, `.kyouka_delta_state.json` persistence. | `` `Delta Update — New / Changed Content` `` |
| 3 | `Master Data (CDB) & Master DB Search` | Locked Stage A `.cdb`/`.sig` preview & download, read-only `0003.cdb` SQLite decode & non-Story text export (`0004.cdb`/`.sig` opaque), plus **Metadata** tab search, Candidate DB-to-CDN links, and `Export...`. | `` `Master Data (CDB) — Raw CDN acquisition` `` |
| 4 | `Bulk Translation & UI Assets (Download Presets)` | Double-click preset verification -> `Preview Targets` -> `Start Download` workflow + 4 translation/UI presets. | `` `Story Dialogue Scripts (storydata -> .json)` ``, `` `Movie Subtitles (storydata_movie_)` ``, `` `UI & System Text (consttext)` ``, `` `NGUI UI Texture Atlases (atlasngui)` `` |
| 5 | `Bulk CG Illustrations, Backgrounds & Spine Rigs` | Static CGs (excluding Spine stills), pure VN/menu backgrounds, and Spine2D rigs (+ Explorer pointers for single-character pulls). | `` `Story & Bond CG Illustrations (storydata_still_*)` ``, `` `Visual Novel Backgrounds (bg_bg_*)` ``, `` `Spine2D Chibi Rigs (spine)` `` |
| 6 | `Bulk Audio & Video Cutscenes (v/ b/ s/ m/)` | Voice, BGM, SE (`Settings -> Auto-Detect` for Audio Codec / `.wav`), Union Burst Cut-Ins, and Story Cutscene Videos (`Settings -> Auto-Detect` for Video Codec / `.mp4`; plain-text mention of Movie Subtitles without duplicate backticks). | `` `Character Voice Audio (v/ - vo_*)` ``, `` `Background Music / BGM (b/ - bgm_*)` ``, `` `Sound Effects / SE (s/ - se_*)` ``, `` `Union Burst Cut-Ins (m/ - cutin_*)` ``, `` `Story Cutscene Videos (m/ - story_*)` `` |
| 7 | `Custom Filters, Saved Recipes & Glossary Search Aliases` | Clear filters for custom RegEx/literal rules, save recipes to `user_presets.json`, inspect **Glossary -> Search Aliases** (Official Codenames, Built-in Aliases & Intents, User Aliases, Event Registry / DB with Candidate provenance), and edit/reload live via `Options -> Edit User Aliases (user_aliases.json)...` + `Options -> Reload Aliases`. | `` `All CDN Targets (* — clear filters)` `` |
| 8 | `Other Workspaces, Settings & Shortcuts` | Manifests, Preview, Converter, Spine, Failed (preserving valid raw files), Settings, hover tooltips, and `F1`. | *(none)* |

### 3.2 Strict Backtick & Localization Invariants

1. **Exact 1:1 backtick bijection:** `test_quick_guide_dialog.py` parses `re.findall(r"`([^`]+)`", all_body_text)`. Therefore, backticks inside `QUICK_GUIDE_SECTIONS` MUST wrap **ONLY** `DELTA_PRESET["label"]` and each `PRESETS[i]["label"]` — **never** filenames, paths, or query examples. Every one of the **15 labels** (`1` Delta + `14` built-ins) appears **exactly once** (`Counter(referenced) == {label: 1 for label in expected_labels}`).
2. **English-only:** Zero Indonesian legacy tokens (`terakhir`, `jalankan`, `pilih`, `bantuan`, `unduh`) and zero raw Japanese characters; verified against `test_gui_localization.py`.
3. **Dialog mechanics unchanged:** `_show_help()` (`src/gui.py:1318-1375`) keeps scalar `tk.Label` padding (`pady=5` / `pady=0`), `pack(pady=(0, 8))`, dialog-scoped `kyouka_quick_guide_<id>` scroll bindtag, and `<Destroy>` cleanup.

---

## 4. Test Impact Inventory, New Regressions, & Version/Doc Sync

### 4.1 Existing Test Couplings & Exact Required Updates

| Test File | Lines / Symbols Coupled | Exact Stage 2 Update |
|---|---|---|
| `tests/test_cdb_acquisition.py` | Lines `108-118`, `169-170`, `364-385` (`PRESETS[0]`, asserts `PRESETS[0]["manifest_filter"] == "assetmanifest"`) | **No breakage** because CDB stays pinned at `PRESETS[0]` with identical fields. Run as regression gate. |
| `tests/test_preset_resolver.py` | Lines `50-186` (synthetic `resolve_preset_targets` unit tests) | Existing synthetic tests stay valid; **add** non-leakage & live-catalog contract tests (see §4.2). |
| `tests/test_preset_capabilities_and_ui.py` | **Line `509-512`:** hardcoded `PRESETS[6]` (Sound) and `PRESETS[9]` (Movie) — will point to wrong presets after pruning!<br>**Lines `1907-1949`:** `expected_presets` hardcodes removed labels `"Character Icons & Skill Icons (icon)"` and `"Character Unit Sprites & Models (unit)"`, and uses `"atlasngui_ui.unity3d"` (still matches `^atlasngui_`).<br>Lines `130, 230, 1108, 1212, 1999, 2119` use dynamic lookups or `PRESETS[0]` (safe). | 1. Replace `PRESETS[6]` / `PRESETS[9]` at lines `510-511` with `next(p for p in PRESETS if p["cdn"] == "v/")` and `next(p for p in PRESETS if p["cdn"] == "m/")` (and `PRESETS[1]` via `p["cdn"] == "a/" and p.get("target_family") != "cdb"`).<br>2. Update lines `1907-1949` to verify the full Stage 2 built-in `PRESETS` contract (all 13 non-custom presets: capability kind, regex compilation, filter-box discipline, positive match + negative non-leakage rejection, and absence of `hatsune`, `shiori`, `mypage`, `card2_assetmanifest`, `icon`, `unit`). |
| `tests/test_gui_settings_and_presets.py` | **Lines `448-451`:** `next(i for i, preset in enumerate(PRESETS) if preset["label"].startswith("Video Cutscene"))` — will raise `StopIteration`!<br>**Line `617`:** `identify_row.return_value = "6"` (safe: index 6 is `Visual Novel Backgrounds`, not `__CUSTOM__`, though switching to a non-custom lookup is cleaner).<br>Lines `595, 630, 632` (`PRESETS[0]`, index `"2"`) remain valid. | Update line `449-450` to select a movie preset by typed metadata `preset["cdn"] == "m/"` (e.g. `Union Burst Cut-Ins (m/ - cutin_*)`), keeping the exact live-verification assertion intact. |
| `tests/test_quick_guide_dialog.py` | **Lines `14-23`:** `EXPECTED_SECTION_HEADINGS` (old 8 headings).<br>**Lines `208, 300`:** `len(created_tk_labels) == 16` / `len(tk_labels) == 16` (stays `16` for 8 sections).<br>**Lines `254-262`:** `test_quick_guide_preset_references_match_presets_and_delta_exactly` hardcodes `expected_counts["Movie Subtitles (storydata_movie_)"] = 2`. | 1. Update `EXPECTED_SECTION_HEADINGS` to the 8 new task-first headings.<br>2. Simplify line `260-262` to strict 1:1 `expected_counts = {label: 1 for label in expected_labels}` (no duplicate `= 2` exception needed!).<br>3. Add assertion verifying Explorer chips and `Glossary -> Search Aliases` appear in Section 1 / Section 7. |
| `tests/test_gui_localization.py` | Lines `44-62` (`test_quick_guide_and_presets_are_english_and_non_empty`) | Passes automatically on new English-only `PRESETS` and `QUICK_GUIDE_SECTIONS`; extend with a CJK/kana guard on `PRESETS` and `QUICK_GUIDE_SECTIONS` to enforce English-only contract permanently. |
| `tests/test_scroll_helper.py` | Lines `416-449` (`app2._preset_entries = [dict(DELTA_PRESET), ...]`, selects `"1"` CDB then `"0"` Delta) | **No breakage** (Delta=`0`, CDB=`1` preserved). Run as verification gate. |

### 4.2 New Non-Leakage & CLI Regression Tests to Add

1. **Built-in `PRESETS` structural & filter-box discipline test (`tests/test_preset_resolver.py`):**
   - `PRESETS[0]["target_family"] == "cdb"` and `PRESETS[-1]["manifest_filter"] == "__CUSTOM__"`.
   - Every `a/` preset has non-empty `assetbundle_filter`, empty `file_filter`, and valid regexes (none starting with `^a/`).
   - Every `v/`/`b/`/`s/`/`m/` preset has non-empty `file_filter`, empty `assetbundle_filter`, and valid regexes (none starting with `^[vbsm]/`).
   - Zero occurrences of broken legacy manifest filters (`hatsune`, `shiori`, `mypage`).
   - Every preset label is unique.
2. **Synthetic non-leakage matrix test (`tests/test_preset_resolver.py`):**
   - `Story Dialogue Scripts` matches `storydata_1036001.unity3d` and **rejects** `storydata_still_103600701.unity3d`, `storydata_spine_still_103600701.unity3d`, `storydata_spine_103601.unity3d`, `storydata_movie_180100301.unity3d`, `storydata_icon_1036001.unity3d`, `storydata_fx_01.unity3d`.
   - `Story & Bond CG Illustrations` matches `storydata_still_103600701.unity3d` and `storydata_still_8000000.unity3d`, and **rejects** `storydata_spine_still_103600701.unity3d` and `bg_still_unit_103631.unity3d` (and resolves only `storydata2_assetmanifest`, never `bg2_assetmanifest`).
   - `Visual Novel Backgrounds` matches `bg_bg_500001.unity3d` and **rejects** `bg_still_unit_103631.unity3d`, `bg_thumb_001.unity3d`, `bg_myprofilecard_001.unity3d`.
   - `Sound Effects / SE` matches `se_btl_hit_01.acb` under `s/` and **rejects** `amb_adv_bugs_noise_01.acb` and `amb_adv_chophouse_01.awb` under `s/`.
   - `Union Burst Cut-Ins` matches `cutin_103601.usm` and **rejects** `story_000044201.usm`, `character_103631_000001.usm`, `view_gacha_100001.usm`, `arcade_1001.usm`.
   - `Story Cutscene Videos` matches `story_000044201.usm` and `story_extra_00001.usm`, and **rejects** `cutin_103601.usm`, `view_story_chapter_2000.usm`, `event_1000101.usm`.
3. **CLI `_compose_preset_extra_filter()` & `_preset_download_menu()` tests (`tests/test_preset_resolver.py` or `tests/test_gui_settings_and_presets.py`):**
   - Narrowing `^storydata_\d+\.unity3d$` with `extra="1036"` matches `storydata_1036001.unity3d` and rejects `storydata_still_103600701.unity3d` and `storydata_1001001.unity3d`.
   - Invalid regex in `extra` raises `ValueError` cleanly.
   - Menu prompt reflects `f"[0-{len(PRESETS)}]"` dynamically and CDB preset skips the `extra` prompt.
4. **Non-destructive `user_presets.json` coexistence test (`tests/test_gui_settings_and_presets.py`):**
   - Loading a legacy user recipe whose saved filters reference removed built-in patterns (e.g. `icon2_assetmanifest` or `room2_assetmanifest`) succeeds cleanly alongside the new 14-item `PRESETS` catalog.

### 4.3 Version & Owning Documentation Sync (`1.0.113` -> `1.0.114`)

Per `AGENTS.md` versioning and ownership rules, update these exact 5 files in the same Stage 2 PR (re-checking live `main` immediately before promotion):

1. `src/__init__.py:1` — `__version__ = "1.0.114"`.
2. `README.md:3` — `**Version 1.0.114**` (and ensure quick workflow bullet mentions Explorer + Quick Target Presets + F1 Quick Guide concisely without duplicating ledger details).
3. `LEDGER.md:3` — `**Ledger revision:** 1.0.114`.
4. `IMPLEMENTATION_STATUS.md:18, 36, 44`:
   - Row `Manifest filters and target presets` (line 18): replace stale Wave 3A `icon`/`unit` note with Stage 2 (`1.0.114`) pruned 14-entry non-leaky anchored `PRESETS` catalog (zero-leakage `storydata`, `storydata_still_`, `bg_bg_`, `se_`, split `cutin_`/`story_` movie presets, removed broken `hatsune`/`shiori`/`mypage` and Explorer-superseded `icon`/`unit`).
   - Row `GUI, tooltips, CLI workflows` (line 36) & line 44 summary: update `Preset-First scrollable Quick Guide` -> `Task-First scrollable Quick Guide (Explorer, Delta, CDB, overhauled bulk presets, Glossary Search Aliases; 1:1 preset-verified)` and note Explorer UX Overhaul Stage 2 (`1.0.114`).
5. `docs/ledger/DELTA_AND_GUI.md:36-37, 81`:
   - Document the Stage 2 (`1.0.114`) 14-entry anchored built-in `PRESETS` contract (filter-box separation, pinned `DELTA_PRESET` + `PRESETS[0]` CDB + `PRESETS[-1]` `__CUSTOM__`, CLI `_compose_preset_extra_filter()` lookahead narrowing, non-destructive `user_presets.json` coexistence) and the Task-First `QUICK_GUIDE_SECTIONS` 1:1 backtick coverage contract.

---

## 5. Execution & Verification Sequence

1. **Branch from live `origin/main` (`c3d0ddde`):**
   - `git fetch origin && git checkout -b feat/explorer-ux-stage2-1.0.114 origin/main`
   - Confirm `src/__init__.py` is `1.0.113` before incrementing to `1.0.114`.
2. **Implement Stage 2 changes:**
   - Update `PRESETS`, `_compose_preset_extra_filter()`, and `_preset_download_menu()` in `src/cli.py`.
   - Rewrite `QUICK_GUIDE_SECTIONS` in `src/gui.py`.
   - Update existing test couplings and add new non-leakage/CLI/user-preset tests.
   - Sync `1.0.114` across `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, and `docs/ledger/DELTA_AND_GUI.md`.
3. **Run Verification Gates:**
   - Bytecode & version import check:
     `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py`
     `python -c "import src, src.gui; assert src.__version__ == '1.0.114'"`
   - Live read-only `manifests/10071800` dry-run confirming 13/13 non-custom `PRESETS` resolve with exact counts & 0 leaks.
   - Focused Stage 2 test suite (7 modules):
     `python -m unittest tests.test_preset_resolver tests.test_preset_capabilities_and_ui tests.test_gui_settings_and_presets tests.test_cdb_acquisition tests.test_quick_guide_dialog tests.test_gui_localization tests.test_scroll_helper -q`
   - Full discovery suite (CI-equivalent):
     `KYOUKA_STORY_SAMPLE_DIR=__nonexistent__ python -m unittest discover -s tests -q`
4. **Open focused PR & verify exact-head CI** on both `Validate (windows-latest)` and `Validate (ubuntu-latest)` before merge.
