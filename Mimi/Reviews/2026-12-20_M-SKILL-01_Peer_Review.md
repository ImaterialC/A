# Peer Review — M-SKILL-01 Implementation Plan and Lead Review

- **Date:** 2026-12-20
- **Reviewer:** Peer review against pinned trees (read-only)
- **Verdict:** **SLICE 0 MAY START. DO NOT TREAT THE LEAD REVIEW'S "READY" AS COVERING SLICES 1–3.**
- **Reviewed plan:** `Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md` (`ImaterialC/A@12663f65`)
- **Reviewed lead review:** `Mimi/Reviews/2026-12-20_M-SKILL-01_Plan_Review.md` (`ImaterialC/A@e73f38e3`)
- **Wishlist checked, not executed:** `Mimi/Plans/2026-12-20_M-OPS-01_Worker_Ecosystem_And_SkillEffect_Wishlist.md` (`ImaterialC/A@4b118881`)
- **Code pins:** Kyouka `266ad448` (v1.0.122), Mimi plan pin `4af4b525`, Mimi `main` now `69dbbcf` (PR #16), references `PriconneRe-TL@4f1d8d28`
- **Not done:** no test run, no `0003.cdb` rebuild, no live client. The 46-column census was not re-executed. Findings below are from the pinned source and the twelve reference rules.

The implementation plan is aimed at the right artifact: one XUAT lookup string per skill popup, numbers from MasterDB, legacy files left in place. The lead review's slice order is the right direction. Its **READY** stamp is too wide, and one of its operational caveats is already stale.

---

## What holds up

- Current derived output really is 5 action slots and 3 `action_value` fields. Anchors for `action_1..5`, `depend_action_1..2`, and `action_value_1..3` are the only ones present (`cdb_anchor_map.py` skill extras around the `skill_data` / `skill_action` dicts). `skill_cast_time`, `skill_area_width`, `target_range`, `target_area`, and `target_count` are already mapped. Slice 0 is an anchor expansion, not a new CDB parser.
- `ADAPTER_SCHEMA_VERSION` is `2` (`cdb_master_adapter.py`). `compute_adapter_contract_sha256()` hashes that version plus every anchor, including `value_column_anchors`. `_can_reuse_existing()` refuses a DB whose recorded contract does not match. Adding 46 anchors invalidates the old derived DB by itself. Do **not** bump `ADAPTER_SCHEMA_VERSION` only to force a rebuild.
- Anchor resolution fails closed on zero or multiple winners (`cdb_anchor_map.py` value-column loop, `required_hits = max(spec.min_anchor_hits, len(anchor_map))`). A required-table failure is raised before `os.replace` of the derived DB (`cdb_master_adapter.py` `build_derived_master_db`). The previous healthy DB stays put. That part of the plan is already the code's behavior.
- NULL and integer 0 do not hash the same. `_normalize_anchor_scalar(None)` is the string `None`, not `0`. Anchor authors must call `anchor_digest_value`. A census that coerces NULL to 0 will pick the wrong physical column.
- Mimi `SCHEMA_VERSION = "2"` lives in `src/mimi/db/store.py`. Skill popups, audit JSON, and a later merge journal should stay out of that schema. The lead review is right about this.
- The twelve reference rules are real: three anchored `r:"^...$"` lines in each of KururuX, DaringTact, AlmondEye, and GoldenShip. All twelve use `►`. Eight of the twelve contain fourteen `\n\n` sequences in total. Six carry `Cast time: 1.05s.` The plan's formatting census matches the files.
- `build_skill_action_regex()` is explicitly single-row. `ops/manifest.py` rejects `include_skill_action_regex`. `check_answer()` demands one English string, a placeholder multiset, and the same `\n` count as the Japanese. A whole-popup job cannot be smuggled through the ordinary response checker. A distinct job type is justified. A second transport is not.
- Wishlist `master_cdb_derived.db` is labeled TruthVersion `10071800` with SHA-256 `5cbca361…`. The implementation plan corrects that SHA to `10071810` and assigns `10071800` / `63e814c8…` to the older `master.db`. Keep the plan's correction. Do not "fix" it back to the wishlist label.

The line ranges the plan cites from Kyouka `9a9b0fa4` (`cdb_anchor_map.py` ~1722–1779 and `cdb_master_adapter.py` ~157–225) still land on the value-column resolver and the contract hash at `266ad448`. Pin execution to `266ad448` anyway. `ROADMAP.md` still describes `9a9b0fa4` as main and v1.0.122 as proposed; that release is already the checked-out commit.

---

## Findings

### F-01 — P1. Slice 0 is not inert for today's Mimi

Kyouka writes derived columns as primary key, then `sorted(logical_name)` (`cdb_master_adapter.py`, `_copy_resolved_tables_to_derived`). `action_1..5` sort in numeric order. `action_10` sorts **before** `action_2`. The same split hits `depend_action_*` and `main_skill_10` vs `main_skill_2`. Do not "fix" this by changing global `sorted()` in Slice 0. That reshuffles every table's `CREATE TABLE` and every derived-DB hash, which is a much larger contract change than 46 skill columns.

Mimi already consumes whatever columns match these regexes (`relations.py`):

```text
_SKILL_COL_RE  = union_burst | *_skill_<digits|evolution|revolution>
_ACTION_COL_RE = (depend_)?action_<digits>
```

`_ingest_skill_actions()` unions every match into `action_owners` / `action_skills`, which are **sets**. `_ingest_unit_skill_table()` appends slot names in `PRAGMA table_info` order, which will be the lexicographic order above. There is no numeric ordinal and no separation of `depend_action_*`.

`skill_data.name` and `skill_data.description` are ordinary literal fields. They are not behind `include_skill_action_regex`. Newly mapped `main_skill_5..10` (and the other new unit slots) will attach previously unowned skill rows to playable units on the next extract. Those names and descriptions will move in the ordinary Skills export.

`extractor.py` downgrades `skill_action_regex` to `literal` when the description has no `{n}` placeholder. Placeholder-free text from `action_6..20` or `depend_action_*` therefore enters the **normal** literal pipeline even while the regex flag stays off. Descriptions that do contain `{n}` stay gated. The leak is the fixed clauses, which are exactly the clauses the reference regexes treat as literals inside one popup, not as their own `jp=en` lines.

`ref_master_db_path` defaults to empty (`default_config.json`). If a workspace still points it at older `master.db` (`10071800`), `_ingest_*` unions that snapshot into the same sets. The plan says the older DB is research-only. The code will not enforce that.

**Slice 0 exit, operational:** rebuild the derived DB in Kyouka, but do not point the Mimi production workspace at it until Slice 1 has an explicit column policy. Record the old derived SHA `5cbca361…` as the last DB current Mimi is allowed to extract. Do not add a second resolver or a new fingerprint field.

### F-02 — P1. "Unique across the whole column" is not what the adapter checks

The plan's census compared entire columns, in primary-key order, on both physical copies. The runtime matcher does not. It accepts the first unmapped physical column whose digest hits **every** configured anchor key, usually three rows. A column can be unique over the full table and still collide on a bad triple. The other direction is also true: three early-game zeros can match several sparse slots, and the resolver then either fails the **entire** required `skill_data` / `skill_action` build (good) or, if only one leftover column still matches, binds the wrong one (bad).

`min_anchor_hits` defaults to 2, but `required_hits` is also `len(anchor_map)`. Supply three digests and all three must hit. Supply one and the match can never succeed. Compute digests with `anchor_digest_value` so NULL stays `None`.

Twin handling is weaker than the plan's wording. Divergent twin row counts or mapped-column digests fail the table. **A single matching twin is only a warning** (`expected 2 twin copies` in `resolve_cdb_anchor_map`). The build still passes. Slice 0 tests have to assert `twin_count == 2` and equal full-column payloads for these 46 logical names. Do not change the global "one twin is a warning" policy for every other table in this slice.

One bad new anchor fails the whole official derived build, not just skill export, and leaves the previous DB in place. That is the correct fail-closed behavior and it means a brittle sparse anchor blocks every later Kyouka master refresh. Prefer stable early-game rows that still discriminate, then prove them by running `resolve_cdb_anchor_map` on the fixture. A spreadsheet of full-column uniqueness is not an acceptance test.

The 13 all-zero unit slots must stay unmapped. Add a regression where one of those slots becomes non-zero on a non-anchor row and the build still refuses to guess a name.

### F-03 — P1. M-09 is not a Slice 0 blocker. The lead review's Mimi caveat is stale.

`ROADMAP.md` at `266ad448` still lists M-09 first: split `cdb_anchor_map.py` so specs are not mixed with the resolver, and do not add major GUI tabs before that. Slice 0 is not a GUI tab. The spec split has **not** landed; anchors are still in the monolith. No M-09 module exists to target. Landing a compact anchor addition on `266ad448` and rebasing M-09 onto it is the smaller churn. Starting the split and the 46 columns in parallel is the failure mode. Do not wait for a refactor that has not started, and do not edit `cdb_anchor_map.py` on two branches.

Separately, the lead review says Leave-it-to-Mimi `origin/main` is `4af4b525` and that local M-OPS-01 is unpublished. As of this review, `main` is `69dbbcf` (`M-OPS-01` PR #16). Among the skill-adjacent paths, that commit changes `src/mimi/ops/protocol.py` and `src/mimi/ops/manifest.py` only. Relations, patterns, codec, exporter, simulator, and archiver match the plan pin. Slice 0 can stay inside Kyouka. Any Mimi slice that touches `ops/` must branch from `69dbbcf`, not from `4af4b525`, or it will revert the agent job-dir work.

On `69dbbcf`, agent checkpoints still allow only the bound fields plus `en` or `hold`. `save` / `save-pack` reject any other shape. A skill group payload does not fit the ordinary agent path even after the newline check is bypassed. Slice 2 has to extend that checkpoint on purpose. It should not invent a side channel.

### F-04 — P1. The whole popup is the plugin's detail list, not every CDB text column

`docs/ledger/PLUGINS_AND_SKILL_HOOKS.md` is more specific than the plan. Verified IL for `SkillTextStorePatch.Prefix`:

- Walk `_detailTextList`.
- On exact `スキル効果`, set `counter = 1` and `groupFlag = 1`.
- `counter <= 2`: keep that tuple as its own plate.
- `counter > 2`: `String.Concat` onto the previous kept plate, **no delimiter**, and remove the tuple.

`SkillPopupPatch` then strips U+3000 and does not strip CR/LF. `SkillTranslationPatch` tries the original string, then retries with LF removed and CR kept. It does **not** retry when the text contains U+203B or `[`. Neither plugin reads MasterDB. `level_up_disp` is not on this path. Harmony re-entry on the second translate call is still unverified.

The twelve regexes start at effect clauses (`範囲内の敵に…`, `自分が物理攻撃力アップ状態…`). They do not start at the skill name. The `##UB##` / `##S1##` prose lines are a different surface. DaringTact's UB prose says the action pattern changes below 30 seconds; the UB **regex does not contain that branch**. GoldenShip's UB regex requires the 30-second, sub-30-second, and sub-10-second clause headers in **one** string. Those two files do not encode "conditionals" the same way. Concatenating every non-empty `skill_action.description` in slot order, or every `depend_action`, will not reproduce these keys.

**Slice 1's first exit, before any English writer:** for each of the 12 rules, show the ordered tuples that survive the counter/`スキル効果` rule, the LF-stripped lookup, and a full match of the **reference** pattern against that lookup. Map each `(\d+)` group to one action occurrence and one placeholder. If a reference cannot be produced, hold that skill. Do not retune the assembler until the regex matches and call that a pass. That test is circular.

`build_skill_action_regex()` keys captures by the placeholder **digits** (`idx_to_group[part]`). A second `{0}` in the same string becomes a backreference. Akari `1137002` (two actions, each with `{0}`) will be wrong if Slice 1 "extends" this function by concatenation. Key captures by `(occurrence_id, local_index)`. Only a repeated token inside one occurrence backreferences. A group-level multiset check is what `check_answer()` already does, and it allows attack and defense values to swap.

### F-05 — P1. The twelve rules are lookup fixtures, not a byte-identical English spec

| Choice in the files | What a naive compiler will get wrong |
| --- | --- |
| Capture is `(\d+)` | `SKILL_NUMBER_CAPTURE` also matches fullwidth digits, signs, grouped commas, and decimals (`patterns.py`). Wider is not equivalent. Keep the wide class only where a sample proves the client emits that form. |
| Replacement uses `$1`, not `${1}` | Current builder emits `${n}`, which is the right **.NET** fix for `$10` vs `${1}0`. None of the 12 has a capture next to a digit, so both spellings can render the same. Prove that with `Regex.Replace` on the serialized line. Do not fail the golden file for using `$1`. |
| Literals stay literals | Fullwidth `２回` / `９`, ASCII `30` / `100` / `99`, fullwidth `％` in AlmondEye and GoldenShip, ASCII `%` in DaringTact. Do not fold width or percent signs. A fixed number is not a capture. |
| Cast time is English-only | It is never in the Japanese pattern. The six cast lines are all `1.05s`. No reference prints `Cast time: 0s`. Omit zero until a live sample says otherwise. |
| Duration is not "value 4 in seconds" for every row | AlmondEye S1 says `12.5s` on the field and the two field debuffs. An integer seconds column cannot store 12.5 without a reviewed scale. DaringTact's 18 and 12 do not set that scale. |
| Radius is not one field | Plan's own note: AlmondEye radius 300 with skill width 0, value 7 on type 36 and value 5 on type 38. GoldenShip S1 writes `within 300 range` on some bullets and `within range` on the sibling crit bullet. A deterministic annotator that always inserts 300 will **disagree** with the golden English. That disagreement is correct. Do not freeze the inconsistency into a test. |
| Breaks are not "two newlines per arrow" | `\n\n` sits **before** a condition header. The header itself is not a `►` line (`If self has P.ATK Up:`). Bullets under that header are single-separated. The first section often has no leading double break. AI may mark the boundary. Mimi should insert the blank line before the header, not between the header and its first bullet, and only when the boundary was actually approved. |

Metadata table: one row per `(action_type, subtype/class/detail constraint) → field, scale, unit, label`, with a citation into a reference or a live sample. Unknown combination, NULL, and verified 0 are three different outcomes. Omit the phrase and record why. Do not attach one duration to a group whose members disagree.

`.NET` proof has to be match **and** replacement, not `verify_dotnet_regex()`. That helper only constructs `Regex` via PowerShell (`codec.py`). The builder then `re.fullmatch`es a synthetic sample in Python. Serialize with `format_xuat_regex_line`, parse with the codec, then `Regex.Replace` two unequal value sets. Missing runtime is `UNVERIFIED`, not pass. Include a near-miss, a literal `$`, `${1}` next to a digit, group 10, CR kept, LF stripped, U+3000 stripped. Do not build a general regex-intersection solver. The simulator already records identical pattern strings (`registered_regexes`, first seen wins) and does not apply them.

Load order matters for the pilot. The simulator sorts full paths descending, ordinal case-insensitive, and registers the first copy of a pattern (`simulator.py`). `Text/Character/...` sorts **before** `Text/0_MasterDB/SkillEffects/...`, so an identical legacy pattern wins and the new file is the blocked duplicate. Different patterns both stay registered; the simulator will not tell you which one the client tries first. An in-game pilot that leaves the legacy line loaded does not prove the new rule. The isolated pilot tree has to drop or not load that legacy line. Production retirement stays manual, after that evidence.

### F-06 — P2. Export and merge are real, but the lead review sequences them backwards

`compute_managed_orphans()` prunes managed paths under `0_MasterDB/` that are absent from the plan (`exporter.py`). Staging does `shutil.rmtree` on `staging_dir/0_MasterDB` before writing. `--apply` rejects category/unit filters. Two separate stage passes, or a skill-only plan followed by an ordinary apply, will delete the other tree or retire its managed files.

Ship one combined ordinary-plus-skill plan, or isolated stage roots plus an explicit compose step. Tag managed scope (`ordinary`, `skill_effects`, `shared_skill`). Orphan cleanup may delete only the scope being refreshed. Shared rules stay while any owner remains. A `--unit` preview may limit **output**; the shared-wording census still has to see every playable popup in the snapshot. Same normalized lookup and same capture binding and same meaning: one rule, omit only the annotation fields that disagree. Different binding or different English: hold. Do not drop a number to force a share.

`undo_run()` is LIFO over archive manifests, with destination hashes and single-file section restores (`archiver.py`). It is not a two-path merge transaction. The wishlist does ask for Merge/Split/Undo `.bat` files. That is owner scope, not a reason to build a second journal before a dedicated file has been piloted. Dedicated files, combined staging, and the audit pack are enough for the first export slice. If merge is approved later, snapshot both paths as bytes (BOM, CRLF, final newline) **before** any `write_text(..., newline="\n")`. The exporter's text writer normalizes newlines. A split that "restores" through that writer cannot be byte-identical. Refuse one-sided undo and refuse if either path drifted.

Filename `0_MasterDB/SkillEffects/<stem>Skill_<unitId>.txt` is fine. Collisions are Windows case-fold and reserved characters, not a new naming scheme. Parentheses in `Akari(Angel)` are legal. Keep private audit JSON out of the Text tree.

---

## AI grouping vs Mimi rendering

The boundary in the plan is right. Make the protocol smaller than the lead review's slice 2 wording suggests.

Mimi, before the worker is called: ordered occurrence ids, clause ids, opaque token ids, DB snapshot, glossary digest. Raw Japanese stays in the private pack.

Worker returns only: ordered groups, the source clause ids in each group, English with those token ids still in place, and an optional condition-boundary flag **between** groups. No regex, no `$` / `${}`, no arrows, no newline choreography, no cast time, no duration, no radius, no file path.

Reject: unknown, missing, or repeated clause id; token moved to a different source clause (not merely a different group total); a number that was not a token; XUAT syntax; a condition boundary that does not sit on a group edge; a stale snapshot or glossary digest.

Mimi, after accept: `►` on effect lines, one `\n` inside a group, `\n\n` only before an approved condition header, annotations only from the reviewed table. Structural acceptance is not a meaning review. The 12 references and the Akari pilot are still human-reviewed.

Do not weaken `check_answer()` to make this fit. Ordinary jobs keep newline equality and the `en`/`hold` checkpoint.

---

## Slice order

| Slice | Repo / parent | Do | Stop when |
| --- | --- | --- | --- |
| **0** | Kyouka `266ad448` | Add the 46 anchors. Leave the 13 slots unnamed. Do not bump `ADAPTER_SCHEMA_VERSION`. Do not change `sorted()` column order or the global one-twin warning. | Resolver accepts both twins; full mapped columns match the census on the fixture, including rows that were not anchors; NULL is not 0; contract hash changes; a failed required anchor leaves the previous DB byte-identical; `twin_count == 2`. Mimi workspace stays on derived SHA `5cbca361…`. |
| **1a** | Mimi `69dbbcf` | Ordered occurrences from logical columns in numeric order. `depend_action_*` and `level_up_disp` stay out of the lookup until a trace puts them in. No `ref_master` union. Assemble the key with the verified plate rule. | Each of the 12 **reference patterns** full-matches the assembled, LF-stripped, U+3000-stripped key, and each capture maps to the right occurrence. Unproven skills are HELD. No English emitter yet. |
| **1b** | Mimi `69dbbcf` | Whole-popup compiler and offline .NET replace. Small metadata table. | Serialized rules round-trip through the codec. Two unequal value sets. Akari `1137002` does not alias its two `{0}` captures. Unknown type/NULL/0 stay distinct. 12.5s and radius-300 are either mapped with a cited scale or omitted. No deploy. |
| **2** | Mimi `69dbbcf` `ops/` | `job_type` on the existing pack/response/agent checkpoint. | Ordinary `en` jobs unchanged. Skill payload rejected unless clause and token binding holds, including swapped tokens. One reviewed smoke job. |
| **3** | Mimi `69dbbcf` | Dedicated skill files, shared file, one combined stage plan, scoped orphans, audit pack. | No legacy writes. Ordinary and skill staging do not delete each other. Simulator shows identical-pattern clashes with `Character/*.txt`. Merge/Split/Undo is a later slice if the owner still wants it after the pilot. |

Slice 1 in the lead review bundles assembly, metadata, the compiler, .NET, and the 12 rules into one exit. That is how a hand-fitted regex gets marked as proof of the CDB mapping. Split 1a from 1b. Everything else in the four-slice sketch can stay.

---

## Over-engineering to refuse

- A manual fingerprint bump, a new adapter schema version, or a runtime full-table scan on every refresh. One fixture that compares full columns is enough.
- Rewriting Kyouka column order, or starting M-09 inside Slice 0.
- A parallel worker framework, a new DB schema, or a regex-overlap theorem prover.
- Byte-matching the twelve English lines, including their `$1` spelling, mixed `%` / `％`, and the GoldenShip lines that drop `300`.
- A merge WAL before dedicated files have been loaded in a tree where the legacy rule is absent.
- Treating `action_value_4` as seconds and `target_range` / `skill_area_width` / value 5 / value 7 as interchangeable radius.

---

## Recommendation

**Approve Slice 0** on Kyouka `266ad448` with the test gates in the table. Tell anyone running Mimi not to switch derived DBs yet.

**Change the lead verdict** from READY to **READY FOR SLICE 0 ONLY**. Slices 1a and 1b are the correctness core (plate assembly, occurrence identity, metadata scale, real .NET replace). Slice 2 rides the post-#16 protocol. Slice 3 stops at dedicated files. Merge stays on the wishlist until a pilot shows the extra files are not enough.

## Sources

- Plan `12663f655ef831b54d267d123358bc1ea669ed3a`, lead review `e73f38e388bc0a23bb284e64dd2c40e526fd31db`, wishlist `4b118881dbd12c757237ee367a66d183694e1c76`
- Kyouka `266ad448a62965ab39aa3a31ab85f1730578c20d`: `src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`, `ROADMAP.md`
- Mimi `4af4b5257686c7dbc168a7cbd7e2c23489efbfab`: `src/mimi/extract/relations.py`, `src/mimi/extract/extractor.py`, `src/mimi/xuat/patterns.py`, `src/mimi/xuat/codec.py`, `src/mimi/xuat/exporter.py`, `src/mimi/xuat/simulator.py`, `src/mimi/xuat/archiver.py`, `src/mimi/ops/protocol.py`, `src/mimi/ops/manifest.py`, `src/mimi/db/store.py`, `docs/ledger/PLUGINS_AND_SKILL_HOOKS.md`, `config/extraction_schema.json`, `config/default_config.json`
- Mimi `main` `69dbbcf5aaaada0bc4cc6243683baebeef280aba` diff of `ops/protocol.py` and `ops/manifest.py` (PR #16)
- References at `4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5`: `Character/KururuX.txt`, `DaringTact.txt`, `AlmondEye.txt`, `GoldenShip.txt`
