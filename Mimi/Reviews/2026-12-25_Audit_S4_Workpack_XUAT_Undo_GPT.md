# Segment 4 Adversarial Audit — Glossary Masking, Workpacks, BossDesc Rev 4, XUAT Export and Undo

**Audit date:** 2026-12-25  
**Project:** Leave-it-to-Mimi  
**Scope:** Segment 4 only  
**Source:** User-supplied archive, extracted as a read-only audit copy  
**Target:** ImaterialC/A — main  
**Source revision:** Not identifiable from the supplied archive. The archive is not a Git checkout and contains no usable .git metadata.  
**Runtime:** Linux sandbox, Python 3.12-compatible environment. PowerShell/.NET host checks were excluded as requested.

## Executive assessment

Segment 4 has good coverage around the normal path: focused tests pass for glossary v4, the XUAT codec and lookup forms, BossDesc Rev 4 formatting, export ownership/indexing, template-regex checks and worker protocol. I did not reproduce a general failure of the seven validation gates, BossDesc slot expansion, unique section headers, or authority selection.

There are, however, material defects at integrity boundaries and during recovery. The most important are:

1. A worker auto-swap helper does not use the glossary engine's full protected-span grammar and rewrites markup attributes such as URL and ruby targets.
2. Import can proceed without the per-workpack Assignment ledger. In that case the restoration/token-count check is skipped, and deleting a glossary token can pass the seven-gate validator.
3. Local Assignment state is trusted after parsing without validating its own schema/hash/binding metadata or rederiving its canonical ledger. Altering the stored translation changes what token restoration emits.
4. The XUAT codec cannot round-trip a literal uppercase %3D; export can write a line whose decoded RHS has changed, including from already-reviewed translations.
5. Full undo is not safely resumable after a crash partway through file restoration.
6. --reconcile-missing records a missing, previously managed destination as newly created; undo then deletes its pre-existing ownership row.

The other confirmed issues are lower severity: regex ordering can put a broad wildcard before a more-specific literal pattern, and warning-review acknowledgement display data can be altered without invalidating the acknowledgement. A static anti-drift gap also exists: prompt_sha256 is stored and shape-checked but is not checked against the prompt file at import/manifest validation.

**Overall verdict:** Do not treat Segment 4 apply/undo as crash-safe or the local Assignment file as integrity-protected. The standard path is substantially tested, but the defects below warrant fixes and regression tests before relying on the pipeline for unattended batch apply/recovery.

## Findings summary

| ID | Severity | Confidence | Finding |
|---|---|---|---|
| S4-01 | Medium | Reproduced | Auto-swap rewrites protected URL/ruby/size markup attributes |
| S4-02 | Medium | Reproduced | Missing local Assignment ledger disables token-count/restoration enforcement |
| S4-03 | Medium | Reproduced | Tampered local Assignment ledger can inject arbitrary restored EN text |
| S4-04 | High | Reproduced | Literal uppercase %3D is lossy through export/parse |
| S4-05 | Medium | Reproduced | --reconcile-missing followed by undo deletes a pre-existing managed-file row |
| S4-06 | High | Reproduced | Interrupted full undo is not safely retryable/recoverable |
| S4-07 | Medium | Reproduced | Regex specificity ordering can prioritize wildcard over literal pattern |
| S4-08 | Low | Reproduced | Warning acknowledgement display records are not integrity-bound |
| S4-09 | Low | Static contract gap | prompt_sha256 is persisted but never compared to prompt contents |

Severity is impact-oriented, not an exploitability rating. Several findings require a missing/corrupted local artifact or a rare source string; confidence is high because the described behavior was directly reproduced.

---

## Confirmed and reproduced defects

### S4-01 — Auto-swap rewrites markup attributes that should be protected

**Severity: Medium**  
**Confidence: Reproduced**

**Code path**

- src/mimi/ops/protocol.py:117-126 defines the worker protocol's protected-span regex.
- src/mimi/ops/protocol.py:676-700 splits protected and unprotected spans and applies glossary substitutions to the unprotected pieces. The substitution callback is around lines 680-685 and the split/apply loop around lines 687-695.
- The glossary engine has a broader structural-span grammar in src/mimi/glossary/placeholder.py:34-46, which includes ruby, URL, size, newline and encoded-equals forms.

The worker auto-swap protected grammar does not include all structural forms recognized by the glossary engine. In particular, the URL target, ruby target/annotation and bracketed size value remain eligible for substitution. The glossary can therefore rewrite control/metadata rather than only translatable text.

**Sandbox reproduction**

Run from the repository root with PYTHONPATH=src:

    from mimi.ops.protocol import _apply_glossary_auto_swap

    term = {
        'jp': 'ジオ',
        'en': 'Gio Gehenna',
        'matched_surfaces': ['ジオ'],
        'swap_avoids': [{'bad': 'Gio'}],
    }

    samples = [
        '[url=Gio]Open link[/url]',
        '[rub:Gio]Ruby body[/rub]',
        '<rub=Gio>Ruby body</rub>',
        '[size=Gio]text[/size]',
        '<size=Gio>text</size>',
    ]

    for sample in samples:
        print(_apply_glossary_auto_swap('ジオ', sample, [term]))

Observed output:

    [url=Gio Gehenna]Open link[/url]
    [rub:Gio Gehenna]Ruby body[/rub]
    <rub=Gio Gehenna>Ruby body</rub>
    [size=Gio Gehenna]text[/size]
    <size=Gio>text</size>

The first four outputs demonstrate that protected metadata is modified. The <size=...> sample is not rewritten by this particular helper path, but the bracketed size form is.

**Impact**

Substitution can invalidate URL targets, ruby annotations, layout/style values or game-specific markup. A translation may look superficially correct while carrying damaged control data into the game. It also creates inconsistent behavior: the glossary masking/restoration layer and auto-swap disagree about which spans are structural.

**Recommendation**

Use one shared structural-span lexer/tokenizer for glossary masking, auto-swap and worker-side replacement. Do not maintain independent regex lists. Add tests asserting byte-for-byte preservation of all markup metadata for [url=...], [rub:...], <rub=...>, [size=...], rich tags, escaped equals and newline boundaries.

### S4-02 — Import silently skips Assignment enforcement when the local ledger is absent

**Severity: Medium**  
**Confidence: Reproduced**

**Code path**

- src/mimi/ops/collector.py:495-503 and 517-523 pass an Assignment directory to the importer in ordinary full/partial collection flows.
- src/mimi/workpack/importer.py:801-817 loads the local Assignment only when the expected per-pack file exists. A missing file leaves local_assignment as None; import is not rejected.
- src/mimi/workpack/importer.py:835-857 invokes Assignment.finish() only when a local Assignment object was loaded.
- src/mimi/glossary/placeholder.py:582-618 performs expected token-count/required-token checks when finish() runs.
- src/mimi/workpack/validator.py:169-197 rejects leaked glossary tokens and malformed/unexpected bracket placeholders, but cannot detect a required token that has been removed completely.
- The importer continues through seven-gate validation/promotions at src/mimi/workpack/importer.py:889-930.

**Sandbox reproduction**

The following synthetic glossary rule marks ジオ as a required named-character canonical term and treats Gio as an avoid form. With the Assignment present, removing the token causes finish() to hold. Running the normal validator on the token-free alternative text succeeds:

    from pathlib import Path
    from tempfile import TemporaryDirectory

    from mimi.glossary.assignment import Assignment
    from mimi.glossary.staged import ActiveGlossaryV4
    from mimi.xuat.codec import escape_xuat_field
    from mimi.workpack.validator import validate_translation
    from mimi.config import ValidationConfig
    from mimi.extract.text_utils import sha256_text

    rule_view = {
        'schema_version': 3,
        'entries': [{
            'id': 1001,
            'status': 'active',
            'category': 'character',
            'subtype': 'named_character',
            'mode': 'auto',
            'enforce': 'error',
            'jp': 'ジオ',
            'en': 'Gio Gehenna',
            'pronoun': 'he',
            'avoid': ['Gio'],
            'contexts': ['all'],
            'allow_honorific_slot': False,
        }],
        'honorifics': {
            'suffixes': [],
            'suffix_lexeme_excludes': [],
        },
    }

    with TemporaryDirectory() as td:
        assignment = Assignment(Path(td), rule_view_data=rule_view)
        key = escape_xuat_field('ジオ', is_key=True)
        assignment.add('e1', key, context='unit_name')

        print(assignment.finish(
            'e1',
            key,
            escape_xuat_field('Different Proper Name', is_key=False),
        ))

        glossary = ActiveGlossaryV4(
            Path(td), Path(td), 'a' * 64, {}, '', rule_view,
        )
        entry = {
            'entry_id': 'e1',
            'decoded_jp': 'ジオ',
            'source_sha256': sha256_text('ジオ'),
            'source_table': 'unit_profile',
            'field_path': 'unit_name',
            'category': 'Catalog',
            'placeholders_json': '[]',
        }
        result = validate_translation(
            entry=entry,
            en_text='Different Proper Name',
            glossary=glossary,
            val_config=ValidationConfig(),
            expected_source_sha=entry['source_sha256'],
        )
        print(result.ok, result.errors, result.warnings, result.soft_flags)

Observed behavior:

- With Assignment present: FinishResult(status='hold', value=None, hold_reason='structured token count changed').
- Seven-gate validation of the token-free alternative: ok=True, with empty errors, warnings and soft flags.

This does not mean the validator accepts a leaked [[G_...]] token. It catches a token that remains in the worker RHS. The gap is deletion: once the token is removed, the ordinary validator has no independent expected-token ledger to compare against.

**Impact**

A missing, deleted or mismatched local Assignment file disables a critical part of glossary enforcement while import continues. Canonical spelling/identity can be changed without a hard failure, even though the corresponding assignment was mandatory during masking.

**Recommendation**

If an import was dispatched with an Assignment directory, a missing per-workpack Assignment state must be a hard integrity failure. Do not interpret “file absent” as “no glossary assignments.” Verify expected ledger entries and token counts against immutable dispatch/binding metadata before accepting worker output.

### S4-03 — Local Assignment state is trusted without verifying its embedded integrity metadata

**Severity: Medium**  
**Confidence: Reproduced**

**Code path**

- src/mimi/glossary/assignment.py:331-360 serializes local state, including schema version and glossary/database/resolved-unit/binding hashes.
- src/mimi/glossary/assignment.py:363-392 reconstructs Assignment state from the supplied mapping but does not validate those hashes/schema values or rederive the expected ledger.
- src/mimi/workpack/importer.py:801-817 checks the glossary hash before loading local state, but does not validate the remaining embedded hashes against the workpack/run contract.
- src/mimi/glossary/placeholder.py:550-555 indexes ledger items by token, while placeholder.py:628-634 restores each token using the ledger item's stored English value.
- src/mimi/ops/manifest.py:810-817 writes the local Assignment file. The local file content is not itself covered by a digest in the dispatch run integrity manifest.

**Sandbox reproduction**

    from pathlib import Path
    from tempfile import TemporaryDirectory

    from mimi.glossary.assignment import Assignment
    from mimi.xuat.codec import escape_xuat_field

    rule_view = {
        'schema_version': 3,
        'entries': [{
            'id': 1001,
            'status': 'active',
            'category': 'character',
            'subtype': 'named_character',
            'mode': 'auto',
            'enforce': 'error',
            'jp': 'ジオ',
            'en': 'Gio Gehenna',
            'pronoun': 'he',
            'avoid': ['Gio'],
            'contexts': ['all'],
            'allow_honorific_slot': False,
        }],
        'honorifics': {
            'suffixes': [],
            'suffix_lexeme_excludes': [],
        },
    }

    with TemporaryDirectory() as td:
        assignment = Assignment(Path(td), rule_view_data=rule_view)
        key = escape_xuat_field('ジオ', is_key=True)
        assignment.add('e1', key)

        state = assignment.to_local_state(
            glossary_sha256='a' * 64,
            db_sha256='b' * 64,
            resolved_units_sha256='c' * 64,
            binding_sha256='d' * 64,
        )
        state['lines']['e1']['ledger'][0]['en'] = 'Forged Translation'

        restored = Assignment.from_local_state(
            state,
            root=Path(td),
            rule_view_data=rule_view,
        )
        print(restored.finish(
            'e1',
            key,
            escape_xuat_field('[[G_M_1001]]', is_key=False),
        ))

Observed output:

    FinishResult(line_id='e1', status='pass', value='Forged Translation', flags=[], hold_reason=None)

The restored value is controlled by the edited local ledger rather than the canonical Glossary v4 entry (Gio Gehenna). A follow-on seven-gate check using that restored text also returned ok=True.

**Impact**

The local Assignment state is an integrity boundary. Corruption or deliberate alteration can change the canonical EN string restored into an accepted translation, while the serialized metadata appears to contain hashes that imply stronger validation than is actually performed. This requires write access to the local work directory; it is not a remote worker-only attack.

**Recommendation**

Treat local Assignment state as untrusted serialized input. Validate schema version and every embedded digest against the frozen workpack/run metadata. Prefer regenerating the ledger from the frozen assignment payload and compare it exactly to the local copy. Also bind the local Assignment file digest into the run manifest/receipt. Never use a local ledger's mutable en field as restoration authority without revalidation.

### S4-04 — Literal uppercase %3D is lossy through XUAT export/parse

**Severity: High**  
**Confidence: Reproduced**

**Code path**

- src/mimi/xuat/codec.py:180-185 decodes uppercase %3D as an escaped equals sign; the standalone unescape path does the same around codec.py:240-247.
- src/mimi/xuat/codec.py:295-325 escapes literal = to %3D but leaves an already-present literal %3D unchanged.
- src/mimi/xuat/codec.py:576-585 sets has_percent3d_hazard to false unconditionally.
- src/mimi/xuat/indexer.py:222-236 and 272-281 persist the hazard flag; src/mimi/xuat/seeder.py:189-191 relies on that flag when excluding hazardous keys.
- src/mimi/xuat/exporter.py:390-426 checks output guards, and 635-650 builds/escapes output rows, but the export guard does not assert a codec round trip for every emitted field.
- Gate 2 checks round-trip safety during translation validation (src/mimi/workpack/validator.py:249-262), but exporter can later export already-reviewed/stored translations without repeating that check.

**Sandbox reproduction**

A line containing a literal uppercase %3D is serialized without changing its bytes, but the parser interprets those bytes as an encoded equals:

    from mimi.xuat.codec import parse_xuat_line

    raw = '試験用キー=Literal %3D sequence should remain intact.'
    parsed = parse_xuat_line(raw, 1)

Observed:

    raw: 試験用キー=Literal %3D sequence should remain intact.
    parsed decoded RHS: Literal = sequence should remain intact.
    expected RHS: Literal %3D sequence should remain intact.
    has_percent3d_hazard: False

I also reproduced this through a staged export using a synthetic test database and an already-REVIEWED English value: the exporter wrote the lossy raw XUAT mapping. Therefore this is not only a parser-only edge case.

**Impact**

An existing literal sequence is silently converted into = on the next parse. This can corrupt URLs, percent-encoded data, examples, identifiers or any translation that legitimately contains that sequence. The false hazard flag means downstream indexing/seeding logic cannot quarantine the ambiguous source.

**Recommendation**

Define a reversible representation for literal percent sequences in the XUAT dialect. If the format cannot represent literal uppercase %3D unambiguously, reject it explicitly before export rather than silently changing its meaning. Add round-trip assertions for every emitted key and RHS, and derive the hazard flag from actual ambiguity instead of assigning false unconditionally. Include both key and RHS cases and preserve the existing lowercase %3d behavior if that spelling is intentionally distinct.

### S4-05 — --reconcile-missing misclassifies a previously managed file as newly created

**Severity: Medium**  
**Confidence: Reproduced**

**Code path**

- src/mimi/xuat/exporter.py:1018-1035 permits a known managed destination that is missing when reconcile-missing is enabled.
- src/mimi/xuat/exporter.py:1124-1149 records a destination that is currently absent in created_managed_files, without distinguishing a never-managed path from a previously managed path whose file was deleted.
- src/mimi/xuat/archiver.py:1183-1190 removes files recorded as created during full undo.
- src/mimi/xuat/archiver.py:1216-1218 deletes the corresponding managed_files row.
- The same misclassification can affect interrupted-apply recovery through src/mimi/xuat/archiver.py:897-899.

**Sandbox reproduction**

Using the existing export test helpers and a temporary WorkspaceStore:

1. Seed a test snapshot and a REVIEWED translation routed to 0_MasterDB/Enemies.txt.
2. Apply once. The file and managed_files row are created.
3. Delete the destination manually, leaving the ownership row in the database.
4. Apply again with reconcile_missing=True.
5. Inspect the second apply manifest: the file is recorded in created_managed_files; updated_managed_files is empty.
6. Run full undo for the second run.

Observed state:

    first apply: file exists; managed_files row exists
    delete destination: managed_files row remains
    reconcile apply: created_managed_files contains 0_MasterDB/Enemies.txt
    undo second run: destination removed; managed_files row removed

The row existed before the reconcile run. Undo of that run has therefore deleted pre-existing ownership bookkeeping.

**Impact**

The DB no longer remembers that the path is under Mimi management. Subsequent exports may treat it as unmanaged or lose the ability to perform safe conflict detection. The problem is independent of whether the output bytes are correct.

**Recommendation**

Distinguish newly created path from recreated missing previously-managed path. Persist the pre-run managed-file row and its previous state in the write-ahead manifest. Undo/recovery must restore the old row rather than delete it. Add a regression test for first apply → external deletion → reconcile apply → undo/recover.

### S4-06 — Full undo is not safely resumable after a crash during file restoration

**Severity: High**  
**Confidence: Reproduced**

**Code path**

- src/mimi/xuat/archiver.py:1080-1099 preflights an undo by requiring extant updated destinations to match the manifest's post-apply hash.
- src/mimi/xuat/archiver.py:1192-1204 restores files sequentially.
- Undo DB/run state is committed only after the file mutation loop, around archiver.py:1206-1270.
- src/mimi/xuat/archiver.py:139-200 scans pending apply manifests. It treats IN_PROGRESS/COMMITTED states without the expected archive run record as pending apply recovery; it does not identify a partially completed undo when the archive run row still exists and is ACTIVE.

**Sandbox reproduction**

I used a temporary workspace with two managed output files, then changed both translations and applied a second run that updated both files. I monkeypatched the atomic-write helper to throw on the second restore during undo_run.

Observed:

    first apply: 2 files created
    second apply: 2 files updated
    simulated crash: RuntimeError during second restore
    after crash: first file already has its previous/pre-second-run hash
    run DB status: ACTIVE
    retry full undo: RuntimeError, destination hash mismatch for the first file

The retry rejects the first file because it now contains the expected pre-run content rather than the post-apply content. The manifest/run state does not record that the first restore was already completed. The ordinary pending-apply recovery scan also does not identify this as a pending undo because the run record still exists.

**Impact**

A process crash, power interruption or filesystem error during undo can leave a partially restored workspace that cannot be safely recovered by simply rerunning undo. Using --force to get past the hash mismatch is not a safe recovery protocol: it can also override legitimate external edits to other files that have not yet been restored.

**Recommendation**

Give undo its own write-ahead state machine, e.g. UNDO_IN_PROGRESS, and persist a per-file transition before/after each atomic replacement. Recovery must recognize three states per file: still at post-apply hash, already restored to pre-run hash, and externally modified/unknown. Treat the first two as resumable/idempotent; require explicit operator intervention for the third. Do not use a blanket force flag as the normal crash-recovery mechanism.

### S4-07 — Regex specificity ordering can put a broad wildcard ahead of a literal pattern

**Severity: Medium**  
**Confidence: Reproduced**

**Code path**

- src/mimi/xuat/patterns.py:27-29 strips selected regex metacharacters for specificity scoring but does not penalize an unescaped wildcard dot.
- src/mimi/xuat/patterns.py:86-89 sorts using descending fixed-literal and full-pattern lengths.
- Preflight overlap/false-positive checks are around patterns.py:307-335; target matching/coverage logic is around 338-383.

**Sandbox reproduction**

    from mimi.xuat.patterns import pattern_specificity_key

    patterns = ['^A.*BCDE$', '^A\\.BCDE$']
    for pattern in patterns:
        print(pattern, pattern_specificity_key(pattern))
    print(sorted(patterns, key=pattern_specificity_key))

Observed:

    ^A.*BCDE$  => (-6, -9, '^A.*BCDE$')
    ^A\.BCDE$  => (-5, -9, '^A\\.BCDE$')
    sorted: ['^A.*BCDE$', '^A\\.BCDE$']

The wildcard pattern sorts first even though the escaped-dot pattern is more specific. Where ordering is first-match-wins, the broad rule can shadow the intended literal rule. Existing preflight checks do not reject this overlap as an ordering ambiguity.

**Impact**

A broad template rule may capture a key intended for a more-specific rule. That can apply the wrong replacement/translation or make coverage appear satisfied by the wrong rule.

**Recommendation**

Use a regex-aware specificity score (or explicit priority supplied by the rule author). At minimum, penalize unescaped wildcard constructs and sort exact/literal rules before wildcard rules. Add a test with overlapping patterns and assert both the order and the selected winner.

### S4-08 — Warning-review acknowledgement does not integrity-bind the stored warning display list

**Severity: Low**  
**Confidence: Reproduced**

**Code path**

- src/mimi/workpack/warning_review.py:84-97 computes a digest from canonical live WarningAvoidHit objects.
- warning_review.py:100-123 includes that digest in the acknowledgement fingerprint.
- warning_review.py:212-216 validates that stored warnings is a list of dictionaries.
- warning_review.py:223-251 recomputes the fingerprint from selected fields but does not recompute it from the stored warning list; the loader returns the edited display warning data.
- warning_review.py:288-322 verifies the acknowledgement against the live warning digest and fingerprint, not the contents of the stored display list.

**Sandbox reproduction**

Build a normal acknowledgement from a single WarningAvoidHit and serialize it. Change the stored warning's matched_text and avoid_literal fields, then pass it to _validate_ack_dict.

Observed:

    fingerprint remains valid: True
    stored warning after reload: altered avoid_literal/matched_text
    verify_warning_ack against original live hit: True

The original acknowledgement is still bound to the digest of the original live warning, so this does not forge approval for a different validation result. It does, however, let persisted review evidence/display data misrepresent what was shown to the reviewer.

**Impact**

Audit evidence can report warning text that was not actually part of the acknowledged validation event. This is primarily an evidence-integrity issue, not a demonstrated validation bypass.

**Recommendation**

Recompute a canonical warning digest from the stored display records and require exact equality with the acknowledged digest, or reconstruct the display records from the authoritative live hits. Do not display mutable, unauthenticated warning payloads as evidence of what a reviewer acknowledged.

---

## Static / conditional contract gap

### S4-09 — prompt_sha256 is stored and format-checked but never checked against prompt contents

**Severity: Low**  
**Confidence: Static code-path finding; no runtime bypass claimed**

**Code path**

- src/mimi/workpack/splitter.py:874-885 computes and stores prompt_sha256.
- src/mimi/workpack/binding.py:138-168 serializes it into binding metadata.
- src/mimi/workpack/binding.py:240-275 checks that it has the expected 64-hex shape.
- src/mimi/ops/manifest.py:487-537 validates the workpack manifest/binding but does not load the prompt file and compare its bytes/hash.
- Import does not independently compare the prompt file hash either.

A repository-wide reference check found the value used for creation and shape validation, but not for comparison to the actual prompt.

**Impact and limitation**

Editing or replacing the prompt after splitting is not detected by the binding/manifest anti-drift check. This weakens prompt provenance and may cause a worker to receive instructions different from the ones represented by the binding. The response data is still subject to other binding checks and seven-gate validation; I did not reproduce an independent translation acceptance bypass from this gap.

**Recommendation**

If prompt identity is part of the workpack contract, verify the exact prompt bytes against prompt_sha256 before dispatch and again before import. Otherwise remove the field or name it as informational so it does not imply an integrity guarantee that is not enforced.

---

## Areas examined with no confirmed defect reproduced

### Glossary v4 masking/restoration and honorific handling

The glossary v4 core suite passed. The major issue found is not a general defect in the glossary placeholder engine itself; it is the divergence between that engine's structural-span grammar and the auto-swap helper, plus the local Assignment integrity issues described above. I did not reproduce a separate honorific-slot corruption defect in the focused tests.

Relevant paths inspected: src/mimi/glossary/placeholder.py, assignment.py and auto_swap.py, plus worker auto-swap in src/mimi/ops/protocol.py.

### Seven-gate validation

The seven-gate validator correctly rejects remaining glossary wire tokens and the tested malformed placeholder/tag cases. The normal G1-G7 checks are in src/mimi/workpack/validator.py:233-456; the importer maps validation errors/soft flags into the expected flagged/draft outcomes in src/mimi/workpack/importer.py:889-930.

I did not find a general gate-order bypass. S4-02 is a specific precondition gap: the importer skips Assignment-based token-count enforcement if the local ledger is missing, and the ordinary gates cannot infer a token that was deleted.

### Workpack binding, splitting and anti-drift

Binding fields and worker response contract were reviewed. The principal binding concern found was the unused prompt digest described in S4-09. I did not reproduce a response source-hash or segment-binding bypass in the tested worker path. The missing Assignment file and mutable local Assignment ledger are separate local import-integrity failures, not evidence that the worker response's binding digest itself is generally ineffective.

### Boss Description Rev 4 formatting and skill-slot expansion

No BossDesc Rev 4 formatting or slot-expansion defect was reproduced.

Relevant implementation:
- src/mimi/xuat/boss_desc.py:146-186 masks protected tags/placeholders.
- boss_desc.py:239-263 checks placeholder/tag parity, nesting and codec constraints.
- boss_desc.py:266-458 performs the formatting pipeline while preserving newlines.
- src/mimi/xuat/exporter.py:66-99 expands enemy skill slots such as 【スキル{0}】 using the mapped main/sp skill positions and the expected JP/EN digit forms.

The formatter, alignment and relevant exporter tests passed. This is a scoped test result, not a proof that every BossDesc source permutation is correct.

### XUAT codec, ownership routing and section headers

The codec's tested behavior for equals, backslashes, newline handling, quotes, r:/sr: lines and lowercase %3d passed. S4-04 is the specific uppercase literal %3D round-trip defect.

Ownership selection and routing were inspected around src/mimi/xuat/ownership.py:619-625 and 718-750. The unique section-header invariant is asserted in src/mimi/xuat/exporter.py:202-208. I did not reproduce a destination-key collision, authority-rank inversion or duplicate-header violation in the targeted tests.

### RHS scanning, indexing, simulation and lookup forms

src/mimi/xuat/rhs_scanner.py:23-30 recognizes a broader set of protected markup forms than the worker auto-swap helper, reinforcing S4-01. Lookup-form and indexing tests passed apart from the hazard-state weakness in S4-04. I did not reproduce a separate simulator or lookup-form defect.

### Write-ahead apply and interrupted apply recovery

The apply path has a two-hash/write-ahead design and the ordinary archive apply tests passed. The reproduced apply/undo concern is the --reconcile-missing ownership-row misclassification in S4-05. Separately, interrupted full undo is not represented in the apply recovery state machine (S4-06). These should be fixed as one recovery-design effort, but they are distinct failure modes and repros.

---

## Test execution

Focused tests run from the supplied archive with PYTHONPATH=src:

| Test group | Result |
|---|---:|
| tests/test_glossary_v4_core.py | 13 passed |
| tests/test_xuat_codec_and_forms.py | 8 passed |
| tests/test_pr5a_bossdesc_formatter.py | 24 passed |
| tests/test_export_routing_and_indexing.py | 19 passed |
| tests/test_boss_desc_alignment.py + tests/test_pr4a_regex_and_templates.py | 14 passed, 1 skipped |
| tests/test_pr6a_worker_protocol.py | 6 passed |
| **Total focused tests** | **84 passed, 1 skipped** |

A broader combined run including materializer/worker-runner pipeline tests did not complete within the sandbox's 90-second command limit. It is not reported as passing. The full repository test suite was not completed. No native PowerShell/.NET host compile was attempted, per the instruction to ignore NO_DOTNET_HOST.

The %3D, --reconcile-missing undo, interrupted-undo, auto-swap markup and Assignment tampering reproductions were executed independently in temporary sandbox data. The uploaded master_cdb_derived.db was kept read-only; reproduction work used temporary test databases/workspaces.

## Remediation order

1. **Make undo crash-resumable (S4-06)** with an explicit undo journal/state machine and per-file idempotent recovery.
2. **Fix reconcile-missing ownership restoration (S4-05)** by persisting the prior managed-file row/state.
3. **Fail closed when local Assignment state is missing (S4-02)** and validate/rederive the ledger before restoration (S4-03).
4. **Prevent lossy XUAT %3D export (S4-04)** with a reversible encoding or explicit rejection plus round-trip output guards.
5. **Unify protected-span parsing (S4-01)** so auto-swap cannot alter markup attributes.
6. **Fix regex specificity ordering (S4-07)** and add overlap-priority tests.
7. **Authenticate warning evidence (S4-08)** and enforce prompt digest verification (S4-09).

## Audit limitations

- The audit was limited to Segment 4 and direct integration points necessary to reproduce its behavior.
- The supplied source archive has no .git metadata, so a source commit SHA could not be established. Findings are tied to the archive's file paths and line numbers as inspected.
- Linux lacks the PowerShell/.NET host; those host-side checks were omitted as requested.
- Selected tests passed, but a complete repository-wide test run did not finish in the available sandbox time.
- Reproductions used temporary data and did not intentionally modify the supplied read-only master database or the source archive.

**Final conclusion:** The normal tested path is functional, but Segment 4 is not yet robust under local Assignment loss/tampering, certain XUAT text values, markup-sensitive auto-swap, or interrupted undo. The recovery and integrity-boundary findings should be treated as release-blocking for unattended apply/undo workflows.
