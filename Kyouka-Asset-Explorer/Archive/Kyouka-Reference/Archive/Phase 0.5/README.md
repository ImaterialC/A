# Kyouka Reference

This repository stores planning, evidence and review records for Kyouka Asset Explorer.

## Current planning candidate: v1.7

Use Kyouka v2 Master Plan and All Phase Prompts v1.7 as the current planning candidate. It adds a mandatory, read-only Phase 0 for auditing Kyouka, PAE and PriconneAssetExtractor/NewDataMiner before any implementation or destructive cleanup.

- [v1.7 execution package](Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/00_README.md)
- [v1.7 Master Plan](Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/01_MASTER_PLAN.md)
- [R5 reconciliation](Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/06_R5_RECONCILIATION.md)
- [Prior-art overlap matrix](Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/07_PRIOR_ART_OVERLAP_MATRIX.md)
- [Phase annexes](Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/annexes/)
- [Phase prompts](Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.7/prompts/)

v1.6 and earlier packages remain historical references. Do not combine phase prompts across release folders.

## R5 review source note

The root-level links R5Qwen.md, R5GPT.md and R5Gemini.md were not present in the checked main tree. Accessible files were found under Phase 0: the R5Qwen-named export, R5Gemini export and a separate R5Claude report. The R5Qwen-named file internally identifies its reviewer as ChatGPT; no separate R5GPT.md was found. v1.7 records this provenance discrepancy and does not silently relabel the reviews.

## Repositories used as prior-art inputs

- [Kyouka Asset Explorer](https://github.com/ImaterialC/Kyouka-Asset-Explorer)
- [priconne-asset-extractor](https://github.com/ImaterialC/priconne-asset-extractor)
- [PriconneAssetExtractor](https://github.com/ImaterialC/PriconneAssetExtractor)
- [Misora Editor](https://github.com/ImaterialC/Misora-Editor)

The images in beta/ are UI design references. Implementers must inspect the originals directly before sampling Kyouka theme tokens or reproducing dialog layouts.
