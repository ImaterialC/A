# Canonical Glossary v3 — Independent Upstream Architecture Review

**Reviewer Role:** Independent Adversarial Architecture Reviewer (Read-only, $0 paid API budget)  
**Target:** Canonical Glossary v3 Contract (`PriconneRe-TL`, `Misora-Editor`, `Leave-it-to-Mimi`)  
**Pinned Upstream Reference:** `ImaterialC/PriconneRe-TL@2580a9f08f3e601a941f3be180de47738e4db8fd` (frozen reference merge `9148411362259d188983bf0f9f8f3a8ef168495b`, PR #106)  
**Pinned Consumer References:** `Misora-Editor@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (Issue #49); `Leave-it-to-Mimi@862433781d793977b01cd05eaff270302d01e366`  
**Review Date:** 2026-12-18  

> **CRITICAL ACCESS GAP DISCLOSURE:** Direct HTTP retrieval of the pinned GitHub blob URLs returned `URL_FETCH_STATUS_NOT_IN_SEARCH_INDEX`, and `raw.githubusercontent.com` requests were blocked by environment policy (`PERMISSION_DENIED`). Consequently, **no repository file contents, exact line anchors, or current `HEAD` commits were directly read in this session**. Per review protocol, zero claims below are labeled `SOURCE-VERIFIED`, and zero test executions are fabricated. All findings are strictly labeled `REPORTED` (from the upstream brief), `STATIC INFERENCE` (architectural deduction), or `UNVERIFIED` (requires direct local verification before contract lock).

---

## 1. Executive Verdict

| Decision | Verdict | Severity | Blocks Misora Stage 1 Contract Lock? | Rationale Summary |
| :--- | :--- | :--- | :--- | :--- |
| **A — Identity is not spelling** | **REVISE** | **High** | **YES** | Documenting overrides as display-only is necessary but insufficient. The contract must normatively specify **abstention on ambiguous/tied surfaces** and **occurrence-level speaker/context precedence** rather than allowing silent input-order tie-breaking or chapter-level-only resolution. |
| **B — Self-reference & occurrence verification** | **REVISE** | **Medium-High** | **NO** *(conditional)* | Keeping the legacy `first_person` default for 133 omitted entries avoids silent data churn, **but** treating omitted `self_ref_style` identically to verified `first_person` hides semantic defects. Introduce a non-breaking consumer/verifier distinction between *explicit* vs. *defaulted/unverified* waivers, and strictly separate syntax integrity from semantic accuracy. |
| **C — External regex trust boundary** | **ADD + REVISE** | **High** (Security / Determinism) | **YES** | Compiling arbitrary regexes from external JSON is an unacceptable ReDoS and cross-engine drift vector. A named allowlist profile (`TL_NOTE_LEAK`) with fixed local semantics is the right minimal boundary, **provided** exact ASCII vs. Unicode `\b`/`\s` flags and input-normalization vs. output-preservation rules are pinned normatively. |
| **D — Normative contract & independent vectors** | **ADD + REVISE** | **High** | **YES** | `CONTRACT.md` + offline `conformance_vectors.json` are mandatory for independent deployment. However, snapshotting engine/data per session is **not sufficient alone** if profile/policy flags or verification rule versions drift; the session snapshot must bind `(glossary_digest, contract_version, profile_id)`. |
| **E — Stable ID lifecycle** | **ADD + DEFER** | **Medium** | **NO** | **ADD** compatible validator hardening (replacement cycle detection, active-terminal enforcement, voice/alias/member referential integrity). **DEFER** cross-commit historical non-reuse enforcement to a separate CI/trusted-base check; a single-snapshot validator cannot prove historical non-reuse. |

---

## 2. Evidence Ledger

Because direct file access was blocked in this environment, exact line anchors are marked `UNVERIFIED`. Every item is categorized as **Confirmed Defect** (reported in upstream audit), **Latent Defect** (structural/architectural flaw inferred from reported behavior), **Ambiguity** (underspecified contract boundary), or **Optional Improvement**.

| Pinned Artifact | Line Anchor | Evidence Label | Category | Finding |
| :--- | :--- | :--- | :--- | :--- |
| `docs/glossary/glossary.json` | `UNVERIFIED` | `REPORTED` | **Confirmed Defect / Ambiguity (A)** | Maho (`1108` / `101001`) and GuP Maho (`139301`) share override `entry_id: 1108`; Rin (`1130` / `102601`) and Deremas Rin (`112501`) share `1130`. Scoped variant IDs (`5016`/`5033`) are not dialogue identities; voice `maho` excludes `139301`. |
| `docs/glossary/glossary.json` | `UNVERIFIED` | `REPORTED` | **Ambiguity (B)** | Of 144 canonical character entries, 133 omit `self_ref_style`, 8 are `mixed`, 3 are `third_person_name`, and 0 are explicit `first_person`. |
| `docs/glossary/glossary.schema.json` | `UNVERIFIED` | `REPORTED` | **Ambiguity (A, B, E)** | Permits independent entries with equal English names; defaults omitted `self_ref_style` to `first_person`; defines `status` / `replaced_by` lifecycle fields (currently 0 deprecated entries in data). |
| `tools/glossary/glossary_placeholder.py` | `UNVERIFIED` | `REPORTED` + `STATIC INFERENCE` | **Latent Defect (A)** | Engine sort order can tie on equal-priority context-gated or auto/gated candidates, leaving input list order decisive (non-deterministic across serialization/ordering changes). |
| `tools/glossary/glossary_placeholder.py` | `UNVERIFIED` | `REPORTED` | **Confirmed Defect (C)** | Reference engine compiles arbitrary regex patterns supplied in `forbidden_rhs_patterns` (`TL_NOTE_LEAK` currently uses `\bTL\s*Note\s*:` with `IGNORECASE`), creating an untrusted-regex execution boundary. |
| `tools/glossary/glossary_placeholder.py` | `UNVERIFIED` | `REPORTED` + `STATIC INFERENCE` | **Latent Defect (D)** | Frozen `LedgerItem` stores spelling/slot, but verifier reads live engine `self_ref_style`, `members`, and `avoid` state. Mid-session engine/data mutation causes ledger-to-verifier drift. |
| `tools/glossary/validate_glossary.py` | `UNVERIFIED` | `REPORTED` | **Latent Defect (A, C, E)** | Checks duplicate `auto` surfaces, but does not block equal-priority context-gated/auto ties; checks regex compilation only (not safety/allowlist); rejects many active refs to deprecated entries but lacks explicit replacement-cycle and active-terminal checks. |
| `tools/glossary/unit_name_composer.py` | `UNVERIFIED` | `REPORTED` | **Ambiguity (A)** | Uses override `entry_id` for unit display name composition, which conflates collab characters (`139301`, `112501`) with Priconne base IDs (`1108`, `1130`) if consumers misuse overrides as dialogue identity maps. |
| `tools/glossary/test_glossary_placeholder.py` | `UNVERIFIED` | `REPORTED` | **Ambiguity (B)** | Kyaru test explicitly expects inherited `first_person` waiver when `self_ref_style` is omitted. |
| `tools/glossary/test_validate_glossary.py` & `test_unit_name_composer.py` | `UNVERIFIED` | `UNVERIFIED` | **Access Gap** | Exact assertions, edge-case coverage, and fixture structures could not be inspected. |
| `.github/scripts/validate_xunity.py` & `test_validate_xunity.py` | `UNVERIFIED` | `REPORTED` | **Ambiguity (C)** | Fixed `XU003` regex is shared with data and mapping RHS scanner; exact Python `re` flags (`re.ASCII` vs. default Unicode) and normalization behavior remain `UNVERIFIED` at line level. |
| `.github/workflows/glossary-validation.yml` | `UNVERIFIED` | `REPORTED` + `STATIC INFERENCE` | **Optional Improvement / Gap (D)** | Workflow trigger paths must be updated when `CONTRACT.md`, `conformance_vectors.json`, and the conformance runner are added; exact current `paths:` filter is `UNVERIFIED`. |
| `Misora-Editor` (Issue #49, `story_ast.py`, `script_codec.py`, `ngui_tags.py`) | `UNVERIFIED` | `REPORTED` + `UNVERIFIED` | **Ambiguity (D)** | Full ruby and bracket-adjacency handling in Misora may diverge from upstream placeholder engine; exact AST/codec/NGUI interaction is `UNVERIFIED` due to access gap. |
| `Leave-it-to-Mimi/src/mimi/extract/glossary_sync.py` | `UNVERIFIED` | `REPORTED` | **Constraint (Cross-Consumer)** | Pinned v2-only fail-closed loader; exact version check predicate is `UNVERIFIED`. |
| Repo governance (`AGENTS.md`, etc.) | `UNVERIFIED` | `REPORTED` + `UNVERIFIED` | **Access Gap** | Lead audit noted 404s for root `AGENTS.md` and several likely governance paths; cannot verify whether alternate governance docs exist on `HEAD`. |

---

## 3. Concrete Counterexamples & Independent Expected Conformance Outcomes

*All outcomes below are derived statically from reported rules and first-principles contract design. No test suite was executed.*

### Area A — Identity Is Not Spelling

1. **Counterexample A1: Mixed-Guest Chapter (Chapter-Level Active IDs Insufficient)**
   - **Scenario:** A crossover/collab chapter features both Priconne Maho (`1108`) and GuP Maho (`139301`) in the same scene. Both appear in the chapter's active speaker/character set. A line of dialogue has speaker metadata `139301` (or raw JP speaker string) and contains surface `マホ`.
   - **Legacy / Naive Behavior:** Chapter-level active-ID filtering leaves both `1108` and `139301` active (or worse, if overrides are misused as identity, collapses `139301` into `1108`, applying Priconne Maho's voice/self-ref rules to GuP Maho).
   - **Proposed Conformance Outcome:** Overrides are **strictly non-authoritative for dialogue identity**. When multiple active candidates match a surface at equal priority and no occurrence-level disambiguator (e.g., speaker ID or explicit context tag) resolves a unique winner, the engine **MUST ABSTAIN** (emit `ambiguous_surface` diagnostic; do **not** mask, do **not** pick lower ID, do **not** fall back to input order).

2. **Counterexample A2: Equal-Priority Context-Gated / Auto Tie**
   - **Scenario:** Entry X (`auto`, priority $P$) and Entry Y (`context-gated`, active in current context, priority $P$) share surface $S$.
   - **Legacy Behavior:** Engine sort ties on `(surface_length, priority)` and falls back to Python's Timsort stability (input JSON order). Reordering `glossary.json` silently flips the resolved `entity_id`.
   - **Proposed Conformance Outcome:** Validator rejects duplicate `auto` surfaces *and* flags/rejects overlapping `(surface, context)` pairs with equal priority. At runtime, any remaining equal-priority tie MUST **abstain** rather than rely on input order.

3. **Counterexample A3: Non-Playable / NPC / Narration & Seasonal Variants**
   - **Scenario:** Speaker is `"Narrator"` or an uncatalogued NPC (no canonical `entity_id`), or a seasonal unit (`5016`/`5033`) speaking in story dialogue.
   - **Legacy Behavior:** Seasonal variant IDs (`5016`/`5033`) are not dialogue identities; NPC/narration has no `entity_id`, risking accidental fallback to a character with a colliding alias.
   - **Proposed Conformance Outcome:** Unknown/NPC/narration speakers carry `speaker_entity_id = null` (never coerced to a character ID). Scoped variant IDs (`5016`/`5033`) are explicitly out-of-band for dialogue identity unless mapped via canonical character identity rules; unit composition remains display-only.

### Area B — Self-Reference & Occurrence Verification

4. **Counterexample B1: Omitted `self_ref_style` on Unaudited Entry**
   - **Scenario:** Character C is one of the 133 entries omitting `self_ref_style`, and actually speaks in third person in JP. Translator writes `"I will go"` (dropping C's name).
   - **Legacy Behavior:** Engine defaults `self_ref_style` to `first_person` and silently waives the dropped name token (matching the Kyaru test expectation).
   - **Proposed Conformance Outcome:** Preserve legacy `first_person` waiver behavior under `v3.0` compatibility mode (so Kyaru's test does not break), **but** tag the verification result with `waiver_source: "default_unverified"` (vs. `"explicit_first_person"`). Consumers (like Misora) may surface `default_unverified` as an informational/soft-review hint without breaking upstream CI.

5. **Counterexample B2: Accidental Bracket Remnants vs. Normalization (Syntax vs. Semantics)**
   - **Scenario:** Masked source contains `[[CHAR_1108]]`. Translator outputs `"Maho] said hello"` or `"[[CHAR_1108]"` (malformed/mutated token) or full-width `"［［CHAR_1108］］"`.
   - **Legacy / Conflated Behavior:** Treating all verification failures uniformly conflates broken placeholder syntax with semantic translation choices (e.g., repeat reduction or pronoun substitution).
   - **Proposed Conformance Outcome:** Strictly partition verification into two orthogonal tiers:
     - **Syntax Integrity (Hard Error):** Unknown/mutated tokens (`[[CHAR_9999]]`, `[[CHAR_1108]`), unbalanced/accidental bracket remnants derived from placeholder delimiters.
     - **Semantic / Occurrence Accuracy (Warning / Info / Policy-Gated):** Repeat reduction (2+ occurrences reduced to 1), all-dropped structured tokens, known duplicates, mixed pronoun heuristic, and group-member waivers.

### Area C — External Regex Trust Boundary

6. **Counterexample C1: Untrusted Regex / ReDoS Payload**
   - **Scenario:** A modified or third-party `glossary.json` supplies `{"id": "TL_NOTE_LEAK", "pattern": "(a+)+$"}` or an unknown rule `{"id": "CUSTOM_X", "pattern": "..."}`.
   - **Legacy Behavior:** Validator only checks `re.compile()`; engine compiles and executes the arbitrary pattern against every translated line.
   - **Proposed Conformance Outcome:** Fail-closed on load. Consumers MUST NOT compile arbitrary regexes from JSON. Only allowlisted rule IDs (currently `TL_NOTE_LEAK`) are accepted, and their executable semantics are bound to fixed local code. If the JSON supplies a modified `pattern` string for an allowlisted ID, reject it (or require exact match to the normative literal string).

7. **Counterexample C2: `TL_NOTE_LEAK` / `XU003` Boundary & Normalization Drift**
   - **Scenario:** Input RHS is `"あTL\u3000Note: test"` (adjacent CJK character + full-width space `\u3000`) vs. `"TL Note: test"`.
   - **Legacy Ambiguity:** In Python 3, `\b` and `\s` are Unicode-aware by default (`re.UNICODE`), meaning `\u3000` matches `\s`, and CJK characters count as `\w` (so `あTL` has **no** word boundary `\b` before `TL`!). In JS/Rust/PCRE with ASCII defaults, `\b` and `\s` behave differently.
   - **Proposed Conformance Outcome:** Pin `XU003` / `TL_NOTE_LEAK` normatively to **explicit ASCII semantics** (or explicitly specify Unicode `\s`/`\w` with exact test vectors in `conformance_vectors.json` covering `"あTL Note:"`, `"TL\u3000Note:"`, `"XTL Note:"`, and `"tl  note:"`). Any normalization (e.g., NFKC) used for matching MUST be read-only and MUST NEVER mutate the preserved output string.

### Area D — Normative Contract & Session Snapshot Drift

8. **Counterexample D1: Frozen `LedgerItem` vs. Live Engine State**
   - **Scenario:** Masking runs at $T_0$, producing frozen `LedgerItem(spelling, slot)`. Before verification at $T_1$, the consumer reloads glossary data or toggles a policy flag (e.g., `avoid` list or `self_ref_style` override).
   - **Legacy Behavior:** Verifier reads live engine `self_ref_style`/`members`/`avoid`, causing inconsistent verification against the $T_0$ ledger.
   - **Proposed Conformance Outcome:** Bind every session to an immutable tuple `(glossary_sha256, contract_version, profile_id)` and an immutable in-memory snapshot of the parsed glossary. If the underlying file changes on disk, verification either uses the pinned $T_0$ snapshot or explicitly invalidates the ledger and requires re-masking.

### Area E — Stable ID Lifecycle

9. **Counterexample E1: Replacement Cycle & Non-Terminal Chain**
   - **Scenario:** Entry `A` (`deprecated`, `replaced_by: B`) and Entry `B` (`deprecated`, `replaced_by: A`); or `A -> B` (`deprecated`, `replaced_by: C`) where `C` is missing or also `deprecated`.
   - **Legacy Behavior:** Validator rejects many active references to deprecated entries, but does not explicitly detect cycles or enforce that `replaced_by` chains terminate at an `active` entry.
   - **Proposed Conformance Outcome:** Validator enforces: (1) acyclic `replaced_by` graph, (2) every `replaced_by` target exists and resolves to an `active` terminal entry (preferring direct 1-hop resolution), (3) zero active aliases/members/voices/units pointing to deprecated IDs.

---

## 4. Minimal Alternatives Matrix

| Decision | Tier 1: Docs-Only Hardening | Tier 2: Compatible Data / Validator Adjustments | Tier 3: Explicitly Versioned Behavioral Change (`v3.1` / Profile) | Tier 4: Schema-Breaking (`v4`) | Recommended Sequencing |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A — Identity** | Document overrides as display-only. *(Insufficient: leaves runtime tie-breaking non-deterministic)* | Validator rejects equal-priority `(surface, context)` overlaps. | Normative **abstain-on-tie** + occurrence-level speaker context in `CONTRACT.md` (`profile: v3-strict`). | Split collab `entry_id`s & restructure overrides. *(Unnecessary now)* | **Tier 1 + Tier 2 + Tier 3** now; defer Tier 4 unless collab collisions multiply. |
| **B — Self-ref & Verification** | Document legacy `first_person` default & syntax vs. semantics split. | Backfill `self_ref_style` incrementally only with verified JP evidence. | Add `waiver_source` metadata (`default_unverified` vs `explicit`) to verifier output. | Make `self_ref_style` required in schema. *(High churn: 133 entries)* | **Tier 1 + Tier 3** (non-breaking verifier metadata); **Tier 2** incremental backfill. |
| **C — Regex Trust** | Warn consumers not to trust external regexes. *(Unsafe)* | Validator enforces allowlist of rule IDs & exact canonical pattern string. | Consumers bind `TL_NOTE_LEAK` to local fixed implementation; reject unknown/modified rules. | Replace regexes with declarative AST/DSL in schema. *(Over-engineered for 1 rule)* | **Tier 2 + Tier 3** immediately. |
| **D — Contract & Vectors** | Write `CONTRACT.md`. | Add `conformance_vectors.json` + offline runner + CI `paths:` update. | Formalize profile negotiation (`core-v3` vs `misora-ruby-v3`) & session snapshot tuple. | Shared runtime library / CLI distribution. *(Violates independent deployability)* | **Tier 1 + Tier 2 + Tier 3** as the lock artifact. |
| **E — ID Lifecycle** | Document tombstone / non-reuse policy. | Validator adds cycle detection, active-terminal check, voice/alias/member integrity. | Add optional CI trusted-base diff script to prove historical non-reuse across commits. | Mandatory cryptographic tombstone ledger in `glossary.json`. *(Overkill)* | **Tier 2** now; **Tier 3** (CI diff) deferred until first real deprecation. |

### Why No Schema Bump (`v4`) Is Needed
All five disputed decisions can be resolved cleanly within `glossary.schema.json` v3:
- **A, C, D, E** are behavioral, validator, or contract-specification gaps, not JSON shape deficiencies.
- **B** does not require making `self_ref_style` mandatory in the schema because the verifier can distinguish omitted vs. explicit fields at runtime.
- **Trigger for an unavoidable `v4` bump:** A schema bump would only become unavoidable if (1) `overrides` must be structurally replaced by a multi-keyed identity graph, (2) `forbidden_rhs_patterns` expands into a general-purpose declarative rule engine, or (3) `self_ref_style` is made a hard schema-required field. None of these are justified today.

---

## 5. Cross-Consumer Impact & Sequencing

| Consumer | Impact of Recommended Contract | Safe Parallel Work | Actual Blockers |
| :--- | :--- | :--- | :--- |
| **PriconneRe-TL** (Upstream) | Adds `CONTRACT.md`, `conformance_vectors.json`, conformance runner, validator hardening (A/C/E), and CI `paths:` updates. Zero breaking changes to `glossary.json` v3 data. | Validator hardening for E (cycles/terminals); drafting `CONTRACT.md` and independent vectors for 5 tags / 10 slots / protected spans / XU003. | Owner sign-off on A (abstain-on-tie), C (exact ASCII vs. Unicode `XU003` flags), and D (profile names). |
| **Misora-Editor** (Stage 1 Plugin) | Consumes v3 glossary via offline-verified contract; implements local allowlisted `TL_NOTE_LEAK` and immutable session snapshot `(digest, contract_version, profile_id)`. Declares explicit profile differences for full ruby & bracket-adjacency. **No CSIF/nonce/Undo/UI fields leaked upstream.** | UI/plugin plumbing, immutable session snapshot wrapper, local `XU003` implementation, and ruby/bracket-adjacency unit tests. | **Blocked on contract lock for A, C, and D** (abstention semantics, regex allowlist/flags, and normative vector suite). **Not blocked by B or E.** |
| **Leave-it-to-Mimi** (v2 Loader) | **Zero impact.** Mimi's pinned v2-only fail-closed loader remains completely isolated and unaffected by v3 contract/validator hardening. | All existing v2 extraction workflows continue untouched. | None for v3 contract lock. Mimi v3 adoption is a separate future milestone. |

---

## 6. Strongest Counterargument to the Lead Proposal & Owner Decisions

### Strongest Counterarguments (Adversarial Challenge)

1. **Against Lead's Proposal on A (Deferring Collab Entries):**  
   Documenting `overrides` as "display-only" is a **social contract, not a technical guardrail**. Because `1108` and `1130` are already overloaded in `glossary.json`, any future contributor or consumer who ignores `CONTRACT.md` will still silently conflate GuP Maho (`139301`) with Priconne Maho (`1108`). *Counter-position:* If collab characters ever gain dialogue-level glossary needs, minting distinct canonical entries early is cheaper than untangling downstream consumer assumptions later. However, for Stage 1, enforcing **abstain-on-ambiguity** is the smallest durable defense.
2. **Against Lead's Proposal on B (Keeping Silent `first_person` Default):**  
   Treating 133 unaudited entries as `first_person` silently suppresses real third-person/mixed self-reference errors for 92% of the cast. *Counter-position:* While flipping all 133 entries at once without JP evidence is reckless, **silently waiving them without telemetry is also a defect**. Distinguishing `default_unverified` from `explicit_first_person` in verifier output is the minimal compromise.
3. **Against Lead's Proposal on C (Hardcoded Allowlist):**  
   A hardcoded allowlist means adding a second forbidden RHS rule later requires coordinated code releases across `PriconneRe-TL` and `Misora-Editor`. *Counter-position:* That friction is a **feature, not a bug**—it is the exact cost of a safe trust boundary without shipping a sandboxed regex engine. Given there is only one rule (`TL_NOTE_LEAK`) today, an allowlist is strictly superior to a generalized interpreter.

### Remaining Uncertainties Requiring Owner Decision

1. **Direct Source Verification:** Because this review had no live read access to the pinned commits, the Lead must verify exact line anchors in `glossary_placeholder.py`, `validate_xunity.py` (specifically `re.ASCII` vs. `re.UNICODE` on `XU003`), and `Misora-Editor`'s `ngui_tags.py` before locking `conformance_vectors.json`.
2. **Tie-Breaking Policy (A):** Does the Owner approve **strict abstention** on equal-priority surface ties (breaking any implicit reliance on JSON input order)?
3. **XU003 / `TL_NOTE_LEAK` Semantics (C):** Should the normative boundary for `\b` and `\s` be **ASCII-only** (portable across Python/JS/Rust) or **Python Unicode**?
4. **Verifier Metadata (B):** Does the Owner approve adding non-breaking `waiver_source` (`default_unverified` vs. `explicit`) to verifier outputs, or should `v3.0` remain strictly silent on omitted `self_ref_style`?
5. **Profile Naming (D):** Confirm the exact profile identifiers (e.g., `v3-core` vs. `v3-misora-ruby`) so Misora's ruby and bracket-adjacency differences are explicitly versioned and never silently diverge from upstream.