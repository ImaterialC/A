# Precia Banner Printer — Initial Research & Design Brief

- **Target repo:** `ImaterialC/Precia-banner-printer` (`main` @ `031e0072d0a055df0920d20916dc97520342d88a`)
- **Ecosystem repos:**
  - `ImaterialC/PriconneRe-TL` (`master` @ `d6f992108a6b0c5ab27cdaaf0dbf2eed83a6c19f`)
  - `ImaterialC/Kyouka-Asset-Explorer-Beta` (`main` @ `3100820932960811a950fcf30c9d30c01f6bf813`)

## 1. User Goal & Intended Workflow

Build **Precia**, an English-only, modular CLI-first tool (GUI only later if CLI proves out) for automating Japanese-to-English banner localization in *Princess Connect! Re:Dive* as part of the `PriconneRe-TL` ecosystem:

1. **Truth Version Sync & Discovery (with Kyouka):** Actively compare Precia's recorded truth version against `Kyouka-Asset-Explorer-Beta`, trigger truth-version updates proactively when outdated, check whether new banners are already downloaded, notify the user of new banners, and download needed textures.
2. **Glossary & Synonym-Aware Candidate Lookup:** Because banner IDs often do not correspond to unit/character IDs, let the user provide a character name/ID matched against `PriconneRe-TL`'s glossary (canonical character & VA names), leverage Kyouka's synonym/alias understanding to resolve the intended character, and download candidate source textures that may match the banner.
3. **Automated Banner Generation:** Clean/reconstruct supported banners, apply localized texture templates and/or dynamic text, and produce candidate EN banner PNGs.
4. **HTML Side-by-Side QA & CLI Apply:** Output an HTML comparison preview (**Left: Original JP** vs **Right: Artificial Generated EN**). Only after human review/approval, deploy approved outputs into the local `PriconneRe-TL` texture directory via CLI.

## 2. Observed Banner Variant Diversity (From User Samples)

These samples were shared strictly as domain research context—Precia is **not** required to support every banner type:

- **Naming collisions & weak ID correlation:** Distinct banner types share similar prefixes (`banner_*`, `gacha_banner_*`, `teaser_*`), and numeric banner IDs (e.g., `10424`, `30482`, `30484`, `50475`, `10039`) do not directly encode unit IDs (`141931`, `129531`, `140931`).
- **Source artwork variations:** Datamine folders contain multiple crops/aspect ratios per unit (`still_unit_*`, `unit_plate_*`, `thumb_unit_profile_*` [horizontally stretched], `thumb_story_*` / `thumb_chara_story_top_*`).
- **Multiple banner families from one unit artwork (observed on `still_unit_140931.jpg`):**
  - Rounded-frame gacha banners with badge/text variants: `gacha_banner_50475_s.png`, `gacha_banner_50475_s_discount.png`, `gacha_banner_50475_c.png`.
  - Pop-out home banners with transparent tops, ribbons, and badge variants: `banner_c_10039.png`, `banner_s_10039.png`, `banner_s_discount_10039.png`, plus character-release pop-out banners with dynamic character/CV text (`banner_10424`).
  - Full-frame teaser images with bottom fade and centered text stacks: `teaser_50475_c.jpg`, `teaser_50475_s.jpg`.
- **Non-character banners:** Campaign/mission banners such as `banner_campaign_00001.png` contain no character artwork crop at all (stylized ribbon/text over generic scenery).

## 3. Open Research Questions for Initial Design

- What banner families actually exist in the local Kyouka / `PriconneRe-TL` datasets, and which high-value subset should Phase 1 target vs explicitly skip/route to manual handling?
- How should Precia interface cleanly with Kyouka's actual truth-version, alias/intent resolution, and download APIs/CLI, and with `PriconneRe-TL`'s Canonical Glossary v4 and target texture folders?
- What technical design (alignment/cleaning, template + dynamic typography, confidence gating, HTML preview, and CLI approval/apply) gives the highest accuracy while staying strictly modular (`AGENTS.md`) and ready for a future GUI?
- Note: Existing scaffold files in `Precia-banner-printer` (`config.example.json`, `cli/main.py`, `AGENTS.md` integration assumptions) are initial placeholders—critique, simplify, or reshape them freely based on real repo inspection.
