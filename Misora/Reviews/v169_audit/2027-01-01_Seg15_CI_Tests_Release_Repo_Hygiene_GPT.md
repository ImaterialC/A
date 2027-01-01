# Segment 15 — CI, Tests, Release Automation & Repository Hygiene

**Target:** `ImaterialC/Misora-Editor` `main` at `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)  
**Audit date:** 2027-01-01  
**Scope:** CI/release/Riri/Drive workflows, Gemini index builder, tier runner and architecture/release tests, symbol index generator, release helpers, launchers, requirements, ignore rules and root project guidance.

**Evidence labels:** `SOURCE-OBSERVED` means established from canonical source at the pinned commit, tracked-tree metadata, or recorded hosted GitHub Actions run metadata. No finding is labeled `PROVEN-IN-SANDBOX`: this environment could not resolve `github.com` to obtain a local checkout, so the requested local Python probes were not executable here. The GitHub reader did expose the exact commit and the hosted workflow runs for it; those records are not represented as local test execution.

## 1. BUG (P0/P1/P2)

### BUG-15-01 — P1 — Headless CI is deterministically blocked by the AGENTS size ceiling

**SOURCE-OBSERVED**

- `.github/workflows/ci-headless.yml:92-96` sets a hard `AGENTS.md` maximum of **6,144 bytes** and asserts the checked-out file does not exceed it.
- The tracked blob for `AGENTS.md` at the audited SHA is **6,250 bytes**, i.e. **106 bytes over the limit**. `PROJECT_STATE.md` is 14,007 bytes against its 15,360-byte limit and is not the offending file.
- Hosted run `53057041631` on this exact SHA failed on **both** `ubuntu-latest` and `windows-latest` at **Step B — repository hygiene guards**. Step A compile passed; Steps C, D and E were skipped. The same result on two OSes matches the deterministic size assertion.
- `.github/workflows/release.yml:44-48` only proceeds from a `workflow_run` when the head branch/repository match and the CI conclusion is `success`. The release workflow run `53057074145` for this CI result was consequently **skipped**.

This is a release-blocking CI gate, not a hypothetical local cleanliness concern. Reduce `AGENTS.md` below 6,144 bytes (preferably leave a small margin) or deliberately revise the documented limit and its rationale. Then rerun the push workflow and confirm that Step D and Step C actually execute. Do not mark the release path verified based on the successful compile step alone.

### BUG-15-02 — P2 — Project-state version and verification snapshot are stale

**SOURCE-OBSERVED**

- `PROJECT_STATE.md:3-4` calls its snapshot `v1.6.4` and says the root version authority is `1.6.4`.
- The canonical `__version__` is `1.6.9` at `__init__.py:2`.
- `PROJECT_STATE.md:33` describes tier pruning as “uncommitted on `v1.6.4`” and says full Tier 1/2 execution is pending. In this audited commit the tier runner and corresponding workflow are committed; the current hosted run does not validate them because Step B failed before they ran.
- The subsequent verification and active-work paragraphs at `PROJECT_STATE.md:34-46` continue to present older v1.6.1/v1.6.2 snapshots and work items as the current summary.

This misstates both version authority and verification lifecycle. Update the snapshot/version field and rewrite the verification paragraph to record the actual v1.6.9 CI status, clearly distinguish historical gates from current evidence, and remove resolved/stale active-state claims. The correct present statement is “Tier 1/2 not yet executed on this pinned commit” rather than the historical `v1.6.4` wording.

### BUG-15-03 — P2 — Auto-tiering leaves changes to the main application host at Tier 1

**SOURCE-OBSERVED**

- `tests/run_tier.py:109-137` lists the path prefixes that promote a change to Tier 2; these cover `ui/` and selected `core/` domains but not root `misora.py`.
- `tests/run_tier.py:139-144` has only `.github/workflows/ci-headless.yml` and `tests/run_tier.py` as Tier 2 exact paths. `misora.py` is not listed.
- `tests/run_tier.py:149-165` defaults every unmatched changed path to Tier 1. Thus a change limited to `misora.py` resolves to Tier 1, while Tier 2's additional 23 modules are not loaded (`tests/run_tier.py:41-65,199-207`).
- The architectural guard itself treats `MisoraApp`'s nine-mixin order as a contract (`tests/test_architecture_guard.py:15-25,79-97`), and the root host remains the integration point for those mixins.

A host-only edit can alter UI event wiring, lifecycle integration, or host-to-kernel behavior without running the subsystem/UI-mixin contracts reserved for Tier 2. Consider promoting `misora.py` changes to Tier 2, or splitting the path classification by explicit host-risk rules. Keep the Tier 1 safety tests as the baseline; the point is to avoid accidentally under-testing a high-centrality integration file.

### Probe execution status (pinned commit)

The requested local commands — `python -B -m tests.run_tier --tier 1`, the standalone architecture/release test modules, and `python -B tools/generate_symbol_index.py --check` — were **not run**: no local checkout could be obtained in this sandbox. This is an environment limitation, not a passing result. The hosted run confirms Step A passed, Step B failed, and Steps C/D/E were skipped on the audited SHA. In particular, there is no Tier 1 pass count and no symbol-index parity result to report for this commit.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### OVERENG-15-01 — Local PyInstaller builds leave generated files unignored

**SOURCE-OBSERVED**

- `tools/release/build_exe.py:13-16,35` supplies a custom `--distpath`, but does not set PyInstaller's `--workpath` or `--specpath`; it runs PyInstaller with the repository root as `cwd`.
- `.gitignore:1-51` does not ignore `dist/`, `build/`, or `*.spec`.

A local invocation can therefore leave the executable under `dist/`, intermediate build files under `build/`, and a generated `.spec` file beside the source. These are normal build products, but the current ignore policy does not keep them out of working-tree noise. Add the three targeted ignore patterns or explicitly place work/spec outputs under a dedicated ignored build directory. The audited Git tree contains no tracked build/cache artifacts; this finding concerns future local build output, not evidence of committed pollution.

## 3. OPINI / KRITIK / SARAN (OPINION)

### OPINION-15-01 — Treat the Drive job as a destructive mirror unless retention is added

**SOURCE-OBSERVED**

- `.github/workflows/backup-to-gdrive.yml:74-98` uses `rclone sync`; when the filter exists, it additionally uses `--delete-excluded`.
- `.github/workflows/backup-to-gdrive.yml:81-89` applies `.gdrive-sync-filter` to the destination mirror. The workflow has no separate dated snapshot/retention stage.

This may be the intended mirror semantics, but it is not equivalent to an append-only backup: source deletions and newly excluded paths can delete destination copies. Rename/document it as a mirror, or add Drive versioning / dated snapshots / a separate retention layer before relying on it as the only recovery copy. Also consider an explicit minimal `permissions: contents: read` block at workflow level (`backup-to-gdrive.yml:1-30`).

### OPINION-15-02 — Pin the remaining mutable build/supply-chain inputs

**SOURCE-OBSERVED**

- The workflows use mutable major-version action references such as `actions/checkout@v4`, `actions/setup-python@v5`, and artifact actions `@v4` (`.github/workflows/ci-headless.yml`, `.github/workflows/release.yml`, and `.github/workflows/backup-to-gdrive.yml`).
- `backup-to-gdrive.yml:50-55` installs rclone from the runner package repository or falls back to `curl | sudo bash` without pinning a version or verifying a fixed checksum.
- By contrast, `riri-ai-slices.yml:23-34` pins its reusable Riri workflow to a full commit SHA.

The existing Riri pin demonstrates the more reproducible pattern. Pin third-party Actions to reviewed full SHAs, and pin/checksum the rclone installer or use a known package version. This is supply-chain hardening advice, not evidence of a currently compromised action or installer.

### OPINION-15-03 — Release tests cover formatting guards, not the release happy path

**SOURCE-OBSERVED**

- `tests/test_release.py:11-37` contains three tests: Discord payload length/mention suppression, context/greeting selection, and rejection of an invalid webhook destination.
- It does not test a successful webhook response, HTTP/network failure variants, direct-release event parsing, release-note generation from a real changelog/tag context, or the generated executable.
- `tools/release/build_exe.py:9-35` constructs the Windows PyInstaller command and resource list, but no test in `test_release.py` verifies that the one-file executable starts on a clean Windows runner or that runtime-opened resources are present.
- `tools/release/release_notes.py:50-90` generates release artifacts and handles operator-created release events; these branches likewise have no direct contract test in the small release test module.

Add offline mocks for success/error webhook responses and representative GitHub release event JSON; test changelog fallback and malformed/missing artifact cases. Follow the build with a clean Windows smoke test of the EXE and its file-backed assets. The test-mode preview is useful, but it is not a substitute for testing the production path.

### OPINION-15-04 — Test pruning reduced guard count; preserve behavior-focused coverage

**SOURCE-OBSERVED**

- `tests/test_architecture_guard.py:1-5,28-97` explicitly replaces 13 historical DEF-10 extraction test files. Its four test methods check AST import boundaries, two pure-module boundaries, the `MisoraApp` MRO prefix, and index path declarations; they do not establish runtime behavior of each mixin.
- `tools/generate_symbol_index.py` describes the output as a navigation aid and indexes top-level declarations and immediate class methods, not call reachability or runtime behavior.
- `tests/run_tier.py:24-65` retains 14 Tier 1 and 23 additional Tier 2 modules, but the current hosted CI never got past the hygiene gate, so those counts are suite registrations, not current passing evidence.

Pruning duplicate/static tests is reasonable, but keep representative integration tests for the most failure-prone host/mixin seams and run Tier 2 on host/UI integration changes. Treat the symbol index as navigation only, as its own documentation already instructs.

### OPINION-15-05 — Align developer dependency policy and review Gemini bundle scope

**SOURCE-OBSERVED**

- Root `requirements.txt:1-2` permits `UnityPy>=1.20.0` and `Pillow>=10.0.0`, while `tools/release/requirements.txt` pins the build environment. Developer installs can therefore resolve materially different runtime dependency versions from the release environment.
- `tools/release/requirements.txt` includes `fmod_toolkit` and `pyfmodex`, while `tools/release/build_exe.py:18-21` explicitly excludes those modules from the packaged application. Confirm whether they are genuinely needed to build/analyse the app; remove them from the release environment if not.
- `.github/scripts/build_gemini_index.py:74-82,137-185` walks the whole checkout, then writes a tree and a capped text bundle; individual files over 200 KiB and aggregate inputs beyond 5 MiB are skipped. There are no direct tests in the audited tier lists for candidate selection, cap reporting, encoding replacement, or inclusion of generated/local files.
- `.github/workflows/backup-to-gdrive.yml:36-48` generates this index immediately before syncing it to Drive.

Consider a small fixture-driven test for inclusion/exclusion and byte caps, and make the bundle input policy explicit (tracked-only versus whole workspace). A tracked-only policy reduces the chance that future workflow steps accidentally add a local/configuration text file to the AI context bundle. Separately, align root runtime dependency constraints with a tested lock/upper-bound policy so developer and release environments are reproducible.

### Additional source observations (no defect found)

- `tools/release/misora_announce.py:61-88,91-119` validates the Discord host/path and HTTPS scheme, sets `allowed_mentions` explicitly, requests `wait=true`, disables redirects, applies a 20-second timeout, and requires a response ID before claiming delivery. No webhook secret is logged in the observed code path.
- `tools/release/release_notes.py:50-79` calculates the EXE SHA-256, includes it in metadata, and `.github/workflows/release.yml:138-143` verifies that digest before publishing. The workflow checks for an existing tag/release before creating it (`release.yml:131-143`).
- `.github/workflows/riri-ai-slices.yml:21-34` grants write permission only to the reusable publishing job and pins the reusable workflow by full commit SHA. The pinned reusable workflow also constrains same-repository PR handling.
- `misora.bat:6-27` prefers Python 3.12 and has versioned windowless fallbacks; `misora_console.bat:8-27` mirrors that selection while preserving console diagnostics. No static argument-forwarding or launcher control-flow defect was identified.
- The pinned Git tree has 37 `tests/test_*.py` modules and no tracked build/cache/log matches (`.pyc`, `.pyo`, `.exe`, `.dll`, `dist/`, `build/`, `.venv/`, `__pycache__/`, or `node_modules/`). This establishes tracked-tree hygiene only; it does not establish the state of any developer's local untracked/ignored files.
