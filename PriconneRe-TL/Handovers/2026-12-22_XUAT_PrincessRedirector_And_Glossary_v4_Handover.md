# Session Handover — `XUAT-for-Priconne` (`PrincessRedirector` v2.0.0), `PriconneRe-TL` PR `#128` (`Wyrm`/`Lily`), & Glossary v4 (Option B)

- **Date:** 2026-12-22
- **Role:** Lead Web AI (Tier 1) — `@task-delegator`, `@agent-delegator`, `@web-ai`, `@context-handover`
- **Owner Policy (CRITICAL — DO NOT VIOLATE):**
  - Durable docs (audits, blueprints, ledgers, specs) MUST live in the main repos (`ImaterialC/XUAT-for-Priconne/docs/` and alongside audited binaries in `ImaterialC/PriconneRe-TL/src/BepInEx/plugins/`), NOT solely in `ImaterialC/A` (`ImaterialC/A` is temporary coordination/mailbox only).
  - Never touch, reset, stash, pull, or overwrite the user's main local `PriconneRe-TL` worktree (it had 133 pre-existing deleted paths observed during Chores runs — use isolated temporary `git worktree` for all local Chores).
  - Real-program-first > synthetic test churn; enforce Auto-Merge Hard Gate (exact-head CI green required).

---

## 1. Pinned Repository State (Verified 2026-12-22)

| Repository | Branch / PR | Pinned Commit SHA | Key State |
| :--- | :--- | :--- | :--- |
| `ImaterialC/XUAT-for-Priconne` | `master` | `7630be708c7a0df8c2c02330fad6977e07520381` | Upstream XUAT `5.6.4` base + durable `docs/PRICONNE_FRAMEWORK_SPEC.md` & `docs/audits/2026-12-21_PrincessRedirector_IL_Audit.md`. |
| `ImaterialC/XUAT-for-Priconne` | `priconne/sandbox` | `9c83055a9ce2ab30115f5b14ba29c01731f03a8d` | **`PrincessRedirector` v2.0.0 COMPLETE** (`Priconne.Redirector.Core`, `PrincessRedirector`, `Priconne.Redirector.Tests`, `PrincessRedirector.sln`), 25/25 unit tests + real-bundle smoke test PASS. |
| `ImaterialC/PriconneRe-TL` | `master` | `4138fa240ba509d5d7ef4252053a40d3521afe84` | Glossary v3 (`437` entries, `163` voices, `251,174 B`, blob `848270fd`). Durable `PrincessRedirector` IL audit stored at `src/BepInEx/plugins/2026-12-21_PrincessRedirector_IL_Audit.md`. |
| `ImaterialC/PriconneRe-TL` | PR `#128` (`fix/rename-wurm-wyrm-riri-lily`) | `663d98c58725bacb91c3bbbbdd2aeaf4d60bfe79` | **OPEN — 3/4 CI PASS, 1/4 FAIL** (`Validate changed XUnity translations` job `157634179120`). Blocked on fixing `.github/scripts/validate_xunity.py` failures before merge. |
| `ImaterialC/A` | `main` | `4c8f627f4ebef2f44f87eef5e9fe6d1f568241f6` | Tempered Glossary v4 Plan 2 (`PriconneRe-TL/Plans/2026-12-22_Glossary_v4_OptionB_Architecture.md`), rename verification report (`43543c16`), Mimi/Misora Option B hold notices. |
| `ImaterialC/Leave-it-to-Mimi` | `main` | `62b33dc5135a29876789a653679554215f7bcf72` | **Owner decision:** Experimental — will restart from scratch; imposes zero v3 legacy constraints on Glossary v4. |
| `ImaterialC/Misora-Editor` | `main` | `5ba37cd74ba579b66f415dd0230f4d36be6ed577` | **Owner decision:** Experimental — will restart from scratch; imposes zero v3 legacy constraints on Glossary v4. |
| Local DB | `D:\A\Glossary\master_cdb_derived.db` | SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562` | 51 SQLite tables; authoritative for seasonal unit resolution. |

---

## 2. Completed Milestones (Do Not Repeat)

1. **`XUAT-for-Priconne` Sandbox & Blueprint Locked:**
   - Decided to keep all `src/Translators/*` (MTL support), NGUI + TextMesh hooks (Priconne active `[TextFrameworks]`), Atlas per-sprite replacement; trim non-IL2CPP loaders & Koikatsu projects.
   - Verified GPU-vendor hash drift root cause in `ComponentExtensions.cs` (`FromImageData` -> `ReadPixels` + `EncodeToPNGEx`).
   - Audited `PrincessRedirector.dll` (`12,800 B`, SHA-256 `c58bcd88...`), local cache SHA-1 scheme (`a/<SHA1(filename)>`), and full 2,496-file `RedirectedResources` platform census (2,492 Android `13`, 4 modern Win64 `19`).
2. **`PrincessRedirector` v2.0.0 Built & Verified (`priconne/sandbox` @ `9c83055a`):**
   - Zero `Assembly-CSharp.dll`, zero `System.Windows.Forms`, zero `classdata.tpk` dependency; NuGet `AssetsTools.NET 3.0.0`.
   - 4 `Cute.AssetManager` overloads + `DeleteFile` guard + opt-in 2-hook `AssetBundle.LoadFromFile*` trace/CRC guard.
   - `TargetPlatform in {5, 19}` zero-rewrite pass-through; atomic LZ4 sidecar cache (`BepInEx/cache/PrincessRedirector/`) for Android `13` bundles; truncation guard (`TotalFileSize` vs stream length).
   - Custom source-organized subfolders enabled by default (`FolderPriorityOrder = ., Manual, Global, *, Auto`), non-fatal first-wins duplicate resolution with `[PrincessRedirector:<Module>]` `USED`/`IGNORED` warnings, `Alt+R` live index reload.
   - Preserves `SanitizeStory` and `ForceStorySkipFontSize` (`fontSize = 17`).
   - Build output ready locally at `src\PrincessRedirector\bin\Release\net6.0\` (`PrincessRedirector.dll`, `Priconne.Redirector.Core.dll`, `AssetsTools.NET.dll`).
3. **`Wurm → Wyrm` & `Riri → Lily` Rename Executed (`PR #128` @ `663d98c5`):**
   - 120 files changed (`+1,005 / -1,005`), 408 `Wurm → Wyrm`, 598 `Riri → Lily`, 1 `Lili → Lily`.
   - All 5 local glossary/unittest/residual gates PASS (`43543c16`); 3/4 GitHub Actions CI PASS.
4. **Glossary v4 (Option B — Native Multi-File) Tempered to Plan 2 (`4c8f627f`):**
   - Owner approved Option B over Option A, and confirmed Mimi & Misora will restart from scratch, crossover characters (Rin Shibuya `112501`, Maho Nishizumi `139301`) get independent canonical IDs & voices, new costumes reuse character voice without blocking on suffix translation, and post-translation fixer uses automatic correction + flag with zero AI retries.

---

## 3. Active Tracks & Immediate Next Actions

### Track A — Unblock & Merge PR `#128` (`PriconneRe-TL`, Priority #1 before Glossary v4)
- **Blocker:** GitHub Actions job `Validate changed XUnity translations` ([job `157634179120`](https://github.com/ImaterialC/PriconneRe-TL/actions/runs/51054339887/job/157634179120)) failed on `663d98c5`.
- **Action:** Chores Agent runs `.github/scripts/validate_xunity.py` against all changed files on `fix/rename-wurm-wyrm-riri-lily` in a temporary worktree, fixes the exact failing line(s), verifies exit 0, and pushes to `fix/rename-wurm-wyrm-riri-lily`.
- **Gate:** Once PR `#128` reaches 4/4 CI PASS, squash-merge into `ImaterialC/PriconneRe-TL` `master` so Glossary v4 converts from the clean `Wyrm`/`Lily` baseline.

### Track B — Glossary v4 (Option B) Implementation (`PriconneRe-TL`)
- **Selected Plan:** Plan 2 (`ImaterialC/A@4c8f627f`, `PriconneRe-TL/Plans/2026-12-22_Glossary_v4_OptionB_Architecture.md`), superseding Plan 1 (`a4ce950f`).
- **4 Lead Critiques to Track During Implementation:**
  1. Single `characters.json` is fine for packet-sliced workers, but provide a small CLI helper for editing individual character IDs so editors/AI do not need to load 27k+ tokens to tweak 1 voice.
  2. In DB-driven seasonal resolution (`unit_profile.voice`), ensure VA recasts or missing profile credits surface clearly in refresh diffs rather than silently dropping seasonal voices.
  3. Keep the post-translation fixer scoped strictly to a small reference library/validator in `PriconneRe-TL` (do not pull full Mimi/Misora orchestration into the glossary repo).
  4. Sequence upstream cutover cleanly: merge PR `#128` first -> upgrade `.github/workflows/glossary-validation.yml` to support v4 trees (Stage 2A) -> convert `docs/glossary/` to v4 native multi-file + Rin Shibuya & Maho Nishizumi entries (Stage 2B), archiving durable v4 docs inside `PriconneRe-TL/docs/glossary/`.

### Track C — Live Client Testing of `PrincessRedirector` v2.0.0 (`XUAT-for-Priconne`)
- **UNVERIFIED (awaiting owner live test):** Manual Phase A (Startup Health Report, `TraceAssetPaths=true`, `TraceAssetBundleLoads=true`, `TraceFilterRegex=lipsync|storydata`, `storydata` + `SanitizeStory` + Skip `fontSize=17`, `Manual/` vs `Auto/` duplicate warning) and Phase B (`lipsyncothers_lipsync_love_1005/1413.unity3d` swap, `Alt+R` reload, `Alt+T` toggle).
- After live client test passes, proceed to Phase 0B (IL audit of `AlphaSwap.dll`, `PrincessDumper.dll`, `Initializer.Preloader.dll`, `IMGUIModule.Il2Cpp.CoreCLR.Patcher.dll`) and Phase 1 (`XUAT-for-Priconne` solution trimming + CI).
