# Mimi Architecture Recovery — Phase 0 Baseline & T0 Architecture Gap Report

- **Timestamp:** `2026-12-13 22:40 WIB` (`2026-12-13 15:40 UTC`)
- **Role / Author:** Gemini — Architecture and Coordination Lead
- **Mode:** Phase 0 (Baseline) & T0 (Mission / ADR Change-Control Proposal) — Strictly Read-Only on Production Repositories
- **Status:** Draft Proposal Awaiting Phase 1 Evidence (T1 Antigravity Pro + T2 Codex Plus) and Maintainer Approval

---

## 1. Phase 0 — Verified Repository Baseline

All branch heads, issues, and open PRs below were verified directly against live GitHub state on `2026-12-13 15:40 UTC`.

| Repository | Default Branch | Verified Exact HEAD SHA | Relevant Open Issues / PRs | Role in Recovery |
| :--- | :--- | :--- | :--- | :--- |
| `ImaterialC/Leave-it-to-Mimi` | `main` | `7393a2f8099c5e0ff36628ba15a94ae41280c68f` | Open Issue `#11` (Stage 4); 0 open PRs | Mimi Engine (Stage 1–3 + Stage 4A merged; Stage 4B **DEFERRED** pending Phase 1 audits) |
| `ImaterialC/PriconneRe-TL` | `master` | `5ec159e2c37ce1f2b887054f58f98de4b5bff32b` | Open Issue `#42`; Open PRs `#61` (Atlas Delta), `#59` (Draft Offline XUAT Benchmark) | Canonical active translation repository (`src/BepInEx/Translation/en/Text/`). **NO EDITS** |
| `ImaterialC/Kyouka-Asset-Explorer-Beta` | `main` | `8f4fdce8da260341c0b401a6a17a7ca6e6bf257c` | N/A (read-only upstream producer) | Local `master.db` holder and future `master_cdb_derived.db` producer |
| `ImaterialC/Kyouka-Reference` | `main` | `1b03764dc4e627815b126e78b27dc33af7fa74ef` (prior to this report) | Private reference & report archive | Hosts `sample/master.db` (note: `-wal` and `-shm` sidecars exist in `sample/`) and `Mimi/` artifacts |

### Verified Implementation Boundaries on `Leave-it-to-Mimi` (`7393a2f8`)
- **Merged & Preserved Foundations:**
  - Migrations `0001_init.sql` through `0005_stage4_workflow_compiler.sql` (`LATEST_SCHEMA_VERSION = "0005"`). Never rewrite merged migrations; future schema needs must be strictly additive (`0006+`).
  - Read-only Master DB guard (`masterio/readonly.py`), schema probe (`masterio/schema_probe.py`), `derived_v1` relational extractor + Delta engine (`extract/`, `delta/engine.py`), `entry_id` parity with Kyouka.
  - Stage 3 XUAT codec (`xuat/codec.py`), 4-form whitespace lookup (`xuat/lookup_forms.py`), Unity/NGUI tag & placeholder validator (`xuat/tags.py`), `.NET` Unicode regex engine (`xuat/regex_rules.py`), `PriconneRe-TL` indexer/seeder (`xuat/indexer.py`), and 4-class global collision gate (`xuat/collision.py`).
  - Stage 4A 7-Gate validator (`workflow/validator.py`), glossary/routing matcher (`workflow/glossary_matcher.py`), batch builder (`workflow/batch_builder.py`), tiered review/approval/archive (`workflow/review.py`), Win32 clipboard helper (`workflow/clipboard_win.py`), and CLI JSON envelope v1 (`cli.py`).
- **Confirmed Absent / Deferred (Not Implemented on `main`):**
  - `master_v1` adapter for Global-metadata `master.db` and `master.db` <-> `master_cdb_derived.db` identity crosswalk.
  - Read-only `mimi tl audit` (`xuat/auditor.py`), `mimi override`, and `mimi compile` (`xuat/compiler.py`).
  - Folder-level documentation generators with human-note preservation zones and structured HTML-ready provenance/catalog ledger exports.
  - Safe, reversible migration tooling operating directly on `PriconneRe-TL` without creating duplicate active translations.

### Live `PriconneRe-TL` Observations (`master` @ `5ec159e2`)
- `src/BepInEx/Translation/en/Text/` contains 20+ domain directories (`Character/`, `Home Screen/`, `Story/`, `GuildHouse/`, `Item/`, `Mission/`, `Enemy/`, `Event/`, `Ex Equip/`, `Caravan/`, `DawnLabyrinth/`, `Dimension/`, `PrincessKnight/`, `MiniGames/`, `Adventure/`, `Album/`, `Abyss Battle/`, `Beginner/`, `Settings/`, `System/`) alongside ~60 root-level `.txt` files, special files (`_01.font.txt`, `_01.resizer.txt`, `_02.resizer.txt`), and stray backups (`Chapter4UI.txt.bak2`, `Quest.txt.bak2`).
- `Character/` mixes shared reference files (`1_Names.txt` through `6_Characters Detail.txt`, `_01Intro.resizer.txt`) with 230+ per-character `.txt` files showing organic legacy naming inconsistencies (e.g., `AkinoS.txt`, `kyaruS.txt`, `KurumiX .txt` with trailing space, `VioltetI.txt` typo, duo/trio files like `AnneGrea.txt` and `MisogiMimiKyouka.txt`).
- `Home Screen/` similarly mixes shared/unmerged files (`1.txt`, `2_Birthday_1.txt`, `2_Birthday_2unedit.txt`, `2_Birthday_2uneditIndex.txt`, `3_Location.txt`) with 150+ `_HS.txt` / `_hs.txt` files (`Aglalia_HS.txt`, `Arachne.txt`, `ChristinaW_hs.txt`, `MMK_HS.txt`).
- **Verified Fact:** Because XUAT loads all active `.txt` and `.zip` files under `Text/` into a global dictionary, no file moves or deletions may occur before T2 completes its full census and runtime risk analysis.

---

## 2. Authoritative Data Boundaries

To prevent authority confusion between source data, community translations, Git history, and Mimi bookkeeping, the recovery architecture defines seven distinct authorities:

| Domain | Authoritative Source | Mutability & Ownership Rules |
| :--- | :--- | :--- |
| **1. Stable Source Identity** | Database `(source_table, ordered_pk_record_key, field_path)` + deterministic crosswalk (`master.db` <-> `master_cdb_derived.db`) | Never derived from localized character names (`Kyaru` vs `Karyl`), filenames, or display aliases. |
| **2. Original JP Source Text** | Read-only Game DB snapshots (`master.db` initially; `master_cdb_derived.db` after crosswalk handoff) | Strictly read-only. Mimi never patches or mutates source DBs. |
| **3. Active Runtime Translations** | `ImaterialC/PriconneRe-TL` (`src/BepInEx/Translation/en/Text/...`) | Single canonical active translation corpus. Never publish competing parallel active copies; after an approved migration, old and new paths must never both remain active. |
| **4. Localization & Terminology Policy** | Curated Mimi policy configs (`glossary.json`, `aliases.json`, category policies) | Preserves community-preferred terminology (e.g., `Kyaru` over official Global `Karyl`), character voice, and verified category rules. |
| **5. Commit / Edit History** | Git history on `PriconneRe-TL` | Authoritative for committed edits and timestamps (`last_edit_commit`), **NOT** proof of original legacy translator attribution (legacy lines without commit provenance remain `original_author = unknown`). |
| **6. Mimi Task & Editorial State** | Local SQLite State DB (`workspace/state/mimi_state.sqlite3`) | Tracks snapshots, identity crosswalks, audit findings, task staging, validation verdicts, review events, and editorial decisions. |
| **7. Orientation Docs & HTML Catalog Ledger** | Folder-level Markdown notes (with preserved human zones) + structured JSON catalog/ledger exports | Markdown orients AI/human contributors; JSON ledger enables future external HTML dashboards (text + texture unified schema). HTML rendering itself is out of scope for Mimi. |

---

## 3. T0 Architectural Audit — `RFC-0001` & `ADR-0001`–`ADR-0010` Disposition Table

No past ADRs are rewritten in place; every `AMEND` or `DEPRECATE` item will be formally enacted only via versioned superseding ADRs (`ADR-0011+`) after Phase 1 audits and Maintainer GO.

| Record | Current Decision Summary | Recovery Disposition | Gap / Conflict Against Maintainer Mission |
| :--- | :--- | :--- | :--- |
| **RFC-0001** | Positions Mimi as a "localization build system" compiling separate staging `.txt` packs (`Character/<slug>/...`, `Shared/<domain>.txt`) from `derived_v1`, with `master_v1` deferred indefinitely and fixed hardcoded UI budgets. | **AMEND** (via Recovery Addendum) | Must re-center Mimi as a **Translation Repository Steward, Workspace Manager & Documentation System** operating directly on canonical `PriconneRe-TL` (e.g., metadata-driven `Datamine/<Category>/<Name>_<ID>.txt` once verified), bootstrapping via `master.db` Global metadata before `master_cdb_derived.db` handoff, adding folder-level orientation docs and HTML-ready catalog exports, and removing unverified universal UI limits. |
| **ADR-0001** | Single local SQLite State DB (`WAL`, `?mode=rw`, fail-closed quarantine, Exit `8` contention). | **KEEP** | Fully aligned. State DB remains local SSOT for inventory, crosswalks, provenance, and editorial tracking (additive migrations `0006+` only if Phase 1 proves schema gaps). |
| **ADR-0002** | Vendor thin adapted upstream slices with `VENDOR.md` provenance; zero runtime cross-repo imports. | **KEEP** | Fully aligned. Standalone Python 3.12 operation remains essential. |
| **ADR-0003** | Stable `entry_id` from `(source_table, record_key, field_path)`, immutable `source_version_id`, `raw_text`/`key_text` split, `context_sha256`. | **AMEND** (Superseding ADR post-T1) | Core principle (DB-key identity independent of names/filenames) is **KEEP**, but `ADR-0003` assumes `derived_v1` PKs only. Must be extended via a deterministic **cross-database identity crosswalk** proven by T1 (`master.db` <-> `master_cdb_derived.db`) so identities and provenance survive handoff without assuming identical schemas/PKs. |
| **ADR-0004** | Implement `derived_v1` (`master_cdb_derived.db`) first; defer `master_v1` (`master.db`). | **DEPRECATE / SUPERSEDE** (by new ADR post-T1) | Directly conflicts with the maintainer's priority: the initial release must leverage Global-server metadata in `master.db` to accelerate mapping/classification, then hand off cleanly to `master_cdb_derived.db`. Existing `derived_v1` code is **preserved** (not deleted), while `master_v1` + crosswalk moves to front-of-line after T1 proves feasibility. |
| **ADR-0005** | Model `COMPILED` as a derived SQL view (`v_compiled`) without mutating `APPROVED`. | **AMEND** (post-T2 / T4) | Principle of keeping editorial approval separate from deployment/sync state is **KEEP**. However, in a canonical-repo steward model (`Prepare -> Work -> PR Audit -> Merge -> Reconcile`), `v_compiled` alone cannot capture legacy/migrated/reconciled status in `PriconneRe-TL` `master`; reconciliation status and catalog export semantics need an additive extension. |
| **ADR-0006** | `PriconneRe-TL` seeding requires full 7-Gate validation -> `REVIEWED` -> human `--clean-only` promotion; anomalies -> `FLAGGED`. | **AMEND** (post-T2 / T3) | Conflicts with legacy stewardship rule: existing community translations must be inventoried and audited **before** replacement, and **language-quality status must be separated from migration/inventory status**. Legacy entries must not be flagged erroneous or auto-replaced merely for missing metadata, stylistic differences, or guessed UI budgets. Human approval authority remains **KEEP**. |
| **ADR-0007** | Reader-faithful XUAT codec (`utf-8-sig`, `\uXXXX`, `%3D`, `//` hard block, literal-only output banning `r:`/`sr:`). | **AMEND** (Verify in T2) | Reader parity and round-trip safety are **KEEP**. However, T2 must verify how existing `PriconneRe-TL` `r:`/`sr:` skill/mechanic rules and special directives behave at runtime so stewardship does not silently break or discard valid community regex rules during migration or reconciliation. |
| **ADR-0008** | Four-class global XUAT collision gate (`B -> C -> D -> A`), loader-faithful `.txt`/`.zip` discovery, zero `--force`. | **AMEND** (post-T2) | Global collision modeling (Classes B/C/D, 4-form whitespace union, zero `--force`) is **KEEP** and essential for safe migration. Must be amended for **canonical-repo reconciliation & atomic migration** (preventing duplicate active old+new files in `PriconneRe-TL` rather than assuming Mimi writes to an isolated `Shared/` overlay alongside an untouched legacy tree). |
| **ADR-0009** | Zero-budget AI batching (30–80 entries / 12k chars), 7-Gate validator (incl. Gate 6 hardcoded `120`/`180`/`300` budgets), surgical micro-repair, tiered QA. | **AMEND** (post-T3) | Zero-budget external-agent workflow and deterministic validation are **KEEP**, but: (a) universal/guessed Gate 6 UI char budgets and linebreak rules must be **DEFERRED/RELAXED** to evidence-backed category policies (`unknown/not-tested` allowed); (b) workspace staging must expand to support folder-level Markdown context + Codex/Antigravity/Web/Human workflows with preserved human notes. |
| **ADR-0010** | Python 3.12 stdlib-only core & CI hygiene gates (zero binaries, `>1 MiB` files, or raw JP literals in public Mimi repo). | **KEEP** | Fully aligned and non-negotiable for public `Leave-it-to-Mimi` CI and copyright safety. |
| **Issue #11 (Stage 4B)** | Implement `tl audit`, `override`, `compile` (`Character/<slug>/...`), and `RUNBOOK.md` directly on old roadmap. | **DEFER / RE-SCOPE** | Explicitly deferred per recovery instructions. Do not build Stage 4B compiler assumptions on top of unverified `derived_v1`-only routing or un-audited `PriconneRe-TL` legacy files. Re-scope transparently after Phase 1–3 complete. |

---

## 4. Revised Milestone Proposal (Replacing Unchecked Stage 4B Execution)

| Phase / Track | Scope | Owner(s) | Entry / Exit Gate |
| :--- | :--- | :--- | :--- |
| **Phase 0 / T0** | Pin baseline HEADs, audit `RFC-0001` + `ADR-0001`–`0010`, publish Architecture Gap Report & Decision Register. | Gemini Lead | **Complete in this deliverable** (awaiting Phase 1 evidence before ADR ratification). |
| **Phase 1 / T1 + T2** *(Parallel, Read-Only)* | **T1:** Global Metadata Census & Identity Crosswalk feasibility (`master.db` vs `master_cdb_derived.db`).<br>**T2:** Legacy Translation Census & XUAT Migration Risk Report (`PriconneRe-TL` + Mimi XUAT runtime). | **T1:** Antigravity Pro<br>**T2:** Codex Plus *(Equal Authority)* | Both reports delivered to `Kyouka-Reference/Mimi/reports/` with quantitative coverage, zero edits to production repos, zero copyrighted dialogue leaks. |
| **Phase 2 — Cross-Checks & Synthesis** | Peer cross-review (Codex audits T1 crosswalk; Antigravity audits T2 migration risks) -> ChatGPT independent adversarial review -> Gemini Lead consolidated Architecture Recovery Report & superseding ADR drafts. | Antigravity, Codex, ChatGPT, Gemini Lead | Conflicts resolved with evidence or escalated to Maintainer Decision Register. |
| **Phase 3 / T3** | Evidence-backed Category Formatting & Validation Policy (`Skill`, `Homescreen`, `Bond`, `UI`, etc.), Quality vs. Migration status model, and Provenance & HTML Catalog contract. | Gemini Lead + ChatGPT Independent QA | Every rule cites T1/T2 or in-game evidence; no guessed UI limits; Maintainer approval of Decision Register. |
| **Phase 4 / T4** | `Prepare -> Agent Work -> PR Audit -> Merge -> Reconcile` workspace & CLI design, `master-v1` adapter + crosswalk, folder-level docs with human-note preservation, HTML-ready ledger export. | Antigravity Pro & Codex Plus *(Equal Co-Implementers, isolated branches/worktrees)* | Maintainer **GO** on Decision Register required before any production coding or PRs. |
| **Phase 5 / T5** | Safe, reversible pilot migration on a small representative slice (direct key, shared key, regex skill, linebreak-sensitive dialogue, unmappable legacy entry) via Draft PR + before/after runtime parity & rollback proof. | Codex Plus + Antigravity Pro + Gemini Lead | Explicit Maintainer **GO** required before any production merge into `PriconneRe-TL` or `Leave-it-to-Mimi`. |
