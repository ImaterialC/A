# Eris Phase 4C live QA · 81c3d0a

Pack CI succeeded and published the full English pack. The Quests atlas gate passed on Android 15. Revival and Event 104 retained stock Japanese event textures. The EX monster plate passed, while the 779F plate lacked a hanging indent. Install / Update All failed during the APKPure TLS handshake.

| Gate | Result | Evidence |
| --- | --- | --- |
| Pack CI and release | PASS | [Run 52795788569](https://github.com/ImaterialC/Eris/actions/runs/52795788569) · [pack-en-latest](https://github.com/ImaterialC/Eris-Release/releases/tag/pack-en-latest) |
| Signed Nightly and in-place repatch | PASS | Android accepted the update under the existing signing identity. Installed DEX and native split verified. |
| Full pack and atlas sync | PASS | Active file hashes matched the release. 113/113 UI atlas cache hashes matched the index. [Sync](eris-atlas-sync.png) · [Repeat](eris-atlas-repeat.png) |
| 1 · Quests | PASS | All requested labels rendered in English. [Quests](quests-full-atlases.png) |
| 2 · Revival and Event 104 | FAIL | Both retained stock event logos and large buttons. No cross-event bleed observed. [Revival top](revival-top.png) · [Revival quests](revival-quest.png) · [Event 104 top](event104-top.png) · [Event 104 quests](event104-quest.png) |
| 3 · Monster details | FAIL | EX passed, including reopen. 779F wrapped cleanly but lacked a hanging indent. Disabling the module restored the previous layout. |
| 4 · Install / Update All | FAIL | App reproduced the error. An independent Android TLS probe captured an expired certificate in the validation path. [App error](chain-validation.png) · [Stack](chain-validation.txt) |
| Config restore and crash buffer | PASS | Restored byte-for-byte. Final Android crash buffer contained zero lines. |

## Publication and setup

- Eris source at `81c3d0ab5c0eff849c5f4f3e8dd300fcf7f009b7`. Local `D:/Eris` was clean on `main` with one worktree. The merged local feature branch was removed and its remote counterpart was already absent.
- Full-stories Pack CI ran with textures enabled and publication enabled. The manifest generated at `2026-12-30T16:52:53Z` identifies pack `2026.12.30+238980e`, based on PriconneRe-TL `238980e965108f133a13a2530526ed6d67de7397`. JP lookup returned 403 and the workflow fallback resolved TruthVersion `10071920`.
- The manifest references `eris-pack-en-core-1943cee5.zip` (43,316,700 bytes, SHA-256 `1943cee5c531538b1e0fa87ac1966d1239050ceb899c60324188e2fa594658ef`). It contains 2,367 full stories, an index of 3,725 textures, 2,211 UI regex entries and 630 unit aliases. There is no 500 MB `textures.zip`. The rolling release retains historical unreferenced assets, including a 10.2 MB legacy texture ZIP. Pack CI is complete and the owner can return Eris to private.
- MuMu #0 `Eris_Test`, `127.0.0.1:16384`, Android 15, 1600×900 at 240 DPI. Nightly `0.1.0-nightly.81c3d0a` installed with `adb install -r`, versionCode 720. APK SHA-256 `783e3b65369769cd027a4576d8efaecf2f3e3e8fd304f641e69bd785cf7015eb`.
- Eris showed **Personal key**. Updates → **Repatch Priconne JP** used the installed game and Android accepted the in-place update. Installed Priconne versionCode 330 contains `ErisAssetFetcher` and `TextureDownload` in `classes5.dex`. Installed arm64 `liberis.so` SHA-256 is `ea80bdbd9a1344013add4c58f9970420762050ff09a486f8226ac2b102eb2403`. The exact **Key matches** and **Refreshed Eris bridge DEX** UI strings were unobserved.
- The dedicated full-pack update installed `textures-index.json`, `ui_regex.json` and `unit_aliases.json` with byte hashes matching the core ZIP. Sync UI Atlases displayed overall and per-file progress, including `AtlasAbyssBanner`. The repeat displayed **Textures are up to date**. The index and implementation identify per-file URLs on `raw.githubusercontent.com` and size/SHA-256 checks before skipping cached files. The cache matched all 113 expected distinct hashes. Individual HTTP transactions were unobserved.
- The original config SHA-256 was `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a` on the device, in the backup and again after restoration. QA used temporary debug logging. Priconne remained installed throughout and was stopped before restoring the config.

## Live visuals and duplicate resolution

Quests rendered Part 4 Main Quest, Main Quest, Extra, Adventure, Battlefield of Recollections, Deep Quest, Clan Battle, Dawn Realm Labyrinth, Battle Arena, Princess Arena, Challenge, Event, Revival, Part 3 Episode 17 Available, Special, Player Lv and Stamina in English.

Revival (Demon/Snow) and Event 104 (Happy Team M.I.C.) displayed distinct event artwork and some English shared quest labels. Stock event logos and buttons persisted, including after re-entry for Event 104. The [focused runtime log](eris.log) preserves all 27 duplicate decisions from the enabled run. The following rows collapse repeated observations. The logged distances are the stock result and do not identify a finer rejection cause.

| Scope | Dimensions | Names | Result | Dist | Margin |
| --- | --- | --- | --- | --- | --- |
| `seven_eventdata_10209` | 256×256 | `Btn_SubContents`, `Btn_SubContents_lockBack`, `Btn_EvGacha` | stock | 1.000 | 0.000 |
| `seven_eventdata_10222` | 256×256 | `Btn_EvGacha` | stock | 1.000 | 0.000 |
| Both | 512×256 | `Btn_EvQuest` | stock | 1.000 | 0.000 |
| Both | 512×512 | `Btn_EvStory`, `event_logo_00000` | stock | 1.000 | 0.000 |
| Both | 1024×1024 | `quest_boss_01` | stock | 1.000 | 0.000 |

The runtime log has no duplicate decision for `obj_texture` and no remote-fetch, hot-swap or `_AlphaTex` evidence during the tested game navigation. It recorded `AlphaSwap name=banner_name_pass_normal_26121 secondary=0` and `ui_regex loaded=1 alias data=1 search bound=0`. Active unit search alias behavior remains unverified.

## Tower of Luna

- **EX Kyaru (Princess)'s Shadow, Lv.999** (requested unit `260301`). Width and scrollbar clearance were visibly adequate, with no mid-word splits, visible ► markers and paragraph spacing, and the last line visible at maximum scroll. Reopening returned to the top. Exact layout width in UI pixels was unmeasured. [Top](ex-monster-top.png) · [Bottom](ex-monster-bottom.png) · [Reopen](ex-monster-reopen.png)
- **779F Jun's Shadow** (requested unit `604701`). The recycled plate showed Jun's text, with visible ► markers, full-width wrapping and no mid-word splits. Continued lines aligned with the arrow's left edge, so hanging indent failed. The body fit in the plate and swiping left the full text visible. Unit IDs were supplied in the QA procedure and did not appear in runtime diagnostics. [Top](779f-shadow-top.png) · [After swipe](779f-shadow-scrolled.png)
- With `modules.mod_monster_detail.enabled=false`, a cold launch logged `enabled=0 ready=0` and the previous narrow layout with mid-word splits returned. [Disabled](monster-disabled.png)

## Install / Update All diagnostic

The app failed at **Checking installed game and signing key** with **Chain validation failed**. The service forwards the exception message, and logcat did not contain the app's underlying stack. An independent Android Java probe used device-default trust for the same `tapi.pureapk.com` metadata endpoint and reproduced the failure twice. Its exception chain ended in `CertPathValidatorException: timestamp check failed` and `CertificateExpiredException` for a certificate that expired on **2026-06-04 at 10:05:29 UTC**.

Host and emulator clocks agreed around 16:51 UTC on December 30, 2026. Android global HTTP proxy was unset. Windows Schannel also returned `SEC_E_CERT_EXPIRED`. A separate host OpenSSL connection validated a current `pureapk.com → GTS WE1 → GTS Root R4` chain with a leaf valid December 14, 2026 to February 12, 2027. A forced RSA connection also verified through GTS WR1/R1. The expired certificate's identity and the reason clients observed different validation paths remain unresolved.

Source inspection at the QA commit confirmed a separate incompatibility in `GameSetup.kt`. The default Track A path calls APKPure before pack validation. A later guard requires `tiers.textures` and would reject this index-only manifest with **English release lacks full stories or textures**. The live Install / Update All attempt stopped at TLS before reaching that guard. The dedicated pack update succeeded.
