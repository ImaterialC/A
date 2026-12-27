# Hybrid Multi-Shard GitHub Verification

- **Date:** 2026-12-27
- **Source repo:** `ImaterialC/Leave-it-to-Mimi`
- **Requested base:** `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`
- **Feature commit:** `a9c9fe70a03c1bedf157f744700d77170b52104e` (`feat: publish hybrid GitHub runs in safe shards`)
- **Merged main commit:** `88f6be3eaa6bce88c7aa1a7b161db1ddb00e96c6` (`merge: hybrid multi-shard GitHub lane`)
- **Outcome:** GREEN; feature branch and `main` pushed to `origin`.

This report supersedes the precheck blocker at `7dd29dad9f3a9a0b60065533da12e6222def8644`. The dirty `D:\Leave-it-to-Mimi` checkout was never checked out, reset, cleaned, or overwritten. Its 10,175 tracked status rows and local/untracked data were preserved. Verification ran in a disposable worktree at the requested base; only the seven specified `src/mimi/ops/` files were copied from that checkout.

## Changes and checks

The feature commit contains the seven requested operations modules, updated `tests/test_pr9_full_backlog_dispatch.py`, and new `tests/test_hybrid_github_sharded.py` (9 files total). The PR 9 assertions now preserve the reachable Hybrid GitHub lane on full backlog and test the sharding ceiling. New regressions cover single and multiple shards, 2,358-pack / 22-batch / 172-worker partitioning, segment-heavy and oversized-worker limits, Git blob identity checks, prompt roots/headers, dashboard labels, and retry/crash-resume publication state.

- Protocol invariant: `src/mimi/ops/protocol.py` untouched; AST check found **0 `mimi.*` imports**; `SCHEMA_VERSION == "2"`.
- Disposable integration smoke exercised `auto_start`, dashboard rendering, and dispatch health with a reachable stub Board; it verified Hybrid GitHub remained enabled and the required dashboard labels appeared. Multi-shard planner coverage exercised the 2,358-pack shape and publication retry behavior through the regression suite. HTTP transport was stubbed.
- `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m ruff check --no-cache <7 changed src files> <2 test files>` — **All checks passed**.
- `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q --tb=short` — **508 passed in 81.03s**.
- `git diff --check` — clean.
- Live input pre/post SHA-256 comparison — **17 entries, parity true**, including 14 glossary files; the `-wal`, `-shm`, and `-journal` sidecars were absent before and after.

## Live read-only input hashes

The hash-set comparison captured identical pre-run and post-run values for each listed path.

| Input | SHA-256 |
| --- | --- |
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` |
| `D:\Leave-it-to-Mimi\data\mimi.db` | `eabbcb96c75abe3a785f5232e0530f5af5d78d738624871c20d72b7f1eb47e36` |
| `D:\Leave-it-to-Mimi\data\skill_effects\state.json` | `107c4bf2088a04fbdf49294885c3435efa5f4e63ffb30ad6eac6cde595d44b9a` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\characters.json` | `979bea26b6ba6e706f948438e8ae75100081e54514cb5a6ba98d41a819c05084` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\conformance.json` | `c14a72d809b7f075e278fe6105d2504d32be59e0663c0406ef0be5196b569b39` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\CONTRACT.md` | `28d1e13c183199798872cc0c8c53931509cad6ab1e6befc0375a89905d8ef47` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.schema.json` | `09106a11b560b8fcc802973bb9acfc5c49b2f7c12e2ca58a01b189c80929e2d` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\guilds.json` | `48e12ac42ee170cf03040f06ea4c9f01a82031f3fa7f678543f86b43d81521a4` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\honorifics.json` | `dce109010f68cf12812525694dd597da702751e1d19d260b2fe87f26cd439ec9` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\locations.json` | `53d71200a38e779e3f2b9a462d2cb425ce3714285a23b4956b8b499e9e6c76b4` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\manifest.json` | `761efc3a1ffc46995653efaeb080a657c6912629e22fbd34e11f71e589f2ad6f` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\nicknames.json` | `7d110d55fcab89b05b11140f6cb3ee6c6af0d2d013e4f8f36d16ecb7625308c6` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\QURIA_CHARACTERS.md` | `7b6f666915adda69f9555f49b5f0b6fad89cd1420dd109a788a9554a545af677` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\README.md` | `4609626006d06dbfd98d6e2fc71158e81033baca13d13a154bd738531cf915b4` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\rules.json` | `6257f2fdb726f1cea132c9c60672b821ea61ea6a88d27eb4a5620b99aebd68bf` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\terms.json` | `540af6e065c1c27f2bbeaac37d46d6bf1d1c6ef2e83d9b8472a648bac79e5d7` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\units.json` | `929743f0e57295616bdab34aba2529edfd6a0fa1fcc0b9ae53c5ce9f8f12cd90` |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\variants.json` | `575a9fe8c81cc3522b159253251e46d66379265096e3f2f75f4ecd130bc5647b` |

## Git delivery

- Feature branch pushed: `fix/hybrid-github-sharded-publish` at `a9c9fe70a03c1bedf157f744700d77170b52104e`.
- `main` was verified based on `origin/main` at `d8872f3432a99fbadfeda4413b44b9e61cb2f4e1`, merged with `--no-ff`, and pushed at `88f6be3eaa6bce88c7aa1a7b161db1ddb00e96c6`.
- Disposable worktrees were removed after pushes. The original dirty source checkout was left on its existing feature branch and unchanged.
