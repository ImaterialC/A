# Phase 4C — Full-Repo Remote GitHub Textures, Duplicate-Name Disambiguation, AlphaSwap, and Remaining Repo Modules Plan

- **Date:** 2026-12-30 (WIB)
- **Urgency:** **CRITICAL (Event 104 Deadline)** — Duplicate texture-name disambiguation MUST be implemented and live-verified on MuMu `#0` before the current Priconne JP event (`Event/104`, Happy Team M.I.C.) ends at the turn of January.
- **Target Branch / Base:** Stack directly onto the existing `D:\Eris` branch `feat/phase4c-monster-detail-fonts` (already holding the 32 uncommitted Opsi A files on top of `main@e298c4925fff720453f77048a73430b7e0b66b42`) so all of Phase 4C ships in one consolidated verification & merge pass.
- **Upstream Corpus:** `ImaterialC/PriconneRe-TL` (`src/BepInEx/Translation/en/` — all 21 `Texture/` folders, all `Other/atlases/`, all `Other/Alpha/`, `Other/unit_names.txt`, `Text/` regex rules `r:`/`sr:`, and `src/BepInEx/config/{AutoTranslatorConfig.ini,local.alphaswap.cfg}`).

---

## 1. Pillar 1 (Priority #0) — Duplicate Texture Name Disambiguation (`Btn_EvQuest`, `event_logo_00000`, `obj_texture`, `quest_boss_01`, `story_thumb_*`, etc.)

### Problem & Reality
- `PriconneRe-TL` contains 55+ texture stems reused across 70+ events, Side Stories, Clan Battle, Abyss, and Secret Dungeon (`AutoTranslatorConfig.ini` `DuplicateTextureNames`), e.g.:
  - `Event/104/`: `Btn_EvQuest [12C8822BE0].png`, `Btn_EvStory [D881FB072B].png`, `event_logo_00000 [D18407C642].png`, `obj_texture [6264AE9874].png`, `quest_boss_01 [DDE530348A].png`
  - `Event/103 Uma/`: `Btn_EvQuest [47A2D01406].png`, `Btn_EvStory [5ABC174DF1].png`, `event_logo_00000 [B96D9CAD80].png`, `obj_texture [443F46F9A3].png`, `quest_boss_01 [81C4BDD49E].png`
- Previously, `compiler/eris_compiler/builders/textures.py` quarantined ALL multi-variant stems under `skip-ambiguous`, so NONE of them ever translated on Android.
- XUnity `[HASH]` values in `PriconneRe-TL` were generated on Windows (DXT5/BC7 + Windows libpng), so raw pixel/PNG byte hashes do NOT reliably match Android ASTC/ETC2 textures 1:1.

### Two-Layer Cross-Platform Disambiguation Architecture
1. **Layer 1 — Exact `AssetBundle` Scope (`(bundle_scope, texture_name)`):**
   - `runtime/src/hooks/bundle_hook.cpp` tracks `AssetBundle* -> logical_bundle_name` on `AssetBundle.LoadFromFile*` / `LoadFromFileAsync*` (matching the existing `AssetNameToCryptAtRelease` / cache-path tracker) and associates `Texture2D*` returned from `AssetBundle.LoadAsset*` / `LoadAllAssets*` (or loaded within an active bundle-load scope) with its normalized `bundle_scope`.
   - If a variant in `textures-index.json` carries a matching `bundle_scope` (exact or verified event/feature token match when unambiguously scoped), select it immediately with **zero GPU cost**.
2. **Layer 2 — Cross-Compression Visual Fingerprint Match (Zero-CDN Fallback Working Immediately on ALL 70+ Events + Event 104):**
   - At compile time (`compiler/eris_compiler/builders/textures.py`), **do NOT quarantine** multi-variant textures when emitting `textures-index.json`. Instead, for every duplicate-name variant (each PNG under a colliding clean stem), compute via `Pillow` (already a required dependency):
     - Exact `(width, height)` dimensions
     - A compact **downscaled RGBA visual signature** (e.g., `8×8` RGBA32 = 256 bytes quantized or compact hex/base64, plus border/alpha-weighted comparison) stored per variant in `textures-index.json`.
   - At runtime (`runtime/src/unity/texture_manager.cpp` + `texture_hook.cpp`), **strictly ONLY for textures whose clean name exists in `duplicate_textures` (`variants.size() > 1`)** and did not already resolve via Layer 1:
     - First filter candidates by exact `(width, height)` (`Texture.get_width()`, `Texture.get_height()`).
     - On the Unity main thread (once per unique `Texture2D` `m_CachedPtr`, cached thereafter so zero per-frame overhead), perform a single tiny GPU downsample (`RenderTexture.GetTemporary(8, 8, 0, ARGB32/Default)` → `Graphics.Blit(srcTex, rt)` → `RenderTexture.set_active(rt)` → `scratchTex.ReadPixels(0, 0, 8, 8)` → restore previous `RenderTexture.active` & `RenderTexture.ReleaseTemporary(rt)`).
     - Compute the normalized color/alpha distance (pure C++17 platform-neutral helper in `runtime/src/data/` or `modules/`, unit-tested on host!) between the live JP thumbnail and every same-dimension EN candidate.
     - **Strict Safety Gate (Zero Wrong-Event Bleed):** Accept the winning candidate ONLY if `best_distance <= max_threshold` AND `(second_best_distance - best_distance) >= min_margin` (when `>= 2` same-dimension candidates exist). If an untranslated future event appears, it fails the threshold/margin gate and stays cleanly in stock JP rather than flashing an old event's art!
     - Log a concise diagnostic `[Texture] dup name=%s scope=%s %dx%d -> %s (dist=%.3f margin=%.3f)` so QA immediately verifies exact discrimination on Event 104 vs Side Stories.

---

## 2. Pillar 2 — Full-Repo Remote GitHub Textures (Eliminating the 500 MB ZIP) + `AlphaSwap`

### Compiler (`compiler/`)
- Flip `texture_test_mode` to `false` in `compiler/profiles/priconne-retl-en.json` so **100% of `Texture/` (all 21 folders, still excluding `ForAMD/` and `.psd`/`.bak`), `Other/atlases/`, and `Other/Alpha/`** are indexed!
- Emit **`textures-index.json`** inside `core.zip` (referenced in `pack-checksums.core.json` and `eris-pack.json` `counts`/`capabilities`) containing:
  - `schema_version: 1`, `upstream_repo`, `upstream_commit`, `raw_host: "raw.githubusercontent.com"`, `raw_prefix: "<owner>/<repo>/<upstream_commit>/"`
  - `atlases`: clean stem → `{ path, sha256, size_bytes, json_file }` (keep tiny normalized `textures/Atlas/<stem>.json` UV files directly in `core.zip`!)
  - `textures`: unique clean stem → `{ path, sha256, size_bytes, width, height }`
  - `duplicates`: colliding clean stem → array of `{ id, path, sha256, size_bytes, width, height, xunity_hash, scope_hint, sig8 }`
  - `alpha`: `Other/Alpha/` entries → `{ stem, path, sha256, size_bytes, width, height }` (preserving `local.alphaswap.cfg` prefix rules + exact stem lookup)
- Keep `eris-pack-en-textures.zip` strictly optional (`--emit-textures-zip` or skipped when remote index mode is active in `Pack CI`) so `Pack CI` never uploads a 500 MB ZIP while still supporting local offline ZIPs if a user imports one.
- Update `docs/specs/eris-pack.schema.json` and `validator.py` cleanly while preserving `schema_version: 1` backwards compatibility.

### Android On-Demand Remote Fetch (`patcher/game-bridge/` + `runtime/`)
- Add `ErisAssetFetcher.java` inside `patcher/game-bridge/` (pure JDK `HttpURLConnection`, zero external dependencies, respects `ErisBootstrap` paths):
  - Enforces strict HTTPS host allowlist (`raw.githubusercontent.com` + verified `<owner>/<repo>/<40-hex-sha>/...` matching the installed `textures-index.json`, zero arbitrary hosts, zero `..` traversal).
  - Bounded background thread pool (e.g., 4 threads), deduplicated in-flight keys, streaming SHA-256 verification into `.part` + atomic rename into `<modDir>/translations/textures/...`.
  - Graceful offline cooldown (if network fails, backs off without stalling frames or spamming logs).
  - Invokes a registered JNI callback into `liberis.so` upon completion so `TextureManager` immediately marks that asset ready on disk.
- In `runtime/src/unity/texture_manager.{h,cpp}` + `runtime/src/hooks/texture_hook.cpp`:
  - **Hybrid Local-First Lookup:** Always check local `<modDir>/translations/textures/...` first (instant synchronous load, 100% offline!). If absent on disk but present in `textures-index.json` (and `enable_remote_textures` config is `true`, default `true`), return stock texture immediately (zero frame freeze!), enqueue async download via `ErisAssetFetcher`, and **hot-swap** tracked live `Material` / `UITexture` / `UIAtlas` weak handles on the Unity main thread as soon as the download completes!
  - **`AlphaSwap` (`Other/Alpha/`):** Hook `Material.SetTexture(string, Texture)` and `Material.SetTexture(int, Texture)` (plus `UITexture.set_mainTexture`) so `_AlphaTex` and secondary shader texture slots resolve against `alpha` entries cleanly without recursion.

### Patcher App (`patcher/core/` + `patcher/app/`)
- Update `PackInstaller` / `ErisAppViewModel` / `HomeScreen`:
  - Core install stays fast (~43 MB, bringing `textures-index.json` covering the entire repo).
  - Add per-file **Remote Texture Sync** actions using `textures-index.json` + `DualProgressCard`:
    - **Sync UI Atlases** (lightweight per-file sync of `atlases`, skipping unchanged SHA-256s)
    - **Download all textures offline** (optional full per-file sync with skip-existing SHA-256 & resume)
    - Automatic on-demand fetch while playing (`enable_remote_textures`, default `true` in `config.json` & Settings).

---

## 3. Pillar 3 — Complete Whole-Repo Text Modules (`mod_ui_regex` + `mod_unit_search_alias`)

1. **`mod_ui_regex` (Dynamic UI `r:`/`sr:` Translations):**
   - **Compiler (`compiler/`):** Export validated `r:` / `sr:` rules from `Text/` (excluding `Version.txt`, unsafe/invalid regexes, or unexpanded-backref templates) into `ui_regex.json` inside `core.zip`, each with its mandatory literal prefilter and `is_splitter` flag.
   - **Runtime (`runtime/src/modules/mod_ui_regex.{h,cpp}` + `ui_hook.cpp`):**
     - Platform-neutral C++17 module (`modules.mod_ui_regex.enabled`, default `true`), indexed by 2-char prefilter + bounded LRU cache + input length guard + placeholder parity/brace safety, invoked as a guarded fallback in `ui_hook.cpp` when exact `ui_paths` / `const_text` lookup misses on JP-bearing dynamic UI strings (e.g., `ダウンロード中 10.35%`, `あと3日有効`, Clan Battle damage logs).
2. **`mod_unit_search_alias` (`Other/unit_names.txt` Character Search by EN Name/Alias):**
   - **Compiler (`compiler/`):** Parse `Other/unit_names.txt` (`<JP>=<Alias1>;<Alias2>;...`) into `unit_aliases.json` inside `core.zip`.
   - **Runtime (`runtime/src/modules/mod_unit_search_alias.{h,cpp}` + typed hook):**
     - Platform-neutral C++17 matcher (`modules.mod_unit_search_alias.enabled`, default `true`, case-insensitive substring/prefix alias lookup mapping EN query → matching JP unit names/IDs) wired cleanly via typed IL2CPP search-filter probe (degrading safely to inert if target method signature is absent).
3. **Settings UI (`patcher/app/`):** Expose independent toggles & local resets for `mod_ui_regex`, `mod_unit_search_alias`, and `enable_remote_textures` alongside `mod_monster_detail` and `mod_story_instant_auto`.

---

## 4. Verification Gates (1 Consolidated Chores Run Tonight Before Event 104 Ends)

1. **Host & CI Tests:** CTest (ASan/UBSan covering `mod_monster_detail`, duplicate-texture visual signature & margin gating, `mod_ui_regex`, `mod_unit_search_alias`), Python pytest (compiler `textures-index.json` + `ui_regex.json` + `unit_aliases.json` + `UnityPy<1.26.0`), Kotlin unit tests, `Runtime CI`, `Pack CI`, and signed `Patcher CI`.
2. **Live MuMu `#0` Visual QA (Event 104 + Side Story + Tower of Luna):**
   - **Duplicate Texture Disambiguation (Event 104 vs Side Story):** Open active **Event 104** (Happy Team M.I.C.) AND an older **Side Story** event that shares `Btn_EvQuest` / `Btn_EvStory` / `event_logo_00000` / `obj_texture` / `quest_boss_01`. Verify:
     1. Event 104 renders Event 104's exact EN textures (fetched remotely on demand from GitHub raw CDN + SHA-256 cached on disk).
     2. Side Story renders its own matching EN texture (or stays cleanly JP if untranslated) — **NEVER** showing Event 104's art on a different event!
     3. `eris.log` confirms `[Texture] dup ...` exact discrimination + `AlphaSwap` (`_AlphaTex`) hits + zero crashes.
   - **Whole-Repo Text & Opsi A Visual Checks:** Tower of Luna `EX` (`260301`) & `779F` (`604701`) wide Monster Details + `►` arrows + dynamic UI regex + unit search alias + zero crash buffer lines.
