# Eris · CDN-scoped textures

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

Local implementation against Eris `90d648f867c805b6d0fd1c613149d0978fafe7ee`. Source changes remain uncommitted. [Implementation plan](../Plans/2026-12-31_CDN-Scoped-Duplicate-Texture-Disambiguation-Plan.md)

- `compiler/data/texture_*.json` and `cdn_texture_catalog.py` supply the policy, a 123-bundle Android seed at TruthVersion `10071920`, and budgeted root-manifest discovery. CLI, packaging, validator and Pack CI integrate offline builds, opt-in refresh and scheduled deltas.
- `build_texture_index` and `resolve_retl_variants` combine Alpha and Texture inputs, filter verified JP dumps, reserve direct claims, then expand identical JP groups into free scopes. Core contains a conservative legacy projection and a pinned scoped index, both schema v1.
- Native pack, checksum, texture index, config, bundle and material hooks implement exact scopes, guarded seasonal lookup and shader-slot eligibility. Patcher installer, storage, TextureSync and Advanced settings implement verified selection and sparse overrides with Reset and Undo.

## Test Focus

- Rebuild the pinned corpus twice. Check Event 104 and revivals, nested folders, shared groups with conflicting EN edits, root omissions, 72 Serif overlaps and six prefix misses. Replay changed, moved, removed and new bundles, cache loss, budget exhaustion and incomplete required claims.
- Exercise both reader generations, corrupt or missing projections, offline sync, late bundle tags, async arrays, stale weak handles and protected misses. Trace real Android draws on `_MainTex` and `_AlphaTex`, including Prize, banners, character names, serif and `tx_uTex_*`. Additional render hooks require device evidence.
- Check stale pack/config handling, unknown fields, malformed overrides and scoped Undo in both storage modes.

## Remaining Chores

No build, syntax check, test, lint, device run or CI execution performed. Add regression coverage, verify the pack and device behavior, then handle docs and source delivery. Seed extraction used UnityPy fallback `6000.0.58f2` where version metadata was missing. The five mutable bundles have no reviewed EN season bindings yet. Unproven translations stay JP. Cold and warm scan costs remain unmeasured.
