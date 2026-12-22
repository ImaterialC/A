# Misora-Editor Implementation Plan: `LipSyncOthersData` Bundle Support & Shared UnityPy Loader Upgrade

- **Date:** 2026-12-23
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` `main@5ba37cd74ba579b66f415dd0230f4d36be6ed577` (note: local working tree has pre-existing unrelated unstaged edit `M core/story_packet.py`, out of scope and untouched)
- **Canonical Research Provenance:** `docs/research/CDN_LIPSYNC_AND_MOVIE_SUBTITLE_LEDGER.md` + fresh read-only empirical verification across all `713` translatable CDN bundles (`Python 3.12 -B`, `UnityPy 1.25.0`, `FALLBACK_UNITY_VERSION = "6000.0.58f2"`)
- **Upstream References:** `D:\Kyouka-Asset-Explorer-Beta\src\monobehaviour_extractors.py` (`extract_lipsyncothers_records`, `unity_text.py`), `ImaterialC/A` `Misora/Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md` (`44b38143`)
- **Plan Location:** `ImaterialC/A` `Misora/Plans/2026-12-23_LipSyncOthers_Support_Plan.md`

---

## Goal Description

Enable `Misora-Editor` to parse, display, edit, undo/redo, and safely atomic-repack Japanese-bearing `lipsyncothers_*` Unity AssetBundles (`Elements.LipSyncOthersData` `MonoBehaviour`) across the **3 translatable categories** (`love`, `shiori`, `gacha`), while cleanly skipping the **42 dummy lip-sync categories** and non-Japanese placeholder rows (`"lines"`, `"Lines"`, `"lipsync"`), and upgrading the shared `UnityPy` loader fallback in `core/bundle_io.py` from `"2021.3.20f1"` to `"6000.0.58f2"`.

To prevent double refactoring across upcoming tracks (`storydata_movie_*` / `Elements.SubtitleData` and Glossary v4 CLI automation), this plan splits work into **two clean slices**:
1. **Slice 1 (`LIPSYNC-01` — Core MonoBehaviour Foundation & `LipSyncOthers` I/O, Zero-Tk):** Upgrades `core/bundle_io.py`, introduces a reusable `core/monobehaviour_io.py` verified atomic TypeTree round-trip layer (directly reusable by `Elements.SubtitleData`), and builds `core/lipsync_others.py` (`LipSyncOthersDocument` + CLI-ready inspection/load/save APIs).
2. **Slice 2 (`LIPSYNC-02` — Misora Desktop Editor Integration):** Integrates `LipSyncOthersDocument` into Misora's existing Dialogue View, All Script View, Dual View / Tier-1 Raw Text + MeCab Furigana, Undo/Redo, Save/DEC-18/XU003, CSIF copy/paste-replace, and Search/Replace flows—while fail-closing all ADV-only structural mutations (`New`/`Delete`/`Move`/`Clone`/PA-04 Continuation Box/Speaker edit/Raw Commands edit).

---

## Empirical Pre-Design Verification (Fresh 713-Bundle Corpus Audit)

Before locking the design, a read-only Python 3.12 `-B` audit was run against all `713` translatable bundles under `D:\CDN\a\lipsyncothers\assetbundle\` (`356` `love`, `1` `shiori`, `356` `gacha`) plus `6` standard ADV `storydata_*.unity3d` bundles (`0000011..0000022`, `7023000.unity3d`). Six concrete findings directly shape this plan:

| Check | Empirical Result | Direct Design Consequence |
|---|---|---|
| **MonoBehaviour cardinality & TypeTree** | `713 / 713` bundles have **exact 1 `MonoBehaviour`**, **100%** `Elements.LipSyncOthersData`, **100%** embedded `serialized_type.node` (`has_node=True`). | No external TypeTree generator is needed; require unique `Elements.LipSyncOthersData` with embedded non-generic TypeTree and fail closed otherwise. |
| **Top-level TypeTree sibling fields** | Every bundle has `['m_GameObject', 'm_Enabled', 'm_Script', 'm_Name', 'CommonParam', 'Params', 'recordList']`. **`272` bundles have non-empty `Params` (32-bit float lists)** (e.g., `gacha_1009`: `[3.4000000953674316, 3.4000000953674316]`); `315` distinct `(CommonParam, Params)` pairs exist. | **Never** rebuild the TypeTree from an extracted summary dict (as Kyouka's JSON export does). Retain the verbatim original TypeTree and patch **only** `recordList[i]["lines"]` in place. |
| **No-op `save_typetree()` round-trip** | Tested `327 / 327` bundles (all `272` float-`Params` bundles, all LF/CRLF/mixed rows, `shiori`, and sampled `love`/`gacha`): **`0` raw `MonoBehaviour` byte diffs** (`mb2.get_raw_data() == mb1.get_raw_data()`), **`0` TypeTree diffs**, **100% non-target object SHA-256 parity** (`MonoScript`, `AssetBundle`). | `save_typetree()` + `env.file.save(packer="original")` is lossless for `float32` `Params`/`face.Time` and untouched fields. Bundle outer container grows by `+17..27` bytes due to LZ4 block re-packing—live game client QA remains mandatory. |
| **Filename / `m_Name` / `voice_id` invariants** | **100%** of the `713` translatable bundles have 4-digit IDs (`m_Name == f"lipsync_{cat}_{id4}"`, `0` mismatches; 5/6-digit IDs occur only in dummy categories). **100%** of `5,309` records have exact 5 keys `('face', 'is_enable', 'lines', 'time', 'voice_id')`. **`0` duplicate `voice_id`** within any bundle; **`0` disabled rows**; **`0` NGUI `[...]` tags**; **`0` `{0}` placeholders**. | `voice_id` is unique per bundle, giving `RawTextLoadSnapshot` (`DialogueBoxIdentity`) deterministic 1:1 identity. Expose `asset_id` (`"1001"`) + `voice_id` cleanly so Glossary v4 can resolve `int(asset_id + "01")` against `units.resolve(db)` without coupling core I/O to MasterDB. |
| **`gacha` mixed & empty bundles** | Across `356` `gacha` bundles: `46` all-JP, `304` mixed JP+placeholder, **`6` zero-JP** (`1036`, `1047`, `1063`, `1095`, `1230` contain only `"lines"`/`"Lines"`; **`1323` has `recordList == []`**). All `314` non-JP `gacha` rows are strictly `"lines"` (`23`) or `"Lines"` (`291`). | Must handle empty `recordList` and zero-translatable `gacha` bundles fail-closed (clear skip status in CLI; friendly refusal dialog in Desktop Editor). |
| **Per-record newline styles (correction to ledger)** | Across `5,309` rows: `4,507` literal `\\n` only; `796` single-line (`482` JP + `314` dummy); `3` raw LF (`love_1075` #5, `love_1109` #10, `love_1419` #10); **`2` raw CRLF** (`gacha_1344` #1 with trailing `\r\n`, `gacha_1410` #0); **`1` mixed literal `\\n` + raw LF in the same row** (`love_1812` #8). | Untouched rows MUST preserve `original_lines` bit-for-bit. Edited rows serialize line breaks using the row's homogeneous break style (`\r\n` if CRLF-only, `\n` if LF-only, literal `\\n` if literal-`\n`, mixed, or single-line). Never apply ADV `DEF-01` `" "` empty-string padding. |
| **Standard `storydata` under `"6000.0.58f2"`** | `6 / 6` tested (`0000011..0000022`, `7023000.unity3d`): `100%` load + `TextAsset` round-trip byte-equal (`objs=4->4`). | Upgrading `FALLBACK_UNITY_VERSION` to `"6000.0.58f2"` is safe for standard ADV `storydata` bundles, with one test pin (`test_phase3_performance_config.py:52`) to update. |

---

## Architectural Opinions, Criticisms & Alternative Trade-offs

### 1. Do NOT Shoehorn `LipSyncOthersData` into `StoryDocument` (Strong Recommendation)
It is tempting to synthesize fake `StoryDocument` `print#6` / `voice#9` records so every existing UI/search/undo callsite "just works." **We strongly advise against this** for five concrete reasons:
- **Contradictory mutation invariants:** `StoryDocument` permits inserting/deleting/moving/cloning boxes, PA-04 continuation boxes, `print` ↔ `tag` conversion, Raw Commands v2 editing, Box 0 metadata, and `DEF-01` `" "` empty-arg binary serialization. None of these are legal on a fixed-index `Elements.LipSyncOthersData.recordList` bound to audio clips (`voice_id`) and lip-sync timestamps (`time`/`face`).
- **No serialized speaker field:** `LipSyncOthersData` records contain no speaker string. Synthesizing a fake `print` speaker would invite translators to edit a field that cannot be saved back to the bundle.
- **Hidden skipped rows in `gacha`:** `304` of `356` `gacha` bundles mix Japanese dialogue rows with `"lines"`/`"Lines"` dummy rows. A dedicated `LipSyncOthersDocument` keeps `all_records` (all indices, untouched) separate from `boxes` (translatable rows only, each referencing its authoritative `record_index`), guaranteeing dummy rows are neither displayed nor corrupted.
- **Per-record newline styles:** `StoryDocument` uses one document-wide `self.break_char`, whereas `LipSyncOthersData` requires per-record verbatim preservation and `\\n` default serialization.
- **Preserves `core/story_ast.py` untouched:** Matches `docs/research/CDN_LIPSYNC_AND_MOVIE_SUBTITLE_LEDGER.md §6.1` and avoids destabilizing ADV serialization tests.

**Recommended pattern:** Introduce a dedicated `LipSyncOthersDocument` + `LipSyncBox` projection that **duck-types Misora's read/edit projection contract** (`boxes`, `uid`, `speaker`, `voice_cue`, `kind="lipsync"`, `segs` [len 1], `clean_text`, `text`, `raw`, `has_metadata() -> False`, `get_metadata()`, `inject_box()`, `replace_box()`) plus explicit **capability flags** (`doc_kind="lipsync_others"`, `supports_structural_edits=False`, `supports_speaker_edit=False`, `supports_raw_commands_edit=False`). This reuses ~90% of Misora's Dialogue, All Script, Dual View, MeCab Ruby, MTL Drawer, XUAT Cache, XU003 Guard, and `BoxEditDelta` Undo/Redo machinery with **zero** ADV corruption risk.

### 2. Critical Row-Filter Catch: Initial JP Extraction vs. Re-Opening Translated English Bundles
A naive `contains_japanese(lines)` filter breaks an obvious real-world Desktop Editor workflow: **opening a `love`/`shiori`/`gacha` bundle you already translated into English yesterday to proofread or tweak a line.** If every translated row lacks Japanese characters, a JP-only filter would hide 100% of the translated boxes and refuse to open the file!

- **Proposed dual-mode rule:**
  - **Placeholder check:** `is_placeholder_lines(s)` → `s == ""` or `s.strip().casefold() in {"lines", "lipsync"}`.
  - **CLI automation (`require_japanese=True`):** `category in {"love", "shiori", "gacha"}` AND `is_enable != 0` AND `not is_placeholder_lines(raw)` AND `contains_japanese(raw)`. On the CDN corpus, this selects the exact `4,995` JP rows and skips all `314` `gacha` placeholders, all `6` zero-JP `gacha` bundles, and all `42` dummy categories.
  - **Desktop Editor (`require_japanese=False`, default for `open_file`):** `category in {"love", "shiori", "gacha"}` AND `is_enable != 0` AND `not is_placeholder_lines(raw)`. On untouched JP CDN bundles, this selects the **exact same `4,995` rows** (empirically verified: 100% of non-JP rows in `gacha` are `"lines"`/`"Lines"`, and `love`/`shiori` have `0` non-JP rows)—**while still allowing translators to reopen, proofread, and re-save already-translated English bundles!**

### 3. `FALLBACK_UNITY_VERSION = "6000.0.58f2"` Upgrade Impact & Caveats
- **Global state caveat:** `UnityPy.config.FALLBACK_UNITY_VERSION` is process-global. Upgrading it in `core/bundle_io.py:get_unitypy()` unlocks UnityFS v8 / `"0.0.0"` bundles for the entire app and CLI (`lipsyncothers_*`, `storydata_movie_*`, modern CDN `storydata_*`).
- **Residual risk:** Legacy Crunchyroll Global (`Legacy_Global/`) bundles carry explicit Unity 2018/2019 header strings (so UnityPy ignores the fallback), **unless** any older bundle also stripped its version header to `"0.0.0"`. We should add a regression check against any locally available older fixture bundles during Slice 1 QA.
- **Warning log spam:** UnityPy emits 2 `UnityVersionFallbackWarning` messages per `"0.0.0"` bundle (`1,426` warnings for a 713-bundle CLI scan). Rather than silencing all UnityPy warnings globally, `core/monobehaviour_io.py` / `core/bundle_io.py` can optionally suppress only `UnityVersionFallbackWarning` inside a scoped `warnings.catch_warnings()` block during `UnityPy.load(...)` once `get_unitypy()` has intentionally configured `DEFAULT_FALLBACK_UNITY_VERSION`.
- **Monkey-patch preservation in `misora.py`:** Existing test suites (`test_s1_open_file_safety.py`, `test_stab_w1_01/02/08/11`, `test_v15_s01_stability_remediation.py`) monkey-patch `misora.load_bundle_story` and `misora.save_bundle_story`. Therefore `open_file()` MUST continue calling `load_bundle_story(file_path)` first and fall back to `load_bundle_lipsync_with_fingerprint(file_path)` **only** on a dedicated `NoTextAssetBundleError(BundleIOError)` subclass—never on generic `RuntimeError`, `OSError`, or corrupted-story `BundleIOError`.

### 4. Extracting `core/monobehaviour_io.py` Now Pays Off Immediately
Although this plan scopes only `LipSyncOthersData`, `storydata_movie_*` (`Elements.SubtitleData`) is the immediate next sibling asset family. Placing generic MonoBehaviour inspection (`read_monoscript_metadata`, `has_embedded_game_typetree`, `find_unique_monobehaviour`) and verified atomic TypeTree repacking (`save_monobehaviour_typetree`) in `core/monobehaviour_io.py` avoids duplicating ~200 lines of subtle verification/rollback code when `SubtitleData` lands.

### 5. Do Not Couple `core/lipsync_others.py` to MasterDB or Glossary v4
`core/lipsync_others.py` should stay pure bundle I/O + document model (zero SQLite, zero Glossary v4 dependency). Expose `meta.category`, `meta.asset_id` (4-digit unit prefix, e.g. `"1001"`), and per-row `voice_id` so the upcoming Track B Glossary v4 CLI can resolve `int(meta.asset_id + "01")` via `units.resolve(master_cdb_derived.db)` fail-closed—without blocking Slice 1 on the upstream `validate_glossary.py` fix reported in `44b38143`.

---

## User Review Required

> [!IMPORTANT]
> **Live *Princess Connect! Re:Dive* client loading of repacked `Elements.LipSyncOthersData` bundles remains `UNVERIFIED`.**
> UnityPy `1.25.0` with `packer="original"` produces byte-identical `MonoBehaviour` raw data (`327/327` verified) and SHA-256-identical `MonoScript`/`AssetBundle` objects, while re-packing the outer UnityFS LZ4 container (+17–27 bytes). Before promoting `lipsyncothers` to automated batch apply in Track B, one repacked `love` bundle and one repacked `gacha` bundle must be verified live under `PrincessRedirector 2.0.0` (including rendering of literal `\n` vs raw LF breaks and English line wrapping).

> [!WARNING]
> **Test Pin Update (`tests/test_phase3_performance_config.py:52`):**
> Upgrading `core/bundle_io.py` from `"2021.3.20f1"` to `DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"` intentionally changes the pinned fallback assertion in `test_02_unitypy_lazy_load_under_lock`.

---

## Open Questions

> [!IMPORTANT]
> Please confirm your preference on these 3 minor UX/policy choices before Slice 1/2 implementation begins (each has a recommended default):
>
> 1. **Slice execution order:** Should we implement & verify **Slice 1 (`LIPSYNC-01` core I/O)** and **Slice 2 (`LIPSYNC-02` desktop UI)** as **two sequential PRs** (recommended—lets Track B / `SubtitleData` rebase on Core immediately), or merge both in a single PR?
> 2. **Read-only Speaker field display in Dialogue View for `LipSyncOthers`:** Since `Elements.LipSyncOthersData` has no speaker field, should the disabled `entry_speaker` box show a read-only context tag like `[lipsync_love_1001]` (recommended—reminds the translator which character/category bundle is open) or remain blank `""` (keeping `box.speaker == ""` strictly faithful to the file and CSIF `@@_` export)? *(Note: even if the UI displays a read-only label, `box.speaker` itself should stay `""` so CSIF / XUAT never pollutes exports with synthetic speaker strings.)*
> 3. **Folder Search & Bulk Replace-All over `lipsyncothers` directories (Slice 2):** When a user runs Find/Replace across a folder containing `lipsyncothers_*.unity3d` bundles, should dummy categories (`home`, `lose`, etc.) and zero-JP `gacha` bundles be **silently skipped** (with a summary count in Log, recommended) rather than reported as search errors?

---

## Architecture Overview

```mermaid
flowchart TD
    subgraph Shared["Shared Core Bundle I/O (Zero-Tk, Lazy UnityPy)"]
        BIO["core/bundle_io.py\nFALLBACK_UNITY_VERSION = 6000.0.58f2\nNoTextAssetBundleError + atomic helpers"]
        MBIO["core/monobehaviour_io.py [NEW]\nread_monoscript_metadata()\nhas_embedded_game_typetree()\nsave_monobehaviour_typetree()"]
        LSIO["core/lipsync_others.py [NEW]\nLipSyncOthersDocument / LipSyncBox\nload_bundle_lipsync* / save_bundle_lipsync\ninspect_lipsync_bundle()"]
        AST["core/story_ast.py\n(UNMODIFIED — ADV TextAsset only)"]
        BIO --> MBIO
        MBIO --> LSIO
        BIO --> AST
    end

    subgraph Consumers["Downstream Consumers"]
        UI["MisoraApp Desktop UI (Slice 2)\nDialogue · All Script · Dual · MeCab\nUndo/Redo · CSIF Replace · XU003 · Search"]
        SUB["Future: core/subtitle_data.py\n(Elements.SubtitleData)"]
        CLI["Future Track B: Glossary v4 CLI\n(units.resolve + batch translate + apply)"]
    end

    LSIO --> UI
    LSIO --> CLI
    MBIO -.-> SUB
```

---

## Proposed Changes

### Slice 1 (`LIPSYNC-01`): Core MonoBehaviour Foundation & `LipSyncOthers` I/O

#### [MODIFY] `core/bundle_io.py`
- Define `DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"` and use it inside `get_unitypy()` under `_unitypy_lock`.
- Add `NoTextAssetBundleError(BundleIOError)` and raise it specifically at the `"No TextAsset found inside bundle ..."` check in `load_bundle_story_with_fingerprint()` (preserving full `isinstance(..., BundleIOError)` compatibility).
- Factor reusable internal helpers (without breaking any existing public signatures or `_is_saving` behavior):
  - `read_bundle_bytes_with_fingerprint(path: Union[str, Path]) -> Tuple[bytes, FileFingerprint]` (single-FD 2-attempt zero-TOCTOU reader shared by `load_bundle_story_with_fingerprint()` and `core/monobehaviour_io.py`).
  - `acquire_save_slot()` context manager wrapping `_save_lock` / `_is_saving` so TextAsset saves and MonoBehaviour saves share the exact same re-entry guard.
  - Reuse `_obj_key()` and `_get_raw_bytes()` from `core/monobehaviour_io.py`.

```python
DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"


class NoTextAssetBundleError(BundleIOError):
    """Raised when a readable Unity3D bundle contains no TextAsset objects."""
```

---

#### [NEW] `core/monobehaviour_io.py`
Zero-Tk, zero-`misora`, lazy-UnityPy shared foundation for `MonoBehaviour` TypeTree assets (`Elements.LipSyncOthersData` now; `Elements.SubtitleData` next).

- **`read_monoscript_metadata(mb_obj_or_head) -> Tuple[str, str, str]`:**
  - Reads generic MonoBehaviour header safely (`parse_monobehaviour_head()` if present, else `obj.read(check_read=False)`).
  - Resolves `m_Script` pointer via `deref_parse_as_object()` / `read()` and returns `(class_name, namespace, assembly)` (empty strings on failure).
- **`has_embedded_game_typetree(obj) -> bool`:**
  - Checks `obj.serialized_type.node` exists and contains custom fields beyond the 4 generic Unity base fields `{"m_GameObject", "m_Enabled", "m_Script", "m_Name"}` (clean-room port of the guard pattern verified in Kyouka `unity_text.py`).
- **`find_unique_monobehaviour(env, *, namespace: str, class_name: str, bundle_name: str) -> Tuple[Any, str, str, int, Dict[str, Any]]`:**
  - Scans all `MonoBehaviour` objects in `env.objects`, matching `(namespace, class_name)`.
  - Fails closed (`BundleIOError`) if `0` matches, `>1` matches (ambiguous), missing/generic embedded TypeTree, non-integral `path_id`, or `read_typetree()` fails / returns non-`dict`.
  - Returns `(mb_obj, m_name, serialized_file_name, path_id, typetree_dict)`.
- **`save_monobehaviour_typetree(...) -> int`:**
  - Signature:
    ```python
    def save_monobehaviour_typetree(
        env: Any,
        mb_obj: Any,
        patched_tree: Dict[str, Any],
        out_path: Union[str, Path],
        *,
        original_tree: Optional[Dict[str, Any]] = None,
        backup_dir: Optional[Path] = None,
        expected_source_sha256: Optional[str] = None,
        verify_raw_noop: bool = False,
    ) -> int:
    ```
  - Pipeline (matching `save_bundle_story()` invariants + rollback):
    1. Acquire shared `bundle_io` save guard (`_save_lock` / `_is_saving`).
    2. Optional `expected_source_sha256` preflight raising `ExternalBundleModifiedError`.
    3. Snapshot `source_obj_count`, `target_path_id`, `target_name`, `orig_raw_bytes = _get_raw_bytes(mb_obj)`, and `non_target_hashes[obj_key] = sha256(_get_raw_bytes(o))` for all non-target objects.
    4. Validate `has_embedded_game_typetree(mb_obj)` and `patched_tree` is a JSON-compatible mapping with matching `m_Name` and finite floats.
    5. Call `mb_obj.save_typetree(patched_tree)` and `env.file.save(packer="original")` → write to same-dir `.tmp`.
    6. Reopen `.tmp` via `get_unitypy().load(tmp_bytes)` (with `dispose_unity_env(env_check)` in `finally:`):
       - Locate target `MonoBehaviour` by `path_id` (and verify `m_Name` match).
       - Verify `reopened_mb.read_typetree() == patched_tree`.
       - If `verify_raw_noop` (when `original_tree is not None and patched_tree == original_tree`), verify `reopened_mb.get_raw_data() == orig_raw_bytes`.
       - Verify `len(list(env_check.objects)) == source_obj_count`.
       - Verify exact key set and SHA-256 raw-byte equality of every non-target object.
    7. **In-memory rollback on verification/write failure:** If any step after `mb_obj.save_typetree(patched_tree)` fails, restore `mb_obj.set_raw_data(orig_raw_bytes)` (or `mb_obj.save_typetree(original_tree)`) so the live `env` in `MisoraApp` is never left half-mutated.
    8. Optional backup copy, intra-save `(mtime_ns, size)` check, bounded 5-attempt Windows retry `os.replace(tmp_path, out_path)`.

---

#### [NEW] `core/lipsync_others.py`
Zero-Tk, zero-`misora`, lazy-UnityPy domain model, filter, loader, inspector, and repacker for `Elements.LipSyncOthersData`.

- **Constants & Exceptions:**
  ```python
  LIPSYNC_NAMESPACE = "Elements"
  LIPSYNC_CLASS_NAME = "LipSyncOthersData"
  LIPSYNC_MANDATORY_CATEGORIES = frozenset({"love", "shiori"})
  LIPSYNC_MIXED_CATEGORIES = frozenset({"gacha"})
  TRANSLATABLE_LIPSYNC_CATEGORIES = LIPSYNC_MANDATORY_CATEGORIES | LIPSYNC_MIXED_CATEGORIES
  LIPSYNC_PLACEHOLDER_LITERALS = frozenset({"lines", "lipsync"})

  LIPSYNC_MNAME_RE = re.compile(r"^lipsync_([a-z0-9]+)_([0-9]+)$")
  LIPSYNC_FILENAME_RE = re.compile(r"^lipsyncothers_lipsync_([a-z0-9]+)_([0-9]+)\.unity3d$", re.IGNORECASE)
  JAPANESE_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff66-\uff9f]")

  class UnsupportedLipSyncBundleError(BundleIOError): ...
  class DummyLipSyncBundleError(UnsupportedLipSyncBundleError): ...
  class EmptyLipSyncBundleError(UnsupportedLipSyncBundleError): ...
  ```
- **Pure Helpers:**
  - `parse_lipsync_identity(m_name: str, filename: str = "") -> Tuple[str, str]` → `(category, asset_id)` preferring `m_Name` with filename fallback.
  - `is_placeholder_lines(text: str) -> bool` → `not text or text.strip().casefold() in LIPSYNC_PLACEHOLDER_LITERALS`.
  - `contains_japanese(text: str) -> bool` → `bool(JAPANESE_CHAR_RE.search(text))`.
  - `detect_newline_style(raw: str) -> str` → `"crlf"`, `"lf"`, `"literal_bs_n"`, `"mixed"`, or `"none"`.
  - `lipsync_raw_to_display(raw: str) -> str` → normalizes `\r\n`, `\r`, and literal `\\n` to `\n` for UI/CLI display.
  - `display_to_lipsync_raw(display_text: str, *, original_raw: str, newline_style: str) -> str`:
    - If `display_text == lipsync_raw_to_display(original_raw)`, return `original_raw` verbatim (zero drift on untouched rows, including mixed/trailing-CRLF edge cases).
    - Otherwise normalize `\r\n`/`\r` to `\n` and map `\n` to: `"\r\n"` if `newline_style == "crlf"`, `"\n"` if `newline_style == "lf"`, else `chr(92) + "n"` (literal `\n`, the 99.87% native convention).
- **Data Classes & Document Model:**
  - `LipSyncFaceCue(time: float, skin: str)` (frozen).
  - `LipSyncBundleMeta(...)` (frozen): `category`, `asset_id`, `asset_name`, `path_id`, `serialized_file`, `common_param`, `params_count`, `total_record_count`, `translatable_count`, `japanese_count`, `skipped_placeholder_count`, `disabled_count`.
  - `LipSyncRecord`: `record_index`, `voice_id`, `original_lines`, `lines`, `time_spec`, `is_enable`, `faces`, `is_translatable`, `contains_japanese`, `skip_reason`, `newline_style`, `uid` (runtime monotonic counter, never serialized).
  - `LipSyncSeg(record: LipSyncRecord, text: str, raw: str)` (duck-types `Seg` for `RawTextLoadSnapshot`, `BoxEditDelta`, and UI loops; exposes `record.uid` and `record.args = [text]` read-only property for `scan_story_doc_xu003` / `_box_values` safety).
  - `LipSyncBox`:
    - `record: LipSyncRecord`, `record_index: int`, `speaker: str = ""`, `kind: str = "lipsync"`, `segs: List[LipSyncSeg]`.
    - `uid` property → `self.record.uid`.
    - `voice_cue` property → `self.record.voice_id` (plus `face_summary` property, e.g. `"NORMAL@0.0s, JOY@6.0s"`, for badge/tooltip).
    - `text` / `raw` properties → `self.record.lines`; `clean_text` property → `lipsync_raw_to_display(self.record.lines)`.
    - `snapshot() -> BoxSnapshot` (compatible with `core/raw_text_snapshot.py` & `BoxSnapshotReplaceDelta`).
    - `__deepcopy__` forbidden just like `Box`, enforcing `snapshot()` usage.
  - `LipSyncOthersDocument`:
    - Capability flags: `doc_kind = "lipsync_others"`, `supports_structural_edits = False`, `supports_speaker_edit = False`, `supports_raw_commands_edit = False`.
    - Holds `meta`, `_raw_typetree` (verbatim original deep copy), `all_records`, `boxes` (translatable subset), `records` (read-only compatibility property returning `()` so ADV record-mutating code cannot corrupt it, while `to_checkpoint_text()` and `render_raw_view_lines()` provide explicit hooks).
    - `has_metadata() -> False`, `get_metadata() -> {"title": "", "subtitle": "", "summary": ""}`, `actors() -> []`.
    - `inject_box(box_index, new_speaker, new_text, fill="", seg_texts=None)`:
      - Validates `0 <= box_index < len(self.boxes)` and optional `seg_texts` (`len == 1` if provided).
      - Ignores `new_speaker` cleanly (UI/CSIF blocks speaker edits upstream so generic `inject_box(idx, box.speaker, new_tx)` calls never crash).
      - Computes serialized `raw_lines = display_to_lipsync_raw(text_val, original_raw=rec.original_lines, newline_style=rec.newline_style)`, updates `rec.lines`, `seg.text`, `seg.raw`.
    - `replace_box(box_index, snapshot)`: updates `lines` in place via `inject_box()`, preserving `rec.uid` and `record_index` (enables Tier-1 Raw Text Restore seamlessly).
    - `snapshot_state()` / `restore_state(state)`: lightweight atomic rollback hook for `core/script_codec.py:apply_to_document()`.
    - `to_typetree() -> Dict[str, Any]`: deep-copies `_raw_typetree` and updates ONLY `recordList[rec.record_index]["lines"] = rec.lines` for translatable records whose `rec.lines != rec.original_lines`.
    - `to_checkpoint_text() -> str`: canonical deterministic JSON of `[(rec.record_index, rec.voice_id, rec.lines) for rec in self.all_records]` for Misora dirty-state checkpoint hashing.
    - `render_raw_view_lines(active_box_idx: Optional[int] = None) -> Tuple[List[str], Optional[int]]`: formats read-only Bottom Dock inspector lines (`m_Name`, `CommonParam`, `Params`, and every `recordList[i]` with `voice_id`, `is_enable`, `face`, `time`, `[SKIPPED placeholder]` tag, and `>>` active marker).
- **Public Bundle APIs (Shared by Misora UI & Glossary v4 CLI):**
  - `inspect_lipsync_bundle(path: Union[str, Path]) -> LipSyncInspection` (non-raising read-only classifier for CLI directory scans; returns `status` in `{"translatable", "dummy_category", "zero_translatable_rows", "not_lipsync", "error"}`, `meta`, `fingerprint`, and disposes `env` automatically).
  - `load_bundle_lipsync_with_fingerprint(path, *, require_japanese: bool = False, allow_empty: bool = False) -> Tuple[LipSyncOthersDocument, Any, Any, str, FileFingerprint]`:
    - Raises `DummyLipSyncBundleError` for any category not in `TRANSLATABLE_LIPSYNC_CATEGORIES`.
    - Raises `EmptyLipSyncBundleError` if `translatable_count == 0` and `not allow_empty` (covers the `6` zero-JP `gacha` bundles cleanly).
    - Disposes `env` on every error path.
  - `load_bundle_lipsync(path, *, require_japanese: bool = False, allow_empty: bool = False) -> Tuple[LipSyncOthersDocument, Any, Any, str]`.
  - `save_bundle_lipsync(env, mb_obj, doc, out_path, *, backup_dir=None, expected_source_sha256=None) -> int`:
    - Builds `patched_tree = doc.to_typetree()`, calls `save_monobehaviour_typetree(..., original_tree=doc._raw_typetree, verify_raw_noop=True)`.
    - On success, refreshes `doc.mark_saved_baseline(patched_tree)` so subsequent saves compare against the new on-disk baseline cleanly.

---

#### [MODIFY] `core/__init__.py`
- Re-export `DEFAULT_FALLBACK_UNITY_VERSION`, `NoTextAssetBundleError` from `core.bundle_io`, and `LipSyncOthersDocument`, `LipSyncBundleMeta`, `LipSyncRecord`, `LipSyncBox`, `UnsupportedLipSyncBundleError`, `DummyLipSyncBundleError`, `EmptyLipSyncBundleError`, `load_bundle_lipsync`, `load_bundle_lipsync_with_fingerprint`, `save_bundle_lipsync`, `inspect_lipsync_bundle` from `core.lipsync_others`.
- Verify Rule 22: `import core` still MUST NOT import `UnityPy` into `sys.modules`.

#### [MODIFY] `tests/test_phase3_performance_config.py`
- Update `test_02_unitypy_lazy_load_under_lock` (line 52) to assert `unitypy.config.FALLBACK_UNITY_VERSION == DEFAULT_FALLBACK_UNITY_VERSION` (`"6000.0.58f2"`).

#### [NEW] `tests/test_lipsync_others_io.py`
- Full headless unit suite (runs on CI without proprietary CDN files via synthetic `UnityPy` object fakes + real `UnityPy` fallback assertions):
  - Rule 22 zero-UnityPy-on-import check for `core.monobehaviour_io` and `core.lipsync_others`.
  - Category allowlist (`love`, `shiori`, `gacha` accepted; `home`, `lose`, `rarity`, `storyeventtop`, unknown category rejected with `DummyLipSyncBundleError`).
  - `gacha` mixed row filtering: dummy `"lines"` / `"Lines"` / `"lipsync"` / `""` / `is_enable == 0` skipped in `boxes`, preserved verbatim at original indices in `to_typetree()`.
  - Zero-translatable `gacha` bundles (both placeholder-only and `recordList == []`) raise `EmptyLipSyncBundleError` unless `allow_empty=True`.
  - Re-opening already-translated English `love`/`gacha`/`shiori` bundles works with `require_japanese=False` and skips cleanly with `require_japanese=True`.
  - Per-record newline preservation: untouched rows (literal `\\n`, raw LF, raw CRLF, trailing `\r\n`, mixed LF+`\\n`) stay bit-for-bit verbatim; edited rows preserve homogeneous LF/CRLF and default single-line/mixed edits to literal `\\n`; empty string does NOT inject ADV `DEF-01` `" "`.
  - Atomic save verification & rollback: non-target object SHA-256 mismatch aborts before `os.replace` and restores in-memory `mb_obj`; `ExternalBundleModifiedError` preflight; re-entry `_is_saving` guard reset on error.
  - Optional env-gated live CDN smoke test (`@unittest.skipUnless(Path(r"D:\CDN\a\lipsyncothers\assetbundle").is_dir(), ...)`) verifying real `love`/`shiori`/`gacha`/`home` load + scratch-dir `save_bundle_lipsync()` round-trip + `storydata` regression under `"6000.0.58f2"`.

---

### Slice 2 (`LIPSYNC-02`): Misora Desktop Editor Integration

#### [MODIFY] `misora.py`
- **Open flow (`open_file` + `_reload_inactive_diverged_entry`):**
  - Keep `load_bundle_story(file_path)` first to preserve 100% existing test monkey-patching.
  - Catch `NoTextAssetBundleError` → call `load_bundle_lipsync_with_fingerprint(file_path)`.
  - On `DummyLipSyncBundleError` / `EmptyLipSyncBundleError`: log INFO/WARN and show clear non-alarming `messagebox.showinfo("LipSyncOthers Bundle Skipped", ...)` returning `False`.
  - Store `"bundle_kind": "lipsync_others"` (default `"story_adv"` for ADV bundles) in `open_documents[file_path]` and `self.current_bundle_kind`.
  - Status bar displays category, asset name, translatable box count, and skipped placeholder count (e.g., `Loaded LipSyncOthers (gacha): lipsyncothers_lipsync_gacha_1001.unity3d | 1 dialogue box (2 placeholders preserved)`).
- **Save flow (`on_save` + `_save_document_entry`):**
  - Dispatch on `bundle_kind == "lipsync_others"` → call `save_bundle_lipsync(...)` with identical DEC-18 `expected_source_sha256`, `ExternalBundleModifiedError` conflict prompt, XU003 guard (`_guard_save_story_xu003`), collision-resistant backup, fingerprint refresh, and checkpoint update.
- **Dirty-state checkpoints (`_record_saved_checkpoint`, `_evaluate_checkpoints_for_op`):**
  - Helper `_doc_checkpoint_text(doc)` calling `doc.to_checkpoint_text()` if present, else `doc.to_v2_text()`.
- **Dialogue / Header / Raw Commands presentation (`_update_views`, `_update_raw_view`, `_sync_raw_edit_buttons`):**
  - When `not getattr(self.current_doc, "supports_speaker_edit", True)`: disable `entry_speaker` and `btn_speaker_dropdown`, display read-only context (per Open Question #2), and return `False` immediately in `_commit_speaker_edit()`.
  - Pass `box.voice_cue` (and face cue summary when present) to `update_voice_cue_badge(self, badge_text, 1)` + attach full `time`/`face` details to `lbl_voice_cue` tooltip.
  - In `_update_raw_view()`: if `callable(getattr(self.current_doc, "render_raw_view_lines", None))`, render structured read-only `recordList` overview and scroll to active `record_index`.
  - In `_sync_raw_edit_buttons()`: disable `btn_edit_raw` when `not getattr(self.current_doc, "supports_raw_commands_edit", True)`.
- **Fail-closed structural edit guards:**
  - Guard `on_box_new`, `on_box_delete`, `on_box_cut`, `on_box_move_up`, `on_box_move_down`, `on_box_clone`, `on_insert_continuation_box`, and `on_box_paste` (`mode="insert"` or `overflow="create"`) when `not getattr(self.current_doc, "supports_structural_edits", True)` → show clear toast (`"Structural box edits are not supported for LipSyncOthers bundles"`) and return without mutating state.
  - Keep `on_box_copy`, `on_box_paste(mode="replace")`, `on_copy_script`, and `on_paste_script` (in-place/sparse replace) working cleanly.
- **Bulk Replace-All & `BulkFileDelta` undo:**
  - Use a shared internal helper `_load_any_bundle(path)` (returning `(doc, env, obj, asset_name, bundle_kind)`) and `_save_any_bundle(env, obj, doc, path, bundle_kind, ...)` inside Replace-All and its refresh loop, quietly skipping `DummyLipSyncBundleError` / `EmptyLipSyncBundleError` so folder-wide Replace-All never crashes on dummy bundles.
- **Export Script (`on_export_script`):**
  - Guard v2 `.txt` export on `LipSyncOthersDocument` (since `#!priconne-story` v2 format is ADV-only; offer CSIF copy/export or clear notice).

---

#### [MODIFY] `ui/mixins/chrome.py`
- In `_sync_edit_menu_states()`: check `getattr(doc, "supports_structural_edits", True)` so `Insert Continuation Box (Experimental)...` (and any other structural Edit menu items) disable automatically when a `LipSyncOthersDocument` is active. Preserve `ChromeMixin`'s exact callable / `tk.*Var` structural contract.

#### [MODIFY] `core/script_codec.py`
- Update `apply_to_document()`:
  - Check `supports_structural = bool(getattr(doc, "supports_structural_edits", True))`.
  - If `not supports_structural`:
    - Reject `mode == "insert"` with `ValueError("Insert mode is not supported for this document type.")`.
    - Reject `mode == "replace"` when `len(blocks) > len(doc.boxes) - start_box_index` and `overflow == "create"` with `ValueError(...)`.
    - Force `apply_speakers = False` and `apply_metadata = False`.
  - Replace hardcoded `saved_records = copy.deepcopy(doc.records)` rollback with a clean `snapshot_state()` / `restore_state()` check (falling back to `doc.records` / `doc.removed_records` for `StoryDocument`).

#### [MODIFY] `core/search_engine.py`
- Generalize `isinstance(doc, StoryDocument)` checks to accept any document exposing `.boxes` and `.has_metadata` (e.g., `_is_box_document(doc)`).
- On disk bundle scan: catch `NoTextAssetBundleError` → attempt `load_bundle_lipsync(file_path)`; catch `UnsupportedLipSyncBundleError` (`DummyLipSyncBundleError` / `EmptyLipSyncBundleError`) and return `[]` silently without calling `on_error` (preventing 1,806+ spurious error reports when scanning CDN folders).

#### [MODIFY] `core/glossary_plugin/guardrails.py` *(Verification / Minor Hardening)*
- `scan_story_doc_xu003()` already scans `doc.boxes` (`speaker` + `clean_text`) and tolerates empty `records`; add a focused test confirming leaked `[[G_...]]` tokens in `LipSyncOthersDocument` block save before `save_bundle_lipsync()` runs.

#### [NEW] `tests/test_lipsync_editor_integration.py`
- Headless host/UI integration suite covering:
  - Opening `love` / `gacha` / `shiori` bundles via `open_file()` (with `NoTextAssetBundleError` fallback preserving existing `load_bundle_story` mocks).
  - Skipping `home` / zero-JP `gacha` bundles cleanly without corrupting current open tab.
  - Editing box text → `BoxEditDelta` Undo → dirty checkpoint returns to clean → Redo → dirty restored.
  - Saving via `on_save()` and `_save_document_entry()` → `save_bundle_lipsync()` called with `expected_source_sha256`, DEC-18 conflict prompt honored, XU003 leak blocks save before writer.
  - Structural edit guards (`on_box_new`, `on_box_delete`, `on_box_cut`, `on_insert_continuation_box`, `on_box_paste(mode="insert")`, `_commit_speaker_edit`, `on_enter_raw_edit_mode`) all fail closed with zero mutation.
  - CSIF `serialize()` + `apply_to_document(..., mode="replace")` + sparse replace round-trip.
  - Tier-1 `RawTextLoadSnapshot` capture + Restore via `BoxSnapshotReplaceDelta` preserving `record_index` and `uid`.
  - Folder Search via `SearchEngine` finding text inside `love`/`gacha` bundles while silently skipping dummy `home` bundles.

#### Documentation Updates (During Implementation Only)
- Update `docs/architecture/ARCHITECTURE.md` (add `core/monobehaviour_io.py` and `core/lipsync_others.py` ownership rows).
- Update `docs/specs/TECHNICAL_SPEC.md` (add `Elements.LipSyncOthersData` & shared `MonoBehaviour` TypeTree round-trip invariants + `FALLBACK_UNITY_VERSION = "6000.0.58f2"`).
- Update `docs/project/MANUAL_QA.md` (add live *Princess Connect! Re:Dive* client QA checklist for repacked `love`/`gacha` bundles under `PrincessRedirector 2.0.0`, plus Light/Dark 125% DPI visual check of read-only speaker & voice/face badge).
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` via `py -3.12 -B tools/generate_symbol_index.py` and verify `--check`.

---

## Verification Plan

### Automated Tests (Both Slices)
All Python commands use `-B -W error::SyntaxWarning` so zero `.pyc` artifacts are created inside `D:\Misora-Editor`.

1. **Slice 1 (`LIPSYNC-01`) Targeted Verification:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_phase3_performance_config tests.test_lipsync_others_io -v
   py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_story_batch_headless_contract tests.test_story_workflow_headless_contract -v
   ```
2. **Slice 2 (`LIPSYNC-02`) Targeted + Full Headless Regression:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest tests.test_lipsync_editor_integration tests.test_s1_open_file_safety tests.test_s2_dirty_contract tests.test_stab_w1_11_bundle_external_fingerprint tests.test_v15_s01_stability_remediation -v
   py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
   ```
3. **Live CDN Corpus Round-Trip Smoke (Local PC only, read-only source + scratch temp output):**
   - Inspect all `2,519` bundles under `D:\CDN\a\lipsyncothers\assetbundle\` via `inspect_lipsync_bundle()`: confirm `707` translatable (`356` `love` + `1` `shiori` + `350` JP-bearing `gacha`), `6` `zero_translatable_rows` (`gacha`), `1,806` `dummy_category`, `0` errors.
   - Copy representative `love` (including `love_1001`, `love_1075` raw LF, `love_1812` mixed breaks), `shiori` (`shiori_1058`), and `gacha` (`gacha_1001`, `gacha_1009` float `Params`, `gacha_1344` CRLF) bundles to a scratch directory, mutate lines, save via `save_bundle_lipsync()`, reopen with `require_japanese=False`, verify edited English lines + untouched rows + `CommonParam`/`Params`/`face`/`time`/`voice_id` + non-target object SHA-256 parity.

### Manual Verification (Required Before Production Batch Apply)
1. **Desktop UI QA (Windows 11, Light & Dark themes, 125% DPI):**
   - Open `lipsyncothers_lipsync_love_1001.unity3d` and `lipsyncothers_lipsync_gacha_1001.unity3d` in Misora.
   - Verify Dialogue View, All Script View, Dual View + MeCab Furigana, Bottom Dock `Raw Text` (including Restore) and read-only `Raw Commands` inspector (verifying skipped `gacha` placeholder rows appear clearly marked in the inspector and NOT as editable dialogue cards).
   - Verify disabled Speaker field and blocked structural edit actions (New/Delete/Move/Continuation Box) show clear feedback without mutating state.
   - Attempt to open `lipsyncothers_lipsync_home_1001.unity3d` and `lipsyncothers_lipsync_gacha_1323.unity3d` and verify friendly skip notice.
   - Edit lines, Save, close Misora, **re-open the translated English bundle**, and verify all English lines remain editable and save cleanly again.
2. **Live Game Client QA (*Princess Connect! Re:Dive* + `PrincessRedirector 2.0.0`):**
   - Place one repacked `love` bundle and one repacked `gacha` bundle under `RedirectedResources/Manual/...`, trigger the Bond Up / Gacha dialogue in-game, and confirm:
     - Bundle loads cleanly with zero Unity/TypeTree crash.
     - Audio (`voice_id`), lip-sync timing (`time`), and facial expressions (`face`) play identically.
     - Literal `\n` line breaks render properly in the game's UI text box (and test whether raw `\n` / `\r\n` behaves identically if any edited row preserves them).
