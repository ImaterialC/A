# Misora Editor — `v1.5.x` Release & Post-Audit Roadmap Ledger

- **Recorded / Updated:** 2026-12-26 (Project Lead `ImaterialC` / `Cornelia`)
- **Latest Released Baseline (`v1.5.2`):** `ImaterialC/Misora-Editor` `main@13038ba3ebdb009d03dd098677d65d59857742c8` (Commit `2dbd7624` + N-4 `a7a4e41d` + merge `13038ba3`) · `ai-slices` mirror `7ab7357f603329c77dcb3ee6ce54d950a8ea5d0b` · Prior tagged release: `v1.5.0` (`bc064248`)
- **Latest Hosted CI (`v1.5.2`):** **3/3 GREEN** — `Pure-Python Headless CI` Run `#51921493402` (Windows + Ubuntu, 43 suites: 484 PASS / 2 SKIP / 0 FAIL / 0 ERROR) + `Publish AI Code Slices Mirror` Run `#51921493707` PASS + Local 10/10 Live Windows Tk (73 PASS / 1 SKIP / 0 FAIL / 0 ERROR) (`../Reports/2026-12-26_V152_Audit_Hardening_WaveB_Verification_Report.md` @ `3e1fbca5`).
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
| **`v1.5.2`** | **Audit Hardening Wave B — GUI Selection, Focus, Modal Grab, WCAG & Search Regex** | `AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21`, `AUD-23a..d` (`main@13038ba3`, `ai-slices@7ab7357f`) | **COMPLETE (43/43 CI + 73/74 Live Tk [1 skip] GREEN)** |
| **`v1.5.3`** | **Audit Hardening Wave C — Misora Auto Story CLI & Glossary v4 Hardening** | `AUD-05` (pending-receipt crash reconciliation + provenance), `AUD-20` (in-place held-slot retry preserving accepted `t`), `AUD-22` (`[color=...]` parity, META numeric guard, `maxsplit=1`, dashboard attribution visibility), + `AUD-12` CLI ADV literal-`\n` wrap regression (`2026-12-26_V153_AutoStory_Hardening_WaveC_Lead_Plan.md`) | **ACTIVE — Lead Plan Published for Smart Agent Critique** |
| **`v1.5.4+`** | **Misora Auto Story Feature Expansion** | New Misora Auto Story (`story.bat` / Story CLI) feature milestones (`+1` per code merge) | Queued after `v1.5.3` |
