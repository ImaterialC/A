# Mimi Whole-Repository Audit — 2026-12-21

- **Repository audited:** `ImaterialC/Leave-it-to-Mimi`
- **Pinned source:** `main@57cbaf0173da383c95fcb6145ca3f85e92ed127b`
- **Audit type:** Repository-wide structural inventory and source-level technical review; no source files modified.
- **Report destination:** `ImaterialC/A/Mimi/Reports/`
- **Related evidence:** [Worker Protocol v2 plan](https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-21_MIMI_Worker_Protocol_V2_Final_Plan.md), [Worker Protocol v2 verification](https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_Worker_Protocol_V2_Verification_Report.md), [Skill Constant Folding verification](https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_Skill_Constant_Folding_Verification.md).

---

## 1. Executive assessment

**Recommendation: harden the existing architecture; do not rewrite it.** Mimi has evolved into a fairly complete localization operations system: source extraction and provenance, dual glossary profiles, deterministic workpack construction, quality gates, skill-effect compilation, worker dispatch/collection, XUAT export, recovery and undo. The code is larger than a simple translation CLI, but most of that complexity corresponds to real integrity or operational requirements.

The highest-value work is not broad simplification. It is closing a small number of recovery and operator-experience gaps, then retiring only workflows that are demonstrably unused.

### Highest-priority conclusions

1. **Worker v2 has a real mid-batch crash/retry gap.** Per-entry writes are atomic, but the batch receipt is written after all of them. A crash between those operations can leave saved entries without a replayable batch receipt.
2. **A supplied but missing `--config` file is silently ignored.** This can make an operator believe a custom path was used while Mimi actually loads the default/local configuration.
3. **The live managed-tree drift case has no first-class reconciliation workflow.** The fail-closed guard is correct; the manual recovery path is unnecessarily awkward.
4. **The exact pinned baseline lacks a clearly documented final full-suite rerun after the constant-folding test fixture correction.** The preceding Worker v2 commit has a full-suite result, but the final constant-folding report's “358/358 effective” result is assembled from an earlier full run plus a targeted rerun.
5. **The experimental `verify-pilot` command is known to remain in HOLD.** Its sample set contains values that do not fit the current integer-only capture contract.

No confirmed issue justifies weakening source binding, glossary enforcement, collision detection, worker isolation, managed-file drift checks, or export recovery.

---

## 2. Audit scope and baseline integrity

The pinned tree contains **107 files**: **69 first-party Python files**, **27 test modules**, three JSON configuration/schema files, two Windows launchers, README/operator documentation, and supporting project documentation. The reviewed domains included:

- **Entrypoints/configuration:** `mimi.bat`, `mimi.ps1`, `__main__.py`, `cli.py`, `config.py`, `pyproject.toml`.
- **Core data:** `db/store.py`, extraction, read-only database access, glossary v2/v3 loading and matching.
- **Workpack pipeline:** binding, v3 batching, splitter, environment builder, importer and validator.
- **Operations:** dispatch wizard, manifest, worker protocol, agent job, dashboard, auto-flow, ZIP and GitHub delivery, collector.
- **Skill effects:** provenance, inventory, assembly, collisions, compiler, metadata, state synchronization, workflow, pilot and .NET verification.
- **XUAT:** codec, indexer, ownership routing, exporter, archive/undo and effective-map support.
- **Tests:** extraction/glossary, workpack binding/import/validation, worker/dispatch, skill phases, exporter/undo, XUAT codec, safety and legacy runner.

The baseline is **exactly one commit after** `f0c7418e1806cd8dfc20fe040d4e3d6fef973558`, the commit named by the Worker Protocol v2 verification report. The intervening commit is the constant-folding change requested for this audit. Therefore the Worker v2 report is relevant parent-commit evidence, not a report from an unrelated branch.

This was a source-level audit through the GitHub repository view. I did not execute pytest, Ruff, a live MasterDB sync, or a real worker dispatch against the pinned tree in this environment. Findings below distinguish code-proven behavior from verification gaps and optimization hypotheses.

---

## 3. Findings requiring fixes or explicit decisions

### P2 — Worker `step` is not crash-idempotent across the whole batch

**Evidence:** [`protocol.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/ops/protocol.py#L1166-L1315), especially the checkpoint loop and subsequent `_write_cache_doc(...last_batch=...)`; [worker tests](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/tests/test_worker_protocol_v2.py#L220-L303).

`_step_agent()` validates the complete reply first, then writes each checkpoint with `atomic()`. Only after every checkpoint is written does it persist `.worker.counts.json` with the `last_batch` token and payload digest.

If the process terminates after one or more checkpoint writes but before the cache receipt is durable, the next invocation's `_scan_agent_index()` treats those entries as saved. The old batch token is no longer the token for the new pending window, while the cache fingerprint no longer matches the results directory. Retrying the identical payload can therefore fail as stale; if all checkpoints were written but the cache was not, the retry can instead report that no pending entries remain. The saved translations are not necessarily lost, but the promised idempotent retry contract is broken and the operator/agent can be forced into manual recovery.

**Recommended fix:** introduce an explicit batch-commit protocol. Either persist a batch intent/receipt before exposing checkpoint files and resume/verify it on retry, or stage the full set of checkpoint records and make the results scanner distinguish committed from uncommitted batches. Preserve conflict rejection: an identical retry must be idempotent, a different payload for the same token must fail closed.

**Required regression tests:** inject termination after checkpoint 1, after an arbitrary middle checkpoint, after the final checkpoint but before the receipt write, and after the receipt write. On restart, the same payload must complete or replay successfully with exact counts; conflicting payloads must remain rejected.

### P2 — Explicit missing `--config` silently falls back

**Evidence:** [`config.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/config.py#L160-L184).

The optional config is merged only when `config_path.is_file()` is true. When an operator explicitly passes a typo, stale path, or directory as `--config`, the loader silently skips it and continues with defaults and `local_config.json`.

This is a dangerous form of “successful” misconfiguration because the command may proceed against a different workspace or target tree than the operator intended.

**Recommended fix:** when `config_path` is explicitly supplied, require it to exist as a readable regular file and raise a concise error otherwise. Keep the current behavior only for implicit optional files such as `local_config.json`.

**Required regression tests:** missing path, directory path, malformed JSON, unreadable file, and valid explicit override.

### P2 — Managed-tree drift is safe but expensive to recover from

**Evidence:** [LiveRun verification report](https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_LiveRun_4Fixes_Verification.md).

A verified live run found that `Text/0_MasterDB/` was absent on disk while `managed_files` still referenced 19 files from an earlier run. `auto-collect-apply` correctly refused to overwrite the inconsistent state and surfaced the manual-edit guard. The report's available operator choices were to restore the previous tree or use a force export.

The fail-closed behavior must stay. The friction is that a safe, guided reconciliation path is missing; telling an operator to use `--force` is not an adequate recovery design.

**Recommended fix:** add a read-only `managed-tree status/reconcile --dry-run` view that compares database ownership records, recorded hashes, archive backups and on-disk paths. Offer explicit safe actions: restore from a verified archive, adopt a verified existing file, or retire an orphaned ownership record after an operator review. Require a separate confirmation for every action that changes ownership or overwrites a file. Do not silently reinterpret missing files as clean.

### P2 — Final test evidence is not a final full-suite result at the pinned SHA

**Evidence:** [Worker v2 verification](https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_Worker_Protocol_V2_Verification_Report.md) and [constant-folding verification](https://github.com/ImaterialC/A/blob/main/Mimi/Reports/2026-12-21_MIMI_Skill_Constant_Folding_Verification.md).

The Worker v2 report records 353 passing tests at `f0c7418`. The constant-folding report then records a full run with 355 passing and three fixture errors in the new tests, followed by fixes and a targeted run of 21 tests across three files. It describes the resulting total as “effective 358/358 passed,” but does not show a complete suite rerun after those fixture fixes at `57cbaf0`.

This is a **verification gap**, not evidence that the code is failing. The added tests and targeted rerun are useful, but the full-suite release gate should be unambiguous.

**Recommended action:** at `57cbaf0` (or its descendant after fixes), rerun the complete documented command set and publish the raw final totals:
`py -3.12 -m ruff check --no-cache src tests`
and
`PYTHONUTF8=1 py -3.12 -m pytest -q -ra`.
Do not describe a stitched total as a full-suite pass.

### P2 — The private skill pilot is a known permanently-held path until its samples are reconciled

**Evidence:** [`pilot_specs.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/skill/pilot_specs.py#L329-L331), [`pilot.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/skill/pilot.py#L187-L280), and the constant-folding verification report.

The pilot's sample set includes `１，２３４`, `+25.5`, `-36`, `4,567` and `８９`, while the currently selected capture contract is integer-only `(\\d+)`. The verification report records `verify-pilot` as HOLD with `MATCH_FAILURE` and `INCOMPLETE_COVERAGE`, with zero generated rules. The report also labels this as pre-existing rather than a constant-folding regression.

This is not on the default production path (`pilot_verified_modes` remains empty), but the CLI still presents `mimi skill verify-pilot` as an available verification command.

**Recommended decision:** either update the pilot fixtures and assertions to test the intended integer-only contract, with a green reproducible pilot report, or formally retire the pilot command and its one-off machinery if Slice 1A/1B no longer needs it. Do not widen the production capture regex merely to make these mismatched fixtures pass.

---

## 4. Remaining efficiency and operator improvements

### P3 — Context de-duplication misses long sibling strings

**Evidence:** [`protocol.py`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/ops/protocol.py#L896-L925) and [window rendering](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/ops/protocol.py#L969-L1002).

The set of visible window siblings uses `str(e["jp"])[:240]`, while the context filter compares against the full `sib["jp"]`. A sibling longer than 240 characters will not compare equal, even when it is the same source item. This can resend context already present in the same window and waste prompt tokens.

**Fix:** use one canonical key on both sides—preferably a stable entry/source identifier if available, otherwise use the complete normalized text. Add a regression test with matching sibling text both below and above 240 characters.

### P3 — Results-directory bookkeeping is repeatedly linear in completed work

**Evidence:** [`_scan_agent_index` and cache fingerprinting](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/ops/protocol.py#L712-L799).

Each worker command scans the results directory, and cache validation/write computes a directory fingerprint from its contents. This is robust and simple, but the work grows with all completed checkpoints and is repeated across batch turns. It is a plausible future cost for very large jobs, not a reason to weaken tamper detection now.

**Fix only after measurement:** instrument scan/fingerprint time on a larger synthetic job (for example 5k and 20k entries). If it becomes material, consolidate the per-command scans and avoid recomputing the same fingerprint multiple times within one invocation. Keep integrity checking across separate invocations.

### P3 — Oversized first item bypasses the normal worker window ceilings

**Evidence:** [`_build_turn_window`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/src/mimi/ops/protocol.py#L1003-L1110).

The first pending entry is admitted before the candidate checks for JP characters and rendered wire bytes. Later additions are bounded, but the first item can produce a window above the stated 12,000-byte ceiling. The plan intentionally excludes multi-page pagination for hypothetical oversized single entries, so this need not become a complicated pagination feature.

**Fix:** explicitly label an oversized singleton window and surface its measured `wire_bytes` in the JSON/status output. Either allow it as a documented exception or stop with a clear message. Do not silently advertise the same hard ceiling for a window that exceeds it.

### P3 — Windows launcher behavior is not fully consistent

**Evidence:** [`mimi.bat`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/mimi.bat) and [`mimi.ps1`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/mimi.ps1).

The batch launcher sets UTF-8 mode and console code page. The PowerShell path with arguments invokes Python directly without setting `PYTHONUTF8=1`; only the no-argument PowerShell path delegates to the batch file. Neither wrapper explicitly prevents an unrelated current working directory from taking precedence during `python -m mimi` module resolution.

**Fix:** make both wrappers establish the same UTF-8 environment and deterministic module resolution (for Python 3.12, consider the safe-path option while retaining the explicit repository `src` path). Add smoke tests invoking both wrappers with and without arguments from outside the repository and from a directory containing a competing `mimi.py`/package.

### P3 — The committed default configuration is machine-specific

**Evidence:** [`default_config.json`](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/57cbaf0173da383c95fcb6145ca3f85e92ed127b/config/default_config.json).

The committed defaults contain absolute paths under `D:\Kyouka-Asset-Explorer-Beta` and `C:\[Gacha]\PriconneRe-TL`. That is reasonable for the current workstation, but not portable for a new clone or another operator. The guide already points toward a local configuration file.

**Fix:** keep the safe semantic defaults (`v2`, no pilot-verified modes, no external Agent jobs directory), but make machine paths explicit setup inputs or use clearly documented relative placeholders. A first-run config validator should report every unresolved path before any write-capable command.

---

## 5. What should be kept, simplified, or retired

| Area | Recommendation | Reason |
|---|---|---|
| Source provenance, immutable bindings, snapshot/glossary hashes, anti-drift and protected human translations | **Keep** | These prevent plausible but wrong translations from being applied to changed source or human-owned content. |
| 7-gate validation, placeholder/tag checks, glossary enforcement, duplicate/collapse checks | **Keep** | These are quality controls, not incidental complexity. |
| Export preflight, write-ahead manifest, rollback, archive backups and LIFO undo | **Keep** | The exporter and archiver are large because they guard real filesystem/DB failure modes. The safety regression suite covers these paths. Do not trim them to reduce line count. |
| Worker v2 compact JSONL, numbered slots, binding token, per-entry checkpoints and legacy protocol compatibility | **Keep and harden** | The measured 710-entry replay reports 55 packs to 20 windows, 48.3% fewer input bytes than the minified baseline, 49.9% fewer output bytes, and 710/710 checkpoint parity. Fix crash recovery before adding more protocol features. |
| `ops/manifest.py`, `collector.py`, `wizard.py`, `auto_flow.py` | **Keep; refactor only locally** | They have distinct responsibilities. Avoid a new orchestration framework or a broad rewrite. |
| `ops/protocol.py` as a self-contained worker script | **Keep self-contained for now** | It is copied into isolated job folders and must run without the Mimi package installed. Splitting it into normal imports would make the worker artifact harder to distribute unless a deterministic bundler is added first. |
| Legacy `run/finish` + `runner/pipeline.py` / `AgentCLIBackend` alongside the newer launcher/dispatch flow | **Deprecate conditionally** | There are now two end-to-end orchestration surfaces. Keep them while users still depend on the CLI Agent backend; otherwise mark one canonical and remove the unused path only after an explicit usage decision. |
| `mimi skill verify-pilot` and one-off pilot specifications | **Fix or drop** | The pilot is not enabled by defaults and is known to hold. It should not remain an apparently supported but permanently failing operator command. |
| Legacy worker commands `next/save/next-pack/save-pack/responses` | **Do not drop yet** | The approved v2 plan explicitly preserves them. Remove only after checking for real external job consumers and documenting a migration window. |
| Glossary v2 and v3 support | **Do not drop v2 yet** | v3 is opt-in and v2 remains the default contract. A migration is a project decision, not a cleanup task. |
| `skill/state.py` and the skill pipeline | **Refactor only when needed** | The state module is large, but constant folding, stale inheritance, overlap protection and deterministic upgrades are coupled. Extract pure transformations only with state-parity tests. |
| `cli.py` and large domain modules | **No line-count refactor now** | Several domains already register their own CLI groups. Split only when it improves test isolation or ownership, not as a cosmetic “monolith” exercise. |

### Main anti-pattern to avoid

Do not respond to the accumulated complexity by creating a generic plugin framework, a second transaction layer, a new worker service, a message queue, a multi-version protocol router, or more generic configuration abstractions. Mimi already has explicit seams for Worker/ZIP/GitHub delivery, glossary profiles, and separate source/skill pipelines. Additional framework layers would increase operational surface without solving the current defects.

---

## 6. Suggested implementation order

1. **Worker recovery correctness:** introduce crash-safe batch commit/replay semantics and fault-injection tests.
2. **Configuration safety:** reject an explicitly missing config path; add validation for path resolution and positive numeric settings.
3. **Managed-tree reconciliation:** implement status + dry-run + explicit restore/adopt/orphan actions; retain all current fail-closed guards.
4. **Skill pilot decision:** repair fixtures and verification or delete the one-off command/specs with a short archival note.
5. **Pinned full verification:** run Ruff and the complete pytest suite at the post-fix HEAD; publish exact command, SHA and totals.
6. **Small token/launcher improvements:** fix long-context dedup, expose oversized singleton windows, harmonize PowerShell/batch encoding, and benchmark results-directory scanning.
7. **Workflow retirement decision:** choose the canonical operator path and then deprecate only the unused runner or legacy worker surface.

This order prioritizes data/recovery correctness and operator safety before optimization and cosmetic refactoring.

---

## 7. Verification coverage and known limits

The repository already has useful test coverage in 27 modules, including:

- worker v2 windowing, escaping, slot validation, stale-token rejection, successful replay/idempotency, skill tail absorption and scheduling;
- dispatch/collection, ZIP archive safety, GitHub board provenance, partial collection and managed job isolation;
- source drift, snapshot binding, placeholder/tag validation, glossary v2/v3 and bounded v3 batching;
- skill inventory, Slice 1A/1B, collision/capture regressions and constant-fold migration;
- XUAT codec, export, archive, undo and interrupted-apply safety;
- hardlink/WAL/SHM/source-alias protections and non-UTF-8 preservation.

The most important test additions are not more happy-path counts. They are **worker crash fault injection**, **missing-config behavior**, **launcher invocation from hostile/unusual working directories**, **managed-tree reconciliation fixtures**, and a final full-suite run at the pinned descendant commit.

### Closing recommendation

Mimi does not need a framework migration or a simplification rewrite. Keep its deterministic core and safety contracts. Fix the batch commit boundary, make configuration/launcher failures explicit, give operators a safe managed-tree recovery path, and retire the one known stale pilot surface. Only then spend time on low-risk token and structural cleanup.
