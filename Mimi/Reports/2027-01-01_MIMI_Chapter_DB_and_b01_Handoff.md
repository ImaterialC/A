# Mimi chapter export and b01 handoff

## Changes

- Closed dispatch 20261231T042843Z_0d56d81be63f via the native collector and close command. 57/57 receipts, no partial receipts, unreceived or abandoned packs. Recovered w08 via ZIP from D:/Mimi revision 167b0bd8, correcting quiz slots 1, 8 and 17 locally (answer disclosure and an unexpected glossary token). The remote response remains unchanged.
- Local data/mimi.db now has 24 APPROVED base translations with mimi_repair provenance (17 wording changes, seven retained), 24 chapter_aliases and refreshed managed hashes/counts. Backups under data/archive/chapter-2027-01-01T150322Z and chapter-2027-01-01T152003Z. The aliases belong to this workspace DB. A fresh DB needs its own data.
- Local src/mimi/db/schema.sql, xuat/exporter.py and repair/inventory.py bind chapter literals to active sources and approved wording, reject collisions or drift, protect aliases during repair and exclude protected keys from duplicate retirement. Keep these changes with the DB.
- TL working tree contains ExEquipment, Dimension and Event edits. No extra chapter translation file. Both manual Chapter4 files match their backups.

## Test Focus

Read-only automatic export projection produced 413 plans. Dimension (403) and ExEquipment (642) matched live bytes and managed metadata. All 48 target lines occurred once in their expected files. One warning and 98 isolated items across the corpus remain to investigate. No live export or game runtime check.

Exercise source changes, manual edits, duplicate retirement, alias conflicts, filtered inspection, repair inventory and dispatch replay in isolated copies. Verify a full staged apply and repeat export before publishing.

## Remaining Chores

Run tests, lint and docs review. Source and TL edits remain local. Preserve local DB and backups outside Git.
