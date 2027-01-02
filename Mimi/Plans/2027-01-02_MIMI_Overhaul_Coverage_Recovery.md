# Mimi Coverage & Conflict-Recovery Implementation Plan (Rev 2 — Sharpened)

- **Date:** 2027-01-02
- **Target Repo & Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `1f41785aa899c8acadca72926ec5aa97fd32085b`
- **Supersedes:** Rev 1 (`ImaterialC/A@c778359293f036e1674284d348e2df5788971549`)
- **Authoritative Related Contracts:**
  - `PriconneBossDescFixup` Rev 4 Contract (`ImaterialC/A@8c77a117`): literal-only `0_MasterDB/Enemies.txt`, native `UILabel.set_text` 1:1 MasterDB matching
  - Boss Detail `Assembly-CSharp.dll` Boundary (`ImaterialC/A@022023e0`): `getBossSkillDescription(int _skillId, string _displaySkillNumber, out int _dispOrder)`

---

## 1. Problem Statement & Verified Live Baseline (Snapshot `10072000`)

Real in-game inspection and read-only DB queries on `D:\Leave-it-to-Mimi\data\mimi.db` confirmed that already-translated (`REVIEWED`, `ACTIVE`) entries are silently disappearing from `0_MasterDB/Enemies.txt` and other managed outputs because of four concrete defects in Mimi's isolation, export-slot, and recovery pipeline:

| Reason (`isolation_ledger`, `state='OPEN'`, `retry_count=0`) | Open Rows | Unique Root Scope |
|---|---:|---|
| `CONFLICT_UNRESOLVABLE` | `10,757` | **92 groups** (`87` literal, `4` `caravan_buddy` `template_regex`, `1` Glossary v4 reserved name `ラビリスタ（ニューイヤー）` with 5 agreeing + 4 untranslated). Provenance: `9,675` `worker_agent`, `1,078` `worker_github`, `4` untranslated, **`0` human / `0` APPROVED**. |
| `ASSIGNMENT_HOLD` | `40` | 40 held entries awaiting empirical triage (stale host rule vs genuine defect). |
| `INVALID_ENEMY_SLOT` | `6` | Enemy skill templates with slot `> 4` and/or `{disp_order=N}` prefix (`{disp_order=2|4|5}【スキル{0}】`). |
| **Total** | **`10,803`** | All 4 owner-reported monster regressions live inside these cases. |

### Four Owner-Reported Monster Regressions (Must All Pass End-to-End)
1. **Ominous Star Mesarthim Skill 5** (`unit_id=300303`, `skill_id=3003036`, `main_skill_5`): `【スキル５】\n・前から敵１体に魔法ダメージ` — omitted by **both** pre-expansion `CONFLICT_UNRESOLVABLE` (shared `{0}` template with Basilisk Skill 3) **and** `_ENEMY_SLOT_INDEX_RE` `[1-4]` cap in `src/mimi/xuat/exporter.py:64`.
2. **Sagittarius Description** (`unit_enemy_data.comment` `301804` vs `enemy_comment_override.comment` `410111001`): `【物理】星穹の神殿を守護する射手座の魔星獣。...` — omitted by `CONFLICT_UNRESOLVABLE` between two `worker_*` wordings (*"Temple of the Starry Vault"* vs *"Celestial Temple"*).
3. **Physical Skill 2** (`【スキル２】\n・前から敵１体に物理ダメージ`, 9 shared rows): omitted by `CONFLICT_UNRESOLVABLE` caused solely by a trailing period difference (`.` vs no `.`).
4. **Magic Skill 3** (`【スキル３】\n・前から敵１体に魔法ダメージ`, Basilisk ×3): omitted inside the same pre-expansion conflict group as Mesarthim Skill 5.

---

## 2. Explicitly Pruned Scope Creep & False Alarms (Do NOT Implement)

Rev 1 (`c778359`) mixed genuine root-cause fixes with unnecessary overhaul layers. The following items are **explicitly excluded** from this work:

1. **Do NOT enable `11,186` `skill_action_regex` rows:** `include_skill_action_regex=False` is intentional because `PriconneTLFixup.dll` joins actions into whole popups already covered by `data/skill_effects/state.json` (`clauses_v2`).
2. **Do NOT build a new `REMOVED` cleanup/retirement subsystem:** `REMOVED = 0` on a single-snapshot fresh DB is normal. Full-tree `export --apply` already regenerates `0_MasterDB/` from active rows and prunes orphan files (`compute_managed_orphans`), and `retry_isolated.py` already closes cases whose source changed or became inactive (`source_changed_or_inactive`).
3. **Do NOT run a repo-wide English-only copy-edit sweep:** Mimi's codebase/UI is already English. Keep all newly written/edited code, messages, and docs in English without touching unrelated files.
4. **Do NOT add `.zip` + PowerShell `.NET` `simulator.py` scans to `auto_sync()`:** `src/mimi/repair/corpus.py` already handles offline full-corpus + ZIP + `.NET` audits; keep `auto_sync()` fast.
5. **Do NOT add a manual approval queue:** Zero human conflict-review queues for unprotected machine-vs-machine conflicts; preserve existing `APPROVED` / `human` / `mimi_repair` protections strictly.

---

## 3. Focused 4-Pillar Implementation Scope

### Pillar 1 — Future-Proof Modular Enemy Skill Expansion & `{disp_order=N}` (`relations.py`, `ownership.py`, `exporter.py`, `boss_desc.py`, `boss_coverage.py`)
- **Support all enemy skill slots (`main_skill_1..10`, `sp_skill_1..10`, etc.):**
  - Remove the hard `[1-4]` cap in `src/mimi/xuat/exporter.py` (`_ENEMY_SLOT_INDEX_RE`) so slots `1..10` (and any future positive slot index present in `unit_skill_data`) expand cleanly into fullwidth JP (`１`..`１０` or client-exact format — verify `10` formatting against game/DB!) and ASCII EN (`1`..`10`).
  - Audit `src/mimi/extract/relations.py` (`_ingest_unit_skill_table`) and `src/mimi/xuat/ownership.py` (`_collect_enemy_skill_slots`, `_determine_key_destination`) so:
    - All enemy unit IDs and enemy skill slot columns in `master_cdb_derived.db` are linked reliably.
    - A single unlinked/orphan sibling `skill_data` row never acts as a "poison pill" that wipes out `_collect_enemy_skill_slots()` or misroutes a shared `【スキル{0}】` template out of `0_MasterDB/Enemies.txt` into `Skills_Shared.txt`.
- **Empirical `{disp_order=N}` verification & handling (the 6 `INVALID_ENEMY_SLOT` cases):**
  - Inspect all 6 open `INVALID_ENEMY_SLOT` entries in `data/mimi.db` and `master_cdb_derived.db`, and verify against `PriconneBossDescFixup` / `Assembly-CSharp.dll` (`getBossSkillDescription(..., out int _dispOrder)`) whether the client strips `{disp_order=N}` before passing the text to `noColorStringToLineStringList` / XUAT or retains it.
  - Handle `{disp_order=N}【スキル{0}】` strictly according to verified client behavior (never guess) so future bosses with `disp_order` metadata expand cleanly with zero raw `{0}` leaks and zero `r:`/`sr:` rules in `0_MasterDB/Enemies.txt`.

### Pillar 2 — Close the `retry_isolated.py` Premature-Resolve Loop (`retry_isolated.py`, `isolation.py`, `auto_flow.py`)
- **Root bug verified at `src/mimi/ops/retry_isolated.py:83` (`_ordinary()`):**
  - Currently, any row with `tl_status in ("REVIEWED", "APPROVED")` that passes single-row `_valid()` is immediately closed as `independently_resolved` — even when the isolation reason is a **group/export defect** (`CONFLICT_UNRESOLVABLE`, `INVALID_ENEMY_SLOT`, `ENEMY_LITERAL_COLLISION`, `CODEC_ROUNDTRIP_FAIL`).
  - Running Stage-0 / Option 5 therefore marks export conflicts `RESOLVED` without resolving them, only for the next `export` to re-isolate the exact same rows.
- **Required contract:**
  - Group/export-level isolations may be marked `RESOLVED` **only** when the actual group/export cause is gone (single clean canonical value across compatible members, valid slot expansion, no collision, or source retired/changed).
  - Preserve stagnation protection: never loop infinitely on an unchanged failure; re-evaluate automatically when source, glossary, slot mapping, validator/normalizer, or sibling translation changes.

### Pillar 3 — Zero-Token Deterministic Reconciliation + 1-Per-Group Worker Resolution & Duplicate Prevention (`ownership.py`, `retry_isolated.py`, `boss_desc.py`, `splitter.py`, `importer.py`, `auto_flow.py`, `materialize.py`)
- **A. Deterministic 0-token reconciliation first (must clear the majority of the 92 groups with 0 AI tokens):**
  1. **Formatting & safe punctuation canonicalization:** Unify benign formatting drift before declaring a conflict — specifically boss/enemy skill bullet trailing periods (e.g., `► Deals physical damage to the frontmost enemy.` vs without `.`), whitespace/newline formatting (`format_boss_description_en()`), and deterministic Glossary v4 / `auto_fix_v4_avoid_en` / `normalize_latin_middot_en` forms.
  2. **Glossary v4 reserved names:** Ensure canonical Glossary v4 values (e.g., `ラビリスタ（ニューイヤー）` with 5 agreeing rows + 4 untranslated rows) resolve and populate missing siblings cleanly at 0 tokens without deadlocking on `CONFLICT_UNRESOLVABLE`.
  3. **Shared-key sibling convergence & duplicate-dispatch prevention:**
     - During convergence (`_converge_zero_token_unlocked`) and `splitter.py` planning, ensure that when a shared effective key already has a single clean `REVIEWED`/`APPROVED` translation, untranslated compatible siblings are synced at 0 tokens instead of being dispatched separately to produce conflicting wordings.
     - Audit how 46 of the 87 literal conflict groups diverged even within a single worker channel (e.g., cross-wave or cross-category splits sharing an effective key) and close the root gap in `splitter.py` / `materialize.py` / `importer.py` so future content updates do not re-create duplicate conflicts.
  4. **`caravan_buddy` `template_regex` (4 groups):** Inspect empirically in `data/mimi.db`; normalize mechanically if formatting-only, otherwise route through the same 1-per-group reconciliation path below.
- **B. 1-per-group AI reconciliation for genuinely divergent unprotected groups (e.g., Sagittarius):**
  - For any remaining group where multiple semantically distinct `worker_*` wordings compete (and zero `APPROVED`/`human`/`mimi_repair` rows would be overridden), dispatch **1 consolidated reconciliation item per group** through the existing Option 5 (`retry-isolated`) worker lane, supplying the JP source, competing English candidates (clearly marked untrusted), and affected contexts.
  - **Critical monotonic-guard interaction (`src/mimi/workpack/importer.py`):** Normal `importer.py` fan-out treats existing current-source `REVIEWED` `worker_*` rows (rank `<= 4`) as protected against overwrite. For an **explicitly authorized conflict-reconciliation retry** targeting a `CONFLICT_UNRESOLVABLE` group, allow the validated winner to atomically supersede the competing rank-4 `worker_*` rows in that group (while keeping rank-0 `APPROVED`/`human`/`mimi_repair` strictly immutable) and resolve all open conflict cases for that group.
  - Record clear provenance/history (`translation_history` + `origin_ref`) so existing `undo` and audit trails remain intact.

### Pillar 4 — Triage 40 `ASSIGNMENT_HOLD` Cases & Honest Export Visibility (`retry_isolated.py`, `auto_flow.py`, `boss_coverage.py`)
- Empirically inspect the 40 open `ASSIGNMENT_HOLD` rows in `data/mimi.db`:
  - Recover any that are now valid under current host rules via Stage-0 (`0` tokens).
  - Route any genuinely defective holds cleanly via Option 5 (`retry-isolated`) without stalling unrelated work.
- Keep launcher/CLI reporting honest and lightweight:
  - Distinguish **translated in DB** vs **actually exported vs open isolations** (never imply 100% export coverage while open `isolation_ledger` rows or omitted keys remain).
  - Ensure `mimi audit-boss-coverage` flags any unexpanded `{0}`, unmapped enemy slot, or omitted enemy comment/skill loudly.

---

## 4. Open Technical Questions for Smart Agent to Verify Against Live Data

Smart Agent is explicitly encouraged to verify empirically against read-only `D:\Leave-it-to-Mimi\data\mimi.db` and `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, and push back or simplify wherever the data reveals a cleaner design:

1. **Exact `{disp_order=N}` runtime key:** Does `Elements.PartsDialogMonsterDetail.getBossSkillDescription` strip `{disp_order=N}` before passing lines to `noColorStringToLineStringList` / XUAT (and how does `PriconneBossDescFixup` Rev 4 capture it)? Verify before deciding whether `Enemies.txt` keys should omit `{disp_order=N}` or preserve it.
2. **Pre-expansion vs canonical-template unification for `【スキル{0}】`:** Should shared `【スキル{0}】` templates be unified to 1 canonical template translation (so Basilisk Skill 3 and Mesarthim Skill 5 share consistent wording AND never conflict even if two bosses share the same slot), or are there legitimate cases where two skills sharing identical `【スキル{0}】` JP text actually require different English per slot?
3. **Exact breakdown of the 92 conflict groups & 40 `ASSIGNMENT_HOLD` rows:** Report how many of the 92 groups resolve at 0 tokens (punctuation/formatting, Glossary v4, single clean donor) vs how many genuinely need 1-per-group AI reconciliation, and what causes the 40 holds.
4. **Cleanest mechanism for authorized rank-4 superseding in `importer.py`:** Decide the cleanest, fail-closed way for a `CONFLICT_UNRESOLVABLE` retry pack to supersede competing `REVIEWED` `worker_*` rows without weakening the general monotonic guard for normal dispatches or ever touching `APPROVED`/`human`/`mimi_repair`.

---

## 5. Hard Invariants & Safety Constraints

- Python 3.12 stdlib-only runtime; `SCHEMA_VERSION = "2"` preserved; `src/mimi/ops/protocol.py` retains **zero `mimi.*` imports**.
- `0_MasterDB/Enemies.txt` stays **100% literal-only** (zero `r:`/`sr:` rules, zero raw `{0}` leaks).
- Never overwrite or downgrade `APPROVED`, `human`, or `mimi_repair` translations.
- Never mutate live `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, `D:\Leave-it-to-Mimi\data\mimi.db`, `C:\[Gacha]\PriconneRe-TL`, or untracked local files during development/verification (use disposable copies in `tempfile.TemporaryDirectory()`). Never run `rm -rf`, `mktemp`, or `git clean`.
- Keep changes lean and maintain existing `undo` / `archive_runs` compatibility.

---

## 6. Verification & Acceptance Criteria

1. **Disposable Live-DB Dry-Run (using a read-only copy of `data/mimi.db` + `master_cdb_derived.db`):**
   - Zero-token convergence + staged export clears all mechanically resolvable conflict groups, all 6 `INVALID_ENEMY_SLOT` cases (verified against `{disp_order=N}` behavior and slots `1..10`), and any recoverable `ASSIGNMENT_HOLD` rows.
   - All 4 owner monster regressions (Mesarthim Skill 5, Sagittarius, Physical Skill 2, Magic Skill 3) are either immediately emitted in staged `0_MasterDB/Enemies.txt` or queued cleanly as 1-per-group reconciliation items that emit cleanly on simulated reply replay — with zero raw `{0}` leaks.
   - Running convergence + staged export a second time on the same snapshot is 100% idempotent (0 new isolations, 0 loop re-openings, 0 churn).
2. **Quality Gates (Chores Agent pass after Smart Agent coding handoff):**
   - Focused lean regression tests covering slots `1..10`, `{disp_order=N}`, `retry_isolated` non-premature close on export conflicts, 0-token punctuation/Glossary-v4 reconciliation, 1-per-group authorized rank-4 superseding with rank-0 protection, and duplicate-dispatch prevention.
   - `ruff` clean on touched files, full `pytest` green, `git diff --check` clean, zero live DB mutations.
3. **Owner In-Game Check (Post-Apply):**
   - Verify Mesarthim Skill 5, Sagittarius, Physical Skill 2, and Magic Skill 3 directly in Monster Details after applying to `0_MasterDB/`.
