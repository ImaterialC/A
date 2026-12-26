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
| **Research** | **ADV Command Enum (`Elements.CommandNumber`), XUnity IL & 30-Screenshot Resize Calibration** | Verified client `Elements.CustomUILabel` discrete resize ladder at `S=23` (`57/60/67/72/96/115/144`, `3L/4L/5L/6L`), 36/36 JP vs Global parity, and official IDs `0..126` (`8fbd32fe`, `fca16da9`) | **COMPLETE (Phase 1+2 ready; `S!=23` captures optional for Phase 3)** |
| **`v1.5.3`** | **Calibrated Dialogue Ruler, Horizontal/Vertical Overlay Separation & Official ADV Command Foundation (Phase 1+2)** | Profile-driven `S=23` discrete resize evaluator (`core/ruler_tiers.py`), fix Tier-1 ruler & vertical/horizontal highlight overwrite, pure-stdlib `Elements.CommandNumber` registry + execution-order read-only ADV state resolver (`36 TEXT_SIZE`, `85 CHANGE_WINDOW`, `41 WINDOW_VISIBLE`, `113/121..123`) (`2026-12-26_V153_Ruler_Formula_And_ADV_Command_Foundation_Lead_Plan.md`) | **ACTIVE — Lead Plan Ready for Smart Agent Critique** |
| **`v1.5.4`** | **Multi-Size Calibration (`S=28..60`, `FEELING`/`EMPHASIS`, `123`) & Gated Per-Box `TEXT_SIZE` / `CHANGE_WINDOW` Editing (Phase 3)** | Dependent on minimal live-client follow-up captures (`58d/61d/73d`, `S=38`, `S=50`, `FEELING`, `EMPHASIS`, `123`) so multi-size limits and write rules are verified before shipping | Queued after `v1.5.3` + follow-up captures |
| **HELD** | **Misora Auto Story (`story.bat` / Story CLI Overhaul & Hardening)** | **ON HOLD until `ImaterialC/Leave-it-to-Mimi` completes** — will adopt Mimi's Kyouka CDN auto-sync/download, 4-mode full-HTML zero-truncation jobs, block protocol `@batch/@1/@hold`, isolated failed-translation export/recovery, auto-wrap, durable `fsync` receipts, and `AUD-05`/`AUD-20`/`AUD-22` without Mimi's repeated tool-call / SHA overhead | **HELD (Waiting for Mimi Completion)** |
