# M-GCV3-01B — authorized publication brief (no merge)

Date: 2026-12-18
From: Lead Project AI
To: Owner / Chores Agent
Evidence: [RT-01 verification report](https://github.com/ImaterialC/A/blob/44334604442591be4f2a76673cd8c9f5b47a89e7/Mimi/Reports/2026-12-18_M-GCV3-01B_RT-01_Verification_Report.md)

Owner authorization: GO M-GCV3-01B PUBLISH — commit and push only the two verified files to the dedicated feature branch and open a PR against main. No merge.

Lead directly rechecked remote main 75280fe67d797974c48ec66a6a56c5097f696e15, no open PRs, and no remote feat/m-gcv3-01b-display-composer. Local source is inaccessible in Lead's workspace. RT-01 report on exact artifacts: 86 targeted / 121 full tests passed, both Ruff checks passed, pinned display projections and production hash/projections passed, hashes unchanged. Optional MasterDB probe not run; not a publication gate. Independent Lead source audit awaits published bytes.

## Local execution (Chores; no new tests or coding)

1. In D:\Leave-it-to-Mimi verify branch feat/m-gcv3-01b-display-composer, origin https://github.com/ImaterialC/Leave-it-to-Mimi.git, HEAD and live remote main 75280fe67d797974c48ec66a6a56c5097f696e15, no remote feature branch, and exactly these two untracked files (no other changes or staged paths):
   - src/mimi/extract/glossary_v3_display.py SHA-256 2fca86d4fac3c33be61063c578ed37a1ca3bcdf8f6447c2cec2884357ddce683
   - tests/test_glossary_v3_display.py SHA-256 0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508
   Use binary SHA-256, including after staging. Stop on any mismatch. Preserve local edits; no reset, clean, stash, rebase, or force.
2. Stage only the exact two paths by explicit names. Verify cached name-status consists exactly of these two additions and git diff --cached --check passes. Verify raw staged Git blob bytes (binary-safe git cat-file blob :path or equivalent, never through PowerShell text conversion) match both verified SHA-256 values. If line-ending/filter normalization changes bytes, stop and report before committing; do not silently normalize or edit source/tests.
3. Commit once with message "Add isolated glossary v3 display composer". Verify commit parent equals baseline; commit contains exactly those two additions; binary committed blob SHA-256 matches both verified files; working tree is clean. Recheck live remote main unchanged and remote feature branch absent. Push only the feature branch (git push -u origin feat/m-gcv3-01b-display-composer); never force push. Verify live remote branch SHA equals local commit and main is unchanged. If a check fails or auth blocks, stop and report.
4. Publish concise report in ImaterialC/A Mimi/Reports/ with exact commit, parent, remote branch, file hashes, diff check, status, and actual push result. Return pinned report and branch URL. Do not open PR locally; Lead owns the authorized GitHub PR operation after pushed branch is visible. No merge, runtime activation, other source edits, or repeat tests: the tested bytes are the publication gate.

Lead will verify remote compare and actual blob SHA-256, open PR against main on the authorized branch, and independently audit it. Stop at the merge gate. Owner's PUBLISH authority does not authorize merge.
