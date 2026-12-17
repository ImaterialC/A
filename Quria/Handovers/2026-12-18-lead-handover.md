# Quria — Lead Project AI Context Handover

Date: 2026-12-18 | Role: Lead Web AI | Status: ready for continuation, not implementation authorization.

## Resume instruction

Act as Lead Project AI for Quria: PriconneRe:TL Texture Studio. Continue the Serif provenance milestone first. Speak Indonesian to the owner; technical documents may be English. Use the owner's universal reference repository [A](https://github.com/ImaterialC/A), not repeated file uploads. Read relevant documents and verify live repository state before new decisions. Avoid overmanagement, redundant plans, and unnecessary token expenditure. Request context handover when continuity degrades; propose independent AI review only when material uncertainty or bias warrants it. The owner chooses models; Astra 6.3 High has been the Smart Agent, with engineering autonomy. Use cheaper/local Chores Agents for mechanical validation and migration when appropriate. Do not let a handover itself authorize code changes, source-repo commits, production activation, merge, or release.

## Current verified remote state (2026-12-18)

- [Quria main](https://github.com/ImaterialC/Quria-Texture-Studio/commit/f3ec447bce2c2afa12ab091a9901b9e207274fd1): `f3ec447bce2c2afa12ab091a9901b9e207274fd1`, version 0.1.6 confirmed in `src/quria/version.py`. GitHub reported zero open Quria PRs. No current hosted CI result was verified.
- [PriconneRe-TL master](https://github.com/ImaterialC/PriconneRe-TL/commit/5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2): `5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2`. [Comparison with prior audit base](https://github.com/ImaterialC/PriconneRe-TL/compare/a953e70941dda644a29f2c1dc9643c42fccc54e2...5c78665cbd47cbf2abdfdf02f54d7d1b340a01d2) showed one changed file and no Alpha/Name or Alpha/Serif paths. Re-check local inventory regardless.
- GitHub lookups for `codex/name-calibration-experiment` and `feat/serif-refit-provenance` returned no commit found. The first was a reported local branch; the second was the intended Serif branch in the plan. Local HEAD, uncommitted diffs, branch isolation and test outputs must be checked on the workstation, not inferred from remote master.
- The two source repositories are public. No source files, assets, releases or PRs were changed by this handover.

## Workflow and owner preferences

Reference: [GLOBAL-RULE.md](https://github.com/ImaterialC/A/blob/main/GLOBAL-RULE.md), [universal-agent](https://github.com/ImaterialC/A/blob/main/skills/universal-agent/SKILL.md), [web-ai](https://github.com/ImaterialC/A/blob/main/skills/web-ai/SKILL.md). At handover creation the rules were at commit `95ac629016b6aa06fc2b66e03a70083c0916b2d9`. Owner provided successful Windows CMD output showing the latest GLOBAL-RULE.md copied to user-global `.codex/AGENTS.md` and `.gemini/GEMINI.md`. Actual agent compliance remains untested.

- A is shared documentation and AI communication by project, never agent brand. Store Quria plans/reports/handovers/reviews/comms in matching folders, commit directly and return the link. Publishing is required even in Plan mode when permitted; if the runtime truly blocks writes, publish when permitted. Planning is not implementation approval.
- Native Plan prompts: goal and relevant pointers, not duplicate implementation plans; review a plan only for real blockers. Avoid unnecessary decomposition for a capable Smart Agent.
- Default core coding: finish implementation, no new stubs/TODO placeholders; no test authoring, full suites, mass lint/format or source docs chores unless explicitly assigned; at most one quick syntax/typecheck if necessary, no retry loops. Publish one required handoff to A before stopping. `[ALLOW_FULL]` or explicit test/chores assignment permits that work. The owner selects the agent and model.
- Older task-delegator/context-handover/agent-delegator/AI meeting/self-critique workflows remain complementary. Use A for invitations and replies; no claim of automatic dispatch.

## Track 1 — Name + VA renderer calibration (local report; not activated on main)

Goal: improve official Global Name + VA textures while preserving Round 6A as default until adoption is explicitly authorized. Six raw verified calibration pairs from `20261213T192448Z-hpbcfw0l`: Yui PINK 1002/GOLDEN 1088, Hiyori PINK 1001/GOLDEN 1087, Tsumugi PINK 1054, Kokkoro GOLDEN 1119. Baseline: 68.124% alpha IoU, 16.918% pixel MAE, median Name width error 13 px; archived baseline reproduced byte-for-byte with recorded Arial Bold.

Reported implementation on local `codex/name-calibration-experiment`: immutable NameRenderProfile, default backward compatibility, symmetric final RGBA measurements, frozen grid <=72 profiles, character-balanced loss (MAE/100 and 1-IoU/100 equally weighted), four leave-one-character-out folds; diagnostic contact sheets and separate archive regression. Do not retune on archive. Serif unchanged by calibration.

Reported Phase B results: compile pass; pytest 93 passed +41 subtests; offscreen unittest discovery 81 passed; focused calibration/Serif 31 passed +34 subtests. 72 profiles evaluated, four valid folds with held-out loss improvement; independent archive 106 eligible pairs (212 control/candidate rows), no render errors, no reported unmet numerical gates. Visual review sheets were shown and accepted in conversation. Numerical gate targets: IoU >=80%, MAE <=12%, median Name width error <=5 px, Name and VA vertical error <=2 px each, both palettes and held-out aggregate improve, no archive deterioration by palette or dimension, no clipping/collisions/missing glyphs, clean-pair regression limit 2 percentage points IoU and 1 MAE. Archive provenance REPO_GLOBAL_FALLBACK limits conclusion.

Evidence reported locally: `docs/reports/NAME_RENDER_CALIBRATION.md`, `tests/test_name_calibration.py`, and `_work/quria_name/reports/Calibration/95f635751d6191876a9fb53f530d90c9a5e4a01ef485d0f337aa5694ce3f36c3/` (verdict.md, review-1x.png, review-4x.png and numerical results). Winner parameters/exact numerical scores and diff not independently retrieved here. Preserve these files and existing large _work changes/deletions; do not blindly clean. Round 6A still the production default as reported and remote baseline unchanged. Owner expressed agreement after Phase B review; no explicit execution/activation/PR authorization recorded. Keep calibrated profile adoption on separate scope pending actual evidence and approval; do not mingle with Serif provenance.

## Track 2 — Serif provenance (active priority)

Owner wants resulting Serif PNGs categorized by origin in the actual PriconneRe-TL production tree, analogous to Name, not just Quria staging. CDN JP is source/dimension reference; CDN Global/GB official artwork, fan/manual and Quria-generated assets must be distinguished. Chosen Option A:

Under `src/BepInEx/Translation/en/Other/Alpha/Serif/`:
- `Global/<Character>/` — 81 official lossless PNGs (EXACT/PAD/REFRAME); read-only in run, strict add-only on authorized promotion.
- `Manual/` — 23 flat fan-made/human overrides, read-only; no auto-promotion into Global/Re_Fit.
- `Re_Fit/<Character>/` — 420 transformed official originals; e.g. width squeeze, unwrap, enlarge, resize, edge cleanup/reframe. Only promote after approval.
- `Re_Image/<Character>/` — 759 synthetic Quria text renders (758 missing-master + chara_serif_113701_04.png); write only on approved promotion.
- Move original 502 Crunchyroll references outside src to `reference/crunchyroll/serif/`, with SHA256SUMS.txt; keep originals lossless and outside runtime AlphaSwap scan, release and PNG conversion scope.
- Enforce zero duplicate active PNG keys across actual AlphaSwap recursive scan scope (including case and hash-suffix normalization where applicable). No archive under Alpha. Validate loader behavior/source rather than trusting folder priority; earlier audit reported recursive last-wins behavior. Preserve all Name PNGs and ignored PSDs.

Earlier local audit (not current verified workstation state): 1,802 Serif PNGs including 759 untracked synthetic drafts, 1,283 unique active identities, 519 duplicate excess; 502 Crunchyroll, 98 Global (81 official and 17 misclassified fan duplicates), 23 root fan, 1,179 Re_Image (420 transformed +759 synthetic). Remote tracked audit had 1,043 Serif PNGs and 353 Name PNGs. Old Name breakdown Global 221/Manual 17/Re_Color 37/Re_Image 78. No current local inventory available. Previous Priconne working branch reportedly contained unrelated Glossary work; preserve and isolate all work.

### Part 1 — Core implementation reported complete, full tests pending

Astra reported implementing Re_Fit routing, independent Name/Serif reference resolution, AlphaSwap-scope duplicate checks and regression tests. Compilation `python -m compileall -q src/quria .github/scripts tests` passed; no fresh full test suite after Serif changes yet. PriconneRe-TL assets, Name calibration files, version.py and version-bumps.log reportedly untouched.

Key files:
- core/config.py, defaults/default_config.json, config.example.json: `sources.serif_reference_root`, `outputs.refit_subdir` default Re_Fit; independent references (Name vs Serif), legacy layout warning, overlap protections.
- core/plugin.py and modules/name/module.py: `PromoteResult.promoted_refit`, optional `from_refit_dir` compatibility.
- modules/serif/assets.py, module.py, qc.py: identify Re_Fit; priority Manual > Global > Re_Fit > Re_Image > Re_Color > Root > Crunchyroll; stage only official External/Crunchyroll/Global to Global or Re_Fit, route transformed originals to Re_Fit and synthetic drafts to Re_Image. Manual/root not silently transformed into official.
- core/validator.py: duplicate enforcement across active Serif tree, provenance validation. Verify actual key normalization against loader; do not confuse raw filenames and normalized keys.
- cli/main.py, gui/main_window.py: flags --serif-ref-root, --refit-subdir, --from-refit-dir and destination feedback.
- tests/test_serif_module.py, test_serif_dimensions.py, test_serif_review.py, test_serif_waterfall.py, test_serif_plugin_and_gui_smoke.py, test_serif_qc.py updated; regression tests for legacy config, independent reference resolution, Manual/Root guardrails and duplicates.

### Immediate next action — testing/verification assignment, not new plan

After owner authorizes continuation: ask a local Chores Agent to reconcile checkout/diff/branches (both repos), preserve all existing uncommitted/untracked work, run the full existing tests against Part 1, then publish a Quria report in A. Explicitly request testing/chores so Global Rule allows it; no need for native Plan mode for this mechanical work.

Test focus: compile (if warranted), `pytest -v`; `python -m unittest discover -s tests -v` with QT_QPA_PLATFORM=offscreen and PYTHONPATH=src; focused tests test_name_calibration.py, test_global_reference_audit.py, test_shared_module_roots.py and all updated Serif tests. Check Name baseline unchanged; actual independent reference precedence/fallback; Manual/root guardrails; duplicate keys/case/hash suffix; routing and GUI/CLI compatibility. Report failures and stop for Lead decision if core code changes are needed. Do not merge, release, or activate Name renderer as part of tests.

### Part 2 — Mechanical migration, only after Part 1 passes and migration scope approved

1. Inventory both trees/hash files and reconcile the planned counts against actual checkout; confirm destination path, preserve all 759 drafts and any unrelated edits by backup/worktree isolation. Dedicated migration branch from current intended base; do not stash/drop or reset unrelated work blindly.
2. Confirm all 17 misclassified Global fan files have byte-identical root counterparts before removing duplicates; confirm all 502 official source filenames covered in final active output (81 Global +420 Re_Fit +1 synthetic).
3. Archive 502 original Crunchyroll PNGs with SHA256SUMS manifest, verify 502/502 byte hashes. Move 23 root fan files to flat Manual, remove only verified 17 duplicate Global copies, re-home only the 420 identified transformed official PNGs from Re_Image to Re_Fit. Preserve 759 synthetic files. Leave PSDs and Name untouched.
4. Verify active counts 81+23+420+759=1,283 and zero normalized loader collisions. If drafts deliberately deferred, active count is 524, not 1,283; report chosen scope and retain drafts safely. Confirm archive excluded from release packaging, conversion and runtime. Compare Name hashes 100% unchanged.
5. Configure independent Serif archive root per implemented config (inspect actual resolver; the older plan mentioned global_datamine_root, but Part 1 added serif_reference_root to avoid affecting Name). Run offline Serif preflight, run, validate, and promote dry-run. Verify appropriate protected folders remain unmodified, no duplicate/legacy warnings, no unintended promotions. Update README and docs/reports/SERIF_DIMENSION_AUDIT.md only during authorized chores.

Part 2 actual migration is not yet evidenced. No merge/release until owner reviews. Treat old inventory as an audit snapshot, not an instruction to delete any unexpected file.

## Lead's decision queue

1. Reconcile local tracked/untracked Part 1 and Name calibration state; assign Part 1 test/verification first.
2. If green, confirm isolated migration branch and whether 759 synthetic drafts land in same change; then execute mechanical migration with hash evidence and end-to-end dry run. If red, route only necessary fixes back to the Smart Agent.
3. Separately reconcile Name Phase B exact winner/evidence and adoption request, without changing production until approved.
4. Use A for all substantive future handoffs/reports; provide link, not another upload. Keep owner informed with concise verdict and next action.
