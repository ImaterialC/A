# V154 CAT ADV Step 2 — Static Fixture Trace Evidence

Date: 2026-12-27 · Branch: `feat/v154-cat-adv-editing` (base `6581892c`) · Scope: static assessment trace only. **No live game-client captures exist; `QUALIFIED_TRANSITIONS` remains empty and release stays blocked.**

## Method

`core.bundle_io.load_bundle_story` → `core.adv_edits.assess_existing_adv_edit(doc, box_idx, command, clean=True, trusted=True, bundle=True, locked=frozenset(), policy=frozenset())` per box/command. Empty synthetic policy isolates structural assessment from the (empty) production qualification set. All results below are `unverified` purely because no transition is policy-qualified — structural targets, boundaries and consumer ranges are real.

## Fixture hashes (bytes read 2026-12-27)

| File | Bytes | SHA-256 (first 16) |
|---|---|---|
| `D:\CDN\a\storydata\assetbundle\9000003.unity3d` | 6916 | `a4db1b0cc3991d3b` |
| `D:\CDN\a\storydata\assetbundle\2102099.unity3d` | 16461 | `7dd936e03ff3ef36` |
| `D:\CDN\a\storydata\assetbundle\4015001.unity3d` | 8000 | `70ddc276de326274` |

## 9000003.unity3d — 500 records, 30 boxes (cmd names arrive as `cmd_36`/`cmd_85` aliases)

Setter pairs are always `85 window` then `36 size`; normal pair is `85 '1'` + `36 '23'`, emphasis pair `85 '3'` + `36 '50'` (or `'32'`).

| Record | cmd | args | Assessment (first consumer box) | Boundary (next same-cmd setter) |
|---|---|---|---|---|
| rec[7] | 36 | `['50']` | box#1, single consumer | rec[17] `36 '23'` (rec[16] `85 '1'` restores window — the "[16]/[17] restores" pair) |
| rec[16] | 85 | `['1']` | box#2 | rec[43] `85 '3'` |
| rec[17] | 36 | `['23']` | box#2 | rec[44] `36 '50'` |
| rec[43]/[44] | 85/36 | `['3']`/`['50']` | box#3 | rec[53]/[54] |
| rec[53]/[54] | 85/36 | `['1']`/`['23']` | box#4 | rec[81]/[82] |
| rec[81]/[82] | 85/36 | `['3']`/`['50']` | box#5 | rec[93]/[94] |
| rec[93] | 85 | `['1']` | **boxes 6–15 (10 consumers)** | rec[270] `85 '3'` |
| rec[94] | 36 | `['23']` | **boxes 6–15 (10 consumers)** | rec[271] `36 '32'` |
| rec[270]/[271] | 85/36 | `['3']`/`['32']` | box#16 | rec[280]/[281] |
| rec[280]/[281] | 85/36 | `['1']`/`['23']` | **boxes 17–24 (8 consumers)** | rec[414]/[415] |
| rec[414]/[415] | 85/36 | `['3']`/`['50']` | box#25 | rec[426]/[427] |
| rec[426]/[427] | 85/36 | `['1']`/`['23']` | **boxes 26–29 (4 consumers)** | rec[486]/[487] |
| rec[486]/[487] | 85/36 | `['3']`/`['50']` | box#30 | rec[497]/[498] |
| rec[497]/[498] | 85/36 | `['1']`/`['23']` | **no consumer box** — trailing setters after the last PRINT (EOF region) | none |

Confirmed: `[7] 50→23` restores at `[16]/[17]`; `[94]` spans boxes 6–15; `[497]/[498]` sit past the final dialogue (post-last-PRINT boundary case).

## 2102099.unity3d — 1416 records, 97 boxes

Setters only at rec[809]–[868] (`36 '50'`, `36 '38'`, `85 '3'`, `36 '50'`, `85 '1'`, `36 '23'`).

- Boxes 1–52: `source 'Missing or mixed script source'` (no setter coverage).
- **Box#58 (and every box 53–97): `branch 'Branch path unknown'`** for both commands — the "unknown" negative case. A branch barrier inside the assessed range blocks editing outright.

## 4015001.unity3d — 454 records, 21 boxes

Setters at rec[22]/[23] (`85 '3'`/`36 '28'`), rec[39]/[40] (`85 '1'`/`36 '23'` restore), rec[222]/[223], rec[234]/[235].

- Box#1: `source` block. **Box#2: clean assessment** — `36` value=28, boundary=rec[40] `36 '23'` (uid 1457); `85` value=3, boundary=rec[39] `85 '1'` (uid 1456); single consumer.
- Boxes 3–21: `branch 'Branch path unknown'`.

## Conclusion

Static structure matches plan expectations exactly, including alias normalization (`cmd_36`/`cmd_85`), multi-box consumer ranges, EOF trailing setters, and branch barriers. What is still missing for release is **reproducible live-client evidence** per transition (build/asset hashes, XUnity settings, timing, affected range, restored state) — that requires running the actual game client, which is outside this environment. `QUALIFIED_TRANSITIONS` in `core/adv_edits.py` therefore stays empty; both commands remain View-only even with `adv_command_editing` enabled.
