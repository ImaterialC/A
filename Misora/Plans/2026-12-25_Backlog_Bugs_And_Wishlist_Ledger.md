# Misora Editor — `v1.5.x` Release & Post-Audit Roadmap Ledger

- **Recorded / Updated:** 2026-12-26 (Project Lead `ImaterialC` / `Cornelia`)
- **Released Baseline (`v1.5.0`):** `ImaterialC/Misora-Editor` `main@bc064248a3daf9fddd31206830be6dfd473ef36f` · Annotated Tag `v1.5.0` (`13151169044bbbb08462b4577bcc2cefdd48c9f3`) · `ai-slices` mirror `a66f02c62db51d28d914803d46cb7a230b184591`
- **Hosted CI (`Run #51831022508` & `#51831023234`):** **3/3 GREEN** — Windows `462 PASS / 2 SKIP / 0 FAIL`, Ubuntu `457 PASS / 7 SKIP / 0 FAIL`, N-4 `CHECK PASS`, `ai-slices` mirror published (`../Reports/2026-12-25_V150_Release_Cut_Verification_Report.md` @ `4838f9cb`).
- **Binding Versioning Rule (Project Lead Directive, 2026-12-26 — To Be Codified as `DEC-31`):**
  - **Compact 3-segment `+1` per code merge** (`1.5.0` -> `1.5.1` -> `1.5.2` -> `1.5.3` -> ...) so every merged code build displays a distinct, short version marker at the far right of the Windows title bar (`Misora: Story Editor v1.5.x`).
  - Docs-only commits and N-4 symbol-index regeneration commits do **not** increment `__version__`.
  - Feature milestones (such as Misora Auto Story) follow the live `+1` sequence after audit hardening rather than reserving `1.5.1` exclusively.

---

## Release & Post-Audit Execution Roadmap

| Target Version | Milestone / Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Desktop Release `v1.5.0` (Tracks 1–5 + Release Cut)** | `BUG-NEW-01..04`, `WISH-01..11`, `PA-04` graduation, Safe Inject, Setup Wizard, All Script Excel Selection, Dark Chrome, Right-Aligned Title (`main@bc064248`, tag `v1.5.0`) | **RELEASED & TAGGED (`v1.5.0`)** |
| **Audit** | **Dual-AI 5-Segment Audit (`GPT` vs `Qwen`) + Windows `UnityPy` Real-Asset Check** | 10 independent audit reports (`aaad138f`) + Windows Python 3.12 `UnityPy 1.25.0` real 4-bundle + Glossary v4 + DB verification (`56688eeb`) | **COMPLETE** |
| **`v1.5.1`** | **Audit Hardening Wave A — Core Data Integrity, Atomicity & Security** | `DEC-31` (`+1` per merge), `AUD-01`, `AUD-02`, `AUD-06`, `AUD-08..12` (incl. real-ADV literal `\n` confirmed on `5012006.unity3d`), `AUD-15..19` | **ACTIVE — Lead Plan Ready for Smart Agent Critique** |
| **`v1.5.2`** | **Audit Hardening Wave B — GUI Selection, Focus, Modal Grab, WCAG & Search Regex** | `AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21`, `AUD-23` UI items | Queued after `v1.5.1` |
| **`v1.5.3+`** | **Misora Auto Story (`story.bat` / Story CLI)** | `AUD-05` (pending-receipt crash reconciliation), `AUD-20` (in-place retry for held worker slots), `AUD-22` (defense-in-depth `[color=...]`, META numeric guard, `maxsplit=1`, dashboard attribution summary) + planned Misora Auto Story features (`+1` per code merge) | Queued after `v1.5.2` |
