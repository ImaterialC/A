# Misora `v1.6.9` Post-Audit Remediation — Master Implementation Roadmap (Rev 4: All 6 Wave Plans Published · Single-Branch, Single-Final-Gate `v1.6.10`)

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor` (`main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9`, `v1.6.9`)
- **Single Integration Branch:** `fix/v1610-v169-audit-remediation` -> **ONE Consolidated Gate & Release (`v1.6.10`)**
- **Audit Source Pack (Rev 3.1 — 31 Reports, 488,354 B, 532 Raw Entries Reconciled):**
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Cross_Audit_Recapitulation.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md`
  - `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md`

---

## 0. Execution Model — NO Per-Wave Chores, NO Per-Wave Testing, ONE Final Gate

- **Waves 0–5 stack sequentially onto ONE branch** (`fix/v1610-v169-audit-remediation`).
- **Between waves:** coding + BOM-safe `compile()` on touched `.py` files + 1 local commit ONLY (`0 .pyc`, **ZERO** Tier-2 runs, **ZERO** Chores handoffs, **ZERO** N-4 regenerations, **ZERO** PRs/bumps).
- **After Wave 5 completes:** **ONE Final Consolidated Gate** (bump `1.6.10` + 1x Tier-2 37-suite gate + 1x Track 0 Windows Live Tk & real `UnityPy` 4-bundle matrix + 1x N-4 `generate_symbol_index.py` + `--check` + 1x PR & Hosted CI + release `v1.6.10`).

---

## 1. All 6 Published Wave Implementation Plans (Complete Pack)

| Wave | Domain & Boundary | Included Master IDs | Adjudicated / Guarded | Published Plan Path (`ImaterialC/A/Misora/Plans/`) |
|---|---|---|---|---|
| **Wave 0** | CI/Release Unblock, Live Game `youagain`, Tier Routing & Hygiene (`Seg 15` + `LIVE-B01`) | `S15-B01..B07`, `S15-B09..B12`, `S15-OP03`, `LIVE-B01` | `S15-B08` (`ADJ-06` False Pos) | `2027-01-01_Wave0_v1610_Implementation_Plan.md` |
| **Wave 1** | Pure-Python Core: AST, Wrap, PA-04, Encoding, Bundle I/O, Integrity, Media & CAT ADV (`Seg 07–09`) | `S07-B01..B13`, `S08-B01,B04..B16`, `S09-B01..B06` | `S08-B02` (`ADJ-01`), `S08-B03` (`ADJ-02`), `TRAP-ADV-DIALECT` | `2027-01-01_Wave1_Core_AST_Bundle_CAT_ADV_Plan.md` |
| **Wave 2** | Backend Security, Search ReDoS, XUAT Sync, Glossary v4 & MTL/MeCab/Logger (`Seg 10–11`) | `S10-B01..B09`, `S11-B01..B15` | `TRAP-ABI` (`S11-B12`), `TRAP-XUAT-PARITY` (`S10-B06`) | `2027-01-01_Wave2_Security_Search_XUAT_MTL_Logger_Plan.md` |
| **Wave 3** | Auto Story CLI v4 Pipeline, QC, Web/Reset & HTML Dashboard (`Seg 12–14`) | `S12-B02..B20`, `S13-B01..B08`, `S14-B01..B06` | `S12-B01` (`ADJ-01`), standalone `story_worker.py` | `2027-01-01_Wave3_AutoStory_CLI_Web_Dashboard_Plan.md` |
| **Wave 4** | Desktop Core Kernels: Doc I/O, Persistence, Undo, Replace & Raw/Clipboard (`Seg 04`) | `S04-B01..B23` | `DEC-18`/`DEC-21`, zero `import misora` | `2027-01-01_Wave4_Desktop_Core_Kernels_Plan.md` |
| **Wave 5 + Final Gate** | Desktop GUI (`Seg 01–03, 05–06`) + **ONE Consolidated `v1.6.10` Gate & Track 0 Sign-Off** | `S01-B01..B13`, `S02-B01..B22`, `S03-B01..B20`, `S05-B01..B12`, `S06-B01..B18`, `S06-OP07` | `ADJ-03` (`S01-B04`), `ADJ-04` (`S01-B03`), 9-mixin MRO | `2027-01-01_Wave5_Desktop_GUI_And_Final_Gate_Plan.md` |
| **Wave 6 (Optional)** | Pure Structural `OVERENG` Refactors (`v1.6.11` / `v1.7.0`) | Top `OVERENG` items from Ledgers A/B/C | Zero behavior change; only after `v1.6.10` ships | Deferred until post-`v1.6.10` sign-off |

---

## 2. Live-Verified Agent Trap & False-Positive Guardrails (Summary)

| Guardrail ID | Target Audit ID | Live Code Evidence (`8ced16c5a67a`) | Mandatory Agent Directive |
|---|---|---|---|
| **ADJ-01 (FALSE POSITIVE)** | `S08-B02`, `S12-B01` | `stat.FILE_ATTRIBUTE_REPARSE_POINT` exists on Linux CPython 3.8+ (`hasattr == True`). | Optional 1-line `getattr(..., 0x0400)` P3 hygiene only. |
| **ADJ-02 (OVERSTATED)** | `S08-B03` | `tier2_kernel.capture()` already executes `doc._tier2_verified_sha = None`. | Optional defensive reset at entry of `save_bundle_story()`. |
| **ADJ-03 (INTENTIONAL GUARD)** | `S01-B04` | `live_preview.py:525-534` early return protects focused Split typing. | Do NOT delete; keep guard, update docstring, re-eval on `<FocusOut>`. |
| **ADJ-04 (DIRECTION TRAP)** | `S01-B03` | Host stores `self._ai_prompt_panel`; typo is only in `misora.py:1920`. | Fix only `_is_auxiliary_input_widget` lookup. |
| **ADJ-06 (FALSE POSITIVE)** | `S15-B08` | `backup-to-gdrive.yml:41-42` already uses `${{ github.sha }}`. | Skip completely. |
| **TRAP-N4-LOCK** | `S15-B07` | `test_architecture_guard.py:101` locks `:(glob)core/*.py`; N-4 aborts on dirty `.py`. | Sync `test_architecture_guard.py`; run N-4 ONCE at Final Gate after Commit 1. |
| **TRAP-CI-PINS** | `S15-B01..B03` | `test_mecab_ruby_headless_contract.py:1229-1239` pins CI & `APP_VERSION`. | Preserve `contents: read`, `-m tests.run_tier`, no `upload-artifact`, `APP_VERSION`. |
| **TRAP-RELEASE-REGEX** | `S15-B09` | Both `tools/release/__init__.py` & `release_notes.py` hardcode 3-part regex. | Share one `VERSION_RE`; retry HTTP `429` only (never `5xx`/timeouts). |
| **TRAP-ABI** | `S11-B12` | `atlas_worker.py:143-185` `TranslatePair` `size` out-param. | Use NUL-bounded cap (`string_at(outp.value, size.value).split(b"\x00", 1)[0]`). |
| **TRAP-XUAT-PARITY** | `S10-B06` | `test_stab_w1_07_xuat_norm_escape_index.py` (MAP-063). | Preserve XUnity C# wire parity. |
| **TRAP-ADV-DIALECT** | `S09-B01/B02` | Official `7/8/11/41/80/91/92/122` vs legacy `story_ast._CMD_MAP`. | Never blind-union; detect dialect & fail-closed on ambiguity. |
| **TRAP-ARCH-LOCKS** | All Waves | `test_architecture_guard.py` + `AGENTS.md`. | Rule 22, zero `core.*` in `story_worker.py`, zero `import misora` in `ui/**`, 9-mixin MRO, `0 .pyc`. |
