# Mimi blocked apply recovery

The manual Gacha key was already present in `Text/Gacha.txt` with its own translation. The managed copy was removed. The live apply ran without force and closed dispatch `20270102T051257Z_b2e3d11225ae` as RECEIVED. Run `run_20270102_061111_918873_000001` exported 74,173 entries across 413 files, with zero blocked files and zero isolated entries. The exporter reports a workspace-wide total. The requested 10,730-row subset was not independently reconciled.

Verified in `0_MasterDB/Enemies.txt`:

- Mesarthim Skill 5, magic damage to the frontmost enemy, line 6175.
- Sagittarius description for `unit_id=301804` and `enemy_id=410111001`, shared key at line 789.
- Physical Skill 2, physical damage to the frontmost enemy, line 6182.
- Basilisk Skill 3, magic damage to the frontmost enemy, line 6174.
- Zero raw `{0}` tokens.

Mimi commit [8fa05370](https://github.com/ImaterialC/Leave-it-to-Mimi/commit/8fa05370ceee70b5b2cfc6d2fe3a6eff77cf9622) was pushed directly to `origin/main`.

- Changes — `src/mimi/ops/auto_flow.py` now lists all blocked paths in Option 2 and offers Sync, Force with Undo, and Enter. `src/mimi/cli.py` exposes `--force`. `tests/test_coverage_conflict_recovery.py` covers force retry, dispatch closure, byte-for-byte Undo, and the recovery prompt.
- Test Focus — `py_compile` passed, scoped Ruff reported zero errors, the three targeted pytest files passed all 45 tests, and `git diff --check` passed.
- Remaining Chores — The full suite and interactive Windows launcher were outside the specified verification. Live apply and job closure were verified directly.
