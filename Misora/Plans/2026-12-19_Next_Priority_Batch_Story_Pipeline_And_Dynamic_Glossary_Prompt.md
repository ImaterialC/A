# Priority Roadmap Directive — Option A First (Misora `GLOSS-01` + Dynamic Glossary Prompts + Headless Core CLI) -> Then Option B ("Leave-it-to-Mimi" Batch Story Orchestrator)

- **Date:** 2026-12-20 (WIB)
- **Owner Directive:** `ImaterialC` (`Cornelia`) — **"Opsi A dulu tuntaskan itu baru opsi B"**
- **Recorded By:** Misora Lead Project AI
- **Target Ecosystem:** `ImaterialC/Misora-Editor` (Option A) -> `ImaterialC/Leave-it-to-Mimi`-style batch story orchestrator (Option B)
- **Status:** **TOP PRIORITY ACTIVE SEQUENCE** (prioritized ahead of parked backlog `MECAB-02`, `PERF-01`/`T-12`, `PA-05c`, `PA-06`, `Q-18`)

---

## 0. Immediate Pre-Step (Close Active PR #54)
- Merge `ImaterialC/Misora-Editor` **PR #54** (`MTL-UX-01`, exact HEAD `b098eb51`, Hosted CI 3/3 SUCCESS, local 36-suite 378 PASS / 1 SKIP, Lead exact-head audit PASS `e7583e78`) into `main` upon explicit Project Lead `Merge GO` (closes Issue #53).

---

## 1. Option A — Finish Inside `ImaterialC/Misora-Editor` First

### Phase A1 — Reconcile & Merge `GLOSS-01` (Draft PR #50 -> `main`)
- Sync `feature/gloss-01` (`54e2ac4d`) with post-PR #54 `main`:
  - Reconcile cleanly across `docs/project/DECISIONS.md` (`DEC-27` + `DEC-28`), `docs/specs/TECHNICAL_SPEC.md`, `ui/dialogs/options_modal.py` (preserve PR #54 unified MTL tab + PR #50 Glossary v3 section), `tests/test_pa05b_headless_contract.py` (37-suite CI pin), and regenerate N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md`.
- Complete remaining acceptance checks on `feature/gloss-01` (real disposable UnityPy `.unity3d` save + armed XU003 blockade verification, Hosted CI 37-suite Ubuntu + Windows GREEN, final Lead exact-head audit) and merge PR #50 so `core/glossary_plugin/` (pure-Python, stdlib-only, zero Tk) is live on `main`.

### Phase A2 — Dynamic Glossary-Driven AI Prompting (`GLOSS-02` / Dynamic Prompt)
- **Verified Gap Found in PR #50 Inspection (`core/glossary_plugin/context.py`, `misora.py`):**
  - `core/glossary_plugin/prompt_builder.py` (`build_glossary_micro_prompt()`) already supports `character_voices` (`tone`, `tl_guidance`, `calls_yuuki`, `first_person_jp`, `speech_markers_jp`) and active unmasked terms, **but** `misora.py` currently calls `resolve_speaker_evidence(catalogue, speaker_label=box.speaker, is_narration=is_narr)` without verified entity IDs, so `voice_allowed` defaults to `False` and character voice metadata is never dynamically injected into ordinary story prompts.
- **Required Upgrade:**
  - Upgrade pure-Python speaker/character resolution in `core/glossary_plugin/` to safely identify active unambiguous characters appearing in the story/chunk (both speakers and referenced entities, staying fail-closed on ambiguous names/unit variants).
  - Synthesize a compact, deterministic, dynamic character-and-glossary prompt briefing per story/chunk from Canonical Glossary v3 (`character_voices`, character notes/pronouns/honorifics, active guild/term hints) — eliminating static prompt drift and full-glossary token bloat.
  - Reuse the exact same dynamic prompt builder across both interactive Misora GUI (`AI Prompt` / `Copy AI Prompt`) and headless batch CLI exports.

### Phase A3 — Headless Story Batch Primitives & CLI Inside `ImaterialC/Misora-Editor`
- Expose a zero-Tk, pure-Python CLI/API inside `ImaterialC/Misora-Editor` (`core/`) for single-bundle and directory-batch story processing:
  1. Headless `.unity3d` JP script extraction (`core/bundle_io.py`, `core/story_ast.py`, `core/csif_codec.py`, preserving voice cues, control commands, multi-segment structure, NGUI tags, `DEC-07` sentinels).
  2. Glossary v3 placeholder masking + dynamic character/glossary prompt workpack generation (snapshot-bound immutable workpacks with nonce/SHA-256 verification, zero GUI needed).
  3. Response verification, placeholder putback, XU003/tag/segment-cardinality (`DEC-17`)/protected-span validation.
  4. Atomic headless `.unity3d` rebuild + binary reopen round-trip verification (`packer="original"`).
- Verify end-to-end on disposable copies of real story bundles (e.g. `D:\A\Misora\sample\7023000.unity3d`).

---

## 2. Option B — Full "Leave-it-to-Mimi" Batch Story Orchestrator (Starts After Option A Completes)

- Build/connect the end-to-end automated story batch orchestrator modeled directly after `ImaterialC/Leave-it-to-Mimi` (`main@ad7151e6`) where the user **never opens Misora GUI** during translation production:
  - `CDN / Source Ingest` (read-only SHA-256 snapshots) -> `Headless Extract JP` (Option A CLI) -> `Glossary v3 Placeholder + Dynamic Prompt Workpack` -> `Translator Worker AI` (Agent or Web AI batch runner) -> `Putback & Strict Validation` -> `Headless .unity3d Rebuild` -> `Final Human Audit` (diff/audit report + optional Misora GUI spot-check).
- Keep strict separation from `Leave-it-to-Mimi`'s MasterDB/XUAT pipeline until both contracts are explicitly aligned, reusing proven patterns (snapshot-bound workpacks, anti-drift import, protected approved/human translation guards, non-partial finish gating).
