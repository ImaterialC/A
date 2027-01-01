# Independent Adversarial Audit — S11: Windows Portable EXE, Release Automation, Discord, CI & Documentation

**Audit date:** 2027-01-01  
**Repository:** [ImaterialC/Kyouka-Asset-Explorer](https://github.com/ImaterialC/Kyouka-Asset-Explorer)  
**Audited ref:** `main` @ `81fcce33c4fa2f508e6f746d76a61c97ddfa2016`  
**Application:** v1.1.6  
**Scope:** The 17 paths named in the S11 request, plus the directly relevant launcher/config/test and root-doc context needed to validate their contracts.

## Executive verdict

The Windows one-file packaging and release state machine are materially better engineered than the size of the repository might suggest. The exact audited main head has green Ubuntu and Windows validation, a successful Windows EXE build, a successful publish job, and successful Riri/GDrive workflow runs. The release logic has sensible identity binding, SHA-256 verification, a draft-before-publish step, allowlisted Discord hosts, mention suppression, and a durable manual recovery path for uncertain sends. I found no confirmed missing PyInstaller data-file defect or release-integrity bypass in this audit.

The biggest concern is **validation coverage, not the packaging implementation**. The v1.1.4 test-pruning change removed 71 test files, including substantial headless data-safety/parser suites. The replacement 16-suite inventory does not cover several important modules. On top of that, `tests/run_tier.py` has a path-normalization bug that defeats its explicit Tier 2 workflow rule and silently classifies multiple parser-critical modules as Tier 1. Documentation then compounds the problem: `IMPLEMENTATION_STATUS.md` still describes a 1.0.121 baseline and references many test files that no longer exist.

### Finding summary

| ID | Severity | Finding |
|---|---|---|
| S11-01 | **High** | Risk-tier classifier under-runs workflow and parser changes |
| S11-02 | **High** | v1.1.4 pruning removed substantive regression coverage, not just brittle GUI mocks |
| S11-03 | **Medium** | Implementation status and roadmap are materially stale / self-contradictory |
| S11-04 | **Medium** | Google Drive backup combines unpinned privileged installer with destructive mirror semantics |
| S11-05 | **Low** | Launchers do not provision/check the declared cryptography dependency |
| S11-06 | **Low** | Frozen EXE smoke test is useful but does not exercise the frozen GUI/resource path |
| S11-07 | **Low** | Discord 4xx handling loses rate-limit/retry diagnostics |
| S11-08 | **Low** | Mutable Action tags leave avoidable supply-chain drift exposure |

No Critical finding was substantiated. Findings are tagged individually with the requested evidence labels.

## 1. Real bugs and risks

### S11-01 — Risk-tier classifier under-runs workflow and parser changes

**Severity: High**  
**Evidence: [SANDBOX-PROVEN] [STATIC-VERIFIED]**  
**Location:** `tests/run_tier.py:43-98,103-115` — `_TIER0_*`, `_TIER2_*`, `classify_path()`, `resolve_tier()`.

The normalizer at line 104 uses:

`raw_path.strip().replace("\\", "/").lstrip("./")`

`str.lstrip("./")` does not remove one literal leading `./` prefix. It removes every leading character that is either a dot or slash. Therefore `.github/workflows/quality.yml` becomes `github/workflows/quality.yml`. The explicit Tier 2 entry at `_TIER2_EXACT` can never match the normal path reported by Git for that workflow. Since unrecognized paths default to Tier 1, this is a silent downgrade, not a hard failure.

I ran the pinned classifier implementation in the sandbox. Results included:

| Changed path | Actual tier | Intended / practical concern |
|---|---:|---|
| `.github/workflows/quality.yml` | 1 | Explicitly listed in `_TIER2_EXACT`, but unreachable |
| `.github/workflows/riri-ai-slices.yml` | 1 | Workflow change receives only Tier 1 |
| `.github/workflows/backup-to-gdrive.yml` | 1 | Workflow change receives only Tier 1 |
| `src/asset_bundle.py` | 1 | Core Unity parser path not covered by Tier 2 |
| `src/typetree_provider.py` | 1 | Parser/provider path not covered by Tier 2 |
| `src/monobehaviour_extractors.py` | 1 | Parser/extractor path not covered by Tier 2 |
| `src/parser_lab.py` | 1 | Parser acceptance/reporting path not covered by Tier 2 |
| `src/unity_text.py` / `src/unity_text_export.py` | 1 | Text parsing/export paths not covered by Tier 2 |
| `requirements.txt` | 0 | The broad `.txt` suffix rule skips unit tests |
| `src/ui/settings_tab.py` | 0 | Deliberate Tier 0 policy, but no behavioral GUI suite remains |

Tier 2 currently recognizes some parser families (for example `src/coneshell`, `src/story_`, `src/cysp`, and `src/cdb`), but the prefix list omits multiple top-level parser modules. It also makes the build/test result sensitive to whether a refactor happens to retain a recognized filename prefix. Changes to the runner's own workflow file are likewise not classified as intended.

This matters on the audited v1.1.6 commit. The commit changed `src/dataminer.py` and `src/gui.py`, while its other changed paths were docs/version metadata. The classifier therefore selects Tier 1. That tier contains nine fixed modules and does not contain a focused dataminer-preview or download-handoff regression suite. The exact-head quality run is green, but the selected test set is not a meaningful regression oracle for the new resolved-version handoff behavior.

**Recommended correction:** replace `lstrip("./")` with a loop that removes only exact leading `./` components; add explicit rules for the omitted parser modules; and add direct unit tests for the path-to-tier mapping. Treat `.github/workflows/**`, packaging/release code, dependency files, and unknown `src/**` paths conservatively. A changed-path classifier should fail toward more validation, not less.

### S11-02 — v1.1.4 pruning removed substantive regression coverage

**Severity: High**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** `tests/run_tier.py:21-41,149-157`; pruning commit [`5b7f7f50`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/commit/5b7f7f50aea4753ada966c3310ca6d76f139dccd) (“adopt risk-tiered runner and prune GUI/mock tests”).

The v1.1.3 → v1.1.4 comparison shows **71 deleted files under `tests/`** and one replacement runner. Thirty-four deleted test files had more than 100 lines removed. The current tree has 16 `test_*.py` modules (9 in Tier 1 and 7 additional in Tier 2). A narrower CI suite can be a good trade-off; deleting high-value headless tests is not.

Examples of deleted suites with substantial, non-widget coverage include:

- `test_download_reliability.py` (1,430 lines), `test_dataminer_content_preview.py` (657), `test_dataminer_planners.py` (550), `test_dataminer_workers.py` (388), and `test_download_handoff.py` (317).
- `test_delta_update.py` (1,286), `test_bundle_content_filter.py` (1,140), `test_bundle_content_index.py` (191), and `test_db_updater.py` (1,104).
- `test_cdb_master_adapter.py` (2,716), `test_cdb_anchor_map.py` (2,727), `test_cdb_full_extract.py` (902), and `test_cdb_acquisition.py` (676).
- `test_asset_inventory.py` (1,463), `test_typetree_provider.py`, `test_parser_lab.py`, `test_monobehaviour_extractors.py`, and `test_unity_text_export.py`.

These are not all brittle Tkinter interaction tests. They exercise queue retention, retry identity, download/conversion boundaries, data-adapter behavior, parser bounds, export correctness, and provenance—precisely the areas where a regression can silently corrupt or misrepresent user data. Many of the removed files have no replacement module in the current 16-suite inventory.

The current `test_release_publication.py` is also small: four tests cover draft publication by ID, public URL validation, checksum mismatch, and a previously sent announcement. That is useful smoke coverage, but it does not replace a focused suite for the new HTTP/Discord state machine, build contents, or release-note rendering.

**Assessment of “the right 16 suites”:** 16 is not inherently too few. The *content* of the 16 is too narrow for the current source surface. Keep the risk-tier runner, retain the worthwhile removal of low-value widget-mock suites, but restore high-signal headless tests for dataminer planning/reliability/handoff, Delta, DB/CDB adapters, inventory, TypeTree/MonoBehaviour/parser/export, and bundle filtering. Slow tests can run in a scheduled or separate job rather than being deleted. Every critical behavior should have an owner test and an explicit tier mapping.

### S11-03 — Current implementation status and roadmap are materially stale

**Severity: Medium**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** `IMPLEMENTATION_STATUS.md:3,7-12,18-41`; `ROADMAP.md:3-4,25-56,73-75,114-130`; `README.md:94-96`.

The repository head is v1.1.6, but `IMPLEMENTATION_STATUS.md:3` still calls v1.0.121 at commit `9a9b0fa4...` the “Verified main baseline”, proposes v1.0.122, and dates itself 18 December 2026. The file's own status key says “Implemented” means present in current source **and covered by relevant tests** (lines 7–12), yet numerous rows point to test files absent from the current tests tree. Examples include `test_startup_probe.py`, `test_startup_splash.py`, `test_progress_telemetry.py`, `test_completion_popup_and_tray.py`, `test_pipelined_dataminer.py`, `test_download_handoff.py`, `test_download_reliability.py`, `test_process_control.py`, `test_db_updater.py`, and `test_cdb_master_adapter.py`.

That turns the implementation-status table from a merely old snapshot into a misleading test-coverage map. It also makes the “Implemented” status definition unverifiable from the files it lists.

`ROADMAP.md:3-4` still advertises baseline 1.0.138 / proposed 1.0.139 and a 25 December checkpoint. It later says completed milestones are “through v1.0.138” (line 75), despite its own earlier sections calling M-08 complete at v1.0.150 and M-01/M-02 complete at v1.0.153 (lines 35 and 49–50). The active M-03 field-test gate also names v1.0.113–v1.0.138 (line 56), while main has advanced to 1.1.6.

There is some good documentation hygiene: `LEDGER.md` correctly identifies revision 1.1.6, and `AGENTS.md` has a useful ownership contract. `ACTIVE_AUDIT_HANDOFF.md` and `CDB_PHASE_B_STATUS.md` explicitly declare themselves historical snapshots, so they should not be treated as live truth. However, the “ACTIVE” handoff filename and `AGENTS.md`'s instruction that current session recovery belongs there are confusing when the file itself says its body is pre-v1.0.121.

Finally, `README.md:94-96` repeats the same long CDB/product-boundary paragraph twice.

**Recommended correction:** update `IMPLEMENTATION_STATUS.md` from current source and current test inventory; mark untested capabilities honestly; refresh the roadmap baseline and completed-milestone boundary; and move/rename explicitly historical handoffs when convenient. Remove the duplicate README paragraph. Do not indiscriminately delete root docs: README, AGENTS, AI_INDEX, PROJECT_BRIEF, ROADMAP, IMPLEMENTATION_STATUS, LEDGER, and RESEARCH_NOTES each have a distinct stated owner/purpose.

### S11-04 — Google Drive backup uses an unpinned privileged installer and destructive mirror semantics

**Severity: Medium**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** `.github/workflows/backup-to-gdrive.yml:12-15,50-72,74-103`; `.gdrive-sync-filter:3-6`.

The workflow installs rclone with `curl -fsSL https://rclone.org/install.sh | sudo bash` when the package is not available (lines 50–55). That executes a live remote installer as root without pinning a release version or verifying a binary checksum/signature. This is an avoidable supply-chain exposure in a workflow that holds a long-lived Google Drive configuration secret.

The sync step then runs `rclone sync` with `--delete-excluded` (lines 81–89). The filter explicitly says unmatched files are included (filter lines 3–6), and excluded items are deleted from the destination. This is valid mirror behavior, but a mistaken filter edit, root-folder change, or source cleanup can remove remote backup data. There is no dry-run/delete-count guard or versioned snapshot in the workflow.

The secret handling itself is reasonable: the secret is passed through an environment variable, written with mode 600, minimally checked for the `[gdrive]` section, and removed in an `always()` cleanup step. The shell variables used for repository and commit metadata are environment variables rather than interpolated shell source.

**Recommended correction:** pin the rclone release and verify its published checksum; explicitly set `permissions: contents: read`; add a dry-run or deletion-threshold guard for unexpectedly large remote deletions; and enable Drive retention/versioning or a dated snapshot before destructive synchronization. This is a risk finding, not evidence that a backup has already been lost.

### S11-05 — Python launchers do not provision/check the declared cryptography dependency

**Severity: Low**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** `requirements.txt:1-4`; `run_gui.bat:66-90`; `run_cli.bat:65-87`; `run_gui.sh:31-43`; `src/coneshell_v3.py:20-21,58-68`.

The supported manual installation includes `cryptography>=42.0.0`, but all three helper launchers only check/install requests, Pillow, and UnityPy. On a fresh Python environment launched via `.bat` or `.sh`, the application can open while the Coneshell V3 cryptographic stages remain unavailable. `src/coneshell_v3.py` intentionally lazy-imports cryptography and reports a missing dependency at the relevant stage, so this is a feature-availability gap rather than a startup crash.

**Recommended correction:** either install/check cryptography in each launcher or explicitly warn that CDB cryptographic inspection requires `pip install -r requirements.txt`. Keep the optional/lazy failure behavior if raw download-only installations are intentionally supported.

### S11-06 — Frozen EXE smoke test does not exercise the frozen GUI/resource path

**Severity: Low**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** `.github/release/build.py:16-33`; `.github/workflows/quality.yml:56-63,91-100`.

The build command includes assets, config, the src package initializer, and `--collect-all UnityPy`. The smoke test launches the resulting one-file EXE from an unrelated temporary working directory with `--app-version` and `--help`, checks the version/help output, checks that `KyoukaData` exists beside the EXE, and verifies that the temporary working directory stayed clean. This is a useful portable-layout check.

It does **not** start the frozen GUI, resolve a bundled icon/image/config resource from the frozen runtime, or perform a minimal UnityPy/CDB dependency import through the frozen executable. The separate CI GUI import is an unfrozen Python import. This is a coverage gap, not proof of a packaging failure: the exact-head Windows EXE job passed.

**Recommended correction:** add a frozen-executable self-check that resolves representative bundled assets/config and imports the optional parser dependency; where practical, run a GUI startup smoke test on Windows with a virtual display/desktop session. Retain the current temporary-CWD/KyoukaData test because it catches a real portable-path regression.

### S11-07 — Discord 4xx handling discards rate-limit diagnostics

**Severity: Low**  
**Evidence: [STATIC-VERIFIED] [SANDBOX-PROVEN]**  
**Location:** `.github/release/release.py:180-204,207-232` — `send()`, `announce()`.

The uncertainty handling is good: state is persisted as `sending` before POST, a non-4xx ambiguous response stays in `sending`, and a rerun requires a real message ID or explicit `confirmed-absent`. This is a sensible anti-duplicate design.

The weak point is that every 4xx response returns `None` without preserving the HTTP status, response body, or `Retry-After` information. `announce()` then resets state to `pending` and raises the same generic “Discord rejected the post” error. A 429 rate limit and a permanent 400/401/403/404 therefore look identical in the workflow logs. Manual rerun is possible, but automatic backoff and actionable diagnostics are absent.

**Recommended correction:** capture status and a sanitized response body; treat 429 separately using the server's retry interval; keep permanent 4xx failures non-retryable until configuration/content is fixed. Preserve the existing `sending` recovery rule for network/5xx ambiguity.

### S11-08 — Mutable GitHub Action tags leave avoidable supply-chain drift exposure

**Severity: Low**  
**Evidence: [STATIC-VERIFIED]**  
**Location:** `.github/workflows/quality.yml:49,53,101,135`; `.github/workflows/backup-to-gdrive.yml:34`.

The quality and backup workflows use version tags such as `actions/checkout@v4`, `actions/setup-python@v5`, and artifact actions at `@v4`. These tags are mutable. In contrast, the Riri reusable workflow is pinned to an immutable commit SHA (`.github/workflows/riri-ai-slices.yml:48-60`) and has minimal job permissions.

No malicious change or current exploit was identified. Pinning third-party actions to reviewed full commit SHAs, with Dependabot/Renovate or a controlled update process, would make workflow behavior more reproducible and reduce tag-retargeting risk.

## 2. Overengineered / impractical choices

### Test-pruning trade-off

The principle behind v1.1.4 is sound: don't run every slow test for a markdown or cosmetic asset change, and don't preserve brittle widget-mock tests just to maintain a large test count. The implementation went too far by removing entire groups of high-value, headless tests. The right response is not to return to “run everything on every change”; it is to preserve critical regression coverage and route it correctly.

A practical balance would be:

1. **Fast required tier:** path safety, runtime state, manifests, downloader integrity, worker policy, release state, CLI contracts.
2. **Parser/data tier:** binary/parser boundaries, TypeTree/extractors, inventory/index, DB/CDB adapter, data exports, Delta and download/conversion recovery.
3. **GUI integration tier:** a small number of genuine state/launch/handoff tests, not large suites that assert implementation details of individual Tk widgets.
4. **Slow/acceptance tier:** real external-tool or sample-driven acceptance where dependencies/fixtures are available; clearly report skips and provenance.

Keep 16 as a fast core if desired, but restore the substantive data-safety tests and add explicit mappings. A suite count is not a coverage strategy.

### Release ceremony

The release state machine is not obviously overengineered for its specific requirements. Draft creation, immutable commit identity, checksum verification before and after publication, and operator resolution of ambiguous Discord delivery are all defensible safeguards. The base64 state marker in release notes is unusual, but it gives the workflow durable resume state without a separate database. I would keep the integrity checks and improve tests/diagnostics rather than rewrite the pipeline.

One policy is unnecessarily expensive: `AGENTS.md`'s versioning rule requires every merged PR, including documentation-only PRs, to increment the application patch version. On every main push, `quality.yml` runs the Windows EXE/package and publish path; `release.py` then requires the next version transition. As a result, a typo fix or status-doc refresh can become a new downloadable EXE release and Discord announcement. Separate “merge documentation” from “ship a new application version”, or add an explicit release trigger so routine docs-only changes do not create release noise.

### Workflow complexity

The Windows + Ubuntu validation matrix is justified for a cross-platform Python application, and the Windows one-file build on PRs is a useful packaging guard. The Riri mirror workflow is relatively disciplined: no global token permissions, narrowly scoped job permissions, numeric PR input validation, and an immutable reusable-workflow SHA. These should be retained.

The GDrive workflow is the least defensible part of the automation: its goal is clear, but live root-level installer execution plus destructive sync semantics deserve more guardrails. The generated Gemini index also has explicit per-file and total-size caps and records skipped files; that is preferable to an unbounded source dump.

### Root documentation clutter

There are 12 root Markdown documents, but a count alone is not a reason to delete them. README, AGENTS, AI_INDEX, PROJECT_BRIEF, IMPLEMENTATION_STATUS, ROADMAP, LEDGER, RESEARCH_NOTES, and THIRD_PARTY_NOTICES have reasonably distinct jobs. `AI_BOOTSTRAP.md` is explicitly an optional bootstrap for clients that do not auto-load repo instructions. `CDB_PHASE_B_STATUS.md` has an explicit historical archive notice.

The weakest case is `ACTIVE_AUDIT_HANDOFF.md`: the filename still suggests an active handoff, while the opening notice says the body is a pre-v1.0.121 historical snapshot. Move it to an archive/history location or rename it to make its status unambiguous, then fix the references. Above all, refresh the live status indexes before adding more root docs.

## 3. Opinions, criticisms, and prioritized recommendations

1. **Fix the tier classifier first.** This is a small, high-leverage defect. Normalize path components without deleting leading dots, map parser modules explicitly, and add classification unit tests. Prefer safe over-classification to silent downgrades.
2. **Restore headless regression tests.** Bring back data-loss, retry, handoff, Delta, adapter, inventory, and parser tests. If runtime or CI costs are too high, split the schedule; do not erase the regression oracle.
3. **Reconcile live docs against the pinned tree.** Bring `IMPLEMENTATION_STATUS.md` and `ROADMAP.md` to v1.1.6, remove references to missing test modules, and clearly mark what remains implemented-but-uncovered versus tested.
4. **Harden backup operations.** Pin rclone, scope the token, protect the destination with retention/versioning, and guard large deletion sets.
5. **Improve release failure diagnostics.** Preserve the current anti-duplicate design; add rate-limit backoff and mock coverage for publish/upload failures, invalid webhook, 429/5xx, malformed receipt, marker corruption, and resume transitions.
6. **Decouple docs from product releases.** Keep version increments for application changes, but make a documentation-only correction eligible to merge without building and announcing another EXE.
7. **Preserve Windows portability tests.** Extend them to frozen assets/config and optional imports; do not infer from a successful PyInstaller build alone that every frozen runtime feature is available.

### Positive controls worth preserving

- `build.py` uses one-file console-capable packaging and explicitly tests operation from a separate working directory.
- `release.py` ties publication state to `GITHUB_SHA`, version transition, commit/tag identity, file size, and SHA-256; the public asset is re-downloaded and checked.
- Discord sends are host-allowlisted, HTTPS-only, mention-suppressed, and use a pre-send durable state transition. Ambiguous delivery is not blindly retried.
- `quality.yml` uses read-only permissions for validation and a separate write-capable publish job. The Windows build job has checkout credentials disabled.
- `riri-ai-slices.yml` scopes token permissions by job and pins its reusable workflow by immutable SHA.
- `build_gemini_index.py` has bounded per-file and total bundle sizes and records skipped files rather than silently pretending the bundle is complete.
- `LEDGER.md` and `AGENTS.md` are current and establish clear documentation ownership, even though live status/roadmap content has not kept pace.

## 4. Validation record and limitations

### Pinned-source and GitHub state checks

- Confirmed `refs/heads/main` and tag `v1.1.6` both resolve to `81fcce33c4fa2f508e6f746d76a61c97ddfa2016`.
- Confirmed the commit is signed/verified and is the v1.1.6 TruthVersion preview identity fix.
- Inspected the requested source/workflow/docs from that exact commit through GitHub's repository API.
- The exact-head push run reported successful Ubuntu validation, Windows validation, Windows EXE packaging, publish, Riri mirror, and GDrive backup jobs. Quality run: [2331](https://github.com/ImaterialC/Kyouka-Asset-Explorer/actions/runs/53052840144); other workflow runs: [Riri](https://github.com/ImaterialC/Kyouka-Asset-Explorer/actions/runs/53052840834), [GDrive](https://github.com/ImaterialC/Kyouka-Asset-Explorer/actions/runs/53052840141).

### Sandbox checks

- **Tier classification:** executed the pinned `classify_path()` logic; reproduced the `.github` leading-dot bug and the parser-module downgrades listed in S11-01. Executed `python -m tests.run_tier --tier 0`; it exits successfully while explicitly skipping unit tests.
- **Release/Discord logic:** 11 tests passed against staged source-derived copies: the four existing publication tests plus mocked HTTP/environment tests for allowed-host validation, successful delivery, mention suppression, 429, 5xx uncertainty, durable `sending`, human receipt recovery, and voice-note sanitization. No live Discord message was sent.
- **Workflow YAML:** all three requested workflow files parsed successfully with PyYAML 6.0.3 using BaseLoader. This is syntax parsing, not an `actionlint` or GitHub semantic validation.
- **UnityPy:** unavailable in the local sandbox. No local parser, full application suite, or real Unity file test is claimed.
- **Operating systems:** the container is Linux. The `.bat` files were statically reviewed, not executed under Windows CMD. No native GUI desktop smoke test was run. The green Windows CI EXE job is independent evidence, not a substitute for hands-on GUI acceptance.
- **Repository checkout:** direct container network access to GitHub was unavailable, so a complete local clone was not possible. Pinned source was fetched through GitHub's repository API. Mocked release tests used staged source-derived copies; no remote API, GitHub upload, rclone sync, or Discord side effect was performed by the sandbox.

### Final assessment

**Release integrity: good. Portable packaging: CI-verified, runtime coverage incomplete. Workflow security: generally sound, with backup installer/sync guardrails needed. Documentation: live status/roadmap materially drifted. Test strategy: risk-tiered intent is good, but v1.1.4 over-pruned and the current classifier silently downgrades critical changes.**

The two High findings should be fixed before relying on the current risk-tier gate as a sufficient safety signal for parser/data-path changes.
