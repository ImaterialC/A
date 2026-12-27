# Misora Editor `v1.5.9` — Dual-AI Blind Full-Repo & Auto Story Audit Charter (10 Segments)

- **Date:** 2026-12-27
- **Target Repository & Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.9`
  - `main` SHA: `24380f09d8db820cfea581655af3e73e7e49800a`
  - `ai-slices` Mirror SHA: `3af4fae6afbffd86d6be7cc1605fe9594890e502`
- **Auditors (Dual-AI Anti-Bias Protocol):**
  - **Auditor A (GPT):** Receives ZIP of repo + Glossary v4 folder + real CDN sample bundles (`storydata`, `love` LipSync, `gacha` LipSync, `movie` subtitle). Runs real Python sandbox verification scripts on real assets and commits reports directly to `ImaterialC/A` under `Misora/Reviews/v159_audit/2026-12-27_Seg<N>_<Topic>_GPT.md`.
  - **Auditor B (Qwen):** Reads directly from GitHub `ai-slices` branch (`3af4fae6`, using Riri `ai-code-slices/` for monolithic files; never Google Drive). Runs synthetic/logic sandbox verification scripts and outputs a single copy-pasteable Markdown report block (archived by Lead to `Misora/Reviews/v159_audit/2026-12-27_Seg<N>_<Topic>_Qwen.md`).
- **Blindness Rule:** Neither auditor sees the other's report or Lead's pre-audit suspicions. Every finding must cite exact `file:line`, concrete failure mechanism or bloat proof, and sandbox reproduction evidence (distinguishing `PROVEN-IN-SANDBOX` vs `SOURCE-OBSERVED`).

---

## Three Mandatory Audit Lenses (Every Segment)

1. **Lens 1 — Bugs, Crashes & Data Corruption (`P0/P1/P2`):** Logic errors, unhandled exceptions, encoding/escaping corruption, race conditions, silent data loss, round-trip drift, security/path escapes, or platform bugs (Windows vs POSIX).
2. **Lens 2 — Operational & UX Blockers (`BLOCK`):** Any condition where a user or parallel AI worker gets stuck, locked out, forced into repetitive manual clicks, loses work on partial failures, hits silent truncation, or encounters confusing/contradictory prompts or CLI errors.
3. **Lens 3 — Overengineering, Bloat & Dead Weight (`OVERENG`):** Unnecessary abstractions, duplicated code paths, fragile Git/IO gymnastics that could be simpler and safer, stale legacy compatibility layers, or excessive file growth hurting maintainability.

---

## 10-Segment Audit Matrix

### Wave 1 — Post-`v1.5.0` New Pipelines & CAT ADV (Segmen 1–6 · High Priority Before Production Use)

| Seg | Scope & Topic | Primary Files (GPT ZIP / Qwen `ai-slices@3af4fae6`) | Sandbox Verification Focus |
|---|---|---|---|
| **Seg 1** | **Auto Story: Extraction, Packet, Glossary v4 & Bundle Apply/Receipts** | `core/story_family.py`, `core/story_packet.py`, `core/story_apply.py`, `core/story_bundle.py`, `core/story_files.py`, `core/glossary_v4/{catalog,validation,units,unit_name_composer,worker}.py`, `ai-code-slices/core__glossary_v4__masking/01..02` | Real CDN `storydata`, `love`, `gacha`, `movie` + Glossary v4: extract -> mask -> mock translate -> forced `\n` wrap -> rebuild -> reopen parity + crash receipt recovery (`pending`/`blocked`/`undo`) |
| **Seg 2** | **Auto Story: Standalone Worker, Block Parsers (`@batch` vs `@v4`), `WIRE_ECHO` & Per-Slot Isolation** | `ai-code-slices/core__story_worker/01..02` (`core/story_worker.py`) | Fuzzing `@batch` & `@v4` block parsers, `@@` escaping, JSON parity, `WIRE_ECHO`, sparse checkpoints, `audit_partial`, collapse, `AGENTS.md` hygiene, standalone zero-`core.*` import check |
| **Seg 3** | **Auto Story: Kyouka `v1.0.148` Sync, Inventory Bridge & Token Budgeting** | `core/story_kyouka.py` + `ai-code-slices/core__story_workflow/01_L1-421`..`03_L868-1288` | Malformed/partial Kyouka JSON, manifest-free `kyouka_inventory.json`, corrupted cache fallback, `estimate_episode_tokens()` & `partition_episodes_by_tokens()` on real extracted CDN packets |
| **Seg 4** | **Auto Story: 4-Mode Dispatch, Hybrid, Zero-Merge Web Worker Branches, Collect & Isolation** | `ai-code-slices/core__story_workflow/04_L1289-1751`..`06_L2169-2632` | Real bare-git E2E: `agent`/`hybrid`/`zip`/`web`, parallel `misora/<run>/<bid>` branches without PR merge, dirty checkout `collect`, private Git index failed-push retry, Hybrid resend with ready replies, `.txt`/`.json` conflicts, `publish-web`, `retry-isolated` |
| **Seg 5** | **Auto Story: Interactive Launcher UX, CLI Validation & Offline HTML Dashboard** | `ai-code-slices/core__story_workflow/07_L2633-3076`, `core/story_dashboard.py`, `story.bat` | 100+ batch / 500+ episode HTML render, CSP `nonce` + `file://` `localStorage` behavior, XSS escaping, ready-to-paste prompt accuracy for Agent/ZIP/Web, CLI flag matrix & interactive menu dead-ends |
| **Seg 6** | **CAT ADV Track (`v1.5.3`–`v1.5.5`): Projection, Calibrated Ruler, Opt-In Editing & Local 1-Box Overrides** | `core/adv_commands.py`, `ai-code-slices/core__adv_edits/01..02`, `core/ruler_tiers.py`, `ui/dialogue_ruler.py`, `ai-code-slices/ui__adv_inspector/01..02` | Run `resolve_document_adv_state`, `assess_adv_scopes`, `plan_local_adv_override`, and `prepare_local_override` on real `storydata` bundles (`12 VO`, `41`, `10 TOUCH`, branches, `PA-04`, Undo/Redo, command-only XUAT suppression) |

### Wave 2 — General Repository & Core/Desktop Health Sweep (Segmen 7–10)

| Seg | Scope & Topic | Primary Files (GPT ZIP / Qwen `ai-slices@3af4fae6`) | Sandbox Verification Focus |
|---|---|---|---|
| **Seg 7** | **Core AST, Binary/v2 Codec, UnityPy I/O, LipSync, Subtitles, `PA-04`, Wrap & Undo Journal** | `ai-code-slices/core__story_ast/*`, `core/bundle_io.py`, `core/monobehaviour_io.py`, `ai-code-slices/core__lipsync_others/*`, `ai-code-slices/core__subtitle_doc/*`, `core/subtitle_{io,codec,scripts,session}.py`, `core/continuation_box.py`, `core/word_wrap.py`, `core/undo_journal.py`, `core/script_codec.py`, `core/inject_workflow.py`, `core/workspace.py` | Real `storydata`/`love`/`gacha`/`movie` round-trips, binary/v2 losslessness, `PA-04` insert/delete/reopen, `SubtitleDocument` `float32` parity, `word_wrap` NGUI/ruby handling, undo journal rollback |
| **Seg 8** | **XUAT Sync/Index/Cleanup, Search Engine, MTL Engine, Offline Plugins, MeCab & Desktop Glossary** | `ai-code-slices/core__xuat_index/*`, `ai-code-slices/core__xunity_sync/*`, `ai-code-slices/core__xuat_cleanup/*`, `ai-code-slices/core__search_engine/*`, `ai-code-slices/core__mtl_engine/*`, `core/mtl_plugins/*` (incl. `core__mtl_plugins__atlas_supervisor`), `core/mecab/*` (incl. `core__mecab__supervisor`), `core/glossary_v4/{desktop,desktop_story}.py`, `core/security.py` | Mixed-EOL XUAT sync/cleanup, encoding/reparse safety, search fallback chains (`story -> subtitle -> lipsync`), HTTP redirect/loopback security, MeCab/ATLAS supervisor lifecycle, armed `XU003` guards |
| **Seg 9** | **Desktop Monolith `misora.py` (18,630 lines): Lifecycle, Save/Reload, Undo, Replace & Bloat Audit** | `ai-code-slices/misora/index.md` + targeted slices (`03..04` prefs/teardown, `13..17` views/raw/undo, `20..26` save/reload/replace/close, `28..35` MTL/Glossary/XUAT) | Static/AST & headless stub probes on save/reload divergence, undo/redo rollback, dirty-state races, lock remapping, memory/cache pruning, dead methods & monolith bloat |
| **Seg 10** | **Desktop UI Mixins/Dialogs, Dual View, Subtitle Editor & Repo/CI/Test Governance Hygiene** | `ui/mixins/*`, `ui/dialogs/*`, `ui/dual_view.py`, `ui/subtitle_editor.py`, `ui/xuat_cache.py`, `ui/ai_prompt_panel.py`, `ui/pa01_layout.py`, `.github/workflows/ci-headless.yml`, `tools/generate_symbol_index.py`, `misora.bat`, `story.bat`, `core/boot_guard.py`, `core/logger.py` | Mixin AST coupling, modal grab/focus/teardown leaks, dark/light contrast, DPI clipping risks, CI suite blind spots, dead/obsolete code & documentation drift |

---

## Report Output Paths (`ImaterialC/A`)

- GPT commits directly to: `Misora/Reviews/v159_audit/2026-12-27_Seg<N>_<Topic>_GPT.md`
- Qwen outputs copy-pasteable Markdown block; Lead archives to: `Misora/Reviews/v159_audit/2026-12-27_Seg<N>_<Topic>_Qwen.md`
- Final cross-audit synthesis & prioritized remediation ledger (after segments complete): `Misora/Reviews/v159_audit/2026-12-27_V159_Dual_AI_Audit_Synthesis.md`
