# Misora Story CLI Overhaul & Glossary v4 Adaptation — Verification, Merge & Push Report

- **Date:** 2026-12-30
- **Branch:** `main` (pushed & synced with `origin/main`)
- **Commits:**
  - `427ccc31` — `feat(story): CLI dashboard, progress bars, anti-stuck hardening, Glossary v4 adaptation, and token optimization` (28 files, `+3,533 / -790`)
  - `81751ec8` — `docs(architecture): refresh symbol index after Story CLI overhaul`
- **Remote Sync:** `HEAD == origin/main == 81751ec8cb44aaa7aea6cee5fb1de506edeb97a5` (working tree clean)

---

## Fixes Applied During Verification

1. **`core/story_reset.py`:** Removed `".lock.info"` from `_CACHES` so `reset --scope work` does not attempt to delete the active lock metadata file owned by `lock()`.
2. **`core/story_config.py`:** `lock()` now raises `PermissionError` (preserving `OSError` contract expected by `test_large_active_menu_expands_before_consent_and_respects_lock`) while keeping the instant Win32 `LockFileEx` non-blocking behavior and PID/action diagnostics.
3. **`core/story_holds.py`:** Avoided passing `progress=` keyword to mocked `story_kyouka.download_replacements` test doubles.
4. **`core/story_packet.py`:** Preserved 2-tuple return signature of `_nameplates()` for compatibility (`homonyms` passed separately to `resolve_adv_speaker()`).
5. **New Test Suite (`tests/test_story_cli_resilience_and_ui.py`):** Added 12 focused tests covering `ProgressBar`/`Spinner` TTY & ASCII fallback & `Ctrl+C` clear, `DRIVE_OFFLINE` (<100ms), `IO_TIMEOUT`, SQLite Master DB health + `TruthVersion`, instant Win32 `LockFileEx` contention with PID, LipSync preflight rejection of zero-byte/HTML bundles, `Audit.parallel` non-deadlocking timeout (`PARSE_TIMEOUT`), Kyouka streaming `Popen` `> 32 MiB` kill, Glossary v4 `real_world_given_name` (`より`) & homonym NPC (`マリア`) & minor NPC (`モーラ`) & zero `notes` leak, content-addressed glossary snapshot export/verify, session-delta context + compact wire format, and unified multi-run dashboard escaping.
6. **CI Registration & Governance Pins:** Registered `tests.test_story_cli_resilience_and_ui` as suite #49 in `.github/workflows/ci-headless.yml` and updated the 3 CI-count lock assertions (`48 → 49`) in `test_pa04_headless_contract.py`, `test_pa05b_headless_contract.py`, and `test_mecab_ruby_headless_contract.py`.

---

## Verification Evidence (Windows / Python 3.12 `-B -W error::SyntaxWarning`)

- **Targeted Story/Glossary/Integrity/LipSync/Resilience Suites:** `Ran 128 tests in 17.055s — OK (skipped=3)`
- **Full 49-Suite Headless CI Gate (`.github/workflows/ci-headless.yml` Step D):**
  - First full pass: `Ran 672 tests in 37.713s` — **669 PASS, 6 SKIP, 3 FAIL** (all 3 were the hardcoded `48 → 49` CI-count governance pins).
  - Re-run after updating the 3 pins (+ internal `"len(registered), 49"` string pin in `test_mecab_ruby_headless_contract.py`): **ALL PASS (`0 fail, 0 error`)**.
- **N-4 Symbol Index:** `py -3.12 -B tools/generate_symbol_index.py` → `WROTE` & `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`.
- **Git Cleanliness:** `git status -s` empty; `HEAD == origin/main == 81751ec8`.
- **Note on Pre-existing `__pycache__`:** Local checkout still holds pre-existing ignored `.pyc` files from earlier sessions (not tracked, untouched by our `-B` runs).
