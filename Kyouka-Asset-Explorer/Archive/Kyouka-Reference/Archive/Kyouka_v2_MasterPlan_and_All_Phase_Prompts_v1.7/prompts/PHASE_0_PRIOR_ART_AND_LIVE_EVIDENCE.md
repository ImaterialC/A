# CODEX / ANTIGRAVITY PROMPT — PHASE 0: Prior-Art Audit and Live Evidence ONLY

**Strict prerequisite:** This is the first execution phase.  
**Read first:** `../00_CORE_MISSION_CDN_MINING.md`.\n**Load:** 03_CORE_RULES.md, ANNEX_PHASE_0.md, this prompt and 02_PHASE0_EVIDENCE.md.

**Read-only scope:** You may inspect the three repositories, local files, live manifests, MasterDB and local assets. You may write only the Phase 0 report/evidence documents in Kyouka-Reference. Do not edit Kyouka application code.

## Mandatory tasks

1. Inspect Kyouka-Asset-Explorer, priconne-asset-extractor and PriconneAssetExtractor/NewDataMiner. Record exact commit SHA and source files.
2. Verify manifest row shape, URL hash and checksum across AssetBundles, Movie and Sound using one small real download per pool.
3. Resolve live story path/zero-padding and identify subtitle-bearing Unity object structure.
4. Probe roboninon.win HEAD headers and inspect updater failure modes.
5. Validate resolver SQL/columns and exact manifest hits against real local MasterDB. Treat DB matches as discovery clues only; continue to the corresponding CDN resource, actual download and local inspection.
6. Measure current story/subtitle subset size and recommend opt-in P1 Text Index as APPROVE or PARK.
7. Verify Misora direct-open workflow and define RAW handoff mirror-path contract.
8. Verify archive tag, local ZIP, working tree and DB sidecar state. Do not mutate them.
9. Produce prior-art overlap matrix and Phase 0 G8 report with PASS/BLOCKED/PARKED by task and capability.

## Non-negotiable restrictions

- Do not create, move or force-update legacy-v1-archive; the remote tag already exists.
- Do not run git rm, delete OLD/OLD2, alter master.db or remove WAL/SHM files.
- Do not write a production parser/downloader/resolver or scaffold.
- Do not infer MD5 success from 32-hex length. Download and hash actual bytes from all three pools.
- Do not mark NewDataMiner substring matches as VERIFIED.\n- Do not conclude a resource is unavailable merely because one filename/ID query returns no match; document manifest families, pools, patterns and download paths checked.
- Do not use historical cached manifests as proof of current live paths.
- If live access or local files are unavailable, report exact blocker and do not fabricate results.

## Exit

Produce one concise English report with the T0–T10 table, evidence links/path/commit for every source claim, exact live sample rows and download outcomes, resolver rule evidence, text subset measurement, handoff contract, archive checks and unresolved blockers. Stop. Wait for explicit owner approval before Phase 1A.
