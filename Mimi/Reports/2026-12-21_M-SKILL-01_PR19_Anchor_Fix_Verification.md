# M-SKILL-01 PR #19 anchor fix verification

## Result

PASS on PR #19, `fix/m-skill-01-standard-xuat-anchors` at `e5b06b948c158f51352a3513e9c1db31be694b4e`. No source fixes, source pushes, or merges were performed.

## Checks

With Python 3.12, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS=-p no:cacheprovider`:

| Command | Exit | Result |
| --- | ---: | --- |
| `py -3.12 -m ruff check --no-cache src tests` | 0 | Passed |
| `py -3.12 -m pytest -q` | 0 | 335 passed |
| `py -3.12 -m mimi --json skill verify-pilot` | 0 | 12 references, 16 generated skills, 15 rules, 0 holds |
| `py -3.12 -m mimi --json skill verify-pilot --unit 113701` | 0 | Same totals, 4 unit skills, 0 holds |

Each pilot passed 337/337 .NET expectations: 24 reference, 306 generated and 7 control. The batch contained 204 matches and 133 expected nonmatches. PowerShell 7.6.9, .NET 10.0.14, 250 ms regex timeout, 60 s process deadline. Both runs returned fingerprint `71190d580475055f29747da40a91ee347def90c52bd6162741528ecc12d2becb`.

## Rule and input checks

All 15 lines in `data/skill_effects/pilot_rules.txt` used the standard `r:"^...$"=` form. Occurrences of `\A(?:` and `(?![\s\S])` were both zero. `data/mimi.db` remained absent. The derived DB SHA-256 remained `19d7c6d4499610cb846cdf1de142fd32148706ae1ab8aabfe7230b6ca7c66b90`; no WAL, SHM or journal sidecars were present. PriconneRe-TL remained at `4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5`. The four protected local files retained their baseline hashes.

## Pilot artifact SHA-256

| Artifact | Full pilot | Unit pilot |
| --- | --- | --- |
| `pilot_rules.txt` | `dbe834916bad27f808933ebd30cdcc9e294d24785ab3d49478251aaeea468505` | `dbe834916bad27f808933ebd30cdcc9e294d24785ab3d49478251aaeea468505` |
| `pilot_review.json` | `98440b5f815b04c861c2429a4cb5157ac4f0977a4861a2d295ee5565379cbda1` | `488d8cacb64b7a314ee6a6e848b9049c4cbe3f0434fada653266eb4315366b55` |
| `pilot_verification.json` | `82058389ad6b4d6e689948ddcd05d778881870b22d6c69e7e7556bb9fcd9d36a` | `7857c1b302300a533838071ef1fb7d6e39d0b13c28bf895e0ae90ea8a992ed7a` |

Raw text and rules remain local. Client runtime behavior was not exercised by these offline checks.
