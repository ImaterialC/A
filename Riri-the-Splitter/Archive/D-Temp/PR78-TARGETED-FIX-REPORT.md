# PR78 — Targeted repair report (Worker B)

**Disposition:** R1–R3 implemented in a verified local patch; publication blocked pending explicit Project Owner write approval.

## 1. Identity and scope

| Field | Value |
|---|---|
| Repository | `ImaterialC/PriconneRe-TL` |
| Assigned master checkpoint (context only; not re-audited) | `9cfbb58886d76bad4371db5791b44ee0f202b1ba` |
| Original PR | [#78](https://github.com/ImaterialC/PriconneRe-TL/pull/78) |
| Original branch | `docs/audit-01-character-names-e` |
| Original HEAD (confirmed via PR metadata) | `256bbf2e17eb08eb5316a0cbdce3870a1bc8cfb7` |
| PR state at inspection | Open; base `master` |
| Assigned repair branch | `docs/policy-audit-integration-repair` |
| Target file | `docs/audits/AUDIT_01_CHARACTER_NAMES_E.md` |
| Original Git blob SHA-1 | `2f6020866da9f017ea8efc8776b1336748ea430f` |
| Final patched Git blob SHA-1 | `b2e1e4a66a600940097b08c46f157836ee24c5f8` |
| Final commit SHA | Not created; original remote HEAD unchanged by this worker |
| Draft repair PR | Not created; no URL |
| Intended draft PR base | `docs/audit-01-character-names-e` (not `master`) |

## 2. Repair results

- **R1 PASS:** Exact requested historical policy-basis line substituted at original line 6. Correct PR-to-branch associations restored.
- **R2 PASS:** Historical-status blockquote inserted immediately under §9 before item 1 (original line 189). All eight approved spellings, Ballot F pinned HEAD, and the real-world naming rule are included. Explicitly preserves 45 historical pending records, individual verification of 20 policy-derived examples, and the nine Liza Veda cross-references as non-additional spans. Historical questions and counts remain verbatim. The blockquote format and wording are the worker's implementation choice; policy content comes from the assignment.
- **R3 PASS:** Exact requested replacement of original §9 item 4 (original line 192). Preserves baseline exit 2, 1,828/1,829 Text files, byte 4748, later-revision pin requirement, original evidence and no current-master assertion.

## 3. Changed-file and byte verification

The GitHub connector returned PR metadata matching the exact original HEAD, and the target file was fetched by that immutable commit with base64 encoding. Decoded source bytes were hashed as a Git blob (`blob <byte length>\0` followed by bytes); computed SHA-1 matched the GitHub-reported SHA above. Strict UTF-8 decode/re-encode was byte-identical; original LF endings and final newline were preserved. SHA-1 implementation also passed the standard `abc` known-answer test.

Each of the three original edit anchors occurred exactly once. In-memory application of the three edits generated the final bytes. Applying the generated unified hunks forward reproduced the final content, and applying them in reverse reproduced the original content. Independently reversing the three substitutions/insertion restored the exact original source. Therefore all unrelated bytes, including ledger hash strings, historical counts, and untouched policy decisions, were preserved. The external ledgers themselves were not accessed or recomputed.

| Check | Result |
|---|---|
| Original source size | 20,572 bytes / 200 lines |
| Patched source size | 21,719 bytes / 202 lines |
| Changed paths in patch | 1 |
| Unified diff hunks | 2 (three logical edits) |
| Insertions / deletions | 4 / 2 |
| Local `git apply --stat` and `--numstat` | PASS; one target path, +4/-2 |
| Full source patch forward/reverse verification | PASS (in-memory hunk application on connector-returned exact bytes) |
| Local full Git checkout / `git apply --check` | Not performed; sandbox DNS could not resolve github.com |
| Patch SHA-256 | `fc5aafa01b843b45d9dfd50c6e75edbe6ab7436f5bb0111d7bd70f75bee4620b` |

The local patch deliberately omits a file-mode assertion because the connector file response did not report it. It does not change the file mode. No corpus scan, translation edit, workflow change, disposition re-investigation, original-branch change, merge or remote write was performed. Changed-file verification concerns the generated patch, not a remote commit.

## 4. Exact unified diff

The separate `PR78-TARGETED-FIX.patch` contains the following exact diff.

```diff
diff --git a/docs/audits/AUDIT_01_CHARACTER_NAMES_E.md b/docs/audits/AUDIT_01_CHARACTER_NAMES_E.md
index 2f6020866da9f017ea8efc8776b1336748ea430f..b2e1e4a66a600940097b08c46f157836ee24c5f8
--- a/docs/audits/AUDIT_01_CHARACTER_NAMES_E.md
+++ b/docs/audits/AUDIT_01_CHARACTER_NAMES_E.md
@@ -3,7 +3,7 @@
 Status: **READ-ONLY REVIEW & CORRECTION PREPARATION COMPLETE — CORRECTION APPROVAL GATE**.
 Date: 2026-12-14.
 Baseline `master`: `ecc69062ca9e1431f699cbdc4b51326fe12a5153`.
-Policy basis: PR #70 (`7045284068da7aa8f29987cdcafa8eddab2b7904`), PR #68 (`docs/glossary-ballot-a`), PR #69 (`docs/glossary-kishi-audit`), PR #71 (`docs/glossary-ballot-b`), PR #72 (`docs/glossary-ballot-c`), PR #73 (`docs/glossary-ballot-e`).
+Policy basis at the time of this audit: PR #70 (`7045284068da7aa8f29987cdcafa8eddab2b7904`), PR #71 (`docs/glossary-ballot-a`), PR #72 (`docs/glossary-ballot-b`), PR #68 (`docs/glossary-ballot-c`), PR #69 (`docs/glossary-kishi-audit`), PR #73 (`docs/glossary-ballot-e`).
 Prior audit checkpoints: PR #74 (`01-A`), PR #75 (`01-B`), PR #76 (`01-C` scanner), PR #77 (`01-D`, updated at `958e2d1a349a058d6927daef045e610be387c278`).
 
 > **Scope & stop-gate notice:** Zero active translations, Japanese source keys, textures, aliases, workflows, or `master` files were modified. Detailed reviewed ledgers and batch manifests are preserved externally under `C:\[Gacha]\priconne-audit-01e-report\`.
@@ -186,10 +186,12 @@
 
 ## 9. Unresolved policy questions & remaining blockers
 
+> **Historical status:** Approved Volume I Ballot F (PR #79, HEAD `4af262f4eebd67aee14e2514442676e01814815d`) subsequently establishes `莉々 = Riri`, `斜 = Nana`, `角野斜 = Nana Kadono`, `ネフィ = Nephi`, `ビカラ = Vikala`, `シェフィ = Sheffy`, `遠見空花 = Kuuka Tomi`, `リーザ・ヴェーダ = Liza Veda`, and the real-world naming rule. The `45` historical `POLICY_PENDING` records and the original questions and counts below remain unchanged. Later spelling authority does not authorize individual replacements. The `20` policy-derived name examples still require individual verification. The nine Liza Veda cross-references are not nine additional replacement spans.
+
 1. **Real-world kanji and surname order (`POLICY_PENDING`, `34` items):** Confirm `20` `5_NamesStory.txt` given-name-first/macron candidates, whether `莉々` (`2`) → `Riri`, and whether real-world `斜` / `角野斜` (`12`) stays `Nana`/`Kadono Nana` or becomes `Naana`.
 2. **Short/external-to-Vol-I spellings (`POLICY_PENDING`, `11` items):** Confirm standalone `ネフィ` → `Nephi` (`4` occurrences across `3` lines) and authorize Volume II/collab typo fixes for `Vikara` → `Vikala` (`6`) and `Shefy` → `Sheffy` (`1`).
 3. **Near-duplicate file policy:** Confirm whether `Story/Seasonal/202608 5th Raid/EndVisionBossesOpening (1).txt` should be patched in lockstep with `EndVisionBossesOpening.txt` or separately deprecated.
-4. **Encoding hygiene blocker:** Repair `98_GnPEvent.txt` byte `4748` before re-running the PR #76 scanner for a `1,829 / 1,829` (`100%`) exit-`0` baseline verification.
+4. **Historical encoding hygiene blocker:** At baseline `ecc69062ca9e1431f699cbdc4b51326fe12a5153`, `98_GnPEvent.txt` failed strict UTF-8 decoding at byte `4748`. That immutable historical result remains exit `2` and 1,828/1,829 Text files scanned. Any separately authorized repair and subsequent verification must target an explicitly pinned later commit (`--ref <verified-later-commit>`), report that revision's actual manifest and exit status, and retain the original Audit 01-D/01-E evidence unchanged. This checkpoint does not assert whether the encoding issue is present on current master.
 5. **Authorization gate:** Maintainer and Independent Reviewer sign-off required before executing any correction PR.
 
 ---
```

## 5. Remaining blockers and handoff

1. Explicit Project Owner approval is required before repository writes. No remote branch, commit or PR was created or modified. The repair branch's availability has not been established.
2. Direct Git access in this sandbox failed with `Could not resolve host: github.com`. Source verification and patch application were completed using exact connector-returned bytes instead of a full checkout; local Git was used to parse and report the patch statistics only.
3. Once approved, verify original PR HEAD and repair branch availability again, create/use only the assigned repair branch from the pinned original HEAD without overwriting other work, apply the patch, confirm the resulting blob SHA and one-file diff, and commit/push. Open a **draft** PR against `docs/audit-01-character-names-e`, not `master`. Record actual commit SHA and PR URL.
4. The historic pending records, individual replacement authorization/verification, near-duplicate file decision, and encoding hygiene verification remain outside this worker's scope. No current-master readiness assertion is made. Ballot F authority is recorded as directed by the assignment, without repeating the previously completed policy investigation.

**Completion:** local repair package complete; remote integration remains gated. No final commit SHA or repair PR URL is claimed.
