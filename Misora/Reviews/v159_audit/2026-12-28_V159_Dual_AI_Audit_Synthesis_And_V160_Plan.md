# Misora Editor `v1.5.9` — Complete 20-Report Dual-AI Audit Synthesis & Single-Branch Road-to-`v1.6.0` Master Plan

- **Date:** 2026-12-28
- **Audited Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.9` (`main@24380f09`, `Audit_2026-12-27/` commit `d9715499`, `ai-slices@3af4fae6`)
- **Complete 20-Report Corpus Verified:**
  - 10 GPT reports (`Seg1..Seg10` + `Seg8 UnityPy Supplement`)
  - 10 unique Qwen reports (`Seg1..Seg9` in `Audit_2026-12-27/` + real `Seg10` archived at `2026-12-27_Seg10_UI_Mixins_Dialogs_CI_Hygiene_Qwen.md`)
- **Execution Model (Owner Approved — Single-Branch, Test-After-D):**
  1. **All 4 Implementation Plans authored & pinned upfront** by Lead Web AI (`Batch A`, `Batch B`, `Batch C`, `Batch D`).
  2. **Smart Agent (Astra)** executes **Batch A → Batch B → Batch C → Batch D sequentially** on **ONE branch/worktree** (`release/v160-audit-remediation`, worktree `D:\Misora-Editor-v160`, base `origin/main`).
  3. **No full test runs, no N-4 regen, no PRs between Batches A, B, C, and D.** After each batch, Smart Agent runs ONLY fast **BOM-safe UTF-8-SIG compile** on touched files + **fresh-process Rule 22** (+ standalone `story_worker.py` check on Batch A) and creates **1 clean local checkpoint commit** (`refactor/fix(v1.6.0): batch A..D`, NO push!) so any later regression is trivially bisectable across batches.
  4. **Final Chores Agent Gate (ONLY ONCE after Batch D):** Authors/updates regression tests for all 4 batches, runs the **46-suite** local + Hosted CI matrix (Windows + Ubuntu), runs **native Windows `UnityPy` 4-bundle round-trip verification** on the real CDN samples (`storydata_5012006`, `love_1810`, `gacha_1810`, `movie_501200601`), syncs docs & N-4 symbol index, removes `Audit_2026-12-27/`, verifies `__version__ == "1.6.0"`, opens 1 PR, merges to `main`, and publishes the final `v1.6.0` verification report.

---

## Live-Verified Seg 10 Qwen Findings Added (Previously Missing)

| ID | Verified Against Live Source (`d9715499`) | Assigned Batch |
|---|---|---|
| **BL-01 (P1)** | `core/logger.py:238,253` — `print(..., file=sys.stdout, flush=True)` confirmed inside `with self._lock:` (Windows QuickEdit / blocked pipe full-app freeze!) | **Batch C** |
| **B-02 (P2)** | `core/logger.py:282,289` — writer thread mutates `_history` and `log_to_file` without `self._lock` | **Batch C** |
| **B-01 (P2)** | `ui/geometry.py:95-112,148-200` — Tk `-N` right/bottom offset misparsed as negative absolute `(x, y)` → jumps to `+0+0` | **Batch D** |
| **B-03 (P2)** | `ui/dialogs/common.py:576,878` — unguarded `self.grab_set()` in `ScriptPastePreviewDialog` and `AutoWordWrapDialog` | **Batch D** |
| **B-04 / B-05 (P2/P3)** | `ui/ruby_layout.py:159-201` — exact inter-row boundary hit-test tie + wholly-out-of-range `_clamp_range` returning content | **Batch D** |
| **B-06 (P3)** | `ui/dialogs/debug_console.py:22-26` — `ERROR` filter omits `CRITICAL` entries | **Batch D** |
| **B-07 (P2)** | `tools/generate_symbol_index.py:121,63` — strict `utf-8` contradicts CI `utf-8-sig` BOM policy; quoted git porcelain `.py"` missed | **Batch C** |
| **B-08 / BL-02 (P2)** | `core/win_clipboard.py:87-88,150-151` — `CF_TEXT`-only clipboard returns `""` instead of `None` (suppresses Tk fallback); 3.2s synchronous UI retry budget | **Batch C** |
| **B-09 (P3)** | `core/boot_guard.py:22-24,128-129` — add `faulthandler.enable()` + `%LOCALAPPDATA%` fallback if app dir is read-only | **Batch C** |
| **BL-04 (P2)** | `misora_console.bat` — missing `PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8` causes silent Japanese log loss on redirect | **Batch C** |
| **OE-05 / OE-06** | `ui/dialogs/continuation_warning.py:31` luminance pivot `0.5` vs `0.179`; `ui/ruby_view.py:477` orphan `grab_release()` | **Batch D** |
| **OE-02** | `AGENTS.md` at 6,106 / 6,144 B (only 38 B headroom) — trim redundant phrasing during Batch D docs sync | **Batch D (Chores)** |

---

## Linked Execution-Ready Batch Plans (All 4 Ready)

1. **Batch A — Auto Story Pipeline (`Seg 1–5`):** `Misora/Plans/2026-12-28_V160_Batch_A_AutoStory_Hardening_Plan.md`
2. **Batch B — Core AST, Media, Wrap, Bundle IO & CAT ADV (`Seg 6–7`):** `Misora/Plans/2026-12-28_V160_Batch_B_Core_AST_Media_CAT_ADV_Plan.md`
3. **Batch C — Backend Security, XUAT Cleanup, MTL, ATLAS, Search, Logger & Support (`Seg 8 & 10`):** `Misora/Plans/2026-12-28_V160_Batch_C_Backend_Security_Logger_Support_Plan.md`
4. **Batch D — Desktop Monolith `misora.py`, UI/WCAG/Geometry/Ruby, Audit Cleanup & `v1.6.0` Release Cut (`Seg 9 & 10`):** `Misora/Plans/2026-12-28_V160_Batch_D_Desktop_Monolith_UI_AuditCleanup_V160_Plan.md`
