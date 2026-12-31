# Independent Read-Only Re-Audit — Misora-Editor PR #42

**Repository:** `ImaterialC/Misora-Editor`  
**PR:** [#42](https://github.com/ImaterialC/Misora-Editor/pull/42)  
**Branch:** `codex/pa-05a-xuat-provenance`  
**Audited HEAD:** `cac296b911c825e5ff941d7a99a98a43c48aeadc`  
**Base:** `main` @ `04e46c8b`  
**Correction delta:** `df32d46e...cac296b9`

> **Final verdict: REQUEST CHANGES**

This was an independent, read-only re-audit. No repository files, Git state, commits, or PR status were modified.

---

## 1. Closure matrix

| Finding | Status | Audit conclusion |
|---|---|---|
| **MAJOR-01 — Unified asynchronous stat + SHA refresh** | **PASS** | F8, `TranslatorAssistantDialog`, `BatchTranslateDialog`, and the MTL drawer use asynchronous discovery. Stat verification and SHA-256 processing occur in background workers; Tk updates remain on the main-thread queue. Synchronous `_get_or_build_xuat_index()` remains restricted to the legacy Import workflow. Cleanup preview no longer publishes its private active-only index into the host cache. |
| **MAJOR-02 — Explicit five-state cache lifecycle** | **PASS** | All five states exist: `UNINITIALIZED`, `LOADING`, `READY_EMPTY`, `READY_WITH_DATA`, and `FAILED`. Initial absence, loading, successful empty discovery, and failed discovery are distinguishable. `MTLEngine.translate()` rejects missing or incomplete snapshots when cache use is enabled. |
| **MAJOR-03 — Per-category health and strict fail-closed Review** | **NOT CLOSED** | Substantial fail-closed behavior works: per-category `ScanHealth`, incomplete-snapshot blocking of new provider dispatch, read-only Review on incomplete discovery, suppression of preferred cache selection, invalidation of prior XUAT choices on snapshot changes, and source validation in F8 and legacy dialogs. However, a manual-application bypass remains in the MTL drawer; see **NEW-MAJOR-01**. |
| **MAJOR-04 — Canonical path identity and Windows read-boundary policy** | **PARTIAL** | Canonical identity, reparse-point/symlink rejection, hardlink rejection, category containment, opened-handle identity verification, `GetFinalPathNameByHandleW`, NTFS `ChangeTime`, recent-byte protection, extended-path normalization, and read-only digest verification are implemented. A separately created real Windows NTFS symbolic link is not tested. The open-swap test uses a different copied file and does not directly exercise a same-file final-handle-path substitution. |
| **MAJOR-05 — Tier-2 backup contract specification** | **PASS** | `docs/specs/TIER2_BACKUP_CONTRACT.md` documents the `misora.pristine` lifecycle, `asset.path_id`, `raw_break` mapping, three golden SHA-256 vectors, canonical JSON requirements, crash/recovery table, `BoxSnapshotReplaceDelta`, `_apply_delta`, fail-closed ambiguity handling, and Restore-versus-Undo separation. The tests independently verify all three hashes and canonical serialization. |
| **MINOR-01 — Light/Dark parity and window icons** | **PASS\*** | Light/Dark presentation, `apply_window_icon`, provenance colors, contrast checks, and independent tooltip objects are present. All 20 R1 screenshot files exist in `ImaterialC/Misora-Reference@406c3dee`. Native Windows 125% display scaling remains unverified: the captures use Tk scaling around 125% while Win32 reports 96 DPI. |
| **MINOR-02 — Category-aware refresh totals** | **PASS** | Enabled category totals are reported before the legacy Import callback receives its active-game index. |
| **MINOR-03 — TclError-safe Review teardown** | **PASS** | `review_matches()` catches `TclError` during `wait_window()` and protects modal-grab restoration during teardown. |
| **MINOR-04 — Terminal callbacks, widget guards, and counter initialization** | **PARTIAL** | Exactly-once terminal completion in `xuat_cache.refresh()`, supersession ownership, `_comp_widgets` existence guards, `BatchTranslateDialog` counter initialization, and cancellation/destruction handling are present. A Fetch All cancellation path can leave comparison rows permanently pending; see **NEW-MINOR-01**. |

### Key source references

- `core/xuat_index.py:257-299`
- `core/xuat_index.py:464-534`
- `core/xuat_index.py:689-700`
- `core/mtl_engine.py:187-189`
- `ui/xuat_cache.py:306-324`
- `ui/xuat_cache.py:357-461`
- `misora.py:13403-13423`

---

## 2. Newly discovered findings

### NEW-MAJOR-01 — Stale external results can still be manually applied

**Severity:** MAJOR  
**Area:** MTL drawer / fail-closed provenance

The drawer checks cache generation when an external provider result arrives. However, it does not invalidate or revalidate that result when a later XUAT refresh changes the snapshot.

Relevant evidence:

- `misora.py:13281-13287` — `_publish_xuat()` clears results/statuses/errors only when `ctx[-1] == "XUAT Cache"`. External Google, DeepL, and other provider results remain stored.
- `misora.py:12069-12073` — manual application path.
- `misora.py:12196-12201` — manual application path.
- `misora.py:12502-12509` — manual application path.
- `ui/mixins/mtl_drawer.py:817-824` — queue generation guard validates a result when it arrives, not when it is subsequently applied.

**Reproduction scenario**

1. Enable XUAT caching.
2. Complete a successful discovery with no match for a dialogue.
3. Generate an external Google/DeepL translation.
4. Keep that result in the drawer.
5. Refresh XUAT and introduce an incomplete source or a newly discovered cache match.
6. Select the external engine and invoke Apply Engine, Apply Selected, or Apply All.

The existing external result remains available. The application paths do not require the current cache snapshot to be usable or the original verified-miss decision to remain valid.

This violates the requested manual-apply and source-revision guarantees.

**Required correction**

- Bind external results to their originating XUAT revision and verified-miss decision.
- Revalidate that decision before every manual apply.
- Invalidate stale external results and reusable drawer-cache references when the provenance decision changes.
- Add regression tests for Apply Engine, Apply Selected, and Apply All after a subsequent failed or changed refresh.

This finding alone prevents approval.

### NEW-MINOR-01 — Fetch All cancellation does not terminalize UI rows

**Severity:** MINOR  
**File:** `ui/dialogs/mtl.py`

Relevant evidence:

- `ui/dialogs/mtl.py:965-970`
- `ui/dialogs/mtl.py:987-997`
- `ui/dialogs/mtl.py:776-777`

The Fetch All worker contains:

```python
if cancelled and cancelled.is_set():
    return
```

It exits without posting a terminal result.

Additionally, `_poll_worker_queue()` discards stale results when `_request_current(meta)` returns false.

When another XUAT refresh supersedes the original request:

- The comparison row can remain permanently at `Fetching...`.
- Its Use button remains disabled.
- The user receives no cancellation or refresh-required indication.

**Required correction**

Post a cancellation/stale terminal result for each affected engine and update its comparison row rather than silently returning or discarding without UI feedback.

### NEW-MINOR-02 — Verification documentation is not pinned to final HEAD

**Severity:** MINOR

The 20 updated screenshot files are present, but the walkthrough still describes evidence produced before the final commits.

Evidence:

- `Misora-Reference/PA-05a_Walkthrough.md:5` — identifies `df32d46e` as the tested working-tree baseline and says the report records evidence before the two commits.
- `Misora-Reference/PA-05a_Walkthrough.md:26` — describes the Tier-2 specification changes as locally pending commit.
- `Misora-Reference/PA-05a_Walkthrough.md:40` — says hosted CI and the full repository suite were not run.
- `docs/specs/TIER2_BACKUP_CONTRACT.md:3` — identifies `df32d46e` as its review baseline.

Meanwhile, PR #42's description still reports the older 269/269 test count, 38/38 focused regressions, eight captures, and pending hosted CI.

The final audited HEAD is `cac296b9`.

**Required correction**

Update the walkthrough, Tier-2 specification review metadata, and PR description to identify the final commit and current hosted CI evidence. Preserve the historical pre-commit evidence as historical evidence rather than presenting it as final-HEAD verification.

---

## 3. Legacy test assertion audit

**Result: PASS — zero weakened assertions identified.**

All five updated files were inspected:

1. `test_bugfix_w2b_mtl_concurrency_drawer.py`
2. `test_p3_s11_mtl_threading.py`
3. `test_p3_s20_mtl_drawer_dialogue.py`
4. `test_p3_s21_mtl_drawer_all_script.py`
5. `test_stab_w1_10_batch_rawbytes_mock_deepcopy.py`

Findings:

- No removed assertions.
- No weakened expected values.
- No newly introduced skips.
- Async discovery waits and fixtures were added where required.
- The batch rawbytes test explicitly disables XUAT caching for its provider/undo-only harness. `MTLConfig` defaults to `use_xuat_cache=True`; the explicit `False` is appropriate for this test's isolated purpose. Dedicated PA-05a tests cover cache-enabled behavior.

---

## 4. Governance and scope audit

**PASS**

- `__version__` remains `1.4.15.38`.
- Legacy PNG assets are unchanged.
- `resolve_xuat_text_roots()` has exact source equality with `main`.
- `_clearable_xuat_sets()` has exact source equality with `main`.
- No module-scope `import misora` was found in extracted modules.
- No new worker `after_idle` usage was found.
- No PA-05b offline plugin implementation was introduced.
- No PA-05c backup persistence or Restore implementation was introduced.
- No new Tier-2 runtime JSON sidecar reader/writer was introduced.
- No new subprocess launcher was introduced.
- Tier-2 work remains specification-only.
- N-4 symbol index was regenerated.

**Comparison scope**

- Full PR comparison: 24 changed files.
- Correction delta: 2 commits, 16 changed files.

---

## 5. Hosted CI verification

**Exact HEAD:** `cac296b911c825e5ff941d7a99a98a43c48aeadc`

### Run #49325233503

| Job / step | Result |
|---|---|
| Windows Python 3.12 | SUCCESS |
| Ubuntu Python 3.12 | SUCCESS |
| Step A — BOM-safe in-memory compile | SUCCESS |
| Step B — repository hygiene guards | SUCCESS |
| Step C — N-4 symbol index parity | SUCCESS |
| Step D — verified headless unittest suites | SUCCESS |
| Step E — post-run zero-bytecode assertion | SUCCESS |

### Run #49325234677

| Job | Result |
|---|---|
| `pr42-ai-slices` publish | SUCCESS |

Both runs are associated with the exact audited commit.

**Qualification:** The hosted workflow runs the headless contract suite. It does not execute `test_pa05a_live_tk.py`. Live Tk evidence remains local evidence.

PR #42 remains **OPEN**, is not a draft, and GitHub reports it mergeable.

---

## 6. Final decision

# REQUEST CHANGES

The implementation closes most of the original audit findings, and hosted CI is genuinely green.

However, **MAJOR-03 is not fully closed**.

The MTL drawer permits previously generated external-provider results to survive a changed or incomplete provenance snapshot and subsequently be manually applied without revalidating their originating cache decision.

The Fetch All cancellation defect and stale verification documentation should also be corrected.

**Do not merge PR #42 at `cac296b9`.**

### Required before another approval review

1. Close **NEW-MAJOR-01** with revision-bound external results and apply-time validation.
2. Close **NEW-MINOR-01** with explicit Fetch All cancellation terminal handling.
3. Update final-HEAD verification documentation.
4. Complete the remaining Windows symlink/final-handle verification if full MAJOR-04 dynamic coverage is required.

No merge, push, PR update, or other repository action was performed.
