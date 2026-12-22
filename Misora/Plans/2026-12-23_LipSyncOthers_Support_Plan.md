# Misora-Editor Implementation Plan (Rev 2): Slice 1 (`LIPSYNC-01`) — Core MonoBehaviour I/O, `LipSyncOthersData`, & Shared UnityPy Loader Upgrade

- **Date:** 2026-12-23 (Rev 2 — narrowed to execution-ready Slice 1 `LIPSYNC-01` incorporating `SUB-01` reuse, path hygiene, and worktree isolation constraints)
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `origin/main@5ba37cd74ba579b66f415dd0230f4d36be6ed577`
- **Target Branch / Worktree:** New branch `feat/lipsync-01-core-io` created from `origin/main@5ba37cd74ba579b66f415dd0230f4d36be6ed577` in an isolated sibling worktree (`D:\Misora-Editor-lipsync-01`), leaving `D:\Misora-Editor` (`fix/story-packet-voice-resolution`, uncommitted `M core/story_packet.py`) completely untouched and leaving `LIPSYNC-01` changes uncommitted in the new worktree for Chores Agent.
- **Canonical Research Provenance:** `docs/research/CDN_LIPSYNC_AND_MOVIE_SUBTITLE_LEDGER.md` + fresh read-only empirical audits of all `713` translatable `lipsyncothers_*` bundles, `3` `storydata_movie_*` (`Elements.SubtitleData`) bundles, and `6` standard `storydata_*` bundles (`Python 3.12 -B`, `UnityPy 1.25.0`, `FALLBACK_UNITY_VERSION = "6000.0.58f2"`).
- **Plan Location:** `ImaterialC/A` `Misora/Plans/2026-12-23_LipSyncOthers_Support_Plan.md`

---

## Goal Description

Implement **Slice 1 (`LIPSYNC-01`)** strictly as a zero-Tk, lazy-UnityPy core layer in `Misora-Editor`:
1. Upgrade the shared `UnityPy` fallback in `core/bundle_io.py` from `"2021.3.20f1"` to `DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"`, add `NoTextAssetBundleError(BundleIOError)`, and factor shared single-FD fingerprint / save-lock helpers without breaking any existing `load_bundle_story*` or `save_bundle_story` signatures.
2. Introduce a reusable `core/monobehaviour_io.py` foundation supporting `Elements.LipSyncOthersData` now and upcoming `SUB-01` (`Elements.SubtitleData`) verbatim—including an optional `verify_tree_fn` callback and strict `m_Script` `(namespace, class_name)` parity verification on reopen.
3. Implement `core/lipsync_others.py` (`LipSyncOthersDocument`, `LipSyncBox`, `LipSyncRecord`, `LipSyncBundleMeta`, `inspect_lipsync_bundle()`, `load_bundle_lipsync*()`, `save_bundle_lipsync()`) handling the 3 translatable categories (`love`, `shiori`, `gacha`), skipping the 42 dummy categories and non-JP placeholder rows, and supporting both CLI extraction (`require_japanese=True`) and desktop re-opening of already-translated bundles (`require_japanese=False`).
4. Update `tests/test_phase3_performance_config.py:52` for `"6000.0.58f2"` and add lean pure-Python headless unit tests in `tests/test_lipsync_others_io.py` with zero hardcoded local paths (optional local CDN smoke test gated strictly on `MISORA_CDN_ROOT`).

### Hard Scope Boundaries (Enforced)
- **IN SCOPE (`LIPSYNC-01`):** `core/bundle_io.py`, `core/monobehaviour_io.py` (NEW), `core/lipsync_others.py` (NEW), `core/__init__.py`, `tests/test_phase3_performance_config.py`, `tests/test_lipsync_others_io.py` (NEW).
- **STRICTLY UNTOUCHED:** `__init__.py` (`__version__ = "1.4.15.38"` unchanged), `misora.py`, `ui/**`, `core/story_ast.py`, `core/glossary_plugin/**`, `core/story_batch/**`, `core/story_packet.py`, and `D:\Misora-Editor` checkout state.
- **DEFERRED (Outside Slice 1):** Slice 2 (`LIPSYNC-02` Desktop Editor UI integration), `SUB-01` (`core/subtitle_io.py` + Subtitle Editor UI), Track B Glossary v4 CLI integration, and doc/symbol-index sync (handed off to Chores Agent unless requested).

---

## Empirical Pre-Design Verification (Fresh Read-Only Audits)

| Corpus Audited | Empirical Result | Direct Design Consequence |
|---|---|---|
| **713 translatable `lipsyncothers_*` (`356` `love`, `1` `shiori`, `356` `gacha`)** | **100%** have exact 1 `MonoBehaviour`, `Elements.LipSyncOthersData`, embedded `serialized_type.node`, 4-digit ID (`m_Name == f"lipsync_{cat}_{id4}"`), uniform 5-key `recordList` items (`face`, `is_enable`, `lines`, `time`, `voice_id`), `0` duplicate `voice_id`, `0` disabled rows, `0` NGUI tags, `0` `{0}` placeholders. | Require unique `Elements.LipSyncOthersData` with embedded non-generic TypeTree; expose `category`, `asset_id`, and `voice_id` cleanly for Glossary v4 `units.resolve(db)` without coupling core to MasterDB. |
| **Top-level TypeTree & `save_typetree()` parity (`327` `lipsyncothers` tested)** | Top-level keys include `CommonParam` and `Params` (`272` bundles have float32 `Params` lists). **`327 / 327` no-op round-trips produced `0` raw `MonoBehaviour` byte diffs**, `0` TypeTree diffs, and `100%` non-target object SHA-256 parity. | Retain verbatim original `_raw_typetree` and patch **only** `recordList[i]["lines"]` for modified translatable records. |
| **`gacha` mixed & empty bundles** | `46` all-JP, `304` mixed, **`6` zero-JP** (`1036`, `1047`, `1063`, `1095`, `1230` placeholder-only; **`1323` has `recordList == []`**). All `314` non-JP rows are strictly `"lines"` (`23`) or `"Lines"` (`291`). | Fail closed with `EmptyLipSyncBundleError` when `translatable_count == 0` (unless `allow_empty=True`); `inspect_lipsync_bundle()` classifies them non-raising as `"zero_translatable_rows"`. |
| **Per-record newline styles (`5,309` rows)** | `4,507` literal `\\n`; `796` single-line; `3` raw LF (`love_1075` #5, `love_1109` #10, `love_1419` #10); **`2` raw CRLF** (`gacha_1344` #1 trailing `\r\n`, `gacha_1410` #0); **`1` mixed LF + literal `\\n`** (`love_1812` #8). | Untouched rows keep `original_lines` bit-for-bit. Edited rows serialize via homogeneous row style (`\r\n` if CRLF-only, `\n` if LF-only, literal `\\n` if literal-`\n`, mixed, or single-line). Zero ADV `DEF-01` `" "` padding. |
| **Sibling `Elements.SubtitleData` (`3` `storydata_movie_*` sampled)** | `cls=Elements.SubtitleData`, `m_Name='movie_180100301'`, keys `['m_GameObject', 'm_Enabled', 'm_Script', 'm_Name', 'recordList']`, `recordList[i]` = `{startTime: float32, endTime: float32, text: str}`, `noop_raw_eq=True`, `noop_tree_eq=True`. | Confirms Note #1 directly: when `SUB-01` later edits float64 timestamps (`0.9` → float32 `0.8999999761581421`), exact dict equality would false-fail—`verify_tree_fn` + `m_Script` reopen parity solves `SUB-01` cleanly up front! |
| **Standard ADV `storydata_*` under `"6000.0.58f2"` (`6` sampled)** | `6 / 6` (`0000011..0000022`, `7023000.unity3d`) loaded and round-tripped byte-equal (`objs=4->4`). | Safe shared loader upgrade. |

---

## Engineering Feedback & Recommendations on the Three Execution Notes

1. **Note #1 (`verify_tree_fn` + `m_Script` reopen parity for `SUB-01`) — Strongly Endorsed + Two Refinements:**
   - **Empirical validation:** Our probe of `storydata_movie_180100301..180300301.unity3d` confirmed `startTime`/`endTime` are Unity `float32` values (`0.8999999761581421`, `3.200000047683716`). Providing `verify_tree_fn: Optional[Callable[[Dict[str, Any], Dict[str, Any]], Any]] = None` (defaulting to exact `reopened_tree == patched_tree`) lets `SUB-01` plug in float32-tolerant timestamp checks alongside exact `text` equality without modifying `core/monobehaviour_io.py`.
   - **Refinement A (Fail-closed `verify_tree_fn` semantics):** Treat BOTH raised exceptions AND an explicit `False` return value from `verify_tree_fn(patched_tree, reopened_tree)` as verification failure (raising `BundleIOError`), so a predicate-style callback can never silently pass on `False`.
   - **Refinement B (Explicit `expected_script` + auto-derivation):** Accept optional `expected_script: Optional[Tuple[str, str]] = None` (`(namespace, class_name)`) on `save_monobehaviour_typetree()`. When omitted, auto-derive it from `read_monoscript_metadata(mb_obj)` pre-save. On reopen, always verify `(reopened_ns, reopened_cls) == expected_script` whenever `expected_script` is known (and `save_bundle_lipsync()` always passes `expected_script=("Elements", "LipSyncOthersData")` explicitly so even partial mocks cannot bypass script identity checks).
   - **Refinement C (Composite object keys for non-target checks):** Compare `_obj_key(o) != target_key` (`(sf_name, path_id)`) instead of bare `path_id != target_path_id` so multi-`SerializedFile` bundles cannot collide on `path_id`.

2. **Note #2 (`MISORA_CDN_ROOT` Path Hygiene) — Strongly Endorsed:**
   - Zero hardcoded `D:\CDN\...` or user-specific paths in any committed file (`core/` or `tests/`).
   - In `tests/test_lipsync_others_io.py`, resolve optional local smoke fixtures exclusively via `os.environ.get("MISORA_CDN_ROOT", "").strip()` (accepting either the CDN root containing `a/lipsyncothers/assetbundle` or the `assetbundle` folder itself), skipped cleanly via `@unittest.skipUnless(...)` when unset.

3. **Note #3 (`feat/lipsync-01-core-io` Worktree Isolation) — Strongly Endorsed:**
   - `D:\Misora-Editor` is on `fix/story-packet-voice-resolution` with uncommitted `M core/story_packet.py`. Creating an isolated sibling worktree (`git -C D:/Misora-Editor worktree add -b feat/lipsync-01-core-io D:/Misora-Editor-lipsync-01 origin/main`) touches zero files in `D:\Misora-Editor`, avoids `commit`/`push`/`reset`/`clean`/`stash` in `D:\Misora-Editor`, branches cleanly off `origin/main@5ba37cd74ba579b66f415dd0230f4d36be6ed577`, and leaves `LIPSYNC-01` edits uncommitted in `D:\Misora-Editor-lipsync-01` ready for Chores Agent review/testing/commit.

4. **One Subtle Watch-Out (`core/__init__.py` & Rule 22):**
   - Adding re-exports to `core/__init__.py` is completely safe for Rule 22 **provided** neither `core/monobehaviour_io.py` nor `core/lipsync_others.py` imports `UnityPy` at module scope (both call `core.bundle_io.get_unitypy()` lazily inside load/save functions only). We will verify this with a fresh subprocess test (`import core`, `import core.monobehaviour_io`, `import core.lipsync_others` → `'UnityPy' not in sys.modules and 'tkinter' not in sys.modules`).

---

## User Review Required

> [!IMPORTANT]
> **Worktree Location Confirmation:** Execution will create `feat/lipsync-01-core-io` from `origin/main@5ba37cd74ba579b66f415dd0230f4d36be6ed577` at `D:\Misora-Editor-lipsync-01` (leaving `D:\Misora-Editor` and its uncommitted `core/story_packet.py` completely untouched, and leaving all `LIPSYNC-01` edits uncommitted in the new worktree for Chores Agent). Let us know if you prefer a different worktree path.

> [!WARNING]
> **Live Game Client Gate Remains `UNVERIFIED`:** Repacked `Elements.LipSyncOthersData` bundles have been verified by UnityPy round-trip (`327/327` zero raw-byte diff on no-op), but live loading in *Princess Connect! Re:Dive* under `PrincessRedirector 2.0.0` remains `UNVERIFIED` until manual QA.

---

## Architecture Diagram (Slice 1 `LIPSYNC-01`)

```mermaid
flowchart LR
    BIO["core/bundle_io.py\nDEFAULT_FALLBACK_UNITY_VERSION = 6000.0.58f2\nNoTextAssetBundleError\nread_bundle_bytes_with_fingerprint()\nacquire_save_slot()"]
    MBIO["core/monobehaviour_io.py [NEW]\nread_monoscript_metadata()\nhas_embedded_game_typetree()\nfind_unique_monobehaviour()\nsave_monobehaviour_typetree(\n  verify_tree_fn, expected_script)"]
    LSIO["core/lipsync_others.py [NEW]\nLipSyncOthersDocument / LipSyncBox\ninspect_lipsync_bundle()\nload_bundle_lipsync*\nsave_bundle_lipsync()"]
    FUTURE_SUB["Future SUB-01\ncore/subtitle_io.py\n(reuses MBIO verbatim)"]
    FUTURE_UI["Future LIPSYNC-02 / Track B\nMisoraApp UI & Glossary v4 CLI"]

    BIO --> MBIO
    MBIO --> LSIO
    MBIO -.-> FUTURE_SUB
    LSIO -.-> FUTURE_UI
```

---

## Proposed Changes (`LIPSYNC-01` Only)

### 1. Shared UnityPy Loader & Atomic Helpers

#### [MODIFY] `core/bundle_io.py`
- Add `DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"` and assign `UnityPy.config.FALLBACK_UNITY_VERSION = DEFAULT_FALLBACK_UNITY_VERSION` inside `get_unitypy()`.
- Add `class NoTextAssetBundleError(BundleIOError): pass` and raise it when a readable bundle has zero `TextAsset` objects in `load_bundle_story_with_fingerprint()`.
- Factor `read_bundle_bytes_with_fingerprint(path: Union[str, Path]) -> Tuple[bytes, FileFingerprint]` (single-FD 2-attempt zero-TOCTOU reader) and use it from both `load_bundle_story_with_fingerprint()` and `core/monobehaviour_io.py`.
- Add `@contextmanager def acquire_save_slot()` wrapping `_save_lock` / `_is_saving` (preserving exact `_is_saving` global behavior for existing tests like `test_v15_s01_stability_remediation.py`).
- Share the exact preflight/backup/replace sequence cleanly without changing `save_bundle_story()`'s behavior or signature.

---

### 2. Shared Reusable MonoBehaviour TypeTree Layer

#### [NEW] `core/monobehaviour_io.py`
Zero-Tk, zero-`misora`, lazy-UnityPy module.

Key symbols:
- `_GENERIC_MB_BASE_FIELDS = frozenset({"m_GameObject", "m_Enabled", "m_Script", "m_Name"})`
- `read_monobehaviour_header_safe(obj: Any) -> Any` (`parse_monobehaviour_head()` if present, else `obj.read(check_read=False)`).
- `read_monoscript_metadata(mb_obj: Any, *, head: Any = None) -> Tuple[str, str, str]` → `(class_name, namespace, assembly)`.
- `has_embedded_game_typetree(obj: Any) -> bool` (inspects `obj.serialized_type.node`; rejects `None`, empty, or base-4-fields-only generic headers).
- `load_unity_env_with_fingerprint(path: Union[str, Path]) -> Tuple[Any, FileFingerprint]` (reads via `bundle_io.read_bundle_bytes_with_fingerprint()`, opens via `bundle_io.get_unitypy().load(raw_bytes)`).
- `find_unique_monobehaviour(env: Any, *, namespace: str, class_name: str, bundle_name: str) -> Tuple[Any, str, str, int, Dict[str, Any]]`:
  - Iterates `env.objects` filtering `obj.type.name == "MonoBehaviour"`.
  - Resolves `m_Script` metadata via `read_monoscript_metadata(obj)` and matches `(namespace, class_name)`.
  - Fails closed (`BundleIOError`) if `0` matches, `>1` matches, missing/generic embedded TypeTree, non-integral/bool `path_id`, or unreadable/non-mapping `read_typetree()`.
  - Returns `(mb_obj, m_name, sf_name, path_id, dict(tree))`.
- `validate_finite_typetree(value: Any, *, path: str = "$") -> None` (rejects `NaN`/`Inf` floats before `save_typetree()`).
- `save_monobehaviour_typetree(...) -> int`:
  ```python
  def save_monobehaviour_typetree(
      env: Any,
      mb_obj: Any,
      patched_tree: Dict[str, Any],
      out_path: Union[str, Path],
      *,
      original_tree: Optional[Dict[str, Any]] = None,
      expected_script: Optional[Tuple[str, str]] = None,  # (namespace, class_name)
      verify_tree_fn: Optional[Callable[[Dict[str, Any], Dict[str, Any]], Any]] = None,
      backup_dir: Optional[Path] = None,
      expected_source_sha256: Optional[str] = None,
      verify_raw_noop: bool = False,
  ) -> int:
  ```
  - **Preflight:** Shared `bundle_io.acquire_save_slot()`; optional `expected_source_sha256` → `ExternalBundleModifiedError`; validate `has_embedded_game_typetree(mb_obj)` and `validate_finite_typetree(patched_tree)`.
  - **Pre-save snapshot:** `target_key = _obj_key(mb_obj)`, `target_path_id`, `target_name`, `resolved_script = expected_script or ((ns, cls) if cls else None)`, `source_obj_count`, `orig_raw_bytes = _get_raw_bytes(mb_obj)`, and `non_target_hashes` keyed by `_obj_key(o)` for every `o` where `_obj_key(o) != target_key`.
  - **Write & verify `.tmp`:**
    1. `mb_obj.save_typetree(patched_tree)` → `saved_bytes = env.file.save(packer="original")` → `tmp_path.write_bytes(saved_bytes)`.
    2. Reopen via `get_unitypy().load(tmp_path.read_bytes())` (with `dispose_unity_env(env_check)` in `finally:`).
    3. Find target `MonoBehaviour` by `target_key` (fallback `path_id` if mock omits `assets_file.name`). Verify `m_Name` matches `target_name`.
    4. **Verify `m_Script` parity:** If `resolved_script is not None`, call `r_cls, r_ns, _ = read_monoscript_metadata(target_in_check)` and require `(r_ns, r_cls) == resolved_script`.
    5. **Verify TypeTree parity:** Call `reopened_tree = dict(target_in_check.read_typetree())`. If `verify_tree_fn is not None`, call `res = verify_tree_fn(patched_tree, reopened_tree)` and raise `BundleIOError` if `res is False` (any raised exception wraps cleanly as `BundleIOError`). Else require `reopened_tree == patched_tree`.
    6. **Optional no-op raw check:** If `verify_raw_noop and original_tree is not None and patched_tree == original_tree`, verify `_get_raw_bytes(target_in_check) == orig_raw_bytes`.
    7. **Bundle integrity:** Verify `len(list(env_check.objects)) == source_obj_count` and exact non-target key set + SHA-256 raw-byte parity.
  - **In-memory rollback on failure:** On any exception after `mb_obj.save_typetree(patched_tree)`, best-effort restore `mb_obj.set_raw_data(orig_raw_bytes)` (fallback `mb_obj.save_typetree(original_tree)`).
  - **Commit:** Optional backup, intra-save `(mtime_ns, size)` guard, 5-attempt Windows retry `os.replace(tmp_path, out_path)`, `.tmp` cleanup in `finally:`.

---

### 3. `Elements.LipSyncOthersData` Core Model & Bundle I/O

#### [NEW] `core/lipsync_others.py`
Zero-Tk, zero-`misora`, lazy-UnityPy module.

- **Classification & Filtering Constants:**
  - `LIPSYNC_NAMESPACE = "Elements"`, `LIPSYNC_CLASS_NAME = "LipSyncOthersData"`
  - `LIPSYNC_MANDATORY_CATEGORIES = frozenset({"love", "shiori"})`
  - `LIPSYNC_MIXED_CATEGORIES = frozenset({"gacha"})`
  - `TRANSLATABLE_LIPSYNC_CATEGORIES = LIPSYNC_MANDATORY_CATEGORIES | LIPSYNC_MIXED_CATEGORIES`
  - `LIPSYNC_PLACEHOLDER_LITERALS = frozenset({"lines", "lipsync"})`
  - `LIPSYNC_MNAME_RE`, `LIPSYNC_FILENAME_RE`, `JAPANESE_CHAR_RE`
  - Exceptions: `UnsupportedLipSyncBundleError(BundleIOError)`, `DummyLipSyncBundleError(UnsupportedLipSyncBundleError)`, `EmptyLipSyncBundleError(UnsupportedLipSyncBundleError)`.
- **Pure Helpers:**
  - `parse_lipsync_identity(m_name: str, filename: str = "") -> Tuple[str, str]`
  - `is_placeholder_lines(text: str) -> bool`
  - `contains_japanese(text: str) -> bool`
  - `detect_newline_style(raw: str) -> str` (`"crlf"`, `"lf"`, `"literal_bs_n"`, `"mixed"`, `"none"`)
  - `lipsync_raw_to_display(raw: str) -> str`
  - `display_to_lipsync_raw(display_text: str, *, original_raw: str, newline_style: str) -> str`
- **Document & Projection Classes:**
  - `LipSyncFaceCue`, `LipSyncBundleMeta`, `LipSyncInspection`, `LipSyncRecord`, `LipSyncSeg`, `LipSyncBox` (read-only UI projection duck-typing Misora's `Box` contract + `__deepcopy__` guard), `LipSyncOthersDocument`:
    - Capability flags: `doc_kind = "lipsync_others"`, `supports_structural_edits = False`, `supports_speaker_edit = False`, `supports_raw_commands_edit = False`.
    - `from_typetree(tree, *, asset_name, filename="", path_id=0, serialized_file="", require_japanese=False) -> LipSyncOthersDocument` (deep-copies `tree`, validates `recordList` strictly, populates `all_records` + `boxes`, computes `meta`).
    - `inject_box(box_index, new_speaker, new_text, fill="", seg_texts=None)` (updates only `lines` for translatable row; preserves untouched rows verbatim; no `DEF-01` `" "` padding).
    - `replace_box(box_index, snapshot)` (updates `lines` in place preserving `uid` & `record_index`).
    - `snapshot_state()` / `restore_state(state)` (atomic rollback for CSIF/batch callers).
    - `to_typetree() -> Dict[str, Any]` (deep copy of `_raw_typetree` with only modified translatable rows' `lines` patched).
    - `mark_saved_baseline(saved_tree: Dict[str, Any]) -> None` (updates `_raw_typetree` and `original_lines` after a verified save).
    - `to_checkpoint_text() -> str`, `render_raw_view_lines(active_box_idx=None)`, `has_metadata() -> False`, `get_metadata()`, `actors() -> []`.
- **Bundle Load / Inspect / Save APIs:**
  - `inspect_lipsync_bundle(path: Union[str, Path]) -> LipSyncInspection` (non-raising CLI inventory helper; always disposes `env`).
  - `load_bundle_lipsync_with_fingerprint(path, *, require_japanese=False, allow_empty=False) -> Tuple[LipSyncOthersDocument, Any, Any, str, FileFingerprint]`.
  - `load_bundle_lipsync(path, *, require_japanese=False, allow_empty=False) -> Tuple[LipSyncOthersDocument, Any, Any, str]`.
  - `save_bundle_lipsync(env, mb_obj, doc, out_path, *, backup_dir=None, expected_source_sha256=None) -> int` (delegates to `save_monobehaviour_typetree(..., expected_script=("Elements", "LipSyncOthersData"), verify_raw_noop=True)` and calls `doc.mark_saved_baseline(patched_tree)` on success).

---

### 4. Core Package Re-Exports & Tests

#### [MODIFY] `core/__init__.py`
- Re-export `DEFAULT_FALLBACK_UNITY_VERSION`, `NoTextAssetBundleError` from `core.bundle_io`, `read_monoscript_metadata`, `has_embedded_game_typetree`, `find_unique_monobehaviour`, `save_monobehaviour_typetree` from `core.monobehaviour_io`, and `LipSyncOthersDocument`, `LipSyncBundleMeta`, `LipSyncInspection`, `LipSyncRecord`, `LipSyncBox`, `UnsupportedLipSyncBundleError`, `DummyLipSyncBundleError`, `EmptyLipSyncBundleError`, `inspect_lipsync_bundle`, `load_bundle_lipsync_with_fingerprint`, `load_bundle_lipsync`, `save_bundle_lipsync` from `core.lipsync_others`.

#### [MODIFY] `tests/test_phase3_performance_config.py`
- Update line 52 (`test_02_unitypy_lazy_load_under_lock`) from `"2021.3.20f1"` to `DEFAULT_FALLBACK_UNITY_VERSION` (`"6000.0.58f2"`).

#### [NEW] `tests/test_lipsync_others_io.py`
Lean, pure-Python, zero-Tk headless unit tests (zero hardcoded machine paths):
1. **Rule 22 import isolation:** Subprocess test verifying `import core`, `import core.monobehaviour_io`, and `import core.lipsync_others` import neither `UnityPy` nor `tkinter`.
2. **`core/bundle_io.py` compatibility:** `NoTextAssetBundleError` is a subclass of `BundleIOError` and is raised on 0-`TextAsset` bundles.
3. **`core/monobehaviour_io.py` contracts (synthetic fakes):**
   - `find_unique_monobehaviour`: 1 match succeeds; 0 matches, >1 matches, wrong `m_Script`, generic 4-field-only `serialized_type.node`, and non-int `path_id` fail closed.
   - `save_monobehaviour_typetree`: happy-path atomic save + reopen verification; custom `verify_tree_fn` callback (both pass, return `False`, and raise error for `SUB-01` float32 tolerance); `m_Script` `(namespace, class_name)` mismatch on reopen aborts & rolls back in-memory `mb_obj`; non-target object SHA-256 mismatch aborts & rolls back; `ExternalBundleModifiedError` preflight; `_is_saving` reset on error; non-finite `NaN`/`Inf` rejected pre-write.
4. **`core/lipsync_others.py` contracts:**
   - Category allowlist: `love`, `shiori`, `gacha` accepted; `home`, `lose`, `rarity`, `storyeventtop`, unknown rejected with `DummyLipSyncBundleError`.
   - `gacha` mixed filtering: `"lines"`, `"Lines"`, `"lipsync"`, `""`, and `is_enable == 0` excluded from `boxes` and preserved verbatim at original indices in `to_typetree()`.
   - Zero-translatable & empty `recordList` bundles raise `EmptyLipSyncBundleError` (and succeed with `allow_empty=True`); `inspect_lipsync_bundle()` classifies all statuses without raising.
   - Dual-mode `require_japanese=True` (CLI JP-only) vs `require_japanese=False` (Desktop reopen of already-translated English bundle).
   - Per-record newline preservation: untouched rows (`\\n`, `\n`, `\r\n`, trailing `\r\n`, mixed `\n`+`\\n`) stay bit-for-bit verbatim; edited rows preserve homogeneous LF/CRLF and default single-line/mixed to literal `\\n`; empty string does NOT inject `" "` (`DEF-01`).
   - `CommonParam`, `Params` (float32), `face`, `time`, `voice_id`, and unknown sibling keys preserved verbatim in `to_typetree()`.
   - `inject_box()`, `replace_box()`, `snapshot_state()`/`restore_state()`, `to_checkpoint_text()`, `render_raw_view_lines()`, and forbidden `copy.deepcopy(box)`.
5. **Optional env-gated local CDN smoke test (`MISORA_CDN_ROOT`):** Skipped automatically when `MISORA_CDN_ROOT` is unset; when set, runs real UnityPy `inspect_lipsync_bundle()` + scratch-dir `save_bundle_lipsync()` round-trip on real `love`/`shiori`/`gacha`/`home` samples.

---

## Verification Plan (Post-Approval Execution)

Per Global Coding & Quota Efficiency Rules, after core `LIPSYNC-01` implementation in `D:\Misora-Editor-lipsync-01`, we will run **one concise syntax/focused unit verification** and hand off remaining full-suite tests, symbol index regeneration, and documentation chores to Chores Agent:
```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_phase3_performance_config tests.test_lipsync_others_io -v
```
And verify `git -C D:/Misora-Editor status --short` confirms `D:\Misora-Editor` remained 100% untouched.
