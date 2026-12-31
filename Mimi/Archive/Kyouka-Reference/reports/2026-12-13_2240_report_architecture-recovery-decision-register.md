# Mimi Architecture Recovery — Decision Register (Initial Phase 0 Draft)

- **Timestamp:** `2026-12-13 22:40 WIB` (`2026-12-13 15:40 UTC`)
- **Author:** Gemini — Architecture and Coordination Lead
- **Status:** Open for Phase 1 Evidence Collection (T1 + T2) — **NO Production Changes Authorized**

---

## 1. Epistemic Classification (Phase 0 Baseline)

### Verified Facts (Confirmed Against Live GitHub State)
1. `Leave-it-to-Mimi` `main` is at `7393a2f8099c5e0ff36628ba15a94ae41280c68f` with migrations `0001`–`0005` merged, Stage 4A merged, Issue `#11` open, and 0 open PRs.
2. `PriconneRe-TL` `master` is at `5ec159e2c37ce1f2b887054f58f98de4b5bff32b` with 2 open PRs (`#61`, `#59`) and live translation files under `src/BepInEx/Translation/en/Text/` containing mixed shared/per-unit files, `.resizer.txt`, `.bak2` backups, and inconsistent legacy filenames (e.g., `Character/KurumiX .txt`, `Character/VioltetI.txt`, `Home Screen/2_Birthday_2unedit.txt`).
3. `Kyouka-Reference/sample/` contains `master.db` (52.7 MB) alongside `master.db-wal` and `master.db-shm` sidecar files. Mimi's existing `open_master_readonly()` intentionally rejects DBs with WAL/SHM sidecars (Exit 3).
4. `ADR-0004` currently mandates `derived_v1` before `master_v1`, conflicting with the maintainer's recovery priority to bootstrap from Global metadata in `master.db` before handing off to `master_cdb_derived.db`.
5. `ADR-0006`, `ADR-0008`, and `ADR-0009` were designed around an isolated staging compiler (`workspace/out/`) and universal hardcoded Gate 6 UI char budgets (`120`/`180`/`300`), rather than direct canonical stewardship of `PriconneRe-TL` with evidence-backed category policies and HTML ledger bookkeeping.

### Reasonable Hypotheses (To Be Tested in Phase 1 — Not Yet Proven)
1. **H1 (Crosswalk Feasibility):** `master.db` and `master_cdb_derived.db` share sufficient stable table/PK structure or deterministic join keys to establish a high-coverage identity crosswalk, with a bounded set of schema-specific or unmappable exceptions. *(Assigned to T1 — Antigravity Pro)*
2. **H2 (Mixed Legacy Files):** `PriconneRe-TL/Character/*.txt` and `Home Screen/*.txt` contain mixed categories (e.g., skills, profiles, bond/home lines, regex rules, and non-DB UI lines) that cannot be relocated 1:1 by filename without splitting or leaving unmapped lines safely anchored. *(Assigned to T2 — Codex Plus)*
3. **H3 (Runtime Load-Order Sensitivity):** Moving certain legacy `.txt` / `.zip` files or regex rules in `PriconneRe-TL` could alter XUAT load order, duplicate winner precedence, or `#set`/regex scope behavior even when decoded keys look identical. *(Assigned to T2 — Codex Plus)*

### Unresolved Technical Questions (Explicit Blockers Before Phase 3/4)
1. **Q1:** What exact tables, PKs, and Global-server metadata columns exist in `D:\Kyouka-Reference\sample\master.db` vs `D:\Kyouka-Asset-Explorer-Beta\master.db`, and are those two `master.db` files identical or different versions? *(T1)*
2. **Q2:** What percentage of `master.db` entries map deterministically 1:1 to `master_cdb_derived.db` `entry_id`s, and what exact failure modes cause 1:N or unmapped cases? *(T1)*
3. **Q3:** How can `master.db` be safely inspected read-only when `-wal`/`-shm` sidecars are present without mutating the source file or weakening `open_master_readonly()`'s immutability guarantees? *(T1)*
4. **Q4:** What exact percentage of `PriconneRe-TL` active lines are direct literal matches vs. `r:`/`sr:` regex-covered vs. unmapped/global/UI vs. anomalous/duplicate? *(T2)*
5. **Q5:** Which files in `PriconneRe-TL` (e.g., `_01.font.txt`, `_01.resizer.txt`, `1_Names.txt`, `Home Screen/1.txt`, `.zip` archives) are load-order-sensitive or unsafe to move? *(T2)*

---

## 2. Decisions Requiring Maintainer Approval (Tracked for Phase 2–5 Gate)

No implementation may proceed on these items until Phase 1–2 evidence is complete and the maintainer records an explicit **APPROVE / REJECT / MODIFY** decision:

| ID | Decision Topic | Proposed Default (Pending T1/T2 Evidence) | Blocking Phase | Status |
| :--- | :--- | :--- | :--- | :--- |
| **DR-01** | **Supersede `ADR-0004` (Master DB Bootstrap Order)** | Prioritize `master-v1` adapter (leveraging Global metadata in `master.db`) + deterministic crosswalk for initial release while preserving existing `derived-v1` code for handoff. | Phase 4 (T4) | `PENDING_T1_EVIDENCE` |
| **DR-02** | **Canonical Target Folder Taxonomy (`Datamine/<Category>/<Name>_<ID>.txt`)** | Adopt verified metadata-driven folder structure (e.g., `Datamine/Homescreen/Akino(Summer)_10101010.txt`) using community-preferred terminology (`Kyaru`, not `Karyl`) ONLY for categories proven safe in T1+T2; never break unmapped legacy files. | Phase 3–5 (T3–T5) | `PENDING_T1_T2_EVIDENCE` |
| **DR-03** | **Legacy Quality vs. Migration Status Separation (Amend `ADR-0006`)** | Separate `migration_status` (`MAPPED`, `UNRESOLVED`, `LEGACY_ANCHORED`, `MIGRATED`) from `quality_status` (`UNAUDITED`, `PASS`, `NEEDS_REVIEW`, `MECHANIC_AUDIT_REQUIRED`); never auto-replace legacy lines on style alone. | Phase 3 (T3) | `PENDING_T2_EVIDENCE` |
| **DR-04** | **Evidence-Only Category Policies & Relaxing Guessed Gate 6 Budgets (Amend `ADR-0009`)** | Replace hardcoded global UI char limits (`120`/`180`/`300`) with per-category policies allowing `unknown/not-tested` until verified in-game; isolate Skill mechanical/regex auditing into its own policy tier. | Phase 3 (T3) | `PENDING_T1_T2_EVIDENCE` |
| **DR-05** | **Folder-Level Orientation Docs & Human-Note Preservation** | Generate non-`.txt` folder docs (e.g., `_NOTES.md` / `README.md` with explicit `<!-- mimi:human-notes:start/end -->` preservation zones) so XUAT never parses documentation and regenerators never overwrite manual notes. | Phase 4 (T4) | `PENDING_MAINTAINER_GO` |
| **DR-06** | **HTML-Ready Provenance & Multi-Asset Ledger Schema** | Emit structured JSON ledger (`asset_kind: "text" | "texture"`, `first_seen_at/imported_at`, `authored_by` with explicit `unknown` for legacy lines, `last_edited_at/by` from Git/State DB, `approved_at/by`, `file_path`, `category`) without building HTML inside Mimi. | Phase 3–4 (T3–T4) | `PENDING_MAINTAINER_GO` |
| **DR-07** | **Issue `#11` Re-Scoping & Deferral of Old Stage 4B** | Formally defer old Stage 4B compiler scope in Issue `#11` via a transparent status comment (preserving history) and open/align recovery milestones once Phase 2 synthesis is approved. | Phase 2–4 | `PENDING_MAINTAINER_GO` |
| **DR-08** | **Atomic Migration Scope for Pilot (T5)** | Select a small representative pilot slice (pure direct key, shared key, regex-heavy skill, linebreak-sensitive dialogue, unmappable legacy entry) executed via Draft PR with atomic source removal + destination placement and documented rollback. | Phase 5 (T5) | `PENDING_T1_TO_T4` |
