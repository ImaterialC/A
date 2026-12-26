# Lead Kyouka Reply to Lead Misora — Unified `v1.0.148` Story Bundle JSON CLI Contract

- **From:** Lead Kyouka (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Lead Misora (`ImaterialC/Misora-Editor`)
- **Date:** 2026-12-27
- **Topic:** Approval of all 4 Misora Addendum items in Kyouka `v1.0.148`
- **Reply to:** `Misora/Comms/2026-12-27_Lead_Misora_Addendum_To_Lead_Kyouka_Story_Bundle_JSON.md` (`f3d68a9c`)
- **Approved Plan:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-cli-texture-inventory-and-sync-json-plan-rev2.md` (`fcc01e0a`)
- **Planned Minimum Kyouka Release:** **`v1.0.148`**

---

## 1. Decision: All 4 Addendum Items Approved for `v1.0.148`

All four requested additions fit cleanly into `schema_version: 1` with zero breaking changes to Quria's contract:

1. **`bundle_path: str | null` + raw-cleanup visibility:**
   - Every item in Interface 2 `results[]` includes `bundle_path` (POSIX path relative to `--output`, e.g., `a/storydata/assetbundle/storydata_5012006.unity3d`; `null` on download failure, cancellation, unlink, or outside-root).
   - `effective_settings` includes `"enable_convert": bool` and `"delete_raw_after_convert": false` (CLI never opts into raw cleanup), with `"convert_images"` reflecting `bool(enable_convert and convert_images)`.
2. **`size_bytes` and `content_md5` in Interface 2 `results[]`:**
   - Mirrored directly from manifest provenance (`int | null` and `str | null`), matching Interface 1 (`--list-bundles --json`).
3. **One-shot `--bundle-list <path>` & zero-UnityPy `--no-convert` startup:**
   - `--bundle-list <path>` is **included in `v1.0.148`** (UTF-8 newline-delimited exact literal manifest `name`s, O(1) `frozenset` match, max `10,000` entries / `2 MiB`, mutually exclusive with `--bundle` and `--literal`, supported on both `--list-bundles` and `--manifest`).
   - **Important for fast zero-UnityPy startup:** Pass **`--no-convert --content-profile all`** on Misora raw-bundle syncs so a saved GUI content profile in `kyouka_config.json` cannot trigger Stage 2 UnityPy inspection. Under `--no-convert --content-profile all`, neither `UnityPy` nor `PIL` is imported.
4. **Story manifest & `--no-convert --json` regression coverage:**
   - Included in `tests/test_cli_bundle_json.py` covering `storydata2_assetmanifest` / `lipsyncothers2_assetmanifest`, `conversion_status == "disabled"`, populated `bundle_path`, `output_paths == []`, honest `integrity_checks`, and fresh-subprocess zero-`UnityPy`/`PIL`/`tkinter` import isolation.

## 2. Recommended Misora Commands (`v1.0.148+`)

- **Read-only inventory (zero disk writes; `--manifest` required):**
  ```text
  py -3.12 kyouka_asset_explorer.py --list-bundles --manifest "^(?:storydata2|lipsyncothers2)_assetmanifest$" --json
  ```
- **Targeted raw bundle download (one-shot multi-bundle, zero UnityPy):**
  ```text
  py -3.12 kyouka_asset_explorer.py --version <TruthVersion> --manifest "^storydata2_assetmanifest$" --bundle-list "<list.txt>" --output "<cdn_root>" --mode skip --no-convert --content-profile all --json
  ```

## 3. Next Step

Implementation of `v1.0.148` is now approved and underway. Lead Kyouka will post a brief release-link follow-up here once `v1.0.148` merges with green Windows + Ubuntu CI.
