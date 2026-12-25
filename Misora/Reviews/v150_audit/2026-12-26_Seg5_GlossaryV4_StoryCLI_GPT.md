# Misora Editor v1.5.0 — Segment 5 Adversarial Audit

**Segment:** Native Glossary v4 & Misora Auto Story CLI (`story.bat` / headless Story CLI) — pre-`v1.5.1`  
**Audit date:** 2026-12-26  
**Audited repository:** `ImaterialC/Misora-Editor`  
**Pinned baseline:** `v1.5.0` / `bc064248a3daf9fddd31206830be6dfd473ef36f`  
**Archive destination:** `ImaterialC/A` → `Misora/Reviews/v150_audit/2026-12-26_Seg5_GlossaryV4_StoryCLI_GPT.md`  
**Method:** pinned-source verification, read-only inspection of the uploaded extracted archive and DB, headless + Xvfb tests, and fault-injected temporary-directory experiments. No uploaded source, database, or bundle was modified.

> **Evidence legend:** `[SANDBOX-REPRODUCED]` means an executable experiment was run in this environment; `[CODE-VERIFIED]` means the trigger and effect follow directly from the pinned source; `[HYPOTHESIS]` means native or missing-data verification is still needed. Severity follows the audit charter: P0 catastrophic data corruption/crash/silent loss; P1 material functional/security/contract defect; P2 bounded reliability/edge-case/UX defect; P3 minor hygiene.

## 1. Executive summary

**One concrete v1.5.0 reliability defect was reproduced.** A process interruption after the staged bundle is atomically published but before the receipt changes from `pending` to `installed` leaves a valid output file that the product refuses to recognize as owned. The pending receipt contains the correct output hash, but both `owned_output()` and `undo()` reject it. The file is stranded until manual intervention. This is a crash-consistency gap in the apply transaction, not a failure of the hash check itself.

**One worker workflow limitation is reproducible and should be improved for v1.5.1.** A batch can save successful translations and hold one ambiguous slot, but the worker then reaches `rem=0` with no final result and offers no in-place retry for that held slot. Retrying the same batch is rejected as stale; creating a new dispatch causes the whole episode to be presented again, including already-confirmed slots. This does not corrupt source bundles, but wastes accepted work and complicates partial-hold recovery.

**Important scope limitation:** the supplied archive did not contain the input set described in the charter. It contained the full repository, all four named Unity bundle samples, `master_cdb_derived.db`, and `masterdata_master_0003.cdb`; it did **not** contain a file named `master.db` or a separate Native Glossary v4 data directory. The `core/glossary_v4/` Python package is present, but that is implementation code, not the production glossary data pack. `UnityPy` is not installed, and the package-index connection was unavailable during the install attempt. As a result, I could not parse or dry-run the four real `.unity3d` files through the application. No claim below should be read as a real-bundle extraction result.

**No P0/P1 finding was confirmed.** The pure-Python and synthetic-document contracts for glossary masking/restoration, protected markup, XU003 detection, packet addressing, family selection, float32 subtitle timing, and ordinary apply/undo paths passed their targeted tests. That is useful implementation evidence, but it is not a substitute for the requested production-glossary + `master.db` + real-bundle run.

## 2. Baseline, inputs, and reproducibility boundary

### 2.1 Pinned source identity

The extracted repository has no `.git` metadata, so I compared Git blob SHA-1 values calculated from the local files with the values returned by GitHub `fetch_file` at `bc064248a3daf9fddd31206830be6dfd473ef36f`.

**All 15 requested Python implementation files matched byte-for-byte.** These included all seven `core/glossary_v4` Python modules and:

- `core/story_workflow.py`
- `core/story_packet.py`
- `core/story_worker.py`
- `core/story_apply.py`
- `core/story_bundle.py`
- `core/story_family.py`
- `core/story_files.py`
- `core/story_dashboard.py`

`story.bat` differed only in line endings: the archive copy has CRLF; normalizing CRLF to LF produced the exact Git blob SHA returned for the pinned file. Its text is otherwise identical. The `.bat` launcher itself was not executable on Linux; the underlying Python module CLI was invoked directly.

### 2.2 What was actually uploaded

The materialized archive was `/mnt/data/files/Misora-Editor(4).zip` (45,172,551 bytes), extracted for inspection to `/mnt/data/audit_seg5/`. It contained these four sample targets:

| Sample | Size (bytes) | SHA-256 |
|---|---:|---|
| `storydata_5012006.unity3d` | 13,748 | `27eafd085ac460a6fbc40e43890699c82b1f38456a1e50028c63a39c8f544a82` |
| `storydata_movie_501200601.unity3d` | 2,403 | `846fd17127e2e558926f2f59831812e9a956eb59e43c4781ff239f93bd17916b` |
| `lipsyncothers_lipsync_gacha_1810.unity3d` | 2,349 | `a76516344c7676010c40867573d2a7463d1574b2bfe03f3de0114fa9f655fbeb` |
| `lipsyncothers_lipsync_love_1810.unity3d` | 3,899 | `0a81bcd868f60984217622cf5b0aea6b32f868902baae9989acab08b2abae2d6` |

The archive also contained:

| File | Size (bytes) | SHA-256 / observation |
|---|---:|---|
| `master_cdb_derived.db` | 19,819,352 | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` |
| `masterdata_master_0003.cdb` | 30,128,606 | `c054fd03b01226b85f240af09799b1850800c9e01ed2f0ba019f76432ec5108d`; SQLite rejected it as “file is not a database” |

A recursive filename search found no `master.db` and no external glossary-v4 directory; the only glossary-v4 content in the extracted repository was the source package and its tests. The `.cdb` masterdata file was not a substitute for a supplied `master.db` that the `units.resolve()` SQLite interface could read.

### 2.3 Runtime / safety boundary

- Runtime: Linux x86_64, Python 3.13.5. `story.bat` launches `py -3.12 -B -m core.story_workflow` on Windows; this Windows launcher path and Python 3.12 runtime were not tested here.
- `UnityPy` import failed with `ModuleNotFoundError: No module named 'UnityPy'`. `Pillow` and `pytest` were available. The package-index connection could not resolve during the dependency-install attempt, so UnityPy was not installed.
- All custom writes were confined to `TemporaryDirectory` scratch paths. DB reads used SQLite URI `mode=ro`. The uploaded bundle and DB files were not opened for write.
- The four real Unity bundles therefore remain **unparsed**. Bundle-backed masking, speaker attribution, subtitle extraction, LSO category behavior, and real apply/reopen/undo are **not verified** in this report.

## 3. Findings

### S5-01 — Published output can be stranded behind a `pending` receipt after interruption

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected code:** `core/story_apply.py:110–143`; `core/story_workflow.py:745–747, 1078–1084, 1335–1337`.

**Trigger.** `install()` writes a `pending` receipt, publishes the staged output, verifies the destination hash, and only then saves the same receipt with `state="installed"`. A process termination between publication and the second receipt write leaves the output on disk with a correct hash, while its journal remains `pending`.

The startup scan notices and prints `interrupted install, verify ownership`, but this is only a warning. `owned_output()` requires `receipt.state == "installed"`; `undo()` calls `owned_output()` and therefore also rejects the matching pending receipt. The apply path sees the output in redirected resources, then treats the pending receipt as an ownership collision. The code has no reconciliation action that promotes a hash-matching pending record or safely rolls back an absent/unmatched destination.

**Exact fault-injection experiment.** The experiment stubbed only `rebuild()` to generate known output bytes and made the second receipt save raise, simulating interruption immediately after the real `publish_file_atomic()` returned. The publisher, receipt format, hash check, ownership check, and undo implementation were the product code.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import core.story_apply as sa
from core.story_worker import read

with TemporaryDirectory(prefix="seg5-receipt-") as td:
    root = Path(td)
    source = root / "source.unity3d"
    source.write_bytes(b"ORIGINAL SOURCE")
    output = root / "out"
    output.mkdir()
    journal = root / "receipt.json"
    binding = {"sha": hashlib.sha256(source.read_bytes()).hexdigest()}
    real_rebuild, real_save = sa.rebuild, sa.save
    events = []

    def fake_rebuild(src, scratch, bind, addresses, restored, wrap, *, sid=None):
        scratch.write_bytes(b"NEW INSTALLED OUTPUT")

    def crash_after_publish(path, obj):
        events.append(obj["state"])
        if obj["state"] == "installed":
            raise RuntimeError("SIMULATED PROCESS CRASH before installed receipt commit")
        real_save(path, obj)

    try:
        sa.rebuild = fake_rebuild
        sa.save = crash_after_publish
        try:
            sa.install("5012006", source, output, binding, [], {}, lambda x: x,
                       journal, lambda: False)
        except Exception as exc:
            print("install_exception=", type(exc).__name__, str(exc))
    finally:
        sa.rebuild, sa.save = real_rebuild, real_save

    dest = output / "storydata_5012006.unity3d"
    receipt = read(journal)
    print("receipt_state=", receipt["state"],
          "receipt_sha_matches_output=", hashlib.sha256(dest.read_bytes()).hexdigest() == receipt["sha"],
          "output_exists=", dest.exists(), "events=", events)
    for label, action in (("owned_output", lambda: sa.owned_output("5012006", output, receipt)),
                          ("undo", lambda: sa.undo("5012006", output, journal))):
        try:
            action()
            print(label, "=SUCCEEDED")
        except Exception as exc:
            print(label, "=", type(exc).__name__, str(exc))
    print("orphan_output_after_undo=", dest.exists(),
          "receipt_state_after_undo=", read(journal)["state"])
```

**Observed output:**

```text
install_exception= RuntimeError SIMULATED PROCESS CRASH before installed receipt commit
receipt_state= pending receipt_sha_matches_output= True output_exists= True events= ['pending', 'installed']
owned_output= ValueError ownership uncertain, missing or edited
undo= ValueError ownership uncertain, missing or edited
orphan_output_after_undo= True receipt_state_after_undo= pending
```

**Impact.** The output is not silently modified, and the ownership guard correctly avoids deleting an uncertain file. The defect is the missing recovery side of that safety contract: a file that this transaction just published can become permanently unmanageable by the supported apply/undo path after an ordinary process interruption. This creates a manual recovery burden and can block subsequent runs for the same bundle ID.

**Fix direction.** Add an explicit crash-reconciliation state machine. On startup/apply/undo, inspect a `pending` receipt and the exact expected destination without weakening path/reparse checks. If destination filename and SHA-256 match the pending receipt, promote it to `installed` (or require a user-confirmed recovery action); if the destination is absent, mark the transaction as not published; if it exists but does not match, retain a blocked/manual-review state and never delete it automatically. Persist source SHA, operation/run identity and target-relative path as part of the receipt so recovery can establish which transaction owns the output.

### S5-02 — Held worker slots cannot be retried in-place; a new dispatch reissues already-saved slots

**Severity:** P2 (v1.5.1 reliability enhancement)  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected code:** `core/story_worker.py:392–458` (`run_worker`, checkpoint window selection and batch receipt validation); `core/story_workflow.py:1178–1235` (agent dispatch construction / `dispatch` token).

**Trigger.** A worker response may contain both successful translations (`t`) and held slots (`hold`). The worker persists both in `.ckpt_<sid>.json`, counts the held slot as done, and emits `rem=0` / `Needs clarification`. Since `current` is only populated when `len(done) < len(lines)`, no new batch is emitted for the held slot. Re-submitting a corrected response with the same batch token is rejected as stale/conflicting. The host can issue a new assignment/dispatch, but that changes the assignment hash used as the checkpoint job key; the worker then requests the entire episode again rather than just the held slot.

**Exact scratch experiment.** A two-line worker packet was created in a temporary directory. The first line was translated and the second held. The worker saved the first line but did not write a final result. A second response to the same batch was refused. A new assignment token then caused the next prompt to include both lines and report `saved=0, held=0, rem=2`.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import json, io, contextlib
from core import story_worker as w

with TemporaryDirectory(prefix="seg5-partial-hold-") as td:
    root = Path(td)
    (root / "packets").mkdir()
    (root / "results").mkdir()
    sid = "5012006"
    packet = {"lines": {"1": {"text": "こんにちは"}, "2": {"text": "誰ですか？"}}}
    packet_bytes = w.encode(packet)
    (root / "packets" / f"{sid}.json").write_bytes(packet_bytes)
    worker_bytes = Path(w.__file__).read_bytes()
    (root / "worker.py").write_bytes(worker_bytes)
    job = {"version": 4, "run": "20261226-0123456789", "family": "adv",
           "ids": [sid], "hashes": {"worker.py": w.digest(worker_bytes),
           f"packets/{sid}.json": w.digest(packet_bytes)}}
    assignment = root / "ASSIGNMENT.json"
    assignment.write_bytes(w.encode(job))
    job_key = w.digest(w.encode(job))
    batch = w.digest(w.encode([job_key, sid, ["1", "2"]]))[:8]

    w.run_worker(root, {"batch": batch, "t": {"1": "Hello"},
                       "hold": {"2": "Speaker unclear"}})
    state = json.loads((root / "results" / f".ckpt_{sid}.json").read_text())
    print("checkpoint_t=", state["t"], "checkpoint_hold=", state["hold"])
    print("final_result_exists=", (root / "results" / f"{sid}.json").exists())
    try:
        w.run_worker(root, {"batch": batch, "t": {"1": "Hello", "2": "Who are you?"}, "hold": {}})
    except Exception as exc:
        print("same_assignment_retry=", type(exc).__name__, str(exc))

    job["dispatch"] = "f00d"  # mirrors a new host dispatch; changes the checkpoint job key
    assignment.write_bytes(w.encode(job))
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        w.run_worker(root)
    print("new_dispatch_prompt=")
    print(output.getvalue().strip())
```

**Observed output (first dispatch and same-token retry):**

```text
["ok",{"confirmed":1,"held":1,"next_printed":false}]
["held","5012006",{"2":"Speaker unclear"}]
["status","Needs clarification",{"saved":1,"held":1,"rem":0}]
checkpoint_t= {'1': 'Hello'} checkpoint_hold= {'2': 'Speaker unclear'}
final_result_exists= False
same_assignment_retry= ValueError stale or conflicting batch
```

**Observed output (new dispatch):**

```text
["batch","d074afd9","5012006","adv",2,{"saved":0,"held":0,"rem":2}]
["rule", ...]
["1",{"text":"こんにちは"}]
["2",{"text":"誰ですか？"}]
```

The previous checkpoint remains on disk until a new response is accepted, but the worker no longer uses it under the changed job key; it asks the agent to redo all lines. This behavior is not destructive to the source bundle and may be an intentional conservative boundary, so I am reporting it as a bounded workflow limitation rather than a data-integrity bug.

**Fix direction.** Keep successful translations bound to the immutable packet/job hash while allowing explicitly selected held IDs to be reopened under a new retry-window nonce. A retry should replace a held entry with a valid translation without invalidating accepted `t` entries. Make the checkpoint distinguish `unresolved` from `completed`; do not report the whole episode as `rem=0` without also offering a focused retry path or clear host-side instruction for how the hold is resolved.

## 4. Areas checked and outcomes

### 4.1 Native Glossary v4 masking, restoration, markup, and XU003

**Passes on the available fixture data (not the missing production glossary):**

- `Assignment` produced a character token with the configured `:chan` suffix for `ヒヨリちゃん`, and another token for `ヒヨリ` inside `<color>` rich text.
- The same probe retained `<color>` / `</color>`, ruby `[rub:...]` / `[/rub]`, `{0}`, an NGUI-style `[12345678]` code, `%s`, literal `\\n`, and ordinary Japanese text outside the matched name. `story_worker.protect_equals()` / `expose_equals()` preserved the `=` in rich-text attributes through the XUnity-safe projection.
- A deliberate color-attribute change was held as `protected spans changed` instead of being accepted.
- `scan_xu003_text()` returned no finding for ordinary rich text + variables + ruby, and reported `probe, line 1` for both `[[G_F_1001]]` and a bracket-stripped `G_F_1001` leak.
- The targeted Glossary v4 core, desktop, and preference tests passed. The Desktop/CLI code paths both use the shared native `Assignment`/masking implementation; this supports architectural parity but cannot prove corpus-level matching parity without the production glossary data.

**Available fixture probe output:**

```text
masked= '[[G_F_1001:chan]]<color=#FF0000>[[G_F_1001]]</color> [rub:漢字]かんじ[/rub] {0} [12345678] %s \\n 美食殿 ランドソル 魔石'
finish= {'line': 'L1', 'value': 'Hiyori-chan<color\ue000#FF0000>Hiyori</color> [rub:漢字]かんじ[/rub] {0} [12345678] %s \\n Gourmet Guild Landsol Magic Stone', 'flags': []}
mutated_tag_hold= protected spans changed
'[[G_F_1001]]' -> ('probe, line 1',)
'G_F_1001' -> ('probe, line 1',)
```

No false-positive masking or ruby/NGUI corruption was reproduced in this fixture. **This is not a statement about the absent real glossary corpus or dialogue extracted from the Unity samples.**

### 4.2 Story packet addressing, speaker attribution, and database lore/voice

Source review and the existing synthetic packet contract test support the following:

- `story_packet.fields()` maps command ID `0` to title metadata (Box 0), command ID `11` with a numeric second argument to `choice`, and command ID `100` with one non-numeric argument to `location`. The test fixture produced two choices, one location, a title field, and ignored legacy command `91`.
- `resolve_adv_speaker()` only resolves a unique nameplate that has an eligible character candidate. Ambiguous ownership returns a review reason; narration and suspicious composite labels are not guessed. Explicit line evidence is bundle-SHA-bound and cannot silently fall back to inference when supplied but invalid.
- The database resolver opens SQLite in read-only/query-only mode and joins `unit_data` with `unit_profile` to obtain card name, kana, and voice actor. It validates reviewed references against the DB and uses kana + actor evidence for uncertain variant ownership.

The available `master_cdb_derived.db` opened read-only and contained 380 tables. It had 467 rows in `unit_data`, 364 in `unit_profile`, 4,683 in `unit_comments`, 9,421 in `room_unit_comments`, 455 in `story_data`, and 3,060 in `story_detail`. The row `unit_id=100101` was `ヒヨリ`, kana `ひより`, voice `東山奈央`.

A DB resolver smoke test using the test suite's deliberately minimal glossary (one reviewed unit reference, not the production pack) returned 467 unit rows; 1 unit was attributed and 466 remained unresolved. That is expected with a one-reference fixture and must **not** be interpreted as real glossary attribution accuracy. No production `master.db` + production glossary lore/voice attribution result is claimed.

### 4.3 LipSyncOthers category filters and Movie subtitle extraction

Source contract review:

- `love` and `shiori` are the mandatory categories; `gacha` is the mixed category. The CLI opens LipSync bundles with `require_japanese=True`, and each record is classified for placeholder literal, disabled state, and Japanese content. `gacha` placeholder / non-Japanese rows are skipped at record level; the remaining Japanese rows are exposed. Other categories are dummy data and rejected from the translatable family.
- The test suite's typed-document fixture exercised a `love` sample containing Japanese, placeholder, disabled, and English-only rows; the expected Japanese subset entered the packet, and both literal `\\n` and physical newline separators survived the update path. This test uses a constructed TypeTree, not `lipsyncothers_lipsync_love_1810.unity3d`.
- The Movie fixture exercised ZIP collection, cue review, and unchanged float32 start/end timing bytes across the subtitle update. This test uses a constructed subtitle model, not `storydata_movie_501200601.unity3d`.

The four uploaded bundles could not be decoded to confirm their actual asset names, `recordList` counts, category metadata, dialogue text, movie cues, speaker labels, or per-record eligibility. In particular, the requested real comparison of `gacha` JP-only extraction against mandatory `love` extraction remains open.

### 4.4 Apply, `DEF-01`, reopen verification, and ordinary undo

- For ADV, `story_apply.rebuild()` copies the source to a staging path, verifies source identity, injects only bound arguments, serializes the script, saves the bundle with an expected source SHA, reopens it, and checks exact raw script bytes plus box-kind/segment-count layout. That is the `DEF-01` preservation gate; it is not bypassed by the crash-receipt finding.
- The synthetic workflow tests passed normal apply/re-apply/undo, refusing an edited output, and refusing changed glossary state. The Movie synthetic test compared start/end float32-packed values before and after and found byte equality. The LipSync synthetic test checked exact preservation of literal and physical newlines.
- `story_files.publish_file_atomic()` uses create-if-absent publication by default and path/reparse guards; no overwrite collision bypass was found in the tested route.
- These tests validate the code's scratch fixtures. Real `DEF-01` byte-for-byte round-trip and real bundle undo remain unverified because UnityPy is unavailable.

## 5. Sandbox experiment log

All commands were run from the extracted `/mnt/data/audit_seg5/Misora-Editor-main` unless noted.

### 5.1 Input inventory and dependency check

```bash
find /mnt/data/audit_seg5 -maxdepth 2 -type f -printf '%p %s bytes\n' | sort
python -V
python - <<'PY'
for name in ('UnityPy', 'pytest', 'PIL'):
    try:
        module = __import__(name)
        print(name, getattr(module, '__version__', 'available'))
    except Exception as exc:
        print(name, 'MISSING', repr(exc))
PY
```

Observed relevant output:

```text
Python 3.13.5
UnityPy MISSING ModuleNotFoundError("No module named 'UnityPy'")
pytest 9.0.2
PIL 12.3.0
```

The inventory had all four bundle filenames and both DB files listed in §2.2, but no `master.db` or separate glossary data directory.

### 5.2 Targeted test suite (headless + Xvfb)

```bash
cd /mnt/data/audit_seg5/Misora-Editor-main
xvfb-run -a python -m pytest -q --tb=short \
  tests/test_glossary_desktop.py \
  tests/test_glossary_desktop_preferences.py \
  tests/test_glossary_v4_core.py \
  tests/test_story_family.py \
  tests/test_story_workflow_headless_contract.py \
  tests/test_lipsync_others_io.py \
  tests/test_sub01_subtitle_io_and_search.py \
  tests/test_sub01_subtitle_model_and_codecs.py \
  tests/test_s9b_replace_all_bundle_safety.py \
  tests/test_stab_w1_11_bundle_external_fingerprint.py
```

Observed output:

```text
88 passed, 6 skipped, 8 warnings, 31 subtests passed in 7.54s
```

Warnings were eight `DeprecationWarning`s from positional `maxsplit` use in `core/story_packet.py:107`. The one GUI test that initially failed without a display passed when rerun under Xvfb.

### 5.3 CLI parser / launcher contract

```bash
cd /mnt/data/audit_seg5/Misora-Editor-main
python -m core.story_workflow --help
```

Observed: exit status 0; usage listed `new`, `resume`, `status`, `apply`, `undo`, `collect`, `cancel`, `clear`, and `config`, plus `--type {adv,movie,lipsync}`, `--no-db`, `--master-db`, `--attribution`, and path overrides. The Windows-only `story.bat` invocation was not run on Linux; its text resolves to `py -3.12 -B -m core.story_workflow %*`.

### 5.4 Read-only DB inventory / resolver smoke test

```bash
cd /mnt/data/audit_seg5
python - <<'PY'
import sqlite3
c = sqlite3.connect('file:master_cdb_derived.db?mode=ro', uri=True)
for table in ('unit_data', 'unit_profile', 'unit_comments', 'room_unit_comments',
              'story_data', 'story_detail'):
    print(table, c.execute(f'SELECT count(*) FROM {table}').fetchone()[0])
print(c.execute('SELECT d.unit_id,d.unit_name,d.kana,p.voice FROM unit_data d '
                'LEFT JOIN unit_profile p USING(unit_id) WHERE d.unit_id=100101').fetchone())
c.close()
PY
```

Observed:

```text
unit_data 467
unit_profile 364
unit_comments 4683
room_unit_comments 9421
story_data 455
story_detail 3060
(100101, 'ヒヨリ', 'ひより', '東山奈央')
```

The resolver smoke test used the repository test helper `_write_minimal_v4_glossary` to create a disposable one-reference glossary and then called `units.resolve('/mnt/data/audit_seg5/master_cdb_derived.db', glossary)`. Observed: `resolution_units=467`, `owners=1`, `unresolved=466`, `comment_sources=0`, `comment_members=0`, and `unit_100101.owner=1001`. This proves the derived DB schema is usable by the resolver; it does not test the missing production glossary or `master.db`.

### 5.5 Glossary masking / XU003 fixture probe

The exact probe used the same minimal fixture writer from `tests/test_story_workflow_headless_contract.py`, then called `Assignment.add()` / `finish()` with `protect_equals()`. The output and protected-span mutation result are shown in §4.1. A separate XU003 probe ran:

```python
from core.glossary_v4.desktop_story import scan_xu003_text
for value in [
    'Hiyori <b>hello</b> {0} [rub:漢字]かな[/rub]',
    '[[G_F_1001]]',
    'G_F_1001',
]:
    print(repr(value), '->', scan_xu003_text(value, location='probe'))
```

Observed:

```text
'Hiyori <b>hello</b> {0} [rub:漢字]かな[/rub]' -> ()
'[[G_F_1001]]' -> ('probe, line 1',)
'G_F_1001' -> ('probe, line 1',)
```

### 5.6 Receipt crash-window and partial-hold fault injection

The exact scratch scripts and observed outputs are included under S5-01 and S5-02. Both used `TemporaryDirectory`; neither touched an uploaded bundle or repository file. The receipt experiment used the real `publish_file_atomic`, hash comparison, `owned_output`, and `undo` code, with only the staged bundle rebuild stubbed. The worker experiment used the real `check_job_hygiene`, batch-token, checkpoint, and `run_worker` implementation against a two-line JSON packet.

## 6. Recommended v1.5.1 priorities

1. **P2 — Reconcile pending install receipts.** Add a deterministic startup/apply/undo recovery action for each pending transaction, using exact destination name + SHA-256 + run/source binding. Keep mismatch cases fail-closed.
2. **P2 — Retry only held worker slots.** Preserve already accepted translations when the user supplies clarification; introduce retry-window identities rather than invalidating the complete checkpoint by changing the assignment job key.
3. **P1 quality gate — Add a real-data acceptance fixture.** Check in or provide a controlled test pack containing the exact production glossary v4 data, the supported master SQLite DB, and pinned SHA-256s for one sample per family. CI should assert extracted packet line counts, role counts, speaker attribution decisions, and bundle re-open output hashes.
4. **P1 quality gate — Run supported Windows Python 3.12 checks.** Execute `story.bat` and all real bundle parser/save/reopen/undo tests in the supported Windows runtime. Linux + synthetic TypeTrees do not certify Windows UnityPy serialization or the launcher.
5. **P2 — Make attribution gaps first-class dashboard data.** The code intentionally avoids guessing ambiguous speakers; surface unresolved speaker / unit / voice evidence counts in the dashboard before dispatch so the user can decide whether to supply `--attribution` or use `--no-db`.
6. **P3 — Clear the `re.split(..., maxsplit)` deprecation warning.** Use `maxsplit=1` at `core/story_packet.py:107`; it is not functionally blocking on the tested interpreter.

## 7. Final disposition

The tested implementation shows a deliberate fail-closed design around glossary tokens, speaker evidence, bundle source hashes, staged output publication, and reopening serialized ADV scripts. The main confirmed defect is the incomplete crash-recovery path for pending receipts. The worker's partial-hold retry path is a bounded usability/reliability issue worth addressing in `v1.5.1`.

**This is a partial Segment 5 audit, not a real-data end-to-end sign-off.** The charter's `master.db` and production Glossary v4 data directory were not present in the uploaded archive, and UnityPy was unavailable. Consequently, none of the four real `.unity3d` bundles was parsed, packetized, edited, reopened, or undone in this sandbox. Re-run those tests when the missing data and supported bundle dependency are available before treating the real sample families as verified.