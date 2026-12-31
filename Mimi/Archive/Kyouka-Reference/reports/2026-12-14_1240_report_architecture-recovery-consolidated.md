# Mimi Architecture Recovery — Consolidated Architecture Recovery Report (Phases 0–5 Synthesis)

- **Timestamp:** `2026-12-14 12:40 WIB` (`2026-12-14 05:40 UTC`)
- **Author:** Gemini — Architecture and Coordination Lead
- **Mode:** Strictly Read-Only Synthesis & Implementation Gate — Zero Production Code, Migration, or Translation Edits
- **Pinned Repository Baseline:**
  - `ImaterialC/Leave-it-to-Mimi` (`main` @ `7393a2f8099c5e0ff36628ba15a94ae41280c68f`; Issue `#11` open, 0 open PRs)
  - `ImaterialC/PriconneRe-TL` (`master` @ `5ec159e2c37ce1f2b887054f58f98de4b5bff32b`; canonical active translation repository)
  - `ImaterialC/Kyouka-Asset-Explorer-Beta` (`main` @ `8f4fdce8da260341c0b401a6a17a7ca6e6bf257c` at Phase 0 pin; DB producer)
  - `ImaterialC/Kyouka-Reference` (`main` @ `378ea093`, T1 branch `codex/t1-global-metadata-census` @ `f9b5d0d3`, T2 branch `codex/t2-legacy-census` @ `174ef514`)

---

## 1. Executive Summary & Final GO / NO-GO Gate

**Mission Restored:** Mimi is **not** a translation engine, **not** an alternate active translation repository, and **not** an HTML dashboard builder. Mimi is a deterministic **Translation Repository Steward, Workspace Manager, and Documentation System** for *Princess Connect! Re:Dive* that inventories and maps game content by stable DB identities, audits and stewards `ImaterialC/PriconneRe-TL` directly without creating duplicate active translations, prepares contextual workspaces for external AI/human translators, maintains folder-level orientation docs with preserved human notes, and exports HTML-ready multi-asset (`text` + `texture`) provenance records.

| Development Phase | Lead Verdict | Condition / Boundary |
| :--- | :--- | :--- |
| **Phase 3 — Category Policy & Provenance Design** | **COMPLETE (Drafted — Ready for Maintainer Ratification)** | Delivered alongside this report in `2026-12-14_1240_report_phase3-category-policy-and-provenance.md`. Replaces guessed Gate 6 UI caps with evidence-backed category rules and 5 orthogonal status axes. |
| **Phase 4 — Workspace & Minimal Additive Design (`0006+`, `master-v1`, read-only steward)** | **CONDITIONAL GO (Design & Spec Only — NO-GO for Coding Until Maintainer Decisions)** | Requires explicit Maintainer sign-off on `DR-01` through `DR-09` and closure of the four P0 architectural contracts (`C1`–`C4`) in Section 5 before writing production code. |
| **Phase 4 Production Implementation / Old Stage 4B Compiler** | **NO-GO (Hold)** | Old Stage 4B isolated staging compiler remains deferred (`DR-07`). No production PRs or schema `0006` migrations until Maintainer GO. |
| **Phase 5 — Live `PriconneRe-TL` Migration Pilot / Cutover / Merge** | **NO-GO (Hold)** | Blocked until shipped Kevga DLL parity oracle (forward + reverse + aliases + `r:`/`sr:` precedence), installed-tree whole-generation cutover/rollback proof, and in-game cold/warm validation pass. |

---

## 2. Synthesized Findings by Agent & Audit Track

### 2.1 T0 — Phase 0 Baseline & ADR Audit (Gemini Lead, `378ea093`)
- **Verified:** Confirmed live repository heads, migrations `0001`–`0005`, merged Stage 1–4A foundations, and `PriconneRe-TL`'s organic mixed-category layout (`Character/`, `Home Screen/`, shared root files, `.resizer.txt`, `.bak2`).
- **Correction Incorporated from Phase 2:** T0 Gap Report line 25 inaccurately described `src/mimi/xuat/regex_rules.py` as a `.NET` regex engine. Phase 2 verified it is a conservative Python approximation; `.NET` evaluation belongs strictly in an isolated test-only conformance harness outside Mimi's stdlib runtime (`ADR-0010`).

### 2.2 T1 — Global Metadata Census & Identity Crosswalk (`codex/t1-global-metadata-census` @ `f9b5d0d3`)
- **Verified (Single Release Pair `10071800`):**
  - `D:\Kyouka-Reference\sample\master.db` and `D:\Kyouka-Asset-Explorer-Beta\master.db` are **byte-identical** (`SHA-256 63e814c8...`, 52,756,480 bytes, 998 application tables, Robo Ninon provider metadata). Explorer's copy has live WAL (0 B) + SHM (32 KB) sidecars.
  - Across the 34-table `derived-v1` contract intersection (78,516 rows; 67 configured text fields; 76,954 eligible entries), **76,954 / 76,954 (100%)** map exact 1:1 to `master_cdb_derived.db` (`5cbca361...`) once two explicit schema differences are modeled:
    1. Reordering declared PK ordinals on `room_unit_comments` (9,373 rows) and `room_item_detail` (620 rows).
    2. Projecting the 4 physical `*_jp` source columns (`unit_data.unit_name_jp`, `unit_profile.unit_name_jp`, `skill_data.name_jp`, `skill_data.description_jp` — 6,648 entries, of which 4,686 differ from same-name display columns).
  - **Handoff Context Risk:** `M` has 36 skill slots and 40 action/dependency slots vs `D`'s 14 and 7. Rebuilding `RelationGraph` on `D` alone drops all unit owners on **2,140 entries** and alters `context_sha256` on **2,996 entries (3.893%)** (161 `skill_data` + 2,835 `skill_action`).
- **Unresolved / Bounded:** `M` holds 434,963 rows across 964 tables absent from `D`; the 76,954 matched entries represent 100% of the 34-table shared profile, not all of `master.db`. Official Global localization provenance is **unauthenticated** (Robo Ninon display fields; `D` manifest reports `partial` decryption and skipped AES-GCM/RSA verification).

### 2.3 T2 — Legacy Translation Census & XUAT Migration Hazards (`codex/t2-legacy-census` @ `174ef514`)
- **Verified (Shipped Kevga Fork `5.6.1.0`, `PriconneRe-TL` @ `5ec159e2`):**
  - Accounted for **245,525 active lines** across **1,824 tracked global text files** (220,308 direct literals, 2,681 rules [2,337 `r:`, 344 `sr:`], 15,404 blanks, 7,132 rejects).
  - Found **2,784 conflicting exact duplicate-key groups**, **75 conflicting fully-trimmed whitespace groups**, and **324 / 362 `Character/` files** matching multiple DB tables.
  - Against 45,254 distinct `D` keys (76,954 field instances): 27,644 exact literal hits, 4,352 whitespace-only hits, 2,186 `r:` fallback hits, 12,871 `sr:` splitter *candidates* (not confirmed rendered outputs), and 29,901 with no signal; **200,363 direct TL lines** have no `D` literal link (UI/story/out-of-profile — not automatically "obsolete").
  - **Path-Relocation Sensitivity (Verified Offline):** Prefixing `Home Screen/` with `Datamine/` flips **1 live literal value** (`Home Screen/3_Location.txt:11` overtakes `Event/_02. Event Name.txt:181`); moving `Character/2_Voice Actress.txt` alone flips **13 live values**; moving `World names.txt` reorders **404 splitter winner identities**.
  - **Shipped Loader Mechanics vs Mimi Parity Gaps:** `codec.py` matched the reconstructed DLL reader on 1,827/1,827 files (223,228 pairs), but `indexer.py` diverges from the shipped DLL on traversal order (ascending vs DLL's ZIP-first descending `OrdinalIgnoreCase`), configured-output / `Plugins.txt` / settings partitioning, and `regex_rules.py` lacks first-registration dedupe (35 suppressed `r:`, 13 suppressed `sr:`), reverse-probe precedence, `.NET Match.Result`, and implicit textual `^`/`$` splitter anchors (`A|B` -> `^A|B$`). `docs/CODEC_SPEC.md` is missing.

### 2.4 Phase 2 Independent Adversarial Reviews (Two Reviews Synthesized)
Two independent Phase 2 reviews were evaluated:
1. **Local-Replay Adversarial Review (`2026-12-14 12:30`, `F1`–`F12`):** Re-executed DB queries, synthetic `A -> B -> A` snapshot rollback, full forward+reverse dictionary replays, `.NET 11` regex probes, and Draft 2020-12 schema mutation tests.
2. **Independent Source-Checked Architecture Review (`2026-12-14`, `P0-01`–`P0-02`, `P1-01`–`P1-12`, `P2-01`–`P2-05`):** Independently audited T0–T2 against live GitHub code, migrations, `routing_rules.json`, `validator.py`, `delta/engine.py`, `readonly.py`, and public repository boundaries.

**Critical New Findings Surfaced in Phase 2 (All Adopted Into Recovery Contracts):**
- **F1 (P0) — Silent Skill Mechanics Loss Under Unchanged `context_sha256`:** An additional disjoint **6,650 eligible entries** (3,969 `description` + 2,681 `level_up_disp` across 4,058 `skill_action` rows; 831 distinct strings) keep an identical `context_sha256` during `M -> D` handoff while silently losing nonzero `action_value_4..7` columns absent in `D` — raising total handoff-affected entries to **>= 9,646**.
- **F2 (P0) — Re-Ingest Cannot Roll Back Active Snapshot:** Re-ingesting snapshot `A` after `B` returns `noop=True` (`snapshot_id=1`) via `run_hash` uniqueness while `B` (`snapshot_id=2`, entries `REMOVED`) remains latest `COMPLETE`. Rollback requires an explicit audited activation/restore command, never salting `run_hash`.
- **F3 / P0-01 (P0) — Reverse-Dictionary & Rule Blind Spots:** Full replay of shipped DLL `reverse[value] = key` (no purge of overwritten values) proved moving `Story/Story.txt` alters **3 reverse mappings** and `World names.txt` alters **2**, even though forward metrics were `0` (`2,676` baseline reverse mappings already diverge from forward values).
- **F4 / P0-02 (P0) — Git Atomicity Stops at Package / Deployed-Tree Boundary:** `PriconneRe-TL/.github/workflows/release.yml` stamps `Version.txt` and builds two PNG variants; extracting a renamed tree over an existing user install leaves both old and new paths active. Requires whole-generation stopped-client cutover + stale-path removal + crash/rollback verification.
- **F5 / P1-01 & P1-09 (P1) — T2 Schema Status Conflation & Semantic Gaps:** T2's JSON schema wrongly binds `MOVE_ATOMIC` to `quality_status: "PASS"`, and 6 of 8 adversarial mutations (no-op move, mismatched category, Windows reserved `CON`, digest mismatch, duplicate anchor/claim) pass JSON Schema alone — proving Python semantic verification is mandatory.
- **F8 / P1-08 (P1) — Missed Skill Field & Hardcoded Gate 6 Caps:** `routing_for()` routes `skill_action.level_up_disp` (2,681 entries) to `GENERAL`/`WARN`/`120` instead of `SKILL`, and `validator.py:657-666` hard-fails `G6_UI_BUDGET_EXCEEDED` on guessed `120`/`180`/`300` budgets.
- **F9 / P1-11 (P1) — Historical Reconstruction Gap:** `export_jsonl.py` joins historical snapshots to *current* work/presence; T2's 1:1 link drops 1,745 multi-instance direct lines. Ledger exports must support `as-of` event-time cutoffs and keep `original_author = unknown` distinct from Git committer metadata.
- **F10 / P1-12 (P1) — Packaging Leak & Public-Repo Copyright Scope Conflict:** `release.yml` packages `src/` without excluding `.md` notes, and a literal "zero JP dialogue in *any* public repo" rule conflicts with canonical public `PriconneRe-TL` needing JP keys for XUAT. Requires explicit Maintainer scope ruling (`DR-09`).
- **F11 / P2-01 & P2-02 (P2) — Scope Compression for Achievable First Release:** Avoid creating 8 new tables upfront (T1's groups are logical, not 8 tables) and avoid per-physical-line JSON bloat for 245k untouched lines; start with lean read-only inventory + sparse exceptions/decisions + minimal additive `0006+` tables only where `0001`–`0005` have proven gaps.
- **F12 (P2) — Checkout Hash Drift:** LF vs CRLF explains `AutoTranslatorConfig.ini` SHA divergence (`9bc149f3` Git blob vs `a2262971` Windows checkout); every hash must explicitly declare its layer (Git blob vs checkout vs decoded stream).

---

## 3. Epistemic Classification

### Verified Facts
1. Exact repository baseline HEADs and clean `0001`–`0005` migrations on `Leave-it-to-Mimi` (`7393a2f8`).
2. `sample/master.db` and `Kyouka-Asset-Explorer-Beta/master.db` are byte-identical (`63e814c8...`, version `10071800`, 998 app tables).
3. Within version `10071800`'s 34-table shared profile, all `76,954 / 76,954` entries cross-map 1:1 after 2 composite PK reorderings and 4 `*_jp` column mappings; `M -> D` changes `context_sha256` on `2,996` entries and silently drops nonzero `action_value_4..7` mechanics on `6,650` additional entries (`>= 9,646` handoff-affected entries total).
4. Re-ingesting an older snapshot in `delta/engine.py` triggers `noop=True` and does **not** restore active snapshot state.
5. `PriconneRe-TL` (`5ec159e2`) has `245,525` active lines across `1,824` global files, `2,784` exact conflicts, `75` full-trim conflicts, `324/362` mixed-table `Character/` files, and path-only moves alter forward winners (`Home Screen/`: 1, `2_Voice Actress.txt`: 13), splitter winners (`World names.txt`: 404), and reverse mappings (`Story/Story.txt`: 3, `World names.txt`: 2).
6. `routing_for()` routes `skill_action.level_up_disp` to `GENERAL`/`120`, and `validator.py` still hard-blocks `G6_UI_BUDGET_EXCEEDED` on guessed limits.

### Reasonable Hypotheses (Testable in Phase 4–5)
1. A lean read-only steward + `master-v1` bootstrap profile + minimal additive `0006` evidence tables can deliver immediate inventory, crosswalk, folder orientation, and HTML ledger exports without requiring risky bulk file moves.
2. Separating migration safety from language quality and building an isolated `.NET` shipped-fork parity test harness will allow safe, small-slice pilots later without regressions.

### Unresolved Technical Questions & Governance Gaps
1. **Cross-version DB stability:** Only one release pair (`10071800`) was tested; PK stability, ID reuse, and producer PK-order drift (`cdb_master_adapter.py:342-397`) remain unproven until a second release pair is checked.
2. **Global label authenticity:** Robo Ninon display columns are unauthenticated; `D` decryption was `partial` with signature checks skipped.
3. **In-game runtime semantics:** Actual UI wrapping/character limits, forced `\n` behavior on the 550 retained literals, `use_type`/`beloved_step` triggers, `r:`/`sr:` recursive capture rendering, and `AutoTranslator` warm-cache behavior require live game verification.
4. **Cross-model peer audit gap:** T1, T2, and Phase 2 Review 1 were authored by Codex/GPT-6; Phase 2 Review 2 supplied independent source-checked adversarial review without local DB/DLL execution. Google Antigravity Pro's local peer cross-check was not submitted; if the maintainer wants a second local execution before coding, run it as a targeted verification of `F1`–`F4` at Phase 4 start.

---

## 4. Component Disposition — Preserve, Modify, Defer, or Retire

| Component / Artifact | Disposition | Concrete Action |
| :--- | :--- | :--- |
| Migrations `0001`–`0005` (`state/migrations/`) | **PRESERVE** | Never rewrite merged migrations. Any Phase 4 schema additions start strictly at additive `0006+`. |
| `masterio/readonly.py` & `ADR-0001/0002/0010` | **PRESERVE** | Keep strict sidecar refusal (Exit 3), `ro&immutable=1`, `query_only=ON`, Python 3.12 stdlib-only core, and CI hygiene gates. Require producer-published standalone snapshots for `master.db`. |
| `extract/derived_v1` (`catalog.py`, `entry_id.py`, `db_text.py`) | **PRESERVE** | Keep intact for the eventual `master_cdb_derived.db` handoff and Kyouka parity. |
| `xuat/codec.py`, `lookup_forms.py`, `tags.py` | **PRESERVE + EXTEND** | Keep reader-faithful codec (verified on 1,827 files) and add missing `docs/CODEC_SPEC.md` documenting exact DLL vs Python parity boundaries. |
| `ADR-0004` (`derived-v1` before `master-v1`) | **SUPERSEDE** | Issue superseding ADR after `DR-01` approval: add explicit pinned `master-v1` bootstrap profile alongside preserved `derived-v1`. |
| `extract/relations.py`, `delta/engine.py` | **MODIFY (Phase 4)** | Freeze canonical PK order per profile; add capability/mechanics observation (`F1`) alongside `context_sha256`; add explicit audited snapshot activation/restore (`F2`); stop auto-overwriting approved unit slugs on ingest; route `skill_action.level_up_disp` to `SKILL`. |
| `workflow/validator.py`, `routing_rules.json` (`ADR-0009`) | **MODIFY (Phase 4)** | Downgrade guessed Gate 6 UI caps (`120`/`180`/`300`) from hard-FAIL to `LEGACY_HEURISTIC` / `UNKNOWN` warnings under Category Policy v1; add Skill mechanical audit tier (`MECHANIC_AUDIT_REQUIRED`); decouple output routing from `validator_policy_sha256`. |
| `xuat/indexer.py`, `collision.py`, `regex_rules.py` (`ADR-0006/0007/0008`) | **MODIFY (Phase 4)** | Factor pure read-only scanner (never mutating State DB during audits); align discovery/exclusions (`Plugins.txt`, configured output, settings) with shipped DLL; separate legacy inventory from quality verdicts; freeze baseline conflicts (`2,784` exact / `75` full-trim) and require zero *introduced* regressions. |
| `workflow/batch_builder.py`, `review.py`, `v_compiled` (`ADR-0005`) | **MODIFY (Phase 4)** | Evolve into canonical-repo `Prepare -> Work -> PR Audit -> Merge -> Reconcile` steward workflows supporting folder-level Markdown docs (with fail-closed human zones) and `as-of` HTML-ready `text | texture` ledger exports. |
| Old Stage 4B Isolated Staging Compiler (`Issue #11` `mimi compile` writing parallel `workspace/out/` overlay) | **DEFER / RETIRE (as Primary Product)** | Keep Issue `#11` history intact (`DR-07`). Retire the assumption that Mimi ships a competing active translation folder alongside `PriconneRe-TL`; reuse safe atomic emit/parse-back primitives inside canonical-repo staging/PR workflows only. |
| Blanket `Character/` or `Home Screen/` Relocation | **RETIRE (Forbidden)** | Permanently replaced by evidence-gated, line-accounted, whole-tree-parity-verified atomic moves with deployed rollback proof. |

---

## 5. Mandatory Phase 4 Contract Closures (`C1`–`C4`) & Safe Workspace/Migration Architecture

Before any Phase 4 production PR opens, implementation plans MUST satisfy these four contracts:

- **Contract C1 — Capability-Aware Handoff (`F1` + `F6`):** Pin `master-v1` profile (`version 10071800` baseline) with explicit PK reordering (`room_unit_comments`, `room_item_detail`) and 4 `*_jp` source projections. Store per-snapshot capability/mechanics evidence (`action_value_4..7`, extra skill/action slots, RF level windows, missing references) separately from `context_sha256`, distinguishing `NOT_OBSERVED_IN_D` from `DELETED_IN_SOURCE`. Hold mechanical approvals and auto-routing when capability drops; never synthesize zeros.
- **Contract C2 — Recoverable Active Snapshot Selection (`F2`):** Preserve immutable idempotent ingest (`run_hash` unique), and introduce a separate audited snapshot activation/restore command that validates expected current generation, atomically recomputes effective presence/links/eligibility inside `BEGIN IMMEDIATE`, preserves manual `ARCHIVED` entries, and never salts `run_hash`.
- **Contract C3 — Shipped-Fork Parity Oracle (`F3` + `P0-01` + `F7`):** Before any file move or split in `PriconneRe-TL`, run an isolated test-only `.NET` / ordered-loader oracle against the pinned Kevga DLL (`5.6.1.0`) + `AutoTranslatorConfig.ini` verifying full-tree equivalence across **forward dictionary, reverse dictionary, generated aliases, `r:`/`sr:` first-registration & reverse-probe winners, implicit `^`/`$` anchors, ZIP-before-TXT descending order, and special/ignored files**. Any unexplained observable delta or `UNKNOWN` blocks deployment.
- **Contract C4 — Deployed-Tree Atomic Cutover & Rollback (`F4` + `P0-02`):** Separate **Git PR atomicity** from **installed-tree atomicity**. Bind manifests for Git blobs, checkout (explicitly noting LF/CRLF layer per `F12`), both `release.yml` package variants, and stopped user installations (including ignored overlays). Require whole-generation offline swap with exclusive startup lock, stale-path removal, crash-failpoint rollback tests, and cold/warm in-game verification on affected surfaces.

### Proposed Phase 4 Steward Workflow (`Prepare -> Agent Work -> PR Audit -> Merge -> Reconcile`)
1. **Inventory & Audit (Read-Only):** Ingest producer-published standalone `master.db` (`master-v1`) or `master_cdb_derived.db` (`derived-v1`) and run read-only `PriconneRe-TL` inventory (file/stream fingerprints + sparse exception/candidate index — no 245k-row JSON bloat per `F11`/`P2-02`).
2. **Prepare:** Generate contextual task workspaces (outside scanned XUAT roots) pinning stable DB identity, snapshot/source version, category policy, anchored legacy lines, and community terminology (`Kyaru`, never `Karyl`). Generate folder-level Markdown orientation docs using a companion human-owned file or strict single-marker preservation zone (`<!-- mimi:human-notes:start/end -->`) that fails closed on missing/malformed/nested markers or digest mismatch (`F10`/`P2-03`) and is explicitly excluded from `release.yml` game packaging.
3. **Agent / Human Work:** External translators (Gemini Web, ChatGPT Web, Antigravity Pro, Codex Plus, or maintainer) author translations or proposed PR diffs against an isolated branch of canonical `PriconneRe-TL`.
4. **PR Audit:** Mimi validates structural/tag/codec/category rules, runs the ordered-loader parity check (zero introduced regressions over frozen baseline conflicts), and verifies non-conflated status axes.
5. **Merge & Reconcile:** After independent `APPROVED_FOR_MERGE` and explicit Maintainer GO, merge to `PriconneRe-TL` `master`, execute installed-tree verification, and run `mimi reconcile` to index actual `master` commit hashes, update editorial/reconciliation events, and export the sanitized, `as-of` reproducible HTML-ready JSON ledger (`text` + `texture`, zero copyrighted JP dialogue in Mimi public outputs).

### Minimal Additive Schema Strategy (`0006+`, Lean First Release)
Reuse `0001`–`0005` (`master_snapshots`, `entries`, `source_versions`, `snapshot_entries`, `entry_work`, `revisions`, `review_events`, `state_events`). Add via forward-only `0006` **only** the proven gaps:
1. Snapshot capability & provider provenance metadata (`provider`, `claimed_locale`, `verification_tri_state`, `capability_inventory_json`, active-snapshot selection pointer).
2. Native-to-canonical source bindings (`snapshot_id`, native tuple, logical `entry_id`, `rule_version`, `binding_status`) + non-emitting display evidence (`observed_display` separate from JP source).
3. Legacy corpus occurrence fingerprints & sparse decision/migration records carrying the 5 orthogonal status axes + event-sourced provenance log (supporting `as-of` cutoff exports).

---

## 6. Revised Implementation Roadmap (Phase 5 Implementation Gate)

| Milestone | Scope | Primary Owner(s) | Exit Gate |
| :--- | :--- | :--- | :--- |
| **M0 — Recovery Ratification** | Maintainer signs off on `DR-01`–`DR-09`; post transparent scope-deferral comment on Issue `#11`; publish superseding ADRs (`ADR-0011+`) + `docs/CODEC_SPEC.md` in a docs-only Draft PR. | Gemini Lead + Maintainer | Explicit Maintainer **GO** on Decision Register |
| **M1 — `master-v1` Bootstrap & Minimal `0006` Inventory** | Implement pinned `master-v1` adapter, capability-aware `M -> D` crosswalk (`C1`), audited snapshot restore (`C2`), read-only `PriconneRe-TL` inventory, and Skill `level_up_disp` / Gate 6 category policy updates (`F8`). | Antigravity Pro & Codex Plus *(equal authority, isolated worktrees)* | Dual-OS CI green; synthetic tests for `C1`/`C2` + upgrade tests from `0001`–`0005`; local verification reproduces `76,954` bindings + `9,646` handoff cohort |
| **M2 — Steward Workspace, Folder Docs & HTML Ledger Export** | Implement `Prepare -> Audit -> Reconcile` CLI commands, fail-closed folder `.md` orientation docs (`F10`), `as-of` event-time HTML-ready `text | texture` JSON ledger (`F9`), and public-output hygiene checks (`DR-09`). | Antigravity Pro & Codex Plus | Deterministic regeneration, marker fail-closed tests, byte-identical `as-of` cutoff tests, zero JP dialogue in Mimi exports |
| **M3 — Shipped-Fork Parity Harness & Cutover Verification** | Build isolated test-only `.NET` Kevga loader parity oracle (`C3`) and installed-tree cutover/rollback harness with failpoint injection (`C4`). | Codex Plus + Antigravity Pro + Independent QA | Reproduces all T2/F3 forward+reverse+splitter trials; crash/rollback tests pass 100% |
| **M4 — Bounded Pilot Migration (`DR-08`)** | Execute small representative pilot Draft PR on `PriconneRe-TL` (anchored negative controls for shared/regex/linebreak/unmappable items + at most 1 independently safe direct literal move, or a valid no-move rehearsal) with cold/warm in-game check. | Codex Plus + Antigravity Pro + Maintainer | Independent `APPROVED_FOR_MERGE` + live in-game verification + explicit Maintainer **GO** |
