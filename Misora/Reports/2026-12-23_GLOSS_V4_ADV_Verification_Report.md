# GLOSS-V4-ADV Verification Report · 2026-12-23 (STOPPED — Production Choice `#91` Bug)

- **Status:** **BLOCKED / STOPPED BEFORE COMMIT & PUSH** per mismatch rule (genuine production-logic bug found during real CDN Step 1 pilot).
- **Worktree:** `D:\Misora-Editor-gloss-v4-adv` on `feat/gloss-v4-adv-cutover` (base `origin/main@0078ac411fe06471508a7e495e1b61479e3f4d5a`, uncommitted core changes from `ImaterialC/A@a769d4e6`).
- **Git actions on `Misora-Editor`:** **NONE** (no files edited, no commits created, no push performed, `0` `.pyc` files, `D:\Misora-Editor` untouched).
- **Pilot inputs (read-only):**
  - CDN ADV bundles: `D:\CDN\a\storydata\assetbundle\*.unity3d` (`29,657` total bundles; copied to disposable temp dir before opening).
  - Glossary v4: `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (verified zero diff between `b3b12ded` and local `HEAD@eb4bb995` on `docs/glossary/`).
  - Master DB: `D:\A\Glossary\master_cdb_derived.db` (`sha256=5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`, identical to `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`).
  - Python: `Python 3.12.10` (`py -3.12 -B -W error::SyntaxWarning`, `PYTHONUTF8=1`).

## Blocking Finding: Choice `cmd_id == 91` vs Real `cmd_id == 11`

`core/story_packet.py:52-55` extracts choices exclusively from `record.cmd_id == 91`, inheriting the mislabeled `_CMD_MAP` entry `91: "choice"` in `core/story_ast.py:55`:

```python
        elif record.cmd_id == 91:
            for index, option in enumerate(args):
                if not re.fullmatch(r"\s*[+-]?\d+\s*", option):
                    yield [i], index, None, index, "choice"
```

### Real CDN Binary Evidence

Across **1,192** sampled real 7-digit CDN bundles (every 8th bundle in `D:\CDN\a\storydata\assetbundle\`):

| `cmd_id` | `_CMD_MAP` label | Hits | Real record layout | Verdict |
|---|---|---:|---|---|
| **`11`** | `"wait"` (wrong) | **3,883** | `[<option_text>, <branch_id_int>]` | **Actual choice option command** |
| **`91`** | `"choice"` (wrong) | **10** | `[<int>]` (single numeric arg only) | **NOT choice option text** |
| **`100`** | `"volume"` (wrong) | **26** | `[<location_name>]` | Secondary finding: location/banner text not extracted |

Sample real `cmd_id == 11` records in `1001006` (`sha256=6226ae95ef92bdf81ff4f75b40737bd6e19cc9b67304549f62515d06bf9f8de5`):
- `[237] id=  6 name='print'  args=['ヒヨリ', '\\n大人しく休める方法って知らない！？']`
- `[238] id= 10 name='touch'  args=[]`
- `[239] id= 11 name='wait'   args=['手のひらに人と書いてそれを飲む。', '1']`
- `[240] id= 11 name='wait'   args=['自分を縛って、動けなくする……？', '2']`
- `[241] id=  7 name='bgm'    args=['1']`

Sample real `cmd_id == 91` records (all numeric single-arg):
- `1030012` `[259] id=91 args=['3']`, `[572] id=91 args=['0']`
- `2205102` `[151] id=91 args=['3']`, `[153] id=91 args=['0']`
- `5054008` `[1015] id=91 args=['5']`, `[1025] id=91 args=['0']`

### Impact in `core.story_packet.build()`

Running `story_packet.build(loaded, glossary, resolution)` on real `1001006`:
```text
[1001006] sha256=6226ae95ef92bdf81ff4f75b40737bd6e19cc9b67304549f62515d06bf9f8de5
[1001006] roles extracted={'title': 1, 'summary': 1, 'subtitle': 1, 'label': 41, 'narration': 2, 'dialogue': 119}
[1001006] choice entries extracted=0
[1001006] real cmd_id=11 records in bundle=5 -> [(239, ['手のひらに人と書いてそれを飲む。', '1']), (240, ['自分を縛って、動けなくする……？', '2']), (326, ['調子がいいなら無理に休まないほうが。', '4']), (402, ['一緒に助けよう。', '5'])]
```
All **5** real choice options in `1001006` were **silently dropped**.

### Secondary Finding: Location Banner `cmd_id == 100`

In `2001001` (`sha256=862e50a8cddc715f1b085aa051ba3ac289d2cec13a03d864eba3f6d44f65cc2e`):
```text
[7]  id= 86 name='cmd_86' args=['-170', '0']
[8]  id= 32 name='cmd_32' args=['ドジっ娘メイドからの依頼']
[9]  id=100 name='volume' args=['ランドソル']
```
`core/story_packet.py` does not extract `cmd_id == 100` (its `ランドソル` text only appeared elsewhere in `log` and `print` records). Same pattern in `2003005` `[6] id=100 args=['サレンディア救護院~庭~']`.

## Partial Positive Evidence Collected Before Stop

`1125001` (`sha256=113ad97b5fe1fbef589dc139d3c02aca6fd90ef303b05f355e754071332ed2fc`, bare ambiguous Rin + narration + variable):
```text
[1125001] total fields=295, total segments=296, unvoiced_dialogue=222
[1125001] bare Rin lines=107, sample=[(25, 0, {'review_reason': 'Unconfirmed speaker'}, '準備はこれで大丈夫そうかな……'), (30, 0, {'review_reason': 'Unconfirmed speaker'}, 'それじゃ、')]
[1125001] no-db fields=295, packet_keys=['lines', 'terms', 'tokens']
```
No crash, and all 107 bare Rin lines remained unvoiced with `{'review_reason': 'Unconfirmed speaker'}`.

## Not Executed (Blocked by Stop Rule)

- Full `new`/`send`/`apply`/`reopen`/`undo` pilot cycle and `--attribution` crossover run.
- Deletion of `tests/test_story_batch_headless_contract.py` and `.github/workflows/ci-headless.yml` `43 -> 42` cutover.
- Syncing the 4 CI suite-count pins and rewriting `tests/test_story_workflow_headless_contract.py`.
- `docs/project/DECISIONS.md` (`DEC-29 -> SUPERSEDED`) and `docs/architecture/ARCHITECTURE.md` updates.
- Commit 1, N-4 regeneration + Commit 2, 42-suite CI run, path/import/compile/Rule 22 scans, and push.

## Recommended Core Fix Before Re-Running Verification

1. Update `core/story_packet.py` (and confirm whether `core/story_ast.py` `_CMD_MAP` should also be corrected) to extract choice options from **`cmd_id == 11`** (preserving numeric branch ID argument `args[1]`, translating option text `args[0]`), NOT `cmd_id == 91`.
2. Decide whether **`cmd_id == 100`** (location/place banner text, 26 hits in 1,192 sampled bundles) should be included in `story_packet.py` (`META` or `location` role) in the same fix or tracked separately.
3. Re-run this single-pass verification, pilot, test migration, N-4 regeneration, commit, and push.
