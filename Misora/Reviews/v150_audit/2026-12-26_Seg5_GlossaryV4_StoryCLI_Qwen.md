# Misora Editor v1.5.0 — Segment 5 Independent Adversarial Audit (Qwen)
## Native Glossary v4 & Misora Auto Story CLI (Pre-v1.5.1)

- **Auditor role:** Independent adversarial auditor (paired-comparison track — Qwen)
- **Date:** 2026-12-26
- **Baseline:** `ImaterialC/Misora-Editor` `main@bc064248a3daf9fddd31206830be6dfd473ef36f` (tag `v1.5.0`, live-cloned & verified)

## 0. Critical Environment & Integrity Disclosures
- Uploaded sandbox pack (`master.db`, Native Glossary v4, 4 `.unity3d` bundles) was NOT present in this sandbox (0 filesystem hits).
- GitHub was reachable; cloned authentic `v1.5.0` source at `bc064248`. Tool quota expired before installing UnityPy or running functional scripts, so all findings are `[CODE-VERIFIED]` / `[HYPOTHESIS]` (code-verified architecture axis).

## 1. Findings Summary

| ID | Sev | Evidence | Area | One-line |
|----|-----|----------|------|----------|
| F1 | P1* | `[CODE-VERIFIED]` mechanism / `[HYPOTHESIS]` impact | `story_apply.inject` + `story_ast.break_char` | Wrap inserts real LF; `break_char` can never be literal `\n` |
| F2 | P2 | `[CODE-VERIFIED]` / `[HYPOTHESIS]` freq | `masking` + `story_worker` `ATTR_TAG` | `[color=…]` unprotected → `=` fails validation → hard block |
| F3 | P2 | `[CODE-VERIFIED]` asymmetry / `[HYPOTHESIS]` | `story_packet.fields` META | `title`/`summary`/`subtitle` lack the numeric guard `choice`/`location` have |
| F4 | P2 | `[CODE-VERIFIED]` | `story_apply.install/undo` | `"pending"` receipt after crash is un-clearable by `undo` / re-`apply` |
| F5 | P3 | `[CODE-VERIFIED]` | `story_apply` receipt | Receipt binds only `filename`+`sha`; no `run`/`sid`/`source_sha` |
| F6 | P3 | `[CODE-VERIFIED]` | `story_worker._collapse` | `>=3` distinct JP→same EN hard-errors whole batch (no soft-flag path) |
| F7 | P3 | `[CODE-VERIFIED]` | `story_packet.resolve_adv_speaker` | Combined/ineligible nameplates → `{}` with no explicit `review_reason` |
| F8 | P3 | `[CODE-VERIFIED]` | `glossary_v4/{worker,units}` | Hardcoded corpus magic IDs live in code, not reviewed data |
| F9 | P3 | `[CODE-VERIFIED]` | `story.bat` | `py -3.12` pinned with no launcher fallback |
| F10 | P3 | `[CODE-VERIFIED]` | `story_workflow` dispatch | Source bytes never checked against manifest hash |

## 2. Verified Strengths (Do Not Regress in v1.5.1)
- `story_apply.rebuild` `DEF-01` reopen byte-equality & box-layout gate (ADV).
- `subtitle_io.verify_subtitle_typetree` strict 4-byte IEEE-754 float32 parity + `monobehaviour_io` non-target object hashing & rollback.
- `lipsync_others` `gacha` JP-only vs `love`/`shiori` mandatory category enforcement & verbatim separator preservation.
- `story_files` reparse/symlink/traversal/ADS/UNC guards & atomic create-if-absent publish.
- Worker 8 MiB caps, duplicate-JSON-key rejection, checkpoint crash recovery, deterministic `Assignment.from_state` replay.

## 3. Recommended v1.5.1 Enhancements
1. Break-convention-aware wrapping (F1) after confirming real ADV break convention.
2. Interrupted-install `"pending"` receipt reconciliation (F4) + richer receipt provenance (F5).
3. Unify `[color=...]` across `PROTECTED_SPAN_RE` and `ATTR_TAG` (F2).
4. META numeric guard (F3), soft-flag duplicate translations (F6), explicit `review_reason` for unattributed nameplates (F7), manifest-hash preflight (F10), data-driven corpus anchors (F8), launcher fallback (F9).
