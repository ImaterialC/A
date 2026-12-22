# Story Cast Metadata and Glossary v4 Audit

Date: 2026-12-23 (UTC)

## Scope and pinned inputs

- PriconneRe-TL target: `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (`master` target supplied by requester); the local object exists. Its glossary tree is `52cec857e57f5665a72448cc8c3e17b201db7960`. The owner checkout was at that glossary tree, not the requested commit, and had 133 pre-existing unstaged deletions. It was not changed. Checks below used an archive of the exact target commit in a system temporary directory.
- `master_cdb_derived.db`: SHA-256 `5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`, matching the supplied reference.
- UnityPy emitted a fallback Unity-version warning; the app loader selected `2021.3.20f1`. All bundle reads were through `core.bundle_io.load_bundle_story_with_fingerprint`; no bundle save function was called.

## Acceptance Check 1: local contract checks

Commands used Python 3.12, `-B`, and `PYTHONUTF8=1`, from an exact commit archive.

| Check | Result |
|---|---|
| `py -3.12 -B -m unittest discover -s tools/glossary` | PASS, 89 tests, 1 skipped |
| `py -3.12 -B -m unittest discover -s .github/scripts` | PASS, 22 tests |
| `py -3.12 -B tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db <DB>` | FAIL, 1 error, 0 warnings. Structural validation printed `Validation PASSED: 442 entries, 167 voices, 10 honorific slots`; supported-data path then reported duplicate JSON key `schema_version` and rejected `guardrails.forbidden_rhs_patterns` because it expected exactly the fixed TL_NOTE_LEAK rule. It also printed deliberately exercised history-checker error/review diagnostics from validation fixtures. DB checked. |
| `py -3.12 -B -m tools.glossary.measure_context <DB>` | UNVERIFIED: `ModuleNotFoundError: tiktoken` |
| `py -3.12 -B -m unittest tools.glossary.test_v4` | PASS, 17 tests |
| `py -3.12 -B tools/glossary/test_conformance.py` | PASS, 4 tests, 1 skipped |

Running `test_v4.py` directly as a script fails to import package `tools`; module invocation is the valid form. Running `test_conformance.py` as a module fails because its local import expects the script directory on `sys.path`; direct-script invocation is the valid form.

`units.resolve(DB)` completed read-only: 465 units, 470 comment sources, 10 comment-member sets, 0 unresolved sources, 0 unresolved dialogue units, 0 unresolved targets, 0 unknown suffixes, 0 missing guidance. Requested spot checks:

| Unit ID | Owner entry | Display | Reason |
|---|---:|---|---|
| 113201 | 1055 | Anna (Summer) | variant |
| 131001 | 1108 | Maho (Dream Park) | variant |
| 138201 | 1013 | Nephi Nela (Kimenbushin) | variant |
| 135901 | 1077 | Satsuki | reference |
| 112501 | 1191 | Rin (Deremas) | reference |
| 139301 | 1192 | Maho (GuP) | reference |

## Acceptance Check 2: real bundle evidence

Counts below are record/box counts from the loaded bundle. `vo_records` counts records with an argument beginning `vo_`. `unit IDs` are numeric tokens found in `chara`, `bust`, and `face` arguments; these include visual/effect IDs as well as character IDs, so numeric presence alone is not identity proof. `print` speaker counts include line/segment records, not unique dialogue boxes.

| Bundle | Records / boxes | `print` speakers (count) | `vo_` records | observed unit IDs |
|---|---:|---|---:|---|
| 1132001 Anna Summer | 780 / 45 | ナレーション 6; シュテッヒパルム 154; おじさん 51 | 42 | 113211, 501050 |
| 1310001 Maho Dream Park | 1894 / 107 | ナレーション 9; マホ 481; staff 1–5 (34); おばけ役 1; サーカス団の団長 22; 団員 3; 客1–2 (10) | 102 | 131011 plus visual IDs |
| 1382001 Nephi Nela | 1454 / 81 | ナレーション 12; ネフィ＝ネラ 240; ミーア 70; merchants/creatures/NPCs (74) | 68 | 138211, 138212, 129711 plus visual IDs |
| 1359001 Satsuki | 960 / 56 | ナレーション 10; サツキ 115; named-role NPCs; 観光客？ 13; ？？？ 4 | 51 | 135912 plus visual IDs |
| 1419001 Kururu Christmas | 1022 / 61 | クルル 89; ミミ・イロハ 3; イロハ 22; ミミ 27; ヒーローさん？ 26; NPCs | 59 | 141911, 142011, 142111 plus visual IDs |
| 1393001 Maho GuP | 1546 / 88 | ナレーション 8; マホ 397; 魔物 1 | 83 | 139311, 139312, 101011 plus visual IDs |
| 1392001 Miho GuP | 1825 / 107 | ミホ 265; ペコリーヌ 91; ミホ・ペコリーヌ 1; ペコリーヌ・アヤネ 1; アヤネ 25; ？？？ 5; other labels | 95 | 139211, 139212, 139412 plus visual IDs |
| 1125001 Rin Shibuya | 1268 / 67 | リン 122; ミオ 15; NPC labels | 62 | 112511, 112611 plus visual IDs |
| 1124001 Uzuki | 1028 / 56 | ウヅキ 133; リン 12; NPC labels | 54 | 112411, 112511 plus visual IDs |
| 1126001 Mio | 917 / 58 | ミオ 143; ウヅキ 19; リン 11; NPC labels | 56 | 112411, 112511, 112611 plus visual IDs |
| sample 7023000 | 474 / 33 | ヒヨリ 67; マツリ 65; ？？？ 1; ナレーション 4 | 31 | 100111, 100511 plus visual IDs |

The 80 bundle initial probe was lexically biased to prefix `0` and is not used as diverse coverage. A subsequent stratified census attempted 8 bundle files per available first-digit prefix and loaded all 72: prefixes 0–7 and 9 each loaded 8/8; prefix 8 had zero `.unity3d` files. The census establishes parser throughput and broad format coverage, not complete corpus identity resolution. Bundle family coverage includes all five requested seasonal/bond examples, all five requested crossover/sibling IDs, and the supplied sample.

### Empirical attribution findings

- `print` (ID 6) carries speaker label in `args[0]` and text in `args[1]`; these labels are the only direct line-level speaker signal in the inspected projection. `StoryDocument` groups adjacent same-speaker print segments into boxes, while records remain authoritative.
- `voice` (ID 9) and voice-bearing `touch` (ID 12) provide `vo_...` cues. Observed IDs are story-local sequential clip IDs (`vo_adv_<story>_<index>`), not character IDs. They cannot independently name a speaker.
- `chara` (ID 3), `bust` (ID 45), `face` (ID 5) can carry actor/unit-like numeric IDs, but records show multiple simultaneous on-screen actors, NPC/effect IDs, and IDs distinct from the corresponding seasonal card. Example: 1132001’s character display uses 113211, while v4 card identity is 113201. In mixed/crossover cases multiple variants coexist. These commands are useful cast evidence, not deterministic per-line speaker attribution.
- `choice` (ID 91) is a control-flow/UI choice command; no `choice` command occurred in these sampled bond scripts. Do not treat its option text as a spoken line. `tag` (ID 35) is narration/no-speaker in AST projection; these bundles had zero `tag` commands, and narration appeared as the literal print label ナレーション. The app metadata extractor reads command IDs 0/1/32 as title/summary/subtitle. Box 0 is represented by those records and must not be conflated with dialogue attribution.
- Exact/near character labels resolve in many cases, but labels with role suffixes or punctuation are not automatically glossary identities. `シュテッヒパルム` is present as nickname entry 2018 for entity 1055 (Stechpalm), matching 1132001’s speaker. `ネフィ＝ネラ`, seasonal-qualified Maho/Rin and other canonical labels match characters entries. `ヒーローさん` is a nickname with `speaker_hint=Kururu` (entry 2011); observed `ヒーローさん？` is a distinct uncertain surface and cannot be blindly normalized. `？？？`, `観光客？`, anonymous staff/merchant/ghost labels, and composite `ミミ・イロハ` / `ミホ・ペコリーヌ` / `ペコリーヌ・アヤネ` require explicit review or group modeling; surface text alone does not select one speaker. Narration has no character identity. `ミミ` and `イロハ` occur separately in Kururu story and are independently attributable; composite label is not equivalent to either.
- Rin/Maho crossover labels must remain qualified: unit resolver distinguishes Rin (Deremas) owner 1191/unit 112501 from base Rin and Maho (GuP) owner 1192/unit 139301 from base Maho. 1124/1125/1126 bundles show Rin, Uzuki, Mio labels together and visual IDs for all three; neighboring line/cast presence is not speaker evidence.
- Exact standard-character label hit rates were not claimed: this pass records label occurrences and concrete examples, but did not run an exhaustive normalization/alias scorer over every distinct speaker string. Rates are therefore UNVERIFIED.

### Assignment vs Misora Story CLI v2 facts

Pinned `Assignment.add` always passes source through `GlossaryPlaceholderEngine.substitute` and stores `sub.masked_jp`; it has no unmasked-mode switch. `payload()` emits only nonempty prompt sections, excluding original sources, restoration ledger and local audit state. `finish()` validates the original key, nonempty one-line value, placeholder restoration, protected spans and structured token counts for UI/profile/unit-name contexts; it returns `hold` on invalid or changed content and reports soft/avoid/caution flags. `fix_name()` only authorizes a narrow whole-literal avatar-name correction and returns the previous spelling as `before`; otherwise it returns a review flag.

`Assignment.add` accepts one source string per line ID; it has no segment list/split-preservation contract. A caller can create separate assignments per segment, but must own stitching and identity. No NGUI-specific `[rub:...]` behavior is provided here beyond whatever generic glossary protected-span rules do; do not assume Misora’s ruby-pair contract. `{0}` / `{playername}` are not handled as a dedicated Assignment token protocol in this method. Box 0 metadata is outside its line API. Gaps are retained locally as `self.gaps`; there is no automatic resolution. Holds/flags are returned from `finish` for caller handling, and caller must keep source keys and ledgers local. This differs from Misora’s story packet workflow, which explicitly carries box/segment addresses and metadata at the adapter layer.

## UNVERIFIED boundaries

- No full-prefix-8 corpus exists locally in the scanned story bundle directory; no conclusion about prefix 8 formats.
- No exhaustive speaker-label normalization precision/recall or line-by-line unit-to-speaker correlation was performed.
- Numeric visual IDs are not all unit IDs; no asset-level character recognition was attempted.
- UnityPy used fallback version 2021.3.20f1. Optional context token measurement was unavailable because `tiktoken` is not installed.
- Supported-data validation remains a failing gate as recorded above.

## Environment appendix

Absolute local paths used: `C:\[Gacha]\PriconneRe-TL` (read-only source object/worktree), `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (read-only), `D:\CDN\a\storydata\assetbundle` (read-only), `D:\A\Misora\sample\7023000.unity3d` (read-only), and `D:\Misora-Editor` (read-only source inspection). Scratch archive was under the Windows user temporary directory and outside repositories.
