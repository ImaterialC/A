# `SUB-01` Execution Plan: Core `Elements.SubtitleData` Model, TypeTree I/O, Codecs, Undo & Search

- **Date:** 2026-12-23
- **Baseline:** `ImaterialC/Misora-Editor` `origin/main@f77c983c4f460e6fd2f05129c001b876b4f31f2c` (post-`LIPSYNC-01` merge; internal `__version__ = "1.4.15.38"`, unchanged)
- **Master Plan & Audit:**
  - `ImaterialC/A` `Misora/Plans/2026-12-23_Movie_Subtitle_Editor_Plan.md` (`815eb984`)
  - `ImaterialC/A` `Misora/Reviews/2026-12-23_LipSync_And_MovieSubtitle_Plans_Lead_Audit.md` (`8ebf8d15`)
- **Execution Worktree:** Isolated git worktree `D:\Misora-Editor-sub-01` on branch `feat/sub-01-core-io` created strictly off `origin/main@f77c983c4f460e6fd2f05129c001b876b4f31f2c` (`D:\Misora-Editor` remains 100% untouched).

---

## 1. Goal Description

Deliver **Slice 1 (`SUB-01`)** of Misora-Editor's Movie Subtitle support (`storydata_movie_<9-digit>.unity3d`, `Elements.SubtitleData` `MonoBehaviour`): a zero-Tk, Rule-22-compliant core layer cleanly reusable by both **Track A** (`SUB-02` Desktop Subtitle Editor UI) and **Track B** (future Glossary v4 / Story CLI v2 automation).

Because `LIPSYNC-01` (`f77c983c`) has already merged `DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"`, `NoTextAssetBundleError`, atomic save primitives in `core/bundle_io.py`, and the complete verified `MonoBehaviour` TypeTree layer in `core/monobehaviour_io.py`, `SUB-01` reuses both modules **verbatim with zero edits**.

---

## 2. User Review Required

> [!IMPORTANT]
> **Strict Scope & Hard-Stop Execution Contract:**
> - **Zero modifications** to `core/bundle_io.py`, `core/monobehaviour_io.py`, `core/story_ast.py`, `core/glossary_plugin/__init__.py`, `core/story_batch/`, `misora.py`, `ui/`, or root `__init__.py` (`__version__ = "1.4.15.38"`).
> - **Rule 22 preserved:** `import core` must NOT import `UnityPy` or `tkinter`.
> - **No hardcoded local paths** (`D:\CDN`, `D:\Reference`) anywhere in repository files.
> - **Single quick check + stop:** After completing core implementation in `D:\Misora-Editor-sub-01`, run at most **one** BOM-safe in-memory `compile()` + Rule 22 import check (`py -3.12 -B -W error::SyntaxWarning`, never `py_compile`, zero `.pyc`), then publish the handoff report to `ImaterialC/A` and stop. Test authoring/execution (including `MISORA_CDN_ROOT`-gated corpus smoke checks), N-4 symbol index regeneration, full headless CI, git commit, and PR push are explicitly handed off to the Chores Agent (no direct merge to `main`).

> [!NOTE]
> **Architectural Critique — `verify_tree_fn` + `verify_raw_noop=True` Synergy in `core/monobehaviour_io.py`:**
> Inspected `core/monobehaviour_io.py@f77c983c` lines 388–403 directly:
> 1. When `patched_tree` is unchanged (`dict(patched_tree) == dict(original_tree)`), `save_monobehaviour_typetree(..., original_tree=doc._raw_typetree, expected_script=("Elements", "SubtitleData"), verify_tree_fn=verify_subtitle_typetree, verify_raw_noop=True)` automatically verifies BOTH `verify_tree_fn` AND byte-for-byte raw `MonoBehaviour` payload identity (`_get_raw_bytes(target) == orig_raw`), and rolls back `mb_obj` via `_rollback_target()` if verification fails.
> 2. Because UnityPy's `read_typetree()` decodes `float` fields to exact IEEE-754 float32 values represented in Python `float`, canonicalizing via `struct.unpack("<f", struct.pack("<f", float(v)))[0]` is idempotent on unmodified rows — guaranteeing `dict(patched_tree) == dict(original_tree)` on no-op saves while enforcing exact 4-byte IEEE-754 float32 bit-pattern equality on edited timings.
> 3. **Refinement vs. Master Plan `815eb984`:** Per Lead Audit `8ebf8d15`, we **drop** `load_bundle_auto()` in favor of the `NoTextAssetBundleError` fallback pattern (matching `LIPSYNC-01` and protecting all 5 legacy test suites that monkey-patch `load_bundle_story`).

---

## 3. Proposed Changes

### 3.1 New Core Subtitle Modules (Zero-Tk, Lazy-UnityPy)

```mermaid
flowchart LR
    BIO["core/bundle_io.py<br/>(UNMODIFIED @ f77c983c)"]
    MBIO["core/monobehaviour_io.py<br/>(UNMODIFIED @ f77c983c)"]
    SDOC["core/subtitle_doc.py [NEW]<br/>Pure stdlib model, float32 canon,<br/>diagnostics, snapshot, CLI slots"]
    SIO["core/subtitle_io.py [NEW]<br/>Reuses monobehaviour_io verbatim;<br/>verify_subtitle_typetree, opened_subtitle"]
    SCODEC["core/subtitle_codec.py [NEW]<br/>Pure stdlib .srt, Kyouka v1 JSON,<br/>numbered AI script, timecode codec"]
    UNDO["core/undo_journal.py [MODIFY]<br/>+SubtitleEditDelta (coalescing)<br/>+SubtitleRowsDelta"]
    SEARCH["core/search_engine.py [MODIFY]<br/>load_bundle_story -> NoTextAssetBundleError<br/>-> load_bundle_subtitle (ignore non-subtitle)"]

    SIO --> MBIO --> BIO
    SIO --> SDOC
    SCODEC --> SDOC
    SEARCH --> SIO
    SEARCH --> SDOC
    SEARCH --> SCODEC
```

---

#### [NEW] `core/subtitle_doc.py`
Pure-Python, **stdlib-only** module (zero Tk, zero UnityPy, zero `misora` imports):

- **Constants:**
  - `SUBTITLE_NAMESPACE = "Elements"`, `SUBTITLE_CLASS_NAME = "SubtitleData"`, `SUBTITLE_SCRIPT = ("Elements", "SubtitleData")`
  - `MAX_SUBTITLE_RECORDS = 10_000`, `MAX_SUBTITLE_TEXT_LENGTH = 20_000`
  - `JAPANESE_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff66-\uff9f]")` (matches `core/lipsync_others.py`)
  - Diagnostic flag constants: `FLAG_NEGATIVE_DURATION`, `FLAG_ZERO_DURATION`, `FLAG_OVERLAP_PREV`, `FLAG_OUT_OF_ORDER`, `FLAG_HIGH_CPS`, `FLAG_LONG_TEXT`, `FLAG_MULTILINE`, `FLAG_REPEAT_CONSECUTIVE`, `FLAG_REPEAT_NONCONSECUTIVE`, `FLAG_NON_JP`
- **IEEE-754 `float32` & Text Helpers:**
  - `canonical_f32(value: float) -> float`: rejects `bool`, `NaN`, `Inf`, overflow; returns `struct.unpack("<f", struct.pack("<f", float(value)))[0]`.
  - `f32_bytes(value: float) -> bytes`: returns exact 4-byte little-endian `struct.pack("<f", canonical_f32(value))`.
  - `contains_japanese(text: str) -> bool`
- **Data Models:**
  - `@dataclass(frozen=True) class SubtitleBundleMeta`: `(asset_name: str, filename: str, path_id: int, serialized_file: str, movie_id: str, total_record_count: int)` (`movie_id` extracted from `movie_<9-digit>` or `storydata_movie_<9-digit>.unity3d`, empty string if custom/renamed).
  - `@dataclass class SubtitleRow`:
    - `uid: int` (monotonic process-local `itertools.count(1)`, never serialized)
    - `start_time: float` (canonical float32)
    - `end_time: float` (canonical float32)
    - `text: str` (exact UTF-8 text — **never** auto-`.strip()`ped, preserving `\u3000` / leading spaces)
    - `extra_fields: Dict[str, Any] = field(default_factory=dict)` (verbatim forward-compat preservation)
    - Read-only properties: `duration`, `is_non_jp`, `char_count`, `cps` (`char_count / duration` when `duration > 0` else `None`).
  - `@dataclass(frozen=True) class SubtitleRowSnapshot` & `@dataclass(frozen=True) class SubtitleLoadSnapshot` + `capture_subtitle_snapshot(doc) -> SubtitleLoadSnapshot` (ephemeral in-memory load baseline mirroring `core/raw_text_snapshot.py`; never serialized).
  - `@dataclass(frozen=True) class RowDiagnostics`: `(index: int, uid: int, flags: Tuple[str, ...], duration: float, gap_prev: Optional[float], cps: Optional[float], repeat_siblings: Tuple[int, ...])`.
- **`SubtitleDocument`:**
  - `from_typetree(tree: Mapping[str, Any], *, asset_name="", filename="", path_id=0, serialized_file="") -> SubtitleDocument`:
    - Fail-closed validation: `recordList` must be a `list`/`tuple` (not `str`/`bytes`), `len(recordList) <= MAX_SUBTITLE_RECORDS`, every item must be a `Mapping` containing `startTime`, `endTime`, `text` (`isinstance(text, str)` and `len(text) <= MAX_SUBTITLE_TEXT_LENGTH`), finite `startTime`/`endTime` (does **NOT** reject official CDN negative durations, overlaps, or out-of-order cues).
    - Retains `self._raw_typetree = copy.deepcopy(dict(tree))` and `self.raw_header` (all top-level keys except `"recordList"`) so no-op round-trip preserves exact header/key structure.
    - Explicit capability flags (mirroring `LipSyncOthersDocument`): `doc_kind = "movie_subtitle"`, `supports_timing_edit = True`, `supports_structural_edits = True`, `supports_speaker_edit = False`, `supports_raw_commands_edit = False`, `supports_xuat_sync = False`.
  - `to_typetree() -> Dict[str, Any]`: rebuilds full TypeTree dict preserving `raw_header` + per-row `extra_fields` + exact canonical `float32` `startTime`/`endTime` + exact `text`; enforces bounds & finite floats before returning.
  - `mark_saved_baseline(patched_tree: Mapping[str, Any]) -> None`: updates `self._raw_typetree` after verified save (matching `LipSyncOthersDocument.mark_saved_baseline`).
  - **Model mutations:** `set_row_text(index, new_text)`, `set_row_timing(index, start_time, end_time)` (rejects negative `< 0.0` or non-finite on new edits), `insert_row(index, start_time, end_time, text="")`, `delete_row(index)`, `sort_by_start_time()`, `shift_timings(delta_seconds, indices=None)` (rejects shifts producing `< 0.0` unless `clamp_zero=True`), `replace_rows(rows_snapshot)`.
  - **Pure diagnostics & checkpoints:** `analyze_row_diagnostics(snapshot=None)`, `repeat_sibling_indices(index, snapshot=None)`, `canonical_checkpoint_digest() -> str` (SHA-256 over canonical JSON of `[(f32_bytes(r.start_time).hex(), f32_bytes(r.end_time).hex(), r.text), ...]`).
  - **Glossary v4 / Story CLI v2 slot bridge:**
    - `to_translation_slots() -> List[Dict[str, Any]]`: returns `[{"index": i, "start_time": r.start_time, "end_time": r.end_time, "text": r.text, "is_non_jp": r.is_non_jp, "repeat_of": first_idx_or_none}, ...]`.
    - `apply_translation_slots(translations: Mapping[int, str], *, locked_indices: AbstractSet[int] = frozenset(), require_complete: bool = False) -> List[int]`: fail-closed validation on out-of-range/non-int indices, non-string values, oversized text, or missing required indices; skips `locked_indices`; never modifies `start_time`/`end_time`; returns sorted list of modified indices.

---

#### [NEW] `core/subtitle_io.py`
Zero-Tk, lazy-UnityPy bundle adapter reusing `core/monobehaviour_io.py` **verbatim**:

- **Constants & Dataclasses:**
  - `INSPECT_SUBTITLE = "subtitle"`, `INSPECT_NOT_SUBTITLE = "not_subtitle"`, `INSPECT_ERROR = "error"`
  - `@dataclass class LoadedSubtitleBundle`: `(doc: SubtitleDocument, env: Any, mb_obj: Any, asset_name: str, asset_path_id: int, serialized_file_name: str, fingerprint: FileFingerprint)`
  - `@dataclass(frozen=True) class SubtitleInspection`: `(path: Path, status: str, meta: Optional[SubtitleBundleMeta], fingerprint: Optional[FileFingerprint], error: str = "")`
- **Strict TypeTree Parity Verifier (`verify_subtitle_typetree(patched: Dict[str, Any], reopened: Dict[str, Any]) -> bool`):**
  - Passed directly to `save_monobehaviour_typetree(..., expected_script=SUBTITLE_SCRIPT, verify_tree_fn=verify_subtitle_typetree, verify_raw_noop=True)`.
  - Verifies:
    1. Exact top-level key set equality (`set(patched.keys()) == set(reopened.keys())`) and exact equality of all header / non-`recordList` fields (`m_GameObject`, `m_Enabled`, `m_Script`, `m_Name`, and any extra top-level keys).
    2. Both `recordList` values are lists of identical length.
    3. For every index `i`: exact row key set equality, exact UTF-8 `text` equality (`p_row["text"] == r_row["text"]`), exact **4-byte IEEE-754 `float32` bit-pattern equality** (`f32_bytes(p_row["startTime"]) == f32_bytes(r_row["startTime"])` and `f32_bytes(p_row["endTime"]) == f32_bytes(r_row["endTime"])`), and exact equality of any extra per-row fields.
  - Raises `BundleIOError` with an explicit diagnostic message on any mismatch (triggering `monobehaviour_io._rollback_target` before `.tmp` replacement).
- **Load / Inspect / Save APIs:**
  - `load_bundle_subtitle_with_fingerprint(path) -> Tuple[SubtitleDocument, Any, Any, str, FileFingerprint]` (calls `load_unity_env_with_fingerprint` + `find_unique_monobehaviour(..., namespace="Elements", class_name="SubtitleData")`; disposes `env` on any error; stamps `doc._source_fingerprint = fp`).
  - `load_bundle_subtitle(path) -> Tuple[SubtitleDocument, Any, Any, str]`
  - `open_bundle_subtitle(path) -> LoadedSubtitleBundle` & `@contextmanager def opened_subtitle(path) -> Iterator[LoadedSubtitleBundle]` (guarantees `dispose_unity_env(loaded.env)` in `finally`).
  - `inspect_subtitle_bundle(path) -> SubtitleInspection` (non-raising read-only classifier; always disposes `env`).
  - `save_bundle_subtitle(env, mb_obj, doc: SubtitleDocument, out_path, *, backup_dir=None, expected_source_sha256=None) -> int`:
    - Validates `isinstance(doc, SubtitleDocument)` and `getattr(mb_obj, "path_id", None) == doc.meta.path_id`.
    - Calls `patched = doc.to_typetree()`.
    - Calls `save_monobehaviour_typetree(env, mb_obj, patched, out_path, original_tree=doc._raw_typetree, expected_script=SUBTITLE_SCRIPT, verify_tree_fn=verify_subtitle_typetree, backup_dir=backup_dir, expected_source_sha256=expected_source_sha256, verify_raw_noop=True)`.
    - Calls `doc.mark_saved_baseline(patched)` on success and returns written size.

---

#### [NEW] `core/subtitle_codec.py`
Pure-Python, **stdlib-only** interchange codecs (zero Tk, zero UnityPy):

- `SUBTITLE_SCHEMA_VERSION = 1`
- `format_timecode(seconds: float, mode: str = "mmss_cc") -> str`: supports `"mmss_cc"` (`00:12.05`), `"mmss_ms"` (`00:12.050`), `"srt"` (`00:00:12,050`), and `"seconds"` (`12.050s`). Handles negative values gracefully for display without crashing.
- `parse_timecode(raw: str) -> float`: accepts `HH:MM:SS,mmm`, `HH:MM:SS.mmm`, `MM:SS.mmm`, `MM:SS,mmm`, or plain decimal seconds (`12.05`, `12.05s`); rejects `NaN`, `Inf`, negative values, or garbage with `ValueError`; returns `canonical_f32(...)`.
- **SubRip (`.srt`):**
  - `export_srt(doc: SubtitleDocument) -> Tuple[str, List[str]]`: emits UTF-8 LF `.srt`; clamps negative-duration cues (`end < start` → `end = start`) in the exported `.srt` view only and returns an explicit warning list without mutating `doc`.
  - `parse_srt(text: str) -> List[Tuple[float, float, str]]`: strips optional UTF-8 BOM, supports CRLF/LF and `,`/`.` ms separators, rejects malformed timecodes or oversized cue counts (`> MAX_SUBTITLE_RECORDS`).
- **Kyouka Schema v1 JSON (`.subtitle.json`):**
  - `export_subtitle_json(doc: SubtitleDocument, source_bundle: str = "") -> Dict[str, Any]`: emits exact Kyouka Schema v1 payload (`schema_version=1`, `source_type="Elements.SubtitleData"`, `name`, `source_bundle`, `status="complete"`, `record_count`, `records=[{"index", "startTime", "endTime", "text"}]`).
  - `parse_subtitle_json(payload: Union[str, Mapping[str, Any]]) -> List[Tuple[float, float, str]]`: validates schema version, `source_type`, `records` list, finite floats, and bounds fail-closed.
- **Numbered Subtitle AI Script:**
  - `serialize_subtitle_prompt_script(doc: SubtitleDocument, indices: Optional[Sequence[int]] = None) -> str`:
    ```text
    #1 [00:01.20 -> 00:03.50]
    元の字幕テキスト
    ```
  - `parse_subtitle_prompt_script(raw: str, expected_count: int) -> Dict[int, str]`: strips outer Markdown code fences only, parses `#N [...]` blocks (1-based → 0-based dict), strictly rejects duplicate, out-of-range (`< 1` or `> expected_count`), or unaddressed non-blank lines.

---

### 3.2 Targeted Core Updates

---

#### [MODIFY] `core/undo_journal.py`
- Add additive dataclasses (zero breaking changes to existing deltas):
  - `SubtitleEditDelta(row_index: int, row_uid: Optional[int], old_text: str, new_text: str, old_start_time: float, new_start_time: float, old_end_time: float, new_end_time: float, file_path: str = "", source: str = "keyboard")`
  - `SubtitleRowsDelta(file_path: str, old_rows: List[Any], new_rows: List[Any], old_selected_idx: int = 0, new_selected_idx: int = 0, old_locked_uids: Set[int] = ..., new_locked_uids: Set[int] = ..., old_modified_uids: Set[int] = ..., new_modified_uids: Set[int] = ..., label: str = "Edit Subtitle Rows")`
- Extend `MasterUndoJournal.record()` coalescing: merge consecutive `SubtitleEditDelta` ops for the same `(file_path, row_uid or row_index, source)` within `COALESCE_WINDOW_SECS = 2.0` when `state.revision != state.saved_revision` and `not state.redo_stack` (updating `new_text`, `new_start_time`, `new_end_time`, `timestamp`, and `coalesced = True`).
- Extend `_auto_label()` for `SubtitleEditDelta` (`f"Edit cue #{delta.row_index + 1}"`) and `SubtitleRowsDelta` (`delta.label or "Edit Subtitle Rows"`).

---

#### [MODIFY] `core/search_engine.py`
- Import `NoTextAssetBundleError` from `.bundle_io`, `MonoBehaviourNotFoundError` from `.monobehaviour_io`, `SubtitleDocument` from `.subtitle_doc`, `load_bundle_subtitle` from `.subtitle_io`, and `format_timecode` from `.subtitle_codec` (all 100% Rule 22 lazy-UnityPy safe).
- Update `ProjectSearchEngine.search_file()`:
  - Accept `doc: Optional[Union[StoryDocument, SubtitleDocument, str]] = None`.
  - If `isinstance(doc, SubtitleDocument)` (in-memory open subtitle doc): search `doc.rows` directly and return matches (`file_type="subtitle_bundle"`).
  - For `.unity3d`/`.asset` files on disk (`options.include_bundles`):
    1. Call `load_bundle_story(file_path)` **first** (preserving legacy monkey-patch tests verbatim!).
    2. Catch `NoTextAssetBundleError` narrowly:
       - Call `load_bundle_subtitle(file_path)` and dispose `sub_env` in `finally`.
       - Catch `MonoBehaviourNotFoundError` and ignore cleanly (non-subtitle `MonoBehaviour` bundles such as `lipsyncothers_*` or `UIAtlas` do not trigger `on_error` noise).
       - Search `sub_doc.rows`, emitting `SearchResult(file_path=file_path, file_type="subtitle_bundle", line_number=row_idx + 1, box_index=row_idx, speaker=f"[{format_timecode(row.start_time)}–{format_timecode(row.end_time)}]", full_text=row.text, match_snippet=snippet, start_pos=start, end_pos=end, snippet_start=hs, snippet_end=he, match_in_speaker=False)`.

---

#### [MODIFY] `core/__init__.py`
- Re-export `SUB-01` public symbols (`SubtitleRow`, `SubtitleBundleMeta`, `SubtitleRowSnapshot`, `SubtitleLoadSnapshot`, `RowDiagnostics`, `SubtitleDocument`, `capture_subtitle_snapshot`, `LoadedSubtitleBundle`, `SubtitleInspection`, `verify_subtitle_typetree`, `inspect_subtitle_bundle`, `load_bundle_subtitle_with_fingerprint`, `load_bundle_subtitle`, `open_bundle_subtitle`, `opened_subtitle`, `save_bundle_subtitle`, `format_timecode`, `parse_timecode`, `export_srt`, `parse_srt`, `export_subtitle_json`, `parse_subtitle_json`, `serialize_subtitle_prompt_script`, `parse_subtitle_prompt_script`, `SubtitleEditDelta`, `SubtitleRowsDelta`) and add them to `__all__` without importing `UnityPy` or `tkinter`.

---

#### [MODIFY] `docs/architecture/ARCHITECTURE.md` & `docs/specs/TECHNICAL_SPEC.md`
- `docs/architecture/ARCHITECTURE.md`: Update line 22 (`Core engine` row) to document `core/subtitle_doc.py` · `core/subtitle_io.py` · `core/subtitle_codec.py` (`SUB-01`, zero Tk, CLI-reusable) AND remove the stray extra `|` column separator introduced in `6bfd50af`.
- `docs/specs/TECHNICAL_SPEC.md`: Add one concise bullet under `## Bundle and workspace persistence` documenting `Elements.SubtitleData` (`SUB-01`) verified `save_monobehaviour_typetree` with strict 4-byte IEEE-754 `float32` bit-pattern parity and `NoTextAssetBundleError` search fallback.

---

## 4. Verification Plan & Chores Handoff

### 4.1 Immediate Core Verification (Run Once Before Stopping)
Execute exactly **one** combined command in `D:\Misora-Editor-sub-01` using `py -3.12 -B -W error::SyntaxWarning` (never `py_compile`, zero `.pyc` files):
1. BOM-safe in-memory `compile()` across every new and modified `.py` file (`core/subtitle_doc.py`, `core/subtitle_io.py`, `core/subtitle_codec.py`, `core/undo_journal.py`, `core/search_engine.py`, `core/__init__.py`).
2. Rule 22 hygiene check: `import core` in a fresh Python process and assert `'UnityPy' not in sys.modules and 'tkinter' not in sys.modules`.
3. `git status --short` confirming only intended `SUB-01` paths changed and zero `.pyc` / untracked scratch artifacts exist.

### 4.2 Handoff to Chores Agent (Tests, N-4, CI, PR)
The Chores Agent will author & execute:
1. Headless unit suites (zero proprietary fixtures):
   - `tests/test_sub01_subtitle_model_and_codecs.py` (`SubtitleDocument`, float32 bit preservation, `\u3000`/leading space preservation, official timing anomalies, diagnostics, checkpoint digest, CLI slot bridge, `.srt` / Kyouka v1 JSON / AI script codecs).
   - `tests/test_sub01_subtitle_io_and_search.py` (mocked `MonoBehaviour` verification: `verify_subtitle_typetree` float32 & header checks, `MonoBehaviourNotFoundError`, `NoTextAssetBundleError` fallback in `search_engine`, `SubtitleEditDelta` coalescing, `SubtitleRowsDelta` undo/redo, Rule 22 check).
   - Optional local CDN smoke test gated strictly on `os.environ.get("MISORA_CDN_ROOT")` (zero hardcoded machine paths).
2. `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` + `--check`.
3. Full headless test suite (`discover -s tests -p "test_*.py"`) and `.github/workflows/ci-headless.yml` suite registration if adding a CI-pinned suite.
4. Commit on `feat/sub-01-core-io` and open PR against `main` for Hosted CI 3/3 verification.
