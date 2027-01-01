# Track 1 of 6 implementation handoff | 2027-01-01

Local checkpoint `07978947095c9a6552699a2997354c10f7727da6` on `fix/v1-1-7-audit-remediation-marathon` in `D:\Kyouka-audit-marathon`. Parent `703ec9b448d7c24353cbd3ee85d3b6e1cf4a8efd`. [Rev 2](../Plans/2027-01-01-track1-ci-release-launchers-plan.md) at `516aa1c8`. Clean worktree, no app push, PR or merge. Continue Track 2 here. Version remains 1.1.6.

## Changes and design decisions

- `tests/run_tier.py` preserves dot paths, uses NUL-separated UTF-8 diffs with quoting and rename detection disabled, prioritizes Tier 2 and defaults unknown history to Tier 2. Explicit modules plus sorted extras retain missing-suite failures and include restored suites once. Full discovery remains available via `all`.
- `.github/workflows/quality.yml` and `.github/release/release.py` separate validation from version enforcement. Main PRs and main pushes gate packaging, with preview only on PRs. PRs into fix branches and development pushes validate without a bump. Normal main dispatch gates like a push. Recovery dispatch requires validation, skips packaging and checks the tagged first parent even after a docs-only HEAD. Unchanged docs skip release. Other unchanged versions and invalid jumps fail. Main release identity stays at HEAD and HEAD^1. A multi-commit push ending in docs can still hide earlier changes from this first-parent gate.
- Repository lookup keeps the captured WEB test seam. SHA-256 supports Python 3.10. Uploads retry transient failures with draft reconciliation and checksum verification. Discord records sending once, retries only 429 and uses fixed HTTP descriptions to avoid reflecting secrets. Explicit rejection returns to pending. Uncertain delivery requires operator resolution.
- `.github/release/build.py` reads the local version outside CI. The frozen smoke checks guildhouse plus catalog-only chirps because fallback knows guildhouse. A 64-byte file fails before crypto. A separate 320-byte probe must reach AES-GCM authentication failure with exit 1 while the unrelated CWD stays empty. Lazy imports are static import statements. No speculative collection flags added.
- `.github/workflows/backup-to-gdrive.yml` limits manual and automatic sync to main because all refs share a destination. Read-only permissions, no persisted checkout credentials, no cancellation, apt-only installation and 500 maximum deletions on both paths. Existing Action tags retained, no SHA pins claimed.
- `run_gui.bat`, `run_cli.bat`, `run_gui.sh` retain spec checks and optional dependency fallbacks. [PyPI](https://pypi.org/project/UnityPy/1.25.4/#files) lists Windows x64 wheels for CPython 3.10–3.14. New installs use 1.25.4 without forcing replacement of existing packages. Shell arguments pass through unchanged. `src/bundle_renamer.py` uses timezone.utc. `README.md` removes duplication and mentions pystray. `AGENTS.md` documents release and tier rules.

Removed archived copies from the app only.

- `Reviews/2027-01-01-audit-s01-cdb-masterdb-gpt.md`
- `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s05-media-atlas-renamer-gpt.md`
- `Reviews/2027-01-01-audit-s10-ui-tools-infra-gpt.md`
- `Reviews/2027-01-01-audit-s11-release-ci-docs-gpt.md`

## Syntax checks passed

Python 3.12 py_compile on the four changed Python files, yaml.safe_load on both workflows with static job review, bash -n run_gui.sh, CRLF for both batch files and LF for shell, git diff --check including staged changes. Zero Japanese characters in added or removed lines. Baseline hosted Python quality failed. Checkpoint CI and runtime behavior remain unverified.

## Remaining verification for Final Chores

- [ ] Restore approved lean headless suites from `399f91a9`. Add `tests/test_run_tier.py` cases for path priority, renames, non-ASCII paths, missing/empty history, orphan coverage, deduplication and missing registered modules.
- [ ] Extend `tests/test_release_publication.py` for docs exclusions and transitions, checkout identity, recovery after docs, WEB and digest fallback, upload timeout and reconciliation, permanent failures, 429 bounds and exhaustion, 401, 500, malformed receipts, redaction and duplicate prevention.
- [ ] Exercise Windows launchers, Python 3.10 startup, missing wheels and shell argument handling. Build with PyInstaller 6.16.0 and verify both frozen probes, negative dependency cases and portable isolation.
- [ ] Verify all five event paths, credential-free public tag lookup and both backup filters with safe dry runs. Review Action pins against verified upstream revisions.
- [ ] After Track 6 reconcile the version from live main, update the three version locations and deferred status, roadmap and ledger lists. Run final tiers, lint and exact-head Windows/Ubuntu CI before promotion.

[HANDOFF: READY FOR TRACK 2 (S01) — TESTS DEFERRED]
