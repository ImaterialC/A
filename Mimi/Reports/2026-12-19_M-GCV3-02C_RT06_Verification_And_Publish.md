# M-GCV3-02C RT-06 Verification and Publish

## Result

**Blocked at native CLI startup.** Source commit and push withheld under the mismatch rule. No source commit was created.

- Branch: `feat/m-gcv3-02c-rt06-gate5-rhs-scanner`
- HEAD: `ad7151e6203d4c46a6d4530e444564b58e350afc`
- Initial `py -3.12 -m ruff check --no-cache src` exited 1 with one I001 in `src/mimi/workpack/importer.py`. The import ordering was mechanically fixed in that file.
- Native `py -3.12 -m mimi ... extract` exited 1 before argument handling or database creation. CLI help also failed at startup.

## Root cause evidence

The import chain is `mimi.cli` → `mimi.audit.auditor` → `mimi.db.store` → `mimi.xuat.lookup_forms` → `mimi.xuat.__init__` → `mimi.xuat.exporter` → `mimi.db.store`.

The new eager export in `src/mimi/xuat/__init__.py:16` imports `ExportValidationError` and `ExportValidationViolation` from the exporter while the store module is still initializing. The exporter imports `WorkspaceStore` from the partially initialized store at `src/mimi/xuat/exporter.py:14`.

```text
ImportError: cannot import name 'WorkspaceStore' from partially initialized module 'mimi.db.store' (most likely due to a circular import)
```

This is a production startup failure. The source was left uncommitted for correction.

## Smoke and checks

- MasterDB SHA-256 before and after: `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. No sidecars observed.
- Pinned glossary blob `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` extracted with binary-safe Git output and verified as `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.
- The disposable workspace was never created. The remaining native flow, live corpus audit and finding counts, standalone audit and seven held commands were not run after the failure.
- Regression tests, full Ruff and pytest were not run. No test pass counts are available.
- Locked files show no Git changes. All six source report files remained byte-identical.
- `Leave-it-to-Mimi.zip` remained untouched and unstaged, SHA-256 `07af5dcea71c95565afdadef086bbdea165ef2654d490cbf2cf4dee4ba858d08`.
- The disposable directory was removed. No files were staged in the source repo.

## Working-file SHA-256 ledger

These are uncommitted working-file hashes after the mechanical import fix. They have not passed the release gates.

| File | SHA-256 |
| --- | --- |
| `README.md` | `c9d60dc67c52583144fce90e3a4ca209410fbc01b7d9b80c877809b5c060e4d0` |
| `src/mimi/audit/auditor.py` | `5d22904024794c70d59277223a9d6c97c772653c2dcabe0eacfb973fbda12085` |
| `src/mimi/audit/reporter.py` | `34356a61ee50be1398ddab5473c9e3e0535ace8b69561407dff832302803cd9a` |
| `src/mimi/cli.py` | `e4f23cd40856c70d91b31509dad9052a7e699e2d2d673bf2a7868495d45adeba` |
| `src/mimi/extract/__init__.py` | `2d5bb93646254f6555feca5c9072c3ad8fd168c0c0e23298c76304cbfc7842e1` |
| `src/mimi/extract/glossary_sync.py` | `9dbda603bb39e6296ac2bb772ef2b310d0494ba2a37b2a47fabf067b8981f1df` |
| `src/mimi/runner/pipeline.py` | `37c7b21444f87d51d068ff7b8ffa61930ff67abded7ced69348cc31a84c773a8` |
| `src/mimi/workpack/__init__.py` | `cb778b792dd8b139b611941890d4f3d801c5de60fceb40aea3c9c9332583c2dd` |
| `src/mimi/workpack/env_builder.py` | `14b6e23cb69cad0ebd981eefe7a1721b984e6a7a0cc636d24b721cde64d05570` |
| `src/mimi/workpack/importer.py` | `8674d311b57ee38fa20551a621b08e48afbafb266d81eaed13d6b0cbfd22c955` |
| `src/mimi/workpack/validator.py` | `6a76fa1d32bf823322433d0b23f48ba216b2473c204c13dad85fe7d7a53f4367` |
| `src/mimi/workpack/warning_review.py` | `79e3e8ce68511bbaf5faea57f2f0ee85d7e1b52bd811de91e77b3fb090e893a5` |
| `src/mimi/xuat/__init__.py` | `23372873035b424550516165b4b617035eb22b30855f1275b5c432421b65ae3f` |
| `src/mimi/xuat/exporter.py` | `7669712466e281f264a772890637904b3890c3295d7532913441045fc55b3192` |
| `src/mimi/xuat/indexer.py` | `37ea901517fe7f90f9236d89a56c1c6603df532d158d94d50044689e39eda968` |
| `src/mimi/xuat/rhs_scanner.py` | `7f55c38bd379c6dc3c54c7c19719db7a1e602d60c596a9f326e08962cfd03a57` |
| `src/mimi/xuat/seeder.py` | `7afb37553fd84291d327da41ea14b4f4d3f9842216f3b0083a07f0e0be2b22c1` |

