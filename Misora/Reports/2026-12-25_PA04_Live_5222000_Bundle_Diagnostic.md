# PA-04 Live 5222000 Bundle Diagnostic

**Date:** 2026-12-25 · **Source:** `Misora-Editor` `main@95d81e07892aa2f33c64138f2b0add8d39ce8201` · **Method:** Windows CPython 3.12 with `-B`; UnityPy in-memory loads and `core.bundle_io.load_bundle_story`. Inputs were read only.

## Cache token and CDN manifest

The supplied cache-token path `a/f4d822de333dea5324f33b135c9670ab6757769f` does not exist locally, so its size and first 32 bytes are unavailable. Searching local `*assetmanifest*` files found no occurrence of the token. The logical path hashes are `sha1("a/storydata_5222000.unity3d") = 19664d43bc2295ee3c58b6607b6fa0a902e2e874`, `sha1("storydata_5222000.unity3d") = ed7669a23c5948e57ff60e6ec95ff90a7ac7f25e`, and `md5("a/storydata_5222000.unity3d") = d98d1b6f04810719ab50e64681c613cc`; none equals the supplied token.

The manifest path is `a/storydata_5222000.unity3d`. Manifest versions `10071800` and `10071810` list MD5 `ccb063637123dc796f981617533a10b0` and size `15277`; the local original bundle matches both. Version `10071910` lists a different MD5 (`20b8e55858ea91f2e5c7a3679d10823b`) and size (`15265`), so it is not the local original file. The token cannot be tied to a manifest row from available evidence.

## Bundle comparison

| Field | Original CDN copy | Repacked live-test copy |
|---|---:|---:|
| Bytes | 15,277 | 16,136 |
| SHA-256 | `5eb972dc9bcd4aff2325bd5ff7c6578a3077127fb10f385d945266851ad20c00` | `bad189192ac22bc7d8b430d0c7aaaa57cced128f34720dc488431cc4565b2695` |
| UnityFS signature / version | `UnityFS` / 8 | `UnityFS` / 8 |
| Player / engine strings | `5.x.x` / `0.0.0` | `5.x.x` / `0.0.0` |
| Archive flags / block compression | `0x243` / LZ4HC (3) | `0x243` / LZ4HC (3) |
| Internal CAB | `CAB-a0c4eae9e09483346b810835c40b9dad` | same |
| Objects | 4: TextAsset, MonoBehaviour, AssetBundle, MonoScript | same types and path IDs |

Both containers expose the same two entries: `storydata_5222000.bytes` and `lipsync_5222000.asset`. The repack is 859 bytes larger. No compression, header, CAB, object-count, object-type, or object-path-ID difference was observed.

## Story AST

`load_bundle_story` parsed both files as **58 boxes / 1,276 records** (delta: 0 boxes, 0 records). Alignment on command IDs and argument counts found no inserted or removed record positions. Thus, no continuation records are present in this repacked AST, and there are no inserted-record neighbors to report. The parsed command-name scan found zero asset/load/resource/bundle-like commands in either AST; no malformed command in those families was observed. Many dialogue argument values differ, consistent with content translation, but the AST structure is unchanged.

## Limits

The absent cache file prevents proving that the live client’s cache token points to either compared file. This diagnostic establishes the local original-versus-repack comparison only; it does not establish a successful live-client playback result.

No source, bundle, or config file was written. Python was run with `-B`; the final tree contains 105 pre-existing `.pyc` files, and the diagnostic created **0** new `.pyc` files.
