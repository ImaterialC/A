# Kyouka Asset Explorer v2 — Execution Package v1.6

**Specification release:** v1.6  
**Target repository:** ImaterialC/Kyouka-Asset-Explorer  
**Target runtime:** Windows x64, Python 3.12, UnityPy 1.25.x, PySide6  
**Status:** Revised execution candidate. Owner preflight is mandatory.

v1.6 supersedes v1.5 as the authoritative planning package. v1.5 remains historical and must not be combined with these prompts. The application release version is separate: core v2.0.0 is released only after Phase 6; the optional Spine builder is a later v2.1.0 extension after Phase 7 passes.

## 1. Purpose and change policy

This is a targeted correction, not an architecture redesign. Keep the sound v1.5 architecture and change only contracts that were incomplete, contradictory, unsafe or missing an owner-requested feature.

v1.6 reconciles R4Qwen, R4GPT and R4Gemini. It also incorporates the owner's Convert toggle, CYSP-to-Spine skeleton builder, external-tool status lamps, splash artwork, Misora icon reuse, About/Support menu and Kyouka visual theme.

## 2. Owner preflight — before Phase 1A

1. Pull the latest KAE main branch. PR #1 is already merged; do not merge it again.
2. Verify the KAE remote tag **legacy-v1-archive**. It already exists as annotated tag object **daf8ac17358c4e64d82e699be1a115a04a8c7ac7**, pointing to commit **089f8aa98ccb5508b2c64497b1aff16950dee289**. Verify that its tree contains OLD/, OLD2/, modules/story_codec.py and the legacy entrypoint. Preserve it; never create, move or retag it. The earlier v1.5 expectation that the remote tag list was empty is obsolete.
3. On the owner machine, verify D:\Kyouka-Asset-Explorer_ARCHIVE_2026-11-30.zip exists, ZipFile.testzip() returns None, and required legacy members are present. GitHub cannot prove a local ZIP exists.
4. Run git status --ignored --short. Stop if any untracked/ignored user data exists inside a cleanup path. Preserve local master.db, sidecars, exports, input/output/text/manifests and other user data.
5. Inspect local master.db header bytes 18/19 and actual -wal/-shm sidecars. A tracked -shm file alone does not prove uncheckpointed WAL content. Never delete or rewrite the original DB or its sidecars during inspection.
6. Recheck the live Estertion/CDN version probe. R4Qwen observed +100 version increments and S3 AccessDenied responses for sampled missing versions. Treat version_probe_step=100 as the v1.6 default, but verify it again. A generic 403 must not be classified as a missing version without the known response signature and a verified adjacent manifest.
7. Record remote tag target, ZIP SHA-256, KAE HEAD, local DB journal/sidecar state, live version probe result and working-tree status in the Phase 1A G8 report.

No destructive cleanup is allowed until every local safety check passes.

## 3. Session order

| Order | Session | Scope |
|---:|---|---|
| 1 | Phase 1A | Archive verification, scaffold, pure ADV codec, tracked-only cleanup |
| 2 | Phase 1B | StateStore, CDN catalog, config, selection, job contracts |
| 3 | Phase 2A | MasterDB reader leases, WAL-safe access and updater |
| 4 | Phase 2B | FTS5, evidence-driven resolver, context |
| 5 | Phase 3A | Downloader, path safety, disk preflight, RAW handoff |
| 6 | Phase 3B | Unity extraction/conversion, atomic outputs, isolated runner |
| 7 | Phase 4 | CDN/DB delta and reports |
| 8 | Phase 5A | AppServices facade, P1 utilities and headless CLI |
| 9 | Phase 5B-1 | GUI shell, navigation, Convert control, splash, tool lamps, About/Support |
| 10 | Phase 5B-2 | Context, search scopes, Delta, Settings and export UI |
| 11 | Phase 6 | Optional media adapters, packaging and v2.0.0 release QA |
| Optional 12 | Phase 7 | Evidence-gated CYSP → Spine .skel builder; separate v2.1.0 extension |

Never start the next required session while the previous G8 report is BLOCKED or required tests remain unrun. Phase 7 does not block the core v2.0.0 release.

## 4. Minimum implementation context and token discipline

Every session loads:
1. 03_CORE_RULES.md
2. Its matching annex
3. Its matching prompt
4. The previous G8 Public Interface Summary

Phase 5A, 5B-1, 5B-2 and 6 also read docs/build/INTERFACE_LEDGER.md. Phase 7 reads the ledger plus Phase 6 G8. Keep the ledger to at most 120 lines of public signatures and ownership; do not copy whole modules into it.

Do not load the full master plan, unrelated annexes/prompts, raw manifests or complete legacy scripts into implementation sessions. Use exact allowed-file lists. Run Ruff if installed and the non-slow pytest subset during iteration; run slow tests at phase gates. After three identical failures, stop and report under G2.

## 5. Locked product scope

Kyouka is a text-first datamine, catalog and context explorer for Princess Connect! Re:Dive JP. Story, subtitles and text remain the priority; textures/UI are secondary; Movie and Sound remain explicit opt-ins. Misora-Editor remains the translation/editing/repacking tool.

Kyouka copies only original, unmodified RAW .unity3d bundles to the Misora handoff directory, preserving the exact CDN basename. No translation, reinjection, bundle repacking or BepInEx redirection.

The standard processing stages remain download → extract → convert. The Convert toggle is an explicit UI/CLI override that caps eligible jobs at extract when disabled; it does not disable download or extraction.

Movie/Sound adapters use external user-supplied tools and fail safely when unavailable. Their availability is visible in the GUI.

The CYSP → Spine .skel builder is accepted as a separate, experimental P2 extension. It must not be mixed into the standard per-bundle converter or block core release. Legacy story byte-to-JSON deserialization remains CUT.

## 6. Package contents

- 01_MASTER_PLAN.md — product definition, priorities and boundaries
- 02_PHASE0_EVIDENCE.md — evidence, live-probe cautions and legacy format observations
- 03_CORE_RULES.md — global safety and architecture rules
- 04_TRACEABILITY.md — requirement-to-phase map
- 05_R4_RECONCILIATION.md — adopted, modified and rejected R4 findings
- annexes/ — phase-specific schemas and engineering contracts, including optional Phase 7
- prompts/ — executable phase prompts, including optional Phase 7

All original v1.5 documents remain unchanged in their original directory.
