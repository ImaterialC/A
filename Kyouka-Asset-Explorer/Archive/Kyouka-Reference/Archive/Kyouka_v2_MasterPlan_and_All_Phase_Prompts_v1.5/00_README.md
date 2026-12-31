# Kyouka Asset Explorer v2 — Execution Package v1.5

**Release:** v1.5 — Consolidated, evidence-reconciled execution specification  
**Target:** ImaterialC/Kyouka-Asset-Explorer  
**Runtime:** Windows x64, Python 3.12, UnityPy 1.25.x, configurable Unity 6 fallback  
**Status:** Execution candidate. Owner preflight remains mandatory.

v1.5 replaces v1.4. This is a clean specification, not a patch/override stack. Do not execute v1.3 or v1.4 prompts once v1.5 is accepted.

## 1. What changed

- Obsolete v1.3 implementation text and appended override tails are removed.
- Global rules are compact; phase-only schemas, SQL and workflows are moved to annexes.
- Phase 2 is split into 2A/2B; Phase 3 into 3A/3B.
- Phase 5A owns AppServices, the composition root shared by CLI and GUI.
- Phase 5B explicitly owns the toolbar, three search scopes, Smart Views, Raw CDN Path, Include DB-only, queue and export UI.
- Resolver execution is based on the current first seven-column evidence table; its SQL examples are never executed.
- Selection/reindex paths have the required SQLite indexes; FTS hit dispatch and bulk reverse scans are explicit.
- GUI/CLI frozen builds use separate entrypoints. Media adapters register through the existing converter registry.

## 2. Owner preflight — before Phase 1A

1. Pull KAE main. KAE PR #1 is already MERGED (merge commit `19a30be830a5a9d926762c2a7fca0183ad4edbe1`); do not ask the owner to merge it again.
2. Confirm local `docs/audit/resolver-rule-table.md` has one first seven-column rules table followed by evidence notes. Do not edit that source file during normal v2 implementation.
3. The KAE remote tag list was empty at audit time. On the Windows machine:
   - Check whether `legacy-v1-archive` already exists and points to a commit whose tree contains `OLD/`, `OLD2/`, `modules/story_codec.py` and the legacy root entrypoint. If absent, create it at the exact verified pre-cleanup commit 19a30be830a5a9d926762c2a7fca0183ad4edbe1 only after fetching/verifying that commit locally; never tag the current working HEAD.
   - If it exists and the tree is complete, preserve it. If absent, verify the clean local HEAD is the pre-cleanup KAE tree (expected remote baseline `19a30be830a5a9d926762c2a7fca0183ad4edbe1`) before creating the tag. Never tag a post-cleanup or guessed tree.
   - Push the verified tag and confirm the remote tag resolves to the same SHA.
4. Verify `D:\\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip` exists, `ZipFile.testzip()` returns `None`, and members include `OLD/` and `modules/story_codec.py`.
5. Run `git status --ignored --short`. Stop if untracked/ignored user data exists inside any path scheduled for cleanup. Preserve local `master.db`, exports, input/output/text/manifests and all untracked data.
6. Record tag SHA, ZIP SHA-256, KAE HEAD and working-tree status in the Phase 1A G8 report.

These are local-machine checks. GitHub cannot prove the owner's local archive exists.

## 3. Session order

| Order | Session | Scope |
|---:|---|---|
| 1 | Phase 1A | Archive, scaffold, pure codec, tracked-only cleanup |
| 2 | Phase 1B | StateStore, CDN catalog, tree, selection and jobs |
| 3 | Phase 2A | MasterDB leases and updater |
| 4 | Phase 2B | FTS5, resolver and context annotation |
| 5 | Phase 3A | Downloader, disk preflight and RAW handoff |
| 6 | Phase 3B | Unity extraction/conversion and PipelineRunner |
| 7 | Phase 4 | CDN/DB delta and reports |
| 8 | Phase 5A | AppServices, P1 utilities and headless CLI |
| 9 | Phase 5B-1 | GUI shell, toolbar, catalog, tree, table and queue |
| 10 | Phase 5B-2 | Context, DB→CDN/Extracted search, Delta, Settings and export |
| 11 | Phase 6 | Media adapters, packaging and release QA |

Never start the next session while the previous G8 report is BLOCKED or required tests remain unrun.

## 4. Minimum Codex context

Each implementation session loads only:
1. `03_CORE_RULES.md`
2. Its matching annex in `annexes/`
3. Its matching prompt in `prompts/`
4. The previous G8 Public Interface Summary (maximum 30 lines)

Do not load the full master plan, other annexes/prompts, raw manifests or complete legacy scripts into implementation sessions. The master plan and Phase 0 evidence are human references, not routine Codex context.

Run Ruff if installed and the non-slow test subset during iteration. Mark the 300k-row scale test, native process-crash test and frozen executable smoke as slow; run them at phase exit. Three identical failures trigger G2 stop-and-report.

## 5. Locked product scope

Kyouka is a text-first datamine/catalog/context explorer for Princess Connect! Re:Dive JP. Priorities are story, subtitles and text; textures/UI are secondary; movies/audio are opt-in. Misora-Editor remains the translation/editing/repacking tool. Kyouka exports only unmodified RAW `.unity3d` bundles to Misora, preserving the exact CDN basename.

Translation/CAT editing, DB reinjection, bundle repacking, BepInEx renaming/redirection, content search inside undownloaded bundles, OCR, query DSL and deep Unity-object delta remain CUT. PAE `.cysp`→Spine `.skel` and legacy story byte-to-JSON deserialization remain PARKED; Kyouka's ADV text codec is not a replacement for them.

## 6. Package contents

- `01_MASTER_PLAN.md` — product vision and locked boundaries
- `02_PHASE0_EVIDENCE.md` — verified historical facts and evidence limits
- `03_CORE_RULES.md` — compact global rules
- `04_TRACEABILITY.md` — requirement-to-session map
- `05_R3_RECONCILIATION.md` — adopted, modified and rejected R3 findings
- `annexes/` — phase-specific schemas and engineering contracts
- `prompts/` — eleven implementation prompts
