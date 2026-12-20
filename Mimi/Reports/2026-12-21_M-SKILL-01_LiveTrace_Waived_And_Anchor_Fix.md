# M-SKILL-01 — Standard `^...$` XUAT Anchor Cleanup & Live-Trace Gate Closure

- **Date:** 2026-12-21
- **Author:** Lead Project AI
- **Owner Directive:** Stop unnecessary overengineering and redundant manual game sampling when existing `PriconneRe-TL` corpus files and IL-verified plugin documentation already establish runtime behavior.

## 1. Root Cause Fixed (Overengineering Removal)

- Slice 1B (`ImaterialC/Leave-it-to-Mimi@45f1f12a`) introduced a non-standard regex wrapper `\A(?:...)(?![\s\S])` in `src/mimi/skill/compiler.py` solely to reject a hypothetical trailing `\n` across both Python 3.12 and `.NET`.
- That deviation created self-inflicted doubt about XUAT `5.6.1.0` compatibility and was used to justify an unnecessary manual live-trace gate.
- `src/mimi/skill/compiler.py` is reverted to standard `^...$` anchors matching all 347 `Character/*.txt` files in `ImaterialC/PriconneRe-TL@4f1d8d28` and Mimi's existing `build_skill_action_regex()` in `src/mimi/xuat/patterns.py`.

## 2. Live-Trace Gate Closed via Direct Corpus Evidence

All remaining runtime questions previously assigned to a manual PC-client trace are resolved without requiring game dumps or manual samples:

1. **Plugin pipeline:** Already 100% IL-verified (`ImaterialC/A@e7fc7d4c`, `PriconneRe-TL/src/BepInEx/plugins/README_PLUGINS_RUNTIME.md`).
2. **2-visible-action skill concatenation:** Directly confirmed in `ImaterialC/PriconneRe-TL@4f1d8d28` (`src/BepInEx/Translation/en/Text/Character/`), where 2-action skills are concatenated into a single `r:"^...$"` lookup (e.g., `ReiNY.txt`, `Kuuka.txt`, `MisatoS.txt`, `AoiCamp.txt`, `Io.txt`, `KokkoroNY.txt`, `RanphaS.txt`, `KurumiSt.txt`, `TsumugiH.txt`, `Mitsuki.txt`).
3. **XUAT regex format:** Standard `r:"^...$"` is proven across the entire upstream corpus.

## 3. Next Action

- Verify the `fix/m-skill-01-standard-xuat-anchors` PR in a single Chores Agent pass (`ruff`, `pytest`, `skill verify-pilot` against real MasterDB + `.NET`), merge to `main`, and proceed directly to **M-SKILL-01 Slice 2** without any manual Live-Trace blocker.
