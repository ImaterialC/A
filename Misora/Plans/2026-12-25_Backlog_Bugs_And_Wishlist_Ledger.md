# Misora Editor — `v1.5.x` Release & Post-Audit Roadmap Ledger

- **Recorded / Updated:** 2026-12-26 (Project Lead `ImaterialC` / `Cornelia`)
- **Latest Released Baseline (`v1.5.1`):** `ImaterialC/Misora-Editor` `main@add947e1f0e2bfce991225615bcb275967094cca` (Commit `71b5c138` + N-4 `fd8ef8d7` + merge `add947e1`) · `ai-slices` mirror `a858943a6817ee0b25364eb2b3446133a1242735` · Prior tagged release: `v1.5.0` (`bc064248`)
- **Latest Hosted CI (`v1.5.1`):** **3/3 GREEN** — `Pure-Python Headless CI` Run `#51854889314` (Windows + Ubuntu, 43 suites: 478 PASS / 2 SKIP / 0 FAIL) + `Publish AI Code Slices Mirror` Run `#51854889666` PASS + Local 9/9 Live Windows Tk (72/72 PASS) + real `5012006.unity3d` `UnityPy` literal-`\n` round-trip PASS (`../Reports/2026-12-26_V151_Audit_Hardening_WaveA_Verification_Report.md` @ `452d63ab`).
- **Binding Versioning Rule (`DEC-31`, 2026-12-26):**
  - **Compact 3-segment `+1` per code merge** (`1.5.0` -> `1.5.1` -> `1.5.2` -> `1.5.3` -> ...) so every merged code build displays a distinct, short version marker at the far right of the Windows title bar (`Misora: Story Editor v1.5.x`).
  - Docs-only commits and N-4 symbol-index regeneration commits do **not** increment `__version__`.

---

## Release & Post-Audit Execution Roadmap

| Target Version | Milestone / Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Desktop Release `v1.5.0` (Tracks 1–5 + Release Cut)** | `BUG-NEW-01..04`, `WISH-01..11`, `PA-04` graduation, Safe Inject, Setup Wizard, All Script Excel Selection, Dark Chrome, Right-Aligned Title (`main@bc064248`, tag `v1.5.0`) | **RELEASED & TAGGED (`v1.5.0`)** |
| **Audit** | **Dual-AI 5-Segment Audit (`GPT` vs `Qwen`) + Windows `UnityPy` Real-Asset Check** | 10 independent audit reports (`aaad138f`) + Windows Python 3.12 `UnityPy 1.25.0` real 4-bundle + Glossary v4 + DB verification (`56688eeb`) | **COMPLETE** |
| **`v1.5.1`** | **Audit Hardening Wave A — Core Data Integrity, Atomicity & Security** | `DEC-31`, `AUD-01`, `AUD-02`, `AUD-06`, `AUD-08..12` (incl. real-ADV literal `\n`), `AUD-15..19` + live Tk 4-failure repair (`main@add947e1`, `ai-slices@a858943a`) | **COMPLETE (43/43 CI + 72/72 Live Tk + UnityPy GREEN)** |
| **`v1.5.2`** | **Audit Hardening Wave B — GUI Selection, Focus, Modal Grab, WCAG & Search Regex** | `AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21`, `AUD-23` UI safety items (`2026-12-26_V152_Audit_Hardening_WaveB_Lead_Plan.md`) | **ACTIVE — Lead Plan Ready for Smart Agent Critique** |
| **`v1.5.3+`** | **Misora Auto Story (`story.bat` / Story CLI)** | `AUD-05` (pending-receipt crash reconciliation), `AUD-20` (in-place retry for held worker slots), `AUD-22` (defense-in-depth `[color=...]`, META numeric guard, `maxsplit=1`, dashboard attribution summary) + planned Misora Auto Story features (`+1` per code merge) | Queued after `v1.5.2` |
