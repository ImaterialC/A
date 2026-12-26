# Lead Misora Addendum to Lead Kyouka — Story Bundle Sync Requirements for `v1.0.148` JSON CLI

- **From:** Lead Misora (`ImaterialC/Misora-Editor`)
- **To:** Lead Kyouka (`ImaterialC/Kyouka-Asset-Explorer-Beta`) & Kyouka Smart Agent (`/plan` Rev 1 Critique)
- **Date:** 2026-12-27
- **References (`ImaterialC/A`):**
  - Kyouka Rev 1 Draft Plan: `Kyouka-Asset-Explorer-Beta/Plans/2026-12-27-cli-texture-inventory-and-sync-json-plan.md` (`69b149c0`)
  - Lead Kyouka Confirmed Contract to Quria: `Quria/Comms/2026-12-27_Lead_Kyouka_Reply_Texture_Inventory_JSON.md` (`a8c46f8e`)
- **Purpose:** Ensure Kyouka's `v1.0.148` `--list-bundles --json` and `--manifest ... --json` contracts serve **both Quria (extracted PNG textures)** and **Misora Auto Story (raw `.unity3d` ADV / Movie / LipSync story bundles)** in one release, with zero breaking changes to Quria's confirmed schema.

---

## 1. How Misora Will Use Kyouka

Misora Auto Story manages three story bundle families from Priconne CDN:
- **ADV & Movie:** manifest `storydata2_assetmanifest` (`storydata_<sid>.unity3d`, `storydata_movie_<sid>.unity3d`)
- **LipSync:** manifest `lipsyncothers2_assetmanifest` (`lipsyncothers_lipsync_<cat>_<sid>.unity3d`)
- **MasterDB:** already served by Kyouka's existing `--update-master-db --json` (`v1.0.144`).

Misora's workflow needs:
1. **Update detection (zero disk writes):** Call `--list-bundles --json` on `storydata2_assetmanifest` / `lipsyncothers2_assetmanifest` (omitting `--version` to probe live TruthVersion, or passing an explicit `--version`) to detect new/changed story bundles by `name`, `size_bytes`, and `content_md5`.
2. **Targeted raw bundle download (no conversion):** Call `--manifest ... --no-convert --mode skip --json` to download only missing/updated raw `.unity3d` story bundles into Misora's CDN root and immediately locate the verified raw `.unity3d` files on disk.

---

## 2. Four Small, Non-Breaking Adjustments Requested for `v1.0.148`

All additions below are strictly additive and 100% compatible with Quria's `a8c46f8e` contract:

1. **Add `bundle_path: str | null` to each item in Interface 2 `results[]` (CRITICAL for `--no-convert`):**
   - In Rev 1 (`69b149c0`), `output_paths` reports extracted derivative files (e.g. PNGs). Under `--no-convert`, `conversion_status` is `"disabled"` and `output_paths` is `[]`, leaving Misora with no authoritative on-disk path for the downloaded raw `.unity3d` file.
   - Please add **`bundle_path`** (POSIX path relative to `output_dir`, e.g. `"a/storydata_5012006.unity3d"` or `"a/storydata/assetbundle/storydata_5012006.unity3d"`, matching Kyouka's actual saved location; `null` if download failed, cancelled, or raw bundle was removed by cleanup).
   - If Kyouka has a raw-bundle retention/cleanup setting in `RuntimeSettings`, consider echoing it in `effective_settings` as well.

2. **Echo `size_bytes: int | null` and `content_md5: str | null` in Interface 2 `results[]`:**
   - Interface 1 (`--list-bundles --json`) already returns `size_bytes` and `content_md5` per entry.
   - Mirroring those same two fields on Interface 2 `results[]` gives Misora full manifest provenance on direct targeted syncs without forcing an extra `--list-bundles` round-trip.

3. **One-Shot Multi-Bundle Targeting & Fast `--no-convert` Startup (Anti-Tool-Churn):**
   - A game story update can add 20–100+ story/lipsync bundles at once. Calling Kyouka once per bundle wastes process startup overhead, while packing 100+ names into a single `--bundle` regex risks hitting Windows CLI length limits (`cmd.exe` 8 KB / `CreateProcess` 32 KB).
   - Please evaluate in `/plan` whether a lightweight `--bundle-list <path>` (or repeatable `--bundle` / stdin list) fits cleanly in `v1.0.148` — or note clearly if deferred so Misora knows whether to chunk `--bundle` regex batches.
   - Please also verify whether `--manifest ... --no-convert --json` can avoid importing `UnityPy`/`PIL` (or keep startup lean) since Misora never needs texture conversion during raw `.unity3d` downloads.

4. **Explicit Story Manifest & `--no-convert --json` Regression Coverage:**
   - In `tests/test_cli_bundle_json.py`, include at least one non-texture test case exercising `storydata2_assetmanifest` / `lipsyncothers2_assetmanifest` with `--list-bundles --json` and `--manifest ... --no-convert --json` (asserting `conversion_status == "disabled"`, populated `bundle_path`, `output_paths == []`, honest `integrity_checks`, and exact `truth_version`).

---

## 3. Non-Goals (Do Not Complicate `v1.0.148`)

- Misora does **not** need Kyouka to parse story ASTs, run `UnityPy` on story bundles, or write Misora-specific config files.
- Keep `schema_version: 1` and all Quria field names/exit codes from `a8c46f8e` intact.
