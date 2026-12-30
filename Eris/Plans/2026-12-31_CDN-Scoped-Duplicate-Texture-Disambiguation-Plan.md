# CDN-Scoped Duplicate Texture Disambiguation Plan

Eris should show the right English artwork for each event, leave untranslated seasons in Japanese, and let maintainers add names and bundle rules through pack updates. A player should also be able to correct the scoped name list locally without rebuilding the APK.

This revision incorporates the owner review of [the December 31 plan](https://github.com/ImaterialC/A/blob/b14cb944d3ea61c08731cb19e20e2639d8d14491/Eris/Plans/2026-12-31_CDN-Scoped-Duplicate-Texture-Disambiguation-Plan.md). It specifies future work. The engineering choices below are proposals where the owner has not specified behavior.

## In scope and confirmed decisions

- **Hybrid catalog (Option A).** Commit compact metadata in `compiler/data/texture_bundle_catalog.json`. Keep normal builds reproducible offline. Enable live, incremental JP root discovery explicitly in Pack CI.
- **Root cleanup.** Prefer `Texture/Event/<N>/` over a root copy for the same stem and nonempty XUnity hash. With `LoadUnmodifiedTextures=False` omit verified JP root dumps only below the strict RMS threshold of 1.5.
- **Shared art.** One translation can cover multiple bundles with bit-identical JP art through `bundle_scopes`. Reserve explicit event ownership before sharing. Different EN edits must never claim one immutable scope.
- **Runtime and compatibility.** Add `LoadAllAssetsAsync` and public `LoadAssetWithSubAssets` coverage where available. Preserve `schema_version: 1`, legacy reading and TextureSync. The migration design below accounts for old native readers that reject singletons.
- **One texture inventory.** Route `Other/Alpha` and `Texture` together, without AlphaSwap prefix filtering. Preserve exact secondary shader property handling and the separate atlas/UV path.
- **Rules and controls.** Keep names, mutation rules and CDN discovery policy in data. Add a dedicated Advanced editor with scoped Reset and Undo. The initial reader, UI and hook changes need a coordinated release. Subsequent rule changes within the supported grammar require only data.

## What the evidence changes

Reviewed [Eris 90d648f](https://github.com/ImaterialC/Eris/tree/90d648f867c805b6d0fd1c613149d0978fafe7ee), [Re-TL 89d714c](https://github.com/ImaterialC/PriconneRe-TL/tree/89d714caf6a9741b78b6ccb045e50db4bbcf3a47/src/BepInEx), [Kyouka 5b7f7f5](https://github.com/ImaterialC/Kyouka-Asset-Explorer/tree/5b7f7f50aea4753ada966c3310ca6d76f139dccd/src) and local JP manifest snapshots. Use these pins for regression fixtures. Live Android coverage and future traffic remain unverified.

| Evidence | Consequence |
|---|---|
| The original audit found 10 configured singletons leaking into flat lookup, 45 historical atlas groups, 20 problematic unlisted groups, 115 of 119 root dumps below threshold and 22 root/event pairs. | Retain these as audit baselines. Reconcile differences against verified inputs before treating counts as release assertions. |
| Only 7 of 17 audited event folders had a sibling banner clue. Redrawn `obj_texture` and logo examples scored 0.298–0.372 and 0.326–0.359. | Folder numbers are ordinals. A nearest EN thumbnail cannot establish bundle identity. |
| [Android round 2](https://github.com/ImaterialC/A/blob/b14cb944d3ea61c08731cb19e20e2639d8d14491/Eris/Reports/2026-12-31_Phase4C-Fix-81c3d0a-QA/report-r2.md) logged 22 stock results because `GetPixels32` was unavailable. [Round 3](https://github.com/ImaterialC/A/blob/b14cb944d3ea61c08731cb19e20e2639d8d14491/Eris/Reports/2026-12-31_Phase4C-Fix-81c3d0a-QA/report-r3.md) lacked gameplay decisions. | Test the exact path with readback disabled and separately prove the current injected thumbnail path on device. A missing method gives no distance measurement. |
| Local `seven2` files for `seven_eventdata_10201` and `_10209` match 10071800, despite newer entries in 10071920. Only 42 of 44 match the newer manifest. | Verify local bytes too. A versioned name can survive a bundle rebuild. Recheck the texture before reusing its binding. |
| 1,686 unique Alpha images include six prefix misses and 72 collisions with `Texture/Sherif`. None currently intersects the 58 configured names or atlases. | Preserve the 72 existing indexed selections through source precedence. Test a future scoped Alpha name separately. |

### Walkthrough for Event 104

1. The folder has five tracked PNGs, including `event_logo_00000 [D18407C642].png` and `obj_texture [6264AE9874].png`. Establish event 10222 from verified evidence, then select the bundle that actually contains each texture. The target scopes are `seven_eventdata_10222` and `seven_eventstorytop_10222` respectively.
2. There is no tracked `Event/104/Btn_EvGacha`. A verified shared group can supply that button from another event. The local 84 and 85 copies have the same Git blob. Distinct edits elsewhere must be evaluated before any expansion.
3. On a tagged exact hit, request the pinned EN PNG by SHA, or use its verified cache entry. Show JP during download. Reapply only if owner, slot, original texture and selected SHA still match.
4. A scoped `quest_boss_02` bound only to 10201 must stay JP in 10213. An unknown event must never inherit a translation merely because it has one candidate.

## Pack rules and ownership

Use three sources with separate responsibilities. Keep discovery and image processing in Python. Ship resolved lookup data to the device.

| Source | Owns | Update behavior |
|---|---|---|
| Re-TL `config/AutoTranslatorConfig.ini`, section `[Texture]` | Semicolon-separated `DuplicateTextureNames`, `TextureHashGenerationStrategy=FromImageName`, `TextureHashDataPattern=^Atlas` and `LoadUnmodifiedTextures` | Parse BOM-safe, trim and deduplicate exact case-sensitive stems. Diagnose unsupported strategies, malformed patterns or missing release config. Never silently turn the scoped list into an empty list. |
| Proposed `compiler/data/texture_scope_rules.json` | Pack additions/exclusions, exact path bindings, event evidence patterns, mutable and stable bundle rules, property eligibility, reviewed collision choices, discovery filters and budgets | Version the grammar and digest the policy. Use checked exact values and anchored globs for manifest and bundle paths. Reject contradictory decisions at equal priority. |
| `texture_bundle_catalog.json` | Verified source identities, membership, signatures, provenance and discovery state | Refresh separately from policy. A change in selection policy must revisit previously skipped candidates even when CDN hashes match. |

Publish the resolved default names, available binding metadata and rule revision under an additive `scope_rules` object in the full index. A name is scoped if configured after pack overrides or required by competing explicit owners. Keep optional verified binding hints on eligible flat rows so a local addition can work immediately. Bundle policies compile to row metadata. C++ never needs a texture-name table, mode list, regex interpreter or CDN client.

This example adds a fictitious mode and preserves the two verified Spine exceptions.

```json
{
  "schema_version": 1,
  "names": { "add": ["ExampleModeLogo"], "remove": [] },
  "lifecycle": [
    { "bundle": "example_logo_current", "kind": "mutable" },
    { "bundle": "example_event_*", "kind": "stable" }
  ],
  "discovery": {
    "include_bundles": ["a/example_*.unity3d", "a/spine_gachaprize.unity3d", "a/spine_gachafestivalprize.unity3d"],
    "exclude_manifests": ["manifest/spine2_assetmanifest"],
    "unknown": "probe"
  }
}
```

Match discovery patterns against complete raw paths and lifecycle patterns against normalized scopes. Use exact bindings before patterns. Reject equally specific conflicting matches and unsupported grammar versions. Explicitly included bundles take precedence over family exclusions, so read the child inventory even when its payloads are excluded. Emit the matching rule and policy revision for every override. Run one fixture with a new family and no policy change, then one with this fragment and the same runtime binary.

### One compiler pass for both folders

In `compiler/eris_compiler/builders/textures.py` update `build_texture_index`, the production path selected by `packager.py`. Keep `build_textures` for existing local profiles. Preserve extension, path, `ForAMD`, raw-host, commit and checksum constraints.

1. Resolve `Other/atlases` and `Texture/Atlas` with their UV data first. Suppress matching root dumps and known `(Fixup)` copies only when a canonical atlas exists. Report unmatched pattern hits. A hash pattern alone cannot prove the presence of a replacement.
2. Collect candidates from both trees before deciding any winner. Use the path relative to `en` for identity and keep source directory, clean stem, first XUnity hash, EN SHA-256, dimensions and slot eligibility. The existing duplicate helper assumes `relative_to(en / "Texture")` and would fail on Alpha. Preserve case and both original paths for diagnostics.
3. Prefer the event copy over a root collision with a nonempty matching hash. Never collapse two event folders by XUnity hash. For an independently verified root source, compare native-size RGBA in one documented orientation on a 0–255 scale. Propose the maximum of the four channel RMS values to protect alpha-only edits. Reconcile this metric with the audit before accepting the 115-file baseline. At exactly 1.5, mismatched dimensions, missing evidence, or when loading unmodified textures is enabled, retain it unless the independent collision rule applies. Record overlapping reasons once per file.
4. Offline omission requires an attestation keyed by EN digest, verified JP texture identity, platform, bundle revision and comparison version. A similar 8×8 or 32×32 sample is insufficient. Recompute on changed inputs or retain and report. Never ship JP image bytes.
5. Route every surviving configured name into `duplicates[name]` even with one row. Coalesce identical unlisted copies using stable `_tex2d_priority` and a path tie-break. Differing edits need verified distinct scopes, a reviewed choice or a reported unresolved conflict. Never break a real tie by file order. Check `comic_s_131001_01` separately. Emit rows and offline cache files only after selection.

### Unified lookup and actual render paths

**Preserve the existing Eris result when consolidating inputs.** [`build_texture_index`](https://github.com/ImaterialC/Eris/blob/90d648f867c805b6d0fd1c613149d0978fafe7ee/compiler/eris_compiler/builders/textures.py#L355-L395) puts the two folders in separate maps. [`TextureIndex::Alpha`](https://github.com/ImaterialC/Eris/blob/90d648f867c805b6d0fd1c613149d0978fafe7ee/runtime/src/data/texture_index.cpp#L112-L117) accepts `chara_serif_` under the current [PC prefix list](https://github.com/ImaterialC/PriconneRe-TL/blob/89d714caf6a9741b78b6ccb045e50db4bbcf3a47/src/BepInEx/config/local.alphaswap.cfg). [`GetReplacementTexture`](https://github.com/ImaterialC/Eris/blob/90d648f867c805b6d0fd1c613149d0978fafe7ee/runtime/src/unity/texture_manager.cpp#L416-L432) consults that map first. This establishes which SHA Eris selects when called. It does not establish that every draw reaches the hook.

In the audited corpus each of the 72 `Texture/Sherif` names has one current `Other/Alpha/Serif` copy and one corresponding `unit2` bundle with one matching Texture2D. The [Re-TL Serif migration](https://github.com/ImaterialC/PriconneRe-TL/commit/d6f992108a6b0c5ab27cdaaf0dbf2eed83a6c19f) identifies the active source tree. The 72 pairs compete for the same lookup. They provide no evidence of distinct event scopes or separate shader properties.

- Add one compiler policy for this source overlap. Prefer `Other/Alpha/Serif/**` over `Texture/Sherif/**` on equal clean stem when each side has one candidate, the preferred file matches verified dimensions and no distinct scope is established. Evaluate explicit scope bindings first. Keep both paths in diagnostics, emit the selected PNG once, and compare its SHA to the existing Eris selection for all 72 fixtures. Avoid a per-image override table. Future unrelated ties use the normal conflict rules.
- At this pin all 72 go to `textures`. A future configured stem goes through `duplicates` after source resolution. Do not preserve prefix filtering in the new compiler or runtime. The six missed names must become eligible for ordinary main lookup regardless of source directory.
- [`Secondary(id)`](https://github.com/ImaterialC/Eris/blob/90d648f867c805b6d0fd1c613149d0978fafe7ee/runtime/src/hooks/texture_hook.cpp#L132-L152) currently treats any property other than `_MainTex` as secondary. Resolve `_MainTex` and `_AlphaTex` by exact ID for both setter overloads. Keep UITexture and mainTexture on the main path. Pass unknown IDs, masks and unrelated properties through. Keep the atlas/UV path separate.
- Look up the original texture's own name on each property. Use per-row `slots` eligibility, retaining exact `_AlphaTex` support for compatible legacy rows. Main eligibility never implies secondary eligibility. Carry the property ID through download and refresh and recheck the current owner, slot and source. A scoped miss cannot fall through to another map or local file.

### Bundle evidence and Android follow-up

Read-only inspection used local Windows truth `10071920`, size and MD5 checks against the manifests, UnityPy 1.25.0 and Kyouka's `6000.0.58f2` fallback. Count each logical bundle once. These are serialized assets. [`Tag`](https://github.com/ImaterialC/Eris/blob/90d648f867c805b6d0fd1c613149d0978fafe7ee/runtime/src/hooks/bundle_hook.cpp#L254-L265) records directly returned Texture2D objects and array elements. A material that already holds a texture can render without calling a hooked setter.

| Family | Verified Windows evidence | Eris action |
|---|---|---|
| `GachaPrize` and `GachaFestivalPrize` | `spine_gachaprize` and `spine_gachafestivalprize` each serialize a Material whose `_MainTex` points directly to the matching Texture2D. | Include both before any Spine exclusion. Trace the first visible draw as well as the lookup. If no setter runs, target the material binding path in a follow-up. |
| `gacha_banner_50475_c`, `_s`, `_s_discount` and `gacha_banner_60001` | Each corresponding `gacha2` bundle contains one named 256×128 Texture2D and an AssetBundle object. | Check direct tagging and main lookup on cold and cached loads. |
| `chara_name_*` and `chara_serif_*` | All 355 name and 1,289 Serif bundles contain a single matching Texture2D and a `SimpleTextureAssetData` script. All Serif dimensions agree with Alpha, including 512×64 for 103301_05 and 104701_05. Only `chara_name_1105` differs in the name set, with 512×128 EN versus 256×128 JP. | Trace the returned type and UI assignment. Check scaling on 1105. The presence of the script alone cannot establish a bypass. |
| `tx_uTex_*` | `all_flatoutmatdearlevelup01`, `all_flatoutmatdearlevelup02` and `all_flatoutmatrarityup` contain paired `_C` and `_A` texture IDs in `FlMeshParameter`. Re-TL splits each Dear Level Up pair across Texture and Alpha. Both Rarity Up images live under Alpha. | Preserve both names and digests. Trace each property actually used by FlatOut. Never infer the shader ID from the folder or suffix. Check for mismatched pairs during asynchronous refresh. |

[Prior Android evidence](https://github.com/ImaterialC/A/blob/b14cb944d3ea61c08731cb19e20e2639d8d14491/Eris/Reports/2026-12-30_Phase4C-FullRepo-And-Event104-QA/report-live-81c3d0a.md) does not establish these paths. Capture load type, scope tag, original name, property ID, selected SHA, refresh outcome and visible result in the same run. A missing index entry belongs in this work. A demonstrated setter bypass warrants a focused renderer follow-up. Leave unobserved paths unverified and avoid speculative global hooks.

## Autonomous JP discovery

Implement `build_catalog_from_cdn`, `fetch_cdn_delta_bundles` and `resolve_retl_variants` in `compiler/eris_compiler/cdn_texture_catalog.py`. Reuse the CDN conventions in `extractors.py` and [Kyouka's manifest parser](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5b7f7f50aea4753ada966c3310ca6d76f139dccd/src/manifests/asset_manifest.py). A Kyouka `--kyouka-bundles-json` export can seed paths. Verify it against the pinned tree. Eris should run without an installed Kyouka checkout.

### Measured cost and operating limits

Local Windows manifests give the following byte counts. Bundle sizes come from manifest entries. These figures exclude retries, CDN headers, UnityPy processing time and Android downloads.

| Snapshot or change | Work before filtering |
|---|---|
| 10071920 | 4,445 B root, 47 verified children totaling 7,990,592 B, 79,188 bundle rows |
| 10071910 → 10071920 | Only the 94 B masterdata child changed |
| 10071800 → 10071920 | 31 changed children totaling 7,774,451 B, 1,931 new or changed paths totaling 508,394,048 B |
| `seven2` | 4,355 B manifest, 44 bundles totaling 122,820,436 B. The 10222 pair alone costs 5,233,846 B |
| `spine2` | 8,593 bundles totaling 900,788,458 B. The two verified prize bundles cost 406,695 B together. The four additional banners in `gacha2` cost 77,764 B. |
| `icon2` and seasonal assets | The 2,085,572 B child includes both Secret Dungeon logos. The five seasonal bundles across the tree total just 294,387 B |

Target a few MB per warm delta. Even one event can exceed that. Start with configurable per-platform limits of 10 MiB for manifests, 12 MiB for bundles and 120 seconds for a normal worker. Track actual bytes, elapsed time, cache hits, skips by rule, invalidations and outstanding paths. Tune after measuring cold, quiet and event updates. Give scheduled catch-up jobs a larger explicit allowance for oversized items. Never treat a partially scanned tree as complete.

### One scan, from root to texture

1. **Pin the tree.** Fetch `dl/Resources/<truth>/Jpn/AssetBundles/<platform>/manifest/manifest_assetmanifest` once per platform. Parse the path, MD5, token, group and byte count, allowing the trailing empty field. Follow validated relative `manifest/<child>` paths under that version. Reject traversal, unexpected hosts, conflicting duplicate entries and malformed rows. Detect cycles if child manifests link to other manifests. No fixed list of modes.
2. **Diff children.** Reuse a verified child inventory when its hash and size match. Otherwise fetch and verify that child, then diff the full bundle paths, MD5s and sizes. Reconcile moves across children and tombstone removed paths. When a child changes but cannot be read, suspend its earlier claims until reconciled. Invalidate changed memberships, groups, omissions and bindings **before** trying replacements. Token rotation alone does not change verified content.
3. **Classify in data.** Prioritize explicit includes, prior positive paths and mutable rules. Then apply narrow exclusions, then likely texture patterns, then queue unknowns by age with a reserved share of the budget. Seed known event, icon, invasion and logo patterns. Skip non-target story data, audio, movie and character Spine payloads using narrow rules. Within `spine2`, always check explicit includes, previously indexed assets and normalized Re-TL stem matches before applying the family exclusion. Avoid `*story*`, which would drop `seven_eventstorytop_*`. Report exclusions and support a policy-driven rescan. A new child with opaque names enters the probe queue automatically. Only inspecting the bytes can establish texture content.
4. **Verify blobs.** Retrieve `dl/pool/AssetBundles/<token[:2]>/<token>` from the configured JP origin. Verify size and MD5 for cached, local and downloaded files. Bound retries, concurrency, decoded image sizes and failures. Cache verified results across truth versions by platform, raw path, content identity and extractor version. Reprocess when the selected names, extraction rules or policy invalidate a negative result.
5. **Inspect and bind.** Enumerate Texture2D objects using the project's pinned UnityPy range. Record stem, object identity, dimensions, format, mip layout and SHA-256 of the complete nonempty `get_image_data()`. Flag missing streamed bytes and ambiguous objects. Restrict `jp_group` equality to matching platform, stem, layout and full digest. Retain `jp_sig8` for verified seasonal sources. Windows is useful for research. Verify Android paths and memberships before promoting them, and derive Android groups and signatures from Android data. Never infer byte equality across compression formats.

Seed these five mutable logical scopes in policy. Refresh on every bundle digest change, including changes within a familiar child.

- `clanbattle_clanbattle_logo`
- `abyss_abyss_logo`
- `dungeon_spdungeon_logo`
- `icon_logo_secret_dungeon_teaser`
- `icon_logo_secret_dungeon_end`

Apply the same invalidation to versioned event names. Default unknown lifecycles to guarded matching until a policy establishes stable ownership. An unchanged bundle name never proves that an old EN translation matches the new season. Bind each seasonal EN digest to its verified original JP revision. Preserve historical signatures separately. Do not overwrite an old binding with today's pixels on refresh.

### Storage, reproducibility and Pack CI

Keep the catalog at its own `schema_version: 1`. Commit sorted, deterministic records for platform and truth version, root and child hashes, policy and extractor revisions, relevant bundle inventories, verified variant bindings, group membership and root attestations. Key bindings by relative path and EN digest. Keep the raw CDN path and verified revision alongside the normalized scope. Exclude machine paths, timestamps, JP payloads and the full 79,188-row inventory.

Persist complete per-child inventories, negative results and the pending queue separately. A child hash alone cannot identify changed bundles inside a changed child. On cache loss, reconstruct the prior inventory from the pinned child or treat unseen paths as unclassified and budget a fresh scan. Never assume an absent cache is a negative result.

Wire `config.py`, `cli.py`, `packager.py` and package data so installed wheels and source builds find the same defaults. After repairing stale inputs, use this proposed maintenance command for the reference snapshot.

```text
eris-compile refresh-texture-catalog --cdn-dir D:\CDN --retl-dir "C:\[Gacha]\PriconneRe-TL" --truth-version 10071920 --platform Windows --out compiler/data/texture_bundle_catalog.json
```

- Support explicit `--texture-catalog` and `--cdn-dir` plus opt-in `--fetch-cdn-texture-scopes` with pinned `--truth-version` and `--cache-dir`. Default builds use the committed data with no texture discovery traffic. Report missing evidence and withhold unsafe rows. A failed live update cannot resurrect a known stale binding through offline fallback.
- In `.github/workflows/pack-ci.yml` enable live work only on opted-in dispatch or scheduled maintenance. PRs and `--skip-textures` stay offline for this feature. Restore a cross-version inventory separately from the truth-specific cache. Save verified deltas and pending work under immutable revisions. Retry interrupted work on the next run even if upstream inputs are unchanged.
- Include the effective catalog, policy, platform, extractor and completion state in build provenance and the skip decision alongside Re-TL, truth version, compiler and story flags. Run discovery before the final skip check when enabled. Save a checksum-pinned overlay with the build for offline replay. Promote reviewed snapshots by a separate maintenance commit. CI must not change tracked inputs silently.
- Block publication if required current bindings are unverified, a changed child may invalidate a shipped claim, or a conflict reaches the index. Optional new probes can remain pending with explicit partial coverage and stock behavior. Leave the previous published pack intact on failure. Log an unchanged warm run with zero bundle bytes.

## Deterministic scope assignment

Normalize bundle paths identically in the compiler and `BundleScope`. Convert backslashes, lowercase ASCII, strip one leading `a/` or `b/` and one trailing `.unity3d`. Preserve nested paths. Reject empty components, traversal and ambiguous normalized collisions. Keep texture names case-sensitive. Verify how the device reports nested bundle names before permitting any short alias. Never turn `event_104` into an event ID.

1. **Resolve direct evidence.** Accept a reviewed path binding against verified membership or an unambiguous folder consensus. Walk nested files under the same folder, including `Event/83/New folder` and `Event/103 Uma`. Collect explicit IDs from configured banner, revival, teaser, circle, photo and atlas patterns. Confirm against the actual per-stem bundle inventory. A sibling ID cannot invent a missing texture.
2. **Resolve folders without anchors.** During refresh compare dimension-compatible, orientation-normalized 32×32 RGBA samples using mean absolute distance and a runner-up margin. Require agreement from at least two independent discriminating stems when relying on images alone. Exclude ties, common groups and redrawn outliers as votes. Calibrate cutoffs on known events before enabling automatic promotion. Contradictions need review. Store votes, margins and dependencies. Offline builds replay valid bindings only. Hashes alone cannot reproduce a visual comparison.
3. **Bind other files.** Use a unique verified membership with compatible evidence, or a reviewed assignment for ambiguous paths. A unique mutable path identifies the candidate bundle but cannot date a season. Missing season evidence keeps the image out of automatic selection.
4. **Reserve all direct claims globally.** Build a map from `(stem, normalized scope)` to EN SHA-256 before sharing. Merge equal EN claims. Different EN hashes on the same immutable key are a blocking conflict. A reviewed override must resolve it upstream. Never relabel a tie as mutable. Keep separate `_C` and `_A` stems as independent rows. Reject incompatible claims for a single key.
5. **Expand only free keys.** Partition by verified `jp_group` and compatible lifecycle. Coalesce identical EN images, preserve each event's direct claim and sort the remaining scopes. Apply the table below. Separate mutable and immutable rows even if they refer to the same PNG. Never share a mutable season by filename.

| Direct evidence for identical JP art | Result for unassigned scopes |
|---|---|
| No verified EN owner | Keep stock |
| One distinct EN digest from one or many owners | Fill every eligible free scope once |
| Several distinct EN edits | Keep direct owners. Fill only with a reviewed group default pinned to eligible EN digest and current group evidence. Otherwise leave free scopes stock and list them for review |
| A new direct owner replaces a previously inferred assignment | Recompute from direct evidence. Drop the inferred edge before validation |

Example with illustrative edits. If 10202 owns A and 10203 owns B, both keep their images. With no default, 10222 stays JP. A reviewed default of A may add 10222 to A. A later direct 10222 edit C wins automatically. Sorting filenames must never affect the result.

Recheck the audited `Btn_EvGacha` sets (10202–10207, 10209, 10222 and separately 10210–10212, 10214–10215, 10217–10220) and the `Btn_SubContents_lock` / `Btn_SubContents_lockBack` pair across 10207 and 10209 after refreshing stale inputs. Verify that the translated wording is valid wherever it will be shared. Permit an explicit exclusion for event-specific text on identical art.

## Version 1 migration and validation

The [current native parser](https://github.com/ImaterialC/Eris/blob/90d648f867c805b6d0fd1c613149d0978fafe7ee/runtime/src/data/texture_index.cpp) requires a nonempty scalar scope and rejects the entire index on a duplicate group with fewer than two rows. Older readers also lack the seasonal guard. Keeping the schema number alone cannot provide compatibility.

**Recommended transition.** Generate two checksum-covered projections from the same selected records during the compatibility window. This costs extra JSON and a small reader selection change. It preserves a usable old pack path without duplicating PNGs.

| File in the core pack | Consumer and contract |
|---|---|
| `textures-index.json` | Existing v1 readers get atlases and proven flat-safe rows only. Omit protected singletons, ambiguous and slot-sensitive rows and all other rows that need new semantics. Keep required legacy fields. No fake second image or flattened seasonal logo. |
| `textures-index.scoped.json` | New consumers get the complete v1 `textures` and `duplicates` maps, atlases, empty legacy Alpha fields and `scope_rules`. Advertise via an additive manifest capability. |

- Keep path, SHA-256, dimensions and size on all image rows. Preserve duplicate ID, XUnity hash and EN `sig8` on variant rows. Extend with sorted unique `bundle_scopes: string[]`, `scope_source`, `scope_mutable`, `slots` and verified `jp_sig8` where needed. Store the first normalized scope as `bundle_scope` on scoped rows. Preserve existing flat metadata separately from proof of membership. Require at least one real scope for every emitted protected row. Put unresolved names in a blocked list with no downloadable row. Accept singleton groups in the new reader. Signatures must be 512 lowercase hex characters.
- In `validator.py` and native parsing reject duplicate immutable keys after expansion, mixed lifecycles on a key, contradictory scalars, invalid signatures, flat/scoped overlap, invalid slot sets and ambiguous seasonal signatures. Preserve repository, path, commit, hash, size and URL checks. Count physical rows per index independently of the number of scopes or distinct downloads. Keep legacy manifest counts consistent with the legacy projection. Record full counts and differences in `build-report.json` and supported capability metadata. Update tier emission, health and setup checks for a pack containing only protected rows.
- Align `PackInstaller.kt`, `StorageAccessManager.kt`, `TextureSync.kt`, app status and native index selection. Verify both files against installed checksums, pins and the 32 MiB index limit. Select the full file only when declared and verified. Pass it through existing TextureSync asset enumeration and SHA deduplication. A missing or malformed declared extension fails installation or disables indexed replacements. Ignore orphaned extensions after downgrade. Prune stale local lookups that could reintroduce a protected texture by name.
- When the capability is absent, accept genuine old v1 scalar rows, legacy Alpha maps and prefixes. Keep `event_scope` as a legacy hint. An ordinal or filename clue does not qualify for a trusted exact hit. Test both reader generations against both pack generations, including old clients ignoring the extra checksummed file. If a released installer rejects that file, publish the same safe projection separately to the old channel. Do not claim old clients can display the new scoped content.
- A single full index is simpler once legacy readers retire. A `min_runtime_version` gate alone is risky because the patcher can know its bundled library version while the game still loads an older injected library. Verify the loaded version during rollout.

## Runtime selection and hook coverage

Update `runtime/src/data/texture_index.{h,cpp}`, `runtime/src/unity/texture_manager.cpp` and `runtime/src/hooks/texture_hook.cpp`. Precompute scope maps and slot eligibility at load time. In `Duplicate` and `GetReplacementTexture` resolve scope before `Dimensions` or `ReadThumbnail`. Remove name-specific logic for `obj_texture`, `event_logo_00000` and `Btn_SubContents_lockBack`. Keep policy in the pack.

| Situation | Decision and diagnostic | Thumbnail |
|---|---|---|
| One eligible stable exact match | Use its SHA, `bundle_scope` | None |
| Unknown, missing or expired tag on a protected name | Stock, `scope_miss` or `scope_missing` | None |
| Blocked name, conflicting bindings or ineligible slot | Stock with a distinct reason | None |
| Exact mutable scope | Compare only verified JP signatures for that scope, slot and dimensions. Accept `scope_sig8` or keep stock | One per uncached source |
| Legitimate flat or atlas row | Existing lookup subject to slot and UV checks | None for scope selection |
| Older unscoped pack | Retain conservative legacy matching where eligible. Never let it override a protected miss | Only when required |

Use the same orientation, channel order, sampling and distance normalization in Python and C++. Start with maximum distance 0.085 and minimum runner-up gap 0.045 for different outputs. Reject ties, missing evidence, failed readback and incompatible dimensions. Record measured Android false accepts and rejects before enabling seasonal matches. An 8×8 sample is a heuristic. Similar seasons may still collide. Withhold indistinguishable cases. Avoid the earlier proposal to search all EN thumbnails after a missing tag or to substitute the newest season's signature for an old edit.

Retain weak object identity and lifetime checks. Include original texture, scope, property, pack and config revision in cached decisions. Evict on unload, pointer reuse, index change or restart. Rate-limit reason logs and count actual readbacks. A known stable name can still change before the next pack refresh. For version-sensitive bindings, require a matching verified game revision where available or use guarded matching. Document the remaining lag risk for any unguarded stable rules.

In `runtime/src/hooks/bundle_hook.cpp` preserve existing internal load hooks, synchronous `LoadAllAssets`, request getters and story handling.

- Bind the public synchronous `LoadAssetWithSubAssets(string, Type)` array return when present. Tag each live Texture2D result. Resolve exact signatures and deduplicate function addresses across public wrappers and internal calls.
- Bind `LoadAllAssetsAsync(Type)` with its own one-argument adapter. Register the returned request in `assetRequests`. Tag results on `get_asset` and `get_allAssets`, with the original bundle scope. Exercise delayed completion, unload, repeated access and expired owners.
- Report missing methods and duplicate registrations separately. Direct objects and arrays are covered by `Tag`. Dependencies hidden inside a Sprite, Material or prefab require separate observation. Do not walk arbitrary Unity object graphs on every load.

## Advanced settings

Add a collapsed **Path-scoped texture names** section to `AdvancedScreen.kt`. Show the effective count, pack revision and number of local changes. On expansion offer search, exact-name entry, remove, restore inheritance and a preview before Save. Show source and outcome per name, including required by pack, locally added, disabled, missing binding and no installed index. Keep CDN patterns and seasonal rules in maintainer data. A player needs to edit a short list of names without understanding manifests.

Use a sparse optional config field. For example, this adds one literal name and removes one inherited name.

```json
{
  "texture_scope_overrides": {
    "add": ["ExampleNewName"],
    "remove": ["ExampleOldName"]
  }
}
```

- Compute `(pack defaults ∪ add) − remove` with exact case-sensitive matching. Reject overlap, empty values, control characters, paths, wildcard syntax and excessive lengths or counts consistently in Kotlin and C++. Deduplicate and sort for stable saves. Missing field means inherit. Preserve unknown keys. Report malformed config and avoid overwriting it.
- **Add** activates available verified hints on a flat row. Without a binding, suppress name-only lookup and show “Waiting for a pack binding”. A local change cannot generate new translations or inspect the CDN. **Remove** can restore flat lookup only for an explicitly verified flat-safe row. Otherwise show “Replacement disabled” and leave JP. Never pick the first event or bypass a seasonal guard. Allow users to remove the override independently. Reconcile stale overrides visibly after pack updates.
- Read verified defaults through `StorageAccessManager.kt` for direct, provider and SAF storage. Disable edits requiring unavailable pack evidence. In `RuntimeConfigStore.kt` and `ErisAppViewModel.kt` use `saveConfig` under `configLock`, re-read the latest file, validate the edited field and pack revision, then call `writeRuntimeConfigAtomic`. Reject stale edits with reload. Publish success and Undo only after persistence succeeds.
- **Reset texture scope overrides** removes this field alone. Use the existing `Reset.undo` pattern to restore the prior subtree including prior absence. Compare the expected post-edit value and pack identity before Undo. Preserve unrelated newer edits, unknown fields, texture enablement and other settings. A failed write must leave the previous config usable.
- Mirror parsing and serialization in `runtime/src/core/config.{h,cpp}` via `ParseJson` and `SerializeJson`. Precompute the effective policy when loading the pack. Show “Restart game to apply” after Save, Reset and Undo. New names and patterns within the grammar need no APK update. New hook signatures or new rule operators still require reader support.

## Delivery and verification

These are future gates. Report compiler evidence, reader compatibility and live rendering separately.

1. **Freeze the contract and fixtures.** Capture old reader binaries or pinned source fixtures, pack manifests and the two projection expectations. Record the current Eris selection for the 72 overlapping stems and add the six previously filtered names as positive cases. Add golden tests for normalization, signature encoding, policy precedence and compiler/runtime agreement. Prove the old installer accepts the proposed projection before relying on a shared archive.
2. **Build discovery and the compiler.** Cover `compiler/tests/test_cdn_texture_catalog.py`, `test_phase4c.py` and `test_story_and_textures.py`. Mock a novel mode, an excluded subtree, both Spine prize exceptions, an explicit include, renamed and deleted paths, stale local bytes, identical and changed content, all five seasonal updates, cache loss, partial failures, budget exhaustion and fair resumption. Verify no fetch on ordinary builds. Test strict RMS boundaries, same-hash event precedence, nested folders, a scoped Alpha singleton, conflicting explicit edits and shuffled input order. Run `pytest compiler/tests -v`.
3. **Rebuild the pinned corpus.** Run `eris-compile build` and `eris-compile validate-pack` offline twice, then replay a verified delta. Compare normalized catalog and index digests. Reconcile all tracked Event 83–104 translations, including story and data bundles. Target complete verified coverage. Report unresolved rows and waived cases individually. Require zero overlapping immutable keys, zero atlas dumps in duplicate groups, zero accidental tied pairs and no protected names in flat lookup. Explain all 119 root candidates, the 22 collisions, six prefix misses and 72 Alpha conflicts. Do not count absent files as direct translations.
4. **Exercise native and patcher readers.** Extend `runtime/tests/test_phase4c.cpp` and translation-store coverage. Run a Debug build with `ERIS_BUILD_TESTS=ON`, CTest and ASan/UBSan. Check singleton hits and misses with GPU access disabled, JP signature boundaries, a future 10223 miss, mismatched pins, legacy fallback, request lifetimes, shader property isolation and cache invalidation. Extend TextureSync, PackInstaller and RuntimeConfigStore tests for both generations, one download per SHA, tampered or missing projection, downgrade, malformed lists, atomic failure, scoped Reset, stale Undo and preserved unrelated settings. Run Runtime, Patcher and Pack CI on the same revision.
5. **Verify on MuMu #0.** Record the loaded `liberis` build, game revision, pack/index digests, rules and device logs. Visit 10222 and a revival such as 10209 or 10201, then an untranslated event. Check `Btn_EvQuest`, `Btn_EvGacha`, `Btn_EvStory`, logo, story art, boss, thumbnails and locks against the expected ownership table. Check cold download, warm re-entry, zero readbacks on exact hits and misses, and stock on an unknown event. Exercise matching and changed seasonal logos when available. Check both property setters, the two Spine prizes, prefix-free banners, name 1105, Serif and the FlatOut color/alpha pairs. Save, restart, Reset, Undo and change packs. Capture visible outcomes with reason logs. Mark unavailable modes unverified.
6. **Roll out readers first.** Publish the compatible pack after the reader matrix passes. Compare index bytes, sync counts, scan time, download bytes and blocked-name reports. Keep the prior verified pack and policy available for rollback. Disable live discovery independently if needed. Never roll back by flattening protected names.

Track the ten original singleton regressions by name in fixtures. Reconcile each as scoped, verified omitted or explicitly withheld after cleanup. A raw count of ten after cleanup could conceal incorrect omissions.

`event_logo`, `quest_boss_02`, `Rvl_EvQuest_BOSS`, `event_icon_storynumber_ep`, `story_thumb_010`, `story_thumb_011`, `abyss_logo`, `spdungeon_logo`, `logo_secret_dungeon_teaser` and `logo_secret_dungeon_end`.
