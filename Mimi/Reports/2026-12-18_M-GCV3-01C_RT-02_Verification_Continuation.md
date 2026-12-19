# M-GCV3-01C RT-02 verification continuation

## Assertion correction

Baseline cad1f207 returns run_id, mode, restored_files, restored_empty_files, reverted_managed_files and warnings from undo_run. Full undo persists UNDONE and undone_at in archive_runs. The test incorrectly expected a status in the response. Only that assertion was replaced with checks for matching run ID, full_run mode, empty warnings and persisted UNDONE with a timestamp. The existing managed-file absence assertion remains.

Updated test SHA-256: 12e52849d96ab3e1c7f818c9a51cf659c3cc4111d2aac2ec96fa9689243738f7.

## Checks

- Failed test rerun with py -3.12 -m pytest -q tests/test_glossary_profile_and_readonly.py::test_undo_and_unaffected_v2_commands_stay_independent_of_glossary_state: 1 passed.
- Original six-file targeted pytest command: 132 passed.
- py -3.12 -m pytest -q: 161 passed.
- py -3.12 -m ruff check src tests: passed.
- Pinned upstream 03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b snapshot SHA-256 matched 86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756.

## Native probe stopped

The prescribed validate-glossary invocation exited 1. Its JSON lacked the expected top-level ok, status, scope, snapshot, source_db and counts fields. The complete error payload was not retained, so the cause remains unverified. No retry was performed.

MasterDB SHA-256 before and after was 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c. No wal, shm or journal sidecars existed at either observation. The temporary workspace directory and database remained absent.

Source git status retained the original eight modified and two untracked paths. Production code was unchanged. No commit, push, PR or merge was performed.
