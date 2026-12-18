# M-GCV3-02A (RT-04) verification

**FAIL — targeted pytest.** 166 passed, 2 failed in 9.28s, exit 1. Stopped at the first failing command as required. No source repairs were made.

## Preconditions

Source branch `feat/m-gcv3-02a-rt04-matcher-batching` and HEAD `e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4` matched. Status contained exactly the four modified and four untracked paths below. All SHA-256 values matched the supplied ledger before and after.

| Status | Path | SHA-256 |
| --- | --- | --- |
| M | config/default_config.json | 6a5edb591f0ea7d60982cb444ccc7d4a268e5747a1d2eed25b3389395c877774 |
| M | src/mimi/config.py | f996ccb1ffa43486950b877a01b9d4ac69436143d030d0bcc16983cc357aa149 |
| ?? | src/mimi/extract/glossary_v3_matcher.py | be299b4125dea1e273334372aaeb0512e876f166e6443727498cfd9a44768aa8 |
| M | src/mimi/extract/__init__.py | 1d07cdbe38e46901eb00dc2406d418eecb88f9ef5c09086671719968db802017 |
| ?? | src/mimi/workpack/v3_batching.py | f67319a9d4f0420750517a955d48bd759538b19359ab54f7a759d606efb4f66c |
| M | src/mimi/workpack/__init__.py | a21ca8e400f95cf8a36fc0438ab638b09fda318f87a1ad46d0e6b1fdf0436343 |
| ?? | tests/test_glossary_v3_matcher.py | 110952a96802f40d00e5cff2469c04e745e6af543fbbf91f19ef6a9316592481 |
| ?? | tests/test_workpack_v3_batching.py | 3a461af921ebea570212278470bf79f2ebf5217d11815ed52a3432833e8788bc |

Read-only checks used `git branch --show-current`, `git rev-parse HEAD`, `git status --short --untracked-files=all`, and PowerShell `Get-FileHash -Algorithm SHA256`. Git optional locks were disabled. The upstream commit was present and its two paths resolved to blob IDs a10b997a4bd9b7d0e8965a2c2fcf9a77d0ee099b and 08f77a264d57a5d4550f24a3db7cc977c2ffc465 respectively. Blob extraction and SHA-256 verification were not run.

## Commands and results

From D:\Leave-it-to-Mimi, with PYTHONDONTWRITEBYTECODE=1 and PYTEST_ADDOPTS=-p no:cacheprovider to avoid repository caches

~~~powershell
py -3.12 -m pytest -q tests/test_glossary_v3_matcher.py tests/test_workpack_v3_batching.py tests/test_workpack_split_import_validate.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_glossary_v3_extract_and_candidates.py tests/test_glossary_profile_and_readonly.py
~~~

Exit 1, FAIL. Full captured output follows. The console rendered some Japanese characters as replacement characters.

~~~text
...............................F.F...................................... [ 42%]
........................................................................ [ 85%]
........................                                                 [100%]
================================== FAILURES ===================================
___________________ test_sentinel_bounds_and_strict_typing ____________________

tmp_path = WindowsPath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-57/test_sentinel_bounds_and_stric0')

    def test_sentinel_bounds_and_strict_typing(tmp_path: Path) -> None:
        snap = _load_snapshot(tmp_path, _base_glossary_dict())
        matcher = m.GlossaryV3Matcher(snap)

        for bad in ("[[g_", "[[G_F_1901]]"):
            with pytest.raises(v3.GlossaryV3Error) as exc_info:
                matcher.match_occurrence(bad)
            assert exc_info.value.code == "placeholder_sentinel"
            assert isinstance(exc_info.value, ValueError)

        with pytest.raises(v3.GlossaryV3Error) as exc_len:
            matcher.match_occurrence("��" * (m.MAX_INPUT_CHARS + 1))
        assert exc_len.value.code == "limit"
        with pytest.raises(v3.GlossaryV3Error) as exc_sur:
            matcher.match_occurrence("bad\ud800text")
        assert exc_sur.value.code == "invalid_unicode"

        with pytest.raises(ValueError):
            matcher.match_occurrence("�~��", context="unknown")  # type: ignore[arg-type]

        with pytest.raises(TypeError):
            m.GlossaryV3Matcher("not-a-snapshot")  # type: ignore[arg-type]
        with pytest.raises(TypeError):
            matcher.match_occurrence("�~��", is_regex_line=1)  # type: ignore[arg-type]
        with pytest.raises(TypeError):
            matcher.match_occurrence("�~��", authorized_entity_ids={True})  # type: ignore[arg-type]

>       with pytest.raises(v3.GlossaryV3Error) as exc_work:
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       Failed: DID NOT RAISE GlossaryV3Error

tests\test_glossary_v3_matcher.py:925: Failed
___________ test_pre_dedup_context_union_and_no_cross_entry_shadow ____________

tmp_path = WindowsPath('C:/Users/Cornelia/AppData/Local/Temp/pytest-of-Cornelia/pytest-57/test_pre_dedup_context_union_a0')

    def test_pre_dedup_context_union_and_no_cross_entry_shadow(tmp_path: Path) -> None:
        snap = _load_snap(tmp_path, term_count=5)

        # Identical JP text appearing in dialogue + ui contexts must union narrow-context terms
        shared_jp = "�~���҂��ƃM���h��͂ƃ���"
        rows = [
            _row("e_dlg", shared_jp, table="unit_comments", field="description", category="HomeScreen"),
            _row("e_ui", shared_jp, table="item_data", field="item_name", category="Items"),
            # Adjacent entries '��' and '�~��' must NOT trigger cross-entry shadow exclusion
            _row("e_kuro", "��", table="unit_comments", field="description", category="HomeScreen"),
            _row("e_mira", "�~��", table="unit_comments", field="description", category="HomeScreen"),
        ]
        prep = vb.prepare_v3_workpack_items(rows, snapshot=snap, active_snapshot_id=1)
        assert len(prep.items) == 3

        shared_item = prep.items[0]
        assert [occ.entry_id for occ in shared_item.linked_occurrences] == ["e_dlg", "e_ui"]
>       assert shared_item.term_ids == frozenset({2901, 4001})
E       assert frozenset({1901, 2901, 4001}) == frozenset({2901, 4001})
E         
E         Extra items in the left set:
E         1901
E         Use -v to get more diff

tests\test_workpack_v3_batching.py:182: AssertionError
=========================== short test summary info ============================
FAILED tests/test_glossary_v3_matcher.py::test_sentinel_bounds_and_strict_typing
FAILED tests/test_workpack_v3_batching.py::test_pre_dedup_context_union_and_no_cross_entry_shadow
2 failed, 166 passed in 9.28s
~~~

| Remaining check | Command | Status / exit |
| --- | --- | --- |
| Full pytest | py -3.12 -m pytest -q | UNVERIFIED / not run |
| Ruff | py -3.12 -m ruff check --no-cache src tests | UNVERIFIED / not run |

## Pinned conformance projection

UNVERIFIED. No vectors were extracted or executed. Vector SHA-256 and applicable case counts were not measured. No conformance certification is claimed.

## Native MasterDB and batching

UNVERIFIED. No extract or pipeline probe was run. Active row census, reserved count, packed occurrences, abstentions, sanitization and JSON rendering were not measured.

| Cap | Batches | Maximum terms | Warnings | Status |
| --- | --- | --- | --- | --- |
| 60 | — | — | — | UNVERIFIED |
| 15 | — | — | — | UNVERIFIED |

## Held CLI commands

All expected exit 4 / GLOSSARY_PROFILE_ERROR. None were run because targeted pytest failed.

| Command | Actual exit | Status |
| --- | --- | --- |
| index-tl | — | UNVERIFIED |
| sync-edits | — | UNVERIFIED |
| seed | — | UNVERIFIED |
| split | — | UNVERIFIED |
| env-init | — | UNVERIFIED |
| import | — | UNVERIFIED |
| validate | — | UNVERIFIED |
| approve | — | UNVERIFIED |
| export --dry-run | — | UNVERIFIED |
| effective-map | — | UNVERIFIED |
| audit | — | UNVERIFIED |
| run --backend prepare | — | UNVERIFIED |
| finish | — | UNVERIFIED |

## Protected inputs and cleanup

- MasterDB SHA-256 before and after: 5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c.
- MasterDB -wal, -shm and -journal were absent at both checks.
- Source branch, HEAD, status and eight file hashes were unchanged. The reports directory file hashes and last-write timestamps were unchanged.
- No disposable probe files or directories were created. Pytest used its normal temporary directory.
