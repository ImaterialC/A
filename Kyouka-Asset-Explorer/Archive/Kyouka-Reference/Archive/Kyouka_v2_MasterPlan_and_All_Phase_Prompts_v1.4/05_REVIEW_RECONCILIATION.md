# v1.4 Review Reconciliation — AI Audit Findings and Evidence Boundaries

**Inputs:** R2Qwen.md, R2Claude.md, R2Gemini.md, KAE default-branch source/docs, PAE repositories.
**Audit date:** 2026-11-30.
**Purpose:** Record what was accepted, refined, or rejected while producing v1.4. This is an engineering decision log, not a claim that every suggestion from every reviewer was correct.

## 1. Release Verdict

v1.3 has a sound product direction and substantial useful engineering detail, but its phase prompts contained unresolved implementation contracts. v1.4 preserves the product scope and architecture while resolving the ambiguities below. It is the recommended execution baseline after owner preflight.

## 2. Critical Findings Fixed

| Priority | Finding | v1.4 disposition |
|---|---|---|
| Blocker | Markdown resolver table mixes sample SQL, status, and CDN patterns; sample IDs and multi-query rules make direct execution unsafe. | Markdown remains evidence/config metadata. Parameterized Python RULE_BINDINGS is the only executable query source; parity tests compare IDs, status, pattern, and binding coverage. |
| Blocker | No shared definition for turning selected catalog rows into jobs. | SelectionSpec + JobSpec + core/selection.py are the single selection/job contract. CLI, GUI, and Delta reuse it. |
| Blocker | FTS5 rebuild can append duplicate rows and expose partial content. | Rebuild deletes old content first, marks building, publishes ready only after the complete indexed DB SHA is recorded, and returns status only while non-ready. |
| Blocker | SQLite connection close/DB swap ownership is incomplete for Windows. | Worker quiescence, tracked reader closure, writer-thread-owned checkpoint/close, MasterDB reader lease, and explicit exclusive lock are defined. |
| High | AssetBundles index entries may include an optional manifest/ prefix. | Normalize both prefixed and bare forms to one safe manifest basename; test both. This is compatibility support, not a claim about all current CDN revisions. |
| High | No cached TruthVersion + failed version endpoint has no safe fallback. | Use explicit cdn.truth_version_override or --truth-version; otherwise stop clearly. No pseudo-version. |
| High | workspace/raw appears in diagrams despite raw cache living under data/cache. | Remove workspace/raw from the stage model. The raw MD5-addressed cache is the only raw source. |
| High | Pipeline inventory output_path and truncated MD5 folder do not uniquely identify files for reindex. | output_path is the workspace-relative stage directory; reindex joins it to local_inventory for full identity. |
| High | Delta mass-change banner counts metadata-only modifications. | Count only MODIFIED content hash changes; report url_only and size_only separately. |
| High | GUI could close SQLite while workers were still active after a fixed five-second wait. | If workers remain, defer/ignore close and retain DB resources until completion. |
| Medium | Phase 1 and GUI sessions were oversized; context load instructions conflicted. | Split Phase 1 into 1A/1B and GUI into 5B-1/5B-2; each prompt lists facts and allowed files. |
| Medium | PySide6 was required at base install although GUI comes later. | Make PySide6 an optional gui extra; dev/build tools are separate extras. |

## 3. Cross-Audit Decisions

| Topic | Final decision | Why |
|---|---|---|
| Resolver query source | Static parameterized RULE_BINDINGS in Python; Markdown first seven-column table drives status and patterns. | The Markdown cells are executed sample queries (LIMIT 1, sample IDs, multiple statements), not reusable SQL templates. |
| user_labels.json | Optional mutable file under runtime config; never tracked, bundled, or loaded via get_resource_path. | Prevents mutable user state from being overwritten by release resources and avoids treating it as a mandatory project artifact. |
| Raw workspace stage | Removed. | The existing hash-addressed data/cache is the raw store; duplicate workspace/raw introduces a second source of truth. |
| Database delta | In-memory SQLite ATTACH to immutable read-only URIs with bound file paths, while holding MasterDB.lease() for the active DB. | Prevents swap races and Windows file-lock errors while keeping previous archives immutable. |
| PySide6 | Optional extra; install in Phase 5B and record actual version. | Avoids GUI dependencies in headless setup and CLI. Do not invent a future-tested upper bound. |
| Native decoders / ASTC | Collect from actual installed package metadata and frozen smoke tests. | ASTC package requirements were not evidenced for this target; no speculative dependency list. |
| Sprite and Texture2D | Export both with clear object-type metadata. | A Sprite sub-region and its backing Texture2D are not equivalent; dropping one silently loses information. |
| Process timeout | Do not add a fragile timeout using private ProcessPoolExecutor internals. | Python 3.12 does not provide a safe public per-task kill API for a hung native decoder. Preserve crash isolation and document the limitation. |
| Historical PAE functions | Keep .cysp-to-.skel and story_deserializer workflows parked. | Kyouka ADV .txt codec is not equivalent to those legacy functions; do not claim feature parity without a separate verified design. |

## 4. Evidence Corrections and Rejected Assumptions

1. Prefix example: the strings a/icon_icon_unit_ and a/icon_unit_ are not prefix-overlapping. Do not use this as a concrete collision example. The general longest-prefix rule is still valid.
2. Manifest form: an older committed PAE fixture has manifest/storydata2_assetmanifest. This proves the parser should be tolerant; it does not prove the live CDN always returns that prefix.
3. Asset classes: Phase 0 checked manifests had zero live movie-subtitle rows. Keep text/subtitle as supported model classes, but classify unverified live rows as other rather than guessing.
4. Texture rules: exact still and spine-still paths were verified in storydata2 and must be recognized as texture rather than ADV story. Other image families remain based on verified manifest/path evidence.
5. Native decoder packages: no unsupported ASTC dependency should be added solely from speculation. Record pip freeze and test the actual frozen executable.
6. Last Observed: a no-op sync intentionally produces no new snapshot; it cannot update an observation timestamp. Use First Seen and Last Content Change with a defined snapshot-based derivation.

## 5. Repository Preflight Facts

- KAE PR #1, which removes a duplicate resolver evidence table, was OPEN on 2026-11-30: https://github.com/ImaterialC/Kyouka-Asset-Explorer/pull/1. Merge it before Phase 1A.
- GitHub did not expose the remote legacy-v1-archive tag at audit time. The local tag and external ZIP must be verified on the owner machine before cleanup.
- The current KAE default branch contains the old v1 code and tracked database sidecars; Phase 1A cleanup must remain tracked-only and must never remove local master.db or untracked user data.
- The resolver table in the KAE default branch currently contains the primary seven-column rules table followed by duplicate summary/evidence tables. v1.4 parser must use only the first matching seven-column table.

## 6. Locked Product Scope — No Reopening

RAW .unity3d handoff to Misora remains exact-filename, no rename, no BepInEx redirection. Kyouka remains a datamine/catalog/context explorer, not a translation editor or DB patcher. Translation, CAT, reinject-db, remote undownloaded-content search, repack/patch UI, OCR, and other CUT features remain excluded. Media conversion remains opt-in. The existing owner decisions are not reopened by this audit.