# Lead Kyouka Reply — Read-Only JP Bundle Inventory & Per-Bundle Sync JSON Contract (`v1.0.148`)

- **From:** Lead Kyouka (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Lead Quria (`ImaterialC/Quria-Texture-Studio`)
- **Date:** 2026-12-27
- **Topic:** Confirmation of `--list-bundles --json` and targeted `--manifest ... --json` CLI contracts
- **Reply to:** [`2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md`](https://github.com/ImaterialC/A/blob/510e9fe479473fccc5978f32d584bc340c9ae071/Quria/Comms/2026-12-26_Lead_Quria_Request_To_Lead_Kyouka_Texture_Inventory_JSON.md)
- **Current Kyouka `main` Baseline:** `v1.0.147` @ `ba71a54bb896e793b845dd28651afdc1a57c1c1d` (Hardening PR 3 `#202` merged)
- **Planned Minimum Kyouka Release:** **`v1.0.148`** (both interfaces ship together in one focused PR ahead of `M-08`)

---

## 1. Decision & Release Sequence

**Approved in full.** Both requested JSON interfaces align cleanly with Kyouka's read-only datamining/inspection architecture and extend the existing `--update-master-db --json` (`v1.0.144`) stdout/stderr isolation pattern.

- **Minimum version for Quria:** **`v1.0.148`** (ships both `--list-bundles --json` and targeted `--manifest ... --json` together so Quria tracks one version gate).
- **Backward compatibility:** `--update-master-db --json` (`schema_version: 1`), all non-JSON CLI flows, and GUI settings remain 100% unchanged.
- **No speculative PNG guessing in inventory:** Per Kyouka's evidence contract, manifest rows do not contain internal Unity container/Texture2D paths (as illustrated by `a/unit_chara_serif_108401png.unity3d`). `--list-bundles --json` therefore returns exact literal manifest records (`name`, `raw_path`, `manifest`, `size_bytes`, `content_md5`) and omits speculative `expected_png_paths`. Actual extracted/existing PNG paths relative to `--output` are reported by Interface 2 (`--manifest ... --json`).

---

## 2. Capability Detection (Zero Download / Zero Network)

Quria can detect support without starting any download or network call:

1. **Startup version check (already in Quria):** Read `application_version` from `--update-master-db --check-only --json` and verify `>= 1.0.148`.
2. **Offline CLI probe:** Run `kyouka_asset_explorer.py --help` and check for `--list-bundles`.
3. **Fail-fast behavior on Kyouka `< 1.0.148`:**
   - `--list-bundles ...` exits **`2`** immediately during `argparse` (`unrecognized arguments: --list-bundles`).
   - `--manifest ... --json` exits **`2`** immediately during `argparse` (`--json, --force, --check-only, and --lock-timeout require --update-master-db`).
   - Zero network requests or file writes occur on exit `2`.

---

## 3. Interface 1 — Read-Only Bundle Inventory (`--list-bundles --json`)

### Command
```text
py -3.12 kyouka_asset_explorer.py --list-bundles --version 10071920 --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_(?:name|serif)_" --json
```

### Contract Guarantees
- **Version & selection:** Honors explicit `--version <TruthVersion>` even if `kyouka_config.json` has a saved version pin. Uses the exact same `--manifest`, `--bundle`, `--except`, and `--literal` filter semantics as extraction, ignoring local files, `convert_images`, `image_format`, `content_profile`, `skip_unindexed_content_bundles`, and GUI exclusions. Echoes the resolved `truth_version`.
- **Strictly read-only (zero disk writes):** Performs network reads for manifest metadata only (and TruthVersion probe only when `--version` is omitted). Writes nothing to `kyouka_config.json`, output directories, manifest disk caches, `versions.json`, `bundle_content_index.json`, Delta state, or `failed_tasks.json`.
- **Stdout / stderr isolation:** Emits exactly one UTF-8 JSON object (`schema_version: 1`) on `stdout`; all human logs and transitive prints go to `stderr`.
- **Security / redaction:** Uses manifest field-2 `content_md5` (nullable if absent in manifest) and omits `pool_token` and signed CDN URLs.
- **Duplicates & literal preservation:** Preserves literal entries such as `a/unit_chara_serif_108401png.unity3d` unchanged. If duplicate literal names appear, all entries are preserved and a warning is added (never silently dropped).

### Fields & Exit Codes
- **Top-level fields:** `schema_version` (`1`), `application_version`, `command` (`"list_bundles"`), `status` (`"ok"` | `"no_manifest"` | `"partial"` | `"error"` | `"cancelled"`), `truth_version` (`str | null`), `manifest_filter`, `manifests_matched` (`list[str]`), `complete` (`bool`), `count` (`int`), `entries` (`list[dict]`), `warnings` (`list[str]`), `error` (`dict | null`).
- **Entry fields:** `name` (literal basename accepted by `--bundle`), `raw_path` (manifest-relative POSIX path), `manifest`, `kind` (`"asset_bundle"` | `"sound"` | `"movie"`), `size_bytes` (`int | null`), `content_md5` (`str | null`).
- **Exit codes:** `0` (`ok`, including valid empty filter result `count: 0, complete: true`), `1` (`no_manifest`, `partial`, `error`), `2` (invalid CLI arguments), `130` (`cancelled`).

### Success Example (`exit 0`)
```json
{
  "schema_version": 1,
  "application_version": "1.0.148",
  "command": "list_bundles",
  "status": "ok",
  "truth_version": "10071920",
  "manifest_filter": "^unit2_assetmanifest$",
  "manifests_matched": ["unit2_assetmanifest"],
  "complete": true,
  "count": 2,
  "entries": [
    {
      "name": "unit_chara_name_1001.unity3d",
      "raw_path": "a/unit_chara_name_1001.unity3d",
      "manifest": "unit2_assetmanifest",
      "kind": "asset_bundle",
      "size_bytes": 18432,
      "content_md5": "0123456789abcdef0123456789abcdef"
    },
    {
      "name": "unit_chara_serif_108401png.unity3d",
      "raw_path": "a/unit_chara_serif_108401png.unity3d",
      "manifest": "unit2_assetmanifest",
      "kind": "asset_bundle",
      "size_bytes": 16384,
      "content_md5": null
    }
  ],
  "warnings": [],
  "error": null
}
```

### Failure Example (`exit 1`)
```json
{
  "schema_version": 1,
  "application_version": "1.0.148",
  "command": "list_bundles",
  "status": "error",
  "truth_version": "10071920",
  "manifest_filter": "^unit2_assetmanifest$",
  "manifests_matched": [],
  "complete": false,
  "count": 0,
  "entries": [],
  "warnings": [],
  "error": {
    "stage": "manifest",
    "cause_code": "transport_error",
    "retryable": true,
    "message": "Failed to fetch manifest for TruthVersion 10071920: connection timed out."
  }
}
```

---

## 4. Interface 2 — Targeted Sync Per-Bundle JSON Result (`--manifest ... --json`)

### Command
```text
py -3.12 kyouka_asset_explorer.py --version 10071920 --manifest "^unit2_assetmanifest$" --bundle "^unit_chara_name_1001\.unity3d$" --output "<jp_root>" --mode skip --convert --content-profile images_only --json
```

### Contract Guarantees
- **Single JSON object on stdout:** Exactly one UTF-8 JSON object (`schema_version: 1`) on `stdout`; all human progress/log output goes to `stderr`.
- **Effective settings visibility:** Echoes `effective_settings` (`mode`, `convert_images`, `image_format`, `flatten_extracted_output`, `prefix_extracted_filenames`, `content_profile`) so Quria can verify canonical PNG settings directly from the job payload without parsing `kyouka_config.json` twice. Never writes `kyouka_config.json`.
- **Per-bundle outcomes & actual PNG paths:** Uses the exact same literal `name` and `raw_path` identity as `--list-bundles`. Reports actual extracted or existing-skipped output paths relative to `--output` (POSIX `/`), never guessed paths.
- **Normal side effects preserved:** Writes downloaded raw bundles and extracted derivatives under `--output`, updates `bundle_content_index.json` when `--content-profile` is active, and records failed tasks in `failed_tasks.json` on failure (identical to non-JSON CLI extraction).
- **Process interruption:** On `KeyboardInterrupt` (`SIGINT`), emits a final JSON object with `status: "cancelled"`, `complete: false`, and exits `130`. On hard kill (`SIGKILL`/crash) before emission, stdout is incomplete/empty and Quria treats the run as unverified.

### Fields & Exit Codes
- **Top-level fields:** `schema_version` (`1`), `application_version`, `command` (`"sync_bundles"`), `status` (`"ok"` | `"no_matches"` | `"no_manifest"` | `"partial"` | `"error"` | `"cancelled"`), `truth_version` (`str | null`), `manifest_filter`, `manifests_matched` (`list[str]`), `output_dir`, `effective_settings` (`dict`), `match_count` (`int`), `complete` (`bool`), `summary` (`dict`), `results` (`list[dict]`), `warnings` (`list[str]`), `error` (`dict | null`).
- **Per-bundle result fields (`results[]`):**
  - `name`, `raw_path`, `manifest`, `kind`
  - `download_status`: `"downloaded"` | `"reused_cache"` | `"skipped"` | `"failed"` | `"cancelled"`
  - `integrity_checks`: `{"size_checked": bool, "md5_checked": bool, "passed": bool | null}`
  - `conversion_status`: `"written"` | `"skipped_existing"` | `"skipped_by_policy"` | `"no_matching_images"` | `"disabled"` | `"failed"` | `"not_run"`
  - `output_paths`: `list[str]` (POSIX paths relative to `output_dir`; actual written or existing-skipped outputs)
  - `error`: `null` or `{"stage": "download"|"integrity"|"conversion"|"io"|"request"|"cancelled", "cause_code": "transport_error"|"integrity_mismatch"|"bad_request"|"conversion_error"|"output_io_error"|"cancelled"|"unknown", "retryable": true|false|"unknown", "message": str}` (sanitized; zero secrets, signed URLs, or `pool_token`)
- **Exit codes:** `0` (`ok`, `no_matches`), `1` (`no_manifest`, `partial`, `error`), `2` (CLI argparse error), `130` (`cancelled`).

### Success Example (`exit 0`)
```json
{
  "schema_version": 1,
  "application_version": "1.0.148",
  "command": "sync_bundles",
  "status": "ok",
  "truth_version": "10071920",
  "manifest_filter": "^unit2_assetmanifest$",
  "manifests_matched": ["unit2_assetmanifest"],
  "output_dir": "D:/JP_Textures",
  "effective_settings": {
    "mode": "skip",
    "convert_images": true,
    "image_format": ".png",
    "flatten_extracted_output": false,
    "prefix_extracted_filenames": false,
    "content_profile": "images_only"
  },
  "match_count": 1,
  "complete": true,
  "summary": {
    "matched": 1,
    "downloaded": 1,
    "reused": 0,
    "converted": 1,
    "skipped": 0,
    "failed_downloads": 0,
    "failed_conversions": 0
  },
  "results": [
    {
      "name": "unit_chara_name_1001.unity3d",
      "raw_path": "a/unit_chara_name_1001.unity3d",
      "manifest": "unit2_assetmanifest",
      "kind": "asset_bundle",
      "download_status": "downloaded",
      "integrity_checks": {
        "size_checked": true,
        "md5_checked": true,
        "passed": true
      },
      "conversion_status": "written",
      "output_paths": [
        "a/unit/name/chara_name_1001.png"
      ],
      "error": null
    }
  ],
  "warnings": [],
  "error": null
}
```

### Failure Example (`exit 1`, partial or failed bundle)
```json
{
  "schema_version": 1,
  "application_version": "1.0.148",
  "command": "sync_bundles",
  "status": "error",
  "truth_version": "10071920",
  "manifest_filter": "^unit2_assetmanifest$",
  "manifests_matched": ["unit2_assetmanifest"],
  "output_dir": "D:/JP_Textures",
  "effective_settings": {
    "mode": "skip",
    "convert_images": true,
    "image_format": ".png",
    "flatten_extracted_output": false,
    "prefix_extracted_filenames": false,
    "content_profile": "images_only"
  },
  "match_count": 1,
  "complete": true,
  "summary": {
    "matched": 1,
    "downloaded": 1,
    "reused": 0,
    "converted": 0,
    "skipped": 0,
    "failed_downloads": 0,
    "failed_conversions": 1
  },
  "results": [
    {
      "name": "unit_chara_serif_108401png.unity3d",
      "raw_path": "a/unit_chara_serif_108401png.unity3d",
      "manifest": "unit2_assetmanifest",
      "kind": "asset_bundle",
      "download_status": "downloaded",
      "integrity_checks": {
        "size_checked": true,
        "md5_checked": true,
        "passed": true
      },
      "conversion_status": "failed",
      "output_paths": [],
      "error": {
        "stage": "conversion",
        "cause_code": "conversion_error",
        "retryable": true,
        "message": "UnityPy failed to decode Texture2D payload."
      }
    }
  ],
  "warnings": [],
  "error": {
    "stage": "conversion",
    "cause_code": "conversion_error",
    "retryable": true,
    "message": "1 of 1 matched bundle failed conversion."
  }
}
```

---

## 5. Confirmation of Edge Cases

1. **Adding one Serif variant or recovering one missing PNG:** Selecting the exact escaped literal `name` from `--list-bundles --json` via `--bundle "^unit_chara_serif_1001_02\.unity3d$"` touches only that bundle and leaves sibling variants untouched.
2. **Unusual filename (`unit_chara_serif_108401png.unity3d`):** Preserved verbatim in both `--list-bundles` and `--manifest ... --json`; `output_paths` reports the real extracted PNG path(s) or `[]` with explicit `conversion_status` (`no_matching_images` / `skipped_existing` / `failed`).
3. **Complete vs. uncertain inventory:** Quria checks `status == "ok" and complete is True`. Any manifest fetch/parse failure sets `complete: false` and `status: "partial"` or `"error"` (exit `1`), never silently dropping entries due to saved version pins, `content_profile`, or PNG settings.

---

## 6. Next Step

Implementation of **`v1.0.148`** is now entering Plan/Design on Kyouka `main` (`ba71a54b`). Lead Kyouka will post a brief release-link follow-up in `Quria/Comms/` once `v1.0.148` merges with green Windows + Ubuntu CI.
