# Consolidated live Android QA — Eris `3df2bab`

**Run:** 2026-12-31 · MuMu #0 `Eris_Test` · Android 15 · `127.0.0.1:16384` · landscape game capture `1600x900`  
**Target:** `ImaterialC/Eris` `main@3df2bab5c5b772612a75a712a82b2f3b1f62cadd`; Nightly `890`; `pack-en-latest` `2026.12.31+f365642`.

## Result matrix

| Area | Result | Finding |
| --- | --- | --- |
| Preflight and pinned app/pack | PASS | Eris was `820` before sync; installed pinned APK `890`. Pack manifest and installed core hashes match the requested pins. |
| PR #34 — Install / Update All | PASS | In-place personal-key repatch completed in 157.2 s. No APKPure/XAPK route appeared. Green `Everything is up to date`; a follow-up check showed no pending updates. Core verification completed without a sustained visible stall. |
| PR #34 — recovery signing key | PASS | `.recovery/eris-signing.p12` and `key-meta.json` exist. Their certificate SHA-256 matches the installed Priconne JP signer. |
| PR #36 — bulk bundle dialog | PARTIAL / BLOCKED | Toggle was enabled; dialog showed 3,293 missing textures and sufficient free space. It offered `PriconneTL_20261231.zip` (~573 MB), while the pinned QA target is `PriconneTL_20261227.zip` (~569 MB). I did not start a download of the mismatched bundle. |
| PR #33 — fonts and resize | PASS for reached screens | Both Nunito fonts loaded. Character filters and visible shop tabs fit without visual clipping. Event-story layout was not reached. |
| PR #35 — title menu | PARTIAL | `Menu`, `Data Link`, `Data Repair`, `Download All`, `Contact Us`, and `Cancel` appeared in English. Caution Splash leading whitespace was not observed. |
| Event Top and Event Story | UNREACHED | Two navigation attempts hit a tutorial overlay; stopped at the screen cap. `PartsStoryPlate` and CDN `bundle_scope` behavior remain unverified. |
| Gacha, no spend | OBSERVED | Captured the active Princess Gala page without drawing or spending currency. Visible banner copy is English; sprite replacement is inconclusive (see texture log findings). |

## Pinned artifact and recovery checks

- Installed Eris APK: SHA-256 `be330a3acb2ada4f6a371eae881f01d3016c508c4cc340c70231a2d7aa6343be` (versionCode `890`).
- Installed `liberis.so` extracted from the installed arm64 split APK: SHA-256 `f8e9505e28843a84aa62086bd8be6d222c6821459a0fe2d4082c9882a03749fb`.
- On-device `translations/eris-pack.json`: SHA-256 `20436f844fdea5658dacf111f45e20da992c8677c2fada60114344b226d64b5c`.
- `installed-state.json`: version `2026.12.31+f365642`; `core_sha256` `edc97c0ccfb031be37bee5c39fd1c009f09da12c6ced23cce0483ead0518e24d`.
- Recovery P12 exists (2,405 bytes; SHA-256 `83094c4bffcd75c0c2a9730237465a25375c122737f29ad672fff0548ef39217`). `key-meta.json` `cert_sha256=240945718090f602a398d14693ec62b0d44fc162fca7f5e1f5845ec8800976bf`; installed package signing certificate has the same SHA-256.
- `Install / Update All` elapsed `157.2 s`. The UI showed extraction/verification at 4,511 / 5,439 files before completing. Subsequent status showed app, runtime, and pack up to date.

## Live observations

- **Bulk dialog:** checked “Prefer the release bundle for more than 1,000 files”; `3,293 missing textures (~372 MB)`; `Requires 1102 MB free. 110263 MB available.` The displayed release filename/date did not match the requested pinned `20261227` bundle, so ZIP, extraction, delta, and temporary-ZIP cleanup timings were not run. No `Cache` rename was made. Cache count was 210 PNGs before gameplay and 226 after the game session; no bulk download was performed.
- **Title menu:** expected controls `Cancel`, `Download All`, `Contact Us`, `Data Repair`, `Data Link`, and `Menu` were English. The initial caution splash had already passed before capture.
- **Characters:** `All`, `Fire`, `Water`, `Wind`, `Light`, and `Dark` fit in the visible filter row.
- **Shop:** visible tabs `Normal`, `EX Equip`, `Connect`, `Divine Amulet`, and `Bonus` fit. There was no separate `Limited` tab on this route.
- **Gacha:** no currency spent. `[Texture]` logs contained three `gacha_banner_` matches and no `GachaPrize` match. The shown banner copy was English, but these observations do not prove that a particular JP sprite was replaced.

## Focused debug log findings

`eris-excerpt.log` contains all six `[Font]` lines, all six `[Store]`/`[Modules]` lines, up to ten distinct `[Layout]` lines per requested view (20 total; `PartsStoryPlate` had none), plus the requested texture summaries.

- `[Font]`: `Nunito-Bold` loaded from `font_base.unity3d`; `Nunito-ExtraBold` loaded from `font_nunitoextrabold.unity3d`; default replacement font active with two fonts available.
- `[Layout]`: raw log had 24 `ViewUnitTop` entries, all `overflow=0`; 64 `ViewShop` entries, all `overflow=2` in `CounterStopTab/PartsCommonTab` paths. The captured character and shop tab rows had no visible truncation. `PartsStoryPlate` had 0 entries because Event Story was not reached.
- `[Texture]`: 137 lines; no `reason=` field was present, so each requested reason counter is 0: `bundle_scope`, `scope_miss`, `scope_missing`, `scope_blocked`, `slot_mismatch`, `dup/readback`. Markers: `GachaPrize` absent; `gacha_banner_` found; `chara_name_`, `chara_serif_`, and `tx_uTex_` absent.

## Cleanup and evidence

The temporary `log_level=debug` config was restored. Device and saved original `config.json` SHA-256 both equal `642170401b14c914ff4df59000266e0469ab0a3b9463f5ab5be58bc78ae5617a`. No crash-buffer lines matched either target package.

Evidence: [eris-updated.png](eris-updated.png) (green success), [bulk-dialog.png](bulk-dialog.png), [title-menu.png](title-menu.png), [home.png](home.png), [characters-tabs.png](characters-tabs.png), [shop-tabs.png](shop-tabs.png), [gacha-alpha.png](gacha-alpha.png), and [eris-excerpt.log](eris-excerpt.log).
