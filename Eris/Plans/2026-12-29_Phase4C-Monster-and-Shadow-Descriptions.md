# Eris Phase 4C Monster and Shadow descriptions

Players should be able to read the full English Boss or Shadow description on Android, including skills a Shadow borrows from a playable unit. Reuse existing translations, wrap at English word boundaries and let players scroll to the last line.

## In scope

- Trace Boss comments and overrides, enemy skills and playable base, skill+ and 6-star descriptions from MasterDB through the compiler and native runtime to Monster Detail.
- Compare the installed PC plugin and config with the Rev 4 contract and pinned source. Account for `DetailLabel` clones, hanging markers, scroll range and the visible scrollbar.
- Plan a configurable Shadow marker such as `ShadowBulletSymbol = ►`. Wrapped lines should align with the skill text.
- Check JP 330 ARM64 call sites for inlining and measure hook spans. Keep the 16-byte Dobby minimum.
- Inventory Shadow text outside the dialog and identify where it fits in [Phase 4C](./2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md).

## Open questions

- Should the first release also translate dynamic Shadow names outside Monster Detail, or should that ship separately through Phase 4C’s shared UI translation work?
- Which text reaches the dialog already translated, and where would a missing translation still need handling?
- Which native calls reliably cover initial display, reuse and scrolling without unsafe hooks?

## Evidence to check

Use [Eris at 10d86af7](https://github.com/ImaterialC/Eris/tree/10d86af722663c1aa5c00c1478a0e700976f022c), [PriconneRe-TL at b8de1bd1](https://github.com/ImaterialC/PriconneRe-TL/tree/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6), [XUAT at 16354275](https://github.com/ImaterialC/XUAT-for-Priconne/tree/163542757407c6fd13424123bd0817fe006b9125/src/PriconneBossDescFixup) and the [tutorial crash findings](../Reports/2026-12-29_Tutorial-Story-Crash-Fix-Handoff.md). Distinguish static evidence from behavior still requiring device verification.
