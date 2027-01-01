# Wave 0 · CI, release routing and live ADV spacing

[Marathon rules](2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) · [Live case](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md) · [Next wave](2027-01-01_Wave1_Core_AST_Bundle_CAT_ADV_Plan.md) · [Ledger](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md)

2027-01-01 · Rev 5 · Misora v1.6.9 at `8ced16c5a67a` · Resolve the existing branch first. Apply the roadmap's scope and stop rules. Cases below belong to the single final gate. This plan grants no execution authority.

## Entry and scope

Reconcile the incoming patch package by package. The inspected local patch already has `test_tier`, soft prose limits, recursive indexing changes and spacing helpers. Treat each as inherited work awaiting review. Preserve existing user changes, even where this plan recommends a different policy. Escalate conflicting policy before changing it.

| Package | Ledger IDs | Owner and acceptance at the final gate |
|---|---|---|
| W0a · P0 first | S15-B01, S15-B06, S15-B11, S15-B12 | `.github/workflows/ci-headless.yml`. Measure both docs against 8,192 B for AGENTS and 15,360 B for PROJECT_STATE. Prefer fitting the budgets while retaining required guidance. Record explicit approval for a hard-to-soft change if retained. Keep JSON, assets and bytecode checks strict. Compile `.github/scripts/*.py` too. Create `td04-temp` before use on both OSes. Only an explicitly permitted missing Tk dependency may skip the Tk import, with a visible reason. Unrelated import errors must fail. |
| W0b · Tier routing | S15-B02, S15-B03 | `tests/run_tier.py`, CI and `.github/workflows/release.yml`. Exercise the classification matrix below and verify the effective tier in both release paths. Keep `contents: read` for CI, the module runner, and the no-artifact-upload contract. |
| W0c · Live repair | LIVE-B01 | `core/word_wrap.py`, `core/__init__.py`, `core/bundle_integrity.py`, `core/story_apply.py`, `core/story_qc.py`, `ui/kernels/word_wrap_kernel.py`. Use the same boundary evidence for diagnosis and repair. Prove the exact sequence below in both workflows. |
| W0d · Hygiene | S15-B05, S15-B07 | `.gitignore`, `tools/generate_symbol_index.py`, `tests/test_architecture_guard.py`. Fix broken comment and ignore only intended OS and build products. Check a normal INI stays visible and tracked release inputs remain tracked. Reconcile `:(glob)core/**/*.py` and recursive enumeration with the existing guard. Include direct and nested tracked modules, exclude scratch files. Generate only at the final gate. |
| W0e · Release helpers | S15-B09, S15-B10 | `tools/release/__init__.py`, `tools/release/release_notes.py`, `tools/release/misora_announce.py`. Share tested version parsing. Keep DEC-31 three-part public versions. Separate historical tag recognition from publish eligibility. Reject malformed, suffix and fourth-component candidates for publication. No broader version policy without approval. |
| W0f · Documentation | S15-B04 | Reserve for final Chores. Reconcile `PROJECT_STATE.md`, `AGENTS.md` and `docs/project/TEST_DEBT.md` with actual version, tier routes, dates and observed results. Keep historical evidence pinned. No premature success claims. |
| Quarantine | S15-B08 | ADJ-06. Backup workflow already uses the correct commit SHA. Leave it alone. |

## Review the inherited diff first

These are observations of the uncommitted Wave 0 tree on 2027-01-01 at parent `8ced16c5a67a`. Recheck against the accepted patch. No runtime result is implied.

| Check | Observed in the working tree | Action before accepting the checkpoint |
|---|---|---|
| W0a | Local AGENTS and PROJECT_STATE measured 5,880 and 13,969 bytes respectively. The workflow now issues prose warnings. | Both fit the previous limits locally. Verify checkout sizes on both runners. Resolve gate policy independently of fitting the docs. Keep required project rules. |
| W0c | `glued_adv_boundaries` considers an edge if either UID is bound. `inject` then appends to the left record and adds its UID. | Trace whether right-only binding is reachable. Include left-only, right-only, both and neither. For a right-only translation next to a Latin literal, prove the left bytes and membership stay unchanged. Record a safe refusal if repair is ambiguous. |
| W0e | `test_version_and_tag_formats` expects the reader to accept 1.6.10.1 and 1.7.0-rc1. The workflow uses the reader to form a release tag. | Keep compatibility tests for historical reading. Verify a distinct publication check before tag creation or get an explicit version-policy decision. |

## W0b · Classification oracle

- Tier 2 for root `__init__.py`, `misora.py`, actual `core/mecab/` children, `core/search_engine.py`, `core/inject_workflow.py`, release workflow and symbol generator. Audit the obsolete `core/mecab_` and `core/atlas_` prefixes against live owners. Preserve actual plugin routing.
- Tier 1 for `requirements*.txt` before suffix fallback. Docs and assets alone retain Tier 0 smoke. Mixed diffs choose the highest required tier regardless of order. Keep the conservative fallback on unknown diff or missing base.
- Pass a string `test_tier` from reusable `workflow_call` to the runner, default auto. Force `"2"` in `manual_ci`. Confirm release metadata alone selects Tier 2, even when a docs-only index commit follows in the same PR. Inspect the event's full comparison range. A docs-only run on the last commit cannot certify a release.

## W0c · One boundary contract

1. Replay ADV PRINT [345] “We're counting on you”, SE [346], PRINT [347] “again this year too♪”, then TOUCH. Both PRINT arguments remain distinct. Visible English must join as “you again” with one space. Preserve SE, order, UIDs, speaker and TOUCH. Never join across boxes.
2. Resolve adjacent visible segments in record order. Use current bound arguments after translation and the original pair by stable identity. A snapshot of stale segment text can hide this failure. Use `needs_inter_segment_space` consistently across `missing_space_edges`, `glued_adv_boundaries` or their accepted equivalents. Ignore zero-width formatting for inspection, preserve its bytes. Protect existing space, CR/LF, literal backslash-n, custom breaks, empty sides, CJK, contractions, punctuation, hyphens and intentional source splits. Include tag-wrapped words and placeholders.
3. In `inject`, after binding and before continuation insertion or serialization, allow changes only to authorized translated slots. A modified neighbor alone does not authorize editing the other UID. If a safe owned edge cannot be established, surface the unresolved finding. Keep originals and unselected arguments identical. Compiled QC must catch a deliberately re-glued result.
4. In integrity and desktop revert, handle already-glued text without requiring an existing wrap. Count affected boxes separately from repaired edges, preserve Health defaults and tuple callers, and record one undoable desktop change. Missing original or ambiguous split requires conservative reporting. Do not flatten ordinary offline dialogue. A second pass must change zero edges and create no undo item.

## Evidence to transfer

Use existing `tests/test_release.py`, `tests/test_v162_integrity_and_translation_inspection.py` and `tests/test_story_workflow_headless_contract.py`. Respect pins in `tests/test_mecab_ruby_headless_contract.py`. For S15-OP03 pair an ordinary date such as 2027-02-01 with the actual birthday 2027-04-05 and assert distinct context selection. Simulate a missing webhook, success, malformed retry header, persistent HTTP 429 and HTTP 500 or timeout. At most two retries on explicit 429 only, with bounded 0.5–10 s delay. Never duplicate an uncertain send. Use fakes only.

Hand W1 the exact boundary predicate and W3 the selection and QC contract. Carry budget approval, tier evidence, real-client confirmation and W0f forward as separate pending items.
