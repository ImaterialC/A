# Phase 4C W5 — Localify-Style Dual-Bar Progress & Cold-Boot Toast Implementation Plan

- **Date:** 2026-12-30 (WIB)
- **Author:** Lead Web AI (audited against `ImaterialC/Eris` `main@c3a8a6fbd64dac07712b700c3c8fea3e2a97053f`)
- **Roadmap Anchor:** `ImaterialC/A@903661dd9de8e1e32ed0b9106ce3eab3bd6029ae` (`Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`, Section 3 W5)
- **Target Scope:** Strictly `patcher/` (`patcher-core`, `app`, `game-bridge`) — **0% overlap** with active PR #27 (`runtime/` + `compiler/`), zero changes to `Archive/` or `Apk/`, and `runtime/` remains 100% platform-neutral.
- **Proposed Branch:** `feat/phase4c-w5-dual-bar-and-boot-toast` (single clean PR, 2 atomic commits: Commit 1 Dual-Bar Progress, Commit 2 Game-Bridge Boot Toast).

---

## 1. Goal & User-Visible Outcomes

1. **Localify-Style Dual-Bar Progress (`patcher-core` + `patcher/app`):**
   - Replace the single indeterminate `LinearProgressIndicator` + plain text line during translation pack installation/update (and app/runtime downloads) with a clean Astral Purple **Dual-Bar Progress Card**:
     - **Top Bar (Overall Stage):** `Stage X / Y` (e.g., `2 / 4 · Downloading Core` → `3 / 4 · Downloading Textures` → `4 / 4 · Extracting & Verifying`), determinate across the exact active stages of the operation.
     - **Bottom Bar (Active Step Detail):** Determinate byte progress during downloads (`18.4 / 42.8 MB · 43%`) and determinate file-counter progress during extraction / verification / SAF sync (`1,240 / 2,380 files`, matching the Localify `43/113` pattern), falling back gracefully to indeterminate only when a step has no known total (e.g., fetching `eris-pack.json` or initial SAF directory walk).
   - Eliminates "is it frozen?" anxiety during large Full Stories (`~43 MB`, `2,367` Android bundles) + Textures (`~10 MB`) downloads, extraction, and Internal Storage Mode `ProviderMirror` commits.

2. **Non-Blocking Cold-Boot Confirmation Pill (`patcher/game-bridge`):**
   - Display a sleek, non-blocking, touch-passthrough dark rounded pill at the bottom of the screen when Priconne JP starts with `liberis.so` (e.g., `liberis.so loaded.` + active pack version badge when readable, or a clear warning pill if `System.loadLibrary("eris")` failed).
   - Confirm immediately on screen that Eris attached cleanly without needing to open `eris.log`, while adding **zero** Android permissions, **zero** `runtime/` platform coupling, and **zero** blocking delay to Unity startup.

---

## 2. Architecture & Verified Codebase Constraints

### A. Verified Gaps in Current `patcher/` (`main@c3a8a6fb`)
1. **`PackInstaller.kt`:** `TierDownloader.downloadVerified(...)` already accepts `onProgress: (downloadedBytes: Long, totalBytes: Long) -> Unit`, but `PackInstaller.installFromRemote` never passes it; `extractAndPruneTier` tracks `extractedCount` and knows `newChecksums.size` / `tier.fileCount`, but emits no progress events.
2. **`StorageAccessManager.kt` & `ProviderMirror.kt`:** `install(...)` only accepts `log: (String) -> Unit`. In `INTERNAL_PROVIDER` mode, `ProviderMirror.snapshot(target)` and `ProviderMirror.commit(target)` copy/diff thousands of files silently with only two coarse log strings.
3. **`ErisApp.kt` & `ErisAppViewModel.kt`:** `ErisApp.kt` renders a single indeterminate `LinearProgressIndicator` + `vm.progress: String`. `AppSelfUpdater` and `repatchInstalledGame` only emit percentage strings (`"Downloading ... (42%)"`).
4. **`game-bridge` (`ErisApplication.java`) & `DexInjector.kt`:**
   - `game-bridge` compiles **pure Java 17 against `android.jar` only** (zero AndroidX, zero Kotlin stdlib, zero `res/` resources because only `eris-bridge.dex` is injected into Priconne JP).
   - `DexInjector.kt` enforces `MAX_BRIDGE_DEX_BYTES = 256 * 1024L` and `descriptors.all { it.startsWith("Ldev/imaterial/cornelia/eris/bridge/") }`. Every new helper/inner class in `game-bridge` MUST stay inside `dev.imaterial.cornelia.eris.bridge`.
   - `DexInjector` already refreshes `eris-bridge.dex` in-place automatically during 1-tap `Repatch Priconne JP` whenever the DEX bytes differ.

### B. Why Android 11–15 Requires an In-Activity DecorView Pill (Not `Toast.setView`)
- Starting in Android 11 (API 30) and strictly enforced on Android 12–15 (Priconne JP v330 targets modern SDKs), custom `Toast.setView(...)` is deprecated/restricted and standard `Toast.makeText(...)` forces the host app icon (Priconne JP) with limited styling.
- Because `ErisApplication` runs inside Priconne JP's own main process, it can attach a **non-focusable, non-clickable, touch-passthrough overlay View** directly to the first resumed Activity's `window.decorView` via a **one-shot `Application.ActivityLifecycleCallbacks`**:
  - Zero `SYSTEM_ALERT_WINDOW` or `POST_NOTIFICATIONS` permissions needed.
  - Full control over the Astral Purple dark pill styling, rounded corners, Eris star/emblem badge (drawn programmatically via Android `Canvas` / `Path` — zero `res/` dependency, ~2 KB bytecode), fade-in/fade-out animation (~3s total), and automatic cleanup + `unregisterActivityLifecycleCallbacks` so zero `Activity` references leak.
  - Wrapped in `try/catch (Throwable)` with graceful fallback to standard `Toast.makeText` (or log-only) so a cosmetic boot pill can **never** disrupt Unity or crash Priconne JP.

---

## 3. Proposed File-by-File Changes

### Component 1: Dual-Bar Progress (`patcher-core` + `patcher/app`)

#### [NEW] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/PackProgress.kt`
Pure JVM progress data contract shared by `PackInstaller`, `StorageAccessManager`, and `ErisAppViewModel`:
```kotlin
enum class PackProgressUnit { BYTES, FILES, NONE }

data class PackProgress(
    val title: String,              // e.g. "Installing translation pack" / "Updating Eris"
    val stageIndex: Int,            // 1-based current stage
    val stageTotal: Int,            // total planned stages (>= stageIndex)
    val stageLabel: String,         // e.g. "Downloading Core", "Extracting Core", "Syncing to Priconne"
    val detailCurrent: Long = 0L,   // bytes downloaded or files processed
    val detailTotal: Long = 0L,     // <= 0 => indeterminate bottom bar
    val detailUnit: PackProgressUnit = PackProgressUnit.NONE,
    val detailText: String = "",    // optional short file/archive label
)
```

#### [MODIFY] `patcher/patcher-core/src/main/kotlin/dev/imaterial/cornelia/eris/core/pack/PackInstaller.kt`
- Add optional `onProgress: (PackProgress) -> Unit = {}` parameter (default no-op, 100% backward-compatible with `patcher-cli` and existing tests) to `installFromRemote(...)` and `installFromLocalDir(...)`.
- Compute exact `stageTotal` dynamically once the manifest is parsed (e.g., `Fetch manifest` + `[Download Core]` + `[Download Textures]` + `[Extract Core]` + `[Extract Textures]` + `Finalize manifest`, skipping unchanged tiers so stage numbers advance monotonically without dead jumps).
- Wire `TierDownloader.downloadVerified(..., onProgress = ...)` with lightweight throttling (emit on >= 256 KB delta, >= 75 ms interval, or completion) into `PackProgress(detailUnit = BYTES)`.
- Inside `extractAndPruneTier(...)`, compute `totalEntries = newChecksums.size` (fallback to `tier.fileCount`) and emit throttled `PackProgress(detailUnit = FILES)` as entries extract and verify (`extractedCount / totalEntries`), plus a final commit tick.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/storage/ProviderMirror.kt` & `StorageAccessManager.kt`
- Extend `ProviderMirror.snapshot(...)` and `ProviderMirror.commit(...)` with optional `onProgress: (current: Long, total: Long, detail: String) -> Unit = { _, _, _ -> }`:
  - `snapshot`: indeterminate file count while walking SAF tree (`current = filesRead`, `total = 0`).
  - `commit`: pre-compute exact changed + deleted file list first, then emit determinate `synced / totalChanges` progress (`detailUnit = FILES`).
- Update `StorageAccessManager.install(...)` to accept `onProgress: (PackProgress) -> Unit = {}` and offset `stageIndex`/`stageTotal` cleanly when `local.isNotEmpty()` (local import copy stage) and/or `mirror != null` (`Snapshot` + `Commit` stages) are active, while keeping `logger` intact.

#### [MODIFY] `patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/ErisAppViewModel.kt`, `AppSelfUpdater.kt`, `ErisApp.kt`, and `[NEW] DualProgressCard.kt`
- Add `var taskProgress by mutableStateOf<PackProgress?>(null)` in `ErisAppViewModel` (reset to `null` in `work(...)`'s `finally` block).
- Wire structured `PackProgress` updates in:
  1. `install(local)` (remote & local pack installs — full dual-bar bytes + files)
  2. `startAppSelfUpdate(release)` (3 stages: `1/3 Download APK` [BYTES] → `2/3 Verify signature & version` → `3/3 Start Android installer`)
  3. `repatchInstalledGame(remoteRuntimeRelease)` (when downloading remote `liberis.so`: `1/2 Download liberis.so` [BYTES] → `2/2 Verify 16 KB ELF`)
- Add `[NEW] patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/components/DualProgressCard.kt`:
  - Astral Purple themed `Card` (`RoundedCornerShape(18.dp)`) displaying:
    - Top header row: `taskProgress.title` + monospace stage counter `Stage X / Y`
    - **Bar 1 (Overall Stage):** Smooth determinate `LinearProgressIndicator` (`stageIndex / stageTotal`, or blended sub-stage fraction so the top bar glides smoothly while the bottom bar fills!)
    - Detail row: `stageLabel` on the left + right-aligned monospace counter (`43 / 113 files` or `18.4 / 42.8 MB`)
    - **Bar 2 (Step Detail):** Determinate `LinearProgressIndicator` when `detailTotal > 0` (indeterminate otherwise), plus optional single-line `detailText` (`TextOverflow.Ellipsis`).
- In `ErisApp.kt`: when `!enabled`, render `DualProgressCard(tp)` whenever `vm.busy && vm.taskProgress != null`, falling back cleanly to the existing compact `LinearProgressIndicator` + text line for `PatchingService` or quick config/key operations.

---

### Component 2: Cold-Boot Confirmation Toast Pill (`patcher/game-bridge`)

#### [NEW] `patcher/game-bridge/src/bridge/java/dev/imaterial/cornelia/eris/bridge/ErisBootToast.java`
Pure `android.jar` Java 17 class inside `dev.imaterial.cornelia.eris.bridge`:
- API: `static void schedule(Application app, boolean runtimeLoaded, String primaryDir, String fallbackDir)`
- Behavior:
  1. Registers a one-shot `Application.ActivityLifecycleCallbacks` on `app` (guarding with an `AtomicBoolean shown` so it triggers at most once per cold process launch).
  2. Resolves optional pack version label on a short daemon thread (bounded <= 4 KB read of `<primaryDir>/translations/installed-state.json` or fallback, extracting `"version"` via lightweight string scan — zero JSON library needed, never blocks `attachBaseContext` or Unity's main thread).
  3. On `onActivityResumed(Activity activity)`:
     - Unregisters callbacks immediately to guarantee zero `Activity` memory leaks.
     - Posts onto `activity.getWindow().getDecorView()`:
       - Builds a compact horizontal pill (`LinearLayout`, `GradientDrawable` dark Astral Purple `#E61E1833` with 1dp `#80A78BFA` border — or dark crimson `#E63B1826` with `#80F87171` border if `!runtimeLoaded`, `24dp` corner radius, elevation `6dp`, `clickable=false`, `focusable=false`, `importantForAccessibility=NO`).
       - Left icon: lightweight 20dp custom `View` drawing Eris's 4-point astral star crest (`Canvas`/`Path`, matching Eris's `drawable/star.xml` colors `#FFCF85` + `#F798AF`, zero external resource IDs!).
       - Text: `"liberis.so loaded."` (or `"liberis.so loaded · <version>"` if available within 250ms; `"liberis.so failed to load"` on load error), single line, white `#F8EFFF`, `13sp`, crisp sans-serif.
       - Attaches to `FrameLayout` `decorView` with `Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL`, bottom margin `48dp` (+ bottom system bar inset when available via `WindowInsets`).
       - Animates `alpha 0f -> 1f` (220ms), holds `2800ms`, fades `1f -> 0f` (300ms), then removes itself cleanly from `decorView`.
     - On any unexpected `Throwable` (e.g., locked/unusual window type), safely falls back to `Toast.makeText(app, message, Toast.LENGTH_SHORT).show()` wrapped in its own `try/catch`.

#### [MODIFY] `patcher/game-bridge/src/bridge/java/dev/imaterial/cornelia/eris/bridge/ErisApplication.java`
- Record `private boolean mRuntimeLoaded;` and `private boolean mIsMainProcess;` in `attachBaseContext(...)`.
- Override `onCreate()` (after `super.onCreate()`): if `mIsMainProcess`, call `ErisBootToast.schedule(this, mRuntimeLoaded, ErisBootstrap.sPrimaryDir, ErisBootstrap.sFallbackDir)` wrapped in `try/catch (Throwable)`.

#### [OPTIONAL CHECK] `patcher/patcher-core/.../DexInjector.kt` & `patcher/app/verify_apk.py`
- Verify `eris-bridge.dex` stays well under `256 KB` and all class descriptors remain strictly under `Ldev/imaterial/cornelia/eris/bridge/` (so `DexInjector`'s existing in-place refresh works automatically on repatch).
- Note on `InstalledGame.kt`: Currently `RepatchWithBundled` detects runtime changes via `liberis.so` SHA-256 only. Because PR #27 already updates `liberis.so`, users repatching after PR #27 + W5 will automatically get the refreshed `eris-bridge.dex` too. Checking bridge DEX SHA in `InstalledGame` is deferred unless needed independently later.

---

## 4. Open Questions for Owner Sign-Off

1. **Toast Icon:** In `game-bridge` (which injects DEX only, no `res/`), drawing Eris's **Astral Star emblem** (`#FFCF85` + `#F798AF` via `Canvas`) keeps `eris-bridge.dex` tiny (~15 KB). Would you prefer that clean astral star emblem, or embedding a tiny compressed Eris chibi PNG byte array (~4–8 KB) inside `ErisBootToast`?
2. **Toast Text & Toggle:** Is `"liberis.so loaded."` (plus pack version if installed, e.g. `"liberis.so loaded · 2026.12.29"`) ideal, and should it stay always-on for W5 (simple, zero config changes) or also add a `show_boot_toast` toggle in Eris settings?
3. **Branching Strategy (Batching with PR #27 to Save Chores Quota):**
   - **Option A (Recommended):** Keep PR #27 (`runtime/` + `compiler/`) and W5 (`patcher/`) as **2 separate clean PRs**, or branch W5 directly off `main@c3a8a6fb` (after you push the 6 `List<T>` files on PR #27 via GitHub Desktop). That way both PRs run free GitHub Actions CI in parallel, and when you're ready for 1 combined MuMu QA session, Chores tests everything together!

---

## 5. Verification Plan

1. **Automated Host & CI Tests (`Patcher CI`):**
   - `:game-bridge:build :patcher-core:test :patcher-cli:shadowJar` — add focused unit tests in `PackManagerTest.kt` verifying `PackProgress` stage monotonicity, byte/file progress callbacks on local/mock installs, and `DexInjector` in-place refresh with the updated `eris-bridge.dex` (confirming all DEX descriptors remain under `Ldev/imaterial/cornelia/eris/bridge/` and size << 256 KB).
   - `:app:assembleRelease :app:testDebugUnitTest` (both Senbei and AGPL-free flavors) + `verify_apk.py` (R8 mapping + 16 KB alignment + signature).
2. **Combined Live MuMu `#0 Eris_Test` QA (Batched with PR #27 Gate B/C to Save Quota):**
   - Install new signed Eris APK → trigger `Review & update pack` (or `Reinstall`) → visually verify **Dual-Bar Progress Card** (`Stage X / Y` + `MB` download bar + `files` extraction bar) in Portrait & Landscape without UI jank.
   - Run 1-tap `Repatch Priconne JP` (verifying `Refreshed Eris bridge DEX` + new `liberis.so`) → cold-launch Priconne JP → verify the **dark Astral Purple bottom pill (`liberis.so loaded.`)** appears cleanly over the launch screen, does not block touches, fades out cleanly after ~3s, and leaves zero crashes in `logcat`.
