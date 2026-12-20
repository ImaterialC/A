# Lead Exact-Head Audit — M-SKILL-01 Slice 1B (PR #18)

- **Date:** 2026-12-21
- **Reviewer:** Mimi Lead Project AI
- **PR:** `ImaterialC/Leave-it-to-Mimi#18` (`feat/m-skill-01-slice1b` -> `main`)
- **Base -> Head:** `fd42204a1cd050272c248fc359a1a9f073b50d4f` -> `b9c1ee9bf3519b9f1b349d5dd3ef4918e6b10d32` (8 files, `+1,060 / -0`)
- **Governing Artifacts:**
  - Approved Plan: `ImaterialC/A@7a8c3ee2` (`Mimi/Plans/2026-12-21_M-SKILL-01_Slice1B_Implementation_Plan.md`)
  - Lead Plan Sign-Off: `ImaterialC/A@a709a2e0` (`Mimi/Reviews/2026-12-21_M-SKILL-01_Slice1B_Plan_Review.md`)
  - Coding Handoff: `ImaterialC/A@025e3b67` (`Mimi/Reports/2026-12-21_M-SKILL-01_Slice1B_Coding_Handoff.md`)
  - Offline Verification Report: `ImaterialC/A@93e40199` (`Mimi/Reports/2026-12-21_M-SKILL-01_Slice1B_Verification.md`)
- **Verdict:** **PASS — HARD GATE SATISFIED, APPROVED FOR SQUASH-MERGE**

---

## 1. Exact-Head 8-File Source Audit (`b9c1ee9bf3519b9f1b349d5dd3ef4918e6b10d32`)

All 8 files at `b9c1ee9` were inspected directly line-by-line against `ImaterialC/A@7a8c3ee2` and Mimi's hard core invariants:

| File | Audit Result | Notes |
|---|---|---|
| `src/mimi/skill/cli.py` (+19) | **PASS** | Registers `verify-pilot` (`--unit`, `--copy-snapshot`) without arbitrary `--out-dir` or export switches; resolves safe private output dir via `resolve_safe_skill_output_dir(cfg)`, marks run `INCOMPLETE` via `begin(out_dir)` before DB work, opens `derived_db_path` strictly read-only, inspects `PRAGMA table_info(skill_action)`, and keeps `data/mimi.db` untouched. |
| `src/mimi/skill/compiler.py` (+94) | **PASS** | Strict cross-engine `\A(?:...)(?![\s\S])` pattern emission using `dotnet_regex_escape` + `SKILL_NUMBER_CAPTURE`; unambiguous within-occurrence backreferences `(?:\{g})`; span/monotonicity/order validation (`<= 99` groups); rejects unbound braces or numeric-only keys; exact conditional layout spacing (`Cast time:` followed by 1 LF before section header, 2 LFs between sections, no leading blank line); escapes literal `$` as `$$` and emits `${g}`; enforces exact `tuple(used) == layout.slots`; round-trips single-line `codec.py` serialization + Python syntax check. |
| `src/mimi/skill/metadata.py` (+79) | **PASS** | Distinguishes `absent`, `null`, `unsupported` (including `< 0` sentinels), `zero`, and `emit`; pins every reviewed context via `OWNERS[popup_id] == content_sha256`; checks column availability against `PRAGMA table_info(skill_action)`; validates shared Akari group predicates (`class_id=1`, `target_assignment=1`, `target_count=1`, `action_detail_1 in (1, 2)`); verifies all three `1411002` field-radius slots equal `300`. |
| `src/mimi/skill/collisions.py` (+111) | **PASS** | Global dual-form (`initial` + eligible `retry`) indexing sorted by `popup_id` upstream of any `--unit` filter; enforces `len(meanings) == 1` and zero failures; pins shared membership (`22` skills across `16` units -> `STALE_MEMBERSHIP` on drift); omits only disagreed optional annotations while recording full `owners`, `agreed`, and `omissions`; non-numeric skeleton bucket index + fail-closed `LIMIT = 256` pair budget + concrete overlap probe generator. |
| `src/mimi/skill/dotnet.py` (+52) | **PASS** | Single-process `pwsh` (preferred) or `powershell` launch using `-NoProfile -NonInteractive -EncodedCommand` (never interpolates user data); Base64-over-UTF-8 JSON stdin/stdout with strict UTF-8 decoder (`$false, $true`), `かな►％` sentinel round-trip, `250 ms` per-match `MatchTimeout`, `60 s` process deadline, and strict row/type/version validation. |
| `src/mimi/skill/pilot.py` (+279) | **PASS** | Pins exact DB SHA-256 + `TruthVersion 10071810` and checks all 4 reference file hashes before and after; runs Slice 1A `verify_reference_reconstructions` (`12/12`); drives generated test oracle from visible occurrences (never regex group indices); exercises dual samples, single-slot variations, strict negative misses (`\n`, `\r\n`, `X`, truncated clause, `"neighbor"`, `24 -> 25` on `1137002`), and synthetic controls (groups `1..10`, repeat backreference, literal `$$`, malformed commas, static zero-capture rule, synthetic `v24` vs `v{0}` overlap); checks `index == 0`, UTF-16 code-unit length, captures, and `Match.Result`; atomic write + readback check on `pilot_rules.txt`; `--unit` limits display details only without changing global decisions/fingerprint; confirms ruff fix (`lambda m, match=match:`) is present at line 91. |
| `src/mimi/skill/pilot_specs.py` (+330) | **PASS** | 100% zero-JP tracked English/golden specs, SHA-256 context pins, and numeric sample inputs. Zero copyrighted JP game text. |
| `tests/test_m_skill_01_slice1b.py` (+96) | **PASS** | Compact 8-function parametrized offline suite (`27` cases) covering whole-popup anchors/backreferences/codec, metadata statuses, context fields, global index/shortlist/probes, `.NET` host failures (missing/timeout/corrupt/incomplete/wrong_id), UTF-16 surrogate length, stale DB, and conflicting owner + fingerprint sensitivity; zero external DB/corpus/PowerShell dependencies. |

---

## 2. Hard Gate & Invariants Verification

- **Python 3.12 stdlib-only / `$0` external API budget:** **PASS**
- **`SCHEMA_VERSION = "2"` / `v2` default / glossary-independent `undo` / `data/mimi.db` write-free:** **PASS** (all untouched)
- **Zero `_legacy` literal / zero copyrighted JP game text / zero untracked leaks:** **PASS**
- **Verified actual-program evidence at exact head (`93e40199`, matching `b9c1ee9`):**
  - `py -3.12 -m ruff check .`: **PASS**
  - `PYTHONUTF8=1 py -3.12 -m pytest -q --tb=short`: **PASS** (`336 passed` in `47.72s`)
  - `py -3.12 -m mimi --json skill verify-refs`: **PASS** (`12/12` + Akari)
  - `py -3.12 -m mimi --json skill verify-pilot` & `--unit 113701`: **PASS** (`16` generated skill cases, `15` physical rules, `369/369` `.NET` checks on PowerShell `7.6.9` / `.NET 10.0.14`, `0` holds, identical global fingerprint `b1f01833...`, rules SHA-256 `e07a4cfe...`, review SHA-256 `a4578da1...`, Akari 22-owner shared group + `1137013` 4 independent captures verified)

---

## 3. Mandatory Post-Merge Gate (Before Slice 2 Worker Dispatch)

Offline Slice 1B verification is complete and merged. **Before expanding to Slice 2 (`ops/` skill worker dispatch) or broader rule generation**, capture and record the isolated **PC-client live trace** in `ImaterialC/A` (`Mimi/Reports/`) covering:
1. Two-visible-action pilot case: unit `102101` / skill `1021002` (confirming client variant, tuple/label boundaries, whitespace, nested calls, and winning lookup).
2. Representative compiled rules from private `data/skill_effects/pilot_rules.txt` tested in an isolated game setup (e.g., Akari `1137001`/`1137002`/`1137003`/`1137013` and 1–2 reference skills across two skill levels where dynamic values change).
3. Recorded game build, loaded plugin hashes (`PriconneTLFixup.dll` `1.7.0.0`, `PriconneSkillTLFixup.dll` `1.3.0.0`, `XUAT` `5.6.1.0`), effective INI settings, and observed outcomes (zero raw JP text published).
