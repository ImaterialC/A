# GLOSS-01 G8A Local Verification Report

**Date:** 2026-12-18  **Verdict:** BLOCKED  **Repository:** `D:\Misora-Editor`  **Branch/head:** `main` @ `ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (dirty working tree)

## 1. Verdict and blocker

G8A is **BLOCKED**, not passed. The approved execution pack (including Plan §11) and the G7 implementation report/Remaining Tests checklist were not present in the checkout, reference folder, or chat attachment registry (`list_attachments` returned empty). Issue #49 and the pinned upstream contract/vectors are accessible, but they do not replace the approved pack’s numeric limits or G7’s targeted regression inventory. I did not create substitute expectations, tests, or CI pins.

No production implementation or test/CI source was changed during this verification. The required new suite and 37-suite CI registration were not created; the four existing exact-count assertions remain at 36.

## 2. Exact changed paths and preflight

**Changed by this G8A attempt:**

- `Reports/GLOSS-01_G8A_Verification_Report_2026-12-18.md` (this report only).

**Already dirty at preflight and preserved:**

- `core/script_codec.py`
- `misora.py`
- `ui/ai_prompt_panel.py`
- `ui/dialogs/options_modal.py`
- `PA-05a_Walkthrough.md`
- `core/glossary_plugin/__init__.py`
- `core/glossary_plugin/config.py`
- `core/glossary_plugin/context.py`
- `core/glossary_plugin/engine.py`
- `core/glossary_plugin/guardrails.py`
- `core/glossary_plugin/loader.py`
- `core/glossary_plugin/models.py`
- `core/glossary_plugin/prompt_builder.py`
- `core/glossary_plugin/session.py`
- `core/glossary_plugin/spans.py`
- `core/glossary_plugin/validation.py`
- `ui/dialogs/glossary_preview.py`

- HEAD matched the requested baseline exactly. No staged changes were present. `git diff --check` passed.
- `PA-05a_Walkthrough.md` remained untouched.
- Python was `3.12.10`; all 16 modified/plugin Python source files compiled in memory with `-B -W error::SyntaxWarning`.
- `__version__` was `1.4.15.38`. CI registered 36 suites. PA-04, PA-05b and MeCab count pins still assert 36 (including both MeCab checks).
- Final `.pyc` count after commands: 0.

## 3. Pinned conformance accounting

The pinned synthetic file reports 115 vector cases and 12 policy cases. It contains 7 additional safe/Misora-profile expectations among the vector cases, yielding 134 profile/case expectations (115 + 7 + 12). The vector file SHA-256 is `589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec`. None of these expectations was executed as an independent suite because the approved pack and G7 checklist are unavailable; every row is therefore **SKIPPED**, with actual result `NOT EXECUTED`. The expected column below is copied from the pinned synthetic manifest, not inferred from implementation behavior.

| Profile | Case ID | Pinned expected result | Actual result | Status |
|---|---|---|---|---|
| `v3-reference-1` | `tags` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901]]、[[G_M_1902]]、[[G_PL_1903]]、[[G_IT_1904]]、[[G_U_1905]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;},{&quot;token&quot;:&quot;[[G_M_1902]]&quot;,&quot;tag&quot;:&quot;M&quot;,&quot;token_id&quot;:1902,&quot;entity_id&quot;:1902,&quot;source_entry_id&quot;:1902,&quot;en&quot;:&quot;Ken&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ケン&quot;},{&quot;token&quot;:&quot;[[G_PL_1903]]&quot;,&quot;tag&quot;:&quot;PL&quot;,&quot;token_id&quot;:1903,&quot;entity_id&quot;:1903,&quot;source_entry_id&quot;:1903,&quot;en&quot;:&quot;A and I&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ア＆イ&quot;},{&quot;token&quot;:&quot;[[G_IT_1904]]&quot;,&quot;tag&quot;:&quot;IT&quot;,&quot;token_id&quot;:1904,&quot;entity_id&quot;:1904,&quot;source_entry_id&quot;:1904,&quot;en&quot;:&quot;Robo&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ロボ&quot;},{&quot;token&quot;:&quot;[[G_U_1905]]&quot;,&quot;tag&quot;:&quot;U&quot;,&quot;token_id&quot;:1905,&quot;entity_id&quot;:1905,&quot;source_entry_id&quot;:1905,&quot;en&quot;:&quot;Nazo&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ナゾ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `alias-collapse` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901]]、[[G_F_1907]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1906,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;美羅&quot;},{&quot;token&quot;:&quot;[[G_F_1907]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1907,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1907,&quot;en&quot;:&quot;Mi&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミー&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `alias-reorder` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901]]、[[G_F_1907]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1906,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;美羅&quot;},{&quot;token&quot;:&quot;[[G_F_1907]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1907,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1907,&quot;en&quot;:&quot;Mi&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミー&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-san-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:san]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:san]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;san&quot;,&quot;slot_en&quot;:&quot;-san&quot;,&quot;matched_jp&quot;:&quot;ミラさん&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-san-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-san&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-kun-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:kun]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:kun]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;kun&quot;,&quot;slot_en&quot;:&quot;-kun&quot;,&quot;matched_jp&quot;:&quot;ミラくん&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-kun-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-kun&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-chan-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:chan]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:chan]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;chan&quot;,&quot;slot_en&quot;:&quot;-chan&quot;,&quot;matched_jp&quot;:&quot;ミラちゃん&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-chan-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-chan&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-sama-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:sama]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:sama]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;sama&quot;,&quot;slot_en&quot;:&quot;-sama&quot;,&quot;matched_jp&quot;:&quot;ミラさま&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-sama-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-sama&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-sama-1` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:sama]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:sama]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;sama&quot;,&quot;slot_en&quot;:&quot;-sama&quot;,&quot;matched_jp&quot;:&quot;ミラ様&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-sama-1` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-sama&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-senpai-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:senpai]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:senpai]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;senpai&quot;,&quot;slot_en&quot;:&quot;-senpai&quot;,&quot;matched_jp&quot;:&quot;ミラせんぱい&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-senpai-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-senpai&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-senpai-1` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:senpai]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:senpai]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;senpai&quot;,&quot;slot_en&quot;:&quot;-senpai&quot;,&quot;matched_jp&quot;:&quot;ミラ先輩&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-senpai-1` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-senpai&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-sensei-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:sensei]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:sensei]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;sensei&quot;,&quot;slot_en&quot;:&quot;-sensei&quot;,&quot;matched_jp&quot;:&quot;ミラせんせい&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-sensei-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-sensei&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-sensei-1` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:sensei]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:sensei]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;sensei&quot;,&quot;slot_en&quot;:&quot;-sensei&quot;,&quot;matched_jp&quot;:&quot;ミラ先生&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-sensei-1` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-sensei&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-dono-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:dono]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:dono]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;dono&quot;,&quot;slot_en&quot;:&quot;-dono&quot;,&quot;matched_jp&quot;:&quot;ミラ殿&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-dono-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-dono&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-han-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:han]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:han]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;han&quot;,&quot;slot_en&quot;:&quot;-han&quot;,&quot;matched_jp&quot;:&quot;ミラはん&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-han-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-han&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-tan-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:tan]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:tan]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;tan&quot;,&quot;slot_en&quot;:&quot;-tan&quot;,&quot;matched_jp&quot;:&quot;ミラたん&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-tan-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-tan&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `slot-cchi-0` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901:cchi]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901:cchi]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:&quot;cchi&quot;,&quot;slot_en&quot;:&quot;-cchi&quot;,&quot;matched_jp&quot;:&quot;ミラっち&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `restore-slot-cchi-0` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-cchi&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `compound` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_2901]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_2901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:2901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:2901,&quot;en&quot;:&quot;Mira-dono-san&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ殿さん&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `gated-no-context` | <code>{&quot;masked_jp&quot;:&quot;リン&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `gated-active` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1908]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1908]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1908,&quot;entity_id&quot;:1908,&quot;source_entry_id&quot;:1908,&quot;en&quot;:&quot;Rin&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;リン&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `gated-wrong-context` | <code>{&quot;masked_jp&quot;:&quot;リン&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `katakana-left` | <code>{&quot;masked_jp&quot;:&quot;アミラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `katakana-right` | <code>{&quot;masked_jp&quot;:&quot;ミラコ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `elongation` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901]]ー！&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `elongated-honorific` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901]]さーん&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `lexeme` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1901]]さんざん&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `shadow-literal` | <code>{&quot;masked_jp&quot;:&quot;黒\\nミラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `no-cross-literal` | <code>{&quot;masked_jp&quot;:&quot;ミ\\nラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `shadow-lf` | <code>{&quot;masked_jp&quot;:&quot;黒\nミラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `no-cross-lf` | <code>{&quot;masked_jp&quot;:&quot;ミ\nラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `shadow-crlf` | <code>{&quot;masked_jp&quot;:&quot;黒\r\nミラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `no-cross-crlf` | <code>{&quot;masked_jp&quot;:&quot;ミ\r\nラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `shadow-cr` | <code>{&quot;masked_jp&quot;:&quot;黒\rミラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `no-cross-cr` | <code>{&quot;masked_jp&quot;:&quot;ミ\rラ&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `protected` | <code>{&quot;masked_jp&quot;:&quot;[FF0000][[G_F_1901]][-] {0} %s %d %3D&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `url` | <code>{&quot;masked_jp&quot;:&quot;[url=https://example.test/ミラ][[G_F_1901]][/url]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `ruby` | <code>{&quot;masked_jp&quot;:&quot;[rub:ミラ][[G_F_1901]][/rub]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `misora-gloss01-1` | `ruby` | <code>{&quot;masked_jp&quot;:&quot;[rub:ミラ]ミラ[/rub]&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `ruby-empty` | <code>{&quot;masked_jp&quot;:&quot;[rub:][[G_F_1901]][/rub]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `misora-gloss01-1` | `ruby-empty` | <code>{&quot;masked_jp&quot;:&quot;[rub:]ミラ[/rub]&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `ruby-multiline` | <code>{&quot;masked_jp&quot;:&quot;[rub:ミラ]\n[[G_F_1901]][/rub]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1901]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1901,&quot;entity_id&quot;:1901,&quot;source_entry_id&quot;:1901,&quot;en&quot;:&quot;Mira&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;ミラ&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `misora-gloss01-1` | `ruby-multiline` | <code>{&quot;masked_jp&quot;:&quot;[rub:ミラ]\nミラ[/rub]&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `regex-line` | <code>{&quot;masked_jp&quot;:&quot;(ミラ)[ミラ]&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `stutter` | <code>{&quot;masked_jp&quot;:&quot;ミ、ミラ！&quot;,&quot;ledger&quot;:[],&quot;stutter_skips&quot;:[[&quot;ミ、ミラ！&quot;,&quot;ミラ&quot;]],&quot;active_unmasked_ids&quot;:[&quot;1901&quot;]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `prompt-only` | <code>{&quot;masked_jp&quot;:&quot;魔法&quot;,&quot;ledger&quot;:[],&quot;active_unmasked_ids&quot;:[&quot;4901&quot;]}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `sentinel` | <code>{&quot;error&quot;:&quot;ValueError&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `reorder` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Ken Mira&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `repeat` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `repeat-ui` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `structured-drop` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `unknown-speaker` | <code>{&quot;status&quot;:&quot;soft_flag&quot;,&quot;restored_en&quot;:&quot;She left.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `default-style` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;The door closed.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `default-style` | <code>{&quot;status&quot;:&quot;soft_flag&quot;,&quot;restored_en&quot;:&quot;The door closed.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `first-person` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;I left.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `third-person` | <code>{&quot;status&quot;:&quot;soft_flag&quot;,&quot;restored_en&quot;:&quot;I left.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `mixed-pronoun` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;He said I left.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `mixed-no-pronoun` | <code>{&quot;status&quot;:&quot;soft_flag&quot;,&quot;restored_en&quot;:&quot;Leaving now.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `member` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;The weather is nice.&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `duplicate` | <code>{&quot;status&quot;:&quot;soft_flag&quot;,&quot;restored_en&quot;:&quot;Mira Mira&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `unknown` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `mutated-tag` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `mutated-slot` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `lowercase` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `bare` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `unclosed` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `wrapped` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `bracket-adjacency` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;[Mira]&quot;}</code> | NOT EXECUTED | SKIPPED |
| `misora-gloss01-1` | `bracket-adjacency` | <code>{&quot;review_required&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `dedup` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-chan; another Mira-chan&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `layered` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira-chan-senpai&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `preserve-wrap` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira\\nhome&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-clean` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mira Milla&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-reduced` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-error` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null,&quot;avoid_warning_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-warning` | <code>{&quot;status&quot;:&quot;soft_flag&quot;,&quot;restored_en&quot;:&quot;Mage&quot;,&quot;avoid_warning_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-advisory` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mage&quot;,&quot;avoid_warning_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-none` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mage&quot;,&quot;avoid_warning_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-escape` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;axb&quot;,&quot;avoid_warning_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-literal` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;a.b&quot;,&quot;avoid_warning_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-boundaries` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;xMage &#x27;Mage ’Mage&quot;,&quot;avoid_warning_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-right-apostrophe` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Mage&#x27;s&quot;,&quot;avoid_warning_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `avoid-case-sensitive` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;Magic&quot;,&quot;avoid_warning_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-normal` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-joined` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-tab` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-nbsp` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-unicode-left` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;éTL Note:&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-underscore` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;_TL Note:&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-wide-colon` | <code>{&quot;status&quot;:&quot;pass&quot;,&quot;restored_en&quot;:&quot;TL Note：&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-wrap` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `tl-note-cr` | <code>{&quot;status&quot;:&quot;hard_reject&quot;,&quot;restored_en&quot;:null}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-token` | <code>{&quot;xu003_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-prefix` | <code>{&quot;xu003_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-unknown` | <code>{&quot;xu003_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-unicode-digit` | <code>{&quot;xu003_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-left` | <code>{&quot;xu003_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-short` | <code>{&quot;xu003_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-unicode-boundary` | <code>{&quot;xu003_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-kelvin` | <code>{&quot;xu003_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-literal-wrap` | <code>{&quot;xu003_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-comment` | <code>{&quot;xu003_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-lhs` | <code>{&quot;xu003_count&quot;:0}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `xu003-escaped-equals` | <code>{&quot;xu003_count&quot;:1}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `unit-override` | <code>{&quot;display_en&quot;:&quot;Mira (Guest)&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `npc-display` | <code>{&quot;display_en&quot;:&quot;Guest&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `variant-display` | <code>{&quot;display_en&quot;:&quot;Mira (Summer)&quot;}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `gated-tie` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1908]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1908]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1908,&quot;entity_id&quot;:1908,&quot;source_entry_id&quot;:1908,&quot;en&quot;:&quot;Rin&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;リン&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `gated-tie` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-reference-1` | `gated-tie-reversed` | <code>{&quot;masked_jp&quot;:&quot;[[G_F_1911]]&quot;,&quot;ledger&quot;:[{&quot;token&quot;:&quot;[[G_F_1911]]&quot;,&quot;tag&quot;:&quot;F&quot;,&quot;token_id&quot;:1911,&quot;entity_id&quot;:1911,&quot;source_entry_id&quot;:1911,&quot;en&quot;:&quot;Rin&quot;,&quot;slot&quot;:null,&quot;slot_en&quot;:null,&quot;matched_jp&quot;:&quot;リン&quot;}]}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `gated-tie-reversed` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `occurrence-abstain` | <code>{&quot;masked_jp&quot;:&quot;リン、[[G_M_1902]]&quot;,&quot;no_identity_hint_for&quot;:1908}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `display-is-not-identity` | <code>{&quot;speaker_entity_id&quot;:null,&quot;voice_allowed&quot;:false}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `unknown-rule` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `changed-rule` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `missing-rule` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `duplicate-rule` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `changed-meta` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `duplicate-key` | <code>{&quot;load_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `snapshot-drift` | <code>{&quot;original_status&quot;:&quot;soft_flag&quot;,&quot;or_session_invalidated&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `v3-safe-external-1` | `token-free-session-mismatch` | <code>{&quot;session_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |
| `misora-gloss01-1` | `bracket-skip` | <code>{&quot;masked_jp&quot;:&quot;[ミラ]&quot;,&quot;ledger&quot;:[]}</code> | NOT EXECUTED | SKIPPED |
| `lifecycle-policy` | `replacement-cycle` | <code>{&quot;validation_reject&quot;:true}</code> | NOT EXECUTED | SKIPPED |

**Accounting:** 134 total; PASS 0, FAIL 0, SUPERSEDED 0, SKIPPED 134, UNSUPPORTED 0. This is an explicit skipped accounting, not conformance evidence. Case-by-case execution and actual results remain outstanding.

## 4. Regression execution

Environment for commands below: Windows, PowerShell host, Python 3.12.10, `-B -W error::SyntaxWarning`.

| Command/check | Result |
|---|---|
| `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_script_codec tests.test_pa04_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract` | PASS: 104 tests, 1 skipped, 0 failures/errors; 5.934 s. |
| Focused governance/count-pin and mixin invocations | PASS: 3 named pin tests and all 15 MOD-08/10/12 tests passed. The first combined command returned 2 unittest loader errors from incorrect class names (documented in the next row); it was corrected and the three pin tests then passed. |
| Full registered 36-suite CI unittest command from `.github/workflows/ci-headless.yml` | INCOMPLETE: process stopped after 10 completed tests (1 failed); the 11th had begun and was interrupted after no output for over 90 seconds. No aggregate suite result. |
| Isolated failing test: `tests.test_bugfix_w1b_replace_undo_save_kernel.TestBugfixW1BReplaceUndoSaveKernel.test_02_replace_all_open_v2_script_reparses_doc_and_preserves_dirty_on_parse_failure` | FAIL: 1 test. Traceback: `tests/test_bugfix_w1b_replace_undo_save_kernel.py:193`, `AssertionError: <StoryDocument object ...> is not <StoryDocument object ...>` at `self.assertIs(app.current_doc, entry["doc"])`. |
| Initial governance invocation using two incorrect unittest class names | Invocation error: 18 tests discovered, 16 passed, 2 loader errors (`AttributeError` for nonexistent `TestPA04HeadlessContract` and `TestMecabRubyHeadlessContract`). Correct class names were then used in the passing 3-test command above. |
| In-memory compile of modified/plugin Python files; `git diff --check`; post-run `.pyc` scan | PASS: 16 files compile; diff check clean; 0 `.pyc`. |

The isolated failure is in the existing Replace All regression at `misora.py`’s disk-reload/active-document path and the unchanged test assertion at line 193. The test harness initializes `current_file_path=None`; `active_k` is consequently `None` at `misora.py:10631`, so `is_active` is false in `_sync_open_text_after_disk_restore` and `app.current_doc` is not rebound at `misora.py:11401`. The GLOSS diff adds lifetime invalidation but does not change the `active_k` predicate or the `current_doc` assignment. Treat this as a reproducible failure in the current dirty tree, likely a pre-existing/test-fixture issue pending a clean-baseline rerun, not as a confirmed GLOSS defect. Bounded next step: rerun the isolated test at clean baseline and inspect the harness’s active-file setup before changing either test or shared reload behavior.

## 5. Native QA and benchmark evidence

- **Pinned production catalogue compatibility smoke — PASS:** fetched pinned `glossary.json` bytes into process memory only; strict loader and semantic validator accepted it. 150,543 bytes; 348 entries; 27 voice records; SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`. No glossary file was written or modified.
- A separate local PriconneRe-TL checkout was observed at `4c47d723c25014b7df3ca2fbd90df7679500b4c2`, not the pinned upstream revision, and was dirty; it was not used for compatibility results.
- **UNVERIFIED:** realistic chapter workload timing/memory against approved limits (limits are in missing Plan); Windows native clipboard Unicode round trips; Light/Dark layout at native 100% and 125% DPI; document switch/reload/close/config invalidation/teardown; complete UI/runtime lifecycle. No GUI workflow was claimed as passed.

## 6. Failure-injection hook audit

`MisoraApp._glossary_test_hook` is initialized to `None`. Production paths call it only after `callable(hook)` checks, at the explicit test points `after_clipboard_set`, `after_target_mutate`, `before_journal_record`, and `after_journal_record`. Normal runs with the default value skip these callbacks; no test hook is enabled by startup or configuration. This audit was source inspection only; failure-injection behavior remains unverified until the missing G7 targeted tests are available.

## 7. Remaining checks and routing

1. Supply the approved execution pack and G7 report/Remaining Tests checklist in this chat or the workspace. Their absence blocks faithful Plan §11 categorization, resource-limit benchmarking, and the G7 regression selection.
2. Create the single `tests/test_glossary_v3_headless_contract.py`, independently execute all applicable expectations with pinned synthetic results, add the suite to CI, and update the four exact-count assertions to 37. Then run the new suite, all 37 suites, and the G7 regression set.
3. Run the remaining Windows native clipboard, DPI/theme, document-lifecycle and teardown checks with disposable documents and temporary configuration; record all unverified checks explicitly.
4. Route the isolated Replace All test issue through clean-baseline reproduction before treating it as a current implementation defect.

## 8. Final repository state and rollback

- Branch/head: `main` @ `ef5d709f58e1c1b2cdff9a0296ccb3707942077b`; working tree remains dirty with the paths listed above plus this report.
- No commit, push, PR, merge, release, or symbol-index regeneration was performed.
- `.pyc` count: 0.
- Rollback for this verification artifact only: remove `Reports/GLOSS-01_G8A_Verification_Report_2026-12-18.md`. All pre-existing implementation edits and `PA-05a_Walkthrough.md` were preserved.

## Sources

- [Misora Issue #49 consumer design lock](https://github.com/ImaterialC/Misora-Editor/issues/49)
- [Pinned upstream contract](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/CONTRACT.md)
- [Pinned synthetic conformance vectors](https://github.com/ImaterialC/PriconneRe-TL/blob/03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json)
- [Universal Agent reference](https://github.com/ImaterialC/A)
