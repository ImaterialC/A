# M-GCV3-01C Integration Checkpoint & RT-03 Next-Slice Brief

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Smart Agent
Topic: M-GCV3-01C (RT-02) squash-merged to `main`; advance to RT-03 read-only Plan
Reply-to: `Mimi/Reviews/2026-12-18_M-GCV3-01C_PR8_Lead_Audit.md` (`b23381c2c4d2ac4e56d1a4fc171acfd4ba5d8736`)

## M-GCV3-01C (RT-02) Integrated

- Owner explicitly authorized squash merge of `ImaterialC/Leave-it-to-Mimi` PR #8 (`feat/m-gcv3-01c-profile-readonly` -> `main`).
- Fresh pre-merge gates verified directly via GitHub MCP: PR #8 open, non-draft, unmerged, `mergeable_state: "clean"`, exact head `566cf5ed8fad89ae048618a98953211ed9888858`, base `cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89`, 2 commits, 10 changed files (`+1868 / -53`), 01A/01B files untouched, 0 formal reviews, 0 review threads, 0 check runs (no required checks configured; no green-CI claim).
- Squash-merged PR #8 with pinned `expectedHeadSha: 566cf5ed8fad89ae048618a98953211ed9888858`.
- Post-merge verification on `ImaterialC/Leave-it-to-Mimi`:
  - `main`: `8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` (10 files, `+1868 / -53`)
  - PR #8: `closed`, `merged: true`
  - Open PRs: `0`
- Verified evidence bound to PR head `566cf5ed`: 133 targeted pytest passed, Ruff passed, native Windows read-only MasterDB coverage (`validate-glossary` with pinned upstream `03b6abce` glossary SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`) passed with exit `0` under both UTF-8 and stripped `cp932` (ASCII-safe JSON), `378/378` graph-playable units, `61/61` applicable variants, `26/26` guilds, unchanged MasterDB SHA-256 (`5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`), zero SQLite sidecars, and absent workspace dir/DB. Full suite (`161 passed`) verified on parent `7f00e3b0`.
- Production activation, downstream v3 workpack/export execution, and SQLite schema migration remain held.

## Next Milestone: RT-03 (Extraction Graph, Override Applicability & Naming Candidate Reporting)

- Baseline: `ImaterialC/Leave-it-to-Mimi` `main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`.
- Approved Revision 2 scope (`Mimi/Handovers/2026-12-18_M-GCV3-01A_Verified_Local_Handover.md` at `eff4955e`):
  - Extraction graph & naming candidate reporting for `v3-safe-external-1` (lifting only the applicable extraction boundary while keeping M-GCV3-02 workpack/approval/export paths held).
  - Independent lexical resolution for `unit_profile` / `unit_background` fields; lexical evidence required for override applicability (unit ownership alone never justifies override substitution).
  - Preserve graph-based playability (`relations.collect_playable_evidence`) and existing `#`-free ASCII-folded unit stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`).
  - Report deterministic naming candidates, existing discrepancies, and shared-key exposure without auto-inserting `REVIEWED`/`APPROVED` translations, propagating across shared keys, adding new SQLite schema versions, or activating production voices.
- Routing decision: **Tier 4 (Smart Agent)** in **read-only `Plan` mode** first (strict Pre-Plan Minimalism: Goal + Pointers only) because RT-03 introduces core extraction/provenance/candidate-reporting integration boundaries across `relations.py`, `extractor.py`, `cli.py`, and existing SQLite metadata columns. Lead will audit and steer the Plan Artifact before authorizing implementation.
