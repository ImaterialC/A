Misora/Reviews/v169_audit/2027-01-01_Seg12_AutoStory_Worker_QC_Apply_Qwen.md

# Segment 12 — Blind Adversarial Audit: AutoStory Worker / QC / Apply
# ImaterialC/Misora-Editor @ main 8ced16c5a67a0bab8b144685a136009941e8a8e9 (v1.6.9)
# Auditor: Qwen · Date: 2027-01-01 · Scope: no UnityPy, synthetic doc models

## 0. Method, evidence basis, and citation discipline

- Canonical unsplit files read at `8ced16c5a67a`: `core/story_family.py`, `core/story_packet.py`,
  `core/story_apply.py`, `core/story_bundle.py`, `core/story_files.py`, `core/story_holds.py`.
- Monoliths `core/story_worker.py` (1321 L) and `core/story_qc.py` (665 L) read via the Riri
  slice indexes at `83794b7d0d3e` (`ai-code-slices/core__story_worker/index.md`,
  `ai-code-slices/core__story_qc/index.md`), whose symbol→original-line anchors were used as
  ground truth and cross-checked by full line reconstruction (endpoint matches at
  `run_worker` L1119-1271, `main` L1274-1313, `check_translation_qc` L114-302,
  `check_compiled_bundle_health` L341-665 all reproduced exactly).
- Canonical-file line numbers were independently confirmed against physical-line counts and
  `def`/`class` offsets returned for the raw files (e.g. `story_apply.py` total 401 L:
  `install` L249, `_receipt_destination` L299, `_inspect` L325, `reconcile_pending_receipt`
  L366, `undo` L388, `save(... "undo_pending")` L398, `apply_auto_insert_boxes` L84 — all
  reproduced by reconstruction). These files use ONE blank line between top-level defs;
  `story_worker.py` uses TWO. Citations below are exact unless prefixed `≈`.

**SANDBOX DISCLOSURE (important).** The Python sandbox runtime was unavailable for this
entire session: ten consecutive executions — including trivial `print(1+1)` / `40+2` —
returned a generic `execute error` before any user code ran. No dynamic probe could be
executed. Consequently **every finding is labelled `SOURCE-OBSERVED`** and **no
`PROVEN-IN-SANDBOX` claim is made**. Each requested probe was instead performed as a static
desk-check (line-by-line trace + concrete counterexample inputs) against the fetched source;
the probe-coverage table in §3 records the verdict and the reasoning basis. Platform facts
used (e.g. `stat.FILE_ATTRIBUTE_*` availability) are cited to the Python standard-library
documentation, not to sandbox execution.

---

## 1. BUG (P0/P1/P2)

### B1 — `story_worker._ordinary` uses a Windows-only `stat` constant unguarded → worker is dead on POSIX
**Severity: P1 (escalates to P0 for POSIX/Codex worker deployments) · SOURCE-OBSERVED**
`core/story_worker.py` `_ordinary` L594-598 (offending operand L596), reached from
`check_job_hygiene` L656 (`_ordinary(root, True)`) and `read_collected_episode_ids` L606.

    if (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not (stat.S_ISDIR if directory else stat.S_ISREG)(info.st_mode)):

The left operand is defensively guarded with `getattr(..., 0)`, but the right operand
`stat.FILE_ATTRIBUTE_REPARSE_POINT` is evaluated unconditionally (bitwise `&` does not
short-circuit). Per the stdlib docs, `stat.FILE_ATTRIBUTE_*` constants have
**Availability: Windows**; on Linux/macOS the attribute does not exist, so the expression
raises `AttributeError` on the very first hygiene call. `main()` (L1310-1313) catches
`AttributeError` and exits 5 with a cryptic `'module' object has no attribute ...` message.
Net effect: **every `worker.py batch` / `step` invocation aborts before processing a single
slot on any POSIX host** — which is precisely the standalone-agent (Codex/cloud) deployment
the file header advertises ("Standalone Story job runner"). The sibling module
`story_files.py` does this correctly with the literal `_FILE_ATTRIBUTE_REPARSE_POINT = 0x0400`
(L11), proving cross-platform intent was missed here.
*Fix:* `getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)` (or the literal), mirroring
`story_files.py`. Add a POSIX CI smoke test (see §3).

### B2 — QC "Zero-False-Positive" contract breached: `choice_length_mismatch` hard-rejects "Yes"/"No"
**Severity: P1 · SOURCE-OBSERVED**
`core/story_qc.py` `check_translation_qc` L114-302, branch L175-182:

    elif ((jp_n <= 6 and en_n >= 32 and any(sep in dst_text for sep in (", ", "—", " - ")))
          or (jp_n >= 14 and en_n < 4)):
        ... QCFinding("qc", "error", "choice_length_mismatch", ...)

The second disjunct fires for any choice with ≥14 JP kana/kanji whose English has <4 visible
alphanumerics. A long Japanese yes/no choice is legitimately rendered as `"Yes"` (3),
`"No"` (2) or `"OK"` (2). Desk-check counterexample:
src `それでも彼女を助けるつもりですか？` (jp_n ≈ 15) → dst `"Yes"` (en_n = 3) ⇒ hard error
`choice_length_mismatch`, which `rebuild()` (`story_apply.py` L237-239) turns into
`ValueError("Post-compile health/QC check failed ...")`, blocking installation of a correct
translation. This is a hard error in a gate whose docstring (L125-126) promises it is
"strictly calibrated for zero false positives on valid natural English translations."
*Fix:* exempt short affirmative/negative choice renderings, or demote this single-signal
heuristic to `warning` (see §3).

### B3 — Box-atomic self-heal discards already-valid sibling translations when the whole-box retry fails
**Severity: P2 · SOURCE-OBSERVED**
`core/story_worker.py` `run_worker` L1207-1237 (staging L1231-1234, cleanup L1225-1227).

Valid sibling slots of a failed dialogue box are popped from `valid` into `box_staged`
(L1217-1220, L1232) so the box can be retried "coherently". On the retry step, if a sibling
now fails `_preview`, it lands in `isolated`; because it is already in `prior_retried` it is
**not** retryable (L1200-1205) and becomes `permanent_isolated` (L1205), then
`box_staged.pop(k)` (L1227) throws the staged value away. The previously host-validated
translation is never restored from `box_staged` — it is only ever deleted. Result: a slot
that already had a perfectly valid translation is permanently isolated solely because a
*neighbouring* slot failed twice, degrading the episode to "Completed with isolations" and
forcing manual re-translation. The comment at L1191-1193 promises a "fallback to per-slot
partial save", but no code path reads `box_staged` back into `state["t"]`.
*Fix:* on second failure, restore `box_staged[k]` into `state["t"]` and isolate only the
genuinely failing slot(s).

### B4 — `install()` crash window loses the PA-04 artificial-box registry entry; reconcile never rebuilds it
**Severity: P2 · SOURCE-OBSERVED**
`core/story_apply.py` `install` L249-293: publish L278 → output verification L283 →
registry write L285-292 → `save(journal, ... "installed")` L293.
`reconcile_pending_receipt` L366-379 promotes a `pending`+matching receipt to `installed`
(L370-372) **without** re-writing the registry.

A crash (or a raised exception from `save_artificial_box_registry_entry`) after the bundle is
published but before L293 leaves journal `pending` with a matching destination. Recovery via
`reconcile_pending_receipt` classifies this `recoverable_promote` (L353) and promotes it,
permanently skipping the registry write. The installed bundle then contains PA-04
continuation boxes that are absent from `misora_artificial_boxes.json`, so downstream
artificial-box tracking/undo tooling cannot recognise them. The registry is the only artifact
in the transaction with no crash-recovery path.
*Fix:* make registry persistence idempotent and replay it during promotion (or write it
before the `installed` transition and treat its absence as recoverable).

### B5 — `install()` clobbers a recoverable `pending` receipt to `blocked`, creating an unrecoverable conflict
**Severity: P2 · SOURCE-OBSERVED**
`core/story_apply.py` `install` L276-282 (`save pending` → `publish_file_atomic` →
`except StoryValidationError: save blocked`), `_inspect` blocked branch L348-349.

`install()` never reconciles an existing journal. If a prior install crashed *after* publish
(journal `pending`, destination present and matching), re-running `install()` for the same SID
without first calling `reconcile_pending_receipt` reaches `publish_file_atomic(...,
overwrite=False)` (L278), gets `FileExistsError`, and overwrites the recoverable `pending`
receipt with `blocked` (L281). `_inspect` returns `conflict_blocked` for **any** `blocked`
receipt whose destination exists (L348-349), regardless of whether the sha matches; both
`undo()` (L393-394) and `reconcile_pending_receipt` then refuse to act. Even though rebuild is
deterministic (same inputs ⇒ same `final_sha` ⇒ the file genuinely is ours), the API can no
longer promote or undo it — manual filesystem cleanup is required. The recovery state machine
is sound only if callers always reconcile first; `install()` itself does not enforce that.
*Fix:* `install()` should reconcile-or-refuse when the journal is `pending`/`undo_pending`
instead of overwriting it with `blocked`.

### B6 — `_cached_adv_tables` cache key collides across different active-entry sets → wrong speaker/homonym tables
**Severity: P2 · SOURCE-OBSERVED**
`core/story_packet.py` `_cached_adv_tables` L285-301, key construction L287:

    key = (glossary.digest, len(active_entries))

`active_entries` is derived from the per-episode `resolution`, while `glossary.digest` hashes
only the glossary. Two episodes that share a glossary but activate **different** character/term
subsets of the **same cardinality** produce an identical key, so the second episode receives
the first episode's cached `(homonyms, index)` (L289-292). `resolve_adv_speaker` (L191-201) and
`_nameplates` (L159-189) then resolve speakers and flag homonyms against the wrong cast:
mis-attributed `speaker` IDs feed persona enforcement and `self`-mask licensing in
`narrative_packet` (L240-280). The length proxy is not a content identity.
*Fix:* key on a digest of the active-entry IDs (or the resolution identity), not `len()`.

### B7 — Punctuation auto-resolve leaks U+30FC `ー` as "English"; JP detection also misses `々〇ヽヾ`
**Severity: P2 · SOURCE-OBSERVED**
`core/story_packet.py` `_PURE_PUNCT_RE` L33, `_PUNCT_MAP` L34-47,
`_auto_resolve_punctuation` L49-64; `core/story_worker.py` `JP` L14, `check_line` L266-269.

`_PURE_PUNCT_RE` admits the prolonged-sound mark `ー` (U+30FC), but `JP`
(`[ぁ-ゖァ-ヺ一-鿿㐀-䶿ｦ-ﾝ]`) does **not** cover U+30FC (ァ-ヺ ends at U+30FA), and `_PUNCT_MAP`
has no `ー` entry. Desk-check: `_auto_resolve_punctuation("ー")` passes the JP/alnum guard
(L52), full-matches `_PURE_PUNCT_RE` (L54), translates to itself, passes the final
`JP.search(out)` guard (L62), and returns `"ー"` as the resolved English line — which is then
installed. The same U+30FC gap (plus `々` U+3005, `〇` U+3007, `ヽヾ` U+30FD/30FE) means
`check_line`'s "unchanged" (L266-267) and "Japanese remains" (L268-269) tests also fail to flag
these characters when echoed untranslated.
*Fix:* map `ー`→`-`/`—` (or exclude it from `_PURE_PUNCT_RE`), and extend the JP detection class
to the iteration/ideographic marks.

### B8 — `check_line` rejects a faithful echo of source ruby with an empty reading (zero-FP breach)
**Severity: P2 · SOURCE-OBSERVED**
`core/story_worker.py` `check_line` L255-258, `check_ruby` L282-292.

    if not reading.strip() or (JP.search(reading) and m.group(0) not in src_ruby_set):
        return "tags/variables"

If the game source contains an empty-reading ruby span `[rub:]漢字[/rub]`, `check_ruby`
(L282-292) accepts it (it only checks pairing/non-empty base), so the source passes build.
But any destination that faithfully keeps `[rub:]` is rejected by `not reading.strip()` even
though `m.group(0)` is in `src_ruby_set` — the empty-reading clause is evaluated before the
source-membership exemption. The slot is isolated and, on retry, isolated again (permanent),
for correctly preserving source markup.
*Fix:* allow an empty reading when the exact opening tag is present in the source ruby set.

### B9 — QC `duplicate_multiline_slot` hard-errors natural identical EN for distinct short JP phrases
**Severity: P2 · SOURCE-OBSERVED**
`core/story_qc.py` `check_translation_qc` intra-box duplicate block L223-240 (error L235-238).

Within one multi-part slot, distinct JP sources whose markup-stripped text has ≥4 JP chars
(L228) and identical normalized EN produce a hard `duplicate_multiline_slot`. Desk-check:
parts `ありがとう` (5 chars) and `ありがとうね` (6 chars) both naturally render `"Thanks!"` ⇒
hard error blocking install. Unlike the worker-side `_collapse` (which skips sources <6 JP
chars, L455), this gate activates at ≥4, so common gratitude/agreement pairs trip it. This is
another hard error under the zero-FP contract.
*Fix:* require a larger JP-divergence signal or demote to warning.

### B10 — Compiled-health `was_split` heuristic masks `stripped_native_linebreaks` near natural continuations
**Severity: P2 · SOURCE-OBSERVED**
`core/story_qc.py` `check_compiled_bundle_health` L341-665, `was_split` fallback L517-527,
linebreak gate L528-532.

When `auto_insert_box=True` but no boxes were actually inserted, `rebuild()` passes
`artificial_rec_indices=None` (L211-216 only set it when `inserted_boxes>0`), so the
`elif artificial_rec_indices is None` branch (L517) runs: it marks a box `was_split=True` if
**any** of the next 7 records is a continuation record — including *natural* PA-04
continuations that exist in the source. For such boxes the `stripped_native_linebreaks` check
(L528) is silently skipped even though the box was never split, so a translation that dropped
native breaks installs unchecked (false negative in Check 2b).
*Fix:* distinguish "this box was split by us" from "a continuation happens to follow"; pass an
explicit empty set when `auto_insert_box` ran but inserted nothing.

### B11 — `require_provenance` is a dead knob; legacy receipts bypass run/source binding on undo
**Severity: P2 · SOURCE-OBSERVED**
`core/story_apply.py` `_receipt_destination` L299-318 (`require_provenance` param L300,
enforcement L308-309), callers `_inspect` L335, `owned_output` L383.

`require_provenance` defaults to `False` and is **never passed `True` anywhere** in the module.
Legacy receipts with the exact key set `{sha, file, state}` (L303, `_LEGACY_KEYS` L296) are
accepted with no `sid`/`source_sha`/`run`; the run/source checks (L310-317) only apply when
those keys are present. Consequently `undo(sid, ..., expected_run=R, expected_source_sha=S)`
will happily undo a legacy install that carries no run/source provenance, because the
expectations are skipped rather than enforced. The intended strict-provenance mode is
unreachable. (Also flagged as OVERENG O1.)
*Fix:* either wire `require_provenance=True` through the locked transition callers or remove
the parameter; decide explicitly whether legacy receipts are undoable under an expected run.

### B12 — Episode-wide `_collapse` can permanently isolate legitimate repeated short English
**Severity: P2 · SOURCE-OBSERVED**
`core/story_worker.py` `_collapse` L449-466 (threshold L463), `_translate` L1008-1010.

`_collapse` groups the whole episode (`prior | valid`) by normalized EN and isolates when
≥5 distinct ≥6-char JP sources share an EN string <18 chars (≥3 otherwise). Desk-check:
`わかりました` / `分かりました` / `理解しました` / `納得しました` / `了解しました` (5 distinct
≥6-char sources) all naturally render `"I understand."` (13 chars) ⇒ all five isolated as
`duplicate translation across distinct sources`. Because the retry resends the same natural
phrase, the second pass collapses again and the slots become permanent isolations. The
calibration comment (L461-462) acknowledges short phrases but the threshold still admits
common terse-character dialogue.
*Fix:* scope collapse per-box/per-speaker, or raise the short-phrase threshold / require
cross-speaker evidence.

### B13 — `apply_auto_insert_boxes` per-box rollback is shallow and swallows errors (conditional corruption risk)
**Severity: P2 (conditional on `continuation_box` contract, out of scope) · SOURCE-OBSERVED**
`core/story_apply.py` `apply_auto_insert_boxes` L84-143, rollback L138-142.

On `ValueError/IndexError/RuntimeError` the handler restores only `src_rec.args`, the
`doc.records` list identity, and `doc.removed_records`, then continues to the next box. If
`continuation_box.insert_continuation_box` mutates *other* existing records (e.g. jump
targets/box metadata) before raising, those deep mutations are not rolled back, and the
exception is silently swallowed — the transaction proceeds with a partially mutated doc. The
snapshot is a shallow `list(doc.records)` (L122), not a deep copy.
*Fix:* snapshot the full mutable state the inserter may touch, or make insertion atomic;
at minimum log the skipped box instead of failing silently.

### B14 — Minor robustness nits (P2)
**SOURCE-OBSERVED**
- `story_worker._load_seen` L765-786 accepts arbitrary `batch_count`/`spk_step` value types;
  `int(data.get("batch_count", 0))` and the staleness arithmetic in `_print_window`
  (`step - int(spk_step[k])`) raise `TypeError` on a corrupt/tampered seen file, crashing the
  worker (exit 5) rather than resetting. The `except (ValueError, OSError)` in `_load_seen`
  does not cover `TypeError`.
- `story_files.is_windows_reserved_name` L45-47 / `_WINDOWS_RESERVED_NAMES` L12-21 omit
  `CONIN$`, `CONOUT$`, `CLOCK$`; `validate_safe_relative_path` (L51-66) therefore admits these
  Windows device names, which open console devices instead of files on Windows.

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### O1 — Unreachable `require_provenance` parameter (dead code)
`story_apply._receipt_destination` L300/L308-309. A security-relevant knob that no caller ever
enables (see B11). Either enforce it on the locked transitions or delete it; shipping an
unused "strict mode" gives a false sense of configurable provenance.

### O2 — Production code branches on `unittest.mock` types
`story_holds._replacements` L88-117 imports `MagicMock`/`NonCallableMock` at runtime and
special-cases `story_kyouka.download_replacements` being a mock to decide whether to pass a
`progress` kwarg. Test-awareness embedded in production logic is a smell; prefer a capability
check (e.g. `inspect.signature`) or an explicit adapter seam so tests do not dictate runtime
branching.

### O3 — Quadratic per-step re-validation in the worker
`run_worker` L1133-1143 re-reads **every** active episode packet and calls
`_resume_checkpoint` (L1014-1039), which re-runs `_preview` on **every** saved slot, on
**every** `batch`/`step` invocation (and again in the post-payload recursion L1250). For a job
with E episodes × N lines and S steps this is O(E·N·S) regex-heavy previews. Correct, but the
cost grows quadratically with progress; a per-slot validated marker (or sha of
packet-line+value) would make resume O(changed) instead of O(all).

### O4 — `box_staged` machinery adds complexity without a salvage payoff
`run_worker` L1207-1237 maintains a staged-values map, sibling hints, and a monotone `retried`
set, yet never uses the staged values for recovery (B3). The state machine is elaborate for a
feature whose only effect is to *discard* good translations on retry failure. Either complete
the salvage path or simplify to per-slot retry.

### O5 — House-style punctuation logic is duplicated across three layers
Ellipsis/middot/CJK-punct normalization lives in `story_worker.auto_fix` (L192-206),
`story_packet._auto_resolve_punctuation` (L49-64) + `_PUNCT_MAP` (L34-47), and
`story_qc._normalize_breaks` (L305-312). The drifting coverage is exactly what produces B7
(`ー` handled nowhere consistently). A single shared house-style table would remove the
divergence and three maintenance points.

### O6 — Bounded-retry `os.replace` under a caller-held workflow lock
`story_files.publish_file_atomic` L201-289 implements a 5-attempt exponential-backoff overwrite
path with pre-replace fingerprinting. Under the documented single-writer workflow lock the
retry loop is largely dead weight; it is defensible defence-in-depth but worth a comment
justifying why contention is expected at all.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

### 3.1 Probe coverage (all static desk-checks; sandbox unavailable — see §0)

| # | Requested probe | Verdict | Basis / finding refs |
|---|---|---|---|
| 1a | worker stdlib-only isolation (zero `core.*`) | PASS (imports) / **FAIL on POSIX** | imports L2-11 are stdlib; but B1 crashes on Linux |
| 1b | `@batch`/`@v4` parsing | PASS | `parse_block_reply` L83-89, `_parse_slots` L92-117, `parse_direct_block_reply` L125-136: dup/overlap/`@end`/`@@`/CR/NUL all guarded |
| 1c | Stage-0 auto-fix & recovery | PASS w/ nits | `_prepare_value` L404-416, `_auto_fix_brackets` L209-225, crash-recovery L1157-1165; B7 |
| 1d | `%3D` guard | PASS | `_MARKUP_BRACKET_RE` L23-31 recognises `=/%3D/\ue000`; `check_line` hard-tag echo prevents `%3D` drift |
| 1e | box-atomic self-heal | **FAIL** | B3 (staged siblings discarded); arithmetic L1240 otherwise correct |
| 1f | ghost-hold | PASS | `_translate` L989-994 exact-slot-set + `_check_hold`; resume re-validates holds L1021-1025 |
| 1g | ellipsis/punct auto-fix | PARTIAL | `…→...`, latin `・→·` OK; B7 (`ー`), trailing-space `。` unhandled |
| 1h | single-kanji & ruby/gasp FP/FN | **FAIL** | B8 (empty-reading ruby), B12 (collapse), `えっ→"..."` gasp FP (`_GASP_ONLY_SRC` L228 excludes vowel+っ) |
| 2a | QC Gate 1 compiled health | PASS w/ FN | B10 (`was_split` masks break check); binary/layout/path_id checks strong |
| 2b | QC Gate 2 soft persona/address retries | PASS | `_soft_checks` L947-981 one-shot, never permanent; advisory only |
| 2c | choice/shift QC | **FAIL (zero-FP)** | B2 (Yes/No), B9 (intra-box dup); shift needs 2 hits (conservative, OK) |
| 2d | QC ruby/gasp/ellipsis | PASS w/ note | `_is_lowercase_continuation` L99-111 protects `{0}`/masks; single-quote spans not exempt |
| 3a | install/undo crash recovery (`pending`/`undo_pending`) | PASS w/ gaps | state machine L325-401 sound; B4 (registry), B5 (clobber) |
| 3b | provenance checks | **FAIL** | B11 (`require_provenance` dead; legacy bypass) |
| 3c | symlink/reparse rejection | PASS (POSIX caveat) | `story_files` guards L68-98; worker `_read_bytes` L63-67; B1 is the POSIX hole |
| 3d | hold lifecycle | PASS | `story_holds.verify` L119-168, `proven_ids` L39-52 manifest-MD5 bound; O2 |

### 3.2 Kritik
- **The "Zero-False-Positive" label is aspirational, not achieved.** B2, B8, B9, B12 are all
  hard rejections of valid natural English. Deterministic integrity checks (binary mismatch,
  path_id/asset_name, illegal break hacks, mask ownership) are genuinely zero-FP and should
  stay hard; the *heuristic length/duplication/persona* checks are statistical and should be
  warnings or require two independent signals before blocking install.
- **Threat-model inconsistency.** The codebase is paranoid about reparse points on every read,
  yet `install()` writes the journal with no `assert_no_reparse_in_path(journal)` (undo reads
  it guarded at L395 but the install write at L276 is unguarded), and `undo()` unlinks by path
  (L399) after a hash check — an inherent TOCTOU. These are acceptable under the local
  workflow lock, but the asymmetry should be documented as an accepted race rather than left
  implicit.
- **Broad exception swallowing hides real bugs.** `worker.main()` catches
  `KeyError/TypeError/AttributeError` and exits 5 (L1310-1313). This is exactly what disguises
  B1 as a one-line "module has no attribute" message instead of a traceback. Catch only the
  expected wire/IO errors; let programming errors surface.
- **Registry lifecycle is incomplete.** `misora_artificial_boxes.json` entries are keyed by
  sha and never garbage-collected on undo/reinstall (B4); they accumulate unboundedly.

### 3.3 Saran (prioritized)
1. **Fix B1 first** (`getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x0400)`) and add a POSIX
   CI smoke test that runs `worker.py batch` on a synthetic job — this single test would have
   caught the deployment-blocking bug instantly.
2. **Re-tier the QC heuristics** (B2/B9/B12): keep integrity hard, demote single-signal
   length/duplication checks to warnings or require corroboration; restore the zero-FP
   contract honestly.
3. **Complete crash recovery:** make the artificial-box registry replayable during promotion
   (B4); have `install()` reconcile-or-refuse on existing `pending`/`undo_pending` (B5).
4. **Restore staged siblings** on failed whole-box retry (B3) and **fix the cache key** (B6).
5. **Unify house-style punctuation** into one shared table (O5) and close the U+30FC/3005/3007
   detection gaps (B7).
6. **Add a synthetic-doc crash-injection matrix** for `install`/`undo`:
   {pending, undo_pending, blocked, installed} × {dest present/absent} × {for_undo T/F} ×
   {sha match/mismatch}, asserting the terminal state is always recoverable without manual
   filesystem edits. This is the highest-value test investment for Segment 12's scope.
7. Wire or remove `require_provenance` (B11/O1); replace the mock-type branch (O2); cache
   resume validation to kill the quadratic cost (O3).

### 3.4 Catatan penutup
No P0 was proven unconditionally because the sandbox could not execute; B1 is treated as
P1 with an explicit P0 escalation for POSIX worker deployments, which is the documented
standalone-agent target. All other findings are source-observed with concrete desk-check
counterexamples. The apply/undo receipt state machine is, apart from B4/B5/B11, genuinely
well-constructed (exact key-set validation, sha-bound ownership, fsync'd atomic transitions,
fail-closed `_inspect`); the worker wire protocol and `%3D`/ruby/hold guards are likewise
solid. The dominant risks in this segment are (a) the POSIX `stat` crash, (b) the
zero-FP-contract breaches in the heuristic QC layer, and (c) the two crash-recovery gaps in
`install()`.