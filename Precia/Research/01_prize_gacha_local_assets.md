# PrizeGacha 30484 | Local artwork and Kyouka cache findings

The two [supplied PNGs](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9) are sufficient for [the first build](../Reports/01_prize_gacha_30484.md). The cache contains the same clean illustration but a different JP banner. Keep the original hashed JP file as the source for the frame, transparency, comparison and output name.

These observations come from the earlier local inspection. File counts describe that snapshot. They are not a live CDN inventory. The build did not consult the cache.

## What matched

| JP banner | Clean still | Title | Visible artwork | Evidence |
| --- | --- | --- | --- | --- |
| 30484 | 129531 | Left | Right | Supplied pair, also present in the cache |
| 30476 | 139031 | Left | Right | Local JP and [existing EN](https://github.com/ImaterialC/PriconneRe-TL/blob/093d66d40fa84049bc32a03f54d284519525586a/src/BepInEx/Translation/en/Texture/BannerGacha/gacha_banner_30476%20%5B47F755F23B-A5EDFA1769%5D.png) |
| 30479 | 130131 | Right | Left | Local JP and [existing EN](https://github.com/ImaterialC/PriconneRe-TL/blob/093d66d40fa84049bc32a03f54d284519525586a/src/BepInEx/Translation/en/Texture/BannerGacha/gacha_banner_30479%20%5B3C4DA02260-E90F6241EC%5D.png) |
| 30482 | — | — | — | Focus Gacha shares the filename prefix. It cannot establish a PrizeGacha match. |

Only 30484 was rendered in this implementation. The other rows are visual references.

### Why the two 30484 sources matter

- The cached `still_unit_129531.png` and supplied still have the same SHA-256 digest, `B4786A10CD5EF03A61FFFA55D91793E728CFAAD96D745FE67EC2AF14930F1363`. The full illustration is opaque and measures 1408 × 792.
- The earlier decoded comparison of the two JP 30484 images counted 14,342 differing pixels, including 94 alpha differences. The cache filename also lacks the XUnity suffix. The comparison did not establish the cause of the differences. Do not transplant a hash from another file.
- The supplied JP texture measures 256 × 128 and includes a rounded purple border. The [template folder](https://github.com/ImaterialC/Precia-banner-printer/tree/7361935a55a432444a9a5c9ff3daf940bf3a3df9/Template) contains no border. This is why the renderer replaces only the title area and restores the JP alpha channel.

## Local paths and duplicate names

Kyouka's local `kyouka_config.json` had `output_dir` set to `D:\CDN` and `flatten_extracted_output` set to `false`. [Kyouka resolves relative output paths](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/d3edce99ada37aa03d697eb14b4b87b9a8fe2535/src/config.py#L341-L347) against its application root. The observed input files were under these paths.

```text
D:\CDN\a\gacha\banner\gacha_banner_30484.png
D:\CDN\a\bg\still_unit_bundleroot\still_unit_129531\still_unit_129531.png
D:\CDN\a\icon\unitplate\unit_plate_129511.png
D:\CDN\a\icon\unitplate\unit_plate_129531.png
```

The two unit plates measure 512 × 256. Sharing an ID with a still does not guarantee the same crop. Under `still_unit_bundleroot`, 433 of 670 PNGs matched `^still_unit_[0-9]+\.png$`. The remaining 237 included masks and effects. Those 433 files represented 430 distinct names.

| Repeated filename | First parent and bytes | Second parent and bytes |
| --- | --- | --- |
| `still_unit_100761.png` | `still_unit_100701` · 1,197,839 | `still_unit_100761` · 1,303,792 |
| `still_unit_101561.png` | `still_unit_101501` · 1,131,566 | `still_unit_101561` · 1,131,566 |
| `still_unit_126831.png` | `still_unit_126801` · 1,144,325 | `still_unit_126831` · 1,140,552 |

Two pairs differ in byte length. Equal length alone does not establish identity for the third. Keep full paths when comparing candidates. A dictionary keyed only by filename would silently discard three files.

## Why a database lookup was inconclusive

The inspected `master.db` reached 30482. The local `master_cdb_derived.db` included 30484 as a `gacha_id` with multiple pickup names. The inspected data lacked `banner_id` and `pickup_id` fields to identify one artwork directly. Catalog unit 129501 and still 129531 also use different numbers. The inspected TL v4 units data lacked 129501 and 139001. These snapshot observations do not establish a general ID conversion rule.

Kyouka already provides an [offline alias command](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/d3edce99ada37aa03d697eb14b4b87b9a8fe2535/src/cli.py#L1255-L1286) with `--resolve-alias QUERY --alias-db PATH`. Its [resolver](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/d3edce99ada37aa03d697eb14b4b87b9a8fe2535/src/alias_catalog.py#L298-L340) exposes candidate IDs and ambiguity information. For a later cache search, use hints to prioritize candidates and compare the visible illustration to decide the crop. Search accuracy and runtime were not measured. No lookup is needed for 30484.

## English layers and placement

These are the renderer's top-left coordinates in pixels. Artwork remains in its original orientation.

| Layer in drawing order | Size | Left title, 30484 | Right title reference |
| --- | --- | --- | --- |
| `Prize_Decor_1.png` | 175 × 48 | (10, 67) | (71, 67) |
| Badge | 64 × 43 | `Prize_canChose_2.png` at (1, 4), tail right | `Prize_canChose_1.png` at (191, 4), tail left |
| `Prize_Text_1.png` | 116 × 69 | (37, 37) | (103, 37) |

For 30484 the exposed artwork used for alignment spans x = 167–241 and y = 10–116. The fitted patch correlation was 0.96348. This measures agreement in the visible area only. The hidden area under the JP text still needs visual review in the [approval workflow](../Plans/01_prize_gacha_cli.md).

The existing English references were in the parent `BannerGacha` folder. The designated `BannerGacha\PrizeGacha` directory was empty at inspection. No 30484 translation was found in that tree. The approved destination is in PriconneRe-TL. Neither the cache nor the review folder is the installation directory.
