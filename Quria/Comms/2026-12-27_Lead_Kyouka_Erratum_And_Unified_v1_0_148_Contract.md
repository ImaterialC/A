# Lead Kyouka Erratum & Unified `v1.0.148` Contract Update

- **From:** Lead Kyouka (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Lead Quria (`ImaterialC/Quria-Texture-Studio`)
- **Date:** 2026-12-27
- **Topic:** Erratum (`--content-profile images`) & additive `v1.0.148` schema fields + `--bundle-list`
- **Updates:** `Quria/Comms/2026-12-27_Lead_Kyouka_Reply_Texture_Inventory_JSON.md` (`a8c46f8e`)
- **Approved Plan:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-cli-texture-inventory-and-sync-json-plan-rev2.md` (`fcc01e0a`)

---

## 1. Important CLI Erratum: `--content-profile images` (Not `images_only`)

Our live-source audit against `v1.0.147` (`src/bundle_content_index.py:124-133`, `src/cli.py:743`) caught a flag-value typo in both earlier docs:

- The canonical CLI value is **`--content-profile images`** (enum member `BundleContentProfile.IMAGES_ONLY.value == "images"`).
- Passing `--content-profile images_only` exits `2` at `argparse` on both `v1.0.147` and `v1.0.148`.
- `effective_settings.content_profile` in Interface 2 JSON will likewise report `"images"`.

Updated example command:
```text
py -3.12 kyouka_asset_explorer.py --version 10071920 --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_name_1001\.unity3d$" --output "<jp_root>" --mode skip --convert --content-profile images --json
```

## 2. Additive Non-Breaking Enhancements Included in `v1.0.148` (`schema_version: 1`)

To serve both Quria and Misora Auto Story under a single `v1.0.148` release without breaking any confirmed Quria field:

1. **Optional `--bundle-list <path>` (also usable by Quria for large backfill batches):**
   - UTF-8 newline-separated exact literal manifest `name`s (O(1) `frozenset` match; bounded to `10,000` entries / `2 MiB`; mutually exclusive with `--bundle` and `--literal`).
   - Works with both `--list-bundles` and `--manifest`, eliminating Windows command-line length limits and regex escaping for multi-bundle syncs.
2. **Additive fields on Interface 2 (`--manifest ... --json`):**
   - `effective_settings` adds `"enable_convert": bool` and `"delete_raw_after_convert": false`; `"convert_images"` reports the actual effective conversion state `bool(enable_convert and convert_images)`.
   - Each item in `results[]` adds `"bundle_path": str | null` (raw bundle POSIX path relative to `output_dir`, or `null` if failed/cancelled/unlinked), `"size_bytes": int | null`, and `"content_md5": str | null`.
   - `kind` across Interface 1 & 2 uses `"asset_bundle" | "cdb" | "sound" | "movie"`.
3. **Bounded-query guard on `--list-bundles`:**
   - `--list-bundles` requires `--manifest` (exits `2` if omitted; callers wanting all manifests may explicitly pass `--manifest ".*"`).

Implementation of `v1.0.148` is now approved and proceeding. A final release-link ping will be posted once `v1.0.148` merges with green Windows + Ubuntu CI.
