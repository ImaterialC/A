# Wave 0 implementation review against Rev 5

2027-01-01 · Misora Editor · Local working tree · **HOLD Wave 1** · Runtime verification **UNVERIFIED**

[Wave 0 plan](../../Plans/2027-01-01_Wave0_v1610_Implementation_Plan.md) · [Roadmap](../../Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) · [Wave 1 entry](../../Plans/2027-01-01_Wave1_Core_AST_Bundle_CAT_ADV_Plan.md) · [Live evidence](2027-01-01_V169_Master_Ledger_B_Core_Seg07_to_Seg11.md) · [CI ledger](2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md)

**Decision update · 2027-01-01.** The owner accepted the risk of accidental word splits during offline ADV Revert. Finding 1 is no longer a blocker on that basis. Four high-priority findings remain open (2–5), along with the W0a budget decision. This amendment changes the acceptance criteria for the original snapshot. No implementation or runtime result is implied.

## Revised disposition

### 1. Accepted heuristic risk · LIVE-B01 · Offline ADV Revert

- `core/bundle_integrity.py:113–121, 284–325, 661–670, 782–795`. When pristine lookup fails, or either slot key is missing, the source comparison cannot veto the candidate. The same pair can raise Health, enable Revert All through `Health.can_revert_wrap` and cause a write. The new test at `tests/test_v162_integrity_and_translation_inspection.py:210–237` explicitly expects two repairs and file replacement without a pristine source.
- `ui/kernels/word_wrap_kernel.py:572–611`. Desktop Revert checks only the unwrapped current strings. Even with no wraps, unchanged `some` + `thing` becomes `some thing`. With an aligned pristine `some` + `thing`, installed integrity suppresses this exact edit. The box-level snapshot at line 479 does not establish original segment boundaries.
- The older offline fallback at `core/bundle_integrity.py:767–780` also unwraps ordinary dialogue with the default `flatten_all=False`. This is the existing W1b S08-B07 overlap. W0 adds a new route into it when one suspicious pair makes a whole bundle eligible. The exception covers the separator alone. W1b retains the ordinary offline dialogue fix.

**Revised assessment.** Follow the [W0c offline decision and examples](../../Plans/2027-01-01_Wave0_v1610_Implementation_Plan.md#offline-adv-revert). Keep the positive offline test and backup assertion. Without CDN, automatic English spacing and the possible `some thing` false positive are accepted. A known original split still wins. Source mismatch, edits outside selection and flattening unrelated dialogue remain outside the decision.

**Implementation gap.** `core/word_wrap.py:508–524` returns early on existing whitespace. This avoids adding another space but leaves `"you "` + `" again"` doubled. Both Revert paths still need boundary-only normalization and corresponding Health coverage. Verify one existing space is unchanged, preserve formatting and exercise aligned-source protection separately. This work remains in W0c.

## Open high-priority findings

### 2. High · LIVE-B01 · A right-only binding can write the left argument

`core/story_qc.py:341–358` skips a pair only if both UIDs are absent. `core/story_apply.py:61–83` always appends to the left and adds its UID. With unbound `you` followed by bound `再び` translated to `again`, the current pair passes the Latin check, while the original pair ends in CJK on the right. The function writes `"you "` into the unbound slot and returns both UIDs.

**Reachability.** This is a static counterexample at the `inject` interface. `core/story_packet.py:117–135, 332–405` normally enumerates both nonblank PRINT arguments, including Latin literals. I found no evidence that a standard full packet omits this left word. The partial-input contract still fails. PA-04 currently skips multi-segment boxes at `core/story_apply.py:103–113`. No downstream split or live corruption is claimed.

**Required change.** Track ownership by record and argument independently from original text. For a right-only selection, preserve the left argument and UID membership exactly. Repair only a proven, authorized edge or surface an unresolved finding. Exercise left, right, both and neither with exact argument and UID-set assertions.

### 3. High · LIVE-B01 · Compiled QC has a narrower rule than repair

`core/word_wrap.py:504–535` and `core/story_qc.py:341–358` inspect visible tokens. At `core/story_qc.py:586–592` a second filter requires **each** token to match one ASCII letter or digit. For a source pair in Japanese, `Hello!` + `Let's go!` qualifies for repair by the new test at `tests/test_v162_integrity_and_translation_inspection.py:198–209`. A compiled re-glue of the same pair is silently skipped by this check. The same mismatch applies to `{playername}` + `again` and `…` + `Next`. Placeholders are atomic in `core/ngui_tags.py:26`.

**Required change.** Decide eligibility once and consume it in injection, Health, desktop and compiled QC. Keep source-split suppression and unresolved ownership explicit. For each positive case deliberately remove just the separator after serialization and require `glued_multisegment_boundary`. Keep negative controls for whitespace behind tags, literal and custom breaks, CJK, contractions, punctuation, hyphens and untouched boxes.

### 4. High · S15-B02 · Automatic release can consume a smoke-only result

`.github/workflows/ci-headless.yml:47–50, 153–155` fetches full history and uses the PR base or push `before`. `tests/run_tier.py:165–193` takes the maximum across the diff. A version bump followed by an index commit in **one** normal PR or push therefore selects Tier 2. Manual `release.yml:35–39` explicitly requests `"2"`.

The automatic path at `.github/workflows/release.yml:41–77` checks the upstream push, repository, branch, conclusion and SHA, but has no tier evidence. Consider a version push blocked by stale N-4 followed by a separate index-only push. On the second push only documentation differs, so Tier 0 can succeed while the version remains untagged. That SHA is eligible to build and publish. Missing or zero base can also fall back to `HEAD~1` only, and an unreadable diff resolves to Tier 1. These are static paths, not observed hosted runs.

**Required change.** Require Tier 2 for the exact untagged candidate on the automatic path too. One option is to force Tier 2 in push CI when a valid release version lacks a tag. Preserve ordinary docs-only smoke when no release is pending. Cover both commit arrangements, missing base, unknown diff, mixed order and manual dispatch. Keep read-only CI permissions and avoid an artifact handoff. Correct the stale “version-only” Tier 0 message at `tests/run_tier.py:235–239`.

### 5. High · S15-B09 · Historical versions are publishable

`tools/release/__init__.py:8–20` shares an expanded pattern with `tools/release/release_notes.py:11–14`. `tests/test_release.py:47–57` accepts `1.6.10.1` and `1.7.0-rc1` as repository versions. `release.yml:72–77, 133–145` directly derives the tag and supplies it to `gh release create`. Neither tag existence nor the EXE checksum enforces DEC-31.

**Required change.** Preserve historical lookup. Require exactly one valid three-part public version before emitting a tag, building release metadata or publishing. Test three-part success, fourth component, RC, malformed and duplicate assignments through the publication entry point. The current `1.6.10` is valid. Carry it forward once.

## Package reconciliation

All 13 primary IDs are accounted for. Status describes static implementation. Runtime verification remains **UNVERIFIED** for all applicable rows.

| Package | ID | Disposition and remaining work |
|---|---|---|
| W0a | S15-B01 | **HOLD policy.** Local `AGENTS.md` is 5,880 B and `PROJECT_STATE.md` is 13,969 B. Both fit Rev 5 limits of 8,192 and 15,360 B, even the former 6,144 B AGENTS limit. `ci-headless.yml:97–101` changes both hard limits to warnings. No approval found in the reviewed material. Retain hard limits or record the owner's specific approval. Measure actual checkouts on both runners later. |
| W0a | S15-B06, S15-B11, S15-B12 | **IMPLEMENTED.** Tracked `.github/scripts/build_gemini_index.py` enters compilation. Both runners prepare `td04-temp` before Step D. Only named missing `tkinter` or `_tkinter` imports earn a notice. Other import errors propagate. JSON object, assets and bytecode checks remain. |
| W0b | S15-B02 | **HOLD.** Manual routing and normal version diffs corrected. Close finding 4. |
| W0b | S15-B03 | **IMPLEMENTED.** `tests/run_tier.py:101–162` covers root version, app, MeCab directory, search, injection, release workflow and generator. `core/mtl_` still matches real ATLAS plugins. Requirements basenames precede suffix fallback. 37 suite names remain registered. Read permission, module invocation and no CI upload match `tests/test_mecab_ruby_headless_contract.py:1229–1239`. |
| W0c | LIVE-B01 | **HOLD.** Findings 2–3 remain open. Finding 1 is accepted for offline Revert. Duplicate-space normalization remains pending. Live arguments, per-box grouping, source mapping, defaulted Health field, metric unpacking and segment-aware undo delta are present. The exact regression remains uncovered. |
| W0d | S15-B05 | **IMPLEMENTED with scope check.** `.gitignore:7–10, 43–47` fixes the comment and removes blanket INI exclusion. `git check-ignore -v` matched desktop metadata and build outputs, left `app.ini` visible. All six `tools/release/` inputs remain tracked. Review global `*.exe` and `*.spec` exclusions if future inputs live outside output folders. |
| W0d | S15-B07 | **IMPLEMENTED with evidence gap.** `tools/generate_symbol_index.py:26, 48–85, 155–158` pairs recursive pathspecs with traversal and a pre-render dirty/untracked/ignored guard. Git matched direct `core/word_wrap.py` and all three nested samples. `tests/test_architecture_guard.py:95–105` asserts nested positives only and separately tightens the MRO check. Confirm direct inclusion and scratch rejection, including ignored directories. Keep the MRO assertion change explicit in scope. |
| W0e | S15-B09 | **HOLD.** Finding 5. |
| W0e | S15-B10 | **IMPLEMENTED with evidence gap.** `tools/release/misora_announce.py:97–143` bounds the delay to 0.5–10 s, allows at most two retries for explicit 429, warns on missing webhook and avoids retrying 500 or uncertain transport failures. Add the cases below. |
| W0f | S15-B04 | **DEFERRED.** Existing candidate changes in `__init__.py`, `AGENTS.md`, `PROJECT_STATE.md`, `docs/project/TEST_DEBT.md` and `CHANGELOG.md` predate review. State explicitly leaves QA open. Treat the changelog as draft. Reconcile final date, policy and outcomes once during Chores. |
| Quarantine | S15-B08 | **QUARANTINE / ADJ-06.** `.github/workflows/backup-to-gdrive.yml:41–42` already binds the correct commit SHA and message. No diff. |

## Evidence still to author or transfer

1. **Live replay.** `tests/test_story_workflow_headless_contract.py:2102–2131` round-trips two adjacent PRINTs and exercises bypass QC. Include the actual shape in injection and both revert paths. Use [345] PRINT “All Three” / “We're counting on you”, [346] SE, [347] PRINT “All Three” / “again this year too♪”, [348] TOUCH. SE 8 is outside `DEFAULT_BREAKER_IDS`, TOUCH 10 closes the box (`core/story_ast.py:36–45, 394–417`). Assert two distinct arguments, one visible space, preserved command payloads, speaker, order and in-memory UIDs. Compare reopened wire content and layout. Add a following box to rule out cross-TOUCH edits.
2. **Repair and undo.** `tests/test_v162_integrity_and_translation_inspection.py:198–254` covers edge samples, a mock save and one desktop delta starting with a newline. Add a no-wrap desktop case, one box with two repaired edges, undo/redo restoring exact segments, second pass with zero writes and no new undo entry, and the offline, aligned-original and duplicate-space cases in the revised W0c plan. The current installed no-change path raises at `core/bundle_integrity.py:791–792`. Define and assert the safe no-op outcome without reporting another repair.
3. **Operator feedback.** The installed result exposes `fixed_glued_boundaries`, but `ui/dialogs/bundle_audit_common.py:65–85, 490–502, 692–710` and `core/story_launcher.py:1876, 1936, 2089–2092` omit it. An operation limited to spacing can show zero for every listed repair counter. Desktop `word_wrap_kernel.py:611, 761–768` reports an unwrapped box without counting repaired edges. Transfer these consumers to their owners and confirm scope before edits. Keep affected boxes distinct from repaired edges.
4. **Release fakes.** `tests/test_release.py:34–96` now checks ordinary context intros, successful recovery, persistent 429, 500, OS error, timeout and invalid destination. Restore the paired 2027-04-05 birthday assertion alongside 2027-02-01 for S15-OP03. The context intro and calendar event are independent. Include both webhook variables absent, direct success, malformed Retry-After, missing delivery ID and no replay after uncertain sends. No real webhook. Add the range and publication cases above.

## Reviewed paths

All paths are relative to the local Misora checkout. Shared owners are listed once.

- CI and routing — `.github/workflows/ci-headless.yml`, `.github/workflows/release.yml`, `tests/run_tier.py`.
- ADV — `core/__init__.py`, `core/word_wrap.py`, `core/story_apply.py`, `core/story_qc.py`, `core/bundle_integrity.py`, `ui/kernels/word_wrap_kernel.py`, `tests/test_story_workflow_headless_contract.py`, `tests/test_v162_integrity_and_translation_inspection.py`.
- Hygiene — `.gitignore`, `tools/generate_symbol_index.py`, `tests/test_architecture_guard.py`.
- Release — `tools/release/__init__.py`, `tools/release/release_notes.py`, `tools/release/misora_announce.py`, `tests/test_release.py`.
- Candidate metadata — the five files listed in W0f.

## Checkpoint and next decision

- **Original audit input.** [Rev 5 at bb6d088](https://github.com/ImaterialC/A/commit/bb6d0889cc0215dcd6b7df651f7a4bb83cd9f59f). Misora branch `fix/v1610-wave0-ci-youagain-hygiene`. HEAD, merge base and remote main all [8ced16c5a67a0bab8b144685a136009941e8a8e9](https://github.com/ImaterialC/Misora-Editor/commit/8ced16c5a67a0bab8b144685a136009941e8a8e9). The reviewed working tree contained 23 unstaged paths, zero staged or untracked, +389 / −101. Line references above address this local diff. The public open-PR listing returned an empty array. No matching remote `fix/v1610*` branch or local/remote `v1.6.10` tag was found.
- **Patch identity.** SHA-256 of `git diff --binary --no-ext-diff HEAD` is `7beb23666853124e7407ea228c87c044fd8be8b3e7eaa15692d08f2d411f5973`. Raw file identity is `3941a9effae3f190874c1891944b5b536cb6f88c2614886d98e187249242f68c` from hashing each path, NUL and 32-byte file SHA-256 concatenated in Git diff order. `git diff --check HEAD` passed. No source changes, compilation, suite execution, index generation, live-client exercise, bundle writes, builds or announcements during review.
- **Before W1.** The W0 owner must close findings 2–5, complete W0c separator normalization and settle the W0a budget decision. Include focused regression cases, exceptions and authorized scope in the coding handoff. No accepted W0 handoff or checkpoint was identified in the inspected Misora hub. This review identifies the uncommitted patch only. The integrator should recheck the resulting diff, record the accepted identity, and pass boundary behavior to W1 and selection/QC to W3. Preserve unrelated work. On drift, stop the affected path and reconcile against the last accepted parent. Never discard the inherited patch.
- **After W5.** Run the [single final gate](../../Plans/2027-01-01_Wave5_Desktop_GUI_And_Final_Gate_Plan.md#final-gate), including W0f, both workflow paths, platform smoke, Tier 2, N-4 generation and parity, and real-client confirmation. No per-wave green result is inferred. To roll back the offline decision in both documents, revert the amendment commit in A.
