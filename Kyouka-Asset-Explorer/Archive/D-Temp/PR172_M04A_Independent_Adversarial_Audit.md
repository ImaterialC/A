# Independent Adversarial Code Review — PR #172

## 1. Review identity and scope

| Item | Value |
|---|---|
| Repository | `ImaterialC/Kyouka-Asset-Explorer-Beta` |
| Pull request | [#172 — Open, Draft](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/172) |
| Branch | `feat/m04a-cdb-hardening-and-option-a-1.0.118` |
| Exact head | `73ca6ffca78e53f33c46d4b55101cbd6633c7fb5` |
| Exact base / merge base | `cff0207d01cea4691ff631562b7e5c942b1585ed` |
| Target | `v1.0.118` |
| Requirements | Issue #170, M-04A |
| Review mode | Independent, read-only, adversarial static inspection |
| Review date | 2026-12-15 |
| Disposition | **REQUEST CHANGES — keep draft** |

GitHub PR metadata and commit comparison independently confirmed the requested head, base and merge base. The head was one commit ahead, zero behind, with 16 changed files (+1,449 / −110). No baseline discrepancy was identified.

### Evidence references

- [Pinned head commit](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/commit/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5)
- [Pinned base-to-head comparison](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/compare/cff0207d01cea4691ff631562b7e5c942b1585ed...73ca6ffca78e53f33c46d4b55101cbd6633c7fb5)
- [Issue #170](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/issues/170)
- [M-04 architectural ratification](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/issues/170#issuecomment-7724241697)

The author's reported 863 passing full-suite tests and 130 passing targeted tests were not independently reproduced. GitHub's mergeable status does not establish safety or correctness.

### Evidence vocabulary

- **Observed source:** directly retrieved pinned source, diff, test or documentation evidence.
- **Static inference:** a consequence inferred from the inspected control flow; not an executed reproduction.
- **UNVERIFIED:** execution, evidence or coverage not independently established.

## 2. Executive summary

| Severity | Additional findings | Disposition |
|---|---:|---|
| P0 | 0 | No critical defect established in inspected scope |
| P1 | 4 | Resolve before merging, or explicitly adjudicate contract-policy conflicts |
| P2 | 5 | Correct or adjudicate in the polish commit |
| P3 | 3 | Documentation and test-maintenance corrections |
| **Total** | **12** | Excludes the three P2 notes already disclosed in the PR description |

The architecture is sound: keep the derived Master DB lean at 34 compatibility tables, independently expand standalone export to 39 specifications, and defer generic harvesting to M-04B. The main defects are inconsistent enforcement of the new invariants across entry points. Several findings expose inherited behavior or policy ambiguity rather than newly introduced regressions.

## 3. Severity-ranked findings

### P1-01 — Delta Update accepts obsolete adapter contracts

**Evidence:** Observed source; statically established. **Merge blocker.**

**Location:** [`src/delta_update.py:346–399`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/delta_update.py#L346-L399), `_is_invalid_derived_master_db()`; caller `build_master_record_snapshot()` at L402 onward.

The new adapter-contract validation has not been propagated to Delta Update. `src/delta_update.py` is not one of the 16 changed files. The validator checks provider identity, derived filename, SHA-256 of the database and structural database validation. It does not check `adapter_contract_sha256` or `adapter_schema_version`.

| Cache condition | Adapter reuse | Online updater | Delta validation |
|---|---|---|---|
| Current fingerprint | Eligible | Eligible | Eligible |
| Missing legacy fingerprint | Reject | Reject | Can accept |
| Obsolete fingerprint | Reject | Reject | Can accept |
| Incorrect DB SHA-256 | Reject | Reject | Reject |

**Failure mechanism:** A legacy derived database with a correct recorded DB digest and structurally valid SQLite can remain usable by Delta despite being stale under the new adapter contract. Delta may consume obsolete table layouts or PK semantics.

**Minimal fix:** Require the current fingerprint in the active derived-cache validation path. Reject missing, malformed or obsolete hashes. Preserve the distinction between active derived databases and ordinary `master.db` or historical `.bak` baselines.

**Regression:** Exercise all four rows in the table; verify historical baseline handling is not inadvertently broken.

### P1-02 — Offline updater bypasses contract invalidation

**Evidence:** Observed source; statically established. **Merge blocker.** Inherited control flow exposed by the new migration contract.

**Location:** [`src/db_updater.py:975–1100`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/db_updater.py#L975-L1100), `DatabaseUpdater._ensure_latest_locked()`.

The new fingerprint check lives inside `_needs_update()`, reached only after successful remote inspection. The remote-error path effectively does this (abridged):

```python
try:
    remote = self.inspect_remote(...)
except DatabaseUpdateError:
    if local_validation.valid:
        return self.db_path
```

`local_validation.valid` represents structural validation, not the adapter contract.

**Failure mechanism:** Upgrade v1.0.117 → v1.0.118 with an old but structurally valid derived database. When the CDN is reachable, `_needs_update()` rejects the stale contract; when the CDN is unreachable, the early return accepts the same stale database and logs that it is validated.

**Minimal fix:** Separate local derived-cache contract validation from remote freshness checks. Remote failure must not turn an obsolete or unverified cache into a current one. If a previously verified local raw CDB is available, attempt a local rebuild using its recorded identity. Otherwise report the stale cache explicitly and do not present it as contract-current.

**Regression:** CDN failure with legacy provenance, current provenance, available verified raw CDB and unavailable raw CDB. Preserve existing cancellation handling.

### P1-03 — Custom anchor registries can silently eliminate required export categories

**Evidence:** Observed source; statically established. **Merge blocker.**

**Locations:**

- [`src/cdb_anchor_map.py:1260–1270`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L1260-L1270), `_group_logical_tables_by_category()`.
- [`src/cdb_anchor_map.py:1824–2090`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L1824-L2090), `resolve_cdb_anchor_map()`.
- [`src/cdb_anchor_map.py:2211–2270`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L2211-L2270), `_export_categories_from_sqlite()`.
- [`src/cdb_anchor_map.py:2740–2820`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L2740-L2820), `export_cdb_nonstory_texts()`.

Dynamic grouping is useful for custom registries but conflates an undefined specification with a missing optional physical table:

```python
cat_tables = grouped_tables.get(category, ())
```

**Failure mechanism:** Request `homescreen` using a registry containing only unrelated specs, or pass `anchor_specs=()` against a valid source SQLite. The required set is empty, the resolver can return `passed`, the category becomes `optional_missing`, no category file is produced, and the overall export can remain successful (exit code 0 for SQLite input). The resolver also never checks that explicitly requested `required_tables` exist in `scoped_specs`.

**Minimal fix:** Validate registry coverage before resolution:

```python
missing_categories = set(selected_categories) - set(grouped_tables)
if missing_categories:
    raise CdbError(
        "export_config",
        "Requested categories have no anchor specifications: "
        + ", ".join(sorted(missing_categories)),
    )
```

Independently reject explicitly required logical names absent from the scoped registry. If partial custom registries are intentional, document their completeness semantics rather than treating an undefined category as optional.

**Regression:** Empty registry, omitted requested category, required name absent or excluded by scope; retain the legitimate custom Caravan-spec test.

### P1-04 — Physical ownership validation is scoped rather than global

**Evidence:** Observed source; static inference from existing synthetic fixture. **Merge blocker pending policy adjudication.**

**Location:** [`src/cdb_anchor_map.py:1844–2083`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L1844-L2083), `resolve_cdb_anchor_map()`.

The ratified M-04A requirements call for global physical-table ownership validation. The implementation constructs `phys_owners` only from successfully resolved entries in `resolved_tables`, populated from `scoped_specs`.

The existing [`tests/test_cdb_anchor_map.py:1979–2050`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/tests/test_cdb_anchor_map.py#L1979-L2050) fixture defines `collision_alpha` (`talent_knight`) and `collision_beta` (`abyss_deep`), both optional and both matching the same physical twins. The test does not pass a category filter.

| Requested categories | Expected under global ownership | Current static result |
|---|---|---|
| Both categories | Failed | Failed |
| `talent_knight` only | Failed | Passed |
| `abyss_deep` only | Failed | Passed |

**Failure mechanism:** Separate category exports can assign different semantic identities to the same physical tables. Enrichment ownership has the same limitation when `unit_data` is excluded from the scope. The existing guard correctly removes both colliding resolved owners and marks them failed when both are in scope, including optional specs.

**Minimal fix:** Establish ownership independently of export scope, then limit extraction and required-table availability checks to selected categories. Do not turn missing unrelated tables into fatal errors. If scoped ownership is deliberately preferred for performance or isolation, explicitly adjudicate the tension with the ratified global requirement and document the narrower guarantee.

**Regression:** Each category alone, both together, optional/required overlap, and enrichment collision.

### P2-01 — Persisted schema-version and `.meta.json` fingerprints are not actually validated

**Evidence:** Observed source; confirmed metadata consistency gap.

**Locations:**

- [`src/cdb_master_adapter.py:332–400`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_master_adapter.py#L332-L400), `_can_reuse_existing()`.
- [`src/db_updater.py:854–918`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/db_updater.py#L854-L918), `_needs_update()`.
- [`src/db_updater.py:1258–1259`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/db_updater.py#L1258-L1259), metadata persistence.

| Field | Written | Validated |
|---|---|---|
| Provenance `adapter_contract_sha256` | Yes | Yes |
| Provenance `adapter_schema_version` | Yes | No |
| Metadata `adapter_contract_sha256` | Yes | No |
| Metadata `adapter_schema_version` | Yes | No |

**Failure mechanism:** Retain the current provenance hash but remove or change the hash in `.meta.json`. `_needs_update()` can still return `False`. The schema-version field can likewise contradict the current fingerprint.

**Qualification:** The schema version is included in `compute_adapter_contract_sha256()`, so a normal version bump invalidates an old hash. This is a sidecar-consistency defect, not proof that ordinary migration is broken when metadata is intact.

**Minimal fix:** Validate recorded schema version against the constant, require the two sidecars' fingerprints to match one another and the current contract, and treat missing/contradictory values as stale.

**Regression:** Independently mutate each field of each sidecar.

### P2-02 — Optional secondary-anchor failures can bypass twin consistency checks

**Evidence:** Observed source; inherited behavior with expanded exposure.

**Location:** [`src/cdb_anchor_map.py:1900–2024`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L1900-L2024), `resolve_cdb_anchor_map()`.

| Verification | Twin A | Twin B |
|---|---|---|
| Primary anchors | Pass | Pass |
| Secondary anchors | Pass | Fail |
| Included in `matched_entries` | Yes | No |

**Failure mechanism:** Optional secondary misses are skipped. The surviving fully matched candidate may be accepted as a singleton, and the content comparison runs only if more than one match remains. The resolved report can say `content_consistent=True` even though the rejected candidate was never compared. The 18 additional optional specs increase exposure.

**Minimal fix:** Distinguish a clean singleton from degraded resolution involving secondary misses. Either fail closed or explicitly report an unverified twin relationship. Do not present an unperformed comparison as independently established consistency. Adjudicate the inherited optional-secondary policy deliberately.

**Regression:** Two primary-matching candidates with one secondary miss; assert truthful status and export behavior under the agreed policy.

### P2-03 — Composite-PK fallback is permissive for inconsistent explicit contracts

**Evidence:** Observed source; static custom-spec risk.

**Location:** [`src/cdb_anchor_map.py:1272–1297`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L1272-L1297), `_canonical_pk_columns()`.

The normal algorithm is correct when the explicit declaration exactly matches the mapped physical PK set. Otherwise it silently falls back:

```python
return mapped_raw_logical, tuple(raw_phys_pk_cols)
```

Set equality also does not detect repeated logical names in a declaration. For example, `pk_columns=("slot_level", "mastery_id", "slot_level")` can satisfy the set comparison. The standalone export can construct malformed identifiers; the adapter's subsequent arity check would reject this particular example.

**Minimal fix:** Require uniqueness, exact arity, complete mapping and exact PK-set correspondence whenever `spec.pk_columns` is nonempty. Retain physical-order fallback when `spec.pk_columns == ()`, notably for `room_unit_comments`.

**Regression:** Duplicate, incomplete and inconsistent explicit declarations. No malformed declaration was identified in the current production `room_item_detail` or mastery-slot specs.

### P2-04 — Empty or invalid legacy category presets expand to all 12 categories

**Evidence:** Observed source; inherited compatibility ambiguity.

**Locations:** [`src/preset_store.py:150–164`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/preset_store.py#L150-L164), `_normalize_cdb_categories()`; [`src/gui.py:7254–7270`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/gui.py#L7254-L7270), `_apply_cdb_panel_fields()`.

| Stored selection | Loaded selection |
|---|---|
| Explicit 4 categories | Same 4 |
| Explicit 10 categories | Same 10 |
| `"all"` | All 12 |
| Missing field | All 12 |
| `[]` | All 12 |
| Entirely invalid values | All 12 |

**Failure mechanism:** An explicit empty selection is conflated with an omitted field; the GUI has a `None` button. Inherited behavior now broadens to two additional categories and additional Caravan tables.

**Minimal fix:** Distinguish omitted legacy fields, explicit `all`, empty lists and invalid selections. Reject invalid categories or warn about migration rather than silently expanding scope.

**Regression:** Empty, unknown-only, mixed-invalid and omitted category selections; preserve explicit four- and ten-category recipes.

### P2-05 — Absolute zero-Japanese-Unicode requirement is not satisfied by the pinned tree

**Evidence:** Direct source scan; confirmed pre-existing exception, not a PR regression.

The added lines of all 11 modified `src/` and `tests/` files were scanned for Hiragana, Katakana, CJK ideographs and half-width Katakana. No additions containing characters in the checked ranges were found.

However, pinned [`tests/test_preset_capabilities_and_ui.py`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/tests/test_preset_capabilities_and_ui.py) contains Japanese-script characters on lines **843, 859, 860, 956, 990, 997, 1027, 1041**. The baseline contains the same occurrences at the same lines.

The presence of Japanese-script characters does not by itself establish that copyrighted dialogue is embedded. A repository-wide scan was not performed.

**Minimal fix:** If the policy bans all raw Japanese Unicode literals, escape those fixtures while preserving their runtime values. If the prohibition concerns copyrighted game dialogue, document the narrower requirement. Extend the test to scan the agreed repository scope.

### P3-01 — Documentation overstates validation and ownership guarantees

**Evidence:** Observed source and documentation.

Additional discrepancies beyond the PR author's disclosed notes:

| File / line | Problem |
|---|---|
| `docs/ledger/MASTER_DB.md:16` | Claims explicit schema-version validation, which is not separately performed. |
| `docs/ledger/MASTER_DB.md:147` | Describes physical ownership without explaining category-scoped limitations. |
| `docs/ledger/MASTER_DB.md:178` | Claims matching schema version is required for reuse; only the fingerprint is explicitly checked. |
| `IMPLEMENTATION_STATUS.md:27` | Describes invalidation without accounting for the offline updater bypass. |
| `IMPLEMENTATION_STATUS.md:37` | Retains Phase C2/C3 heading despite including M-04A Option A. |
| `src/ui/download_right_panel.py:968–970` | Local Run tooltip still describes the export as Phase C2 only. |

**Minimal fix:** Correct the underlying behavior first where appropriate, then synchronize the owning documentation and tooltips with the actual contract.

### P3-02 — Test names retain obsolete category counts

**Evidence:** Observed source.

- `tests/test_preset_capabilities_and_ui.py:2365`: `test_real_tk_cdb_panel_renders_10_categories_toggles_and_legacy_apply` now checks 12 categories.
- `tests/test_cdb_anchor_map.py:1572`: `test_synthetic_all_10_categories_20_tables_and_room_item_detail_composite_pk` should explicitly identify its fixture as legacy C2/C3 coverage if it remains a 10-category test.

**Minimal fix:** Rename misleading tests; retain useful historical fixtures.

### P3-03 — Canonical AI entry-point documentation contradicts implemented CDB capability

**Evidence:** Observed documentation; inherited debt.

**Location:** [`AI_INDEX.md`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/AI_INDEX.md), Non-negotiable product context.

The document still states:

> Beta has raw Stage A acquisition only. No CDB reader/writer/signature/repack integration; Issue #100 Phase B remains open and Phase C is not authorized.

This contradicts the implemented read-only CDB reader, non-Story exporter, official CDB-derived Master DB and ratified M-04A roadmap. It matters because `AI_INDEX.md` is the canonical entry point for future coding agents.

**Minimal fix:** Document authorized read-only V3 decoding and extraction, retaining prohibitions against writing/repacking, unsupported `0004.cdb` processing and game deployment.

## 4. Correctly implemented changes

### 4.1. Registry decoupling and duplicate guards — static PASS

| Property | Standalone export | Derived Master DB |
|---|---:|---:|
| Total specs | 39 | 34 |
| Standalone text tables | 38 | Not applicable |
| Standalone categories | 12 | Not applicable |
| Optional / required | 22 / 17 | Separate adapter policy |
| C2/C3 inherited specs | 21 | 21 |
| Additional specs | 18 Option A | 13 adapter-specific |
| Automatic Option A expansion into adapter | — | None |

The adapter builder uses `_PHASE_C2_C3_ANCHOR_SPECS`, not expanded `DEFAULT_ANCHOR_SPECS`. No duplicate logical names were identified in the production registries. Duplicate-name validation is invoked by resolver, export configuration and adapter construction before resolution.

**Evidence:** [`src/cdb_anchor_map.py:207–1236`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L207-L1236), [`3160–3694`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L3160-L3694).

### 4.2. Caravan navigator parity — static PASS

| Property | Standalone exporter | Master adapter |
|---|---|---|
| Occurrences | 1 | 1 |
| `optional` | `True` | `False` |
| Primary text anchor | `character_name` | `description` |
| `description` mapping | Present | Present |
| `character_name` mapping | Present | Present |
| `character_id` value anchors | Not required | Present |
| `voice_id` value anchors | Not required | Present |

The intended distinction between standalone extraction and MetadataCatalog compatibility is preserved.

**Evidence:** [`src/cdb_anchor_map.py:1165–1189`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L1165-L1189), [`3477–3512`](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/73ca6ffca78e53f33c46d4b55101cbd6633c7fb5/src/cdb_anchor_map.py#L3477-L3512).

### 4.3. Composite-PK ordering — static PASS for valid production specifications

| Table | Arity | Ordering policy | Verdict |
|---|---:|---|---|
| `room_unit_comments` | 4 | Existing physical order (`pk_columns=()`) | Preserved |
| `room_item_detail` | 2 | `room_item_id, level` | Pass |
| `unit_role_mastery_slot_data` | 2 | `slot_level, mastery_id` | Pass |

The canonical physical sequence is used by export `ORDER BY`, `entry_id` and `record_key`; the logical sequence is used in derived DDL and provenance.

For mastery slots, physical `(mastery_id, slot_level)` becomes canonical `(slot_level, mastery_id)`:

```text
record_key = slot_level=1,mastery_id=10101
entry_id   = unit_role_mastery_slot_data:1|10101:name
```

The mastery-slot spec is not part of the production 34-table adapter. Its derived-DDL test uses a custom registry, consistent with the decoupling decision. Existing synthetic and live-fixture test source contains explicit PK checks, but those tests were not executed independently.

### 4.4. CLI, presets and GUI — static PASS with disclosed exceptions

| Requirement | Result |
|---|---|
| CLI accepts `talent_knight`, `abyss_deep` | Pass |
| CLI `all` expands to 12 categories | Pass |
| Explicit legacy 4-category recipes | Pass |
| Explicit legacy 10-category recipes | Pass |
| Load without rewriting legacy preset | Supported by inspected regression test |
| New category round-trip | Supported by inspected regression test |
| Four-column, three-row grid | Pass |
| Select All / None propagation | Pass |
| Individual new category tooltips | Pass |
| Main export checkbox tooltip | Known author-disclosed P2 defect |
| Windows layout / clipping | UNVERIFIED |

The grid is built using `1 + idx // 4` for rows and `idx % 4` for columns:

| Column 1 | Column 2 | Column 3 | Column 4 |
|---|---|---|---|
| Homescreen | Guildhouse | Skill | Monster |
| Item | Equipment | EX Equipment | Furniture |
| Caravan | Profile / UI | Talent / Knight | Abyss / Deep |

A legacy recipe selecting Caravan still selects that category, but its contents now include seven logical tables instead of one. Category-selection compatibility is not byte-for-byte preservation of the historical export scope.

## 5. Test adequacy and safety gates

| Area | Inspected coverage | Missing adversarial case |
|---|---|---|
| Duplicate specs | Present | Existing destination preservation across entry points |
| Physical ownership | Present | Disjoint category selections; enrichment overlap |
| Dynamic grouping | Present | Undefined requested category; nonexistent required name |
| Canonical PK | Present | Malformed or duplicate explicit PK declarations |
| Adapter cache | Present | Schema-version-only corruption |
| Updater cache | Present | `.meta.json`-only fingerprint corruption |
| Offline cache | Insufficient | CDN failure with obsolete contract |
| Delta cache | Insufficient | Legacy provenance with valid DB hash |
| Presets | Present | Empty or invalid category selection |
| Japanese literals | Partial | Full agreed repository-scope scan |

### G-01–G-12 disposition

No newly introduced source-writing, game-deployment, asset-repacking or third-party mirror dependency was identified in the inspected changes. However, the complete authoritative gate definitions and corresponding execution paths were not exhaustively traced. G-07 CDB isolation and G-12 busy-state protection were not independently exercised end-to-end.

**Aggregate G-01–G-12 status: UNVERIFIED, not PASS.**

### Independent CI evidence

GitHub returned these completed successful workflows when queried for the pinned head:

- Python quality checks — success.
- Publish AI Code Slices Mirror — success.

Individual Windows and Ubuntu job logs were not independently inspected. The live `0003.cdb` acceptance suite was not independently rerun; exact row-count and full-parity claims remain author-reported.

## 6. Previously disclosed PR notes (separate from the 12 findings)

Retain the three existing P2 notes in the polish commit; they are not counted as independent additional findings above.

1. `src/ui/download_right_panel.py`: main export checkbox tooltip still lists ten categories and omits Talent / Knight and Abyss / Deep.
2. `IMPLEMENTATION_STATUS.md:27`: `Datamine.reset_database_cache()` should be `Dataminer.reset_database_cache()`. `docs/ledger/MASTER_DB.md:147`: 39 specs are not all optional (22 optional, 17 required); L162 lists only the old optional C3 tables.
3. `tests/test_cdb_anchor_map.py`: author-disclosed wrong `report["outcome"]` assertion instead of `rep_custom["outcome"]`; expand anchor-digest validation to typed `value_column_anchors` and the master-adapter registry. The precise test assertion location was not independently re-adjudicated in this review.

## 7. Recommended polish-commit acceptance checklist

- [ ] **P1-01:** Enforce current adapter contract in active Delta validation; preserve historical baseline semantics.
- [ ] **P1-02:** Close offline updater cache-validation bypass.
- [ ] **P1-03:** Reject undefined requested categories and unknown required names.
- [ ] **P1-04:** Enforce global ownership or formally adjudicate scoped ownership.
- [ ] **P2-01:** Validate both sidecars and schema-version consistency.
- [ ] **P2-02:** Correct degraded-singleton/twin verification semantics.
- [ ] **P2-03:** Validate explicit composite-PK declarations.
- [ ] **P2-04:** Adjudicate empty and invalid preset migration semantics.
- [ ] **P2-05:** Adjudicate absolute Japanese-literal policy and scan agreed scope.
- [ ] **P3-01–03:** Correct stale docs, test names and tooltips.
- [ ] **Existing P2 notes:** Resolve the three previously disclosed items.
- [ ] **QA:** Run adversarial regression tests, Windows/Ubuntu exact-head checks and live CDB acceptance.
- [ ] **Safety:** Establish G-01–G-12 evidence before declaring aggregate PASS.

Keep this a focused polish commit on the existing PR branch. Do not grow the production adapter beyond its 34-table compatibility registry. Do not begin the M-04B generic harvester as part of these fixes.

## 8. Final disposition

| Audit dimension | Disposition |
|---|---|
| Strategic M-04A architecture | Approved |
| 39/34 registry decoupling | Static PASS |
| Caravan navigator compatibility | Static PASS |
| Valid production composite-PK ordering | Static PASS |
| Global physical ownership | Changes required / policy adjudication |
| Dynamic category completeness | Changes required |
| End-to-end cache invalidation | Changes required |
| CLI and GUI category propagation | Static PASS with minor issues |
| Explicit legacy preset compatibility | Static PASS |
| Documentation synchronization | Changes required |
| G-01–G-12 runtime acceptance | UNVERIFIED |
| Merge authorization | **Not recommended** |

**REQUEST CHANGES. Keep PR #172 in draft.** The architecture is sound, but the invariants are not consistently enforced at all entry points. Resolve the gaps before promoting v1.0.118 or expanding discovery in M-04B.

### Limitations and disclosures

This is a Markdown transcription of the independent review, not a new audit or test execution. The original illustrative invalid category `unit` is corrected to `homescreen`; visual UI elements have been converted to Markdown tables and checklists. Severity assignments reflect independent judgment emphasizing silent completeness failures and stale-contract acceptance; not all findings are newly introduced regressions. External Option A anchor derivation, repository-wide Unicode cleanliness, live CDN extraction, Windows rendering, comprehensive gate coverage and individual CI job logs remain unverified. No repository files, branches, issues or PRs were modified.
