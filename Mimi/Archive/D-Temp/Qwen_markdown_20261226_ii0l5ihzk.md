# Leave-it-to-Mimi — Post-Hardening Adversarial Audit (PR 8A–PR 9)
**Target:** ai-slices @ `0176926aa62a4ca5edebd51f07a1f9b274c469b7` (mirrors main @ `c125507f59b35f4070f7f9214f4de566cbe10204`)
**Auditor environment:** Linux sandbox, Python 3.10.9, git 2.20.1, stdlib-only tooling
**Date:** 2026-12-26
**Status banner (read first):** This audit is **PARTIAL — INGESTION-BLOCKED**. Ref identity, the full
slice map, and the complete git tree were verified against GitHub. Canonical **source bytes could not
be retrieved** into the sandbox before the tool budget expired (network egress restrictions, detailed
in §0.3). Consequently: **zero code-level defects are claimed as confirmed, and zero sandbox
reproductions of code behavior were executed.** Per your strict-separation requirement, everything
below is partitioned into (A) confirmed/reproduced findings — repo/environment level only, (B)
map-verified structural observations, and (C) explicitly unverified hypotheses with ready-to-run
reproduction recipes. No line numbers are cited for code I did not read; all file paths and line
counts below come from the verified `00_MAP.md` and the GitHub trees API at the pinned commit.

---

## 0. Methodology, evidence actually obtained, and where ingestion failed

### 0.1 Verified evidence (executed, outputs preserved)

1. **Ref identity — CONFIRMED.** `git ls-remote https://github.com/ImaterialC/Leave-it-to-Mimi.git`:
   ```
   0176926aa62a4ca5edebd51f07a1f9b274c469b7  refs/heads/ai-slices
   c125507f59b35f4070f7f9214f4de566cbe10204  refs/heads/main
   ```
   Both match your stated commits exactly. The map's `Source Base HEAD: c125507…`, `Dirty: false`
   header is consistent with this at the **ref level**. The map's byte-level freshness self-check
   (`git diff --name-only c125507f59b3 -- . ":(exclude)ai-code-slices" ":(exclude)README.md"`) was
   **not** executed (no working tree obtained).

2. **`ai-code-slices/00_MAP.md` — fully retrieved** at the pinned commit (raw fetch via extraction
   tool). Inventory: 111 selected files, 27 split, 84 unsplit; per-file SHA-256(LF) prefixes present.
   Key split-file metrics used throughout this report (all map-verified):

   | Canonical file | Lines | KB | Slices |
   |---|---:|---:|---:|
   | `src/mimi/ops/protocol.py` | 3366 | 138.0 | 8 |
   | `src/mimi/ops/health.py` | 2228 | 90.0 | 5 |
   | `src/mimi/skill/state.py` | 1831 | 79.9 | 4 |
   | `src/mimi/ops/auto_flow.py` | 1478 | 64.6 | 3 |
   | `src/mimi/cli.py` | 1459 | 64.6 | 3 |
   | `src/mimi/xuat/ownership.py` | 1425 | 54.3 | 3 |
   | `src/mimi/xuat/archiver.py` | 1390 | 53.6 | 3 |
   | `src/mimi/xuat/exporter.py` | 1339 | 53.0 | 3 |
   | `src/mimi/workpack/importer.py` | 1192 | 56.1 | 2 |
   | `src/mimi/extract/global_masterdb.py` | 1069 | 42.9 | 2 |
   | `src/mimi/workpack/splitter.py` | 1013 | 40.9 | 2 |
   | `src/mimi/ops/manifest.py` | 984 | 41.7 | 2 |
   | `src/mimi/ops/dashboard.py` | 976 | 46.3 | 3 |
   | `src/mimi/ops/collector.py` | 799 | 34.2 | 2 |
   | `tests/test_pr8c_audit_hardening.py` | 689 | 26.3 | 2 |
   | `tests/test_worker_protocol_v2.py` | 761 | 35.7 | 2 |
   | `tests/test_pr9_full_backlog_dispatch.py` | 369 | — | unsplit |

3. **Full recursive git tree — CONFIRMED** via
   `GET /repos/ImaterialC/Leave-it-to-Mimi/git/trees/0176926…?recursive=1` → `truncated: false`,
   308 entries. Aggregate blob sizes by top-level path (bytes, API-reported):
   `GlobalMasterData ≈ 382.8 MB`, `src ≈ 1.8 MB`, `ai-code-slices ≈ 1.6 MB`, `tests ≈ 0.9 MB`,
   `config ≈ 0.2 MB`, `docs ≈ 0.1 MB`.

### 0.2 Audit plan that was intended
Map → per-folder `index.md` jump-map → canonical ranges for `protocol.py` (read/_read_child/decode,
atomic), `health.py` (4 cache tiers), `ops/collector.py` + `ops/agent_job.py` (w01/PARTIAL),
`ops/github.py` (lane gating), `xuat/archiver.py` (UNDO_IN_PROGRESS), `glossary/assignment.py`
(canonical verification), `xuat/codec.py` (%3D), then targeted kill-9 / mutation / replay harnesses.
The regression suites for every PR exist and are named in the map (`test_pr8a/8b/8c_audit_hardening`,
`test_pr9_full_backlog_dispatch`, `test_worker_protocol_v2`, `test_pr7b_live_health`) — they were
**not run**.

### 0.3 Ingestion failure log (reproduced, environment-level — not repo defects)
- `raw.githubusercontent.com` — TCP connect timeout from sandbox egress (curl error 28, 12 s).
- `codeload.github.com` tarball — stream severed at ~125.7 MB with a clean curl exit; gzip
  `EOFError: Compressed file ended before the end-of-stream marker was reached`. Root cause is
  §A-1 below: the tarball embeds ~383 MB of committed RAR archives, exceeding the egress proxy's
  apparent response cap. Because tar order is lexical, `GlobalMasterData/` precedes `src/` — the
  truncation point never reaches the code.
- `git clone` (full, then `--depth 1`) — HTTP/2 framing error, then empty reply under HTTP/1.1.
- `git clone --depth 1 --filter=blob:none --no-checkout` — **succeeded once** (commit/tree objects
  only); manual sparse-checkout (git 2.20 has no `sparse-checkout` subcommand) was prepared, but the
  lazy blob fetch stalled and the sandbox instance was recycled before completion.
- Sandbox Python is 3.10.9 vs the project's 3.12 target — even with sources, any PEP 695 syntax
  would need a 3.12 interpreter; flag for the resumed audit.
- Per your instruction, `NO_DOTNET_HOST` on Linux is ignored; `skill/dotnet.py` empirical-match lane
  is out of scope here regardless.

**Working resume recipe (validated up to the blob-fetch step):**
```bash
export HOME=/root
git config --global http.version HTTP/1.1
git clone --depth 1 --filter=blob:none --no-checkout --branch ai-slices \
  https://github.com/ImaterialC/Leave-it-to-Mimi.git mimi-repo
cd mimi-repo
git config core.sparsecheckout true
printf '/src/\n/tests/\n/config/\n/.github/\npyproject.toml\n' > .git/info/sparse-checkout
git checkout ai-slices          # lazily fetches only ~2.9 MB of code blobs
git rev-parse HEAD              # must equal 0176926aa62a…
# freshness self-check from the map, then: python3.12 -m pytest tests/ -x -q
```
On modern git (≥2.25) replace the manual pattern file with
`git sparse-checkout set src tests config .github`.

---

## A. CONFIRMED / REPRODUCED FINDINGS (repo & environment level only)

### A-1 [CONFIRMED][High — engineering, not runtime] ~382.8 MB of binary RAR/ZIP payloads committed to git
**Evidence (trees API at 0176926, exact blob sizes):**
```
103.81 MB  GlobalMasterData/Global_texture.part1.rar
103.81 MB  GlobalMasterData/Global_texture.part2.rar
103.81 MB  GlobalMasterData/Global_texture.part3.rar
 51.70 MB  GlobalMasterData/Global_texture.part4.rar
 11.22 MB  GlobalMasterData/GlobalRedirectedRes.rar
  6.50 MB  GlobalMasterData/GlobalMasterData.rar
  1.99 MB  GlobalMasterData/Globallipsyncothers.zip
```
**Reproduced consequence:** every full clone / codeload tarball must move ≥ ~383 MB before any code;
in this audit the tarball path was severed mid-`GlobalMasterData` and the audit's code ingestion
failed outright (§0.3). This will similarly degrade CI checkouts, drive-by contributors, and any
bounded-fetch AI handoff that falls back to archives. Note the part sizes: 103.81 MB ≈ 99.0 MiB —
the texture RAR is split into parts sized *just under* GitHub's 100 MiB per-file hard limit, i.e. the
layout is already fighting the hosting platform. The slice map itself excludes `GlobalMasterData`
(`Ignores: docs, backups, tests/archive, GlobalMasterData`), confirming it is data, not code.
**Recommendation (specific):** move these seven blobs to GitHub Release assets (or Git LFS) and add
a stdlib `mimi fetch-global-data` downloader with SHA-256 verification recorded in a small JSON
manifest; keep the repo code-only (~5 MB). This single change makes `--depth 1` clones ~70× smaller
and unblocks archive-based AI handoffs. Interim mitigation for auditors/CI: the blob:none +
sparse-checkout recipe in §0.3.

### A-2 [CONFIRMED][Info] Ref-level freshness holds; byte-level freshness unproven
`ls-remote` matches both pinned commits (§0.1). The map's per-file SHA-256(LF) prefixes give a cheap
resume check: after sparse checkout, hash each canonical file (LF-normalized) and compare against
the map column (e.g. `protocol.py → 23675a73`, `health.py → 0830a7e7`, `cli.py → 93676f41`). This
was prepared but not executed.

### A-3 [CONFIRMED][Info] Regression-test scaffolding exists for every hardening PR
Map-verified test files: `test_pr8a_audit_hardening.py` (292L), `test_pr8b_audit_hardening.py`
(272L), `test_pr8c_audit_hardening.py` (689L), `test_pr9_full_backlog_dispatch.py` (369L),
`test_worker_protocol_v2.py` (761L), `test_pr7b_live_health.py` (419L), plus codec/ownership/reset
suites. Whether they *pass* at this commit, and whether they cover the specific boundaries in §C,
is unverified. CI is two small workflows (`ci.yml` 50L, `riri-ai-slices.yml` 41L) — contents unread.

**Code-level confirmed defects: NONE. I will not invent line numbers or reproduction transcripts
for source I never obtained.**

---

## B. MAP-VERIFIED STRUCTURAL OBSERVATIONS (metadata only — not code reads)

1. **`protocol.py` is the system's center of gravity:** 3366 lines / 138 KB in a *single standalone
   stdlib script* (map summary: "Distributed as a standalone standard-library script"), 8 slices —
   the most-split file in the repo. Every PR 8B/9 hardening (Unicode/markup/replay, read/decode fast
   paths, atomic I/O) lands here. Size alone justifies the deepest review allocation.
2. **`health.py` at 2228 lines** for a "strictly read-only live batch health checker and loopback
   dashboard server" is the second-largest ops module — larger than `collector.py` (799) +
   `manifest.py` (984) combined territory. A read-only advisory component outweighing the import
   path is a complexity smell worth a simplification pass (§D-2), pending code confirmation.
3. **Three operator entry surfaces** coexist: `cli.py` (1459L), `ops/auto_flow.py` (1478L, "Unified
   Click-and-Apply auto-flow and mimi.bat launcher"), `ops/wizard.py` (822L, "Operator entry points
   for dispatch, progress and collection"). Combined 3759 lines of UX plumbing (§D-3).
4. **Schema concentration:** `config/extraction_schema.json` is 7587 lines / 214 KB (13 slices) —
   larger than any Python module; `glossary/contexts.py` (617L) claims "100% of
   extraction_schema.json" coverage. Any schema drift is a cross-cutting risk; a CI assertion that
   contexts ⊇ schema fields is cheap insurance (existence unverified).
5. **PR 9's blast radius spans dispatch modes:** map summaries confirm `agent_job.py` ("Publish
   isolated agent jobs and observe untrusted checkpoints"), `collector.py` ("…import only complete
   packs"), `zip_bundle.py` ("verify bounded return archives without extracting"), `capacity.py`
   ("Pack and assignment budgets for dispatch"). The unbounded-w01 change interacts with all four.

---

## C. UNVERIFIED HYPOTHESES — adversarial test plan with concrete reproductions
*Every item below is a hypothesis, not a finding. Symbol names marked (u) are user-supplied and were
not located in source. Each recipe is self-contained and runnable once §0.3 ingestion is resumed;
PASS/FAIL criteria are stated so results are unambiguous. Line citations are deliberately omitted.*

### C-1 `atomic(..., sync=False)` — durability vs. ordering boundary (PR 9)
**Hypothesis:** `sync=False` preserves *rename atomicity* (no torn file on process kill) but drops
*crash durability and cross-file ordering*. If any WAL-before-data invariant (Glossary v4 cache/WAL,
XUAT write-ahead manifests, `ops_partial_receipt`) pairs a `sync=False` payload write with a later
commit marker, a power-loss can leave marker-present/payload-absent. Process-kill tests cannot see
this; only fsync-barrier analysis or block-layer fault injection can.
**Repro (two tiers):**
```python
# Tier 1 — process-kill atomicity (should PASS; run in a loop):
# child: for i in range(10**6): atomic(target, payload_i, sync=False)
# parent: os.kill(child, SIGKILL) at random delays; then assert target parses
#         fully and equals some whole payload_i (never a splice/empty file).
# Tier 2 — code inspection gate (the real audit):
#   grep -n "def atomic" src/mimi/ops/protocol.py src/mimi/**/*.py
#   Assert: (a) every WAL/manifest append that a later recovery step trusts is
#   sync=True, or recovery re-verifies payload hashes (archiver.py claims
#   "hash-verified LIFO undo" — verify the hash check runs BEFORE restore);
#   (b) directory fsync is not silently skipped along with file fsync;
#   (c) sync=False is confined to bulk pack payloads that are re-verifiable.
```
**FAIL if:** any recovery path trusts a `sync=False` artifact without content re-verification.
**Note:** also check the *caller census* — PR 9's "bulk atomic sync=False I/O" is safe only where
every consumer re-hashes; one trusting consumer converts a throughput win into a corruption window.

### C-2 `protocol.py` `read()/_read_child()/decode()` surrogate-guard fast paths (PR 8B/9) (u)
**Hypotheses:** (a) fast path (strict `bytes.decode('utf-8')`) and slow path (`surrogateescape` or
per-line scan) accept *different input sets*, so the same logical checkpoint yields different key
identities depending on which path ran → replay/dedup divergence; (b) lone surrogates smuggled via
JSON `\ud800` escapes pass intake (JSON decoding produces surrogates without any invalid UTF-8 byte)
and detonate later at export with `UnicodeEncodeError`, far from the untrusted boundary; (c) chunked
`read(size)` splits a multi-byte codepoint at the buffer edge and the fast path misclassifies the
truncated tail as invalid.
**Repro:**
```python
import json, subprocess, pathlib
# (b) JSON-escaped lone surrogate must be rejected AT INTAKE:
ckpt = {"schema": 2, "steps": [{"id": "s1", "text": json.loads('"\\ud800"')}]}
pathlib.Path("checkpoint.json").write_text(json.dumps(ckpt, ensure_ascii=True), "utf-8")
# run worker protocol observe/step against it; PASS = fail-closed receipt naming
# the offending step; FAIL = accepted now, UnicodeEncodeError at XUAT export.
# (a) path-parity fuzz: for 10k random byte strings (incl. ED A0 80 WTF-8,
# overlong C0 AF, truncated F0 9F 98, BOM mid-stream, NUL, CRLF):
#   assert accept/reject decision and decoded value are identical whether the
#   input arrives in one read() or byte-at-a-time via _read_child().
# (c) feed a 4-byte emoji straddling the exact read() chunk size boundary.
```
**Also probe:** `%3D`/markup hardening interaction — a literal `%3D` in *source text* must survive
round-trip without being decoded to `=` (see C-8).

### C-3 `health.py` 4-tier caches — can stale cache hide a real mutation? (PR 9) (u)
**Hypotheses, one per tier:**
- `_INPUT_HASH_CACHE` keyed on `(path, mtime_ns, size)`: an equal-size write with `os.utime` restore
  is invisible. Likely *by design* for an advisory checker — the audit question is whether any
  **dispatch/collect decision** consumes health output (it must not; `manifest.py` should re-hash).
- `_CHECKPOINT_CACHE`: same stat-key risk on worker checkpoints, which are *untrusted* — a worker
  can rewrite a checkpoint preserving mtime/size. If collect trusts health's cached verdict, that's
  a real trust-boundary bug; if collect re-verifies, it's fine.
- `_MANIFEST_CACHE`: manifest is host-owned; stat-key is acceptable **only if** all host writes go
  through `atomic()` (rename changes inode/ctime — verify the key includes `st_ino`/`st_ctime_ns`,
  not just mtime/size, since `os.replace` within the same mtime granularity can collide).
- `_DB_HEALTH_CACHE` SQLite change-counter + WAL salts: two classic gaps — (1) `PRAGMA data_version`
  does **not** change for commits made *by the same connection*; if health ever shares a connection
  with a writer, staleness follows; (2) WAL header salts change on WAL *reset/checkpoint*, not per
  commit — salt-sniffing alone misses same-salt appends; and a long-lived read transaction pins the
  snapshot so the header change-counter read may itself be stale.
**Repro:**
```python
import os, sqlite3, time
# Tier: input-hash staleness (expected-stale; document trust boundary):
p = "pack.json"; open(p,"w").write('{"v":1}'); st = os.stat(p)
h1 = health_input_hash(p)                      # locate real symbol first
open(p,"w").write('{"v":2}'); os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
assert health_input_hash(p) == h1              # documents the blind spot
# Tier: DB cache across a SECOND-connection commit:
con_r = sqlite3.connect("file:mimi.db?mode=ro", uri=True)   # health side
con_w = sqlite3.connect("mimi.db"); con_w.execute("CREATE TABLE t(x)"); con_w.commit()
# assert health DB verdict refreshes (data_version bump observed) WITHOUT restart.
# Then repeat with writer == reader connection: expect staleness -> FAIL if health
# ever shares a connection with write code.
# Tier: WAL same-salt append: two commits without checkpoint; assert cache notices
# commit #2 (via data_version), proving salts are not the sole signal.
# Memory: loop 10k distinct pack paths through all four caches; assert bounded size
# (LRU/cap) — unbounded dicts across 345 tables x 1,686 packs is a slow leak.
```

### C-4 Unbounded single-worker Agent w01 + mid-run PARTIAL collect + `--finalize-partial` (PR 9)
**Hypotheses:** (a) collector imports a PARTIAL receipt while w01 is still appending to the same
pack → torn read or double-import unless a fence (lock/epoch/rename-into-place) exists;
(b) `--finalize-partial` racing a worker that later delivers the FULL pack → receipt regression
(final must dominate late partials, cf. C-6); (c) "unbounded" bypasses `capacity.py` budgets but
must still respect protocol sizing caps (`test_worker_protocol_v2` mentions sizing) — verify
chunking survives the unbounded path; (d) w01 crash mid-backlog: resume must be exactly-once per
pack via receipts, not directory presence.
**Repro:** synthetic fixtures from `tests/conftest.py` (514L of pure-Python synthetic fixtures —
map-verified): dispatch N=50 packs to w01; at pack ~25 run scoped PARTIAL collect; kill -9 the
worker; `--finalize-partial`; restart worker; collect again. **PASS:** imported-pack set has no
duplicates, every imported pack passes the 7-Gate validator, receipt states converge monotonically
(`PARTIAL → FINAL`, never back), and the union equals the dispatched set.

### C-5 Scoped collector loading vs. corpus-wide ownership (PR 9 × PR 5B)
**Hypothesis:** scope-limited loading skips *cross-scope* duplicate-key detection that
`xuat/ownership.py` ("corpus-wide key-level ownership resolver and export conflict hard-fail gate")
would catch — deferring a deterministic import-time rejection to a late export hard-fail.
**Repro:** two assignments in different scopes both containing key K with different translations;
collect each scoped. **PASS:** second import rejected/flagged at import time (or a corpus-wide key
index is consulted regardless of scope). **FAIL:** both import cleanly and only `mimi export`
hard-fails days later.

### C-6 `ops_partial_receipt` convergence (PR 8B)
**Hypothesis:** atomic replace alone doesn't give *monotonic* convergence; a late-replayed PARTIAL
receipt can clobber a FINAL one if the write is unconditional.
**Repro:** write FINAL receipt for pack P; replay an older PARTIAL receipt (simulating out-of-order
delivery/replay — PR 8B explicitly hardened replay); assert FINAL persists and the replay is
acknowledged-but-ignored. Also kill -9 between receipt temp-write and `os.replace` in a loop; assert
no zero-length receipt ever observable.

### C-7 `UNDO_IN_PROGRESS` crash-resumable undo (PR 8C, `xuat/archiver.py`)
**Hypotheses:** (a) resume is not idempotent across a crash *between* archive-restore and
manifest/state update → double-restore or skipped entry; (b) LIFO order violated on resume if the
progress cursor is persisted after the side effect; (c) hash verification ("hash-verified LIFO
undo") must run **before** writing restored bytes, else a corrupted archive entry is materialized
then detected.
**Repro:** harness that monkeypatches the archiver's restore step to `os._exit(1)` after the k-th
file write (k swept across the boundary), then re-runs undo to completion; assert final tree is
byte-identical to the pre-apply snapshot (compare full SHA-256 trees) and the undo manifest is
empty/converged. Repeat with a flipped byte inside the archive → expect fail-closed *before* any
restore write. `tests/test_pr8c_audit_hardening.py` (689L) presumably covers the happy path —
the audit adds the kill-point sweep.

### C-8 XUAT `%3D` guard (PR 8C, `xuat/codec.py` + `rhs_scanner.py`)
**Hypotheses:** double-encoding (`%253D`), literal `%3D` in genuine source text decoded to `=`,
and interaction with the 4-form whitespace lookup (`lookup_forms.py`) producing key collisions
between `a%3Db` and `a=b`.
**Repro:** property test — for arbitrary unicode strings s containing `=`, `%`, `%3D`, `%25`,
`\n`, `\\n`, `[mimi:managed]`: `decode(encode(s)) == s` and the encoded line never contains a raw
unescaped `=` in the key portion; additionally simulate XUAT load via `xuat/simulator.py` (286L,
map-verified "load simulator & effective-map diff") and assert the effective map matches intent.

### C-9 Assignment canonical verification fail-closed (PR 8C, `glossary/assignment.py`)
**Hypothesis:** canonicalization asymmetry — NFC vs NFD, case-fold vs lower, or whitespace
collapse applied at verification but not at storage (or vice versa) lets two visually identical
terms occupy distinct canonical slots, or rejects a legitimate batch.
**Repro:** submit the same term as NFC and NFD (e.g. `é` U+00E9 vs `e`+U+0301), with fullwidth/
halfwidth and trailing-space variants; assert exactly one canonical identity and that the verifier
and the store agree. Cross-check against `glossary/validator.py` (341L) safe-external rules.

### C-10 GitHub lane auto-skip gating (PR 9, `ops/github.py`)
**Hypothesis:** auto-skip on missing token/remote is *silent* rather than receipted, so full-backlog
dispatch reports success while a lane's packs are stranded (dashboard counts them as dispatched).
**Repro:** unset GitHub credentials; run full-backlog Hybrid dispatch on synthetic fixtures;
**PASS:** explicit SKIP event/receipt per affected pack + dashboard shows lane-skipped state +
local lanes still complete. **FAIL:** silence. Also verify the gate is fail-closed for *intake*
(merged-PR intake must not run unauthenticated against a wrong remote).

### C-11 PR 8A spot-checks (Global MasterDB / Glossary v4 cache+WAL / Skill Effects)
- `global_masterdb.py` (1069L, "technical validator"): fuzz the importer with conflicting duplicate
  keys across source tables, overlong values, and CRLF/BOM-prefixed JSON; expect fail-closed with
  row-level diagnostics, never partial import.
- Glossary v4 cache/WAL (`glossary/staged.py`, content-addressed staged activation + LKG pinning):
  kill -9 between WAL append and checkpoint; assert LKG pin still activates and the cache rebuilds
  deterministically (ties into C-1's sync census).
- Skill balance-patch/compiler (`skill/state.py` 1831L, `skill/compiler.py` 297L): apply a balance
  patch that renumbers action occurrences; assert frozen receipts (`test_skill_receipt_target_ids`)
  invalidate rather than silently compile stale target IDs. .NET empirical lane excluded per
  `NO_DOTNET_HOST` instruction.

### C-12 Dashboard single-pass template & scalable rendering (PR 8B/9)
**Hypothesis:** single-pass template escaping misses one interpolation context (attribute vs text),
or the "scalable" path still materializes all 1,686 packs × rows in memory per refresh.
**Repro:** pack/step names containing `</script>`, `"onmouseover=`, `&amp;`, lone surrogates (ties
to C-2); render and grep the HTML for unescaped breakout; time/scale refresh at 2k synthetic packs.

---

## D. OVERENGINEERING / SIMPLIFICATION CANDIDATES
*All items are size/structure-based (map-verified) hypotheses about code I have not read. Each
includes a deletion/simplification proposal and an acceptance criterion so it can be validated
cheaply during the resumed audit.*

1. **D-1 `protocol.py` monolith (3366L) — dual-maintenance drift risk.** A standalone worker script
   is the *right* distribution choice for $0-budget web/agent workers; the risk is host-side logic
   drifting from the embedded copy. **Proposal:** keep the single file, but generate its shared
   sections (codec constants, sizing caps, receipt schema) from one source of truth at build time,
   or add a parity contract test asserting host/worker constants match. **Accept:** intentional
   divergence fails CI. Do **not** split the file into a package — that would break standalone
   distribution (avoid false simplification).
2. **D-2 `health.py` (2228L) four cache tiers — likely one tier too many.** WAL-salt sniffing is the
   most brittle mechanism (C-3) and duplicates what `PRAGMA data_version` + input hashing already
   provide for an *advisory, read-only* component. **Proposal:** collapse to two tiers — stat-keyed
   input cache (with `st_ino`/`st_ctime_ns` in the key) and `data_version`-keyed DB cache — and
   delete salt parsing unless a reproduction demonstrates a case it uniquely catches.
   **Accept:** C-3 suite passes with fewer tiers; measurable LOC reduction in the largest ops file.
3. **D-3 Three operator surfaces (`cli.py` 1459L + `auto_flow.py` 1478L + `wizard.py` 822L).**
   **Proposal:** designate `cli.py` as the single command tree; reduce wizard/auto_flow to thin
   orchestration wrappers (launcher ergonomics preserved). **Accept:** every wizard/launcher action
   maps 1:1 to a documented CLI verb; duplicated argument parsing deleted.
4. **D-4 Dead-path sweep (mechanical, cheap).** Run `vulture`-style reachability or stdlib
   `trace`-based coverage over the full test suite; prioritize suspects implied by PR history:
   pre-PR9 bounded-dispatch branches in `capacity.py`, pre-PR8B non-atomic receipt writers,
   pre-PR8C non-resumable undo remnants in `archiver.py`, and any v3 warning-ledger paths in
   `workpack/warning_review.py` now that SCHEMA_VERSION="2"/Glossary v4 is native. **Accept:** each
   deletion accompanied by a green full-suite run; delete only what coverage proves unreachable.
5. **D-5 `config/extraction_schema.json` (7587L) ↔ `contexts.py` coupling.** Add a 20-line CI test
   asserting field-context coverage equals schema coverage (the docstring already claims 100%);
   this converts a prose invariant into an enforced one and prevents the largest config from
   silently drifting.

---

## E. PRACTICAL INNOVATIONS for the remaining ~1,686 packs
*Proposals only — feasibility grounded in map-verified modules, not yet code-validated.*

1. **Deterministic-first backlog shrink (zero tokens).** Before each dispatch wave, run an expanded
   `workpack/deterministic_rules.py` + `xuat/patterns.py` + 4-form `seeder.py` sweep over the
   remaining backlog and *re-split* (`splitter.py`) so LLM workers receive only the residual.
   Instrument: report "packs eliminated by rules" per wave. Even 10–15% deterministic elimination
   removes ~170–250 packs of LLM round-trips.
2. **Content-addressed translation memory across packs (zero tokens).** Key validated translations
   by `(sha256(normalized_source), field_context)`; auto-fill identical literals in later packs,
   flagged through the existing Gate-5 soft-warning ledger (`warning_review.py`) for spot review.
   Priconne text is heavily repetitive (skill phrases, UI boilerplate) — this compounds with PR 9's
   full-backlog dispatch.
3. **Visibility-weighted dispatch ordering.** Use `extract/relations.py` ownership graph to rank
   packs by player-facing surface (main story / UI / unit names first; obscure minigame strings
   last). Same token budget, earlier perceived completion; dashboard shows "coverage of top-20
   surfaces" as the headline number instead of raw pack count.
4. **One-command resume UX.** PR 9 already defaults to full-backlog dispatch; surface it as a single
   `mimi continue` that reads receipts + health, dispatches exactly the residual across
   Agent/Hybrid/ZIP, and prints one ETA number. Hides lane mechanics from the operator (ties to D-3).
5. **Re-dispatch dedup manifests for ZIP lane.** `zip_bundle.py` already verifies bounded return
   archives; add a per-pack content hash manifest so re-sent bundles skip already-FINAL packs at
   intake (zero-token idempotence, complements C-6 monotonic receipts).
6. **Dashboard "blocked-reasons" histogram.** Aggregate 7-Gate failure classes across all partial
   receipts; fixing the top class deterministically (one rule) unblocks many packs at once —
   higher leverage than per-pack manual repair, and it matches a detect-then-fix-manually workflow
   rather than retry-spamming workers.

---

## F. RESUME CHECKLIST (to convert §C hypotheses into findings)
1. Run §0.3 sparse-checkout recipe on a network with GitHub egress; verify HEAD == `0176926…` and
   map SHA-256(LF) prefixes (`protocol 23675a73`, `health 0830a7e7`, `collector f74a5322`, …).
2. Python **3.12** interpreter; `pytest tests/ -q` baseline (all PR suites named in §A-3).
3. Execute C-1 sync census first (it gates the severity of every other crash-window hypothesis).
4. Then C-3 (cache trust boundaries), C-4/C-6 (receipt convergence), C-2 (Unicode parity fuzz),
   C-7 (undo kill-point sweep), C-5/C-8/C-9/C-10, C-11/C-12.
5. D-4 coverage sweep + D-2 tier-collapse experiment; land A-1 binary-payload extraction as an
   independent PR (no code risk, immediate clone/CI/handoff win).

## G. VERDICT SUMMARY
| Class | Count | Items |
|---|---|---|
| Confirmed/reproduced defects (code-level) | **0** | ingestion blocked; none claimed |
| Confirmed findings (repo/environment) | 3 | A-1 (383 MB binaries in git, High), A-2/A-3 (Info) |
| Map-verified structural observations | 5 | §B |
| Unverified hypotheses w/ repro recipes | 12 | C-1 … C-12 |
| Simplification candidates (unverified) | 5 | D-1 … D-5 |
| Innovation proposals | 6 | E-1 … E-6 |

**Bottom line:** the pinned refs and handoff map are authentic and fresh at ref level, and the
repo's own test scaffolding for PR 8A–9 is substantial. The one *proven* engineering defect is the
~383 MB committed binary payload — it demonstrably broke this audit's ingestion and should be
extracted to Release assets/LFS immediately. All runtime-stability claims about PR 9's sync=False
boundaries, surrogate fast paths, 4-tier caches, and partial-receipt convergence remain **open
hypotheses** with executable repro plans above; none should be treated as findings until the §F
resume run completes.