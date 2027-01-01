# Misora/Reviews/v169_audit/2027-01-01_Seg08_Bundle_Integrity_Tier2_Media_Core_Qwen.md

**Blind adversarial audit — Segment 08**
Repo: `ImaterialC/Misora-Editor` · Baseline: `main` @ `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
Date: 2027-01-01 · Auditor: Qwen (blind, no UnityPy; mocked boundaries + synthetic TypeTrees)

---

## 0. Methodology, provenance & coverage (read this first)

**Provenance — VERIFIED.** All 14 in-scope files were fetched verbatim at the pinned SHA via the GitHub contents API and re-fetched a second time; content SHA-256 was stable across both fetches and git blob SHA-1 was recomputed (`hashlib.sha1(b"blob %d\0" % len + data)`). Fetch integrity is the *only* thing executed-and-confirmed in this pass.

**Honesty constraint — no behavioral probes were executed.** The sandbox was reset mid-audit and the tool quota was exhausted before any mock-UnityPy / synthetic-TypeTree probe could run. Consequently **every finding below is labeled `SOURCE-OBSERVED`** (line-level static reading + stdlib semantics). **Nothing is labeled `PROVEN-IN-SANDBOX`, because nothing was proven in-sandbox.** Ready-to-run repro snippets are included per finding and in the appendix, explicitly marked **NOT EXECUTED**. Do not treat any dynamic claim here as empirically confirmed.

**Coverage table**

| File | Lines | Coverage this pass |
|---|---|---|
| `core/bundle_io.py` | 599 | Full line read |
| `core/monobehaviour_io.py` | 452 | Full line read |
| `core/bundle_import.py` | 164 | **Symbol-index only — NOT line-audited** |
| `core/installed_bundles.py` | 454 | Full line read |
| `core/translation_inspector.py` | 263 | Full line read |
| `core/tier2_backup.py` | 545 | Full line read |
| `core/inject_workflow.py` | 428 | Full line read |
| `core/subtitle_io.py` | 301 | Full line read |
| `core/subtitle_codec.py` | 376 | **Symbol-index only — NOT line-audited** |
| `core/subtitle_scripts.py` | 204 | **Symbol-index only — NOT line-audited** |
| `core/subtitle_session.py` | 113 | **Symbol-index only — NOT line-audited** |
| `core/bundle_integrity.py` (monolith) | 825 | Full line read |
| `core/lipsync_others.py` (monolith) | 716 | Full line read |
| `core/subtitle_doc.py` (monolith) | 703 | Full line read |

The optional Riri slice indexes (`83794b7d0d3e`) were **not** used; canonical line numbers at `8ced16c5a67a` are cited directly. Out-of-scope dependencies (`story_worker.check_line`, `story_config.iter_resource_bundles`, `story_files.publish_file_atomic`, `story_family`, `continuation_box`, `word_wrap`) were **not** fetched; findings that hinge on them are flagged **conditional / boundary-verify**.

**Severity scale:** P0 = data-loss/corruption on the default happy path; P1 = functional break or provenance-contract violation; P2 = conditional/edge defect, robustness, or latent. **No P0 was identified.**

---

## 1. BUG (P0/P1/P2)

### P1

#### B1 — `checked_path` raises `AttributeError` on POSIX, bricking the entire Tier-2 boundary
`core/tier2_backup.py:61-63` · symbol `checked_path` · **SOURCE-OBSERVED** (stdlib semantics; repro below)

```python
require(not stat.S_ISLNK(info.st_mode) and
        not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
        "Link or reparse point")
```

- `stat.FILE_ATTRIBUTE_REPARSE_POINT` is a **Windows-only** constant (CPython `Lib/stat.py` defines `FILE_ATTRIBUTE_*` under `sys.platform == 'win32'`; docs annotate “Availability: Windows”).
- Precedence: `not X & Y` ≡ `not (X & Y)`; the `&` is evaluated **eagerly**. `getattr(info, "st_file_attributes", 0)` yields `0` on Linux, but the right operand `stat.FILE_ATTRIBUTE_REPARSE_POINT` is still resolved → `AttributeError`.
- Short-circuit nuance: for a *symlink*, `not S_ISLNK` is `False` → `and` short-circuits → `require(False,…)` raises `ValueError` first. For any **existing regular file/dir**, the second operand is evaluated → `AttributeError`.
- Blast radius: `checked_path` is called by `read_checked` (L308-309), `_atomic` (L340-342), `managed_root` (L329), `compute_bundle_key` (L83,92), `xuat_snapshot` (L425-426). So **all Tier-2 sidecar/XUAT reads and writes fail on Linux/macOS**, despite the module explicitly shipping POSIX branches (`else: import fcntl` at L348-350; `if os.name == "nt"` at L50). Cross-platform intent is unambiguous → this is a functional break, not dead code.

Repro (**NOT EXECUTED**):
```bash
python -c "import stat; print(stat.FILE_ATTRIBUTE_REPARSE_POINT)"   # Linux → AttributeError
```
```python
from core.tier2_backup import checked_path
checked_path("/tmp/some_regular_file")   # POSIX → AttributeError, not a clean ValueError
```
Fix: guard the reparse test, e.g. `not (getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))`, or branch on `os.name`.

#### B2 — Stale Tier-2 receipt survives a failed save; the in-scope “reset before each attempt” comment is false
`core/bundle_io.py:582-588` · symbol `save_bundle_story` · **SOURCE-OBSERVED**

```python
# Capture resets the receipt before each attempt. Missing proof disables
# the secondary write and must never enter primary rollback handling.
try:
    if getattr(doc, "_tier2_tracking", False):
        doc._tier2_verified_sha = hashlib.sha256(check_tmp_bytes).hexdigest()
except Exception:
    pass
```

- The receipt `doc._tier2_verified_sha` is **only ever assigned on success** (L586). There is **no reset at save entry and no reset on failure** anywhere in `save_bundle_story` (L420-598). The comment at L582-583 asserts a reset that does not exist.
- Failure path: any exception in the modes loop, `_backup_bundle` (L568-569), or `replace_file_with_retry` (L572) hits `except … raise` (L573-580) and **skips** L584-588. A prior successful save’s receipt (sha A) persists.
- Concrete divergence: after save #1 succeeds, disk == sha A and receipt == A. If save #2 fails *after verification but before/at replace* (e.g. backup volume error, or the intra-save guard trips), disk is still A and the stale receipt still equals disk. The Tier-2 guard `write_tier2_sidecar_atomic.guard` (`tier2_backup.py:384-391`) only checks `file_digest(primary) == parsed["primary_sha256"]` and `prior_digest(path) == prior_sha256`. A caller that derives `primary_sha256` from the stale receipt will **pass the guard and publish a sidecar describing save #2’s text that never reached the bundle** → bundle/sidecar divergence.
- Scope honesty: the *in-scope* defect is the false contract + stale receipt (P1). Actual divergence depends on the out-of-scope caller (`story_workflow`) using the receipt as `primary_sha256`; flagged **boundary-verify**.

Repro (**NOT EXECUTED**, mock UnityPy):
```python
doc._tier2_tracking = True
save_bundle_story(env, obj, doc, out, expected_source_sha256=fp.sha256)   # success → receipt=A
# force second save to fail at _backup_bundle (e.g. backup_dir on a failing volume)
try: save_bundle_story(env, obj, doc2, out, backup_dir=bad, expected_source_sha256=A)
except BundleIOError: pass
assert doc2._tier2_verified_sha == A == sha256(out.read_bytes())  # stale receipt still matches disk
```
Fix: set `doc._tier2_verified_sha = None` at save entry (before the modes loop), so a failed attempt leaves *missing proof* as the comment promises.

### P2

#### B3 — `_translations` extended-slice assignment crashes if XUAT line count ≠ original segment count (conditional)
`core/bundle_integrity.py:506-507` · symbol `_translations` · **SOURCE-OBSERVED** · **boundary-verify**

```python
parts = story_packet.BREAK.split(slot.text)
parts[::2] = [xuat_to_game(line) for line in value.split("\n")]
```
For an extended slice (`step=2`), Python requires the assigned sequence length to equal the slice length; otherwise `ValueError: attempt to assign sequence of size N to extended slice of size M`. If the EN `value` has a different `\n`-line count than the JP slot has BREAK-delimited text segments, this raises an **unhandled** `ValueError` inside `preview_fill`/`_rebuild`/`recover`. The only gate is `worker.check_line(src, value)` at L504 (out of scope). **If `check_line` enforces equal line counts, this is safe; otherwise it is a crash.** The defect is that a local correctness invariant is delegated to an unverified external function with no local guard. Recommend asserting `len(parts[::2]) == len(value.split("\n"))` before assignment.

#### B4 — Offline `revert_autowrap` over-unwraps legitimate original breaks
`core/bundle_integrity.py:756-769` · symbol `revert_autowrap` (the `else` branch) · **SOURCE-OBSERVED**

When `original is None` or `orig_slot is None`, **any** slot with `cur_breaks > 0` is fully unwrapped (`unwrap_text(..., preserve_blank_paragraphs=not flatten_all)`), with no evidence the breaks were auto-wrap. Reachable when the *scan itself was offline* (`result.cdn_sha is None`, so the L651-654 “CDN changed” block does not fire) and `can_revert_wrap` is enabled via `overflow_boxes>0` / `continuation_boxes>0` / `illegal_break_slots>0` (Health L64-77; those metrics compute without CDN). Slots whose **original** text legitimately contained multi-line breaks get flattened → formatting data loss on an explicit user action. (When the scan saw CDN, `cdn_sha` is set and offline revert is correctly blocked at L651-654; the window is specifically offline-scan.) Conservative fix: skip slots lacking CDN evidence rather than unwrap-all.

#### B5 — `SubtitleDocument.replace_rows` does not enforce `uid` uniqueness
`core/subtitle_doc.py:473-493` · symbol `replace_rows` · **SOURCE-OBSERVED**

Clones preserve `row.uid` (L486) with **no duplicate-uid check**. `replace_rows([r, r])` (or appending `r.clone(preserve_uid=True)`) yields duplicate uids. `capture_subtitle_snapshot.by_uid[row.uid] = snap` (L224) then silently collapses entries, and `_repeat_key_for_row` (L503-504) / undo identity logic key off uid → corrupted sibling/undo behavior. Repro (**NOT EXECUTED**):
```python
doc.replace_rows([r, r])
snap = capture_subtitle_snapshot(doc)
assert len(snap.by_uid) < len(doc.rows)   # silent collapse
```
Fix: reject duplicate uids in `replace_rows` (and document `clone(preserve_uid=True)` hazards).

#### B6 — `hazards()` uses two inconsistent NGUI color grammars → false positives that block recovery
`core/installed_bundles.py:163-192` · symbols `_COLOR`, `_PAIRED`, `hazards` · **SOURCE-OBSERVED**

`_PAIRED` (L164) treats `color` as a paired tag (`[color=…]` … `[/color]`), while `_COLOR` (L163) treats color as a hex/`[-]` stack and does **not** count `[color=…]` as `+1`. For mixed syntax `[color=ff0000]hello[-]`:
- `_PAIRED` pushes `color`, never sees `[/color]` → for-else → **“unclosed NGUI tags”**.
- `_COLOR` sees `[-]` → `depth=-1` → break → **“unbalanced NGUI color”**.

Both fire on the same string. Downstream: `translation_inspector._inspect` L189-190 turns any hazard into `NEEDS_INTEGRITY_CHECK`, and `Audit.pristine` L332-333 raises “Unsafe CDN content” → **recovery is blocked on legitimate original text**. The internal grammar inconsistency is the defect regardless of NGUI’s exact mixed-syntax acceptance (NGUI-validity asserted with caveat). Repro (**NOT EXECUTED**): `list(hazards("[color=ff0000]hello[-]"))`.

#### B7 — `Audit.parallel` watchdog cannot stop running threads; liveness/exit hazard
`core/installed_bundles.py:390-453` · symbol `Audit.parallel` · **SOURCE-OBSERVED**

Expired futures are popped from `in_flight` and `fut.cancel()` is called (L427-429), but a **running** `ThreadPoolExecutor` thread cannot be cancelled. `pool.shutdown(wait=not(aborted or timed_out_any or cancelled), cancel_futures=True)` (L453) returns while stuck UnityPy parses keep running. Executor threads are non-daemon and joined at interpreter exit (`threading._register_atexit`) → a genuinely hung parse can **block process shutdown indefinitely**. Stuck threads also occupy pool slots, so subsequent items cascade-timeout. The “non-deadlocking shutdown” docstring (L391) holds for the generator, not for process exit. (Overlaps O5.)

#### B8 — Cross-device `quarantine` parks the corrupt bundle *inside* `resources/_backup` (conditional)
`core/bundle_integrity.py:449-458` · symbol `quarantine` · **SOURCE-OBSERVED** · **boundary-verify**

Same-device moves the file out to `audit.backups` (good). Cross-device copies to `dest` then parks at `audit.resources / "_backup" / group / tag / path.name` (L454) — **still under RedirectedResources**. If `config.iter_resource_bundles` and/or the game redirector do not exclude `_backup`, the quarantined corrupt bundle remains loadable/scannable (future duplicate conflict or re-corrupt loop). Could not verify the exclusion (out of scope). Confirm `iter_resource_bundles` skips `_backup`, else park outside `resources`.

#### B9 — `replace_file_with_retry` guard ignores SHA-256; residual stat→replace TOCTOU
`core/bundle_io.py:147-173` · symbol `replace_file_with_retry` · **SOURCE-OBSERVED**

The intra-save guard compares only `(st_mtime_ns, st_size)` (L160); `FileFingerprint.sha256` is computed (L108,222) but **never used at replace**. A same-size external edit within mtime granularity (coarse filesystem, or `os.utime` restoration) slips the guard. There is also an inherent check-then-act window between `out_path.stat()` (L159) and `os.replace` (L164). Minor: `except (PermissionError, OSError)` (L168) is redundant (`PermissionError ⊂ OSError`). The load-time `doc._source_fingerprint` is not auto-used; callers must pass `expected_source_sha256` or get only save-time protection (L478-480).

#### B10 — `_backup_bundle` crash window leaves a 0-byte `.bak`; backup copies live disk, not verified bytes
`core/bundle_io.py:113-136` · symbol `_backup_bundle` · **SOURCE-OBSERVED**

`candidate.open("xb")` (L125) creates an empty file before the copy (L131-132); a crash in between leaves a 0-byte `.bak`. Mitigation: `_backup_index` filters `stat.st_size` truthy (`bundle_integrity.py:201`), so empty backups are excluded. Also the backup copies *current* `out_path` bytes at backup time, not the load-time bytes; combined with B9’s window, an external edit landing between backup and guard could be lost without a faithful backup.

### P2 — minor / latent

- **B11** `core/bundle_io.py:519-526` · `save_bundle_story` verification: when `target_path_id` is set but a repacked TextAsset has a *different* path_id yet equal `m_Name`, the `elif` name-match accepts it as the target. Theoretical (UnityPy preserves path_ids; load enforces unique names). **SOURCE-OBSERVED**
- **B12** `core/inject_workflow.py:5` vs `:14-15` · header claims “zero misora imports” but imports `core.story_files`/`core.story_family`. Also `build_inject_plan` propagates `stale_disk_diverged` (L388) but never sets `blocking_reason`/status for it (L393-402) despite the “fail-closed” docstring (L287). Doc + design gap. **SOURCE-OBSERVED**
- **B13** `core/installed_bundles.py:24-29` · `stamp` includes `st_ctime_ns`; on POSIX a `chmod` updates ctime → false “CDN file changed during scan” (L251-252) and translation-cache invalidation. **SOURCE-OBSERVED**
- **B14** `core/subtitle_doc.py:68-85` · `canonical_f32` accepts numeric **strings** (`float("1.5")` succeeds) → string timestamps silently accepted, lenient vs the TypeTree contract. **SOURCE-OBSERVED**
- **B15** `core/lipsync_others.py:152-157` · `_is_disabled` only treats `bool False` / `int 0` as disabled; `0.0` or `"0"` → enabled. Latent (UnityPy normally returns int). **SOURCE-OBSERVED**
- **B16** `core/lipsync_others.py:54` · `LIPSYNC_MNAME_RE` is lowercase-only with no `re.I`; mixed-case `m_Name` falls back to filename. Latent. **SOURCE-OBSERVED**

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- **O1 — Hand-rolled JSON depth pre-scanner.** `core/tier2_backup.py:106-127` (`parse_json`), `MAX_BYTES = 64<<20` (L20). A char-by-char string/escape state machine scans up to 64 MiB *before* `json.loads` → ~64M Python iterations (multi-second) per parse, re-implementing what a bounded/streaming decoder or a `RecursionError` catch would do. **SOURCE-OBSERVED**
- **O2 — Quadratic re-validation in recovery guards.** `core/bundle_integrity.py:342-359` (`_guard`) performs a **full `audit.candidates()` rescan of the entire resource tree** + CDN read + installed read, and is called **twice** per operation: `auto_rename` L426+L432, `quarantine` L444+L457, `recover` L594+L618, `revert_autowrap` L649+L807. Tier-2 `_atomic` likewise re-reads full files 2–3× (L353, L365, L370) and `revert_xuat` calls `guard` 3× plus `backup_xuat`’s own atomic. Evidence-binding is admirable, but repeated full-tree rescans are impractical at scale. **SOURCE-OBSERVED**
- **O3 — Triple full file reads per inspection.** `core/translation_inspector.py:179` reads `item.path`, then `inspect_file` (L188) reads again (`installed_bundles.read` L33) and `opened` re-reads from disk (L255), plus the pristine CDN read. `installed_bundles.inspect_file` L246-258 reads bytes for magic/md5 then `opened` re-reads. 2–3 full reads + parses per bundle per scan. **SOURCE-OBSERVED**
- **O4 — `verify_raw_noop` byte-stability canary.** `core/monobehaviour_io.py:394-396`. Requires reopened raw == pre-save raw for no-op saves; UnityPy re-serialization may not be byte-stable (padding/alignment), so a legitimate no-op save can fail. A caller could simply skip no-op saves. Strict invariant, questionable payoff. **SOURCE-OBSERVED**
- **O5 — Thread watchdog that cannot stop threads.** `core/installed_bundles.py:390-453`. Elaborate `in_flight`/`ready`/`emit_idx` ordering + `_submit_more` machinery on a `ThreadPoolExecutor` whose threads cannot be killed; the complexity buys ordered fail-soft reporting, not actual cancellation (see B7). **SOURCE-OBSERVED**
- **O6 — `dispose_unity_env` deep attribute surgery.** `core/bundle_io.py:227-263`. Manually nulls `reader`/`environment`/`parent` across nested files/objects under broad `try/except pass`. Fragile coupling to UnityPy internals; a version bump could silently no-op the cleanup. **SOURCE-OBSERVED**

---

## 3. OPINI / KRITIK / SARAN (OPINION)

- **OP1 — Provenance discipline is strong, but comments can drift from code.** Single-FD fingerprints, canonical JSON, domain-separated digests (`misora.tier2.v1/group|original`), and fail-closed signature checks (`verify_signature(...) is True`, `tier2_backup.py:197`) are excellent. B2 shows the receipt contract comment is not enforced by code. Add a regression test asserting receipt reset-on-entry and a test that a failed save cannot publish a sidecar.
- **OP2 — Overflow metric groups multi-segment boxes (“C4a”).** `core/bundle_integrity.py:116-126` sums breaks across all segments of a box before testing `>3` lines. If each `print` segment is a separate in-game tap, this over-reports overflow (3 taps × 2 lines = 6 “lines”). Confirm per-tap vs per-box display semantics; consider per-segment counting. Raised as a question, not a bug, since C4a is deliberate.
- **OP3 — `can_revert_wrap` blind spots.** `Health.can_revert_wrap` (L64-77) excludes `stripped_break_slots`-only cases, and the revert logic cannot detect equal-count rewrap (`cur_breaks == orig_breaks` but different positions; L142/L731). These are real formatting regressions the tool detects but won’t revert — document the limitation or extend the metric.
- **OP4 — Unbounded registry growth.** `core/bundle_integrity.py:802-815` explicitly keeps old `result.sha` entries in `audit.registry` for `.bak` rollback. `misora_artificial_boxes.json` grows without GC over long sessions; consider pruning retired shas.
- **OP5 — Coverage honesty / follow-up required.** `subtitle_codec.py`, `subtitle_scripts.py`, `subtitle_session.py`, `bundle_import.py` were **symbol-indexed only, not line-audited** (quota). SRT/ASS/SSA/VTT/JSON codec round-trips, `format_timecode` float32 formatting (`subtitle_codec.py:40`), prompt-script fences (`_OUTER_FENCE_RE`, L34), and session commit/replay locking (`subtitle_session.py:60,90`) remain **UNVERIFIED**. **Do not treat media-codec correctness as cleared.** Recommend a dedicated follow-up segment with executed probes.
- **OP6 — Commit to a platform story.** Cross-platform intent is explicit (`fcntl`/`msvcrt`, `nt`/`posix` branches) yet B1 breaks POSIX. Either declare Windows-only (and drop dead POSIX branches) or fix `checked_path` and add a Linux CI smoke test.
- **OP7 — Surprising process-global side effect.** `core/bundle_io.py:41-45` (`get_unitypy`) filters UnityPy warnings only when `__main__.__spec__.name == "core.story_workflow"`. Entrypoint-keyed global mutation is surprising; prefer an explicit caller opt-in.

---

## Appendix A — Repro probes (ALL **NOT EXECUTED**; tool quota exhausted)

Mock UnityPy boundaries; synthetic TypeTrees. These are provided for reproduction, not as evidence.

```python
# B1 (POSIX): expect AttributeError on a regular file
import stat, pathlib
from core.tier2_backup import checked_path
p = pathlib.Path("/tmp/x"); p.write_bytes(b"u")
checked_path(p)                      # AttributeError: module 'stat' has no attribute 'FILE_ATTRIBUTE_REPARSE_POINT'

# B5: duplicate uid collapses snapshot map
from core.subtitle_doc import SubtitleDocument, SubtitleRow, capture_subtitle_snapshot
r = SubtitleRow(uid=1, start_time=0.0, end_time=1.0, text="a")
doc = SubtitleDocument(asset_name="movie_000000001", rows=[r], raw_header={}, raw_typetree={}, meta=None)
doc.replace_rows([r, r])
assert len(capture_subtitle_snapshot(doc).by_uid) < len(doc.rows)

# B6: mixed NGUI color grammar double-flags
from core.installed_bundles import hazards
assert set(hazards("[color=ff0000]hello[-]")) >= {"unclosed NGUI tags", "unbalanced NGUI color"}

# B2: stale receipt after failed second save (mock env/obj; force _backup_bundle to raise)
# assert doc._tier2_verified_sha == sha256(disk_bytes) after a failed save  → guard would pass
```

## Appendix B — Boundary items to verify next pass (out of scope here)
1. `story_worker.check_line` — does it enforce equal `\n` line counts? (decides B3 severity)
2. `story_config.iter_resource_bundles` — does it exclude `_backup`? (decides B8 severity)
3. `story_files.publish_file_atomic` / `write_bytes_atomic` — overwrite & same-file guards (recover/quarantine commit safety)
4. `story_workflow` Tier-2 caller — does it derive `primary_sha256` from `doc._tier2_verified_sha`? (decides B2 exploitability)
5. Full line audit + executed round-trip probes for `subtitle_codec.py`, `subtitle_scripts.py`, `subtitle_session.py`, `bundle_import.py`.

---
*End of Segment 08 report. All findings SOURCE-OBSERVED; no behavioral probe was executed this pass. Fetch provenance verified at 8ced16c5a67a.*