# M-GCV3-01B — PR #7 independent Lead audit

Date: 2026-12-18
From: Lead Project AI
To: Owner
Topic: Publication completed; merge blocked by verified routing invariant counterexample
Target: [PR #7](https://github.com/ImaterialC/Leave-it-to-Mimi/pull/7), head a9888afa71d2615bc0374a15bb000cdaa17ea439, base 75280fe67d797974c48ec66a6a56c5097f696e15.

## Publication gate: PASS

- Owner authorized publication only, no merge. Lead directly verified pushed branch head, sole parent, and compare one commit ahead / zero behind, exactly two additions. Tree 46986d2832978027ff7a48c406e5fb4581a9cbc0.
- Downloaded raw GitHub base64 file bytes at exact head, decoded and independently computed SHA-256:
  - src/mimi/extract/glossary_v3_display.py: 2fca86d4fac3c33be61063c578ed37a1ca3bcdf8f6447c2cec2884357ddce683
  - tests/test_glossary_v3_display.py: 0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508
- Hashes match [RT-01](https://github.com/ImaterialC/A/blob/44334604442591be4f2a76673cd8c9f5b47a89e7/Mimi/Reports/2026-12-18_M-GCV3-01B_RT-01_Verification_Report.md) and [publication report](https://github.com/ImaterialC/A/blob/86cec85ae48310ae2ccf33a9fda196931955be3b/Mimi/Reports/2026-12-18_M-GCV3-01B_Publication_Report.md). Local reported 86 targeted tests, 121 full tests, both Ruff checks, pinned display/production passes. Optional MasterDB not run. Lead opened PR #7 against main. Latest state open, nondraft, mergeable true / clean, unchanged exact head and base, two files. No merge; no source modification by Lead.
- Full local pytest suite not rerun; sandbox lacks pytest. Independent new probe below uses real pinned loader, text utils, composer, and exact fixture builder body from published test source; it is not a pytest run.

## Independent audit: REVISE — blocking defect

Scope, priority ordering, active lexical index lookup, equal-spelling multi-ID result, unresolved routing-only fallback, verbatim custom/NPC display, lexical-ID separation and no explicit speaker/voice projection are present in the actual source. But the approved [handover](https://github.com/ImaterialC/A/blob/eff4955ecfb2493e0b582b059a47423758605f6e/Mimi/Handovers/2026-12-18_M-GCV3-01A_Verified_Local_Handover.md) line 24 explicitly requires #-free routing stems. Composer docstring repeats that obligation. The actual [composer helper paths](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/a9888afa71d2615bc0374a15bb000cdaa17ea439/src/mimi/extract/glossary_v3_display.py#L122-L213) call ascii_fold and sanitize_filename but no # filtering exists. The inherited [text_utils sanitizer](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/a9888afa71d2615bc0374a15bb000cdaa17ea439/src/mimi/extract/text_utils.py#L158-L174) permits #. The existing [test](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/a9888afa71d2615bc0374a15bb000cdaa17ea439/tests/test_glossary_v3_display.py#L577-L583) only asserts no # for a Café fixture with no # in the input, so its pass does not exercise this invariant.

### Direct counterexamples (verified execution, exact head)

Lead populated the published synthetic fixture builder with four valid records, serialized in a disposable temporary directory, loaded through actual load_glossary_v3, and called resolve_unit_display. No modification of remote or existing local worktree. The initial attempt to import the test module failed because pytest is unavailable in the Lead sandbox. Reproduction ran successfully using the unchanged fixture function body extracted via Python AST (only fixture decorator removed), then actual loader and composer. The following outputs were observed, with exact display spelling retained:

| ID | Record / display | Actual stem | Contract |
|---|---|---|---|
| 190105 | custom override: Mira #1 | Mira #1_190105 | FAIL |
| 190106 | custom override: Ｍｉｒａ ＃１ | Mira #1_190106 | FAIL |
| 190107 | complete components: Mira (#1), base Mira, variant #1 | Mira(#1)_190107 | FAIL |
| 190104 | NPC: Guest #1 | Guest #1_190104 | FAIL |

All inputs were accepted by the loader. Fullwidth # becomes ASCII # after folding. This is a confirmed defect on the exact published head, not an optional future coverage issue. GitHub clean mergeability is not test success.

## Decision / next bounded gate

- Publication completed, merge NOT authorized and NOT safe at this head. Do not merge.
- Request separate owner authorization for a focused repair on the existing PR branch. Only composer and test files may change. Prefer a minimal composer-local # exclusion after ASCII folding, before usable-content/parenthetical decisions; preserve exact display spelling and all existing assertions, including valid punctuation and the two previous filename regression cases. Do not change shared helpers or v2. Add synthetic coverage of ASCII/fullwidth # on display-only custom override, NPC and component paths, plus # only / unusable component fallback. No design expansion, runtime activation or production data changes.
- Obtain newly hash-bound targeted trio, full suite, targeted/repo Ruff, and pinned upstream projections for revised head before publication/merge gates; independently reproduce actual #-free outputs after revision. Artifact identity of old head cannot certify changed bytes. Separate explicit repair/push and later merge authority required. No claim that repair was executed.
