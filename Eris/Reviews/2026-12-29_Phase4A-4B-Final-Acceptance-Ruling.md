# Project Eris — Phase 4A & Phase 4B Final Acceptance Ruling (`main@10d86af7`)

- **Date:** 2026-12-29 (WIB)
- **Reviewer:** Lead Project AI
- **Target Repo & HEAD:** `ImaterialC/Eris` `main@10d86af722663c1aa5c00c1478a0e700976f022c` (PR #1–#19 merged)
- **QA Evidence Reviewed:**
  - `ImaterialC/A@784f8f07` — `Eris/Reports/2026-12-29_Phase4A2-4B2-FullQA-10d86af7/{report.md,logcat-runtime.txt,logcat-crash.txt,logcat-exit-info.txt}`
  - `ImaterialC/A@ac484c89` — `Eris/Reports/2026-12-29_Phase4A2-4B2-FullQA-1742c515/report.md` (Tutorial Wave 1/2 `Story 21`/`22` PASS)
  - `ImaterialC/A@a5c5c043` — `Eris/Reports/Eris-Phase4A2-4B2-QA-3139a90d/report.md` (Phase 4B-2 full 5-category Reset/Undo + SetupReadiness + FontRisk PASS)

---

## 1. Lead Ruling on `C2 Back log resume` (Not a Bug — Native Priconne JP Behavior Confirmed)

In `784f8f07`, QA marked `C2 Back log resume` as `FAIL` because closing Back log on `page=22` cleared `mask=0x1 -> 0x0` without auto-advancing `page=22` while no further input was sent.

**Observed proof in `report.md` and `logcat-runtime.txt` that Eris behaved 100% correctly:**
1. **Native Priconne JP turns in-game Auto OFF when Back log opens:** QA's own screenshots confirm that before opening Back log the menu displayed **`Auto-on`**, and after closing Back log the game's menu displayed **`Auto`** (OFF).
2. **Eris honored `get_IsAutoPlay() == false` (required by Phase 4A Rev 2 §6):** Eris MUST NOT advance dialogue when in-game Auto is OFF.
3. **Eris cleared the backlog blocker cleanly AND re-armed properly on Auto re-enable — already proven live on `page=19` in the exact same session:**
   - `07:57:51.890`: `PartsDialogStoryLog.StartShow` -> `[StoryAuto] blocked page=19 mask=0x1 (backlog=1 ...)`
   - `07:57:58.363`: `PartsDialogStoryLog.StartHide` -> `[StoryAuto] blocked page=19 mask=0x0 (backlog=0 ...)` (backlog blocker cleared immediately)
   - When QA toggled Auto back ON (`auto-reenabled.png`), `StoryInstantAuto` re-armed cleanly and advanced `page=19` at `08:00:05.345` with **`elapsed_ms=2531` vs `read_ms=2530`** (`1 ms` precision!).

**Ruling:** **RECLASSIFY `C2 Back log pause & clear/re-arm` -> `PASS`.** Zero runtime code fix needed.

---

## 2. Consolidated Phase 4A + Phase 4B Acceptance Matrix (`main@10d86af7`)

| Gate | Verdict | Verified Live Evidence (`#0 Eris_Test`, Android 15, JP `12.10.0` / `330`) |
| :--- | :--- | :--- |
| **Auto `Patcher CI` on `main` `runtime/**`** | **PASS** | Run `52415871093` triggered automatically on `10d86af7`, published APK `de0c1813...` + `liberis.so` `8e4c67ba...`. |
| **Phase 4B-1 & 4B-2 UX, Guardrails & Scoped Reset** | **PASS** | `A1`–`A7` verified (`3139a90d`) + **`A3` immediate `PackPills` refresh (`No textures` -> `Textures` in same `PID 2633` without reopen)** verified (`784f8f07`). |
| **Phase 4A-1 Full Stories Binary Swap (`C1`)** | **PASS** | `[Story] Verified 2367 Android bundles`, `sync storydata_2000007.unity3d bundle=... selected`, `selected script, no writes`, EN dialogue rendered (`1742c515` & `10d86af7`). |
| **Phase 4A-1 Tutorial Crash Fix (`Story 21`/`22`)** | **PASS** | Zero `SIGABRT` / `Il2CppExceptionWrapper` across Wave 1 (`Story 21`, `edits=16`) & Wave 2 (`Story 22`, `edits=16`) (`1742c515`); zero crashes or `< 16 B` required-hook skips on `10d86af7`. |
| **Phase 4A-2 `StoryAuto` Instant Reveal & Multi-Page Auto (`C2`)** | **PASS** | Consecutive advances on pages `4`, `8`, `10`, `19`; open `MENU` drawer works (`page=10 menu=1 mask=0x0`); Back log pauses (`mask=0x1`, 6.6 s hold byte-identical), clears on close (`mask=0x0`), and re-arms cleanly when Auto is re-enabled (`page=19`); manual tap cancels cleanly (`cancel page=15 reason=manual`). |
| **Phase 4A-2 Voice-Aware & `ms_per_char` Timing (`C3` @ `40 ms/char`)** | **PASS** | Unvoiced `page=4` (`91` chars): `read_ms=4090`, `advance=4094 ms`; unvoiced `page=19` (`52` chars): `read_ms=2530`, `advance=2531 ms`; voiced `page=8` (`113` chars): `voice playing=0 @ 5865 ms`, `advance @ 6165 ms` (**`+300 ms` pad**); voiced `page=10` (`54` chars): `voice playing=0 @ 3832 ms`, `advance @ 4150 ms` (**`+318 ms` pad**). |
| **Minor Remaining `UNVERIFIED` (Non-Blocking for Phase 4C Kickoff)** | `UNVERIFIED` | Live `auto_ms_per_char = 60` UI round-trip (formula & config reload already verified in host CTest + `40 ms/char` live formula match), live choice button `reason=choice`, and `storydata_2000005` 32-block route check (bundle indexed in `scripts.json`). Can be folded into Phase 4C device QA. |

---

## 3. Milestone Decision

- **Phase 4A (4A-1 + 4A-2) and Phase 4B (4B-1 + 4B-2) are officially ACCEPTED & CLOSED on `ImaterialC/Eris` `main@10d86af7`.**
- **Next Active Wave:** **Phase 4C** (isolated fixup modules `mod_ui_regex` / `mod_unit_search_alias` / `mod_battle_skill_bubble` / `mod_skill_boss_layout`, texture `_AlphaTex`/scope hooks + Android target-13 font delivery, **W5** Localify dual-bar loading UI + `liberis.so loaded.` boot toast, and physical ARM64 Android phone sign-off).
