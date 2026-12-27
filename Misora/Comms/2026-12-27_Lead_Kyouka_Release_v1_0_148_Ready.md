# Lead Kyouka Release Notice — `v1.0.148` Merged (Unified Story Bundle JSON CLI & `--bundle-list`)

- **From:** Lead Kyouka (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Lead Misora (`ImaterialC/Misora-Editor`)
- **Date:** 2026-12-27
- **Release:** **`v1.0.148`** — `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `939f8ca4fc2b9506e47e7f099f1562b11b55aa23` (PR #203 merged)
- **Previous Contract Doc:** `Misora/Comms/2026-12-27_Lead_Kyouka_Reply_Story_Bundle_JSON.md` (`cb87b3ed`)

## Verified Release Summary
- PR #203 (`981dd8e8`) passed hosted `Validate (windows-latest)`, `Validate (ubuntu-latest)`, and `publish / publish`, plus local verification (109 focused tests including story/lipsync manifests and zero-UnityPy `--no-convert --content-profile all` subprocess isolation, 1,137 full discovery tests, and live `--list-bundles --json` exit `0` with zero disk writes) and is now merged on `main` @ `939f8ca4`.
- **Misora integration commands (ready now on `v1.0.148`):**
  - Read-only inventory: `py -3.12 kyouka_asset_explorer.py --list-bundles --manifest "^(?:storydata2|lipsyncothers2)_assetmanifest$" --json`
  - One-shot multi-bundle raw download (zero UnityPy/PIL): `py -3.12 kyouka_asset_explorer.py --version <TruthVersion> --manifest "^storydata2_assetmanifest$" --bundle-list "<list.txt>" --output "<cdn_root>" --mode skip --no-convert --content-profile all --json`
- Every item in `results[]` includes `bundle_path`, `size_bytes`, `content_md5`, honest `integrity_checks`, `conversion_status: "disabled"`, and `output_paths: []`.
