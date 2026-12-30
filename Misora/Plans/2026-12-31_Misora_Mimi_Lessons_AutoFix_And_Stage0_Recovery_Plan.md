# Misora — Mimi Rev 3 Audit & Zero-Token Auto-Fix / Stage-0 Recovery Implementation Plan

- **Target repo:** `ImaterialC/Misora-Editor` (baseline `main @ aee1a96e`, `v1.6.7`)
- **Date:** 2026-12-31
- **References:**
  - Comms: [2026-12-31_Lessons_From_Mimi_AutoFix_And_Draft_Limbo.md](../Comms/2026-12-31_Lessons_From_Mimi_AutoFix_And_Draft_Limbo.md)
  - Mimi Plan (Rev 3): [2026-12-31_MIMI_Zero_PingPong_Drafts_Launcher_Isolation_Plan.md](../../Mimi/Plans/2026-12-31_MIMI_Zero_PingPong_Drafts_Launcher_Isolation_Plan.md)
  - Mimi Core Report: [2026-12-31_MIMI_Zero_Token_Convergence_Core_Report.md](../../Mimi/Reports/2026-12-31_MIMI_Zero_Token_Convergence_Core_Report.md)
  - Reference commit: `ImaterialC/Leave-it-to-Mimi @ 05457398`

---

## Goal Description

Audit Misora's Auto-Story / Story CLI / Glossary v4 validation, retry/isolation, status reporting, and install pipeline against all 6 lessons from Mimi Rev 3 (`05457398`), then eliminate avoidable LLM retries, false-positive isolations, and ghost holds at **0 LLM tokens** while preserving Misora's existing architectural invariants:
- `core/story_worker.py` remains 100% standard-library-only (**zero `core.*` imports**).
- Existing `Assignment.from_state()` replay contracts (`ADAPTER_V1`, `ADAPTER`) remain **100% byte-identical** so in-flight runs (`20261231-035b295dde`, etc.) continue to replay cleanly.
- No over-engineering of mechanisms that Misora already handles safely (such as non-blocking `flags` and lack of a SQLite `DRAFT` export gate).

---

## Concrete Audit Findings (Misora `v1.6.7 @ aee1a96e`)

| # | Mimi Lesson | Status in Misora | Concrete Evidence (File, Function, Lines) | Action |
|---|---|---|---|---|
| **1** | Host-side deterministic `avoid` auto-fix before gate failure (0 tokens, rollback + log) | **REAL GAP** | • `core/glossary_v4/masking.py:706–723` (`verify_and_restore`): `enforce=="error"` avoid hits immediately `hard_reject` (`restored_en=None`) → `Assignment.finish()` (`core/glossary_v4/worker.py:279–280`) returns `{"hold": ...}` → quarantines whole episode; `enforce=="warning"` only emits warning without fixing.<br>• `core/story_worker.py:306–317` (`_avoid`) & `:320–349` (`_preview`): worker raises `ValueError` on `enforce=="error"` avoid hits instead of fixing unambiguous single-option spans.<br>• `core/story_worker.py:181–188` (`auto_fix`): only fixes punctuation spacing, `…→...`, and trailing `。→.`. | **Implement** deterministic `auto_fix_avoid_en()` on host (inside `verify_and_restore` / `Assignment.finish` with rollback & `auto_fixes` log) + lightweight stdlib mirror `_auto_fix_avoid()` & `_auto_fix_brackets()` in `story_worker.py`. |
| **2** | Blocking vs. Advisory separation & honest status reporting (kill `DRAFT` limbo) | **PARTIALLY SAFE (2 real gaps)** | • **ALREADY SAFE (do NOT over-engineer):** Misora has no SQLite `DRAFT` limbo. In `core/story_workflow.py:983–993` (`review`) and `:1289–1338` (`_apply_prepared`), `soft_flags`, `avoid_warnings`, `Self-reference drop`, `Review ambiguous reference`, `persona:` drift, and `qc:` warnings are **already non-blocking** (logged in `<sid>.review.json`; episode installs cleanly). Launcher inventory (`core/story_launcher.py:1115–1145`) already separates `Inst`, `Ready`, `Activ`, `Hld/I`.<br>• **GAP 2a:** `core/glossary_v4/worker.py:294–321` (`Assignment.fix_name`) has the **exact Mimi bug**: does not skip `enforce=="advisory"` and restricts canonical `avatar_name` auto-replace to `row["jp"]==source`, `value in avoid`, and `isalpha()` (blocking `ネフィ=ネラ`/`Nephi=Nela`→`Nephi Nela`).<br>• **GAP 2b:** `core/story_launcher.py:1126–1154` lumps `held`, `Isolated`, `invalid result`, and receipt alerts into one `Hld/I` column while the summary line only breaks out `Isolated N` (no separate `Held` / `Receipt alerts` breakdown); `<sid>.review.json` mixes blocking-adjacent warnings with pure advisories & omits `auto_fixes`. | **Fix** `Assignment.fix_name()` parity, separate `advisories` & `auto_fixes` in `<sid>.review.json` (keeping `flags` backward-compatible), and show explicit `Held` / `Receipt alerts` counts in the launcher summary line when non-zero. |
| **3** | False-positive guards on `%3D` and Latin-flanked middot `M・A・O` | **REAL GAP (2 places for `%3D`; partial for `・`)** | • **BUG 3a (`%3D`):** `core/glossary_v4/masking.py:60` (`_PROTECTED_SPAN_RE_V1`, inherited by `PROTECTED_SPAN_RE` at `:62`) AND `core/story_worker.py:20` (`TOKEN`) both include **standalone `\|%3D`**. Any prose/title containing `=`↔`%3D` outside markup triggers false-positive `"protected spans changed"` (`core/glossary_v4/worker.py:24–50`) or `"tags/variables"` (`core/story_worker.py:197–205`).<br>• **PARTIALLY SAFE (`M・A・O`):** `core/story_worker.py:14` (`JP = [ぁ-ゖァ-ヺ...]`) and `core/story_qc.py:20` exclude `U+30FB` (`・` is right after `ヺ=U+30FA`), so `M・A・O` does **not** currently fail `JP_LEAK`. However, leaving `U+30FB` unnormalized breaks Latin font metrics (`Nunito-Bold.ttf`) and risks external XUAT checkers. | **Fix:** Add `STRUCTURAL_PROTECTED_RE` in `masking.py` (keeping `PROTECTED_SPAN_RE` unchanged for replay!), use it in `_protected_spans_match()`, remove standalone `\|%3D` from `story_worker.TOKEN`, and add `_normalize_latin_middot()` (`M・A・O` → `M·A·O`) to `story_worker.auto_fix()`. |
| **4** | Auto-converge on collect/apply + unapplied/unexported drift indicator | **REAL GAP** | • `core/story_dispatch.py:1215–1286` (`collect`) & `core/story_launcher.py:1225–1242` (`_collect_all`) only apply newly received replies for the selected run; they never attempt Stage-0 zero-token recovery on open `isolation.json` cases.<br>• `core/story_launcher.py:1115–1195` shows `Ready` in the table and `Inbox ZIPs` in the active-runs header, but has no top-level **unapplied drift** notice when ready/inbox translations or Stage-0-recoverable isolations sit on disk unapplied. | **Implement** idempotent Stage-0 auto-convergence inside `collect()` / Option 2 (before reporting remaining isolations) and add an explicit **Unapplied / Ready to install** drift line in the launcher banner. |
| **5** | Stage-0 zero-token isolation recovery & no ghost isolations | **MAJOR REAL GAP (2 concrete bugs)** | • **GAP 5a (No Stage-0 recovery):** `core/story_dispatch.py:444–452` (`record_isolation`) and `core/story_workflow.py:1090–1110` (`_quarantine`) **discard failing candidate translations** (`isolated_slots` stores only `{slot: reason}`). Consequently, `retry_isolated()` (`core/story_dispatch.py:621–665`) unconditionally spawns a new LLM retry run without checking if updated host rules already accept the prior attempt.<br>• **BUG 5b (Ghost worker `@hold`):** `core/story_workflow.py:462–466` (`scan`) checks `if finished and isolated: status = "Isolated"`, completely ignoring `finished and held` (stays `"queued"`!). Worse, `core/story_workflow.py:1206–1209` (`_apply_prepared`) counts finished worker `@hold` episodes as `"held"` **without** recording them in `isolation.json` (unlike direct-reply `@hold` at `:1228`), stranding them out of Option 6 (`retry-isolated`) forever! | **Implement** backward-compatible `isolated_candidates` persistence in `isolation.json`, add `recover_isolations_stage0()` wired into both `retry_isolated()` (before LLM dispatch) and `collect()`, and fix both ghost-hold paths (`story_workflow.py:462` & `:1206`). |
| **6** | Agent job directory inside active workspace (or explicit warning) | **REAL GAP (confirmed in live `misora_config.json`)** | • Default `core/story_config.py:33,277,369` (`repo_root / "story_work"`) is safe, **but** live `misora_config.json:137` sets `"work_dir": "D:\\Reference\\Misora-Reference"` (outside `D:\Misora-Editor`).<br>• Neither `core/story_launcher.py:1170–1195` (banner health/warnings) nor `handoff()` (`:2108–2128`) warns that Agent job folders (`<work_dir>/exchange/...`) resolve outside the active Misora workspace root (`_REPO_ROOT`). | **Add** `is_path_within()` helper in `story_config.py` and emit explicit non-blocking warnings in launcher banner + before printing/copying `agent`/`hybrid` prompts when `work_dir` is outside `_REPO_ROOT`. |

---

## Architecture Flow (Proposed Zero-Token Pipeline)

```mermaid
flowchart TD
    A["Worker Reply / Candidate (.json / .txt / .ckpt)"] --> B["story_worker.auto_fix()<br/>• Latin middot (M・A・O → M·A·O)<br/>• Ellipsis (… → ...), punct space, 。→.<br/>• Safe 【...】 bracket recovery"]
    B --> C["Host Assignment.finish() / verify_and_restore()"]
    C --> D["auto_fix_avoid_en()<br/>• Context-proven error/warning avoid spans<br/>• Single recommended_en only (skip ' / ')<br/>• Outside STRUCTURAL_PROTECTED_RE<br/>• Longest non-overlapping, right-to-left"]
    D --> E{"Post-fix re-check<br/>(protected spans, =, RHS, len)"}
    E -- "Unexpected hard error" --> F["Rollback to pre-autofix EN<br/>(preserve normal error)"]
    E -- "Clean" --> G["Log in report.auto_fixes<br/>+ separate advisories"]
    G --> H{"Hard errors or QC errors?"}
    H -- "No" --> I["Install bundle + write <sid>.review.json<br/>(flags, advisories, auto_fixes)"]
    H -- "Yes" --> J["_quarantine() → isolation.json<br/>(preserved_lines + isolated_slots<br/>+ isolated_candidates)"]
    J --> K["Next Collect (Opt 2) or Retry (Opt 6)<br/>Stage-0 recover_isolations_stage0()"]
    K --> L{"Re-validated attempt passes?"}
    L -- "Yes (0 LLM tokens)" --> I
    L -- "Partial/Fail" --> M["Update preserved_lines /<br/>Dispatch LLM retry for remaining slots only"]
```

---

## User Review Required

> [!IMPORTANT]
> **Key Design Decisions — Please Confirm Before Execution:**
> 1. **Avoid auto-fix enforcement scope:** Following Mimi Rev 3, host-side `auto_fix_avoid_en()` fixes both `enforce == "error"` and `enforce == "warning"` context-proven avoid hits (skipping `" / "` multi-option entries and protected spans, with full rollback on error). Worker-side `_auto_fix_avoid()` will auto-fix `enforce == "error"` hits (the only ones `packet["term_rules"]` enforces as errors) to prevent unnecessary inline retries. **Is `error + warning` on host acceptable, or do you prefer `error`-only on host too?**
> 2. **Worker `@hold` quarantine (`core/story_workflow.py:1206`):** Right now, finished worker checkpoints with `@hold` slots (and 0 isolated slots) are stranded outside `isolation.json` (ghost holds). Moving them into `_quarantine()` (matching direct-reply `@hold` at line 1228) lets Option 6 (`retry-isolated`) retry them cleanly. **Confirm this behavior change.**
> 3. **Auto-converge on Option 2 (`collect`):** Proposed plan runs `recover_isolations_stage0()` automatically during `collect()` (and before `retry_isolated()` dispatches any LLM job). It only touches open `isolation.json` cases whose `source_sha` matches and whose recovered reply passes full `review()` + `story_qc`. **Confirm automatic Stage-0 install during `collect()` (vs. Option 6 only).**
> 4. **External `work_dir` (`D:\Reference\Misora-Reference`):** We will **not** silently move your `misora_config.json` `work_dir`; we will emit an explicit non-blocking warning in the launcher banner and before `agent`/`hybrid` prompt handoff.
> 5. **Per-slot mask ownership stays strict (explicit non-goal):** Cross-slot mask migration (like `b25/1811003@188–189`) will **not** be relaxed in this plan, because `Assignment.finish()` validates per-line ledgers and changing that would require an `ADAPTER` v3 bump and weaken replay integrity. Stage-0 + preserved lines already minimize retry cost to just the 1–2 affected slots.

---

## Proposed Changes

### Phase 1 — Glossary v4 Core: `%3D` Structural Guard, `auto_fix_avoid_en()` with Rollback, and `fix_name()` Parity

- **`core/glossary_v4/masking.py`:**
  - Keep `_PROTECTED_SPAN_RE_V1` and `PROTECTED_SPAN_RE` unchanged for replay compatibility.
  - Add `_STRUCTURAL_PROTECTED_RE_V1` and `STRUCTURAL_PROTECTED_RE` (protect `%3D` inside markup tags `[size...]`, `[url...]`, `[color...]`, `<color...>`; omit standalone `|%3D`).
  - Add `auto_fixes: List[Dict[str, Any]]` and `advisories: List[str]` fields (default empty) to `IntegrityReport`.
  - Add `_auto_fix_avoid_restored()` inside `verify_and_restore()` right before the avoid audit loop: context-proven `audit_ids`, `enforce in ("error", "warning")`, single `en` (skip `" / "`), outside protected spans, longest non-overlapping right-to-left, with automatic rollback to `pre_autofix` if post-fix verification fails.
- **`core/glossary_v4/worker.py`:**
  - Use `_ADAPTER_STRUCTURAL_RE` in `_protected_spans_match()` inside `Assignment.finish()`.
  - Return `auto_fixes` and `advisories` alongside `flags` in `Assignment.finish()`.
  - Align `Assignment.fix_name()` with Mimi `05457398` (skip `enforce == "advisory"`; allow `avatar_name` `enforce == "error"` replacement across `aliases_jp` and punctuation variants when non-competing).

---

### Phase 2 — Standalone Worker Auto-Fix (`core/story_worker.py`) & Prompt Slimming (`core/story_dispatch.py`)

> `core/story_worker.py` remains 100% stdlib-only (**zero `core.*` imports**).

- **`core/story_worker.py`:**
  - Remove standalone `|%3D` from `TOKEN` (line 20).
  - Add `_LATIN_MIDDOT_RE` (`M・A・O` → `M·A·O`) to `auto_fix()`.
  - Add `_auto_fix_brackets(src, value)` (safe 1-to-1 `[...]` → `【...】` recovery when `src` uses `【...】`) and `_auto_fix_avoid(packet, line, value)` (unambiguous `enforce == "error"` avoid replacement outside `TOKEN` spans, with rollback), invoked in `_preview()` and `_audit_line()`.
  - Propagate optional `auto_fixes` and `advisories` metadata cleanly without breaking existing `audit()` callers.
- **`core/story_dispatch.py`:**
  - Slim redundant mechanical rules in `PROMPT` / `BATCH_RULE` now guaranteed by script auto-fix (preserving `PERSONA`, `third_person_name`, `【...】`, and `[[G_...]]` rules).

---

### Phase 3 — Stage-0 Zero-Token Recovery, Ghost-Hold Fix & Auto-Convergence

- **`core/story_dispatch.py`:**
  - Add optional backward-compatible `isolated_candidates: dict[str, str]` to `isolation.json` (`_read_isolation_ledger`, `record_isolation`, `resolve_isolation`).
  - Implement `recover_isolations_stage0(lib, ids=None, *, dry_run=False)`: re-validates open cases using `preserved_lines` + `isolated_candidates` (with fallback to original run's reply/checkpoint for legacy cases) through current `lib.review()`, installs clean recoveries directly at 0 LLM tokens, updates partial progress, and resolves `isolation.json`.
  - Wire `recover_isolations_stage0()` into both `retry_isolated()` (before creating any LLM retry run) and `collect()` (auto-convergence).
- **`core/story_workflow.py`:**
  - Persist `isolated_candidates` in `_quarantine()`.
  - Fix Ghost-Hold Bug 1 (`scan`, lines 462–466): detect `finished and held` → `status = "held"` (no longer hidden as `"queued"`).
  - Fix Ghost-Hold Bug 2 (`_apply_prepared`, lines 1206–1209): quarantine finished worker `@hold` episodes into `isolation.json` so Option 6 (`retry-isolated`) can retry them.
  - Write `advisories` and `auto_fixes` into `<sid>.review.json` alongside `flags`.

---

### Phase 4 — Launcher Status Honesty, Unapplied Drift Banner & Workspace Warning

- **`core/story_config.py`:**
  - Add `is_path_within(child: Path, parent: Path) -> bool` (cross-drive safe).
- **`core/story_launcher.py`:**
  - Show explicit `Held` and `Receipt alerts` counts in banner summary when non-zero (distinct from `Isolated`).
  - Add explicit **Unapplied / Ready to install** drift line whenever `totals["ready"] > 0` or `inbox_zips > 0`.
  - Emit non-blocking warning in banner + `handoff()` when `work_dir` resolves outside `_REPO_ROOT` (`agent`/`hybrid` mode).

---

## Verification Plan

### Automated Tests
- Add focused headless unit tests in `tests/test_glossary_v4_core.py`, `tests/test_story_cli_resilience_and_ui.py`, and `tests/test_story_workflow_headless_contract.py` covering all 6 lessons (avoid auto-fix + rollback + protected span preservation, `fix_name` advisory/alias parity, `%3D` prose vs tag protection + `ADAPTER_V1`/`ADAPTER` replay invariance, `M・A・O` middot normalization, `isolated_candidates` + Stage-0 zero-token recovery + `collect()` auto-convergence, ghost-hold regression, and `is_path_within` + out-of-workspace warning).
- Run:
  ```powershell
  py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1
  py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2
  ```
- Regenerate & verify symbol index after source changes:
  ```powershell
  py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
  py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
  ```

### Manual Verification
- Launch `story.bat` with live `misora_config.json` (`work_dir = D:\Reference\Misora-Reference`) and confirm:
  1. Out-of-workspace `work_dir` warning displays in the banner and on prompt handoff.
  2. Unapplied `Ready` episodes display the drift notice.
  3. Collecting or retrying an open Stage-0-recoverable isolation resolves it at 0 LLM tokens.
