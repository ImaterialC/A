# XUAT-for-Priconne | Monster / Boss Description Plugin Split & Credit Plan

Status: **Planned (Design Note)** — Kept separate from `PriconneTLFixup.dll` to preserve clean attribution and future-proof compatibility with `Leave-it-to-Mimi` (`main` @ `4eb75262`).

## Context & Rationale
- **Legacy coupling:** `PriconneTLFixup.dll` currently hooks `Elements.PartsMonsterDetailTextController.Initialize` (`SkillDescriptionPatch`) to join monster-detail plates with `"\n"` and `Elements.PartsMonsterDetailTextPlate.SetText` (`MonsterDetailOverflowPatch`) to manage label overflow.
- **Why split into a dedicated DLL:**
  - Keeps `PriconneTLFixup.dll` focused on existing UI/runtime fixes while isolating boss-description assembly/lookup in a dedicated plugin (e.g., `PriconneBossDescFixup.dll`).
  - Allows independent attribution: **Dakari** (original runtime patch lineage) and **Cornelia** (rebuild, two-layer lookup, and `Leave-it-to-Mimi` alignment).
  - Enables retiring `MobsRegex.txt` / `ShadowRegex.txt` once full-block `0_MasterDB/Enemies.txt` parity is confirmed.

## Target Architecture (Synchronous Two-Layer Lookup)
1. **Layer 1 — Whole-block literal lookup (`0_MasterDB/Enemies.txt`):** Assemble boss description plates into the canonical block string and query XUAT's in-memory dictionary synchronously (O(1), zero regex, zero frame delay).
2. **Layer 2 — Translate-then-join fallback (`BossDesc.txt` / legacy):** If no whole-block match exists, resolve each plate synchronously via XUAT cache first, then join English plates with `"\n"` before applying overflow/scroll layout.
3. **Safety guardrails:** No timer/coroutine delays (avoids 1-frame JP flicker), no direct mutation of encrypted `0003.cdb`, and keep `MobsRegex.txt` retirement gated behind verified whole-block coverage.

## Handover Note for Downstream AI
- Source of truth for Mimi pipeline state: `ImaterialC/Leave-it-to-Mimi` `main` @ `4eb75262`.
- Target ecosystem repo: `ImaterialC/XUAT-for-Priconne`.
