# Story CLI v2 Overhaul Plan — Lead Audit (`5cd72f48`)

- **Date:** 2026-12-22 (WIB)
- **Plan Audited:** `ImaterialC/A` `Misora/Plans/2026-12-22_STORY_CLI_V2_Overhaul_Plan.md` (`5cd72f4885d500cc4a3b95d1f8f5519bab53bb51`, blob `edb63ead33951e2b44a0b5710eba24c14ba5d2c2`)
- **Target Repo Baseline:** `ImaterialC/Misora-Editor` `main@15bfa9f9d6daf3f3e483614e428ed67b67b279af`
- **Verdict:** **READY** (with 4 minor non-blocking execution notes; no Plan revision required).

---

## 1. Evidence-Backed Audit Summary

Astra's Plan is **on target, lean, and grounded in verified local/repo evidence** (not over-engineered and not drifting into the prior `[[G_...]]` / premature-GUI mistakes):

1. **Verified root-cause discovery on live data:**
   - Proved why Kururu's voice profile was absent on the prior `1419001` export: the stale local `glossary.json` (`3c2ead54`, SHA `50644de52909`) lacked a `kururu` voice profile (`included_voices=0, omitted_voices=0, truncated=false`), whereas synced `PriconneRe-TL@103de8b6` now has 163 profiles including Kururu, Mimi, and Iroha with consistent `Hero-san`.
   - Caught real `StoryDocument` invariants directly in `core/story_ast.py`: multi-segment `inject_box` flat-text centralization (`L699-L723`, solved cleanly by preserving per-segment arrays in `boxes`/`t` and calling `inject_box(..., seg_texts=...)`) and box-kind mutation on empty <-> non-empty speaker (`L671-L682`).
   - Caught the `misora.py` preference round-trip interaction (`L1728`, `L1966`) when retiring `ui/dialogs/story_workflow.py` (`ui/mixins/chrome.py:379`, `misora.py:776, 1245-1251, 13452`).
2. **Clean architecture & anti-over-engineering:**
   - Lean 4-module ownership (`core/story_workflow.py`, `core/story_packet.py`, `core/story_worker.py`, `core/story_apply.py`) — zero SQLite queue DB, zero background daemon, zero dependency on `Leave-it-to-Mimi`, single shared `story_worker.py` (copied into job dir and imported by host).
   - Eliminates `[[G_...]]` blinding and Sparse CSIF from translator input while preserving `core/story_batch/` and manual editor GLOSS-01/02 untouched.
   - All owner decisions accurately reflected: unmasked JP + full Glossary v3 rules, `Legacy_Global/` read-only conflict detection only, `new` auto-takes only newly added CDN IDs (backlog stays manual via `--ids`), `word_wrap: false` default preserving native `\n`, partial per-episode install (e.g. 19/20 installed while 1 held stays queued), 3 independent Delete/Undo actions with separate install history, and Agent-first vertical slice before expanding ZIP/Web.

---

## 2. Four Minor Non-Blocking Execution Notes

1. **Cross-platform `overwrite=False` on `ubuntu-latest` CI:** Section *Transaksi pemasangan dan pemulihan #4* cites `os.rename` on Windows for no-overwrite publish. Note that on POSIX/Linux (`ubuntu-latest`), `os.rename` silently overwrites an existing destination; ensure the atomic no-overwrite helper enforces `FileExistsError` on both Windows and POSIX (e.g., `os.link` + `os.unlink` on POSIX or shared atomic helper).
2. **`misora.py` preserving non-string v2 keys in `misora_config.json["story_workflow"]`:** Existing `normalize_workflow_config()` only retains `str` values from the old 7-key whitelist and would strip boolean `"word_wrap": false` or new CLI v2 keys (e.g., `jobs_dir`) when the desktop editor saves prefs. Ensure `misora.py` preserves CLI-owned `story_workflow` keys cleanly without dropping booleans or new keys.
3. **Commit ordering for GUI retirement:** `ui/dialogs/story_workflow.py` currently imports legacy symbols (`send_stories`, `install_stories`, `Inventory`, `Story`, etc.) from `core/story_workflow.py`. Retire the GUI as Commit 1 (or within the same PR before breaking those symbols) so no intermediate commit leaves dangling imports.
4. **Windows launcher command in `PROMPT.txt` (`DEC-05`):** Prefer `py -3.12 worker.py batch` / `py -3.12 worker.py step _out.json` (matching `story.bat` and Mimi) instead of bare `python` to avoid Windows Store stub / PATH ambiguity.
