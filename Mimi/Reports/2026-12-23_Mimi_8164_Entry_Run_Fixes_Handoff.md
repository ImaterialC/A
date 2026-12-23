# Mimi | 8,164-entry run fixes

[HANDOFF: READY FOR TESTING & CHORES]

Local implementation on `ImaterialC/Leave-it-to-Mimi` main at `53e2bcf56d513a70f8eb38870507a3531b15eb0c`. Source edits remain uncommitted. Schema 2, safety defaults, the existing config edit and local inputs were left intact.

## Changes

- `src/mimi/ops/auto_flow.py` partitions skills by owner before packing unlimited mixed jobs. Each character's ordinary packs precede their skills. Shared skills come last. Capped dispatch keeps its existing quotas.
- `src/mimi/ops/protocol.py` and `src/mimi/workpack/validator.py` report worker errors in wire aliases and reject invented double brackets. AI normalization handles lenticular brackets, NBSP and flair spacing outside protected spans.
- `src/mimi/ops/agent_job.py` and the protocol clarify the loop. Pending JSONL `batch` adds one rule. A successful JSONL `step` marks the next batch with `next_printed` when work remains. Holds defer collection until the terminal status.
- `src/mimi/extract/global_masterdb.py` applies JP-gated Deremas, Christmas and Ooedo substitutions before candidate comparison, replaces NBSP, preserves Global flair spacing and excludes question-mark placeholders under filter version 2.
- `src/mimi/workpack/splitter.py`, `src/mimi/ops/manifest.py` and the protocol carry `base_en` through bound context to the worker. Exact current skill names with a unique English value qualify. A ++ upgrade prefers + then the base.

## Test Focus

- [ ] Check mixed jobs with multiple packs per owner, skill-only remainders, shared groups, unit filters, small tails, caps and no duplicate or missing IDs. Compare pack counts after separating owners.
- [ ] Reproduce a missing alias, collision fallback and interrupted replay. Check stderr, canonical checkpoints, JP literals, invented words and skill popups. Confirm no repeated rule during steps and continued work through holds to both terminal statuses.
- [ ] Compare AI and Global spacing including tags, placeholders, `~♪`, `★6` and `Ka-Pose! ☆`. Exercise each variant with and without its JP trigger, mixed-width question marks, legitimate JP punctuation and version 2 reimport.
- [ ] Inspect + and ++ rows for nearest-rank hints, fallback, stale hashes, conflicting names and missing translations.

## Remaining Chores

The only check passed with exit 0.

```text
py -3.12 -m py_compile src/mimi/ops/auto_flow.py src/mimi/ops/protocol.py src/mimi/ops/agent_job.py src/mimi/ops/manifest.py src/mimi/extract/global_masterdb.py src/mimi/workpack/validator.py src/mimi/workpack/splitter.py
```

Regression test authoring and execution, lint, source documentation and disposable DB / fresh worker smoke remain unverified. Existing published jobs retain their frozen worker and prompt.
