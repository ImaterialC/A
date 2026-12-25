# Misora Editor v1.5.0 — Segment 1 Adversarial Audit

**Scope:** Bundle I/O, AST, serialization, PA-04 continuation boxes, cross-bundle import, and Destination Inject  
**Audited source baseline:** `ImaterialC/Misora-Editor` `bc064248a3daf9fddd31206830be6dfd473ef36f` (`v1.5.0`)  
**Audit date:** 2026-12-26  
**Auditor:** GPT (independent Segment 1 review)

## Executive summary

Two actionable defects were reproduced in scratch harnesses:

1. **[P1] Destination Inject has a reparse-point time-of-check/time-of-use (TOCTOU) escape.** The chosen destination is checked before the XU003 guard callback, but the target directory is created and written later. A symlink introduced after validation is followed; the inject method reports success while writing the output outside the selected destination.
2. **[P2] ADV argument decoding silently discards invalid Base64 characters.** `decode_arg()` falls back from strict Base64 validation to permissive decoding. A structurally valid length-delimited record containing a non-Base64 byte is accepted, normalized, and loses a byte on a parse/save round trip.

The PA-04, subtitle-model/codec, LipSync, V2, fingerprint, and import/inject headless tests passed. Randomized checks also passed for well-formed AST records, float32 serialization, and continuation-box insert/delete behavior.

**Important scope limitation:** the four uploaded `.unity3d` files were fingerprinted and copied to scratch, but could not be loaded/repacked by UnityPy because UnityPy is absent and package installation could not reach the package index. Consequently this report does **not** claim a live UnityFS/TypeTree round-trip or actual gacha-vs-love bundle content comparison. The reproduced defects above are from the application code paths and synthetic scratch fixtures, not mutations of the four game bundles.

## Inputs and baseline verification

The uploaded ZIP contained the four requested UnityFS samples at archive root:

| Sample | Bytes | SHA-256 |
|---|---:|---|
| `storydata_5012006.unity3d` | 13,748 | `27eafd085ac460a6fbc40e43890699c82b1f38456a1e50028c63a39c8f544a82` |
| `storydata_movie_501200601.unity3d` | 2,403 | `846fd17127e2e558926f2f59831812e9a956eb59e43c4781ff239f93bd17916b` |
| `lipsyncothers_lipsync_gacha_1810.unity3d` | 2,349 | `a76516344c7676010c40867573d2a7463d1574b2bfe03f3de0114fa9f655fbeb` |
| `lipsyncothers_lipsync_love_1810.unity3d` | 3,899 | `0a81bcd868f60984217622cf5b0aea6b32f868902baae9989acab08b2abae2d6` |

All four files begin with the `UnityFS` signature (`556e6974794653...`). Each was copied to `/mnt/data/audit_work/scratch/samples/`; the source and scratch-copy SHA-256 values matched, and a second hash pass confirmed all four originals were unchanged.

The archive did **not** contain a file literally named `master.db` or a separate Native Glossary v4 data folder. It did contain `masterdata_master_0003.cdb` and `master_cdb_derived.db`, while the repository includes the `core/glossary_v4` source package. Segment 1 code tests were run without silently substituting those files for the missing named inputs.

The local source blobs for all twelve audited files matched the GitHub blob SHAs fetched at the stated baseline commit:

| File | Git blob SHA |
|---|---|
| `core/story_ast.py` | `59070776559c7e8b95b99eef3b7de818f856256a` |
| `core/bundle_io.py` | `f259c5603104fec1df30fa1cf6bf4c7cec294b31` |
| `core/monobehaviour_io.py` | `e1968c2783254f77bc857616b0f23569b21fc1fb` |
| `core/lipsync_others.py` | `9eb68b4c9579ce540540436d8e4dfed148be68ec` |
| `core/subtitle_doc.py` | `26a951905b3eaa980abb7c5a5c25ac387e7320f4` |
| `core/subtitle_io.py` | `0f9737c80f252ffb6ec424b836b9270fc9ee40f6` |
| `core/subtitle_codec.py` | `335660085098e591dd749e68e3a7ab82aa968f00` |
| `core/subtitle_session.py` | `78662c14b9a5a93f4ab8ba3a6e05a242fd6f01a5` |
| `core/continuation_box.py` | `defbeb45be6fc0f9874825f3bcb8d931dda9934e` |
| `core/bundle_import.py` | `c8218fcdcb51a3e8225613cdad4f238df92dd7fb` |
| `core/inject_workflow.py` | `c657e60c700877d306d0f801df27860694097acf` |
| `misora.py` | `083e714e7d2ada2d0dddf4b0ebbb49f50a7d96fb` |

## Findings

### F-01 — Destination Inject can escape the selected directory through a reparse-point TOCTOU

**Severity:** `P1`  
**Evidence:** `[SANDBOX-REPRODUCED]`

**Affected code:**

- [`core/inject_workflow.py`](https://github.com/ImaterialC/Misora-Editor/blob/bc064248a3daf9fddd31206830be6dfd473ef36f/core/inject_workflow.py#L141-L154) validates the destination directory with `assert_no_reparse_in_path(..., must_exist=False)`.
- [`core/story_files.py`](https://github.com/ImaterialC/Misora-Editor/blob/bc064248a3daf9fddd31206830be6dfd473ef36f/core/story_files.py#L75-L105) returns the unresolved path when an existing component is absent (`FileNotFoundError`, `must_exist=False`).
- [`misora.py`](https://github.com/ImaterialC/Misora-Editor/blob/bc064248a3daf9fddd31206830be6dfd473ef36f/misora.py#L11048-L11075) checks the directory and destination once, invokes `_guard_save_story_xu003()`, then creates the directory and invokes the writer without revalidating the path.

**Trigger and observed result:** I ran the actual `_inject_document_entry()` method against a temporary source file and a not-yet-existing destination directory. The test callback created a symlink at that destination after validation but before `mkdir()`/write. The writer then followed the symlink into a separate attacker-controlled directory. The method returned success and the outside file contained the injected bytes; the source file remained unchanged.

Exact observed output:

```text
validation accepted nonexistent destination: yes
XU003 callback replaced destination with symlink after validation: yes
inject_return= True 'Injected source.unity3d (0.0 KB) -> RedirectedResources'
outside_file_exists= True
outside_file_bytes= b'OUTSIDE-WRITE'
source_unchanged= True
```

The reproduction used a POSIX symlink in the scratch harness. I did not execute a Windows junction/reparse-point race in this Linux runner; the vulnerable validation/use ordering is present in the shared code path, and Windows-native confirmation remains outstanding. The practical threat requires another process/user able to alter the chosen parent directory during the interval, so this is a local path-containment issue rather than a remote exploit claim.

**Fix direction:** avoid validating a pathname and later trusting the same mutable pathname. Create/secure the destination directory first, then validate the complete path after creation and immediately before backup/write. For a robust fix, anchor operations to an opened directory handle and perform relative, no-follow creation/replacement so a concurrent symlink/junction swap cannot redirect the writer. Add a regression test in which the destination is absent at initial validation and becomes a symlink/junction before directory creation. Rechecking alone narrows the window but does not fully eliminate TOCTOU.

### F-02 — Permissive Base64 fallback silently loses malformed ADV argument bytes

**Severity:** `P2`  
**Evidence:** `[SANDBOX-REPRODUCED]`

**Affected code:** [`core/story_ast.py`](https://github.com/ImaterialC/Misora-Editor/blob/bc064248a3daf9fddd31206830be6dfd473ef36f/core/story_ast.py#L93-L100), specifically the `base64.b64decode(inv)` fallback after strict validation raises.

**Trigger and observed result:** A length-delimited ADV record was constructed with a payload that, after the protocol's every-third-byte inversion, contained `b'YQ==!'`. Strict Base64 validation rejected it; the fallback decoder ignored the invalid `!` and decoded the payload to the text `a`. Re-serialization then emitted a canonical four-byte Base64 argument instead of the original five-byte argument. `StoryDocument.from_binary()` accepted the record and `to_binary()` returned different bytes without raising.

Exact observed output:

```text
input_payload_after_invert= 59513d3d21 b'YQ==!'
parsed_arg= 'a'
input_binary_hex= fde800000005a6513dc22100000000
output_binary_hex= fde800000004a6513dc200000000
byte_identical= False
input_length= 15 output_length= 14
```

This is a synthetic malformed/corrupted ADV record, not evidence that any of the four uploaded samples contains an invalid Base64 argument. Well-formed records, including unknown command IDs, passed the randomized byte-fixed-point tests below. Nonetheless, silently dropping bytes makes damaged or non-canonical input look valid and converts a detectable integrity problem into silent save-time data loss.

**Fix direction:** fail closed on invalid Base64 alphabet/padding, or explicitly whitelist only any historically valid whitespace variation. If compatibility requires preserving malformed records, retain the original raw argument bytes and mark the record opaque/non-editable until explicitly repaired; do not silently canonicalize discarded bytes. Add a regression asserting that invalid non-whitespace bytes produce a parse error or preserve the exact raw payload.

## Verified behavior / no finding

### PA-04 continuation-box insert/delete

**Result:** no defect found in the exercised headless paths. The committed PA-04 suite passed. A deterministic scratch property test ran 750 generated documents, of which 738 met the minimum eligibility conditions; for every eligible case, single insert/delete and two adjacent nested insertions deleted in either order returned the exact original binary bytes. The generated records included touch, choice, choice-jump, flag-jump, movie, window-visible, end, voice, and situation neighbors. Existing tests cover pre-choice/end placement, multi-segment dialogue, nested C1/C2 provenance, original-box protection, and registry behavior.

`DEF-01` single-space binary sentinel behavior was treated as an intentional contract and was not reported as a defect. The SHA-256 registry/tombstone checks passed, including the blank-single-space parity and fail-closed behavior exercised by the committed PA-04 tests. No accidental original-box deletion was reproduced.

### Story AST and V2 serialization

**Result:** well-formed inputs passed. A seeded test generated 300 documents containing known commands, unknown command IDs, blank/single-space text, CR/LF text, placeholders, Unicode, and edge strings. Binary parse/serialize was a byte-identical fixed point in all trials; V2 serialization/reparse preserved the logical record signatures in all trials. The malformed Base64 case is the separate F-02 exception.

### Subtitle TypeTree model and timing precision

**Result:** no float32 drift or unknown-field loss found in the pure-Python model tests. A scratch test exercised 3,000 finite binary32 bit patterns through `SubtitleDocument.from_typetree()` and `to_typetree()`; the exact 32-bit timing representation was retained, and unknown header/row fields survived. The committed subtitle tests also verify text-only preservation and reject a one-ULP float32 mismatch in their verification path. This does not establish an actual UnityPy TypeTree round-trip for the uploaded movie bundle because UnityPy was unavailable.

### LipSync / subtitle codecs and newlines

**Result:** the committed `tests.test_lipsync_others_io` and subtitle codec suites passed. Their fixtures cover the literal `\\n` representation versus actual newline modes, placeholder preservation, no-op raw-string preservation, and patch-only-edited-row behavior. No evidence of a `gacha` versus `love` regression was found in those code-level fixtures. The actual gacha/love MonoBehaviour objects were not parsed from the uploaded bundles in this environment, so their real payload differences remain unverified.

### Cross-bundle import, fingerprints, and inject planning

**Result:** the committed import/inject tests passed, including the cross-kind guard, parser projection of literal headers/segments, mocked Unity-environment disposal on success and error, destination backup handling, stale-disk-diverged preservation, and `source_fingerprint` not being overwritten by destination injection. DEC-21 precedence over DEC-18 and stale disk-path cases passed in the fingerprint tests. The new F-01 path race is independent of these value/fingerprint contracts.

### Unity environment disposal

Code review and mocked import tests show the bundle-import paths dispose the Unity environment in `finally` on both success and error; the fake environment graph probe also cleared its known file/object/reader/parent references. This is **not** a live leak measurement: UnityPy could not be imported, so no real UnityPy environment lifecycle or native object retention was observed. No UnityPy leak finding is asserted.

## Test and experiment log

All application tests below ran from the extracted repository root with bytecode writing disabled. Python runtime was 3.13.5.

### 1. Main headless contract group

Command:

```bash
cd /mnt/data/audit_work/Misora-Editor-main
PYTHONDONTWRITEBYTECODE=1 python -B -m unittest -v \
  tests.test_pa04_headless_contract \
  tests.test_sub01_subtitle_model_and_codecs \
  tests.test_sub01_subtitle_io_and_search \
  tests.test_lipsync_others_io \
  tests.test_stab_w1_04_v2_empty_and_inject_contract \
  tests.test_stab_w1_11_bundle_external_fingerprint
```

Observed: `Ran 81 tests in 4.481s` — `OK (skipped=4)`. The four skips were optional CDN-backed cases (`MISORA_CDN_ROOT` not configured).

### 2. Import/inject regression group

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -B -m unittest -v \
  tests.test_bugfix_w1b_replace_undo_save_kernel
```

Observed: `Ran 16 tests in 0.052s` — `OK`.

### 3. Binary V2 non-GUI tests

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -B - <<'PY'
import unittest
from tests.test_p3_s03_binary_v2 import TestP3S03BinaryV2
skip = 'test_probe_6_bug03_raw_view_highlights_single_arg_title_cmd0'
case = TestP3S03BinaryV2
suite = unittest.TestSuite(
    case(name) for name in unittest.defaultTestLoader.getTestCaseNames(case)
    if name != skip
)
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(not result.wasSuccessful())
PY
```

Observed: `Ran 8 tests in 0.322s` — `OK`. The excluded test requires a Tk display.

**Combined result of these three commands:** 105 tests executed; 101 passed and 4 optional CDN tests skipped; zero assertion failures/errors in the executed headless subsets.

### 4. Randomized AST and subtitle model probe

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -B /mnt/data/audit_work/seg1_custom_probe.py
```

Observed: all four scratch-copy hashes matched their originals; all originals remained unchanged; 300/300 AST binary fixed-point and V2 logical round-trips passed; 3,000 finite float32 patterns preserved exact bits; unknown subtitle fields were preserved.

### 5. PA-04 randomized insert/delete probe

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -B /mnt/data/audit_work/pa04_fuzz_probe.py
```

Observed:

```json
{
  "trials_passed": 738,
  "single_insert_delete_byte_exact": "PASS",
  "nested_C1_C2_both_orders_byte_exact": "PASS",
  "choice_jump_movie_window_end_neighbors_included": true
}
```

### 6. Destination Inject path-race reproduction (F-01)

Command:

```bash
PYTHONDONTWRITEBYTECODE=1 python -B /mnt/data/audit_work/inject_reparse_race_probe.py
```

Observed: inject returned `True`; destination symlink was followed; `attacker-controlled/source.unity3d` contained `b'OUTSIDE-WRITE'`; source bytes were unchanged. Full output is quoted under F-01.

### 7. Malformed Base64 byte-loss reproduction (F-02)

The following compact fixture was executed with `python -B -` from the repository root:

```python
import struct
from core.story_ast import StoryDocument, _invert3
encoded = b'YQ==!'
raw_arg = _invert3(encoded)
raw = struct.pack('>H', 65000) + struct.pack('>I', len(raw_arg)) + raw_arg + struct.pack('>I', 0)
doc = StoryDocument.from_binary(raw)
roundtrip = doc.to_binary()
print('input_payload_after_invert=', _invert3(raw_arg).hex(), _invert3(raw_arg))
print('parsed_arg=', doc.records[0].args[0])
print('input_binary_hex=', raw.hex())
print('output_binary_hex=', roundtrip.hex())
print('byte_identical=', raw == roundtrip)
print('input_length=', len(raw), 'output_length=', len(roundtrip))
```

Observed: parsed argument was `'a'`; byte identity was `False`; length changed from 15 to 14. Full output is quoted under F-02.

### 8. UnityPy availability / real bundle gate

Commands:

```bash
python -B -c 'import UnityPy'
python -m pip install 'UnityPy>=1.20.0' -q
```

Observed: import raised `ModuleNotFoundError: No module named 'UnityPy'`. Package installation failed because the package index could not be reached (`Temporary failure in name resolution`; no matching distribution available to this runner). Therefore no actual `.unity3d` unpack/repack, MonoBehaviour TypeTree patch, gacha/love object comparison, or live UnityPy disposal test was performed. The raw bundle SHA-256 values above document the exact sample inputs and that the originals were not altered.

### 9. GUI-only suite boundary

A broader mixed run reached Tk setup and emitted `TclError: couldn't connect to display ':0'` in GUI-dependent tests (13 setup errors, no test assertion failure; six optional CDN skips). The UI-only tests were not counted as passes. Re-run native Tk/manual tests on Windows before release acceptance; this audit does not infer UI behavior from the headless runner.

## Overall disposition

- **Fix before relying on Destination Inject as a path-containment boundary:** F-01 (`P1`).
- **Fix or explicitly reject/preserve malformed ADV argument payloads before editing/saving damaged bundles:** F-02 (`P2`).
- **No PA-04 accidental original-box deletion, nested continuation corruption, well-formed AST/V2 round-trip failure, float32 timing drift, or tested source-fingerprint regression reproduced.**
- **Real-bundle UnityFS integrity remains unverified** until the same four uploaded sample bundles can be loaded, inspected, and saved with UnityPy in a supported environment. Re-run the four-way binary/TypeTree round-trip and real gacha-vs-love newline/placeholder comparison as a required follow-up gate.

## References

- Audit charter: [2026-12-26 Dual-AI Segment Audit Charter](https://github.com/ImaterialC/A/blob/4cf756c8331bf04444cf40a5f0208d337574a5f0/Misora/Plans/2026-12-26_V150_Dual_AI_Audit_Charter.md)
- Release closeout: [2026-12-25 v1.5.0 Release Cut Verification](https://github.com/ImaterialC/A/blob/4838f9cbad18409312c0acedb7f3223e5d208efd/Misora/Reports/2026-12-25_V150_Release_Cut_Verification_Report.md)
- Audited source baseline: [Misora Editor `bc064248`](https://github.com/ImaterialC/Misora-Editor/tree/bc064248a3daf9fddd31206830be6dfd473ef36f)