# UX-04 Implementation Report

## Result

UX-04 Fast Non-Blocking Startup is implemented for `v1.0.122`.

The GUI reveals immediately after widget construction, uses a validated cached
`TruthVersion` when available, runs automatic discovery independently of
`_busy`, presents discovery state in the header, and preserves foreground
discovery, cancellation, shutdown, Delta, preview, queue, and offline paths.

## Source and delivery

- Baseline: `main@9a9b0fa4bf1dfa36667e97c8932089c72fbb4373`
- Branch: `codex/ux-04-fast-startup`
- Commit: `2fec578348a12bf4658dd8a88dce683c5117c8f6`
- Draft PR: [#177](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/177)
- PR head: `2fec578348a12bf4658dd8a88dce683c5117c8f6`
- Working tree: clean; branch is synchronized with its remote

## Implementation summary

### Version discovery and cache

- Added exact-candidate discovery results with endpoint, manifest, cache, and
  built-in evidence classification.
- Added strict endpoint validation that rejects Boolean, float, malformed,
  non-positive, and non-ASCII-decimal values while retaining the public
  integer-returning API.
- Prevented lower endpoint responses, stale generations, and rejected UI
  results from downgrading or publishing the host cache.
- Preserved atomic cache replacement and cross-host entries with serialized
  in-process publication sequencing.
- Kept foreground discovery parallel behavior and added a bounded automatic
  serial daemon path without executor shutdown joins.

### GUI startup and lifecycle

- Removed the fixed TruthVersion splash hold, readiness polling, and delayed
  reveal.
- Added cached/pinned/checking/confirmed/failure/pending header states.
- Added an automatic probe generation, cancellation event, pending refresh
  coalescing, late-event rejection, and shutdown invalidation.
- Added cold-start foreground takeover without joining a stalled automatic
  HTTP request.
- Removed the legacy unqualified miner-generated version adoption event.
- Added guarded version adoption around confirmations, callbacks, chained
  downloads, previews, manifests, queue downloads, and Delta review.
- Preserved reviewed target identity and effective-version preview keys.

### Tests and documentation

- Added deterministic automatic-probe coverage in `tests/test_startup_probe.py`.
- Extended version-finder, startup, settings, preset, and GUI regression tests.
- Updated the owning implementation and roadmap documentation for `v1.0.122`.

## Verification

### Local tests

- Full Windows suite with the historical Story sample staged temporarily:
  `Ran 980 tests in 120.699s` — `OK (skipped=10)`.
- Automatic-probe tests: `11 passed`.
- Version-finder focused tests: `14 passed`.
- GUI settings tests: `57 passed`.
- Preset UI tests: `35 passed`.
- CDB reset regression: `1 passed`.
- `git diff --check`: passed.
- Compile and import checks: passed; reported version `1.0.122`.

### GUI smoke coverage

Simulated Tk/HTTP scenarios returned code 0 for warm startup, cold startup,
pin mode, Delta, offline mode, Settings changes, manual retry, active work,
shutdown, tray behavior, and foreground takeover. The stalled automatic probe
subprocess exited normally while its synthetic HTTP request remained blocked.

### Exact-head CI

- [Validate (ubuntu-latest)](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50165999677): success
- [Validate (windows-latest)](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50165999677): success
- [publish / publish](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/actions/runs/50166000420): success

## Fixture note

The default local `D:\Kyouka-Reference\sample\0000011.unity3d` differs from
the historical SHA required by one existing test. The expected historical file
was staged temporarily from the reference repository for the full-suite run;
no fixture or test file was modified.

## Known limits and follow-up

- Automatic manifest probing is serial and can complete more slowly than the
  existing foreground parallel path while the window remains responsive.
- Foreground HTTP cancellation remains cooperative under existing transport
  semantics.
- Cache publication guarantees cover cooperating in-process writers. Cross-
  process locking remains outside UX-04.
- PR #177 remains draft and unmerged. Merge promotion requires the repository's
  normal review, version, and exact-head CI gates.

