# Misora `v1.6.9` Post-Audit Remediation — Master Implementation Roadmap (Rev 3: Single-Branch, Single-Final-Gate `v1.6.10`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9`, `v1.6.9`)
- **Single Integration Branch:** `fix/v1610-v169-audit-remediation` -> **ONE release (`v1.6.10`)**
- **Audit Source Pack (Rev 3.1 — 31 Reports, 488,354 B, 532 Raw Entries Reconciled):**
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Cross_Audit_Recapitulation.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md`

---

## 0. Execution Model — NO Per-Wave Chores, NO Per-Wave Testing, ONE Final Gate

Waves 0–5 are **coding slices on ONE shared branch** (`fix/v1610-v169-audit-remediation`) to keep Smart Agent context clean and prevent blast-radius confusion — **NOT** 6 separate test cycles, **NOT** 6 Chores handoffs, and **NOT** 6 releases.

- **During Waves 0–5 (Coding Only):**
  - Smart Agent implements one wave at a time on `fix/v1610-v169-audit-remediation`.
  - After each wave: **in-memory `compile()` syntax check on touched `.py` files ONLY** (`0 .pyc`).
  - **ZERO** unittest/Tier-2 runs between waves.
  - **ZERO** Chores Agent handoffs between waves.
  - **ZERO** `MISORA_SYMBOL_INDEX.md` regenerations between waves.
  - **ZERO** intermediate PRs, merges, or version bumps between waves.
- **Once After Final Coding Wave Completes (Single Consolidated Gate):**
  - Bump `__init__.py` -> `"1.6.10"`, sync `CHANGELOG.md` & `PROJECT_STATE.md`.
  - Run **1x** full headless Tier-2 (`37` suites) + **1x** deferred Track 0 Windows Live Tk & real `UnityPy` verification.
  - Commit code (**Commit 1**), run **1x** `tools/generate_symbol_index.py` + `--check`, commit `docs/architecture/MISORA_SYMBOL_INDEX.md` (**Commit 2**).
  - Open **1x** PR -> **1x** Hosted CI (`ubuntu-latest` + `windows-latest`) -> merge -> **1x** release (`v1.6.10`).

---

## 1. Six-Wave Coding Breakdown (+ Optional Wave 6 Structural Refactor)

| Wave | Domain & Boundary | Included Master IDs | Excluded / Adjudicated | Primary File Scope |
|---|---|---|---|---|
| **Wave 0** | CI/Release Unblock, Live Game `youagain`, Tier Routing & Hygiene (`Seg 15` + `LIVE-B01`) | `S15-B01..B07`, `S15-B09..B12`, `S15-OP03`, `LIVE-B01` | `S15-B08` (`ADJ-06` False Pos) | `.github/workflows/{ci-headless,release}.yml`, `tests/{run_tier,test_architecture_guard,test_release}.py`, `core/{word_wrap,__init__,bundle_integrity,story_apply,story_qc}.py`, `ui/kernels/word_wrap_kernel.py`, `tools/generate_symbol_index.py`, `tools/release/*`, `.gitignore`, `AGENTS.md`, `docs/project/TEST_DEBT.md`. **Plan Rev 3 published.** |
| **Wave 1** | Pure-Python Core: AST, Wrap, PA-04, Encoding, Bundle I/O, Integrity, Media & CAT ADV (`Seg 07 + 08 + 09`) | `S07-B01..B13`, `S08-B01,B04..B16`, `S09-B01..B06` | `S08-B02` (`ADJ-01` False Pos), `S08-B03` (`ADJ-02` Overstated) | `core/{story_ast,continuation_box,word_wrap,text_encoding,script_codec,undo_journal,bundle_io,monobehaviour_io,bundle_integrity,installed_bundles,inject_workflow,subtitle_doc,lipsync_others,adv_commands,adv_edits,ruler_tiers}.py`, `ui/kernels/adv_host_kernel.py`. **Watch:** `TRAP-ADV-DIALECT`. |
| **Wave 2** | Backend Security, Search ReDoS, XUAT Sync, Glossary v4 & MTL/MeCab/Logger (`Seg 10 + 11`) | `S10-B01..B09`, `S11-B01..B15` | `S11-B12` (`TRAP-ABI` — Windows `AtleCont.dll` ABI check required first) | `core/{search_engine,xunity_sync,xuat_index,text_encoding,mtl_engine,ngui_tags,security,logger,setup_wizard,win32_process}.py`, `core/glossary_v4/{masking,catalog}.py`, `core/mtl_plugins/{__init__,atlas_supervisor,custom_cli_plugin}.py`, `core/mecab/{formatter,python_backend,runtime}.py`. **Watch:** `TRAP-XUAT-PARITY`. |
| **Wave 3** | Auto Story CLI v4 Pipeline, QC, Web/Reset & HTML Dashboard (`Seg 12 + 13 + 14`) | `S12-B02..B20`, `S13-B01..B08`, `S14-B01..B06` | `S12-B01` (`ADJ-01` False Pos) | `core/story_{worker,qc,packet,apply,holds,files,reset,web,parallel,dispatch,dashboard,config}.py`, `story.bat`. **Watch:** `core/story_worker.py` stays 100% stdlib-only. |
| **Wave 4** | Desktop Core Kernels: Doc I/O, Persistence, Undo, Replace & Raw/Clipboard (`Seg 04`) | `S04-B01..B23` | None | `ui/kernels/{document_io,persistence,undo,replace,box_clipboard_raw}_kernel.py`, `ui/replace_prescan_dialog.py`. **Watch:** zero module-scope `import misora`, preserve `DEC-18`/`DEC-21`. |
| **Wave 5** | Desktop GUI: Shortcuts, Focus, Preview, WCAG, Mixins, Dialogs & MTL/XUAT UI (`Seg 01 + 02 + 03 + 05 + 06`) | `S01-B01..B13`, `S02-B01..B22`, `S03-B01..B20`, `S05-B01..B12`, `S06-B01..B18` | `S01-B04` (`ADJ-03` Owner UX call before changing) | `misora.py`, `ui/{live_preview,dark_menubar,preview_ruby,theme_utils,pa01_layout,ruby_layout,ruby_view,dual_view,subtitle_editor,xuat_cache,mtl_drawer_helpers,tier2_restore_dialog}.py`, `ui/mixins/{speaker_autocomplete,all_script_view,side_drawer,panels,bottom_dock,mtl_drawer}.py`, `ui/dialogs/{common,continuation_warning,debug_console,options_modal,bundle_audit_common,mtl_batch_dialog,mtl_assistant_dialog}.py`, `ui/dialogs/options_tabs/ai_log_tab.py`, `ui/kernels/{theme_style,box_edit,bundle_tools,lifecycle_prefs,mtl_host,xuat_host,glossary_host}_kernel.py`. **Watch:** 9-mixin MRO lock, `OptionsSettingsModal.CATEGORIES`, `ui/ruby_layout.py` zero `tkinter`, `ADJ-04` (`_ai_prompt_panel`). |
| **Final Gate** | **Single Consolidated Test, N-4 & Release (`v1.6.10`)** | All Waves 0–5 | — | Bump `__init__.py` (`1.6.10`) + `CHANGELOG.md` + `PROJECT_STATE.md` -> 1x Tier-2 run + 1x Track 0 Windows Live Tk & Real `UnityPy` -> Commit 1 -> N-4 regenerate/`--check` -> Commit 2 -> 1x PR -> 1x Hosted CI -> release `v1.6.10`. |
| **Wave 6 (Optional)** | Pure Structural `OVERENG` Refactors (`v1.6.11` / `v1.7.0`) | Top `OVERENG` items from Ledgers A/B/C | Pure refactor — zero behavior change | Table-driven theme applier, shared `SingleFlightSupervisor`, 1-lock `logger.py`, shared modal-grab helper, `O(1)` revision caches, remove production mock-introspection branches, `req_meta` dataclass, decompose god-functions. Only after `v1.6.10` ships. |

---

## 2. Live-Verified Agent Trap & False-Positive Guardrails (Mandatory Reference Across Waves 0–5)

| Guardrail ID | Target Audit ID | Live Code Evidence (`8ced16c5a67a`) | Mandatory Agent Directive |
|---|---|---|---|
| **ADJ-01 (FALSE POSITIVE)** | `S08-B02`, `S12-B01` | `core/tier2_backup.py:61-63`, `core/story_worker.py:594-598`: CPython 3.8+ defines `stat.FILE_ATTRIBUTE_REPARSE_POINT` unconditionally on POSIX (`hasattr == True` proven in Qwen Seg 10 Linux sandbox). | **DO NOT** treat as P0/P1 outage. Optional `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` is 1-line P3 hygiene only. |
| **ADJ-02 (OVERSTATED)** | `S08-B03` | `ui/kernels/tier2_kernel.py` `capture()` already executes `doc._tier2_verified_sha = None` before every save attempt. | **DO NOT** alter `tier2_kernel` protocol; optionally add defensive reset at top of `save_bundle_story()`. |
| **ADJ-03 (INTENTIONAL GUARD)** | `S01-B04` | `ui/live_preview.py:525-534` early return while focused on `txt_dialogue` was intentionally added in `v1.6.9` (`6ec7f0ab`) to prevent typing line 4 from yanking the user into read-only Legacy mid-sentence. | **DO NOT** delete blindly! Confirm owner UX choice before changing. |
| **ADJ-04 (DIRECTION TRAP)** | `S01-B03` | `misora.py` & `ui/mixins/side_drawer.py:203-209` assign **`self._ai_prompt_panel`**; `_get_active_text_widget` already reads `"_ai_prompt_panel"`. Only `_is_auxiliary_input_widget` (`misora.py:1920`) has the typo `"ai_prompt_panel"`. | Fix ONLY `_is_auxiliary_input_widget` to read `"_ai_prompt_panel"`. **DO NOT** rename `self._ai_prompt_panel`. |
| **ADJ-06 (FALSE POSITIVE)** | `S15-B08` | `.github/workflows/backup-to-gdrive.yml` (`6176c162`, lines 41–42) ALREADY has `COMMIT_SHA: ${{ github.sha }}` and `COMMIT_MSG: ${{ github.event.head_commit.message }}`. | **SKIP `S15-B08` completely.** |
| **TRAP-N4-LOCK** | `S15-B07` | `tests/test_architecture_guard.py:101` hard-asserts `":(glob)core/*.py"` in `INDEXED_PATHSPECS`, and `tools/generate_symbol_index.py:48-69` aborts on dirty `.py` files. | Update `test_architecture_guard.py:101` with `generate_symbol_index.py`; run N-4 regeneration **ONCE at Final Gate** after Commit 1. |
| **TRAP-CI-PINS** | `S15-B01..B03` | `tests/test_mecab_ruby_headless_contract.py:1229-1239` pins `permissions:\n  contents: read`, `-m tests.run_tier`, `not upload-artifact`, and `mtl_engine.APP_VERSION == __version__`. | Preserve all 4 pins when editing `ci-headless.yml` and bumping `__version__` at Final Gate. |
| **TRAP-RELEASE-REGEX** | `S15-B09` | Both `tools/release/__init__.py:14` (`read_repo_version`) AND `tools/release/release_notes.py:12` (`previous_tag`) hardcode `r"\d+\.\d+\.\d+"`. | Relax BOTH with one shared `VERSION_RE` constant; never retry HTTP `5xx` or timeouts in `misora_announce.send()` (retry `429` only). |
| **TRAP-ABI** | `S11-B12` | `core/mtl_plugins/atlas_worker.py:143-185`: `TranslatePair` passes `byref(size)` then reads NUL-terminated `ctypes.string_at(outp.value)`. | **DO NOT** change to `string_at(outp.value, size.value)` before verifying `AtleCont.dll` ABI on Windows. |
| **TRAP-XUAT-PARITY** | `S10-B06` | `core/xunity_sync.py:217-236` & `core/xuat_index.py:90-101` follow MAP-063 XUnity parity tested in `tests/test_stab_w1_07_xuat_norm_escape_index.py`. | **DO NOT** break MAP-063 XUnity C# parity when addressing `S10-B06`. |
| **TRAP-ADV-DIALECT** | `S09-B01`, `S09-B02` | `core/adv_commands.py` (`7=TAG, 8=GOTO, 11=CHOICE, 41=WINDOW_VISIBLE, 80=EFFECT_ENV`) vs `core/story_ast.py` (`7=BGM, 8=SE, 11=WAIT, 41=bloom, 80=window_visible, 91/92/122=choice/jump`). | **DO NOT** blind-union `{7,8,11,91,92,122}` (official `91=SE_EFFECT`, `92=CHARACTER_UP_DOWN`, `122=TEXT_START`). Inspect real bundle IDs vs legacy v2 first. |
| **TRAP-ARCH-LOCKS** | All Waves | `tests/test_architecture_guard.py` + `AGENTS.md` | Zero `tkinter` in `core/**` & `ui/ruby_layout.py`; zero module-scope `import misora` in `ui/**`; zero `core.*` in `core/story_worker.py`; never alter `MisoraApp` 9-mixin MRO; never add Tkinter widget or proprietary `.unity3d` tests; `0 .pyc` files. |
