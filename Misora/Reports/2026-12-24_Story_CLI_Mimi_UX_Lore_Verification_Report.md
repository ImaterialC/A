# Story CLI verification | 2026-12-24

## Delivery

[Feature branch](https://github.com/ImaterialC/Misora-Editor/tree/feat/story-cli-mimi-ux-lore) is pushed at [8a9026c](https://github.com/ImaterialC/Misora-Editor/commit/8a9026c0500bbe1bea91b1058f96d53884e23c18). Source and canonical docs are in `4f647fe`; generated symbol index in `8a9026c`. No PR or merge was requested.

## Verification

- Windows Python 3.12: exact 43-module headless CI suite, 435 run, 433 passed, 2 skipped, 0 failures/errors. Focused Story contracts: 13 passed.
- Scoped Ruff: passed. BOM-safe in-memory compile: 224 Python files passed. Symbol index generation and `--check`: passed after source commit.
- Fresh imports and the Story contract checks passed. The native interactive picker and browser/clipboard experience still require a human desktop sign-off.
- [Hosted CI dispatch](https://github.com/ImaterialC/Misora-Editor/actions/runs/51517055481) completed successfully on the exact pushed head: Windows and Ubuntu, Python 3.12. Branch pushes alone do not trigger this workflow.

## Disposable pilots

All four ran against the pushed source using real CDN bundles, a copied glossary, temporary work/output roots and the standalone worker. Worker replies used synthetic text to verify mechanics, not narrative quality.

| Pilot | Result |
| --- | --- |
| Kururu 1419001–1419004 | 4 installed, 20 worker batches; apply and undo passed |
| M.I.C 5222000–5222007 | 8 installed, 38 batches; apply and undo passed |
| LipSync love_1812 / home_1001 | 1 installed; dummy home excluded; apply and undo passed |
| Movie 900672401 | 1 installed; cue review generated; apply and undo passed |

An additional M.I.C run used a disposable SQLite fixture generated from glossary references. The DB was closed and removed before offline apply; 8 outputs and undo passed. This is not a production database parity check. Focused automated contracts cover receipt conflicts, offline replay, ZIP collection and timing checks. The pilots did not establish human translation quality or perform a manual desktop sign-off.

## Recovery

The original checkout and version were left unchanged. Revert the feature commits on the feature branch to roll back; the pinned base is `8ac706bf5d72b952fe1b53a1a6b877edf5575e8b`.
