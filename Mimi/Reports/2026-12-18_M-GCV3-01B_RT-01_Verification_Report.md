# M-GCV3-01B RT-01 Verification Report

Date: 2026-12-18
Reference: [Revised filename-routing repair report](https://github.com/ImaterialC/A/blob/c754f9cedd4dc2b983c4dd4b41a4cf92e6f1f7ae/Mimi/Reports/2026-12-18_M-GCV3-01B_Filename_Routing_Repair_Report.md)

## Bound Artifacts and Preflight

Verified in `D:\Leave-it-to-Mimi` before testing:

- Origin: `https://github.com/ImaterialC/Leave-it-to-Mimi.git`
- Branch: `feat/m-gcv3-01b-display-composer`
- HEAD and `origin/main`: `75280fe67d797974c48ec66a6a56c5097f696e15`
- Status: exactly the two expected untracked artifacts; no tracked or staged changes.
- Composer SHA-256: `2fca86d4fac3c33be61063c578ed37a1ca3bcdf8f6447c2cec2884357ddce683`
- Test SHA-256 (unchanged): `0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508`

## Ordered Checklist Results

All commands ran in order and passed:

1. `py -3.12 -m pytest -q tests/test_glossary_v3_display.py tests/test_glossary_v3_loader.py tests/test_glossary_v2.py` — exit 0; **86 passed**.
2. `py -3.12 -m pytest -q` — exit 0; **121 passed**.
3. `py -3.12 -m ruff check src/mimi/extract/glossary_v3_display.py tests/test_glossary_v3_display.py` — exit 0; all checks passed.
4. `py -3.12 -m ruff check src tests` — exit 0; all checks passed.
5. Pinned upstream projections and production glossary checks — **PASS**, details below.

The two previously failing cases were covered in the targeted trio:

- `test_custom_override_without_optional_fields_and_routing_fallbacks`: `display_en="？？？"` remains exact; routes to `Unit_190107` with `unit_id_fallback`.
- `test_ascii_filename_folding_and_sanitization`: `display_en="Mira (？？？)"` remains exact; routes to `Mira_190109` without an empty parenthetical or replacement underscores; the valid punctuation case remains `Mira_ Star _ Cafe__190108`.

## Pinned Display Projections

Used binary-safe `git show` bytes from local `C:\[Gacha]\PriconneRe-TL` commit `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`. Loaded the exact `fixtures.base` through the local v3 loader, then called the 01B composer. Temporary fixture files were disposed automatically; no upstream files were changed.

- `unit-override` 190102: `Mira (Guest)`; `Mira(Guest)_190102`; source `unit_override`.
- `npc-display` 190103: `Guest`; `Guest_190103`; source `non_playable_unit`.
- `variant-display` `ミラ（夏）`, lexical-only: `Mira (Summer)`; source `character_variant`, no unit stem.
- Ref-only override 190101: `Mira (Summer)`; `Mira(Summer)_190101`.
- NPC suffix suppression on `ミラ（夏）`, ID 190103: `Guest`; `Guest_190103`, with no variant suffix.
- Lexical-only `ミラ`: `Mira`, source `character`; no ID-specific override was consulted.
- Repaired components probe: exact display `Mira (？？？)` with usable base `Mira` and unusable variant `？？？` remained verbatim; stem `Mira_190199`; strategy `components`.

The pinned production `docs/glossary/glossary.json` SHA-256 was `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`; the loader snapshot hash matched. Targeted projections:

| Unit ID | Display | Routing stem |
| --- | --- | --- |
| 103601 | Kyouka | `Kyouka_103601` |
| 111101 | Kyouka (Halloween) | `Kyouka(Halloween)_111101` |
| 125101 | Tamaki (Café) | `Tamaki(Cafe)_125101` |
| 139301 | Maho (GuP) | `Maho(GuP)_139301` |
| 112501 | Rin (Deremas) | `Rin(Deremas)_112501` |
| 427101 | Skull Father | `Skull Father_427101` |

These results are targeted display projections, not full manifest certification or runtime integration. The optional read-only MasterDB probe was not run.

## Probe Encoding Note

The first disposable probe invocation encountered the Windows CP932 console's inability to print a display character, and its inline fullwidth question marks were altered by shell encoding. It did not modify project files. The probe was rerun with UTF-8 stdout and explicit Unicode code-point escapes; all projections and exact-spelling assertions above passed.

## Postflight

- HEAD unchanged: `75280fe67d797974c48ec66a6a56c5097f696e15`.
- Status unchanged: exactly the two expected untracked artifacts; no tracked or staged changes.
- Composer SHA-256 unchanged: `2fca86d4fac3c33be61063c578ed37a1ca3bcdf8f6447c2cec2884357ddce683`.
- Test SHA-256 unchanged: `0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508`.
- No source or test files were edited; no source-project commit, push, PR, or merge was performed.
