# M-GCV3-02A (RT-04) Core Implementation Report

Date: 2026-12-19
From: Smart Agent (Execution Mode — Stop-After-Coding)
To: Mimi Lead Project AI / Chores Agent / Owner
Topic: M-GCV3-02A (RT-04) Unmasked Per-Occurrence Glossary v3 Terminology Matching & Bounded Re-Batching
Reply-to: `ImaterialC/A@ce556c9c8204cfc3d9dde145efe8de618272785d` (`Mimi/Plans/2026-12-19_M-GCV3-02A_RT04_Implementation_Plan.md`, Rev 2)
Target Branch (uncommitted): `ImaterialC/Leave-it-to-Mimi` `feat/m-gcv3-02a-rt04-matcher-batching` based on `origin/main@e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`

## Status

Core implementation and synthetic test authoring are **complete** and uncommitted on `feat/m-gcv3-02a-rt04-matcher-batching`. Syntax/compile verification passed (`py -3.12 -m py_compile` exit `0`). Automated tests (`pytest`), lint (`ruff`), and native read-only MasterDB/conformance-vector verification are **unverified** per the strict stop-after-coding gate and are handed off below to Chores Agent.

No `Leave-it-to-Mimi` commits, pushes, PRs, or merges were performed. All 13 M-GCV3-02 downstream CLI commands (`cli.py`, `pipeline.py`, `splitter.py`, `env_builder.py`, `importer.py`, `validator.py`, `glossary_sync.py`, `schema.sql`, `store.py`) and all M-GCV3-01A..01D modules remain untouched.

## Changes

| File | State | Bytes | SHA-256 | Summary |
|---|---|---:|---|---|
| `config/default_config.json` | Modified | 852 | `6a5edb591f0ea7d60982cb444ccc7d4a268e5747a1d2eed25b3389395c877774` | Add `"max_terms_per_batch": 60` under `"split"`. |
| `src/mimi/config.py` | Modified | 7238 | `f996ccb1ffa43486950b877a01b9d4ac69436143d030d0bcc16983cc357aa149` | Append `max_terms_per_batch: int = 60` to `SplitConfig` and wire into `load_config()`. |
| `src/mimi/extract/glossary_v3_matcher.py` | New | 37866 | `be299b4125dea1e273334372aaeb0512e876f166e6443727498cfd9a44768aa8` | Immutable stdlib-only unmasked Contract Rev 1 matcher (`GlossaryV3Matcher`, `match_glossary_v3_occurrence`), fixed 8 predicate regexes, `EXPLICIT_FIELD_CONTEXTS` (62/62 schema specs) & `resolve_v3_entry_context`, `AvoidRule` per-entry isolation, canonical `number` inheritance in `_allow_honorific_slot`, Step C full priority tie-break, Step D conflict-span guard, `context_gated` abstention, winner-only stutter skips, runtime conflict withholding, sentinel/surrogate/work bounds. |
| `src/mimi/extract/__init__.py` | Modified | 2410 | `1d07cdbe38e46901eb00dc2406d418eecb88f9ef5c09086671719968db802017` | Re-export matcher constants, dataclasses, and functions. |
| `src/mimi/workpack/v3_batching.py` | New | 27582 | `f67319a9d4f0420750517a955d48bd759538b19359ab54f7a759d606efb4f66c` | Fail-closed RT-03 per-`entry_id` reservation (`is_entry_reserved_from_v3_llm`), pre-dedup per-occurrence matching & union (`prepare_v3_workpack_items`, preserving per-entry `avoid_rules`), bounded 1-based re-batching with zero silent truncation & immediate isolated overflow (`plan_v3_workpack_batches`, `MAX_SINGLE_ENTRY_TERMS = 256`), deep-copy context sanitizer (`sanitize_v3_entry_context`), non-truncated serializer (`serialize_v3_relevant_glossary`), backtick-escaped dynamically fenced prompt block (`render_v3_glossary_prompt_block`). |
| `src/mimi/workpack/__init__.py` | Modified | 1470 | `a21ca8e400f95cf8a36fc0438ab638b09fda318f87a1ad46d0e6b1fdf0436343` | Re-export batching constants, dataclasses, and functions. |
| `tests/test_glossary_v3_matcher.py` | New | 34830 | `110952a96802f40d00e5cff2469c04e745e6af543fbbf91f19ef6a9316592481` | Offline synthetic tests covering Contract Rev 1 predicates, 10 honorific slots, plural-character alias inheritance, Step C tie-break, Step D conflict-span guard, newline shadow, protected spans, stutters, `context_gated` abstention, differing-`enforce` same-EN alias `AvoidRule` isolation, distinct-EN alias non-inheritance, runtime conflict withholding, sentinel/bounds/typing, and dynamic 62/62 `config/extraction_schema.json` coverage. |
| `tests/test_workpack_v3_batching.py` | New | 15478 | `3a461af921ebea570212278470bf79f2ebf5217d11815ed52a3432833e8788bc` | Offline synthetic tests covering pre-dedup context union, no cross-entry newline shadow, RT-03 reservation & stale/bool/malformed `context_json` fail-closed guards, `skill_action_regex` default-OFF & opt-in, 75-term bounded re-batching (zero truncation), oversized bundle sub-split + isolated single-entry overflow before 0-term item, `MAX_SINGLE_ENTRY_TERMS` limit, deep-copy context sanitization, and adversarial triple-backtick `notes` escaping. |

## Verification Executed (Smart Agent Gate Only)

- `py -3.12 -m py_compile src/mimi/config.py src/mimi/extract/glossary_v3_matcher.py src/mimi/extract/__init__.py src/mimi/workpack/v3_batching.py src/mimi/workpack/__init__.py tests/test_glossary_v3_matcher.py tests/test_workpack_v3_batching.py` — **exit `0`**.
- **Unverified:** `pytest` (targeted & full), `ruff check --no-cache src tests`, pinned upstream `conformance_vectors.json` execution, and read-only native MasterDB verification.

## Test Focus

1. Exact Contract Rev 1 predicate parity against `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/conformance_vectors.json` applicable `substitute` and `occurrence-abstain` cases).
2. Per-entry `AvoidRule` isolation on same-EN aliases with differing `enforce` tiers (canonical `error` + alias `advisory` and reverse) and distinct-EN alias non-inheritance.
3. Canonical `number="plural"` inheritance in `_allow_honorific_slot`, Step C full priority tie-break `(occ_len, -occ_nick_rank, -occ_start) >= (end - start, -g_nick_rank, -start)`, and Step D conflict-span guard on honorific suffix consumption.
4. Dynamic 62/62 coverage of `config/extraction_schema.json` in `EXPLICIT_FIELD_CONTEXTS` with zero category fallback.
5. `is_entry_reserved_from_v3_llm` fail-closed behavior on `bool` snapshot IDs and malformed `context_json`.
6. Bounded re-batching zero silent truncation (`>60` terms), 1-based contiguous `batch_index`, immediate isolated overflow emitting with cleared `cur_items` before trailing 0-term items, and `MAX_SINGLE_ENTRY_TERMS = 256` ceiling.
7. Deep-copy context sanitization (stripping `glossary_v3_name`, `voice_summary`, `speaker_profile`) and backtick-escaped dynamically fenced JSON prompt rendering against hostile triple-backtick `notes`.

## Remaining Chores

Run under **Chores Agent**:

```powershell
# 1. Targeted & full pytest + Ruff
py -3.12 -m pytest -q tests/test_glossary_v3_matcher.py tests/test_workpack_v3_batching.py tests/test_workpack_split_import_validate.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py
py -3.12 -m pytest -q
py -3.12 -m ruff check --no-cache src tests
```

2. Read-only native Windows verification against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (strictly `mode=ro&immutable=1`, zero sidecars, unchanged SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`) and pinned `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/{glossary.json,conformance_vectors.json}` extracted to temp files (with `MIMI_REPORTS_DIR=<tmp_reports_dir>` for disposable v3 `extract`):
   - Verify `GlossaryV3Matcher` against applicable `conformance_vectors.json` `substitute` and `occurrence-abstain` cases.
   - Run disposable v3 `extract` -> `prepare_v3_workpack_items` -> `plan_v3_workpack_batches` at `max_terms_per_batch=60` and stress cap `max_terms_per_batch=15`.
   - Confirm zero exceptions / `[[G_` errors / work-limit failures across active rows; exact dynamic parity with `mimi.db`'s active `entries` where `last_snapshot_id == latest_snapshot_id` and `context_json["glossary_v3_name"]["reserved_from_llm_workpack"] is True` (`1,113` on MasterDB `5cbca361` under RT-03 Rev 3); zero `context_gated` or scoped `variant` entries in `relevant_glossary`; zero silent term truncation; zero `voice_summary`/`glossary_v3_name`/`speaker_profile` keys after `sanitize_v3_entry_context`; and all 13 held downstream CLI commands still exiting `4`.
   - Clean up disposable temp files/dirs.
3. After Chores PASS and Lead audit, commit/push/PR/merge only under separate owner authorization.
