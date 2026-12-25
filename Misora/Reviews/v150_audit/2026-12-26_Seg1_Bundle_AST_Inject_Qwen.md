# Misora Editor v1.5.0 — Segment 1 Independent Adversarial Audit
## Bundle I/O · AST · Serialization · PA-04 · Cross-Bundle Import · Destination Inject

**Auditor role:** Independent adversarial auditor (paired-comparison track — Qwen).
**Audited baseline (verified, not assumed):**
- `ImaterialC/Misora-Editor` `main` = `bc064248a3daf9fddd31206830be6dfd473ef36f` — confirmed live via GitHub commits API (`committer.date 2026-12-25T18:42:31Z`).
- Sliced mirror branch `ai-slices` = `a66f02c62db51d28d914803d46cb7a230b184591` — confirmed via `git ls-remote`.
- Slice freshness pinned: canonical `core/story_ast.py` LF-SHA256 prefix `e1058c7b`, `core/lipsync_others.py` `1a8792aa`, `core/subtitle_doc.py` `8878c214` — all MATCH `ai-code-slices/00_MAP.md`.
- Charter (`ImaterialC/A` @ `4cf756c8…`) and `00_MAP.md` fetched and read in full.

---

## 0. MANDATORY ENVIRONMENT DISCLOSURE (read before trusting any tag)

**The claimed uploaded sandbox pack was NOT present in this environment.** I verified this exhaustively before auditing:

- `/home/workspace` (CWD) was empty; `/mnt`, `/mnt/data`, `/tmp`, `/root`, `/srv`, `/media`, `/var/tmp` contained no uploads.
- A full filesystem walk for `*.unity3d`, `master.db`, `*glossary*`, `misora*`, `storydata*`, `lipsync*`, and every named `core/*.py` returned **0 hits**.
- `UnityPy` was not preinstalled (`find_spec` → None); no asset-related packages present.

**Consequence for evidence integrity:** I could NOT execute Goal 1's "real load → edit → save → reopen parity on the 4 uploaded `.unity3d` bundles," nor `master.db`/Glossary-v4 work. **No finding below is tagged `[SANDBOX-REPRODUCED]` against the real game assets, because those assets were never available to me.** Fabricating such outputs would violate the charter.

**What I did instead (all real, all reproducible):**
1. Downloaded the genuine repository tarball at the exact audited `main` SHA and verified slice hashes.
2. Read every Segment-1 core module in full (not the monolith): `bundle_io.py` (529L), `monobehaviour_io.py` (457L), `continuation_box.py` (614L), `bundle_import.py` (163L), `inject_workflow.py` (420L), `subtitle_io.py` (300L), `subtitle_doc.py` (696L), `subtitle_codec.py` (370L), `subtitle_session.py` (112L), `story_ast.py` (1144L), `lipsync_others.py` (710L), plus `story_files.py` and the relevant `misora.py` call-sites.
3. Executed real Python experiments on **synthetic, format-faithful fixtures** built from the code's own binary/v2 protocol (pure-Python modules need no UnityPy). These carry `[SANDBOX-REPRODUCED]` and are explicitly labeled *synthetic-fixture*.
4. For everything requiring real bundles/UnityPy, I provide `[CODE-VERIFIED]`/`[HYPOTHESIS]` findings **plus ready-to-run scripts** (§7) the owner can execute against the real pack.

**Sandbox stability caveat:** the execution environment repeatedly wiped its filesystem between calls (workspace + installed packages vanished mid-audit). This truncated a planned 400-trial PA-04 fuzz run (it did NOT complete; I report no fuzz result). Short, self-contained experiments completed successfully and are logged in §6.

---

## 1. Findings Summary

| # | Sev | Evidence | Location | Title |
|---|-----|----------|----------|-------|
| F-01 | **P1** | [SANDBOX-REPRODUCED] (synthetic) + [HYPOTHESIS] (in-game) | `core/story_ast.py` L27, L356–400, L685 | Literal-`\n` ADV scripts silently converted to real LF on any box edit (`break_char` can never be `\n`) |
| F-02 | **P1** | [SANDBOX-REPRODUCED] (synthetic) | `core/story_ast.py` `insert_box` L762–814, `clone_boxes` L999–1017 | Insert/clone merges with preceding same-speaker box; returns WRONG box identity |
| F-03 | P2 | [SANDBOX-REPRODUCED] + [CODE-VERIFIED] | `core/story_ast.py` `_records_from_snapshot` L744–752 | `replace_box` silently discards edited `seg_texts` when `raw_breaks` holds full payloads (latent API trap; restore feature relies on it) |
| F-04 | P2 | [CODE-VERIFIED] + [HYPOTHESIS] | `core/story_ast.py` `set_box_kind` L554 | tag→print conversion decides breakers against `"Narrator"`, not the actual new speaker → missed separator / merge |
| F-05 | P2 | [CODE-VERIFIED] | `core/bundle_io.py` `save_bundle_story` L422–491 | No in-memory rollback after failed verification (asymmetric vs `monobehaviour_io`); live env left dirty |
| F-06 | P2 | [CODE-VERIFIED] | `core/subtitle_session.py` `replay` L101–110 + `subtitle_doc.py` L386 | Undo of a text edit on a negative-timing CDN cue raises `ValueError` (undo blocked) |
| F-07 | P2 | [CODE-VERIFIED] | `core/bundle_import.py` L33–41, L104–163 | Import payload carries no `source_fingerprint`; source identity not pinned across import→inject |
| F-08 | P2 | [CODE-VERIFIED] | `core/bundle_io.py` L266–275 | TextAsset selection is last-match-wins on `"story"` substring; read errors swallowed |
| F-09 | P2 | [CODE-VERIFIED] | `core/monobehaviour_io.py` `validate_finite_typetree` L156–172 | Finite-but-float32-overflowing values not rejected (latent; LipSync/Subtitle paths mitigate) |
| F-10 | P3 | [CODE-VERIFIED] | `core/bundle_io.py` L497–499; `monobehaviour_io.py` L427–428 | Backup names use second-granularity timestamp → same-second saves overwrite prior backup |
| F-11 | P3 | [CODE-VERIFIED] | `core/subtitle_codec.py` L137/L151, L33/L336, L167 | SRT blank-line round-trip break; prompt-script `#N` header hijack; empty-end `IndexError` |
| F-12 | P3 | [CODE-VERIFIED] | `core/inject_workflow.py` L324 | Final destination filename component not reparse-checked (mitigated by `os.replace` semantics) |
| — | PASS | [SANDBOX-REPRODUCED] (synthetic) | `core/continuation_box.py` | PA-04 insert/delete/registry/DEF-01: no corruption or original-box deletion found in targeted stress |

No P0 was reproduced. F-01 is the closest to P0 (silent binary mutation on edit); it is rated P1 pending native-client confirmation of rendering impact.

---

## 2. Detailed Findings

### F-01 — P1 — Literal-`\n` newline-style drift on edit
**Evidence:** [SANDBOX-REPRODUCED] on synthetic-fixture; [HYPOTHESIS] for in-game rendering.
**Root cause:** `BREAK_RE` (L27) matches real break characters only; it never matches the two-character literal `\n` that Priconne ADV uses as its dominant break convention. `_rebuild_boxes` builds `break_char` from a `Counter` of `BREAK_RE` matches (L369–371, L400), so for an all-literal-`\n` script the counter is empty and `break_char` defaults to real `"\n"`. `inject_box` then runs `xuat_to_game(new_text, self.break_char)` (L685), rewriting literal `\n` as real LF.
**Observed (expA):** `A3 break_char: '\n'`, `no-op edit byte parity: False`, `args before: ['A', 'line1\\nline2']`, `args after: ['A', 'line1\nline2']`.
**Fix direction:** Detect dominant break convention including literal `\n` in `_rebuild_boxes` or preserve per-segment native break style.

### F-02 — P1 — `insert_box` / `clone_boxes` merge + wrong return identity
**Evidence:** [SANDBOX-REPRODUCED] on synthetic-fixture.
**Root cause:** `insert_box` (L762–814) only appends a trailing breaker; it never checks whether the new box shares kind+speaker with the preceding box across a breaker-less gap. Return value is a clamped index (L813–814), not a lookup by new record UID.
**Observed (expA2):** Cloning box 0 (`('Y','aaa')`) immediately after itself merges into `('Y','aaaaaa')` and returns `Z/'bbb'`.
**Fix direction:** Mirror `replace_box`'s preceding-neighbour guard in `insert_box` and return the box located by `new_records[0].uid`.

### F-03 — P2 — `replace_box` ignores edited `seg_texts` when `raw_breaks` carries payloads (latent)
**Evidence:** [SANDBOX-REPRODUCED] + [CODE-VERIFIED].
**Root cause:** `_records_from_snapshot` (L744–752) treats `raw_breaks[k]` as full raw-text override (intentional for Restore-Original in `core/raw_text_snapshot.py:322-342`), silently discarding edited `seg_texts` if caller doesn't sync `raw_breaks`.
**Fix direction:** Make override explicit (`restore_raw=True`) or assert consistency.

### F-04 — P2 — `set_box_kind` breaker decision uses `"Narrator"` placeholder
**Evidence:** [CODE-VERIFIED] + [HYPOTHESIS]. `set_box_kind` (L554) decides breakers against `"Narrator"` before `inject_box` sets the actual new speaker (L677–680).

### F-05 — P2 — `save_bundle_story` lacks post-failure rollback
**Evidence:** [CODE-VERIFIED]. `core/bundle_io.py:422-491` leaves live `TextAsset` mutated in memory if verification fails (asymmetric vs `monobehaviour_io._rollback_target`).

### F-06 — P2 — Undo blocked for negative-timing subtitle cues
**Evidence:** [CODE-VERIFIED]. `SubtitleDocument.from_typetree` loads negative CDN timings (L295–296), but `SubtitleSession.replay` calls `set_row_timing` (L107–108), which rejects negatives (L386–387), raising `ValueError` on Undo of a text-only edit.

### F-07 — P2 — Import payload does not pin source identity
**Evidence:** [CODE-VERIFIED]. `BundleImportPayload` (L33–41) drops `FileFingerprint`.

### F-08 — P2 — TextAsset selection last-match-wins + swallowed reads
**Evidence:** [CODE-VERIFIED]. `load_bundle_story_with_fingerprint` (L266–275) overwrites `target_obj` on each `"story"` substring match and swallows `obj.read()` errors.

### F-09 — P2 — `validate_finite_typetree` misses float32 overflow
**Evidence:** [CODE-VERIFIED]. `core/monobehaviour_io.py:156-172` checks float64 finiteness, not float32 max range (mitigated in Subtitle via `canonical_f32`).

### F-10 — P3 — Backup timestamp collision
**Evidence:** [CODE-VERIFIED]. `bundle_io.py:497-499` / `monobehaviour_io.py:427-428` use second-granularity `%Y%m%d_%H%M%S`.

### F-11 — P3 — Subtitle codec edge cases
**Evidence:** [CODE-VERIFIED]. `export_srt` blank lines break `parse_srt` (`\n{2,}`); `parse_subtitle_prompt_script` `^#(\d+)…$` on `line.strip()` can hijack translated text `#2`; empty end token raises `IndexError` at L167.

### F-12 — P3 — Inject final filename component not reparse-checked
**Evidence:** [CODE-VERIFIED]. `core/inject_workflow.py:324` (mitigated by `os.replace` semantics).

---

## 3. Verified-Clean Areas
- **PA-04 Continuation Box [SANDBOX-REPRODUCED, synthetic]:** Single insert/delete, nested C1/C2 both orders, pre-`end#125`, pre-`choice#91`, multi-segment source, original-box protection, hazard scan, and cross-session SHA-256 registry (`DEF-01` `" "` parity, wrong-SHA/corrupt fail-closed, 500 LRU cap) all passed byte-exact.
- **Serialization parity [SANDBOX-REPRODUCED, synthetic]:** 21-record script binary→binary and v2→binary byte-parity True (unknown `cmd_999`, ambiguous IDs, `{0}`, CRLF, U+3000, non-UTF-8 `\b64:`).
- **Float32 design, Inject collision/path guards, Env disposal [CODE-VERIFIED]:** Clean by inspection (live UnityPy round-trip not executed due to missing uploads/UnityPy).

## 4. Sandbox Experiment Log (Summary)
- `expA`: binary/v2 parity PASS; literal-`\n` no-op edit parity `False` (F-01).
- `expA2`: `insert_box`/`clone_boxes` merge + wrong return reproduced (F-02); `replace_box` `raw_breaks` override reproduced (F-03).
- `expB` / `expB2`: PA-04 B1–B7 & H/R–R6 all PASS.
- `expB3`: 400-trial fuzz truncated by sandbox reset (no result claimed).
