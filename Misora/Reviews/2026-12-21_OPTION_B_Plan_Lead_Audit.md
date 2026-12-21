# Lead Project AI Audit & Critique — Option B Plan (`20fceac3`)

- **Date:** 2026-12-21 (WIB)
- **Reviewer:** Lead Project AI (`ImaterialC/Misora-Editor`)
- **Reviewed Plan:** `ImaterialC/A` `Misora/Plans/2026-12-21_OPTION_B_Story_Orchestrator_Implementation_Plan.md` (`20fceac3de8e172a39fbfd0dc72895b7aae5c554`)
- **Baseline:** `ImaterialC/Misora-Editor` `main@55c5174db5169f1f5e5d0846c23a511071d5bba8` (Option A 100% complete: PR #50 `GLOSS-01`, PR #56 `GLOSS-02`, PR #57 `STORY-BATCH-01` / `DEC-29`)
- **Verdict:** **REVISE / SIMPLIFY SIGNIFICANTLY** — The plan suffers from severe Mimi-style over-engineering and misses core Owner workflow requirements.

---

## 1. Core Misalignment With Owner's Simple Concept

Owner's actual target workflow is intentionally lean and operational:
1. **Trigger & Entry Points:** After a CDN update, open either via **Misora's `Tools` menu** OR via a **standalone CLI / `.bat` launcher** for automation.
2. **Immediate Status Detection on Open:**
   - Detect existing local CDN story bundles.
   - List translations already implemented in the game, explicitly distinguishing **Global (Crunchyroll)** vs **Manual** translations.
   - List translations confirmed ready/translated but **not yet installed** in the game.
   - List **untranslated / queued** stories.
3. **Three Worker Dispatch Modes (matching Mimi's 3-path UX):**
   - **Web via GitHub MCP** (e.g., shared repo/mailbox workflow)
   - **ZIP** (bounded export/return package)
   - **Agent** (local coding agent job folder)
4. **Simple Completion Loop:** Once Worker AI finishes, return to Agent or Misora's `Tools` menu to verify, rebuild, and apply/install the completed translations into the game.

---

## 2. Concrete Over-Engineering & Architectural Defects in `20fceac3`

### A. Re-Inventing Mimi's Complex Second Protocol on Top of Option A
- Option A (`core/story_batch/`) ALREADY implements `export_workpacks()` (with `GLOSS-02` dynamic prompts, masked Canonical Sparse CSIF, pinned `glossary_snapshot.<sha12>.json`, nonces, `binding_sha256`), `verify_workpacks()`, and `rebuild_bundles()` (`DEF-01` fixed-point reopen + `XU003` guard).
- Instead of building a thin workflow layer directly on Option A, `20fceac3` introduces a **second parallel wire protocol** (`Worker Protocol v2` JSONL `batch`/`step`, `packet_compiler.py` re-running `prepare_story_glossary_export()` in memory, a standalone ~400-LOC `story_worker.py` with duplicated self-audit, `pending_batch` crash-intent replay, `.worker.lock`, `.worker.counts.json`, and `collector.py` re-synthesizing Sparse CSIF back into Option A).
- **Evidence of duplication risk already visible inside `20fceac3`:**
  - The JSONL wire example uses `[[G_CHAR_1058]]` instead of Canonical Glossary v3's actual `[[G_F_1058]]` / `[[G_M_...]]` format (`core/glossary_plugin/guardrails.py`).
  - `story_worker.py` proposes hard-rejecting residual JP hiragana/katakana/kanji in dialogue, which risks false-rejecting legitimate unmasked SFX/terms and triggering repair loops.
- This exact multi-layer protocol/self-audit duplication is what caused Mimi to enter repeated fix-loop churn.

### B. Missing & Mis-Prioritized Core Owner Features
1. **Missing Web (GitHub MCP) Mode:** Owner explicitly wants 3 dispatch paths (Web GitHub MCP, ZIP, Agent). `20fceac3` omits GitHub MCP completely and pushes ZIP to Slice B4 (last), inventing an unrequested static HTML `dashboard.py` and `web-dir` instead.
2. **Missing Misora `Tools` Menu Entry Point:** `20fceac3` locks "zero edits to `misora.py` and `ui/`", whereas Owner wants BOTH a thin `Tools` menu UI dialog in Misora AND a standalone CLI/`.bat` launcher sharing the same pure-Python backend.
3. **Global vs. Manual Distinction Lost:** `20fceac3` observed `##CR ignore` in `PriconneRe-TL/.gitignore` and 2,496 bundles in `RedirectedResources/`, yet collapsed all of them into a single undifferentiated `UNMANAGED_HUMAN_PROTECTED` bucket instead of cleanly labeling **Global** vs **Manual** vs **Not Yet Installed (Staged/Ready)** vs **Untranslated (Queue)**.

### C. Premature Machinery & Heavy Bureaucracy
- **Slice B2 Box-Level 3-Way Binary Overlay (`S_jp` + `S_jp_prev` + `H_tl` -> `S_base` -> `overlay_plan.json` -> `verify_overlay_invariance`):** High complexity and maintenance burden for a rare edge case. Most CDN updates are new episodes or whole-bundle workflows; v1 only needs clean status classification + file-level protection (never overwrite Global/Manual unless explicitly chosen, with a simple backup before install). Box-level partial merge can stay parked until genuinely needed.
- **Excessive State & File Sprawl (~13 new modules, 4 slices):** `story_ledger.json`, `active_dispatch.json`, `.story_ops.lock`, `overlay_base/`, `packets/`, `collected_responses/`, `soft_flag_approvals.json`, `archive/pub_*/publish_manifest.json` LIFO undo + `--recover`, `kyouka_manifest.py`, `dashboard.py`.
- A lean design can be 3–4x smaller by treating disk state (CDN folder + Game `RedirectedResources/` + `.gitignore`/marker for Global vs Manual + workpack/staged folder) as the primary source of truth, reusing `core/story_batch/` directly as the single format across all 3 dispatch channels (GitHub MCP, ZIP, Agent), and adding only a thin status scanner + 3 thin transport adapters + a simple verified installer + thin CLI/`.bat`/Misora `Tools` dialog.

---

## 3. Recommended Direction After Independent Peer Critique
- Collect unbiased independent peer critique (`@ai-meeting-invite`, without injecting this Lead audit into the meeting prompt).
- Synthesize peer feedback with Owner's simple concept, then ask Smart Agent to replace `20fceac3` with a **dramatically simpler, anti-over-engineering Option B plan** directly aligned with Owner's 4-step workflow.
