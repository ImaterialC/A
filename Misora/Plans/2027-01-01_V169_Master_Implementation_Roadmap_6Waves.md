# Misora `v1.6.9` Post-Audit Remediation — Master Implementation Roadmap (6 Functional Waves + Optional Refactor Wave)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9`, `v1.6.9`)
- **Audit Source Pack (Rev 3):**
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Cross_Audit_Recapitulation.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md`

---

## 1. Why Split Into 6 Functional Waves (+ 1 Optional Refactor Wave)?

Attempting to fix 214 deduplicated audit findings in 1–2 mega-PRs guarantees regression noise, broken invariants, and review fatigue. Splitting by **strict subsystem ownership and risk dependency** gives **6 clean, independently testable release waves (`v1.6.10`–`v1.6.15`)** plus **1 optional structural cleanup wave**:

| Wave | Target Version | Domain & Scope | Included Master IDs | Primary Goal & Why This Order |
|---|---|---|---|---|
| **Wave 0** | **`v1.6.10`** | CI/Release Unblock, Live Game `youagain`, Tier Routing & Hygiene (`Seg 15` + `LIVE-B01`) | `S15-B01..B07,B09..B12`, `LIVE-B01` *(excludes `S15-B08` -> `ADJ-06` False Positive)* | **Must go first:** CI Step B is deadlocked (`AGENTS.md` `6,250 B > 6,144 B`), release commits skip unit tests, `core/mecab/` & `misora.py` miss Tier 2, and `youagain` is actively visible in the live game. Detailed plan already authored: `2027-01-01_Wave0_v1610_Implementation_Plan.md`. |
| **Wave 1** | **`v1.6.11`** | Core AST, Word Wrap, PA-04, Encoding, Bundle I/O, Integrity, Media & CAT ADV (`Seg 07 + 08 + 09`) | `S07-B01..B13`, `S08-B01,B04..B16`, `S09-B01..B06` *(excludes `S08-B02/B03` -> `ADJ-01/02`)* | **Pure Python `core/` foundation** (zero Tk). Secures save-time SHA/identity guards, atomic `.bak`, composite ADV target keys, `Audit.parallel` watchdog, `delete_artificial_box` rollback, `BoxSnapshot` extra voices, PA-04 merge parent identity, `from_v2_text` fail-closed, `UndoJournal` coalescing, and CAT ADV opcode dialect normalization before touching desktop kernels. |
| **Wave 2** | **`v1.6.12`** | Security, Search ReDoS, XUAT Sync, Glossary v4 & MTL/MeCab/Logger Backend (`Seg 10 + 11`) | `S10-B01..B09`, `S11-B01..B15` | **Isolated backend engines** (zero Tk). Closes LLM URL credential bypass, `dpapi:` send guard, `scrub_secrets`, ReDoS quadratic `a*a*Z` + disjoint-alternation FP, `batch_sync` rollback, XUAT alias-before-real dedupe, bare-URL masking, catalog 32 MiB cap, `TagMasker` orphan/empty ruby & foreign-marker strictness, EUC-JP MeCab splitter, finite timeouts, and `logger.py` dropped-count + lock-order inversion. |
| **Wave 3** | **`v1.6.13`** | Auto Story CLI v4 Pipeline, QC, Web/Reset & HTML Dashboard (`Seg 12 + 13 + 14`) | `S12-B02..B20`, `S13-B01..B08`, `S14-B01..B06` *(excludes `S12-B01` -> `ADJ-01`)* | **Standalone Auto Story automation stack** (zero Tk). Closes `Reset All` remote allow-list drift, `choice_length_mismatch` zero-FP breach, `story_apply` PA-04 crash-recovery + `require_provenance` + `pending` clobber, `story_worker` `@v4` echo / `box_staged` salvage / `auto_fix` metadata, `story_parallel` cancel parity, `story_dispatch` dry-run conflict, `story_web` REST ancestry parity, and `story_dashboard` CSP inline styles + single-pass `@LIVE_CONFIG@`. |
| **Wave 4** | **`v1.6.14`** | Desktop Core Kernels: Doc I/O, Persistence, Undo, Replace & Raw/Clipboard (`Seg 04`) | `S04-B01..B23` | **Highest-risk desktop state machine** (isolated in its own wave so review is razor-sharp). Closes bulk-file Undo disk-divergence check, transactional delta replay + batch rollback, `_update_views` error-recovery owner safety, `_sync_open_bundle_after_disk_restore` subtitle fix, plain-text/v2 save conflict preflight, Raw edit flush/save-project safety, and flush/reload/casing symmetry. |
| **Wave 5** | **`v1.6.15`** | Desktop GUI: Shortcuts, Focus, Preview, WCAG, Mixins, Dialogs, MTL/XUAT UI (`Seg 01 + 02 + 03 + 05 + 06`) + **Track 0 Windows Sign-Off** | `S01-B01..B13`, `S02-B01..B22`, `S03-B01..B20`, `S05-B01..B12`, `S06-B01..B18` *(owner call on `S01-B04` -> `ADJ-03`)* | **All Tk UI surfaces unified** after core & kernel foundations are rock-solid. Closes viewer `Ctrl+Shift+V` leak, `ai_prompt_panel` typo, locked-box Preview unlock, `BatchTranslateDialog` invisible grab lock, preview `[color=...]`/`[/]`, WCAG contrast floor, `DebugConsole` detach/tail-follow, Dual View `O(1)` cache, side-drawer pin, `exportselection=False`, shared modal-grab helper, MTL scratchpad preservation & atomic single-apply rollback. Culminates in full **Track 0 Live Windows Tk + Real `UnityPy` 4-bundle hardware gate**. |
| **Wave 6 (Optional)** | **`v1.6.16` / `v1.7.0`** | High-Payoff Structural `OVERENG` Refactors | Top `OVERENG` items from Ledgers A/B/C | **Pure refactor — zero behavior change:** table-driven theme applier, shared `SingleFlightSupervisor`, 1-lock `logger.py`, remove production mock-introspection branches (`story_holds`, `xunity_sync`, `glossary_host_kernel`, `search_replace`, `replace_prescan_dialog`), `req_meta` dataclass, decompose `story_dispatch`/`story_workflow` god-functions. Only executed after Wave 0–5 are tagged and stable. |

---

## 2. Live-Verified Agent Trap & False-Positive Guardrails (READ BEFORE CODING ANY WAVE)

Every trap below was **directly verified against canonical `ImaterialC/Misora-Editor @ 8ced16c5a67a` source code** by Lead AI so coding agents do NOT break working features or waste effort on false leads:

| Guardrail ID | Target Audit ID | Live Code Evidence (`8ced16c5a67a`) | Mandatory Agent Directive |
|---|---|---|---|
| **ADJ-01 (FALSE POSITIVE)** | `S08-B02`, `S12-B01` | `core/tier2_backup.py:61-63`, `core/story_worker.py:594-598`: CPython 3.8+ defines `stat.FILE_ATTRIBUTE_REPARSE_POINT` unconditionally on POSIX (proven by Qwen Seg 10 live Linux run: `hasattr == True`). | **DO NOT** treat as a P0/P1 outage or rewrite POSIX stat logic. Optional `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` is harmless 1-line hygiene only. |
| **ADJ-02 (OVERSTATED)** | `S08-B03` | `ui/kernels/tier2_kernel.py` `capture()` already executes `doc._tier2_verified_sha = None` before every save attempt. | **DO NOT** alter `tier2_kernel` protocol; optionally add defensive `doc._tier2_verified_sha = None` at entry of `save_bundle_story()`. |
| **ADJ-03 (INTENTIONAL GUARD)** | `S01-B04` | `ui/live_preview.py:525-534` early return in `on_dialogue_content_changed` while focused on `txt_dialogue` was intentionally added in `v1.6.9` (`6ec7f0ab`) to stop typing line 4 from yanking the user into read-only Legacy mid-sentence. | **DO NOT** delete this early return blindly! Wait for explicit owner UX call (recommended: keep focused typing editable, update docstring, and trigger mode re-evaluation on focus-out or explicit preview toggle). |
| **ADJ-04 (DIRECTION TRAP)** | `S01-B03` | `misora.py` init (`self._ai_prompt_panel: Optional[Any] = None`) & `ui/mixins/side_drawer.py:203-209` assign **`self._ai_prompt_panel`** (underscored); `_get_active_text_widget` already reads `"_ai_prompt_panel"`. Only `_is_auxiliary_input_widget` (`misora.py:1920`) has the typo `"ai_prompt_panel"`. | Fix ONLY `_is_auxiliary_input_widget` to read `"_ai_prompt_panel"`. **DO NOT** rename `self._ai_prompt_panel` to public. |
| **ADJ-06 (FALSE POSITIVE)** | `S15-B08` | Verified verbatim in `.github/workflows/backup-to-gdrive.yml` (commit `6176c162`, lines 41–42): `COMMIT_SHA: ${{ github.sha }}` and `COMMIT_MSG: ${{ github.event.head_commit.message }}` are ALREADY distinct and correct. | **SKIP `S15-B08` completely.** Qwen misread the YAML. |
| **TRAP-ABI** | `S11-B12` | `core/mtl_plugins/atlas_worker.py:143-185`: `TranslatePair` receives `byref(size)` then reads `ctypes.string_at(outp.value)`. | **DO NOT** blindly change to `ctypes.string_at(outp.value, size.value)` without confirming `AtleCont.dll` ABI (whether `size` is byte length, char count, or buffer capacity — could truncate or overread on live 32-bit ATLAS). Verify on Windows hardware first or clamp safely only after ABI check. |
| **TRAP-XUAT-PARITY** | `S10-B06` | `core/xunity_sync.py:217-236` & `core/xuat_index.py:90-101` (`escape_xuat_value` / `unescape_xuat_value`). | **DO NOT** rewrite without checking `tests/test_stab_w1_07_xuat_norm_escape_index.py` (MAP-063 XUnity parity contract). Any change must preserve XUnity.AutoTranslator's actual C# parser behavior. |
| **TRAP-ADV-DIALECT** | `S09-B01`, `S09-B02` | `core/adv_commands.py` (`7=TAG, 8=GOTO, 11=CHOICE, 41=WINDOW_VISIBLE, 80=EFFECT_ENV`) vs `core/story_ast.py` (`7=BGM, 8=SE, 11=WAIT, 41=bloom, 80=window_visible, 91/92/122=choice/jump`). | **DO NOT** blindly union `{7,8,11,91,92,122}` (in official Priconne Assembly-CSharp, `91=SE_EFFECT`, `92=CHARACTER_UP_DOWN`, `122=TEXT_START`!). First verify which numeric IDs real Priconne `.unity3d` binaries emit vs legacy `story_ast._CMD_MAP` names, then establish explicit dialect detection/fail-closed behavior. |
| **TRAP-ARCH-LOCKS** | All Waves | `tests/test_architecture_guard.py` + `AGENTS.md` | (1) Zero `tkinter` in `core/**` and `ui/ruby_layout.py` (Rule 22). (2) Zero `import misora` in `ui/**`. (3) Zero `core.*` imports in `core/story_worker.py` (standalone worker). (4) Never alter `MisoraApp` 9-mixin MRO prefix. (5) Never add live-Tk widget tests or proprietary `.unity3d` fixture tests. (6) Always run `tools/generate_symbol_index.py` + `--check` whenever indexed Python files change, and verify `0 .pyc` files. |

---

## 3. Plan Publication Schedule (One Wave at a Time)

To keep execution disciplined and evidence-backed:
1. **Wave 0 (`v1.6.10`) Plan:** **PUBLISHED NOW** -> `Misora/Plans/2027-01-01_Wave0_v1610_Implementation_Plan.md`.
2. **Wave 1 (`v1.6.11`) Plan:** Published immediately after Wave 0 merges and Hosted CI turns green on Ubuntu + Windows.
3. **Waves 2–5 Plans:** Each authored by Lead AI after live-verifying the target files on the new post-Wave `HEAD` so line anchors and contracts never drift.
