# Implementation Plan: Eliminate DRAFT Limbo, Missing Launcher Menus & Isolation Ping-Pong

**Date:** 2026-12-31  
**Project:** Leave-it-to-Mimi (`D:\Leave-it-to-Mimi`) + PriconneRe-TL (`C:\[Gacha]\PriconneRe-TL`)  
**Status:** Proposed (Awaiting User Approval)

## Goal Description

Fix all four systemic root causes that trapped translations in invisible limbo and ping-ponged the operator between Mimi, CLI commands, and blocked agent sessions:

1. **DRAFT Limbo & Invisible Menu Gap (`DRAFT` cannot export & has no launcher action):**
   - Earlier Mimi runs trapped **5,206 active rows** (including **Pecorine (Princess)'s Shadow** and 26 other missing monster entries in `Enemies.txt`) in `DRAFT` via soft-flags (`Review ambiguous reference: ...`, `fix_name: ambiguous or unknown name`).
   - Although `importer.py` was later patched to treat those cautions as non-blocking advisories and a CLI `reconcile-drafts` command was added, `reconcile_drafts()` is **never run automatically**, has **no menu option in `mimi.bat` launcher** (even though the banner tells the user to run it), and `mimi status` hides `DRAFT` inside `categories[].translated` (making `Enemies` look 100% done when 406 rows are unexported).
   - Furthermore, the **19 genuine remaining `DRAFT` rows** after `reconcile-drafts` (real avoid/name issues like `"Big Brother"` vs `"Onii-chan"`, `"Geo-Niflhel"` vs `"Gio Nivlhel"`) have **no way** to be re-dispatched or resolved from the launcher—they are neither exported (`min_status='REVIEWED'`) nor auto-re-dispatched.
2. **Inaccessible Agent Job Workspace (`D:\Mimi\jobs` outside active IDE workspace):**
   - `local_config.json` sets `"agent_jobs_dir": "D:/Mimi/jobs"`, which lives outside `D:\Leave-it-to-Mimi`. When pasting `PROMPT.txt` into an Agent session opened in `D:\Leave-it-to-Mimi`, the agent is immediately blocked (`Blocked — workspace inaccessible`).
   - Option 5 (`Retry Isolated Entries`) also hardcodes `mode="agent"` (without letting the user pick Agent / ZIP / GitHub / Hybrid) and dumps a raw Python `dict` to stdout instead of a clean handoff summary.
3. **Infinite `%3D` `ASSIGNMENT_HOLD` Isolation Loop:**
   - `STRUCTURAL_PROTECTED_RE` in `src/mimi/glossary/placeholder.py` includes standalone `|%3D`.
   - When a source contains fullwidth `＝` (`502＋502＋502＋502＝？`, `エターナルアビス＝ディヴァイダー`) and a worker writes ASCII `=` (which XUnity escapes to `%3D`), or when a key has `ネフィ=ネラ` (`%3D`) and a worker writes `Nephi-Nela`, `Assignment.finish()` compares `STRUCTURAL_PROTECTED_RE.findall(source) != STRUCTURAL_PROTECTED_RE.findall(restored)` and permanently rejects it as `ASSIGNMENT_HOLD: protected spans changed`.
   - This single bug accounts for **11 of the 12** currently open/reserved isolations!
4. **Immediate Data & Repo Cleanup (One-Shot Execution):**
   - Reconcile all clean `DRAFT` rows (**5,187** rows promoted automatically with 0 LLM tokens), resolve the **19** remaining `DRAFT` rows, close the stuck inaccessible job `20261230T194143Z_681d40b1b99b`, resolve the **12** open/reserved isolations, re-export `0_MasterDB/` (restoring Pecorine Princess Shadow and all 27 missing enemy entries), and add the 2 missing client-UI Data Link strings to `PriconneRe-TL/src/BepInEx/Translation/en/Text/Data Link.txt`.

```mermaid
flowchart LR
    A["Worker Output"] --> B{"7-Gate + Assignment.finish()"}
    B -->|"Hard error / Hold"| C["isolation_ledger (OPEN)"]
    B -->|"Advisory only (unc / unknown name)"| D["REVIEWED (Auto-Exportable)"]
    B -->|"Real blocking soft-flag (avoid / name mismatch)"| E["DRAFT (Actionable Queue)"]
    E --> F["Launcher Option 6: Reconcile / Fix Drafts"]
    F -->|"Clean under current rules"| D
    F -->|"Still failing"| G["Re-dispatch Repair Pack OR Interactive Review"]
    C --> H["Launcher Option 5: Retry Isolated (Mode Picker + Workspace-Accessible Job Dir)"]
    D --> I["Option 2: Collect & Apply -> 0_MasterDB/"]
```

---

## User Review Required

> [!IMPORTANT]
> **Decision 1 — Default location for Agent Job Folders (`agent_jobs_dir`):**
> To eliminate `"Blocked — workspace inaccessible"`, we propose changing `local_config.json`'s `ops.agent_jobs_dir` from `"D:/Mimi/jobs"` to `"D:/Leave-it-to-Mimi/workspace/agent_jobs"` (inside the active workspace, verified non-overlapping with protected paths in `manifest.py`).
> - **Alternative:** Keep `D:/Mimi/jobs` and require manually adding `D:\Mimi\jobs` to your IDE workspace every time.
> - **Recommendation:** Move `agent_jobs_dir` inside `D:/Leave-it-to-Mimi/workspace/agent_jobs` AND add a startup/dispatch warning whenever `agent_jobs_dir` points outside `project_root`.

> [!IMPORTANT]
> **Decision 2 — How should remaining genuine `DRAFT` rows (the ~19 rows that still fail a real avoid/name rule after `reconcile-drafts`) be handled?**
> - **Option A (Recommended):** Keep `min_status='REVIEWED'` as the export safety gate so genuine glossary violations (`"Big Brother"`, `"Geo-Niflhel"`) don't silently leak, **AND**:
>   1. Auto-run `reconcile_drafts()` during `auto_collect_apply()` before export so clean/fixed-rule `DRAFT` rows **never** stay trapped in limbo again.
>   2. Add **Launcher Option 6 (`Reconcile & Fix Drafts`)** that runs `reconcile-drafts`, prints any remaining genuine `DRAFT` rows with their exact reason, and lets you **re-dispatch those remaining `DRAFT` rows as a repair pack** (with mode picker: Agent / ZIP / GitHub / Hybrid) or export immediately.
> - **Option B:** Allow exporting `DRAFT` directly (`min_status='DRAFT'`). Not recommended because genuine rule violations (like `"Big Brother"` instead of `"Onii-chan"`) would leak into `0_MasterDB/`.

---

## Proposed Changes

### 1. Stop Future `%3D` Infinite Isolation Loops

#### [MODIFY] `src/mimi/glossary/placeholder.py`
Update `STRUCTURAL_PROTECTED_RE` (used by Mimi's `adaptive` and `strip_rhs` modes in `Assignment.finish()`) so `%3D` is protected **inside markup tags** (`<color%3D...>`, `[size%3D...]`, `[url%3D...]`) while standalone escaped literal `=` (`%3D`) in prose, math quizzes (`taq_data`), and character/skill names (`ネフィ=ネラ`, `エターナルアビス＝ディヴァイダー`) no longer triggers false-positive `protected spans changed` holds.

```diff
 STRUCTURAL_PROTECTED_RE = re.compile(
     r"<(?:color|size|b|i|rub|/color|/size|/b|/i|/rub)(?:[^<>]*)?>"
     r"|\[(?:[0-9A-Fa-f]{6,8}(?:[,-][0-9A-Fa-f]{6,8})?|-)\]"
     r"|\[rub:[^\]\r\n]*\]|\[/rub\]"
-    r"|\[/?size(?:=[^\]\r\n]*)?\]"
-    r"|\[url=[^\]\r\n]*\]|\[/url\]"
+    r"|\[/?size(?:(?:=|%3D)[^\]\r\n]*)?\]"
+    r"|\[url(?:=|%3D)[^\]\r\n]*\]|\[/url\]"
     r"|\[/\]"
     r"|\[/?(?:b|i|u|s|sub|sup|c)\]"
     r"|\{[A-Za-z0-9_]+\}"
-    r"|%[sd]"
-    r"|%3D",
+    r"|%[sd]",
     re.IGNORECASE,
 )
```
*(Keep `PROTECTED_SPAN_RE` unchanged for upstream `exact`-mode compatibility and `test_assignment_xuat_escape_round_trip`.)*

---

### 2. Eliminate DRAFT Limbo & Expose Complete Status Visibility

#### [MODIFY] `src/mimi/db/store.py`
Update `WorkspaceStore.status_summary()` (`cat_rows` SQL query) so per-category output **never hides unexported `DRAFT` rows inside `translated`**:
- Split/add explicit columns per category:
  - `exported_ready` (`REVIEWED` + `APPROVED`)
  - `draft` (`DRAFT` — translated but blocked from export)
  - `untranslated` (`UNTRANSLATED` + `SEEDED`)
  - Keep existing `translated`, `flagged`, `stale` fields for backward compatibility.

#### [MODIFY] `src/mimi/ops/auto_flow.py`
1. **Auto-reconcile clean drafts automatically:**
   - In `auto_collect_apply()` (before export), if active `DRAFT` rows exist, run `reconcile_drafts(cfg, dry_run=False)` automatically so clean `DRAFT` rows promote immediately to `REVIEWED` and enter `0_MasterDB/` on the same apply.
2. **Add Option 6 (`Reconcile & Fix Drafts`) to `mimi.bat` launcher (`_print_banner` & `run_launcher`):**
   - Update banner hint to `(run Option 6 to auto-promote & fix remaining drafts)`.
   - Add menu item `6. Reconcile & Fix Drafts` and update prompt to `Select [0-6]:`.
   - Option 6 runs `reconcile_drafts`, shows clear counts + remaining blocking reasons, offers immediate apply if promoted > 0, and offers `[R] Dispatch remaining drafts as a repair job` with mode picker if genuine `DRAFT` rows remain.
3. **Fix Option 5 (`Retry Isolated Entries`) in `run_launcher`:**
   - Check active job cleanly before running.
   - Add the **worker mode picker** (`1. Agent / 2. GitHub / 3. ZIP / 4. Hybrid / 0. Cancel`).
   - Print a clean human-readable handoff summary instead of a raw Python `dict`.
4. **Workspace accessibility guardrail for `agent_jobs_dir`:**
   - Warn clearly if `agent_jobs_dir` resolves outside `cfg.project_root`.

#### [MODIFY] `src/mimi/ops/retry_isolated.py`
Add a companion helper so remaining genuine `DRAFT` rows (those still carrying blocking `soft_flags` after `reconcile_drafts`) can be dispatched as a targeted repair pack with `repair` metadata (`DRAFT_SOFT_FLAG` + exact violation message + prior attempt).

---

### 3. Fix Local Workspace Job Directory Config

#### [MODIFY] `local_config.json`
Change `ops.agent_jobs_dir` from `"D:/Mimi/jobs"` to `"D:/Leave-it-to-Mimi/workspace/agent_jobs"` so Agent sessions opened in `D:\Leave-it-to-Mimi` always have direct filesystem access to `PROMPT.txt`, `AGENTS.md`, `worker.py`, and `_out.txt`.

---

### 4. One-Shot Cleanup After Code Changes (Execution Phase)

1. Close stuck inaccessible job `20261230T194143Z_681d40b1b99b` (releasing its 9 `RESERVED` isolation rows back to `OPEN`).
2. Run `mimi reconcile-drafts` -> automatically promotes **5,187** clean `DRAFT` rows to `REVIEWED` (including Pecorine Princess Shadow and all 27 missing monster entries).
3. Fix the **19** remaining genuine `DRAFT` rows and the **12** `OPEN` isolated rows directly so `DRAFT = 0` and `OPEN isolations = 0`.
4. Run `mimi export --apply` -> updates `0_MasterDB/Enemies.txt` and all affected `0_MasterDB/*.txt` files.
5. Update `PriconneRe-TL/src/BepInEx/Translation/en/Text/Data Link.txt` with the 2 missing client-UI strings.

---

## Verification Plan

### Automated Tests
```powershell
pytest tests/test_glossary_v4_core.py tests/test_glossary_v4_20261229_and_hardening.py tests/test_pr8c_audit_hardening.py tests/test_audit_batch2_consistency.py
```
Plus new unit tests for `%3D` prose vs tag parity, per-category `draft`/`exported_ready` status columns, Option 5 mode picker + Option 6 reconcile/repair menu, and `workspace/agent_jobs` path validation.

### Manual Verification
1. Run `.\mimi.bat status` -> verify `Enemies` has `draft: 0` and global `DRAFT == 0`.
2. Verify Pecorine (Princess)'s Shadow description is present in `0_MasterDB/Enemies.txt`.
3. Verify `.\mimi.bat` shows `[0-6]` with Option 5 mode picker and Option 6 `Reconcile & Fix Drafts`, and creates agent jobs inside `D:\Leave-it-to-Mimi\workspace\agent_jobs`.
4. Run `python .agent/scripts/validate_xunity.py --git-head "src/BepInEx/Translation/en/Text/Data Link.txt"` in `PriconneRe-TL`.
