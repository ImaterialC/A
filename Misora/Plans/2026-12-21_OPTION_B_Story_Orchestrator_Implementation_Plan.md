# Implementation Plan — Option B (`STORY-OPS`): Headless Batch Story Translation Orchestrator

- **Date:** 2026-12-21 (WIB)
- **Author:** Antigravity (Planning Mode)
- **Upstream Roadmap Directive:** `ImaterialC/A` [`Misora/Plans/2026-12-19_Next_Priority_Batch_Story_Pipeline_And_Dynamic_Glossary_Prompt.md`](https://github.com/ImaterialC/A/blob/main/Misora/Plans/2026-12-19_Next_Priority_Batch_Story_Pipeline_And_Dynamic_Glossary_Prompt.md) (`1709bb0b`)
- **Completed Option A Baseline (`ImaterialC/Misora-Editor`):** `main@55c5174db5169f1f5e5d0846c23a511071d5bba8` (PR #56 `GLOSS-02` + PR #57 `STORY-BATCH-01` audited exact HEAD `2e2232f9`; `DEC-27`, `DEC-29`; 39-suite headless CI GREEN)
- **Sister Orchestrator Reference (`ImaterialC/Leave-it-to-Mimi`):** Audited against `main@fd42204a` through live `main@40fc226e` (Worker Protocol v2 `batch`/`step` JSONL, `pending_batch` crash-intent idempotency, fixed `enforce in (True, "error")` self-audit, `M-OPS-01` isolated agent jobs & ZIP bundles, write-ahead apply/undo) and Mimi's Adoption Blueprint (`ImaterialC/A` `Mimi/Plans/2026-12-21_MIMI_Whole_Repo_Audit_And_Misora_Adoption_Plan.md`)
- **Read-Only Live Inputs Inspected:**
  - `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` (Canonical Glossary v3, `CONTRACT.md` rev 1)
  - `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\RedirectedResources\` (**2,496** git-tracked `storydata_*.unity3d` bundles + `Event/`)
  - `D:\CDN\manifests\10071810\storydata2_assetmanifest` & `D:\Kyouka-Asset-Explorer-Beta\`
  - `D:\A\Misora\sample\7023000.unity3d`
- **Status:** **PROPOSAL — AWAITING OWNER SIGN-OFF** (Zero source edits performed)

---

## Goal Description

Design and deliver **Option B (`STORY-OPS`)** — a lean, zero-GUI, end-to-end batch story translation orchestrator modeled on the proven, hardened operational patterns of `ImaterialC/Leave-it-to-Mimi`, built directly on top of `ImaterialC/Misora-Editor`'s merged **Option A** (`core/story_batch/` + `core/story_glossary.py` + `core/glossary_plugin/`).

The orchestrator closes the entire production loop without opening Misora GUI:

```text
CDN / Local Source Ingest (read-only SHA-256 snapshot)
  -> Extract JP & Structural Human-Overlay Classification
  -> Glossary v3 Placeholder Masking + Dynamic GLOSS-02 Prompt Workpacks
  -> Translator Worker AI Dispatch & Collect (Agent Worker Protocol v2 OR Web AI / ZIP)
  -> Authoritative Verify & Putback (core.story_batch.verify_workpacks)
  -> Headless .unity3d Rebuild + DEF-01 Fixed-Point Reopen + Overlay Invariance Check
  -> Final Human Audit Report (+ Opt-In Crash-Recoverable Publish to RedirectedResources/ & Optional GUI Spot-Check)
```

Crucially, because Option A **already owns** `.unity3d` bundle I/O, Glossary v3 masking/restoration, 3-tier dynamic speaker/cast prompts, sparse CSIF parsing, anti-drift verification, `review_sha256` soft-flag gating, and `DEF-01` fixed-point rebuilds, Option B **must NOT port** Mimi's SQLite database (`mimi.db`), MasterDB extractor, second Glossary v3 engine, XUAT codec/exporter, or skill-effects compiler. Option B adds only the missing **orchestration, overlay, worker execution, audit, and atomic publish/undo** layer (~1,200–1,800 LOC total across 4 slices).

---

## User Review Required

> [!IMPORTANT]
> **Five High-Impact Architectural Decisions & Honest Criticisms Requiring Owner Sign-Off Before Slice B1 Begins:**
>
> 1. **Repo Placement — Recommend `core/story_ops/` Inside `ImaterialC/Misora-Editor` (Alternative: Standalone 3rd Repo `Leave-it-to-Misora`):**
>    - **Recommendation:** Place Option B inside `ImaterialC/Misora-Editor` as a dedicated zero-Tk, lazy-UnityPy package `core/story_ops/` (+ thin Windows launchers `misora_batch.bat` / `misora_batch.ps1`), keeping **zero edits** to `misora.py` and `ui/`, and enforcing that all runtime workspaces (`runs/`, `jobs/`, `staged_out/`, `archive/`) live strictly **outside** the `Misora-Editor` repo tree.
>    - **Why NOT inside `ImaterialC/Leave-it-to-Mimi`:** Violates the roadmap separation boundary, drags `UnityPy` + Misora's binary codec/glossary engine into a stdlib-only MasterDB/XUAT repo, and risks tangling two independent release cycles.
>    - **Trade-off vs. Standalone 3rd Repo (`Leave-it-to-Misora`):** A standalone repo avoids touching Misora's 39-suite CI pins and N-4 symbol index on every Option B PR, **but** pays a permanent cross-repo contract-skew & `PYTHONPATH` packaging tax (note `Misora-Editor` currently has no `pyproject.toml`) whenever `core/story_batch/` needs a tiny additive hook (such as partial Box 0 metadata locking in Slice B2). Keeping `core/story_ops/` strictly decoupled from `ui/`/`misora.py` gives us single-commit atomic alignment today AND a clean 1-directory extraction escape hatch if you ever want a separate repo later.
>
> 2. **Agent Auto-Finish Boundary — Stage-Only by Default (`auto-collect-stage`) vs. Live Publish (`publish --apply`):**
>    - **Criticism of blindly copying Mimi's `auto-collect-apply`:** Mimi writes UTF-8 `.txt` files into `Text/0_MasterDB/`, which are trivially reviewable via `git diff`. Story `.unity3d` files in `PriconneRe-TL/src/BepInEx/Translation/en/RedirectedResources/` are **opaque binary blobs**.
>    - **Recommendation:** At `Ready for collection`, the Translator Agent's auto-command runs **`auto-collect-stage --dispatch-id <run_id>`** — verifying, rebuilding into `<workspace>/runs/<run_id>/staged_out/`, verifying overlay invariance, and writing `audit_report.md` + side-by-side `.diff.md` — **without touching `PriconneRe-TL`**. Publishing into `RedirectedResources/` is an explicit 1-click Owner step (`publish --apply --run-id <run_id>`, Option 3 in `misora_batch.bat`), with full write-ahead backup & `undo`.
>
> 3. **Preserved-Human-Translation Overlay Policy (2,496 Existing Tracked Bundles in `RedirectedResources/`):**
>    - Live inspection confirmed `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\RedirectedResources\` contains **2,496 git-tracked `storydata_*.unity3d` files** (including legacy Crunchyroll Global files also listed under `##CR ignore` in `.gitignore`).
>    - **Recommendation:** Default strictly fail-closed: **every pre-existing unmanaged `.unity3d` in `RedirectedResources/` is classified `UNMANAGED_HUMAN_PROTECTED` and skipped** (`--overlay-mode protect-existing`). Box-level preservation (`--overlay-mode partial`) or targeted re-translation (`--policy retranslate --only <bundle>`) must be explicitly requested. Speaker names in overlaid boxes default to keeping the fresh JP speaker from `S_jp` (`--speaker-policy keep-jp`, matching `GLOSS-02` & XUAT runtime conventions), with explicit opt-in `--speaker-policy preserve-human` if needed.
>
> 4. **CDN Ingest Boundary — Local Read-Only Ingest + Kyouka Manifest Reader (No Duplicate CDN Downloader):**
>    - **Criticism:** Re-implementing Cygames CDN HTTP downloads inside Misora Option B duplicates `Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`, `D:\CDN\manifests\*\storydata2_assetmanifest`).
>    - **Recommendation:** Option B remains **100% offline/local-first** (zero network I/O). It ingests `.unity3d` files from any read-only local directory (e.g. Kyouka's downloaded story folder) and optionally reads Kyouka's `storydata2_assetmanifest` (Slice B4) for category filtering (`main`, `chara`, `event`, `tutorial`) and version delta tracking.
>
> 5. **Surgical Additive Option A Hook (Zero Changes in B1; One Optional Field in B2):**
>    - **Slice B1** requires **zero edits** to `core/story_batch/`, `core/story_glossary.py`, `core/glossary_plugin/`, `misora.py`, or `ui/`.
>    - **Slice B2** proposes ONE backward-compatible optional field (`"locked_metadata_fields": ["title", ...]`, default `[]`) in `core/story_batch/workpack.py` (`load_locked_boxes_file` / `export_workpacks` / `verify.py`) so partial Box 0 human metadata preservation works cleanly without forcing all-or-nothing `--no-metadata`.

---

## Open Questions

> [!NOTE]
> Please confirm your preference on these 3 items when reviewing this plan (defaults are marked **Recommended**):
>
> 1. **Repo Placement:** Proceed with **`core/story_ops/` inside `ImaterialC/Misora-Editor`** *(Recommended)*, or create a brand-new standalone repository (e.g., `ImaterialC/Leave-it-to-Misora`)?
> 2. **Crunchyroll Legacy Bundles in `RedirectedResources/`:** Confirm that all 2,496 existing `RedirectedResources/storydata_*.unity3d` files stay **`UNMANAGED_HUMAN_PROTECTED` (skipped by default)** until you explicitly target specific story IDs for re-translation or partial overlay *(Recommended)*?
> 3. **Delivery Scope Order:** Confirm shipping **Slice B1 (Agent Worker v2 MVP + Staging Rebuild + Audit)** first as a working end-to-end milestone, followed by **B2 (Box-Level Human Overlay + Soft-Flag Approval)** -> **B3 (Safe Atomic Publish & LIFO Undo)** -> **B4 (Web AI ZIP Mode + Kyouka Manifest Filter)** *(Recommended)*?

---

## Architectural Analysis & System Design

### 1. Why Option B Must Bridge — Not Replace — Option A (`core/story_batch/`)

Inspecting Option A's live code (`core/story_batch/{extract,workpack,verify,rebuild}.py`) alongside Mimi's Worker Protocol v2 (`src/mimi/ops/protocol.py`) exposes a subtle wire-format impedance mismatch that must be bridged cleanly:

- **Option A's native contract** exports human/Web-AI-readable **Sparse CSIF** (`part_NNN.input.csif.txt`, `part_NNN.prompt.md`, `manifest.json`) and verifies Sparse CSIF responses (`responses/part_NNN.response.txt`). Importantly, `StoryWorkpackManifest` (`manifest.json`) intentionally stores digests (`source_sha256`, `masked_sha256`, `binding_sha256`) rather than duplicating `masked_text`, `occurrence_ledger`, `character_voices`, or `enforced avoid` lists.
- **Mimi's Worker Protocol v2** cuts Agent LLM turns by ~63% and tokens by ~50% because the Agent consumes compact JSONL (`["cast", ...]`, `["meta", ...]`, `[slot, speaker, masked_jp]`), submits numbered JSON maps (`{"batch":"<8-hex>","t":{"1":"..."},"hold":{}}`), and gets immediate per-turn self-audit + atomic checkpoints via standalone `worker.py`.

**Option B's Dual-Wire Convergence Design:**
1. **`core/story_batch/export_workpacks()` remains the single source of truth** for chunking, nonces, `binding_sha256`, `glossary_snapshot.<sha12>.json`, and native `.prompt.md` / `.input.csif.txt`.
2. **For Agent Mode (`--mode agent`),** `core/story_ops/packet_compiler.py` compiles each exported Option A part into a frozen, SHA-256-bound **Worker v2 Packet JSON** (`packets/<bundle_id>__pNNN.json`) by reading the pinned `glossary_snapshot.<sha12>.json` and re-running `prepare_story_glossary_export()` / `prepare_metadata_targets()` on the exact exported part indices (in memory, zero mutation) to extract:
   - Structured `GLOSS-02` Tier 1 voices, Tier 2 active cast, Tier 3 unmasked term hints
   - Enforced `avoid` terms normalized with `enforce in (True, "error")` (avoiding Mimi's historical P1 dead self-audit bug!)
   - Exact per-slot expected `[[G_...]]` token multisets and protected syntax signatures (`{playername}`, NGUI/Unity tags)
   - Narrative-ordered dialogue rows (never deduplicated across scenes!) + optional `seed_prev_context` from preserved human overlay lines.
3. **On Collection,** `core/story_ops/collector.py` observes completed worker checkpoints (double-scan concurrency guard), **deterministically synthesizes canonical Sparse CSIF** (`GLOSS-SESSION: <nonce>\n@@!title\n...\n@@#N|normalized_header\n<escaped_en>`) into `<run_dir>/collected_responses/<bundle_id>/part_NNN.response.txt`, and invokes **unmodified `core.story_batch.verify_workpacks()` and `core.story_batch.rebuild_bundles()`**.
4. **For Web AI Mode (`--mode web-ai` / `--mode zip`, Slice B4),** workers consume Option A's native `part_NNN.prompt.md` directly and return Sparse CSIF `.response.txt` files (directly or inside a bounded return ZIP), converging into the **exact same `verify_workpacks()` -> `rebuild_bundles()` -> `audit` pipeline**.

```mermaid
flowchart TD
    subgraph Inputs["Read-Only External Inputs (Never Mutated)"]
        SRC["JP Source .unity3d Dir<br/>(Kyouka / CDN Dump / Sample)"]
        GLOSS["Canonical Glossary v3<br/>PriconneRe-TL/docs/glossary/glossary.json"]
        RR["PriconneRe-TL/RedirectedResources/<br/>(2,496 Existing Tracked Bundles)"]
        HOV["Optional Human Overlay Dir<br/>(Partial / Misora GUI Edits)"]
    end

    subgraph OpsB["New Zero-Tk Layer: core/story_ops/ (External Workspace)"]
        ING["1. ingest.py + ledger.py<br/>SHA-256 Snapshot · Ownership Classification<br/>Active-Dispatch Lock"]
        OVL["2. overlay.py (Slice B2)<br/>Structural Alignment (asset/box/seg/voice_cue)<br/>S_base Staging + locked_boxes.json"]
        CMP["3. packet_compiler.py + dispatch.py<br/>Compile Frozen Worker v2 Packets<br/>Emit Self-Contained PROMPT.txt + Clipboard"]
        WRK["4. story_worker.py (Standalone Stdlib)<br/>v2 batch/step JSONL · prev_context Carryover<br/>pending_batch Intent · Token/Avoid/XU003 Self-Audit"]
        COL["5. collector.py<br/>Double-Scan Checkpoints · Complete-Bundle Gate<br/>Synthesize Canonical Sparse CSIF"]
        AUD["6. audit.py<br/>audit_report.md + .json + Side-by-Side Diff<br/>Soft-Flag review_sha256 Queue"]
        PUB["7. publish.py (Slice B3)<br/>Ownership Guard · Write-Ahead Backup<br/>Atomic Apply + LIFO undo / --recover"]
    end

    subgraph OptionA["Merged Option A Authority (core/story_batch/ + core/glossary_plugin/)"]
        EXP["export_workpacks()<br/>Pinned glossary_snapshot · Nonces · Bindings"]
        VER["verify_workpacks()<br/>Live Anti-Drift · Fresh UID Rebind · review_sha256"]
        REB["rebuild_bundles()<br/>Scratch Copy · save_bundle_story · DEF-01 Reopen"]
    end

    SRC & RR & HOV --> ING
    ING --> OVL
    OVL --> EXP
    GLOSS --> EXP
    EXP --> CMP
    CMP -->|"Agent Mode (B1)"| WRK
    CMP -.->|"Web AI / ZIP Mode (B4)"| COL
    WRK -->|"Atomic Checkpoints"| COL
    COL -->|"Canonical Sparse CSIF"| VER
    VER -->|"Pass (or Owner-Approved Soft Flags)"| REB
    REB -->|"Staged .unity3d + Overlay Guard"| AUD
    AUD -->|"Owner Review & Explicit --apply"| PUB
    PUB -->|"Atomic Replace / Create"| RR
```

---

### 2. Story-Domain Worker Protocol v2 Specification (Key Differences from Mimi)

MasterDB strings are independent catalog entries; **story scripts are continuous dramatic dialogue**. `story_worker.py` adopts Mimi's proven mechanics (`batch`, `step`, 8-hex batch token, `.worker.lock`, `pending_batch` crash-intent idempotency, `check_job_hygiene`, zero Turn-0 `README` read) with **five story-specific adaptations**:

1. **Zero Cross-Scene Deduplication:** Identical Japanese lines (`「……」`, `「はい！」`, `「待って！」`) carry completely different meanings depending on speaker and scene. Every dialogue box keeps its exact narrative slot `(part_index, sparse_address)`.
2. **Episode-Coherent Turn Windows (`<= 35` dialogue boxes / `<= 12 KB` wire bytes):**
   - Windows respect bundle boundaries and emit Box 0 metadata (`m:title`, `m:subtitle`, `m:summary`) at the top of Window 1 of Part 1.
   - Oversized singleton boxes are admitted unconditionally with `"oversized": true` in `--json` mode (preventing deadlock, mirroring hardened Mimi `P3-3`).
3. **Read-Only `prev_context` Carryover Across Windows:**
   - Whenever Window `k > 1` starts mid-bundle (or Window 1 starts immediately after locked human-translated boxes), `worker.py batch` automatically prepends a compact `["prev", [[speaker, en], ...]]` JSONL record containing the **last 3 translated `(speaker, en)` lines** from the same bundle so tone, pronouns, and ongoing dialogue threads stay coherent across turn boundaries.
4. **Compact Wire Schema (`py -3.12 -P worker.py batch` JSONL output):**
   ```jsonl
   {"type":"batch","token":"a1b2c3d4","bundle":"storydata_7023000","part":"1/2","items":20,"remaining":33,"wire_bytes":4812}
   {"type":"cast","voices":[["ペコリーヌ","Pecorinne","Yuuki-kun","cheerful, royal-polite","Keep upbeat catchphrases"]],"cast":[["キャル","Kyaru"]],"hints":[["美食殿","Gourmet Guild"]]}
   {"type":"avoid","terms":[["Karyl","Kyaru"],["Knight-kun","Yuuki-kun"]]}
   {"type":"prev","lines":[["Pecorinne","Good morning, Yuuki-kun!"]]}
   {"type":"meta","items":[["m:title","[[G_CHAR_1058]]の冒険","[[G_CHAR_1058]]"]]}
   {"type":"boxes","items":[[1,"ペコリーヌ","おはようございます、{playername}！"],[2,"キャル","ちょっと[[G_CHAR_1058]]、朝からうるさいわよ！"]]}
   ```
   Worker response (`py -3.12 -P worker.py step _out.json` or stdin `-`):
   ```json
   {
     "batch": "a1b2c3d4",
     "t": {
       "m:title": "[[G_CHAR_1058]]'s Adventure",
       "1": "Good morning, {playername}!",
       "2": "Hey [[G_CHAR_1058]], you're way too loud this early in the morning!"
     },
     "hold": {}
   }
   ```
5. **Built-In Story Self-Audit Inside `worker.py step` (Before Checkpointing):**
   - **Hard-reject inside `step` (forces immediate single-turn self-repair, zero wasted repair dispatches):**
     - Missing/extra/overlapping slot keys between `t` and `hold`, invalid batch token, conflicting replay of committed/pending batch.
     - Blank Box 0 metadata (`m:*`) or blank dialogue line when source is non-blank.
     - Exact `[[G_...]]` token multiset mismatch (missing, extra, or mutated token) or malformed `[[G_` / `XU003` fragment.
     - Protected syntax drift: missing/mutated `{playername}`, unbalanced/dropped NGUI color/style tags (`[RRGGBB]`, `[-]`) or Unity rich-text tags (`<...>`).
     - Enforced glossary `avoid` term match (`enforce in (True, "error")`, case-insensitive boundary-aware match).
     - AI slop / corruption: `TL Note:`, `Translator's note`, Markdown code fences (```` ``` ```` / `~~~`), residual Japanese hiragana/katakana/kanji (outside explicitly preserved quoted SFX/verbatim tokens), or batch-collapse (identical EN repeated across `>= 3` distinct JP lines).
   - **Soft advisory inside `step` (non-blocking tip printed in JSON receipt):**
     - Dialogue line length `> 165` chars or `> 4` explicit newlines (encouraging crisp in-game textbox readability without silently auto-wrapping).

---

### 3. Preserved-Human-Translation Overlay Semantics (Full Specification)

This is the highest-risk integrity surface in Option B. To guarantee **zero silent clobbering** of human work (including the 2,496 tracked bundles in `PriconneRe-TL/RedirectedResources/` and any post-publish Misora GUI edits), Option B enforces a **4-State Ownership Model** + **2-Layer Structural Overlay Protocol**:

#### A. Bundle Ownership Classification (Read-Only Ledger + Live SHA-256 Check)

| Classification | Detection Rule | Default Behavior (`--overlay-mode protect-existing`) |
|---|---|---|
| `NEW` | Target filename absent from `RedirectedResources/` and `--human-overlay-dir` | Eligible for full headless translation |
| `ORCHESTRATOR_MANAGED_CLEAN` | Target exists AND `live_sha256 == ledger.last_published_sha256` AND `source_sha256 == ledger.last_source_sha256` | Up to date -> **Skip** (0 tokens) |
| `ORCHESTRATOR_MANAGED_SOURCE_UPDATED` | Target exists AND `live_sha256 == ledger.last_published_sha256` AND `source_sha256 != ledger.last_source_sha256` | Eligible for delta re-translation (reusing unchanged boxes if desired, or re-translating updated JP) |
| `UNMANAGED_HUMAN_PROTECTED` | Target exists in `RedirectedResources/` (or `--human-overlay-dir`) with NO Option B publish receipt, **OR** `live_sha256 != ledger.last_published_sha256` (human edited it in Misora GUI!) | **HARD PROTECT / SKIP** by default. Requires explicit `--overlay-mode partial` (box-level preservation) or `--policy retranslate --only <bundle> --confirm-live-sha256 <sha>` |

#### B. Box-Level Overlay Mechanics (`--overlay-mode partial`, Slice B2)

Given fresh JP source bundle `S_jp`, existing human/partial bundle `H_tl`, and optional historical JP baseline `S_jp_prev` (from Option B's immutable snapshot ledger):

1. **Fail-Closed Structural Alignment Gate:**
   - Open `S_jp` and `H_tl` via `core.story_batch.extract.open_bundle_story(..., verify_roundtrip=True)`.
   - Verify exact equality of:
     - `asset_name` and `asset_path_id`
     - `len(S_jp.doc.boxes) == len(H_tl.doc.boxes)`
     - For every box index `i`: `(S_jp.boxes[i].kind, segment_signature, voice_cue) == (H_tl.boxes[i].kind, segment_signature, voice_cue)`
   - **If ANY alignment check fails** (e.g., Cygames inserted/removed boxes or changed `voice_cue` order): **ABORT auto-overlay for that bundle**, mark status `NEEDS_MANUAL_RECONCILIATION`, and emit a read-only alignment diff report (`voice_cue`-anchored suggestions for human review in Misora GUI). **Never guess box offsets by fuzzy text similarity.**

2. **Per-Box & Per-Metadata Classification Matrix:**

| Condition | Classification | Lock in `S_base`? | Sent to Worker AI? | Audit Report Tag |
|---|---|---|---|---|
| `S_jp_prev` known & `S_jp[i] == S_jp_prev[i]` & `H_tl[i] != S_jp[i]` | `PRESERVED_HUMAN` | **YES** (inject `H_tl[i]` into `S_base`, lock `#(i+1)`) | **NO** (used as read-only `prev_context` if adjacent) | `PRESERVED_HUMAN` |
| `S_jp_prev` known & `S_jp[i] != S_jp_prev[i]` & `H_tl[i] != S_jp_prev[i]` | `STALE_HUMAN_DRIFT` | **NO** (keep fresh `S_jp[i]` in `S_base`, unlock) | **YES** (with `prior_human_hint: H_tl[i]`!) | **`STALE_HUMAN_UPDATED` (Mandatory Review Queue)** |
| `S_jp_prev` unknown & `H_tl[i] != S_jp[i]` & non-empty & `XU003`-clean | `PRESERVED_HUMAN_UNVERIFIED_BASELINE` | **YES** (conservative fail-closed preservation) | **NO** | `PRESERVED_HUMAN` (+ warning if residual JP kana/kanji detected) |
| `H_tl[i] == S_jp[i]` (identical to JP) | `UNTRANSLATED` | **NO** | **YES** | `TRANSLATED_AI` |
| Continuation box (`is_continuation_record`) | `CONTINUATION_SKIPPED` | Excluded by Option A | **NO** | `CONTINUATION_SKIPPED` |

3. **Why Pre-Staged `S_base` Beats Naive `--locked-boxes` on `S_jp`:**
   - **Crucial insight discovered during codebase inspection:** Passing `--locked-boxes` directly against raw JP `S_jp` leaves locked boxes **in Japanese** inside the rebuilt bundle!
   - Instead, `core/story_ops/overlay.py` materializes a deterministic, verified **Overlay Base Bundle `S_base`** inside `<workspace>/runs/<run_id>/overlay_base/<relative_path>` by:
     1. Copying `S_jp` (fresh JP binary, animations, voice cues, control commands) to scratch.
     2. Injecting ONLY `PRESERVED_HUMAN*` boxes from `H_tl` via `StoryDocument.inject_box(idx, new_speaker=None, new_text=H_tl_text)` (preserving canonical JP speaker names by default; `--speaker-policy preserve-human` opt-in) and ONLY `PRESERVED_HUMAN*` Box 0 metadata fields via `set_metadata()`.
     3. Scanning `S_base` for `XU003` leaks (refusing corrupted overlays immediately!), saving via unmodified `core/bundle_io.py:save_bundle_story()`, and verifying `DEF-01` reopen equality.
     4. Emitting schema-v1 `locked_boxes.json` bound to `S_base.sha256` (locking every `PRESERVED_HUMAN*` box address + optional `locked_metadata_fields` for Box 0).
     5. Feeding `S_base` + `locked_boxes.json` straight into **Option A's `export_workpacks()` -> `verify_workpacks()` -> `rebuild_bundles()`**.
   - **Post-Rebuild Overlay Invariance Proof:** After `rebuild_bundles()` produces `staged_out/<relative_path>`, `overlay.py` independently reopens `staged_out` and asserts:
     - `staged_out.boxes[i].clean_text == H_tl.boxes[i].clean_text` for **100%** of locked boxes `i`
     - `staged_out.meta[f] == H_tl.meta[f]` for **100%** of locked metadata fields `f`
     - `S_jp` and `H_tl` original SHA-256s are **100% unmodified**
     - Zero `XU003` placeholders anywhere in `staged_out`.

```mermaid
stateDiagram-v2
    [*] --> ScanSource: sync / ingest
    ScanSource --> SkipProtected: Existing Unmanaged or Human-Edited\n(default protect-existing)
    ScanSource --> UpToDate: Managed & SHA Unchanged
    ScanSource --> AlignOverlay: --overlay-mode partial\n(S_jp + H_tl)
    ScanSource --> ReadyExport: NEW or Managed Source Updated

    AlignOverlay --> NeedsManualReconcile: Asset/BoxCount/SegSig/VoiceCue Mismatch
    AlignOverlay --> MaterializeSBase: Exact Structural Match\n(Classify Preserved / Stale / Untranslated)
    MaterializeSBase --> ReadyExport: S_base Verified + locked_boxes.json

    ReadyExport --> Dispatched: export_workpacks + Freeze Worker v2 Job
    Dispatched --> Translating: worker.py batch / step\n(or Web AI ZIP in B4)
    Translating --> VerifiedClean: Complete Bundle + 0 Holds + verify PASS
    Translating --> SoftFlagReview: Complete Bundle + verify soft_flag\n(Owner review_sha256 Required)
    Translating --> HeldOrRejected: Hold / Hard Reject / Partial

    SoftFlagReview --> VerifiedClean: Owner approve-soft-flags\n(exact review_sha256 + codes)
    VerifiedClean --> StagedRebuilt: core.story_batch.rebuild\n+ DEF-01 Reopen + Overlay Invariance
    StagedRebuilt --> AuditReady: Write audit_report.md + .diff.md
    AuditReady --> Published: Explicit Owner publish --apply\n(Write-Ahead Backup + Ownership Guard)
    Published --> RolledBack: undo --run-id / --recover
```

---

### 4. Workspace Layout & Zero-Pollution Containment

All Option B runtime state lives in an **external workspace directory** (configured via `--workspace <dir>` or untracked `story_ops.local.json`; never inside `D:\Misora-Editor`, source CDN dir, `PriconneRe-TL`, or `glossary.json` directory — enforced by `assert_non_overlapping_paths` + reparse-point checks reused from `core/story_batch/models.py`):

```text
<story_ops_workspace>/
├── story_ops_config.json            # Optional workspace defaults (paths, chunk budgets, overlay mode)
├── story_ledger.json                # Atomic JSON ledger: per-bundle source_sha, published_sha, history (NO SQLite needed)
├── .story_ops.lock                  # Exclusive operation lock
├── active_dispatch.json             # Single active dispatch pointer (run_id, mode, status, frozen digests)
├── archive/                         # Slice B3: write-ahead publish manifests & .unity3d backups for LIFO undo
│   └── pub_<timestamp>_<hex>/
│       ├── publish_manifest.json    # PENDING -> COMMITTED | UNDONE
│       └── backups/<relative_path>  # Exact pre-overwrite .unity3d bytes
└── runs/
    └── run_<timestamp>_<hex>/
        ├── run_manifest.json        # Frozen run identity (glossary_sha256, source snapshots, bundle list, mode)
        ├── source_snapshot/         # Read-only immutable copy of run's JP source .unity3d bundles
        ├── overlay_base/            # Slice B2: materialized S_base bundles + locked_boxes.json + overlay_plan.json
        ├── workpack/                # Native Option A export (batch_manifest.json, glossary_snapshot.<sha12>.json, bundles/)
        ├── packets/                 # Frozen Worker Protocol v2 packet JSONs (Agent mode)
        ├── jobs/                    # Default isolated worker job folder (or external --agent-jobs-dir)
        │   └── w01/
        │       ├── ASSIGNMENT.json
        │       ├── PROMPT.txt       # Self-contained Turn-0-free prompt (auto-copied to clipboard)
        │       ├── worker.py        # Standalone stdlib Worker Protocol v2 runner
        │       ├── packets/*.json   # Immutable worker input packets
        │       └── results/*.json   # Atomic per-slot checkpoints + .worker.counts.json + .worker.lock
        ├── collected_responses/     # Synthesized canonical Sparse CSIF responses fed into core.story_batch.verify
        ├── soft_flag_approvals.json # Slice B2: Owner-signed review_sha256 acknowledgements
        ├── staged_out/              # Rebuilt, DEF-01-verified .unity3d bundles (ready for audit & publish)
        └── audit/
            ├── audit_report.json    # Machine-readable full audit
            ├── audit_report.md      # Human-readable executive summary + attention queue
            └── diffs/<bundle_id>.diff.md  # Side-by-side JP / Prior Human / New EN diff
```

**Why Atomic JSON Ledger Instead of SQLite `mimi.db`:**
- Story translation operates at the **bundle/episode** unit (dozens to a few hundred bundles per campaign), not 150,000 fine-grained relational MasterDB rows with foreign-key skill joins.
- Option A already persists immutable per-bundle manifests and SHA-256 bindings. A single atomic-replaced `story_ledger.json` + per-run `run_manifest.json` eliminates schema migrations, WAL lock hazards, and ~2,000 LOC of ORM/SQL boilerplate while keeping every state transition 100% human-inspectable!

---

## Proposed Changes (4 Modular Delivery Slices)

Each slice is an independently shippable PR in `ImaterialC/Misora-Editor` (preserving `__version__ = "1.4.15.38"` until Owner authorizes a bump, zero edits to `misora.py`/`ui/`, zero Tk imports, lazy UnityPy, BOM-safe `compile()`, CI suite pin updates, and N-4 `MISORA_SYMBOL_INDEX.md` regeneration).

---

### Slice B1 (`STORY-OPS-01`) — Core Orchestrator Foundation, Agent Worker Protocol v2 MVP, Staging Rebuild & Audit

**Scope:** Complete zero-GUI end-to-end loop for `NEW` / `ORCHESTRATOR_MANAGED` bundles using Agent Worker Protocol v2, rebuilding to `staged_out/` and generating `audit_report.md` (strictly read-only on `PriconneRe-TL`, skipping all existing `RedirectedResources/` bundles). **Zero edits to `core/story_batch/` or `core/glossary_plugin/`.**

#### [NEW] `core/story_ops/__init__.py` & `core/story_ops/__main__.py`
- Public Python API & `py -3.12 -B -P -m core.story_ops` entrypoint. Zero Tk / zero `UnityPy` import at module load.

#### [NEW] `core/story_ops/config.py`
- `StoryOpsConfig` dataclass & `load_config(config_path, overrides)`:
  - **Fail-closed on explicit `--config`:** raises immediately if an explicit path is missing or a directory (learning from Mimi `P2-2`).
  - Zero hardcoded machine-specific paths in repo defaults (`P3-5` clean); reads optional untracked `story_ops.local.json` or CLI flags (`--workspace`, `--source-dir`, `--glossary`, `--tl-root`, `--agent-jobs-dir`).
  - Path safety via `core/story_batch/models.py` (`normalize_cli_absolute_path`, `assert_non_overlapping_paths`, `assert_no_reparse_in_path`). Guarantees workspace and `agent_jobs_dir` never overlap `Misora-Editor`, `--source-dir`, `--tl-root`, or `--glossary`.

#### [NEW] `core/story_ops/ledger.py`
- Atomic `story_ledger.json` store (`LEDGER_SCHEMA_VERSION = 1`), operation file lock (`.story_ops.lock`), and single-active-dispatch pointer (`active_dispatch.json`).
- Tracks per-`relative_path`: `ownership`, `last_source_sha256`, `last_published_sha256`, `last_glossary_sha256`, `last_run_id`, `updated_at`, and bounded `history`.

#### [NEW] `core/story_ops/ingest.py`
- Read-only bundle discovery (`core.story_batch.extract.discover_unity3d_bundles`) + single-FD SHA-256 fingerprinting.
- Read-only `RedirectedResources/` scanner classifying every discovered source bundle (`NEW`, `ORCHESTRATOR_MANAGED_CLEAN`, `ORCHESTRATOR_MANAGED_SOURCE_UPDATED`, `UNMANAGED_HUMAN_PROTECTED`).
- `sync_workspace()`: updates ledger view (blocking snapshot mutation if an active dispatch exists) and returns structured pending/protected counts.
- `freeze_source_snapshot()`: copies selected pending bundles into `<run_dir>/source_snapshot/` with streaming SHA-256 verification.

#### [NEW] `core/story_ops/packet_compiler.py`
- Bridges Option A workpacks (`export_workpacks()`) into Worker Protocol v2 packet JSONs (`PACKET_SCHEMA_VERSION = 1`):
  - Loads pinned `<workpack_dir>/<glossary_snapshot_file>` (exact SHA-256 check).
  - Calls `prepare_story_glossary_export()` & `prepare_metadata_targets()` on each part's exact exported `box_index` list (read-only in memory) to emit compact `cast` (Tier 1 voices / Tier 2 cast / Tier 3 hints), `enforced_avoid` (`enforce in (True, "error")`), per-slot `expected_tokens` (`[[G_...]]` multiset), `protected_tags` (`{playername}`, NGUI/Unity tags), and narrative-ordered `boxes`.
  - Binds each packet to Option A's exact `(bundle_id, part_index, generation_nonce, binding_sha256)`.

#### [NEW] `core/story_ops/story_worker.py` (Standalone Stdlib Worker Template)
- Self-contained single-file Python 3.12 stdlib script copied verbatim into `<job_dir>/worker.py` (zero imports from `core.*`, zero `UnityPy`, zero `tkinter`, ~400 LOC):
  - `batch [--json]`: serves next episode-coherent turn window (`<= 35` boxes / `<= 12 KB` wire bytes) with `prev_context` (last 3 translated `(speaker, en)` lines from same bundle) and compact `cast`/`avoid`/`meta`/`boxes` JSONL.
  - `step <file|->`: acquires `.worker.lock`, enforces `check_job_hygiene()`, verifies immutable `ASSIGNMENT.json` & packet SHA-256s, runs full story self-audit (token parity, protected syntax, `enforce in (True, "error")` avoid terms, `XU003`, JP leak, dummy collapse, non-blank metadata, line-length advisory), persists `pending_batch` crash-intent -> atomic per-slot checkpoints -> `last_batch` receipt, and immediately renders the next window (passing precomputed counts to avoid final-batch double disk scans!).
  - `status`: concise remaining/saved/held summary.

#### [NEW] `core/story_ops/dispatch.py`
- `start_dispatch(cfg, *, mode="agent", only=None, max_bundles=5, max_boxes=45, max_chars=12000, ...)`:
  - Refuses if an active dispatch exists.
  - Freezes `source_snapshot/` -> runs `core.story_batch.export_workpacks()` -> compiles Worker v2 packets -> writes `run_manifest.json` -> publishes isolated `<job_dir>/w01/` (`ASSIGNMENT.json`, `worker.py`, `PROMPT.txt`, `packets/*.json`) -> sets `active_dispatch.json`.
  - Copies self-contained `PROMPT.txt` (zero Turn-0 `README` read; includes `--dispatch-id <run_id>` auto-collect-stage command) to Windows clipboard via stdlib `ctypes`.
- `close_dispatch(cfg, run_id, *, force=False)` & `dispatch_status(cfg)`.

#### [NEW] `core/story_ops/collector.py`
- `collect_and_stage(cfg, *, dispatch_id=None, dry_run=False, include_partial_save=False)`:
  - Verifies active dispatch identity (`run_id` guard when `--dispatch-id` is passed, pinned `glossary_sha256`, immutable packet/worker SHA-256s, job hygiene).
  - Performs double-scan checkpoint observation across `results/`.
  - For every **100%-complete, 0-hold** bundle: deterministically synthesizes canonical Sparse CSIF (`GLOSS-SESSION: <nonce>\n@@!...\n@@#N|header\n<escaped_en>`) into `<run_dir>/collected_responses/<bundle_id>/part_NNN.response.txt`.
  - Calls **authoritative `core.story_batch.verify_workpacks()`** per complete bundle.
  - For every `status == "pass"` bundle: calls **authoritative `core.story_batch.rebuild_bundles()`** into `<run_dir>/staged_out/<relative_path>`.
  - Leaves any `soft_flag`, `hard_reject`, `held`, or incomplete bundle unbuilt with actionable diagnostics (`review_sha256`, hold reasons, hard errors).
  - Auto-closes active dispatch **ONLY** when 100% of assigned bundles are cleanly `staged_rebuilt` with 0 holds, 0 soft flags, and 0 errors (fixing Mimi's historical `auto-collect-apply` exit/close bug from day 1!). Exit code `0` all clean, `5` pending/holds/soft-flags/errors, `1` I/O failure.

#### [NEW] `core/story_ops/audit.py`
- Generates `<run_dir>/audit/audit_report.json`, `<run_dir>/audit/audit_report.md`, and per-bundle `<run_dir>/audit/diffs/<bundle_id>.diff.md`:
  - Executive status table (per bundle: status, box counts, metadata counts, `DEF-01` reopen & `XU003` badges, staged SHA-256).
  - Attention Queue: `soft_flags` (with exact `review_sha256`), `holds`, `avoid_warnings`, long-line/wrap outliers, `DEC-17` multi-segment boxes, and optional Misora GUI spot-check commands (`py -3.12 misora.py "<staged_bundle>"`).

#### [NEW] `core/story_ops/cli.py`, `misora_batch.bat`, `misora_batch.ps1`
- Subcommands: `sync`, `start`, `status`, `collect-stage`, `close`, `audit`, `menu` (interactive 3-action launcher modeled on `mimi.bat`).
- Both Windows launchers enforce `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, and `py -3.12 -B -P -m core.story_ops` from day 1!

#### [NEW] `tests/test_story_ops_b1_headless_contract.py` + CI/Governance Updates
- Pure-stdlib mocked unit & contract suite (zero `UnityPy` / zero `.unity3d` on Hosted CI, updating CI suite pins `39 -> 40` + `DEC-30` in `docs/project/DECISIONS.md` + `docs/architecture/ARCHITECTURE.md` + N-4 `MISORA_SYMBOL_INDEX.md`).

---

### Slice B2 (`STORY-OPS-02`) — Preserved-Human-Translation Box-Level Overlay & Soft-Flag Review Workflow

**Scope:** Enables safe box-level human preservation (`--overlay-mode partial`) and owner-signed soft-flag / hold resolution.

#### [MODIFY] `core/story_batch/models.py`, `core/story_batch/workpack.py`, `core/story_batch/verify.py` (Minimal Backward-Compatible Additive Hook)
- Add optional `"locked_metadata_fields": ["title"|"subtitle"|"summary", ...]` (default `()`) to `LockedBundleSpec`, `StoryWorkpackManifest`, and `build_part_binding_payload()` (preserving 100% backward compatibility with existing v1 `locked_boxes.json` and `manifest.json` when omitted/empty).
- When `locked_metadata_fields` is non-empty, `prepare_metadata_targets()` skips those locked fields while still exporting remaining unlocked metadata fields cleanly in Part 1.

#### [NEW] `core/story_ops/overlay.py`
- `analyze_bundle_overlay(s_jp_path, h_tl_path, *, s_jp_prev_path=None, speaker_policy="keep-jp")`:
  - Enforces fail-closed structural alignment (`asset_name`, `asset_path_id`, `box_count`, per-box `(kind, segment_signature, voice_cue)`).
  - Classifies every box & Box 0 metadata field (`PRESERVED_HUMAN`, `PRESERVED_HUMAN_UNVERIFIED_BASELINE`, `STALE_HUMAN_DRIFT`, `UNTRANSLATED`).
  - Emits `NEEDS_MANUAL_RECONCILIATION` alignment report on structural mismatch (never guesses indices).
- `materialize_overlay_base(...)`:
  - Injects preserved human boxes/metadata onto scratch copy of `S_jp`, verifies `XU003` clean + `DEF-01` reopen, writes `overlay_base/<relative_path>`, schema-v1 `locked_boxes.json`, and `overlay_plan.json`.
- `verify_overlay_invariance(staged_bundle_path, overlay_plan, h_tl_path)`:
  - Post-rebuild independent reopen asserting 100% exact equality of every locked human box & metadata field + untouched `S_jp` / `H_tl` SHA-256s.

#### [MODIFY] `core/story_ops/dispatch.py`, `packet_compiler.py`, `collector.py`, `audit.py`, `cli.py`
- Wire `--overlay-mode {protect-existing,partial}` and `--human-overlay-dir` into `sync`/`start`/`collect-stage`.
- Pass `prior_human_hint` on `STALE_HUMAN_DRIFT` boxes and `seed_prev_context` from adjacent preserved human boxes into Worker v2 packets.
- Add owner-only CLI commands:
  - `approve-soft-flags --run-id <id> --bundle <bundle_id> --codes <CODE,...> --review-sha256 <64-hex> --reason "..."` -> records drift-bound local approval and triggers single-bundle `core.story_batch.rebuild_bundles(..., only=bundle_id, accept_soft_flag_codes=..., review_sha256=...)`.
  - `reopen-hold --run-id <id> --slot <slot_id>` -> archives hold event and removes hold checkpoint so worker can retry cleanly.
- Extend `audit.py` with dedicated **`STALE_HUMAN_UPDATED` (Old JP -> New JP -> Prior Human EN -> New AI EN)** review section.

#### [NEW] `tests/test_story_ops_b2_overlay_contract.py`

---

### Slice B3 (`STORY-OPS-03`) — Crash-Recoverable Atomic Publish to `RedirectedResources/` & LIFO Undo

**Scope:** Safely promotes audited `staged_out/` `.unity3d` bundles into `PriconneRe-TL/src/BepInEx/Translation/en/RedirectedResources/` with Mimi-grade non-partial finish gating, ownership protection, write-ahead backups, and crash recovery.

#### [NEW] `core/story_ops/publish.py`
- `publish_run(cfg, run_id, *, dry_run=True, apply=False, only=None, overwrite_managed=False, allow_overwrite_human=None, confirm_live_sha256=None)`:
  - **Non-partial finish gate:** Refuses whole-run publish if ANY assigned bundle in the run is `hard_reject`, `soft_flag` (unapproved), `held`, or missing — unless Operator explicitly passes `--only <bundle_id>` for a single cleanly verified bundle.
  - **Ownership preflight:** Re-verifies staged bundle SHA-256s AND live `RedirectedResources/` target SHA-256s. Hard-refuses overwriting `UNMANAGED_HUMAN_PROTECTED` or human-modified bundles without explicit `--only` + `--allow-overwrite-human` + `--confirm-live-sha256 <64-hex>`.
  - **Write-ahead apply manifest + binary backup:** Writes `<workspace>/archive/<pub_id>/publish_manifest.json` (`status: "PENDING"`), copies pre-existing target `.unity3d` bytes to `backups/` with SHA-256 verification, atomically publishes each bundle (same-FS temp + create-if-absent `os.rename` or `os.replace` on managed updates), updates `story_ledger.json`, and flips manifest to `COMMITTED`.
- `undo_publish(cfg, *, run_id=None, latest=False, recover=False, dry_run=False, force=False)`:
  - Deterministic LIFO rollback & interrupted-apply recovery (`--recover`). Verifies live target SHA-256 matches `published_sha256` before reverting (refusing to clobber post-publish human GUI edits unless `--force`). 100% glossary- and `UnityPy`-independent.

#### [MODIFY] `core/story_ops/cli.py`, `misora_batch.bat`
- Add `publish --run-id <id> [--dry-run | --apply]` and `undo [--list | --latest | --run-id <id> | --recover]` + wire Option 3 in `misora_batch.bat`.

#### [NEW] `tests/test_story_ops_b3_publish_undo_contract.py`

---

### Slice B4 (`STORY-OPS-04`) — Web AI Transport (Copy-Paste / Bounded ZIP), Static Dashboard & Kyouka Manifest Delta

**Scope:** Completes dual-worker parity (Agent + Web AI) and Kyouka CDN manifest category filtering.

#### [NEW] `core/story_ops/web_zip.py`
- Bounded ZIP packager & zero-extract verifier modeled directly on `mimi/ops/zip_bundle.py`:
  - Packages Option A's native `part_NNN.prompt.md`, `ASSIGNMENT.json`, `README_WORKER.md`, and `RETURN.json` into `worker_01.zip`.
  - Validates returned ZIPs in memory (`MAX_MEMBERS`, `MAX_TOTAL`, zip-bomb ratio `<= 1000x`, no traversal/symlinks/duplicate casefold names, exact `RETURN.json` run/worker match) and extracts Sparse CSIF `.response.txt` files directly into `collected_responses/` for `core.story_batch.verify_workpacks()`.
  - Also supports `--mode web-dir` (plain copy-paste folder of `.prompt.md` files + `responses/` drop folder, zero ZIP required for quick 1–2 episode Web AI runs!).

#### [NEW] `core/story_ops/kyouka_manifest.py`
- Strictly read-only parser for Kyouka's `storydata2_assetmanifest` (`a/storydata_<id>.unity3d,<hash1>,<hash2>,<tag>,<size>,`) enabling:
  - Filtering `sync`/`start` by story group/tag (`--tag tutorial0`, `--prefix storydata_1`, `--event-id 5222`).
  - Recording `cdn_manifest_version` & `manifest_hash` provenance in `story_ledger.json` and `audit_report.md`.
  - Zero network calls; purely reads local Kyouka manifest files if configured.

#### [NEW] `core/story_ops/dashboard.py` (~80 LOC static HTML)
- Writes a compact, zero-JS-network static `worker_dashboard.html` showing bundle progress, clipboard-friendly prompts, and links to `audit_report.md`. Auto-opens only in Web AI / ZIP mode or when clipboard copy fails (never steals focus on clean Agent clipboard copy!).

#### [NEW] `tests/test_story_ops_b4_web_and_manifest_contract.py`

---

## Verification Plan

### Automated Tests (Headless CI — Pure Stdlib Mocked, Zero `UnityPy` / Zero `.unity3d` Fixtures Required)
Run per slice (single Chores pass per PR, Windows + Ubuntu Hosted CI parity):
1. **BOM-safe in-memory compile check (zero `.pyc`):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -c "import pathlib; [compile(p.read_bytes().decode('utf-8-sig'), str(p), 'exec') for p in pathlib.Path('core/story_ops').rglob('*.py')]"
   ```
2. **Fresh-process zero-Tk / zero-`UnityPy` / zero-`misora` import guard:**
   ```powershell
   py -3.12 -B -P -m core.story_ops --help
   ```
   Assert `tkinter`, `UnityPy`, `misora`, and `ui` are absent from `sys.modules`.
3. **Full Misora headless CI suite + N-4 symbol index `--check` + zero-`.pyc` check:**
   - **B1 contract tests (`test_story_ops_b1_headless_contract.py`):**
     - Config fail-closed on missing/dir `--config`; path overlap/reparse rejection; launcher `-P` hostile-CWD shadow immunity.
     - Worker Protocol v2 `batch`/`step`: episode-coherent windowing, **no cross-scene deduplication**, `prev_context` 3-line carryover across windows, `pending_batch` crash-intent fault injection (crash after checkpoint 1, middle, final -> idempotent replay PASS; conflicting replay REJECT).
     - Worker self-audit negative tests: dropped/corrupted `[[G_...]]`, `XU003` fragment, dropped `{playername}` / NGUI tag, `enforce="error"` avoid-term leak (proving end-to-end `glossary -> packet_compiler -> worker.py step` catches it!), `TL Note:`, residual JP leak, batch collapse, blank metadata.
     - Collector Sparse CSIF synthesis (including leading `@@` body escaping), double-scan race detection, complete-bundle gate, soft-flag refusal, and exit code `5` on holds/errors (leaving active dispatch open!).
   - **B2 contract tests (`test_story_ops_b2_overlay_contract.py`):**
     - Structural alignment mismatch (`box_count`, `segment_signature`, `voice_cue`, `asset_path_id`) -> fail-closed `NEEDS_MANUAL_RECONCILIATION`.
     - Exact classification of `PRESERVED_HUMAN`, `STALE_HUMAN_DRIFT` (with `prior_human_hint`), `PRESERVED_HUMAN_UNVERIFIED_BASELINE`, and `UNTRANSLATED`.
     - Partial Box 0 metadata locking (`locked_metadata_fields=["title"]` while translating `summary`).
     - Post-rebuild overlay invariance assertion catching any mutated locked box.
     - Owner-only `approve-soft-flags` (`review_sha256` match PASS; stale/mismatched `review_sha256` REJECT) and `reopen-hold`.
   - **B3 contract tests (`test_story_ops_b3_publish_undo_contract.py`):**
     - Non-partial publish refusal when any bundle is held/soft-flagged/hard-rejected; single-bundle `--only` publish PASS.
     - Hard refusal to overwrite `UNMANAGED_HUMAN_PROTECTED` or post-publish human-edited `.unity3d` without explicit `--allow-overwrite-human` + `--confirm-live-sha256`.
     - Simulated crash mid-publish (`PENDING` manifest) -> `undo --recover` restores exact pre-publish bytes; `undo --latest` reverses clean publish; refuses clobbering post-publish human edit unless `--force`.
   - **B4 contract tests (`test_story_ops_b4_web_and_manifest_contract.py`):**
     - Bounded ZIP round-trip (valid return PASS; zip-bomb, traversal, duplicate casefold member, wrong `run_id`, missing part REJECT).
     - Kyouka `storydata2_assetmanifest` parsing & tag/prefix filtering.

### Real-Program Local Merge Gate (Disposable Copies Only — Never Mutating Live `7023000.unity3d`, `glossary.json`, or `PriconneRe-TL`)
1. **B1 Live E2E (`UnityPy`):** On a disposable copy of `D:\A\Misora\sample\7023000.unity3d` + disposable `glossary.json` + mock `RedirectedResources/` containing one pre-existing protected bundle:
   - Run `sync` -> verify `7023000.unity3d` is `NEW` and pre-existing bundle is `UNMANAGED_HUMAN_PROTECTED`.
   - Run `start --mode agent` -> verify self-contained `PROMPT.txt` & `worker.py`.
   - Drive `py -3.12 -P worker.py batch` / `step` across all windows -> verify `prev_context` carryover & `enforce="error"` avoid rejection.
   - Run `collect-stage --dispatch-id <run_id>` -> confirm `core.story_batch.verify_workpacks()` PASS, `rebuild_bundles()` `DEF-01` fixed-point reopen PASS, `xu003_clean=True`, `audit_report.md` & `.diff.md` generated, original source & `glossary.json` SHA-256s unchanged.
2. **B2 Live Overlay E2E (`UnityPy`):** Construct a disposable partial-human copy `H_tl` of `7023000.unity3d` (with human English in Boxes `#1..#10` + `title`, JP in Boxes `#11..#33` + `subtitle`/`summary`) -> run `--overlay-mode partial` -> verify only `#11..#33` + `subtitle`/`summary` are dispatched, Boxes `#8..#10` appear as `prev_context`, and reopened rebuilt bundle matches `H_tl` verbatim on `#1..#10` + `title` while passing `DEF-01` reopen and `XU003` clean.
3. **B3 Live Publish & Crash-Recovery E2E:** Publish to a disposable `RedirectedResources/` mirror -> verify atomic create, simulate human GUI edit -> verify subsequent publish hard-refuses overwrite -> test `undo --latest` and simulated mid-apply `undo --recover`.

### Manual Verification (Owner Sign-Off)
- Run `misora_batch.bat` interactively on a disposable workspace copy with a real local Agent (Codex or Antigravity) on 1–2 real episodes, inspect `audit_report.md` and `.diff.md`, and optionally spot-check the rebuilt `.unity3d` inside Misora GUI (read-only) and live *Princess Connect! Re:Dive* client.
