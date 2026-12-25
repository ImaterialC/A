# Misora Editor — v1.5.0 (RELEASED) & v1.5.1 Roadmap Ledger

- **Recorded / Updated:** 2026-12-26 (Project Lead `ImaterialC` / `Cornelia`)
- **Released Baseline (`v1.5.0`):** `ImaterialC/Misora-Editor` `main@bc064248a3daf9fddd31206830be6dfd473ef36f` · Annotated Tag `v1.5.0` (`13151169044bbbb08462b4577bcc2cefdd48c9f3`) · `ai-slices` mirror `a66f02c62db51d28d914803d46cb7a230b184591`
- **Hosted CI (`Run #51831022508` & `#51831023234`):** **3/3 GREEN** — Windows `462 PASS / 2 SKIP / 0 FAIL`, Ubuntu `457 PASS / 7 SKIP / 0 FAIL`, N-4 `CHECK PASS`, `ai-slices` mirror published (`../Reports/2026-12-25_V150_Release_Cut_Verification_Report.md` @ `4838f9cb`).

---

## Release Status Summary

| Target Version | Milestone / Track | Scope | Status |
|---|---|---|---|
| **`v1.5.0`** | **Track 1 — Core Editor Bug Fixes** | `BUG-NEW-01..04` + `select_active_editor_text` CI guard (`main@66a91bfd`) | **SHIPPED (`v1.5.0`)** |
| **`v1.5.0`** | **Track 2 — `PA-04` Graduation, Artificial-Box Delete, Multi-Tier Ruler & Smart Auto Word Wrap** | `WISH-08` + `WISH-01` + `WISH-07` (`main@5d6df2ad`) | **SHIPPED (`v1.5.0`)** |
| **`v1.5.0`** | **Track 3 — Safe Inject & Destination Workflow** | `WISH-02` + `WISH-03` (`main@417c40f0`) | **SHIPPED (`v1.5.0`)** |
| **`v1.5.0`** | **Track 4 — Setup Wizard, Keyboard Nav & `.unity3d` Cross-Import** | `WISH-04` + `WISH-05` + `WISH-06` (`main@40033c80`) | **SHIPPED (`v1.5.0`)** |
| **`v1.5.0`** | **Track 5 — All Script Excel Selection & Dark Chrome / Title Polish** | `WISH-09` (`T-10`) + `WISH-10` + `WISH-11` (`main@df257c4b`) | **SHIPPED (`v1.5.0`)** |
| **`v1.5.0`** | **Release Cut `v1.5.0` & Ubuntu Setup Discovery Fix** | `__version__ = "1.5.0"`, `DEC-30`, logger close hardening, `setup_wizard.py` `PermissionError` guard, Hosted CI 3/3 green, annotated tag `v1.5.0` (`main@bc064248`) | **RELEASED & TAGGED (`v1.5.0`)** |
| **Post-`v1.5.0`** | **Dual-AI Segmented Audit (`GPT` vs `Qwen`)** | 5-segment unbiased cross-audit on `v1.5.0` (`bc064248` / `ai-slices@a66f02c6`) with real sandbox samples (`storydata`, `storydata_movie_`, `lipsyncothers_lipsync_gacha_`, `lipsyncothers_lipsync_love_`, `master.db`, Glossary v4). Charter: `2026-12-26_V150_Dual_AI_Audit_Charter.md` | **ACTIVE** |
| **`v1.5.1`** | **Misora Auto Story + Audit Hardening** | Post-audit fixes (if any) + continued development of Misora Auto Story (`story.bat` / headless Story CLI pipeline) | Queued after Audit Triage |
