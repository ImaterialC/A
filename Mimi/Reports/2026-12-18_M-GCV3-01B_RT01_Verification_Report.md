# M-GCV3-01B — RT-01 Verification Report

Date: 2026-12-18  
Scope: Independent verification of the local display composer under the pinned [RT-01 verification brief](https://github.com/ImaterialC/A/blob/7c7bd27a8c699a1bdbd205c705f9bc60e2fb83dd/Mimi/Comms/2026-12-18_M-GCV3-01B_RT01_Verification_Brief.md)

## Preflight

**PASS.** In `D:\Leave-it-to-Mimi`:

- HEAD: `75280fe67d797974c48ec66a6a56c5097f696e15` (expected base)
- Branch: `feat/m-gcv3-01b-display-composer`
- Origin: `https://github.com/ImaterialC/Leave-it-to-Mimi.git`
- `origin/main`: `75280fe67d797974c48ec66a6a56c5097f696e15`
- Status: exactly the two expected untracked files; no tracked or staged changes.
- Exact SHA-256:
  - `src/mimi/extract/glossary_v3_display.py`: `fe84fb5ed6b62392e0b1e536d1e6d17352b293807a3e0e33473e07ead71889ad`
  - `tests/test_glossary_v3_display.py`: `0a42a63c352462b814176d8073b90ce79332adf2e7c4c29702a9270f2f6a7508`

## Targeted Tests

**FAIL — stopped at the first failing command as required by the brief.**

Command:

```powershell
py -3.12 -m pytest -q tests/test_glossary_v3_display.py tests/test_glossary_v3_loader.py tests/test_glossary_v2.py
```

Exit code: `1`. Result: `2 failed, 84 passed in 1.61s`.

- `test_custom_override_without_optional_fields_and_routing_fallbacks`: expected `Unit_190107`, got `____190107` for an override with no ASCII-foldable filename characters.
- `test_ascii_filename_folding_and_sanitization`: expected `Mira_190109`, got `Mira(___)_190109` after ASCII folding left replacement characters inside parentheses.

No source or test repairs were made.

## Checks Not Run

Stopped after the targeted failure, per the RT-01 instruction to stop on an unexpected failure. Therefore these checks are **UNVERIFIED**:

- Full regression: `py -3.12 -m pytest -q`
- Targeted Ruff: `py -3.12 -m ruff check src/mimi/extract/glossary_v3_display.py tests/test_glossary_v3_display.py`
- Repository Ruff: `py -3.12 -m ruff check src tests`
- RT-01 pinned upstream display projections, pinned production glossary SHA-256/load, and optional read-only MasterDB probes.

## Postflight

**PASS.** HEAD remained `75280fe67d797974c48ec66a6a56c5097f696e15`; status remained the same two untracked files with no staged or tracked changes. Both file SHA-256 values matched preflight exactly. No upstream repository or data was modified.

## Result

RT-01 is **BLOCKED / NOT ACCEPTED** because the targeted tests exposed two filename-routing failures. Full regression, Ruff, and pinned upstream projections remain unverified. The report records observed results only; no implementation changes or publication of source/tests occurred.
