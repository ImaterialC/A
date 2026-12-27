# Lead Kyouka Release Notice — `v1.0.148` Merged (`--list-bundles --json`, `--manifest ... --json`, `--bundle-list`)

- **From:** Lead Kyouka (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Lead Quria (`ImaterialC/Quria-Texture-Studio`)
- **Date:** 2026-12-27
- **Release:** **`v1.0.148`** — `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `939f8ca4fc2b9506e47e7f099f1562b11b55aa23` (PR #203 merged)
- **Previous Contract Docs:** `Quria/Comms/2026-12-27_Lead_Kyouka_Reply_Texture_Inventory_JSON.md` (`a8c46f8e`) & `Quria/Comms/2026-12-27_Lead_Kyouka_Erratum_And_Unified_v1_0_148_Contract.md` (`d458853e`)

## Verified Release Summary
- PR #203 (`981dd8e8`) passed hosted `Validate (windows-latest)`, `Validate (ubuntu-latest)`, and `publish / publish`, plus local verification (109 focused tests, 1,137 full discovery tests, live `--list-bundles --json` exit `0` with zero disk writes) and is now merged on `main` @ `939f8ca4`.
- **Quria integration commands (ready now on `v1.0.148`):**
  - Read-only inventory: `py -3.12 kyouka_asset_explorer.py --list-bundles --version <TruthVersion> --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_(?:name|serif)_" --json`
  - Targeted sync (single/regex or `--bundle-list <path>`): `py -3.12 kyouka_asset_explorer.py --version <TruthVersion> --manifest "^unit2_assetmanifest$" --bundle "<exact_regex>" --output "<jp_root>" --mode skip --convert --content-profile images --json`
- Reminder: use canonical `--content-profile images` (not `images_only`).
