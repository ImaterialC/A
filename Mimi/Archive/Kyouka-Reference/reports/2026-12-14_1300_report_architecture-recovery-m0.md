# M0 Architecture Recovery Execution Report

- Timestamp: 2026-12-14 13:00 Asia/Bangkok (2026-12-14 06:00 UTC)
- Agent/model: Codex / GPT-6
- Branch: `docs/architecture-recovery-m0`
- PR: #15, Draft, https://github.com/ImaterialC/Leave-it-to-Mimi/pull/15
- Base SHA: `7393a2f8099c5e0ff36628ba15a94ae41280c68f`
- Head SHA: `32b3188b76837b8b9b2f799022d9b8aa32cefb9e`
- CI run: `49223165111`, Ubuntu and Windows passed
- Verification metrics: hygiene pass; Ruff pass; pytest pass; 9 files changed, 112 insertions and 1 deletion; docs only

## Delivered

Added ADR-0011 through ADR-0015, updated the ADR index and added Architecture Recovery pointers to the README and RFC. Added `docs/CODEC_SPEC.md` with the DLL version, hash-layer distinction, and parity matrix. No Python, tests, config, schema, migration, or translation corpus paths changed.

## Local verification

- `py -3.12 scripts/check_repo_hygiene.py`: passed
- `py -3.12 -m ruff check src tests scripts`: passed
- `py -3.12 -m pytest -q --tb=short`: passed
- `git diff --check`: passed

## CI

GitHub Actions run `49223165111` on head `32b3188b76837b8b9b2f799022d9b8aa32cefb9e`. Both `Validate (ubuntu-latest)` and `Validate (windows-latest)` passed on the exact head SHA.

## Evidence limitation

The supplied recovery brief gave DLL SHA-256 only as the prefix `f64f0d2d...` and config hashes as prefixes. The spec records those as abbreviated reported values and labels Git blob versus Windows checkout layers. Complete digests remain unverified in the supplied evidence.

## Follow-up: PR #15 audit corrections

- Follow-up head: `05cb649c4a14667c9367bdc3fc62ace248d12405` on `docs/architecture-recovery-m0`.
- Corrected the duplicate README banner, ADR status references and ADR-0015 link.
- Added the full pinned DLL and config hashes, verified config settings and reader parity metrics.
- Specified the canonical composite key orders and DR-02 read-only target preview boundary.
- Local hygiene, Ruff, pytest, diff check, and relative Markdown link checks passed.
- CI run `49265689782`: Ubuntu passed. Windows was still running pytest when this note was appended.

CI run `49265689782` completed successfully. Both `Validate (ubuntu-latest)` and `Validate (windows-latest)` passed on head `05cb649c4a14667c9367bdc3fc62ace248d12405`.
