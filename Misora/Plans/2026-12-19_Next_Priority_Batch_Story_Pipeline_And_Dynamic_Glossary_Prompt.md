# Priority Roadmap Directive — Headless Batch Story Translation ("Leave-it-to-Mimi" Style) & Dynamic Glossary-Driven AI Prompts

- **Date:** 2026-12-19 (WIB)
- **Owner Directive:** `ImaterialC` (`Cornelia`)
- **Recorded By:** Misora Lead Project AI
- **Target Ecosystem:** `ImaterialC/Misora-Editor` (headless `core/` + `GLOSS-01`) aligned with `ImaterialC/Leave-it-to-Mimi` (`main@ad7151e6`) architecture
- **Status:** **TOP PRIORITY NEXT TRACK** (scheduled immediately after `MTL-UX-01` Issue #53 closeout & `GLOSS-01` PR #50 reconciliation; prioritized ahead of parked backlog `MECAB-02`, `PERF-01`/`T-12`, `PA-05c`, `PA-06`, `Q-18`)

---

## 1. Priority #1 — Headless Batch Story Translation Pipeline ("Leave-it-to-Mimi" Workflow for `.unity3d`)

### Objective
Enable fully automated, batch-oriented story translation where the user **never needs to open the Misora GUI** during translation production—mirroring the proven **Leave-it-to-Mimi** pipeline architecture, adapted specifically for *Princess Connect! Re:Dive* story scripts and outputting ready-to-audit `.unity3d` bundles.

### End-to-End Pipeline Stages
1. **CDN / Source Ingest:** Fetch or ingest target JP story `.unity3d` bundles (read-only immutable source snapshots, SHA-256 verified).
2. **Headless JP Script Extraction:** Extract story dialogue/speaker/metadata AST cleanly via Misora's headless core (`core/bundle_io.py`, `core/story_ast.py`, `core/csif_codec.py`) with zero Tk dependency, preserving voice cues, control commands, multi-segment breaks, NGUI tags, and `DEC-07` empty-arg sentinels.
3. **Glossary v3 Placeholder Masking & Snapshot-Bound Workpacks:** Apply Canonical Glossary v3 (`GLOSS-01` / `v3-safe-external-1` conventions: deterministic surface matching, abstention on ambiguous referents, protected spans, immutable generation-bound workpacks) to replace fixed terms/names with safe placeholders prior to translation.
4. **Translator Worker AI (Agent or Web AI):** Dispatch structured batch workpacks to Agent or Web AI translators using dynamically generated per-story/per-chunk prompts (see Priority #2).
5. **Placeholder Putback & Strict Validation:** Rehydrate placeholders deterministically, enforce anti-drift / UID / speaker / segment-cardinality (`DEC-17`) / NGUI tag / line-length & overflow validation, and preserve human-approved / locked entries fail-closed.
6. **Headless `.unity3d` Rebuild:** Repack validated translations directly into output `.unity3d` bundles using Misora's atomic verify-before-replace bundle writer (`packer="original"`, reopen & binary round-trip verification).
7. **Final Human Audit:** Hand off rebuilt `.unity3d` bundles + concise diff/audit report for final human review (optionally openable in Misora GUI only for spot-checking or final polish).

---

## 2. Priority #2 — Dynamic Glossary-Driven AI Prompting

### Objective
Upgrade AI translation prompts from static templates to **dynamic, context-aware prompts** generated automatically from the Canonical Glossary v3 dataset.

### Core Requirements
- **Character-Aware Prompt Synthesis:** Because Canonical Glossary v3 already encodes character metadata (canonical names, speaker/voice profiles, speech style/tone, honorifics, relationships, guild affiliations, and term notes), automatically extract **only the characters and terms actually present** in the current story or batch chunk.
- **Minimal, High-Signal Prompt Injection:** Inject a compact, deterministic character-and-glossary briefing into the AI prompt per chunk/story—avoiding full-glossary token bloat while giving the translator AI accurate persona/voice guidance for every active speaker and referenced character.
- **Dual-Surface Reuse:** Share one pure-Python dynamic prompt builder across:
  1. The new **Headless Batch Story Pipeline** (Priority #1), and
  2. Interactive **Misora AI Prompt / `GLOSS-01`** copy/export workflows.

---

## 3. Sequencing & Integration Gate
1. **Immediate Active Gate:** Finish Chores verification, PR, and merge for `MTL-UX-01` (Issue #53).
2. **Prerequisite Alignment:** Reconcile `GLOSS-01` (Draft PR #50, `feature/gloss-01@54e2ac4d`) so its Canonical Glossary v3 consumer foundation is available on `main` (or cleanly shared).
3. **Next Design Gate:** Open dedicated tracking issue(s) and enter read-only `Plan` mode for **Dynamic Glossary Prompting + Headless Batch Story Pipeline** (explicitly deciding repo boundary: dedicated CLI module inside `ImaterialC/Misora-Editor` vs sibling orchestrator reusing `Misora-Editor` `core/` + `Leave-it-to-Mimi` pipeline primitives).
