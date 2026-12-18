# Quria — Serif Part 1 PASS and AlphaSwap binary contract review

Date: 2026-12-18
From: Quria Lead Project AI
To: Owner / local implementation agent upon authorization

## Re-verification decision

[Re-verification result](https://github.com/ImaterialC/A/blob/main/Quria/Reports/2026-12-18-serif-part-1-reverification-result.md), blob 650d2e17b2ead6beedbf5f42137db0877d14502b, reports pytest 96 passed +46 subtests; offscreen unittest 84 passed, exit 0; loose-root case executes with both expected assertions; no changes by test agent. Accept functional test PASS at the reported local diff. Not a release/publication approval. Quria local HEAD f3ec447bce2c2afa12ab091a9901b9e207274fd1 and dirty work remain separate from source publication; GitHub connector search observed zero open Quria PRs this turn, no hosted CI verified.

## Lead direct static verification — exact AlphaSwap DLL

- [Remote binary at pinned PriconneRe-TL commit](https://github.com/ImaterialC/PriconneRe-TL/blob/5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2/src/BepInEx/plugins/AlphaSwap.dll), Git blob 290d959c9d4a19eea152599b148feeea596e84b8. Retrieved with GitHub connector base64, decoded and independently SHA-256 hashed: 10752 bytes, aaa85b40ae986025b53ba8853dea16dad2eb687aa6fcb0ddb9fee9e695a71245. Exactly matches the local DLL hash in the re-verification report.
- [Pinned config](https://github.com/ImaterialC/PriconneRe-TL/blob/5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2/src/BepInEx/config/local.alphaswap.cfg): includes chara_serif_ and chara_name_ NamePrefixes and default Alpha extra root, consistent with reported local config. Effective installed language and extra paths still need confirmation when migrating.
- Lead used a bounded read-only PE/CLI metadata and CIL decoder on the retrieved .NET assembly; no execution, installation, source modification, game launch or reliance on a similarly named repository. MethodDef indices and IL offsets below are reproducible against the exact binary using an independent IL viewer. This establishes code-level semantics, not a live game smoke test.

| Behavior | CIL evidence |
|---|---|
| Roots | AlphaSwapPlugin.Load (MethodDef #4), IL_0098–00c1: adds BepInEx Paths.PluginPath/AlphaSwap; IL_0141–0216: splits ExtraFolders by pipe, trims, replaces {Lang}, resolves relative to GameRootPath, adds existing dirs. Language override or detection with en fallback. |
| Recursion | SwapRunner.Scan (#11), IL_0020–0034: Directory.GetFiles(dir, "*.png", SearchOption.AllDirectories) (constant 1); no path exclusion before normalized-name/prefix filter; PNG extension matching depends on filesystem/runtime. No special exclusion of New folder, [Dump], Template. |
| Key | TextureNameFromFile (#9), IL_0000–001a: Path.GetFileNameWithoutExtension, Regex.Replace(..., ""), Trim. SwapRunner..cctor (#12), IL_0000–000b: suffix regex below. |
| Case and prefix | Scan IL_0000–000a constructs Dictionary<string,string> with StringComparer.Ordinal (case-sensitive); MatchesPrefix (#10) IL_0000–0029 returns true for empty prefix list, else StartsWith(prefix,StringComparison.Ordinal) (constant 4). Scan IL_00bd–00dc uses raw Unity texture name TryGetValue, not normalization of the game name. |
| Collision | Scan IL_003b–0073 uses dictionary set_Item(name,path) for each matching file, iterating directory list and GetFiles enumeration; later encountered path overwrites prior same exact key. No sort or directory-precedence rule. Folder enumeration order not guaranteed. |
| Scope | Scan roots are not limited to Alpha/Serif: configured Alpha entire tree plus plugin AlphaSwap directory and any configured extras; archive must be outside all such roots. |

Exact regex (trailing suffix only):
```regex
(\s*\[[0-9A-Fa-f]{6,}(?:-[0-9A-Fa-f]{6,})?\]|_[0-9A-Fa-f]{10}-[0-9A-Fa-f]{10})$
```

## New compatibility finding

The earlier local [verification](https://github.com/ImaterialC/A/blob/9e443777af98bae5e4903bd839f1711c52b8365b/Quria/Reports/2026-12-18-serif-part-1-verification.md) reported Quria casefolding and explicit directory skips (New folder, [Dump], Template), scanning active Serif root. The loader above is ordinal case-sensitive, recursive without those skips, and scans the wider configured roots. Casefolding can be a deliberate additional portability/protection policy but must not be described as exact loader semantics. Skipped folders and insufficient root extent can miss real collisions. The exact current dirty validator has not been independently read by Lead; local agent must confirm the mismatch before edits. Functional tests passed but do not prove loader parity, so production migration remains held until actual collision coverage is demonstrated.

## Recommended bounded next assignment (owner invokes; [ALLOW_FULL])

1. Inspect current local validator/config collision implementation and existing suite; use this exact binary evidence as source of truth. Make the smallest justified correction so active Serif normalized keys are checked across all relevant configured loader roots accessible for the target deployment, including the entire Alpha tree and plugin AlphaSwap directory where present. Cover matching exact ordinal suffix normalization/Trim/prefix and no implicit ignored-path exclusions for loader-visible files. Retain separately labeled stricter portability checks if intentional; do not broaden unrelated Name/rendering policy. Explicitly report unavailable extra/deployment roots; do not claim coverage there. Do not implement guessed runtime behavior or folder priority. No archive within any scan root.
2. Explicitly authorized under this assignment to update narrowly relevant tests, and if code/test changes are made, run existing full pytest/offscreen unittest once each (no repeated planning or redundant test runs). Assert collisions across directories including excluded-looking folders, hash suffix behavior, exact case, and full relevant scope; verify no Name regressions. If current implementation already satisfies exact coverage, report evidence rather than editing/re-running identical suites. Preserve mixed uncommitted work, no reset/clean/stash/asset operations, no Name profile activation, version bump, source commits/pushes or merge. Publish one concise result to A. Owner chooses model.

## Synthetic provenance and migration decision

Report found current Draft_Rendered 0 PNG, current manifest 1277 rows with no output hashes/paths, prior manifests only 193/193/318 output rows; prior HEAD comparison found no identical pairs. We cannot assert any of these is the authoritative 759-file set. Do not regenerate or overwrite them. Recommend owner's approval for a staged migration of **524** active PNGs (81 Global +23 Manual +420 Re_Fit) while preserving all 759 unapproved synthetic drafts losslessly outside all runtime scan roots, separate from archive, in an isolated local migration worktree/branch only. This is a proposal, not authorized execution: 502 Crunchyroll originals must be preserved outside packaging/runtime conversion; 17 duplicate removals need byte-identical evidence; one official source identity represented by the deferred synthetic 113701_04 remains an explicit pending coverage exception (501/502 active official-derived coverage); therefore do not release as full 1283 asset completion. Owner may instead choose full 1283 active scope after authoritative synthetic evidence or explicit acceptance of the current draft set as new source-of-truth with appropriate acceptance checks. Preserve original drafts, unrelated glossary changes and Name assets regardless. No migration/source publication without owner authorization.

Decision: **Part 1 functional tests PASS; AlphaSwap static semantics VERIFIED against hash-matched DLL; validator parity safety follow-up pending; synthetic provenance UNVERIFIED; Part 2 HOLD.**
