# Track A MasterDB handoff · 2026-12-27

Pushed `feat/track-a-masterdb` at [`48ac822a379d58bfd2ecfcd96da90790b650f958`](https://github.com/ImaterialC/Eris/commit/48ac822a379d58bfd2ecfcd96da90790b650f958) from `98eeddefe2bc4de9022504d8267b488aedfb2a1a`. The source worktree is clean. Eris `main`, `Archive/`, `Apk/`, `compiler/data/master_queries.json` and `runtime/src/il2cpp/master_tables.inl` are unchanged. No SQLite databases, raw probes or temporary files were committed.

## Changes

The compiler uses 376 catalog entries to match rotated tables, suppress conflicting cells and emit validated aliases. The CLI supports `refresh-master-anchors` and `--extra-master-anchors`. The runtime identifies a single SELECT source and clears stale query state. The [previous fixture limitation](2026-12-26_Track-A-Verification.md) is resolved. Three pairs use valid hex keys and equal column sets within each pair, so each has two independent controls. A separate extractor test changes just one sibling and checks both aliases and surviving logical cells.

<details>
<summary>18 changed files</summary>

```text
compiler/README.md
compiler/data/master_anchors.json
compiler/eris_compiler/builders/master.py
compiler/eris_compiler/cli.py
compiler/eris_compiler/config.py
compiler/eris_compiler/contract_fixture.py
compiler/eris_compiler/extractors.py
compiler/eris_compiler/master_deobfuscator.py
compiler/eris_compiler/packager.py
compiler/eris_compiler/validator.py
compiler/tests/test_master_db_extractor.py
compiler/tests/test_packager_and_validate.py
docs/specs/translation-pack-format.md
runtime/src/core/text_utils.cpp
runtime/src/core/text_utils.h
runtime/src/hooks/db_hook.cpp
runtime/tests/test_translation_store.cpp
runtime/tests/test_utf_and_text.cpp
```

</details>

## Test focus and results

Local Windows checks passed on Python 3.12.10. C++ ran on GitHub Actions only.

- `pytest compiler/tests -v` passed 22/22, including decoy and tie withholding, projected non-PK keys, refresh reproducibility and invalid overlays with valid checksums.
- `python -m eris_compiler.contract_fixture --out %TEMP%\eris-track-a-contract --schema docs/specs/eris-pack.schema.json` passed with six aliases, four logical tables and 25 cells.
- `git diff --check` and `git diff --cached --check` passed.

GitHub Actions verified the same source SHA.

| Workflow | Evidence |
| --- | --- |
| [Pack CI](https://github.com/ImaterialC/Eris/actions/runs/52092948711/job/161075771426) | 22 tests, schema validation and the C++ store against direct unpack passed. |
| Runtime CI | [ASan/UBSan](https://github.com/ImaterialC/Eris/actions/runs/52092948778/job/161075771879) passed 3/3. NDK r27c builds and 16 KB ELF checks passed for [arm64-v8a](https://github.com/ImaterialC/Eris/actions/runs/52092948778/job/161075771814) and [x86_64](https://github.com/ImaterialC/Eris/actions/runs/52092948778/job/161075771457). |
| Patcher CI | [JVM and CLI](https://github.com/ImaterialC/Eris/actions/runs/52092976286/job/161075864261) and [three-way-pack-contract](https://github.com/ImaterialC/Eris/actions/runs/52092976286/job/161076211626) passed. The CLI installed both tiers and the C++ store verified both composite aliases. Dispatch used `upload_patched_xapk=false`. |
| [Full EN pack](https://github.com/ImaterialC/Eris/actions/runs/52093062898/job/161076403994) | Manual run with textures passed strict validation on PriconneRe-TL `0cf7b15eb572396c50ad37212b134c187a94e67d`. The pack contains 176,170 translated master entries across 354 tables. |

The [stock 327 smoke test](https://github.com/ImaterialC/Eris/actions/runs/52092976286/job/161076837528) passed unpacking, patching, 16 KB alignment and symbol checks.

The [EN artifact](https://github.com/ImaterialC/Eris/actions/runs/52093062898/artifacts/17969048664) reports 744 inferred aliases for 372 logical tables, eight ambiguous hashes and 20 unresolved JP tables. The fetched database SHA-256 was `af8f202d54d02014fc7bd914cf40fdb8e2799b12f0a99a28461106d5dcece709`. I verified the core archive digest, all 2,719 payload checksums, the overlay count and the exclusion of all eight ambiguous hashes and `unit_data` field 2 (kana).

## Remaining verification

The [Rev 3](../Plans/2026-12-25_MasterDB-Hash-Rotation-Plan.md) independent ownership comparison and 327/328 on-device checks remain unverified. A client SELECT reorder still needs independent review because the overlay cannot remap logical indices.
