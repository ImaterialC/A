# Mimi Slice 3 · Five-Class Safety Wrapper, `_shadow_effect` Hardening & Lean Lexicon v1 verification report

**Verdict: PASS.** All gates green — disposable real-program CLI reconciliation, full-DB literal-group reconciliation, new regression file **28/28**, updated legacy preflight test, full suite **453/453**, scoped Ruff **0 errors**, `git diff --check` clean, and post-run SHA-256 + sidecar recheck confirms **zero mutation** of every live read-only input. Feature commit `1a9972f44b3d04da9c9659b04763e159f4b95864` was merged `--no-ff` into `main` as `6f6ce0eda0bb848d90a369a652de3cd6a91d449a` and pushed to `origin/main` (and `origin feat/slice3-five-class-safety-and-lexicon`).

- Repo: `ImaterialC/Leave-it-to-Mimi`
- Branch: `feat/slice3-five-class-safety-and-lexicon`, base `51f8aacefa262f69505fd65d6e81735863219775`
- Feature commit: `1a9972f44b3d04da9c9659b04763e159f4b95864` — 33 files, +1,647/−448 (19 `src/mimi/` files, new `config/mimi_lexicon.json`, 13 updated test files, new `tests/test_slice3_five_class_safety_and_lexicon.py`)
- Merge commit (`main`): `6f6ce0eda0bb848d90a369a652de3cd6a91d449a`
- Handoff: `ImaterialC/A@b46416fe47854d09f39d3f93e8514bf191892c59` (`Mimi/Reports/2026-12-26_MIMI_Slice3_FiveClass_Lexicon_Handoff.md`)
- Spec: `ImaterialC/A@77a93c83ad0bccad4288b082d38aa128175bd007` (`Mimi/Plans/2026-12-26_MIMI_Overhaul_Implementation_Plan_Draft_v1.md`); Frozen Control `ImaterialC/A@4b68aacbba37fb9ac79c7f8a25f589511ef6d781`

## Scope verified

Slice 3 delivers: (1) the five-class deterministic & regex safety wrapper — `Literal.rule_class` (fixed/numeric=2, entity=3, atom=4 via lexicon, chain=5 mining-only) with `RULE_VERSION = "literal:v2"` hash-bound provenance; (2) `_shadow_effect` hardening — unique complete segmentation against known names, 1–6 clauses per sentence, shared/repeated suffixes, supported actions only, structural LF, observed internal 6★ wrap; (3) `splitter.py`/`lookup_forms.py` `strip_lhs_newlines` parity via `effective_ksha`/`effective_lhs` on `NewlineStripConfig`; (4) curated `.NET` regex preflight (`patterns.py`/`codec.py`) — anchored `r:` rules only, exactly one bounded ASCII numeric capture, mandatory `verify_dotnet_regex` probe, corpus-collision and overlap denial, `sr:`/unscoped/static rejection; (5) lean `config/mimi_lexicon.json` v1 — 29 entries, 96 scoped forms, SHA-256 `39212227cfaee42bce01ced1ce7dd6b6b4f168c27e4121ed488b554d7ad26380`, fail-safe disable on malformed input; (6) ownership/codec/rescue/importer guard parity — reviewed-sibling-never-covers-unresolved-owner, deterministic-origin propagation denial, protected-row preservation, `literal:v2` dependency-drift bindings.

## Gate results

| Gate | Command / check | Result |
|---|---|---|
| AST invariants | `SCHEMA_VERSION == "2"` (`db/store.py`); `ops/protocol.py` zero `mimi.*` imports; `config/default_config.json` unchanged | PASS |
| Lexicon load | `load_lexicon()` on `config/mimi_lexicon.json` | PASS — 29 entries, 96 scoped forms, digest `39212227…26380` |
| Disposable CLI run | real `materialize-names` ×2, `split`, `mine-patterns`, staged `export`, `dispatch --status`, relocated-workspace `materialize-names` (missing glossary cache) inside `tempfile.TemporaryDirectory` | PASS — details below |
| Full-DB reconciliation | 73,484 baseline literal groups vs disposable copy | PASS — details below |
| New regression tests | `pytest tests/test_slice3_five_class_safety_and_lexicon.py` | **28 passed** |
| Updated preflight test | `test_pr4a_regex_and_templates.py::test_preflight_scope_and_known_dictionary` | PASS — fixed-regex denial + dynamic anchored `r:` positive |
| Full suite | `PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS="-p no:cacheprovider" py -3.12 -m pytest -q --tb=short` | **453 passed**, 0 failed (~77 s) |
| Scoped Ruff | `py -3.12 -m ruff check --no-cache` on all 19 changed `src/mimi/` files + 14 test files | 0 errors |
| Whitespace | `git diff --check` (+ `--cached` pre-commit) | clean (LF→CRLF notices only) |
| Live-input parity | SHA-256 + sidecar recheck post-run | **ZERO-MUTATION PASS** (below) |

## Disposable run detail (all scratch in `tempfile.TemporaryDirectory`)

Workspace: disposable copy of `data/mimi.db` + glossary + output roots (`D:\mimi_slice3_sddzfwwz`, TemporaryDirectory-style; deleted after use). Live `data/mimi.db` never opened for write.

| Step | rc | Elapsed | Peak RSS | Result |
|---|---|---|---|---|
| `status` | 0 | 5.11 s | 37.6 MB | baseline census OK |
| `materialize-names` (run 1) | 0 | 21.86 s | 452.1 MB | deterministic pass 1 |
| `materialize-names` (run 2) | 0 | 20.71 s | 452.1 MB | **idempotent** — tmp DB SHA-256 identical across runs (`fdaae351…c55dd`); live DB `7f8e2157…083f4` untouched |
| `split` | 0 | 26.85 s | 580.4 MB | workpacks planned (52+ batches) |
| `mine-patterns` | 0 | 53.89 s | 589.9 MB | 58 pending grammar hits, 45,201 families |
| `export --stage` | 5 (expected — conflicts present) | 33.37 s | 657.7 MB | run `run_20261226_200448_924969_000001`, outcome **`partial_success`**: 66,965 entries / 411 files staged, 3 isolated keys (`CONFLICT_UNRESOLVABLE` / `v4_manual_review_name_conflict`: アカ, アオ, 精霊), 0 codec skips, warning `Withheld 291 unverified deterministic translations for review.` |
| `dispatch --status` | 5 | 0.41 s | 31.8 MB | reflects open dispatch state |
| `materialize-names` (relocated workspace, missing verified glossary cache) | 0 | 28.1 s | 452.1 MB | safe coverage withholding — `catalog_unavailable` reason, no row corruption |

History preservation verified on the disposable DB: 17,745 `literal:v1` rows without EN hashes intact; 5,879 reviewed `glossary_v4_shadow_deterministic` name rows intact (8 name fields, 371 distinct stripped JP values); all 82 chains, 4 Shadow comments, and 14 Propeena stages present post-run.

## Full-DB reconciliation (73,484 baseline literal groups)

- **Group census:** 73,484 ACTIVE literal groups; 4,277 cross-field groups (unchanged before/after `effective_ksha` normalization — measures exposure, not proven conflicts).
- **Changed LHS values:** 1,822 rows — `equipment_data.description` 785, `unique_equipment_data.description` 375, `unit_data.comment` 362, `ex_equipment_data.description` 300. Exactly 1 row's `effective_ksha` differs from stored `key_collapsed_sha` (`unit_data.comment`, unit 191301); no group merge or split observed.
- **Shadow/music shared key (`エリスのシャドウ`):** 15 rows share one `key_collapsed_sha` — 8 `unit_enemy_data.unit_name` + 7 `seven_enemy_parameter.name` REVIEWED `glossary_v4_shadow_deterministic` ("Eris's Shadow"), plus `music_content.name` and `music_list.list_name` REVIEWED `worker_agent` ("Eris's Shadow"). Conservative denial confirmed: automatic Shadow coverage did not claim the music owners; music fields remain outside scope and keep their worker translation; final literal winner consistent across the key.
- **`match_literal` differential vs base `51f8aac`** (class histogram over matched rows): `{class 1: 14,325, class 2: 19,859, class 3: 1,048, class 4: 85}` — **+1,048 class-3 (entity) and +85 class-4 (atom) rows gained** via the lexicon; `shadow_effect` +4 gained / 1 retained-worker row unchanged.
- **Coverage losses — all accounted for, none unreviewed:** 8 `episode`, 20 `boss_emblem`, 2 `boss_kills` rows no longer match `match_literal` but remain REVIEWED in DB via `global_masterdb`/`worker_agent` (curated pattern-rule coverage; bosses still matched). No row lost its translation; losses are matcher-coverage only and consistent with the class-5-mining-only boundary.
- **Withheld reviews:** 291 unverified deterministic translations withheld at export for review (expected fail-safe); 2 `tdf_battle_effect.description` rows remain DRAFT `worker_agent` (not materialized — correct).
- **Relocated workspace:** missing verified glossary revision → `catalog_unavailable` withholds dependent generation; existing rows uncorrupted (verified on disposable copy).

## Live read-only inputs — pre/post SHA-256 (identical)

| Path | SHA-256 | Size | Sidecars |
|---|---|---|---|
| `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` | `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d` | 19,812,352 | none |
| `D:\Leave-it-to-Mimi\data\mimi.db` | `7f8e215784dac732bc01cd951f1a8482ad996dcc447b74dbbca0268956b083f4` | 380,547,072 | none |
| `D:\Leave-it-to-Mimi\data\mimi.db.pre_rescue_20261226T002636Z.bak` | `76a71ac1d06af481c2b5c9f7231b6d83817ac6b139b310fa0283a6494f69856f` | 377,532,416 | none |
| `D:\Leave-it-to-Mimi\data\skill_effects\state.json` | `fe9624778e42f834f2f6537fc9ea2ca134b5666a8c93e1c593769daefe7664d8` | 9,457,519 | none |
| `C:\[Gacha]\PriconneRe-TL\docs\glossary\` (14 files) | per-file SHA-256 set identical pre/post | — | n/a |

`workspace/`, `reports/`, `local_config.json`, `GlobalMasterData/`, `D:\Mimi\jobs\`, and `PriconneRe-TL` untouched by verification (pre-existing local `workspace/` modifications were not staged); all disposable work ran inside `tempfile.TemporaryDirectory` sandboxes.

## In-verification fixes (all trivial/mechanical or test-fixture alignment, authorized scope)

1. `tests/test_pr4a_regex_and_templates.py::test_preflight_scope_and_known_dictionary` — updated per new Slice 3 preflight contract: fixed regex over a reviewed key now denied; positive coverage retained with a genuinely dynamic anchored `r:` fixture.
2. `tests/test_slice3_five_class_safety_and_lexicon.py` (new, 28 tests) — cross-field/ownership parity, five-class rules, `_shadow_effect` 1–6 clause segmentation + 6★ wrap, lexicon atoms (positive + near-miss each), fail-safe disable, malformed metadata, failed base, `literal:v2` drift bindings, curated `.NET` preflight negatives (overlap, unmanaged collision, `sr:`/unscoped/static rejection, zero residual JP).
3. Test-fixture `rule_view_data` shape — `MaterializationContext._catalog` now requires `{"entries": [...]}`; updated stub `ActiveGlossaryV4` fixtures across 11 test files (`test_export_routing_and_indexing`, `test_kyouka_v3_provenance_and_pks`, `test_pr3_events_and_raids`, `test_pr4a_regex_and_templates`, `test_pr4b_minigames_and_final_capture`, `test_pr5a_bossdesc_formatter`, `test_pr7b_live_health`, `test_pr9_full_backlog_dispatch`, `test_slice1_mine_patterns`, `test_slice2a_host_export`, `test_pr5a` helper).
4. `tests/test_boss_desc_alignment.py` — realistic `source_sha256` (SHA-256 of JP) in fixtures; `tests/test_kyouka_v3_provenance_and_pks.py` — pass stub glossary into `MaterializationContext`.
5. `tests/test_remote_rescue_and_guards.py` — shared-key split expectation updated to Slice 3 semantics (reviewed sibling no longer covers an unresolved owner → both owners packed); rescue materialization fixture stubs verified-empty catalog; shared-key propagation donor origin adjusted to non-deterministic so the propagation path stays covered.
6. Ruff auto-fixes (import order, unused vars) in touched files.

No production-logic rewrites were required; no genuine `src/` bugs found — the uncommitted Slice 3 implementation verified clean as delivered.

## Commits

- Feature: `1a9972f44b3d04da9c9659b04763e159f4b95864` on `feat/slice3-five-class-safety-and-lexicon` (pushed)
- Merge: `6f6ce0eda0bb848d90a369a652de3cd6a91d449a` on `main` (pushed; local checkout left cleanly on `main`)
